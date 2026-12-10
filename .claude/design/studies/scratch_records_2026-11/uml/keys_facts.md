# Keys and hashes of HOME and the audit: facts from the code (2026-11-26, read at file:line, verified by reading; not run)

Paths relative to the repository root. B = BUILT, D = DECIDED not built, N = NOT DECIDED.

## Inputs
- Recipe file set hash R (`data_analysis_recipe_sha256`): `relative_path:sha256` lines of the entry file and every include, sorted, hashed again. `app/modules/cache_keys.py:340` (`data_analysis_recipe_fileset_hash`), set at load `cache_keys.py:517`. B.
- Data file hashes: sha256 of the bytes of each source file, `MISSING:<id>` when no file. `cache_keys.py:140` (`dataset_file_hashes`). Read once per `compute_data_analysis_recipe_keys` (`orchestrator.py:221-240`). B.
- Data batch hash D (`data_batch_hash`): `id:hash` lines in sorted id order, hashed again. `cache_keys.py:151` (`batch_hash_of`); empty string when no file (`cache_keys.py:482`). B.
- Engine fingerprint E: `ENGINE_CACHE_VERSION` ("6") + installed polars + transformer versions. `cache_keys.py:81, 130`. The plot engine and the plotnine version are in NO table key (D-0240). B.
- Effective data engine of each tier: an argument of that tier's key. `cache_keys.py:172-188, 249-290, 300-303`. B (D-0240).
- Ids that take part in the completion: `plan_material(raw)` (id declarations and `completion` blocks) joins the `rC` part and its data files join the `dC` part of every table that reads a table that takes part. `cache_keys.py:262-288`. B (D-0613).

## Table keys (a series of labelled parts, 32 hex characters each, joined by "."; ADR-101, D-0025)
- Part: `key_part(label, material)` = `label-` + first 32 hex of sha256. `cache_keys.py:114`.
- T1 key = `E . rC . dC . [a1]`. `cache_keys.py:292` (`tier1_key`). rC = definition of the table and of everything upstream (recipe graph) + the shared top-level parts + completion material (`cache_keys.py:249-290`); dC = canonical hash of the files the table reads (all files when coarse); a1 only when an `audit_steps` list holds a step at tier 1 of the table or upstream. A table that reads no source table, or a recipe whose graph cannot be drawn, gets the coarse part (the whole recipe, every file). B.
- T2 key = `key(T1) . [s2] . [a2]`; empty tier 2 and no audit: the T1 key itself. `cache_keys.py:300, 305`. B.
- Key of the table a plot reads = `key(T2) . [s3] . [a3]`; a plot with neither reads its T2 table: same key. `cache_keys.py:321, 327`; `DataAnalysisRecipeKeys.plot_key_of` `cache_keys.py:460`. B.
- Audit parts a1, a2, a3: the audit operations of the tier (step without `id`, `audit_comment`, `comment`; NON_OPERATION_KEYS `libs/utils/src/utils/audit_copy.py:64, 101`), in list order, NO position among the author's steps. `cache_keys.py:224, 234`. B. A copy with no audit step has exactly the keys of its original.
- Stored in the footer of the Parquet file: `sparmvet_tier1_key`, `sparmvet_tier2_key`, `sparmvet_tier3_key` (`orchestrator.py:28-32`), `sparmvet_cache_version` (`cache_keys.py:97`), and the old name `sparmvet_decision_hash` (same value; `libs/transformer/src/transformer/anchor.py:154`; its retirement is D-0345, not built). B.
- Checked: a stored table is served only when the key in the footer of the very file that is scanned equals the key now (`anchor.py:109` `read_anchor_if_key`; T1 `orchestrator.py:568`, T2 `orchestrator.py:718`, T3 `orchestrator.py:820`). Not equal: the stored file is removed at once (`orchestrator.py:580-581, 722, 825`), a table with no tier-2 steps removes its stale T2 file (`orchestrator.py:563`), a plot that lost its tier-3 steps removes its T3 file (`orchestrator.py:810`). B.
- Last check before a table is stored (STALE-KEY-STORE-1): the key is computed again; when the recipe or the data changed while the table was built, the table is returned, not stored, and the caller is told (`orchestrator.py:415-440`, `write_anchor(..., still_valid=)` `orchestrator.py:638, 662, 760, 854`). B.
- Start of the app: every stored table whose footer lacks the current cache version is removed, one notice (`app/src/bootloader.py:213-226`, `anchor.py:60`). B (D-0240).
- The T3 table of a plot with its own tier-3 steps is stored by its key (`orchestrator.py:820-855`, D-0343). B.
- Opening of a recipe: `build_plan` lists every table with its key (`app/modules/opening_build.py:89`); a later open with equal keys reads the stored files and builds no table; every plot is drawn again as the proof (nothing stored). `opening_signature` = (recipe id, R, D) (`opening_build.py:104`, used `app/handlers/opening_handlers.py:106`, `home_theater.py:1161`). B (D-0326, D-0335).

