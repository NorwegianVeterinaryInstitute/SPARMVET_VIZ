"""The length of the paths the app writes, and what Windows allows (D-1115; the Windows retest of 2026-12-08, defect D1).

Windows stops a full path at 260 characters (259 and the end mark) unless the user turned the long-path setting on, which needs administrator rights. A path the app writes while it runs
that is longer than that fails with "No such file or directory", and the user sees nothing of the cause. So the app (1) keeps what it writes short, (2) states ONE budget for it:
`USER_DATA_RELATIVE_BUDGET`, the longest path it may write below the user data folder, which a test holds the real file names to, (3) says in plain words, at the start, when the folder it
runs in or the user data folder is too deep for that budget, and (4) says in plain words, where a stored table is written, when one path is still too long (a recipe with very long ids).

Pure: stdlib only. Consumed by: libs/transformer/src/transformer/anchor.py (the guard at a write), release/launch.py (the check at the start), app/tests/test_runtime_paths.py (the budget test).
If deleted: the guard and the check at the start are gone, and the failure is "No such file or directory" again.
"""
from __future__ import annotations

# @deps
# provides: constant:WINDOWS_MAX_PATH, constant:USER_DATA_RELATIVE_BUDGET, constant:APP_FOLDER_RELATIVE_BUDGET, function:too_long, function:on_windows, function:path_problem, function:folder_problem, function:longest_allowed_folder
# consumed_by: libs/transformer/src/transformer/anchor.py, release/launch.py, app/tests/test_runtime_paths.py
# doc: .claude/knowledge/decision_ledger.md (D-1115)
# @end_deps

import os
from typing import Optional

WINDOWS_MAX_PATH = 259          # the longest full path (characters) Windows accepts without the long-path setting: its limit is 260 and counts the end mark

# The longest path, counted from the first character AFTER the user data folder, that the app writes below it (the sessions, the stored and audited tables, the trials, the logs). PROVISIONAL
# number: the longest real name of the recipes the release ships is 116 (`SPARMVET-VIZ_APP/tables/<recipe id>@<table>__T3_<plot id>.parquet`, measured by
# `app/tests/test_runtime_paths.py`, which fails when a real name is longer than the budget). It leaves 4 characters of room; a longer id in a recipe of the user is caught where the table is written (`path_problem`). The number is small on purpose: with the default folder `my_data` inside the release folder it gives a folder at most 130 characters long, a few characters less than what the zip itself allows (132).
USER_DATA_RELATIVE_BUDGET = 120

# The longest path, counted from the first character AFTER the folder that holds start.bat, of what is IN the release or is written beside it while it runs (the shipped Python and libraries,
# Quarto's caches, the LaTeX caches, the browser). `MAX_PATH_IN_ZIP` of build_portable_release.py (135, counted from the top folder of the zip) minus the name of that folder and its separator (9); `app/tests/test_runtime_paths.py` keeps the two equal, and the build stops when a file is longer.
APP_FOLDER_RELATIVE_BUDGET = 126


def on_windows(windows: Optional[bool] = None) -> bool:
    """True on Windows, or when `windows` says so (the tests): the limit of 260 characters exists only there."""
    return os.name == "nt" if windows is None else bool(windows)


def too_long(path, limit: int = WINDOWS_MAX_PATH) -> bool:
    """True when the full path is longer than `limit` characters."""
    return len(str(path)) > limit


def path_problem(path, what: str = "a file", windows: Optional[bool] = None, limit: int = WINDOWS_MAX_PATH) -> Optional[str]:
    """None, or one plain sentence when `path` is too long for Windows (only on Windows, or when `windows=True`): what it is, its length, and what to do. Never raises."""
    if not (os.name == "nt" if windows is None else windows):
        return None
    full = os.path.abspath(str(path)) if os.name == "nt" else str(path)      # off Windows only the length of the text is judged (the tests)
    if len(full) <= limit:
        return None
    return (f"The path of {what} would be {len(full)} characters long, and Windows stops at {limit}: {full}. "
            "Move the SPARMVET-VIZ folder (the one that holds start.bat) to a shorter place such as C:\\sparmvet, set user_data in sparmvet_settings.yaml to a short folder "
            "such as C:/Users/<your name>/sparmvet_data/, or give the recipe, table or plot a shorter id.")


def longest_allowed_folder(relative_budget: int, limit: int = WINDOWS_MAX_PATH) -> int:
    """The longest folder (characters, drive and separators included) below which a path of `relative_budget` characters, counted after one separator, still fits."""
    return limit - 1 - relative_budget


def folder_problem(folder, relative_budget: int, what: str, advice: str, windows: Optional[bool] = None, limit: int = WINDOWS_MAX_PATH) -> Optional[str]:
    """None, or one plain sentence when `folder` is too deep for the longest path the app writes below it (`relative_budget`, counted after one separator). Only on Windows (or `windows=True`)."""
    if not (os.name == "nt" if windows is None else windows):
        return None
    full = os.path.abspath(str(folder)) if os.name == "nt" else str(folder)
    allowed = longest_allowed_folder(relative_budget, limit)
    if len(full) <= allowed:
        return None
    return (f"{what} is too deep for Windows: {full} is {len(full)} characters, and the app writes files up to {relative_budget} characters below it, "
            f"so with Windows' limit of {limit} characters the folder may be at most {allowed} characters long. {advice}")
