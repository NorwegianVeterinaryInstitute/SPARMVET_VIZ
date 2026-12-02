"""A restored session runs on its KEPT COPY of the recipe (session register slice S6b; D-0721, D-0716, D-0744, D-0722; Eve 2026-12-02, FOR_EVE item 17, option c).

What the design expects:
- the files of the kept copy are written under the app folder and load as the recipe the session was saved on (its hash is the hash the save records), also when the recipe includes a file
  above its own folder; the folder is made again when it is missing and removed at the start of the app;
- a Restore on a recipe that was edited since the session was saved: the view runs the kept copy (`DataOrchestrator.recipe_file` names it), says so in one warning, bumps the run version and
  the data trigger; the restored steps are restored; the recipe on disk is not touched;
- a Restore on an unchanged recipe changes nothing and says nothing about the recipe;
- a Restore that needs a copy the app cannot use (none was kept, or the file was deleted or changed outside the app, or it was imported without it) is REFUSED with one plain line and
  nothing is applied (PROVISIONAL, FOR_EVE item 19 is not answered);
- a Restore of a session saved on the recipe that is on disk now ends a run on a kept copy (the return to the recipe on disk);
- the keys of the view hold the hash of the copy; the structure check and the data check are made on the copy; the plot ids of the copy are the ones the view mounts.

Mutation index (each was made once and the named test failed):
  M1 `recipe_file` always returns the recipe on disk                              -> test_a_restore_on_an_edited_recipe_runs_the_view_on_the_kept_copy
  M2 the Restore does not switch the run for good                                 -> test_a_restore_on_an_edited_recipe_runs_the_view_on_the_kept_copy
  M3 the Restore applies the session when the copy is missing                     -> test_a_restore_that_needs_a_copy_the_app_does_not_have_is_refused_and_applies_nothing
  M4 `read_kept` (S6) does not check the content hash of the kept file            -> test_a_kept_copy_changed_outside_the_app_is_refused (shown with S6's M5)
  M5 a Restore of a session saved on the disk recipe leaves the run in place      -> test_a_restore_of_a_session_saved_on_the_recipe_on_disk_ends_the_run
  M6 `usable_config` loads the recipe on disk while a run is set                  -> test_the_view_config_follows_the_run
  M7 the export names the recipe on disk while a run is set                       -> test_the_export_says_which_recipe_the_figures_ran_on
  M8 `_move_steps` leaves the run when the view leaves the session                -> NOT covered by a test yet (see the report)

Run: PYTHONPATH=. ./.venv/bin/python -m pytest app/tests/test_recipe_run.py -q
"""
from __future__ import annotations

import shutil
from pathlib import Path
from types import SimpleNamespace

import pytest
from shiny import reactive

from app.handlers.recipe_gate_handlers import usable_config
from app.modules import data_store
from app.modules import recipe_run
from app.modules import recipe_snapshot as rs
from app.modules import session_register as sr
from app.modules.cache_keys import clear_data_analysis_recipe_cache, load_data_analysis_recipe
from app.tests.register_seed import a_step
from app.tests.test_data_store import TinyView
from app.tests.test_recipe_snapshot import DEMO, _edit, _hash, _recipe, _restore_screen, _store_files
from app.tests.test_session_errors_visible import KEY


@pytest.fixture(autouse=True)
def _fresh_cache():
    clear_data_analysis_recipe_cache()
    yield
    clear_data_analysis_recipe_cache()


def _plot_ids(raw: dict) -> set[str]:
    return {p for g in (raw.get("analysis_groups") or {}).values() for p in (g.get("plots") or {})}


def _remove_a_plot(path: Path) -> str:
    """Take one plot out of the entry file (another recipe version: the copy has the plot, the disk has not)."""
    lines = path.read_text(encoding="utf-8").splitlines(keepends=True)
    index = next(i for i, line in enumerate(lines) if "assembly_quality_dotplot:" in line)
    removed = lines.pop(index)
    path.write_text("".join(lines), encoding="utf-8")
    return removed.split(":")[0].strip()


def _add_a_plot(path: Path) -> str:
    """Add one plot to the entry file (the disk has a plot the copy has not)."""
    text = path.read_text(encoding="utf-8")
    anchor = "      assembly_quality_dotplot:"
    new_id = "plot_added_on_disk"
    path.write_text(text.replace(anchor, f"      {new_id}: !include {DEMO}/plots/miaou.yaml\n{anchor}", 1), encoding="utf-8")
    return new_id


