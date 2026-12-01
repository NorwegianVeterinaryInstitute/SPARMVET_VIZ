"""The snapshot of a recipe: the files of the recipe as they were when a session used them, kept in the app's store (session register slice S6; D-0721, D-0722, D-0744).

What the HOME user needs: a recipe of the same name can be edited after a session was made, and the session's saved audit steps were made on the earlier recipe, not on the edited one. The app
keeps, for every version of the recipe a session was open on, ONE file in the store `SPARMVET-VIZ_APP/data_hashed/` that holds every file of the recipe (the entry file and every included
file, with its path relative to the entry file), named by the hash of its own content. The register of the session points to it (`recipe_snapshots`). At Restore the app can then say plainly
whether the recipe now on disk is the one the session was saved on and, when it is not, which files differ.

How it is verified: the snapshot reproduces the hash the session recorded for the recipe (`data_analysis_recipe_sha256`, the hash of the file set: `cache_keys.fileset_hash_of`), so a
snapshot is only ever kept when the files read are exactly the files that hash names; a snapshot that no longer reproduces it, or whose file in the store changed, is told, never used.

The same recipe version kept by two sessions is ONE file in the store (the content is the same, nothing session specific is inside it), deleted only when no session refers to it (D-0722).

NOT here (not decided, S6 report): running a session on its snapshot. The recipe a view runs is still the file on disk; the plot slots of HOME are registered at start from the recipes on disk.
The explicit act "update to the current recipe" is slice S7.

PROVISIONAL (the builder's, the owner has not seen them): the file form (a JSON file `<hash>.recipe.json`), the field names of the record, every sentence.

Pure: no Shiny. Consumed by: app/modules/session_manager.py (keeping a snapshot when a register notes a recipe), app/handlers/session_handlers.py (Restore).
If deleted: a session cannot say what recipe it was saved on beyond a hash.
"""
from __future__ import annotations

# @deps
# provides: class:RecipeSnapshot, class:SnapshotError, class:Difference, function:take, function:serialize, function:parse, function:keep, function:read_kept, function:verify_record, function:difference, function:difference_words, function:recipe_notice, constant:SNAPSHOT_SUFFIX
# consumes: app/modules/cache_keys.py (load_data_analysis_recipe, fileset_hash_of), app/modules/data_store.py (put_bytes, path_of, sha256_of), app/modules/error_notice.py (notice)
# consumed_by: app/modules/session_manager.py, app/handlers/session_handlers.py, app/tests/test_recipe_snapshot.py
# doc: .claude/design/session_register.md#5c, .claude/knowledge/decision_ledger.md (D-0721, D-0722, D-0744)
# @end_deps

import hashlib
import json
import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Mapping

from app.modules import data_store
from app.modules.cache_keys import fileset_hash_of, load_data_analysis_recipe
from app.modules.error_notice import notice

SNAPSHOT_SUFFIX = data_store.RECIPE_SUFFIX
FORMAT = 1


class SnapshotError(ValueError):
    """A snapshot cannot be made, read or trusted; the message is the plain reason."""


@dataclass(frozen=True)
class RecipeSnapshot:
    """The files of a recipe: `entry` is the relative path of the entry file, `files` maps every relative path (entry and includes, relative to the entry file's folder) to its text."""
    entry: str
    files: Mapping[str, str]

    def digests(self) -> list[tuple[str, str]]:
        return [(rel, hashlib.sha256(text.encode("utf-8")).hexdigest()) for rel, text in self.files.items()]

    @property
    def fileset_sha256(self) -> str:
        """The hash of the file set, the number the register records as the hash of the recipe."""
        return fileset_hash_of(self.digests())


def _read_files(recipe_path: Path) -> RecipeSnapshot:
    """The files of the recipe at `recipe_path` as they are now (the entry file and every included file, `{relative path: text}`). Raises `SnapshotError` in plain words when the
    recipe cannot be loaded, a file cannot be read, or a file is not UTF-8 text."""
    recipe_path = Path(recipe_path)
    try:
        loaded = load_data_analysis_recipe(recipe_path)
    except Exception as exc:      # noqa: BLE001 - the reason is the engine's own, told plainly
        raise SnapshotError(f"the recipe {recipe_path.name} cannot be read now ({exc})") from exc
    base = os.path.dirname(os.path.abspath(str(recipe_path)))
    files: dict[str, str] = {}
    for name in loaded.files:
        absolute = os.path.abspath(str(name))
        rel = os.path.relpath(absolute, base)
        try:
            files[rel] = Path(absolute).read_bytes().decode("utf-8")
        except OSError as exc:
            raise SnapshotError(f"the recipe file {rel} cannot be read ({exc})") from exc
        except UnicodeDecodeError as exc:
            raise SnapshotError(f"the recipe file {rel} is not UTF-8 text ({exc})") from exc
    return RecipeSnapshot(entry=os.path.relpath(os.path.abspath(str(recipe_path)), base), files=files)