## The session
- session_key = `R[:12] : D[:12]`. `app/modules/session_manager.py:345`. B.
- `assembly.json` holds R, D, session key, per source file path and sha256, parquet paths, `schema_version` (SESSION_FORMAT_VERSION = 5, `session_manager.py:229`). Every reader refuses another number (D-0312). B.
- T3 ghost `t3_<time>.json` holds R, D, the audit steps by place, and `t3_audit_steps_sha256` = canonical hash of {audit steps by plot, plot overrides} INCLUDING reasons, ids and dates of the nodes (`session_manager.py:577`). B. Checked at Restore only against itself (a file edited outside the app gives a warning), `app/handlers/session_handlers.py:650-668`. B.
- Restore: another recipe id is refused (D-0317, `session_manager.py:247`, `session_handlers.py:591`); another R with the same id: a warning that does not block (`session_handlers.py:598-606`); another D: a warning that does not block (`session_handlers.py:608-617`); a missing key is said, not skipped (`session_handlers.py:619-`). B.

## The audit
- Committed audit steps are nodes with a `place` (T1:<table>, T2:<table>, T3:<plot>). `PlaceAudit.run_of` builds the audit copy (`utils.audit_copy`) and runs it (`app/modules/audit_view.py:42-66`, `audit_run.py:366`). The memo of a run is keyed by (recipe id, R, D, `nodes_signature` = id, place, kind, params of each node, NOT the reason) (`audit_places.py:254`, `audit_view.py:60`). B.
- The audit copy is a recipe in memory: `loaded_from_resolved` gives it `data_analysis_recipe_sha256 = canonical_hash(resolved dict)` (`cache_keys.py:422`, PROVISIONAL: the identity of a copy written to a file is not decided). Its keys are made with the same functions as the original's (a1, a2, a3 included). B.
- Per table: key of the copy equal to the original's: read from the original's stored table; different: built into the audit's own folder `<user_data>/audit_anchors` (`audit_run.py:59-61, 205-226`; `home_theater.py:520`); a table that is the original's again is taken out of the audit folder at once (`audit_run.py:331`). B.
- A plot of the copy: equal keys: same table; different keys: the two tables are built and compared by CONTENT (`audit_run.py:309-323`, ADR-101 point 6). No content hash is computed or stored: the frames are compared (`DataFrame.equals`). B (the comparison); the content hash `c` itself: not built.
- The Tier 3 table of a copy is stored nowhere (`orchestrator.py:808-818`, PROVISIONAL). B.

## The export
- Key check before an export: R and D now against the keys of the open view, then the Tier 1 key of each table in scope (a table plots read and tables no plot reads). Different: nothing is exported; the zip holds only `EXPORT_NOT_CREATED.txt` (`app/handlers/export_handlers.py:257-281, 1062-1070`); also checked during the build (`export_handlers.py:329-337`, `2498`). The Tier 2 key, the plot key and the audit keys are NOT compared separately (R covers the recipe). B.
- Recorded in `effective_run.yaml` (written in every export, `export_handlers.py:1747-1777`): R, D, `t3_audit_steps_sha256` (canonical hash over the committed audit steps WITH reasons, and plot overrides; `export_handlers.py:202`), engine fingerprint E, containerized, image_ref, uv.lock sha256 (None when no `uv.lock`: `export_handlers.py:217-221`), git commit, software versions, data source paths, engines, seeds. B.
- Recorded in README.txt and report.qmd: per table `tier1_key`, `tier2_key`, and the key of the table of a plot with its own tier-3 steps (`export_handlers.py:1970-1980, 2356-2360`); in the metadata of every picture and table file: R, D, `decision_hash` (= tier 1 key), tier1/2/3 keys (`export_handlers.py:439-444, 475-480`). These are the ORIGINAL's keys; the keys of the audit tables (a1, a2, a3) are NOT recorded. B for the original, nothing for the audit keys.
- NOT in the export (checked: no such code): a sha256 per data file, a sha256 per recipe file, a content hash `c` of a frame, a steps hash `A` without reasons, a record hash `Rec`, a hash of the audit recipe `AR` (grep of `export_handlers.py`: hashlib is used only for uv.lock). The audit recipe `audit_recipe/<id>_audited.yaml` is written (`export_handlers.py:1638-1655`) but no hash of it. D-0333 (hash in the run file), D-0331 (tamper check at reopening): DECIDED, not built.
- Id log: `id_log.yaml` of the export holds the fingerprints (R, D) of the log entries (`app/modules/id_check_run.py:72-92`). B.