def _scene(tmp_path, monkeypatch, *, edit=None, saved_on_snapshot=True):
    """The scene of `test_recipe_snapshot._restore_screen` with the pieces of S6b: the run version, and the recipe edited by `edit` after the session was saved."""
    version = reactive.Value(0)
    trigger = reactive.Value(0)
    from app.tests.test_session_errors_visible import RESTORE, Screen
    recipes = tmp_path / "recipes"
    path = _recipe(recipes)
    files = __import__("app.tests.register_seed", fromlist=["data_files"]).data_files(tmp_path / "data")
    view = TinyView(files, recipes)
    screen = Screen(tmp_path, monkeypatch, {RESTORE: 1}, open_recipe=DEMO,
                    extra={"orchestrator": view, "data_refresh_trigger": trigger, "recipe_run_version": version})
    first = _hash(path)
    shutil.rmtree(screen.manager.root / KEY)
    sr.write_register(screen.manager.root / KEY, sr.new_register(DEMO, first, screen.files, session_id=KEY))
    if saved_on_snapshot:
        record = rs.keep(screen.manager.store_root, rs.take(path, first), DEMO, "2026-12-01T10:00:00")
        sr.update_register(screen.manager.root / KEY, lambda reg: sr.note_snapshot(reg, record))
    screen.manager.write_t3_ghost(KEY, [a_step()], {}, recipe_sha256=first)
    first_raw = load_data_analysis_recipe(path).raw
    changed = edit(path) if edit else None
    second = _hash(path)
    with reactive.isolate():
        screen.home_state.set({**screen.home_state.get(), "data_analysis_recipe_sha256": second})
    return SimpleNamespace(screen=screen, path=path, first=first, second=second, view=view, version=version, trigger=trigger, changed=changed, first_raw=first_raw)


# -- the copy on disk ---------------------------------------------------------------------------------------------------

def test_the_kept_copy_is_written_as_a_recipe_that_loads_with_the_hash_of_the_save(tmp_path):
    path = _recipe(tmp_path / "recipes")
    first = _hash(path)
    from app.modules.session_manager import SessionManager
    manager = SessionManager(tmp_path / "user")
    register = manager.ensure_register(DEMO, first, {}, recipe_path=path)
    _edit(path)
    run = recipe_run.open_run(manager.store_root, manager.recipe_copies_root, register, DEMO, first, path, register["session_id"])
    assert run.path.is_file() and run.path.name == f"{DEMO}.yaml" and manager.recipe_copies_root in run.path.parents
    assert load_data_analysis_recipe(run.path).data_analysis_recipe_sha256 == first == run.sha256, "the copy reproduces the recipe hash the save records"
    assert run.disk_sha256 == _hash(path) != first and "changed:" in run.differs


def test_a_recipe_that_includes_a_file_above_its_own_folder_keeps_it_inside_the_copy(tmp_path):
    snapshot = rs.RecipeSnapshot(entry="a.yaml", files={"a.yaml": "id: a\n", "../shared/b.yaml": "x: 1\n", "sub/c.yaml": "y: 2\n"})
    root = tmp_path / "copy"
    entry = recipe_run._write_tree(root, snapshot)
    assert entry.is_file() and entry.read_text() == "id: a\n"
    assert (entry.parent / ".." / "shared" / "b.yaml").resolve().read_text() == "x: 1\n"
    assert all(root.resolve() in p.resolve().parents for p in root.rglob("*") if p.is_file())
    for bad in ("../../escape.yaml",):
        evil = rs.RecipeSnapshot(entry="a.yaml", files={"a.yaml": "", bad: "x"})
        written = recipe_run._write_tree(tmp_path / "copy2", evil)      # depth makes room: still inside the folder
        assert (tmp_path / "copy2").resolve() in (written.parent / bad).resolve().parents


def test_a_copy_folder_that_was_removed_is_made_again_from_the_store(tmp_path):
    path = _recipe(tmp_path / "recipes")
    first = _hash(path)
    from app.modules.session_manager import SessionManager
    manager = SessionManager(tmp_path / "user")
    register = manager.ensure_register(DEMO, first, {}, recipe_path=path)
    run = recipe_run.open_run(manager.store_root, manager.recipe_copies_root, register, DEMO, first, path, register["session_id"])
    assert recipe_run.clean_copies(manager.recipe_copies_root) and not run.path.exists()
    assert run.ensure().is_file() and load_data_analysis_recipe(run.ensure()).data_analysis_recipe_sha256 == first
    assert recipe_run.clean_copies(tmp_path / "nothing here") == []


