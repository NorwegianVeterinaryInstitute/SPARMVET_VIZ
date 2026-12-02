"""S10: the session zip, its import and the bundle carry the register's ids and versions; the zip holds no data bytes and no recipe copy.

A session zip carries the register and the saves of the audit (D-0716, `.claude/design/session_register.md` 9g). The copies in the app's store (the uploaded data files, the kept
recipe versions) do not travel in it: the data may be large and may not be public. Imported without its copies, a session says so at Restore ("imported without its copy") and
never "deleted outside the app" (a wrong cause). WHETHER the copies should travel is NOT decided: this is a question for the owner (see the S10 report).

Mutation index (grep "MUTATION"; each seen failing):
  MUTATION M1  the import does not write the event `imported` (copies_not_carried stays empty)
  MUTATION M2  Restore names a copy the zip did not carry as "deleted outside the app"
  MUTATION M3  the recipe notice names a recipe copy the zip did not carry as "deleted outside the app"
  MUTATION M4  a register that names a copy outside the app's data folder is imported
  MUTATION M5  the bundle carries no `session` block / the bundle import records no `bundle_imported` event

Run: PYTHONPATH=. ./.venv/bin/python -m pytest app/tests/test_session_zip_s10.py -q

# @deps
# provides: test:session_zip_s10
# consumes: app/modules/session_manager.py, app/modules/session_register.py, app/modules/data_store.py, app/modules/recipe_snapshot.py, app/modules/bundle_importer.py
# consumed_by: CI
# doc: .claude/design/session_register.md#9g
# @end_deps
"""
from __future__ import annotations

import io
import json
import zipfile

import pytest
import yaml
from shiny import reactive

from app.modules import data_store
from app.modules import recipe_run
from app.modules import recipe_snapshot as rs
from app.modules import session_register as sr
from app.modules.bundle_importer import import_bundle
from app.modules.data_store import put, session_intake
from app.modules.session_manager import LegacySessionError, SessionImportLimits, SessionImportRefused, SessionManager, SessionSameRegister
from app.tests.register_seed import a_step, data_files
from app.tests.test_bundle_importer import _build_bundle, _fresh_bootloader, _rewrite_effective_run
from app.tests.test_data_store import TinyView
from app.tests.test_session_errors_visible import KEY, RESTORE, Screen

BIG = SessionImportLimits(max_zip_bytes=10**8, max_unpacked_bytes=10**9, where="the test")
UPLOAD = "sample_id\tgene\nS7\tmecA\n"
SKIP = {"events", "revision", "last_used"}


def _source(tmp_path, with_recipe_copy=True):
    """A session on an uploaded file (a copy in the store) with a kept recipe copy (a record whose file is in the store) and one save of audit steps."""
    sm = SessionManager(tmp_path / "src" / "user")
    copy, _ = put(sm.store_root, _file(tmp_path / "src" / "up", "my_amr.tsv", UPLOAD), "my_amr.tsv", ".tsv")
    files = {**data_files(tmp_path / "src" / "data"), "amr": {"path": str(copy.path), "sha256": copy.sha256}}
    register = sr.new_register("tiny", "a" * 64, files, session_id=KEY, intake=session_intake({"amr": copy}))
    sr.write_register(sm.root / KEY, register)
    if with_recipe_copy:
        blob = b'{"files": {"tiny.yaml": "id: tiny\\n"}}'
        stored, _ = data_store.put_bytes(sm.store_root, blob, ".recipe.json", "tiny recipe")
        record = {"sha256": "b" * 64, "store_path": stored.rel, "content_sha256": stored.sha256, "files": 1, "taken_at": "2026-12-01T10:00:00", "recipe_id": "tiny"}
        sr.update_register(sm.root / KEY, lambda reg: sr.note_snapshot(reg, record))
    sm.write_t3_ghost(KEY, [a_step()], {})
    return sm, copy


def _file(folder, name, text):
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / name
    path.write_text(text)
    return path


def _plain(register):
    return {k: v for k, v in register.items() if k not in SKIP}


