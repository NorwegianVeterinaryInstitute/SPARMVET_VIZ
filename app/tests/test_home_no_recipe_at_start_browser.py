"""HOME opens with NO recipe chosen when it must (D2, ledger D-0741), and a recipe without its data waits and is taken back (D1, D-0698).

Browser test (about 1 to 2 minutes). Each test starts its own app with its own deployment, so that no default recipe is named unless the test says so
(the deployment the other browser tests share names one, `conftest._own_state_deployment`).

What the design expects (Eve's rule, written before the run):
1. recipe selector visible, nothing named: the selector shows the empty choice with its prompt, the centre says one plain line, NOTHING is built
   (the folder of the stored tables stays empty); choosing a recipe opens it.
2. a recipe named by the run: it opens first and the selector has no prompt.
3. a listed recipe whose data is missing: chosen, the centre says what is missing; the data appears, and with no restart the recipe opens.
"""
import os
import shutil
import socket
import subprocess
import time
import urllib.request
from pathlib import Path

import pytest
import yaml
from playwright.sync_api import Page, expect

from app.tests.subprocess_env import app_command, app_env
from app.tests.tiny_recipe import tiny_recipe, write_tiny

REPO = Path(__file__).resolve().parents[2]
SERVER_ERRORS = ("Unhandled error", "Traceback", "ReactiveWarning")
SELECTOR = "#data_analysis_recipe_id"
PROMPT = "Choose a data analysis recipe"


def _free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def _deployment(tmp_path: Path, recipes_dir: str, **extra) -> tuple[Path, Path]:
    user = tmp_path / "user"
    user.mkdir(exist_ok=True)
    body = {
        "deployment_type": "filesystem",
        "default_app_features": "qa",
        "locations": {"raw_data": "assets/test_data/", "data_analysis_recipes": recipes_dir, "user_data": str(user), "gallery": "assets/gallery_data/"},
        **extra,
    }
    path = tmp_path / "dep.yaml"
    path.write_text(yaml.safe_dump(body))
    return path, user


class _App:
    def __init__(self, dep: Path, tmp_path: Path, **env):
        self.log = tmp_path / "server.log"
        self.port = _free_port()
        # the variables of the launch are set EXPLICITLY: the recipe name of the environment of a run of the suite is not inherited
        self.env = app_env(SPARMVET_APP_FEATURES="qa", SPARMVET_DEPLOYMENT=str(dep), **env)
        if "SPARMVET_DATA_ANALYSIS_RECIPE" not in env:
            self.env.pop("SPARMVET_DATA_ANALYSIS_RECIPE", None)

    def __enter__(self):
        self.out = open(self.log, "w")
        self.proc = subprocess.Popen(app_command(self.port), cwd=REPO, env=self.env, stdout=self.out, stderr=subprocess.STDOUT)
        self.url = f"http://127.0.0.1:{self.port}/"
        for _ in range(90):
            try:
                urllib.request.urlopen(self.url, timeout=2)
                break
            except Exception:
                time.sleep(1)
        return self

    def __exit__(self, *exc):
        self.proc.terminate()
        self.proc.wait(timeout=30)
        self.out.close()


def _options(page: Page) -> list[tuple[str, str]]:
    return page.evaluate(f"() => Array.from(document.querySelectorAll('{SELECTOR} option')).map(o => [o.value, o.textContent.trim()])")


def _open_recipes_panel(page: Page) -> None:
    page.wait_for_selector(SELECTOR, state="attached", timeout=40_000)


def _no_server_errors(app: _App) -> None:
    text = app.log.read_text()
    assert not any(marker in text for marker in SERVER_ERRORS), text[-1500:]


def _tables_built(user: Path) -> list[Path]:
    return [p for p in (user / "SPARMVET-VIZ_APP" / "tables").rglob("*") if p.is_file()] if (user / "SPARMVET-VIZ_APP" / "tables").exists() else []


def test_selector_visible_and_nothing_named_starts_with_no_recipe_and_builds_nothing(page: Page, tmp_path):
    dep, user = _deployment(tmp_path, "config/data_analysis_recipes/pipelines/")
    with _App(dep, tmp_path) as app:
        page.goto(app.url)
        _open_recipes_panel(page)
        options = _options(page)
        assert options[0] == ["", PROMPT], options                     # the empty choice with its prompt comes first
        assert page.evaluate(f"() => document.querySelector('{SELECTOR}').value") == ""
        expect(page.locator("#home_no_recipe_chosen")).to_be_visible(timeout=20_000)
        expect(page.locator("#home_no_recipe_chosen")).to_contain_text("No data analysis recipe is chosen yet")
        assert page.locator(".nav-link:has-text('Quality Control')").count() == 0   # no recipe content
        time.sleep(5)                                                  # long enough for an opening to start if one were going to
        assert _tables_built(user) == [], "nothing may be built or read before the user chooses"
        # choosing a recipe opens it
        page.select_option(SELECTOR, "1_test_data_ST22_dummy")
        expect(page.locator(".nav-link:has-text('Quality Control')").first).to_be_visible(timeout=180_000)
        expect(page.locator("#home_no_recipe_chosen")).to_have_count(0)
        assert _tables_built(user), "choosing the recipe builds its tables"
        _no_server_errors(app)


def test_a_recipe_named_by_the_run_opens_first_and_the_selector_has_no_prompt(page: Page, tmp_path):
    dep, user = _deployment(tmp_path, "config/data_analysis_recipes/pipelines/")
    with _App(dep, tmp_path, SPARMVET_DATA_ANALYSIS_RECIPE="1_test_data_ST22_dummy") as app:
        page.goto(app.url)
        _open_recipes_panel(page)
        assert PROMPT not in [text for _, text in _options(page)]
        assert page.evaluate(f"() => document.querySelector('{SELECTOR}').value") == "1_test_data_ST22_dummy"
        expect(page.locator(".nav-link:has-text('Quality Control')").first).to_be_visible(timeout=180_000)
        _no_server_errors(app)


def test_a_recipe_without_its_data_waits_and_opens_by_itself_when_the_data_appears(page: Page, tmp_path):
    data_dir = REPO / "tmpAI" / "d1_browser" / tmp_path.name
    data_dir.mkdir(parents=True)
    data = data_dir / "A.tsv"
    recipes = tmp_path / "recipes"
    recipes.mkdir()
    write_tiny(recipes, tiny_recipe("late_data", data_path="./" + os.path.relpath(data, REPO)))
    dep, user = _deployment(tmp_path, str(recipes) + "/")
    try:
        with _App(dep, tmp_path) as app:
            page.goto(app.url)
            _open_recipes_panel(page)
            assert ["late_data", "late_data"] in [list(o) for o in _options(page)]      # listed although its data is not there
            page.select_option(SELECTOR, "late_data")
            expect(page.locator("#home_recipe_waiting_data")).to_be_visible(timeout=30_000)
            expect(page.locator("#home_recipe_waiting_data")).to_contain_text("not usable yet")
            assert _tables_built(user) == []
            shutil.copy(REPO / "assets" / "test_data" / "tiny" / "A.tsv", data)            # the data appears: no restart, no click
            expect(page.locator("#dynamic_tabs .nav-link:has-text('G')").first).to_be_visible(timeout=120_000)
            expect(page.locator("#home_recipe_waiting_data")).to_have_count(0)
            _no_server_errors(app)
    finally:
        shutil.rmtree(data_dir, ignore_errors=True)
