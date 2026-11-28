# A session is a register (design; slice S1 built, the rest NOT built)

**Status (2026-11-28).** The owner decided the register, the storage and the app-owned folder through channel blocks M721 to M732 (reformulated by the review session; where a block number is not known to the builder this page says "relayed 2026-11-28, block to follow"). **S1 is built** on branch `task/register-s1`: the register, the audit link, steps that cannot mix across datasets, the reopening notice, the default label (section 11 lists what differs from the design). **Every other slice is a design, nothing of it is built.** Ledger lines are not written by this page: the ledger line for D-0434 (reopened) and for each decision of the table below is owed to another job. Nothing here is open for the owner (section 10).
**Tags:** DECIDED (the block is named, or "relayed 2026-11-28, block to follow"), PROVISIONAL (the builder's: names, numbers, thresholds, words; she may change them). **Evidence words:** READ (file:line), REASONED, RAN.
**Replaces in the plans:** the carried steps of D-0700 (M722), the option E (today plus the guard) as the end state, the key-named session of the contract section 12d, and the "re-place the data at the recipe's path" of the first form of this page (her direction of 2026-11-28 is to read by hash). **Reopens D-0434** ("which data is analysed is the user's problem, not the app's business"; "no copy, no kept folder, no archive, no new name") COMPLETELY: there is no "replaced for good" any more; **a ledger line is owed.** **Untouched:** D-0302 (only applied steps are saved), D-0312 (older session files refused, never converted), D-0317.

## 0. Every decision, with its block

| # | Decision | Block | Built |
|---|---|---|---|
| 1 | **A register per main dataset**, with an explicit link from each audit to its original session (`audit_of`) and to the data it was made on. Other main data is another session; only the metadata has versions inside a session. | M727 (her answer "A", "but unsure"); M722, M723, M726 | S1 |
| 2 | **One audit per original session on screen**, stored so that several can be added later without a format change: `audits` is a list of any length. | relayed 2026-11-28, block to follow (the coordinator's relay of her answer) | S1 (a test reads two audits) |
| 3 | **Steps never mix across datasets** and a Restore uses the data that were used; a mechanism takes a change of data into account. | M721 | S1 (live and Restore), the data itself comes back with S5 |
| 4 | **The metadata is updatable inside the same session**: ids checked again, a new id refused and named, the update never blocks and says it is not complete; every step applied again, rows re-measured, a step that cannot run is red and set aside. | M723, M724, M725 | S1 records the version only; the rules are S7 |
| 5 | **Storage of the data: a copy at upload into the app's own store `data_hashed/`** (name PROVISIONAL), read by hash, an index, the hash verified at every read; the app NEVER replaces or deletes a file the user put in his folder; no permission change; a stored file deleted by hand makes Restore refuse plainly, naming the file. D-0434 reopened (ledger line owed). | relayed 2026-11-28 (her direction), M729 | S5 |
| 6 | **One app-owned root subfolder** (name DECIDED by the owner, relayed 2026-11-28, block to follow: `SPARMVET-VIZ_APP`) inside the user's place, with a README, holding EVERYTHING the app writes there: `data_hashed/`, the sessions, the stored tables, the id logs, the audit and trial folders, the imports, the BLUEPRINT drafts, the user's own recipes. Nothing else is written in the user's folder. It moves with the session format change (no migration). | M729 | S2 |
| 7 | **The recipe snapshot**: the recipe's files with resolved includes are kept by hash in the store; the register points to it; a Restore uses the recipe that was used; a fix reaches an old session only through an explicit "update to the current recipe" act that re-runs like the metadata update. | M730 (with M727 to M729) | S6 (the act with S7) |
| 8 | **Retention by hand with a growth warning**: a stored data file or snapshot is deleted only when no session refers to it, i.e. when the user deletes the session (the confirmation names the files only that session used, with size and date); the app WARNS that the stored sessions and data are growing; the maintenance panel (sortable list, multi-select delete) comes LATER. | M731 | S3 (warning, cards), S5 (deletion), S11 (panel) |
| 9 | **The same recipe on the same main data reopens the same session**; the app says so once in plain words and explains that to start fresh the user deletes that session and loads the data again. NO "start a fresh session" button. More than one such session is an error told plainly. | relayed 2026-11-28, block to follow | S1 |
| 10 | **The label is the user's link to a session**: a meaningful default (the recipe's name as shown, the main data file names and dates; nothing invented), editable; the audit is shown as **"Audit of <label>"**; hashes never identify data alone (file name and date first, the short hash after). | relayed 2026-11-28, block to follow | S1 (default label, audit name derived at display, wording of the refusal) |
| 11 | **The id log is per session**, an entry per data version and metadata version, inside the session's folder; the "I have read this" click is recorded there; the export carries it as today. | relayed 2026-11-28, block to follow | S9 |
| 12 | **`who` is reserved** on events and audits: "not recorded" until initials are typed once per session ("typed in the app, not checked"). | relayed 2026-11-28, block to follow (the audit-log design page, channel block M712) | S1 (the field), the input is the audit-log job |
| 13 | **Recipes written by the app go to the user's own recipes area** inside the app-owned folder; the deployment's recipes folder is only READ; the app reads recipes from TWO places (common and the user's own, marked); a clash: the user's own wins and is marked. Designed elsewhere. | relayed 2026-11-28, block to follow (answers D-0394 in part) | separate job |
| 14 | **The unused `cache` location key is removed** (deployment files, checks, docs); the stored tables live under the app-owned folder; a faster-disk key may come back later by a deliberate decision. | M732 | S2 |

## 1. Overview

1. A **session** is a **register**: a file `session.json` in a folder named by a **stable id** that never changes (`s_<time>_<6 hex>`), not a key made of hashes (the old key was the first 12 characters of the recipe hash and of the data hash, `session_manager.py` before S1). The register holds the recipe, ONE main dataset, the versions of the metadata, the audits and the events, and it updates them (M726, M727).
2. An **audit** belongs to its **original session** (`audit_of`) and records the data it was made on (the main data hash and the metadata version at the time). Steps are saved into the audit by the register id and the audit id, never by a recomputed key: there is no path by which steps reach other data.
3. **Other main data is another session** (M727); the earlier session and its audits are not touched; it starts from the original recipe and steps are never carried (M722, M723).
4. **The same recipe on the same main data reopens the same session**, and the app says so once (decision 9). To start fresh the user deletes that session and loads the data again.
5. **New metadata is an update of the same session** (M723 to M725): S1 records the new metadata version and an event; the rules (ids checked again, steps applied again, rows re-measured, steps set aside in red) are S7.
6. **The data a session needs is kept by the app**, copied at upload into `data_hashed/` and read by hash (section 5); the user's own files are never replaced. **Everything the app writes lives in ONE app-owned subfolder** (section 5b).
7. The user knows a session by its **label** (a meaningful default, editable), never by a hash.
8. What does NOT change: stored tables stay keyed by content (`cache_keys.py`, ADR-089; M726); the audit copy and the trial engine; the export's key check; exploration filters (never saved, D-0327).
9. The session format number is **7** (PROVISIONAL). Older session files are refused as a whole, listed with a Delete button, never converted (D-0312).
10. Nothing in S1 changes where a session's data is read from: that is S5.

## 2. The register file (as S1 writes it: a real example, hashes shortened; RAN on 2026-11-28)

One file per session, `<user data>/_sessions/<session id>/session.json` (JSON). The saves of the audit steps are files beside it, `audits/<audit id>/t3_<time>.json`.

```json
{
  "schema_version": 7,
  "session_id": "s_20261128T064836_8f5406",       // STABLE: made once from the time and 6 random hex, never from content; also the folder name
  "revision": 3,                                    // +1 at every write; a write on a stale revision is refused (two tabs)
  "created_at": "2026-11-28T06:48:36",
  "last_used": "2026-11-28T06:48:36",               // when the register was last written (the panel and the growth warning use it, S3)
  "label": "cgMLST demo: amr.tsv (2026-11-28)",     // the default: the recipe's name as shown, the main data file names and dates; the user edits it
  "data_analysis_recipe_id": "cgmlst_demo",
  "data_analysis_recipe_sha256": "ed455052e7ba...", // the hash of the recipe file set now; every hash seen is in `recipe_sha256_seen`
  "recipe_sha256_seen": ["ed455052e7ba..."],
  "main_data": {                                    // ONE main dataset per register (M727): every table except `metadata_schema`
    "data_hash": "5518998dcf8e...",                 // `batch_hash_of` over the main tables only: a metadata update does not change it
    "files": {"amr": {"original_name": "amr.tsv", "date": "2026-11-28", "size": 23, "sha256": "285eec6e9090...", "stored": false}}
                                                    // `stored`: a copy is kept in the store (S5); false until then
  },
  "metadata_versions": [                            // the only part that has versions inside a session
    {"id": "m1", "added": "2026-11-28T06:48:36", "original_name": "metadata_schema.tsv", "date": "2026-11-28", "size": 25, "sha256": "54c34ddfe324..."},
    {"id": "m2", "added": "2026-11-28T06:48:36", "original_name": "metadata_schema.tsv", "date": "2026-11-28", "size": 25, "sha256": "950da1f25148..."}
  ],
  "current_metadata_version": "m2",
  "audits": [                                       // a LIST of any length (one on screen for now, several storable later: decision 2)
    {"id": "a1", "name": null,                      // null: shown as "Audit of <label>" (`audit_display_name`), derived at display, never stored twice
     "audit_of": "s_20261128T064836_8f5406",        // the explicit link to the original session (M727)
     "main_data_hash": "5518998dcf8e...", "metadata_version": "m1",   // the data it was made on, at the time
     "started": "2026-11-28T06:48:36", "who": "not recorded", "closed": null,
     "saves": ["audits/a1/t3_20261128T064836353428.json"], "set_aside": []}
  ],
  "current_audit": "a1",
  "events": [                                       // append only; `who` is reserved (decision 12)
    {"id": "e1", "at": "2026-11-28T06:48:36", "who": "not recorded", "kind": "created", "metadata_version": "m1"},
    {"id": "e2", "at": "2026-11-28T06:48:36", "who": "not recorded", "kind": "audit_started", "audit": "a1"},
    {"id": "e3", "at": "2026-11-28T06:48:36", "who": "not recorded", "kind": "metadata_update", "from": "m1", "to": "m2", "old_sha256": "54c34ddfe324...", "new_sha256": "950da1f25148..."}
  ]
}
```

| Field | Meaning | State |
|---|---|---|
| `session_id` | The identity. Time plus random, not derived from content; no colon in it (the old key had one). | PROVISIONAL (form) |
| `revision` | Write counter; a write on a stale revision is refused; writes are atomic (a temporary file, then a replace). | PROVISIONAL |
| `label` | The user's link to the session: a default built when the register is created (`default_label`, at most 120 characters, cut with "..."), editable in the panel. | decision 10 |
| `main_data` | The ONE main dataset: per table the original file name, the date, the size, the sha256 and `stored`. Other main data is another register. | decision 1 (M727); the field names PROVISIONAL |
| `metadata_versions[]`, `current_metadata_version` | One entry per version of the metadata file; a changed metadata file adds a version and an event; the session, its audits and its steps stay. | M726; the fields PROVISIONAL |
| `audits[]` | `audit_of`, `main_data_hash` and `metadata_version` (immutable), `saves`, `set_aside` (S7), `closed` (not used while a register has one main dataset), `who`. The recipe of an audit is the original recipe plus its steps; the original session never changes (M727). | decisions 1 and 2 |
| `events[]` | Append only: created, audit_started, metadata_update, recipe_change, (later: restore, export, imported, data kept or deleted). | M726; which events PROVISIONAL |
| `last_used` | The last write of the register. | PROVISIONAL (for decision 8) |

**Deliberately NOT in the register:** exploration filters (never saved, D-0327), a trial and a staged step (D-0302), the shown item and the mode, the parquet paths (always `{}` before S1: removed), the stored tables (keyed by content).

## 3. The index (S3)

- `<app folder>/sessions/index.json` maps a recipe and a main data hash to the session id, and keeps per session a summary for the panel. **It is never the truth**: the registers are; at start, and when a register's `revision` differs from the index's copy, it is rebuilt by scanning `session.json` files. S1 does not build it: `find_registers` scans the folders (PROVISIONAL; one scan per open).
- **The lookup at open** returns at most one register per recipe and main data (decision 9). If more than one is found (an imported copy kept beside the original), `ensure_register` raises `DuplicateSessions` and the app tells it plainly, naming the sessions; it is an error state, not a feature.
- **The panel** (S3) shows one card per session: label, recipe, data names and dates, metadata version, audit yes or no with the number of steps, last used, size. S1 built a first form of the card (data names with dates and size, audit steps and saves, last used).

## 4. The audit link and the rules (state table)

**Why steps cannot mix, by construction.** (1) A register has ONE main dataset, and an audit has `audit_of` and `main_data_hash`, written once (M727). (2) Every write of steps takes the register id and goes to `audits/<audit id>/`; no function takes a recipe hash and a data hash and returns a destination (S1 removed `compute_session_key`, which was called from seven places: `audit_session_save.py`, `home_theater.py`, `session_handlers.py` twice, `export_handlers.py`, `bundle_importer.py`, `session_manager.py`; that is how a changed data hash used to send old steps to a new folder). (3) When the main data on disk change, the view is on ANOTHER session (found or created), and the steps in the view are those of that session (none for a new one); the steps of the earlier data stay in their session and are set aside in memory under its id (`home_theater._move_steps`, `home_theater.py` around 1830). (4) A Restore compares the register's recorded main data (the hash recomputed from its recorded per-file hashes, so an edited record is caught) with the files on disk; other data: refused, naming the files, the name and the date first and the short hash after (`session_manager.session_data_refusal`). After S5 the data of a session come from the store and (4) becomes "the session reads its own data".

| Event | The register records | The user sees | Refused | Tag |
|---|---|---|---|---|
| Open a recipe with data, first time | New register (one main dataset, metadata version `m1`, default label), event `created`; no audit yet | A card in the panel | - | S1 |
| Open a recipe again, same data | Nothing written; the same register is found | One plain notice when the session holds saved steps: it was reopened; restore its steps in the panel; to start fresh delete it and load the data again | More than one session of the recipe and data: an error told plainly | S1, decision 9 |
| Data file changes on disk or by a Data Import | The view moves to the register of that recipe and data (found or created); the steps of the earlier data are set aside under the earlier session's id | One notice: the steps stay in the session of the earlier data, this is another session | The steps of the earlier data are never saved into the new register | S1, M721 |
| Upload other MAIN data (S8 adds the dialog) | A new register on the original recipe; event `created`; the earlier session untouched | Before Apply: "this starts a new session on the original recipe; your audit stays in the session of the earlier data" | A file that fails the check writes nothing, as today | M722, M723, M727 |
| Upload a metadata update (S7) | New `m` version, event `metadata_update`; the SAME session and audit | The result in plain words: ids refused (named), entities not complete, steps applied again with rows removed before and after, steps in red | A new id not in the session's total set | M723 to M725 |
| Add or remove a step | A new save in the audit of the session the view is on; `revision` +1 | As today | No path to another register | M721 |
| Restore an audit | Event `restore` (S3); the view is on that session (state `session_id`) | Steps in the view, as today | Other main data: refused, nothing applied | S1; M721 point 2 |
| Restore, data not on disk | After S5: the session reads its data from the store | Nothing to do; a stored file deleted by hand or that no longer matches its hash: a plain refusal naming the file | Always: nothing applied | S5, decision 5 |
| Restore a session of another recipe | Event `restore`, refused | As today (D-0317) | Yes | D-0317 |
| Export | Event `export` with the bundle name and hashes (S10) | The bundle holds `session_id`, `audit_id`, the metadata version and the events (S10) | The export's key check as today | S10 |
| Delete a session | The folder; the stored files that ONLY this session used (S5) | A confirmation naming those files with size and date | - | decision 8 |
| Change of recipe in the view | Nothing in the old register; the other recipe's session is found or created; the steps are set aside under the old session's id | As before: one notice | - | S1 |
| The recipe file of the same name was edited | `data_analysis_recipe_sha256` updated, the old hash kept in `recipe_sha256_seen`, event `recipe_change`; with S6 the session keeps its snapshot and the user updates it by an explicit act | S1: the recipe-version warning at Restore stays; S6: it goes (the session uses the recipe that was used) | Never blocked | decision 7 |

## 5. The data a session needs: a store, read by hash (HER DIRECTION, relayed 2026-11-28; M729; the details are PROVISIONAL)

**Flag first: this reopens D-0434 completely** (ledger words: "which data is analysed is the user's problem, not the app's business"; "no copy, no kept folder, no archive, no new name"). There is no "replaced for good" any more. **A ledger line is owed**, and D-0439 and D-0440 (the deployment defines how data reaches the app) are touched by the per-session mapping below.

Her direction, in words of this page:
1. **The data the app keeps is clearly distinct for the user.** An app-owned, clearly named subfolder (`data_hashed/`, the name PROVISIONAL) of the app folder (section 5b), with a **README** that says what it is and not to edit it, and a human-readable **index** (hash, original file name, date, size, the sessions that use it). The **hash is verified at every read**: a file that no longer matches its hash is a plain refusal and is never read. **No permission is changed** in the user's directory (M729); a stored file deleted by hand is the user's choice and Restore then refuses plainly, naming the file.
2. **The app never replaces a file the user put in his folder, and never deletes one.** The app COPIES the file at UPLOAD into its store. The recipe's own data path is never overwritten. The app **reads the data of a session from the store by hash**; there is no re-placing of data at the recipe's declared path (this replaces the "explicit lossless re-place" of the first form of this page).

**Layout (PROVISIONAL).** `data_hashed/<sha[:2]>/<sha>.<ext>`, one copy per distinct file whatever the number of sessions; `data_hashed/INDEX.md` (a table: short hash, original name, date, size, sessions) and `data_hashed/README.txt`. The index is NEVER the truth: the sessions are; the index is rebuilt from the registers (reference counting: a stored file is used by the sessions whose `main_data.files` or snapshot name its hash).

**What changes in Data Import (S5, S8).** An upload is checked as today (`data_import_check.py`: the ingestion's own full read, the format, all files or none), then each accepted file is COPIED into the store (the same all-or-none writer: nothing is kept if one file is refused), and the session records the stored hash (`stored: true`); the recipe's data path is not written (today `data_import_check.py:238-271` overwrites the file in place with no copy: `orchestrator.py:207-219` chooses the place). The success notice says what was kept ("kept by the app: name, date, size; your own file was not touched") and which session it belongs to. When the upload is other main data, S8 starts the new session (section 4).

**What changes in the orchestrator's file lookup (S5; the largest part).** Today every reader asks "which file holds this table" with no session: `DataOrchestrator.locate_dataset_file` (`orchestrator.py:182`) answers, `file_place` (`:207`) is the place an upload writes, and `get_source_files` (`:892`) is the list HOME hashes. The readers of a data path, as READ: `_read_source` (`orchestrator.py:255`, `:269`), the second reader (`:291`), `read_source` (`:379`), the keys (`:235`, `:250`), `get_source_files` (`:900`), and the callers `home_theater.py:2003` (the sync), `export_handlers.py:172`, `data_import_handlers.py:102`, `opening_handlers.py:151`, `bundle_importer.py:315`. **The injection point** is `locate_dataset_file`: it gets one more argument, the open session's mapping `{table: stored file}`; **without a mapping the answer is the recipe's declared path, as today.** Each session reads its own mapping, so **two sessions of one recipe on different data no longer disturb each other** (what this solves of gap G8: the one-file-per-recipe fact; what it does not: two processes on one user place, two tabs writing one register, which the revision check only refuses). The cache keys stay by content (unchanged).

**Where the store is used.** A deployment where a pipeline delivers the data (`data_lookup: by_dataset_id`: uploads are refused today, `data_import_check.py:55,163`): the register records the hash and the original name found; **nothing is copied** (the data is the pipeline's and may be large); a session whose data the pipeline has replaced cannot be restored and the refusal names the files. An **imported bundle** carries its data in its own folder (`_imports/<recipe id>/data`, `bundle_importer.py:260-320`): the session records them with `stored: false` and the bundle folder as their place; nothing is copied into the store. A **session zip** carries the register and the saves, not the data bytes (S10).

**Deletion** is section 5d. **Disk numbers** (`studies/sessions_bring_their_data/OPTIONS.md`): her real files are 137 KB per data set; 2,000 isolates are 88 MB per distinct file, so ten sessions on ten data sets are 880 MB and ten sessions on one data set 88 MB (a copy per distinct file, not per session).

## 5b. ONE app-owned root subfolder (decision 6; M729; the name `SPARMVET-VIZ_APP` is DECIDED, relayed 2026-11-28, block to follow)

The app writes **everything** it writes in the user's place inside **one** app-owned subfolder with a README; nothing else is written in the user's directory. **It moves with the session format change** (S2): older sessions are refused anyway, the stored tables are rebuilt by key, and nothing is migrated.

**Built automatically at start (DECIDED, relayed 2026-11-28, block to follow; a requirement of slice S2).** `SPARMVET-VIZ_APP` and everything inside it is BUILT AUTOMATICALLY AT START, with a check of what already exists: the app creates only what is missing and NEVER overwrites or deletes anything; it reports plainly what it created and what it found; it refuses to start with one plain line when something is in the way (a file where a folder is expected). Its test runs the build twice and checks that the content of what already existed is untouched.

**The demo deployment** will use `USER_DIRECTORY` (a git-ignored folder at the repository root on `dev`, commit 3eb7f181, which simulates the user's directory) as its `user_data` location; the subfolder and the deployment file are hers to say; nothing is created now.

**Layout (PROVISIONAL):** `SPARMVET-VIZ_APP/README.txt`, `SPARMVET-VIZ_APP/data_hashed/` (section 5), `SPARMVET-VIZ_APP/sessions/` (the registers and their saves, `SessionManager.root`: the ONE function where S1 takes the base directory, so that the move is one change), `SPARMVET-VIZ_APP/tables/` (the stored tables, today `anchors/`), `SPARMVET-VIZ_APP/audit_tables/` and `SPARMVET-VIZ_APP/audit_trial/`, `SPARMVET-VIZ_APP/id_logs/` (section 5f), `SPARMVET-VIZ_APP/imports/`, `SPARMVET-VIZ_APP/blueprint_drafts/`, `SPARMVET-VIZ_APP/recipes/` (the user's own recipes, section 5g).

**What moves** (from the survey `WHERE_THE_APP_WRITES.md`, READ at the file:line it names): the seven folders at the root of `user_data` today: `anchors/` (`bootloader.py:214`; written by `orchestrator.py:638,662,760,854` through `libs/transformer/src/transformer/anchor.py:121-187`; **rebuilt by key**, swept at start `bootloader.py:213-235`), `audit_anchors/` (`home_theater.py:554`, `audit_run.py:451-453`; **derived by key**), `audit_trial/` (`audit_trial.py:74,205-209`; scratch, cleaned at start), `_sessions/` (`session_manager.py`; **USER WORK**), `_id_logs/` (`id_check_run.py:26,52-54`, `id_log.py:58-60,108-158`; the read click is **user work**), `_imports/` (`bootloader.py:876-881`; **USER WORK**), `_blueprint_drafts/` (`blueprint_handlers.py:137-163,354`; **USER WORK**, only with ghost save on).

**What it touches:** `bootloader.get_location` (`bootloader.py:866-874`) and the connector's resolved locations (`libs/connector/src/connector/filesystem.py:35-69`: `raw_data`, `data_analysis_recipes`, `gallery` must exist; `cache` and `user_data` are created on demand; the five keys are required, `bootloader.py:367-384`); every `get_location("user_data") / "<folder>"` spelled in the code; the start-up check (today only the sessions folder is probed for writability, `session_manager.py:340-352`: the probe moves to the root); `locations.logs` (decided for the audit log, exists nowhere yet: it becomes a place under the root where a deployment sets it); the shipped deployment files (`local.yaml` user_data = `tmp/UI_TEST/user/`, demo `tmp/DEMO/user/`, retest `tmp/RETEST/user/`, pipeline_test `tmp/pipeline_test/user/`, the templates `sessions/`) and the docs.

**Writes OUTSIDE `user_data`** are listed as facts for the owner and are not designed here: Data Import overwrites the recipe's data file in place (`data_import_check.py:238-271`; replaced by section 5), the bundle import and the recipe upload write the recipe copy into the recipes folder (`bundle_importer.py:270,280-283`; `ingestion_handlers.py:45-51`), BLUEPRINT edits (`blueprint_handlers.py:1190-1192,1494-1524,2625-2628`, `group_plot_manager.py:79,161-166`), BLUEPRINT "new recipe" at a HARDCODED path relative to the working directory that ignores the deployment (`blueprint_handlers.py:2690-2707`, list at `:978`), the agent sessions under the project root (`agent_adapter.py:139-141,203-216,364-367`), the Gallery index (`gallery_manager.py:162-169,199-207`). The recipes are decision 13 (section 5g); the others are open for the owner's study and not part of this page.

## 5c. The recipe snapshot (decision 7; M730; PROVISIONAL details)

The recipe's files with the includes resolved are kept as a **snapshot, by hash, in the store** (`data_hashed/`, a snapshot is a file like a data file); the register points to it (a field `recipe_snapshot` with the hash, added in S6; S1 records the recipe id and hash only). **What it settles:** an edited recipe of the same name no longer changes an old session silently; the "recipe version" warning at Restore goes (the session uses the recipe that was used); a Restore uses the recipe and the data that were used. A recipe fix reaches an old session only through an explicit **"update to the current recipe"** act that re-runs like the metadata update (steps applied again, rows removed re-measured, a step that cannot run set aside in red): **the machinery is S7's, the act is part of S7.** **What it needs from the code:** the function the export uses to write the recipe with its includes (`app/handlers/export_handlers.py`, the `data_analysis_recipes/` part of the bundle: the resolved recipe is produced there), the recipe hash already in the session (`data_analysis_recipe_sha256`, from `cache_keys.load_data_analysis_recipe`), and the orchestrator reading the recipe from the snapshot when the session has one (the same per-session mapping as the data). **Slice:** its own slice **S6** (the snapshot, the pointer, the Restore that uses it: size 2), because it needs the store (S5) but not the metadata machinery; the update act is added with S7 (size +1).

## 5d. Retention and the growth warning (decision 8; M731; thresholds PROVISIONAL)

**The deletion rule (DECIDED).** A stored data file or recipe snapshot is deleted ONLY when no session refers to it, that is, when the user has DELETED the session (the user deletes sessions by hand for now). Deleting a session offers to remove the files that ONLY that session used, **naming them with size and date**, with a plain confirmation; files another session uses stay.

**The growth warning (DECIDED that it exists; the numbers and words PROVISIONAL, in the spirit of the size warning of the audit log, `tmpAI/panel/audit_log/DESIGN_FOR_THE_OWNER.md`, which warns yellow at 10 MB and red at 50 MB of log and never blocks or cuts).** The app warns that the stored sessions and data are GROWING, with a reminder to delete old ones:

| What is measured | Notice (yellow) | Strong warning (red) | Why |
|---|---|---|---|
| The size of the app folder `SPARMVET-VIZ_APP/` | more than 1 GB | more than 5 GB | a laptop disk; the audit log uses the same two-step form |
| The number of sessions | more than 30 | more than 100 | the panel stays readable |
| Sessions not used for 6 months | the sentence "N sessions not used for 6 months use Y MB" shown whenever it is above 100 MB | - | the efficient suggestion she asked for |

Nothing is ever blocked or deleted by the app; the limits are named in one place in the code. **Where it shows:** the session panel (one quiet line above the cards, red above the strong limit); at start (one line in the Alerts); the Export panel (one line: "the stored sessions and data take Y MB"). **What the register and the store index must record for it:** `last_used` (S1 writes it at every write of the register), the sizes (`main_data.files[*].size`, the store index), which sessions refer to which hashes (reference counting from the registers; the index is never the truth). **Slices:** the sizes, the cards and the warning are S3; the deletion that names the files only that session used is S5 (it needs the store); the **maintenance panel** (a sortable list oldest/biggest, the suggestion, multi-select delete with the confirmation) is **LATER** (S11). FOR NOW sessions are removed in HOME's existing session panel, whose cards must show enough to decide (label, recipe, data names and dates, audit yes or no with the number of steps, last used, size): S1 built a first form of that card.

## 5e. The label and the reopening (decisions 9 and 10)

- **The default label** is built when the register is created from what the user knows: the recipe's name as shown (`info.ui_label` of the recipe, else its id), then the main data file names with their dates: `cgMLST demo: amr.tsv (2026-11-28)`; at most 120 characters, cut with "..."; nothing invented (no species or dataset information unless the recipe's name shows it). The metadata file is not named (it is not main data). PROVISIONAL form. The user edits it in the session panel (it already allows a label); an empty label chosen by the user stays empty.
- **The audit's name** is "Audit of <label>" (the session's label, or its id when the label is empty), derived at display (`session_register.audit_display_name`) and not stored twice; an audit with a `name` of its own shows it.
- **Hashes never identify data alone.** Every message and the panel name the file and its date first and the short hash after: the refusal of a Restore on other data does it (`session_manager.session_data_refusal`; a test checks the order).
- **The reopening notice** (S1, PROVISIONAL words): "This recipe on this data already has a session: it was reopened. Its saved audit steps are not applied until you restore them in the Session Management panel. To start a fresh session, delete this session there and load the data again." Told once per opening (when the view arrives at a session that holds saved steps), not at every redraw. There is NO "start a fresh session" button, now or later (decision 9).

## 5f. The id log per session (decision 11; relayed 2026-11-28, block to follow; S9)

Today the id log is one file per recipe, `<user data>/_id_logs/<recipe id>.id_log.yaml` (`app/modules/id_check_run.py:26,52-54`, `libs/utils/src/utils/id_log.py:58-60,108-158`), overwritten at each opening and unable to say which data it concerns; the export reads it (`id_warning_handlers.py`, `export_handlers.py`). It becomes **per session, with an entry per data version and metadata version**, inside the session's folder (under the app folder, and under `locations.logs` where a deployment sets it); each opening, upload or metadata update adds an entry with its date; the "I have read this" click is recorded there; the export carries it as today. **Size 2** (`id_check_run.py`, `id_log.py`, `id_warning_handlers.py`, the export's reader, the tests of the id warning); it comes after S2 (the folder) and S4 (the records of the data).

## 5g. Recipes written by the app: decided, designed elsewhere (decision 13)

Every recipe the app WRITES (a bundle import, a recipe upload, BLUEPRINT edits and "new recipe", later the audit recipe) goes into a **recipes area inside the app-owned folder** (`SPARMVET-VIZ_APP/recipes/`); the deployment's recipes folder is only READ, never written (this also removes BLUEPRINT's hardcoded path). The app reads recipes from TWO places, the deployment's folder (COMMON recipes) and the user's OWN recipes; the list marks which is which; on a name clash the user's own wins in his list and is marked. The user is told in a plain sentence where a recipe is saved or listed: to make a recipe usable by everybody it must be moved to the deployment folder; a user who cannot do that asks the authorised person (administrator or maintainer), who can check the recipe first (a recipe is code); a user may test his own recipe meanwhile. **Its design page and slices are written by a separate job (task OWN-RECIPES-TWO-PLACES, not this page).** The five facts it will need from the code: (1) the recipe list is made once at start for everybody (`app/src/bootloader.py:430` `_discover_data_analysis_recipes`, and the list the connector resolves; the coordinator named about 421-432 and 1065, the second not re-read here); (2) the load gate at start (`bootloader`, ADR-094: a recipe that fails is never offered); (3) the writers, listed in the survey `WHERE_THE_APP_WRITES.md` (section 5b); (4) the plot-id check across recipes (X5, `check_recipe_set`) and its exemption switch `named_copies_are_copies` (off, `app/tests/test_every_recipe_follows_the_spec.py:114,307-310`); (5) the recipe snapshot in the store (section 5c).

## 5h. The `cache` location key is removed (decision 14; M732; S2)

The key `cache` is required and resolved but **read by no code** (`libs/connector/src/connector/filesystem.py:35-69`, `bootloader.py:367-384`; the stored tables go to `user_data/anchors`). It is **removed** from the deployment files, the checks and the docs; the stored tables live under the app folder; a faster-disk key can come back later as a deliberate decision. For a deployment file that still lists it, the form consistent with the project's rule "a retired key is refused with the replacement named" (`app/modules/renamed_keys.py`): the app **refuses to start** with one plain line: "the location `cache` is removed: delete this line; the stored tables are kept in the app's own folder under the user's place". The shipped deployment files and the templates are updated in the same slice (S2).

## 6. What stays unchanged

- **Stored tables keyed by content:** `cache_keys.py` (`dataset_file_hashes`, `batch_hash_of`, `engine_fingerprint`); the cache version did not change. The old session key is in no table key.
- The audit copy, the places, the trial engine and its folder (`audit_trial.py`: one folder per view, a token, not a session id), the audit folder `audit_anchors`.
- The export's key check and the keys it records (`export_handlers.py:278`): they compare content hashes of the view and of now.
- Exploration filters, the id completion. The id log: section 5f.
- The panel's Delete-all, import limits and clash handling (`session_input_id_parts`): they take the new id.

## 7. Migration: none

`SESSION_FORMAT_VERSION` is 7. "Refused, never converted" is D-0312. A folder named by the old key (`<12>:<12>`, an `assembly.json`) is listed as a refused card, "saved by an older version of the app and cannot be opened. Delete it and start a new session", with Delete; nothing is converted; the new code writes only registers and never writes into an old folder. **What the user must do:** delete the old sessions from the panel and, to keep old audit steps, export the bundle from the old version first (ADR-097). An exported session zip of an older format is refused at import with the same plain line (built in S1). A bundle of an older version is unaffected (it has its own format); its import writes a new register (S1: `bundle_importer.py` calls `ensure_register`).

## 8. The slices (order, sizes in builder sessions; each leaves the app working and removes what it replaces; no shims)

| # | Slice | Size | Waits for | State |
|---|---|---|---|---|
| **S1** | **The register core and the link.** `session_register.py`; saves by register id and audit id; steps cannot mix (live and Restore); `audit_of`; the reopening notice; default label; `who`; `last_used`; `stored`; first form of the card; older sessions refused. | 3 | nothing | **BUILT** |
| **S2** | **The app root.** ONE app-owned subfolder `SPARMVET-VIZ_APP` with a README, built automatically at start with a check of what exists (create only what is missing, never overwrite or delete, say what was created and found, refuse plainly when something is in the way; its test runs twice and leaves the content untouched); the seven folders move into it (section 5b); the session base directory is already one function; the write probe moves; the `cache` key is removed and refused (section 5h); the deployment files and templates and the docs updated; `locations.logs`. No migration. | 3 | S1 | design |
| **S3** | **The index and the panel.** `index.json` (never the truth); the cards (label, recipe, data names and dates, metadata version, audit yes or no with the number of steps, last used, size); Restore and Delete per audit; the growth warning (section 5d) in the panel, at start and in the export panel. | 2 | S2 | design |
| **S4** | **The records of the data.** At open and at upload: original name, date, size, hash, source; events (`restore`, `export`, `data kept`); the "found on disk" detection. | 2 | S1 | design |
| **S5** | **The store and the per-session mapping (the largest).** `data_hashed/` with README and index; copy at upload, hash verified at every read; the orchestrator's lookup with a per-session mapping (`locate_dataset_file` and its readers, section 5); Data Import writes to the store and never to the recipe's path; deletion that names the files only that session used; the pipeline and bundle forms; the plain refusal for a stored file deleted by hand. | 5 | S2, S4 | design (D-0434 reopened: ledger line owed) |
| **S6** | **The recipe snapshot** (section 5c): kept in the store, the register points to it, Restore uses it. | 2 | S5 | design |
| **S7** | **The metadata update (the machinery) and "update to the current recipe".** Ids checked again, a new id refused and named, entities not complete, every step applied again, rows re-measured, steps in red and set aside, events; never blocks. | 4 | S1 | design |
| **S8** | **Upload of other main data** = a new session on the original recipe, with the informing line before Apply (section 4). | 2 | S5 | design |
| **S9** | **The id log per session** (section 5f). | 2 | S2, S4 | design |
| **S10** | **Export, import, bundle.** The register ids and versions in the bundle; the session zip (register and saves, no data bytes); session import; bundle import writes a session (done in S1 in its first form); `ExportFieldsStore` keyed by the session id (done in S1). | 2 | S1 | design |
| **S11** | **The maintenance panel** (LATER): the sortable list (oldest, biggest), the suggestion, multi-select delete with the confirmation. | 2 | S3, S5 | later |
| **S12** | **What the register replaces is removed; the records follow.** `debug_session_flow.py`, docs, the UML and ADR sync, the limits page. (`compute_session_key` and `restore_t1t2` were removed in S1.) | 1 | the others | design |
| (other) | The audit log (`who` input, D-0677, `locations.logs`) and the recipes of section 5g (OWN-RECIPES-TWO-PLACES) are separate jobs with their own pages. | - | - | elsewhere |

**Order:** S1, S2, then S3 and S4 (independent), S5, then S6, S7, S8, S9, S10, S12; S11 later. S1 is the one that closes the silent mixing; S5 is the one that brings the data back. **Shaping S1 for the store** (done): the register records, per main data file, the hash, the original name, the date, the size and a `stored` flag (false until S5); `ensure_register` is what the orchestrator will ask ("which session is open") and `SessionManager.root` is the one base directory.

## 9. What S1 built and what differs from the design above

The register and the lookup are as section 2 and 3. **Differences and PROVISIONAL choices (the owner has not seen them):**
- **File layout:** `session.json` and `audits/<audit id>/t3_<time>.json`; the id is `s_<YYYYmmddTHHMMSS>_<6 hex>` (only letters, digits and underscore: it is a folder name and part of a Shiny input id). The save keeps the name `t3_<time>.json` (the kind of file). The top-level key names are flat (`data_analysis_recipe_id`, `data_analysis_recipe_sha256`, `main_data`), not a nested `recipe` block.
- **The lookup scans the folders** (no `index.json` yet): one scan per open.
- **The writer retries** a stale write up to three times (`update_register`); the check and the replace are two steps, so two processes writing in the same instant are not covered.
- **A damaged record of the open session raises** and is told; it is never rewritten from nothing (the old code rewrote it and lost the label). A new session may then be made on the same recipe and data (the damaged one is listed as unreadable in the panel).
- **A register of the recipe on this data that cannot be written** keeps the view on its session while data and recipe are the same; the steps are not taken away because of a disk error.
- **The steps set aside are kept in memory** under the session's id (`_steps_set_aside`), as the recipe change did before (one mechanism for a recipe change and a data change); the steps are also in their own session's saves.
- **Add is not refused when the files on disk differ at the moment of Add** (the first form of this page proposed it): the save is addressed to the session the view is on, and the sync (which runs at every change of the state) moves the view when the disk differs; a file replaced by hand while the screen still shows the old tables is a new session at once (the screen keeps the old tables until F5, the existing notice).
- **The first sync of a page does not set steps aside** (nothing to leave), and a session with no register (the user folder cannot be written) is identified by the recipe and the main data hash.
- **`restore_t1t2`, `compute_session_key`, `write_assembly_ghost`, the assembly record, `LEGACY_RECORD_NOTICE` and `test_session_record_notice.py` are removed**; `test_restore_on_other_data_refused.py` became `test_steps_cannot_mix_restore.py`, the pinning test of the gap became `test_steps_cannot_mix_live.py`.
- **A Restore sets the session id of the view** to the session it restored, so that the next save goes there (before S1 the next save went under the app's own key, so a step added after a Restore was not in the restored session's saves).
- **After the review of S1 (2026-11-28; PROVISIONAL, the builder's):** (a) the card names the audit "Audit of <session label>" (D-0728). (b) A session folder whose recorded id is not its folder name (copied or renamed by hand, which D-0729 allows) is REFUSED like an unreadable session: listed with its plain line and a Delete (by its real folder name), never converted, never handed out by the lookup. OPEN CHOICE for the owner: refuse (built) or adopt the folder name as the id. (c) The lookup lists the folders it did not use (unreadable, other format, copied by hand) with a reason, and HOME tells it once in a notice. (d) Restore also compares each save's own main data hash with the register's, and refuses a save with another hash or none (nothing applied). (e) A failed registration followed by a success for the SAME recipe on the SAME main data keeps the steps of the view; other data still sets them aside.
- **OPEN CHOICE (owner): the keep-both import.** Importing a session zip whose recipe and main data equal a session already stored, with "keep both", makes a SECOND register for the same recipe and data. D-0723 says the same recipe and data reopen the SAME register. The next load then raises `DuplicateSessions`: the view has no session id and audit steps cannot be saved until the user deletes one in the panel (the line says which). Options: refuse "keep both" when the recipe and main data are equal; or accept duplicates and let the user pick the open one. Not changed in this fix.
- **Not built (in S1):** the index, the new panel, the store, the metadata rules, the upload dialog, the id log move, the export fields beyond keeping them working.

## 10. What is left OPEN

**Two choices for the owner, both in section 9 (the folder whose id differs from its name; the keep-both import).** The two last open points of the earlier form of this page are decided: where the recipes written by the app go (decision 13) and the `cache` key (decision 14). What is **PROVISIONAL and the builder's** (she may change it, nothing waits for it): the name `data_hashed/` and the layout of section 5b (the name `SPARMVET-VIZ_APP` is decided); the form of the id, the format number 7, the field names of the register; the default label form and its 120 characters; the thresholds of section 5d and where the warning shows; the sizes of the slices; every sentence of every notice and refusal; the choice of S1 not to refuse Add at the moment the disk differs; the retry count of a stale write. Ledger lines are owed (another job) for decisions 1 to 14 and for the reopening of D-0434.

## 11. What I did not verify

- The seven call sites of the old `compute_session_key` were a grep of `app` and `libs`; an eighth in a script was not looked for beyond `assets` and `scripts` (none found).
- The line numbers of the survey (section 5b) are the scout's, READ by him on `dev` of 2026-11-28; the ones I re-read are marked in the text. The lines the coordinator named for the recipe list (about 421-432 and 1065 of `bootloader.py`) were not found at those lines in this worktree: `_discover_data_analysis_recipes` is at `app/src/bootloader.py:430`.
- The atomicity and `revision` rule is the builder's design; two processes on one user place are not solved by it beyond refusing a stale write.
- The browser tests were run for the session files only (not the full browser suite).
