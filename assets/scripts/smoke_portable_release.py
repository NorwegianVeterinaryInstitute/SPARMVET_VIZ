#!/usr/bin/env python3
"""Smoke test of a built portable release: unzip it into a fresh folder, start it, request the page, open the demo recipe in a browser.

What it proves (the same steps a tester does): the zip unzips, the start script starts the app with nothing installed, the page answers, the documentation
link target answers, the demo recipe opens on its example data (its plots appear), a session is written inside the unzipped folder, and the app stops.
What it cannot prove: that a company's rules (AppLocker, antivirus, proxy) let the program run.

Needs Playwright with Chromium in the Python that runs this script (`pip install playwright && playwright install chromium`) unless --no-browser-check is given.
For the source flavour it needs `uv` on the PATH and internet; give UV_CACHE_DIR / UV_PYTHON_INSTALL_DIR in the environment to keep its downloads in a scratch folder.
Example: ./.venv/bin/python assets/scripts/smoke_portable_release.py --zip tmpAI/release_out/sparmvet-demo-0.1.0-abc1234-linux.zip --work tmpAI/smoke_full
Exit code 0 = everything passed; otherwise the first failed step is printed with the end of the app's output.
"""
from __future__ import annotations

import argparse
import os
import signal
import stat
import subprocess
import sys
import time
import urllib.error
import urllib.request
import zipfile
from pathlib import Path
from typing import Iterable, Optional

RECIPE = "1_test_data_ST22_dummy"
GROUP = ".nav-link:has-text('Quality Control')"


class SmokeError(Exception):
    pass


def extract(zip_path: Path, work: Path) -> Path:
    """Unzip into `work` (which must not exist or be empty), keeping the execute bits; return the release folder (the one folder inside)."""
    if work.exists() and any(work.iterdir()):
        raise SmokeError(f"{work} is not empty: the smoke test starts from a fresh folder.")
    work.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(zip_path) as archive:
        for info in archive.infolist():
            archive.extract(info, work)
            mode = info.external_attr >> 16
            if mode:
                (work / info.filename).chmod(stat.S_IMODE(mode))
    folders = [p for p in work.iterdir() if p.is_dir()]
    if len(folders) != 1:
        raise SmokeError(f"The zip should hold one folder; found {[p.name for p in folders]}.")
    return folders[0]


def start_command(release: Path, port: int) -> list:
    """The command a tester's double-click runs, with the options that keep the browser from opening and fix the port."""
    flags = ["--no-browser", "--port", str(port)]
    windows = os.name == "nt"
    if (release / "python").is_dir():
        # start.bat ends with `pause`, so the smoke test runs what it runs: the release's Python on launch.py (the same PYTHONUTF8 as the scripts)
        exe = release / "python" / ("python.exe" if windows else "bin/python3")
        return [str(exe), str(release / "launch.py"), *flags]
    return ["uv", "run", "--frozen", "--no-dev", "python", "launch.py", *flags]


def stop(process: subprocess.Popen) -> None:
    if process.poll() is not None:
        return
    if os.name == "nt":
        subprocess.run(["taskkill", "/T", "/F", "/PID", str(process.pid)], capture_output=True, check=False)
    else:
        os.killpg(process.pid, signal.SIGTERM)
    try:
        process.wait(timeout=30)
    except subprocess.TimeoutExpired:
        process.kill()


def get(url: str, timeout: float = 5) -> int:
    try:
        with urllib.request.urlopen(url, timeout=timeout) as response:        # noqa: S310 - the local app
            return response.status
    except urllib.error.HTTPError as error:
        return error.code
    except OSError:
        return 0


def wait_for_page(url: str, process: subprocess.Popen, log: Path, timeout: float) -> None:
    deadline = time.time() + timeout
    while time.time() < deadline:
        if process.poll() is not None:
            raise SmokeError(f"The app stopped with exit code {process.returncode} before the page answered.\n{tail(log)}")
        if get(url) == 200:
            return
        time.sleep(1)
    raise SmokeError(f"The page {url} did not answer within {timeout:.0f} s.\n{tail(log)}")


