"""The template changed: the notice, "Keep my copy" and "Start a new session on the new template" (slice W7 of `.claude/design/session_workspace.md`; D-0954, D-0958, D-0979, D-0999, D-1028).

What the design expects (each point is a test below):
- the notice appears only when the content hash of the template flattened NOW differs from the session's copy (D-0979): an unchanged template and a comment-only edit say nothing;
- the notice names the template, the day its files were last written and the top-level parts that differ;
- "Keep my copy" writes ONE event and changes nothing else of the register, the copy, or the rows the view shows; the notice does not come back until the template changes again, and it does after a
  second edit; choosing it twice adds no second event;
- the question before "Start a new session" is read only: the register and the session folder are byte-equal before and after it (the headless side of "Cancel changes nothing"; the click on Cancel
  is in the browser test); it names the audit steps and where they are written;
- YES (D-1028): the old session is gone (folder, audit steps) and the new one runs the template as it is now, with no steps; a template that fails its gate, or a view that is on another session, refuses
  with nothing deleted; such a template offers only "Keep my copy";
- a template that cannot be read at all gets the notice with Keep only, and Keep hides it;
- THE DATA STAYS THE SAME (F1 of the review; PROVISIONAL, a coordinator reading of D-1028: "only the template changes"; item 73): a main-data upload and a metadata upload at its version are
  handed to the view's intake folder BEFORE the old folder is deleted (W4a, D-1034), the new session holds its own copies of them, another session's folder is not touched, and only the old
  session (its folder: audit steps, copy of the old template, copies) is deleted; the question says so.

Mutation index (each was made once and the named test failed):
  M1 `check` returns a notice when the content hashes are equal                         -> test_the_notice_appears_only_when_the_content_hashes_differ
  M2 `keep_my_copy` also bumps the copy's record / writes a second field                 -> test_keep_my_copy_writes_one_event_and_changes_nothing_else
  M3 `kept_key` is ignored (the notice always comes back)                                 -> test_keep_hides_the_notice_until_the_template_changes_again
  M4 `kept_key` compares nothing (the notice never comes back after a second edit)       -> test_keep_hides_the_notice_until_the_template_changes_again
  M5 `new_session_question` deletes (or touches) the session                              -> test_the_question_is_read_only_and_names_the_steps
  M6 `start_new_session` leaves the old session on disk                                   -> test_yes_deletes_the_old_session_and_the_new_one_runs_the_template_as_it_is_now
  M7 `start_new_session` does not forget the run (the view keeps running the old copy)    -> test_yes_deletes_the_old_session_and_the_new_one_runs_the_template_as_it_is_now
  M8 `start_new_session` does not check the gate                                          -> test_a_template_that_fails_its_gate_offers_only_keep_and_refuses_a_new_session
  M9 `can_start_new` is always True                                                       -> test_a_template_that_fails_its_gate_offers_only_keep_and_refuses_a_new_session

  M10 `start_new_session` skips the hand-over to the intake (W4a)                              -> test_a_main_data_upload_stays_and_the_new_session_is_on_it, test_a_metadata_upload_stays_at_its_version
  M11 the deletion also removes the same-hash copies of another session                        -> test_an_upload_shared_with_another_session_stays
  M12 the question does not name the uploads that stay / lists them as deleted               -> test_the_question_says_the_data_stays_the_same

Run: PYTHONPATH=. ./.venv/bin/python -m pytest app/tests/test_template_notice.py -q
"""
from __future__ import annotations

import hashlib
import os
import re
import shutil
from datetime import datetime, timedelta
from pathlib import Path
from types import SimpleNamespace

import pytest

from app.modules import session_data
from app.modules import recipe_copy as rc
from app.modules import session_register as sr
from app.modules import template_notice as tn
from app.modules.cache_keys import clear_data_analysis_recipe_cache
from app.modules.orchestrator import DataOrchestrator
from app.tests.listed_data import copy_template, take_example
from app.modules.session_data import session_intake
from app.modules.session_manager import SessionManager, data_source_of, files_now
from app.src.bootloader import bootloader

ROOT = Path(__file__).resolve().parents[2]
RECIPES = ROOT / "testing" / "recipes"
RAW = ROOT / "testing" / "data"
DEMO = "1_test_data_ST22_dummy"
TABLE = "Quality_metrics"


@pytest.fixture(autouse=True)
def _fresh_cache():
    clear_data_analysis_recipe_cache()
    yield
    clear_data_analysis_recipe_cache()


