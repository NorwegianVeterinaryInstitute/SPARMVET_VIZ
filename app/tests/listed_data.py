"""Test helper (slice W5): a recipe a test wrote with data paths in its sources is turned into what the app reads now.

A recipe names no data file (D-0967): its files are listed in the example-data file next to it (`<file stem>.data.yaml`, D-1022), with paths relative
to a base folder (an example-data path is never absolute, PA01). Many tests build a small world in a temporary folder and wrote the file of each table
into the recipe; `list_data(recipe_file)` takes those paths out of the recipe text (the same text edit as `assets/scripts/move_data_paths.py`), lists
them in the example-data file relative to the folder that holds them all, and returns that folder: the orchestrator of the test reads the files with
`DataOrchestrator(..., example_base=<it>)`.
"""
import importlib.util
import os
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]


def _mover():
    spec = importlib.util.spec_from_file_location("move_data_paths", ROOT / "assets" / "scripts" / "move_data_paths.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def list_data(recipe_file, base=None) -> Path:
    """Move the data paths of `recipe_file` into its example-data file; returns the folder the listed paths are relative to (`base` when given, else the
    deepest folder that holds every file). A relative path in the recipe is taken relative to `base` (default: the current folder)."""
    from utils.example_data import example_data_file_of, example_data_text
    mover = _mover()
    recipe_file = Path(recipe_file)
    text = recipe_file.read_text(encoding="utf-8")
    raw = yaml.load(text, Loader=mover._Loader)
    found = mover.paths_of(raw)
    resolved = {table: (Path(p) if Path(p).is_absolute() else Path(base or ".") / p).resolve() for table, p in found.items()}
    if base is None:
        base = Path(os.path.commonpath([str(p.parent) for p in resolved.values()])) if resolved else recipe_file.parent
    base = Path(base).resolve()
    listed = {table: os.path.relpath(p, base) for table, p in resolved.items()}
    recipe_file.write_text(mover.without_paths(text), encoding="utf-8")
    example_data_file_of(recipe_file).write_text(example_data_text(str(raw.get("id") or recipe_file.stem), listed), encoding="utf-8")
    return base
