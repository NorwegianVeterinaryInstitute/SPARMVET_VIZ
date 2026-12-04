"""The template changed: the notice and its two buttons, in a real browser (slice W7; D-0954, D-0958, D-0979, D-0999, D-1028).

The scene is made without editing any template of the app (as `test_session_copy_browser.py`): a session of the demo template on its real data is SEEDED as one made on an OLDER version of the
template (a copy in a temporary folder whose first group has another name), so the template on disk is "edited since". The headless rules are in `test_template_notice.py`.

What the test checks, in the browser:
- choosing the template shows ONE notice with the template's name, the day, the parts that differ, and the two buttons; the session runs its own copy meanwhile;
- "Keep my copy": the notice goes, and the register holds one new event `template_kept` and nothing else of it changed; after a page reload the notice is not there either;
- "Start a new session on the new template": the question names the old session and its audit steps; Cancel changes nothing (the register file is byte-equal, the notice stays); the yes deletes the
  old session and the view runs the template as it is now (the group of the template, not the group of the old copy), with a new session of its own and no audit steps.

Run: PYTHONPATH=. SPARMVET_APP_FEATURES=qa ./.venv/bin/python -m pytest app/tests/test_template_notice_browser.py -q
"""
import shutil

import pytest
from playwright.sync_api import Page, expect
from shiny.run import ShinyAppProc

from app.tests.conftest import shiny_app  # noqa: F401 — re-exports fixture
from app.tests.test_session_copy_browser import _LAUNCH_APP_FEATURES, _an_older_version, _group_tabs, COPY_GROUP, DEMO, DISK_GROUP
from app.tests.test_shiny_smoke import _INTERACTIVE_APP_FEATURES, _choose_recipe, _open_app, _wait_shiny


def _seed_older(sm, tmp_path, label: str, steps: bool = False) -> str:
    """A session of the demo template on its real data whose copy is the older version (with `steps`: three saved audit steps at two places)."""
    from app.tests.real_data_identity import real_files, seed_register
    nodes = None
    if steps:
        nodes = [{"id": f"w7_{i}", "node_type": "filter_row", "place": place, "params": {"column": "x", "op": "eq", "value": 1}, "reason": "test", "active": True}
                 for i, place in enumerate(["T1:Quality_metrics", "T1:Quality_metrics", "T3:amr_heatmap"])]
    return seed_register(sm, DEMO, real_files(DEMO), label=label, steps=nodes, template=_an_older_version(tmp_path / f"older_{label}"))


def _cleanup(sm, before: set) -> None:
    """Remove every session this test made or seeded (the app makes a new one for the new template)."""
    for sid in {s["session_id"] for s in sm.list_all_sessions()} - before:
        shutil.rmtree(sm.root / sid, ignore_errors=True)


@pytest.fixture(autouse=True)
def _own_sessions():
    """Start each test with no stored session: a session is one template on one main data, and a second one of the demo template (made by an earlier
    test file of the same process, for example when the app opens the demo recipe) makes the app refuse to run both (D-0999). The folder is the test
    process's own (`tmpAI/browser_state/<worker>/user`, `conftest._own_state_deployment`)."""
    if _LAUNCH_APP_FEATURES in _INTERACTIVE_APP_FEATURES:
        sm = _manager()
        for s in sm.list_all_sessions():
            shutil.rmtree(sm.root / s["session_id"], ignore_errors=True)
    yield


def _wait_for_group(page: Page, group: str) -> None:
    """Wait until a group tab with this name is drawn (the notice and the tabs are separate outputs: the notice may be there a moment before the tabs)."""
    page.wait_for_function("(g) => [...document.querySelectorAll('#home_groups_nav .nav-link')].some(e => e.textContent.includes(g))", arg=group, timeout=60_000)


def _manager():
    from app.modules.session_manager import SessionManager
    from app.src.bootloader import bootloader
    return SessionManager(bootloader.get_location("user_data"))


