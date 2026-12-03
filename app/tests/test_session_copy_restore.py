"""The session's flat copy of its template in the register, at Restore and at Delete (slice W2; D-0954, D-0975, D-0960, D-0722, D-1008).

What the design expects:
- a new register is made with the copy of the template the view runs: the copy is kept in the store (one file per content) and the register points to it (`recipe_copy`), with an
  event; the same template on other data is another session pointing to the SAME stored file;
- a copy that cannot be kept in the store makes no register (a session without its copy could not be opened again);
- a Restore runs the view on the session's OWN copy, whatever the template on disk is now, and says so; the restored steps are restored;
- a Restore whose copy is gone, changed outside the app, or was not carried by a session zip is refused with one plain line and nothing is applied (D-0960); so is a Restore whose newest
  save was not made on the copy; a refused Restore leaves the run the view had;
- deleting a session keeps a copy another session uses and deletes it with the last one; the confirmation names the session's copy of its template apart from data files and says the
  template file is not touched (D-1008).

Mutation index (each was made once and the named test failed; see the report of W2):
  R1 the Restore keeps the view's run (does not switch to the session's copy)          -> test_a_restore_runs_the_view_on_the_sessions_own_copy_whatever_the_template_is_now
  R2 the Restore applies the session when its copy cannot be used                      -> test_a_restore_whose_copy_cannot_be_used_is_refused_and_applies_nothing
  R3 `references` leaves the copy of the template out (it would be deleted while used) -> test_deleting_a_session_keeps_the_copy_another_session_uses_and_removes_it_with_the_last

Run: PYTHONPATH=. ./.venv/bin/python -m pytest app/tests/test_session_copy_restore.py -q
"""
from __future__ import annotations

import shutil
from pathlib import Path

import pytest
from shiny import reactive

from app.modules import data_store
from app.modules import recipe_copy as rc
from app.modules import session_register as sr
from app.modules.cache_keys import clear_data_analysis_recipe_cache
from app.modules.session_manager import SessionManager
from app.tests.register_seed import a_step, data_files
from app.tests.test_data_store import TinyView
from app.tests.test_session_errors_visible import KEY, RESTORE, Screen

ROOT = Path(__file__).resolve().parents[2]
RECIPES = ROOT / "testing" / "recipes"
DEMO = "1_test_data_ST22_dummy"


@pytest.fixture(autouse=True)
def _fresh_cache():
    clear_data_analysis_recipe_cache()
    yield
    clear_data_analysis_recipe_cache()


def _template(folder: Path) -> Path:
    folder.mkdir(parents=True, exist_ok=True)
    shutil.copy(RECIPES / f"{DEMO}.yaml", folder / f"{DEMO}.yaml")
    shutil.copytree(RECIPES / DEMO, folder / DEMO, dirs_exist_ok=True)
    return folder / f"{DEMO}.yaml"


def _store_files(manager: SessionManager) -> list[Path]:
    return sorted(p for p in manager.store_root.rglob("*") if p.is_file() and not p.name.startswith(".") and p.name not in (data_store.INDEX_NAME, "README.txt"))


def _edit(path: Path) -> None:
    included = sorted((path.parent / path.stem).rglob("*.yaml"))[0]
    included.write_text(included.read_text(encoding="utf-8") + "\n# Added by the test\n", encoding="utf-8")
    clear_data_analysis_recipe_cache()


# -- the register ---------------------------------------------------------------------------------------------------------------

def test_a_new_session_keeps_the_copy_of_its_template_and_points_to_it(tmp_path):
    copy = rc.import_template(_template(tmp_path / "recipes"))
    manager = SessionManager(tmp_path / "user")
    register = manager.ensure_register(DEMO, data_files(tmp_path / "data"), copy=copy)
    record = sr.copy_record(register)
    assert record["sha256"] == copy.sha256 == register["data_analysis_recipe_sha256"] and record["stored"] and record["recipe_id"] == DEMO
    assert _store_files(manager) == [data_store.path_of(manager.store_root, record["store_path"])]
    assert rc.read_kept(manager.store_root, record).text == copy.text
    assert sr.EVENT_RECIPE_COPY in [e["kind"] for e in register["events"]]
    assert "recipe_snapshots" not in register and register["schema_version"] == 9


def test_the_same_template_on_other_data_is_another_session_pointing_to_the_same_stored_copy(tmp_path):
    copy = rc.import_template(_template(tmp_path / "recipes"))
    manager = SessionManager(tmp_path / "user")
    a = manager.ensure_register(DEMO, data_files(tmp_path / "a"), copy=copy)
    b = manager.ensure_register(DEMO, data_files(tmp_path / "b", main="sample_id\tgene\nS9\tmecA\n"), copy=copy)
    assert a["session_id"] != b["session_id"] and sr.copy_record(a)["store_path"] == sr.copy_record(b)["store_path"] and len(_store_files(manager)) == 1


def test_a_copy_that_cannot_be_kept_makes_no_register(tmp_path, monkeypatch):
    copy = rc.import_template(_template(tmp_path / "recipes"))
    manager = SessionManager(tmp_path / "user")

    def broken(*a, **k):
        raise OSError("disk full")
    monkeypatch.setattr(data_store, "_place_once", broken)
    with pytest.raises(OSError, match="disk full"):
        manager.ensure_register(DEMO, data_files(tmp_path / "data"), copy=copy)
    assert not [p for p in manager.root.iterdir() if p.is_dir()]


# -- Restore ----------------------------------------------------------------------------------------------------------------

