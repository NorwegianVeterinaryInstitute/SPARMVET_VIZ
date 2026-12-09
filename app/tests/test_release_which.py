"""D-1124: a bare Linux has no `which` (Fedora 43 minimal) and Quarto stops with "Failed to spawn 'which'"; the release carries a tiny stand-in in a private folder.

Headless; the stand-in is run for real with /bin/sh.
Run: PYTHONPATH=. ./.venv/bin/python -m pytest app/tests/test_release_which.py -q
"""
from __future__ import annotations

import importlib.util
import os
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("quarto_install", ROOT / "release" / "quarto_install.py")
quarto = importlib.util.module_from_spec(spec)
sys.modules["quarto_install"] = quarto
spec.loader.exec_module(quarto)

posix = pytest.mark.skipif(os.name == "nt", reason="Linux and macOS only (Windows is unaffected)")


def _tool(folder: Path, name: str) -> Path:
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / name
    path.write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
    path.chmod(0o755)
    return path


def _bare_path(tmp_path: Path) -> str:
    """A PATH with no `which` in it (a folder that holds one fake tool)."""
    _tool(tmp_path / "bin", "pandoc")
    return str(tmp_path / "bin")


@posix
def test_the_stand_in_is_made_only_when_the_computer_has_no_which(tmp_path, monkeypatch):
    monkeypatch.setattr(quarto.tempfile, "gettempdir", lambda: str(tmp_path / "tmp"))
    (tmp_path / "tmp").mkdir()
    bare = {"PATH": _bare_path(tmp_path), "USER": "tester"}
    folder = quarto.which_stand_in_folder(bare)
    assert folder is not None and (folder / "which").is_file() and os.access(folder / "which", os.X_OK)
    real = {"PATH": _bare_path(tmp_path) + os.pathsep + str(tmp_path / "real"), "USER": "tester"}
    _tool(tmp_path / "real", "which")
    assert quarto.which_stand_in_folder(real) is None


@posix
def test_the_stand_in_prints_full_paths_and_fails_for_what_is_not_there(tmp_path, monkeypatch):
    monkeypatch.setattr(quarto.tempfile, "gettempdir", lambda: str(tmp_path / "tmp"))
    (tmp_path / "tmp").mkdir()
    bin_dir = _bare_path(tmp_path)
    folder = quarto.which_stand_in_folder({"PATH": bin_dir, "USER": "tester"})
    env = {"PATH": bin_dir + os.pathsep + str(folder)}                      # as the launcher puts it: the stand-in LAST, and no `which` anywhere else
    found = subprocess.run([str(folder / "which"), "pandoc"], capture_output=True, text=True, env=env)
    assert found.returncode == 0 and found.stdout.strip() == str(Path(bin_dir) / "pandoc")
    missing = subprocess.run([str(folder / "which"), "no-such-tool-xyz"], capture_output=True, text=True, env=env)
    assert missing.returncode == 1 and missing.stdout == ""
    mixed = subprocess.run([str(folder / "which"), "pandoc", "no-such-tool-xyz"], capture_output=True, text=True, env=env)
    assert mixed.returncode == 1 and str(Path(bin_dir) / "pandoc") in mixed.stdout
    builtin = subprocess.run([str(folder / "which"), "echo"], capture_output=True, text=True, env=env)
    assert builtin.returncode == 1 and builtin.stdout == ""                  # a shell builtin is not a program: never reported as a bare name


@posix
def test_put_on_path_puts_quarto_first_and_the_stand_in_last_only_without_which(tmp_path, monkeypatch):
    monkeypatch.setattr(quarto.tempfile, "gettempdir", lambda: str(tmp_path / "tmp"))
    (tmp_path / "tmp").mkdir()
    program = _tool(tmp_path / "root" / "quarto" / "bin", "quarto")
    env = {"PATH": _bare_path(tmp_path), "USER": "tester"}
    assert quarto.put_on_path(tmp_path / "root", env) == program
    parts = env["PATH"].split(os.pathsep)
    assert parts[0] == str(program.parent) and parts[-1].endswith("sparmvet-tools-tester")
    _tool(tmp_path / "real", "which")
    env2 = {"PATH": str(tmp_path / "real"), "USER": "tester"}
    quarto.put_on_path(tmp_path / "root", env2)
    assert not any("sparmvet-tools" in part for part in env2["PATH"].split(os.pathsep))


@posix
def test_windows_is_unaffected(monkeypatch):
    monkeypatch.setattr(quarto.os, "name", "nt")
    assert quarto.which_stand_in_folder({"PATH": ""}) is None


@posix
def test_a_foreign_owned_or_group_writable_stand_in_folder_is_refused(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(quarto.tempfile, "gettempdir", lambda: str(tmp_path / "tmp"))
    (tmp_path / "tmp").mkdir()
    bare = {"PATH": _bare_path(tmp_path), "USER": "tester"}
    folder = quarto.which_stand_in_folder(bare)
    assert folder is not None and (folder.stat().st_mode & 0o777) == 0o700
    # the folder exists but is writable by others: we own it, so the mode is repaired and it is used
    folder.chmod(0o777)
    assert quarto.which_stand_in_folder(bare) == folder and (folder.stat().st_mode & 0o777) == 0o700
    # owned by someone else: refused, with the reason in the log
    real_lstat = os.lstat
    foreign = os.getuid() + 1

    def fake(path, *a, **k):
        info = real_lstat(path, *a, **k)
        if str(path) == str(folder):
            return os.stat_result((info.st_mode, info.st_ino, info.st_dev, info.st_nlink, foreign, info.st_gid, info.st_size, 0, 0, 0))
        return info
    monkeypatch.setattr(quarto.os, "lstat", fake)
    assert quarto.which_stand_in_folder(bare) is None and "belongs to another user" in capsys.readouterr().err


@posix
def test_a_symlinked_folder_or_a_group_writable_stand_in_file_is_refused(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(quarto.tempfile, "gettempdir", lambda: str(tmp_path / "tmp"))
    (tmp_path / "tmp").mkdir()
    bare = {"PATH": _bare_path(tmp_path), "USER": "tester"}
    folder = quarto.which_stand_in_folder(bare)
    (folder / "which").chmod(0o775)
    # the file is ours, so only the OTHER-user check matters; simulate a foreign group-writable file
    monkeypatch.setattr(quarto, "_unsafe", lambda p, directory: None if directory else "others can write to it")
    assert quarto.which_stand_in_folder(bare) is None and "others can write" in capsys.readouterr().err
    monkeypatch.undo()
    monkeypatch.setattr(quarto.tempfile, "gettempdir", lambda: str(tmp_path / "tmp2"))
    (tmp_path / "tmp2").mkdir()
    (tmp_path / "elsewhere").mkdir()
    (tmp_path / "tmp2" / "sparmvet-tools-tester").symlink_to(tmp_path / "elsewhere")
    assert quarto.which_stand_in_folder(bare) is None and "symbolic link" in capsys.readouterr().err