def take(recipe_path: Path, expected_sha256: str) -> RecipeSnapshot:
    """The files of the recipe at `recipe_path` as a snapshot, ONLY when they are the files `expected_sha256` names (the recipe hash the session recorded).

    Raises `SnapshotError` (plain words) when the recipe cannot be read or when the hash of what was read is not `expected_sha256` (the recipe was edited between the moment its hash was
    taken and this read: nothing is kept, the next look keeps the version then on disk)."""
    snapshot = _read_files(recipe_path)
    if snapshot.fileset_sha256 != expected_sha256:
        raise SnapshotError(f"the files of the recipe {Path(recipe_path).name} are not the version the session records (the recipe was edited while it was being kept)")
    return snapshot


def serialize(snapshot: RecipeSnapshot) -> bytes:
    """The bytes of the snapshot file: the same files always give the same bytes (sorted keys, no date, nothing of a session), so two sessions keep ONE file."""
    return json.dumps({"format": FORMAT, "entry": snapshot.entry, "files": dict(snapshot.files)}, sort_keys=True, ensure_ascii=False, indent=1).encode("utf-8")


def parse(data: bytes) -> RecipeSnapshot:
    try:
        body = json.loads(data.decode("utf-8"))
    except (UnicodeDecodeError, ValueError) as exc:
        raise SnapshotError(f"the kept copy is not readable ({exc})") from exc
    if (not isinstance(body, dict) or body.get("format") != FORMAT or not isinstance(body.get("entry"), str)
            or not isinstance(body.get("files"), dict) or not all(isinstance(k, str) and isinstance(v, str) for k, v in body["files"].items())
            or body["entry"] not in body["files"]):
        raise SnapshotError("the kept copy is not a recipe snapshot of this version of the app")
    return RecipeSnapshot(entry=body["entry"], files=body["files"])


def keep(store_root: Path, snapshot: RecipeSnapshot, recipe_id: str, now: str) -> dict:
    """Keep `snapshot` in the store and return the record the register holds: `{recipe_id, entry, files (a count), sha256 (the recipe hash it reproduces), content_sha256, store_path,
    stored, original_name (the words the index and the deletion use), taken_at}`. The file is written once whatever the number of sessions (`data_store.put_bytes`)."""
    stored, _new = data_store.put_bytes(store_root, serialize(snapshot), SNAPSHOT_SUFFIX, name=f"recipe {recipe_id}")
    return {"recipe_id": recipe_id, "entry": snapshot.entry, "files": len(snapshot.files), "sha256": snapshot.fileset_sha256, "content_sha256": stored.sha256,
            "store_path": stored.rel, "stored": True, "original_name": f"recipe {recipe_id}: {len(snapshot.files)} file(s), kept {now[:10]}", "taken_at": now}


def read_kept(store_root: Path, record: Mapping) -> RecipeSnapshot:
    """The snapshot a record points to, checked: the file is there, its content is the hash recorded when it was kept, and its files reproduce the recipe hash of the record.
    Raises `SnapshotError` with the plain reason otherwise; nothing is used from a copy that fails any of the three."""
    try:
        path = data_store.path_of(store_root, record.get("store_path"))
    except ValueError as exc:
        raise SnapshotError(f"its record names a place outside the app's data folder ({exc})") from exc
    if not path.is_file():
        raise SnapshotError("the copy is no longer in the app's data folder (it was deleted outside the app)")
    if data_store.sha256_of(path) != record.get("content_sha256"):
        raise SnapshotError("the copy was changed outside the app and is no longer the one that was kept")
    snapshot = parse(path.read_bytes())
    if snapshot.fileset_sha256 != record.get("sha256"):
        raise SnapshotError("the files of the copy are not the recipe version its record names")
    return snapshot


