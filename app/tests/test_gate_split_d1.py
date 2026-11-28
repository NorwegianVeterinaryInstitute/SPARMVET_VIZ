"""D1 of HOME-DEMO-UPLOAD (D-0698, D-0745): the check of a recipe is split.

The STRUCTURE check at app start decides whether a recipe is listed. The DATA check only says whether the recipe can be opened now: a recipe
without its data is listed and waits (`waiting_data_analysis_recipes`), it is taken back when its data appears with no restart, and a table with no
rows is valid with a plain warning.
"""
import os
import shutil
from pathlib import Path

import pytest
import yaml

from app.src.bootloader import Bootloader
from app.tests.test_data_analysis_recipe_load_gate import _deployment
from app.tests.tiny_recipe import tiny_recipe, write_tiny

REPO = Path(__file__).resolve().parents[2]
TINY = REPO / "assets" / "test_data" / "tiny" / "A.tsv"


@pytest.fixture(autouse=True)
def clean_launch_env(monkeypatch, tmp_path):
    for var in ("SPARMVET_DEPLOYMENT", "SPARMVET_APP_FEATURES", "SPARMVET_DATA_ANALYSIS_RECIPE"):
        monkeypatch.delenv(var, raising=False)
    monkeypatch.setenv("HOME", str(tmp_path / "home"))
    (tmp_path / "home").mkdir()
    monkeypatch.chdir(REPO)


@pytest.fixture
def data_dir(tmp_path):
    """A folder for the data files INSIDE the project (a recipe path may not go to a parent folder, PA01); tmpAI is git-ignored scratch."""
    folder = REPO / "tmpAI" / "d1_gate_tests" / tmp_path.name
    folder.mkdir(parents=True)
    yield folder
    shutil.rmtree(folder, ignore_errors=True)


def _start(tmp_path, monkeypatch, data_file: Path, **extra):
    dep, root = _deployment(tmp_path, **extra)
    write_tiny(root / "data_analysis_recipes", tiny_recipe("late", data_path="./" + os.path.relpath(data_file, REPO)))   # recipe paths are relative to the project root
    monkeypatch.setenv("SPARMVET_DEPLOYMENT", str(dep))
    return Bootloader(), root


def test_a_recipe_without_its_data_is_listed_and_waits(tmp_path, monkeypatch, data_dir):
    b, _ = _start(tmp_path, monkeypatch, data_dir / "later" / "A.tsv")
    assert "late" in b.available_data_analysis_recipes
    assert b.rejected_data_analysis_recipes == {}
    assert any("cannot be loaded" in p for p in b.waiting_data_analysis_recipes["late"]["problems"])


def test_a_recipe_with_its_data_is_not_waiting(tmp_path, monkeypatch, data_dir):
    b, _ = _start(tmp_path, monkeypatch, TINY)
    assert "late" in b.available_data_analysis_recipes
    assert b.waiting_data_analysis_recipes == {} and b.data_analysis_recipe_data_warnings == {}


def test_the_recipe_is_taken_back_when_its_data_appears_with_no_restart(tmp_path, monkeypatch, data_dir):
    data = data_dir / "later" / "A.tsv"
    b, _ = _start(tmp_path, monkeypatch, data)
    assert "late" in b.waiting_data_analysis_recipes
    version = b.data_analysis_recipe_gate_version
    assert b.recheck_changed_data_analysis_recipes() == []          # nothing moved: no check runs, the version stays
    assert b.data_analysis_recipe_gate_version == version
    data.parent.mkdir()
    shutil.copy(TINY, data)                                          # the data appears
    assert b.recheck_changed_data_analysis_recipes() == ["late"]
    assert "late" not in b.waiting_data_analysis_recipes
    assert "late" in b.available_data_analysis_recipes
    assert b.data_analysis_recipe_gate_version == version + 1


def test_data_that_goes_away_again_makes_the_recipe_wait_again(tmp_path, monkeypatch, data_dir):
    """Both directions: the test fails if only the way back were watched."""
    data = data_dir / "later" / "A.tsv"
    data.parent.mkdir()
    shutil.copy(TINY, data)
    b, _ = _start(tmp_path, monkeypatch, data)
    assert b.waiting_data_analysis_recipes == {}
    data.unlink()
    assert b.recheck_changed_data_analysis_recipes() == ["late"]
    assert "late" in b.waiting_data_analysis_recipes and "late" in b.available_data_analysis_recipes


def test_a_data_file_with_bad_content_waits_with_its_reason_and_is_not_unlisted(tmp_path, monkeypatch, data_dir):
    data = data_dir / "A.tsv"
    data.write_text("not_the_column\nx\n")
    b, _ = _start(tmp_path, monkeypatch, data)
    assert "late" in b.available_data_analysis_recipes and "late" in b.waiting_data_analysis_recipes


