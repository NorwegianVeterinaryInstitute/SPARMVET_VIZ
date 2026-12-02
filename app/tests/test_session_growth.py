"""The warning that the stored sessions and data are growing (S3, D-0722): it tells, it never blocks or deletes.

Mutation index (each seen failing):
  MUTATION G1  the strong limit uses the notice limit
  MUTATION G2  an unreadable `last_used` counts as old
  MUTATION G3  the panel does not show the warning

Run: PYTHONPATH=. ./.venv/bin/python -m pytest app/tests/test_session_growth.py -q
"""
from datetime import datetime, timedelta, timezone

import pytest

from app.modules.session_growth import GB, LIMITS, MB, GrowthLimits, app_folder_bytes, growth_limits_from, growth_report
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
    assert LIMITS.folder_strong == 3 * GB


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


def test_the_defaults_are_eves_of_2026_12_02():
    assert (LIMITS.folder_notice, LIMITS.folder_strong) == (1 * GB, 3 * GB)
    assert (LIMITS.sessions_notice, LIMITS.sessions_strong) == (5, 10)      # "10 G" read as 10 sessions: PROVISIONAL
    assert growth_limits_from({}) == LIMITS and growth_limits_from({"session_growth": None}) == LIMITS


def test_the_notice_text_at_and_around_each_limit():
    assert growth_report(_index(1), 1 * GB, NOW)["level"] is None
    n = growth_report(_index(1), 1 * GB + 1, NOW)
    assert n["level"] == "notice" and "1.0 GB" in n["lines"][0]
    assert growth_report(_index(1), 3 * GB, NOW)["level"] == "notice"
    s = growth_report(_index(1), 3 * GB + 1, NOW)
    assert s["level"] == "strong" and "3.0 GB" in s["lines"][0]
    assert growth_report(_index(5), 0, NOW)["lines"] == []
    assert growth_report(_index(6), 0, NOW)["lines"] == ["There are 6 stored sessions. Delete the ones you no longer need."]
    assert growth_report(_index(10), 0, NOW)["level"] == "notice"
    assert "There are 11 stored sessions: the list is hard to read" in growth_report(_index(11), 0, NOW)["lines"][0]


def test_a_deployment_can_set_each_key():
    for key, field, value, expected in (("folder_notice_gb", "folder_notice", 0.5, GB // 2), ("folder_strong_gb", "folder_strong", 8, 8 * GB),
                                        ("sessions_notice", "sessions_notice", 2, 2), ("sessions_strong", "sessions_strong", 50, 50)):
        got = growth_limits_from({"session_growth": {key: value}}, "/x/dep.yaml")
        assert getattr(got, field) == expected, key
        assert {f: getattr(got, f) for f in ("folder_notice", "folder_strong", "sessions_notice", "sessions_strong") if f != field} == \
            {f: getattr(LIMITS, f) for f in ("folder_notice", "folder_strong", "sessions_notice", "sessions_strong") if f != field}, "other keys keep their default"
    custom = growth_limits_from({"session_growth": {"sessions_notice": 2, "sessions_strong": 3}})
    assert growth_report(_index(3), 0, NOW, custom)["level"] == "notice" and growth_report(_index(4), 0, NOW, custom)["level"] == "strong"
    assert growth_limits_from({"session_growth": {"sessions_notice": 7, "sessions_strong": 7}}).sessions_strong == 7      # equal is allowed


@pytest.mark.parametrize("block, key", [
    ({"folder_notice_gb": 0}, "session_growth.folder_notice_gb"),
    ({"folder_strong_gb": -1}, "session_growth.folder_strong_gb"),
    ({"sessions_notice": "many"}, "session_growth.sessions_notice"),
    ({"sessions_strong": True}, "session_growth.sessions_strong"),
    ({"sessions_notice": 2.5}, "session_growth.sessions_notice"),
    ({"folder_notice_gb": 4}, "session_growth.folder_strong_gb"),          # notice above the default strong (3)
    ({"sessions_strong": 3}, "session_growth.sessions_strong"),            # strong below the default notice (5)
    ({"folder_notice_gb": 5, "folder_strong_gb": 4}, "session_growth.folder_strong_gb"),
    ({"idle_days": 3}, "session_growth.idle_days"),
])
def test_wrong_values_are_refused_naming_the_key(block, key):
    with pytest.raises(ValueError) as e:
        growth_limits_from({"session_growth": block}, "/x/dep.yaml")
    assert key in str(e.value) and "/x/dep.yaml" in str(e.value)      # MUTATION G4: dropping the strong-below-notice check fails here


def test_a_block_that_is_not_a_mapping_is_refused():
    with pytest.raises(ValueError, match="session_growth"):
        growth_limits_from({"session_growth": [1, 2]})


def test_the_bootloader_refuses_a_bad_deployment_at_start(tmp_path):
    from app.src.bootloader import Bootloader
    b = Bootloader.__new__(Bootloader)
    b.deployment_config, b.deployment_path = {"session_growth": {"sessions_strong": 1}}, tmp_path / "dep.yaml"
    with pytest.raises(ValueError, match="session_growth.sessions_strong"):
        b.get_session_growth_limits()
    b.deployment_config = {"session_growth": {"sessions_notice": 2, "sessions_strong": 4}}
    assert b.get_session_growth_limits().sessions_strong == 4


def test_the_session_manager_uses_the_deployment_limits(tmp_path):
    from app.modules.session_manager import SessionManager
    sm = SessionManager(tmp_path, growth_limits=GrowthLimits(folder_notice=1))
    seed_session(sm, tmp_path)
    assert sm.growth()["level"] == "notice"
    assert SessionManager(tmp_path).growth()["level"] is None
