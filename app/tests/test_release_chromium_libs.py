"""D-1112: the Linux zip bundles the system libraries its browser needs and a bare Linux lacks.

Headless and offline: packages are made here (a real `ar` archive with a real data.tar.xz). What needs the real thing (the Ubuntu archive, a bare container, Quarto drawing the diagram there) is
`assets/scripts/sandbox_linux.py` and the smoke tests of the release, which export the PDF and the Word file; one test here checks the real pin against the real archive when
SPARMVET_CHROMIUM_LIBS_ONLINE=1.

Run: PYTHONPATH=. ./.venv/bin/python -m pytest app/tests/test_release_chromium_libs.py -q
"""
from __future__ import annotations

import hashlib
import importlib.util
import io
import os
import stat
import subprocess
import sys
import tarfile
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


if str(ROOT / "release") not in sys.path:
    sys.path.insert(0, str(ROOT / "release"))
chromium = _load("chromium_install", ROOT / "release" / "chromium_install.py")
third_party = _load("third_party", ROOT / "release" / "third_party.py")
PIN = chromium.load_pin(ROOT / "release" / "chromium.toml")


def _deb(package: str, files: dict[str, bytes], links: dict[str, str] | None = None, compression: str = "xz") -> bytes:
    data = io.BytesIO()
    with tarfile.open(fileobj=data, mode=f"w:{compression}") as tar:
        for name, content in files.items():
            info = tarfile.TarInfo(name)
            info.size = len(content)
            tar.addfile(info, io.BytesIO(content))
        for name, target in (links or {}).items():
            info = tarfile.TarInfo(name)
            info.type = tarfile.SYMTYPE
            info.linkname = target
            tar.addfile(info)
    body = data.getvalue()

    def member(name: str, content: bytes) -> bytes:
        return name.ljust(16).encode() + b"0".ljust(12) + b"0".ljust(6) + b"0".ljust(6) + b"100644".ljust(8) + str(len(content)).ljust(10).encode() + b"`\n" + content + (b"\n" if len(content) % 2 else b"")

    return b"!<arch>\n" + member("debian-binary", b"2.0\n") + member("control.tar.xz", b"x") + member(f"data.tar.{compression}", body)


def _libs(deb: bytes, tmp_path: Path, **over) -> tuple[dict, Path]:
    cache = tmp_path / "cache"
    cache.mkdir(parents=True)
    path = cache / "libfoo1_1.0_amd64.deb"
    path.write_bytes(deb)
    package = {"name": "libfoo1", "version": "1.0", "file": "pool/main/libf/libfoo/libfoo1_1.0_amd64.deb", "sha256": hashlib.sha256(deb).hexdigest(), "take": ["libfoo.so.1"], **over}
    return {"distribution": "Test 1", "base": "http://example.invalid/", "glibc_minimum": "2.35", "folder": "lib", "package": [package]}, cache


FILES = {"./usr/lib/x86_64-linux-gnu/libfoo.so.1.2.3": b"ELF-foo", "./usr/share/doc/libfoo1/copyright": b"Copyright foo. License: MIT"}
LINKS = {"./usr/lib/x86_64-linux-gnu/libfoo.so.1": "libfoo.so.1.2.3"}


def test_the_pin_lists_the_packages_with_a_sha256_and_the_files_to_take():
    libs = chromium.libs_pin(PIN, "linux")
    assert libs and libs["package"] and chromium.libs_pin(PIN, "windows") is None
    names = {p["name"] for p in libs["package"]}
    assert {"libnss3", "libnspr4", "libx11-6", "libglib2.0-0", "libasound2", "libxkbcommon0"} <= names
    for package in libs["package"]:
        assert len(package["sha256"]) == 64 and package["take"] and package["file"].endswith(".deb") and package["version"], package["name"]
    nss = next(p for p in libs["package"] if p["name"] == "libnss3")
    assert {"libnss3.so", "libsoftokn3.so", "libfreebl3.so", "libnssckbi.so"} <= set(nss["take"]), "NSS opens its helper libraries by name at run time"


def test_a_package_is_checked_unpacked_and_its_link_followed_to_the_file_it_names(tmp_path):
    libs, cache = _libs(_deb("libfoo1", FILES, LINKS), tmp_path)
    root = tmp_path / "release"
    chromium.install_libs(root, libs, cache, download=lambda url, target: pytest.fail("the checked package in the cache is used, nothing is downloaded"))
    assert (root / "chromium" / "lib" / "libfoo.so.1").read_bytes() == b"ELF-foo", "the soname holds the content of the file the link named"
    assert not (root / "chromium" / "lib" / "libfoo.so.1.2.3").exists(), "the real file is not stored a second time"
    assert (root / "chromium" / "lib-licences" / "libfoo1.copyright").read_bytes().startswith(b"Copyright foo")
    assert os.access(root / "chromium" / "lib" / "libfoo.so.1", os.X_OK)


