"""Put the pinned headless Chromium into a release folder and tell Quarto to use it (D-1106).

Quarto draws the mermaid diagram of the report section "Data Lineage" with a Chromium when it renders the PDF and the Word form of an export's report. Left to itself it
looks for a Chrome or Edge of the computer (or one it downloaded earlier, an old one): then the report would depend on what the computer has, and on a computer without one the export fails.
So every build ships ONE headless Chromium, the version and the hashes of release/chromium.toml, in the folder `chromium/` of the release:
  - the build (assets/scripts/build_portable_release.py) puts it there for the full zip and the container image;
  - the uv way fetches it at its first start (`launch.py --fetch-chromium`, like Quarto, TinyTeX, uv's Python and the libraries), and checks the same hashes.
At every start launch.py sets QUARTO_CHROMIUM to that program (Quarto reads it before it looks anywhere else) and the app tells Quarto nothing else: a Chrome or Edge of the computer is never run.

Nothing here is a guess: a file that does not match its hash is removed and the error says so in plain words.
"""
from __future__ import annotations

import hashlib
import os
import shutil
import stat
import subprocess
import tempfile
import zipfile
from pathlib import Path
from typing import Callable, List, Optional

import quarto_install            # next to this file (launch.py and the build put the folder on the import path); the download and hash helpers are the same

HERE = Path(__file__).resolve().parent
PIN_NAME = "chromium.toml"
FOLDER = "chromium"
ENVIRONMENT_MARK = "SPARMVET_CHROMIUM"       # set by put_on_path(): the program of this release (the isolation report and the smoke tests read it)
QUARTO_VARIABLE = "QUARTO_CHROMIUM"          # the variable Quarto reads before it looks for any browser (quarto.js, findChrome)
LICENCE_FILE = "LICENSE.headless_shell"      # the licences of Chromium and of the libraries inside it, in the archive


class ChromiumError(Exception):
    """A plain-words reason the browser could not be put in place."""


def platform_name(platform: Optional[str] = None) -> str:
    try:
        return quarto_install.platform_name(platform)
    except quarto_install.QuartoError as error:
        raise ChromiumError(str(error).replace("Quarto", "The headless browser")) from error


def load_pin(path: Path) -> dict:
    return quarto_install.load_pin(path)


def archive_for(pin: dict, platform: str) -> dict:
    """{file, sha256, md5, url, top, program} of the Chromium archive for `platform`."""
    entry = pin.get(platform)
    if not entry or not all(entry.get(key) for key in ("file", "sha256", "md5", "dir", "top", "program")):
        raise ChromiumError(f"{PIN_NAME} pins no Chromium archive (file, dir, top, program, sha256, md5) for {platform}.")
    return {"file": entry["file"], "sha256": entry["sha256"].lower(), "md5": entry["md5"].lower(), "top": entry["top"], "program": entry["program"],
            "url": pin["url"].format(version=pin["version"], dir=entry["dir"], file=entry["file"])}


def md5_of(path: Path) -> str:
    digest = hashlib.md5(usedforsecurity=False)      # the hash that Google publishes for the file; a second check next to the SHA-256, never the only one
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def verify(archive: Path, entry: dict) -> None:
    """Stop, in plain words, when the file is not the pinned one; the bad file is removed so that it is never reused."""
    sha256, md5 = quarto_install.sha256_of(archive), md5_of(archive)
    if sha256 != entry["sha256"] or md5 != entry["md5"]:
        archive.unlink(missing_ok=True)
        raise ChromiumError(f"The downloaded headless browser ({archive.name}) does not match the hashes pinned in {PIN_NAME} (SHA-256 expected {entry['sha256']}, got {sha256}; "
                            f"MD5 expected {entry['md5']}, got {md5}). The file was removed and nothing was installed. Run again; if it repeats, do not use this download.")


def fetch_archive(pin: dict, platform: str, cache: Path, download: Callable[[str, Path], None] = quarto_install._http_get_to) -> Path:
    """The verified archive in `cache` (downloaded when it is not there; a cached file is checked too)."""
    entry = archive_for(pin, platform)
    cache.mkdir(parents=True, exist_ok=True)
    archive = cache / entry["file"]
    if not archive.exists():
        try:
            download(entry["url"], archive)
        except OSError as error:
            raise ChromiumError(f"The headless browser could not be downloaded from {entry['url']} ({error}). Check the internet connection and try again.") from error
    verify(archive, entry)
    return archive