def tail(log: Path, lines: int = 25) -> str:
    return "\n".join(log.read_text(encoding="utf-8", errors="replace").splitlines()[-lines:]) if log.exists() else "(no output)"


def open_demo_recipe(url: str, wait_ms: int, screenshot: Path) -> None:
    """In a headless browser: open the page, choose the demo recipe, answer 'Continue' on its example data, wait for the plots, look at the Gallery."""
    from playwright.sync_api import sync_playwright
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        try:
            page = browser.new_page()
            page.goto(url)
            page.wait_for_selector("#data_analysis_recipe_id", timeout=wait_ms)
            page.locator("#data_analysis_recipe_id").select_option(RECIPE)
            page.wait_for_selector("#example_data_continue", timeout=wait_ms)
            page.locator("#example_data_continue").click()
            page.wait_for_selector(GROUP, timeout=wait_ms)
            page.wait_for_function("() => !document.documentElement.classList.contains('shiny-busy')", timeout=wait_ms)
            if page.locator(".shiny-output-error").count():
                raise SmokeError("An output of the page shows an error: " + page.locator(".shiny-output-error").first.inner_text()[:300])
            page.screenshot(path=str(screenshot))
            page.locator("a.nav-link:has-text('GALLERY'), a.nav-link:has-text('Gallery'), [data-value*='allery']").first.click()
            page.wait_for_function("() => !document.documentElement.classList.contains('shiny-busy')", timeout=60_000)
        finally:
            browser.close()


def parse_args(argv: Optional[Iterable[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--zip", type=Path, required=True, help="the zip made by build_portable_release.py")
    parser.add_argument("--work", type=Path, required=True, help="a fresh folder to unzip into (must be empty or absent)")
    parser.add_argument("--port", type=int, default=8765, help="the port to start the app on (default: %(default)s)")
    parser.add_argument("--timeout", type=float, default=600, help="seconds to wait for the app to answer (default: %(default)s; the uv way downloads first)")
    parser.add_argument("--no-browser-check", action="store_true", help="only request the page and the documentation; do not open the recipe")
    return parser.parse_args(list(argv) if argv is not None else None)


def run(args: argparse.Namespace) -> None:
    release = extract(args.zip.resolve(), args.work.resolve())
    print(f"unzipped to {release}")
    url = f"http://127.0.0.1:{args.port}"
    log = args.work.resolve() / "app_output.log"
    env = {**os.environ, "PYTHONUTF8": "1"}
    env.pop("PYTHONPATH", None)               # the release must not lean on the PYTHONPATH of the machine that tests it
    with open(log, "w", encoding="utf-8") as sink:
        process = subprocess.Popen(start_command(release, args.port), cwd=release, stdout=sink, stderr=subprocess.STDOUT, env=env,
                                   **({"start_new_session": True} if os.name != "nt" else {}))
    try:
        wait_for_page(url + "/", process, log, args.timeout)
        print(f"page answers at {url}/")
        if get(url + "/docs/index.html") != 200:
            raise SmokeError("The documentation link target /docs/index.html does not answer 200.")
        print("documentation answers at /docs/index.html")
        if not args.no_browser_check:
            open_demo_recipe(url + "/", wait_ms=240_000, screenshot=args.work.resolve() / "smoke_home.png")
            print(f"the demo recipe {RECIPE} opened on its example data; the Gallery opened")
            sessions = list((release / "my_data" / "SPARMVET-VIZ_APP" / "sessions").glob("s_*"))
            if not sessions:
                raise SmokeError("No session was written inside the unzipped folder (my_data/SPARMVET-VIZ_APP/sessions).")
            print(f"a session was written inside the release folder: {sessions[0].name}")
    finally:
        stop(process)
    print("SMOKE TEST PASSED")


def main(argv: Optional[Iterable[str]] = None) -> int:
    try:
        run(parse_args(argv))
    except SmokeError as error:
        print(f"SMOKE TEST FAILED: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
