"""Start SPARMVET-VIZ from the folder this file is in (the portable release and the uv way).

Run by start.bat / start.sh (the release's own Python) or by start-uv.bat / start-uv.sh (`uv run`). It moves into its own
folder, puts the app and its libraries on the import path, tells the app which settings file to use, finds a free port,
prints in plain words where the app is and where the files are, and starts the app on this computer only (127.0.0.1).
The container image starts it through container_start.py, which calls main() here with --host 0.0.0.0 (the address inside the container) and its own banner.

Isolation (D-1081): the app runs only with the Python and the libraries of this release. The start scripts run Python with -I (no user site-packages, no
PYTHONPATH, no PYTHONHOME of the computer); this file adds the release's own folders first and never appends a PYTHONPATH it inherited, and the programs the app starts
get PYTHONNOUSERSITE=1. Quarto (the export's report) is the one in the folder quarto/ of the release, put first on the PATH (release/quarto_install.py); the LaTeX that makes the PDF of
that report is the one in the folder tinytex/, first on the PATH too, with the TeX variables of the computer taken away (release/tinytex_install.py, D-1091); the headless browser that
Quarto draws the report's diagram with (PDF and Word) is the one in the folder chromium/, given to Quarto through QUARTO_CHROMIUM, never a Chrome or Edge of the computer (release/chromium_install.py, D-1106).
The browser window is opened by this file once the app answers (open_browser_when_ready): Shiny's own opening waits for a log line that the quiet log level hides.

Run `python launch.py --help` for the options. No option is needed for a normal start.
"""
from __future__ import annotations

import argparse
import os
import socket
import sys
import threading
import time
import webbrowser
from pathlib import Path
from typing import Callable, Iterable, List, Optional

HERE = Path(__file__).resolve().parent
HOST = "127.0.0.1"          # this computer only: nobody else on the network can reach the app
FIRST_PORT = 8000
SETTINGS_NAME = "sparmvet_settings.yaml"


def python_path_entries(root: Path) -> List[Path]:
    """The folders the app imports from: the root (the `app` package) and the `src` folder of each shipped library."""
    return [root, *sorted((root / "libs").glob("*/src"))]


def free_port(first: int = FIRST_PORT, host: str = HOST, tries: int = 50) -> int:
    """The first port from `first` on that nobody listens on, or a plain error after `tries` ports."""
    for port in range(first, first + tries):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as probe:
            probe.settimeout(0.5)
            if probe.connect_ex((host, port)) != 0:
                return port
    raise SystemExit(f"No free port between {first} and {first + tries - 1}. Close other programs that use them and try again.")


def read_locations(settings_file: Path, root: Path) -> dict:
    """The folders of the settings file as full paths (`~` is the home folder; a relative path is relative to `root`, as the app reads it)."""
    import yaml
    with open(settings_file, encoding="utf-8") as handle:
        locations = (yaml.safe_load(handle) or {}).get("locations") or {}
    return {key: (root / Path(os.path.expanduser(str(value)))).resolve() for key, value in locations.items()}


def check_writable(folder: Path, advice: Optional[str] = None) -> Optional[str]:
    """None when the app can write in `folder` (it is made when missing), else one plain line that says what to do (`advice` replaces the standard advice: the container has its own)."""
    try:
        folder.mkdir(parents=True, exist_ok=True)
        probe = folder / ".sparmvet_write_test"
        probe.write_text("x", encoding="utf-8")
        probe.unlink()
    except OSError as error:
        return (f"The app cannot write in {folder} ({error.strerror or error}). "
                + (advice or f"Choose another folder: open {SETTINGS_NAME} with a text editor, change user_data to a folder you can write in, and start the app again."))
    return None


def open_browser_when_ready(url: str, host: str, port: int, give_up: float = 600.0, notice_every: float = 20.0,
                            opener: Callable[[str], object] = webbrowser.open, probe: Optional[Callable[[str, int], bool]] = None,
                            say: Callable[..., None] = print, pause: Callable[[float], None] = time.sleep, clock: Callable[[], float] = time.monotonic) -> bool:
    """Wait until the app answers on host:port, then open `url` in the browser of the computer; True when the browser was asked to open.
    While it waits it says, every `notice_every` seconds, that the app is still starting (the window is otherwise silent and looks frozen). Run in a thread by main().
    Shiny can open the browser itself, but only when it sees the log line "Application startup complete.", which the quiet log level of this release hides: so it never did."""
    def answers(h: str, p: int) -> bool:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as test:
            test.settimeout(0.5)
            return test.connect_ex((h, p)) == 0
    probe = probe or answers
    started = last = clock()
    while not probe(host, port):
        now = clock()
        if now - started > give_up:
            say("The app did not answer in time, so the browser was not opened. Open this address yourself when the app is ready: " + url, flush=True)
            return False
        if now - last >= notice_every:
            say("  ... still starting, please wait.", flush=True)
            last = now
        pause(0.5)
    try:
        opened = bool(opener(url))
    except Exception:                                    # a computer with no browser to open must not stop the app
        opened = False
    if not opened:
        say("The browser could not be opened by itself. Open this address in your browser: " + url, flush=True)
    return opened