def _names(zip_bytes):
    return zipfile.ZipFile(io.BytesIO(zip_bytes)).namelist()


def test_the_zip_holds_the_register_and_the_saves_and_no_copy_of_the_store(tmp_path):
    sm, copy = _source(tmp_path)
    names = _names(sm.export_session_zip(KEY))
    assert all(n.startswith(KEY + "/") for n in names), names
    assert f"{KEY}/session.json" in names and any("/audit_" in n for n in names)
    assert not any(n.endswith(".tsv") or n.endswith(".recipe.json") or "data_hashed" in n for n in names), names


def test_the_register_in_the_zip_names_the_copies_it_does_not_hold(tmp_path):
    sm, copy = _source(tmp_path)
    zipped = json.loads(zipfile.ZipFile(io.BytesIO(sm.export_session_zip(KEY))).read(f"{KEY}/session.json"))
    kinds = sorted(c["what"] for c in sr.copies_of(zipped))
    assert kinds == ["data", "recipe"], kinds


def test_an_imported_session_says_which_copies_the_zip_did_not_carry(tmp_path):
    sm, copy = _source(tmp_path)
    other = SessionManager(tmp_path / "dst" / "user")
    assert other.import_session_zip(sm.export_session_zip(KEY), limits=BIG) == KEY
    register = other.read_register(KEY)
    [event] = [e for e in register["events"] if e["kind"] == sr.EVENT_IMPORTED]       # MUTATION M1 fails here
    assert sorted(c["what"] for c in event["copies_not_carried"]) == ["data", "recipe"]
    assert "carries no data files" in event["detail"] and "my_amr.tsv" in event["detail"]
    assert sorted(c["what"] for c in other.copies_not_carried(KEY)) == ["data", "recipe"]


def test_a_copy_the_receiving_store_already_has_is_not_listed_as_missing(tmp_path):
    sm, copy = _source(tmp_path)
    other = SessionManager(tmp_path / "dst" / "user")
    put(other.store_root, _file(tmp_path / "dst" / "up", "same.tsv", UPLOAD), "same.tsv", ".tsv")      # the same bytes: the same name in the store
    other.import_session_zip(sm.export_session_zip(KEY), limits=BIG)
    assert [c["what"] for c in other.copies_not_carried(KEY)] == ["recipe"]
    [event] = [e for e in other.read_register(KEY)["events"] if e["kind"] == sr.EVENT_IMPORTED]
    assert [c["what"] for c in event["copies_not_carried"]] == ["recipe"]


def test_a_session_that_needs_no_copy_is_imported_with_an_empty_list(tmp_path):
    sm = SessionManager(tmp_path / "src" / "user")
    sr.write_register(sm.root / KEY, sr.new_register("tiny", "a" * 64, data_files(tmp_path / "src" / "data"), session_id=KEY))
    other = SessionManager(tmp_path / "dst" / "user")
    other.import_session_zip(sm.export_session_zip(KEY), limits=BIG)
    assert other.copies_not_carried(KEY) == []


def test_round_trip_export_import_gives_the_same_register_but_the_import_event(tmp_path):
    sm, _ = _source(tmp_path)
    original = sm.read_register(KEY)
    other = SessionManager(tmp_path / "dst" / "user")
    other.import_session_zip(sm.export_session_zip(KEY), limits=BIG)
    again = other.read_register(KEY)
    assert _plain(again) == _plain(original)
    assert [e["kind"] for e in again["events"]][:len(original["events"])] == [e["kind"] for e in original["events"]]
    assert [e["kind"] for e in again["events"]][len(original["events"]):] == [sr.EVENT_IMPORTED]
    third = SessionManager(tmp_path / "third" / "user")
    third.import_session_zip(other.export_session_zip(KEY), limits=BIG)       # a second hop keeps the ids and versions
    assert _plain(third.read_register(KEY)) == _plain(original)
    assert [p.name for p in sorted((other.root / KEY).rglob("audit_*.json"))] == [p.name for p in sorted((third.root / KEY).rglob("audit_*.json"))]


