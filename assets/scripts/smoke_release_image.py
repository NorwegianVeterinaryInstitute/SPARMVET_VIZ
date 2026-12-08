#!/usr/bin/env python3
"""Smoke test of the container image of the demo: run it with podman or docker the way the guide says and use it like a tester.

Four runs of the same image (a fresh folder under --work holds the host side of the mounts):
  1  folders mounted   my_data/ and recipes/ of the host on /sparmvet/my_data and /sparmvet/recipes: the page, /docs, the empty recipes folder filled with the demo
                       recipes, the demo recipe on its example data, the Gallery, one audit step with its reason; the session and its save are written in the MOUNTED
                       folder on the host; the app stops
  2  same folders      a second container on the same folders: the session is listed (with its audit step) and can be continued
  3  settings mounted  a settings file that moves both folders (other_data/, other_recipes/): the session is written there, not in the first folders
  4  nothing mounted   the image on its own: it runs, and says that its data is lost when the container is removed
Before the runs the image is started with a HOSTILE configuration (decoy polars, matplotlib and plotnine in a PYTHONPATH given with -e and in the user site-packages of its home,
both mounted) and `--isolation-report` must show that every import-path entry and library is inside the image and the versions are those of uv.lock (D-1081, D-1083); in run 1 the
files the running app has mapped (/proc/1/maps) hold nothing of the decoys, and the export made in the browser must hold a rendered report.html (Quarto is in the image, D-1082).
Each run is checked for the banner (address, folders, whether they are kept), for the user (not root) and ends with the container stopped and removed.
It cannot prove: Docker (only the engine it finds is tried), Docker Desktop on Windows or macOS, a registry, a company PC.

Needs: podman or docker, the image (build_portable_release.py --flavour container --image NAME:TAG), and Playwright with Chromium in the Python that runs this script
(`pip install playwright && playwright install chromium`) unless --no-browser-check is given.
Example: ./.venv/bin/python assets/scripts/smoke_release_image.py --image sparmvet-demo:dev --work tmpAI/smoke_image
Exit code 0 = everything passed; otherwise the first failed step is printed with the end of the container's output.
"""
from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path
from typing import Iterable, List, Optional

from smoke_portable_release import (GROUP, RECIPE, SmokeError, check_nothing_external, check_vendor_files, export_and_check_report, get, isolation_problems,
                                     local_only_page, locked_versions, make_decoy_quarto, make_decoys, read_isolation_report)      # the same recipe and page checks as the zip's smoke test (this script's folder is on the import path when it runs)

NAME = "sparmvet-smoke"
APP = "SPARMVET-VIZ_APP"
REASON = "smoke test: container"


def engine_of(wanted: Optional[str]) -> str:
    for candidate in ([wanted] if wanted else ["podman", "docker"]):
        if shutil.which(candidate):
            return candidate
    raise SmokeError(f"{wanted or 'Neither podman nor docker'} is not on the PATH.")


def user_options(engine: str) -> List[str]:
    """How a person gives the container her own user, so that a mounted folder is writable (docs/deployment/portable_release.qmd): the same words as the guide."""
    if engine == "podman":
        return ["--userns=keep-id:uid=10001,gid=10001"]
    return ["--user", f"{os.getuid()}:{os.getgid()}"] if hasattr(os, "getuid") else []


def selinux_label() -> str:
    """`:Z` on a system with SELinux (Fedora, RHEL), as the guide says; nothing elsewhere."""
    return ":Z" if shutil.which("getenforce") and subprocess.run(["getenforce"], capture_output=True, text=True).stdout.strip() == "Enforcing" else ""


def run_container(engine: str, image: str, port: int, mounts: List[str], env: Optional[dict] = None, read_only: bool = False, extra: Iterable[str] = ()) -> None:
    """The command of the guide: published on 127.0.0.1 of this computer only, detached, named, removed when stopped.
    read_only: the file system of the image is read-only and only /tmp is writable (what Apptainer does with a .sif file), so that anything the app writes outside a mounted folder fails."""
    command = [engine, "run", "-d", "--rm", "--name", NAME, "-p", f"127.0.0.1:{port}:8000", *user_options(engine)]
    if read_only:
        command += ["--read-only", "--tmpfs", "/tmp"]
    for key, value in (env or {}).items():
        command += ["-e", f"{key}={value}"]
    for mount in mounts:
        command += ["-v", mount]
    command += [*extra, image]
    result = subprocess.run(command, capture_output=True, text=True)
    if result.returncode != 0:
        raise SmokeError(f"`{' '.join(command)}` failed:\n{result.stderr}")


