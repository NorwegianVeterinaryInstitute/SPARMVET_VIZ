"""D2 (ledger D-0741): which recipe HOME opens at start. The four combinations, and what a reader does with the empty choice."""
import pytest

from app.modules.recipe_start import initial_recipe, recipe_choice

AVAIL = ["a", "b"]


def test_selector_visible_and_nothing_named_opens_no_recipe():
    assert initial_recipe(True, None, None, AVAIL) is None


def test_selector_visible_and_the_run_names_one():
    assert initial_recipe(True, "b", None, AVAIL) == "b"


def test_selector_visible_and_the_deployment_names_one_and_the_run_wins():
    assert initial_recipe(True, None, "a", AVAIL) == "a"
    assert initial_recipe(True, "b", "a", AVAIL) == "b"


def test_selector_hidden_is_unchanged_first_available_when_nothing_named():
    assert initial_recipe(False, None, None, AVAIL) == "a"
    assert initial_recipe(False, None, None, []) is None


def test_selector_hidden_named_recipe():
    assert initial_recipe(False, None, "b", AVAIL) == "b"


@pytest.mark.parametrize("visible", [True, False])
def test_a_named_recipe_that_is_not_available_is_never_replaced_by_another(visible):
    assert initial_recipe(visible, "gone", None, AVAIL) is None


def test_recipe_choice_empty_prompt_is_none_and_missing_input_takes_the_default():
    assert recipe_choice("", "a") is None
    assert recipe_choice(None, "a") == "a"
    assert recipe_choice(None, None) is None
    assert recipe_choice("b", "a") == "b"