def _scene(tmp_path, monkeypatch, *, save_sha: str | None = None):
    """A session of the demo template (register KEY, its copy kept) with one save made on the copy; the template on disk is then edited."""
    version, trigger = reactive.Value(0), reactive.Value(0)
    recipes = tmp_path / "recipes"
    path = _template(recipes)
    files = data_files(tmp_path / "data")
    view = TinyView(files, recipes)
    screen = Screen(tmp_path, monkeypatch, {RESTORE: 1}, open_recipe=DEMO,
                    extra={"orchestrator": view, "data_refresh_trigger": trigger, "recipe_run_version": version})
    copy = rc.import_template(path)
    record = rc.keep(screen.manager.store_root, copy, "2026-12-01T10:00:00", "ST22 Dummy Dataset")
    shutil.rmtree(screen.manager.root / KEY)
    sr.write_register(screen.manager.root / KEY, sr.new_register(DEMO, "", screen.files, session_id=KEY, recipe_copy=record))
    screen.manager.write_t3_ghost(KEY, [a_step()], {}, recipe_sha256=save_sha or copy.sha256)
    _edit(path)
    return screen, view, copy, version, path


def test_a_restore_runs_the_view_on_the_sessions_own_copy_whatever_the_template_is_now(tmp_path, monkeypatch):
    screen, view, copy, version, path = _scene(tmp_path, monkeypatch)
    assert view.recipe_run(DEMO) is None and view.recipe_file(DEMO) == path
    screen.run("_handle_session_actions")
    run = view.recipe_run(DEMO)
    assert run is not None and run.content_sha256 == copy.content_sha256 and run.session_id == KEY      # MUTATION R1 fails here
    assert view.recipe_file(DEMO) == run.path != path and "!include" not in run.path.read_text(encoding="utf-8")
    assert not screen.texts("error"), screen.notes
    assert [m for m in screen.texts("message") if "runs on its copy of the template" in m], screen.notes
    with reactive.isolate():
        assert screen.home_state.get()["audit_pipeline"], "the steps are restored"
        assert version.get() == 1


@pytest.mark.parametrize("how", ["deleted", "changed", "imported_without"])
def test_a_restore_whose_copy_cannot_be_used_is_refused_and_applies_nothing(tmp_path, monkeypatch, how):
    screen, view, copy, version, _ = _scene(tmp_path, monkeypatch)
    stored = data_store.path_of(screen.manager.store_root, sr.copy_record(screen.manager.read_register(KEY))["store_path"])
    if how == "changed":
        stored.write_bytes(stored.read_bytes() + b" ")
    else:
        stored.unlink()
    if how == "imported_without":
        sr.update_register(screen.manager.root / KEY, lambda reg: sr.add_event(reg, sr.EVENT_IMPORTED, copies_not_carried=[{"sha256": copy.content_sha256, "store_path": "x"}]))
    with reactive.isolate():
        before = dict(screen.home_state.get())
    screen.run("_handle_session_actions")
    [text] = screen.texts("error")                                                                   # MUTATION R2 fails here
    assert "Nothing was restored" in text and "Suggestion:" in text
    assert {"deleted": "deleted outside the app", "changed": "changed outside the app", "imported_without": "did not carry"}[how] in text
    assert view.recipe_run(DEMO) is None
    with reactive.isolate():
        assert dict(screen.home_state.get()) == before and version.get() == 0
    last = screen.manager.read_register(KEY)["events"][-1]
    assert last["kind"] == "restore" and last["outcome"] == "refused"


def test_a_restore_whose_save_was_not_made_on_the_copy_is_refused(tmp_path, monkeypatch):
    screen, view, _copy, _version, _ = _scene(tmp_path, monkeypatch, save_sha="f" * 64)
    screen.run("_handle_session_actions")
    [text] = screen.texts("error")
    assert "was not made on the session's copy of its template" in text and view.recipe_run(DEMO) is None


def test_a_refused_restore_leaves_the_run_it_had(tmp_path, monkeypatch):
    screen, view, _copy, _version, _ = _scene(tmp_path, monkeypatch)
    Path(screen.files["amr"]["path"]).write_text("sample_id\tgene\nS9\tother\n")                    # the data now read is not the session's: G1 refuses
    screen.run("_handle_session_actions")
    assert screen.texts("error"), screen.notes
    assert view.recipe_run(DEMO) is None


# -- Delete -----------------------------------------------------------------------------------------------------------------

def test_deleting_a_session_keeps_the_copy_another_session_uses_and_removes_it_with_the_last(tmp_path):
    copy = rc.import_template(_template(tmp_path / "recipes"))
    manager = SessionManager(tmp_path / "user")
    a = manager.ensure_register(DEMO, data_files(tmp_path / "a"), copy=copy)
    b = manager.ensure_register(DEMO, data_files(tmp_path / "b", main="sample_id\tgene\nS9\tmecA\n"), copy=copy)
    assert manager.stored_files_only_of([a["session_id"]]) == []                                     # MUTATION R3 fails here
    assert manager.delete_session(a["session_id"]).deleted == [] and len(_store_files(manager)) == 1
    only = manager.stored_files_only_of([b["session_id"]])
    assert [c.is_recipe for c in only] == [True]
    assert len(manager.delete_session(b["session_id"]).deleted) == 1 and _store_files(manager) == []


def test_the_confirmation_of_a_delete_names_the_copy_of_the_template_and_keeps_the_template(tmp_path, monkeypatch):
    copy = rc.import_template(_template(tmp_path / "recipes"))
    screen = Screen(tmp_path, monkeypatch, {})
    register = screen.manager.ensure_register(DEMO, data_files(tmp_path / "other"), copy=copy)
    screen.input.values[f"session_delete_{register['session_id']}"] = 1
    screen.run("_handle_session_actions")
    text = screen.modals[-1]
    assert "own copy of its template" in text and "template file itself is not touched" in text and "uploaded files" not in text
