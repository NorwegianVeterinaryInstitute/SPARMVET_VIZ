#!/usr/bin/env python3
"""Put the files of the second download source on GitHub (D-1119): a release of our own repository that holds the SAME files that release/quarto.toml, tinytex.toml and chromium.toml pin.

What it does: for every file of the three pins (Quarto and TinyTeX for Windows and Linux, the TeX packages, the headless browser for both, the Linux system libraries) it downloads the
file from its FIRST source, checks it against the hash of the pin (the same check the release runs) and keeps it in --cache. Then it prints the `gh` commands that create the release
(the repository and the tag are those of release/mirror.toml) and upload the files. Nothing is published unless you add --publish: without it, nothing leaves this computer.
After it, a start of the release that cannot reach a first source takes the file from this release; the file is accepted there only when its hash matches the pin.

Needs: internet, and for --publish the GitHub CLI (`gh auth login` as a person who may publish releases of the repository).
Example:
  ./.venv/bin/python assets/scripts/upload_dependency_mirror.py                 # downloads and checks, prints the commands
  ./.venv/bin/python assets/scripts/upload_dependency_mirror.py --publish       # also creates the release and uploads (asks nothing: run it only when you mean it)
"""
from __future__ import annotations

import argparse
import importlib.util
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import List, Tuple

ROOT = Path(__file__).resolve().parents[2]


def _load_release_module(name: str):
    """release/<name>.py, the module the release itself ships and runs (loaded by path: it is not a package)."""
    spec = importlib.util.spec_from_file_location(name, ROOT / "release" / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


quarto_install = _load_release_module("quarto_install")
tinytex_install = _load_release_module("tinytex_install")
chromium_install = _load_release_module("chromium_install")


# GitHub renames release assets with special characters (docs.github.com/en/rest/releases/assets: "GitHub renames asset filenames that have special
# characters, non-alphanumeric characters, and leading or trailing periods"; seen: "~" became "."). Only these characters are accepted in a mirror name.
SAFE_ASSET_NAME = re.compile(r"[A-Za-z0-9_-][A-Za-z0-9._-]*[A-Za-z0-9_-]")


def refuse_unsafe_names(names: List[str]) -> None:
    bad = [n for n in names if not SAFE_ASSET_NAME.fullmatch(n)]
    if bad:
        raise SystemExit("GitHub would rename these release files (it changes special characters such as '~'), so the second source would not find them. "
                         "Write the name as GitHub keeps it, with letters, digits, '.', '_' and '-' only, in the `mirror` line: " + ", ".join(bad))


def wanted_files(release_dir: Path = ROOT / "release") -> List[Tuple[str, str, object]]:
    """(asset name, first source, check) for every file of the three pins, in plain order. `check(path)` raises when the file is not the pinned one."""
    rows: List[Tuple[str, str, object]] = []
    quarto = quarto_install.load_pin(release_dir / "quarto.toml")
    tex = tinytex_install.load_pin(release_dir / "tinytex.toml")
    chromium = chromium_install.load_pin(release_dir / "chromium.toml")
    for platform in ("linux", "windows"):
        entry = quarto_install.archive_for(quarto, platform)
        rows.append((quarto[platform]["mirror"], entry["url"], lambda path, e=entry: quarto_install.verify(path, e["sha256"])))
        entry = tinytex_install.archive_for(tex, platform)
        rows.append((tex[platform]["mirror"], entry["url"], lambda path, e=entry: tinytex_install._verify(path, e["sha256"], "sha256", "TinyTeX")))
        entry = chromium_install.archive_for(chromium, platform)
        rows.append((chromium[platform]["mirror"], entry["url"], lambda path, e=entry: chromium_install.verify(path, e)))
    for package in tinytex_install.extra_packages(tex):
        rows.append((package["mirror"], package["url"], lambda path, p=package: tinytex_install._verify(path, p["sha512"], "sha512", p["name"])))
    libs = chromium.get("libs") or {}
    for package in libs.get("package", []):
        rows.append((package["mirror"], libs["base"].rstrip("/") + "/" + package["file"], lambda path, p=package: chromium_install._verify_package(path, p)))
    fonts = chromium.get("fonts")
    if fonts:
        rows.append((fonts["mirror"], fonts["url"], lambda path, f=fonts: chromium_install._verify_fonts(path, f)))
    names = [name for name, _, _ in rows]
    refuse_unsafe_names(names)
    if len(set(names)) != len(names):
        raise SystemExit("Two files of the pins have the same name in the release: " + ", ".join(sorted({n for n in names if names.count(n) > 1})))
    return rows


def main(argv: List[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--cache", type=Path, default=ROOT / "tmpAI" / "mirror_cache", help="folder for the downloaded and checked files (default: tmpAI/mirror_cache)")
    parser.add_argument("--publish", action="store_true", help="create the release (when it does not exist) and upload the files with `gh`; without it only the commands are printed")
    args = parser.parse_args(argv)
    mirror = quarto_install.load_mirror(ROOT / "release" / quarto_install.MIRROR_NAME)
    if not mirror:
        raise SystemExit("release/mirror.toml is missing: it names the repository and the tag of the release.")
    args.cache.mkdir(parents=True, exist_ok=True)
    files: List[Path] = []
    for name, url, check in wanted_files():
        target = args.cache / name
        quarto_install.fetch_verified([url], target, check, Exception, name, quarto_install._http_get_to)
        files.append(target)
        print(f"checked: {name}  ({target.stat().st_size} bytes, from {url})")
    repository, tag = mirror["repository"], mirror["tag"]
    create = ["gh", "release", "create", tag, "--repo", repository, "--title", f"Dependency files {tag}", "--notes",
              "The second download source of the release (D-1119): the same files as the first sources, each checked against the hash in release/*.toml. Do not edit."]
    upload = ["gh", "release", "upload", tag, "--repo", repository, *map(str, files)]
    print("\nThe commands:\n  " + " ".join(create[:5]) + " ... (title and notes as in this script)\n  gh release upload " + tag + f" --repo {repository} <{len(files)} files in {args.cache}>")
    if not args.publish:
        print("\nNothing was published. Add --publish to run them.")
        return 0
    if shutil.which("gh") is None:
        raise SystemExit("The GitHub CLI (gh) is not on this computer, so nothing was published.")
    exists = subprocess.run(["gh", "release", "view", tag, "--repo", repository], capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=120).returncode == 0
    if not exists:
        subprocess.run(create, check=True, stdin=subprocess.DEVNULL, timeout=300)
    subprocess.run(upload, check=True, stdin=subprocess.DEVNULL, timeout=7200)
    print(f"Published: https://github.com/{repository}/releases/tag/{tag}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
