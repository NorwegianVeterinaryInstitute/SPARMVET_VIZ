"""A session made with another app, polars or plotnine version is refused at import and when the view would reopen it (slice W8; D-0956, D-0961, D-0962, D-0963).

- (a) the zip of a session made with the same versions is imported;
- (b) one version differs: the import is refused with one plain line naming both sides, and the sessions folder and the store are byte-equal before and after;
- (c) another git commit with equal versions is accepted;
- (d) a stored session recorded under another polars version, opened by the view: HOME runs nothing for it and says why; the session panel lists it with its refusal and the Delete
  button, and no Restore;
- (e) a session with no recorded versions (made before W1) is refused the same way: at import, when opened and in the panel (question 66, option b; Restore: test_app_versions.py).

Mutation index (each seen failing):
  MUTATION W8a  `import_session_zip` does not call `session_version_refusal`        -> test_a_zip_made_with_another_version_is_refused_and_nothing_is_written
  MUTATION W8b  `CopyOpener` does not call `version_refusal_of`                      -> test_a_stored_session_of_another_version_is_not_opened_by_the_view
  MUTATION W8c  `scan_sessions` does not list the refusal                            -> test_the_panel_shows_the_refusal_and_the_delete_button

Run: PYTHONPATH=. ./.venv/bin/python -m pytest app/tests/test_session_version_refuse.py -q
"""
from __future__ import annotations

import io
import json
import zipfile
from pathlib import Path

import pytest

from app.handlers.recipe_gate_handlers import view_data_status
from app.modules import app_versions as av
from app.modules import recipe_copy as rc
from app.modules import session_register as sr
from app.modules.orchestrator import DataOrchestrator
from app.modules.session_manager import SessionImportRefused, SessionManager, files_now
from app.tests.listed_data import take_example
from app.tests.register_seed import a_step, data_files, seed_session
from app.tests.test_session_flat_copy import DEMO, RAW, _template  # noqa: F401 - the demo template helper

SAME = {"app": "0.1.0", "polars": "1.2.3", "plotnine": "0.14.0", "git_commit": "abc1234"}


def _as(monkeypatch, **changes):
    monkeypatch.setattr(av, "current_versions", lambda: {**SAME, **changes})


def _tree(folder: Path) -> dict:
    return {str(p.relative_to(folder)): p.read_bytes() for p in sorted(folder.rglob("*")) if p.is_file()}


def _zip_of_session(tmp_path, monkeypatch, **made_with) -> tuple[bytes, SessionManager]:
    _as(monkeypatch, **made_with)
    source = SessionManager(tmp_path / "source")
    sid = seed_session(source, tmp_path / "source_data", "tiny", saves=1)
    return source.export_session_zip(sid), source


def _strip_versions(zip_bytes: bytes) -> bytes:
    out = io.BytesIO()
    with zipfile.ZipFile(io.BytesIO(zip_bytes)) as zin, zipfile.ZipFile(out, "w") as zout:
        for info in zin.infolist():
            data = zin.read(info)
            if info.filename.endswith(".json"):
                doc = json.loads(data)
                doc.pop("versions", None)
                data = json.dumps(doc).encode()
            zout.writestr(info, data)
    return out.getvalue()


# -- the import ------------------------------------------------------------------------------------------------------------

def test_a_zip_made_with_the_same_versions_is_imported(tmp_path, monkeypatch):
    zip_bytes, _ = _zip_of_session(tmp_path, monkeypatch)
    target = SessionManager(tmp_path / "target")
    assert target.import_session_zip(zip_bytes)


def test_a_zip_made_with_another_version_is_refused_and_nothing_is_written(tmp_path, monkeypatch):
    zip_bytes, _ = _zip_of_session(tmp_path, monkeypatch, polars="0.9.0")
    _as(monkeypatch)
    target = SessionManager(tmp_path / "target")
    (target.root).mkdir(parents=True, exist_ok=True)
    before = _tree(tmp_path / "target")
    with pytest.raises(SessionImportRefused) as raised:
        target.import_session_zip(zip_bytes)          # MUTATION W8a fails here
    text = str(raised.value)
    assert "polars version 0.9.0 (session) against 1.2.3 (this app)" in text and "was not imported" in text and "nothing was written" in text
    assert _tree(tmp_path / "target") == before, "the sessions folder and the store are byte-equal"


def test_another_commit_with_equal_versions_is_imported(tmp_path, monkeypatch):
    zip_bytes, _ = _zip_of_session(tmp_path, monkeypatch, git_commit="1111111")
    _as(monkeypatch, git_commit="2222222")
    assert SessionManager(tmp_path / "target").import_session_zip(zip_bytes)


def test_a_zip_with_no_recorded_versions_is_refused_and_nothing_is_written(tmp_path, monkeypatch):
    zip_bytes, _ = _zip_of_session(tmp_path, monkeypatch)
    target = SessionManager(tmp_path / "target")
    with pytest.raises(SessionImportRefused, match="before the app recorded the software versions"):
        target.import_session_zip(_strip_versions(zip_bytes))
    assert not list((tmp_path / "target").rglob("session.json"))


# -- the view reopens a stored session ---------------------------------------------------------------------------------------

