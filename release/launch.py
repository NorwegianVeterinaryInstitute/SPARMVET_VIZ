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
The folders (user data, recipes, Gallery), the address and the port can be set by environment variables (SPARMVET_USER_DATA, SPARMVET_RECIPES_DIR, SPARMVET_GALLERY_DIR,
SPARMVET_HOST, SPARMVET_PORT; utils/location_overrides.py, D-1096, D-1101): a variable wins over the settings file, an option of this start (`--host`, `--port`) wins over a variable, and the
start text says where each value came from. The recipes folder must be writable (D-1098): the start stops with a plain sentence when it is not.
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
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, Dict, Iterable, List, Optional, Tuple

HERE = Path(__file__).resolve().parent
HOST = "127.0.0.1"          # this computer only: nobody else on the network can reach the app
FIRST_PORT = 8000
SETTINGS_NAME = "sparmvet_settings.yaml"
CONSOLE_LOG_NAME = "console.log"
CONSOLE_PREVIOUS_NAME = "console.previous.log"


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


def read_settings(settings_file: Path) -> dict:
    """The settings file as a dict (an empty file is an empty dict)."""
    import yaml
    with open(settings_file, encoding="utf-8") as handle:
        return yaml.safe_load(handle) or {}


def full_path(value, root: Path) -> Path:
    """A folder of the settings or of a variable as a full path: `~` is the home folder, `${VAR}` a variable of the computer (an unset one is a plain error, never a folder called "${VAR}"), a relative path is relative to `root`, as the app reads it."""
    from utils.path_expansion import expand_path
    text, missing = expand_path(str(value))
    if missing:
        raise SystemExit(f"The folder {value} uses {', '.join(sorted(set(missing)))}, which is not set. Write the full path, or set the variable it names.")
    return (root / Path(text)).resolve()


def read_locations(settings_file: Path, root: Path) -> dict:
    """The folders of the settings file as full paths (see full_path)."""
    locations = read_settings(settings_file).get("locations") or {}
    return {key: full_path(value, root) for key, value in locations.items()}


@dataclass
class Startup:
    """What the start decided: the folders as full paths, the address and the port, and where each value came from (the start text prints it)."""
    locations: Dict[str, Path] = field(default_factory=dict)
    host: str = HOST
    host_from: str = "default"
    port: int = 0
    port_from: str = "default"
    applied: Optional[object] = None

    def origin_lines(self) -> List[str]:
        from utils import location_overrides
        return location_overrides.origin_lines(self.applied, self.host, self.host_from, self.port, self.port_from, final=self.locations) if self.applied else []


def resolve_startup(settings_file: Path, root: Path, args: argparse.Namespace, environ, defaults: Tuple[str, int] = (HOST, 0), settings_label: Optional[str] = None) -> Startup:
    """The folders after the environment variables, the address and the port (D-1096, D-1101); raises SystemExit with one plain sentence when a variable cannot be used.
    `defaults` is the (host, port) of this start when nothing is set (the container's are 0.0.0.0 and 8000); `settings_label` names the settings file in the start text."""
    from utils import location_overrides as lo
    settings = read_settings(settings_file)
    try:
        applied = lo.apply_to_locations(settings.get("locations") or {}, settings_label or f"settings file {settings_file}", environ, lo.read_locked(settings, str(settings_file)), base=root)
        host, host_from, port, port_from = lo.resolve_host_port(args.host, args.port, environ, *defaults)
    except lo.LocationOverrideError as error:
        raise SystemExit(str(error)) from None
    locations = {key: full_path(value, root) for key, value in applied.locations.items()}
    return Startup(locations, host, host_from, port, port_from, applied)


def settings_problem(settings_file: Path) -> Optional[str]:
    """One plain sentence when the settings file names a key that was removed or renamed (the app would refuse it at its start, after the window has told the person the app is starting); None when it is fine."""
    try:
        from app.modules.renamed_keys import renamed_deployment_key_errors
        errors = renamed_deployment_key_errors(read_settings(settings_file), str(settings_file))
    except Exception:                                    # a file that cannot be read has its own message; never stop the start for a check that failed itself
        return None
    return " ".join(f"{e.problem} {e.fix}" for e in errors) or None


def recipes_advice() -> str:
    """What to do when the recipes folder cannot be written (D-1098: the app needs to write there: an uploaded recipe is kept in it)."""
    return ("The recipes folder must be writable. Choose another folder: set the environment variable SPARMVET_RECIPES_DIR to a folder you can write in, or change data_analysis_recipes "
            f"in {SETTINGS_NAME}; or give the app the right to write in this one (a mounted folder must be writable by the user the app runs as).")


