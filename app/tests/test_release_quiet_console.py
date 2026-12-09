"""D-1116: the start window shows the start text, the warnings and the errors; the progress lines the app prints go to a log file of the user's data folder.

Headless. Run: PYTHONPATH=. ./.venv/bin/python -m pytest app/tests/test_release_quiet_console.py -q
"""
from __future__ import annotations

import importlib.util
import io
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


launch = _load("release_launch_quiet", ROOT / "release" / "launch.py")


def test_the_progress_lines_go_to_the_log_and_the_start_text_stays_in_the_window(tmp_path, monkeypatch):
    window = io.StringIO()
    monkeypatch.setattr(sys, "stdout", window)
    log = launch.redirect_console({"user_data": tmp_path / "my_data"}, say=lambda *a, **k: print(*a, file=window))
    try:
        assert log == tmp_path / "my_data" / "SPARMVET-VIZ_APP" / "logs" / "console.log"
        print("DEBUG: Initializing Server with App features: Workflow")      # what the app prints
        print("[Orchestrator] Tier 1 anchor 'x' is valid (key match)")
        sys.stdout.flush()
    finally:
        sys.stdout.close()
        monkeypatch.setattr(sys, "stdout", window)
    text = log.read_text(encoding="utf-8")
    assert "DEBUG: Initializing Server" in text and "[Orchestrator] Tier 1 anchor" in text
    assert "DEBUG" not in window.getvalue() and "Orchestrator" not in window.getvalue(), "the window shows none of them"
    assert str(log) in window.getvalue() and "errors stay in this window" in window.getvalue(), "the window says where the lines are"


def test_the_error_stream_is_not_redirected_so_an_error_stays_in_the_window(tmp_path, monkeypatch):
    errors = io.StringIO()
    monkeypatch.setattr(sys, "stderr", errors)
    window = io.StringIO()
    monkeypatch.setattr(sys, "stdout", window)
    log = launch.redirect_console({"user_data": tmp_path}, say=lambda *a, **k: None)
    try:
        assert sys.stderr is errors
    finally:
        sys.stdout.close()
        monkeypatch.setattr(sys, "stdout", window)
    assert log is not None


def test_the_log_of_the_run_before_is_kept_once_and_never_grows_without_end(tmp_path, monkeypatch):
    window = io.StringIO()
    for n in range(3):
        monkeypatch.setattr(sys, "stdout", window)
        log = launch.redirect_console({"user_data": tmp_path}, say=lambda *a, **k: None)
        print(f"run {n}")
        sys.stdout.close()
    monkeypatch.setattr(sys, "stdout", window)
    folder = log.parent
    assert sorted(p.name for p in folder.iterdir()) == ["console.log", "console.previous.log"]
    assert (folder / "console.log").read_text(encoding="utf-8").strip() == "run 2" and (folder / "console.previous.log").read_text(encoding="utf-8").strip() == "run 1"


def test_a_log_that_cannot_be_opened_never_stops_the_app_and_keeps_the_window_as_it_was(tmp_path, monkeypatch):
    window = io.StringIO()
    monkeypatch.setattr(sys, "stdout", window)
    blocked = tmp_path / "file_not_folder"
    blocked.write_text("x")
    assert launch.redirect_console({"user_data": blocked}) is None
    assert sys.stdout is window
    assert launch.redirect_console({}) is None and sys.stdout is window


def test_the_verbose_option_and_the_container_keep_every_line_in_the_window():
    assert launch.parse_args(["--verbose-console"]).verbose_console is True and launch.parse_args([]).verbose_console is False
    assert "quiet_console=False" in (ROOT / "release" / "container_start.py").read_text(encoding="utf-8")


def test_the_still_starting_line_is_written_to_the_window_not_to_the_log():
    source = (ROOT / "release" / "launch.py").read_text(encoding="utf-8")
    assert "window = sys.stdout" in source and 'kwargs={"say": lambda *text, **kw: print(*text, file=window, **kw)}' in source


def test_a_warn_line_of_the_ingestion_goes_to_the_log_only_never_to_the_window(tmp_path, monkeypatch):
    """D-1117: the `[WARN]` notes about the data (here: a file column the recipe does not declare) are in the log file and not in the start window; an error of the same kind is not a print (it raises)."""
    import polars as pl
    from ingestion.ingestor import import_declared_columns
    window = io.StringIO()
    monkeypatch.setattr(sys, "stdout", window)
    log = launch.redirect_console({"user_data": tmp_path}, say=lambda *a, **k: None)
    try:
        import_declared_columns(pl.DataFrame({"a": [1], "extra_col": [2]}).lazy(), "T", {"a": {}})
        sys.stdout.flush()
    finally:
        sys.stdout.close()
        monkeypatch.setattr(sys, "stdout", window)
    assert "[WARN]" in log.read_text(encoding="utf-8") and "extra_col" in log.read_text(encoding="utf-8")
    assert "[WARN]" not in window.getvalue() and "extra_col" not in window.getvalue()
