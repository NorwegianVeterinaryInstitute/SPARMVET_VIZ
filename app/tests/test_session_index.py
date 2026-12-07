"""The index of the sessions and the cards (slice S3 of `.claude/design/session_register.md`). The index is NEVER the truth: the registers are.

Mutation index (each seen failing):
  MUTATION I1  `build_index` reuses an entry without comparing the revision (a stale index is believed)
  MUTATION I2  `refresh_index` does not drop the entry of a deleted session folder
  MUTATION I3  `read_index` accepts an index of another format number
  MUTATION I4  the card does not show the metadata version

Run: PYTHONPATH=. ./.venv/bin/python -m pytest app/tests/test_session_index.py -q
"""
import json

from app.modules import session_register as sr
from app.modules.session_manager import SessionManager
from app.tests.register_seed import a_step, data_files, seed_session
from app.tests.test_session_errors_visible import Screen


def _manager(tmp_path):
    return SessionManager(tmp_path / "user")


def test_an_empty_sessions_folder_gives_an_empty_index_and_no_error(tmp_path):
    sm = _manager(tmp_path)
    index = sr.refresh_index(sm.root)
    assert index["sessions"] == {} and index["index_write_problem"] is None
    assert sm.scan_sessions() == ([], [])


def test_the_index_lists_each_register_with_its_key_and_size(tmp_path):
    sm = _manager(tmp_path)
    sid = seed_session(sm, tmp_path / "d", saves=1)
    index = sr.refresh_index(sm.root)
    entry = index["sessions"][sid]
    assert entry["recipe_id"] == "my_pipeline" and entry["size"] > 0 and entry["metadata_version"] == "m1"
    reg = sr.read_register(sm.root / sid)
    assert sr.sessions_of(index, "my_pipeline", reg["main_data"]["data_hash"]) == [sid]
    assert sr.sessions_of(index, "other", reg["main_data"]["data_hash"]) == []
    assert json.loads(sr.index_path(sm.root).read_text())["sessions"][sid]["revision"] == reg["revision"]


def test_a_missing_or_corrupt_or_foreign_index_is_rebuilt_from_the_registers(tmp_path):
    sm = _manager(tmp_path)
    sid = seed_session(sm, tmp_path / "d")
    path = sr.index_path(sm.root)
    assert sr.read_index(sm.root) is None                      # nothing written yet
    for bad in ("{not json", "[]", json.dumps({"format": 99, "sessions": {}}), json.dumps({"format": sr.INDEX_FORMAT, "sessions": "x"})):
        path.write_text(bad)
        assert sr.read_index(sm.root) is None, bad               # MUTATION I3 fails on the format case
        assert list(sr.refresh_index(sm.root)["sessions"]) == [sid], bad
        assert sr.read_index(sm.root) is not None


def test_a_stale_index_is_not_believed_the_register_wins(tmp_path):
    sm = _manager(tmp_path)
    sid = seed_session(sm, tmp_path / "d")
    sr.refresh_index(sm.root)
    stale = json.loads(sr.index_path(sm.root).read_text())
    stale["sessions"][sid].update(label="LIES", size=1, recipe_id="lies")      # an index edited by hand, same revision
    stale["sessions"][sid]["revision"] = 0                                     # and an older revision
    sr.index_path(sm.root).write_text(json.dumps(stale))
    sm.set_session_label(sid, "the truth")                                     # the register changes (revision up)
    entry = sr.refresh_index(sm.root)["sessions"][sid]
    assert entry["label"] == "the truth" and entry["recipe_id"] == "my_pipeline" and entry["size"] > 1      # MUTATION I1 fails here


def test_a_deleted_session_leaves_the_index(tmp_path):
    sm = _manager(tmp_path)
    a = seed_session(sm, tmp_path / "a", recipe_id="r1")
    b = seed_session(sm, tmp_path / "b", recipe_id="r2")
    assert set(sr.refresh_index(sm.root)["sessions"]) == {a, b}
    sm.delete_session(a)
    assert list(sr.refresh_index(sm.root)["sessions"]) == [b]      # MUTATION I2 fails here


def test_a_register_of_an_old_format_is_not_in_the_index_and_is_told(tmp_path):
    sm = _manager(tmp_path)
    good = seed_session(sm, tmp_path / "d")
    old = sm.root / "s_old"
    old.mkdir()
    (old / sr.REGISTER_FILE).write_text(json.dumps({"schema_version": 3, "session_id": "s_old"}))
    skipped = []
    index = sr.refresh_index(sm.root, skipped)
    assert list(index["sessions"]) == [good]
    assert [s["session_id"] for s in skipped] == ["s_old"] and skipped[0]["reason"]


def test_an_index_that_cannot_be_written_is_told_and_the_answer_is_still_right(tmp_path, monkeypatch):
    sm = _manager(tmp_path)
    sid = seed_session(sm, tmp_path / "d")
    import os
    monkeypatch.setattr(os, "replace", lambda *a, **k: (_ for _ in ()).throw(OSError(13, "Permission denied")))
    index = sr.refresh_index(sm.root)
    assert list(index["sessions"]) == [sid] and "could not be written" in index["index_write_problem"]
    assert not list(sm.root.glob(".index.json.*.tmp")), "no temporary file is left behind"


def test_the_index_file_is_not_taken_for_a_session(tmp_path):
    sm = _manager(tmp_path)
    seed_session(sm, tmp_path / "d")
    sm.scan_sessions()
    assert sr.index_path(sm.root).exists()
    sessions, unreadable = sm.scan_sessions()
    assert len(sessions) == 1 and unreadable == []


def test_the_card_shows_the_metadata_version_and_the_size(tmp_path, monkeypatch):
    screen = Screen(tmp_path, monkeypatch, {})
    sessions = screen.manager.scan_sessions()[0]
    assert sessions[0]["metadata_version"].startswith("metadata m1: metadata_schema.tsv") and sessions[0]["size"] > 0
    text = str(screen.run("session_management_ui"))
    assert "metadata m1:" in text and "on disk" in text, text      # MUTATION I4 fails here


def test_a_session_with_no_metadata_says_so(tmp_path, monkeypatch):
    sm = _manager(tmp_path)
    seed_session(sm, tmp_path / "d", files=data_files(tmp_path / "d", meta=None))
    assert sm.scan_sessions()[0][0]["metadata_version"] == "no metadata"


def test_saving_a_step_changes_the_size_in_the_index(tmp_path):
    sm = _manager(tmp_path)
    sid = seed_session(sm, tmp_path / "d")
    before = sr.refresh_index(sm.root)["sessions"][sid]["size"]
    sm.write_t3_ghost(sid, [a_step()], {})
    assert sr.refresh_index(sm.root)["sessions"][sid]["size"] > before
