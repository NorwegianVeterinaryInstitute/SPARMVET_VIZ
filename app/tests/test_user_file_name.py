"""The name of a data file in a message is the one the user knows, never the hash name of the session's copy (D-0744; the Restore refusal does the same)."""
from pathlib import Path

from app.modules.orchestrator import DataOrchestrator
from app.modules.session_data import SessionFile, user_file_name
from app.tests.tiny_recipe import tiny_recipe, write_tiny


def _copy(tmp_path: Path, text: str = "not_the_column\nx\n") -> SessionFile:
    folder = tmp_path / "data"
    folder.mkdir()
    path = folder / ("a1af2c70" * 8 + ".tsv")
    path.write_text(text)
    return SessionFile(path=path, rel=f"data/{path.name}", sha256="a1af2c70" * 8, original_name="my_samples.tsv")


def test_the_copy_is_shown_under_the_name_the_user_uploaded(tmp_path):
    f = _copy(tmp_path)
    assert user_file_name({"A": f}, "A", f.path) == "my_samples.tsv"


def test_a_path_that_is_not_the_copy_keeps_its_plain_name(tmp_path):
    f = _copy(tmp_path)
    assert user_file_name({"A": f}, "A", tmp_path / "other.tsv") == "other.tsv"
    assert user_file_name({"A": f}, "B", f.path) == f.path.name      # another table: not this copy
    assert user_file_name(None, "A", f.path) == f.path.name


def test_a_read_message_names_the_uploaded_file_not_the_hash(tmp_path):
    from utils.errors import IngestionError
    import pytest
    recipes = tmp_path / "recipes"
    write_tiny(recipes, tiny_recipe("wrong"), data_path=None)
    f = _copy(tmp_path)
    orch = DataOrchestrator(recipes)
    orch.set_session_files("wrong", {"A": f})
    schema = tiny_recipe("wrong")["data_schemas"]["A"]
    with pytest.raises(IngestionError) as err:
        orch._read_plain("A", schema, "wrong")
    assert "my_samples.tsv" in err.value.message and f.path.name not in err.value.message
