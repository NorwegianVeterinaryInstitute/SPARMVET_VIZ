"""The LaTeX of the release (D-1091): the pin, the installer, what the build puts in each flavour, how the app is told, and the judge of the smoke tests.

Headless and offline. What needs the real thing (an image, a browser, the Windows runner, the internet) is `assets/scripts/smoke_portable_release.py`, `smoke_release_image.py` and
`smoke_release_apptainer.py`, which now also export a PDF. One test here uses the real TinyTeX archives when a folder that holds them is named in SPARMVET_TINYTEX_CACHE
(the build's `_downloads` folder); it is skipped otherwise.

Run: PYTHONPATH=. ./.venv/bin/python -m pytest app/tests/test_release_latex.py -q
"""
from __future__ import annotations

import hashlib
import importlib.util
import io
import os
import re
import subprocess
import sys
import tarfile
import tempfile
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


build = _load("build_portable_release", ROOT / "assets" / "scripts" / "build_portable_release.py")
tex = sys.modules["tinytex_install"]
third_party = sys.modules["third_party"]
smoke = _load("smoke_portable_release", ROOT / "assets" / "scripts" / "smoke_portable_release.py")
PIN = ROOT / "release" / "tinytex.toml"


@pytest.fixture(scope="module")
def pin():
    return tex.load_pin(PIN)


# ---- the pin ----------------------------------------------------------------------------------------------------------------------------------------------------

def test_the_pin_names_both_platforms_with_a_sha256_and_every_extra_package_with_a_sha512(pin):
    for platform in ("linux", "windows"):
        entry = tex.archive_for(pin, platform)
        assert re.fullmatch(r"[0-9a-f]{64}", entry["sha256"]) and entry["url"].startswith("https://github.com/rstudio/tinytex-releases/releases/download/v")
        assert entry["file"] in entry["url"]
    extras = tex.extra_packages(pin)
    assert len(extras) >= 8
    for package in extras:
        assert re.fullmatch(r"[0-9a-f]{128}", package["sha512"]), package["name"]
        assert package["url"].endswith(f"/{package['name']}.tar.xz") and package["license"]
    assert len({p["name"] for p in extras}) == len(extras), "a package is listed once"
    assert {"caption", "microtype", "setspace"} <= {p["name"] for p in extras}, "the packages that Quarto's template and our report load and TinyTeX-1 lacks"


def test_the_pin_is_in_every_flavour_and_its_installer_next_to_launch_py(profile_stage):
    for flavour, stage in profile_stage.items():
        assert (stage / "tinytex.toml").is_file() and (stage / "tinytex_install.py").is_file(), flavour
        assert (stage / "launch.py").is_file()


@pytest.fixture(scope="module")
def profile_stage(tmp_path_factory):
    profile = build.load_profile()
    stages = {}
    for flavour in ("full", "source", "container"):
        stage = tmp_path_factory.mktemp(flavour) / "sparmvet-demo"
        stage.mkdir()
        build.stage_files(profile, flavour, stage)
        stages[flavour] = stage
    return stages


def test_the_pin_lists_only_what_a_platform_has(pin):
    assert any("xetex" in item for item in pin["prune"]["linux"])
    assert all("{bin}" in item or item.startswith(("texmf-var", "tlpkg")) for item in pin["prune"]["linux"])
    assert all(item.startswith("tlpkg") for item in pin["prune"]["windows"]), "nothing of the Windows programs is taken out (the Windows tree cannot be run on the build computer)"


def test_a_pin_with_a_missing_field_is_refused(pin):
    broken = {**pin, "linux": {"file": "x", "sha256": "ab"}}
    with pytest.raises(tex.TinyTexError, match="pins no TinyTeX archive"):
        tex.archive_for(broken, "linux")
    with pytest.raises(tex.TinyTexError, match="needs name, revision"):
        tex.extra_packages({**pin, "packages": {**pin["packages"], "extra": [{"name": "x"}]}})


# ---- verification ----------------------------------------------------------------------------------------------------------------------------------------------

