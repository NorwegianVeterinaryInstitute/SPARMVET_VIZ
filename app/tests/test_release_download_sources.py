"""D-1119: the download strategy of the release (uv way first start, builds): IPv4 first with a short connect wait, one time limit, a second source for every file that is
accepted only when its hash matches, the machine's proxy, no keyboard input, and one plain message when everything fails. Headless and offline: only local sockets are used.

Run: PYTHONPATH=. ./.venv/bin/python -m pytest app/tests/test_release_download_sources.py -q
"""
from __future__ import annotations

import ast
import hashlib
import http.server
import re
import socket
import subprocess
import sys
import threading
import time
from pathlib import Path

import pytest

from app.tests.test_release_download import chromium, quarto, tex, ROOT


# ------------------------------------------------------------------ the Python way: IPv4 first, short connect wait

def test_the_connect_wait_per_address_is_between_ten_and_fifteen_seconds_and_the_whole_download_has_one_limit():
    assert 10 <= quarto.CONNECT_TIMEOUT <= 15
    assert quarto.TOTAL_TIMEOUT >= 600 and quarto.READ_TIMEOUT >= 10 and quarto.STEP_TIMEOUT >= 60


def test_python_tries_the_ipv4_addresses_of_a_name_before_the_ipv6_ones(monkeypatch):
    tried = []

    class Recorder:
        def __init__(self, family, kind, protocol):
            self.family = family

        def settimeout(self, value):
            tried.append(("timeout", self.family, value))

        def connect(self, target):
            tried.append(("connect", self.family, target))
            if self.family == socket.AF_INET6:
                raise OSError("unreachable")

        def close(self):
            pass

    monkeypatch.setattr(quarto.socket, "getaddrinfo", lambda host, port, family=0, kind=0: [
        (socket.AF_INET6, socket.SOCK_STREAM, 6, "", ("2001:db8::1", port, 0, 0)),
        (socket.AF_INET6, socket.SOCK_STREAM, 6, "", ("2001:db8::2", port, 0, 0)),
        (socket.AF_INET, socket.SOCK_STREAM, 6, "", ("192.0.2.7", port))])
    monkeypatch.setattr(quarto.socket, "socket", Recorder)
    sock = quarto._connect_v4_first(("archive.example", 80), 30)
    connects = [step for step in tried if step[0] == "connect"]
    assert connects[0][1] == socket.AF_INET and connects[0][2] == ("192.0.2.7", 80), "the IPv4 address is the first one tried"
    assert len(connects) == 1 and isinstance(sock, Recorder)
    assert ("timeout", socket.AF_INET, quarto.CONNECT_TIMEOUT) in tried, "each address gets the short connect wait"


@pytest.mark.skipif(sys.platform == "win32", reason="the full accept queue that fakes a dead address is the behaviour of Linux")
def test_a_dead_address_gives_way_to_the_next_one_in_seconds_not_in_minutes(monkeypatch):
    """A listening socket that never accepts, with its queue full: a further connection waits for ever (like the IPv6 address that did not answer). The fall-back takes about the
    connect wait, here made 1 second."""
    monkeypatch.setattr(quarto, "CONNECT_TIMEOUT", 1)
    dead = socket.socket()
    dead.bind(("127.0.0.1", 0))
    dead.listen(0)
    dead_port = dead.getsockname()[1]
    fillers = []
    for _ in range(8):                 # fill the queue; one of them hangs
        probe = socket.socket()
        probe.settimeout(0.3)
        try:
            probe.connect(("127.0.0.1", dead_port))
        except OSError:
            probe.close()
            break
        fillers.append(probe)
    else:
        pytest.fail("this system accepts every connection to a socket that never accepts: the fake of a dead address does not work here")
    live = socket.socket()
    live.bind(("127.0.0.1", 0))
    live.listen(5)
    live_port = live.getsockname()[1]
    monkeypatch.setattr(quarto.socket, "getaddrinfo", lambda host, port, family=0, kind=0: [
        (socket.AF_INET, socket.SOCK_STREAM, 6, "", ("127.0.0.1", dead_port)), (socket.AF_INET, socket.SOCK_STREAM, 6, "", ("127.0.0.1", live_port))])
    started = time.monotonic()
    sock = quarto._connect_v4_first(("name.example", 80), 30)
    elapsed = time.monotonic() - started
    try:
        assert sock.getpeername() == ("127.0.0.1", live_port), "the connection went to the address that answers"
        assert 0.5 < elapsed < 6, f"the dead address was waited for {elapsed:.1f} s"
    finally:
        sock.close()
        for item in [*fillers, live, dead]:
            item.close()


