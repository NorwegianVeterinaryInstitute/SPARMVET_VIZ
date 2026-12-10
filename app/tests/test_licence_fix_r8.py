"""The nine licence gaps of the audit of release r8 (D-1086): each is fixed in the generator, and a shipped component of these kinds with no licence entry stops the build.

Headless and offline. The audit is tmpAI/reports/deploy_simple/licence_audit_r8.md (main checkout). Every test here can fail: the break-once notes are in the report of the fix.
"""
from __future__ import annotations

import fnmatch
import importlib.util
import io
import sys
import tarfile
import tomllib
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
TEXTS = ROOT / "release" / "third_party" / "texts"


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


build = _load("build_portable_release", ROOT / "assets" / "scripts" / "build_portable_release.py")
third_party = sys.modules["third_party"]

# The web library files that Quarto 1.8.27 wrote into docs/_site/site_libs of release r8 (read from its zips).
R8_SITE_LIBS = [
    "bootstrap/bootstrap-dark-12cd8dc883c97421953ff74aa7c093c2.min.css", "bootstrap/bootstrap-fdbad5b2e5973613c2ef47ca4f22055c.min.css", "bootstrap/bootstrap-icons.css",
    "bootstrap/bootstrap-icons.woff", "bootstrap/bootstrap.min.js", "clipboard/clipboard.min.js", "quarto-diagram/mermaid.css", "quarto-diagram/mermaid-init.js",
    "quarto-diagram/mermaid.min.js", "quarto-html/anchor.min.js", "quarto-html/axe/axe-check.js", "quarto-html/popper.min.js", "quarto-html/quarto.js",
    "quarto-html/quarto-syntax-highlighting-9e15f8fb9e1f2f288bfbe28f6ca11029.css", "quarto-html/quarto-syntax-highlighting-dark-9e15f8fb9e1f2f288bfbe28f6ca11029.css",
    "quarto-html/tabsets/tabsets.js", "quarto-html/tippy.css", "quarto-html/tippy.umd.min.js", "quarto-html/zenscroll-min.js", "quarto-nav/headroom.min.js",
    "quarto-nav/quarto-nav.js", "quarto-search/autocomplete.umd.js", "quarto-search/fuse.min.js", "quarto-search/quarto-search.js",
]


@pytest.fixture(scope="module")
def components():
    return third_party.load_components(ROOT / "release" / "third_party" / "components.toml")


def _tree(base: Path, names):
    for name in names:
        target = base / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text("x", encoding="utf-8")
    return base


def _index(components, flavour, platforms, tmp_path, **extra):
    intro = (ROOT / "release" / "third_party" / "intro.md").read_text(encoding="utf-8")
    path = third_party.write_index(tmp_path, intro, components, flavour, platforms, {p: [] for p in platforms}, {}, [], "tag", **extra)
    return path.read_text(encoding="utf-8")


# ---- item 5: the web libraries of the documentation site ----------------------------------------------------------------------------------------------------

def test_every_web_library_file_of_release_r8_has_a_licence_entry_and_text(components, tmp_path):
    assert third_party.uncovered_site_libs(_tree(tmp_path / "site_libs", R8_SITE_LIBS), components) == []
    for component in components:
        if component.get("covers"):
            assert component["kind"] == "quarto" and component.get("version") and component.get("home"), component["id"]
            assert component.get("texts") or component["id"] == "site-quarto-own", f"{component['id']} covers web libraries but ships no licence text"


def test_a_web_library_with_no_licence_entry_stops_the_build(components, tmp_path):
    site = _tree(tmp_path / "site_libs", R8_SITE_LIBS + ["quarto-html/some-new-library.min.js", "quarto-html/fonts/new.woff2"])
    assert third_party.uncovered_site_libs(site, components) == ["quarto-html/fonts/new.woff2", "quarto-html/some-new-library.min.js"]
    assert third_party.uncovered_site_libs(_tree(tmp_path / "other", [n for n in R8_SITE_LIBS if "mermaid.min" not in n]), components) == []   # a library that is gone needs nothing


