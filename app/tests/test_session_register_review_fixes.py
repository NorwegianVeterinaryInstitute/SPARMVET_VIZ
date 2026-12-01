"""The fixes after the review of slice S1 (`tmpAI/reports/register-s1_review.md`): a folder copied or renamed by hand, an unreadable register that is listed, a save of other main data
refused at Restore. What the user sees is read from the screen (the card text, the notices), not only from the functions. PROVISIONAL: every sentence.

Mutation index (each seen failing):
  MUTATION R1  `read_register` does not compare the recorded id with the folder name
  MUTATION R2  `find_registers` skips an unreadable register without adding it to `skipped`
  MUTATION R3  `_restore_session` does not compare the save's own main data hash

Run: PYTHONPATH=. ./.venv/bin/python -m pytest app/tests/test_session_register_review_fixes.py -q
"""
import json
import shutil

import pytest

from app.modules import session_register as sr
from app.modules.session_manager import LegacySessionError
from app.tests.register_seed import a_step
from shiny import reactive

from app.tests.test_session_errors_visible import KEY, RESTORE, Screen


def _copy_by_hand(screen, name="Copy of my session"):
    shutil.copytree(screen.manager.root / KEY, screen.manager.root / name)
    return name


def test_a_folder_copied_by_hand_is_refused_not_handed_out(tmp_path, monkeypatch):
    """MUTATION R1 fails here."""
    screen = Screen(tmp_path, monkeypatch, {})
    name = _copy_by_hand(screen)
    with pytest.raises(LegacySessionError, match="copied or renamed by hand"):
        sr.read_register(screen.manager.root / name)
    found = sr.find_registers(screen.manager.root, "tiny", sr.main_data_hash_of(screen.files))
    assert [r["session_id"] for r in found] == [KEY], "only the real folder is handed out"


def test_the_panel_lists_the_copy_as_refused_with_a_delete_and_the_original_normally(tmp_path, monkeypatch):
    screen = Screen(tmp_path, monkeypatch, {})
    name = _copy_by_hand(screen, "copy_by_hand")
    text = str(screen.run("session_management_ui"))
    assert "copied or renamed by hand" in text, text
    assert f"session_delete_{name}" in text and f"session_delete_{KEY}" in text, "both can be deleted, each by its own folder name"
    assert f"session_restore_{KEY}" in text and f"session_restore_{name}" not in text, "only the real one can be restored"


def test_after_the_original_is_removed_the_copy_does_not_break_the_lookup_and_delete_works(tmp_path, monkeypatch):
    screen = Screen(tmp_path, monkeypatch, {})
    name = _copy_by_hand(screen, "copy_by_hand")
    shutil.rmtree(screen.manager.root / KEY)
    skipped_before = len(screen.manager.skipped_registers)
    register = screen.manager.ensure_register("tiny", "a" * 64, screen.files)       # used to fail with FileNotFoundError
    assert register["session_id"] != name and (screen.manager.root / register["session_id"]).is_dir()
    assert [i["session_id"] for i in screen.manager.skipped_registers] == [name] and skipped_before == 0, "the copy was left out and said so"
    screen.manager.delete_session(name)
    assert not (screen.manager.root / name).exists()


def test_an_unreadable_register_is_listed_by_the_lookup_not_skipped_in_silence(tmp_path):
    """MUTATION R2 fails here."""
    root = tmp_path / "sessions"
    (root / "bad").mkdir(parents=True)
    (root / "bad" / "session.json").write_text("{not json")
    (root / "old").mkdir()
    (root / "old" / "session.json").write_text(json.dumps({"schema_version": 3}))
    skipped = []
    assert sr.find_registers(root, "rec", "h", skipped) == []
    assert sorted(i["session_id"] for i in skipped) == ["bad", "old"] and all(i["reason"] for i in skipped), skipped
    assert "older version" in next(i["reason"] for i in skipped if i["session_id"] == "old")


def test_a_save_of_other_main_data_is_refused_at_restore_and_nothing_is_applied(tmp_path, monkeypatch):
    """MUTATION R3 fails here: the register says one data, the save says another (a file moved by hand between audits)."""
    screen = Screen(tmp_path, monkeypatch, {RESTORE: 1})
    screen.manager.write_t3_ghost(KEY, [a_step(reason="x")], {})
    save = next((screen.manager.root / KEY).glob("audits/*/audit_*.json"))
    data = json.loads(save.read_text())
    data["main_data_hash"] = "f" * 64
    save.write_text(json.dumps(data))
    with reactive.isolate():
        before = screen.home_state.get()
    screen.run("_handle_session_actions")
    errors = screen.texts("error")
    assert errors and "other data" in errors[-1] and "not restored" in errors[-1], screen.notes
    assert screen.texts("warning") == [], "nothing else was said first"
    with reactive.isolate():
        assert screen.home_state.get() == before, "nothing of the save is in the view"


def test_a_save_with_no_data_hash_is_refused_too(tmp_path, monkeypatch):
    screen = Screen(tmp_path, monkeypatch, {RESTORE: 1})
    screen.manager.write_t3_ghost(KEY, [a_step(reason="x")], {})
    save = next((screen.manager.root / KEY).glob("audits/*/audit_*.json"))
    data = json.loads(save.read_text())
    del data["main_data_hash"]
    save.write_text(json.dumps(data))
    screen.run("_handle_session_actions")
    assert any("does not record the data" in m for m in screen.texts("error")), screen.notes


def test_a_save_of_the_same_main_data_is_restored(tmp_path, monkeypatch):
    screen = Screen(tmp_path, monkeypatch, {RESTORE: 1})
    screen.manager.write_t3_ghost(KEY, [a_step(reason="x")], {})
    screen.run("_handle_session_actions")
    with reactive.isolate():
        assert [n["reason"] for n in screen.home_state.get().get("audit_pipeline", [])] == ["x"], screen.notes
