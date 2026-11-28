"""D-0747: exact duplicate rows of an input table of the demo recipe are removed by a visible first step of its tier 1.

The VirulenceFinder file of the demo holds rows identical over all columns (1315 lines, 984 different). The step is the first of the tier, so the
removal is seen by the recipe reader; the plot `virulence_bar` is built from the same table before and after.
"""
from pathlib import Path

import polars as pl
import yaml

ROOT = Path(__file__).resolve().parents[2]
RECIPE_DIR = ROOT / "config/data_analysis_recipes/pipelines/1_test_data_ST22_dummy"
DATA = ROOT / "assets/test_data/2_VIGAS-P_ST22_dummy/test_data_VIGAS_VirulenceFinder_20260307_105756.tsv"


def _steps():
    return yaml.safe_load((RECIPE_DIR / "wrangling/VirulenceFinder_wrangling.yaml").read_text(encoding="utf-8"))["steps"]


def test_first_step_removes_exact_duplicates_in_file_order():
    first = _steps()[0]
    assert first["action"] == "polars_unique"
    assert first["keep"] == "any"
    assert first["maintain_order"] is True
    assert "subset" not in first, "the step must compare ALL columns (D-0747)"


def test_the_input_really_has_exact_duplicates():
    # A vacuous step is no evidence: the file must hold duplicates for the step to act on.
    df = pl.read_csv(DATA, separator="\t", infer_schema_length=0)
    assert df.height == 1315
    assert df.unique().height == 984