IMAGE_HOME = "/tmp/sparmvet-home"           # HOME in the image (Dockerfile)


def hostile_mounts(decoys: dict, label: str, user_site: bool = True) -> List[str]:
    """What a hostile computer gives the container: a PYTHONPATH (-e) with decoy libraries, and decoy libraries in the user site-packages of the image's home (mounted read-only).
    `user_site=False` leaves the second out: with a read-only file system and a tmpfs /tmp the engine creates the home folder (the mount point's parent) owned by root, and then
    nothing can write in the home (Quarto's cache); the user site-packages of a home are what the Apptainer smoke test covers."""
    pythonpath, home = decoys["folders"][2], decoys["folders"][0]
    options = "ro,Z" if label else "ro"
    mounts = ["-v", f"{pythonpath}:/hostile/pythonpath:{options}", "-e", "PYTHONPATH=/hostile/pythonpath"]
    if decoys.get("fake"):
        # the programs of a hostile computer first on the PATH: a quarto, a TeX and the browsers (google-chrome, chromium-browser, chromium, chrome, msedge, microsoft-edge) that fail when run (D-1106)
        mounts += ["-v", f"{decoys['fake']['folder']}:/hostile/fakebin:{options}", "-e", "PATH=/hostile/fakebin:/usr/local/bin:/usr/local/sbin:/usr/sbin:/usr/bin:/sbin:/bin"]
    return mounts + (["-v", f"{home / '.local'}:{IMAGE_HOME}/.local:{options}"] if user_site else [])


def isolation_run(c: "Setup", decoys: dict) -> None:
    """The image started with the hostile configuration and `--isolation-report` (the same entry point as a real start): nothing of the computer may be on the import path."""
    command = [c.engine, "run", "--rm", *user_options(c.engine), *hostile_mounts(decoys, c.label), c.image, "--isolation-report"]
    result = subprocess.run(command, capture_output=True, text=True, timeout=300)
    report = read_isolation_report(result.stdout + result.stderr)
    problems = isolation_problems(report, ["/sparmvet", "/usr/local"], locked_versions(), [Path("/hostile"), Path(IMAGE_HOME) / ".local"])
    if problems:
        raise SmokeError("The image is not isolated from the computer:\n  " + "\n  ".join(problems))
    print(f"[isolation] every import-path entry and library is inside the image, the versions are those of uv.lock, no decoy was imported (python {report['executable']}, flags {report['flags']})")


def check_process_maps(engine: str) -> None:
    """The running app (process 1 of the container): none of the files it has mapped may come from the hostile configuration."""
    text = subprocess.run([engine, "exec", NAME, "sh", "-c", "cat /proc/1/maps"], capture_output=True, text=True).stdout
    if not text:
        raise SmokeError("Cannot read /proc/1/maps of the container, so the loaded libraries cannot be checked.")
    outside = sorted({line.split()[-1] for line in text.splitlines() if line.split()[-1:] and line.split()[-1].startswith(("/hostile", f"{IMAGE_HOME}/.local", "/home"))})
    if outside:
        raise SmokeError(f"The running app has loaded files of the hostile computer: {outside[:5]}")
    if "/usr/local/lib/python3.14/site-packages" not in text:
        raise SmokeError("The running app has mapped no library of the image's site-packages (a wrong process was read).")


def logs(engine: str) -> str:
    result = subprocess.run([engine, "logs", NAME], capture_output=True, text=True)
    return result.stdout + result.stderr


def running(engine: str) -> bool:
    return subprocess.run([engine, "ps", "-q", "--filter", f"name=^{NAME}$"], capture_output=True, text=True).stdout.strip() != ""


def stop_container(engine: str) -> float:
    """Stop the container the way the guide says (`stop`); the seconds it took (a program that ignores the stop signal takes ten)."""
    began = time.time()
    subprocess.run([engine, "stop", NAME], capture_output=True, text=True)
    for _ in range(30):
        if not running(engine):
            break
        time.sleep(1)
    subprocess.run([engine, "rm", "-f", NAME], capture_output=True, text=True)
    return time.time() - began