def test_the_build_names_the_unlicensed_web_library(components, profile_and_lock, tmp_path, monkeypatch):
    profile, lock_text = profile_and_lock
    stage = _stage(tmp_path, profile, monkeypatch, lock_text)
    _tree(stage / "docs" / "_site" / "site_libs", R8_SITE_LIBS + ["quarto-html/some-new-library.min.js"])
    with pytest.raises(build.BuildError) as error:
        build.write_third_party(profile, "container", "linux", stage, tmp_path / "dl", tmp_path / "work")
    assert "some-new-library.min.js" in str(error.value)
    (stage / "docs" / "_site" / "site_libs" / "quarto-html" / "some-new-library.min.js").unlink()
    dest = build.write_third_party(profile, "container", "linux", stage, tmp_path / "dl", tmp_path / "work")
    readme = (dest / "README.md").read_text(encoding="utf-8")
    for needle in ("Bootstrap", "Popper", "tippy.js", "mermaid", "Fuse.js", "anchor.js", "headroom.js", "clipboard.js", "Algolia autocomplete", "DOMPurify"):
        assert needle in readme, needle
    assert not (dest / "texts" / "perl-5.42.0-Artistic-1.0.txt").exists() and (dest / "texts" / "LGPL-2.0.txt").is_file() and (dest / "texts" / "GPL-1.0.txt").is_file()   # Windows-only texts stay out of Linux
    for text in ("bootstrap-5.3.1-LICENSE-MIT.txt", "mermaid-11.6.0-LICENSE-MIT.txt", "fuse.js-6.6.2-LICENSE-Apache-2.0.txt", "tippy.js-LICENSE-MIT.txt"):
        assert (dest / "texts" / text).stat().st_size > 500, text


@pytest.fixture(scope="module")
def profile_and_lock(tmp_path_factory):
    path = tmp_path_factory.mktemp("lock") / "requirements.txt"
    build.export_requirements(path)
    return build.load_profile(), path.read_text(encoding="utf-8")


def _stage(tmp_path, profile, monkeypatch, lock_text):
    packages = third_party.locked_packages(lock_text, "linux")
    site = tmp_path / "fake_site"
    for name, version in packages:
        dist = site / f"{name.replace('-', '_')}-{version}.dist-info"
        (dist / "licenses").mkdir(parents=True)
        (dist / "METADATA").write_text(f"Metadata-Version: 2.1\nName: {name}\nVersion: {version}\nLicense: MIT\n", encoding="utf-8")
        (dist / "licenses" / "LICENSE").write_text("licence text", encoding="utf-8")
    monkeypatch.setattr(build, "installed_site_for_licences", lambda *a, **k: site)
    stage = tmp_path / "stage"
    stage.mkdir()
    return stage


# ---- items 1, 2: Perl and the Microsoft runtime are named for Windows only; the GCC runtime for Linux only ----------------------------------------------------

def test_the_windows_readme_names_perl_and_the_microsoft_runtime_and_not_the_gcc_runtime(components, tmp_path):
    (tmp_path / "w").mkdir()
    windows = _index(components, "full", ["windows"], tmp_path / "w")
    assert "Perl (tlperl" in windows and "Artistic" in windows and "GPL-1.0-or-later" in windows
    assert "Microsoft Visual C++ runtime" in windows and "vcruntime140" in windows and "ucrtbase.dll" in windows
    assert "libgfortran" not in windows and "libquadmath" not in windows
    assert "Source code of the system packages" not in windows and "[[" not in windows and "the Ubuntu 22.04 packages in `chromium/lib/`" not in windows
    (tmp_path / "l").mkdir()
    linux = _index(components, "full", ["linux"], tmp_path / "l")
    assert "libgfortran" in linux and "libquadmath" in linux
    assert "Perl (tlperl" not in linux and "vcruntime140" not in linux
    (tmp_path / "s").mkdir()
    source = _index(components, "source", ["linux", "windows"], tmp_path / "s")
    assert "Perl (tlperl" in source and "libgfortran" in source and "In the zip for: windows only" in source and "In the zip for: linux only" in source