def _template(folder: Path) -> Path:
    return copy_template(RECIPES, folder, DEMO)


def _edit_template(path: Path, n: int = 3) -> None:
    """Another version of the template: the table `Quality_metrics` keeps only its first `n` rows (calling it again changes `n`)."""
    text = path.read_text(encoding="utf-8")
    start = text.index(f"  {TABLE}:")
    match = re.compile(r"    tier1: \{steps: \[(?:\{action: polars_head, n: \d+\})?\]\}").search(text, start)
    path.write_text(text[:match.start()] + f"    tier1: {{steps: [{{action: polars_head, n: {n}}}]}}" + text[match.end():], encoding="utf-8")
    clear_data_analysis_recipe_cache()


def _passes(_path: str) -> list:
    return []


def _view(recipes: Path, manager: SessionManager) -> DataOrchestrator:
    """A view of HOME on the example data of the template ("Continue", W4b; W5: the recipe names no data file)."""
    view = DataOrchestrator(recipes, copy_opener=rc.CopyOpener(manager), intake_dir=manager.new_intake_dir(), example_base=ROOT)
    take_example(view, DEMO)
    return view


def _sync(view: DataOrchestrator, manager: SessionManager) -> dict:
    """What HOME's sync does after the first read: the register of this data is found or made with the view's copy (the copies the view reads go into the session's folder), the view then
    reads the session's own copies and runs THAT session's copy of the template (`follow_session_data`, `_follow_session_copy`)."""
    register = manager.ensure_register(DEMO, files_now(view, DEMO), copy=view.recipe_run(DEMO), source=data_source_of(view, DEMO),
                                       intake=session_intake(view.session_files(DEMO)) or None)      # as HOME's sync: the copies the view reads are recorded
    manager.follow_session_data(view, DEMO, register)
    view.set_recipe_run(DEMO, manager.run_of_session(register))
    return register


@pytest.fixture
def world(tmp_path):
    recipes = tmp_path / "recipes"
    template = _template(recipes)
    manager = SessionManager(tmp_path / "user")
    view = _view(recipes, manager)
    register = _sync(view, manager)
    return SimpleNamespace(tmp=tmp_path, recipes=recipes, template=template, manager=manager, view=view, register=register, sid=register["session_id"])


def _notice(world, gate=_passes):
    run = world.view.recipe_run(DEMO)
    return tn.check(run, world.template, world.manager.read_register(world.sid), gate)


def _tree(folder: Path) -> dict:
    """Every file under `folder` with the hash of its bytes: two equal trees are byte-equal sessions."""
    return {str(p.relative_to(folder)): hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(folder.rglob("*")) if p.is_file()}


# -- the notice appears only when the content hashes differ (D-0979) ------------------------------------------------------------

def test_the_notice_appears_only_when_the_content_hashes_differ(world):
    assert _notice(world) is None, "the template was not touched: nothing is said"
    world.template.write_text("# a comment that changes no content\n" + world.template.read_text(encoding="utf-8"), encoding="utf-8")
    clear_data_analysis_recipe_cache()
    assert _notice(world) is None, "a comment is not a change of the flat template: the content hash is the check"       # MUTATION M1 fails here
    _edit_template(world.template)
    notice = _notice(world)
    assert notice is not None and notice.session_id == world.sid and notice.recipe_id == DEMO
    assert notice.copy_content_sha256 == world.view.recipe_run(DEMO).content_sha256
    assert notice.template_key == rc.import_template(world.template, DEMO).content_sha256 != notice.copy_content_sha256
    assert notice.can_start_new and not notice.problems


def test_no_notice_without_a_session_or_a_run(world):
    assert tn.check(None, world.template, None, _passes) is None
    run = world.view.recipe_run(DEMO)
    assert tn.check(SimpleNamespace(**{**run.__dict__, "session_id": ""}), world.template, None, _passes) is None