def test_a_kept_copy_changed_outside_the_app_is_refused(tmp_path):
    path = _recipe(tmp_path / "recipes")
    first = _hash(path)
    from app.modules.session_manager import SessionManager
    manager = SessionManager(tmp_path / "user")
    register = manager.ensure_register(DEMO, first, {}, recipe_path=path)
    [stored] = _store_files(manager)
    stored.write_bytes(stored.read_bytes() + b" ")
    with pytest.raises(rs.SnapshotError, match="changed outside the app"):         # MUTATION M4 fails here
        recipe_run.open_run(manager.store_root, manager.recipe_copies_root, register, DEMO, first, path, register["session_id"])


# -- Restore ------------------------------------------------------------------------------------------------------------

def test_a_restore_on_an_edited_recipe_runs_the_view_on_the_kept_copy(tmp_path, monkeypatch):
    scene = _scene(tmp_path, monkeypatch, edit=_edit)
    assert scene.view.recipe_run(DEMO) is None and scene.view.recipe_file(DEMO) == scene.path
    scene.screen.run("_handle_session_actions")
    run = scene.view.recipe_run(DEMO)
    assert run is not None and run.sha256 == scene.first                                  # MUTATION M2 fails here
    assert scene.view.recipe_file(DEMO) == run.path != scene.path                          # MUTATION M1 fails here
    assert load_data_analysis_recipe(scene.view.recipe_file(DEMO)).data_analysis_recipe_sha256 == scene.first
    assert scene.view.compute_data_analysis_recipe_keys(DEMO, None).data_analysis_recipe_sha256 == scene.first, "the keys of the view hold the hash of the copy"
    [text] = [m for m in scene.screen.texts("warning") if "kept copy of the recipe" in m]
    assert scene.changed.name in text and scene.first[:12] in text and scene.second[:12] in text and "Suggestion:" in text
    assert not scene.screen.texts("error"), scene.screen.notes
    with reactive.isolate():
        assert scene.screen.home_state.get()["audit_pipeline"], "the steps are restored"
        assert scene.version.get() == 1 and scene.trigger.get() >= 1
    assert _hash(scene.path) == scene.second, "the recipe on disk was not touched"


def test_a_restore_on_an_unchanged_recipe_changes_nothing_and_says_nothing_about_the_recipe(tmp_path, monkeypatch):
    scene = _scene(tmp_path, monkeypatch, edit=None)
    scene.screen.run("_handle_session_actions")
    assert scene.view.recipe_run(DEMO) is None and scene.view.recipe_file(DEMO) == scene.path
    assert not [m for m in scene.screen.texts() if "kept copy" in m or "version of the recipe" in m], scene.screen.notes
    with reactive.isolate():
        assert scene.version.get() == 0 and scene.screen.home_state.get()["audit_pipeline"]


@pytest.mark.parametrize("how", ["no_copy", "deleted", "changed"])
def test_a_restore_that_needs_a_copy_the_app_does_not_have_is_refused_and_applies_nothing(tmp_path, monkeypatch, how):
    scene = _scene(tmp_path, monkeypatch, edit=_edit, saved_on_snapshot=(how != "no_copy"))
    if how == "deleted":
        [_stored] = _store_files(scene.screen.manager)
        _stored.unlink()
    if how == "changed":
        [_stored] = _store_files(scene.screen.manager)
        _stored.write_bytes(_stored.read_bytes() + b" ")
    with reactive.isolate():
        before = dict(scene.screen.home_state.get())
    scene.screen.run("_handle_session_actions")
    [text] = scene.screen.texts("error")                                                    # MUTATION M3 fails here
    assert "another version of the recipe" in text and "Nothing was restored" in text and "Suggestion:" in text, text
    assert {"no_copy": "no kept copy", "deleted": "deleted outside the app", "changed": "changed outside the app"}[how] in text
    assert scene.view.recipe_run(DEMO) is None and scene.view.recipe_file(DEMO) == scene.path
    with reactive.isolate():
        assert dict(scene.screen.home_state.get()) == before, "nothing was applied"
        assert scene.version.get() == 0
    last = scene.screen.manager.read_register(KEY)["events"][-1]
    assert last["kind"] == "restore" and last["outcome"] == "refused"


