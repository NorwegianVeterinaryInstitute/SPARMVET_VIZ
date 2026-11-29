"""D2 (ledger D-0741): which recipe HOME opens at start. The four combinations, and what a reader does with the empty choice."""
from app.modules.recipe_start import initial_recipe, recipe_choice

AVAIL = ["a", "b"]


def test_selector_visible_and_nothing_named_opens_no_recipe():
    assert initial_recipe(True, None, None, AVAIL) is None


def test_selector_visible_and_the_run_names_one():
    assert initial_recipe(True, "b", None, AVAIL) == "b"


def test_selector_visible_and_the_deployment_recipes_one_and_the_run_wins():
    assert initial_recipe(True, None, "a", AVAIL) == "a"
    assert initial_recipe(True, "b", "a", AVAIL) == "b"


def test_selector_hidden_is_unchanged_first_available_when_nothing_named():
    assert initial_recipe(False, None, None, AVAIL) == "a"
    assert initial_recipe(False, None, None, []) is None


def test_selector_hidden_named_recipe():
    assert initial_recipe(False, None, "b", AVAIL) == "b"


def test_a_named_recipe_that_is_not_available_opens_the_empty_choice_and_no_other_recipe_when_the_selector_is_visible():
    """D-0767: a named recipe with a bug is not replaced by another one; HOME opens on the empty choice and shows the error of the named recipe."""
    assert initial_recipe(True, "gone", None, AVAIL) is None
    assert initial_recipe(True, None, "gone", AVAIL) is None
    assert initial_recipe(True, "gone", None, []) is None


def test_a_named_recipe_that_is_not_available_with_a_hidden_selector_opens_nothing():
    assert initial_recipe(False, "gone", None, AVAIL) is None


def test_recipe_choice_empty_prompt_is_none_and_missing_input_takes_the_default():
    assert recipe_choice("", "a") is None
    assert recipe_choice(None, "a") == "a"
    assert recipe_choice(None, None) is None
    assert recipe_choice("b", "a") == "b"