def _fake_download(content: bytes):
    def download(url, target):
        target.write_bytes(content)
    return download


def test_a_download_with_another_sha256_is_removed_and_says_so(pin, tmp_path):
    with pytest.raises(tex.TinyTexError, match="does not match the SHA256"):
        tex.fetch_archive(pin, "linux", tmp_path, _fake_download(b"not tinytex"))
    assert not list(tmp_path.glob("*.tar.xz")), "the bad file is not kept, so it is never reused"


def test_a_cached_file_is_checked_too(pin, tmp_path):
    entry = tex.archive_for(pin, "linux")
    (tmp_path / entry["file"]).write_bytes(b"an old or planted file")
    with pytest.raises(tex.TinyTexError, match="does not match"):
        tex.fetch_archive(pin, "linux", tmp_path, _fake_download(b"never called"))


def test_a_cached_file_that_does_not_match_is_downloaded_again_once(pin, tmp_path):
    entry = tex.archive_for(pin, "linux")
    (tmp_path / entry["file"]).write_bytes(b"cut short")
    calls = []

    def wrong(url, target):
        calls.append(url)
        target.write_bytes(b"still wrong")
    with pytest.raises(tex.TinyTexError, match="does not match"):
        tex.fetch_archive(pin, "linux", tmp_path, wrong)
    assert len(calls) == 2 and not (tmp_path / entry["file"]).exists(), "downloaded again from each of the two sources once, then the problem is told (D-1119)"


def test_a_package_with_another_sha512_is_refused_and_a_missing_server_is_told_plainly(pin, tmp_path):
    package = tex.extra_packages(pin)[0]
    with pytest.raises(tex.TinyTexError, match="SHA512"):
        tex.fetch_extra(package, tmp_path, _fake_download(b"a newer revision"))
    def offline(url, target):
        raise OSError("no route")
    with pytest.raises(tex.TinyTexError, match="check the internet connection"):
        tex.fetch_extra(package, tmp_path / "other", offline)


def test_a_matching_download_is_kept(tmp_path):
    data = b"the right bytes"
    fake = {"version": "v1", "url": "https://example.invalid/{file}", "linux": {"file": "t.tar.xz", "sha256": hashlib.sha256(data).hexdigest(), "top": ".T", "bin": "b"}}
    assert tex.fetch_archive(fake, "linux", tmp_path, _fake_download(data)).read_bytes() == data


# ---- unpacking, links, pruning, extra packages -----------------------------------------------------------------------------------------------------------------

def _tinytex_tar(path: Path, bin_dir="x86_64-linux", with_lualatex=True):
    with tarfile.open(path, "w:xz") as bundle:
        def add(name, data=b"", mode=0o755):
            info = tarfile.TarInfo(name); info.size, info.mode = len(data), mode
            bundle.addfile(info, io.BytesIO(data))
        def link(name, target):
            info = tarfile.TarInfo(name); info.type, info.linkname = tarfile.SYMTYPE, target
            bundle.addfile(info)
        add(".TinyTeX/bin/%s/luahbtex" % bin_dir, b"ENGINE")
        if with_lualatex:
            link(".TinyTeX/bin/%s/lualatex" % bin_dir, "luahbtex")
        link(".TinyTeX/bin/%s/xelatex" % bin_dir, "xetex")
        add(".TinyTeX/bin/%s/xetex" % bin_dir, b"X" * 10)
        link(".TinyTeX/bin/%s/gone" % bin_dir, "../../nowhere")
        add(".TinyTeX/texmf-dist/ls-R", b"")
        add(".TinyTeX/texmf-local/ls-R", b"% ls-R\n", 0o644)
        add(".TinyTeX/tlpkg/texlive.tlpdb", b"name latex\nrevision 1\n\nname tools\nrevision 2\n", 0o644)
        add(".TinyTeX/tlpkg/installer/install-tl", b"x")