def browser_program(root: Path, folder: str = FOLDER) -> Optional[Path]:
    """The browser program inside `root/chromium`, or None."""
    for name in ("chrome-headless-shell.exe", "chrome-headless-shell"):
        candidate = root / folder / name
        if candidate.is_file():
            return candidate
    return None


def unpack(archive: Path, dest: Path, entry: dict) -> None:
    """Unpack so that dest/<program> exists (the one top folder of the zip is not kept) and the program can be run (a zip does not keep the execute bit)."""
    work = dest.parent / f"_{dest.name}_unpack"
    shutil.rmtree(work, ignore_errors=True)
    work.mkdir(parents=True)
    try:
        with zipfile.ZipFile(archive) as bundle:
            for name in bundle.namelist():
                if name.startswith("/") or ".." in Path(name).parts:
                    raise ChromiumError(f"{archive.name} holds an unsafe path ({name}); nothing was installed.")
            bundle.extractall(work)
        root = work / entry["top"]
        if not (root / entry["program"]).is_file():
            raise ChromiumError(f"{archive.name} holds no {entry['top']}/{entry['program']}: it is not the archive that {PIN_NAME} describes; nothing was installed.")
        shutil.rmtree(dest, ignore_errors=True)
        shutil.move(str(root), str(dest))
    finally:
        shutil.rmtree(work, ignore_errors=True)
    program = dest / entry["program"]
    program.chmod(program.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)


def write_record(root: Path, pin: dict, platform: str) -> Path:
    """chromium/ARCHIVE.txt: exactly which archive this browser is (for the licence audit and for a person who asks). The unmodified official archive; LICENSE.headless_shell stays in the folder."""
    entry = archive_for(pin, platform)
    record = root / FOLDER / "ARCHIVE.txt"
    record.write_text("\n".join([
        f"Chrome for Testing: chrome-headless-shell {pin['version']} ({pin['channel']} channel, {pin['date']}) for {platform}, the unmodified official archive:",
        f"file:   {entry['file']}",
        f"url:    {entry['url']}",
        f"sha256: {entry['sha256']}",
        f"md5:    {entry['md5']} (the hash Google publishes for this file)",
        f"licences: {LICENCE_FILE} in this folder (Chromium is BSD-3-Clause; the file lists the licences of the more than 100 libraries inside it) and THIRD_PARTY_LICENSES/chromium/ of the release.",
        "source: " + pin["source"].format(version=pin["version"]) + " (the Chromium source tag of this version; the program is Google's unmodified build)",
        ""]), encoding="utf-8")
    return record


def describe(pin: dict, platform: str) -> str:
    """One line for VERSION.txt: the version, the archive and its hash."""
    entry = archive_for(pin, platform)
    return f"chrome-headless-shell {pin['version']} ({entry['file']}, sha256 {entry['sha256']})"


def install(root: Path, platform: Optional[str] = None, cache: Optional[Path] = None, pin_file: Optional[Path] = None,
            download: Callable[[str, Path], None] = quarto_install._http_get_to) -> Path:
    """Fetch (or reuse the cached archive), verify and unpack the pinned browser as `root/chromium`; returns its program."""
    platform = platform_name(platform)
    pin = load_pin(pin_file or (root / PIN_NAME if (root / PIN_NAME).is_file() else HERE / PIN_NAME))
    cache = cache or (root / f"_{FOLDER}_download")
    archive = fetch_archive(pin, platform, cache, download)
    unpack(archive, root / FOLDER, archive_for(pin, platform))
    write_record(root, pin, platform)
    if cache == root / f"_{FOLDER}_download":
        shutil.rmtree(cache, ignore_errors=True)
    found = browser_program(root)
    assert found is not None
    return found


def quarto_data_folder(env: dict) -> Path:
    """Where Quarto keeps its data on Linux: XDG_DATA_HOME, else ~/.local/share, then `quarto/chromium` (it makes that folder before it looks at QUARTO_CHROMIUM: quarto.js, getBrowserExecutablePath)."""
    base = env.get("XDG_DATA_HOME") or str(Path(env.get("HOME") or os.path.expanduser("~")) / ".local" / "share")
    return Path(base) / "quarto" / "chromium"


