"""The warning that the stored sessions and data are growing (S3, D-0722): it tells, it never blocks or deletes.

Mutation index (each seen failing):
  MUTATION G1  the strong limit uses the notice limit
  MUTATION G2  an unreadable `last_used` counts as old
  MUTATION G3  the panel does not show the warning

Run: PYTHONPATH=. ./.venv/bin/python -m pytest app/tests/test_session_growth.py -q
"""
from datetime import datetime, timedelta, timezone

from app.modules.session_growth import GB, LIMITS, MB, GrowthLimits, app_folder_bytes, growth_report
from app.tests.register_seed import seed_session
from app.tests.test_session_errors_visible import Screen

NOW = datetime(2026, 12, 1, tzinfo=timezone.utc)


def _index(n, last_used=NOW.isoformat(), size=1):
    return {"sessions": {f"s{i}": {"last_used": last_used, "size": size} for i in range(n)}}


def test_nothing_to_say_below_every_limit():
    assert growth_report(_index(3), 10 * MB, NOW) == {"level": None, "lines": []}
    assert growth_report({"sessions": {}}, 0, NOW) == {"level": None, "lines": []}


def test_the_folder_size_has_a_notice_and_a_strong_level():
    notice = growth_report(_index(1), LIMITS.folder_notice + 1, NOW)
    strong = growth_report(_index(1), LIMITS.folder_strong + 1, NOW)
    assert notice["level"] == "notice" and strong["level"] == "strong"      # MUTATION G1 fails here
    assert growth_report(_index(1), LIMITS.folder_notice, NOW)["level"] is None      # the limit itself is not over it


def test_the_number_of_sessions_has_two_levels():
    assert growth_report(_index(LIMITS.sessions_notice), 0, NOW)["level"] is None
    assert growth_report(_index(LIMITS.sessions_notice + 1), 0, NOW)["level"] == "notice"
    assert growth_report(_index(LIMITS.sessions_strong + 1), 0, NOW)["level"] == "strong"


def test_idle_sessions_are_named_with_their_size_only_above_the_limit_and_never_raise_the_level():
    old = (NOW - timedelta(days=200)).isoformat()
    big = growth_report(_index(2, old, 80 * MB), 0, NOW)
    assert big["level"] is None and "2 session(s) not used for 6 months take 160 MB" in big["lines"][0]
    assert growth_report(_index(2, old, 10 * MB), 0, NOW)["lines"] == []
    recent = (NOW - timedelta(days=10)).isoformat()
    assert growth_report(_index(2, recent, 80 * MB), 0, NOW)["lines"] == []


def test_an_unknown_last_used_is_not_old():
    for stamp in ("", None, "not a date"):
        assert growth_report(_index(2, stamp, 80 * MB), 0, NOW)["lines"] == [], stamp      # MUTATION G2 fails here


def test_limits_are_one_named_place_and_can_be_changed():
    tiny = GrowthLimits(folder_notice=1, folder_strong=2)
    assert growth_report(_index(1), 3, NOW, tiny)["level"] == "strong"
    assert LIMITS.folder_strong == 5 * GB


def test_app_folder_bytes_counts_files_and_an_empty_folder_is_zero(tmp_path):
    assert app_folder_bytes(tmp_path) == 0
    (tmp_path / "a").mkdir()
    (tmp_path / "a" / "x").write_bytes(b"12345")
    (tmp_path / "y").write_bytes(b"123")
    assert app_folder_bytes(tmp_path) == 8
    assert app_folder_bytes(tmp_path / "missing") == 0


def test_the_panel_shows_the_warning_and_nothing_is_deleted(tmp_path, monkeypatch):
    import app.modules.session_growth as sg
    monkeypatch.setattr(sg, "LIMITS", GrowthLimits(folder_notice=1))
    screen = Screen(tmp_path, monkeypatch, {})
    text = str(screen.run("session_management_ui"))
    assert "spv-growth-warning" in text and "growing" in text, text      # MUTATION G3 fails here
    assert len(screen.manager.scan_sessions()[0]) == 1, "the warning deletes nothing"