def test_the_perl_licence_texts_are_the_perl_ones_and_the_ms_terms_have_a_source(components):
    perl = next(c for c in components if c["id"] == "perl")
    assert perl["platforms"] == ["windows"] and "Artistic" in perl["licence"] and perl["source"].startswith("https://www.cpan.org/")
    assert 'The "Artistic License"' in (TEXTS / "perl-5.42.0-Artistic-1.0.txt").read_text(encoding="utf-8")
    assert "GNU GENERAL PUBLIC LICENSE" in (TEXTS / "GPL-1.0.txt").read_text(encoding="utf-8").upper() and "Version 1" in (TEXTS / "GPL-1.0.txt").read_text(encoding="utf-8")
    ms = next(c for c in components if c["id"] == "ms-runtime")
    assert "learn.microsoft.com" in ms["text_url"] and ms["platforms"] == ["windows"] and ms.get("texts") == ["python-windows-build-additional-conditions.txt"]


# ---- item 3: the written offer names the Ubuntu and Debian packages -------------------------------------------------------------------------------------------

ARCHIVE_SAMPLE = """Chrome for Testing: chrome-headless-shell 158 for linux
system libraries (D-1112): the libraries a bare Linux lacks
  libasound2 1.2.6.1-1ubuntu1.4 sha256 8301ed750f1e58952be1147fc8b3f86a0d491d28e49136a6dda0a0bde3f993af (libasound.so.2) from http://archive.ubuntu.com/ubuntu/pool/main/a/alsa-lib/libasound2_1.2.6.1-1ubuntu1.4_amd64.deb
  libnspr4 2:4.35-0ubuntu0.22.04.1 sha256 b3c96e4a61675c87f8d9655109346748847d859abc95f20493159d06b5aa30ef (libnspr4.so, libplc4.so) from http://archive.ubuntu.com/ubuntu/pool/main/n/nspr/libnspr4_4.35-0ubuntu0.22.04.1_amd64.deb
  libx11-6 2:1.7.5-1ubuntu0.4 sha256 6fcad3c4020a87caad67cc4141a82372ed474c050e6eeb9d434594590760430e (libX11.so.6) from http://archive.ubuntu.com/ubuntu/pool/main/libx/libx11/libx11-6_1.7.5-1ubuntu0.4_amd64.deb
font: DejaVu Sans
"""


def test_the_ubuntu_packages_are_read_from_the_archive_record_with_their_source_package():
    found = third_party.ubuntu_packages(ARCHIVE_SAMPLE)
    assert [(p["name"], p["source_package"]) for p in found] == [("libasound2", "alsa-lib"), ("libnspr4", "nspr"), ("libx11-6", "libx11")]
    assert found[1]["version"] == "2:4.35-0ubuntu0.22.04.1"
    assert third_party.ubuntu_packages("no package line here\n") == []
    assert "https://launchpad.net/ubuntu/+source/alsa-lib/1.2.6.1-1ubuntu1.4" in third_party.ubuntu_source_lines(found)[0]


def test_the_debian_packages_are_read_from_the_dockerfile():
    names = third_party.debian_packages((ROOT / "assets" / "containers" / "Dockerfile").read_text(encoding="utf-8"))
    assert {"libnss3", "libglib2.0-0t64", "fonts-liberation", "libxkbcommon0"} <= set(names) and not any(n.startswith("-") for n in names)
    assert third_party.debian_packages("RUN pip install x\n") == []
    assert third_party.debian_packages("RUN apt-get install -y -o Dpkg::Options::=--force-confold -t trixie --no-install-recommends libnss3 \\\n  libx11-6 && rm -rf /x\n") == ["libnss3", "libx11-6"]