def test_a_restore_of_a_session_saved_on_the_recipe_on_disk_ends_the_run(tmp_path, monkeypatch):
    scene = _scene(tmp_path, monkeypatch, edit=_edit)
    scene.screen.run("_handle_session_actions")
    assert scene.view.recipe_run(DEMO) is not None
    # the user puts the recipe back as it was: the session is now saved on the recipe that is on disk
    shutil.rmtree(scene.path.parent / DEMO)
    shutil.copytree(Path(__file__).resolve().parents[2] / "config" / "data_analysis_recipes" / "pipelines" / DEMO, scene.path.parent / DEMO)
    clear_data_analysis_recipe_cache()
    assert _hash(scene.path) == scene.first
    scene.screen.notes.clear()
    from app.tests.test_session_errors_visible import RESTORE
    scene.screen.input.values[RESTORE] = 2      # a second click on the same card
    scene.screen.run("_handle_session_actions")
    assert scene.view.recipe_run(DEMO) is None and scene.view.recipe_file(DEMO) == scene.path          # MUTATION M5 fails here
    assert [m for m in scene.screen.texts() if "runs the recipe on disk again" in m], scene.screen.notes


def test_a_restore_on_a_recipe_with_a_plot_removed_on_disk_runs_the_copy_that_still_has_it(tmp_path, monkeypatch):
    scene = _scene(tmp_path, monkeypatch, edit=_remove_a_plot)
    gone = "assembly_quality_dotplot"
    assert gone in _plot_ids(scene.first_raw) and gone not in _plot_ids(load_data_analysis_recipe(scene.path).raw)
    scene.screen.run("_handle_session_actions")
    assert gone in _plot_ids(load_data_analysis_recipe(scene.view.recipe_file(DEMO)).raw), "the copy still has the plot the disk lost"


def test_a_restore_on_a_recipe_with_a_plot_added_on_disk_runs_the_copy_without_it(tmp_path, monkeypatch):
    scene = _scene(tmp_path, monkeypatch, edit=_add_a_plot)
    assert "plot_added_on_disk" in _plot_ids(load_data_analysis_recipe(scene.path).raw)
    scene.screen.run("_handle_session_actions")
    assert "plot_added_on_disk" not in _plot_ids(load_data_analysis_recipe(scene.view.recipe_file(DEMO)).raw)


def test_a_refused_restore_leaves_the_run_it_had(tmp_path, monkeypatch):
    """A Restore refused for its DATA must not leave the view on the copy it tried: the run is switched for good only when the Restore goes through."""
    scene = _scene(tmp_path, monkeypatch, edit=_edit)
    Path(scene.screen.files["amr"]["path"]).write_text("sample_id\tgene\nS9\tother\n")        # the data file is not the one the session was made on: G1 refuses
    scene.screen.run("_handle_session_actions")
    assert scene.screen.texts("error"), scene.screen.notes
    assert scene.view.recipe_run(DEMO) is None and scene.view.recipe_file(DEMO) == scene.path


# -- the view and the checks follow the run -------------------------------------------------------------------------------

def _boot_for(path: Path):
    """A bootloader stand-in whose checks are the real ones of the recipe at `path`."""
    from app.src.bootloader import Bootloader
    boot = Bootloader.__new__(Bootloader)
    boot._recipe_scan_cache, boot._data_status_cache, boot._copy_gate_cache = {}, {}, {}
    boot.deployment_config = {}
    boot._all_data_analysis_recipes = {DEMO: str(path)}
    boot.available_data_analysis_recipes = {DEMO: str(path)}
    return boot


def test_the_view_config_follows_the_run(tmp_path):
    path = _recipe(tmp_path / "recipes")
    first = _hash(path)
    from app.modules.session_manager import SessionManager
    manager = SessionManager(tmp_path / "user")
    register = manager.ensure_register(DEMO, first, {}, recipe_path=path)
    removed = _remove_a_plot(path)
    run = recipe_run.open_run(manager.store_root, manager.recipe_copies_root, register, DEMO, first, path, register["session_id"])
    boot = _boot_for(path)
    boot.get_location = lambda key: path.parent
    boot.data_status = lambda name, files=None, recipe_path=None: SimpleNamespace(usable=True)
    boot.copy_gate = lambda p: []
    disk = usable_config(boot, DEMO, load_data_analysis_recipe)
    copy = usable_config(boot, DEMO, load_data_analysis_recipe, run=run)
    assert removed not in _plot_ids(disk.raw_config) and removed in _plot_ids(copy.raw_config)      # MUTATION M6 fails here
    boot.copy_gate = lambda p: ["the copy is broken"]
    assert usable_config(boot, DEMO, load_data_analysis_recipe, run=run).raw_config == {}, "a copy that fails its structure check is not read"


