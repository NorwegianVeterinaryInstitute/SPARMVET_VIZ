"""D2 of the Windows retest (2026-12-08): the downloads of the uv way on a Windows that has not met GitHub yet, and a partial installation that looks finished.

Python's `urllib` reads the Windows certificate store, which Windows fills on demand; on a fresh computer it lacks the root of github.com and the download stops with
CERTIFICATE_VERIFY_FAILED although the internet is fine. The release now downloads with Windows' own TLS first (curl.exe, then PowerShell), and a folder that an installation left
half done is never taken for a finished one. Headless and offline: the real network is not used.

Run: PYTHONPATH=. ./.venv/bin/python -m pytest app/tests/test_release_download.py -q
"""
from __future__ import annotations

import importlib.util
import os
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


sys.path.insert(0, str(ROOT / "release")) if str(ROOT / "release") not in sys.path else None
quarto = _load("quarto_install", ROOT / "release" / "quarto_install.py")
tex = _load("tinytex_install", ROOT / "release" / "tinytex_install.py")
chromium = _load("chromium_install", ROOT / "release" / "chromium_install.py")

SSL_TEXT = "<urlopen error [SSL: CERTIFICATE_VERIFY_FAILED] certificate verify failed: unable to get local issuer certificate>"


def test_every_system_downloads_with_curl_first_then_powershell_on_windows_and_python_last():
    """D-1119: curl first everywhere, then PowerShell (Windows), then Python."""
    assert [m.__name__ for m in quarto.download_methods("windows")] == ["_curl_get", "_powershell_get", "_urllib_get"]
    assert [m.__name__ for m in quarto.download_methods("linux")] == ["_curl_get", "_urllib_get"]


def test_a_certificate_failure_of_python_falls_through_to_the_next_way_and_the_file_arrives_whole(tmp_path):
    seen = []

    def failing_ssl(url, part):
        seen.append("python")
        part.write_bytes(b"half")            # a way that stopped after writing something
        raise OSError(SSL_TEXT)

    def system_tls(url, part):
        seen.append("system")
        assert not part.exists(), "a leftover of the way before must not be in the way"
        part.write_bytes(b"whole file")

    target = tmp_path / "quarto.zip"
    quarto._http_get_to("https://example.invalid/quarto.zip", target, methods=[failing_ssl, system_tls])
    assert seen == ["python", "system"] and target.read_bytes() == b"whole file"
    assert [p.name for p in tmp_path.iterdir()] == ["quarto.zip"], "no .part file is left behind"


def test_when_every_way_fails_the_error_names_each_way_and_explains_the_certificate(tmp_path):
    def python_way(url, part):
        raise OSError(SSL_TEXT)

    def other_way(url, part):
        raise OSError("curl.exe is not on this computer")

    with pytest.raises(OSError) as raised:
        quarto._http_get_to("https://example.invalid/x", tmp_path / "x.zip", methods=[other_way, python_way])
    text = str(raised.value)
    assert "curl.exe is not on this computer" in text
    assert "CERTIFICATE_VERIFY_FAILED" in text and "not yet learned the certificate" in text
    assert not (tmp_path / "x.zip").exists() and list(tmp_path.iterdir()) == []


def test_a_download_that_stops_half_way_never_looks_like_the_file(tmp_path):
    def stops(url, part):
        part.write_bytes(b"partial")
        raise OSError("connection reset")

    target = tmp_path / "a.zip"
    with pytest.raises(OSError):
        quarto._http_get_to("https://example.invalid/a", target, methods=[stops])
    assert not target.exists() and list(tmp_path.iterdir()) == []


def test_a_download_that_writes_nothing_is_a_failure_not_a_success(tmp_path):
    with pytest.raises(OSError):
        quarto._http_get_to("https://example.invalid/a", tmp_path / "a.zip", methods=[lambda url, part: None])


def test_the_archive_that_arrives_is_still_checked_against_its_hash(tmp_path):
    """The new ways change how the bytes arrive, never the check: a wrong file is removed and nothing is installed."""
    def wrong(url, part):
        part.write_bytes(b"not the pinned archive")

    pin = quarto.load_pin(ROOT / "release" / "quarto.toml")

    def download(url, target):
        quarto._http_get_to(url, target, methods=[wrong])

    with pytest.raises(quarto.QuartoError, match="does not match the SHA-256"):
        quarto.fetch_archive(pin, "linux", tmp_path, download)
    assert list(tmp_path.iterdir()) == []


