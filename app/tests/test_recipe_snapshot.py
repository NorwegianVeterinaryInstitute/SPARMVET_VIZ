"""The snapshot of a recipe, kept in the app's store for the sessions that used it (session register slice S6; D-0721, D-0722, D-0744; `.claude/design/session_register.md` section 5c).

What the design expects:
- the files of a recipe (the entry file and every included file) are kept as ONE file in `data_hashed/`, named by the hash of its content, and the kept files reproduce the hash of
  the recipe the session records: a copy is only ever kept of the files that hash names;
- the register points to it (`recipe_snapshots`), a new recipe version of the same name gets its own copy, and the same version kept by two sessions is ONE file in the store;
- a session made before the app kept copies gets its copy the next time it is found, when the recipe on disk is still the one it records;
- a copy that cannot be kept never stops the session and is told once; a copy that is gone or changed outside the app is told at Restore, never used;
- deleting a session deletes only the copies no other session uses and the confirmation names the recipe copies apart from the data files;
- at Restore the user is told, in plain words, when the version the save was made on is not the recipe now open and which files differ; the Restore is neither refused nor changed.

Mutation index (each was made once and the named test failed):
  M1 `take` does not compare the hash with the one the session records     -> test_a_recipe_edited_while_it_is_kept_is_not_kept
  M2 `keep` writes the same version again under another name                 -> test_the_same_recipe_version_kept_by_two_sessions_is_one_file
  M3 `ensure_register` keeps no copy for a register found                    -> test_a_session_made_before_the_app_kept_copies_gets_its_copy_when_it_is_found
  M4 `references` leaves the recipe copies out                               -> test_deleting_a_session_keeps_the_recipe_copy_another_session_uses
  M5 `read_kept` does not compare the content hash                           -> test_a_kept_copy_changed_outside_the_app_is_not_used
  M6 Restore says nothing about a recipe that changed                        -> test_restore_names_the_files_that_changed_since_the_session_was_saved
  M7 `recipe_notice` talks when the hashes are equal                         -> test_restore_on_the_same_recipe_says_nothing

Run: PYTHONPATH=. ./.venv/bin/python -m pytest app/tests/test_recipe_snapshot.py -q
"""
from __future__ import annotations

import json
import shutil
from pathlib import Path

import pytest
from shiny import reactive

from app.modules import data_store
from app.modules import recipe_snapshot as rs
from app.modules import session_register as sr
from app.modules.cache_keys import clear_data_analysis_recipe_cache, data_analysis_recipe_fileset_hash, load_data_analysis_recipe
from app.modules.session_manager import SessionManager
from app.tests.register_seed import a_step, data_files, write_register
from app.tests.test_data_store import TinyView
from app.tests.test_session_errors_visible import KEY, RESTORE, Screen

ROOT = Path(__file__).resolve().parents[2]
PIPELINES = ROOT / "config" / "data_analysis_recipes" / "pipelines"
DEMO = "1_test_data_ST22_dummy"
EDITED = "Added by the test"


@pytest.fixture(autouse=True)
def _fresh_cache():
    clear_data_analysis_recipe_cache()
    yield
    clear_data_analysis_recipe_cache()


def _recipe(folder: Path) -> Path:
    """A copy of the demo recipe, an entry file with 66 included files in a mirrored folder, so that includes are part of every test."""
    folder.mkdir(parents=True, exist_ok=True)
    shutil.copy(PIPELINES / f"{DEMO}.yaml", folder / f"{DEMO}.yaml")
    shutil.copytree(PIPELINES / DEMO, folder / DEMO, dirs_exist_ok=True)
    return folder / f"{DEMO}.yaml"


def _hash(path: Path) -> str:
    clear_data_analysis_recipe_cache()
    return load_data_analysis_recipe(path).data_analysis_recipe_sha256


def _edit(path: Path) -> Path:
    """Change the text of one INCLUDED file of the recipe (a comment line at its end): another recipe version of the same name."""
    included = sorted((path.parent / path.stem).rglob("*.yaml"))[0]
    included.write_text(included.read_text(encoding="utf-8") + f"\n# {EDITED}\n", encoding="utf-8")
    return included