def test_keep_both_import_also_writes_the_event_under_the_new_id(tmp_path):
    sm, _ = _source(tmp_path)
    other = SessionManager(tmp_path / "dst" / "user")
    other.import_session_zip(sm.export_session_zip(KEY), limits=BIG)
    # another recipe on other data, same key: the user chooses to keep both
    sm2 = SessionManager(tmp_path / "src2" / "user")
    sr.write_register(sm2.root / KEY, sr.new_register("tiny", "a" * 64, data_files(tmp_path / "src2" / "data", main="a\tb\n1\t2\n"), session_id=KEY))
    new_key = other.import_session_zip(sm2.export_session_zip(KEY), limits=BIG, on_exists="keep_both")
    register = other.read_register(new_key)
    assert register["session_id"] == new_key and [e["kind"] for e in register["events"]][-1] == sr.EVENT_IMPORTED


def test_a_zip_of_a_session_already_stored_is_still_refused(tmp_path):
    sm, _ = _source(tmp_path)
    other = SessionManager(tmp_path / "dst" / "user")
    other.import_session_zip(sm.export_session_zip(KEY), limits=BIG)
    before = sorted(str(p) for p in other.root.rglob("*"))
    with pytest.raises(SessionSameRegister):
        other.import_session_zip(sm.export_session_zip(KEY), limits=BIG)
    assert sorted(str(p) for p in other.root.rglob("*")) == before


def test_a_zip_of_an_older_format_is_refused_and_nothing_is_written(tmp_path):
    sm, _ = _source(tmp_path)
    old = json.loads((sm.root / KEY / "session.json").read_text())
    old["schema_version"] = 6
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as zf:
        zf.writestr(f"{KEY}/session.json", json.dumps(old))
    other = SessionManager(tmp_path / "dst" / "user")
    with pytest.raises(LegacySessionError):
        other.import_session_zip(buf.getvalue(), limits=BIG)
    assert not other.root.exists() or not any(other.root.iterdir())


def test_a_register_that_names_a_copy_outside_the_data_folder_is_refused(tmp_path):
    sm, _ = _source(tmp_path)
    bad = json.loads((sm.root / KEY / "session.json").read_text())
    bad["main_data"]["files"]["amr"]["store_path"] = "../../../etc/passwd"
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as zf:
        zf.writestr(f"{KEY}/session.json", json.dumps(bad))
    other = SessionManager(tmp_path / "dst" / "user")
    with pytest.raises(SessionImportRefused) as err:                                   # MUTATION M4 fails here
        other.import_session_zip(buf.getvalue(), limits=BIG)
    assert "outside the app's data folder" in str(err.value) and "nothing was written" in str(err.value)
    assert not other.root.exists() or not any(other.root.iterdir())


# -- Restore of an imported session ------------------------------------------------------------------------------------------

def _imported_screen(tmp_path, monkeypatch):
    sm, _ = _source(tmp_path)
    zip_bytes = sm.export_session_zip(KEY)
    view = TinyView(data_files(tmp_path / "dst" / "data"), tmp_path / "dst")
    screen = Screen(tmp_path / "dst", monkeypatch, {RESTORE: 1}, extra={"orchestrator": view, "data_refresh_trigger": reactive.Value(0)})
    import shutil
    shutil.rmtree(screen.manager.root / KEY)
    screen.manager.import_session_zip(zip_bytes, limits=BIG)
    return screen


def test_restore_of_an_imported_session_says_it_was_imported_without_its_copy(tmp_path, monkeypatch):
    screen = _imported_screen(tmp_path, monkeypatch)
    screen.run("_handle_session_actions")
    errors = screen.texts("error")
    assert len(errors) == 1, screen.notes
    assert "imported from a session zip" in errors[0] and "my_amr.tsv" in errors[0] and "upload the same file again" in errors[0]
    assert "deleted outside the app" not in errors[0]                                   # MUTATION M2 fails here


def test_the_same_file_uploaded_again_lets_the_imported_session_restore(tmp_path, monkeypatch):
    screen = _imported_screen(tmp_path, monkeypatch)
    put(screen.manager.store_root, _file(tmp_path / "dst" / "again", "again.tsv", UPLOAD), "again.tsv", ".tsv")
    assert data_store.stored_data_problem(screen.manager.read_register(KEY), screen.manager.store_root) is None


