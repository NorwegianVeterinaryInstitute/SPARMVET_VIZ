# Where the running app writes (scout survey of `dev`, 2026-11-28; READ at file:line unless marked)

Saved by the coordinator from the scout's report. Input for the slice "one app-owned root subfolder" of the session register work (`.claude/design/session_register.md`). Excluded from the survey: `tmp/`, `tmpAI/`, `.venv`, `archives`, `EVE_WORK`. Not a design: facts only.

## The locations
- `bootloader.get_location(key)` returns the resolved location (`app/src/bootloader.py:866-874`); the imports folder is `user_data/_imports` (`:876-881`).
- `libs/connector/src/connector/filesystem.py:35-69` `resolve_paths`: `raw_data`, `data_analysis_recipes`, `gallery` must exist (`:53-66`); `cache` and `user_data` are created on demand. The five keys are required (`bootloader.py:367-384`).
- **`cache` is required and resolved but NO app code reads it** (grep): the stored tables go to `user_data/anchors`.
- **`locations.logs` exists nowhere** in code or config (only named as "not built" on the limits page).
- Shipped deployments: `local.yaml` user_data = `tmp/UI_TEST/user/`; demo = `tmp/DEMO/user/`; retest = `tmp/RETEST/user/`; pipeline_test = `tmp/pipeline_test/user/`; templates = `sessions/`.

## Under `user_data` (what would move into the one app-owned subfolder)
| What | Folder | Built at | Written at | Rebuilt by key, or user work |
|---|---|---|---|---|
| Tier 1 / Tier 2 / Tier 3 stored tables | `anchors/` (`<id>.parquet`, `__T2`, `__T3_<plot>`) | `bootloader.py:214`; names `orchestrator.py:36-44` | `orchestrator.py:638,662,760,854` -> `libs/transformer/src/transformer/anchor.py:121-187` (temp + `os.replace`) | rebuilt by key (key in the footer, `anchor.py:154`); swept at start `bootloader.py:213-235`, orphans `opening_build.py:171-199` |
| Audit tables | `audit_anchors/` | `home_theater.py:554` | `audit_run.py:451-453`, probes `:329,340`, trial files moved in `audit_trial.py:409` | derived by key; the steps themselves are user work held in the session |
| Trial folders | `audit_trial/<token>/` | `audit_trial.py:74,205-209`; `home_theater.py:623` | per trial | scratch; cleaned at start `bootloader.py:218-225` |
| Sessions | `_sessions/<key>/` (the folder name holds a colon) | `session_manager.py:334-337,393-406`; `server.py:148` | `assembly.json` `:439`; `t3_<ts>.json` `:619`; label `:899`; zip unpack `:738-827`; delete `:852-866`; a write probe `.write_probe` `:340-352` | USER WORK |
| Id logs | `_id_logs/<recipe id>.id_log.yaml` | `id_check_run.py:26,52-54`; `id_log.py:58-60` | `id_log.py:108-158` | the "I have read this" click is user work |
| Bundle imports | `_imports/<recipe id>/data/` | `bootloader.py:876-881` | `bundle_importer.py:260-320` | USER WORK |
| BLUEPRINT drafts | `_blueprint_drafts/<key>.json` | `blueprint_handlers.py:354` | `:137-163` (only with ghost save on) | USER WORK (unsaved drafts) |

## Writes OUTSIDE `user_data` (each needs a decision for "the app never writes in the user's own folders")
| What | Where | Code |
|---|---|---|
| Data Import: the uploaded file | the recipe's data file: an existing file, else the recipe's `source.path`, else `<raw_data>/<table>.tsv`; overwrite in place, no copy | place `orchestrator.py:207-219`; write `data_import_check.py:238-271` |
| Bundle import: the recipe copy | `<data_analysis_recipes>/<id>.yaml` | `bundle_importer.py:270,280-283` |
| Recipe upload (Ingest) | the recipes folder | `ingestion_handlers.py:45-51` |
| BLUEPRINT edits of a recipe, its fragments, groups and plots | the recipes folder | `blueprint_handlers.py:1190-1192,1494-1524,2625-2628`; `group_plot_manager.py:79,161-166` |
| BLUEPRINT "new recipe" | HARDCODED `config/data_analysis_recipes/pipelines/<slug>.yaml`, relative to the working directory: it ignores the deployment | `blueprint_handlers.py:2690-2707` (list at `:978` also hardcoded) |
| BLUEPRINT agent sessions | `<project_root>/agent_sessions/<uuid>/` (not a location key) | `agent_adapter.py:139-141,203-216,364-367` |
| Gallery index | `<gallery>/gallery_index.json`, at start when the Gallery is enabled | `gallery_manager.py:162-169,199-207` |

## Not on disk (in memory or a temporary directory that is removed)
The export bundle and its Quarto render; Test Lab outputs; the export fields store; the asset cache; Gallery sample work files; notifications.

## Start-up checks today
Existence of the three required locations (`filesystem.py:53-66`); the required key set (`bootloader.py:367-384`); writability is probed ONLY for sessions (`session_manager.py:340-352`) and the Gallery listing (`gallery_listing.py:57`); the Bootloader has no writability check.

## Not checked by the scout
Shiny's own upload temporary location; the system temp location; the `claude` CLI subprocess files; writes spelled with single quotes or mode variables may be missed by the grep; `libs/ingestion/.../excel_handler.py:49-93` (writes CSV to a given folder; no app caller checked); `audit_view.py:62` (what its `rmtree` removes).