def _store_files(manager: SessionManager) -> list[Path]:
    return sorted(p for p in manager.store_root.rglob("*") if p.is_file() and not p.name.startswith(".") and p.name != data_store.INDEX_NAME and p.name != "README.txt")


def _manager(tmp_path: Path) -> SessionManager:
    return SessionManager(tmp_path / "user")


# -- the snapshot itself ------------------------------------------------------------------------------------------------

def test_the_snapshot_holds_every_file_of_a_recipe_with_includes_and_reproduces_its_hash(tmp_path):
    path = _recipe(tmp_path / "recipes")
    loaded = load_data_analysis_recipe(path)
    snapshot = rs.take(path, loaded.data_analysis_recipe_sha256)
    assert len(snapshot.files) == len(loaded.files) > 60 and snapshot.entry == f"{DEMO}.yaml"
    assert any("/" in rel for rel in snapshot.files), "includes live in a mirrored folder"
    assert snapshot.fileset_sha256 == loaded.data_analysis_recipe_sha256 == data_analysis_recipe_fileset_hash(loaded.files, path.parent)
    assert rs.parse(rs.serialize(snapshot)) == snapshot and rs.serialize(snapshot) == rs.serialize(rs.parse(rs.serialize(snapshot)))


def test_a_recipe_edited_while_it_is_kept_is_not_kept(tmp_path):
    path = _recipe(tmp_path / "recipes")
    recorded = _hash(path)
    _edit(path)
    with pytest.raises(rs.SnapshotError, match="edited while it was being kept"):           # MUTATION M1 fails here
        rs.take(path, recorded)


def test_a_recipe_that_cannot_be_read_is_told_in_plain_words(tmp_path):
    with pytest.raises(rs.SnapshotError, match="cannot be read now"):
        rs.take(tmp_path / "nothing.yaml", "a" * 64)


def test_a_file_that_is_not_utf8_text_is_refused_not_kept_wrongly(tmp_path):
    path = _recipe(tmp_path / "recipes")
    included = sorted((path.parent / path.stem).rglob("*.yaml"))[0]
    included.write_bytes(b"# \xff\xfe not text\n" + included.read_bytes())
    clear_data_analysis_recipe_cache()
    with pytest.raises(rs.SnapshotError):
        rs.take(path, "a" * 64)


def test_a_file_that_is_not_a_snapshot_is_refused():
    for bad in (b"", b"not json", b"[]", json.dumps({"format": 99, "entry": "a.yaml", "files": {"a.yaml": ""}}).encode(),
                json.dumps({"format": 1, "entry": "missing.yaml", "files": {"a.yaml": ""}}).encode(),
                json.dumps({"format": 1, "entry": "a.yaml", "files": {"a.yaml": 3}}).encode()):
        with pytest.raises(rs.SnapshotError):
            rs.parse(bad)


def test_the_same_recipe_version_kept_by_two_sessions_is_one_file(tmp_path):
    path = _recipe(tmp_path / "recipes")
    manager = _manager(tmp_path)
    snapshot = rs.take(path, _hash(path))
    first = rs.keep(manager.store_root, snapshot, DEMO, "2026-12-01T10:00:00")
    second = rs.keep(manager.store_root, snapshot, DEMO, "2026-12-02T11:00:00")                # MUTATION M2 fails here
    assert first["store_path"] == second["store_path"] and len(_store_files(manager)) == 1
    assert first["store_path"].endswith(".recipe.json") and first["sha256"] == snapshot.fileset_sha256 and first["files"] == len(snapshot.files)
    assert rs.verify_record(manager.store_root, first) is None


def test_a_kept_copy_that_is_gone_is_told_and_not_used(tmp_path):
    path = _recipe(tmp_path / "recipes")
    manager = _manager(tmp_path)
    record = rs.keep(manager.store_root, rs.take(path, _hash(path)), DEMO, "2026-12-01T10:00:00")
    _store_files(manager)[0].unlink()
    assert "no longer in the app's data folder" in rs.verify_record(manager.store_root, record)