def test_the_notice_names_the_template_the_day_and_the_parts_that_differ(world):
    _edit_template(world.template)
    old = (datetime.now() - timedelta(days=3)).timestamp()
    os.utime(world.template, (old, old))
    for extra in (world.recipes / DEMO).rglob("*"):
        if extra.is_file():
            os.utime(extra, (old, old))
    notice = _notice(world)
    assert notice.changed_on == datetime.fromtimestamp(old).astimezone().isoformat(timespec="seconds")[:10], "the day is the modification time of the template's files"
    assert notice.parts and all(isinstance(k, str) and isinstance(w, str) for k, w in notice.parts)
    keys = [k for k, _ in notice.parts]
    assert "joins" in keys or "data_schemas" in keys, keys      # the edit is in one table's tier 1
    lines = tn.notice_lines(notice)
    assert notice.label in lines[0] and notice.changed_on in lines[0]
    assert any(line.startswith("Parts that differ: ") for line in lines)
    assert any("Keep my copy" in line and "Start a new session" in line for line in lines)
    assert tn.differing_parts({"a": 1, "b": 2}, {"a": 1, "b": 3, "c": 4}) == [("b", "b"), ("c", "c")]
    assert tn.differing_parts({"a": 1, "z": 1}, {"a": 1}) == [("z", "z")], "a part only the copy has also differs"


# -- Keep my copy ---------------------------------------------------------------------------------------------------------------

def test_keep_my_copy_writes_one_event_and_changes_nothing_else(world):
    _edit_template(world.template)
    before = world.manager.read_register(world.sid)
    copy_file = sr.copy_record(before)["copy_path"]
    copy_bytes = (world.manager.folder_of(world.sid) / copy_file).read_bytes()
    rows_before = world.view.materialize_tier1(DEMO, TABLE, world.tmp / "tables" / f"{DEMO}@{TABLE}.parquet").collect()
    event = tn.keep_my_copy(world.manager, _notice(world))
    after = world.manager.read_register(world.sid)
    assert event is not None and after["events"][-1] == event and event["kind"] == sr.EVENT_TEMPLATE_KEPT
    assert after["events"][:-1] == before["events"] and len(after["events"]) == len(before["events"]) + 1
    changed = {k for k in set(before) | set(after) if before.get(k) != after.get(k)}
    assert changed == {"events", "revision", "last_used"}, f"Keep changes the event list only (and the revision and time of every write): {changed}"        # MUTATION M2 fails here
    assert (world.manager.folder_of(world.sid) / copy_file).read_bytes() == copy_bytes, "the session's copy is untouched"
    clear_data_analysis_recipe_cache()
    again = world.view.materialize_tier1(DEMO, TABLE, world.tmp / "tables" / f"{DEMO}@{TABLE}.parquet").collect()
    assert again.equals(rows_before) and again.height > 3, "no table row changes: the view still runs the copy, not the edited template"


def test_keep_hides_the_notice_until_the_template_changes_again(world):
    _edit_template(world.template)
    first = _notice(world)
    tn.keep_my_copy(world.manager, first)
    assert tn.kept_key(world.manager.read_register(world.sid)) == first.template_key
    assert _notice(world) is None, "kept: not asked again"                                                          # MUTATION M3 fails here
    assert tn.keep_my_copy(world.manager, first) is None, "choosing it twice adds no second event"
    assert [e["kind"] for e in world.manager.read_register(world.sid)["events"]].count(sr.EVENT_TEMPLATE_KEPT) == 1
    _edit_template(world.template, n=5)
    second = _notice(world)
    assert second is not None and second.template_key != first.template_key, "a second edit of the template brings the notice back"        # MUTATION M4 fails here
    tn.keep_my_copy(world.manager, second)
    assert _notice(world) is None


def test_keep_does_nothing_when_the_sessions_folder_cannot_be_written(world, tmp_path):
    _edit_template(world.template)
    notice = _notice(world)
    read_only = SimpleNamespace(writable=False)
    assert tn.keep_my_copy(read_only, notice) is None


# -- Start a new session --------------------------------------------------------------------------------------------------------

def _steps(sm: SessionManager, sid: str) -> None:
    nodes = [{"id": f"n{i}", "node_type": "filter_row", "place": place, "params": {"column": "x", "op": "eq", "value": 1}, "reason": "test", "active": True}
             for i, place in enumerate(["T1:Quality_metrics", "T1:Quality_metrics", "T3:amr_heatmap"])]
    sm.write_t3_ghost(sid, nodes, {}, recipe_sha256=sm.read_register(sid)["recipe_copy"]["sha256"])


