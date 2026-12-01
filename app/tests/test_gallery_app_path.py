"""The gallery examples through the app's own path: the table, the picture, the comparison (spec section 9: G2, G5).

- the data contract (D-0896, Eve 2026-12-01): an example may have recipe steps and declared types, because a
  computation belongs in the recipe, where a reader can see it, and a real fix of the data stays in the data file.
  The table the app builds (the path HOME uses) must equal what the recipe says: the plain file read with its
  declared types when the recipe has no steps, and the independent computation named in `EXPECTED` when it has;
  a step that changes the table without being named there fails the test, so nothing changes a picture silently;
- the picture: every example is drawn by ConfigManager, DataOrchestrator and VizFactory, at the one standard size;
- the comparison of a new picture with the committed one (identical, size only, differs, new), and what --apply writes.

Run: PYTHONPATH=. ./.venv/bin/python -m pytest app/tests/test_gallery_app_path.py -q
"""
import importlib.util
import shutil
import sys
from pathlib import Path

import polars as pl
import pytest
import yaml
from PIL import Image

from app.modules.gallery_examples import PREVIEW_SIZE, example_table, render_example
from utils.errors import IngestionError

ROOT = Path(__file__).resolve().parents[2]
SHIPPED = ROOT / "assets" / "gallery_data"
# The examples that cannot be standard recipes yet (the same list as libs/viz_gallery/tests/test_gallery_examples_are_recipes.py).
WAITING: set = set()

_spec = importlib.util.spec_from_file_location("gallery_previews", ROOT / "assets/scripts/gallery_previews.py")
previews = importlib.util.module_from_spec(_spec)
sys.modules["gallery_previews"] = previews
_spec.loader.exec_module(previews)


def _accepted_names():
    return sorted(d.name for d in SHIPPED.iterdir() if d.is_dir() and d.name not in WAITING)


# ---- the data contract and the picture ------------------------------------------------------------------------------------

def _recipe(folder: Path) -> dict:
    return yaml.safe_load((folder / "data_analysis_recipe.yaml").read_text(encoding="utf-8"))


def _declared(folder: Path) -> pl.DataFrame:
    """The data file read plainly, with the types the recipe declares for its columns and no step."""
    schema = _recipe(folder)["data_schemas"]["example"]["input_fields"]
    return pl.read_csv(folder / "example_data.tsv", separator="\t", infer_schema_length=None,
                       schema_overrides={column: getattr(pl, field["type"]) for column, field in schema.items()})


def _log2_mic(plain: pl.DataFrame) -> pl.DataFrame:
    return plain.with_columns(log2_mic=pl.col("mic_value").log(2).round(6))


def _by_value_as_category(column: str, by: str):
    return lambda plain: plain.sort(by, maintain_order=True).with_columns(pl.col(column).cast(pl.Categorical))


# The examples whose recipe has steps: the table each must give, computed here a second way (the steps are visible in the recipe).
EXPECTED = {
    "bar_horizontal": _by_value_as_category("amr_class", "mean_resistance"),
    "lollipop_advanced": _by_value_as_category("species", "avg_growth"),
    "connected_scatter": lambda plain: plain.sort(["drug_class", "year"], maintain_order=True),
    "ecdf": _log2_mic,
    "freqpoly": _log2_mic,
    "tile_simple": lambda plain: plain.group_by(["species", "amr_class"], maintain_order=True).agg(
        mean_growth_index=pl.col("growth_index").mean(), isolates=pl.len()),
}


def _has_steps(folder: Path) -> bool:
    recipe = _recipe(folder)
    plot = next(iter(recipe["analysis_groups"]["example"]["plots"].values()))
    return bool(recipe["data_schemas"]["example"]["tier1"]["steps"] or (plot.get("tier3") or {}).get("steps"))


@pytest.mark.parametrize("name", _accepted_names())
def test_the_table_of_an_example_equals_what_its_recipe_says_and_its_plot_is_drawn(name, tmp_path, monkeypatch):
    monkeypatch.chdir(ROOT)
    folder = SHIPPED / name
    table = example_table(folder, tmp_path / "work")
    plain = _declared(folder)
    if name in EXPECTED:
        assert _has_steps(folder)
        expected = EXPECTED[name](plain)
    else:
        assert not _has_steps(folder), f"{name} has recipe steps: write the table they must give in EXPECTED"
        expected = plain
    assert table.schema == expected.schema
    assert table.equals(expected)
    picture = render_example(folder, tmp_path / "work", tmp_path / f"{name}.png")
    with Image.open(picture) as image:
        assert image.size == (PREVIEW_SIZE["width"] * PREVIEW_SIZE["dpi"], PREVIEW_SIZE["height"] * PREVIEW_SIZE["dpi"])


def test_expected_names_only_examples_that_have_steps():
    assert set(EXPECTED) <= set(_accepted_names())
    assert all(_has_steps(SHIPPED / n) for n in EXPECTED)


def _project_with_example(tmp_path: Path, name: str = "bar_simple") -> Path:
    """A small project folder holding one shipped example; returns the example folder."""
    target = tmp_path / "assets" / "gallery_data" / name
    shutil.copytree(SHIPPED / name, target)
    return target


def test_an_example_whose_data_does_not_fit_its_contract_gets_no_picture(tmp_path, monkeypatch):
    folder = _project_with_example(tmp_path)
    monkeypatch.chdir(tmp_path)
    data = folder / "example_data.tsv"
    data.write_text(data.read_text().rstrip("\n") + "\nX\tE. coli\tBeta-lactam\tnot a number\n")
    with pytest.raises(IngestionError, match="not a number"):
        render_example(Path("assets/gallery_data/bar_simple"), tmp_path / "work", tmp_path / "out.png")
    assert not (tmp_path / "out.png").exists()


