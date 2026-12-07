"""Build-time writer of THIRD_PARTY_LICENSES/ for every flavour of the portable release (D-1086).

Used only by assets/scripts/build_portable_release.py (the build); it is not shipped. It reads
  - the Python packages that ship (the lock of uv.lock, as an exported list `name==version ; marker`) and, for each platform, the packages as they are
    installed (a site-packages folder), and copies the licence and notice files that each package carries into
    THIRD_PARTY_LICENSES/python-packages/<platform>/<package>-<version>/;
  - the python-build-standalone licence files (python/licenses of its full archive) into python-runtime/<platform>/;
  - the licence files of the Quarto folder (as the archive has them);
  - release/third_party/components.toml, intro.md and texts/ (static, version-pinned texts);
and writes README.md (the index). A package of the lock with no licence file stops the build in plain words (never a silent gap).
Pure functions: no download here (the build script downloads and passes the paths).
"""
from __future__ import annotations

import re
import shutil
import tarfile
import tomllib
from email.parser import Parser
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

FOLDER = "THIRD_PARTY_LICENSES"
LICENCE_NAME = re.compile(r"^(licen[cs]e|copying|copyright|notice|authors|patents)([-_.].*)?$", re.IGNORECASE)


class ThirdPartyError(Exception):
    """A plain-words reason the licence files could not be written."""


def normalise(name: str) -> str:
    return re.sub(r"[-_.]+", "-", name).lower()


def locked_packages(requirements_text: str, platform: Optional[str] = None) -> List[Tuple[str, str]]:
    """[(name, version)] of an exported requirements list (`name==version ; marker`, continuation lines with hashes ignored). With `platform` ("linux" or "windows")
    a package whose marker names other platforms only (for example `sys_platform == 'win32'`) is left out."""
    found: List[Tuple[str, str]] = []
    for line in requirements_text.splitlines():
        match = re.match(r"^([A-Za-z0-9][A-Za-z0-9._-]*)==([^\s;]+)\s*(?:;\s*(.*?))?\s*\\?$", line)
        if not match:
            continue
        marker = match.group(3) or ""
        if platform and marker:
            named = {p for p, word in (("linux", "'linux'"), ("windows", "'win32'")) if word in marker}
            if named and platform not in named:
                continue
        found.append((match.group(1), match.group(2)))
    return sorted(set(found), key=lambda item: normalise(item[0]))


def _licence_summary(metadata: str) -> str:
    message = Parser().parsestr(metadata)
    expression = message.get("License-Expression")
    if expression:
        return expression.strip()
    classifiers = [c.split("::")[-1].strip() for c in message.get_all("Classifier", []) if c.startswith("License ::")]
    if classifiers:
        return " ; ".join(classifiers)
    text = (message.get("License") or "").strip()
    return text.splitlines()[0][:120] if text else "not stated in the package metadata (see its licence files)"


def licence_files(dist_info: Path) -> List[Path]:
    """The licence and notice files of one installed package: everything under dist-info/licenses/, and the files at the top of dist-info and (old style)
    in the package's `.libs` folder next to it that are named like a licence."""
    found: List[Path] = []
    licences = dist_info / "licenses"
    if licences.is_dir():
        found += sorted(p for p in licences.rglob("*") if p.is_file())
    for entry in sorted(dist_info.iterdir()):
        if entry.is_file() and LICENCE_NAME.match(entry.name):
            found.append(entry)
    return found


def harvest(site: Path, wanted: Sequence[Tuple[str, str]]) -> Dict[str, dict]:
    """For each wanted (name, version) installed in `site`: its licence summary and licence files. Keys are the normalised names; a package that is not installed is absent."""
    wanted_names = {normalise(n): (n, v) for n, v in wanted}
    result: Dict[str, dict] = {}
    for dist_info in sorted(site.glob("*.dist-info")):
        metadata_path = dist_info / "METADATA"
        if not metadata_path.is_file():
            continue
        text = metadata_path.read_text(encoding="utf-8", errors="replace")
        message = Parser().parsestr(text)
        name = message.get("Name") or ""
        key = normalise(name)
        if key not in wanted_names:
            continue
        result[key] = {"name": wanted_names[key][0], "version": message.get("Version") or wanted_names[key][1],
                       "licence": _licence_summary(text), "files": licence_files(dist_info), "dist_info": dist_info}
    return result