def test_a_kept_copy_changed_outside_the_app_is_not_used(tmp_path):
    path = _recipe(tmp_path / "recipes")
    manager = _manager(tmp_path)
    record = rs.keep(manager.store_root, rs.take(path, _hash(path)), DEMO, "2026-12-01T10:00:00")
    stored = _store_files(manager)[0]
    body = json.loads(stored.read_text(encoding="utf-8"))
    body["files"][body["entry"]] += "\n# hand edit\n"
    stored.write_text(json.dumps(body), encoding="utf-8")
    assert "changed outside the app" in rs.verify_record(manager.store_root, record)                 # MUTATION M5 fails here
    # keeping the same version again puts the damaged file right (the file name is the hash of the content), so that the session's copy is usable again
    rs.keep(manager.store_root, rs.take(path, _hash(path)), DEMO, "2026-12-01T10:00:00")
    assert rs.verify_record(manager.store_root, record) is None and len(_store_files(manager)) == 1


def test_a_record_edited_by_hand_that_names_other_files_is_not_used(tmp_path):
    path = _recipe(tmp_path / "recipes")
    manager = _manager(tmp_path)
    record = rs.keep(manager.store_root, rs.take(path, _hash(path)), DEMO, "2026-12-01T10:00:00")
    assert rs.verify_record(manager.store_root, {**record, "sha256": "f" * 64}) == "the files of the copy are not the recipe version its record names"


def test_a_record_that_names_a_place_outside_the_store_is_refused(tmp_path):
    reason = rs.verify_record(tmp_path / "store", {"store_path": "../outside.recipe.json", "content_sha256": "x", "sha256": "y"})
    assert "outside the app's data folder" in reason


def test_the_difference_names_changed_added_and_removed_files(tmp_path):
    path = _recipe(tmp_path / "recipes")
    snapshot = rs.take(path, _hash(path))
    assert not rs.difference(snapshot, path)                                  # the same files: no difference
    changed = _edit(path)
    diff = rs.difference(snapshot, path)
    assert diff.changed == [str(changed.relative_to(path.parent))] and not diff.added and not diff.removed
    only_in_copy = rs.RecipeSnapshot(snapshot.entry, {**snapshot.files, "gone/old.yaml": "x: 1\n"})
    only_on_disk = rs.RecipeSnapshot(snapshot.entry, {k: v for k, v in snapshot.files.items() if k != str(changed.relative_to(path.parent))})
    assert rs.difference(only_in_copy, path).removed == ["gone/old.yaml"]
    assert rs.difference(only_on_disk, path).added == [str(changed.relative_to(path.parent))]
    assert "changed:" in rs.difference_words(diff) and str(changed.relative_to(path.parent)) in rs.difference_words(diff)


# -- the register keeps the pointer; the session manager keeps the copy -------------------------------------------------

def test_a_new_session_keeps_a_copy_of_its_recipe_and_points_to_it(tmp_path):
    path = _recipe(tmp_path / "recipes")
    manager, files = _manager(tmp_path), data_files(tmp_path / "data")
    sha = _hash(path)
    register = manager.ensure_register(DEMO, sha, files, recipe_path=path)
    [record] = register["recipe_snapshots"]
    assert record["sha256"] == sha and record["recipe_id"] == DEMO and record["stored"] and manager.snapshot_problem is None
    assert [p for p in _store_files(manager)] == [data_store.path_of(manager.store_root, record["store_path"])]
    assert rs.verify_record(manager.store_root, record) is None
    assert [e["kind"] for e in register["events"]][-1] == sr.EVENT_RECIPE_SNAPSHOT
    assert (manager.store_root / data_store.INDEX_NAME).read_text().count("recipe 1_test_data_ST22_dummy") == 1


def test_looking_again_at_the_same_recipe_version_keeps_nothing_more(tmp_path):
    path = _recipe(tmp_path / "recipes")
    manager, files = _manager(tmp_path), data_files(tmp_path / "data")
    sha = _hash(path)
    first = manager.ensure_register(DEMO, sha, files, recipe_path=path)
    again = manager.ensure_register(DEMO, sha, files, recipe_path=path)
    assert again["session_id"] == first["session_id"] and len(again["recipe_snapshots"]) == 1 and again["revision"] == first["revision"]
    assert len(_store_files(manager)) == 1


