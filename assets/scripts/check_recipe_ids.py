"""Refuse two data analysis recipes that have the same id in the folders you give.

Why: the stored tables, the sessions and the cache keys of a recipe are named by its id (D-0771, D-0914), so two recipes with one id would share files.
Eve decided (D-0923, option a) that a check refuses them. Option b, the memory of the folder each id came from for deployments that share one app folder
(D-0924), is planned and NOT built here.

What it reads: every `*.yaml` file directly inside each folder (sub-folders hold included fragments, not recipes; the same rule as
`find_data_analysis_recipes`). The id of a file is the `id:` key at its root, or the file name without `.yaml` when the file has no `id:` key.
A file that cannot be read as YAML is named and counted as a problem: the check never skips a file silently.

Examples:
  ./.venv/bin/python assets/scripts/check_recipe_ids.py testing/recipes testing/recipes/retest
  ./.venv/bin/python assets/scripts/check_recipe_ids.py my_recipes/ --quiet

Exit code: 0 when every id is unique, 1 when an id is used by more than one file or a file cannot be read, 2 for a wrong argument.
"""
import argparse
import sys
from pathlib import Path
from typing import Dict, List, Sequence, Tuple

import yaml


class _Loader(yaml.SafeLoader):
    """Safe loader that reads a custom tag such as `!include` as plain text: only the root `id:` key is needed, no fragment is opened."""


_Loader.add_multi_constructor("!", lambda loader, suffix, node: loader.construct_scalar(node) if isinstance(node, yaml.ScalarNode) else None)


def recipe_files(folder: Path) -> List[Path]:
    """The recipe files of a folder: `*.yaml` directly inside it, sorted."""
    from utils.example_data import is_example_data_file
    return sorted(p for p in folder.glob("*.yaml") if not is_example_data_file(p))      # an example-data file (`<id>.data.yaml`, D-1022) is not a recipe


def id_of(path: Path) -> str:
    """The `id:` key at the root of the file, else the file name without `.yaml`. Raises `ValueError` with a plain reason when the file cannot be read."""
    try:
        raw = yaml.load(path.read_text(encoding="utf-8"), Loader=_Loader)  # noqa: S506 (a SafeLoader subclass)
    except (OSError, UnicodeDecodeError, yaml.YAMLError) as exc:
        raise ValueError(f"cannot be read as YAML: {exc}") from exc
    if isinstance(raw, dict) and raw.get("id") is not None:
        return str(raw["id"])
    return path.stem


def check(folders: Sequence[Path]) -> Tuple[Dict[str, List[Path]], List[Tuple[Path, str]]]:
    """(the ids used by more than one file, with their files; the files that could not be read, with the reason)."""
    seen: Dict[str, List[Path]] = {}
    unreadable: List[Tuple[Path, str]] = []
    for folder in folders:
        for path in recipe_files(folder):
            try:
                seen.setdefault(id_of(path), []).append(path)
            except ValueError as exc:
                unreadable.append((path, str(exc)))
    return {recipe_id: files for recipe_id, files in seen.items() if len(files) > 1}, unreadable


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("folders", nargs="+", type=Path, help="folders that hold recipe files (*.yaml directly inside); at least one")
    parser.add_argument("--quiet", action="store_true", help="print only the problems")
    args = parser.parse_args(argv)
    missing = [folder for folder in args.folders if not folder.is_dir()]
    if missing:
        print("Not a folder: " + ", ".join(str(folder) for folder in missing), file=sys.stderr)
        return 2
    duplicated, unreadable = check(args.folders)
    for recipe_id, files in sorted(duplicated.items()):
        print(f"REFUSED: the recipe id '{recipe_id}' is used by {len(files)} files: " + "; ".join(str(f) for f in files))
    for path, reason in unreadable:
        print(f"REFUSED: {path} {reason}")
    if duplicated or unreadable:
        return 1
    if not args.quiet:
        print(f"OK: every recipe id is unique in {len(args.folders)} folder(s).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
