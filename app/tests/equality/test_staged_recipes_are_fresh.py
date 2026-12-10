"""The staged recipes of the equality check are the shipped recipe's steps, not a copy that went out of date (RECIPES-CONSOLIDATE-ST22, review of 2026-11-29).

The dirty-data scenarios run on the staged copies in `recipes/` (written by `make_dirty_data.py`), not on the shipped file. Without this test a change of a shipped step (for example
the ResFinder identity threshold) is invisible to every dirty scenario: the staged copy keeps the old step and still equals the hand-written reference. Here every part of each staged
recipe that is NOT the data location or the null_values must equal the same part of the shipped recipe.

Run: PYTHONPATH=. ./.venv/bin/python -m pytest app/tests/equality/test_staged_recipes_are_fresh.py -q
MUTATION (seen failing, 2026-11-29): `pl.col('identity') > 90` changed to `> 80` in testing/recipes/1_test_data_ST22_dummy/wrangling/ResFinder_wrangling_tier1.yaml:
the three staged scenarios fail and name the table ResFinder.
"""
import copy
from pathlib import Path

import pytest
import yaml

from app.tests.equality import make_dirty_data as m
from utils.recipe_loader import load_recipe

REPO = Path(__file__).resolve().parents[3]
SHIPPED, PROBLEMS = load_recipe(REPO / "testing/recipes" / f"{m.RECIPE_ID}.yaml")
STAGED_FILES = {name: Path(__file__).parent / "recipes" / f"{new_id}.yaml" for name, (new_id, _, _) in m.SCENARIOS.items()}


def _without_location(table: dict) -> dict:
    table = copy.deepcopy(table)
    table["source"].pop("path", None)      # W5: a recipe names no data file; the location is in the example-data file
    table.pop("null_values", None)
    return table


def _staged(name: str) -> dict:
    return yaml.safe_load(STAGED_FILES[name].read_text(encoding="utf-8"))


def test_the_shipped_recipe_loads():
    assert SHIPPED is not None and not PROBLEMS, PROBLEMS


@pytest.mark.parametrize("scenario", sorted(STAGED_FILES))
def test_every_staged_table_join_and_plot_equals_the_shipped_one(scenario):
    staged = _staged(scenario)
    stale = []
    for name in m.KEEP_SCHEMAS:
        if _without_location(staged["data_schemas"][name]) != _without_location(SHIPPED["data_schemas"][name]):
            stale.append(f"table {name}")
    if _without_location(staged["metadata_schema"]) != _without_location(SHIPPED["metadata_schema"]):
        stale.append("metadata_schema")
    for name in m.KEEP_ADDITIONAL:
        if staged["additional_datasets_schemas"][name] != SHIPPED["additional_datasets_schemas"][name]:
            stale.append(f"reference table {name}")
    for name in m.KEEP_JOINS:
        if staged["joins"][name] != SHIPPED["joins"][name]:
            stale.append(f"join {name}")
    for name in m.KEEP_GROUPS:
        if staged["analysis_groups"][name] != SHIPPED["analysis_groups"][name]:
            stale.append(f"group {name}")
    if staged["plot_defaults"] != SHIPPED["plot_defaults"]:
        stale.append("plot_defaults")
    assert stale == [], f"the staged recipe {STAGED_FILES[scenario].name} is out of date for {stale}: run app/tests/equality/make_dirty_data.py again"


def test_the_freshness_check_can_fail():
    """A staged ResFinder table with one more step is reported as different (the comparison is not blind)."""
    edited = copy.deepcopy(_staged("dirty")["data_schemas"]["ResFinder"])
    assert _without_location(edited) == _without_location(SHIPPED["data_schemas"]["ResFinder"]), "precondition: the staged copy is fresh"
    edited["tier1"]["steps"].append({"action": "polars_head", "n": 1})
    assert _without_location(edited) != _without_location(SHIPPED["data_schemas"]["ResFinder"])