def test_a_package_with_another_hash_is_refused_and_removed(tmp_path):
    libs, cache = _libs(_deb("libfoo1", FILES, LINKS), tmp_path, sha256="0" * 64)
    asked = []

    def wrong(url, path):
        asked.append(url)
        path.write_bytes(b"not the package")
    with pytest.raises(chromium.ChromiumError, match="does not match the SHA-256"):
        chromium.install_libs(tmp_path / "release", libs, cache, wrong)
    assert not any(cache.iterdir()), "the wrong file is not kept"
    assert len(asked) == 1, "the file that was already there is downloaded again once, then the problem is told"


def test_a_package_that_was_cut_short_is_downloaded_again(tmp_path):
    deb = _deb("libfoo1", FILES, LINKS)
    libs, cache = _libs(deb, tmp_path)
    (cache / "libfoo1_1.0_amd64.deb").write_bytes(b"cut short")
    chromium.install_libs(tmp_path / "release", libs, cache, lambda url, path: path.write_bytes(deb))
    assert (tmp_path / "release" / "chromium" / "lib" / "libfoo.so.1.2.3").exists() or (tmp_path / "release" / "chromium" / "lib" / "libfoo.so.1").exists()


def test_a_missing_file_a_missing_copyright_and_a_server_that_does_not_answer_are_told_plainly(tmp_path):
    libs, cache = _libs(_deb("libfoo1", FILES, LINKS), tmp_path, take=["libbar.so.2"])
    with pytest.raises(chromium.ChromiumError, match="does not hold the file libbar.so.2"):
        chromium.install_libs(tmp_path / "r1", libs, cache)
    no_copyright = {k: v for k, v in FILES.items() if "copyright" not in k}
    libs, cache2 = _libs(_deb("libfoo1", no_copyright, LINKS), tmp_path / "second")
    with pytest.raises(chromium.ChromiumError, match="holds no copyright file"):
        chromium.install_libs(tmp_path / "r2", libs, cache2)
    libs, empty = _libs(_deb("libfoo1", FILES, LINKS), tmp_path / "third")
    (empty / "libfoo1_1.0_amd64.deb").unlink()

    def down(url, target):
        raise OSError("no route")

    with pytest.raises(chromium.ChromiumError, match=r"\(libfoo1\) could not be fetched: the file libfoo1_1.0_amd64.deb. Tried: http://example.invalid/pool/main/libf/libfoo/libfoo1_1.0_amd64.deb: no route"):
        chromium.install_libs(tmp_path / "r3", libs, empty, download=down)


def test_a_deb_in_gz_and_a_file_that_is_not_a_deb_are_handled(tmp_path):
    libs, cache = _libs(_deb("libfoo1", FILES, LINKS, compression="gz"), tmp_path)
    chromium.install_libs(tmp_path / "release", libs, cache)
    assert (tmp_path / "release" / "chromium" / "lib" / "libfoo.so.1").read_bytes() == b"ELF-foo"
    junk = tmp_path / "junk.deb"
    junk.write_bytes(b"not a deb at all")
    with pytest.raises(chromium.ChromiumError, match="not a .deb"):
        chromium.open_deb(junk)


def test_the_wrapper_uses_the_bundled_libraries_only_when_the_computer_lacks_one(tmp_path):
    """The program Quarto is told to start: it starts the real browser, with the libraries of this release on ITS library path when (and only when) ldd reports a missing one."""
    root = tmp_path / "release"
    folder = root / "chromium"
    (folder / "lib").mkdir(parents=True)
    libs, cache = _libs(_deb("libfoo1", FILES, LINKS), tmp_path)
    chromium.install_libs(root, libs, cache)
    wrapper = folder / chromium.WRAPPER
    assert wrapper.is_file() and os.access(wrapper, os.X_OK) and wrapper.read_text().startswith("#!/bin/sh")
    shell = tmp_path / "bin"
    shell.mkdir()
    (folder / "chrome-headless-shell").write_text('#!/bin/sh\necho "LD=${LD_LIBRARY_PATH:-unset}"\n')
    (folder / "chrome-headless-shell").chmod(0o755)

    def run(ldd_says_missing: bool) -> str:
        ldd = shell / "ldd"
        ldd.write_text("#!/bin/sh\n" + ('echo "libx.so.1 => not found"\n' if ldd_says_missing else 'echo "libc.so.6 => /lib/libc.so.6"\n'))
        ldd.chmod(0o755)
        env = {k: v for k, v in os.environ.items() if k != "LD_LIBRARY_PATH"} | {"PATH": f"{shell}:/usr/bin:/bin"}
        return subprocess.run([str(wrapper)], capture_output=True, text=True, env=env, timeout=30).stdout.strip()

    assert run(False) == "LD=unset", "a computer that has the libraries uses its own: nothing is put on the library path"
    assert run(True) == f"LD={folder / 'lib'}", "a computer that lacks one gets the bundle, for this program only"


