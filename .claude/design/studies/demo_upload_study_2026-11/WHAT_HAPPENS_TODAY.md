# The demo case "recipe first, data uploaded later": what happens TODAY

> **Outdated in part (note of 2026-11-29).** This study describes the app as it was on `dev` at 1136ab1a. The recipe gate it describes has changed: ADR-107 (ledger D-0760 to D-0768) checks the structure at start and the data when the recipe is chosen; a recipe is never removed from the list because of its data. The statements marked [OUTDATED] below are no longer true; the rest is kept as the record of the study.

Part 1 of the study. Read-only: nothing was built and no repository file changed (RAN: `git status --short` is empty after all runs). Code read on `dev`, head 1136ab1a. Every statement is labelled RAN (I ran it in the scratch folder), READ (I read it at file:line) or REASONED (my inference).

The ledger line that frames the study, D-0434 (2026-11-21, EVE, DECIDED), in full where it speaks of data: "Ok - that is again the user problem..the user outs the data on the file system it used then upload the correct ones - not out business to decide what the user needs to analyze ... To use the correct data q8.is your b except that the rule of file name date means that we do not need to copy the old recipe and give a new name because same name unlikely to happen. And yes writes are done where a user can write". The decision text itself says: "no copy, no kept folder, no archive, no new name". It is marked "Not built".

## 1. Overview (the answer in short)

The demo case is **NOT possible today**, for two separate reasons:

1. **[OUTDATED 2026-11-29, ADR-107: a recipe is never removed from the list because of its data; the data is checked when the recipe is chosen; a missing file waits and is named, a wrong file is refused as a file.]** **A recipe whose data files are not there is REJECTED at app start and cannot be selected.** It sits in the "rejected" list with the reason "dataset cannot be loaded ... No such file". It also does not come back when the data appears, until the app is restarted (RAN).
2. **Even with the recipe open, an upload does not create a new dataset or a new session by choice.** An upload overwrites the one file the recipe points to, with no copy of the old one (D-0434, as built). A new session appears by itself, because the session key contains a hash of the data (RAN). The user is never asked.

What does work today (RAN): uploading two tables at once and assigning each to its table of the recipe, with "all files or none" (a bad file writes nothing); the uploaded file's NAME does not matter; a byte-identical re-upload brings the old session key back.

The size is not a problem for the demo (RAN): 2,000 isolates (2 million pairs, 88 MB tab-separated) open and draw in about 10 seconds.

## 2. Step by step: what happens today

