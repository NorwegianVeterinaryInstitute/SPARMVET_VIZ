---
deps:
  provides: [rule:test_quality_register]
  consumed_by: [ruff.toml]
---

# Test quality register: tests that test nothing or too little

Written 2026-11-28 by task `cline-ruff-gate` (builder Cline), on branch `task/cline-ruff-gate`, built on `task/cline-ruff-stage1` (neither merged when this was written). Permanent record; it explains every ignore of `ruff.toml`.

## 1. How to read it, and how to update it

- One row per test (or per ruff site). Columns say where, what is wrong or judged, and the state.
- The gate is `ruff.toml` (rules F821, F402, F403, B017, B023, PLE2515; every other rule is off on purpose, stages 2 and 3 of the ruff plan come later). Run `./.venv/bin/ruff check libs app` (no `--select`; it reads `ruff.toml`).
- A judged false positive is silenced ON ITS LINE with `# noqa: RULE -- reason` (section 3). An UNSURE finding is a per-file entry in `ruff.toml` marked `# UNSURE, see register, remove when decided` (section 4). Those entries are the open work: when Eve decides, narrow the test and delete the entry.
- To update: when a row is fixed, move it to section 2 ("Fixed") with the commit hash. Never delete a row. A new finding of the gate is judged (read the code, run it), then it becomes a fix, a `noqa` row or an UNSURE row.
- Labels: **confirmed** (read or run, file:line), **to be checked** (listed by a scan, not read), **ok, helper asserts** (read; the check lives in a helper).

## 2. Fixed in stage 1 (branch `task/cline-ruff-stage1`; facts from `git show` of the commits)

| Where (before the commit) | What was wrong | What the test checks now | Commit |
|---|---|---|---|
| `app/tests/test_filter_datetime_four_way.py`, `test_a_filter_on_a_binary_column_is_a_plain_error_in_every_view`, the `pytest.raises(Exception)` around `VizFactory().render` | `VizFactory` was never imported; `pytest.raises(Exception)` caught the `NameError`, so the render check tested nothing | imports `VizFactory`; expects `FilterValueError` (shown by running it) | `f35fb4a8` |
| same test, the `modif_filter` re-run | too wide (any error passes) | expects `TransformationError` (shown by running it) | `f35fb4a8` |
| `app/tests/test_cache_version_6.py:99` | `pytest.raises(Exception)` | `IngestionError` | `face55ef` |
| `app/tests/test_dataset_lookup_one.py:111` | same | `IngestionError` | `face55ef` |
| `app/tests/test_gallery_app_path.py:73` | same | `IngestionError` | `face55ef` |
| `app/tests/test_plan_composer.py:195` | same | `TransformationError` | `face55ef` |
| `app/tests/test_session_manager.py:333` | same | `SessionImportRefused` (break test: `KeyError` made it fail) | `face55ef` |
| `app/tests/test_table_keys.py:619` | same | `IngestionError` | `face55ef` |
| `app/tests/test_view_badge.py:140` | same | `FrozenInstanceError` | `face55ef` |
| `libs/transformer/tests/test_anchor_atomic.py:87` | same | `pl.exceptions.ColumnNotFoundError` | `face55ef` |
| `libs/transformer/tests/test_debug_wrangler.py:37` | same | `pl.exceptions.ColumnNotFoundError` | `face55ef` |
| `libs/transformer/tests/test_self_join_build.py:141` | same | `pl.exceptions.ComputeError` | `face55ef` |
| `libs/utils/tests/test_lineage_walk_follow.py:78` | same | `ColumnNotFound` | `face55ef` |
| `libs/utils/tests/test_pipeline_error.py:73` | same | `FrozenInstanceError` | `face55ef` |
| `libs/utils/tests/test_table_compare.py:490` | same | `FrozenInstanceError` | `face55ef` |
| `libs/viz_factory/tests/test_component_engine_field.py:77` | same | `ComponentParameterError` | `face55ef` |

Also in stage 1 (not test faults): `libs/utils/src/utils/recipe_check.py:1091` loop variable renamed, F402 (`d79656ce`); `app/tests/test_export_report_texts.py:194` zero-width space written as `\u200b`, PLE2515 (`b4f9237a`).

## 3. False positives (the `noqa` lines; the reason is also on the line)

B023 (closure in a loop): in each row the closure is called in the same loop iteration where it is defined, so no late binding happens. Judged by reading in stage 1; **not** by a mutation run.

