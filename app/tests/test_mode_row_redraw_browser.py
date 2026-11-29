"""A click on Audit is not undone by a redraw of the theater that was computed before the server took the click (MODE-ROW-REDRAW-1).

Run (qa app features):
    PYTHONPATH=. SPARMVET_APP_FEATURES=qa ./.venv/bin/python -m pytest app/tests/test_mode_row_redraw_browser.py -q

# @deps
# consumes: app/handlers/home_theater.py (the mode control `home_mode` is mounted inside the output `dynamic_tabs`; `_track_view_inputs`), app/tests/browser_view.py
# doc: .claude/rules/ui_implementation_contract.md#14
# @end_deps

What a person sees on a slow machine: they click Audit, the page shows Audit for a moment, then jumps back to Exploration. The cause (ui_implementation_contract.md
section 14, R4): the radio is mounted by `dynamic_tabs`, which reads the mode isolated. When that output is drawn from the server's old mode and the page applies it
after the click, the new radio reports "exploration" and `_track_view_inputs` writes it back.

The test makes the order deterministic: the server messages of a recipe change (a redraw of `dynamic_tabs` computed with the mode still Exploration) are held back,
the click on Audit is made on the page that is still showing the old redraw, and then the held messages are let through in their order.
"""
import pytest
from playwright.sync_api import Page, expect
from shiny.run import ShinyAppProc

from app.tests.conftest import shiny_app  # noqa: F401
from app.tests.test_shiny_smoke import _load_data_analysis_recipe, _wait_shiny

OTHER_RECIPE = "3_test_no_joins"


@pytest.mark.xfail(strict=True, reason="MODE-ROW-REDRAW-1: the mode radio is mounted inside dynamic_tabs; the fix waits for the owner's choice of option")
def test_a_click_on_audit_survives_a_redraw_computed_before_the_click(page: Page, shiny_app: ShinyAppProc):
    state = {"hold": False, "ws": None}
    held: list = []

    def handler(ws):
        server = ws.connect_to_server()
        ws.on_message(lambda message: server.send(message))

        def from_server(message):
            if state["hold"] and isinstance(message, str):
                held.append(message)
            else:
                ws.send(message)

        server.on_message(from_server)
        state["ws"] = ws

    page.route_web_socket("**/websocket/", handler)
    _load_data_analysis_recipe(page, shiny_app.url)
    page.wait_for_selector("#data_view", timeout=60_000)
    _wait_shiny(page, 120_000)
    page.wait_for_timeout(2_500)

    state["hold"] = True
    page.locator("#data_analysis_recipe_id").select_option(OTHER_RECIPE)
    for _ in range(240):                    # the redraw of the theater for the other recipe has been computed when its radio is in a held message
        if any("name=\\\"home_mode\\\"" in m for m in held):
            break
        page.wait_for_timeout(500)
    else:
        raise AssertionError("the redraw of the theater never came: the test cannot say anything")
    page.locator("#home_mode label:has(input[value=audit])").first.click()       # the page still shows the old redraw; the server takes this click next
    page.wait_for_timeout(4_000)

    state["hold"] = False
    for message in held:                    # the server's messages, in the order the server sent them: the stale redraw first, then what the click caused
        state["ws"].send(message)
    page.wait_for_timeout(10_000)
    _wait_shiny(page, 60_000)
    expect(page.locator("#home_mode input[value=audit]")).to_be_checked()
