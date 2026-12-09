"""The headless browser of the release (D-1106), the licence checks of what ships (D-1107) and the fixes found by the sandbox install tests (D-1108).

Headless and offline. What needs the real thing (a real archive, an image, a browser) is `assets/scripts/smoke_portable_release.py`, `smoke_release_image.py` and one test here
that uses the real Linux archive when a folder that holds it is named in SPARMVET_CHROMIUM_CACHE (the build's `_downloads` folder); it is skipped otherwise.

Run: PYTHONPATH=. ./.venv/bin/python -m pytest app/tests/test_release_chromium.py -q
"""
from __future__ import annotations

import hashlib
import importlib.util
import io
import os
import re
import stat
import subprocess
import sys
import zipfile
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[2]


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


build = _load("build_portable_release", ROOT / "assets" / "scripts" / "build_portable_release.py")
chromium = sys.modules["chromium_install"]
third_party = sys.modules["third_party"]
launch = _load("launch", ROOT / "release" / "launch.py")
smoke = _load("smoke_portable_release", ROOT / "assets" / "scripts" / "smoke_portable_release.py")
PIN = ROOT / "release" / "chromium.toml"


@pytest.fixture(scope="module")
def pin():
    return chromium.load_pin(PIN)


def _zip_with(top: str, program: str, extra=None) -> bytes:
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as archive:
        archive.writestr(f"{top}/{program}", "#!/bin/sh\necho browser\n")
        archive.writestr(f"{top}/LICENSE.headless_shell", "licence text")
        for name, text in (extra or {}).items():
            archive.writestr(name, text)
    return buffer.getvalue()


def _entry(data: bytes, top="chrome-headless-shell-linux64", program="chrome-headless-shell"):
    return {"file": "x.zip", "sha256": hashlib.sha256(data).hexdigest(), "md5": hashlib.md5(data).hexdigest(), "top": top, "program": program}


# ---- the pin ---------------------------------------------------------------------------------------------------------------------------------------------------

def test_the_pin_names_both_platforms_with_both_hashes_and_the_official_address(pin):
    for platform in ("linux", "windows"):
        entry = chromium.archive_for(pin, platform)
        assert re.fullmatch(r"[0-9a-f]{64}", entry["sha256"]) and re.fullmatch(r"[0-9a-f]{32}", entry["md5"])
        assert entry["url"].startswith("https://storage.googleapis.com/chrome-for-testing-public/" + pin["version"] + "/")
        assert entry["file"] in entry["url"] and entry["program"].startswith("chrome-headless-shell")


def test_a_pin_with_a_missing_field_is_refused(pin):
    for missing in ("sha256", "md5", "program", "top"):
        broken = {**pin, "linux": {k: v for k, v in pin["linux"].items() if k != missing}}
        with pytest.raises(chromium.ChromiumError, match="pins no Chromium archive"):
            chromium.archive_for(broken, "linux")
    with pytest.raises(chromium.ChromiumError):
        chromium.platform_name("macos")


def test_the_pin_is_in_every_flavour_next_to_launch_py():
    profile = build.load_profile()
    destinations = {(entry["dest"], tuple([entry["flavour"]] if isinstance(entry.get("flavour"), str) else entry.get("flavour", ()))) for entry in profile["file"]}
    assert ("chromium_install.py", ()) in destinations and ("chromium.toml", ()) in destinations, "no flavour key = every flavour"


# ---- download and unpack ---------------------------------------------------------------------------------------------------------------------------------------

def test_a_download_with_another_hash_is_removed_and_says_so(tmp_path):
    data = _zip_with("t", "p")
    entry = _entry(data)
    for field in ("sha256", "md5"):
        target = tmp_path / f"{field}.zip"
        target.write_bytes(data)
        bad = {**entry, field: "0" * len(entry[field])}
        with pytest.raises(chromium.ChromiumError, match="does not match the hashes pinned"):
            chromium.verify(target, bad)
        assert not target.exists(), "a bad file is never reused"


def test_a_matching_download_is_kept_and_a_cached_file_is_checked_too(pin, tmp_path):
    data = _zip_with("t", "p")
    entry = _entry(data)
    target = tmp_path / "ok.zip"
    target.write_bytes(data)
    chromium.verify(target, entry)
    assert target.exists()
    fake_pin = {**pin, "linux": {**pin["linux"], "file": "cached.zip", "sha256": "1" * 64}}
    (tmp_path / "cached.zip").write_bytes(b"not the pinned file")
    asked = []

    def wrong(url, path):
        asked.append(url)
        path.write_bytes(b"still not the pinned file")
    with pytest.raises(chromium.ChromiumError):
        chromium.fetch_archive(fake_pin, "linux", tmp_path, download=wrong)
    assert len(asked) == 2, "a cached file that does not match is downloaded again from each of the two sources once, then the problem is told (D-1119)"
    good = _zip_with("t", "p")
    (tmp_path / "cached.zip").write_bytes(b"cut short")
    entry = _entry(good)
    mended = {**pin, "linux": {**pin["linux"], "file": "cached.zip", "sha256": entry["sha256"], "md5": entry["md5"]}}
    assert chromium.fetch_archive(mended, "linux", tmp_path, download=lambda url, path: path.write_bytes(good)).read_bytes() == good


