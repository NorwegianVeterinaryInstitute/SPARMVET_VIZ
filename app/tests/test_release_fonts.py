"""D-1123: the Linux release bundles one free font family (DejaVu Sans) so that the diagrams of the PDF and Word reports have their text on a bare Linux.

Headless and offline, except one test that needs a real browser: set SPARMVET_CHROMIUM_ROOT to a release folder (or a folder made by chromium_install.install) that holds `chromium/`
with its fonts; it draws a line of text with the browser under a font environment of a bare computer and counts the dark pixels (without the bundled font there are none).

Run: PYTHONPATH=. ./.venv/bin/python -m pytest app/tests/test_release_fonts.py -q
"""
from __future__ import annotations

import hashlib
import importlib.util
import io
import os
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
TEXTS = ROOT / "release" / "third_party" / "texts"


def _font_archive(tmp_path: Path, fonts: dict, license_text: bytes = b"LICENSE TEXT", authors: bytes = b"AUTHORS TEXT") -> Path:
    path = tmp_path / "src" / fonts["file"]
    path.parent.mkdir(parents=True)
    with tarfile.open(path, "w:bz2") as tar:
        for name, content in {**{f: b"FONT-" + f.encode() for f in fonts["files"]}, "LICENSE": license_text, "AUTHORS": authors}.items():
            info = tarfile.TarInfo(f"{fonts['top']}/{name}")
            info.size = len(content)
            tar.addfile(info, io.BytesIO(content))
    return path


def _pin_for(archive: Path) -> dict:
    return {**PIN["fonts"], "sha256": hashlib.sha256(archive.read_bytes()).hexdigest()}


def _offline(archive: Path):
    def download(url: str, target: Path) -> None:
        target.write_bytes(archive.read_bytes())
    return download


def test_the_pin_names_dejavu_with_a_hash_a_licence_and_the_files():
    fonts = chromium.fonts_pin(PIN, "linux")
    assert fonts and chromium.fonts_pin(PIN, "windows") is None
    assert fonts["name"] == "DejaVu Sans" and fonts["version"] == "2.37"
    assert len(fonts["sha256"]) == 64 and fonts["url"].startswith("https://github.com/dejavu-fonts/dejavu-fonts/")
    assert fonts["mirror"] == fonts["file"] and "LICENSE" in fonts["notices"] and "AUTHORS" in fonts["notices"]
    assert all(f.endswith(".ttf") for f in fonts["files"])


def test_install_puts_the_files_unchanged_with_their_notices_and_a_private_config(tmp_path):
    archive = _font_archive(tmp_path, PIN["fonts"])
    fonts = _pin_for(archive)
    (tmp_path / "root" / "chromium").mkdir(parents=True)
    names = chromium.install_fonts(tmp_path / "root", fonts, tmp_path / "cache", _offline(archive))
    folder = tmp_path / "root" / "chromium" / "fonts"
    assert names == ["DejaVuSans.ttf", "DejaVuSans-Bold.ttf"]
    assert (folder / "DejaVuSans.ttf").read_bytes() == b"FONT-ttf/DejaVuSans.ttf"
    assert (folder / "LICENSE").read_bytes() == b"LICENSE TEXT" and (folder / "AUTHORS").read_bytes() == b"AUTHORS TEXT"
    conf = (tmp_path / "root" / "chromium" / "fonts.conf").read_text(encoding="utf-8")
    assert 'prefix="relative">fonts<' in conf and "DejaVu Sans" in conf
    assert "FONTCONFIG_FILE" in (tmp_path / "root" / "chromium" / chromium.WRAPPER).read_text(encoding="utf-8")


def test_a_font_archive_with_another_hash_is_removed_and_nothing_is_installed(tmp_path):
    archive = _font_archive(tmp_path, PIN["fonts"])
    (tmp_path / "root" / "chromium").mkdir(parents=True)
    with pytest.raises(chromium.ChromiumError) as error:
        chromium.install_fonts(tmp_path / "root", {**PIN["fonts"], "sha256": "0" * 64}, tmp_path / "cache", _offline(archive))
    assert "does not match" in str(error.value) or "SHA-256" in str(error.value)
    assert not (tmp_path / "cache" / PIN["fonts"]["file"]).exists()
    assert not (tmp_path / "root" / "chromium" / "fonts.conf").exists()


def test_an_archive_without_a_pinned_file_is_refused(tmp_path):
    fonts = {**PIN["fonts"], "files": ["ttf/DejaVuSans.ttf", "ttf/NotThere.ttf"]}
    archive = _font_archive(tmp_path, PIN["fonts"])
    (tmp_path / "root" / "chromium").mkdir(parents=True)
    with pytest.raises(chromium.ChromiumError, match="NotThere"):
        chromium.install_fonts(tmp_path / "root", {**fonts, "sha256": hashlib.sha256(archive.read_bytes()).hexdigest()}, tmp_path / "cache", _offline(archive))


@pytest.mark.skipif(os.name == "nt", reason="the wrapper is a POSIX sh script (Linux)")
def test_the_wrapper_points_the_browser_at_the_private_config_and_only_when_it_is_there(tmp_path):
    folder = tmp_path / "chromium"
    folder.mkdir()
    (folder / "chrome-headless-shell").write_text('#!/bin/sh\necho "FC=$FONTCONFIG_FILE"\n', encoding="utf-8")
    (folder / "chrome-headless-shell").chmod(0o755)
    chromium.write_wrapper(tmp_path)
    clean = {"PATH": "/usr/bin:/bin"}
    without = subprocess.run([str(folder / chromium.WRAPPER)], capture_output=True, text=True, env=clean).stdout
    assert without.strip() == "FC="
    (folder / "fonts.conf").write_text("<fontconfig/>", encoding="utf-8")
    with_conf = subprocess.run([str(folder / chromium.WRAPPER)], capture_output=True, text=True, env=clean).stdout
    assert with_conf.strip() == f"FC={folder / 'fonts.conf'}"