def test_when_no_address_answers_the_python_way_stops_with_the_last_reason(monkeypatch):
    monkeypatch.setattr(quarto.socket, "getaddrinfo", lambda *a, **k: [])
    with pytest.raises(OSError, match="no address was found"):
        quarto._connect_v4_first(("nowhere.example", 80), 30)


# ------------------------------------------------------------------ local servers: the time limit and the proxy

class _Serve:
    """A local HTTP server in a thread: `handler` is a request handler class."""

    def __init__(self, handler):
        self.server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
        self.port = self.server.server_address[1]
        threading.Thread(target=self.server.serve_forever, daemon=True).start()

    def close(self):
        self.server.shutdown()
        self.server.server_close()


def test_a_slow_download_is_stopped_by_the_one_time_limit_and_leaves_no_file(tmp_path, monkeypatch):
    class Slow(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            self.send_response(200)
            self.send_header("Content-Length", "100")
            self.end_headers()
            try:
                for _ in range(100):
                    self.wfile.write(b"x")
                    self.wfile.flush()
                    time.sleep(0.25)
            except OSError:
                pass

        def log_message(self, *a):
            pass

    serve = _Serve(Slow)
    monkeypatch.setattr(quarto, "TOTAL_TIMEOUT", 1)
    for name in ("HTTP_PROXY", "http_proxy", "HTTPS_PROXY", "https_proxy", "ALL_PROXY", "all_proxy"):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setenv("NO_PROXY", "127.0.0.1")
    try:
        started = time.monotonic()
        with pytest.raises(OSError, match="took longer"):
            quarto._http_get_to(f"http://127.0.0.1:{serve.port}/slow", tmp_path / "slow.bin", methods=[quarto._urllib_get])
        assert time.monotonic() - started < 6
    finally:
        serve.close()
    assert list(tmp_path.iterdir()) == []


def test_the_python_way_downloads_through_the_proxy_of_the_machine(tmp_path, monkeypatch):
    """The proxy variables of the computer are honoured: the request goes to the proxy, in the form a proxy expects (the whole address). A host in NO_PROXY goes straight."""
    seen = []

    class Proxy(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            seen.append(self.path)
            body = b"through the proxy"
            self.send_response(200)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *a):
            pass

    class Direct(Proxy):
        def do_GET(self):
            seen.append("direct " + self.path)
            body = b"direct"
            self.send_response(200)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

    proxy, direct = _Serve(Proxy), _Serve(Direct)
    try:
        for name in ("HTTP_PROXY", "http_proxy"):
            monkeypatch.setenv(name, f"http://127.0.0.1:{proxy.port}")
        monkeypatch.delenv("NO_PROXY", raising=False)
        monkeypatch.delenv("no_proxy", raising=False)
        quarto._http_get_to("http://files.example/archive.zip", tmp_path / "a.zip", methods=[quarto._urllib_get])
        assert (tmp_path / "a.zip").read_bytes() == b"through the proxy" and seen == ["http://files.example/archive.zip"]
        monkeypatch.setenv("NO_PROXY", "127.0.0.1")
        quarto._http_get_to(f"http://127.0.0.1:{direct.port}/b.zip", tmp_path / "b.zip", methods=[quarto._urllib_get])
        assert (tmp_path / "b.zip").read_bytes() == b"direct" and seen[-1] == "direct /b.zip"
    finally:
        proxy.close()
        direct.close()


# ------------------------------------------------------------------ one source for every file (D-1127)

def _pin_for(data: bytes):
    return {"version": "1", "url": "https://first.example/{file}", "linux": {"file": "q.tgz", "sha256": hashlib.sha256(data).hexdigest()}}


def test_no_pin_names_a_second_source_and_no_mirror_file_exists():
    assert not (ROOT / "release" / "mirror.toml").exists() and not (ROOT / "assets" / "scripts" / "upload_dependency_mirror.py").exists()
    for path in sorted((ROOT / "release").glob("*.toml")):
        assert not re.search(r"^\s*mirror\s*=", path.read_text(encoding="utf-8"), re.M), path.name
        assert "releases/download/deps-" not in path.read_text(encoding="utf-8"), path.name
    for name in ("quarto", "tinytex", "chromium"):
        assert "mirror" not in (ROOT / "release" / f"{name}_install.py").read_text(encoding="utf-8").lower().replace("mirrors.ctan", "")


def test_every_file_of_the_pins_has_exactly_one_source_at_its_original_site():
    pins = {name: quarto.load_pin(ROOT / "release" / f"{name}.toml") for name in ("quarto", "tinytex", "chromium")}
    rows = []
    for platform in ("linux", "windows"):
        rows.append(quarto.archive_for(pins["quarto"], platform))
        rows.append(tex.archive_for(pins["tinytex"], platform))
        rows.append(chromium.archive_for(pins["chromium"], platform))
    rows += tex.extra_packages(pins["tinytex"])
    assert len(rows) >= 3 * 2 + 11
    for row in rows:
        assert "sources" not in row and row["url"].startswith("https://") and "SPARMVET_VIZ" not in row["url"], row


def test_a_wrong_file_from_the_source_is_not_accepted_and_nothing_is_kept(tmp_path):
    with pytest.raises(quarto.QuartoError) as raised:
        quarto.fetch_archive(_pin_for(b"the pinned file"), "linux", tmp_path, lambda url, target: target.write_bytes(b"a proxy page"))
    assert "does not match the SHA-256" in str(raised.value) and list(tmp_path.iterdir()) == [], "nothing wrong is kept"


def test_when_the_source_fails_one_plain_message_names_the_file_the_address_and_the_ways_out(tmp_path):
    def download(url, target):
        raise OSError("timed out")

    with pytest.raises(quarto.QuartoError) as raised:
        quarto.fetch_archive(_pin_for(b"x"), "linux", tmp_path / "cache", download)
    text = str(raised.value)
    assert "q.tgz" in text and "https://first.example/q.tgz" in text and "timed out" in text and "original site" in text
    assert str(tmp_path / "cache") in text and "exactly this name" in text, "where to put the file by hand"
    assert "later" in text and "full zip" in text and "your system" in text and "quarto.toml" in text
    for word in ("second", "GitHub release", "SPARMVET_VIZ/releases", "mirror.toml", "another place"):
        assert word not in text, word


def test_a_file_put_by_hand_in_the_folder_is_used_when_its_hash_matches(tmp_path):
    data = b"fetched by a person on another computer"
    (tmp_path / "q.tgz").write_bytes(data)

    def download(url, target):
        pytest.fail("a file that is there and right is not downloaded")

    assert quarto.fetch_archive(_pin_for(data), "linux", tmp_path, download).read_bytes() == data


def test_a_damaged_file_in_the_folder_is_fetched_again(tmp_path):
    data = b"the real one"
    (tmp_path / "q.tgz").write_bytes(b"cut short")
    assert quarto.fetch_archive(_pin_for(data), "linux", tmp_path, lambda url, target: target.write_bytes(data)).read_bytes() == data


def test_the_tex_package_and_the_library_package_are_fetched_from_their_one_address(tmp_path):
    data = b"a tex package"
    package = {"name": "caption", "revision": 1, "sha512": hashlib.sha512(data).hexdigest(), "license": "x", "url": "https://ctan.example/caption.tar.xz"}
    asked = []

    def download(url, target):
        asked.append(url)
        target.write_bytes(data)

    assert tex.fetch_extra(package, tmp_path, download).read_bytes() == data and asked == ["https://ctan.example/caption.tar.xz"]
    deb_data = b"a deb"
    libs = {"base": "http://archive.example/ubuntu/", "package": [{"name": "libx", "file": "pool/x/libx_1_amd64.deb", "sha256": hashlib.sha256(deb_data).hexdigest(), "take": ["libx.so"]}]}
    asked.clear()

    def download_deb(url, target):
        asked.append(url)
        target.write_bytes(deb_data)

    with pytest.raises(chromium.ChromiumError, match="is not a .deb file"):         # the package is not a real .deb: the fetch worked, the unpack is what stops
        chromium.install_libs(tmp_path / "root", libs, tmp_path / "cache", download_deb)
    assert asked == ["http://archive.example/ubuntu/pool/x/libx_1_amd64.deb"]


# ------------------------------------------------------------------ no keyboard input, a time limit, in every step

def test_the_unpack_with_7_zip_has_no_keyboard_input_and_a_time_limit(tmp_path, monkeypatch):
    monkeypatch.setattr(tex, "sevenzip", lambda: "7z")
    seen = {}

    def run(command, **kwargs):
        seen.update(kwargs)
        return subprocess.CompletedProcess(command, 0, "", "")

    tex.extract_windows_archive(tmp_path / "a.exe", tmp_path / "w", run=run)
    assert seen["stdin"] is subprocess.DEVNULL and seen["timeout"] == quarto.STEP_TIMEOUT

    def stuck(command, **kwargs):
        raise subprocess.TimeoutExpired(command, kwargs["timeout"])

    with pytest.raises(tex.TinyTexError, match="was stopped after"):
        tex.extract_windows_archive(tmp_path / "a.exe", tmp_path / "w", run=stuck)


@pytest.mark.parametrize("module", ["quarto_install.py", "tinytex_install.py", "chromium_install.py"])
def test_every_program_the_install_modules_start_has_a_time_limit_and_no_keyboard(module):
    """A static check: a call of `subprocess.run` or `run` in these modules passes `timeout=` and `stdin=`. A step that waits for ever, or for a key, is what D-1119 forbids."""
    tree = ast.parse((ROOT / "release" / module).read_text(encoding="utf-8"))
    calls = [node for node in ast.walk(tree) if isinstance(node, ast.Call) and ((isinstance(node.func, ast.Attribute) and node.func.attr == "run") or (isinstance(node.func, ast.Name) and node.func.id == "run"))]
    assert calls, "the check found no call to look at"
    for node in calls:
        keywords = {k.arg for k in node.keywords}
        assert {"timeout", "stdin"} <= keywords, f"{module}:{node.lineno} starts a program with no time limit or with the keyboard open"


def test_one_deadline_per_file_is_shared_by_every_method(tmp_path, monkeypatch):
    """D-1119: the limit does not restart per method; a method that would start after it is not started and the message says the time ran out."""
    clock = [1000.0]
    monkeypatch.setattr(quarto.time, "monotonic", lambda: clock[0])
    monkeypatch.setattr(quarto, "TOTAL_TIMEOUT", 100)
    seen = []

    def slow_fail(url, part):
        seen.append(quarto._limit())
        clock[0] += 60
        raise OSError("dead")

    with pytest.raises(quarto.QuartoError) as caught:
        quarto.fetch_verified("https://a.invalid/x", tmp_path / "x.bin", lambda p: None, quarto.QuartoError, "X",
                              lambda url, part: quarto._http_get_to(url, part, methods=[slow_fail, slow_fail, slow_fail]))
    assert seen == [100, 40], "each step gets what is left, not a fresh limit"
    assert "time limit" in str(caught.value) and "ran out" in str(caught.value) and quarto._DEADLINE.get() is None