def test_a_server_that_cannot_be_reached_is_told_plainly(pin, tmp_path):
    def refuse(url, path):
        raise OSError("no route")
    with pytest.raises(chromium.ChromiumError, match="check the internet connection"):
        chromium.fetch_archive(pin, "linux", tmp_path, download=refuse)


def test_unpack_drops_the_top_folder_and_makes_the_program_executable(tmp_path):
    data = _zip_with("chrome-headless-shell-linux64", "chrome-headless-shell")
    archive = tmp_path / "a.zip"
    archive.write_bytes(data)
    chromium.unpack(archive, tmp_path / "chromium", _entry(data))
    program = tmp_path / "chromium" / "chrome-headless-shell"
    assert program.is_file() and os.access(program, os.X_OK) and (tmp_path / "chromium" / "LICENSE.headless_shell").is_file()
    assert chromium.browser_program(tmp_path) == program


def test_an_archive_without_the_program_or_with_an_unsafe_path_is_refused(tmp_path):
    data = _zip_with("other-top", "chrome-headless-shell")
    archive = tmp_path / "a.zip"
    archive.write_bytes(data)
    with pytest.raises(chromium.ChromiumError, match="not the archive that chromium.toml describes"):
        chromium.unpack(archive, tmp_path / "c1", _entry(data))
    evil = _zip_with("chrome-headless-shell-linux64", "chrome-headless-shell", {"chrome-headless-shell-linux64/../../escape.txt": "x"})
    archive.write_bytes(evil)
    with pytest.raises(chromium.ChromiumError, match="unsafe path"):
        chromium.unpack(archive, tmp_path / "c2", _entry(evil))
    assert not (tmp_path.parent / "escape.txt").exists()


def test_install_writes_the_record_and_removes_its_download(pin, tmp_path):
    data = _zip_with("chrome-headless-shell-linux64", "chrome-headless-shell")
    fake = {**pin, "linux": {**pin["linux"], "sha256": hashlib.sha256(data).hexdigest(), "md5": hashlib.md5(data).hexdigest()}}
    pin_file = tmp_path / "chromium.toml"
    lines = ["version = %r" % fake["version"], "channel = %r" % fake["channel"], "date = %r" % fake["date"], "url = %r" % fake["url"], "source = %r" % fake["source"], "[linux]"]
    lines += [f"{k} = {v!r}" for k, v in fake["linux"].items()]
    pin_file.write_text("\n".join(lines).replace("'", '"'), encoding="utf-8")
    root = tmp_path / "release"
    root.mkdir()
    program = chromium.install(root, "linux", pin_file=pin_file, download=lambda url, path: path.write_bytes(data))
    assert program == root / "chromium" / "chrome-headless-shell"
    record = (root / "chromium" / "ARCHIVE.txt").read_text(encoding="utf-8")
    assert fake["linux"]["sha256"] in record and fake["version"] in record and "LICENSE.headless_shell" in record
    assert not (root / "_chromium_download").exists()


# ---- how the app is told ---------------------------------------------------------------------------------------------------------------------------------------

def test_quarto_is_given_the_browser_of_the_release_and_a_variable_of_the_computer_never_survives(tmp_path):
    (tmp_path / "chromium").mkdir()
    program = tmp_path / "chromium" / "chrome-headless-shell"
    program.write_text("x")
    env = {"QUARTO_CHROMIUM": "/usr/bin/google-chrome", "PATH": "/usr/bin"}
    assert chromium.put_on_path(tmp_path, env) == program
    assert env["QUARTO_CHROMIUM"] == str(program) and env["SPARMVET_CHROMIUM"] == str(program)
    empty = tmp_path / "empty"
    empty.mkdir()
    env = {"QUARTO_CHROMIUM": "/usr/bin/google-chrome", "SPARMVET_CHROMIUM": "/x"}
    assert chromium.put_on_path(empty, env) is None
    assert "QUARTO_CHROMIUM" not in env and "SPARMVET_CHROMIUM" not in env, "a browser variable of the computer must not reach Quarto"


@pytest.fixture(autouse=True)
def keep_the_environment(monkeypatch):
    """prepare() and main() write to os.environ and sys.path, as a start does: whatever they set is undone after each test."""
    for name in ("QUARTO_CHROMIUM", "SPARMVET_CHROMIUM", "PYTHONPATH", "PYTHONNOUSERSITE", "SPARMVET_DEPLOYMENT", "PATH", "SPARMVET_TINYTEX", "OSFONTDIR", "TEXMFVAR"):
        monkeypatch.setenv(name, os.environ.get(name, ""))
        if name not in os.environ or not os.environ[name]:
            pass
    monkeypatch.setattr(sys, "path", list(sys.path))
    monkeypatch.chdir(os.getcwd())