def check_exists(folder: Path, what: str, variable: str) -> Optional[str]:
    """None when the folder is there, else one plain line (the app would stop with a longer one, but only after the window said it is starting)."""
    if folder.is_dir():
        return None
    return f"The folder for {what} ({folder}) does not exist or is not a folder. Fix the path in {SETTINGS_NAME}, or set {variable} to a folder that exists."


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


def path_budget_problem(here: Path, locations: dict, windows: Optional[bool] = None) -> Optional[str]:
    """On Windows, one plain sentence when the folder this release is in, or the user data folder, is too deep for the longest path the app writes below it (utils.path_length; D-1115);
    None otherwise. The app then stops at the start instead of failing at the first click with "No such file or directory". `windows` is for the tests."""
    from utils import path_length
    advice = ("Move the whole SPARMVET-VIZ folder (the one that holds start.bat) to a shorter place, for example C:\\sparmvet, and start it from there. "
              "Or keep your data in a short place: open sparmvet_settings.yaml and set user_data to a folder such as C:/Users/<your name>/sparmvet_data/ . "
              "Nothing is lost: your sessions are in the folder my_data; move it along.")
    problem = path_length.folder_problem(here, path_length.APP_FOLDER_RELATIVE_BUDGET, "The folder this release is in", advice, windows=windows)
    if problem is None and locations.get("user_data") is not None:
        problem = path_length.folder_problem(locations["user_data"], path_length.USER_DATA_RELATIVE_BUDGET, "The folder for your data (user_data)", advice, windows=windows)
    return problem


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


def redirect_console(locations: dict, say: Callable[..., None] = print) -> Optional[Path]:
    """Send what the app PRINTS (its progress lines: `DEBUG: ...`, `[Orchestrator] ... is valid`, `Applied layer: ...`, the notes about columns) to a log file instead of the window, so that
    the start window shows only what a person needs: the start text, the warnings and the errors (D-1116). The errors and tracebacks of Python and of the web server go to the error stream, which stays
    in the window.

    The file is `<user data>/SPARMVET-VIZ_APP/logs/console.log`; the one of the run before is kept as `console.previous.log` (the log never grows without end). Returns its path, or None when it
    cannot be written (then the window keeps showing everything: a log that cannot be opened must never stop the app)."""
    folder = locations.get("user_data")
    if folder is None:
        return None
    try:
        logs = Path(folder) / "SPARMVET-VIZ_APP" / "logs"
        logs.mkdir(parents=True, exist_ok=True)
        log = logs / CONSOLE_LOG_NAME
        if log.is_file():
            os.replace(log, logs / CONSOLE_PREVIOUS_NAME)
        stream = open(log, "w", buffering=1, encoding="utf-8", errors="replace")
    except OSError:
        return None
    say(f"  What the app does while it runs (a progress line for each table and plot) is written to {log}; errors stay in this window.\n", flush=True)
    sys.stdout = stream
    return log


def banner(port: int, locations: dict, startup: Optional[Startup] = None) -> str:
    """The text the user reads in the window: the address, how to stop, where the files are and where each value came from."""
    host = startup.host if startup else HOST
    private = host in (HOST, "localhost", "::1")
    shown = host if host not in ("0.0.0.0", "") else HOST
    lines = [
        "",
        "SPARMVET-VIZ is starting. The app is starting and may take up to two minutes the first time; later starts are faster.",
        f"  Address:   http://{shown}:{port}   (the browser opens by itself; if it does not, type this address in your browser)",
        "  This works on this computer only." if private else f"  The app listens on {host}: other computers on the network can reach it (SPARMVET_HOST or --host asked for that).",
        "  Leave this window open while you use the app. Close this window, or press Ctrl+C, to stop the app.",
        "",
        f"  Your recipes:                  {locations.get('data_analysis_recipes', '?')}",
        f"  Your data, sessions, exports:  {locations.get('user_data', '?')}",
        f"  To keep them elsewhere, edit {SETTINGS_NAME} in {HERE}, or set the environment variables SPARMVET_USER_DATA and SPARMVET_RECIPES_DIR",
    ]
    if startup and startup.applied:
        lines += ["", "  Where each value came from:", *startup.origin_lines()]
    return "\n".join(lines + [""])