| Step of the demo | What happens today | Works / blocked / risky | Evidence |
|---|---|---|---|
| **[OUTDATED 2026-11-29, ADR-107: a recipe is never removed from the list because of its data; the data is checked when the recipe is chosen; a missing file waits and is named, a wrong file is refused as a file.]** App starts, recipe present, NO data attached | The load gate checks the recipe's structure and then READS the data files. Files missing: recipe goes to the rejected list, with its problems and a contact. | **BLOCKED** | RAN `tmpAI/demo_upload_study/boot_run.py`: available `['cg_mlst_demo']` (data present), rejected `cg_mlst_nodata` ("dataset cannot be loaded: Failed to read 'hamming_distance.tsv': FileNotFoundError"). READ `app/src/bootloader.py:454-471` (`_gate_one`), `:473-492`. |
| **[OUTDATED 2026-11-29, ADR-107: there is no periodic check and no reopening by itself; the data is read again when the user chooses the recipe again.]** The data appears later (user puts files in) | The gate is not run again for a data file that was missing at start. Only a change of a recipe file, or of a data file of a recipe refused at its OPENING, triggers a recheck. | **BLOCKED** until restart | RAN `recheck_run.py`: "recheck returns: [] \| still rejected". READ `bootloader.py:523-560`, `_gate_state` = recipe files only (`:204`). |
| **[OUTDATED 2026-11-29, ADR-107: a recipe is never removed from the list because of its data; the data is checked when the recipe is chosen; a missing file waits and is named, a wrong file is refused as a file.]** User selects the recipe | Only an available recipe is in the selector. A rejected one is listed under it with its reason. | Blocked (see above) | READ `rules_data_analysis_recipe_structure.md` 11a; `bootloader.py:667-682`. |
| Upload the small dataset (2 tables) in the Data Import panel | Possible when the flags allow: both tables can be assigned to the two `data_schemas` in one "Validate & Apply". The check reads each file fully with the engine's own reader. | **Works** (with `standalone`, `developer`, `qa`) | RAN `upload_sessions_run.py`: "GOOD ok? True written [...hamming_distance.tsv, ...additional_information.tsv]". READ `data_import_handlers.py:196-200` (all `data_schemas` offered when `data_ingestion_enabled`). |
| A bad file in the same Apply | Nothing is written, not even the good file. | **Works** | RAN: "BAD ok? False written []", "unchanged after refusal: True". |
| The file name (date, species) | Ignored. The file is written at the path the recipe declares (`source.path`), whatever the uploaded name is. | **Risky**: the "dated file name" idea of D-0434 is not what the code does | RAN: uploads `20261101_Ecoli_*.tsv` landed on `raw/small/hamming_distance.tsv`. READ `orchestrator.py:182-215` (`locate_dataset_file`, `file_place`). |
| Session of the small dataset | A session key = recipe hash + data hash is made by the app by itself, and an assembly record is written without asking. | Works, automatic | READ `home_theater.py:2013-2075` (`_sync_session_provenance`); `session_manager.py:345`. |
| Upload the large dataset for the same recipe | The two files of the small dataset are REPLACED on disk. The data hash changes, so the session key changes: a second session appears by itself. The user is not asked "update this session or start a new one". | **Risky / against the decision** that it is the user's choice | RAN: SMALL key `ed455052e7ba:775f2013ce39`, LARGE key `ed455052e7ba:6102f4cd751f`; both listed in `scan_sessions`. |
| Go back to the session of the small dataset | The panel lists both sessions (label, `Batch: <8 hex> . N save(s)`, date). Restore applies the steps to whatever data is on disk now (the large one) and only shows the warning "Session was saved against a different data batch". It does not switch the data. | **Risky** | READ `session_handlers.py:612-632` (warning), `:684-707` (steps put into `home_state` anyway); `session_handlers.py:218-262` (card). Restore picks nothing about files. |
| Steps added afterwards | They are saved under the key of the CURRENT data (the large one), so steps made on the small data can end up in the large data's session. | **Risky** (silent mixing) | READ `audit_stack.py:1122-1141`. REASONED from there. |
| Go back by uploading the small files again by hand | Byte-identical files: the old key comes back, the old session matches ("fast path"). | Works, fragile | RAN: "key after re-upload == old small key: True", `restore_t1t2: fast_path`. |
| The "same" file with one difference | One added byte, or Windows line endings: another hash, another session. | **Fragile** | RAN: "one added byte -> key differs: True", "CRLF line endings -> key differs: True". |
| Stored tables when going back | One stored file per table NAME, valid only while its key matches. Small, large, small: each switch rebuilds the table. Tables are not kept per session. | Works, slow for big data | RAN `anchor_swap_run.py`: after "large", "small back" printed "materialize_tier1 START" (rebuilt), not "valid (key match)". READ `orchestrator.py:806` (`<anchors_dir>/<target>.parquet`). |
| File missing when restoring | The data hash is made only from the files that exist; a missing dataset is left out. So "no file" gives yet another key (new session), not a "source missing" message. | Risky | RAN: "restore_t1t2 file absent: new_session". READ `orchestrator.py:892-903`. |

## 3. Question 1 in full: a recipe with NO data present

**What happens (RAN, scratch recipe `work/recipes/cg_mlst_demo.yaml`, a pair table "Hamming distance" plus a table "Additional information", no join).**