def test_without_the_browser_folder_the_start_text_says_so(tmp_path):
    line = chromium.prepare(tmp_path)
    assert line and "PDF and Word reports" in line and "HTML form still can" in line


def test_a_failed_first_start_fetch_is_one_plain_line(tmp_path, monkeypatch):
    monkeypatch.setattr(chromium, "install", lambda root, platform=None: (_ for _ in ()).throw(chromium.ChromiumError("no internet")))
    line = chromium.prepare(tmp_path, fetch=True)
    assert line.startswith("The headless browser is not installed: no internet")


def test_missing_system_libraries_are_named_in_the_start_text(tmp_path, monkeypatch):
    (tmp_path / "chromium").mkdir()
    (tmp_path / "chromium" / "chrome-headless-shell").write_text("x")
    monkeypatch.setattr(chromium, "library_problems", lambda program, run=subprocess.run, bundled=None: ["libnss3.so", "libgbm.so.1"])
    line = chromium.prepare(tmp_path)
    assert "cannot start here" in line and "libnss3.so" in line and "apt install" in line and "HTML form is not affected" in line
    monkeypatch.setattr(chromium, "library_problems", lambda program, run=subprocess.run, bundled=None: [])
    assert chromium.prepare(tmp_path) is None


def test_library_problems_reads_ldd_and_is_silent_when_nothing_is_missing():
    class Result:
        stdout = "\tlinux-vdso.so.1 (0x1)\n\tlibnss3.so => not found\n\tlibc.so.6 => /lib/libc.so.6 (0x2)\n\tlibgbm.so.1 => not found\n"
    class Fine:
        stdout = "\tlibc.so.6 => /lib/libc.so.6 (0x2)\n"
    if os.name == "nt" or not chromium.shutil.which("ldd"):
        pytest.skip("ldd is not on this computer")
    assert chromium.library_problems(Path("x"), run=lambda *a, **k: Result()) == ["libnss3.so", "libgbm.so.1"]
    assert chromium.library_problems(Path("x"), run=lambda *a, **k: Fine()) == []


def test_launch_starts_the_browser_preparation_and_has_the_fetch_option(tmp_path):
    assert launch.parse_args(["--fetch-chromium"]).fetch_chromium is True and launch.parse_args([]).fetch_chromium is False
    source = (ROOT / "release" / "launch.py").read_text(encoding="utf-8")
    assert "chromium_install.prepare(HERE, fetch=args.fetch_chromium)" in source and "chromium_warning" in source
    for script in ("start-uv.sh", "start-uv.bat"):
        assert "--fetch-chromium" in (ROOT / "release" / script).read_text(encoding="utf-8")
    assert "--fetch-chromium" in smoke.start_command(tmp_path, 8000), "the smoke test of the uv way starts the way start-uv does: without the option the browser would never be fetched"



def test_the_isolation_report_names_the_browser_variables():
    source = (ROOT / "release" / "isolation_report.py").read_text(encoding="utf-8")
    assert '"QUARTO_CHROMIUM"' in source and '"CHROME_PATH"' in source


def test_the_smoke_judge_wants_the_browser_of_the_release_and_nothing_of_the_computer():
    locked = {f"lib{i}": f"1.{i}" for i in range(40)}
    base = {"executable": "/r/python/bin/python3", "prefix": "/r/python", "base_prefix": "/r/python", "flags": {"isolated": 1, "no_user_site": 1, "ignore_environment": 1, "utf8_mode": 1},
            "pythonpath_env": "/r", "sys_path": ["/r"], "modules": {"app": {"file": "/r/app/__init__.py"}}, "distributions": locked, "quarto": "/r/quarto/bin/quarto",
            "lualatex": "/r/tinytex/bin/x/lualatex", "tex_environment": {"SPARMVET_TINYTEX": "/r/tinytex"}}
    good = {**base, "chromium": {"QUARTO_CHROMIUM": "/r/chromium/chrome-headless-shell", "SPARMVET_CHROMIUM": "/r/chromium/chrome-headless-shell", "CHROME_PATH": None, "PUPPETEER_EXECUTABLE_PATH": None}}
    assert smoke.isolation_problems(good, ["/r"], locked) == []
    unset = {**base, "chromium": {"QUARTO_CHROMIUM": None}}
    assert any("QUARTO_CHROMIUM is not set" in p for p in smoke.isolation_problems(unset, ["/r"], locked))
    outside = {**base, "chromium": {"QUARTO_CHROMIUM": "/usr/bin/google-chrome"}}
    assert any("not the one of the release" in p and "browser" in p for p in smoke.isolation_problems(outside, ["/r"], locked))
    leaked = {**good, "chromium": {**good["chromium"], "CHROME_PATH": "/opt/chrome"}}
    assert any("CHROME_PATH" in p for p in smoke.isolation_problems(leaked, ["/r"], locked))


