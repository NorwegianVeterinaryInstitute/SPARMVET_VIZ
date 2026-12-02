"""The banner of HOME that says the view runs on the session's kept copy of the recipe (S6b; D-0721, Eve 2026-12-02).

@deps
provides: function:define_server, output:recipe_run_banner_ui
consumes: app/modules/recipe_run.py (run_banner_words), app/modules/orchestrator.py (recipe_run, set_recipe_run), app/modules/recipe_start.py (recipe_choice); recipe_run_version and data_refresh_trigger (reactive values of server.py) are handed in
consumed_by: app/src/server.py
doc: .claude/design/session_register.md#9i, .claude/knowledge/decision_ledger.md (D-0721, D-0848)
@end_deps

While a restored session runs on its kept copy, HOME says so in plain words at the top: which recipe, how it differs from the recipe on disk (files and hashes), . There is NO button back to the recipe on disk (Eve 2026-12-02, D-0959): a restored session
runs on its kept copy; an update act is deferred (D-0958). The banner mounts no control, so it is not on the list of `home_return.py`. It only reads (R1) and is an output of its own (R4). PROVISIONAL: every sentence; the style reuses the amber alert.
"""
from __future__ import annotations

from shiny import render, ui

from app.modules import recipe_run
from app.modules.recipe_start import recipe_choice

BANNER_ID = "recipe_run_banner_ui"


def define_server(input, output, session, *, bootloader, orchestrator, safe_input, recipe_run_version, data_refresh_trigger=None, notification_log=None):

    def _recipe_id():
        return recipe_choice(safe_input(input, "data_analysis_recipe_id", None), bootloader.get_default_data_analysis_recipe())

    @output
    @render.ui
    def recipe_run_banner_ui():
        """The banner of a view that runs on a kept copy of the recipe; empty otherwise and outside HOME. Reads the run version and the recipe chosen; writes nothing."""
        recipe_run_version.get()
        if safe_input(input, "sidebar_nav", "Home") != "Home":
            return ui.div()
        run = orchestrator.recipe_run(_recipe_id())
        if run is None:
            return ui.div()
        return ui.div(
            ui.tags.div(ui.tags.strong("Running on a kept copy of the recipe. "), recipe_run.run_banner_words(run), id="home_recipe_run_words"),
            class_="alert alert-warning m-2 p-2", role="status", style="font-size: 0.8rem;")
