"""What an export says of each audit DECISION and of the audit log (D-0782 point 5, D-0679, D-0681): the real download generator run headless, as `test_export_audited_tables.py` runs it.

What is proved, in words a person can check:
- EVERY bundle has `audit_log.jsonl` and `audit_log.md` at its top level; with no step the view says so plainly ("NO AUDIT STEP WAS APPLIED");
- a decision written at only some of the places it was tried at is listed in README.txt, report.qmd and `audit_steps.yaml` (`decisions`) with the places written and not written and flagged PARTIAL; a decision written
  at every place is not flagged; the rows before and after at each written place are in the sentence;
- the bundle's `effective_run.yaml` carries the audit log block (the last record hash, in a block of its own);
- an applied step with no record in the log is said in the view and in the README (made before the log existed, or the log could not be written);
- with a session, the export is an event of its log and the bundle's copy holds it; the last hash in the run file is the last record of that copy.

Mutation index (each seen failing): MUTATION X1 `decisions` ignores `decision_places` (a partial decision is not flagged); MUTATION X2 the export does not write `audit_log.md` when there is no session.

Run: PYTHONPATH=. ./.venv/bin/python -m pytest app/tests/test_export_audit_coverage.py -q
"""
import json

import pytest
import yaml

from app.modules import audit_log as L
from app.modules.audit_add import stamp_added
from app.modules.cache_keys import clear_data_analysis_recipe_cache
from app.tests.test_export_audited_tables import export, step


@pytest.fixture(autouse=True)
def _fresh_cache():
    clear_data_analysis_recipe_cache()
    yield
    clear_data_analysis_recipe_cache()


class _Effect:
    rows_before, rows_after, columns_before, columns_after = 40, 12, 5, 5


def _written(place, intended):
    [node] = stamp_added([step(place)], "2026-12-01T09:00:00", "AB", intended, {place: _Effect()})
    return node


def test_every_bundle_has_the_log_and_its_view_and_with_no_step_the_view_says_so(tmp_path, monkeypatch):
    members, _ = export(tmp_path, monkeypatch, [], in_audit=True)
    assert "audit_log.jsonl" in members and "audit_log.md" in members
    view = members["audit_log.md"].decode()
    assert "NO AUDIT STEP WAS APPLIED in this session" in view and "Do not edit" in view
    readme = members["README.txt"].decode()
    assert "audit_log.jsonl, audit_log.md" in readme and "0 record(s)" in readme
    run = yaml.safe_load(members["effective_run.yaml"])
    assert run["audit_log"]["file"] == "audit_log.jsonl" and run["audit_log"]["records"] == 0 and run["audit_log"]["last_record_hash"] == ""


def test_a_decision_written_at_some_places_only_is_flagged_partial_with_the_places_not_written(tmp_path, monkeypatch):
    nodes = [_written("T1:T", ["T1:T", "T1:U"])]                       # tried at T and U, written at T only
    members, _ = export(tmp_path, monkeypatch, nodes, in_audit=True)
    readme = members["README.txt"].decode()
    assert "written at 1 of 2 places" in readme and "40 rows before, 12 after" in readme and "NOT written at: Table U (tier 1)" in readme and "PARTIAL DECISION" in readme
    report = members["report.qmd"].decode()
    assert "PARTIAL DECISION" in report and "NOT written at" in report
    record = yaml.safe_load(members["audit_steps.yaml"])
    [decision] = record["decisions"]
    assert decision["partial"] is True and decision["written"] == ["T1:T"] and decision["not_written"] == ["T1:U"] and decision["intended"] == ["T1:T", "T1:U"]
    assert decision["rows_before_after"] == {"T1:T": [40, 12]}
    assert record["steps_by_place"][0]["decision_places"] == ["T1:T", "T1:U"] and record["steps_by_place"][0]["verified_by"] == "AB"


def test_a_decision_written_at_every_place_is_not_flagged(tmp_path, monkeypatch):
    nodes = [_written("T1:T", ["T1:T"])]
    members, _ = export(tmp_path, monkeypatch, nodes, in_audit=True)
    readme = members["README.txt"].decode()
    assert "written at 1 of 1 place" in readme and "PARTIAL" not in readme and "NOT written" not in readme
    assert yaml.safe_load(members["audit_steps.yaml"])["decisions"][0]["partial"] is False


def test_an_applied_step_with_no_record_in_the_log_is_said_plainly(tmp_path, monkeypatch):
    members, _ = export(tmp_path, monkeypatch, [step("T1:T")], in_audit=True)       # no session in the harness: the step has no record
    assert "have NO RECORD in this log" in members["audit_log.md"].decode()
    assert "1 applied step(s) have no record in it" in members["README.txt"].decode()
    assert not (yaml.safe_load(members["effective_run.yaml"])["audit_log"]["error"]), "a missing session is not an error of the export"


def test_with_a_session_the_export_is_an_event_of_its_log_and_the_run_file_holds_the_last_hash(tmp_path, monkeypatch):
    from app.tests.test_export_download_path import _download_function, _run
    from app.tests.audit_export_harness import FLAGS, audit_kwargs
    from app.tests.test_export_unread_tables import Wide
    import io
    import zipfile
    world = Wide(tmp_path)
    kwargs = audit_kwargs(world, [])
    state = kwargs["home_state"].get()
    state["session_id"] = "s_20261201T090000_abcdef"
    view = world.orch.compute_data_analysis_recipe_keys("tiny")
    yielded = _run(_download_function(world, view, [], monkeypatch, flags=FLAGS, **kwargs))
    archive = zipfile.ZipFile(io.BytesIO(yielded[0]))
    members = {n.split("/", 1)[-1]: archive.read(n) for n in archive.namelist()}
    records = [json.loads(line) for line in members["audit_log.jsonl"].decode().splitlines()]
    assert [r["event"] for r in records] == [L.EVENT_OPENED, L.EVENT_EXPORT]
    run = yaml.safe_load(members["effective_run.yaml"])
    assert run["audit_log"]["last_record_hash"] == records[-1]["hash"] and run["audit_log"]["records"] == 2
    assert f"Last record hash: {records[-1]['hash']}" in members["audit_log.md"].decode()