def _small_pin(archive: Path):
    return {"version": "v1", "texlive": "2026", "texlive_source": "https://example.invalid/src", "url": "https://example.invalid/{file}",
            "linux": {"file": archive.name, "sha256": tex.sha256_of(archive), "top": ".TinyTeX", "bin": "x86_64-linux"},
            "packages": {"repository": "https://example.invalid/{name}.tar.xz", "extra": []},
            "prune": {"linux": ["bin/{bin}/xetex", "bin/{bin}/xelatex", "tlpkg/installer"]}}


def test_unpack_keeps_no_top_folder_and_finds_lualatex(tmp_path):
    archive = tmp_path / "tt.tar.xz"
    _tinytex_tar(archive)
    tex.unpack(archive, tmp_path / "rel" / "tinytex", "linux", _small_pin(archive))
    assert tex.tex_bin(tmp_path / "rel") == tmp_path / "rel" / "tinytex" / "bin" / "x86_64-linux"
    assert not list((tmp_path / "rel").glob("_*")), "no work folder is left"


def test_an_archive_without_lualatex_or_without_its_top_folder_is_refused(tmp_path):
    archive = tmp_path / "tt.tar.xz"
    _tinytex_tar(archive, with_lualatex=False)
    with pytest.raises(tex.TinyTexError, match="no lualatex"):
        tex.unpack(archive, tmp_path / "rel" / "tinytex", "linux", _small_pin(archive))
    other = _small_pin(archive)
    other["linux"]["top"] = "TinyTeX"
    with pytest.raises(tex.TinyTexError, match="holds no folder 'TinyTeX'"):
        tex.unpack(archive, tmp_path / "rel2" / "tinytex", "linux", other)


def test_links_become_copies_and_a_link_to_nowhere_is_removed(tmp_path):
    archive = tmp_path / "tt.tar.xz"
    _tinytex_tar(archive)
    pin = _small_pin(archive)
    tex.unpack(archive, tmp_path / "rel" / "tinytex", "linux", pin)
    tree = tmp_path / "rel" / "tinytex"
    notes = tex.dereference_links(tree)
    program = tree / "bin" / "x86_64-linux" / "lualatex"
    assert program.is_file() and not program.is_symlink() and program.read_bytes() == b"ENGINE", "a program that picks its format by the name it is called with stays under that name"
    assert not (tree / "bin" / "x86_64-linux" / "gone").exists() and any("removed" in n for n in notes)
    assert not [p for p in tree.rglob("*") if p.is_symlink()]


def test_prune_takes_out_exactly_what_the_pin_lists_and_stops_on_a_name_that_is_not_there(tmp_path):
    archive = tmp_path / "tt.tar.xz"
    _tinytex_tar(archive)
    pin = _small_pin(archive)
    tex.unpack(archive, tmp_path / "rel" / "tinytex", "linux", pin)
    tree = tmp_path / "rel" / "tinytex"
    removed = tex.prune(tree, pin, "linux")
    assert removed == ["bin/x86_64-linux/xetex", "bin/x86_64-linux/xelatex", "tlpkg/installer"]
    assert (tree / "bin" / "x86_64-linux" / "luahbtex").is_file() and not (tree / "tlpkg" / "installer").exists()
    with pytest.raises(tex.TinyTexError, match="not in the TinyTeX archive"):
        tex.prune(tree, pin, "linux")


def _package_tar(path: Path, name="caption", files=None, record=True):
    files = files if files is not None else {f"tex/latex/{name}/{name}.sty": b"\\ProvidesPackage{x}", f"tex/latex/{name}/{name}.lua": b"return 1"}
    with tarfile.open(path, "w:xz") as bundle:
        everything = dict(files)
        if record:
            everything[f"tlpkg/tlpobj/{name}.tlpobj"] = f"name {name}\ncategory Package\nrevision 7\n".encode()
        for member, data in everything.items():
            info = tarfile.TarInfo(member); info.size = len(data)
            bundle.addfile(info, io.BytesIO(data))


def _tree(tmp_path, newline=b"\n"):
    tree = tmp_path / "tinytex"
    (tree / "tlpkg").mkdir(parents=True)
    (tree / "tlpkg" / "texlive.tlpdb").write_bytes(newline.join([b"name latex", b"revision 1", b"", b"name tools", b"revision 2", b""]))
    (tree / "texmf-local" / "tex").mkdir(parents=True)
    (tree / "texmf-local" / "ls-R").write_text("% stale\n", encoding="utf-8")
    return tree


