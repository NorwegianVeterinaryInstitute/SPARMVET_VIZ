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

import fnmatch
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


def extract_pbs_pip(archive: Path, dest: Path) -> Optional[Tuple[str, str, str, int]]:
    """From the full archive of python-build-standalone the licence files of `pip` (the installer that every Python build of the project ships; D-1086): everything under
    python/install/**/site-packages/pip-<version>.dist-info/licenses/ goes to dest/pip-<version>/ (the folder layout of the other packages). Returns (name, version, licence, files),
    or None when the archive holds no pip (then the Python of the release has none, and there is nothing to list). Reads the archive as a stream."""
    pattern = re.compile(r"^python/install/(?:lib/python3\.\d+|Lib)/site-packages/pip-([0-9][^/]*)\.dist-info/(METADATA|licenses/.+)$")
    version = None
    licence = ""
    files = 0
    try:
        with tarfile.open(archive, "r:zst") as tar:
            for member in tar:
                match = pattern.match(member.name) if member.isfile() else None
                if match is None:
                    continue
                handle = tar.extractfile(member)
                if handle is None:
                    continue
                data = handle.read()
                version = match.group(1)
                if match.group(2) == "METADATA":
                    licence = _licence_summary(data.decode("utf-8", errors="replace"))
                    continue
                target = dest / f"pip-{version}" / match.group(2)[len("licenses/"):]
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(data)
                files += 1
    except (tarfile.TarError, OSError, ValueError) as error:
        raise ThirdPartyError(f"The pip of the Python build ({archive.name}) could not be read: {error}") from error
    if version is None:
        return None
    if not files:
        raise ThirdPartyError(f"The Python build {archive.name} holds pip {version} but no licence file of it, so the licences of the Python runtime cannot be shipped.")
    return ("pip", version, licence, files)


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
    seen_classes = check_tex_licences({name: ({**info, "license": added[name]["license"]} if name in added else info) for name, info in packages.items()})
    counts = shipped_file_counts(tinytex_dir)
    rows = []
    for name in sorted(packages):
        info = packages[name]
        licence = added[name]["license"] if name in added else (info.get("license") or "see LICENSE.TL (TeX Live infrastructure)")
        here, listed = counts.get(name, (0, 0))
        files = "meta package, no files" if listed == 0 else (f"{here} of {listed} files shipped" + ("" if here else ": NOT shipped (taken out of the archive)"))
        rows.append((name, info.get("revision", ""), licence, ("added to the TinyTeX archive (CTAN)" if name in added else "TinyTeX archive") + "; " + files))
    lines = ["TeX packages of the LaTeX of this release (TinyTeX, TeX Live 2026), made by the build from tinytex/tlpkg/texlive.tlpdb.",
             "Licence = the licence field of the TeX Live catalogue (lppl1.3c = LaTeX Project Public License 1.3c, and so on; texts: texts/ and CTAN, https://ctan.org/pkg/<package>).",
             "The programs (bin/) are unmodified TeX Live binaries; the licence summary of TeX Live is LICENSE.TL in this folder.", "",
             f"{'package':28} {'revision':>9}  {'licence':40} source"]
    lines += [f"{n:28} {r:>9}  {lic:40} {src}" for n, r, lic, src in rows]
    (folder / "texlive-packages.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    by_class: Dict[str, List[str]] = {}
    for name in sorted(packages):
        info = packages[name]
        field = added[name]["license"] if name in added else info.get("license", "")
        for word in tex_licence_classes(field) or ["(none in the catalogue: TeX Live infrastructure and programs, see LICENSE.TL)"]:
            by_class.setdefault(word, []).append(name)
    summary = ["Licences of the TeX packages of this release, by the catalogue licence name (tlpkg/texlive.tlpdb, `catalogue-license`), checked by the build:",
               "a name this build has not read stops the build. The text column names the file in ../texts/ ; `-` means the licence is stated in the package's own files (CTAN, texmf-dist).", ""]
    for word in sorted(by_class):
        label, text = TEX_LICENCE_CLASSES.get(word, ("", ""))
        summary.append(f"{word}: {label}; text: {text or '-'}")
        summary.append("    " + ", ".join(by_class[word]))
    summary += ["", "The programs of a package are in its sibling `<name>.<system>` (for example luatex.x86_64-linux), which the database does not give a licence of its own: it is the licence of the package above.",
                "A package shown as `meta package, no files` in texlive-packages.txt holds only its siblings' programs or no files at all.",
                f"{len(seen_classes)} licence names; every one is a free licence in TeX Live's own judgement (LICENSE.TL: all software in TeX Live is freely redistributable)."]
    (folder / "texlive-licences.txt").write_text("\n".join(summary) + "\n", encoding="utf-8")
    return copied + ["texlive-packages.txt", "texlive-licences.txt"]


def chromium_components(text: str) -> List[Tuple[str, List[str]]]:
    """[(component, licence kinds its text names)] from LICENSE.headless_shell of the browser: the file lists every component of Chromium under a heading (a line between two
    rows of dashes), followed by its licence text. The kinds are only words the text contains (LGPL, MPL, Apache, MIT, BSD, ...): a mention, not a judgement; the file itself is the authority."""
    lines = text.split("\n")
    heads = [i for i in range(1, len(lines) - 1) if re.fullmatch(r"-{10,}", lines[i - 1].strip()) and re.fullmatch(r"-{10,}", lines[i + 1].strip()) and lines[i].strip()]
    patterns = (("LGPL", r"GNU (?:Lesser|Library) General Public"), ("GPL", r"GNU General Public License"), ("MPL-2.0", r"Mozilla Public License"), ("Apache-2.0", r"Apache License"),
                ("MIT", r"Permission is hereby granted, free of charge"), ("BSD", r"Redistribution and use in source and binary forms"), ("Unicode", r"UNICODE|Unicode"),
                ("ISC", r"Permission to use, copy, modify, and/or distribute"), ("OFL", r"SIL OPEN FONT"), ("CC0", r"CC0|Creative Commons"), ("zlib", r"zlib License|zlib/libpng"))
    found: List[Tuple[str, List[str]]] = []
    for k, i in enumerate(heads):
        body = "\n".join(lines[i + 2: heads[k + 1] if k + 1 < len(heads) else len(lines)])
        found.append((lines[i].strip(), [name for name, pattern in patterns if re.search(pattern, body)]))
    return found


UBUNTU_LINE = re.compile(r"^\s+(?P<name>\S+) (?P<version>\S+) sha256 (?P<sha>[0-9a-f]{64}) \((?P<files>[^)]*)\) from (?P<url>\S+)$")


def ubuntu_packages(archive_text: str) -> List[dict]:
    """The Ubuntu packages that the Linux build bundles, read from chromium/ARCHIVE.txt (the record that release/chromium_install.py writes, one line for each package): name, version, sha256,
    the .deb address and the source package, which is the folder of the .deb in the Ubuntu pool (`pool/main/a/alsa-lib/...` is the source package `alsa-lib`)."""
    found: List[dict] = []
    for line in archive_text.splitlines():
        match = UBUNTU_LINE.match(line)
        if match is None:
            continue
        pool = re.search(r"/pool/[^/]+/[^/]+/([^/]+)/", match.group("url"))
        found.append({"name": match.group("name"), "version": match.group("version"), "sha256": match.group("sha"), "files": match.group("files"),
                      "url": match.group("url"), "source_package": pool.group(1) if pool else match.group("name")})
    return found


def ubuntu_source_lines(packages: Sequence[dict]) -> List[str]:
    """One line for each bundled Ubuntu package with the address of its source (Launchpad, which holds the source package and its changelog for each version)."""
    return [f"{p['name']} {p['version']}: source package {p['source_package']}, https://launchpad.net/ubuntu/+source/{p['source_package']}/{p['version']} ; binary {p['url']}" for p in packages]


APT_OPTIONS_WITH_ARGUMENT = ("-o", "--option", "-t", "--target-release", "-c", "--config-file", "-a", "--host-architecture")


def debian_packages(dockerfile_text: str) -> List[str]:
    """The Debian packages that the Dockerfile of the container image installs itself (the words after `apt-get install` up to the end of the command, flags left out)."""
    joined = re.sub(r"\\\n", " ", dockerfile_text)
    found: List[str] = []
    for match in re.finditer(r"apt-get install([^\n&|;]*)", joined):
        words = match.group(1).split()
        skip = False
        for word in words:
            if skip:                                   # the argument of an option such as `-o Dpkg::Options::=...` or `-t trixie`
                skip = False
            elif word in APT_OPTIONS_WITH_ARGUMENT:
                skip = True
            elif not word.startswith("-"):
                found.append(word)
    return sorted(set(found))


def write_chromium(dest: Path, chromium_dir: Optional[Path], texts_dir: Path, version: str, platforms: Sequence[str]) -> List[str]:
    """THIRD_PARTY_LICENSES/chromium/: the licence file of the headless browser of each platform of this release (LICENSE.headless_shell: Chromium's own licence and that of every
    component inside it, as Google publishes it for this exact version), our ARCHIVE.txt when the folder is there, and chromium-components.txt (every component of that file and the licence
    words its text contains; the copyleft ones listed first). The text kept in release/third_party/texts is the pinned one; a browser folder that holds a different file stops the build
    (the pin was moved: read what changed, replace the kept text)."""
    folder = dest / "chromium"
    folder.mkdir(parents=True, exist_ok=True)
    written: List[str] = []
    rows: List[str] = []
    for platform in platforms:
        kept = texts_dir / f"chromium-{version}-LICENSE.headless_shell-{platform}.txt"
        if not kept.is_file():
            raise ThirdPartyError(f"The licence file of the headless browser {version} for {platform} is not kept in {texts_dir} ({kept.name}); nothing was built.")
        if chromium_dir is not None and chromium_dir.is_dir():
            shipped = chromium_dir / "LICENSE.headless_shell"
            if not shipped.is_file():
                raise ThirdPartyError(f"The browser folder {chromium_dir} holds no LICENSE.headless_shell, so the build stops.")
            if shipped.read_bytes().replace(b"\r\n", b"\n") != kept.read_bytes().replace(b"\r\n", b"\n"):
                raise ThirdPartyError(f"LICENSE.headless_shell of the browser in this build differs from the text kept in {texts_dir} ({kept.name}). Read what changed, replace the kept text and the "
                                      "chromium entry of release/third_party/components.toml; nothing was built.")
        target = folder / f"LICENSE.headless_shell.{platform}.txt"
        shutil.copyfile(kept, target)
        written.append(target.name)
        found = chromium_components(kept.read_text(encoding="utf-8", errors="replace"))
        copyleft = [(n, k) for n, k in found if set(k) & {"LGPL", "GPL", "MPL-2.0"}]
        rows += [f"{platform}: {len(found)} components named in LICENSE.headless_shell; {len(copyleft)} whose text mentions the GNU licences or the MPL:"]
        rows += [f"  {n}: {', '.join(k)}" for n, k in sorted(copyleft)] + [""]
        rows += [f"{platform}: all components:"] + [f"  {n}: {', '.join(k) or 'see its text'}" for n, k in sorted(found, key=lambda item: item[0].lower())] + [""]
    if chromium_dir is not None and (chromium_dir / "ARCHIVE.txt").is_file():
        shutil.copyfile(chromium_dir / "ARCHIVE.txt", folder / "ARCHIVE.txt")
        written.append("ARCHIVE.txt")
        bundled = ubuntu_packages((chromium_dir / "ARCHIVE.txt").read_text(encoding="utf-8", errors="replace"))
        if bundled:
            (folder / "ubuntu-packages.txt").write_text(
                "Ubuntu 22.04 (jammy) packages bundled unmodified in chromium/lib of the Linux build (D-1112), made by the build from chromium/ARCHIVE.txt. The written offer of source code in\n"
                "../README.md covers the source of every package listed here (LGPL-2.1 section 6, GPL-2 section 3, MPL-2.0 section 3.2); the address after `source package` is where Ubuntu publishes it.\n\n"
                + "\n".join(ubuntu_source_lines(bundled)) + "\n", encoding="utf-8")
            written.append("ubuntu-packages.txt")
    fonts = chromium_dir / "fonts" if chromium_dir is not None else None
    if fonts is not None and fonts.is_dir():                                # the Linux build bundles a free font for the diagrams (D-1123): its licence text and copyright lines ship too, and must be the kept ones
        target_fonts = folder / "fonts"
        target_fonts.mkdir(parents=True, exist_ok=True)
        for notice, kept_name in (("LICENSE", "dejavu-fonts-2.37-LICENSE.txt"), ("AUTHORS", "dejavu-fonts-2.37-AUTHORS.txt")):
            if not (fonts / notice).is_file() or not (texts_dir / kept_name).is_file():
                raise ThirdPartyError(f"The font folder {fonts} or {texts_dir} lacks {notice} / {kept_name}: the licence of the font cannot be shipped, so the build stops.")
            if (fonts / notice).read_bytes() != (texts_dir / kept_name).read_bytes():
                raise ThirdPartyError(f"{notice} of the font in this build differs from the kept text {kept_name}. Read what changed and replace the kept text; nothing was built.")
            shutil.copyfile(texts_dir / kept_name, target_fonts / f"{notice}.txt")
        written.append("fonts/")
        rows += ["font bundled in the Linux build (DejaVu Sans 2.37, unmodified; Bitstream Vera licence): LICENSE.txt and AUTHORS.txt in fonts/ are the licence text and the copyright lines of the font archive."] + [""]
    libs = chromium_dir / "lib-licences" if chromium_dir is not None else None
    if libs is not None and libs.is_dir() and any(libs.iterdir()):         # the Linux build bundles the system libraries the browser needs (D-1112): their copyright texts ship too
        target_libs = folder / "libs"
        target_libs.mkdir(parents=True, exist_ok=True)
        names = []
        for text in sorted(libs.glob("*.copyright")):
            shutil.copyfile(text, target_libs / text.name)
            names.append(text.stem)
        written.append("libs/")
        rows += ["system libraries bundled in the Linux build (unmodified Ubuntu 22.04 packages, see chromium/ARCHIVE.txt for version and hash); the copyright text of each is in libs/<package>.copyright:"] + [f"  {n}" for n in names] + [""]
    (folder / "chromium-components.txt").write_text("Components of the headless browser (Chromium) of this release, from its own licence file. A word is listed when the component's text contains it; "
                                                    "the licence file is the authority.\n\n" + "\n".join(rows) + "\n", encoding="utf-8")
    return written + ["chromium-components.txt"]


# The catalogue licence names of TeX Live (tlpdb `catalogue-license`) and what the release ships for each: the text file in texts/ when there is one, else the package's own notice.
# A name that is not here stops the build (a new licence class has to be read before it ships). Verified against the tlpdb of TinyTeX 2026.12.04 on 2026-12-08.
TEX_LICENCE_CLASSES: Dict[str, Tuple[str, str]] = {
    "lppl1.3c": ("LaTeX Project Public License 1.3c", "LPPL-1.3c.txt"),
    "lppl1.3": ("LaTeX Project Public License 1.3", "LPPL-1.3c.txt"),
    "lppl1.2": ("LaTeX Project Public License 1.2", "LPPL-1.2.txt"),
    "lppl1": ("LaTeX Project Public License 1.0", "LPPL-1.0.txt"),
    "lppl": ("LaTeX Project Public License (version named in the package)", "LPPL-1.3c.txt"),
    "gpl": ("GNU General Public License (version 2 or later; the package's own files say which)", "pandoc-3.6.3-COPYING-GPL-2.0.txt"),
    "gpl2": ("GNU General Public License 2", "pandoc-3.6.3-COPYING-GPL-2.0.txt"),
    "gpl2+": ("GNU General Public License 2 or later", "pandoc-3.6.3-COPYING-GPL-2.0.txt"),
    "lgpl2.1": ("GNU Lesser General Public License 2.1", "LGPL-2.1.txt"),
    "ofl": ("SIL Open Font License 1.1", "OFL-1.1.txt"),
    "apache2": ("Apache License 2.0", "typst-0.13.0-LICENSE-Apache-2.0.txt"),
    "gfl": ("GUST Font License", "GUST-FONT-LICENSE.txt"),
    "mit": ("MIT License", ""),
    "x11": ("X11 (MIT) License", ""),
    "knuth": ("Knuth's licence of TeX and its programs (the files may be changed only under another name)", ""),
    "pd": ("public domain", ""),
    "other-free": ("another free licence, stated in the package's own files (see CTAN)", ""),
    "cc-by-sa-4": ("Creative Commons Attribution-ShareAlike 4.0", "CC-BY-SA-4.0.txt"),
}


def tex_licence_classes(licence_field: str) -> List[str]:
    """The licence names in a catalogue-license field ("ofl apache2 lppl1.3" gives three)."""
    return [word for word in licence_field.split() if word]


def check_tex_licences(packages: Dict[str, dict]) -> List[str]:
    """Stop the build, in plain words, when a package of the TeX tree has a catalogue licence name that this module has not read (TEX_LICENCE_CLASSES). Returns the names seen."""
    seen = sorted({word for info in packages.values() for word in tex_licence_classes(info.get("license", ""))})
    unknown = [word for word in seen if word not in TEX_LICENCE_CLASSES]
    if unknown:
        raise ThirdPartyError(f"The TeX tree has packages under licence names that release/third_party.py has not read: {', '.join(unknown)}. Find the packages in texlive-packages.txt "
                              "(tlpkg/texlive.tlpdb), read their licence, add the name to TEX_LICENCE_CLASSES with its text, and build again.")
    return seen


def shipped_file_counts(tree: Path) -> Dict[str, Tuple[int, int]]:
    """{package: (files of the package that are in the tree, files the database lists for it)}: read from the `runfiles`, `srcfiles` and `binfiles` of tlpkg/texlive.tlpdb. A package
    with (0, n>0) is listed in the database but not shipped (the build took its files out); a package with (0, 0) is a meta package. Names with `$TEXMFDIST`-style roots are mapped to the tree;
    the extra packages (texmf-local) are matched there."""
    roots = {"RELOC": "texmf-dist", "TEXMFDIST": "texmf-dist", "TEXMFLOCAL": "texmf-local", "TEXMFSYSVAR": "texmf-var", "TEXMFSYSCONFIG": "texmf-config", "TEXMFVAR": "texmf-var"}
    counts: Dict[str, Tuple[int, int]] = {}
    text = (tree / "tlpkg" / "texlive.tlpdb").read_text(encoding="utf-8", errors="replace").replace("\r\n", "\n")
    for block in text.split("\n\n"):
        name, listed, here, mode = None, 0, 0, None
        arch = None
        for line in block.splitlines():
            if line.startswith("name "):
                name = line.split(" ", 1)[1].strip()
            elif re.match(r"^(runfiles|srcfiles|docfiles|binfiles)\b", line):
                mode = line.split()[0] if line.split()[0] != "docfiles" else None        # the documentation is not shipped: not counted
                arch = re.search(r"arch=(\S+)", line).group(1) if "arch=" in line else None
            elif line.startswith(" ") and mode:
                path = line.strip().split(" ", 1)[0]
                first, _, rest = path.partition("/")
                if first.startswith("RELOC") or first in ("texmf-dist", "texmf-dist/"):
                    first = "RELOC" if first.startswith("RELOC") else first
                if mode == "binfiles":
                    relative = f"bin/{arch}/{Path(path).name}" if arch else path
                    candidates = [tree / relative, tree / f"{relative}.exe"]
                else:
                    relative = rest if first in roots else path
                    base = roots.get(first, "texmf-dist")
                    candidates = [tree / base / relative, tree / "texmf-local" / relative, tree / path]
                listed += 1
                here += 1 if any(c.exists() for c in candidates) else 0
            else:
                mode = None if line and not line.startswith(" ") else mode
        if name:
            counts[name] = (here, listed)
    return counts


def uncovered_site_libs(site_libs: Path, components: Sequence[dict]) -> List[str]:
    """EVERY file (any suffix: a .json, .wasm or .html library file must not pass unnamed; relative to docs/_site/site_libs, the web libraries that Quarto copies into the rendered documentation of every build) that no component names in `covers`.
    A shipped web library with no licence entry stops the build: after a Quarto update a new library cannot ship unnamed (D-1086)."""
    patterns = [pattern for component in components for pattern in component.get("covers", [])]
    missing: List[str] = []
    for source in sorted(site_libs.rglob("*")):
        if not source.is_file():
            continue
        relative = source.relative_to(site_libs).as_posix()
        if not any(fnmatch.fnmatchcase(relative, pattern) for pattern in patterns):
            missing.append(relative)
    return missing


def in_platforms(component: dict, platforms: Sequence[str]) -> bool:
    """True when the component is in a build of `platforms`: it names no platform, or one of them is a platform of the build."""
    named = component.get("platforms")
    return not named or bool(set(named) & set(platforms))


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
    if component.get("linked"):
        lines.append(f"- Libraries inside the program: {component['linked']}")
    if component.get("platforms"):
        lines.append("- In the zip for: " + ", ".join(component["platforms"]) + " only")
    if component.get("note"):
        lines.append(f"- Note: {component['note']}")
    return "\n".join(lines) + "\n"


def platform_text(text: str, platforms: Sequence[str]) -> str:
    """The intro with its platform blocks resolved: `[[linux]]...[[/linux]]` and `[[windows]]...[[/windows]]` stay (without the markers) only when that platform is in the build, so a
    sentence about a Linux-only or Windows-only component is not in the README of the other zip."""
    for platform in ("linux", "windows"):
        pattern = re.compile(rf"\[\[{platform}\]\](.*?)\[\[/{platform}\]\]", re.DOTALL)
        text = pattern.sub(r"\1" if platform in platforms else "", text)
    return text


def write_index(dest: Path, intro: str, components: List[dict], flavour: str, platforms: Sequence[str], package_rows: Dict[str, List[Tuple[str, str, str, int]]],
                runtime_rows: Dict[str, List[str]], quarto_files: Sequence[str], pbs_tag: Optional[str],
                texlive_files: Sequence[str] = (), chromium_files: Sequence[str] = (), ubuntu: Sequence[dict] = (), debian: Sequence[str] = ()) -> Path:
    """README.md: the intro, the Python runtime, the packages (one table per platform), and the other components. A component that names `platforms` is written only when one of them
    is a platform of this build (a Linux-only library is not in the README of the Windows zip). `ubuntu` (the packages bundled in the Linux build, from ubuntu_packages) and `debian`
    (the packages the image installs, from debian_packages) are named explicitly in the section "Source code of the system packages", which the written offer refers to."""
    components = [c for c in components if in_platforms(c, platforms)]
    parts = [platform_text(intro, platforms).rstrip() + "\n"]
    parts.append(f"## This release\n\nFlavour: {flavour}. Platforms: {', '.join(platforms)}.\n")
    parts.append("## Python runtime\n")
    if flavour == "container":
        parts.append("The container image uses the Python of the Docker Official Image `python:3.14-slim`, pinned by its digest in the Dockerfile: "
                     "licence PSF-2.0 (the file `/usr/local/lib/python3.14/LICENSE.txt` inside the image); the libraries it uses come from Debian packages "
                     "(see the Debian entry below). The Python of the zip files is not in the image. The Docker Official Image also holds `pip` (MIT, with the libraries it vendors); its licence files are "
                     "in the image, in `/usr/local/lib/python3.14/site-packages/pip-<version>.dist-info/licenses/` (the same files as the pip of the zips; not read from the image by the build).\n")
    else:
        parts.append(f"The Python of this release is a build of the python-build-standalone project (tag {pbs_tag}), licence PSF-2.0 and the licences of the C libraries "
                     "built into it (OpenSSL, SQLite, zlib, libffi, expat, mpdecimal, Tcl/Tk, ncurses, bzip2, xz and others). "
                     "Their licence texts, as the project publishes them, are in `python-runtime/<platform>/` "
                     "(`PYTHON.json` there says how that Python was built). In the uv way (`start-uv`) the same Python is fetched by uv at the first start and "
                     "its licence files come with it; the texts of the build that is pinned are listed here too. The Python build also contains `pip` (MIT, with the libraries it vendors; "
                     "its licence files are in `python-packages/<platform>/pip-<version>/` and it is in the package tables below).\n")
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
    parts.append("## Headless browser for the diagram of the PDF and Word reports (Chromium)\n")
    if flavour == "source":
        parts.append("The uv way fetches the browser at the first start (the official archive pinned in `chromium.toml`, checked by its SHA-256 and by Google's own MD5). "
                     "The folder `chromium/` then holds `LICENSE.headless_shell` and `ARCHIVE.txt`; the texts here are for the pinned version, one file for each platform.\n")
    else:
        parts.append("The release holds the unmodified official browser archive of its platform in `chromium/`. In `chromium/` here: "
                     + ", ".join(f"`{n}`" for n in chromium_files) + ".\n")
    for component in components:
        if component["kind"] == "chromium":
            parts.append(_component_block(component))
    parts.append("## Other components\n")
    for component in components:
        if component["kind"] in ("python", "app", "other") or (component["kind"] == "image" and flavour == "container"):
            parts.append(_component_block(component))
    if ubuntu or debian:
        parts.append("## Source code of the system packages (named in the written offer above)\n")
        if ubuntu:
            parts.append(f"The {len(ubuntu)} Ubuntu 22.04 (jammy) packages bundled unmodified in `chromium/lib/` of the Linux build (`chromium/ARCHIVE.txt` gives the address and the SHA-256 of each; "
                         "the copyright text of each is in `chromium/libs/`; `chromium/ubuntu-packages.txt` gives the address of the source of each, generated from the same record):\n\n"
                         + "\n".join(f"- {p['name']} {p['version']} (source package `{p['source_package']}`: https://launchpad.net/ubuntu/+source/{p['source_package']}/{p['version']})" for p in ubuntu) + "\n")
        if debian:
            parts.append(f"The Debian packages that the Dockerfile of the image installs on top of the base image ({len(debian)}; the Dockerfile is the record; their dependencies come with them): "
                         + ", ".join(f"`{n}`" for n in debian) + ". The source of each is published by Debian: https://packages.debian.org/trixie/<package> names its source package "
                         "and links to it, https://sources.debian.org shows the source. The whole list of Debian packages of the image (the base `python:3.14-slim` and these), with the version of each, "
                         "is what `dpkg-query -W` prints inside the image, and the copyright text of each is `/usr/share/doc/<package>/copyright` in the image; the offer above covers the source of all of them. "
                         "(The Debian licence texts that a package copyright file refers to, in `/usr/share/common-licenses/`, are in the image.)\n")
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
