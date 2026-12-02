# @deps
# provides: function:growth_limits_from, function:growth_report, function:app_folder_bytes, constant:LIMITS, class:GrowthLimits
# consumes: app/modules/session_register.py (the index of the sessions)
# consumed_by: app/handlers/session_handlers.py, app/tests/test_session_growth.py
# doc: .claude/design/session_register.md#5d, .claude/knowledge/decision_ledger.md (D-0722)
# @end_deps
"""The warning that the stored sessions and data are GROWING (session register slice S3; D-0722: "a warning of growing sessions ... delete by hand").

It only tells; nothing is blocked, cut or deleted (the audit log's size warning has the same form). That the warning exists is DECIDED (D-0722); the limits and the words are
PROVISIONAL (`.claude/design/session_register.md` section 5d) and are named in ONE place, `LIMITS`. Pure and headless: no Shiny.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Mapping

MB = 1_048_576
GB = 1024 * MB


@dataclass(frozen=True)
class GrowthLimits:
    folder_notice: int = 1 * GB       # size of the app folder: notice (Eve 2026-12-02, FOR_EVE/QUESTIONS.md item 2)
    folder_strong: int = 3 * GB       # size of the app folder: strong warning
    sessions_notice: int = 5          # number of sessions
    # PROVISIONAL reading: her words were "sessions above 5, strong above 10 G"; "10 G" is read as 10 sessions.
    sessions_strong: int = 10
    idle_days: int = 183              # "not used for 6 months"
    idle_bytes: int = 100 * MB        # shown when the idle sessions take more than this


LIMITS = GrowthLimits()

# `session_growth:` block of the deployment file (Eve 2026-12-02: the limits can be set there to fit the system the app runs on).
# The key names are PROVISIONAL. A key that is absent takes the default of `LIMITS`.
_GROWTH_KEYS = ("folder_notice_gb", "folder_strong_gb", "sessions_notice", "sessions_strong")


def growth_limits_from(deployment_config: dict, deployment_path: str = "") -> GrowthLimits:
    """Read the four limits of `session_growth:` in the deployment file; raises ValueError naming the key for a wrong value.

    Not a number above 0, a number of sessions that is not a whole number, an unknown key, or a strong limit below its notice limit is
    refused (never corrected silently). The idle-session limits are not settable.
    """
    where = f"the deployment file {deployment_path}" if deployment_path else "the deployment file"
    block = (deployment_config or {}).get("session_growth")
    if block is None:
        block = {}
    if not isinstance(block, dict):
        raise ValueError(f"session_growth in {where} must be a block with {', '.join(_GROWTH_KEYS)}.")
    unknown = sorted(set(block) - set(_GROWTH_KEYS))
    if unknown:
        raise ValueError(f"session_growth.{unknown[0]} in {where} is not a known key; the keys are "
                         f"{', '.join('session_growth.' + k for k in _GROWTH_KEYS)}.")
    out = {}
    for key, default, unit in (("folder_notice_gb", LIMITS.folder_notice, "GB"), ("folder_strong_gb", LIMITS.folder_strong, "GB"),
                               ("sessions_notice", LIMITS.sessions_notice, ""), ("sessions_strong", LIMITS.sessions_strong, "")):
        if key not in block:
            out[key] = default
            continue
        value = block[key]
        if isinstance(value, bool) or not isinstance(value, (int, float)) or value <= 0:
            what = "a number of gigabytes above 0" if unit else "a whole number of sessions above 0"
            raise ValueError(f"session_growth.{key} in {where} must be {what}, not {value!r}.")
        if not unit and int(value) != value:
            raise ValueError(f"session_growth.{key} in {where} must be a whole number of sessions above 0, not {value!r}.")
        out[key] = int(value * GB) if unit else int(value)
    for notice, strong in (("folder_notice_gb", "folder_strong_gb"), ("sessions_notice", "sessions_strong")):
        if out[strong] < out[notice]:
            raise ValueError(f"session_growth.{strong} in {where} is below session_growth.{notice}; the strong limit must be the same or higher.")
    return GrowthLimits(folder_notice=out["folder_notice_gb"], folder_strong=out["folder_strong_gb"],
                        sessions_notice=out["sessions_notice"], sessions_strong=out["sessions_strong"])


def app_folder_bytes(app_root: Path) -> int:
    """The bytes of every file in the app folder (what the stored sessions, tables, logs and copies of the data take together)."""
    total = 0
    for path in Path(app_root).rglob("*"):
        try:
            if path.is_file():
                total += path.stat().st_size
        except OSError:
            continue
    return total


def _size_text(n: int) -> str:
    return f"{n / GB:.1f} GB" if n >= GB else f"{n / MB:.0f} MB" if n >= MB else f"{max(n, 0) // 1024} KB"


def growth_report(index: Mapping, folder_bytes: int, now: datetime | None = None, limits: GrowthLimits = LIMITS) -> dict:
    """`{"level": None | "notice" | "strong", "lines": [plain sentences]}` from the index of the sessions and the size of the app folder.

    Nothing to say gives level None and no lines. The level is the strongest of the measures; the idle sentence never raises it (it is the suggestion of what to delete).
    A session with no readable `last_used` counts as not idle (unknown is not old)."""
    now = now or datetime.now(timezone.utc)
    sessions = (index.get("sessions") or {}).values()
    count = len(sessions)
    level, lines = None, []
    if folder_bytes > limits.folder_strong:
        level = "strong"
        lines.append(f"The data the app keeps (sessions, stored tables, logs, copies of your files) takes {_size_text(folder_bytes)} and is growing. Delete the sessions you no longer need.")
    elif folder_bytes > limits.folder_notice:
        level = "notice"
        lines.append(f"The data the app keeps takes {_size_text(folder_bytes)} and is growing. Delete the sessions you no longer need.")
    if count > limits.sessions_strong:
        level = "strong"
        lines.append(f"There are {count} stored sessions: the list is hard to read. Delete the ones you no longer need.")
    elif count > limits.sessions_notice:
        level = level or "notice"
        lines.append(f"There are {count} stored sessions. Delete the ones you no longer need.")
    cutoff = now - timedelta(days=limits.idle_days)
    idle = [e for e in sessions if _older_than(e.get("last_used"), cutoff)]
    idle_bytes = sum(int(e.get("size") or 0) for e in idle)
    if idle and idle_bytes > limits.idle_bytes:
        lines.append(f"{len(idle)} session(s) not used for 6 months take {_size_text(idle_bytes)}.")
    return {"level": level, "lines": lines}


def _older_than(stamp, cutoff: datetime) -> bool:
    try:
        when = datetime.fromisoformat(str(stamp))
    except (TypeError, ValueError):
        return False
    if when.tzinfo is None:
        when = when.replace(tzinfo=timezone.utc)
    return when < cutoff