| File:line | Rule | Reason |
|---|---|---|
| `app/tests/test_audit_place_view_walk.py:134`, `:135`, `:136` | B023 | the `(choice, lambda)` tuple is consumed in the same `for` body |
| `libs/utils/tests/test_recipe_engine_keys.py:213` | B023 | `found(mutated(lambda ...))` evaluates the lambda at once |
| `libs/viz_factory/tests/test_registry_audit_vs_plotnine.py:450`, `:451`, `:452`, `:453`, `:454`, `:457`, `:458` | B023 | `call` is defined and called twice inside the same iteration |
| `app/handlers/export_handlers.py:1456` | F821 | `"pl.DataFrame"` is a string annotation of a local variable, never evaluated (module has `from __future__ import annotations`) |
| `libs/utils/tests/test_formula_reads_no_outside_data.py:211`, `:214`, `:215`, `:216`, `:217`, `:221` | F821 | names inside string annotations of the stand-in class `FutureExpr`; the test reads that text on purpose |
| `libs/viz_factory/src/viz_factory/scales/__init__.py:1` | F403 | **new in this task: stage 1 did not select F403.** `from viz_factory.scales.core import *` runs `core.py`, which registers the scale components; `scales` is imported for that effect (`test_deco2_components.py:25`, `viz_factory_integrity_suite.py:27`). The sibling packages `geoms`, `themes`, `facets` write `from viz_factory.<x> import core`. Question for Eve: replace the star import by `from viz_factory.scales import core`? |

Count: the 24 judged in stage 1 are 15 B023 hits (11 lines) and 9 F821 hits (7 lines); the F403 line is a 25th hit, judged here.

## 4. UNSURE (per-file entries in `ruff.toml`; remove when decided)

| File:line | Rule | What was seen | Question for Eve |
|---|---|---|---|
| `app/tests/test_data_import_check.py:436` | B017 | run with a recording plugin in stage 1: the engine raised polars `ComputeError` for some parametrized inputs and `IngestionError` for others | Which exception does the test promise: both, or must the engine give one type? |
| `app/tests/test_export_ready_button.py:222` | B017 | Playwright test, no download expected within 700 ms; the raised type was not run (no browser tests in these tasks) | May a builder with browser access narrow it (probably Playwright `TimeoutError`)? |
| `app/tests/test_export_ready_button.py:249` | B017 | same, middle-click, 3000 ms | same |
| `libs/viz_factory/tests/test_registry_audit_vs_plotnine.py:499` | B017 | `xfail(strict=True)` pin of a known defect: the code does not raise today, so the type is unknown | Which exception should the future fix raise? |

`ruff.toml` has 3 per-file entries for these 4 sites (`test_export_ready_button.py` has two).


## 5. Candidates found by the new scan (2026-11-28)

Scan script: `tmpAI/cline/find_fake_tests.py` (read-only, `--help` explains it; `tmpAI/` is not in git, so the rule is described here). It lists `test_` functions in `libs/**/tests` and `app/tests` that have no `assert`, no `pytest.raises/warns/fail`, no call named assert/check/verify/expect, plus bodies that are only `pass` or `assert True`. Result: **62 listed, 0 trivial.** Every listed test was READ, and the helpers it calls were probed with `ast` (does the helper contain `assert` or `raise`).

### 5a. Ruff statistics (counted, not fixed): `ruff check libs app --select PT011,PT012,PT017,B015,B018 --statistics --isolated`

| Rule | Count | Meaning |
|---|---|---|
| PT011 | 52 | `pytest.raises` without `match` (a wrong error with another message also passes) |
| PT017 | 3 | `assert` inside an `except` block instead of `pytest.raises` |
| PT012 | 1 | `pytest.raises` block with more than one statement |
| B015 | 0 | useless comparison |
| B018 | 0 | useless expression |

### 5b. The 62 listed tests, after reading: confirmed fake 0

| Class | Count | Where | Verdict |
|---|---|---|---|
| ok, helper asserts | 36 | `app/tests/test_filter_four_way.py` (9), `test_filter_four_way_pickers.py` (13), `test_filter_datetime_four_way.py` (4), `libs/transformer/tests/test_join_key_types.py` (5), `app/tests/test_filter_between_both_values.py` (2), `test_decision_ledger.py:265`, `test_demo_walk_audit.py:265` (browser), `test_ui_scenarios.py:22` (the helper calls `self.assertEqual`) | read: the helper contains `assert` (`agree`, `_fails_with`, `_no_row_and_line`, `walk_versions`, the stage helpers). Not checked: whether each assertion is strong enough |
| ok, the scan missed the form | 6 | `libs/utils/tests/test_formula_element_field.py:171` (`_pytest.raises(FormulaError, match=...)`), `app/tests/test_shiny_smoke.py:199`, `:292`, `test_shiny_smoke_blueprint.py:153`, `:402`, `:424` (Playwright `expect(...).not_to_contain_text` inside `_no_render_error`) | ok |
| Smoke by design: "does not raise" is the whole check | 20 | `libs/connector/tests/test_connectors.py:137`, `:194` (`fetch_data` is a documented no-op); `libs/transformer/tests/test_replace_values.py:61` (warning turned into error); `test_self_join_build.py:145`; `libs/utils/tests/test_recipe_graph.py:504`; `libs/viz_factory/tests/test_no_silent_error.py` (8, each draws a plot); `test_every_yaml_example_renders.py:136`; `test_theme_custom_loud.py:52`; `test_registry_audit_vs_plotnine.py:483` (strict xfail pin); `app/tests/test_blueprint_agent_instructions_shape.py:71` (YAML parses); `test_filter_whole_numbers.py:98`; `test_plot_issue_reporter.py:109`; `test_upload_recipe_check.py:69` | weak but intentional: they prove "no exception" only. To be checked: whether a result should also be asserted |

