"""Put the pinned Quarto into a release folder and on the PATH of the app (D-1082).

Quarto renders the report of an export (report.html). The release ships ONE Quarto, the version and the SHA-256 of
release/quarto.toml, in the folder `quarto/` of the release:
  - the build (assets/scripts/build_portable_release.py) puts it there for the full zip and the container image;
  - the uv way fetches it at its first start (`launch.py --fetch-quarto`, like uv fetches Python and the libraries), and checks the same hash.
At every start launch.py puts `quarto/bin` first on the PATH of the app, so that the app finds this Quarto and never one of the computer.

Nothing here is a guess: a file that does not match its hash is removed and the error says so in plain words.
"""
from __future__ import annotations

import hashlib
import os
import shutil
import sys
import tarfile
import tomllib
import urllib.request
import zipfile
from pathlib import Path
from typing import Callable, Optional

HERE = Path(__file__).resolve().parent
PIN_NAME = "quarto.toml"
FOLDER = "quarto"


class QuartoError(Exception):
    """A plain-words reason Quarto could not be put in place."""


def platform_name(platform: Optional[str] = None) -> str:
    """`windows` or `linux` (the platforms of the release)."""
    name = platform or ("windows" if sys.platform == "win32" else "linux")
    if name not in ("windows", "linux"):
        raise QuartoError(f"No Quarto is pinned for '{name}' (the release is built for windows and linux).")
    return name


def load_pin(path: Path) -> dict:
    with open(path, "rb") as handle:
        return tomllib.load(handle)


def archive_for(pin: dict, platform: str) -> dict:
    """{file, sha256, url} of the Quarto archive for `platform`."""
    entry = pin.get(platform)
    if not entry or not entry.get("file") or not entry.get("sha256"):
        raise QuartoError(f"{PIN_NAME} pins no Quarto archive and hash for {platform}.")
    return {"file": entry["file"], "sha256": entry["sha256"].lower(), "url": pin["url"].format(version=pin["version"], file=entry["file"])}