def test_the_question_is_read_only_and_names_the_steps(world):
    _edit_template(world.template)
    empty = tn.new_session_question(world.manager, world.sid)
    assert empty.steps == 0 and "no audit step" in " ".join(tn.question_lines(empty))
    _steps(world.manager, world.sid)
    folder = world.manager.root / world.sid
    tree_before, register_bytes = _tree(folder), (folder / sr.REGISTER_FILE).read_bytes()
    question = tn.new_session_question(world.manager, world.sid)
    assert (question.steps, dict(question.where)) == (3, {"Table Quality_metrics (tier 1)": 2, "Plot amr_heatmap (tier 3)": 1})
    text = " ".join(tn.question_lines(question))
    assert "3 audit steps" in text and "2 at Table Quality_metrics (tier 1)" in text and "1 at Plot amr_heatmap (tier 3)" in text
    assert folder.is_dir() and (folder / sr.REGISTER_FILE).read_bytes() == register_bytes and _tree(folder) == tree_before, "asking changes nothing (the Cancel case)"     # MUTATION M5 fails here


def test_yes_deletes_the_old_session_and_the_new_one_runs_the_template_as_it_is_now(world):
    _steps(world.manager, world.sid)
    old_copy = world.view.recipe_run(DEMO).content_sha256
    _edit_template(world.template)
    started = tn.start_new_session(world.manager, world.view, world.sid, DEMO, world.template, _passes)
    assert not (world.manager.root / world.sid).exists(), "the old session is gone, with its audit steps"                  # MUTATION M6 fails here
    assert world.manager.list_all_sessions() == []
    now = rc.import_template(world.template, DEMO)
    assert started.run.content_sha256 == now.content_sha256 != old_copy and started.run.session_id == "", "the view runs the template as it is now (fresh copy, no session yet)"      # MUTATION M7 fails here
    assert world.view.recipe_run(DEMO).content_sha256 == now.content_sha256
    # what HOME's sync does next: the register of the new session, made with this copy
    new = _sync(world.view, world.manager)
    assert new["session_id"] != world.sid and sr.copy_record(new)["content_sha256"] == now.content_sha256
    saves, _ = world.manager.scan_t3_ghosts(new["session_id"])
    assert saves == [] and tn.new_session_question(world.manager, new["session_id"]).steps == 0, "no audit steps in the new session"
    rows = world.view.materialize_tier1(DEMO, TABLE, world.tmp / "tables2" / f"{DEMO}@{TABLE}.parquet").collect()
    assert rows.height == 3, "the new session shows the table as the edited template builds it"
    assert tn.check(world.view.recipe_run(DEMO), world.template, world.manager.read_register(new["session_id"]), _passes) is None, "no notice any more"


def test_yes_refuses_when_the_view_is_on_another_session(world):
    _edit_template(world.template)
    tree = _tree(world.manager.root / world.sid)
    with pytest.raises(tn.NewSessionRefused, match="no longer on that session"):
        tn.start_new_session(world.manager, world.view, "s_20200101T000000_abcdef", DEMO, world.template, _passes)
    assert _tree(world.manager.root / world.sid) == tree


# -- a template that fails its gate, or cannot be read ---------------------------------------------------------------------------

def test_a_template_that_fails_its_gate_offers_only_keep_and_refuses_a_new_session(world):
    text = world.template.read_text(encoding="utf-8")
    world.template.write_text(text.replace("analysis_groups:", "analysis_groupz:", 1), encoding="utf-8")
    clear_data_analysis_recipe_cache()
    notice = _notice(world, gate=bootloader.copy_gate)
    assert notice is not None and notice.problems and not notice.can_start_new                                          # MUTATION M9 fails here
    lines = " ".join(tn.notice_lines(notice))
    assert "no longer passes its checks" in lines and "analysis_groups" in lines
    tree = _tree(world.manager.root / world.sid)
    with pytest.raises(tn.NewSessionRefused, match="no longer passes its checks"):                                      # MUTATION M8 fails here
        tn.start_new_session(world.manager, world.view, world.sid, DEMO, world.template, bootloader.copy_gate)
    assert _tree(world.manager.root / world.sid) == tree, "nothing deleted"
    tn.keep_my_copy(world.manager, notice)
    assert _notice(world, gate=bootloader.copy_gate) is None, "Keep hides it"


def test_a_template_that_cannot_be_read_gets_the_notice_with_keep_only(world):
    world.template.write_text("id: [this is not a recipe\n", encoding="utf-8")
    clear_data_analysis_recipe_cache()
    notice = _notice(world)
    assert notice is not None and not notice.can_start_new and notice.template_key.startswith("gate:") and notice.parts == ()
    assert "cannot be read" in " ".join(notice.problems)
    tn.keep_my_copy(world.manager, notice)
    assert _notice(world) is None
    world.template.write_text("id: [still not a recipe, in another way\n", encoding="utf-8")
    clear_data_analysis_recipe_cache()
    again = _notice(world)
    assert again is not None, "another reason it cannot be read: the notice comes back"
    assert again.template_key != notice.template_key