def test_an_extra_package_lands_in_texmf_local_is_listed_in_ls_r_and_in_the_database(tmp_path):
    tree, archive = _tree(tmp_path), tmp_path / "caption.tar.xz"
    _package_tar(archive)
    package = {"name": "caption", "revision": 7}
    written = tex.install_extra(tree, package, archive)
    tex.write_ls_r(tree / "texmf-local")
    assert (tree / "texmf-local" / "tex" / "latex" / "caption" / "caption.sty").is_file()
    assert (tree / "tlpkg" / "tlpobj" / "caption.tlpobj").is_file() and "texmf-local/tex/latex/caption/caption.lua" in written
    ls_r = (tree / "texmf-local" / "ls-R").read_text(encoding="utf-8")
    assert "./tex/latex/caption:" in ls_r and "caption.sty" in ls_r, "kpathsea trusts ls-R: a file that is not in it is never found"
    assert "% stale" not in ls_r
    assert "name caption" in (tree / "tlpkg" / "texlive.tlpdb").read_text(encoding="utf-8")
    assert tex.installed_packages(tree)["caption"]["revision"] == "7" and tex.installed_packages(tree)["tools"]["revision"] == "2"


def test_a_windows_database_keeps_its_line_ends(tmp_path):
    tree, archive = _tree(tmp_path, b"\r\n"), tmp_path / "c.tar.xz"
    _package_tar(archive)
    tex.install_extra(tree, {"name": "caption", "revision": 7}, archive)
    data = (tree / "tlpkg" / "texlive.tlpdb").read_bytes()
    assert b"name caption\r\n" in data and b"\n" not in data.replace(b"\r\n", b"")


def test_a_package_archive_with_an_unsafe_path_or_no_record_or_a_known_name_is_refused(tmp_path):
    tree = _tree(tmp_path)
    bad = tmp_path / "bad.tar.xz"
    _package_tar(bad, files={"../evil.sty": b"x"})
    with pytest.raises(tex.TinyTexError, match="unsafe path"):
        tex.install_extra(tree, {"name": "caption", "revision": 7}, bad)
    assert not (tmp_path / "evil.sty").exists()
    norecord = tmp_path / "n.tar.xz"
    _package_tar(norecord, record=False)
    with pytest.raises(tex.TinyTexError, match="no tlpkg/tlpobj"):
        tex.install_extra(_tree(tmp_path / "t2"), {"name": "caption", "revision": 7}, norecord)
    ok = tmp_path / "ok.tar.xz"
    _package_tar(ok, name="tools")
    with pytest.raises(tex.TinyTexError, match="already in the database"):
        tex.install_extra(_tree(tmp_path / "t3"), {"name": "tools", "revision": 7}, ok)


def test_ls_r_has_the_format_mktexlsr_writes(tmp_path):
    (tmp_path / "a" / "b").mkdir(parents=True)
    (tmp_path / "a" / "b" / "f.sty").write_text("x")
    (tmp_path / "top.cfg").write_text("x")
    assert tex.ls_r_text(tmp_path) == "\n".join([tex.LS_R_HEADER, "", "./:", "a", "ls-R", "top.cfg", "", "./a:", "b", "", "./a/b:", "f.sty", ""])


def test_ls_r_matches_the_one_a_real_tinytex_tree_wrote_for_its_texmf_local():
    real = os.environ.get("SPARMVET_TINYTEX_TREE")
    if not real:
        pytest.skip("SPARMVET_TINYTEX_TREE (an unpacked TinyTeX folder) is not set")
    folder = Path(real) / "texmf-local"
    assert tex.ls_r_text(folder) == (folder / "ls-R").read_text(encoding="utf-8")


# ---- the environment of the app ---------------------------------------------------------------------------------------------------------------------------------

