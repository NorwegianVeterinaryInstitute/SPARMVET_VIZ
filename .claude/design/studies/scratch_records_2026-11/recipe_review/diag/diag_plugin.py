"""Scratch pytest plugin: per-test timing and load, and on failure the server log and the page state.
Use: PYTHONPATH=tmpAI/recipe_review/diag:. pytest -p diag_plugin ...  (agent-internal, not part of the repo)"""
import json, os, time
import pytest

LOG = os.environ.get("DIAG_LOG", "tmpAI/recipe_review/diag/diag.jsonl")
LABEL = os.environ.get("DIAG_LABEL", "")
_console = {}


def _write(rec):
    with open(LOG, "a") as f:
        f.write(json.dumps(rec) + "\n")


@pytest.fixture(autouse=True)
def _diag_listeners(request):
    if "page" in request.fixturenames:
        page = request.getfixturevalue("page")
        if not getattr(page, "_diag_attached", False):
            page._diag_attached = True
            page.on("console", lambda m: _console.setdefault("c", []).append(f"{m.type}: {m.text}"[:300]))
            page.on("pageerror", lambda e: _console.setdefault("c", []).append(f"PAGEERROR: {e}"[:300]))
            page.on("requestfailed", lambda r: _console.setdefault("c", []).append(f"REQFAILED: {r.url} {r.failure}"[:300]))
    yield


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    rep = outcome.get_result()
    if rep.when != "call":
        return
    rec = {"label": LABEL, "test": item.nodeid.split("::", 1)[-1], "outcome": rep.outcome,
           "dur": round(rep.duration, 1), "load1": round(os.getloadavg()[0], 2), "ts": time.strftime("%H:%M:%S")}
    if rep.failed:
        app = item.funcargs.get("shiny_app")
        page = item.funcargs.get("page")
        if app is not None:
            rec["server_err_tail"] = "".join(app.stderr._lines[-60:])[-4000:]
            rec["server_out_tail"] = "".join(app.stdout._lines[-30:])[-2000:]
        if page is not None:
            try:
                rec["url"] = page.url
                rec["body"] = page.inner_text("body")[:1200]
            except Exception as e:  # noqa: BLE001
                rec["body_error"] = str(e)[:200]
        rec["console_tail"] = _console.get("c", [])[-25:]
    _write(rec)
