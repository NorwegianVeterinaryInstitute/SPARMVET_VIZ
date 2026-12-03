"""Example data is never described as the user's upload (W4b review F1; D-0967: the screen and the export say it is the example data of the template).

What the design expects: a table read from a copy of the template's example data (`SessionFile.origin == "example"`) is named as such, with the path it was copied from, in the Data
Import file list and in the export's README.txt and report.qmd lines (`data_file_records`, `data_file_lines`); an upload keeps its words; a table read at its usual place keeps its words.
Why these tests do not depend on a structure being replaced: they use the two pure functions that write the words, with the real `SessionFile`.

Mutation index: M-F1a `data_file_records` ignores `origin` -> the records and lines tests fail; M-F1b `kept_file_words` ignores `origin` -> test_the_data_import_list_*.

Run: PYTHONPATH=. ./.venv/bin/python -m pytest app/tests/test_example_data_provenance_words.py -q
"""
from __future__ import annotations

from types import SimpleNamespace

from app.handlers.data_import_handlers import kept_file_words
from app.handlers.export_handlers import data_file_lines, data_file_records
from app.modules.session_data import SessionFile


def _orch(kept: dict):
    return SimpleNamespace(session_files=lambda recipe_id: kept)


def _copy(tmp_path, name: str, origin: str, original_path: str = "") -> SessionFile:
    path = tmp_path / name
    path.write_text("a\n1\n")
    return SessionFile(path=path, rel=f"data/{name}", sha256="0" * 64, original_name=name, origin=origin, original_path=original_path)


def test_the_data_import_list_says_example_data_for_a_copy_of_the_templates_example_data(tmp_path):
    example = kept_file_words(_copy(tmp_path, "amr.tsv", "example", "testing/data/amr.tsv"))
    upload = kept_file_words(_copy(tmp_path, "mine.tsv", "uploaded"))
    assert "example data of the template 'amr.tsv'" in example and "upload" not in example and "not your own file" in example
    assert upload == "your upload 'mine.tsv', kept by the app"


def test_the_export_records_and_lines_tell_example_data_from_an_upload_and_from_a_usual_place(tmp_path):
    ex = _copy(tmp_path, "amr.tsv", "example", "testing/data/amr.tsv")
    up = _copy(tmp_path, "mine.tsv", "uploaded")
    usual = tmp_path / "usual.tsv"
    usual.write_text("a\n1\n")
    records = data_file_records(_orch({"E": ex, "U": up}), "r", {"E": str(ex.path), "U": str(up.path), "P": str(usual)})
    assert records["E"]["read_from"] == "app_copy_of_example_data" and records["E"]["original_path"] == "testing/data/amr.tsv"
    assert records["U"]["read_from"] == "app_copy_of_upload" and "original_path" not in records["U"]
    assert records["P"]["read_from"] == "usual_place"
    lines = {line.split(":", 1)[0]: line for line in data_file_lines(records)}
    assert "the example data of the template" in lines["E"] and "copied from testing/data/amr.tsv" in lines["E"] and "not a file you uploaded" in lines["E"]
    assert "uploaded file" not in lines["E"]
    assert lines["U"].startswith("U: the uploaded file 'mine.tsv', kept by the app on ") and "example" not in lines["U"]
    assert lines["P"].startswith("P: 'usual.tsv', last modified ")


def test_an_example_copy_with_no_recorded_original_path_is_still_told_as_example_data(tmp_path):
    ex = _copy(tmp_path, "amr.tsv", "example", "")
    line = data_file_lines(data_file_records(_orch({"E": ex}), "r", {"E": str(ex.path)}))[0]
    assert "example data of the template" in line and "copied from" not in line