def test_the_record_names_the_font_and_windows_gets_none(tmp_path):
    archive = _font_archive(tmp_path, PIN["fonts"])
    root = tmp_path / "root"
    (root / "chromium" / "fonts").mkdir(parents=True)
    assert any("DejaVu Sans 2.37" in line for line in chromium.fonts_lines(root, PIN, "linux"))
    assert chromium.fonts_lines(root, PIN, "windows") == []
    assert archive.exists()


def test_the_licence_of_the_font_is_kept_listed_and_shipped(tmp_path):
    kept = (TEXTS / "dejavu-fonts-2.37-LICENSE.txt").read_text(encoding="utf-8")
    assert "Bitstream Vera Fonts Copyright" in kept and "included in all copies" in kept
    assert "Tavmjong Bah" in kept
    assert (TEXTS / "dejavu-fonts-2.37-AUTHORS.txt").stat().st_size > 500
    import tomllib
    components = tomllib.loads((ROOT / "release" / "third_party" / "components.toml").read_text(encoding="utf-8"))["component"]
    entry = next(c for c in components if c["id"] == "dejavu-fonts")
    assert entry["licence"] and entry["version"] == "2.37" and set(entry["texts"]) == {"dejavu-fonts-2.37-LICENSE.txt", "dejavu-fonts-2.37-AUTHORS.txt"}
    # the build writes them into THIRD_PARTY_LICENSES/chromium/fonts and stops when the shipped text is not the kept one
    stage = tmp_path / "chromium"
    (stage / "fonts").mkdir(parents=True)
    (stage / "LICENSE.headless_shell").write_bytes((TEXTS / f"chromium-{PIN['version']}-LICENSE.headless_shell-linux.txt").read_bytes())
    for notice, name in (("LICENSE", "dejavu-fonts-2.37-LICENSE.txt"), ("AUTHORS", "dejavu-fonts-2.37-AUTHORS.txt")):
        (stage / "fonts" / notice).write_bytes((TEXTS / name).read_bytes())
    dest = tmp_path / "out"
    written = third_party.write_chromium(dest, stage, TEXTS, PIN["version"], ["linux"])
    assert "fonts/" in written and (dest / "chromium" / "fonts" / "LICENSE.txt").read_bytes() == (TEXTS / "dejavu-fonts-2.37-LICENSE.txt").read_bytes()
    (stage / "fonts" / "LICENSE").write_text("changed", encoding="utf-8")
    with pytest.raises(third_party.ThirdPartyError, match="differs"):
        third_party.write_chromium(tmp_path / "out2", stage, TEXTS, PIN["version"], ["linux"])


def test_the_mirror_upload_lists_the_font_archive():
    spec = importlib.util.spec_from_file_location("upload_mirror", ROOT / "assets" / "scripts" / "upload_dependency_mirror.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules["upload_mirror"] = module
    spec.loader.exec_module(module)
    assert PIN["fonts"]["mirror"] in [name for name, _, _ in module.wanted_files()]


def _dark_pixels(browser_folder: Path, tmp_path: Path, font_config_text: str) -> int:
    """Draw one line of text in the generic sans-serif with the real browser under a font environment made of `font_config_text`; the number of dark pixels."""
    from PIL import Image
    page = tmp_path / "t.html"
    page.write_text('<html><body style="margin:0;background:#fff"><p style="font:40px sans-serif;color:#000">Hello QA canaries</p></body></html>', encoding="utf-8")
    conf = browser_folder / "fonts-test.conf"
    conf.write_text(font_config_text, encoding="utf-8")
    shot = tmp_path / "shot.png"
    env = {"PATH": "/usr/bin:/bin", "HOME": str(tmp_path), "FONTCONFIG_FILE": str(conf), "LD_LIBRARY_PATH": str(browser_folder / "lib")}
    try:
        subprocess.run([str(browser_folder / "chrome-headless-shell"), "--headless", "--no-sandbox", "--disable-gpu", f"--screenshot={shot}", "--window-size=600,100", page.as_uri()],
                       env=env, capture_output=True, timeout=120, check=False)
        image = Image.open(shot).convert("L")
    finally:
        conf.unlink(missing_ok=True)
    return sum(1 for value in image.tobytes() if value < 128)


@pytest.mark.skipif(not os.environ.get("SPARMVET_CHROMIUM_ROOT"), reason="needs a real browser folder: set SPARMVET_CHROMIUM_ROOT to a folder that holds chromium/ (Linux)")
def test_the_real_browser_draws_text_with_the_bundled_font_and_none_without_it(tmp_path):
    folder = Path(os.environ["SPARMVET_CHROMIUM_ROOT"]) / "chromium"
    bare = '<?xml version="1.0"?><!DOCTYPE fontconfig SYSTEM "urn:fontconfig:fonts.dtd"><fontconfig></fontconfig>'
    assert _dark_pixels(folder, tmp_path, bare) == 0, "a font environment with no font must draw no text: the check is sound"
    private = (folder / "fonts.conf").read_text(encoding="utf-8")
    private = "\n".join(line for line in private.splitlines() if "include" not in line)       # no font of the computer: only the bundled one
    assert _dark_pixels(folder, tmp_path, private) > 500
