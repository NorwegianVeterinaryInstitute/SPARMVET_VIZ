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


def copy_template(source_dir, folder, recipe_id: str) -> Path:
    """Copy a shipped template into `folder` as a test's recipe folder: its file, its folder of included files and its example-data file (W5: the template's data is
    listed there, relative to the project root). Returns the path of the copied recipe file."""
    import shutil
    from utils.example_data import example_data_file_of
    source_dir, folder = Path(source_dir), Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    shutil.copy(source_dir / f"{recipe_id}.yaml", folder / f"{recipe_id}.yaml")
    if (source_dir / recipe_id).is_dir():
        shutil.copytree(source_dir / recipe_id, folder / recipe_id, dirs_exist_ok=True)
    listing = example_data_file_of(source_dir / f"{recipe_id}.yaml")
    if listing.is_file():
        shutil.copy(listing, folder / listing.name)
    return folder / f"{recipe_id}.yaml"


def take_example(view, recipe_id: str) -> dict:
    """What "Continue" does in HOME (W4b): the view copies the example data of the template into its intake folder and reads those copies. A view of HOME reads only the
    session (W5: the recipe names no data file); a test of a session starts from its example data this way. Returns {table: SessionFile}."""
    import contextlib
    import io
    from app.modules.example_data_use import take_example_data
    with contextlib.redirect_stdout(io.StringIO()):
        taken = take_example_data(view, recipe_id)
    assert taken.imported and not taken.not_imported and not taken.problems, (taken.not_imported, taken.problems)
    return taken.imported


def relist(recipe_file, base, replace: dict, source_base=None) -> Path:
    """Give one or more tables of a copied template other data files (W5: the data is named in the example-data file, never in the recipe). Every file the
    example-data file lists (relative to `source_base`, default the project root) is copied under `base` at the same relative path, the files of `replace`
    ({table: file}) are copied in their place, and the example-data file is written again relative to `base`. Returns `base` (the `example_base` of the test)."""
    import shutil
    from utils.example_data import example_data_file_of, example_data_text, read_example_data
    recipe_file, base = Path(recipe_file), Path(base)
    listing = example_data_file_of(recipe_file)
    rid = str((yaml.safe_load(listing.read_text(encoding="utf-8")) or {}).get("recipe_id"))
    read = read_example_data(listing, rid, None, base=source_base or ROOT)
    listed = {}
    for table, entry in read.entries.items():
        rel = Path(entry.text[2:] if entry.text.startswith("./") else entry.text)
        target = base / (Path("replaced") / table / Path(replace[table]).name if table in replace else rel)
        target.parent.mkdir(parents=True, exist_ok=True)
        if not target.exists():
            shutil.copy(replace.get(table, entry.path), target)
        listed[table] = str(target.relative_to(base))
    listing.write_text(example_data_text(rid, listed), encoding="utf-8")
    return base