def parse_args(argv: Optional[Iterable[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--settings", default=str(HERE / SETTINGS_NAME), help="the settings (deployment) file; default: %(default)s")
    parser.add_argument("--host", default=None, help="the address to listen on; default: the environment variable SPARMVET_HOST, else %s (this computer only). 0.0.0.0 is for a container, whose published port the user restricts" % HOST)
    parser.add_argument("--port", type=int, default=None, help="the port; default: the environment variable SPARMVET_PORT, else the first free one from %d (0 asks for that too)" % FIRST_PORT)
    parser.add_argument("--no-browser", action="store_true", help="do not open the browser")
    parser.add_argument("--verbose-console", action="store_true", help="show every progress line the app prints in this window (default: they go to SPARMVET-VIZ_APP/logs/console.log in the user data folder; the container shows them too)")
    parser.add_argument("--fetch-quarto", action="store_true", help="download the pinned Quarto into this folder when it is not there (the uv way does this at its first start; needs the internet once)")
    parser.add_argument("--fetch-tinytex", action="store_true", help="download the pinned LaTeX (TinyTeX and its TeX packages) into this folder when it is not there (the uv way does this at its first start; needs the internet once)")
    parser.add_argument("--fetch-chromium", action="store_true", help="download the pinned headless browser (the diagram of the PDF and Word reports) into this folder when it is not there (the uv way does this at its first start; needs the internet once)")
    parser.add_argument("--isolation-report", action="store_true", help="print the import path and the file every library is loaded from (one line, ISOLATION_REPORT and JSON), then stop; the smoke tests read it")
    parser.add_argument("--check", action="store_true", help="check the settings and the folders, print the banner, and stop without starting the app")
    return parser.parse_args(list(argv) if argv is not None else None)


def main(argv: Optional[Iterable[str]] = None, banner_text: Optional[Callable[..., str]] = None, quiet_console: bool = True, defaults: Tuple[str, int] = (HOST, 0),
         settings_label: Optional[Callable[[Path], str]] = None, before_check: Optional[Callable[[Startup], Optional[str]]] = None) -> int:
    """Start the app. `banner_text(port, locations, startup)` writes the start text instead of the standard one (the container does). `quiet_console=False` keeps every line the app prints in the
    window (the container: its output is what `podman logs` shows). `defaults` is the (host, port) used when no option and no variable names one (the container's are 0.0.0.0 and 8000; port 0 is the
    first free one). `settings_label(file)` names the settings file in the start text. `before_check(startup)` runs after the folders are known and before they are checked (the container adds its
    demo recipes there); it returns a plain sentence to stop the start, or None."""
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
    old_key = settings_problem(settings)             # a removed key (raw_data, cache ...) is told here, in plain words, before the window says the app is starting
    if old_key:
        print(old_key)
        return 2
    try:
        startup = resolve_startup(settings, HERE, args, os.environ, defaults, settings_label(settings) if settings_label else None)
    except SystemExit as error:                      # a variable that cannot be used: one plain sentence
        print(error)
        return 2
    locations = startup.locations
    problem = None if "user_data" in locations else f"{settings.name} has no user_data folder (and SPARMVET_USER_DATA is not set)."
    if problem is None and before_check is not None:
        problem = before_check(startup)
    if problem is None:                              # D-1098: both are written (the recipes folder keeps an uploaded recipe), so both must be writable
        problem = check_writable(locations["user_data"])
    if problem is None and "data_analysis_recipes" in locations:
        problem = check_writable(locations["data_analysis_recipes"], recipes_advice())
    if problem is None and "gallery" in locations and startup.applied is not None and startup.applied.origins.get("gallery", "").startswith("environment variable"):
        problem = check_exists(locations["gallery"], "the Gallery examples", "SPARMVET_GALLERY_DIR")
    if problem:
        print(problem)
        return 2
    too_deep = path_budget_problem(HERE, locations)
    if too_deep:
        print(too_deep)
        return 2
    port = startup.port or free_port()
    if not startup.port:
        startup.port_from += f"; port 0 asked for the first free port from {FIRST_PORT}"
    startup.port = port
    print((banner_text or banner)(port, locations, startup), flush=True)
    for warning in (quarto_warning, tinytex_warning, chromium_warning):
        if warning:
            print("  WARNING: " + warning + "\n", flush=True)
    if args.check:
        return 0
    window = sys.stdout                              # the window: what the opening of the browser says ("still starting") must stay in it when the app's own lines go to the log
    if not args.verbose_console and quiet_console:
        redirect_console(locations)
    from shiny import run_app
    if not args.no_browser:
        address = f"http://{startup.host if startup.host not in ('0.0.0.0', '') else HOST}:{port}"
        threading.Thread(target=open_browser_when_ready, args=(address, HOST if startup.host in ("0.0.0.0", "") else startup.host, port),
                         kwargs={"say": lambda *text, **kw: print(*text, file=window, **kw)}, daemon=True).start()
    run_app("app.src.main:app", host=startup.host, port=port, app_dir=str(HERE), launch_browser=False, dev_mode=False, log_level="warning")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