# ---- the Word and PDF checks of the smoke tests ----------------------------------------------------------------------------------------------------------------

def _docx(pictures: int) -> bytes:
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as archive:
        archive.writestr("word/document.xml", "<w/>")
        for i in range(pictures):
            archive.writestr(f"word/media/image{i}.png", b"x")
    return buffer.getvalue()


QMD = "# Report\n\n![a](_render/a.png){#fig-a}\n\n![b](_render/b.png){#fig-b}\n\n```{mermaid}\nflowchart LR\n  A --> B\n```\n"


def test_the_word_check_wants_one_picture_for_each_figure_plus_the_diagram():
    assert smoke.docx_diagram_problem(_docx(3), QMD) is None
    assert "Data Lineage diagram is missing" in smoke.docx_diagram_problem(_docx(2), QMD)
    assert smoke.docx_diagram_problem(_docx(4), QMD) is not None


def test_the_smoke_refuses_a_report_that_has_no_diagram_block():
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as archive:
        archive.writestr("b/report.qmd", "# no diagram here")
    with pytest.raises(smoke.SmokeError, match="no mermaid diagram"):
        smoke.check_lineage_block(zipfile.ZipFile(io.BytesIO(buffer.getvalue())))
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as archive:
        archive.writestr("b/report.qmd", QMD)
    smoke.check_lineage_block(zipfile.ZipFile(io.BytesIO(buffer.getvalue())))


def test_the_smoke_exports_html_pdf_and_word():
    source = (ROOT / "assets" / "scripts" / "smoke_portable_release.py").read_text(encoding="utf-8")
    assert 'formats: Iterable[str] = ("html", "pdf", "docx")' in source and "docx_diagram_problem" in source


# ---- the Dockerfile --------------------------------------------------------------------------------------------------------------------------------------------

def test_the_image_installs_the_libraries_and_a_font_the_browser_needs_at_build_time_only():
    code = "\n".join(line for line in (ROOT / "assets" / "containers" / "Dockerfile").read_text(encoding="utf-8").splitlines() if not line.lstrip().startswith("#"))
    run = re.search(r"RUN apt-get update.*?rm -rf /var/lib/apt/lists/\*", code, re.S)
    assert run, "one RUN installs the libraries and removes the package lists"
    for package in ("libnss3", "libnspr4", "libgbm1", "libxkbcommon0", "libasound2t64", "libatk-bridge2.0-0t64", "fonts-liberation"):
        assert package in run.group(0), package
    assert "--no-install-recommends" in run.group(0) and code.count("apt-get install") == 1
    assert code.index("apt-get") < code.index("USER 10001"), "installed as root, before the user is set"


# ---- licences (D-1107) -----------------------------------------------------------------------------------------------------------------------------------------

def _chromium_licence_text():
    return "\n".join(["-" * 20, "ffmpeg", "-" * 20, "Most files in FFmpeg are under the GNU Lesser General Public License version 2.1", "",
                      "-" * 20, "symphonia-core", "-" * 20, "Mozilla Public License Version 2.0", "",
                      "-" * 20, "zlib-thing", "-" * 20, "Permission is hereby granted, free of charge, to any person", ""])


def test_the_components_of_the_chromium_licence_file_are_read_with_their_licence_words():
    found = dict(third_party.chromium_components(_chromium_licence_text()))
    assert found["ffmpeg"] == ["LGPL"] and found["symphonia-core"] == ["MPL-2.0"] and found["zlib-thing"] == ["MIT"]
    real = third_party.chromium_components((ROOT / "release" / "third_party" / "texts" / "chromium-158.0.8127.107-LICENSE.headless_shell-linux.txt").read_text(encoding="utf-8", errors="replace"))
    names = {n for n, _ in real}
    assert len(real) > 300 and {"ffmpeg", "icu"} <= names, "the real file lists its 316 components"


def test_chromium_licences_are_written_with_the_copyleft_components_first_and_a_changed_file_stops_the_build(tmp_path):
    texts = tmp_path / "texts"
    texts.mkdir()
    kept = texts / "chromium-1.0-LICENSE.headless_shell-linux.txt"
    kept.write_text(_chromium_licence_text(), encoding="utf-8")
    folder = tmp_path / "chromium"
    folder.mkdir()
    (folder / "LICENSE.headless_shell").write_text(_chromium_licence_text(), encoding="utf-8")
    (folder / "ARCHIVE.txt").write_text("archive", encoding="utf-8")
    dest = tmp_path / "out"
    dest.mkdir()
    written = third_party.write_chromium(dest, folder, texts, "1.0", ["linux"])
    assert {"LICENSE.headless_shell.linux.txt", "ARCHIVE.txt", "chromium-components.txt"} <= set(written)
    listing = (dest / "chromium" / "chromium-components.txt").read_text(encoding="utf-8")
    assert listing.index("ffmpeg: LGPL") < listing.index("zlib-thing: MIT") and "2 whose text mentions" in listing
    (folder / "LICENSE.headless_shell").write_text("another file", encoding="utf-8")
    with pytest.raises(third_party.ThirdPartyError, match="differs from the text kept"):
        third_party.write_chromium(dest, folder, texts, "1.0", ["linux"])
    with pytest.raises(third_party.ThirdPartyError, match="is not kept"):
        third_party.write_chromium(dest, None, texts, "1.0", ["windows"])


