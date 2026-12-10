"""The register of dependencies names every pinned non-Python dependency of the release (D-1092).

Quarto and LaTeX were missed once because `uv.lock` lists only Python packages. `docs/deployment/dependencies.qmd` is the one list of everything the app depends on; this test
fails when something is pinned in the repository and the register has no line for it, and when the register is not reachable from the places a reader starts at.
Headless, offline. Run: PYTHONPATH=. ./.venv/bin/python -m pytest app/tests/test_dependency_register.py -q
"""
from __future__ import annotations

import re
import tomllib
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
REGISTER = ROOT / "docs" / "deployment" / "dependencies.qmd"
TEXT = REGISTER.read_text(encoding="utf-8")
LOWER = TEXT.lower()
NOT_DEPENDENCY_PINS = {"profile.toml", "container_settings.yaml", "sparmvet_settings.yaml"}


def _toml(path: Path) -> dict:
    return tomllib.loads(path.read_text(encoding="utf-8"))


def test_every_pin_file_of_the_release_is_named_in_the_register():
    pins = sorted(p.name for p in (ROOT / "release").glob("*.toml") if p.name not in NOT_DEPENDENCY_PINS)
    assert {"quarto.toml", "tinytex.toml", "chromium.toml"} <= set(pins), "the pins this test knows about"
    missing = [name for name in pins if f"release/{name}" not in TEXT]
    assert not missing, f"a pinned dependency without a line in docs/deployment/dependencies.qmd: {missing}"


def test_quarto_and_tinytex_versions_and_every_added_tex_package_are_in_the_register():
    quarto, tinytex = _toml(ROOT / "release" / "quarto.toml"), _toml(ROOT / "release" / "tinytex.toml")
    assert quarto["version"] in TEXT, "the Quarto version of the pin"
    assert tinytex["version"].lstrip("v") in TEXT or tinytex["version"] in TEXT, "the TinyTeX version of the pin"
    assert f"TeX Live {tinytex['texlive']}" in TEXT
    packages = [item["name"] for item in tinytex["packages"]["extra"]]
    assert packages, "the pin adds packages"
    named = [name for name in packages if name in LOWER]
    assert len(named) >= 3 and "texlive-packages.txt" in TEXT, "the register points at the per-package list (texlive-packages.txt) and names examples of the packages"


def test_the_python_version_the_vendored_files_and_the_base_image_are_in_the_register():
    profile = _toml(ROOT / "release" / "profile.toml")
    assert f"CPython {profile['release']['python']}" in TEXT
    manifest = (ROOT / "app" / "src" / "www" / "vendor" / "VENDOR_MANIFEST.md").read_text(encoding="utf-8")
    for row in re.findall(r"^\| `([^`]+)` .*?\| ([0-9][0-9.]*) \|", manifest, re.M):
        assert row[1] in TEXT, f"the vendored file {row[0]} {row[1]} is in VENDOR_MANIFEST.md and not in the register"
    dockerfile = (ROOT / "assets" / "containers" / "Dockerfile").read_text(encoding="utf-8")
    image = re.search(r"^FROM (\S+?)@sha256:", dockerfile, re.M).group(1)
    assert image in TEXT, "the base image of the Dockerfile"


def test_every_component_the_licence_table_lists_outside_python_packages_is_named():
    components = _toml(ROOT / "release" / "third_party" / "components.toml")["component"]
    for item in components:
        if item["kind"] in ("quarto", "tinytex", "chromium", "image", "app"):
            first = item["name"].split(" (")[0].split(" and ")[0].lower()
            if item["kind"] == "quarto" and item["id"] not in ("quarto", "pandoc", "deno", "typst", "dart-sass", "esbuild"):
                continue                       # the library names inside Quarto are in its entry of the licence list, not each in the register
            assert first.split()[0] in LOWER, f"the component {item['name']} of the licence list is not in the register"


def test_the_register_says_what_needs_the_internet_and_which_way_works_without():
    assert "full zip** needs the internet **never**" in TEXT
    assert "when uv is installed and at the first start" in TEXT and "Without internet use the full zip" in TEXT


@pytest.mark.parametrize("where", ["docs/_quarto.yml", "README.md", "docs/deployment/release_howto.qmd"])
def test_the_register_is_linked_where_a_reader_starts(where):
    assert "dependencies.qmd" in (ROOT / where).read_text(encoding="utf-8"), where


def test_every_row_of_the_register_table_has_all_its_columns():
    rows = [line for line in TEXT.splitlines() if line.startswith("| ") and not line.startswith("|---")]
    header, body = rows[0], rows[1:]
    columns = header.count("|") - 1
    assert columns == 8 and len(body) >= 8
    assert all(row.count("|") - 1 == columns for row in body), "a row with a missing or extra column"


def test_the_toolchain_rules_have_a_row_for_quarto_and_for_latex():
    rules = (ROOT / ".claude" / "rules" / "rules_toolchain.md").read_text(encoding="utf-8")
    assert "| Quarto 1.8.27" in rules and "| TinyTeX (TeX Live 2026)" in rules and "dependencies.qmd" in rules


def test_the_tester_guide_says_the_uv_way_needs_the_internet_and_the_full_zip_does_not():
    guide = (ROOT / "docs" / "deployment" / "_tester_guide.md").read_text(encoding="utf-8")
    assert "again at the first start" in guide and "Without internet, choose way A" in guide
    assert "works with no internet" in guide


def test_the_browser_version_the_system_libraries_and_the_size_explanation_are_in_the_register():
    browser = _toml(ROOT / "release" / "chromium.toml")
    assert browser["version"] in TEXT and "chrome-headless-shell" in TEXT and "release/chromium.toml" in TEXT
    assert "System libraries of that browser" in TEXT and "THIRD_PARTY_LICENSES/chromium/" in TEXT
    assert "Why the download is large" in TEXT and "no dependency can be missing" in TEXT


def test_the_guide_and_the_readme_say_what_is_shipped_and_why_it_is_large():
    guide = (ROOT / "docs" / "deployment" / "_tester_guide.md").read_text(encoding="utf-8")
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    for word in ("Python", "Quarto", "Pandoc", "LaTeX", "Chromium", "documentation", "why it is large"):
        assert word in guide, word
    assert "nothing else has to be installed" in readme and "Chromium" in readme