def test_an_edited_recipe_of_the_same_name_gets_its_own_copy_and_the_earlier_one_stays(tmp_path):
    path = _recipe(tmp_path / "recipes")
    manager, files = _manager(tmp_path), data_files(tmp_path / "data")
    first_sha = _hash(path)
    manager.ensure_register(DEMO, first_sha, files, recipe_path=path)
    _edit(path)
    second_sha = _hash(path)
    register = manager.ensure_register(DEMO, second_sha, files, recipe_path=path)
    assert [r["sha256"] for r in register["recipe_snapshots"]] == [first_sha, second_sha] and register["data_analysis_recipe_sha256"] == second_sha
    assert len(_store_files(manager)) == 2
    old = rs.read_kept(manager.store_root, sr.snapshot_record(register, first_sha))
    assert not any(EDITED in text for text in old.files.values()), "the earlier version is the earlier text, not the edited one"


def test_the_same_recipe_version_kept_for_two_sessions_is_one_file_two_records(tmp_path):
    path = _recipe(tmp_path / "recipes")
    manager = _manager(tmp_path)
    sha = _hash(path)
    a = manager.ensure_register(DEMO, sha, data_files(tmp_path / "data_a"), recipe_path=path)
    b = manager.ensure_register(DEMO, sha, data_files(tmp_path / "data_b", main="sample_id\tgene\nS9\tmecA\n"), recipe_path=path)
    assert a["session_id"] != b["session_id"] and len(_store_files(manager)) == 1               # MUTATION M2 fails here too
    assert a["recipe_snapshots"][0]["store_path"] == b["recipe_snapshots"][0]["store_path"]


def test_a_session_made_before_the_app_kept_copies_gets_its_copy_when_it_is_found(tmp_path):
    path = _recipe(tmp_path / "recipes")
    manager, files = _manager(tmp_path), data_files(tmp_path / "data")
    sha = _hash(path)
    made = manager.ensure_register(DEMO, sha, files)                                  # no recipe_path: a register as the app made them before S6
    old = json.loads((manager.root / made["session_id"] / sr.REGISTER_FILE).read_text())
    old.pop("recipe_snapshots", None)
    (manager.root / made["session_id"] / sr.REGISTER_FILE).write_text(json.dumps(old))
    found = manager.ensure_register(DEMO, sha, files, recipe_path=path)               # MUTATION M3 fails here
    assert found["session_id"] == made["session_id"] and [r["sha256"] for r in found["recipe_snapshots"]] == [sha]


def test_a_copy_is_never_kept_of_files_that_are_not_the_recorded_version(tmp_path):
    """The register records the hash HOME computed; when the recipe on disk is no longer those files nothing is kept and the session works as before, with the reason told."""
    path = _recipe(tmp_path / "recipes")
    manager, files = _manager(tmp_path), data_files(tmp_path / "data")
    recorded = _hash(path)
    _edit(path)
    clear_data_analysis_recipe_cache()
    register = manager.ensure_register(DEMO, recorded, files, recipe_path=path)
    assert register is not None and register["recipe_snapshots"] == [] and _store_files(manager) == []
    assert "could not keep a copy of the recipe" in manager.snapshot_problem and "Suggestion:" in manager.snapshot_problem
    fine = manager.ensure_register(DEMO, _hash(path), files, recipe_path=path)           # the next look keeps the version then on disk
    assert [r["sha256"] for r in fine["recipe_snapshots"]] == [_hash(path)] and manager.snapshot_problem is None


def test_a_store_that_cannot_be_written_does_not_stop_the_session(tmp_path, monkeypatch):
    path = _recipe(tmp_path / "recipes")
    manager, files = _manager(tmp_path), data_files(tmp_path / "data")

    def broken(*a, **k):
        raise OSError("disk full")
    monkeypatch.setattr(data_store, "_place_once", broken)
    register = manager.ensure_register(DEMO, _hash(path), files, recipe_path=path)
    assert register["session_id"] and register["recipe_snapshots"] == [] and "disk full" in manager.snapshot_problem


def test_no_recipe_path_keeps_nothing(tmp_path):
    manager = _manager(tmp_path)
    register = manager.ensure_register(DEMO, "a" * 64, data_files(tmp_path / "data"))
    assert register["recipe_snapshots"] == [] and manager.snapshot_problem is None and _store_files(manager) == []


# -- delete: the retention rule of D-0722 --------------------------------------------------------------------------------