def test_the_kept_texts_are_the_files_of_both_archives_when_the_archives_are_at_hand():
    cache = os.environ.get("SPARMVET_CHROMIUM_CACHE")
    if not cache:
        pytest.skip("SPARMVET_CHROMIUM_CACHE (the folder with the downloaded archives) is not set")
    pin = chromium.load_pin(PIN)
    for platform in ("linux", "windows"):
        entry = chromium.archive_for(pin, platform)
        archive = Path(cache) / entry["file"]
        if not archive.is_file():
            pytest.skip(f"{archive} is not there")
        chromium.verify(archive, entry)
        with zipfile.ZipFile(archive) as bundle:
            shipped = bundle.read(f"{entry['top']}/LICENSE.headless_shell")
        kept = (ROOT / "release" / "third_party" / "texts" / f"chromium-{pin['version']}-LICENSE.headless_shell-{platform}.txt").read_bytes()
        assert shipped.replace(b"\r\n", b"\n") == kept.replace(b"\r\n", b"\n"), platform


def test_the_component_entry_names_chromium_with_its_source_and_its_copyleft_parts():
    components = third_party.load_components(ROOT / "release" / "third_party" / "components.toml")
    item = next(c for c in components if c["kind"] == "chromium")
    assert chromium.load_pin(PIN)["version"] in item["version"] and chromium.load_pin(PIN)["version"] in item["source"]
    assert item["copyleft"] == "lgpl" and "FFmpeg" in item["licence"] and "MPL-2.0" in item["licence"]
    for name in item["texts"]:
        assert (ROOT / "release" / "third_party" / "texts" / name).stat().st_size > 1_000_000, name
    intro = (ROOT / "release" / "third_party" / "intro.md").read_text(encoding="utf-8")
    assert "Chromium" in intro and "chromium/" in intro


def test_every_text_a_component_names_exists():
    components = third_party.load_components(ROOT / "release" / "third_party" / "components.toml")
    for item in components:
        for name in item.get("texts", []):
            assert (ROOT / "release" / "third_party" / "texts" / name).is_file(), f"{item['id']}: {name}"


def test_an_unknown_tex_licence_name_stops_the_build_and_a_known_one_passes():
    packages = {"a": {"license": "lppl1.3c"}, "b": {"license": "ofl apache2 lppl1.3"}, "c": {"license": ""}}
    assert third_party.check_tex_licences(packages) == ["apache2", "lppl1.3", "lppl1.3c", "ofl"]
    with pytest.raises(third_party.ThirdPartyError, match="has not read: non-free"):
        third_party.check_tex_licences({**packages, "d": {"license": "non-free"}})


def test_every_licence_name_of_the_real_tinytex_database_is_known():
    cache = os.environ.get("SPARMVET_TINYTEX_TREE")
    if not cache or not (Path(cache) / "tlpkg" / "texlive.tlpdb").is_file():
        pytest.skip("SPARMVET_TINYTEX_TREE (an unpacked TinyTeX) is not set")
    tex = sys.modules["tinytex_install"]
    third_party.check_tex_licences(tex.installed_packages(Path(cache)))
    for word, (label, text) in third_party.TEX_LICENCE_CLASSES.items():
        assert label and (not text or (ROOT / "release" / "third_party" / "texts" / text).is_file()), word


def test_the_texts_of_the_tex_licence_classes_are_kept():
    for word, (label, text) in third_party.TEX_LICENCE_CLASSES.items():
        assert label
        if text:
            assert (ROOT / "release" / "third_party" / "texts" / text).is_file(), f"{word}: {text}"
    components = third_party.load_components(ROOT / "release" / "third_party" / "components.toml")
    named = {t for c in components for t in c.get("texts", [])}
    for word, (label, text) in third_party.TEX_LICENCE_CLASSES.items():
        assert not text or text in named, f"the text {text} of the TeX licence {word} is not named by a component, so the build would not copy it"


def test_the_tex_files_shipped_are_counted_per_package(tmp_path):
    tree = tmp_path
    (tree / "tlpkg").mkdir()
    (tree / "texmf-dist" / "tex" / "latex" / "kept").mkdir(parents=True)
    (tree / "texmf-dist" / "tex" / "latex" / "kept" / "kept.sty").write_text("x")
    (tree / "bin" / "x86_64-linux").mkdir(parents=True)
    (tree / "bin" / "x86_64-linux" / "prog").write_text("x")
    (tree / "tlpkg" / "texlive.tlpdb").write_text(
        "name kept\ncategory Package\nrevision 1\nrunfiles size=1\n texmf-dist/tex/latex/kept/kept.sty\n\n"
        "name gone\ncategory Package\nrevision 1\nrunfiles size=1\n texmf-dist/tex/latex/gone/gone.sty\n\n"
        "name prog.x86_64-linux\ncategory Package\nrevision 1\nbinfiles arch=x86_64-linux size=1\n bin/x86_64-linux/prog\n\n"
        "name meta\ncategory Collection\nrevision 1\ndepend kept\n", encoding="utf-8")
    counts = third_party.shipped_file_counts(tree)
    assert counts["kept"] == (1, 1) and counts["gone"] == (0, 1) and counts["prog.x86_64-linux"] == (1, 1) and counts["meta"] == (0, 0)


