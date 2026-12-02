"""Running a restored session on its KEPT COPY of the recipe (session register slice S6b; D-0721, D-0716, D-0744, D-0722; Eve 2026-12-02, FOR_EVE item 17, option c).

What the HOME user needs: a session was saved on one version of a recipe. When the recipe on disk was edited since, the saved audit steps must not be applied to another recipe
without the user knowing. The session therefore runs on the copy of the recipe the app kept when the session was open on it (`recipe_snapshot`), and the screen and the export say so.

How it works: `open_run` reads the kept copy from the store (checked: the file is there, its content is the hash recorded when it was kept, its files make the recipe hash the save
records), writes its files into a folder named by that hash (`<app folder>/recipe_copies/<hash>/`, the files with their relative paths, so the loader finds its includes) and
returns a `RecipeRun`. `DataOrchestrator.recipe_file(recipe_id)` is the ONE function that says which recipe file a view runs: the file of the run when the view runs on a copy,
else the recipe on disk. The folder is derived data: it is made again from the store when it is missing, and the folders are removed at the start of the app (`clean_copies`).

NOT here: the explicit act "update the session to the current recipe" (slice S7); BLUEPRINT (it opens the recipe on disk, D-0848: it is not rebuilt).

PROVISIONAL (the builder's): the folder names, the field names of the record in the export, every sentence.

Pure: no Shiny. Consumed by: app/modules/orchestrator.py (recipe_file, set_recipe_run), app/handlers/session_handlers.py (Restore), app/handlers/home_theater.py (the banner,
the sync), app/handlers/export_handlers.py (the record in the export), app/src/bootloader.py (clean_copies at start).
If deleted: a restored session runs on the recipe on disk, whatever it was saved on.
"""
from __future__ import annotations

# @deps
# provides: class:RecipeRun, function:open_run, function:clean_copies, function:run_banner_words, function:run_record, function:recipe_run_words, function:disk_hash_of, constant:COPIES_FOLDER_KEY
# consumes: app/modules/recipe_snapshot.py (read_kept, difference, difference_words, SnapshotError, RecipeSnapshot), app/modules/session_register.py (snapshot_record, imported_without), app/modules/data_store.py (path_of), app/modules/cache_keys.py (load_data_analysis_recipe), app/modules/error_notice.py (notice)
# consumed_by: app/modules/orchestrator.py, app/handlers/session_handlers.py, app/handlers/home_theater.py, app/handlers/export_handlers.py, app/src/bootloader.py, app/tests/test_recipe_run.py
# doc: .claude/design/session_register.md#9i, .claude/knowledge/decision_ledger.md (D-0721, D-0716, D-0744, D-0722, D-0848)
# @end_deps

import os
import shutil
from dataclasses import dataclass
from pathlib import Path
from typing import Mapping

from app.modules import data_store
from app.modules import recipe_snapshot as rs
from app.modules.cache_keys import load_data_analysis_recipe
from app.modules.error_notice import notice

COPIES_FOLDER_KEY = "recipe_copies"      # the key of the folder in `app_root.FOLDERS`
_UP = "_up"                              # the folder name that stands for ".." in a copy (a recipe may include a file above its own folder)


def disk_hash_of(path: Path | None) -> str:
    """The recipe hash of the recipe on disk at `path`, or "" when it cannot be read (the caller says so in words)."""
    if path is None:
        return ""
    try:
        return load_data_analysis_recipe(path).data_analysis_recipe_sha256
    except Exception:      # noqa: BLE001 - "" means "not readable": the comparison is then told as not made, never guessed
        return ""


def _leading_ups(rel: str) -> int:
    count = 0
    for part in Path(rel).parts:
        if part != "..":
            break
        count += 1
    return count


def _write_tree(root: Path, snapshot: rs.RecipeSnapshot) -> Path:
    """Write the files of `snapshot` below `root` and return the path of the entry file. A relative path that climbs out of the entry's folder keeps its place below `root`
    (the entry sits `depth` folders down), so nothing is ever written outside `root`. Files whose text is already there are not written again."""
    depth = max((_leading_ups(rel) for rel in snapshot.files), default=0)
    base = root.joinpath(*([_UP] * depth))
    root_resolved = root.resolve()
    for rel, text in snapshot.files.items():
        target = (base / rel).resolve()
        if root_resolved not in target.parents:
            raise rs.SnapshotError(f"the kept copy names a file outside its own folder ({rel})")
        data = text.encode("utf-8")
        if target.is_file() and target.read_bytes() == data:
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        tmp = target.with_name(target.name + ".tmp")
        tmp.write_bytes(data)
        os.replace(tmp, target)
    return base / snapshot.entry


