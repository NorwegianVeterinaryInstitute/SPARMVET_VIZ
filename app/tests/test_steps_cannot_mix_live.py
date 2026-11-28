"""Steps cannot mix across datasets, in the RUNNING session (S1; Eve 2026-11-28, M721 point 1: "We can not have steps mixing - fix"; M727: a register per main dataset).

Before S1 a data file that changed on disk (a Data Import) while audit steps were in the view left the steps in the view and the next save wrote them under the new data's key
(the known gap this file used to pin, RAN on 2026-11-28). Now the view moves to ANOTHER session (the register of the recipe on the data now on disk), the steps of the session it
left are set aside under its id, the view starts with none, and a save is addressed to the session the view is on: nothing of the old data can be written under the new. A change of
the METADATA only is the same session: the steps stay (the metadata is updatable, M723 to M726); an edit of the recipe of the same name is recorded in the same session.

Mutation index (each seen failing):
  MUTATION L1  `_move_steps` returns the state with the steps (the old behaviour: the steps follow the data)
  MUTATION L2  `_move_steps` forgets to set the steps aside (they are lost for the old data)
  MUTATION L3  `main_tables` counts the metadata as main data (a metadata-only change moves the view to another session)

Run: PYTHONPATH=. ./.venv/bin/python -m pytest app/tests/test_steps_cannot_mix_live.py -q
"""
import json

from shiny import reactive

from app.modules.audit_session_save import save_audit_session
from app.modules.session_manager import make_audit_step
from app.tests.test_session_keys_missing_told import Home


def _step(reason):
    return make_audit_step("filter_row", {"column": "a", "op": "eq", "value": 1, "dtype": "Int64"}, reason, place="T3:p")


def _state(home):
    with reactive.isolate():
        return home.home_state.get()


def _put_steps(home, *reasons):
    with reactive.isolate():
        home.home_state.set({**home.home_state.get(), "audit_pipeline": [_step(r) for r in reasons]})


def _saves(home, session_id):
    return sorted((home.manager.root / session_id).glob("audits/*/t3_*.json"))


def _reasons(path):
    return [n["reason"] for n in json.loads(path.read_text())["audit_pipeline"]]


def _change_data(home):
    home.world.data_file.write_text(home.world.data_file.read_text() + "z\t9\n")


def test_steps_do_not_follow_a_change_of_the_data_file(tmp_path, monkeypatch):
    """MUTATION L1 fails here."""
    home = Home(tmp_path, monkeypatch)
    home.sync()
    first = _state(home)["session_id"]
    _put_steps(home, "made on the first data")
    assert save_audit_session(_state(home), home.manager) is None
    _change_data(home)
    home.sync()
    state = _state(home)
    assert state["session_id"] and state["session_id"] != first, "the control: the app found that this is another session"
    assert state["audit_pipeline"] == [], "no step of the earlier data is in the view of the new data"
    assert any("not applied to the data now loaded" in m for t, m in home.notes if t == "warning"), home.notes


def test_a_save_after_the_change_writes_nothing_of_the_old_data_under_the_new(tmp_path, monkeypatch):
    home = Home(tmp_path, monkeypatch)
    home.sync()
    first = _state(home)["session_id"]
    _put_steps(home, "made on the first data")
    save_audit_session(_state(home), home.manager)
    old_saves = [(p.name, p.read_text()) for p in _saves(home, first)]
    _change_data(home)
    home.sync()
    second = _state(home)["session_id"]
    assert save_audit_session(_state(home), home.manager) is None          # a save on the new data
    for path in _saves(home, second):
        assert "made on the first data" not in _reasons(path), "nothing of the earlier data is written under the new"
    assert [(p.name, p.read_text()) for p in _saves(home, first)] == old_saves, "the earlier session is untouched"
    assert home.manager.read_register(second)["audits"][0]["audit_of"] == second


def test_the_steps_of_the_earlier_data_come_back_when_that_data_is_loaded_again(tmp_path, monkeypatch):
    """MUTATION L2 fails here: a set-aside step is not lost."""
    home = Home(tmp_path, monkeypatch)
    home.sync()
    first = _state(home)["session_id"]
    original = home.world.data_file.read_text()
    _put_steps(home, "made on the first data")
    _change_data(home)
    home.sync()
    assert _state(home)["audit_pipeline"] == []
    home.world.data_file.write_text(original)       # the first data are loaded again
    home.sync()
    state = _state(home)
    assert state["session_id"] == first and [n["reason"] for n in state["audit_pipeline"]] == ["made on the first data"]


def test_a_second_change_does_not_make_a_session_for_each_sync(tmp_path, monkeypatch):
    home = Home(tmp_path, monkeypatch)
    home.sync()
    _change_data(home)
    home.sync()
    home.sync()
    home.sync()
    assert len(home.manager.list_all_sessions()) == 2


def _with_metadata(home, tmp_path, text):
    meta = tmp_path / "meta.tsv"
    meta.write_text(text)
    real = home.orchestrator.get_source_files
    home.orchestrator.get_source_files = lambda recipe_id: {**real(recipe_id), "metadata_schema": meta}


def test_a_change_of_the_metadata_only_keeps_the_session_and_the_steps(tmp_path, monkeypatch):
    """MUTATION L3 fails here."""
    home = Home(tmp_path, monkeypatch)
    _with_metadata(home, tmp_path, "id\tx\n1\tfoo\n")
    home.sync()
    first = _state(home)["session_id"]
    _put_steps(home, "kept")
    (tmp_path / "meta.tsv").write_text("id\tx\n1\tfoo\n2\tbar\n")      # the metadata is completed
    home.sync()
    state = _state(home)
    assert state["session_id"] == first and [n["reason"] for n in state["audit_pipeline"]] == ["kept"]
    register = home.manager.read_register(first)
    assert register["current_metadata_version"] == "m2" and [e["kind"] for e in register["events"]][-1] == "metadata_update"
    assert not [m for t, m in home.notes if "not applied" in m]
    assert len(home.manager.list_all_sessions()) == 1


def test_an_edited_recipe_of_the_same_name_is_recorded_in_the_same_session(tmp_path, monkeypatch):
    home = Home(tmp_path, monkeypatch)
    home.sync()
    first = _state(home)["session_id"]
    _put_steps(home, "kept")
    from app.modules.session_manager import SessionManager
    monkeypatch.setattr(SessionManager, "compute_data_analysis_recipe_sha256", staticmethod(lambda path: "e" * 64))
    home.sync()
    state = _state(home)
    assert state["session_id"] == first and state["audit_pipeline"]
    register = home.manager.read_register(first)
    assert register["data_analysis_recipe_sha256"] == "e" * 64 and register["events"][-1]["kind"] == "recipe_change"