def test_the_readme_names_the_packages_the_offer_covers(components, tmp_path):
    ubuntu = third_party.ubuntu_packages(ARCHIVE_SAMPLE)
    (tmp_path / "a").mkdir()
    linux = _index(components, "full", ["linux"], tmp_path / "a", ubuntu=ubuntu)
    assert "## Source code of the system packages" in linux and "libnspr4 2:4.35-0ubuntu0.22.04.1" in linux and "source package `nspr`" in linux
    (tmp_path / "b").mkdir()
    image = _index(components, "container", ["linux"], tmp_path / "b", debian=["libnss3", "fonts-liberation"])
    assert "`libnss3`" in image and "`fonts-liberation`" in image and "dpkg-query -W" in image
    (tmp_path / "c").mkdir()
    none = _index(components, "full", ["windows"], tmp_path / "c")
    assert "## Source code of the system packages" not in none
    intro = (ROOT / "release" / "third_party" / "intro.md").read_text(encoding="utf-8")
    assert "Ubuntu 22.04 packages" in intro and "Debian packages that the image" in intro


def test_write_chromium_writes_the_ubuntu_source_list(tmp_path):
    chromium = tmp_path / "chromium"
    chromium.mkdir()
    (chromium / "ARCHIVE.txt").write_text(ARCHIVE_SAMPLE, encoding="utf-8")
    (chromium / "LICENSE.headless_shell").write_text("x", encoding="utf-8")
    texts = tmp_path / "texts"
    texts.mkdir()
    (texts / "chromium-1-LICENSE.headless_shell-linux.txt").write_text("x", encoding="utf-8")
    written = third_party.write_chromium(tmp_path / "out", chromium, texts, "1", ["linux"])
    assert "ubuntu-packages.txt" in written
    text = (tmp_path / "out" / "chromium" / "ubuntu-packages.txt").read_text(encoding="utf-8")
    assert "libx11-6 2:1.7.5-1ubuntu0.4: source package libx11" in text and "written offer" in text


# ---- item 4: pip -----------------------------------------------------------------------------------------------------------------------------------------------

def _pbs(tmp_path, members):
    path = tmp_path / "pbs.tar.zst"
    with tarfile.open(path, "w:zst") as tar:
        for name, data in members.items():
            info = tarfile.TarInfo(name)
            info.size = len(data)
            tar.addfile(info, io.BytesIO(data))
    return path


def test_pip_licence_files_are_taken_from_the_python_build(tmp_path):
    base = "python/install/lib/python3.14/site-packages/pip-26.0.1.dist-info/"
    archive = _pbs(tmp_path, {base + "METADATA": b"Name: pip\nVersion: 26.0.1\nLicense-Expression: MIT\n", base + "licenses/LICENSE.txt": b"MIT text",
                              base + "licenses/src/pip/_vendor/rich/LICENSE": b"rich text", "python/licenses/LICENSE.x.txt": b"other"})
    row = third_party.extract_pbs_pip(archive, tmp_path / "out")
    assert row[:2] == ("pip", "26.0.1") and row[3] == 2
    assert (tmp_path / "out" / "pip-26.0.1" / "LICENSE.txt").read_text() == "MIT text"
    assert (tmp_path / "out" / "pip-26.0.1" / "src" / "pip" / "_vendor" / "rich" / "LICENSE").is_file()


def test_pip_with_no_licence_file_stops_the_build_and_a_python_without_pip_lists_none(tmp_path):
    base = "python/install/Lib/site-packages/pip-9.9.dist-info/"
    with pytest.raises(third_party.ThirdPartyError):
        third_party.extract_pbs_pip(_pbs(tmp_path, {base + "METADATA": b"Name: pip\n"}), tmp_path / "o1")
    other = tmp_path / "o2"
    other.mkdir()
    assert third_party.extract_pbs_pip(_pbs(other, {"python/PYTHON.json": b"{}"}), other / "out") is None
    windows = _pbs(tmp_path / "o2", {base + "METADATA": b"Name: pip\n", base + "licenses/LICENSE.txt": b"t"})
    assert third_party.extract_pbs_pip(windows, tmp_path / "o3")[3] == 1


