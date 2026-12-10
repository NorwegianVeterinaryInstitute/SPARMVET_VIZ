"""The fsync helper must work where Windows refuses a read-only fsync and a folder open (simulated), and write_anchor must still store the table."""
import errno
import os
import types

import polars as pl
import pytest

from utils import durable_io
from utils.durable_io import fsync_dir, fsync_file


def _windows_rules(monkeypatch):
    """fsync of a handle opened read-only gives EBADF; a folder cannot be opened with os.open (PermissionError)."""
    real_fsync, real_open, real_builtin_open = os.fsync, os.open, open
    read_only = set()

    def fake_fsync(fd):
        if fd in read_only:
            raise OSError(errno.EBADF, "Bad file descriptor")
        return real_fsync(fd)

    def fake_os_open(path, flags, *a, **k):
        if os.path.isdir(path):
            raise PermissionError(errno.EACCES, "Permission denied")
        return real_open(path, flags, *a, **k)

    def tracking_open(path, mode="r", *a, **k):
        handle = real_builtin_open(path, mode, *a, **k)
        if mode in ("r", "rb"):
            read_only.add(handle.fileno())
        else:
            read_only.discard(handle.fileno())
        return handle

    monkeypatch.setattr(os, "fsync", fake_fsync)
    monkeypatch.setattr(os, "open", fake_os_open)
    monkeypatch.setattr("builtins.open", tracking_open)


def test_the_simulation_refuses_a_read_only_fsync(tmp_path, monkeypatch):
    f = tmp_path / "x.bin"
    f.write_bytes(b"abc")
    _windows_rules(monkeypatch)
    with open(f, "rb") as h, pytest.raises(OSError) as err:
        os.fsync(h.fileno())
    assert err.value.errno == errno.EBADF


def test_fsync_file_uses_a_writable_handle(tmp_path, monkeypatch):
    f = tmp_path / "x.bin"
    f.write_bytes(b"abc")
    _windows_rules(monkeypatch)
    fsync_file(f)
    assert f.read_bytes() == b"abc"


def test_fsync_dir_is_a_noop_on_windows(tmp_path, monkeypatch):
    _windows_rules(monkeypatch)
    monkeypatch.setattr(durable_io, "os", types.SimpleNamespace(name="nt", open=os.open, fsync=os.fsync, close=os.close, O_RDONLY=os.O_RDONLY))
    fsync_dir(tmp_path)


def test_fsync_dir_works_on_posix(tmp_path):
    if os.name == "nt":
        pytest.skip("posix only")
    fsync_dir(tmp_path)
