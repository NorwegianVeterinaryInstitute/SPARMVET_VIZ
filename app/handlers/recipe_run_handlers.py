"""The banner of HOME that says the view runs on the session's kept copy of the recipe, and the button that returns to the recipe on disk (S6b; D-0721, Eve 2026-12-02).

@deps
provides: function:define_server, output:recipe_run_banner_ui
consumes: app/modules/recipe_run.py (run_banner_words), app/modules/orchestrator.py (recipe_run, set_recipe_run), app/modules/recipe_start.py (recipe_choice); recipe_run_version and data_refresh_trigger (reactive values of server.py) are handed in
consumed_by: app/src/server.py
doc: .claude/design/session_register.md#9i, .claude/knowledge/decision_ledger.md (D-0721, D-0848)
@end_deps

While a restored session runs on its kept copy, HOME says so in plain words at the top: which recipe, how it differs from the recipe on disk (files and hashes), and offers ONE button, "Use the
recipe on disk", that ends the run (the user decides; the audit steps then run on the recipe on disk, which they were not made on, and the notice says so). The banner only reads (R1) and is
an output of its own (R4); the click sets an input with priority `event` and a time stamp (as the warning of the ids does). PROVISIONAL: every sentence; the style reuses the amber alert.
"""
from __future__ import annotations

from shiny import reactive, render, ui

from app.modules import recipe_run
from app.modules.notification_utils import make_notifier
from app.modules.recipe_start import recipe_choice

BANNER_ID = "recipe_run_banner_ui"
BACK_BUTTON_ID = "recipe_run_back_to_disk"
BACK_TEXT = "Use the recipe on disk"


def define_server(input, output, session, *, bootloader, orchestrator, safe_input, recipe_run_version, data_refresh_trigger, notification_log=None):
    _notify = make_notifier(notification_log)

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
            ui.tags.button(BACK_TEXT, type="button", class_="btn btn-primary btn-sm mt-1", id="home_recipe_run_back",
                           onclick=f"Shiny.setInputValue('{BACK_BUTTON_ID}', Date.now(), {{priority: 'event'}});"),
            class_="alert alert-warning m-2 p-2", role="status", style="font-size: 0.8rem;")

    @reactive.Effect
    @reactive.event(input.recipe_run_back_to_disk)
    def _back_to_disk():
        recipe_id = _recipe_id()
        if not recipe_id or orchestrator.recipe_run(recipe_id) is None:
            return
        orchestrator.set_recipe_run(recipe_id, None)
        recipe_run_version.set(recipe_run_version.get() + 1)
        data_refresh_trigger.set(data_refresh_trigger.get() + 1)
        _notify("The view runs the recipe on disk again. The audit steps in the view were made on the kept copy of the recipe; they now run on the recipe on disk, so check the audited "
                "tables and the plots before you use them.", type="warning", duration=20)