def test_the_real_python_build_archive_has_pip_licences_when_it_is_in_the_cache():
    cached = sorted((Path.home() / ".cache").glob("sparmvet_scratch/*/dist/_downloads/cpython-*-linux-gnu-*-full.tar.zst"))
    if not cached:
        pytest.skip("no python-build-standalone archive in the scratch cache (a fresh build downloads it)")
    import tempfile
    with tempfile.TemporaryDirectory(dir=Path.home() / ".cache") as out:
        row = third_party.extract_pbs_pip(cached[0], Path(out))
    assert row is not None and row[0] == "pip" and row[3] >= 20


# ---- items 6, 7, 8: Go text, linked libraries, FFmpeg --------------------------------------------------------------------------------------------------------

def test_the_go_licence_ships_with_esbuild_and_the_linked_libraries_are_pointed_to(components):
    esbuild = next(c for c in components if c["id"] == "esbuild")
    assert "go-LICENSE-BSD-3-Clause.txt" in esbuild["texts"] and "go-PATENTS.txt" in esbuild["texts"] and "Not verified" not in esbuild["note"]
    go = (TEXTS / "go-LICENSE-BSD-3-Clause.txt").read_text(encoding="utf-8")
    assert go.startswith("Copyright 2009 The Go Authors.") and "Redistribution and use in source and binary forms" in go
    assert "patent" in (TEXTS / "go-PATENTS.txt").read_text(encoding="utf-8").lower()
    by_id = {c["id"]: c for c in components}
    for key, needle in (("pandoc", "pandoc.cabal"), ("deno", "Cargo.lock"), ("typst", "Cargo.lock"), ("esbuild", None), ("tinytex", "libs/"), ("rust-wheels", "Cargo.lock"), ("site-mermaid", "pnpm-lock.yaml")):
        text = by_id[key].get("linked") or by_id[key].get("source", "") + by_id[key].get("note", "")
        assert needle is None or needle in text, key
        assert "https://" in text, key
    assert "not verified here" not in by_id["pandoc"]["note"].lower()


def test_chromium_entry_says_ffmpeg_is_static_with_its_source_revision(components):
    chromium = next(c for c in components if c["id"] == "chromium")
    assert "STATICALLY" in chromium["note"] and "42a2a7a2b2ceb0b1554af1e99a8cdaae189404bb" in chromium["note"] and "DEPS" in chromium["note"] and "not shipped" in chromium["note"] and "D-1128" in chromium["note"]
    assert "LGPL-2.0.txt" in next(c for c in components if c["id"] == "ubuntu-libs")["texts"] and (TEXTS / "LGPL-2.0.txt").stat().st_size > 10000
    for component in components:                                                       # a text file is only shipped when a component names it
        for name in component.get("texts", []):
            assert (TEXTS / name).is_file(), name


def test_no_text_file_is_left_without_a_component(components):
    named = {name for c in components for name in c.get("texts", [])}
    loose = sorted(p.name for p in TEXTS.iterdir() if p.is_file() and p.name not in named)
    assert loose == [], f"texts that no component names (they would never be shipped): {loose}"


# ---- item 9: REUSE labels ------------------------------------------------------------------------------------------------------------------------------------

def test_third_party_texts_and_the_logo_are_not_labelled_apache_or_nvi_copyright():
    reuse = tomllib.loads((ROOT / "REUSE.toml").read_text(encoding="utf-8"))["annotations"]

    def label(relative: str):
        winner = None
        for annotation in reuse:                                                           # later annotations win (REUSE specification 3.3, `precedence`)
            paths = annotation["path"] if isinstance(annotation["path"], list) else [annotation["path"]]
            if any(fnmatch.fnmatchcase(relative, pattern.replace("**", "*")) for pattern in paths):
                winner = annotation
        return winner

    for path in sorted(TEXTS.iterdir()):
        annotation = label(f"release/third_party/texts/{path.name}")
        assert annotation["SPDX-License-Identifier"] != "Apache-2.0" or path.name.startswith(("typst-", "fuse.js-")), path.name
        assert annotation["SPDX-FileCopyrightText"] != "2026 Norwegian Veterinary Institute", path.name
    for logo in ("testing/branding/logo-no.svg", "release/tab_icon.svg"):
        assert (ROOT / logo).is_file()
        assert label(logo)["SPDX-License-Identifier"] == "LicenseRef-NVI-name-and-logo", logo
    for annotation in reuse:
        assert (ROOT / "LICENSES" / f"{annotation['SPDX-License-Identifier']}.txt").is_file(), annotation