def test_the_real_texlive_summary_lists_the_licence_classes_and_says_which_packages_are_not_shipped(tmp_path):
    tree = tmp_path / "tt"
    (tree / "tlpkg").mkdir(parents=True)
    (tree / "LICENSE.TL").write_text("tl")
    (tree / "LICENSE.CTAN").write_text("ctan")
    (tree / "texmf-dist" / "a").mkdir(parents=True)
    (tree / "texmf-dist" / "a" / "a.sty").write_text("x")
    (tree / "tlpkg" / "texlive.tlpdb").write_text("name a\ncategory Package\nrevision 3\ncatalogue-license lppl1.3c\nrunfiles size=1\n texmf-dist/a/a.sty\n\n"
                                                   "name b\ncategory Package\nrevision 4\ncatalogue-license gpl2\nrunfiles size=1\n texmf-dist/b/b.sty\n", encoding="utf-8")
    dest = tmp_path / "out"
    dest.mkdir()
    packages = {"a": {"revision": "3", "license": "lppl1.3c"}, "b": {"revision": "4", "license": "gpl2"}}
    files = third_party.write_texlive(dest, tree, packages, [])
    assert "texlive-licences.txt" in files
    listing = (dest / "texlive" / "texlive-packages.txt").read_text(encoding="utf-8")
    assert "1 of 1 files shipped" in listing and "NOT shipped" in listing
    summary = (dest / "texlive" / "texlive-licences.txt").read_text(encoding="utf-8")
    assert "lppl1.3c: LaTeX Project Public License 1.3c; text: LPPL-1.3c.txt" in summary and "gpl2: GNU General Public License 2" in summary


# ---- paths (D-1108 b3, b4) -------------------------------------------------------------------------------------------------------------------------------------

def test_a_path_longer_than_the_limit_stops_the_build_and_names_the_longest(tmp_path):
    stage = tmp_path / "stage"
    ok = stage / "python" / ("d" * 50) / "file.txt"
    ok.parent.mkdir(parents=True)
    ok.write_text("x")
    build.refuse_long_paths(stage, "sparmvet", limit=150)
    long = stage / "python" / ("d" * 60) / ("e" * 70) / "file.txt"
    long.parent.mkdir(parents=True)
    long.write_text("x")
    with pytest.raises(build.BuildError, match="longer than 150 characters") as error:
        build.refuse_long_paths(stage, "sparmvet", limit=150)
    assert "e" * 70 in str(error.value)
    assert [length for length, _ in build.too_long_paths(stage, "sparmvet", 150)] == [len("sparmvet/python/") + 60 + 1 + 70 + len("/file.txt")]


def test_the_limit_passes_the_longest_path_measured_and_is_not_much_above_it():
    """The measurement of 2026-12-08: 130 characters in the Windows zip after the pruning (145 before). The limit lets 259 - limit - 2 - 36 characters of folder through: it must not grow without a reason."""
    assert 130 < build.MAX_PATH_IN_ZIP <= 135
    assert 259 - build.MAX_PATH_IN_ZIP - 2 - len("sparmvet-demo-0.1.0-bca6801b-windows") >= 85


def test_the_guide_says_where_to_unzip_and_that_the_windows_setting_needs_administrator_rights():
    guide = (ROOT / "docs" / "deployment" / "_tester_guide.md").read_text(encoding="utf-8")
    assert "folder directly in Documents or Downloads" in guide and "needs administrator rights" in guide and "Path too long" in guide


# ---- the start (D-1108 c, e) -----------------------------------------------------------------------------------------------------------------------------------

class Clock:
    def __init__(self):
        self.now = 0.0

    def __call__(self):
        return self.now

    def pause(self, seconds):
        self.now += seconds


def test_the_browser_is_opened_when_the_app_answers_and_not_before():
    clock, opened, said = Clock(), [], []
    answers = iter([False] * 5 + [True])
    result = launch.open_browser_when_ready("http://127.0.0.1:8000", "127.0.0.1", 8000, opener=lambda url: opened.append(url) or True,
                                            probe=lambda host, port: next(answers), say=lambda *a, **k: said.append(a[0]), pause=clock.pause, clock=clock)
    assert result is True and opened == ["http://127.0.0.1:8000"] and said == []