def test_the_gate_checks_the_copy_not_the_recipe_on_disk(tmp_path):
    path = _recipe(tmp_path / "recipes")
    first = _hash(path)
    from app.modules.session_manager import SessionManager
    manager = SessionManager(tmp_path / "user")
    register = manager.ensure_register(DEMO, first, {}, recipe_path=path)
    path.write_text(path.read_text(encoding="utf-8") + "\nnot_a_key_of_the_format: 1\n", encoding="utf-8")     # the recipe on disk is broken after the session was saved
    run = recipe_run.open_run(manager.store_root, manager.recipe_copies_root, register, DEMO, first, path, register["session_id"])
    boot = _boot_for(path)
    assert boot.copy_gate(str(run.path)) == [], "the copy passes its structure check"
    assert boot.copy_gate(str(path)), "the recipe on disk does not"


def test_the_export_says_which_recipe_the_figures_ran_on():
    disk = recipe_run.run_record(None, DEMO, "a" * 64)
    assert disk["ran_on"] == "the recipe on disk" and "the recipe on disk (hash aaaaaaaaaaaa)" == recipe_run.recipe_run_words(disk)
    run = SimpleNamespace(sha256="b" * 64, disk_sha256="c" * 64, files=66, taken_at="2026-12-01T10:00:00", differs="changed: x.yaml", session_id="s1")
    record = recipe_run.run_record(run, DEMO, "ignored")
    words = recipe_run.recipe_run_words(record)
    assert record["recipe_sha256"] == "b" * 64 and record["recipe_on_disk_sha256"] == "c" * 64 and "changed: x.yaml" in words and "kept copy" in words and "bbbbbbbbbbbb" in words    # MUTATION M7 fails here
    assert "a" * 12 not in words


def test_the_banner_has_no_button_back_to_the_recipe_on_disk(monkeypatch):
    from app.handlers import recipe_run_handlers as handlers
    from app.tests.test_session_errors_visible import FakeInput
    functions = {}
    monkeypatch.setattr(reactive, "Effect", lambda fn: functions.setdefault(fn.__name__, fn))
    monkeypatch.setattr(reactive, "event", lambda *a, **k: (lambda fn: fn))
    from shiny import render, ui
    monkeypatch.setattr(render, "ui", lambda fn: functions.setdefault(fn.__name__, fn))
    notes = []
    monkeypatch.setattr(ui, "notification_show", lambda message, **kw: notes.append(str(message)))
    view = TinyView({}, Path("."))
    run = SimpleNamespace(sha256="b" * 64, disk_sha256="c" * 64, files=3, taken_at="2026-12-01T10:00:00", differs="changed: x.yaml", session_id="s1", recipe_id=DEMO, path=Path("/x/y.yaml"), ensure=lambda: Path("/x/y.yaml"))
    view.set_recipe_run(DEMO, run)
    version, trigger = reactive.Value(0), reactive.Value(0)
    inp = FakeInput(data_analysis_recipe_id=DEMO, sidebar_nav="Home")
    handlers.define_server(inp, lambda fn: fn, SimpleNamespace(), bootloader=SimpleNamespace(get_default_data_analysis_recipe=lambda: DEMO), orchestrator=view,
                           safe_input=lambda i, k, d: DEMO if k == "data_analysis_recipe_id" else ("Home" if k == "sidebar_nav" else d), recipe_run_version=version, data_refresh_trigger=trigger)
    with reactive.isolate():
        banner = str(functions["recipe_run_banner_ui"]())
        assert "Running on a kept copy of the recipe" in banner and "changed: x.yaml" in banner
        assert "Use the recipe on disk" not in banner and "recipe_run_back_to_disk" not in banner
        assert not hasattr(handlers, "BACK_BUTTON_ID") and "_back_to_disk" not in functions
        for words in (banner, recipe_run.run_banner_words(run)):
            assert "button" not in words.lower() and "recipe on disk instead" not in words.lower()
        assert view.recipe_run(DEMO) is not None and version.get() == 0 and trigger.get() == 0
    assert not notes