def test_deleting_a_session_keeps_the_recipe_copy_another_session_uses_and_removes_it_with_the_last(tmp_path):
    path = _recipe(tmp_path / "recipes")
    manager = _manager(tmp_path)
    sha = _hash(path)
    a = manager.ensure_register(DEMO, sha, data_files(tmp_path / "data_a"), recipe_path=path)
    b = manager.ensure_register(DEMO, sha, data_files(tmp_path / "data_b", main="sample_id\tgene\nS9\tmecA\n"), recipe_path=path)
    assert manager.stored_files_only_of([a["session_id"]]) == []                       # MUTATION M4 fails here (the copy is shared)
    gone = manager.delete_session(a["session_id"])
    assert gone.deleted == [] and len(_store_files(manager)) == 1
    only = manager.stored_files_only_of([b["session_id"]])
    assert [c.is_recipe for c in only] == [True] and only[0].original_name.startswith(f"recipe {DEMO}")
    last = manager.delete_session(b["session_id"])
    assert len(last.deleted) == 1 and _store_files(manager) == []
    assert "recipe 1_test_data_ST22_dummy" not in (manager.store_root / data_store.INDEX_NAME).read_text()


def test_deleting_all_sessions_removes_every_recipe_copy_no_session_uses(tmp_path):
    path = _recipe(tmp_path / "recipes")
    manager, files = _manager(tmp_path), data_files(tmp_path / "data")
    manager.ensure_register(DEMO, _hash(path), files, recipe_path=path)
    _edit(path)
    manager.ensure_register(DEMO, _hash(path), files, recipe_path=path)
    assert len(_store_files(manager)) == 2
    assert manager.delete_all_sessions() == 1 and _store_files(manager) == []


def test_the_confirmation_of_a_delete_names_recipe_copies_apart_from_data_files(tmp_path, monkeypatch):
    path = _recipe(tmp_path / "recipes")
    screen = Screen(tmp_path, monkeypatch, {})
    register = screen.manager.ensure_register(DEMO, _hash(path), data_files(tmp_path / "other"), recipe_path=path)
    screen.input.values[f"session_delete_{register['session_id']}"] = 1
    screen.run("_handle_session_actions")
    assert len(screen.modals) == 1, "Delete asks first, for the one session"
    text = screen.modals[-1]
    assert "copies it kept of the recipe this session was open on" in text and f"recipe {DEMO}" in text and "uploaded files" not in text


# -- Restore: told in plain words, never refused, the view not changed ---------------------------------------------------

def _restore_screen(tmp_path, monkeypatch, *, edit_after: bool, saved_on_snapshot: bool = True):
    """A session of the demo recipe whose save was made on version 1; the view runs version 1 or, with `edit_after`, version 2 (one included file edited)."""
    recipes = tmp_path / "recipes"
    path = _recipe(recipes)
    files = data_files(tmp_path / "data")
    view = TinyView(files, recipes)
    screen = Screen(tmp_path, monkeypatch, {RESTORE: 1}, open_recipe=DEMO, extra={"orchestrator": view, "data_refresh_trigger": reactive.Value(0)})
    first = _hash(path)
    shutil.rmtree(screen.manager.root / KEY)
    sr.write_register(screen.manager.root / KEY, sr.new_register(DEMO, first, screen.files, session_id=KEY))
    if saved_on_snapshot:
        snapshot = rs.take(path, first)
        record = rs.keep(screen.manager.store_root, snapshot, DEMO, "2026-12-01T10:00:00")
        sr.update_register(screen.manager.root / KEY, lambda reg: sr.note_snapshot(reg, record))
    screen.manager.write_t3_ghost(KEY, [a_step()], {}, recipe_sha256=first)
    changed = _edit(path) if edit_after else None
    second = _hash(path)
    with reactive.isolate():
        screen.home_state.set({**screen.home_state.get(), "data_analysis_recipe_sha256": second})
    return screen, path, first, second, changed