def test_an_example_without_its_data_file_gets_no_picture(tmp_path, monkeypatch):
    folder = _project_with_example(tmp_path)
    monkeypatch.chdir(tmp_path)
    (folder / "example_data.tsv").unlink()
    with pytest.raises(IngestionError):
        render_example(Path("assets/gallery_data/bar_simple"), tmp_path / "work", tmp_path / "out.png")
    assert not (tmp_path / "out.png").exists()


def test_two_examples_drawn_in_one_work_folder_stay_separate(tmp_path, monkeypatch):
    monkeypatch.chdir(ROOT)
    first = example_table(SHIPPED / "bar_simple", tmp_path / "work")
    second = example_table(SHIPPED / "line_simple", tmp_path / "work")
    again = example_table(SHIPPED / "bar_simple", tmp_path / "work")
    assert first.columns != second.columns and first.equals(again)


# ---- comparing a new picture with the committed one ---------------------------------------------------------------------

def _picture(path: Path, size=(40, 20), colour=(255, 255, 255), dot=None) -> Path:
    image = Image.new("RGB", size, colour)
    if dot:
        image.putpixel(dot, (0, 0, 0))
    image.save(path, dpi=(10, 10))
    return path


def _no_redraw(size, path):
    raise AssertionError("a picture of the same size is never drawn again")


def test_compare_identical_differs_and_new(tmp_path):
    new = _picture(tmp_path / "new.png")
    assert previews.compare("a", new, _picture(tmp_path / "same.png"), _no_redraw).verdict == "identical"
    changed = previews.compare("a", new, _picture(tmp_path / "dot.png", dot=(3, 3)), _no_redraw)
    assert changed.verdict == "differs" and changed.detail == "0.12% of the pixels" and not changed.content_unchanged
    assert previews.compare("a", new, tmp_path / "missing.png", _no_redraw).verdict == "new"


def test_compare_another_size_draws_again_at_the_old_size(tmp_path):
    new = _picture(tmp_path / "new.png", size=(48, 30))
    old = _picture(tmp_path / "old.png", size=(40, 30))
    asked = []

    def redraw_same(size, path):
        asked.append(size)
        return _picture(path, size=(40, 30))

    row = previews.compare("a", new, old, redraw_same)
    assert row.verdict == "size only" and row.content_unchanged and "40x30 before, 48x30 now" in row.detail
    assert asked == [{"width": 4.0, "height": 3.0, "dpi": 10}]
    row = previews.compare("a", new, old, lambda size, path: _picture(path, size=(40, 30), dot=(1, 1)))
    assert row.verdict == "differs" and "at the old size" in row.detail
    row = previews.compare("a", new, old, lambda size, path: _picture(path, size=(41, 30)))
    assert row.verdict == "differs" and "was not compared" in row.detail


def test_apply_writes_only_the_pictures_whose_content_did_not_change(tmp_path, monkeypatch):
    folder = _project_with_example(tmp_path)
    monkeypatch.chdir(tmp_path)
    gallery, out = Path("assets/gallery_data"), tmp_path / "out"
    committed = (folder / "preview_plot.png").read_bytes()
    first, = previews.run(gallery, out)
    assert first.name == "bar_simple" and (folder / "preview_plot.png").read_bytes() == committed   # a dry run writes nothing
    _picture(folder / "preview_plot.png", size=(960, 600))        # a committed picture with another content
    blank = (folder / "preview_plot.png").read_bytes()
    row, = previews.run(gallery, out, apply=True)
    assert row.verdict == "differs" and (folder / "preview_plot.png").read_bytes() == blank
    row, = previews.run(gallery, out, apply=True, changed=True)
    assert row.verdict == "differs" and (folder / "preview_plot.png").read_bytes() != blank
    (folder / "preview_thumb.png").unlink()
    row, = previews.run(gallery, out, apply=True)
    assert row.verdict == "identical" and (folder / "preview_thumb.png").is_file()
    (folder / "preview_plot.png").unlink()
    row, = previews.run(gallery, out)
    assert row.verdict == "error" and "GP05" in row.detail          # no picture: the example fails the check, nothing is drawn
    with pytest.raises(ValueError, match="no such example folder"):
        previews.run(gallery, out, only=["missing"])


def test_the_picture_key_is_written_only_when_a_picture_is_kept_or_written(tmp_path, monkeypatch):
    """D-0400: the drawing script writes the key; a dry run, and a differing picture that is not applied, leave the key alone."""
    from viz_gallery.picture_key import KEY_FILE, picture_status

    folder = _project_with_example(tmp_path)
    monkeypatch.chdir(tmp_path)
    (folder / KEY_FILE).unlink()                                  # the copy of the shipped example carries its key
    gallery, out = Path("assets/gallery_data"), tmp_path / "out"
    previews.run(gallery, out)
    assert not (folder / KEY_FILE).exists()                       # a dry run writes no key
    _picture(folder / "preview_plot.png", size=(960, 600))        # another content: the picture is not the drawing
    previews.run(gallery, out, apply=True)
    assert not (folder / KEY_FILE).exists()                       # not applied: no key, the picture is "not current"
    previews.run(gallery, out, apply=True, changed=True)
    assert picture_status(folder)[0] is True                      # written: the key of what was drawn
    (folder / "example_data.tsv").write_bytes((folder / "example_data.tsv").read_bytes() + b"\n")
    assert picture_status(folder)[0] is False