def missing_packages(wanted: Iterable[Tuple[str, str]], found: Dict[str, dict]) -> List[str]:
    """Names of the locked packages with no licence file found (not installed, or installed with no licence or notice file)."""
    return [f"{n}=={v}" for n, v in wanted if not found.get(normalise(n), {}).get("files")]


def write_packages(dest: Path, platform: str, found: Dict[str, dict]) -> List[Tuple[str, str, str, int]]:
    """Copy the licence files into dest/python-packages/<platform>/<name>-<version>/ (names relative to the licence folder of the package are kept). Returns (name, version, licence, files)."""
    rows: List[Tuple[str, str, str, int]] = []
    base = dest / "python-packages" / platform
    for key in sorted(found):
        entry = found[key]
        folder = base / f"{entry['name']}-{entry['version']}"
        dist_info: Path = entry["dist_info"]
        for source in entry["files"]:
            relative = source.relative_to(dist_info / "licenses") if (dist_info / "licenses") in source.parents else Path(source.name)
            target = folder / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, target)
        rows.append((entry["name"], entry["version"], entry["licence"], len(entry["files"])))
    return rows


def extract_pbs_licences(archive: Path, dest: Path) -> List[str]:
    """From the full archive of python-build-standalone (`...-full.tar.zst`) the files python/licenses/* and python/PYTHON.json into dest. Returns the licence file names.
    Reads the archive as a stream (no need to unpack the Python)."""
    dest.mkdir(parents=True, exist_ok=True)
    names: List[str] = []
    try:
        with tarfile.open(archive, "r:zst") as tar:
            for member in tar:
                if not member.isfile():
                    continue
                if member.name.startswith("python/licenses/"):
                    target = dest / Path(member.name).name
                elif member.name == "python/PYTHON.json":
                    target = dest / "PYTHON.json"
                else:
                    continue
                handle = tar.extractfile(member)
                if handle is None:
                    continue
                target.write_bytes(handle.read())
                if member.name.startswith("python/licenses/"):
                    names.append(target.name)
    except (tarfile.TarError, OSError, ValueError) as error:
        raise ThirdPartyError(f"The licence files of the Python build ({archive.name}) could not be read: {error}") from error
    if not names:
        raise ThirdPartyError(f"{archive.name} holds no python/licenses folder, so the licences of the Python runtime cannot be shipped.")
    return sorted(names)


QUARTO_LICENCE_FILES = ("share/COPYING.md", "share/COPYRIGHT", "bin/tools/x86_64/dart-sass/src/LICENSE", "bin/tools/aarch64/dart-sass/src/LICENSE", "ARCHIVE.txt")


def copy_quarto_licences(quarto_dir: Path, dest: Path) -> List[str]:
    """Copy the licence files that the Quarto folder carries (kept as they are; the whole folder also stays in the release) into dest/quarto/."""
    copied: List[str] = []
    for relative in QUARTO_LICENCE_FILES:
        source = quarto_dir / relative
        if source.is_file():
            target = dest / "quarto" / relative.replace("/", "__")
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, target)
            copied.append(target.name)
    for source in sorted(quarto_dir.rglob("*")):
        if source.is_file() and LICENCE_NAME.match(source.name) and source.suffix.lower() in ("", ".txt", ".md") and "node_modules" not in source.parts:
            relative = source.relative_to(quarto_dir).as_posix()
            if relative in QUARTO_LICENCE_FILES:
                continue
            target = dest / "quarto" / relative.replace("/", "__")
            shutil.copyfile(source, target)
            copied.append(target.name)
    if not copied:
        raise ThirdPartyError(f"The Quarto folder {quarto_dir} holds no licence file (share/COPYING.md is expected).")
    return copied


TEXLIVE_FILES = ("LICENSE.TL", "LICENSE.CTAN", "release-texlive.txt", "ARCHIVE.txt")


