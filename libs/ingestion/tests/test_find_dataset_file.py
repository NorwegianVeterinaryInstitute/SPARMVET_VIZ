"""The one rule that finds the file of a dataset in a data folder (IMPORT-PATH-1, SOURCE-LOOKUP-ONE-1).

`<dataset id>.tsv` or `<dataset id>.parquet`, the exact name; no fuzzy search; both for one id is an error. It is used only in the folder of an
imported bundle; the ingestion itself reads the file it is given and never looks for one (W5, D-0968).

Run: PYTHONPATH=. ./.venv/bin/python -m pytest libs/ingestion/tests/test_find_dataset_file.py -q
"""
import polars as pl
import pytest

from ingestion.ingestor import find_dataset_file, ingest
from utils.errors import IngestionError


def _schema():
    return {"null_values": [], "strip": False, "input_fields": {"a": {"type": "String"}}}


def test_a_tsv_is_found_by_its_exact_name(tmp_path):
    (tmp_path / "T.tsv").write_text("a\n1\n")
    assert find_dataset_file(tmp_path, "T") == tmp_path / "T.tsv"


def test_a_parquet_is_found_by_its_exact_name(tmp_path):
    pl.DataFrame({"a": ["1"]}).write_parquet(tmp_path / "T.parquet")
    assert find_dataset_file(tmp_path, "T") == tmp_path / "T.parquet"


def test_nothing_is_found_when_no_file_has_the_name(tmp_path):
    assert find_dataset_file(tmp_path, "T") is None


def test_a_longer_name_is_not_a_match(tmp_path):
    """The loose search `*<id>*.tsv` is gone: a file that only contains the id is not the dataset."""
    (tmp_path / "T_old.tsv").write_text("a\n1\n")
    (tmp_path / "xT.tsv").write_text("a\n1\n")
    (tmp_path / "sub").mkdir()
    (tmp_path / "sub" / "T.tsv").write_text("a\n1\n")
    assert find_dataset_file(tmp_path, "T") is None


def test_both_extensions_for_one_id_is_an_error_that_names_both(tmp_path):
    (tmp_path / "T.tsv").write_text("a\n1\n")
    pl.DataFrame({"a": ["2"]}).write_parquet(tmp_path / "T.parquet")
    with pytest.raises(IngestionError) as e:
        find_dataset_file(tmp_path, "T")
    assert "T.tsv" in str(e.value) and "T.parquet" in str(e.value)


def test_the_ingestion_reads_the_file_it_is_given_and_never_looks_for_one(tmp_path):
    """W5 (D-0968): `ingest` reads the file the caller names; a file named after the dataset id in the same folder is never read in its place."""
    pl.DataFrame({"a": ["x", "y"]}).write_parquet(tmp_path / "given.parquet")
    (tmp_path / "T.tsv").write_text("a\nnot this\n")
    assert ingest(tmp_path / "given.parquet", "T", _schema()).collect()["a"].to_list() == ["x", "y"]


def test_the_ingestion_reads_a_tsv_it_is_given(tmp_path):
    (tmp_path / "given.tsv").write_text("a\nx\ny\n")
    assert ingest(tmp_path / "given.tsv", "T", _schema()).collect()["a"].to_list() == ["x", "y"]


def test_a_file_that_is_not_there_is_named_and_nothing_else_is_read(tmp_path):
    (tmp_path / "T.tsv").write_text("a\n1\n")      # the file of the dataset id: never a fallback (D-0968)
    with pytest.raises(IngestionError) as e:
        ingest(tmp_path / "gone.tsv", "T", {**_schema(), "source": {"type": "local_tsv", "path": str(tmp_path / "T.tsv")}})
    assert "gone.tsv" in str(e.value) and "'T'" in str(e.value)