def test_notice_says_the_logo_is_for_the_demonstration_only():
    for text in ((ROOT / "NOTICE").read_text(encoding="utf-8"), (ROOT / "LICENSES" / "LicenseRef-NVI-name-and-logo.txt").read_text(encoding="utf-8")):
        flat = " ".join(text.split())
        assert "not licensed under the Apache License 2.0 or under any other licence" in flat
        assert "only to show what the app can look like in this demonstration" in flat and "remove them or replace them with their own" in flat
        assert "PROPOSED" not in text
    assert "demonstration only" in (ROOT / "docs" / "deployment" / "deployment_guide.qmd").read_text(encoding="utf-8")
    assert not (ROOT / "FOR_EVE" / "code_sparrow.png").exists()


def test_components_name_only_known_platforms(components):
    for component in components:
        assert set(component.get("platforms", [])) <= {"linux", "windows"}, component["id"]


def test_the_python_windows_build_conditions_text_is_the_one_of_the_build_and_ships_for_windows_only(components, tmp_path):
    text = " ".join((TEXTS / "python-windows-build-additional-conditions.txt").read_text(encoding="utf-8").split())
    assert "Microsoft Distributable Code" in text and "at least as much as Microsoft's own" in text and "malicious, deceptive or unlawful programs" in text
    ms = next(c for c in components if c["id"] == "ms-runtime")
    assert "unclear" in ms["note"] and "UNVERIFIED" in ms["note"]
    copied = third_party.copy_texts(TEXTS, tmp_path, [c for c in components if third_party.in_platforms(c, ["windows"])])
    assert "python-windows-build-additional-conditions.txt" in copied
    assert "python-windows-build-additional-conditions.txt" not in third_party.copy_texts(TEXTS, tmp_path / "l", [c for c in components if third_party.in_platforms(c, ["linux"])])


def test_every_file_of_the_site_libs_needs_a_licence_entry_whatever_its_suffix(components, tmp_path):
    site = _tree(tmp_path / "site_libs", R8_SITE_LIBS + ["quarto-html/engine.wasm", "quarto-html/data.json", "quarto-html/page.html", "quarto-html/noext"])
    assert third_party.uncovered_site_libs(site, components) == ["quarto-html/data.json", "quarto-html/engine.wasm", "quarto-html/noext", "quarto-html/page.html"]


def test_a_build_that_ships_the_docs_stops_when_site_libs_is_missing_and_one_without_docs_says_it_skips(profile_and_lock, tmp_path, monkeypatch, capsys):
    profile, lock_text = profile_and_lock
    stage = _stage(tmp_path, profile, monkeypatch, lock_text)
    with pytest.raises(build.BuildError) as error:
        build.write_third_party(profile, "container", "linux", stage, tmp_path / "dl", tmp_path / "work", docs_shipped=True)
    assert "site_libs" in str(error.value) and "missing" in str(error.value)
    (stage / "docs" / "_site").mkdir(parents=True)                                       # docs folder without site_libs: still a stop when the build ships docs
    with pytest.raises(build.BuildError):
        build.write_third_party(profile, "container", "linux", stage, tmp_path / "dl", tmp_path / "work")
    capsys.readouterr()
    build.write_third_party(profile, "container", "linux", stage, tmp_path / "dl", tmp_path / "work", docs_shipped=False)
    assert "not checked (this build ships no documentation)" in capsys.readouterr().out