def write_texlive(dest: Path, tinytex_dir: Path, packages: Dict[str, dict], extras: Sequence[dict]) -> List[str]:
    """THIRD_PARTY_LICENSES/texlive/: the files of TeX Live that state its licences (LICENSE.TL, LICENSE.CTAN, release-texlive.txt) and our ARCHIVE.txt as the tree has them, and
    texlive-packages.txt, one line for each package of the tree: name, revision and the licence the TeX Live catalogue gives (the pinned licence for the packages we added;
    `see LICENSE.TL` for TeX Live's own infrastructure packages, which the catalogue does not give a licence for). A tree without LICENSE.TL stops the build."""
    folder = dest / "texlive"
    folder.mkdir(parents=True, exist_ok=True)
    copied: List[str] = []
    for name in TEXLIVE_FILES:
        source = tinytex_dir / name
        if source.is_file():
            shutil.copyfile(source, folder / name)
            copied.append(name)
        elif name in ("LICENSE.TL", "LICENSE.CTAN"):
            raise ThirdPartyError(f"The TinyTeX folder {tinytex_dir} holds no {name}: the licence summary of TeX Live is missing, so the build stops.")
    added = {item["name"]: item for item in extras}
    rows = []
    for name in sorted(packages):
        info = packages[name]
        licence = added[name]["license"] if name in added else (info.get("license") or "see LICENSE.TL (TeX Live infrastructure)")
        rows.append((name, info.get("revision", ""), licence, "added to the TinyTeX archive (CTAN)" if name in added else "TinyTeX archive"))
    lines = ["TeX packages of the LaTeX of this release (TinyTeX, TeX Live 2026), made by the build from tinytex/tlpkg/texlive.tlpdb.",
             "Licence = the licence field of the TeX Live catalogue (lppl1.3c = LaTeX Project Public License 1.3c, and so on; texts: texts/ and CTAN, https://ctan.org/pkg/<package>).",
             "The programs (bin/) are unmodified TeX Live binaries; the licence summary of TeX Live is LICENSE.TL in this folder.", "",
             f"{'package':28} {'revision':>9}  {'licence':40} source"]
    lines += [f"{n:28} {r:>9}  {lic:40} {src}" for n, r, lic, src in rows]
    (folder / "texlive-packages.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return copied + ["texlive-packages.txt"]


def load_components(path: Path) -> List[dict]:
    with open(path, "rb") as handle:
        return tomllib.load(handle)["component"]


def _component_block(component: dict) -> str:
    lines = [f"### {component['name']} {component['version']}", "",
             f"- Licence: {component['licence']}", f"- What it is here: {component['role']}"]
    if component.get("texts"):
        lines.append("- Licence text in this release: " + ", ".join(f"`texts/{t}`" for t in component["texts"]) + f" (taken from {component['text_url']})")
    if component.get("home"):
        lines.append(f"- Project: {component['home']}")
    if component.get("source"):
        label = "Source code" if component.get("copyleft") else "Source"
        lines.append(f"- {label}: {component['source']}")
    if component.get("note"):
        lines.append(f"- Note: {component['note']}")
    return "\n".join(lines) + "\n"


def write_index(dest: Path, intro: str, components: List[dict], flavour: str, platforms: Sequence[str], package_rows: Dict[str, List[Tuple[str, str, str, int]]],
                runtime_rows: Dict[str, List[str]], quarto_files: Sequence[str], pbs_tag: Optional[str],
                texlive_files: Sequence[str] = ()) -> Path:
    """README.md: the intro, the Python runtime, the packages (one table per platform), and the other components."""
    parts = [intro.rstrip() + "\n"]
    parts.append(f"## This release\n\nFlavour: {flavour}. Platforms: {', '.join(platforms)}.\n")
    parts.append("## Python runtime\n")
    if flavour == "container":
        parts.append("The container image uses the Python of the Docker Official Image `python:3.14-slim`, pinned by its digest in the Dockerfile: "
                     "licence PSF-2.0 (the file `/usr/local/lib/python3.14/LICENSE.txt` inside the image); the libraries it uses come from Debian packages "
                     "(see the Debian entry below). The Python of the zip files is not in the image.\n")
    else:
        parts.append(f"The Python of this release is a build of the python-build-standalone project (tag {pbs_tag}), licence PSF-2.0 and the licences of the C libraries "
                     "built into it (OpenSSL, SQLite, zlib, libffi, expat, mpdecimal, Tcl/Tk, ncurses, bzip2, xz and others). "
                     "Their licence texts, as the project publishes them, are in `python-runtime/<platform>/` "
                     "(`PYTHON.json` there says how that Python was built). In the uv way (`start-uv`) the same Python is fetched by uv at the first start and "
                     "its licence files come with it; the texts of the build that is pinned are listed here too.\n")
        for platform in platforms:
            names = runtime_rows.get(platform, [])
            if names:
                parts.append(f"- `python-runtime/{platform}/`: " + ", ".join(f"`{n}`" for n in names) + "\n")
    parts.append("## Python packages\n")
    parts.append("Each package is shipped unmodified, from the wheel the lock file (uv.lock) names. The folder of a package holds the licence and notice files "
                 "that the package itself carries. The licence column is read from the package's metadata (the package's own files are the authority).\n")
    for platform in platforms:
        rows = package_rows.get(platform, [])
        parts.append(f"### Packages for {platform} ({len(rows)})\n\n| Package | Version | Licence (from its metadata) | Files |\n|---|---|---|---|\n"
                     + "\n".join(f"| {n} | {v} | {lic} | `python-packages/{platform}/{n}-{v}/` ({count}) |" for n, v, lic, count in rows) + "\n")
    parts.append("## Quarto and the programs it runs\n")
    if flavour == "source":
        parts.append("The uv way fetches Quarto at the first start (the official archive pinned in `quarto.toml`, checked by its SHA-256). The Quarto folder then holds the "
                     "licence files of Quarto; the texts below are the same texts for the pinned version.\n")
    else:
        parts.append("The release holds the unmodified official Quarto archive in `quarto/`. The licence files it carries are copied to `quarto/` here: "
                     + ", ".join(f"`{n}`" for n in quarto_files) + ".\n")
    for component in components:
        if component["kind"] == "quarto":
            parts.append(_component_block(component))
    parts.append("## LaTeX for the PDF report (TinyTeX, TeX Live)\n")
    if flavour == "source":
        parts.append("The uv way fetches the LaTeX at the first start (the official TinyTeX archive and the TeX packages pinned in `tinytex.toml`, each checked by its hash). "
                     "The folder `tinytex/` then holds `ARCHIVE.txt`, `LICENSE.TL`, `LICENSE.CTAN` and the package database; the texts below are for the pinned versions.\n")
    else:
        parts.append("The release holds the LaTeX of its platform in `tinytex/`: the unmodified TinyTeX archive plus a few TeX packages, with the changes listed in `tinytex/ARCHIVE.txt`. "
                     "In `texlive/` here: " + ", ".join(f"`{n}`" for n in texlive_files) + ".\n")
    for component in components:
        if component["kind"] == "tinytex":
            parts.append(_component_block(component))
    parts.append("## Other components\n")
    for component in components:
        if component["kind"] in ("python", "app") or (component["kind"] == "image" and flavour == "container"):
            parts.append(_component_block(component))
    if flavour != "container":
        parts.append("The container image of the project (not in this release) has a Debian base; its licences are listed in the THIRD_PARTY_LICENSES of the image.\n")
    path = dest / "README.md"
    path.write_text("\n".join(parts), encoding="utf-8")
    return path


def copy_texts(texts_dir: Path, dest: Path, components: List[dict]) -> List[str]:
    """Copy exactly the texts that the components name (a missing text stops the build)."""
    wanted = sorted({t for c in components for t in c.get("texts", [])})
    target = dest / "texts"
    target.mkdir(parents=True, exist_ok=True)
    for name in wanted:
        source = texts_dir / name
        if not source.is_file():
            raise ThirdPartyError(f"components.toml names the text {name}, which is not in {texts_dir}.")
        shutil.copyfile(source, target / name)
    return wanted