def make_quarto_data_folder_writable(env: dict) -> Optional[Path]:
    """Linux: Quarto makes `<data home>/quarto/chromium` even when QUARTO_CHROMIUM names a browser, and stops with "Read-only file system" when it cannot (a read-only image, a home that is
    mounted read-only, a computer that gives the app no home). Probe it; when it cannot be made, point XDG_DATA_HOME at a folder of the temporary files that can. Returns that folder, or None
    when nothing was needed (or on Windows, where Quarto uses LOCALAPPDATA, which the user can always write)."""
    if os.name == "nt":
        return None
    try:
        quarto_data_folder(env).mkdir(parents=True, exist_ok=True)
        return None
    except OSError:
        user = env.get("USER") or (str(os.getuid()) if hasattr(os, "getuid") else "user")
        folder = Path(tempfile.gettempdir()) / f"sparmvet-xdg-{user}"
        folder.mkdir(parents=True, exist_ok=True)
        env["XDG_DATA_HOME"] = str(folder)
        return folder


def put_on_path(root: Path, env: Optional[dict] = None) -> Optional[Path]:
    """Tell Quarto to draw its diagrams with the browser of this release: QUARTO_CHROMIUM (the variable Quarto reads first) and SPARMVET_CHROMIUM (what the isolation
    report shows). Returns the program, or None when it is not there (then nothing is set and a variable inherited from the computer is removed, so that it is never used)."""
    env = os.environ if env is None else env
    program = browser_program(root)
    if program is None:
        env.pop(QUARTO_VARIABLE, None)
        env.pop(ENVIRONMENT_MARK, None)
        return None
    env[QUARTO_VARIABLE] = str(program)
    env[ENVIRONMENT_MARK] = str(program)
    make_quarto_data_folder_writable(env)
    return program


def library_problems(program: Path, run: Callable = subprocess.run) -> List[str]:
    """Linux: the system libraries that the browser program needs and the computer lacks (read with `ldd`; the names, in order). Empty on Windows, when `ldd` is missing or when nothing is lacking."""
    if os.name == "nt" or shutil.which("ldd") is None:
        return []
    try:
        result = run(["ldd", str(program)], capture_output=True, text=True, timeout=60)
    except (OSError, subprocess.SubprocessError):
        return []
    return [line.split("=>")[0].strip() for line in (result.stdout or "").splitlines() if "not found" in line]


def prepare(root: Path, fetch: bool = False, platform: Optional[str] = None) -> Optional[str]:
    """What launch.py does at every start: set QUARTO_CHROMIUM to the shipped browser; with `fetch` (the uv way) install it first when it is not there.
    Returns None when the browser is in place and can start, else ONE plain line for the start text (the app still starts: the PDF and Word forms of the export's report then say they cannot be made)."""
    if browser_program(root) is None and fetch:
        print("The first start downloads a headless browser (it draws the diagram of the PDF and Word reports) and checks its hashes; this needs the internet and takes a minute or two.", flush=True)
        try:
            install(root, platform)
        except (ChromiumError, quarto_install.QuartoError) as error:
            return f"The headless browser is not installed: {error}"
    program = put_on_path(root)
    if program is None:
        return ("The headless browser is not in this folder, so the PDF and Word reports of an export cannot draw their Data Lineage diagram and cannot be made (the HTML form still can). "
                "A release folder always ships it; this one was changed or built without it.")
    lacking = library_problems(program)
    if lacking:
        return (f"The headless browser of this release cannot start here: this computer lacks {len(lacking)} system libraries ({', '.join(lacking[:6])}{', ...' if len(lacking) > 6 else ''}). "
                "The PDF and Word reports of an export cannot be made until they are installed (on Ubuntu and Debian: sudo apt install libnss3 libatk-bridge2.0-0 libgbm1 libxkbcommon0 libasound2 libxdamage1 libxrandr2 libxcomposite1 libcups2). "
                "The HTML form is not affected. The list is in the guide, docs/deployment/dependencies.qmd.")
    return None
