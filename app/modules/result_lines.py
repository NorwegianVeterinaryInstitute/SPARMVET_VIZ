# @deps
# provides: function:result_id, function:all_result_ids, class:Scope, constant:PANELS, function:scope_change
# consumes: nothing (pure; the Shiny call that removes a notification is made by the handler that owns the effect)
# consumed_by: app/modules/notification_utils.py, app/handlers/result_lines_handlers.py, app/tests/test_result_lines.py
# doc: .claude/rules/ui_implementation_contract.md#result-lines-of-the-panels
# @end_deps
"""The result lines of the panels: idle -> action -> ONE result -> idle (Eve, 2026-12-06; PROVISIONAL words and names).

A panel (Data Import, Export, Session, the audit trial) writes the result of an action as ONE line. The line belongs to its action: the next action of the same panel replaces
it (one fixed notification id for each panel), and it is removed when the thing it talks about is gone. This module is the one place that names the panels, the ids and the
moments of that removal; the handlers only ask it.

Moments (`scope_change`): a change of the recipe or of the mode (Exploration / Audit) removes every result line of every panel. A change of the session removes the result areas
that stay on the page (the report of an imported bundle, the result block of the metadata update) when it goes from one session to another; the notices of the panels are not
removed by it, because every change of session is an action of a panel and its own result line replaces the earlier one (a session that is made by the upload itself, from
no session, must not take away the line of that upload).
"""
from __future__ import annotations

from dataclasses import dataclass

# panel -> the parts of its result line. A part is a second line of the same action (the steps applied again after a metadata upload; `changed`: the note that a source data file of the project changed); the next action of the panel removes all of them.
PANELS: dict[str, tuple[str, ...]] = {
    "data_import": ("", "steps", "changed"),
    "export": ("",),
    "session": ("",),
    "audit": ("",),
}


def result_id(panel: str, part: str = "") -> str:
    """The notification id of a panel's result line (a part of it when `part` is given)."""
    if panel not in PANELS or part not in PANELS[panel]:
        raise ValueError(f"No result line '{panel}' / '{part}'. Known: {PANELS}")
    return f"spv-result-{panel}" + (f"-{part}" if part else "")


def panel_ids(panel: str) -> tuple[str, ...]:
    return tuple(result_id(panel, part) for part in PANELS[panel])


def all_result_ids() -> tuple[str, ...]:
    return tuple(i for panel in PANELS for i in panel_ids(panel))


@dataclass(frozen=True)
class Scope:
    """What a result line talks about: the recipe, the mode and the session the view was on."""
    recipe: str = ""
    mode: str = ""
    session: str = ""


@dataclass(frozen=True)
class Change:
    notices: bool       # remove the result lines of every panel
    areas: bool         # remove the result areas that stay on the page


def scope_change(before: Scope | None, now: Scope) -> Change:
    """What must be removed when the scope moved from `before` to `now`. `before` None is the first look: nothing to remove."""
    if before is None or before == now:
        return Change(False, False)
    base = before.recipe != now.recipe or before.mode != now.mode
    switched = bool(before.session) and before.session != now.session      # from no session to a session is the upload that made it, not a change
    return Change(notices=base, areas=base or switched)


# -- one action, one line ---------------------------------------------------------------------------------------------------------------

_SEVERITY = {"default": 0, "message": 0, "success": 1, "warning": 2, "error": 3}


def combine(messages: list[tuple[str, str, float]]) -> tuple[list[str], str, float]:
    """The ONE result line of an action that said several things: `(lines, type, duration)`.

    `messages` are `(text, type, duration)` in the order they were said. The lines keep that order; the type is the most serious one said (error, warning, success, message);
    the duration is the longest (None, a notice that stays until it is closed, wins over a number), so that nothing is taken away sooner than it would have been alone. No message gives no line.
    """
    if not messages:
        return [], "message", 0
    kind = max((m[1] for m in messages), key=lambda t: _SEVERITY.get(t, 0))
    return [m[0] for m in messages], kind, (None if any(m[2] is None for m in messages) else max(m[2] for m in messages))