def _stage_tree(tmp_path, program="lualatex"):
    bin_dir = tmp_path / "tinytex" / "bin" / "x86_64-linux"
    bin_dir.mkdir(parents=True)
    (bin_dir / program).write_text("x")
    (tmp_path / "tinytex" / "texmf-var").mkdir()
    return bin_dir


def test_the_release_latex_comes_first_and_the_variables_of_the_computer_are_taken_away(tmp_path):
    bin_dir = _stage_tree(tmp_path)
    env = {"PATH": "/decoy:/usr/bin", "TEXINPUTS": "/evil:", "TEXMFHOME": "/home/me/texmf", "TEXMFCNF": "/etc/texmf", "HOME": "/h", "OSFONTDIR": "/usr/share/fonts"}
    assert tex.put_on_path(tmp_path, env) == bin_dir
    assert env["PATH"].split(os.pathsep)[0] == str(bin_dir) and env["PATH"].split(os.pathsep)[1] == "/decoy"
    assert not {"TEXINPUTS", "TEXMFHOME", "TEXMFCNF"} & set(env) and env["HOME"] == "/h"
    assert env[tex.ENVIRONMENT_MARK] == str(tmp_path / "tinytex")
    assert env["OSFONTDIR"] == str(tmp_path / "tinytex" / "no-system-fonts"), "the fonts of the computer are not indexed (minutes) and cannot change the PDF"
    assert "TEXMFVAR" not in env, "a writable tree keeps its own caches"


def test_a_read_only_tree_gets_a_writable_place_for_the_font_cache(tmp_path):
    _stage_tree(tmp_path)
    if os.geteuid() == 0:
        pytest.skip("root can write everywhere")
    os.chmod(tmp_path / "tinytex" / "texmf-var", 0o555)
    try:
        env = {"PATH": "/usr/bin"}
        tex.put_on_path(tmp_path, env)
        cache = Path(env["TEXMFVAR"])
        assert cache.is_dir() and os.access(cache, os.W_OK) and cache.parent == Path(tempfile.gettempdir())
        assert tex.is_read_only_tree(tmp_path)
    finally:
        os.chmod(tmp_path / "tinytex" / "texmf-var", 0o755)


def test_without_the_tex_folder_nothing_changes_and_the_start_text_says_so(tmp_path):
    env = {"PATH": "/usr/bin", "TEXINPUTS": "x"}
    assert tex.put_on_path(tmp_path, env) is None and env == {"PATH": "/usr/bin", "TEXINPUTS": "x"}
    assert "PDF report" in tex.prepare(tmp_path)


def test_the_first_start_of_the_uv_way_fetches_and_a_failure_is_one_plain_line(tmp_path, monkeypatch):
    def fail(root, platform=None, **_):
        raise tex.TinyTexError("TinyTeX could not be downloaded from https://x (no route). Check the internet connection and try again.")
    monkeypatch.setattr(tex, "install", fail)
    line = tex.prepare(tmp_path, fetch=True)
    assert line.startswith("LaTeX is not installed:") and "internet" in line
    calls = []
    def ok(root, platform=None, **_):
        calls.append(platform)
        _stage_tree(root)
    monkeypatch.setattr(tex, "install", ok)
    monkeypatch.setenv("PATH", "/usr/bin")
    assert tex.prepare(tmp_path / "again", fetch=True) is None and calls == [None]
    os.environ["PATH"] = "/usr/bin"


def test_the_windows_archive_needs_a_7zip_program_off_windows_and_is_unpacked_with_it(tmp_path, monkeypatch):
    archive = tmp_path / "TinyTeX-1-windows-v1.exe"
    archive.write_bytes(b"MZ")
    monkeypatch.setattr(tex, "sevenzip", lambda: None)
    if os.name != "nt":
        with pytest.raises(tex.TinyTexError, match="no 7-Zip program"):
            tex.extract_windows_archive(archive, tmp_path / "w")
    seen = []
    monkeypatch.setattr(tex, "sevenzip", lambda: "/usr/bin/7z")
    tex.extract_windows_archive(archive, tmp_path / "w", run=lambda cmd, **kw: seen.append(cmd) or subprocess.CompletedProcess(cmd, 0, "", ""))
    assert seen[0][:3] == ["/usr/bin/7z", "x", "-y"] and seen[0][3] == f"-o{tmp_path / 'w'}"
    with pytest.raises(tex.TinyTexError, match="Unpacking"):
        tex.extract_windows_archive(archive, tmp_path / "w", run=lambda cmd, **kw: subprocess.CompletedProcess(cmd, 2, "", "bad archive"))


