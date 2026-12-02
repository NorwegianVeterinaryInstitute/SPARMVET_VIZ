"""The Gallery Info panel in a real browser (D-0902, D-0917, D-0937; words PROVISIONAL).

For the chosen example the left sidebar shows an Info panel like HOME's, with the five fields (name, description, contact,
submission date, method source), the contact as a link to the issues of the repository, and the help line with the
CONTRIBUTING.md link. Browser test (qa), about 1 min.
Run: PYTHONPATH=. SPARMVET_APP_FEATURES=qa ./.venv/bin/python -m pytest app/tests/test_shiny_gallery_info.py -q
"""
from pathlib import Path

import yaml
from app.tests.conftest import shiny_app  # noqa: F401 - re-exports the fixture
from app.tests.test_shiny_gallery_filters import _idle, _open_gallery
from playwright.sync_api import Page

REPO = Path(__file__).resolve().parents[2]


def _info(example: str) -> dict:
    return yaml.safe_load((REPO / "assets/gallery_data" / example / "data_analysis_recipe.yaml").read_text(encoding="utf-8"))["info"]


def _open_info(page: Page):
    """The Info panel is closed on the first paint, as in HOME: open it like a user does."""
    page.locator("#nav_accordion").get_by_text("Info", exact=True).first.click()
    page.locator("#gallery_info_ui a").first.wait_for(timeout=30_000)


def test_the_info_panel_shows_the_five_fields_and_the_links(page: Page, shiny_app):
    _open_gallery(page, shiny_app.url)
    _open_info(page)
    chosen = page.eval_on_selector("#gallery_example_select", "e=>e.value")
    info = _info(chosen)
    panel = page.locator("#gallery_info_ui")
    text = panel.inner_text()
    for field in ("ui_label", "description", "submission_date"):
        assert str(info[field]).split("\n")[0].strip()[:30] in " ".join(text.split()) or str(info[field]) in text, field
    assert "Contact" in text and "Method source" in text
    contact = panel.locator(f"a[href='{info['contact']}']")
    assert contact.count() == 1 and contact.get_attribute("href") == "https://github.com/evezeyl/SPARMVET_VIZ/issues"
    assert panel.locator(f"a[href='{info['source_url']}']").count() == 1
    assert panel.locator("a[href$='CONTRIBUTING.md']").count() == 1


def test_another_example_shows_its_own_info(page: Page, shiny_app):
    _open_gallery(page, shiny_app.url)
    options = page.eval_on_selector_all("#gallery_example_select option", "e=>e.map(x=>x.value)")
    _open_info(page)
    other = options[-1]
    page.select_option("#gallery_example_select", other)
    _idle(page)
    page.wait_for_function(f"document.querySelector('#gallery_info_ui a[href=\"{_info(other)['source_url']}\"]')!==null", timeout=15_000)
