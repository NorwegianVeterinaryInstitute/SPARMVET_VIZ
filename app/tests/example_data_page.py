"""The question HOME asks before the first run on a template's example data ("Replace it" or "Continue", slice W4b, D-0967), as the browser tests meet it.

Every shipped template that names data files has an example-data file (D-1022), so EVERY browser test that opens a template meets the question once per fresh sessions folder
(each module starts with none, `conftest._browser_module_starts_and_ends_with_no_sessions`). A test that is not about the question answers it as a user who continues on the
example data: the page fixture of `conftest.py` adds `CONTINUE_SCRIPT` to every page it makes (`auto_continue`), and a page a test makes itself (`browser.new_page()`) calls
`auto_continue` too. The script only clicks the button "Continue" of the question when the question is drawn; it changes nothing else, and the session is made by the app's
own code, exactly as for a user. A module that tests the question itself sets `ANSWERS_THE_EXAMPLE_DATA_QUESTION = True` and answers it by hand (`answer`): the demo walk does,
so the walk shows the question as the demo will.

# @deps
# consumes: app/handlers/example_data_handlers.py (the ids of the question and its buttons)
# consumed_by: app/tests/conftest.py, app/tests/test_example_data_browser.py, app/tests/test_demo_walk_audit.py, and every browser test that makes its own page
# @end_deps
"""
from __future__ import annotations

from playwright.sync_api import Page, expect

QUESTION = "#home_example_data_notice"
CONTINUE = "#example_data_continue"
REPLACE = "#example_data_replace"
MODULE_FLAG = "ANSWERS_THE_EXAMPLE_DATA_QUESTION"
SESSION_LIST_FLAG = "ANSWERS_THE_SESSION_LIST"      # a module that tests the list of the sessions of a template (D-1058) clicks its buttons by hand
SESSION_CONTINUE = ".spv-session-list-continue"

# Click "Continue" each time the question is drawn (a MutationObserver on the document; nothing else is touched). A button that was clicked is marked so that a redraw of the
# same question in the same flush is not clicked twice (the server ignores a second answer anyway: it is bound to the template and the question is gone).
_LIST_CLICK = """
    const c = document.querySelector('.spv-session-list-continue');
    if (c && !c.dataset.spvAutoAnswered) { c.dataset.spvAutoAnswered = '1'; c.click(); }
"""

CONTINUE_SCRIPT = """
(() => {
  const click = () => {
    const b = document.querySelector('#example_data_continue');
    if (b && !b.dataset.spvAutoAnswered) { b.dataset.spvAutoAnswered = '1'; b.click(); }
  };
  const start = () => { new MutationObserver(click).observe(document.documentElement, {childList: true, subtree: true}); click(); };
  if (document.documentElement) { start(); } else { document.addEventListener('DOMContentLoaded', start); }
})();
"""


def auto_continue(page_or_context, sessions: bool = True) -> None:
    """The page (or browser context) answers "Continue" to the example-data question whenever it is drawn, and (`sessions`) "Continue this session" on the first session of the list of the
    sessions of a template (D-1058: HOME lists them and opens none by itself; a test that is not about the list continues the first one, as the app used to follow it)."""
    script = CONTINUE_SCRIPT
    if sessions:
        anchor = "click(); }\n  };"
        if anchor not in CONTINUE_SCRIPT:
            raise RuntimeError("example_data_page.auto_continue: the text of CONTINUE_SCRIPT changed, so the click on the session list cannot be added; update the anchor here")
        script = CONTINUE_SCRIPT.replace(anchor, "click(); }\n" + _LIST_CLICK + "  };", 1)
    page_or_context.add_init_script(script)


def answer(page: Page, which: str = "continue", timeout: int = 60_000) -> None:
    """Wait for the question and click one of its buttons ("continue" or "replace"), then wait until the question is gone."""
    expect(page.locator(QUESTION)).to_be_visible(timeout=timeout)
    page.locator(CONTINUE if which == "continue" else REPLACE).click()
    expect(page.locator(QUESTION)).to_have_count(0, timeout=timeout)