def test_a_gate_that_raises_refuses_the_template(world):
    _edit_template(world.template)

    def _boom(_path):
        raise RuntimeError("the checker broke")
    notice = _notice(world, gate=_boom)
    assert notice is not None and not notice.can_start_new and "the checker broke" in notice.problems[0]


# -- the data stays the same (F1; PROVISIONAL, a coordinator reading of D-1028) ---------------------------------------------------

def _upload_main(world) -> dict:
    """The per-session mapping of an upload that changes one main table (`Quality_metrics` with its first 10 data lines), kept as Data Import keeps it (the view's intake folder)."""
    source = RAW / DEMO / "test_data_Quality_metrics_20260307_105756.tsv"
    lines = source.read_text(encoding="utf-8").splitlines(keepends=True)
    up = world.tmp / "upload" / "Quality_metrics_small.tsv"
    up.parent.mkdir(parents=True, exist_ok=True)
    up.write_text("".join(lines[:11]), encoding="utf-8")
    stored, _ = session_data.put(world.view.intake_dir, up, up.name, ".tsv")
    return {TABLE: stored}


def _upload_metadata(world) -> dict:
    """The per-session mapping of an uploaded metadata file (the recipe's own file as bytes: Data Import keeps the copy after its check)."""
    from app.modules.cache_keys import load_data_analysis_recipe
    own = world.view.locate_dataset_file(DEMO, "metadata_schema", load_data_analysis_recipe(world.view.recipe_file(DEMO)).raw["metadata_schema"])
    up = world.tmp / "upload" / "metadata_mine.tsv"
    up.parent.mkdir(parents=True, exist_ok=True)
    up.write_bytes(own.read_bytes())
    stored, _ = session_data.put(world.view.intake_dir, up, up.name, ".tsv")
    return {"metadata_schema": stored}


def _on_upload(world, mapping: dict) -> dict:
    """A session whose view read an upload: the view's mapping set, the register made as HOME's sync makes it. Replaces the world's own session."""
    shutil.rmtree(world.manager.root / world.sid)
    world.view.set_session_files(DEMO, None)
    take_example(world.view, DEMO)      # the other tables: the example data of the template, copied again (W5: the recipe names no data file)
    held = world.view.session_files(DEMO)
    if "metadata_schema" in mapping:    # as Data Import does: every table that reads the metadata file (the same bytes, D-0969, D-1018) reads the upload
        mapping = {**mapping, **{t: mapping["metadata_schema"] for t, f in held.items() if t != "metadata_schema" and f.sha256 == held["metadata_schema"].sha256}}
    world.view.set_session_files(DEMO, {**held, **mapping})
    register = _sync(world.view, world.manager)
    assert world.view.recipe_run(DEMO).session_id == register["session_id"]
    return register


def _start(world) -> tn.NewSession:
    _edit_template(world.template)
    return tn.start_new_session(world.manager, world.view, world.view.recipe_run(DEMO).session_id, DEMO, world.template, _passes)


def test_a_main_data_upload_stays_and_the_new_session_is_on_it(world):
    mapping = _upload_main(world)
    old = _on_upload(world, mapping)
    copy = mapping[TABLE]
    old_folder = world.manager.folder_of(old["session_id"])
    old_template_copy = old_folder / sr.copy_record(old)["copy_path"]
    assert sr.copy_record(old)["content_sha256"] and old["main_data"]["files"][TABLE]["copy_path"] == copy.rel
    assert world.view.session_files(DEMO)[TABLE].path == old_folder / copy.rel, "the view reads the session's own copy"
    started = _start(world)
    assert not old_folder.exists(), "the old session is gone, with its folder"
    held = world.view.session_files(DEMO)[TABLE]
    assert held.path.is_file() and held.path.read_bytes() == (world.tmp / "upload" / "Quality_metrics_small.tsv").read_bytes(), "the data the new session reads was handed over"   # MUTATION M10 fails here
    assert not old_template_copy.exists(), "the old session's copy of the OLD template is deleted with it"
    assert started.data_changed == () and held.sha256 == copy.sha256, "the view reads the same bytes as before"
    new = _sync(world.view, world.manager)
    assert new["session_id"] != old["session_id"]
    assert new["main_data"]["data_hash"] == old["main_data"]["data_hash"], "the same main data, so the same identity (D-0999)"
    assert new["main_data"]["files"][TABLE]["copy_path"] == copy.rel and new["main_data"]["files"][TABLE]["stored"] is True
    assert world.view.session_files(DEMO)[TABLE].path == world.manager.folder_of(new["session_id"]) / copy.rel, "the new session holds its own copy (D-1034)"
    assert sr.copy_record(new)["content_sha256"] == rc.import_template(world.template, DEMO).content_sha256, "and the template as it is now"
    rows = world.view.materialize_tier1(DEMO, TABLE, world.tmp / "tables" / f"{DEMO}@{TABLE}.parquet").collect()
    assert rows.height == 3, "(the edited template keeps 3 rows of the uploaded table, not of the recipe's own file)"
    assert world.manager.scan_t3_ghosts(new["session_id"])[0] == []