def verify_record(store_root: Path, record: Mapping) -> str | None:
    """None when the kept copy is usable, else the plain reason (`read_kept`)."""
    try:
        read_kept(store_root, record)
        return None
    except SnapshotError as exc:
        return str(exc)


@dataclass(frozen=True)
class Difference:
    """What differs between a kept recipe and the recipe on disk: files whose text changed, files only on disk (added), files only in the kept copy (removed)."""
    changed: list[str] = field(default_factory=list)
    added: list[str] = field(default_factory=list)
    removed: list[str] = field(default_factory=list)

    def __bool__(self) -> bool:
        return bool(self.changed or self.added or self.removed)


def difference(snapshot: RecipeSnapshot, recipe_path: Path) -> Difference:
    """The files of `snapshot` against the recipe at `recipe_path` now. Raises `SnapshotError` when the recipe on disk cannot be read."""
    now = _read_files(recipe_path).files
    changed = sorted(rel for rel in snapshot.files if rel in now and now[rel] != snapshot.files[rel])
    return Difference(changed=changed, added=sorted(set(now) - set(snapshot.files)), removed=sorted(set(snapshot.files) - set(now)))


def _list(names: list[str], limit: int = 5) -> str:
    shown = ", ".join(names[:limit])
    return shown + (f" and {len(names) - limit} more" if len(names) > limit else "")


def difference_words(diff: Difference) -> str:
    parts = []
    if diff.changed:
        parts.append(f"changed: {_list(diff.changed)}")
    if diff.added:
        parts.append(f"added: {_list(diff.added)}")
    if diff.removed:
        parts.append(f"removed: {_list(diff.removed)}")
    return "; ".join(parts)


def _copy_present(store_root: Path, record: Mapping) -> bool:
    try:
        return data_store.path_of(store_root, record.get("store_path")).is_file()
    except ValueError:
        return False


def recipe_notice(register: Mapping, saved_sha256: str, open_sha256: str, recipe_path: Path | None, store_root: Path) -> str | None:
    """The one plain notice of a Restore about the recipe, or None when there is nothing to tell (`saved_sha256`, the recipe hash the restored save was made on, equals `open_sha256`, the
    hash of the recipe the view runs: the recipe IS the one used, proved by the hash). Never refuses and never changes the view: the user decides with what is said.

    With a kept copy that checks out, the files that differ are named; without one (the session was made before the app kept copies, or the copy is gone or changed) that is said instead,
    with the reason. PROVISIONAL wording (D-0050: the sentence tells, it does not choose)."""
    if not saved_sha256 or not open_sha256 or saved_sha256 == open_sha256:
        return None
    from app.modules import session_register as sr
    record = next((r for r in register.get("recipe_snapshots") or [] if isinstance(r, Mapping) and r.get("sha256") == saved_sha256), None)
    head = "This session was saved on another version of the recipe than the one open now, so its audit steps were made on a recipe that is not the one they are applied to now"
    if record is None:
        return notice(head + ". The app has no kept copy of that earlier version (the session was made before the app kept copies of recipes), so it cannot say what differs",
                      "check the restored audit steps and the plots before you trust them, or ask the person who changed the recipe what was changed")
    try:
        if record.get("content_sha256") in sr.imported_without(register) and not _copy_present(store_root, record):
            # S10: the session came in with a session zip, which carries the register but not the copy of the recipe
            return notice(head + ". This session was imported from a session zip, and a session zip does not carry the copy of the recipe: the app has no copy of that earlier version, so it cannot say what differs",
                          "check the restored audit steps and the plots before you trust them, or ask the person who made the session what the recipe was")
        snapshot = read_kept(store_root, record)
    except SnapshotError as exc:
        return notice(head + f". The app's kept copy of that earlier version cannot be used: {exc}, so it cannot say what differs",
                      "check the restored audit steps and the plots before you trust them, or ask the person who changed the recipe what was changed")
    if recipe_path is None:
        words = "the recipe on disk could not be compared here"
    else:
        try:
            words = difference_words(difference(snapshot, recipe_path)) or "no file of the recipe differs in text, yet the two versions do not have the same hash"
        except SnapshotError as exc:
            words = f"the recipe on disk cannot be compared ({exc})"
    return notice(head + f". The app kept the earlier version ({record.get('files')} file(s), kept {str(record.get('taken_at') or '')[:10]}); compared with the recipe on disk now, {words}",
                  "check the restored audit steps and the plots before you trust them. Running the session on the earlier version is not available yet")