# ---- the call of Quarto -----------------------------------------------------------------------------------------------------------------------------------------

def test_quarto_is_told_not_to_install_packages_only_for_the_pdf_of_a_release():
    from app.modules import report_render as rr
    release = rr.render_command("/t/report.qmd", "pdf", {rr.TINYTEX_ENV: "/r/tinytex"})
    assert release[-2:] == ["-M", "latex-auto-install:false"] and release[:3] == ["quarto", "render", "/t/report.qmd"]
    assert "-M" not in rr.render_command("/t/report.qmd", "pdf", {}), "a developer's own TeX keeps Quarto's automatic install"
    assert "-M" not in rr.render_command("/t/report.qmd", "html", {rr.TINYTEX_ENV: "/r/tinytex"})
    assert rr.render_timeout("pdf") > rr.render_timeout("html") >= 120
    assert rr.TINYTEX_ENV == tex.ENVIRONMENT_MARK and rr.NO_AUTO_INSTALL == tex.QUARTO_LATEX_FLAG, "the app and the release say the same words"


def test_the_export_uses_that_call():
    source = (ROOT / "app" / "handlers" / "export_handlers.py").read_text(encoding="utf-8")
    assert "render_command(str(qmd_tmp), out_ext, os.environ)" in source and "timeout=render_timeout(out_ext)" in source
    assert '["quarto", "render", str(qmd_tmp)' not in source


# ---- the build ------------------------------------------------------------------------------------------------------------------------------------------------

def test_the_build_installs_the_latex_for_full_and_container_and_only_the_pin_for_the_uv_way():
    text = (ROOT / "assets" / "scripts" / "build_portable_release.py").read_text(encoding="utf-8")
    assert 'if args.flavour in ("full", "container"):\n        print(f"LaTeX' in text
    assert 'f in ("python", "quarto", "tinytex", "chromium")' in text, "the third-party folders are not searched for paths of the build machine"


def test_licences_of_the_tex_packages_are_written_per_package(tmp_path):
    tree = _tree(tmp_path)
    (tree / "LICENSE.TL").write_text("tl"); (tree / "LICENSE.CTAN").write_text("ctan")
    archive = tmp_path / "c.tar.xz"
    _package_tar(archive)
    tex.install_extra(tree, {"name": "caption", "revision": 7}, archive)
    dest = tmp_path / "out"; dest.mkdir()
    files = third_party.write_texlive(dest, tree, tex.installed_packages(tree), [{"name": "caption", "license": "lppl1.3"}])
    table = (dest / "texlive" / "texlive-packages.txt").read_text(encoding="utf-8")
    assert re.search(r"^caption\s+7\s+lppl1.3\s+added to the TinyTeX archive", table, re.M) and re.search(r"^tools\s+2", table, re.M)
    assert "LICENSE.TL" in files and (dest / "texlive" / "LICENSE.CTAN").is_file()
    (tree / "LICENSE.TL").unlink()
    with pytest.raises(third_party.ThirdPartyError, match="LICENSE.TL"):
        third_party.write_texlive(dest, tree, {}, [])


def test_the_components_name_tex_live_with_its_texts_and_a_source_pointer():
    components = third_party.load_components(ROOT / "release" / "third_party" / "components.toml")
    item = next(c for c in components if c["kind"] == "tinytex")
    assert item["copyleft"] == "gpl" and tex.load_pin(PIN)["texlive_source"] in item["source"], "the source offer names the source release the pin names"
    for name in item["texts"]:
        assert (ROOT / "release" / "third_party" / "texts" / name).stat().st_size > 1000, name
    intro = (ROOT / "release" / "third_party" / "intro.md").read_text(encoding="utf-8")
    assert "TeX Live" in intro and "texlive/" in intro


