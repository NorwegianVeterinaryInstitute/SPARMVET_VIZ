"""The rule of places on every shipped recipe and the counts of the demo recipe.

Moved from libs/utils/tests/test_rule_of_places.py (D-0801, M751 point 2a): these tests read the shipped app recipes, data or examples, so they belong to the app and not to the library.
"""
import glob
from pathlib import Path
import pytest
from utils.recipe_graph import build_graph, chosen_places_problem, derived_places, places_of
from utils.recipe_graph import below as below_of
from utils.recipe_loader import load_recipe

ROOT = Path(__file__).resolve().parents[2]
DEMO = ROOT / "testing" / "recipes" / "1_test_data_ST22_dummy.yaml"
SHIPPED = sorted(
    glob.glob(str(ROOT / "testing" / "recipes" / "*.yaml")) + glob.glob(str(ROOT / "testing" / "recipes" / "retest" / "*.yaml"))
    + glob.glob(str(ROOT / "assets" / "gallery_data" / "*" / "data_analysis_recipe.yaml"))
    + glob.glob(str(ROOT / "app" / "tests" / "equality" / "recipes" / "*.yaml")))


def _load(path):
    raw, _ = load_recipe(path)
    if not raw:
        pytest.skip("the file holds no recipe")
    return raw


@pytest.mark.parametrize("path", SHIPPED, ids=lambda p: str(Path(p).relative_to(ROOT)))
def test_the_rule_holds_on_every_shipped_recipe(path):
    graph = build_graph(_load(path))
    ids = graph.places()
    assert not any(graph.node(i).kind == "DS" for i in ids)
    originals = [f"T1:{t}" for t in graph.collections() if graph.node(f"T1:{t}").collection_kind == "schema" and not graph.is_metadata_node(f"T1:{t}")]
    assert chosen_places_problem(graph, originals) is None
    assert not any(graph.is_metadata_node(i) for i in ids)                  # D-0632: the metadata table is never a place
    for place in ids:
        under = graph.below(place)
        assert place not in under
        assert not set(under) & {n for n in graph.lineage_back(place)}      # no cycle: nothing is both above and below
        for other in under:
            if other in ids:
                assert chosen_places_problem(graph, [place, other]), f"{place} with {other} must be refused"
                assert other in graph.derived_places([place])


def test_the_demo_counts_against_the_study():
    graph = build_graph(_load(str(DEMO)))
    assert len(graph.nodes()) == 95   # 87 until RECIPES-CONSOLIDATE-ST22 (2026-11-29): +8 = the files of PlasmidFinder and the look-up AMR_phenotype_reference (+2), their tables, PlasmidFinder_with_metadata (+3 tier 1), the tier 2 of the two joins now read by a plot (+2), 3 plots (+3), less Detailed_summary (file and tier 1, -2); 85 before the one big move: the two QA tables made data schemas add their source nodes (D-0610)
    # the study counts 58 places by its definition (T1 of 28 tables, T2 of the 13 read by a plot, T3 of 17 plots) and 55 where the engine accepts a step
    assert len(graph.places()) == 64   # 57 until RECIPES-CONSOLIDATE-ST22: +3 tier 1 (PlasmidFinder, its join, the look-up), -1 (Detailed_summary), +2 tier 2 (the two joins read by a plot), +3 plots; 58 by the study's definition, less the metadata table (D-0632: it is not an audit place)