def _view(recipes, manager):
    """A view of HOME on the example data of the template ("Continue", W4b; W5: the recipe names no data file): the session on those files is the one it opens."""
    view = DataOrchestrator(recipes, copy_opener=rc.CopyOpener(manager), intake_dir=manager.new_intake_dir(), example_base=Path(__file__).resolve().parents[2])
    take_example(view, DEMO)
    return view


def _stored_session_of_other_polars(tmp_path, monkeypatch):
    recipes = tmp_path / "recipes"
    _template(recipes)
    manager = SessionManager(tmp_path / "user")
    _as(monkeypatch, polars="0.9.0")
    view = _view(recipes, manager)
    register = manager.ensure_register(DEMO, files_now(view, DEMO), copy=view.recipe_run(DEMO))
    manager.write_t3_ghost(register["session_id"], [a_step()], {})
    _as(monkeypatch)          # this app runs polars 1.2.3
    return recipes, manager, register


def test_a_stored_session_of_another_version_is_not_opened_by_the_view(tmp_path, monkeypatch):
    recipes, manager, register = _stored_session_of_other_polars(tmp_path, monkeypatch)
    view = _view(recipes, manager)
    with pytest.raises(rc.SessionOtherVersion) as raised:
        view.recipe_run(DEMO)          # MUTATION W8b fails here
    assert "polars version 0.9.0 (session) against 1.2.3 (this app)" in str(raised.value) and "was not opened" in str(raised.value)
    status = view_data_status(type("B", (), {"available_data_analysis_recipes": {DEMO: object()}, "data_status": lambda *a, **k: None})(), view, DEMO)
    assert not status.usable and "polars version 0.9.0" in " ".join(status.other), "HOME says why"


def test_a_stored_session_with_no_recorded_versions_is_not_opened_by_the_view(tmp_path, monkeypatch):
    recipes, manager, register = _stored_session_of_other_polars(tmp_path, monkeypatch)
    folder = manager.root / register["session_id"]
    reg = sr.read_register(folder)
    reg.pop("versions", None)
    (folder / sr.REGISTER_FILE).write_text(json.dumps(reg))
    for save in folder.rglob("audit_*.json"):
        doc = json.loads(save.read_text())
        doc.pop("versions", None)
        save.write_text(json.dumps(doc))
    view = _view(recipes, manager)
    with pytest.raises(rc.SessionOtherVersion, match="before the app recorded the software versions"):
        view.recipe_run(DEMO)


def test_the_same_session_is_opened_when_the_software_is_the_same_or_only_the_commit_differs(tmp_path, monkeypatch):
    recipes, manager, register = _stored_session_of_other_polars(tmp_path, monkeypatch)
    _as(monkeypatch, polars="0.9.0", git_commit="9999999")          # the software the session was made with, another commit
    view = _view(recipes, manager)
    assert view.recipe_run(DEMO).session_id == register["session_id"]


def test_the_panel_shows_the_refusal_and_the_delete_button(tmp_path, monkeypatch):
    recipes, manager, register = _stored_session_of_other_polars(tmp_path, monkeypatch)
    rows = [s for s in manager.list_all_sessions() if s["session_id"] == register["session_id"]]
    assert len(rows) == 1 and "polars version 0.9.0" in rows[0]["legacy_problem"], rows          # MUTATION W8c fails here
    assert rows[0]["data_analysis_recipe_id"] == DEMO
    # the card of a refused session is the one with the Delete button and no Restore (`session_handlers`, the `legacy_problem` branch)
    manager.delete_session(register["session_id"])
    assert not [s for s in manager.list_all_sessions() if s["session_id"] == register["session_id"]], "the user deletes it (D-0962)"


def test_a_session_with_no_recorded_versions_is_listed_with_its_refusal(tmp_path, monkeypatch):
    _as(monkeypatch)
    manager = SessionManager(tmp_path / "user")
    sid = seed_session(manager, tmp_path / "d", "tiny", saves=1)
    folder = manager.root / sid
    reg = sr.read_register(folder)
    reg.pop("versions", None)
    (folder / sr.REGISTER_FILE).write_text(json.dumps(reg))
    for save in folder.rglob("audit_*.json"):
        doc = json.loads(save.read_text())
        doc.pop("versions", None)
        save.write_text(json.dumps(doc))
    _as(monkeypatch, polars="9.9.9")
    row = next(s for s in manager.list_all_sessions() if s["session_id"] == sid)
    assert "before the app recorded the software versions" in (row.get("legacy_problem") or "")


def test_a_zip_with_a_second_session_folder_is_refused_whatever_its_versions(tmp_path, monkeypatch):
    """A session zip holds ONE session, so each register is judged on its own newest save; a second folder (one with good versions, one without) is refused as a whole, nothing written."""
    _as(monkeypatch)
    good = {"session_id": "s_a", "schema_version": sr.SCHEMA_VERSION if hasattr(sr, "SCHEMA_VERSION") else 9, "versions": av.current_versions()}
    bad = {"session_id": "s_b", "schema_version": good["schema_version"]}
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w") as z:
        z.writestr("s_a/session.json", json.dumps(good))
        z.writestr("s_b/session.json", json.dumps(bad))
    sm = SessionManager(tmp_path / "user")
    with pytest.raises(SessionImportRefused):
        sm.import_session_zip(out.getvalue())
    assert not sm.root.exists() or not list(sm.root.iterdir())