def test_a_slow_start_says_it_is_still_starting_and_a_start_that_never_answers_is_given_up():
    clock, opened, said = Clock(), [], []
    launch.open_browser_when_ready("u", "h", 1, give_up=100, notice_every=20, opener=lambda url: opened.append(url), probe=lambda h, p: False, say=lambda *a, **k: said.append(a[0]),
                                   pause=clock.pause, clock=clock)
    assert opened == [] and sum("still starting" in line for line in said) >= 4 and "did not answer in time" in said[-1]


def test_a_computer_with_no_browser_gets_the_address_not_a_crash():
    said = []
    clock = Clock()
    assert launch.open_browser_when_ready("http://x", "h", 1, opener=lambda url: False, probe=lambda h, p: True, say=lambda *a, **k: said.append(a[0]), pause=clock.pause, clock=clock) is False
    assert "Open this address in your browser: http://x" in said[0]
    said.clear()

    def explode(url):
        raise RuntimeError("no display")
    assert launch.open_browser_when_ready("http://x", "h", 1, opener=explode, probe=lambda h, p: True, say=lambda *a, **k: said.append(a[0]), pause=clock.pause, clock=clock) is False
    assert said and "http://x" in said[0]


def test_main_opens_the_browser_itself_and_does_not_leave_it_to_shiny(tmp_path, monkeypatch):
    """Shiny opens the browser only on the log line "Application startup complete.", which log_level=warning hides: it never did. main() must start our own opener and pass launch_browser=False."""
    import shiny
    calls = {}
    monkeypatch.setattr(shiny, "run_app", lambda *a, **k: calls.update(k))
    started = []

    class FakeThread:
        def __init__(self, target, args, daemon, kwargs=None):
            started.append((target, args, daemon))

        def start(self):
            started.append("started")

    monkeypatch.setattr(launch.threading, "Thread", FakeThread)
    shipped = yaml.safe_load((ROOT / "release" / "sparmvet_settings.yaml").read_text(encoding="utf-8"))
    shipped["locations"]["user_data"] = str(tmp_path / "my_data")      # the start writes its console log in the user data folder: never in the release folder of the checkout (it left `release/my_data` untracked)
    shipped["locations"]["data_analysis_recipes"] = str(tmp_path / "recipes")
    settings = tmp_path / "settings.yaml"
    settings.write_text(yaml.safe_dump(shipped), encoding="utf-8")
    monkeypatch.setattr(sys, "stdout", sys.stdout)      # the start redirects the console: monkeypatch puts the real one back
    monkeypatch.setattr(launch, "check_writable", lambda folder, advice=None: None)
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(launch, "HERE", ROOT / "release")
    assert launch.main(["--settings", str(settings), "--port", "8765"]) == 0
    assert calls["launch_browser"] is False and started[-1] == "started"
    target, args, daemon = started[0]
    assert target is launch.open_browser_when_ready and args[0] == "http://127.0.0.1:8765" and args[2] == 8765 and daemon is True
    started.clear()
    calls.clear()
    assert launch.main(["--settings", str(settings), "--port", "8765", "--no-browser"]) == 0
    assert started == [] and calls["launch_browser"] is False


def test_the_start_text_says_two_minutes():
    assert "may take up to two minutes the first time" in launch.banner(8000, {"user_data": "x"})
    assert "up to two minutes" in (ROOT / "release" / "container_start.py").read_text(encoding="utf-8")


# ---- the page and the stop (D-1108 a, f) -----------------------------------------------------------------------------------------------------------------------

def test_the_page_names_an_icon_so_that_no_favicon_is_asked_for():
    from app.src import ui as app_ui
    assert app_ui.favicon_href("") == "data:,"
    assert app_ui.favicon_href("data:image/svg+xml;base64,AAA") == "data:image/svg+xml;base64,AAA"
    from htmltools import HTMLDocument
    html = HTMLDocument(app_ui.app_ui).render()["html"]
    assert 'rel="icon"' in html and re.search(r'<link[^>]*rel="icon"[^>]*href="data:', html), "the page names its icon, so the browser asks for no /favicon.ico"


def test_an_empty_recipes_folder_gives_a_plain_message_without_developer_words(tmp_path, monkeypatch, capsys):
    from app.src.bootloader import Bootloader, empty_recipes_folder_message
    text = empty_recipes_folder_message("/x/recipes", ["a", "b"], "/x/sparmvet_settings.yaml")
    assert "recipes folder is empty" in text and "/x/recipes" in text and "copy the recipe files" in text and "/x/sparmvet_settings.yaml" in text
    assert "ADR" not in text and "FATAL" not in text and "Who:" not in text
    demo = ROOT / "testing" / "deployments" / "demo-vetinst.yaml"
    if not demo.is_file():
        pytest.skip("no demo deployment file")
    user = tmp_path / "user"
    user.mkdir()
    empty = tmp_path / "recipes"
    empty.mkdir()
    body = demo.read_text(encoding="utf-8").replace('"USER_DIRECTORY/"', f'"{user}/"')
    body = re.sub(r'data_analysis_recipes:\s*"[^"]*"', f'data_analysis_recipes: "{empty}/"', body)
    body += "\nlisted_data_analysis_recipes:\n  - some_recipe\n" if "listed_data_analysis_recipes" not in body else ""
    copy = tmp_path / "d.yaml"
    copy.write_text(body, encoding="utf-8")
    monkeypatch.setenv("SPARMVET_DEPLOYMENT", str(copy))
    with pytest.raises(SystemExit):
        Bootloader()
    err = capsys.readouterr().err
    assert "recipes folder is empty" in err and "ADR" not in err


