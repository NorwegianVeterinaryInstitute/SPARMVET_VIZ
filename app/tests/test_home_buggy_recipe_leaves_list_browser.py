"""A recipe with a bug leaves HOME's list (ADR-107, `rules_data_analysis_recipe_structure.md` section 11a, D-0766; the words are PROVISIONAL).

The deployment of the test holds one good recipe and one with a bug (its structure check fails) and names NO default recipe (the named case is in
`test_home_no_recipe_at_start_browser.py`). In the browser:
- the selector offers the empty choice and the good recipe, never the buggy one;
- beneath the selector (`recipe_gate_notes_ui`) the buggy recipe is named with its reason (the check's own problem text) and a contact line;
- the good recipe is still usable: choosing it opens it; choosing the empty choice again does not bring the buggy one back.

Mutation index (seen failing): MUTATION B1 `Bootloader._apply_gate` keeps a rejected recipe in `available_data_analysis_recipes` (the "not in the selector" check fails).

Run: PYTHONPATH=. SPARMVET_APP_FEATURES=qa ./.venv/bin/python -m pytest app/tests/test_home_buggy_recipe_leaves_list_browser.py -q
"""
from playwright.sync_api import Page, expect

from app.tests.test_home_no_recipe_at_start_browser import SELECTOR, PROMPT, _App, _deployment, _no_server_errors, _open_recipes_panel, _options
from app.tests.tiny_recipe import tiny_recipe, write_tiny


def test_a_recipe_with_a_bug_is_not_in_the_selector_and_is_told_beneath_it_with_its_reason(page: Page, tmp_path):
    recipes = tmp_path / "recipes"
    recipes.mkdir()
    write_tiny(recipes, tiny_recipe("good_one"))
    (recipes / "buggy.yaml").write_text("id: buggy\n")                                    # no analysis_groups, no schemas: its structure check fails
    dep, _user = _deployment(tmp_path, str(recipes) + "/")
    with _App(dep, tmp_path) as app:
        page.goto(app.url)
        _open_recipes_panel(page)
        options = _options(page)
        assert options[0] == ["", PROMPT], options
        assert ["good_one", "good_one"] in [list(o) for o in options], options
        assert "buggy" not in [value for value, _ in options], f"a recipe with a bug is not offered: {options}"
        notes = page.locator("#recipe_gate_notes_ui")
        expect(notes).to_contain_text("recipe(s) unavailable", timeout=30_000)
        expect(notes).to_contain_text("buggy")
        expect(notes).to_contain_text("Contact: not configured for this deployment")
        reason = notes.text_content()
        assert "data_engine is required" in reason, f"the reason of the problem is shown: {reason!r}"
        assert "good_one" not in reason, "the good recipe is not listed as unavailable"
        # the good recipe opens; going back to the empty choice does not bring the buggy one in
        page.select_option(SELECTOR, "good_one")
        expect(page.locator("#dynamic_tabs .nav-link:has-text('G')").first).to_be_visible(timeout=180_000)
        page.select_option(SELECTOR, "")
        expect(page.locator("#home_no_recipe_chosen")).to_be_visible(timeout=30_000)
        assert "buggy" not in [value for value, _ in _options(page)]
        expect(page.locator("#recipe_gate_notes_ui")).to_contain_text("buggy")
        _no_server_errors(app)
