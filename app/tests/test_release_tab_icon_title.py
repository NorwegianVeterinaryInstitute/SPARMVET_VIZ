"""D-1113 (the tab icon is made from the institute's logo) and D-1116 (the page has a title): the tab of the browser.

Headless. Run: PYTHONPATH=. ./.venv/bin/python -m pytest app/tests/test_release_tab_icon_title.py -q
"""
from __future__ import annotations

import re
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
LOGO = ROOT / "testing" / "branding" / "logo-no.svg"
ICON = ROOT / "release" / "tab_icon.svg"


def _paths(text: str) -> list[str]:
    return re.findall(r"<path .*?/>", text, flags=re.S)


def test_the_tab_icon_is_the_emblem_of_the_logo_and_nothing_else():
    """No new artwork: the icon holds exactly the paths of the logo that lie left of the wordmark, byte for byte, in a viewBox that shows only them."""
    logo, icon = _paths(LOGO.read_text(encoding="utf-8")), _paths(ICON.read_text(encoding="utf-8"))
    assert icon and len(icon) < len(logo)
    assert icon == logo[:len(icon)], "every path of the icon is a path of the logo, in the logo's order"
    assert all(float(re.search(r'd="M([0-9.]+)', p).group(1)) < 55 for p in icon), "no path of the wordmark"
    assert all(float(re.search(r'd="M([0-9.]+)', p).group(1)) >= 55 for p in logo[len(icon):]), "every path that is left out belongs to the wordmark"
    assert re.search(r'viewBox="0 0 49\.\d+ 64"', ICON.read_text(encoding="utf-8"))


def test_the_page_has_the_title_of_the_app_in_every_deployment():
    from htmltools import HTMLDocument
    from app.src import ui as app_ui
    html = HTMLDocument(app_ui.app_ui).render()["html"]
    assert "<title>SPARMVET-VIZ</title>" in html
    assert app_ui.PAGE_TITLE == "SPARMVET-VIZ"


def test_the_tab_icon_of_the_deployment_comes_before_the_banner_logo_before_none():
    from app.src import ui as app_ui
    assert app_ui.favicon_href("", "") == "data:,"
    assert app_ui.favicon_href("data:logo", "") == "data:logo"
    assert app_ui.favicon_href("data:logo", "data:icon") == "data:icon"
    assert app_ui.favicon_href("", "data:icon") == "data:icon"


def test_the_release_settings_name_the_icon_and_the_build_ships_it():
    import tomllib
    profile = tomllib.loads((ROOT / "release" / "profile.toml").read_text(encoding="utf-8"))
    shipped = {f["dest"]: f["src"] for f in profile["file"]}
    assert shipped.get("branding/tab_icon.svg") == "release/tab_icon.svg"
    for name in ("sparmvet_settings.yaml", "container_settings.yaml", "examples/sparmvet_settings.example.yaml"):
        settings = yaml.safe_load((ROOT / "release" / name).read_text(encoding="utf-8"))
        assert settings["branding"]["tab_icon"] == "branding/tab_icon.svg", name


def test_the_settings_of_the_release_give_the_tab_an_icon_without_a_logo_on_the_page(tmp_path):
    """The icon is its own key: naming it must not put the logo in the banner of the page."""
    from app.src.bootloader import Bootloader
    boot = Bootloader.__new__(Bootloader)
    boot.deployment_config = {"branding": {"tab_icon": "branding/tab_icon.svg"}}
    assert boot.get_tab_icon() == "branding/tab_icon.svg" and boot.get_ui_banner() is None
    boot.deployment_config = {"branding": {"tab_icon": 5}}
    assert boot.get_tab_icon() == ""
    boot.deployment_config = {}
    assert boot.get_tab_icon() == ""


def test_a_real_icon_file_is_embedded_in_the_page_as_an_image_that_the_tab_can_show(monkeypatch):
    from app.src import ui as app_ui
    monkeypatch.chdir(ROOT / "release")
    src = app_ui._resolve_logo_src("tab_icon.svg")
    assert src.startswith("data:image/svg+xml;base64,")