def test_gallery_and_home_draw_their_info_with_the_same_renderer():
    """D-1108 g: the Gallery's Info panel is HOME's renderer (labels Contact and Method source are the Gallery's own, D-0937); a key is shown as the recipe author wrote it in both."""
    gallery = (ROOT / "app" / "handlers" / "gallery_handlers.py").read_text(encoding="utf-8")
    home = (ROOT / "app" / "handlers" / "home_theater.py").read_text(encoding="utf-8")
    assert "info_view_ui" in gallery and "info_view_ui" in home


def test_the_test_folders_of_the_libraries_are_taken_out_and_nothing_else(tmp_path):
    site = tmp_path / "site-packages"
    for path in ("pkg/tests/data/a.txt", "pkg/sub/test/b.py", "pkg/testing/keep.py", "pkg/real/code.py", "tests/top.py", "pkg-1.0.dist-info/licenses/LICENSE", "pkg/Tests/c.txt"):
        (site / path).parent.mkdir(parents=True, exist_ok=True)
        (site / path).write_text("x")
    folders, files, size = build.prune_test_folders(site)
    assert (folders, files) == (4, 4) and size == 4
    left = sorted(p.relative_to(site).as_posix() for p in site.rglob("*") if p.is_file())
    assert left == ["pkg-1.0.dist-info/licenses/LICENSE", "pkg/real/code.py", "pkg/testing/keep.py"], "numpy.testing-like folders and the licence files stay"
    assert build.prune_test_folders(site) == (0, 0, 0), "nothing left to take out"


def test_the_zip_has_a_short_folder_and_a_file_name_with_the_version():
    profile = build.load_profile()
    assert profile["release"]["folder"] == "sparmvet" and profile["release"]["name"] == "sparmvet-demo"
    source = (ROOT / "assets" / "scripts" / "build_portable_release.py").read_text(encoding="utf-8")
    assert 'f"{stem}-{version}-{target}"' in source and "prune_test_folders(site_packages_of" in source
    guide = (ROOT / "docs" / "deployment" / "_tester_guide.md").read_text(encoding="utf-8")
    assert "never unpack two versions into the same folder" in guide


def test_the_path_check_is_made_for_the_zips_a_windows_computer_unpacks():
    source = (ROOT / "assets" / "scripts" / "build_portable_release.py").read_text(encoding="utf-8")
    assert 'if args.flavour == "source" or (args.flavour == "full" and target == "windows"):' in source and "refuse_long_paths(stage, folder)" in source


def test_quarto_gets_a_writable_data_folder_when_the_home_is_not(tmp_path):
    """Quarto makes <data home>/quarto/chromium even when QUARTO_CHROMIUM is set; in the image smoke test (a read-only .local) the PDF failed with "Read-only file system"."""
    if os.name == "nt" or os.geteuid() == 0:
        pytest.skip("needs a Linux user that cannot write in a read-only folder")
    readonly = tmp_path / "home"
    (readonly / ".local").mkdir(parents=True)
    (readonly / ".local").chmod(stat.S_IRUSR | stat.S_IXUSR)
    try:
        env = {"HOME": str(readonly)}
        folder = chromium.make_quarto_data_folder_writable(env)
        assert folder is not None and env["XDG_DATA_HOME"] == str(folder) and folder.is_dir() and os.access(folder, os.W_OK)
        writable = {"HOME": str(tmp_path / "other")}
        assert chromium.make_quarto_data_folder_writable(writable) is None and "XDG_DATA_HOME" not in writable
        assert (tmp_path / "other" / ".local" / "share" / "quarto" / "chromium").is_dir()
    finally:
        (readonly / ".local").chmod(stat.S_IRWXU)


def test_put_on_path_makes_the_data_folder_writable_too(tmp_path):
    if os.name == "nt" or os.geteuid() == 0:
        pytest.skip("needs a Linux user that cannot write in a read-only folder")
    (tmp_path / "chromium").mkdir()
    (tmp_path / "chromium" / "chrome-headless-shell").write_text("x")
    home = tmp_path / "h"
    (home / ".local").mkdir(parents=True)
    (home / ".local").chmod(stat.S_IRUSR | stat.S_IXUSR)
    try:
        env = {"HOME": str(home)}
        assert chromium.put_on_path(tmp_path, env) is not None and "XDG_DATA_HOME" in env
    finally:
        (home / ".local").chmod(stat.S_IRWXU)