def test_quarto_is_told_to_start_the_wrapper_when_there_is_one_and_the_browser_otherwise(tmp_path):
    root = tmp_path
    folder = root / "chromium"
    folder.mkdir()
    (folder / "chrome-headless-shell").write_text("x")
    env = {"PATH": "/usr/bin"}
    assert chromium.put_on_path(root, env) == folder / "chrome-headless-shell" and env["QUARTO_CHROMIUM"] == str(folder / "chrome-headless-shell")
    (folder / chromium.WRAPPER).write_text("#!/bin/sh\n")
    env = {"PATH": "/usr/bin"}
    chromium.put_on_path(root, env)
    assert env["QUARTO_CHROMIUM"] == str(folder / chromium.WRAPPER) and env["SPARMVET_CHROMIUM"] == str(folder / "chrome-headless-shell")


def test_the_start_text_counts_a_bundled_library_as_present(tmp_path):
    lib = tmp_path / "lib"
    lib.mkdir()
    seen = {}

    def fake(cmd, **kw):
        seen["env"] = kw.get("env")
        return subprocess.CompletedProcess(cmd, 0, "\tlibx.so.1 => not found\n\tlibc.so.6 => /lib/libc.so.6\n", "")

    assert chromium.library_problems(Path("/x/chrome"), fake) == ["libx.so.1"] and seen["env"] is None
    assert chromium.library_problems(Path("/x/chrome"), fake, bundled=lib) == ["libx.so.1"]
    assert seen["env"]["LD_LIBRARY_PATH"].startswith(str(lib)), "the check runs with the bundle on the path, as the wrapper does"


def test_the_record_lists_every_package_with_its_hash_and_the_licences_ship(tmp_path):
    root = tmp_path / "release"
    libs, cache = _libs(_deb("libfoo1", FILES, LINKS), tmp_path)
    chromium.install_libs(root, libs, cache)
    pin = {"version": "1", "channel": "Stable", "date": "d", "source": "s {version}", "libs": libs,
           "linux": {"file": "f.zip", "dir": "d", "top": "t", "program": "p", "sha256": "a" * 64, "md5": "b" * 32}, "url": "http://x/{version}/{dir}/{file}"}
    (root / "chromium" / "chrome-headless-shell").write_text("x")
    record = chromium.write_record(root, pin, "linux").read_text()
    assert "libfoo1 1.0 sha256 " + libs["package"][0]["sha256"] in record and "libfoo.so.1" in record and "Test 1" in record
    dest = tmp_path / "licences"
    texts = ROOT / "release" / "third_party" / "texts"
    (root / "chromium" / "LICENSE.headless_shell").write_bytes((texts / "chromium-158.0.8127.107-LICENSE.headless_shell-linux.txt").read_bytes())
    written = third_party.write_chromium(dest, root / "chromium", texts, "158.0.8127.107", ["linux"])
    assert (dest / "chromium" / "libs" / "libfoo1.copyright").read_bytes().startswith(b"Copyright foo") and "libs/" in written
    assert "libfoo1" in (dest / "chromium" / "chromium-components.txt").read_text()


@pytest.mark.skipif(os.environ.get("SPARMVET_CHROMIUM_LIBS_ONLINE") != "1", reason="needs the Ubuntu archive (set SPARMVET_CHROMIUM_LIBS_ONLINE=1)")
def test_every_pinned_package_downloads_with_its_pinned_hash_and_holds_what_is_taken(tmp_path):
    root = tmp_path / "release"
    libs = chromium.libs_pin(PIN, "linux")
    chromium.install_libs(root, libs, tmp_path / "cache")
    for package in libs["package"]:
        for name in package["take"]:
            assert (root / "chromium" / "lib" / name).stat().st_size > 0, name
        assert (root / "chromium" / "lib-licences" / f"{package['name']}.copyright").stat().st_size > 100