def test_a_copy_deleted_by_hand_in_a_session_that_was_not_imported_is_still_told_so(tmp_path):
    sm, copy = _source(tmp_path)
    copy.path.unlink()
    text = data_store.stored_data_problem(sm.read_register(KEY), sm.store_root)
    assert "deleted outside the app" in text and "imported from a session zip" not in text


def test_the_recipe_run_of_an_imported_session_says_the_zip_carries_no_copy(tmp_path):
    sm, _ = _source(tmp_path)
    other = SessionManager(tmp_path / "dst" / "user")
    other.import_session_zip(sm.export_session_zip(KEY), limits=BIG)
    with pytest.raises(rs.SnapshotError) as stop:
        recipe_run.open_run(other.store_root, tmp_path / "dst" / "copies", other.read_register(KEY), "tiny", "b" * 64, None, KEY)
    text = str(stop.value)
    assert "does not carry the copy of the recipe" in text and "deleted outside the app" not in text      # MUTATION M3 fails here


def test_the_recipe_run_of_a_session_whose_copy_was_deleted_by_hand_still_says_so(tmp_path):
    sm, _ = _source(tmp_path)
    for f in sm.store_root.rglob("*.recipe.json"):
        f.unlink()
    with pytest.raises(rs.SnapshotError) as stop:
        recipe_run.open_run(sm.store_root, tmp_path / "copies", sm.read_register(KEY), "tiny", "b" * 64, None, KEY)
    assert "deleted outside the app" in str(stop.value)


def test_the_import_handler_tells_what_the_zip_did_not_carry(tmp_path, monkeypatch):
    sm, _ = _source(tmp_path)
    screen = Screen(tmp_path / "dst", monkeypatch, {RESTORE: 0})
    import shutil
    shutil.rmtree(screen.manager.root / KEY)
    (tmp_path / "s.zip").write_bytes(sm.export_session_zip(KEY))
    from types import SimpleNamespace
    import app.handlers.session_handlers as handlers
    monkeypatch.setattr(handlers, "bootloader", SimpleNamespace(is_enabled=lambda flag: True, get_session_import_limits=lambda: BIG))
    screen.input.values["session_import_upload"] = [{"datapath": str(tmp_path / "s.zip")}]
    screen.run("_handle_session_import")
    [warning] = screen.texts("warning")
    assert "carries the register and the saves" in warning and "my_amr.tsv" in warning and "Data Import" in warning, screen.notes


# -- the bundle ------------------------------------------------------------------------------------------------------------

def test_a_bundle_made_from_a_session_is_imported_with_that_session_named_in_an_event(tmp_path):
    zb, run, _ = _build_bundle(tmp_path)
    run = dict(run, session={"session_id": "s_20261201T100000_abc123", "audit_id": "a1", "metadata_version": "m2", "events": [{"id": "e1"}, {"id": "e2"}]})
    zb = _rewrite_effective_run(zb, run)
    result = import_bundle(zb, bootloader=_fresh_bootloader(tmp_path))
    register = SessionManager(tmp_path / "user_data").read_register(result.session_id)
    [event] = [e for e in register["events"] if e["kind"] == sr.EVENT_BUNDLE_IMPORTED]       # MUTATION M5 fails here
    assert event["exported_session_id"] == "s_20261201T100000_abc123" and event["exported_audit_id"] == "a1" and event["exported_metadata_version"] == "m2" and event["exported_events"] == 2
    assert register["session_id"] != "s_20261201T100000_abc123", "the import makes its own session, never the exporter's"


def test_a_bundle_with_no_session_block_is_imported_as_before(tmp_path):
    zb, run, _ = _build_bundle(tmp_path)
    result = import_bundle(zb, bootloader=_fresh_bootloader(tmp_path))
    register = SessionManager(tmp_path / "user_data").read_register(result.session_id)
    assert not [e for e in register["events"] if e["kind"] == sr.EVENT_BUNDLE_IMPORTED]