def sha256_of(path: Path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def verify(archive: Path, expected: str) -> None:
    """Stop, in plain words, when the file is not the pinned one; the bad file is removed so that it is never reused."""
    actual = sha256_of(archive)
    if actual != expected.lower():
        archive.unlink(missing_ok=True)
        raise QuartoError(f"The downloaded Quarto ({archive.name}) does not match the SHA-256 pinned in {PIN_NAME} (expected {expected}, got {actual}). "
                          "The file was removed and nothing was installed. Run again; if it repeats, do not use this download.")


def _http_get_to(url: str, target: Path) -> None:
    request = urllib.request.Request(url, headers={"User-Agent": "sparmvet-viz-release"})
    part = target.with_suffix(target.suffix + ".part")
    with urllib.request.urlopen(request, timeout=300) as response, open(part, "wb") as out:      # noqa: S310 - https URL
        shutil.copyfileobj(response, out)
    part.replace(target)


def fetch_archive(pin: dict, platform: str, cache: Path, download: Callable[[str, Path], None] = _http_get_to) -> Path:
    """The verified archive in `cache` (downloaded when it is not there; a cached file is checked too)."""
    entry = archive_for(pin, platform)
    cache.mkdir(parents=True, exist_ok=True)
    archive = cache / entry["file"]
    if not archive.exists():
        try:
            download(entry["url"], archive)
        except OSError as error:
            raise QuartoError(f"Quarto could not be downloaded from {entry['url']} ({error}). Check the internet connection and try again.") from error
    verify(archive, entry["sha256"])
    return archive


def unpack(archive: Path, dest: Path) -> None:
    """Unpack so that dest/bin/quarto (quarto.exe on Windows) exists; the one top folder of the tar (`quarto-<version>/`) is not kept."""
    work = dest.parent / f"_{dest.name}_unpack"
    shutil.rmtree(work, ignore_errors=True)
    work.mkdir(parents=True)
    try:
        if archive.name.endswith(".zip"):
            with zipfile.ZipFile(archive) as bundle:
                bundle.extractall(work)
        else:
            with tarfile.open(archive) as bundle:
                bundle.extractall(work, filter="data")
        entries = [p for p in work.iterdir()]
        root = entries[0] if len(entries) == 1 and entries[0].is_dir() and not (work / "bin").exists() else work
        shutil.rmtree(dest, ignore_errors=True)
        shutil.move(str(root), str(dest))
    finally:
        shutil.rmtree(work, ignore_errors=True)
    if quarto_program(dest.parent, dest.name) is None:
        raise QuartoError(f"{archive.name} holds no bin/quarto program; nothing was installed.")


def write_record(root: Path, pin: dict, platform: str) -> Path:
    """quarto/ARCHIVE.txt: exactly which archive this Quarto is (for the licence audit and for a person who asks). The licences of Quarto and of what it bundles
    (Pandoc GPL-2.0-or-later, Deno, Dart Sass, esbuild, Typst) stay where the archive has them: quarto/share/COPYING.md and quarto/share/COPYRIGHT; nothing is removed or changed."""
    entry = archive_for(pin, platform)
    record = root / FOLDER / "ARCHIVE.txt"
    record.write_text("\n".join([
        f"Quarto {pin['version']} for {platform}, the unmodified official archive:",
        f"file:   {entry['file']}",
        f"url:    {entry['url']}",
        f"sha256: {entry['sha256']}",
        "licences: share/COPYING.md and share/COPYRIGHT in this folder (Quarto is MIT licensed; Pandoc is GPL-2.0-or-later, Deno, Dart Sass and esbuild are MIT, Typst is Apache-2.0; see THIRD_PARTY_LICENSES/ of the release).",
        "source: https://github.com/quarto-dev/quarto-cli (the release tag v" + pin["version"] + ")",
        ""]), encoding="utf-8")
    return record


def describe(pin: dict, platform: str) -> str:
    """One line for VERSION.txt: the version, the archive and its hash."""
    entry = archive_for(pin, platform)
    return f"{pin['version']} ({entry['file']}, sha256 {entry['sha256']})"


def quarto_program(root: Path, folder: str = FOLDER) -> Optional[Path]:
    """The Quarto program inside `root/quarto`, or None."""
    for name in ("quarto.exe", "quarto"):
        candidate = root / folder / "bin" / name
        if candidate.is_file():
            return candidate
    return None


def install(root: Path, platform: Optional[str] = None, cache: Optional[Path] = None, pin_file: Optional[Path] = None) -> Path:
    """Fetch (or reuse the cached archive), verify and unpack the pinned Quarto as `root/quarto`; returns its program."""
    platform = platform_name(platform)
    pin = load_pin(pin_file or (root / PIN_NAME if (root / PIN_NAME).is_file() else HERE / PIN_NAME))
    archive = fetch_archive(pin, platform, cache or (root / f"_{FOLDER}_download"))
    unpack(archive, root / FOLDER)
    write_record(root, pin, platform)
    if cache is None:
        shutil.rmtree(root / f"_{FOLDER}_download", ignore_errors=True)
    found = quarto_program(root)
    assert found is not None
    return found


def put_on_path(root: Path, env: Optional[dict] = None) -> Optional[Path]:
    """Put `root/quarto/bin` first on the PATH of `env` (default: this process), so that the app runs this Quarto. Returns the program, or None when it is not there."""
    env = os.environ if env is None else env
    program = quarto_program(root)
    if program is None:
        return None
    env["PATH"] = str(program.parent) + os.pathsep + env.get("PATH", "")
    return program


def prepare(root: Path, fetch: bool = False, platform: Optional[str] = None) -> Optional[str]:
    """What launch.py does at every start: put the shipped Quarto on the PATH; with `fetch` (the uv way) install it first when it is not there.
    Returns None when Quarto is in place, else ONE plain line for the start text (the app still starts: the export then holds report.qmd and says so)."""
    if quarto_program(root) is None and fetch:
        print("The first start downloads Quarto (it renders the report of an export) and checks its hash; this needs the internet and takes a minute.", flush=True)
        try:
            install(root, platform)
        except QuartoError as error:
            return f"Quarto is not installed: {error}"
    if put_on_path(root) is None:
        return ("Quarto is not in this folder, so an export cannot render its report (report.html): it holds the source report.qmd instead. "
                "A release folder always ships it; this one was changed or built without it.")
    return None