def test_a_table_with_no_rows_is_valid_with_a_plain_warning(tmp_path, monkeypatch, data_dir):
    data = data_dir / "A.tsv"
    data.write_text("a\n")                                           # the header and no row
    b, _ = _start(tmp_path, monkeypatch, data)
    assert "late" in b.available_data_analysis_recipes
    assert b.waiting_data_analysis_recipes == {}
    (warning,) = b.data_analysis_recipe_data_warnings["late"]
    assert "no rows" in warning and "wrong format" in warning


def test_the_warning_goes_when_rows_appear(tmp_path, monkeypatch, data_dir):
    data = data_dir / "A.tsv"
    data.write_text("a\n")
    b, _ = _start(tmp_path, monkeypatch, data)
    assert "late" in b.data_analysis_recipe_data_warnings
    data.write_text("a\nx\ny\n")
    assert b.recheck_changed_data_analysis_recipes() == ["late"]
    assert b.data_analysis_recipe_data_warnings == {}


def test_a_recipe_that_fails_its_structure_is_still_rejected_and_never_waits(tmp_path, monkeypatch, data_dir):
    dep, root = _deployment(tmp_path)
    (root / "data_analysis_recipes" / "broken.yaml").write_text("id: broken\n")
    monkeypatch.setenv("SPARMVET_DEPLOYMENT", str(dep))
    b = Bootloader()
    assert "broken" in b.rejected_data_analysis_recipes and "broken" not in b.waiting_data_analysis_recipes
    assert b.available_data_analysis_recipes == {}


def test_a_repaired_structure_and_missing_data_gives_a_waiting_recipe(tmp_path, monkeypatch, data_dir):
    """A recipe rejected for its structure, then saved fixed while its data is not there, comes back as listed and waiting."""
    dep, root = _deployment(tmp_path)
    folder = root / "data_analysis_recipes"
    (folder / "late.yaml").write_text("id: late\n")
    monkeypatch.setenv("SPARMVET_DEPLOYMENT", str(dep))
    b = Bootloader()
    assert "late" in b.rejected_data_analysis_recipes
    write_tiny(folder, tiny_recipe("late", data_path="./" + os.path.relpath(data_dir / "none" / "A.tsv", REPO)))
    assert b.recheck_changed_data_analysis_recipes() == ["late"]
    assert "late" in b.available_data_analysis_recipes and "late" in b.waiting_data_analysis_recipes
    assert "late" not in b.rejected_data_analysis_recipes


def test_a_recipe_that_cannot_be_read_at_all_is_rejected_and_is_not_a_waiting_recipe(tmp_path, monkeypatch):
    """A missing include or a YAML error is a problem of the recipe, not of its data: it unlists the recipe (found by test_shiny_gate_gap)."""
    dep, root = _deployment(tmp_path)
    folder = root / "data_analysis_recipes"
    write_tiny(folder, tiny_recipe("late"))
    path = folder / "late.yaml"
    good = path.read_text()
    monkeypatch.setenv("SPARMVET_DEPLOYMENT", str(dep))
    b = Bootloader()
    assert "late" in b.available_data_analysis_recipes
    path.write_text(good + "\nbroken: [unclosed: {\n")
    assert b.recheck_changed_data_analysis_recipes() == ["late"]
    assert "late" in b.rejected_data_analysis_recipes and "late" not in b.available_data_analysis_recipes
    assert "late" not in b.waiting_data_analysis_recipes
    path.write_text(good)
    assert b.recheck_changed_data_analysis_recipes() == ["late"]
    assert "late" in b.available_data_analysis_recipes and "late" not in b.rejected_data_analysis_recipes


def test_the_named_recipe_stays_the_recipe_of_home_after_the_gate_drops_it(tmp_path, monkeypatch):
    """HOME says "this recipe is not available" for the recipe it was started on; the default must not become "no recipe chosen" then
    (found by test_shiny_gate_gap, hidden selector)."""
    dep, root = _deployment(tmp_path, default_data_analysis_recipe="late")
    folder = root / "data_analysis_recipes"
    write_tiny(folder, tiny_recipe("late"))
    path = folder / "late.yaml"
    good = path.read_text()
    monkeypatch.setenv("SPARMVET_DEPLOYMENT", str(dep))
    b = Bootloader()
    assert b.get_default_data_analysis_recipe() == "late"
    path.write_text(good + "\nbroken: [unclosed: {\n")
    b.recheck_changed_data_analysis_recipes()
    assert "late" in b.rejected_data_analysis_recipes
    assert b.get_default_data_analysis_recipe() == "late"
