"""PLOT-FILES-PER-RECIPE (D-0771; Eve, Q-008 point b): the hazards of two recipes that use the same table id and the same plot id in ONE folder of stored tables.

The stored tables of every recipe of a deployment live in one folder (`<app folder>/tables`); a file is named by the table (`<table>.parquet`, `<table>__T2.parquet`,
`<table>__T3_<plot>.parquet`). Her decision: the recipe id goes into the file name and into the clean-up at opening; plot ids stay as the author wrote them and two recipes
may use the same ones. She asked for the hazards to be tested first, "including functioning of recipe and recipe with audit steps ... no mixing ... include edge cases".

What these tests show on the code as it is (verified by running):
- NO MIXING of results, today: two recipes with the same table id and the same plot id, built into one folder in turn and again, always give each its own rows (the stored file
  carries its key; a file of the other recipe has another key and is rebuilt, never served). These tests pass and must keep passing after the files carry the recipe id.
- WHAT IS NOT RIGHT, today (the tests of the decided state, marked `xfail` until the recipe id is in the file name; strict, so the day it is built they must be switched on):
  the two recipes share the SAME file, so each opening of the other rebuilds it (the stored table is not kept per recipe), and the clean-up at the opening of one recipe removes
  the stored tier-3 file of the other recipe when it names a table of the same id and no plot of that id.

Run: PYTHONPATH=. ./.venv/bin/python -m pytest app/tests/test_stored_files_per_recipe.py -q
"""
import contextlib
import io
from pathlib import Path

import pytest

from app.modules.cache_keys import clear_data_analysis_recipe_cache
from app.modules.opening_build import run_opening
from app.modules.orchestrator import DataOrchestrator
from utils.recipe_factory import minimal_plot, minimal_recipe, minimal_schema, write_recipe

KEEP = {"action": "modif_filter", "column": "v", "op": "ge", "value": 0, "na": "remove"}
SMALL = {"action": "modif_filter", "column": "v", "op": "lt", "value": 100, "na": "remove"}
BIG = {"action": "modif_filter", "column": "v", "op": "ge", "value": 100, "na": "remove"}


@pytest.fixture(autouse=True)
def _fresh_cache():
    clear_data_analysis_recipe_cache()
    yield
    clear_data_analysis_recipe_cache()


class Two:
    """Two recipes `r1` and `r2` in one recipes folder, each with a table `A` (other data) and a plot, sharing ONE folder of stored tables."""

    def __init__(self, root: Path, plot_ids=("p", "p"), steps=((SMALL,), (BIG,))):
        self.root = root
        self.recipes, self.anchors, self.data = root / "recipes", root / "anchors", root / "data"
        for folder in (self.recipes, self.anchors, self.data):
            folder.mkdir()
        self.ids = ("r1", "r2")
        (self.data / "r1.tsv").write_text("sample_id\tv\ns1\t1\ns2\t2\ns3\t500\n")
        (self.data / "r2.tsv").write_text("sample_id\tv\ns7\t7\ns8\t800\n")
        for rid, plot_id, step in zip(self.ids, plot_ids, steps):
            schema = minimal_schema(str(self.data / f"{rid}.tsv"), {"sample_id": "String", "v": "Float64"}, entity_key="sample_id")
            plot = minimal_plot("A", {"x": "sample_id"}, tier3=list(step))
            write_recipe(self.recipes / f"{rid}.yaml", minimal_recipe(rid, schemas={"A": schema}, plots={plot_id: plot}))
        self.orch = DataOrchestrator(self.recipes, self.data)

    def table(self, rid: str, plot_id: str = "p"):
        with contextlib.redirect_stdout(io.StringIO()):
            keys = self.orch.compute_data_analysis_recipe_keys(rid)
            lf = self.orch.materialize_tier3(rid, plot_id, self.anchors, keys=keys)
        return lf.collect()

    def opening(self, rid: str):
        with contextlib.redirect_stdout(io.StringIO()):
            from app.modules.cache_keys import load_data_analysis_recipe
            raw = load_data_analysis_recipe(self.recipes / f"{rid}.yaml").raw
            keys = self.orch.compute_data_analysis_recipe_keys(rid)
            return run_opening(self.orch, rid, raw, keys, self.anchors, draw=lambda plot_id, table: None)

    def files(self) -> list:
        return sorted(p.name for p in self.anchors.iterdir() if p.suffix == ".parquet")


R1_ROWS, R2_ROWS = ["s1", "s2"], ["s8"]    # what each recipe's own steps leave of its own data


def test_two_recipes_with_the_same_table_and_plot_id_never_mix_results_in_one_folder(tmp_path):
    two = Two(tmp_path)
    for _ in range(3):                                      # in turn and again: a file of the other recipe is rebuilt, never served
        assert two.table("r1")["sample_id"].to_list() == R1_ROWS
        assert two.table("r2")["sample_id"].to_list() == R2_ROWS


def test_an_opening_of_each_never_mixes_either_and_every_table_is_the_recipes_own(tmp_path):
    two = Two(tmp_path)
    assert two.opening("r1").ok and two.opening("r2").ok and two.opening("r1").ok
    assert two.table("r1")["sample_id"].to_list() == R1_ROWS and two.table("r2")["sample_id"].to_list() == R2_ROWS


def test_the_same_plot_id_with_other_steps_gives_each_recipe_its_own_steps(tmp_path):
    two = Two(tmp_path, steps=((KEEP,), (KEEP,)))           # same step: the rows differ only by the data
    assert two.table("r1")["sample_id"].to_list() == ["s1", "s2", "s3"] and two.table("r2")["sample_id"].to_list() == ["s7", "s8"]


@pytest.mark.xfail(strict=True, reason="D-0771 not built: the stored files do not carry the recipe id yet, so the two recipes share one file")
def test_each_recipe_keeps_its_own_stored_files(tmp_path):
    two = Two(tmp_path)
    two.table("r1")
    first = set(two.files())
    two.table("r2")
    assert first <= set(two.files()) and len(two.files()) == 2 * len(first), "the files of r1 are still there and r2 has files of its own"


@pytest.mark.xfail(strict=True, reason="D-0771 not built: the clean-up at opening looks at tables by name only, so it removes the stored tier-3 file of another recipe")
def test_the_clean_up_at_the_opening_of_one_recipe_leaves_the_stored_files_of_the_other(tmp_path):
    two = Two(tmp_path, plot_ids=("p", "q"))                # r1 has the plot p, r2 has a plot q on a table of the same id
    two.opening("r1")
    before = set(two.files())
    assert any("__T3_p" in name for name in before)
    result = two.opening("r2")
    assert result.ok and any("__T3_p" in name for name in two.files()), "the opening of r2 removed the tier-3 file of r1"