## The import (`app/modules/bundle_importer.py:120-195`)
- Four legs, never blocking: data (hash of the bundle's data files against D, `:130`), engine (this machine's fingerprint and git commit against the bundle's, `:144`), recipe (only when the original recipe with that id is local; else not checked, `:159-180`), t3_steps (always `not_checked`, the value is only reported, `:186`). Nothing checks the keys of the nodes part by part. B for the four; NOT built: per-part node keys, AR, Rec, A, files and attrition.

## The ids
- `app/modules/id_check_run.py:57-70`: the three checks of the ids at the opening write an entry with R and D of the opening into `<user_data>/_id_logs/<recipe id>.id_log.yaml` (`libs/utils/src/utils/id_log.py:63, 124-145`): a new `checks` entry only when R or D differs from the last entry; the click "I have read this" is an entry of kind `read` with the same R and D (`id_log.py:147`). The read state is per R and D. B (D-0582, D-0613). It uses the same R and D as the table keys but decides nothing about tables; the table keys read the id declarations and data files of the tables that take part (above). So: a separate small chain that shares R and D.

## Contradictions found (not edited)
1. `.claude/rules/rules_data_engine.md` Tier 3 "Execution (built)" says "today it is not stored"; the code stores the T3 table of a plot with tier-3 steps (`orchestrator.py:820-855`, D-0343). Same file, line 12 ("Built so far (audit parts)"): says each audit operation has "its position among the original steps of its list" and "No screen uses them yet"; the code has no position (`cache_keys.py:224-231`) and HOME uses the keys (`audit_view.py`, `home_theater.py:520`).
2. `.claude/knowledge/architecture_decisions.md` ADR-101 and `.claude/design/home_evidence/home_hash_model_2026-11-12.md` section 5 say Eve decided `c`, `A`, `Rec`, `AR` (point 4: "the record hash Rec with reasons"); the ledger line D-0025 does not carry them, and D-0333 and D-0331 carry only the audit recipe hash. Under the rule of D-0159 (ledger only) they are NOT DECIDED in the ledger sense.
3. `.claude/rules/ui_implementation_contract.md` section 12d: the formula (line 530) says `session_key = R[:12] + ":" + D[:12]`; the two JSON examples (lines 553, 586) show `"session_key": "my_pipeline_v2:c4d29e1a3f80"` (a recipe id before the colon).
4. `t3_audit_steps_sha256` (ledger-less field of ADR-097) hashes the steps WITH reasons, ids and dates; the models called it "A" (without reasons) in DM-KEYS. The built hash is closer to `Rec` without the event log.
5. `sparmvet_decision_hash` is still the footer key and the picture metadata name `sparmvet:decision_hash` although ADR-101 and D-0025 retire `decision_hash` (D-0345 says when: with the bundle texts of the audit export, not built). Not a contradiction of the code, but ADR-101's "retire" reads as done.
6. ADR-101 "Status" line says NOT BUILT; its note above it (2026-11-20) says built. The status line is stale.

## The old DM-KEYS family: what is stale (details in the report)
- DM-KEYS: E described as data engine + plot engine versions; code: cache version + polars + transformer + the effective data engine of each tier; plot engine in no key. Audit parts a1-a3 drawn "not built": built for the copy. `A`, `Rec`, `AR`, `c` drawn as if decided and available: not built.
- DM-KEYS-CHAIN: "AUDIT RUN: TO BUILD": built. Key letters illustrative only.
- DM-KEYS-USE: initials, event log, "undo states", `Rec`, `AR`, per-part import check: not built; "R, D, E and the node keys" at export: the code compares R, D, Tier 1 keys.
- DM-KEYS-EXPORT: tagged `implemented` but draws sha256 per file, `AR`, `A`, `Rec`, `c`, attrition, per-node-part leg: none built.