# ---- the judge of the smoke tests can fail -------------------------------------------------------------------------------------------------------------------

def _report(**changes):
    locked = {f"lib{i}": f"1.{i}" for i in range(40)}
    root = "/r"
    report = {"executable": "/r/python/bin/python3", "prefix": "/r/python", "base_prefix": "/r/python", "flags": {"isolated": 1, "no_user_site": 1, "ignore_environment": 1, "utf8_mode": 1},
              "pythonpath_env": root, "sys_path": [root, "/r/python/lib"], "modules": {"app": {"file": "/r/app/__init__.py"}}, "distributions": locked,
              "quarto": "/r/quarto/bin/quarto", "lualatex": "/r/tinytex/bin/x86_64-linux/lualatex", "tex_environment": {"SPARMVET_TINYTEX": "/r/tinytex", "OSFONTDIR": "/r/tinytex/no-system-fonts"},
              "chromium": {"QUARTO_CHROMIUM": "/r/chromium/chrome-headless-shell", "SPARMVET_CHROMIUM": "/r/chromium/chrome-headless-shell", "CHROME_PATH": None, "PUPPETEER_EXECUTABLE_PATH": None}}
    report.update(changes)
    return report, locked


def test_the_smoke_judge_accepts_the_release_latex_and_refuses_another_one_or_a_leaked_variable():
    report, locked = _report()
    assert smoke.isolation_problems(report, ["/r"], locked) == []
    report, locked = _report(lualatex="/usr/bin/lualatex")
    assert any("not the one of the release" in p and "LaTeX" in p for p in smoke.isolation_problems(report, ["/r"], locked))
    report, locked = _report(lualatex=None)
    assert any("LaTeX is not on the PATH" in p for p in smoke.isolation_problems(report, ["/r"], locked))
    report, locked = _report(tex_environment={"SPARMVET_TINYTEX": "/r/tinytex", "TEXINPUTS": "/home/me/tex:"})
    assert any("TEXINPUTS" in p for p in smoke.isolation_problems(report, ["/r"], locked))


def test_the_decoy_tex_is_first_on_the_path_and_leaves_its_mark_when_run(tmp_path):
    decoy = smoke.make_decoy_quarto(tmp_path)
    for name in ("lualatex", "pdflatex", "xelatex", "tlmgr"):
        assert os.access(decoy["folder"] / name, os.X_OK)
    assert not decoy["tex_marker"].exists()
    subprocess.run([str(decoy["folder"] / "lualatex")], capture_output=True)
    assert decoy["tex_marker"].exists() and not decoy["marker"].exists()


def test_the_smoke_export_checks_a_real_pdf_for_each_report_format():
    source = (ROOT / "assets" / "scripts" / "smoke_portable_release.py").read_text(encoding="utf-8")
    assert 'formats: Iterable[str] = ("html", "pdf", "docx")' in source and 'data.startswith(b"%PDF-")' in source and "report_RENDER_FAILED" in source
    for script in ("smoke_release_image.py", "smoke_release_apptainer.py"):
        text = (ROOT / "assets" / "scripts" / script).read_text(encoding="utf-8")
        assert "export_and_check_report(page" in text, "they use the same export check, so they check the PDF too"
    image = (ROOT / "assets" / "scripts" / "smoke_release_image.py").read_text(encoding="utf-8")
    assert 'formats: Iterable[str] = ("html", "pdf", "docx")' in image, "the first visit of the image smoke test exports all three formats; only the variables runs ask for html (CONTAINER-PATHS-1)"


# ---- the real archives (only when the build's download folder is named) -----------------------------------------------------------------------------------------------

