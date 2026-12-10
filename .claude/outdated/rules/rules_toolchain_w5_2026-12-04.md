Replaced on 2026-12-04 by slice W5 (D-0967, D-1022); live text: `.claude/rules/rules_toolchain.md`. Archive, not a rule.

Old row:

> | `assets/scripts/make_example_data_files.py` | Writes the example-data file `<template id>.data.yaml` (D-1022) next to each template that names data files, from its `source.path` (slice W4b); never overwrites an existing one; dry run without `--write` | `PYTHONPATH=. ./.venv/bin/python assets/scripts/make_example_data_files.py` (`--templates <folder>`, `--write`, `--help`) | when a template that names data files is added (until W5 removes `source.path`) |
