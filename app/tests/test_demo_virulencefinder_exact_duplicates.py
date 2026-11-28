"""D-0747, D-0751: the VirulenceFinder data file of the demo holds no row that is identical over all columns.

Eve (D-0751): exact duplicates are removed from the data file the recipe reads, not by a recipe step. The file had 1315 lines of which 331
were exact repeats; the 984 different lines were kept in their order. The recipe tier 1 of VirulenceFinder has no step that removes them.
"""
from pathlib import Path

import polars as pl
import yaml

ROOT = Path(__file__).resolve().parents[2]
RECIPE_DIR = ROOT / "config/data_analysis_recipes/pipelines/1_test_data_ST22_dummy"
DATA = ROOT / "assets/test_data/2_VIGAS-P_ST22_dummy/test_data_VIGAS_VirulenceFinder_20260307_105756.tsv"


def _lines():
    raw = DATA.read_bytes()
    assert raw.endswith(b"\n")
    return raw.split(b"\n")[1:-1]


def test_the_data_file_has_no_exact_duplicate_line():
    lines = _lines()
    assert len(lines) == len(set(lines)) == 984


def test_no_exact_duplicate_row_over_all_columns_as_read():
    df = pl.read_csv(DATA, separator="\t", infer_schema_length=0)
    assert df.height == 984
    assert df.is_duplicated().sum() == 0


def test_the_first_step_of_the_tier_is_not_a_removal_of_duplicates():
    steps = yaml.safe_load((RECIPE_DIR / "wrangling/VirulenceFinder_wrangling.yaml").read_text(encoding="utf-8"))["steps"]
    assert steps[0]["action"] == "polars_select"