def test_the_real_linux_tree_has_lualatex_the_extra_packages_and_finds_them(tmp_path):
    cache = os.environ.get("SPARMVET_TINYTEX_CACHE")
    if not cache or sys.platform != "linux":
        pytest.skip("SPARMVET_TINYTEX_CACHE (the folder with the downloaded archives) is not set")
    program = tex.install(tmp_path, "linux", Path(cache), PIN)
    tree = tmp_path / "tinytex"
    assert (program / "lualatex").is_file() and not (program / "lualatex").is_symlink()
    assert not [p for p in tree.rglob("*") if p.is_symlink()] and not (program / "xetex").exists()
    env = {"PATH": "/usr/bin"}
    tex.put_on_path(tmp_path, env)
    for found, name in (("-format=tex", "caption.sty"), ("-format=lua", "microtype.lua"), ("-format=tex", "article.cls")):
        result = subprocess.run(["kpsewhich", found, name], capture_output=True, text=True, env=env)
        assert result.stdout.strip().startswith(str(tree)), f"{name}: {result.stdout!r} {result.stderr!r}"
    version = subprocess.run(["lualatex", "--version"], capture_output=True, text=True, env=env)
    assert "LuaHBTeX" in version.stdout
    names = tex.installed_packages(tree)
    assert {"caption", "microtype", "luatex", "unicode-math"} <= set(names)


def test_install_extras_downloads_checks_installs_and_rewrites_ls_r_once_at_the_end(tmp_path):
    source = tmp_path / "src.tar.xz"
    _package_tar(source, name="caption")
    data = source.read_bytes()
    pin = {"packages": {"repository": "https://example.invalid/{name}.tar.xz",
                        "extra": [{"name": "caption", "revision": 7, "license": "lppl1.3", "sha512": hashlib.sha512(data).hexdigest()}]}}
    tree = _tree(tmp_path)
    rows = tex.install_extras(tree, pin, tmp_path / "cache", _fake_download(data))
    assert [r["name"] for r in rows] == ["caption"]
    assert "caption.sty" in (tree / "texmf-local" / "ls-R").read_text(encoding="utf-8"), "a package that is not in ls-R is not found by TeX"
    bad = dict(pin, packages={**pin["packages"], "extra": [{**pin["packages"]["extra"][0], "sha512": "0" * 128}]})
    with pytest.raises(tex.TinyTexError, match="SHA512"):
        tex.install_extras(_tree(tmp_path / "other"), bad, tmp_path / "cache2", _fake_download(data))


def test_the_uv_way_fetches_tinytex_as_well_as_quarto_in_the_scripts_and_in_the_smoke_test(tmp_path):
    for script in ("start-uv.sh", "start-uv.bat"):
        text = (ROOT / "release" / script).read_text(encoding="utf-8")
        assert "launch.py --fetch-quarto --fetch-tinytex" in text, script
    command = smoke.start_command(tmp_path, 8000)
    assert "--fetch-quarto" in command and "--fetch-tinytex" in command


def test_a_release_start_without_the_latex_says_so_in_the_start_text(tmp_path):
    sys.path.insert(0, str(ROOT / "release"))
    try:
        import launch
    finally:
        sys.path.remove(str(ROOT / "release"))
    args = launch.parse_args(["--fetch-tinytex", "--check"])
    assert args.fetch_tinytex is True and launch.parse_args([]).fetch_tinytex is False


def test_every_browser_a_computer_may_have_is_a_decoy_on_the_path_and_leaves_its_mark_when_run(tmp_path):
    """D-1106: Quarto looks for google-chrome and chromium-browser on the PATH (and Chrome or Edge in the Windows registry) when QUARTO_CHROMIUM does not name a program; the smoke tests put a decoy
    for each of them first on the PATH, so a render that does not use the browser of the release fails or leaves the mark."""
    decoy = smoke.make_decoy_quarto(tmp_path)
    assert set(smoke.BROWSER_NAMES) >= {"google-chrome", "chromium-browser", "chromium", "chrome", "msedge", "microsoft-edge"}
    for name in smoke.BROWSER_NAMES:
        assert os.access(decoy["folder"] / name, os.X_OK), name
        decoy["browser_marker"].unlink(missing_ok=True)
        subprocess.run([str(decoy["folder"] / name)], capture_output=True)
        assert decoy["browser_marker"].exists() and not decoy["tex_marker"].exists(), name
