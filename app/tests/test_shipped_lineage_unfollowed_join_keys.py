"""No table that holds the key name is silently absent on the shipped recipes.

Moved from libs/utils/tests/test_lineage_unfollowed_join_keys.py (D-0801, M751 point 2a): these tests read the shipped app recipes, so they belong to the app and not to the library.
"""
from pathlib import Path

import pytest

from utils import remove_from_all as rfa
from utils.declared_plans import declared_plan_book
from utils.lineage_walk import LineageIndex
from utils.recipe_graph import build_graph
from utils.recipe_loader import load_recipe

ROOT = Path(__file__).resolve().parents[2]


def shipped_recipes():
    for base in ("config/data_analysis_recipes", "assets/gallery_data"):
        for path in sorted((ROOT / base).rglob("*.yaml")):
            raw, _ = load_recipe(path)
            if isinstance(raw, dict) and isinstance(raw.get("data_schemas"), dict):
                yield path, raw


@pytest.mark.parametrize("path,raw", list(shipped_recipes()), ids=lambda v: v.parent.name + "/" + v.name if isinstance(v, Path) else "")
def test_no_table_that_holds_the_key_name_is_silently_absent_on_the_shipped_recipes(path, raw):
    assert silent_tables(raw, declared_plan_book(build_graph(raw))) == []


def test_the_scan_finds_the_shipped_recipes():
    assert len(list(shipped_recipes())) >= 20


def silent_tables(recipe, plans):
    """The tables of the recipe that hold a column with the name of the key at the end of their tier 1 and that "remove from all the data" lists nowhere (neither written nor not reached). [] is the rule."""
    graph = build_graph(recipe)
    index = LineageIndex(graph, plans)
    declared = {name for t in graph.collections() if graph.node(f"T1:{t}").collection_kind == "schema" for name in graph.declared_entity_keys(t)}
    missing = []
    for key in sorted(declared):
        option = rfa.describe(recipe, key, plans=plans)
        if not option.offered:
            continue
        written = {p.table for p in option.places}
        listed = {n.table: n for n in option.not_reached}
        assert not written & set(listed), "a table is both written and 'not reached'"
        for table in graph.collections():
            plan = index.plan_end(f"T1:{table}")
            if not hasattr(plan, "names") or not any(plan.has(name) for name in option.key_names):
                continue
            if table in written:
                continue
            item = listed.get(table)
            if item is None:
                missing.append((key, table))
                continue
            assert item.code in rfa.NOT_REACHED_CODES, (key, table, item.code)
    return missing

