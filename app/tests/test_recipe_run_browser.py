"""A restored session runs on the app's kept copy of its recipe, in a real browser (session register slice S6b; D-0721; Eve 2026-12-02, FOR_EVE item 17).

The scene is made without editing any recipe of the app: the session is SEEDED as one that was saved on another version of the demo recipe (a copy in a temporary folder whose first group
has another name and which holds one more plot, `copy_only_plot`), and the app keeps that version in its store as the copy of the session. The recipe on disk is then "edited since": it is
the demo recipe as it is.

What the test checks, in the browser: before the Restore the groups carry the names of the recipe on disk; after it the banner says the view runs on the kept copy, the first group has the
name of the copy, the plot that only the copy has is mounted and draws (its slot was registered without a restart), and the notice says so; the button "Use the recipe on disk" brings the
names of the disk back and the banner goes. (A session that needs a copy the app does not have is refused: `test_recipe_run_refused_browser.py`, a file of its own because two tests of one file share one app process and the second would find the session list of the first.)

Run: PYTHONPATH=. SPARMVET_APP_FEATURES=qa ./.venv/bin/python -m pytest app/tests/test_recipe_run_browser.py -q
"""
import os
import shutil
from pathlib import Path

import pytest
from playwright.sync_api import Page, expect
from shiny.run import ShinyAppProc

from app.tests.browser_view import set_mode
from app.tests.conftest import shiny_app  # noqa: F401 — re-exports fixture
from app.tests.test_shiny_session_restore import _RECORD_NOTICES, _free, _notices, _show_card
from app.tests.test_shiny_smoke import _INTERACTIVE_APP_FEATURES, _load_data_analysis_recipe, _wait_shiny

_LAUNCH_APP_FEATURES = os.environ.get("SPARMVET_APP_FEATURES", "developer")
DEMO = "1_test_data_ST22_dummy"
COPY_GROUP = "COPY OF THE RECIPE Quality Control"
DISK_GROUP = "Quality Control"
ROOT = Path(__file__).resolve().parents[2]


def _an_older_version(folder: Path) -> Path:
    """The demo recipe as an older version: its first group has another name and it holds one plot more."""
    pipelines = ROOT / "config" / "data_analysis_recipes" / "pipelines"
    folder.mkdir(parents=True, exist_ok=True)
    shutil.copy(pipelines / f"{DEMO}.yaml", folder / f"{DEMO}.yaml")
    shutil.copytree(pipelines / DEMO, folder / DEMO, dirs_exist_ok=True)
    path = folder / f"{DEMO}.yaml"
    text = path.read_text(encoding="utf-8")
    text = text.replace('ui_label: "📊 Quality Control"', f'ui_label: "{COPY_GROUP}"', 1)
    text = text.replace("      assembly_quality_dotplot:", f"      copy_only_plot: !include {DEMO}/plots/FastP_reads_horizontal_barplot.yaml\n      assembly_quality_dotplot:", 1)
    assert COPY_GROUP in text and "copy_only_plot" in text
    path.write_text(text, encoding="utf-8")
    return path


def _seed(sm, tmp_path, label: str, with_copy: bool):
    """The session is saved with ONE audit step: the version a session was saved on is known from its save (a session with no save has only the register, which follows the recipe on disk)."""
    from app.modules.session_manager import make_audit_step
    from app.modules import recipe_snapshot as rs
    from app.modules import session_register as sr
    from app.modules.session_manager import SessionManager
    from app.tests.real_data_identity import real_files, seed_register
    path = _an_older_version(tmp_path / f"older_{label}")
    sha = SessionManager.compute_data_analysis_recipe_sha256(path)
    step = make_audit_step("filter_row", {"column": "year", "op": "gt", "value": 1900, "dtype": "Int64"}, "seeded step of the saved session", place="T3:mlst_bar")
    session_id = seed_register(sm, DEMO, sha, real_files(DEMO), label=label, steps=[step])
    if with_copy:
        record = rs.keep(sm.store_root, rs.take(path, sha), DEMO, sr.now_iso())
        sr.update_register(sm.root / session_id, lambda reg: sr.note_snapshot(reg, record))
    return session_id