def test_restore_names_the_files_that_changed_since_the_session_was_saved(tmp_path, monkeypatch):
    screen, path, first, second, changed = _restore_screen(tmp_path, monkeypatch, edit_after=True)
    screen.run("_handle_session_actions")                                              # MUTATION M6 fails here
    [text] = [m for m in screen.texts("warning") if "another version of the recipe" in m]
    assert str(changed.relative_to(path.parent)) in text and "changed:" in text and "kept the earlier version" in text and "Suggestion:" in text
    assert not screen.texts("error"), screen.notes
    with reactive.isolate():
        state = screen.home_state.get()
    assert state["audit_pipeline"] and state["data_analysis_recipe_sha256"] == second, "restored, and the view still runs the recipe on disk: nothing was changed silently"


def test_restore_on_the_same_recipe_says_nothing_about_the_recipe(tmp_path, monkeypatch):
    screen, *_ = _restore_screen(tmp_path, monkeypatch, edit_after=False)
    screen.run("_handle_session_actions")                                              # MUTATION M7 fails here
    assert not [m for m in screen.texts() if "version of the recipe" in m], screen.notes
    assert screen.texts("error") == []


def test_restore_of_a_session_with_no_kept_copy_says_so_and_still_restores(tmp_path, monkeypatch):
    screen, path, first, second, changed = _restore_screen(tmp_path, monkeypatch, edit_after=True, saved_on_snapshot=False)
    screen.run("_handle_session_actions")
    [text] = [m for m in screen.texts("warning") if "another version of the recipe" in m]
    assert "no kept copy of that earlier version" in text and "cannot say what differs" in text
    with reactive.isolate():
        assert screen.home_state.get()["audit_pipeline"]


def test_restore_with_the_kept_copy_deleted_by_hand_says_why_it_cannot_say_what_differs(tmp_path, monkeypatch):
    screen, path, first, second, changed = _restore_screen(tmp_path, monkeypatch, edit_after=True)
    [stored] = _store_files(screen.manager)
    stored.unlink()
    screen.run("_handle_session_actions")
    [text] = [m for m in screen.texts("warning") if "another version of the recipe" in m]
    assert "kept copy of that earlier version cannot be used" in text and "deleted outside the app" in text
    with reactive.isolate():
        assert screen.home_state.get()["audit_pipeline"], "the Restore itself is not refused for it"


def test_restore_compares_the_recipe_of_the_save_not_the_one_the_register_records_last(tmp_path, monkeypatch):
    """The register's own hash follows the recipe on disk (`note_recipe`); the version a save was made on is the save's hash. A register that already moved to version 2 must still say
    that the restored save was made on version 1."""
    screen, path, first, second, changed = _restore_screen(tmp_path, monkeypatch, edit_after=True)
    sr.update_register(screen.manager.root / KEY, lambda reg: sr.note_recipe(reg, second))
    assert sr.read_register(screen.manager.root / KEY)["data_analysis_recipe_sha256"] == second
    screen.run("_handle_session_actions")
    assert [m for m in screen.texts("warning") if "another version of the recipe" in m and str(changed.relative_to(path.parent)) in m]


def test_a_recipe_that_cannot_be_compared_is_said_not_guessed(tmp_path):
    register = {"recipe_snapshots": []}
    text = rs.recipe_notice(register, "a" * 64, "b" * 64, None, tmp_path)
    assert "no kept copy" in text
    path = _recipe(tmp_path / "recipes")
    manager = _manager(tmp_path)
    sha = _hash(path)
    record = rs.keep(manager.store_root, rs.take(path, sha), DEMO, "2026-12-01T10:00:00")
    text = rs.recipe_notice({"recipe_snapshots": [record]}, sha, "b" * 64, None, manager.store_root)
    assert "could not be compared here" in text
    text = rs.recipe_notice({"recipe_snapshots": [record]}, sha, "b" * 64, tmp_path / "nothing.yaml", manager.store_root)
    assert "cannot be compared" in text
    assert rs.recipe_notice({"recipe_snapshots": [record]}, sha, sha, path, manager.store_root) is None
    assert rs.recipe_notice({"recipe_snapshots": [record]}, "", "b" * 64, path, manager.store_root) is None, "a missing key is told by the handler's own 'not compared' sentence"


# -- S9 defect fix: a record whose copy is gone is kept again when the recipe on disk is that exact version ----------------

def _with_copy(tmp_path):
    path = _recipe(tmp_path / "recipes")
    manager, files = _manager(tmp_path), data_files(tmp_path / "data")
    register = manager.ensure_register(DEMO, _hash(path), files, recipe_path=path)
    return path, manager, files, register


