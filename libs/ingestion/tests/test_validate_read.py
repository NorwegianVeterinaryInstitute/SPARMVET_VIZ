"""validate_read: a damaged file fails as IngestionError (table, file, tip) at the read; anything that is not a content error is a bug and passes through.

Run: PYTHONPATH=... ./.venv/bin/python -m pytest libs/ingestion/tests/test_validate_read.py -q
"""
import polars as pl
import pytest

from ingestion.ingestor import validate_read
from utils.errors import IngestionError


def _scan(tmp_path, content: bytes):
    path = tmp_path / "t.tsv"
    path.write_bytes(content)
    return pl.scan_csv(path, separator="\t", infer_schema=False)


def test_a_readable_file_passes(tmp_path):
    validate_read(_scan(tmp_path, b"a\tb\n1\t2\n"), "T", "t.tsv")


@pytest.mark.parametrize("content", [b"a\tb\n1\t2\n3\t4\t5\n", b'a\n"x\ny\n', b"a\nx\xff\n"], ids=["ragged", "open quote", "not utf-8"])
def test_a_damaged_file_is_an_ingestion_error_naming_table_and_file(tmp_path, content):
    with pytest.raises(IngestionError) as raised:
        validate_read(_scan(tmp_path, content), "T", "t.tsv")
    assert "'T'" in raised.value.message and "t.tsv" in raised.value.message and raised.value.tip
    assert isinstance(raised.value.__cause__, pl.exceptions.ComputeError)


def test_an_error_that_is_not_a_file_content_error_is_not_hidden(tmp_path):
    lf = _scan(tmp_path, b"a\n1\n").select(pl.col("missing_column"))
    with pytest.raises(pl.exceptions.ColumnNotFoundError):
        validate_read(lf, "T", "t.tsv")


def test_a_missing_file_is_an_ingestion_error_naming_table_and_file(tmp_path):
    lf = pl.scan_csv(tmp_path / "gone.tsv", separator="\t", infer_schema=False)
    with pytest.raises(IngestionError) as raised:
        validate_read(lf, "T", "gone.tsv")
    assert "'T'" in raised.value.message and "gone.tsv" in raised.value.message and raised.value.tip