### 5c. Weak tests found while reading (to be checked, not fixed)

| File:line | What looks weak | Status |
|---|---|---|
| `app/tests/test_ui_scenarios.py:33` `test_negative_scenarios_adr034` | has assertions (so the scan did not list it), but they only check that a typo column name is not in a DataFrame built inside the test; no library code is called, so the ADR-034 "heuristic" it names is not tested | **confirmed: tests nothing of the app** (read at lines 33-47) |
| `libs/connector/tests/test_connectors.py:137`, `:194` | `fetch_data()` is a no-op and the test only calls it | to be checked: is "must not raise" enough, or compare state before and after |
| `app/tests/test_shiny_smoke_blueprint.py:402` `test_save_internal_does_not_crash` | clicks a hidden button by JS and checks only that no error text appears; it does not check that anything was saved | to be checked (browser test) |

### 5d. Not checked

- The 52 PT011 sites were counted, not read.
- The scan only sees `test_` functions in `test_*.py` files under a `tests` folder; a `unittest` method is counted as asserting only when it calls something starting with `assert` itself.
- No mutation run was made for the 62.


## 6. Unused variables and raises blocks in tests (task `cline-unused-vars`, 2026-11-28)

Branch `task/cline-unused-vars`, built on `task/cline-ruff-gate`; not merged when written. Method: `ruff check libs app --select F841,PT017,PT012 --isolated`; every hit read; changed files run before and after; one mutation per changed file (break the guarded thing, see FAIL, restore).

**Counts, before and after** (same command):

| Rule | Before, tests | After, tests | Before, source | After, source |
|---|---|---|---|---|
| F841 | 15 | 2 (`test_ui_scenarios.py:38` is fixed on another branch, `debug_audit.py:86` is UNSURE) | 11 | 11 (not part of this task) |
| PT017 | 3 | 0 | 0 | 0 |
| PT012 | 1 | 0 | 0 | 0 |

`ruff check libs app` (the gate) still reports 0 findings. No browser test file was edited: the 15 files named below were checked against `assets/scripts/list_browser_tests.py --browser` by grep, none is on it.

### 6a. F841 in tests (15)

