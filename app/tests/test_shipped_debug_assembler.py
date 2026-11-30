"""The @verify runner debug_assembler.py on the shipped demo recipe.

Moved from libs/transformer/tests/test_debug_assembler.py (D-0801, M751 point 2a): these tests read the shipped app recipes, data or examples, so they belong to the app and not to the library.
"""
from pathlib import Path
import polars as pl
import pytest
from polars.testing import assert_frame_equal
import importlib.util

_spec = importlib.util.spec_from_file_location("debug_assembler", Path(__file__).resolve().parents[2] / "libs/transformer/tests/debug_assembler.py")
debug_assembler = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(debug_assembler)

ROOT = Path(__file__).resolve().parents[2]
SHIPPED = "config/data_analysis_recipes/pipelines/1_test_data_ST22_dummy.yaml"


def test_a_shipped_pipeline_recipe_is_assembled_for_every_join(tmp_path, monkeypatch):
    monkeypatch.chdir(ROOT)
    debug_assembler.run_assembler_debug(SHIPPED, None, str(tmp_path))
    files = sorted(tmp_path.glob("EVE_contracted_*.parquet"))
    assert len(files) >= 5 and all(pl.read_parquet(f).height > 0 for f in files)


def test_a_source_table_a_plot_reads_directly_is_written_under_its_name(tmp_path, monkeypatch):
    """A plot whose target_dataset is a data_schema (no join) gets its contracted file, as the gallery looks for it.
    Edge: a source table no plot reads is not written."""
    monkeypatch.chdir(ROOT)
    debug_assembler.run_assembler_debug(SHIPPED, None, str(tmp_path))
    for table in ("ResFinder", "QA_year_types", "QA_aggregated_no_key"):
        assert pl.read_parquet(tmp_path / f"EVE_contracted_{table}.parquet").height > 0
        assert (tmp_path / f"EVE_contracted_{table}.tsv").exists()
    assert not (tmp_path / "EVE_contracted_Curiosity.parquet").exists()