def wait_for_page(engine: str, url: str, timeout: float) -> None:
    deadline = time.time() + timeout
    while time.time() < deadline:
        if not running(engine):
            raise SmokeError(f"The container stopped before the page answered.\n{tail(logs(engine))}")
        if get(url) == 200:
            return
        time.sleep(1)
    raise SmokeError(f"The page {url} did not answer within {timeout:.0f} s.\n{tail(logs(engine))}")


def tail(text: str, lines: int = 25) -> str:
    return "\n".join(text.splitlines()[-lines:])


def idle(page, timeout: int = 120_000) -> None:
    page.wait_for_function("() => !document.documentElement.classList.contains('shiny-busy')", timeout=timeout)


def choose_recipe(page, url: str) -> None:
    page.goto(url)
    page.wait_for_selector("#data_analysis_recipe_id", timeout=120_000)
    page.locator("#data_analysis_recipe_id").select_option(RECIPE)


def open_group(page) -> None:
    page.wait_for_selector(GROUP, timeout=240_000)
    idle(page)
    if page.locator(".shiny-output-error").count():
        raise SmokeError("An output of the page shows an error: " + page.locator(".shiny-output-error").first.inner_text()[:300])


def first_session_flow(url: str, audit: bool, screenshot: Path, export: bool = False) -> None:
    """A first visit (in a browser that may talk to this computer only): the demo recipe on its example data ("Continue"), the plot of the recipe that has an `identity` column, the Gallery and,
    with `audit`, one audit step with its reason; with `export`, the export and its rendered report.html (D-1082)."""
    from playwright.sync_api import sync_playwright
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        try:
            page = local_only_page(browser)
            choose_recipe(page, url)
            page.wait_for_selector("#example_data_continue", timeout=240_000)
            page.locator("#example_data_continue").click()
            open_group(page)
            page.screenshot(path=str(screenshot))
            page.locator("a.nav-link:has-text('GALLERY'), a.nav-link:has-text('Gallery'), [data-value*='allery']").first.click()
            idle(page, 60_000)
            page.locator("a.nav-link:has-text('HOME'), a.nav-link:has-text('Home')").first.click()
            idle(page, 60_000)
            if audit:
                add_audit_step(page)
            if export:
                export_and_check_report(page)
            check_nothing_external(page)
        finally:
            browser.close()


def add_audit_step(page) -> None:
    """Audit mode: a condition on the `identity` column of the AMR heatmap's table, Try, a reason, Confirm and add (the steps of docs/deployment: the one way to create an audit step)."""
    tab = page.locator("a.nav-link[data-value='subtab_amr_heatmap']")
    tab.wait_for(state="attached", timeout=60_000)
    group = page.evaluate("(v) => { const t = document.querySelector(`a.nav-link[data-value='${v}']`); const pane = t && t.closest('.tab-pane'); return pane ? pane.getAttribute('data-value') : null; }", "subtab_amr_heatmap")
    if group:
        page.locator(f"a.nav-link[data-value='{group}']").first.click()
        idle(page)
    tab.click()
    idle(page)
    page.locator("#nav_accordion").get_by_text("Filters").first.click()
    page.wait_for_selector("#filter_add_row", timeout=10_000)
    idle(page)
    page.locator("#home_mode input[value=audit]").check(force=True)
    page.wait_for_selector("#audit_compare", state="attached", timeout=60_000)
    idle(page)
    page.wait_for_function("() => Array.from(document.querySelectorAll('#fb_col option')).some(o => o.value === 'identity')", timeout=60_000)
    page.locator("#fb_col").select_option("identity")
    idle(page)
    page.wait_for_function("() => Array.from(document.querySelectorAll('#fb_op option')).some(o => o.value === 'lt')", timeout=30_000)
    page.locator("#fb_op").select_option("lt")
    idle(page)
    page.wait_for_selector("#fb_value", timeout=30_000)
    page.locator("#fb_value").fill("90")
    page.wait_for_timeout(300)
    page.locator("#filter_add_row").click()
    idle(page)
    page.locator("#step_try").click()
    idle(page, 180_000)
    page.wait_for_selector(".spv-trial-panel", timeout=60_000)
    box = page.locator("input[id^='trial_reason_']")
    box.fill(REASON)
    box.press("Tab")
    idle(page)
    page.locator("button[id^='place_add_']").first.click()
    idle(page, 120_000)
    page.wait_for_selector("#shiny-notification-panel:has-text('Step added to the audit pipeline')", timeout=30_000)