def test_a_record_whose_copy_file_is_missing_is_kept_again_for_the_same_recipe_version(tmp_path):
    path, manager, files, register = _with_copy(tmp_path)
    [record] = register["recipe_snapshots"]
    data_store.path_of(manager.store_root, record["store_path"]).unlink()
    assert rs.verify_record(manager.store_root, record) is not None
    again = manager.ensure_register(DEMO, _hash(path), files, prefer=register["session_id"], recipe_path=path)
    [new] = again["recipe_snapshots"]                                           # still one record for the version, not two
    assert new["sha256"] == record["sha256"] and rs.verify_record(manager.store_root, new) is None     # MUTATION S9-M1 (return when a record exists) fails here
    last = again["events"][-1]
    assert last["kind"] == sr.EVENT_RECIPE_SNAPSHOT and "kept again" in last["detail"] and "no longer in the app's data folder" in last["detail"]


def test_a_copy_changed_outside_the_app_is_replaced_by_a_good_one_for_the_same_version(tmp_path):
    path, manager, files, register = _with_copy(tmp_path)
    [record] = register["recipe_snapshots"]
    data_store.path_of(manager.store_root, record["store_path"]).write_bytes(b"{}")
    again = manager.ensure_register(DEMO, _hash(path), files, prefer=register["session_id"], recipe_path=path)
    assert rs.verify_record(manager.store_root, again["recipe_snapshots"][0]) is None
    assert "changed outside the app" in again["events"][-1]["detail"]


def test_a_usable_copy_is_not_kept_again_and_no_event_is_added(tmp_path):
    path, manager, files, register = _with_copy(tmp_path)
    again = manager.ensure_register(DEMO, _hash(path), files, prefer=register["session_id"], recipe_path=path)
    assert again["events"] == register["events"] and again["recipe_snapshots"] == register["recipe_snapshots"]


def test_an_imported_session_gets_its_recipe_copy_when_the_same_recipe_is_opened(tmp_path):
    path, source, files, register = _with_copy(tmp_path)
    zip_bytes = source.export_session_zip(register["session_id"])
    target = SessionManager(tmp_path / "other" / "user")
    from app.modules.session_manager import SessionImportLimits
    sid = target.import_session_zip(zip_bytes, limits=SessionImportLimits(max_zip_bytes=10**8, max_unpacked_bytes=10**9, where="the test"))
    [record] = target.read_register(sid)["recipe_snapshots"]
    assert rs.verify_record(target.store_root, record) is not None              # the zip carries no copy (S10)
    after = target.ensure_register(DEMO, _hash(path), files, prefer=sid, recipe_path=path)
    assert after["session_id"] == sid and rs.verify_record(target.store_root, after["recipe_snapshots"][0]) is None


def test_a_different_recipe_on_disk_gives_no_false_copy_of_the_missing_version(tmp_path):
    path, manager, files, register = _with_copy(tmp_path)
    [old] = register["recipe_snapshots"]
    data_store.path_of(manager.store_root, old["store_path"]).unlink()
    _edit(path)
    new_sha = _hash(path)
    again = manager.ensure_register(DEMO, new_sha, files, prefer=register["session_id"], recipe_path=path)
    by_sha = {r["sha256"]: r for r in again["recipe_snapshots"]}
    assert set(by_sha) == {old["sha256"], new_sha}
    assert rs.verify_record(manager.store_root, by_sha[new_sha]) is None
    assert rs.verify_record(manager.store_root, by_sha[old["sha256"]]) is not None      # the old version stays honestly missing: the edited files are NOT kept under its name


def test_a_recipe_edited_while_a_missing_copy_is_kept_again_is_not_kept(tmp_path):
    path, manager, files, register = _with_copy(tmp_path)
    [old] = register["recipe_snapshots"]
    data_store.path_of(manager.store_root, old["store_path"]).unlink()
    _edit(path)
    clear_data_analysis_recipe_cache()
    again = manager.ensure_register(DEMO, old["sha256"], files, prefer=register["session_id"], recipe_path=path)      # the hash the session records, the files are another version
    assert rs.verify_record(manager.store_root, again["recipe_snapshots"][0]) is not None and manager.snapshot_problem