- With data present: structure check passes, data check passes (no problems). The recipe is "available".
- With the same recipe pointing at a folder with no files: `validate_data_analysis_recipe` finds NO structure problem (`STRUCTURE problems: []`), but `validate_data_analysis_recipe_data` returns two problems ("dataset cannot be loaded"). `Bootloader._gate_one` (READ `bootloader.py:462-466`) turns any problem into a rejection. Then `rejected_data_analysis_recipes` holds it and `available_data_analysis_recipes` does not. RAN with a real `Bootloader` on a scratch deployment (`boot_run.py`).
- Also: if literally every recipe is rejected, HOME shows the "no usable recipe" empty state (READ `rules_data_analysis_recipe_structure.md` 11a, issue #38).

**[OUTDATED 2026-11-29, ADR-107: a recipe is never removed from the list because of its data; the data is checked when the recipe is chosen; a missing file waits and is named, a wrong file is refused as a file.]** **So the answer is yes: such a recipe is rejected and not selectable.**

**What would have to exist for "recipe open, no data yet: upload"** (findings, not a design):

1. **[DONE 2026-11-29, ADR-107: the data check no longer refuses the recipe; missing and wrong files are told apart by whether the file is there.]** The gate has two checks that are already separate functions: structure (`validate_data_analysis_recipe`) and data (`validate_data_analysis_recipe_data`), and `_gate_one` already runs them one after the other (READ `:458-466`). Today the second one refuses. For the demo case the missing-file problem would have to be told apart from the other data problems (a column missing, a type that does not fit) and not refuse. This is the smallest change that unblocks the opening of the recipe. REASONED.
2. Once open without data, everything downstream reads data: the opening build (`opening_build.run_opening`: builds every table, draws every plot), the id check, `data_import_handlers` listing (`orchestrator.get_source_files` leaves out datasets with no file, READ `orchestrator.py:892-903`), the session provenance (`new_dbh = ""` when no file: no session is written, READ `home_theater.py:2022-2023, 2059`). Each needs a plain "no data yet" state. Not checked beyond reading.
3. The recheck after an upload: the gate would have to look at the data files of a recipe that has none (READ `bootloader.py:523-560`; today only `_opening_watch` holds data files).
4. Related task `HOME-NO-RECIPE-AT-START` (READ `.claude/tasks/tasks.md:859`, NOT BUILT): it is about HOME starting with no RECIPE selected. It does not solve this. It is a different case (recipe chosen, data absent). Both touch `get_default_data_analysis_recipe` and the readers of `safe_input(input, "data_analysis_recipe_id", ...)`, so they should be planned together. REASONED.

**The Data Import gates (READ `rules_app_features_flags.md` Group C; `data_import_handlers.py:107-200`).**

- The Data Import panel is writable only when `testing_mode: true` in the app features file (else it shows the paths read-only, "set by the deployment configuration").
- `metadata_ingestion_enabled` alone: one file input, only the dataset `metadata_schema` can be assigned (the code says "Only metadata schema is replaceable via metadata_ingestion_enabled alone", `:183-186`). `data_ingestion_enabled` as well (needs `import_helper_enabled`): any `data_schemas` table can be assigned, several files at once. So the contract sentence "What is NOT replaced: raw instrument data" (`ui_implementation_contract.md` section 9, last paragraph) is not what the code does when `data_ingestion_enabled` is on; section 10 describes that case. A `app_features_override: {data_ingestion_enabled: false}` of the deployment switches it off.
- D-0439 (DECIDED): "how data reaches the app is basically defined by the configuration at deployment" and the browser upload is option B of the review session; D-0440 (DECIDED): "Yes off unless deployment place required it., the pick a place from declared place (was already in place in home, except we had only one place).but was working nicely". Both are "Not built" as the deployment specification. Today the upload is controlled by the app features flags, not by a declared upload place (READ the two lines; the Data Import code has no "declared upload place").

**Shipped files the demo could use as they are (READ the yaml files, flags listed above).**

| File | Upload of two tables | Needs for the demo |
|---|---|---|
| App features `standalone`, `developer`, `qa` | Yes (`import_helper`, `data_ingestion`, `metadata_ingestion` all true, `testing_mode: true`) | `standalone` has the audit and export on, no Test Lab; this is the closest. |
| App features `pipeline-exploration-advanced` | Only the metadata table (`data_ingestion_enabled: false`) | Not enough. |
| Deployment `config/deployment/local/local.yaml` | `data_lookup` default (recipe path), `raw_data: assets/test_data/` | Its recipes point into `assets/test_data`: an upload would overwrite repository test data. A deployment of its own with a writable `raw_data` and a recipe whose `source.path` is in it is needed (as my scratch deployment does). |
| Deployment `pipeline_test` | `data_lookup: by_dataset_id`: Data Import REFUSES ("The data of this deployment is delivered by the pipeline", READ `data_import_check.py:49-52`) | Not usable. |
| Deployments `demo/web-demo`, `demo-vetinst` | Their app features have no upload | Not usable for the upload scene. |

## 4. Uploads (question 2) in short

- Two non-metadata tables can be assigned to two `data_schemas` in one Apply: RAN, yes. The check is the ingestion's own full read; exact `original_name` headers; types; every row. A bad header gives "Column(s) ['isolate2'] declared in input_fields ... not found in the source file (expected file headers: ['Isolate2'])" and nothing is written (RAN).
- The accepted extensions: `.tsv` only is accepted as the stored format; `.csv` and Excel are refused with a plain line (READ `data_import_check.py:100-119`). So her converted `.tsv` files are right; the `.tabular` extension is not offered by the file input (`accept=[".tsv",".csv",".xlsx",".xls"]`, `data_import_handlers.py:140`): the conversion step of her notes must give `.tsv`.
- Place: the declared `source.path`; if no file exists there yet, `file_place` still returns that declared path (READ `orchestrator.py:212-215`), so the first upload CREATES the file there. RAN indirectly (files were created at the declared path). With `by_dataset_id` it is `<table id>.tsv` in `raw_data`, but Data Import refuses that lookup.
- A recipe imported from a bundle: refused (PROVISIONAL, `data_import_check.py:42-47`).
- Upload size limit: I found none. The app's `App(...)` call has no limit (`app/src/main.py:33`), the deployment files and app features hold no such key (RAN grep, no hit), and Shiny 1.6.0's upload code (`shiny/_fileupload.py`) has no size check (READ; the 16 MiB `ws_max_size` of `shiny run` is for websocket messages, not uploads; REASONED, not tested with a browser). A web server or proxy in front of the app may have its own limit: NOT checked.

## 5. Sessions (question 3) facts

- The data batch hash is the hash of the CONTENT of every data file of the recipe (not the path), sorted by table id, hashed again (READ `cache_keys.py:140-153`; `session_manager.py:333-342`). The recipe hash is the hash of the recipe file set (`session_manager.py:320-327`). The key is the first 12 characters of each (`:345-350`).
- A session folder is `<user_data>/_sessions/<key>/` with `assembly.json` (recipe id, hashes, `source_files` with path and sha256 of each file, `label`) and `t3_<time>.json` for each Apply (the steps) (READ `session_manager.py:364-436, 525-585`). The stored TABLES are NOT per session.
- Label: assembly.json holds a free-text label, empty by default, editable in the panel (READ `session_handlers.py:226-236`). Two sessions of one recipe differ in the card by the 8-letter batch hash, the number of saves and the last save time.
- The session of "large" data written by the app: automatic, at each provenance sync (READ `home_theater.py:2059-2075`). The steps of a restored session are put into HOME's state without asking which data they were made on (READ `session_handlers.py:684-707`).

## 6. Size (question 5), RAN, `size_run.py`, this machine (load about 8-9, other work running)

Synthetic pair table (integer distance, 8 columns written, 3 declared and read) built with the real opening (`run_opening`: tier 1, tier 2 of an isolate reshape, every plot drawn once) and the real plot engine. A pair-histogram of all pairs and an isolate-histogram after a tier 2 (unpivot of the two isolate columns, then unique).

| Isolates | Pairs (rows) | TSV on disk | Opening in total | Pair histogram draw | Peak memory (whole process) | Warning of 1,000,000 rows |
|---|---|---|---|---|---|---|
| 12 | 66 | tiny | 2.0 s | 1.2 s | 218 MB | no |
| 200 | 19,900 | 0.9 MB | 3.5 s | 1.0 s | 269 MB | no |
| 1,000 | 499,500 | 22 MB | 2.8 s | 1.4 s | 590 MB | no |
| 1,500 | 1,124,250 | 49.5 MB | 5.2 s | 2.2 s | 913 MB | **yes** (text says it may take long; "nothing is refused") |
| 2,000 | 1,999,000 | 88 MB | 10.4 s | 5.3 s | 1,387 MB | **yes** |

A tile heatmap (one tile per pair) is MUCH slower than the histogram: 500 isolates (124,750 tiles) 16 s; 1,000 isolates (499,500 tiles) 25 s (RAN, with a drawing of the tile proof; whole opening 27 s). I did not run it above 1,000.

The stored table is small (2.6 MB for 2 million pairs: the compression is strong on these synthetic integers; real data may be larger). The warning (D-0363, `opening_build.LARGE_PLOT_ROWS = 1_000_000`, READ `opening_build.py:36`) fires ABOVE one million rows per plot: about 1,415 isolates for a plot of every pair. Reading and drawing from the browser (HOME tables, the data grid, the browser's own memory) was NOT measured.

What the demo can safely show (REASONED from the numbers): up to about 1,000 isolates for a heatmap of every pair, about 2,000 for a histogram or a summary plot. Above that, a recipe that counts or aggregates first, as the warning text suggests.

## 7. What the owner should provide (question 6)

- Files: for each dataset two tab-separated, UTF-8 files: the Hamming distance table and the "Additional information" table (as already converted by her lab script; header names exactly as the recipe's `original_name`, case counts). Small dataset and large dataset: four files.
- Where: `tmpAI/demo_upload_study/real_case/small/` and `.../large/` (git-ignored: `.gitignore:37` has `tmpAI/`). Her recipe (the draft she builds on the small set) in `tmpAI/demo_upload_study/real_case/recipe/<name>.yaml` (and its `!include` folder). Agents may read these files (the `.aiignore` only keeps `*.tsv` out of the automatic context, "The AI can still explicitly read any file with the Read tool").
- Whether agents may read the real data at all: **her decision**. If it is real surveillance data that must not leave her control, say so; then a synthetic copy with the SAME headers, the same column types and a similar number of rows is enough for the study. My `make_data.py` makes one if she gives the header lines only.
- Useful to say in one line: how many isolates each dataset has, and whether the pair table holds each pair once (i < j) or twice (see question 7).

## 8. Other things that block or embarrass the demo (question 7: flagged, not solved)

1. **The pair table and the id completion (RAN, `ids_run.py`).** The id rules want one table column marked `is_entity_id` (here `isolate1`). When every pair is written once (i < j) the last isolate appears only in `isolate2`. The completion then ADDS a line for it to the pair table, with empty distances and the marker column true ("missing in original table"). In my 12-isolate scratch table: 66 pair lines became 67. That line is real in the table the plots read, and the warning block appears in HOME. The recipe maker can see it (the marker), but a scientist could be surprised by an "isolate with no pairs". Decision needed on how a pair table declares both isolate columns as ids. The rules of `rules_data_analysis_recipe_structure.md` section 13 know one id column per table. NOT solved.
2. **No metadata table needed.** The recipe passed the structure and data checks with no `metadata_schema` and no join (RAN). If "Additional information" is declared as the metadata (`metadata_schema`), section 13/14 rules apply (a left join from the data table in tier 1, J16; S10 only refuses metadata with NO other table; J17 refuses a metadata listed in a join without a step). NOT run: her note says the two tables are combined in T1, so the join would be a real test.
3. **The recipe's `source.path` names ONE file.** The recipe is "built on the small dataset" with its path. The large dataset's upload replaces that file. Nothing in the recipe says "small" or "large". A recipe with `by_dataset_id` finds `<table id>.tsv` instead, but Data Import refuses that deployment.
4. **The warning "different data batch" at Restore is the only protection** against steps made on the small data being applied to the large one (section 2). Combined with the fact that the app writes the new session without asking, this is the central gap against "the user's choice".
5. **A recipe rejected at start also hides its reason from a non-expert:** the rejected block shows the engine's English "FileNotFoundError ... os error 2". Wording not checked in the browser.
6. **Her demo notes mention `.tabular` files** converted by the lab script: the Data Import file input accepts `.tsv`, `.csv`, `.xlsx`, `.xls`; a `.tabular` file cannot be chosen from the list (READ `data_import_handlers.py:140`).

## 9. Facts the options of part 2 will need (where things are, no options here)

- Path of a data file is resolved in `DataOrchestrator.locate_dataset_file` and `file_place` (`app/modules/orchestrator.py:182-215`); the declared path is `source.path` (`_declared_path`, `:203-205`); a bundle import reads `<imports_dir>/<recipe id>/data/<table>.tsv` (`:175-180`). `get_source_files` (`:892-903`) leaves out a table with no file.
- The key: file hashes `dataset_file_hashes` (`app/modules/cache_keys.py:140-148`), batch hash `batch_hash_of` (`:151-153`), session key `SessionManager.compute_session_key` (`session_manager.py:345-350`); table keys per table are made from the files each table reads (`orchestrator.py:_plot_key_now`, `compute_data_analysis_recipe_keys`).
- The session records its source paths and hashes in `assembly.json` (`session_manager.py:420-435`); written by `write_assembly_ghost`, called automatically by `_sync_session_provenance` (`app/handlers/home_theater.py:2059-2075`); the steps are written under the current key at Apply (`app/handlers/audit_stack.py:1122-1141`).
- Restore compares: recipe hash and data hash, warnings only (`app/handlers/session_handlers.py:608-632`); refuses another recipe id only (`session_manager.session_recipe_refusal`, `:247-265`, D-0317); `restore_t1t2` looks the key up (`session_manager.py:465-520`).
- The write: `store_all` in `app/modules/data_import_check.py` (copy next to the place, then `os.replace`, all or none); the refresh: `refresh_replaced` drops `<anchors>/<table>.parquet` and the cached anchor.
- Stored tables: `<anchors_dir>/<table>.parquet`, one per table name, valid while the key in its footer matches (`libs/transformer/src/transformer/anchor.py`; `orchestrator.py:806`); Tier 3 `tier3_path_for`.
- The gate: `Bootloader._gate_one`, `_validate_data_analysis_recipes`, `recheck_changed_data_analysis_recipes`, `_opening_watch` (`app/src/bootloader.py:454-560`); the two check functions `validate_data_analysis_recipe` and `validate_data_analysis_recipe_data` (`app/modules/data_analysis_recipe_validator.py:402, 495-571`).
- Decisions to bring to the options page: D-0434 (no copy, no archive, no new name), D-0302 ("pending steps are not saved"), D-0439 and D-0440 (deployment decides how data reaches the app; upload off unless the deployment declares a place), D-0635 (options to her with the overview first, one table with pros, cons and recommendation).

## 10. What was NOT checked

- Nothing in a browser: no `shiny run`, no real upload through the file input, no Playwright. The HOME screen behaviour (the rejected list wording, the Data Import panel, the session panel cards, the restore notices) is READ, not seen.
- The real owner data and her real recipe: not available. All tests use synthetic data and a scratch recipe I wrote.
- A join between the two tables, a metadata table declaration, a tier 3, a `geom_tile` over more than 1,000 isolates, memory of the browser and of the data grid.
- A web server or proxy limit on upload size; the behaviour of Shiny with a very large upload over a slow link.
- Whether the audit steps of a session made on the small data fail or silently apply on the large data (the Restore code applies them; I did not run an audit step across datasets).
- The `export` of an audit across a data change (the export key check, READ `export_handlers.py:275`, refuses an export when the keys of the open view and the keys now differ; not run).

## 11. Scratch files (all under `tmpAI/demo_upload_study/`)

`make_data.py`, `gate_run.py`, `boot_run.py`, `upload_sessions_run.py`, `anchor_swap_run.py`, `ids_run.py`, `recheck_run.py`, `size_run.py`, and the folder `work/` (scratch recipes, a scratch deployment `work/deployment_scratch.yaml`, scratch data, scratch user data and anchors, about 170 MB).