def returning_visit(url: str) -> str:
    """A later visit: the page lists the earlier session with its audit step; continue it, the plots appear. Returns the text of the session card."""
    from playwright.sync_api import sync_playwright
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        try:
            page = browser.new_page(viewport={"width": 1500, "height": 1000})
            choose_recipe(page, url)
            page.wait_for_selector("text=Sessions of this template", timeout=120_000)
            idle(page)
            card = page.locator("body").inner_text()
            if "Audit steps: 1" not in card:
                raise SmokeError("The session of the first run is not listed with its audit step ('Audit steps: 1'):\n" + card[:1200])
            page.get_by_text("Continue this session").first.click()
            page.wait_for_selector("#shown_band_ui", timeout=240_000)         # a session with audit steps opens in Audit mode: no group tabs, the band says what was restored
            idle(page)
            band = page.locator("#shown_band_ui").inner_text()
            if "Restored session: 1 audit step is applied" not in band:
                raise SmokeError("The continued session did not come back with its audit step; the band says:\n" + band[:600])
            if page.locator(".shiny-output-error").count():
                raise SmokeError("An output of the page shows an error: " + page.locator(".shiny-output-error").first.inner_text()[:300])
            return card
        finally:
            browser.close()


def check_files(app_folder: Path, audit: bool) -> str:
    """The session is on the host, in the mounted folder: its register and, with an audit step, its save."""
    sessions = sorted((app_folder / APP / "sessions").glob("s_*"))
    if not sessions:
        raise SmokeError(f"No session was written in {app_folder / APP / 'sessions'} (the mounted folder on this computer).")
    if audit and not list(sessions[0].glob("audits/*/audit_*.json")):
        raise SmokeError(f"The session {sessions[0].name} holds no save of the audit step (audits/*/audit_*.json).")
    return sessions[0].name


def check_banner(text: str, *needles: str) -> None:
    missing = [n for n in needles if n not in text]
    if missing:
        raise SmokeError(f"The start text of the container lacks {missing}:\n{tail(text, 20)}")


def check_not_root(engine: str) -> None:
    out = subprocess.run([engine, "exec", NAME, "sh", "-c", "id -u"], capture_output=True, text=True).stdout.strip()
    if out in ("", "0"):
        raise SmokeError(f"The container runs as user id '{out}' (root or unknown); it must not run as root.")


def one_run(engine: str, image: str, port: int, mounts: List[str], env: Optional[dict], label: str, timeout: float, read_only: bool = False, extra: Iterable[str] = ()) -> str:
    """Start, wait for the page and /docs, check the user; return the url. The caller stops the container."""
    run_container(engine, image, port, mounts, env, read_only, extra)
    url = f"http://127.0.0.1:{port}"
    wait_for_page(engine, url + "/", timeout)
    print(f"[{label}] page answers at {url}/")
    if get(url + "/docs/index.html") != 200:
        raise SmokeError("The documentation link target /docs/index.html does not answer 200.")
    print(f"[{label}] documentation answers at /docs/index.html")
    check_not_root(engine)
    return url