def test_curl_is_called_without_a_shell_and_stops_on_an_http_error(tmp_path, monkeypatch):
    calls = []
    monkeypatch.setattr(quarto, "_system_program", lambda name: "C:/Windows/System32/curl.exe")
    monkeypatch.setattr(quarto.subprocess, "run", lambda cmd, **kw: calls.append((cmd, kw)) or subprocess.CompletedProcess(cmd, 0, "", ""))
    quarto._curl_get("https://example.invalid/a b", tmp_path / "a.part")
    command, kwargs = calls[0]
    assert isinstance(command, list) and command[0].endswith("curl.exe") and "-f" in command[1] and "L" in command[1] and command[-1] == "https://example.invalid/a b"
    assert "shell" not in kwargs or kwargs["shell"] is False
    assert kwargs["stdin"] is subprocess.DEVNULL and kwargs["timeout"] > quarto.TOTAL_TIMEOUT, "no keyboard input and a time limit (D-1119)"
    assert "--connect-timeout" in command and command[command.index("--connect-timeout") + 1] == str(quarto.CONNECT_TIMEOUT)
    monkeypatch.setattr(quarto.subprocess, "run", lambda cmd, **kw: subprocess.CompletedProcess(cmd, 22, "", "curl: (22) The requested URL returned error: 404"))
    with pytest.raises(OSError, match="404"):
        quarto._curl_get("https://example.invalid/a", tmp_path / "a.part")


def test_powershell_gets_the_address_and_the_file_through_the_environment_not_the_command(tmp_path, monkeypatch):
    calls = []
    monkeypatch.setattr(quarto, "_system_program", lambda name: "powershell.exe")
    monkeypatch.setattr(quarto.subprocess, "run", lambda cmd, **kw: calls.append((cmd, kw)) or subprocess.CompletedProcess(cmd, 0, "", ""))
    url = "https://example.invalid/a'b$(x)"
    quarto._powershell_get(url, tmp_path / "a.part")
    command, kwargs = calls[0]
    assert url not in " ".join(command), "an address with quotes must never become part of the script text"
    assert kwargs["env"]["SPARMVET_URL"] == url and kwargs["env"]["SPARMVET_OUT"] == str(tmp_path / "a.part")
    assert "Tls12" in command[-1]
    assert kwargs["stdin"] is subprocess.DEVNULL and kwargs["timeout"] > quarto.TOTAL_TIMEOUT and "-TimeoutSec" in command[-1]


def test_a_computer_without_curl_or_powershell_says_so_in_one_plain_way(tmp_path, monkeypatch):
    monkeypatch.setattr(quarto, "_system_program", lambda name: None)
    monkeypatch.setattr(quarto.shutil, "which", lambda name: None)
    with pytest.raises(OSError, match="not on this computer"):
        quarto._curl_get("https://example.invalid/a", tmp_path / "a.part")
    with pytest.raises(OSError, match="not on this computer"):
        quarto._powershell_get("https://example.invalid/a", tmp_path / "a.part")


@pytest.mark.parametrize("module,program", [(quarto, ("quarto", "bin", "quarto")), (tex, ("tinytex", "bin", "x86_64-linux", "lualatex")), (chromium, ("chromium", "chrome-headless-shell"))])
def test_a_folder_without_its_record_is_not_a_finished_installation(module, program, tmp_path):
    exe = tmp_path.joinpath(*program)
    exe.parent.mkdir(parents=True)
    exe.write_text("x")
    assert not module.is_complete(tmp_path), "the program is there but the record that is written LAST is not: the installation stopped half way"
    (tmp_path / program[0] / "ARCHIVE.txt").write_text("record")
    assert module.is_complete(tmp_path)


@pytest.mark.parametrize("module,program", [(quarto, ("quarto", "bin", "quarto")), (tex, ("tinytex", "bin", "x86_64-linux", "lualatex")), (chromium, ("chromium", "chrome-headless-shell"))])
def test_the_uv_way_installs_again_over_a_half_installed_folder(module, program, tmp_path, monkeypatch):
    exe = tmp_path.joinpath(*program)
    exe.parent.mkdir(parents=True)
    exe.write_text("x")
    monkeypatch.setattr(os, "environ", dict(os.environ))           # prepare puts the folder on the PATH: not in the environment of the other tests
    calls = []
    monkeypatch.setattr(module, "install", lambda root, platform=None, **_: calls.append(root))
    module.prepare(tmp_path, fetch=True)
    assert calls == [tmp_path], "a folder with the program but without the record must be fetched again"
    calls.clear()
    (tmp_path / program[0] / "ARCHIVE.txt").write_text("record")
    module.prepare(tmp_path, fetch=True)
    assert calls == [], "a finished installation is not fetched again"