@dataclass(frozen=True)
class RecipeRun:
    """A view that runs on the kept copy of a recipe. `path` is the entry file of the copy (the one `recipe_file` returns); `sha256` is the hash of the copy (the hash the restored save
    records); `disk_sha256` the hash of the recipe on disk when the run was opened ("" when it could not be read); `differs` says in words which files differ from the recipe on disk."""
    recipe_id: str
    sha256: str
    path: Path
    disk_sha256: str
    differs: str
    taken_at: str
    files: int
    session_id: str
    record: Mapping
    store_root: Path
    root: Path

    def ensure(self) -> Path:
        """The entry file of the copy. A file that was removed (the folders are removed at the start of another process) is made again from the store, checked as at the opening."""
        if self.path.is_file():
            return self.path
        snapshot = rs.read_kept(self.store_root, self.record)
        return _write_tree(self.root, snapshot)


def open_run(store_root: Path, copies_root: Path, register: Mapping, recipe_id: str, saved_sha256: str, disk_path: Path | None, session_id: str) -> RecipeRun:
    """The run on the kept copy of the recipe version `saved_sha256` of the session `register`. Raises `recipe_snapshot.SnapshotError` with the plain reason when the app has no usable
    copy of that version (the session was made before the app kept copies, the copy was not carried by a session zip, or it was deleted or changed outside the app)."""
    from app.modules import session_register as sr
    record = sr.snapshot_record(register, saved_sha256)
    if record is None:
        raise rs.SnapshotError("the app has no kept copy of the recipe version this session was saved on (the session was made before the app kept copies of recipes)")
    try:
        copy_present = data_store.path_of(store_root, record.get("store_path")).is_file()
    except ValueError:
        copy_present = False
    if record.get("content_sha256") in sr.imported_without(register) and not copy_present:
        raise rs.SnapshotError("this session was imported from a session zip, and a session zip does not carry the copy of the recipe")
    snapshot = rs.read_kept(store_root, record)
    root = Path(copies_root) / saved_sha256[:24]
    path = _write_tree(root, snapshot)
    disk_sha = disk_hash_of(disk_path)
    if disk_path is None:
        differs = "the recipe on disk could not be compared here"
    else:
        try:
            differs = rs.difference_words(rs.difference(snapshot, disk_path)) or "no file of the recipe differs in text"
        except rs.SnapshotError as exc:
            differs = f"the recipe on disk cannot be compared ({exc})"
    return RecipeRun(recipe_id=recipe_id, sha256=saved_sha256, path=path, disk_sha256=disk_sha, differs=differs, taken_at=str(record.get("taken_at") or ""),
                     files=int(record.get("files") or len(snapshot.files)), session_id=session_id, record=dict(record), store_root=Path(store_root), root=root)


def clean_copies(copies_root: Path) -> list[str]:
    """Remove the folders of the copies written by an earlier run of the app (derived data, made again from the store when needed); returns the names removed."""
    root = Path(copies_root)
    removed: list[str] = []
    if not root.is_dir():
        return removed
    for child in sorted(root.iterdir()):
        if child.is_dir():
            shutil.rmtree(child, ignore_errors=True)
            removed.append(child.name)
    return removed


def run_banner_words(run: RecipeRun) -> str:
    """The plain sentence HOME shows while the view runs on a kept copy (PROVISIONAL)."""
    return notice(
        f"This view runs on the app's kept copy of the recipe '{run.recipe_id}', not on the recipe on disk: the copy is the version this session was saved on "
        f"({run.files} file(s), kept {run.taken_at[:10] or 'on an unknown day'}, hash {run.sha256[:12]}). Compared with the recipe on disk now ({run.disk_sha256[:12] or 'not readable'}): {run.differs}",
        "the figures and the tables follow the copy; an export from here names it. To run the recipe on disk instead, use the button here (the audit steps then run on that recipe, which they were not made on)")


def run_record(run: RecipeRun | None, recipe_id: str, view_sha256: str) -> dict:
    """The record of which recipe the view ran, for the export (`effective_run.yaml` and the texts): always written, so that a reader can tell a run on the disk recipe from a run on a copy."""
    if run is None:
        return {"recipe_id": recipe_id, "ran_on": "the recipe on disk", "recipe_sha256": view_sha256}
    return {"recipe_id": recipe_id, "ran_on": "the session's kept copy of the recipe", "recipe_sha256": run.sha256, "recipe_on_disk_sha256": run.disk_sha256 or "not readable",
            "files_in_the_copy": run.files, "kept_on": run.taken_at, "differs_from_the_recipe_on_disk": run.differs, "session_id": run.session_id}


def recipe_run_words(record: Mapping) -> str:
    """The one plain sentence of an export about the recipe the figures ran on (`run_record`'s dictionary): README.txt and report.qmd say it in every bundle."""
    if record.get("ran_on") != "the session's kept copy of the recipe":
        return f"the recipe on disk (hash {str(record.get('recipe_sha256') or 'not known')[:12]})"
    return (f"the app's kept copy of the recipe, which is the version the session was saved on (hash {str(record.get('recipe_sha256'))[:12]}, {record.get('files_in_the_copy')} file(s), kept on "
            f"{str(record.get('kept_on') or 'an unknown day')[:10]}); the recipe on disk was then another version (hash {str(record.get('recipe_on_disk_sha256'))[:12]}): "
            f"{record.get('differs_from_the_recipe_on_disk')}")