def test_a_metadata_upload_stays_at_its_version(world):
    mapping = _upload_metadata(world)
    old = _on_upload(world, mapping)
    meta = mapping["metadata_schema"]
    assert sr.current_metadata(old)["copy_path"] == meta.rel
    _start(world)
    held = world.view.session_files(DEMO)["metadata_schema"]
    assert held.path.is_file() and held.sha256 == meta.sha256, "the metadata upload the new session reads was handed over"   # MUTATION M10 fails here
    new = _sync(world.view, world.manager)
    current = sr.current_metadata(new)
    assert current["stored"] is True and current["copy_path"] == meta.rel and current["sha256"] == meta.sha256 and current["original_name"] == "metadata_mine.tsv"
    assert (world.manager.folder_of(new["session_id"]) / current["copy_path"]).is_file(), "in the new session's own folder (D-1036 point 1)"
    assert new["main_data"]["data_hash"] == old["main_data"]["data_hash"] and new["session_id"] != old["session_id"]
    assert {f.get("source") for f in new["main_data"]["files"].values()} == {sr.SOURCE_EXAMPLE}, "the main data was never an upload: still the example data of the template"


def test_an_upload_shared_with_another_session_stays(world):
    """The same bytes are also held by a session of another recipe, in ITS folder (W4a: once per session, D-1034): that folder is byte-equal whatever the new session does."""
    mapping = _upload_main(world)
    old = _on_upload(world, mapping)
    other_id = sr.new_session_id()
    other_folder = world.manager.root / other_id
    files = {TABLE: {"path": str((world.tmp / "upload" / "Quality_metrics_small.tsv")), "sha256": mapping[TABLE].sha256}}
    held = session_data.take_into_session(other_folder, session_intake({TABLE: session_data.SessionFile(Path(files[TABLE]["path"]), "", mapping[TABLE].sha256, "q.tsv")}), files)
    sr.write_register(other_folder, sr.new_register("other", "b" * 64, files, session_id=other_id, source=sr.SOURCE_UPLOADED, intake=held))
    before = _tree(other_folder)
    _start(world)
    assert _tree(other_folder) == before, "the other session's folder is byte-equal"                                   # MUTATION M11 fails here
    new = _sync(world.view, world.manager)
    assert (other_folder / mapping[TABLE].rel).is_file() and (world.manager.folder_of(new["session_id"]) / mapping[TABLE].rel).is_file(), "each session holds its own copy"
    assert (other_folder / sr.REGISTER_FILE).is_file() and not world.manager.folder_of(old["session_id"]).exists()


def test_the_question_says_the_data_stays_the_same(world):
    mapping = _upload_main(world)
    old = _on_upload(world, mapping)
    _edit_template(world.template)
    folder = world.manager.root / old["session_id"]
    tree = _tree(folder)
    question = tn.new_session_question(world.manager, old["session_id"], world.view.session_files(DEMO))
    assert question.kept_uploads == ("Quality_metrics_small.tsv",)
    text = " ".join(tn.question_lines(question))
    assert "The data stays the same" in text and "Quality_metrics_small.tsv" in text and "the app keeps their copies" in text           # MUTATION M12 fails here
    contents = world.manager.session_contents([old["session_id"]])
    assert contents.files >= 1 and contents.template, "the folder holds the upload (and the copies of the example data) and the old template copy; they are handed over before the folder is deleted"
    assert _tree(folder) == tree, "asking changes nothing"
    plain = tn.new_session_question(world.manager, old["session_id"])
    assert plain.kept_uploads == () and "including the files you uploaded" not in " ".join(tn.question_lines(plain))