def parse_args(argv: Optional[Iterable[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--image", required=True, help="the image to test, for example sparmvet-demo:dev")
    parser.add_argument("--work", type=Path, required=True, help="a fresh folder for the host side of the mounts (must be empty or absent)")
    parser.add_argument("--engine", choices=("podman", "docker"), default=None, help="default: podman if found, else docker")
    parser.add_argument("--port", type=int, default=8765, help="the host port to publish on 127.0.0.1 (default: %(default)s)")
    parser.add_argument("--timeout", type=float, default=300, help="seconds to wait for the page (default: %(default)s)")
    parser.add_argument("--runs", default=None, help="which runs to make, for example 3,4 after a fix (run 2 needs run 1's session); default: 1,2,3,4 (1,2,3 with --read-only)")
    parser.add_argument("--read-only", action="store_true", help="run the image with a read-only file system and only /tmp writable (approximates Apptainer); run 4 (nothing mounted) is then not a default run, because the image cannot hold files")
    parser.add_argument("--skip-isolation", action="store_true", help="do not make the isolation run with the hostile configuration (only for a quick repeat of one run)")
    parser.add_argument("--no-browser-check", action="store_true", help="only request the page, the documentation and the files; do not open the recipe")
    return parser.parse_args(list(argv) if argv is not None else None)


class Setup:
    """What the four runs share: the engine, the image, the host folders and the way to mount them."""

    def __init__(self, args: argparse.Namespace):
        self.engine = engine_of(args.engine)
        self.image, self.port, self.timeout = args.image, args.port, args.timeout
        self.browser = not args.no_browser_check
        self.read_only = args.read_only
        self.work = args.work.resolve()
        label = selinux_label()
        self.label = label
        self.my_data, self.recipes, self.settings = self.work / "my_data", self.work / "recipes", self.work / "settings"
        self.other_data, self.other_recipes = self.work / "other_data", self.work / "other_recipes"
        self.mounts = [f"{self.my_data}:/sparmvet/my_data{label}", f"{self.recipes}:/sparmvet/recipes{label}"]
        self.decoys: dict = {}                 # made in run(), after the fresh-folder check

    def start(self, mounts: List[str], label: str, hostile: bool = False) -> str:
        return one_run(self.engine, self.image, self.port, mounts, None, label, self.timeout, self.read_only, hostile_mounts(self.decoys, self.label, user_site=not self.read_only) if hostile else ())

    def output(self) -> str:
        return logs(self.engine)


def run_1_mounted(c: Setup) -> None:
    url = c.start(c.mounts, "1 mounted", hostile=True)
    check_vendor_files(url)
    print("[1 mounted] Cytoscape and the other vendored scripts are served by the app")
    check_process_maps(c.engine)
    print("[1 mounted] the running app has loaded nothing from the hostile computer")
    check_banner(c.output(), "kept outside the container", "were missing in your recipes folder were added", "0.0.0.0:8000")
    if not (c.recipes / f"{RECIPE}.yaml").is_file():
        raise SmokeError(f"The empty recipes folder {c.recipes} was not filled with the demo recipes.")
    print("[1 mounted] the empty recipes folder was filled with the demo recipes")
    if c.browser:
        first_session_flow(url, True, c.work / "smoke_home.png", export=True)
        print("[1 mounted] the demo recipe opened on its example data, the Gallery opened, an audit step was added, the export holds a rendered report.html")
    print(f"[1 mounted] stopped in {stop_container(c.engine):.0f} s")
    if c.browser:
        print(f"[1 mounted] the session is on the host, in the mounted folder: {check_files(c.my_data, True)}")


def run_2_again(c: Setup) -> None:
    url = c.start(c.mounts, "2 again")
    check_banner(c.output(), "kept outside the container")
    if "were missing in your recipes folder were added" in c.output():
        raise SmokeError("The second start added demo files to a folder that already holds them.")
    if c.browser:
        returning_visit(url)
        print("[2 again] the earlier session is listed with its audit step and continues")
    stop_container(c.engine)


def run_3_settings(c: Setup) -> None:
    custom = c.settings / "sparmvet_settings.yaml"
    custom.write_text("deployment_type: filesystem\ndefault_app_features: release\nlisted_data_analysis_recipes:\n  - 1_test_data_ST22_dummy\n  - figshare_integration\nlocations:\n"
                      "  user_data: /sparmvet/other_data/\n  data_analysis_recipes: /sparmvet/other_recipes/\n  raw_data: example_data/\n  gallery: assets/gallery_data/\n", encoding="utf-8")
    moved = [f"{custom}:/sparmvet/settings/sparmvet_settings.yaml:ro" + (",Z" if c.label else ""), f"{c.other_data}:/sparmvet/other_data{c.label}", f"{c.other_recipes}:/sparmvet/other_recipes{c.label}"]
    url = c.start(moved, "3 settings")
    check_banner(c.output(), "your file, mounted at /sparmvet/settings/sparmvet_settings.yaml", "/sparmvet/other_data   (kept outside", "/sparmvet/other_recipes   (kept outside")
    if not (c.other_recipes / f"{RECIPE}.yaml").is_file():
        raise SmokeError("The other recipes folder of the mounted settings was not filled.")
    if c.browser:
        first_session_flow(url, False, c.work / "smoke_settings.png")
        print(f"[3 settings] the session was written in the folder the settings name: {check_files(c.other_data, False)}")
        if len(list((c.my_data / APP / "sessions").glob("s_*"))) > 1:
            raise SmokeError("The first folder holds more than the one session of run 1: the mounted settings did not move the data.")
    stop_container(c.engine)


def run_4_nothing_mounted(c: Setup) -> None:
    url = c.start([], "4 no mounts")
    check_banner(c.output(), "NOT mounted", "LOST when the container is removed")
    if c.browser:
        first_session_flow(url, False, c.work / "smoke_nomount.png")
        print("[4 no mounts] the demo recipe opened on the folders inside the container")
    stop_container(c.engine)


RUNS = {"1": run_1_mounted, "2": run_2_again, "3": run_3_settings, "4": run_4_nothing_mounted}


def check_licence_files_in_image(engine: str, image: str) -> None:
    """D-1085, D-1086, D-1090: the image carries our licence and copyright, the credit of the example data, the licences of the third-party parts, the licence of its
    Python and the copyright files of its Debian packages (read in a throw-away container, nothing mounted)."""
    script = ("set -e; cd /sparmvet/app; test -s LICENSE; grep -q 'Norwegian Veterinary Institute' NOTICE; test -s DATA_SOURCES.md; test -s THIRD_PARTY_LICENSES/README.md; "
              "ls THIRD_PARTY_LICENSES/python-packages/linux | head -1 | grep -q .; test -s THIRD_PARTY_LICENSES/texts/pandoc-3.6.3-COPYING-GPL-2.0.txt; "
              "test -s app/src/www/vendor/licenses/dagre-0.8.5-LICENSE-MIT.txt; test -s /usr/local/lib/python3.14/LICENSE.txt; ls /usr/share/doc/*/copyright | head -3 | grep -q .; echo LICENCES-OK")
    out = subprocess.run([engine, "run", "--rm", "--entrypoint", "sh", image, "-c", script], capture_output=True, text=True)
    if "LICENCES-OK" not in out.stdout:
        raise SmokeError(f"The image lacks licence files (LICENSE, NOTICE, DATA_SOURCES.md, THIRD_PARTY_LICENSES, the Python licence or the Debian copyright files): {out.stdout[-300:]}{out.stderr[-300:]}")
    labels = subprocess.run([engine, "inspect", "--format", "{{json .Config.Labels}}", image], capture_output=True, text=True).stdout
    for needle in ("org.opencontainers.image.licenses", "Apache-2.0", "org.opencontainers.image.vendor", "Norwegian Veterinary Institute", "org.opencontainers.image.documentation"):
        if needle not in labels:
            raise SmokeError(f"The image labels lack {needle}: {labels[:300]}")
    print("licence files and labels are in the image")


def run(args: argparse.Namespace) -> None:
    c = Setup(args)
    if c.work.exists() and any(c.work.iterdir()):
        raise SmokeError(f"{c.work} is not empty: the smoke test starts from a fresh folder.")
    for folder in (c.my_data, c.recipes, c.settings, c.other_data, c.other_recipes):
        folder.mkdir(parents=True)
    c.decoys = make_decoys(c.work / "_hostile_computer")
    c.decoys["fake"] = make_decoy_quarto(c.work / "_hostile_computer")
    check_licence_files_in_image(c.engine, args.image)
    if not args.skip_isolation:
        isolation_run(c, c.decoys)
    wanted = [part.strip() for part in (args.runs or ("1,2,3" if args.read_only else "1,2,3,4")).split(",")]
    unknown = [w for w in wanted if w not in RUNS]
    if unknown:
        raise SmokeError(f"--runs names {unknown}; the runs are 1, 2, 3, 4.")
    subprocess.run([c.engine, "rm", "-f", NAME], capture_output=True)
    try:
        for number in wanted:
            RUNS[number](c)
    finally:
        subprocess.run([c.engine, "rm", "-f", NAME], capture_output=True)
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
