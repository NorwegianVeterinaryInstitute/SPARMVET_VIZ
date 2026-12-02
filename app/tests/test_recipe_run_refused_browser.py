"""A Restore that needs a copy of the recipe the app does not have is refused, in a real browser (session register slice S6b; D-0721; FOR_EVE items 17 and 19; the refusal is PROVISIONAL).

The session is seeded as saved on another version of the demo recipe and the app holds NO copy of that version. Restore is refused with one plain notice, nothing is applied, the view
keeps the recipe on disk (no banner, the groups carry the names of the recipe on disk). Its own file: two tests of one file share one app process (see `test_recipe_run_browser.py`).

Run: PYTHONPATH=. SPARMVET_APP_FEATURES=qa ./.venv/bin/python -m pytest app/tests/test_recipe_run_refused_browser.py -q
"""
import shutil

import pytest
from playwright.sync_api import Page, expect
from shiny.run import ShinyAppProc

from app.tests.conftest import shiny_app  # noqa: F401 — re-exports fixture
from app.tests.test_recipe_run_browser import _LAUNCH_APP_FEATURES, COPY_GROUP, DISK_GROUP, _group_tabs, _seed
from app.tests.test_shiny_session_restore import _RECORD_NOTICES, _free, _notices, _show_card
from app.tests.test_shiny_smoke import _INTERACTIVE_APP_FEATURES, _load_data_analysis_recipe, _wait_shiny

@pytest.mark.skipif(_LAUNCH_APP_FEATURES not in _INTERACTIVE_APP_FEATURES, reason="Session Management panel only present for interactive app features files")
def test_a_restore_that_needs_a_copy_the_app_does_not_have_is_refused_in_the_browser(page: Page, shiny_app: ShinyAppProc, tmp_path):
    from app.modules.session_manager import SessionManager
    from app.src.bootloader import bootloader
    sm = SessionManager(bootloader.get_location("user_data"))
    key = _seed(sm, tmp_path, "s6b_no_copy", with_copy=False)
    try:
        _load_data_analysis_recipe(page, shiny_app.url)
        page.evaluate(_RECORD_NOTICES)
        page.locator("#nav_accordion").get_by_text("Session Management").first.click()
        _wait_shiny(page)
        page.wait_for_selector("#session_groups_accordion", timeout=10_000)
        button = f"#session_restore_{key}"
        _show_card(page, "s6b_no_copy", button)
        page.locator(button).click()
        _notices(page, "refused without a copy", "Nothing was restored", 1)
        _free(page, "refused without a copy")
        expect(page.locator("#home_recipe_run_words")).to_have_count(0)
        assert any(DISK_GROUP in t for t in _group_tabs(page)) and not any(COPY_GROUP in t for t in _group_tabs(page))
    finally:
        shutil.rmtree(sm.root / key, ignore_errors=True)