def _group_tabs(page: Page) -> list[str]:
    return page.evaluate("() => [...document.querySelectorAll('#home_groups_nav .nav-link')].map(e => e.textContent.trim())")


@pytest.mark.skipif(_LAUNCH_APP_FEATURES not in _INTERACTIVE_APP_FEATURES, reason="Session Management panel only present for interactive app features files")
def test_a_restored_session_runs_on_its_kept_copy_and_returns_to_the_recipe_on_disk(page: Page, shiny_app: ShinyAppProc, tmp_path):
    from app.modules.session_manager import SessionManager
    from app.src.bootloader import bootloader
    sm = SessionManager(bootloader.get_location("user_data"))
    key = _seed(sm, tmp_path, "s6b_with_copy", with_copy=True)
    try:
        _load_data_analysis_recipe(page, shiny_app.url)
        page.evaluate(_RECORD_NOTICES)
        assert any(DISK_GROUP in t for t in _group_tabs(page)) and not any(COPY_GROUP in t for t in _group_tabs(page)), _group_tabs(page)
        expect(page.locator("#home_recipe_run_words")).to_have_count(0)
        assert page.locator("#plot_cell_copy_only_plot").count() == 0, "the plot only the copy has has no slot before the Restore"

        page.locator("#nav_accordion").get_by_text("Session Management").first.click()
        _wait_shiny(page)
        page.wait_for_selector("#session_groups_accordion", timeout=10_000)
        button = f"#session_restore_{key}"
        _show_card(page, "s6b_with_copy", button)
        page.locator(button).click()
        try:
            _notices(page, "restore on the kept copy", "kept copy of the recipe", 1)
        except AssertionError as exc:
            raise AssertionError(f"{exc}; the notices that did come: {page.evaluate('window.__seenNotices')}") from exc
        _free(page, "restore on the kept copy")

        expect(page.locator("#home_recipe_run_words")).to_contain_text("Running on a kept copy of the recipe", timeout=15_000)
        expect(page.locator("#home_recipe_run_words")).to_contain_text("changed:")
        try:
            set_mode(page, "exploration")
        except AssertionError as exc:
            raise AssertionError(f"{exc}; the page says: {page.inner_text('#dynamic_tabs')[:1500]!r}; banner: {page.inner_text('#recipe_run_banner_ui')[:600]!r}") from exc
        # a session with steps opens Audit mode, which has no tabs: the names of the groups are read in Exploration
        page.wait_for_function("(g) => [...document.querySelectorAll('#home_groups_nav .nav-link')].some(e => e.textContent.includes(g))", arg=COPY_GROUP, timeout=20_000)
        assert not any(DISK_GROUP in t and COPY_GROUP not in t for t in _group_tabs(page)), _group_tabs(page)
        # the plot that only the copy has: its slot was registered without a restart, and it draws
        page.locator('a[data-value="subtab_copy_only_plot"]').click()
        _wait_shiny(page)
        expect(page.locator("#plot_group_copy_only_plot img")).to_be_visible(timeout=60_000)

        # back to the recipe on disk, by the user's own act
        page.locator("#home_recipe_run_back").click()
        _free(page, "back to the recipe on disk")
        expect(page.locator("#home_recipe_run_words")).to_have_count(0, timeout=15_000)
        page.wait_for_function("(g) => [...document.querySelectorAll('#home_groups_nav .nav-link')].every(e => !e.textContent.includes(g))", arg=COPY_GROUP, timeout=20_000)
        assert any(DISK_GROUP in t for t in _group_tabs(page)), _group_tabs(page)
    finally:
        shutil.rmtree(sm.root / key, ignore_errors=True)