@pytest.mark.skipif(_LAUNCH_APP_FEATURES not in _INTERACTIVE_APP_FEATURES, reason="sessions only in interactive app features files")
def test_the_notice_and_keep_my_copy(page: Page, shiny_app: ShinyAppProc, tmp_path):
    from app.modules import session_register as sr
    sm = _manager()
    before = {s["session_id"] for s in sm.list_all_sessions()}
    sid = _seed_older(sm, tmp_path, "w7_keep")
    try:
        _open_app(page, shiny_app.url)
        _choose_recipe(page, DEMO)
        notice = page.locator("#home_template_notice")
        expect(notice).to_be_visible(timeout=30_000)
        expect(page.locator("#home_template_notice_words")).to_contain_text("has changed since this session took its copy")
        expect(page.locator("#home_template_notice_words")).to_contain_text("Parts that differ:")
        expect(page.locator("#template_keep")).to_have_text("Keep my copy")
        expect(page.locator("#template_new_session")).to_have_text("Start a new session on the new template")
        assert page.locator("#home_template_notice button").count() == 2, "two buttons and no update button (D-0958)"
        _wait_for_group(page, COPY_GROUP)
        assert any(COPY_GROUP in t for t in _group_tabs(page)), "meanwhile the session runs its own copy"
        register_before = sm.read_register(sid)
        page.locator("#template_keep").click()
        expect(page.locator("#home_template_notice")).to_have_count(0, timeout=15_000)
        after = sm.read_register(sid)
        assert [e["kind"] for e in after["events"]][-1] == sr.EVENT_TEMPLATE_KEPT and len(after["events"]) == len(register_before["events"]) + 1
        assert {k for k in set(after) | set(register_before) if after.get(k) != register_before.get(k)} == {"events", "revision", "last_used"}
        _wait_for_group(page, COPY_GROUP)
        assert any(COPY_GROUP in t for t in _group_tabs(page)), "keeping changes what the session shows by nothing"
        # a new page: still not asked again (the answer is in the register)
        _open_app(page, shiny_app.url)
        _choose_recipe(page, DEMO)
        _wait_shiny(page, 60_000)
        expect(page.locator("#home_template_notice")).to_have_count(0)
    finally:
        _cleanup(sm, before)


@pytest.mark.skipif(_LAUNCH_APP_FEATURES not in _INTERACTIVE_APP_FEATURES, reason="sessions only in interactive app features files")
def test_start_a_new_session_cancel_changes_nothing_and_yes_replaces_the_session(page: Page, shiny_app: ShinyAppProc, tmp_path):
    from app.modules import session_register as sr
    sm = _manager()
    before = {s["session_id"] for s in sm.list_all_sessions()}
    sid = _seed_older(sm, tmp_path, "w7_new", steps=True)
    try:
        _open_app(page, shiny_app.url)
        _choose_recipe(page, DEMO)
        expect(page.locator("#home_template_notice")).to_be_visible(timeout=30_000)
        register_file = sm.root / sid / sr.REGISTER_FILE
        bytes_before = register_file.read_bytes()
        # Cancel
        page.locator("#template_new_session").click()
        question = page.locator("#template_new_session_question")
        expect(question).to_be_visible(timeout=15_000)
        expect(question).to_contain_text("It holds 3 audit steps")
        expect(question).to_contain_text("2 at Table Quality_metrics (tier 1)")
        expect(question).to_contain_text("1 at Plot amr_heatmap (tier 3)")
        expect(page.locator("#template_new_session_data")).to_contain_text("The data stays the same")
        page.get_by_role("button", name="Cancel").click()
        _wait_shiny(page)
        assert register_file.read_bytes() == bytes_before and (sm.root / sid).is_dir(), "Cancel changes nothing"
        expect(page.locator("#home_template_notice")).to_be_visible()
        _wait_for_group(page, COPY_GROUP)
        assert any(COPY_GROUP in t for t in _group_tabs(page))
        # Yes
        page.locator("#template_new_session").click()
        expect(page.locator("#template_new_session_question")).to_be_visible(timeout=15_000)
        page.locator("#session_delete_for_new_template").click()
        expect(page.locator("#home_template_notice")).to_have_count(0, timeout=60_000)
        _wait_shiny(page, 60_000)
        page.wait_for_function("(g) => [...document.querySelectorAll('#home_groups_nav .nav-link')].some(e => e.textContent.includes(g))", arg=DISK_GROUP, timeout=60_000)
        tabs = _group_tabs(page)
        assert not any(COPY_GROUP in t for t in tabs), f"the view runs the template as it is now, not the old copy: {tabs}"
        assert not (sm.root / sid).exists(), "the old session is gone"
        now = [s for s in sm.list_all_sessions() if s["session_id"] not in before]
        assert len(now) == 1 and now[0]["session_id"] != sid, "a new session of the template on these data"
        saves, _ = sm.scan_t3_ghosts(now[0]["session_id"])
        assert saves == [], "no audit steps in the new session"
    finally:
        _cleanup(sm, before)
