Replaced on 2026-12-04 by slice W5 (D-0967 to D-0970, D-1000, D-1022); live text: `.claude/design/recipe_format_spec.md`. Archive, not a rule.

Old wording:

> source: {type: local_tsv, path: assets/test_data/anchor.tsv}   # development path (7.3)

Old wording:

> source: {type: local_tsv, path: assets/test_data/quality.tsv}

Old wording:

> source: {type: local_tsv, path: ./assets/gallery_data/bar_simple/example_data.tsv}

Old wording:

> | DEC30 | **Paths: no engine change.** The deployment's `data_lookup` already has `data_analysis_recipe_paths` (the `source.path` of the recipe, the development fallback) and `by_dataset_id` (production: the file is found by dataset name in `raw_data`; the recipe's path is ignored). The path-shape rule (no absolute path, no `..`, no `~`, no URL) applies to a development path only. Optional later: move development paths out of the recipes | how data reaches a deployment is the deployment's business | 2026-11-13 | 31 |

Old wording:

> | `source` | R | `{type, path}`; `type` is `local_tsv` or `local_parquet`; `path` is the **development path** (DEC30): used when the deployment's `data_lookup` is `data_analysis_recipe_paths`, ignored in production (`by_dataset_id`). The fuzzy search of a file by dataset name in the ingestor (`ingestor.py:80-92`) goes |

Old wording:

> | S05 | E | `source` missing, type not `local_tsv`/`local_parquet`, `path` missing | |

Old wording:

> | PA01 | E | a path in `source.path` or `reference_file` that is absolute, contains `..` or `~`, or is a URL (a development path, DEC30) | a path relative to the project root |

Old wording:

> | PA02 | E | when the caller passes allowed roots: a development path that resolves outside them | |

Old wording:

> | GP01-GP06 | E | gallery profile rules (section 9) | |

Old wording:

> **The gallery profile checks:** exactly one group and one plot (GP01); `taxonomy` present with the five axes, each term in the vocabulary (GP02, GP03); `id` equals the folder name (GP04); `info` holds `ui_label`, `description`, `contact`, `submission_date` and `source_url`, each required (GP08, D-0937); the companion files exist (GP05); `source.path` is the bundle's own `example_data.tsv` (a plain file in the bundle: no `/` beyond the bundle folder, no `..`; GP06); `spec_version` present like everywhere.

Old wording:

> - **Core** `utils.recipe_check.check_recipe(raw, profile, *, catalogs=None, graph=None, roots=None) -> Result(problems, coverage)`. Pure. The rules are read from a packaged data file in `libs/utils` (D3). The catalogs (`actions`, `components`, `themes`, and the allowed argument names of each component) are **injected**; the recipe graph (`utils.recipe_graph`) is injected for the checks of columns per node; the allowed roots for development paths are injected (PA02).

Old wording:

> | `scan_parquet`, `derive_categories` `reference_file`, `source.path` | read any path the user can read; the content then appears in tables and exports | path rules below |

Old wording:

> **Paths** (DEC30). Shape rule on a development path (`source.path`, `reference_file`): no absolute path, no `..`, no `~`, no URL (PA01); a gallery example's path is its own bundle file (GP06); the checker is pure, so when the caller passes allowed roots (the app: the deployment's `raw_data` and the references folder; tests: a temporary folder) the resolved path must lie inside one (PA02). Production ignores `source.path`. `reference_file` has one shipped use (`config/references/amr_phenotypes/...`, under no deployment location): it needs its own base, to be named. `scan_parquet` and `sink_parquet` are no longer recipe actions.