def banner(port: int, locations: dict) -> str:
    """The text the user reads in the window: the address, how to stop, where the files are."""
    return "\n".join([
        "",
        "SPARMVET-VIZ is starting. The app is starting and may take up to two minutes the first time; later starts are faster.",
        f"  Address:   http://{HOST}:{port}   (the browser opens by itself; if it does not, type this address in your browser)",
        "  This works on this computer only.",
        "  Leave this window open while you use the app. Close this window, or press Ctrl+C, to stop the app.",
        "",
        f"  Your recipes:                  {locations.get('data_analysis_recipes', '?')}",
        f"  Your data, sessions, exports:  {locations.get('user_data', '?')}",
        f"  To keep them elsewhere, edit {SETTINGS_NAME} in {HERE}",
        "",
    ])


def parse_args(argv: Optional[Iterable[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--settings", default=str(HERE / SETTINGS_NAME), help="the settings (deployment) file; default: %(default)s")
    parser.add_argument("--host", default=HOST, help="the address to listen on; default: %(default)s (this computer only). 0.0.0.0 is for a container, whose published port the user restricts")
    parser.add_argument("--port", type=int, default=0, help="the port; default: the first free one from %d" % FIRST_PORT)
    parser.add_argument("--no-browser", action="store_true", help="do not open the browser")
    parser.add_argument("--fetch-quarto", action="store_true", help="download the pinned Quarto into this folder when it is not there (the uv way does this at its first start; needs the internet once)")
    parser.add_argument("--fetch-tinytex", action="store_true", help="download the pinned LaTeX (TinyTeX and its TeX packages) into this folder when it is not there (the uv way does this at its first start; needs the internet once)")
    parser.add_argument("--fetch-chromium", action="store_true", help="download the pinned headless browser (the diagram of the PDF and Word reports) into this folder when it is not there (the uv way does this at its first start; needs the internet once)")
    parser.add_argument("--isolation-report", action="store_true", help="print the import path and the file every library is loaded from (one line, ISOLATION_REPORT and JSON), then stop; the smoke tests read it")
    parser.add_argument("--check", action="store_true", help="check the settings and the folders, print the banner, and stop without starting the app")
    return parser.parse_args(list(argv) if argv is not None else None)


def main(argv: Optional[Iterable[str]] = None, banner_text: Optional[Callable[[int, dict], str]] = None) -> int:
    """Start the app. `banner_text(port, locations)` writes the start text instead of the standard one (the container does)."""
    args = parse_args(argv)
    os.chdir(HERE)                                   # the settings give folders relative to this folder
    entries = [str(p) for p in python_path_entries(HERE)]
    sys.path[:0] = entries
    # Only the release's own folders: a PYTHONPATH of the computer is never added (D-1081). The programs the app starts get the same folders and no user site.
    os.environ["PYTHONPATH"] = os.pathsep.join(entries)
    os.environ["PYTHONNOUSERSITE"] = "1"
    import quarto_install                            # next to this file; found because HERE is first on the path above, also when Python runs with -I
    quarto_warning = quarto_install.prepare(HERE, fetch=args.fetch_quarto)
    import tinytex_install                           # the same: next to this file
    tinytex_warning = tinytex_install.prepare(HERE, fetch=args.fetch_tinytex)
    import chromium_install                          # the same: next to this file
    chromium_warning = chromium_install.prepare(HERE, fetch=args.fetch_chromium)
    if args.isolation_report:
        import isolation_report
        print(isolation_report.line(), flush=True)
        return 0
    settings = Path(args.settings).resolve()
    if not settings.is_file():
        print(f"The settings file {settings} is not there. Put it back next to launch.py (it is in the release folder).")
        return 2
    os.environ["SPARMVET_DEPLOYMENT"] = str(settings)
    locations = read_locations(settings, HERE)
    problem = None if "user_data" in locations else f"{settings.name} has no user_data folder."
    for key in ("user_data", "data_analysis_recipes"):       # the recipes folder is written too when it is inside the release folder
        folder = locations.get(key)
        if problem is None and folder is not None and (key == "user_data" or HERE in folder.parents or folder == HERE):
            problem = check_writable(folder)
    if problem:
        print(problem)
        return 2
    port = args.port or free_port()
    print((banner_text or banner)(port, locations), flush=True)
    for warning in (quarto_warning, tinytex_warning, chromium_warning):
        if warning:
            print("  WARNING: " + warning + "\n", flush=True)
    if args.check:
        return 0
    from shiny import run_app
    if not args.no_browser:
        address = f"http://{args.host if args.host not in ('0.0.0.0', '') else HOST}:{port}"
        threading.Thread(target=open_browser_when_ready, args=(address, HOST if args.host in ("0.0.0.0", "") else args.host, port), daemon=True).start()
    run_app("app.src.main:app", host=args.host, port=port, app_dir=str(HERE), launch_browser=False, dev_mode=False, log_level="warning")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
