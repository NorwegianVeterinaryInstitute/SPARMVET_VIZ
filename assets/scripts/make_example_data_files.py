#!/usr/bin/env python
"""Write the example-data file of each data analysis template that names its data files (slice W4b; D-1022, D-0967).

For every template (`*.yaml` directly in a templates folder, the example-data files themselves left out) this reads the template with its includes resolved and lists, per
table (data, metadata, additional), the `source.path` the template names. It writes `<template id>.data.yaml` next to the template, holding `recipe_id` and, per table, the
path as the template writes it (relative to the project root). A template that names no path for any table gets no file. Until slice W5 the templates keep their `source.path`
lines; W5 removes them, and this file is then where the example data is named.

Without --write nothing is written: the files that would be written are printed. An existing example-data file is never overwritten (the script says so and goes on). The
listed files are only read for their names; no data file is changed.

Examples:
  PYTHONPATH=. ./.venv/bin/python assets/scripts/make_example_data_files.py                      # testing/recipes and testing/recipes/retest, dry run
  PYTHONPATH=. ./.venv/bin/python assets/scripts/make_example_data_files.py --templates testing/recipes --write
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

DEFAULT_FOLDERS = ("testing/recipes", "testing/recipes/retest")


def schemas_of(raw: dict) -> dict:
    out: dict = {}
    out.update(raw.get("data_schemas") or {})
    if isinstance(raw.get("metadata_schema"), dict):
        out["metadata_schema"] = raw["metadata_schema"]
    out.update(raw.get("additional_datasets_schemas") or {})
    return out


def entries_of(template: Path) -> dict:
    """{table: the `source.path` written in the template} for every table that names one, in the order of the template."""
    from app.modules.cache_keys import load_data_analysis_recipe
    raw = load_data_analysis_recipe(template).raw
    out = {}
    for table, spec in schemas_of(raw).items():
        path = ((spec or {}).get("source") or {}).get("path") if isinstance(spec, dict) else None
        if path:
            out[table] = str(path)
    return out


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--templates", action="append", default=None,
                        help=f"a folder of templates (repeatable); default: {', '.join(DEFAULT_FOLDERS)}")
    parser.add_argument("--write", action="store_true", help="write the files (default: print what would be written)")
    args = parser.parse_args(argv)
    from app.modules.data_analysis_recipe_validator import find_data_analysis_recipes
    from utils.example_data import example_data_file_of, example_data_text
    status = 0
    for folder in args.templates or DEFAULT_FOLDERS:
        for template in find_data_analysis_recipes(Path(folder)):
            try:
                entries = entries_of(template)
            except Exception as exc:      # noqa: BLE001 - a template that cannot be read is named; the others go on
                print(f"SKIPPED {template}: cannot be read ({exc})", file=sys.stderr)
                status = 1
                continue
            if not entries:
                print(f"none    {template}: names no data file")
                continue
            target = example_data_file_of(template)
            if target.exists():
                print(f"exists  {target}: not overwritten")
                continue
            text = example_data_text(template.stem, entries)
            if args.write:
                target.write_text(text, encoding="utf-8")
                print(f"written {target} ({len(entries)} tables)")
            else:
                print(f"would write {target} ({len(entries)} tables)")
    return status


if __name__ == "__main__":
    raise SystemExit(main())