| File:line (before) | What it was | What I did | Forgotten check? | Commit |
|---|---|---|---|---|
| `app/tests/debug_session_flow.py:104`, `:105` | `g1`, `g2`: paths returned by `write_t3_ghost`; the next lines read the ghosts with `list_t3_ghosts` | GENUINELY UNUSED: plain calls (the file is written: side effect) | no | `bb785c39` |
| `app/tests/test_session_manager.py:235`, `:236` | `p1`, `p2`: same, in `test_write_list_t3_ghosts` | GENUINELY UNUSED: plain calls | no | `bb785c39` |
| `app/tests/test_plan_composer.py:214` | `loaded = loaded_from_resolved(...)` in `test_a_join_step_that_cannot_be_planned_fails_the_join_and_what_reads_it`; the test uses `loaded_plain` and `raw` | GENUINELY UNUSED: line removed (it only builds a value) | no | `bb785c39` |
| `app/tests/test_plan_composer.py:379` | `body` in the helper `audit_recipe_with` (not a test); only `holder` is used | GENUINELY UNUSED: line removed | no | `bb785c39` |
| `app/tests/test_session_unreadable_files_told.py:139` | `older = _save(...)`: the save must exist so the restore has an older save; its path is never needed | GENUINELY UNUSED: plain call `_save(...)` (writes the file) | no | `bb785c39` |
| `libs/blueprint_arch/tests/test_structure_passed_once.py:26` | `tree = navigator.recipe_structure_of_file(path)` in the helper `plot_ids`, which reads the YAML itself and never used `tree` | GENUINELY UNUSED: line removed. Both users of `plot_ids` still pass; the loader-count test calls `plot_ids` before it patches the loader | no | `bb785c39` |
| `libs/utils/tests/test_formula_reads_no_outside_data.py:154` | `classes = _classes()` in the helper `_allowed_members`, which never reads it | GENUINELY UNUSED: line removed | no | `bb785c39` |
| `libs/viz_factory/tests/debug_bulk_sync.py:29`, `libs/viz_gallery/tests/debug_gallery_ui_logic.py:76` | `args = parser.parse_args()`, never read (debug scripts, not pytest tests) | `parser.parse_args()` kept for its side effect (it rejects bad arguments and serves `--help`) | no | `bb785c39` |
| `libs/test_lab/tests/test_anonymiser.py:129` | `meta_anon` (anonymous id to original id) was built and never used; `test_same_id_same_anon_across_files` (same id, same anonymous id, across files) compared only two SETS of anonymous ids, so a wrong mapping with the same ids would pass | **FORGOTTEN CHECK.** `meta_anon` is now built from the combined mapping table (`anon_sample_id` and `original_sample_id`; the old zip paired the metadata file's anonymous ids with the mapping's originals, which only matches when both are in the same order), and the test asserts that each file's anonymous ids lead back to `S001, S002, S003` (real values, shown by running). Mutation: reversing the ids in `_apply_mapping` made the test FAIL; restored | **yes** | `0518b9a3` |
| `libs/utils/tests/test_engine_keys_migration.py:857` | `result = run([tmp_path])` in `test_a_tier_file_of_the_new_shape_that_nothing_includes_is_not_reported`: the second run was checked, the first never | **FORGOTTEN CHECK** (the name says "is not reported": the first run is the one that could report it). Added: the first run has no refusal and no event for the orphan file (`orphan = write(...)` is kept for it). Mutation: an extra event for a `tier` file made the new line and the second-run test FAIL; restored | **yes** | `7df426e0` |
| `app/tests/test_ui_scenarios.py:38` | `bad_mapping` in `test_negative_scenarios_adr034` | not touched: the test is rewritten on branch `task/cline-small-fixes` (it calls `VizFactory.render`; `bad_mapping` is gone there). Editing it here would conflict | see 5c | other branch |
| `libs/viz_factory/tests/debug_audit.py:86` | `has_png` computed from the `tmp/` listing, never used; the `issues` list checks registration and the YAML test file only | UNSURE: left as it is (6d) | unknown | none |

### 6b. PT017 and PT012 (4 sites)

| File:line (before) | What it was | What I did | Commit |
|---|---|---|---|
| `app/tests/test_opening_failures.py:104`, `:105` (PT017) | `test_the_machine_is_found_under_the_engines_own_error`: both asserts sat in `except TransformationError as wrapped`, so the test passed if nothing was raised | `with pytest.raises(TransformationError, match="The tier 2 of the table 'C' cannot be built") as raised:` around a local function that raises the wrapped error; the two asserts run on `raised.value` after the block. Mutation: the function returns without raising: FAIL, restored | `46c90250` |
| `libs/utils/tests/test_lineage_drop.py:516` (PT017) | `test_L029_...`: the assert on the message of `AuditCopyError` sat in the `except` block; the test compares whether the gate raises with whether the walk refuses, so "does not raise" is a valid outcome there | `pytest.raises` does NOT fit (both outcomes are expected). The message is stored in the except block; the assert runs after it, when the gate refused. Mutation: changed the refusal text at `utils/key_drop.py:141`: FAIL at the moved assert, restored | `46c90250` |
| `app/tests/test_import_test_files.py:96` (PT012) | `pl.scan_csv(...)` and `apply_declared(...)` both in `pytest.raises(Exception)` | `pl.scan_csv` is lazy and does not raise on its own (verified by running); only `apply_declared` raises (`IngestionError`, verified). `scan_csv` moved out of the block. Mutation: scan a valid file: FAIL (`DID NOT RAISE`), restored. `pytest.raises(Exception)` stays: PT011 for that line is task `cline-pt011-match` | `46c90250` |

### 6c. Source F841 (11), for a builder, NOT edited here

`app/handlers/blueprint_handlers.py:2234` (`left_ing`), `app/handlers/data_import_handlers.py:81` (`cfg`), `app/handlers/export_handlers.py:1070` (`groups`), `app/handlers/home_theater.py:1333` (`p`), `app/handlers/home_theater.py:1870` (`exc`, the only one ruff can fix), `app/handlers/test_lab_handlers.py:981` (`sheets`), `:992` (`df`), `app/modules/data_analysis_recipe_validator.py:540` (`columns`), `app/modules/sidebar_validator.py:173` (`gate`), `app/src/server.py:127` (`gallery_refresh_trigger`), `libs/utils/src/utils/engine_keys_migration.py:523` (`value`). Listed only, not read for intent: an unused `gate` or `columns` may be a check that was meant.

### 6d. UNSURE, one question each

- `libs/viz_factory/tests/debug_audit.py:86` (`has_png`): should this audit report a component marked done that has no PNG in `tmp/`, or was the PNG check dropped on purpose? Left as it is.

