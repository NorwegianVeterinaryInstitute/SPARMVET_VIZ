"""Flush a file or a folder to the disk in a way that works on Linux, macOS and Windows.

Why: `os.fsync` on Windows calls `_commit`, which needs a handle opened for WRITING; a handle opened with "rb" gives
`OSError: [Errno 9] Bad file descriptor` (found on the Windows runner of the portable release). A folder cannot be opened
with `os.open` on Windows at all, and its entries are made durable by the file system itself. This module is the one
place that knows both facts; no other code calls `os.fsync` on a file it opened read-only.

# @deps
# provides: function:fsync_file, function:fsync_dir
# consumed_by: libs/transformer/src/transformer/anchor.py
# doc: .claude/rules/rules_runtime_environment.md
# @end_deps
"""
from __future__ import annotations

import os


def fsync_file(path) -> None:
    """Flush the content of the existing file `path` to the disk. The file is opened for update ("r+b"), never read-only, so the call is valid on Windows as well."""
    with open(path, "r+b") as handle:
        os.fsync(handle.fileno())


def fsync_dir(path) -> None:
    """Flush the entries of the folder `path` (a rename or a new file in it) to the disk where the system allows it; a no-op on Windows, where a folder cannot be opened this way."""
    if os.name == "nt":
        return
    descriptor = os.open(path, os.O_RDONLY)
    try:
        os.fsync(descriptor)
    finally:
        os.close(descriptor)
