"""The card of a session in the Session Management panel shows enough to decide (S1, owner's direction 2026-11-28): the data names with their dates and size, the audit (steps, saves),
and when the session was last used. The recipe is the title of the group. PROVISIONAL words; the sortable panel with a multi-select delete is slice S2 and later.

Run: PYTHONPATH=. ./.venv/bin/python -m pytest app/tests/test_session_card_shows_what_it_holds.py -q
"""
from app.tests.register_seed import a_step
from app.tests.test_session_errors_visible import KEY, Screen


def _card_text(screen):
    return str(screen.run("session_management_ui"))


def test_a_session_with_no_audit_says_so_and_shows_its_data(tmp_path, monkeypatch):
    screen = Screen(tmp_path, monkeypatch, {})
    text = _card_text(screen)
    assert "amr.tsv (" in text and "bytes" in text, "the data names with their date and size"
    assert "Audit of " in text and ": none yet" in text and "last used" in text


def test_a_session_with_saved_steps_shows_how_many(tmp_path, monkeypatch):
    screen = Screen(tmp_path, monkeypatch, {})
    screen.manager.write_t3_ghost(KEY, [a_step(reason="a"), a_step(place="T3:q", reason="b")], {})
    screen.manager.write_t3_ghost(KEY, [a_step(reason="a")], {})
    text = _card_text(screen)
    assert "step(s), saved 2 time(s)" in text, text


def test_the_audit_is_named_audit_of_the_session_label_on_the_card(tmp_path, monkeypatch):
    """D-0728: the name of the audit on screen is automatic, "Audit of <session label>"; the screen text is read, not only the function."""
    screen = Screen(tmp_path, monkeypatch, {})
    screen.manager.set_session_label(KEY, "My run of May")
    screen.manager.write_t3_ghost(KEY, [a_step(reason="a")], {})
    text = _card_text(screen)
    assert "Audit of My run of May: 1 step(s), saved 1 time(s)" in text, text
    screen.manager.set_session_label(KEY, "Renamed")
    assert "Audit of Renamed: 1 step(s)" in _card_text(screen), "the name follows the label, it is not stored twice"
