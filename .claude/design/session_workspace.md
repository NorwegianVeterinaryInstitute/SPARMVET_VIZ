# A session works on its own copy of the recipe (design; NOTHING of it is built)

**Status (2026-12-02, updated the same day with D-0959 to D-0966).** Design page of task SESSION-WORKSPACE-BUILD, written before the demo as Eve asked (D-0957). The build is after the demo (D-0954, D-0957). It builds on the sessions code of branch `task/session-d5` (slices S3, S6, S6b, S9, S10), which is merged into `dev` first (D-0957). Every `file:line` below was READ on `task/session-d5` at commit `029fcef9` unless it says `dev`.
**Tags.** DECIDED (a ledger line taken by EVE), PROPOSED (the author's; Eve accepts or changes it; nothing is built from it before she does), OPEN (a question for Eve, section 6). **Evidence words:** READ (file:line), RAN (a command was run), REASONED.
**Read with:** `.claude/design/session_register.md` (the register, the store, the slices S1 to S11), ADR-107 (the recipe gate of HOME), ADR-089 and ADR-101 (keys by content), `.claude/design/home_audit_what_is_true_now.md` (the audit).

## 1. The model in six sentences

1. The list of recipes in HOME's left panel is a list of **templates**, named "data analysis templates" (D-0954, D-0955).
2. Choosing a template, with its data, **opens a session**; the session keeps **its own copy** of the recipe (D-0954, D-0721).
3. HOME, the audit and the export **work on the session's copy**, from the first open, not only after a Restore (D-0954; today only a Restore runs on the copy, D-0947).
4. When the template changes later, the user **is told** and chooses "Keep my copy" or "Start a new session on the new template"; nothing is forced and there is no "update" act for now (D-0954, D-0958).
5. A session records the app version (read from `pyproject.toml`), the polars and plotnine versions and the git commit; a session made with another app, polars or plotnine version is **refused** (the commit is recorded, not compared), and during development the user deletes a refused session (D-0956, D-0961, D-0962, D-0963).
6. A session is the **unit of work**: every data file it uses (an upload, the recipe's own data, test data) is copied into the app's store and read from there, so a session does not depend on files outside it (D-0966).

What the user sees: the left panel says "Data analysis templates"; a line at the top of HOME says which copy the session runs on (the template's name, the day the copy was taken); when the template changed, a notice with the two choices; for a session of another version, one plain refusal that names both versions; nothing about where the data lives, because every file the session uses is in it.

## 2. What is decided, what is not

### Decided (ledger lines taken by EVE, read 2026-12-02)

| Line | What it says, in one line |
|---|---|
| D-0954 | Option c: a session works on its own copy of the recipe; choosing a recipe from the list opens a session; HOME, the audit and the export work on the copy; the list serves as templates; a changed template is told, with "Keep my copy" / "Start a new session on the new template"; nothing forced. |
| D-0955 | The recipe list in HOME's left panel and its panel title are named "data analysis templates". When the rename is built, and whether other places change, is NOT decided. |
| D-0956 | An imported session made with another app version or another engine version (polars, plotnine) is refused, for now; to be reviewed later. |
| D-0959 | The S6b button "Use the recipe on disk" is removed before the merge of `task/session-d5`; the banner stays. |
| D-0960 | A Restore whose kept recipe copy is missing or damaged is refused, nothing applied (item 19, option b). |
| D-0961 | The app reads its version from `pyproject.toml`; W1 records app version, polars, plotnine and the git commit; a session is refused only when the app, polars or plotnine version differs; the commit is not compared; release numbering stays deferred (D-0824). |
| D-0962 | During development a refused session is deleted by the user (the Delete button of D-0312); no migration code. |
| D-0963 | A recipe is code specific to its engine; a session cannot run its recipe on another engine. |
| D-0966 | A session is the unit of work: every data file it uses (also the recipe's own data and test data) is copied into the store and referred to by the session. Completes D-0836. (Read from the coordinator's summary of 2026-12-02; the ledger line was being written.) |
| D-0957 | This design page is written before the demo; `task/session-d5` is finished and merged before the demo; the build of D-0954 is after the demo. |
| D-0958 | No "update to the current recipe" act for now; W3 has no update button; slice S7 has no update part. |
| D-0947 | A restored session runs on its kept copy (S6b); Blueprint is not part of this path. |
| D-0721 | A session keeps a snapshot of the recipe's files by hash in the store. |
| D-0722, D-0931 | A stored file or recipe snapshot is deleted only when no session refers to it. |
| D-0723, D-0743 | The same recipe and main data reopen the same register; no "start a fresh session" button; an import equal to a stored session is refused. |
| D-0713 | One recipe plus one main dataset is one session; other main data starts again from the original recipe. |
| D-0847, D-0848 | BLUEPRINT must not disturb HOME (the recipes it edits are not the ones HOME uses); BLUEPRINT is visible and loads but is not used to make recipes until it is designed. |
| D-0102, D-0120, D-0040 | The audit only adds steps; the audit recipe is a full copy of the original with the steps added; copy minus steps = original. |
| D-0312 | An older session file is refused as a whole, never converted. |
| D-0823 | The audit file names changed with the audit log build; the session format number is 8 since then (commit 7895c91c, `session_register.py:35`). |
| D-0771 | The stored tables carry the recipe id in their name (`<recipe id>@<table>`). |
| ADR-107 | The structure of a recipe is checked at start, its data when it is chosen; a wrong file is refused, not the recipe. |
| ADR-089, ADR-101 | Stored tables are keyed by content: the same content gives the same key. |

### Not decided (each is in section 6, or named here)

- Recording the versions and what "app version" means: answered by D-0961 (the earlier questions 1 and 2 are gone).
- The mechanism of D-0966 (where and when the data is copied, what travels in a session zip): PROPOSED in slice W5; item 22 of FOR_EVE is still OPEN.
- When the rename of D-0955 is built and whether docs, Gallery and Blueprint change too. This page PROPOSES W2 and the HOME left panel only.
- Everything marked PROPOSED below.

## 3. What this reconsiders or extends

| Decision | Old rule (one line) | New rule (one line) | Record needed |
|---|---|---|---|
| D-0102 | The ORIGINAL recipe is "what HOME opens"; the audit recipe is a copy of it. | HOME opens the SESSION'S COPY of a template; the audit recipe is that copy plus the audit steps. The rule "the audit only adds steps; full edit only in Blueprint" is unchanged. | Ledger note (D-0954 already names it); the new ADR below. |
| D-0713 | Other main data "starts again from the original recipe". | "The original recipe" is read as the template as it is now (PROPOSED reading; section 6, question 4). | Ledger note after Eve's answer. |
| D-0723 | Same recipe + same main data = the same register; no "fresh session" button. | "Start a new session on the new template" makes a second session on the same main data. Either the identity of a session becomes recipe VERSION + main data, or the old session must be deleted first (section 6, question 3). | A new ledger line after Eve's answer; it refines D-0723 and D-0743. |
| D-0721 | A session keeps a snapshot; a fix reaches it only through an explicit "update". | The snapshot is the source of every run of the session, from the first open; the update is deferred (D-0958), so a fixed template reaches only a NEW session. | Covered by D-0954 and D-0958; the new ADR states it. |
| ADR-107 | The gate checks the recipe files on disk (structure at start, data at choice). | The gate also checks the session's copy before it runs (structure and data), as S6b already does after a Restore (`bootloader.py:533` `copy_gate`; `recipe_gate_handlers.py:140-146`). The list of templates keeps the start check. | An "Extended by ADR-108" note on ADR-107 when ADR-108 is accepted. |
| D-0947 | A RESTORED session runs on its kept copy. | EVERY session runs on its copy; there is no run on the disk recipe in HOME. (The S6b button "Use the recipe on disk" is removed before the merge of `task/session-d5`, D-0959.) | Covered by D-0954 and D-0959; the new ADR states it. |
| D-0836 | A session on the recipe's own data is not copied; if that file changes, Restore refuses and names it. | Every data file a session uses is copied into the store at its first open (W5), so a change of the recipe's own file no longer touches the session (D-0966). | Covered by D-0966; the study SESSION-DEFAULT-DATA-RESTORABLE-STUDY becomes slice W5. |
| D-0720 | An UPLOAD is copied into the app's store; the user's files are never changed. | EVERY data file of a session is copied the same way, not only uploads (D-0966). Still never a write in the user's folder. | Covered by D-0966. |

### Draft ADR (PROPOSED, for Eve; NOT added to `architecture_decisions.md`)

> **ADR-108 (draft): A session works on its own copy of the recipe; the recipe list is a list of templates (2026-12-02)**
>
> **Status:** PROPOSED. Decided in substance by Eve on 2026-12-02 (D-0954 to D-0956, D-0958 to D-0963, D-0966); this text is an agent's and waits for her yes. **Extends:** ADR-107 (the gate also checks a session's copy), D-0947 (from "a restored session" to "every session"). **Reconsiders:** D-0102 on what HOME opens; D-0723 on the identity of a session (once Eve answers section 6, question 3).
>
> **Context.** A session kept a copy of the recipe (D-0721) but HOME ran the recipe on disk, except after a Restore (D-0947). One session could therefore run two recipe versions depending on the route, and an edit of the recipe on disk changed the tables of an open session with only an event in its register (`session_register.py:319` `note_recipe`). Eve asked whether HOME should work from the session (D-0953) and chose option c (D-0954).
>
> **Decision.**
> 1. The recipes the deployment offers in HOME are **templates** ("data analysis templates", D-0955). A template is never run by HOME itself.
> 2. When the user chooses a template and its data is there, the app takes a **copy** of the template's files (the snapshot of D-0721, by hash) and finds or makes the session; the session's register points to that copy.
> 3. **Every reader of the recipe in HOME, the audit and the export reads the session's copy**, through one function (`DataOrchestrator.recipe_file`). The audit recipe is the copy plus the audit steps (D-0102, D-0120, D-0040).
> 4. The copy is checked like a recipe on disk (structure and data, ADR-107) before it runs; a copy that fails is shown with its reason and runs nothing.
> 5. When the template's hash differs from the session's copy, HOME tells the user and offers "Keep my copy" and "Start a new session on the new template". Nothing is forced. There is no "update" act (D-0958).
> 6. A session records the app version (from `pyproject.toml`), the polars and plotnine versions and the git commit. A session made with another app, polars or plotnine version is refused, for now; the commit is recorded, not compared (D-0956, D-0961, D-0963). During development a refused session is deleted, not converted (D-0962).
> 8. A session is the unit of work: every data file it uses is copied into the app's store when the session is made and read from there (D-0966, D-0720).
> 7. The same content gives the same keys (ADR-089, ADR-101): a copy whose files equal the template gives the same stored tables.
>
> **Consequences.** A fixed template reaches only a new session. Old sessions stay reproducible on their own copy and their own data. BLUEPRINT edits templates, never a session's copy (D-0847). The disk recipe is read only to take a copy and to compare it with a session's copy.

## 4. The places that change (READ on `task/session-d5`, grouped by slice)

The scout's list (`tmpAI/reports/session_workspace_scout.md` section 4, 20 places, read on `dev`) was checked on the branch. Most readers already go through the one seam since S6b: `DataOrchestrator.recipe_file` (`orchestrator.py:218-225`), guarded by `app/tests/test_recipe_file_authority.py` (a reader that builds a recipe path itself fails it). Those readers need no change: `opening_handlers.py:108`, `home_theater.py:391`, `:431`, `audit_view.py:69`, `:98`, `:115`, `audit_trial.py:270`, `:392`, `audit_run.py:463`, `export_handlers.py:1685`, `:1877`.

**W1 (versions recorded)**
- `app/modules/session_register.py:224-258` `new_register` (a `versions` record beside `recipe_snapshots`, line 242).
- `app/modules/session_manager.py:477-531` `ensure_register` (writes the record; an event when the versions of the running app differ from the register's).
- `app/modules/audit_log_use.py:22-25` `APP_VERSION` (RAN: "unknown" in this checkout; D-0961: read it from `pyproject.toml`).
- `libs/utils/src/utils/engines.py:60-73` `engine_versions` (the one reader of library versions; `dev`).
- `app/handlers/export_handlers.py:192-194` (`sw_versions`: python, polars, shiny, plotnine read with `__version__`) and `:2609` `_session_record` (the bundle's `session` block); `app/modules/engine_record.py:86-96` (`library_versions`).
- `pyproject.toml:7` (`version = "0.1.0"`; `dev`): the one source of the app version (D-0961).
- `app/handlers/export_handlers.py` around `:182` (`git describe --tags --always`): the commit the export already reads; W1 records it in the register too (D-0961).

**W2 (the session's copy is the only run)**
- `app/src/server.py:96-105` `active_cfg`, and `app/handlers/recipe_gate_handlers.py:132-154` `usable_config`: the branch for "no run" (`:147-154`) loads the disk recipe (`:152` builds the path itself); with W2 a view that has data always has a run.
- `app/modules/orchestrator.py:218-245` `recipe_file`, `recipe_disk_file`, `set_recipe_run`: the seam stays; the disk path is returned only for a template that has no session yet (nothing is built then).
- `app/handlers/home_theater.py:2127-2200` `_sync_session_provenance`: today it reads `active_cfg()` (`:2150`) BEFORE it finds or makes the register (`:2177`); the order must become: copy, then session, then run, then read.
- `app/modules/session_manager.py:477-531` `ensure_register`: today an existing session follows the disk recipe (`note_recipe` at `:523`, a new snapshot at `:530`); with W2 it keeps its copy.
- `app/modules/session_register.py:319` `note_recipe` (the event `recipe_change` changes meaning: the template changed, the session did not).
- `app/handlers/session_handlers.py:700-705`, `:780-816`, `:848`, `:900` (Restore sets the run; the code that ends a run when the session was saved on the disk recipe goes, because every session has a copy).
- `app/modules/recipe_run.py:147-160` (`run_banner_words`, `run_record`: the "recipe on disk" branch of the export record goes; the banner becomes the line "this session runs on its copy of the template ...").
- `app/handlers/recipe_run_handlers.py` (the banner only: its button is removed before the merge of `task/session-d5`, D-0959).
- `app/handlers/export_handlers.py:203` (the fallback to `bootloader.available_data_analysis_recipes` when there is no orchestrator).
- `app/handlers/opening_handlers.py:102` (the opening checks the template is in the list; with W2 it checks the session's copy passed its gate).
- `app/modules/bundle_importer.py:349` (reads the original of an imported bundle from the template list: to check in W2).
- Rename (D-0955): `app/handlers/home_theater.py:2766` (label "Data analysis recipe"), `app/modules/recipe_start.py:19-20` (prompt and the line that names the list), `app/modules/sidebar_registry.py:37` (panel label "Data analysis recipe Choice"), the tests that assert these words, `ui_implementation_contract.md` section 11d.
- Unchanged by design: the stored tables `<recipe id>@<table>` (D-0771) and the keys by content (`cache_keys.py:518` hashes the files relative to the recipe's folder, so a copy written with the same relative paths has the same hash; S6b test `test_the_kept_copy_is_written_as_a_recipe_that_loads_with_the_hash_of_the_save`, `test_recipe_run.py:104`).

**W3 (template changed)**
- `app/modules/recipe_snapshot.py:157` `difference` and `difference_words` (reused for the notice: which files differ).
- `app/modules/recipe_run.py:43` `disk_hash_of` (the hash of the template now).
- `app/modules/session_register.py:332` `snapshot_record` and the register's `recipe_snapshots`.
- A new output in HOME (its own handler, as `recipe_run_handlers.py`), and `session_manager.ensure_register` for "Start a new session on the new template" (depends on section 6, question 3).

**W4 (import refusal)**
- `app/modules/session_manager.py:796-860` `import_session_zip` (the format check at `:853`; the version check sits beside it, before anything is written) and `:926` `_note_import`.
- `app/handlers/session_handlers.py:335`, `:362` (the import and its notice).
- The same check on a LOCAL session (D-0961 refuses "a session", not only an import): `session_manager.ensure_register` and `session_handlers._restore_session` (`:721`).

**W5 (all data into the session)**
- `app/modules/orchestrator.py:276-300` `locate_dataset_file`: the one seam; its first branch already returns the copy of a table in the per-session mapping (`_session_files`, S5) and raises `StoredFileMissing` when that copy is gone. Unchanged.
- `app/modules/data_store.py:101` `put` (copy into the store by content hash, the same bytes kept once), `:227` `session_files_of_register` (the mapping from a register), `:244` `stored_data_problem` (Restore refuses a missing copy), `:314` `session_intake`.
- `app/modules/session_manager.py:335-340` `files_now` (the files the view reads now) and `:477-531` `ensure_register` (where a new session is made).
- `app/handlers/home_theater.py:2127-2200` `_sync_session_provenance` (calls `ensure_register`; W5 copies before it, W2 has already moved the order).
- `app/modules/session_register.py:121` `describe_files` (`stored` per file), `:270` `note_stored`.
- The session zip: `session_manager.py:779` `export_session_zip`, `:797-860` `import_session_zip` and the import limits `:1060-1061` (1 MB zip, 10 MB unpacked by default, D-0283).
- `app/modules/session_growth.py:23-34` (`GrowthLimits`: app folder 1 GB notice, 3 GB strong; 5 and 10 sessions).

## 5. The slices, one after another

Never in parallel: they share `session_manager.py`, `session_register.py`, `home_theater.py` and the export.

**Order (PROPOSED).**
1. Merge `task/session-d5` into `dev` (before the demo, D-0957). Everything below builds on it.
2. The demo (2026-12-08).
3. The `testing/` folder move (D-0801, D-0870 to D-0876), when no branch is open: between the demo and W1. It moves the recipe folders and the test fixtures that W2 reads; doing it first avoids a rebase of W2 over moved files. RECORD CONTRADICTION (rule H, not resolved here): D-0895 moves the timing of this move (Q-050 a) to "before the demo", while `tasks.md:635` says its timing "waits for Eve". The coordinator settles it; if it is not done before the demo, it goes here.
4. W1, W2, W5, W3, W4, in this order (PROPOSED). W5 right after W2 because both change the open order in `_sync_session_provenance` and `ensure_register`; W4 last because what a session zip holds (W5) changes what an import checks.
5. Items 26 to 28 (slice S7, the metadata update) after W2, because S7 re-runs the steps on the session's recipe and W2 changes which recipe that is; S7 has no update part (D-0958). S7 waits for Eve's answers anyway.

### W1: record the app version, polars, plotnine and the git commit (D-0961) `[sonnet/medium]`

- **What changes.** The register records, when it is made, the app version and the engine versions (python, polars, plotnine; PROPOSED: also shiny and the other libraries `engine_versions` lists), read from the installed packages, never typed. The export writes the register's versions and the running app's versions side by side (it already writes the running ones, `export_handlers.py:192-194`). The app version is read from `pyproject.toml` (D-0961), the commit from git; when git is not there the commit is written "not recorded" (PROPOSED). The refusal itself is W4.
- **Format number.** PROPOSED: the field is optional, so the number stays 8 (as S6 did for `recipe_snapshots`); a register without it reads "versions not recorded". The alternative (9, refusing every earlier session) is section 6, question 6.
- **Tests that must fail first.** A new register holds the versions read from `importlib.metadata` (monkeypatched, so the test fails if they are typed in); a register made under polars X opened under polars Y writes one event and the notice names both; a register without the field reads "not recorded" and is not refused; the export's `session` block holds both sets; the app version equals the `pyproject.toml` version also when the root package is not installed (fails today: "unknown"); the commit is written and never used in a comparison.
- **Risk.** Low. The app version is honest only when someone raises it at a release (D-0824 deferred).
- **Must not touch.** The keys of stored tables (the versions are not part of a table key: ADR-101; PROPOSED); the audit log format.

### W2: HOME, the audit and the export run on the session's copy; the rename `[opus/high]`

- **What changes.** One order at every open, through the one seam: (1) the user chooses a template; (2) the app takes the snapshot of its files in memory and writes the copy folder (`recipe_copies/<hash>/`, derived data, cleaned at start: `recipe_run.py:134`); (3) the structure and data checks run on that copy (`copy_gate`, `data_status(recipe_path=)`); (4) when the data is usable, the session is found or made and the snapshot is kept in the store with the register's pointer (D-0721); (5) the run is set (`set_recipe_run`) and only then is anything read or built. PROPOSED: between step 2 and step 5 nothing reads the disk recipe again, so the check, the session and the build read the same bytes; a snapshot is written to the store only when a session refers to it (no orphan in the store, D-0722). A session found with another copy keeps its copy (W3 tells the user). The banner becomes one line: "This session runs on its copy of the template '<name>' (taken <date>)." (PROPOSED words). (The button "Use the recipe on disk" is already gone, D-0959.) The left panel and its label say "Data analysis templates" (D-0955; PROPOSED: HOME's left panel only, docs updated in the same change).
- **Tests that must fail first.** (a) A session opened from a template whose file is then edited on disk keeps building the same rows and the same picture (fails today: the open session follows the disk, `note_recipe`). (b) Every reader of the recipe in a view with data reads the copy: extend `test_recipe_file_authority.py` so that `recipe_file` returns the disk path only when no session exists. (c) Same content, same key: a copy whose files equal the template gives the same stored-table keys and rebuilds nothing (ADR-089; the S6b test checks the recipe hash only). (d) Two sessions on the same recipe id with different copies, in two views: no mixing of rows (D-0771 hazard test, extended to versions). (e) The export names the copy's hash and the copy runs alone (`test_audit_recipe_runs_alone.py` on a copy). (f) A copy that fails its structure check runs nothing and says why. (g) The label text: the test that reads the label fails until it says "Data analysis templates". Edge cases: a template removed from disk after the session was made (the session still runs and restores); a template that fails its gate now (the session runs on its copy, the notice says the template has a problem); a recipe with an include above its own folder (`test_recipe_run.py:117`).
- **Risk.** High: it changes what every view runs. Two copies of one recipe id rebuild the stored tables alternately (`<recipe id>@<table>` with a key check: correct, slower; REASONED, not measured). The opening order (copy before `active_cfg`) touches the reactive order of `home_theater.py`. Browser tests of the opening and the audit must run (the `reviewer`'s selection, D-0798).
- **Must not touch.** BLUEPRINT (it edits the templates on disk; D-0847, D-0848). The audit engine (`audit_view`, `audit_trial`, `audit_run` already read through the seam). The stored-table naming (D-0771). The data store and its retention (D-0722, D-0931). The session format number, unless Eve answers question 6 otherwise.

### W5: all data into the session (D-0966) `[sonnet/high]`

- **What changes (mechanism PROPOSED).** When a session is made (at its first open, the moment W2 makes or finds the register), every data file the view reads for it that is not already a copy in the store (the recipe's own data at its `source.path`, a file found by table name in `raw_data`, a file of a recipe imported from a bundle, test data) is copied into the store with the function uploads already use (`data_store.put`: named by its content hash, the same bytes kept once, D-0720), and the register records it as `stored` with its store path (as an upload is, S5). The view's per-session mapping (`set_session_files`) then names the copy, so every reader finds it through the one seam `locate_dataset_file` (first branch, `orchestrator.py:289-293`); no reader changes. The recipe copy itself is NOT rewritten: its `source.path` lines stay as the template wrote them (PROPOSED, option b of section 6, question 9, OPEN); the register records, per table, the original path as provenance (a new field: today it records `original_name`, `date`, `size`, `sha256`, `source`, `stored` and `store_path`, not the path; `session_register.py:121-142` on `task/session-d5`). The order at the open: copy the file, take its hash from the copy (the hash is taken once, at the copy, D-0744), look the session up with that hash, then build. Nothing reads the user's file again for that session. The user's files are never written, moved or deleted (D-0720). The metadata file is copied the same way, and a new metadata version (S7) is copied when it is added.
- **A session made before W5** (its files read at the recipe's place, `stored: false`): PROPOSED: at its next open or Restore, a file that still has the hash the register recorded is copied (exact, nothing changes); a file that changed is refused as today (D-0836) and the user deletes the session (D-0962). No conversion code beyond the one copy function.
- **What it costs.** Disk: each distinct file once, shared by every session that uses the same bytes (content-addressed). The demo data is small (RAN: `du -sh assets/test_data` = 4.3 MB for all test data). A pipeline deployment that reads large files from `raw_data` (`data_lookup: by_dataset_id`) doubles their size on disk: the growth warning of the `task/session-d5` branch applies (`session_growth.py:23-34`: app folder 1 GB notice, 3 GB strong; above 5 and 10 sessions) and nothing is blocked (D-0722). Time: one copy and one hash per new file at the first open; later opens find the copy.
- **What it changes in Restore.** A Restore reads the session's own copies (`session_files_of_register`); the refusal "the recipe's own data file changed" (D-0836) disappears for a session made after W5, because the session holds its copy. A copy deleted outside the app is still refused, naming the file (`stored_data_problem`, D-0744).
- **What it changes in the session zip (FOR_EVE item 22, OPEN).** Options as in the file: a. nothing travels (as built: the import names what is missing, the user uploads the same files again, checked by hash); b. the recipe copies travel, the data does not; c. both travel, with a size warning and a tick "include my data files" (as D-0301). **Recommendation: b always, and c as a tick that is OFF by default.** The recipe copy must travel, else an imported session cannot run at all under W2 (D-0960 refuses a missing copy). The data may come from colleagues and may not be public, so the user includes it only by an explicit tick, told plainly ("the data files go into the zip; check that you may share them"); without the tick the receiver uploads the same files, checked by their hash. The import limits (1 MB zip, 10 MB unpacked by default, D-0283, `session_manager.py:1060-1061`) are too small for most data: see the new question 4.
- **Tests that must fail first.** A session opened on the recipe's own data reads a copy in the store (fails today: `stored: false`); the user's file is byte-equal and has the same modification time after the open; editing the recipe's own data file after the session was made changes no row of that session and its Restore is not refused (fails today: D-0836 refusal); two sessions on the same bytes share one stored file; deleting one session keeps the file the other uses (D-0931); a copy deleted outside the app is refused at Restore, naming the file; a session made before W5 whose file still has its recorded hash is copied at its next open, one whose file changed is refused and offers Delete; a file found by table name (`by_dataset_id`) and a file of a bundle import are copied too.
- **Risk.** Medium: disk use in pipeline deployments; the open order shares code with W2.
- **Must not touch.** The user's files (D-0720); the stored-table keys (they are keyed by data content, so a copy with the same bytes gives the same keys, ADR-089); the upload path of Data Import (already a copy).

### W3: the template changed: "Keep my copy" / "Start a new session on the new template" `[sonnet/high]`

- **What changes.** When a session's copy and the template on disk differ (by hash), HOME shows one notice: the template's name, the day it changed (the file's date), which files differ (`difference_words`), and two buttons. "Keep my copy" closes the notice for this session and this template hash (PROPOSED: kept in the register as an event, so it is not asked again until the template changes again). "Start a new session on the new template" makes a new session on the same main data with a copy of the new template, without the audit steps of the old one; the old session stays and can be restored (PROPOSED; depends on question 3). No update button (D-0958). When the template now fails its gate, the notice says so and offers only "Keep my copy".
- **Tests that must fail first.** The notice appears only when the hashes differ, and names the files; "Keep my copy" changes no row; "Start a new session" makes a second register whose copy is the new template, and the first register is unchanged (its file bytes equal before and after); a template that fails its gate offers no new session; the notice is not shown when the template is unchanged; the notice comes back after a second edit of the template.
- **Risk.** Medium: the two sessions on one main data meet the duplicate check (`session_manager.py:504-511`, `DuplicateSessions`); question 3 decides the rule.
- **Must not touch.** The run of the current session (W2), the audit steps, the data store.

### W4: refuse a session of another app or engine version (D-0956, D-0961) `[sonnet/medium]`

- **What changes.** `import_session_zip` compares the versions in the imported register with the running app, before anything is written, next to the format check (`session_manager.py:853`). A difference is refused with one plain line that names each version on both sides ("This session was made with polars 1.40.1 and plotnine 0.15.4; this app has polars 1.41.0 and plotnine 0.15.4. A session from another version is not imported, for now."; PROPOSED words). A register with no versions recorded (made before W1) is refused too (PROPOSED: the versions cannot be shown to be equal; D-0962: the user deletes it). The same check runs when a LOCAL session is reopened or restored after an upgrade (REASONED reading of D-0961, which refuses "a session"; the refused session shows the Delete button, D-0962). The commit is never compared (D-0961).
- **Tests that must fail first.** Same versions: imported; one engine differs: refused, nothing written (the sessions folder and the store are byte-equal before and after); app version differs: refused; versions missing: refused; a different commit with equal versions: imported; a local session made under polars X restored under polars Y: refused, Delete offered.
- **Risk.** Low in code. Every engine upgrade makes the earlier sessions unusable: decided (D-0956, D-0962), said here so nobody is surprised.
- **Must not touch.** The checks of D-0743 and D-0281 (an import equal to a stored session, the member names); no migration code (D-0962).

### The S6b button (resolved)

The button "Use the recipe on disk" of S6b ran the saved audit steps of a restored session on another recipe. Eve removed it before the merge of `task/session-d5` (D-0959); W2 has nothing to remove.

## 6. Questions for Eve (checked against the ledger on 2026-12-02, up to D-0966)

**Answered since the first version of this page:** the earlier question 1 (record the versions) and question 2 (what the app version is) by D-0961; question 5 (a local session after an upgrade) by D-0961 and D-0962 in direction: it is refused and the user deletes it (the reading that D-0961 covers local sessions is REASONED, see W4); question 7 (a session without its recipe copy) by D-0960 (Restore refused) and D-0962 (the user deletes it). The S9 re-keep of a copy whose recipe on disk is exactly the recorded version (`session_manager.py:535-551`) stays: it makes the copy present again and changes nothing. The numbers below are new.

1. **Two sessions on one recipe and one main data (D-0723).** "Start a new session on the new template" makes a second session on the same data. Options: a. the identity of a session becomes the template VERSION (its hash) plus the main data; the old session stays and can be restored; b. keep D-0723 strictly: the user deletes the old session first (export it before if needed), then the new one is made. **Recommendation a**: the old session stays reproducible and nothing is lost; b deletes work to follow a template. Label: the template's date tells them apart.
2. **Other main data (D-0713) starts "from the original recipe": which one?** Options: a. the template as it is now (a notice says when it differs from the copy of the session the user leaves); b. the copy of the session the user leaves, so both datasets run on the same version. **Recommendation a**, the plain reading of D-0713 and D-0954; b is a new feature (a choice of version) that can come later.
3. **The session format number.** W1, W2 and W5 add optional fields and change what a session runs. Options: a. stay at 8 (a session without a copy, versions or stored data is told as such, as S6 did); b. raise to 9 and refuse every earlier session (D-0312). **Recommendation a**: with D-0962 the user deletes what is refused anyway, so b gains little, and a keeps the sessions whose files are still exact. This is the open part of item 18 that D-0953 to D-0966 did not answer.
4. **Item 22 and the import limits (W5).** What travels in a session zip, and how big may it be? Options: a. nothing travels; b. the recipe copies travel, the data does not; c. b plus a tick "include my data files", off by default, with a size warning. **Recommendation c.** The data may come from colleagues and may not be public, so it never travels without an explicit tick. With the tick the zip exceeds the default import limits (1 MB zip, 10 MB unpacked, D-0283): sub-question: raise the defaults (to what), or keep them and let a deployment raise them (`session_import.max_zip_mb`, `max_unpacked_mb`)? **Recommendation: keep the defaults small and say in the refusal which deployment key raises them**; a safe default protects a shared server.
5. **Large data in a pipeline deployment (W5).** D-0966 copies every file, so a deployment that reads large result files from `raw_data` keeps a second copy of each. Options: a. copy always, the growth warning tells the user (1 GB, 3 GB); b. tell the user before the first copy when a file is larger than a size the deployment sets, and copy only after the yes. **Recommendation a** for now: simple (D-0962: "not over-complicate"), nothing silent (the warning exists), and the copy is what makes the session a unit of work; b can come with the deployment study after the demo (D-0875, D-0964).
6. **The gate on a copy (ADR-107).** S6b checks a copy at every open, cached by size and date (`bootloader.py:533-543`). Options: a. keep this: a copy is checked like any recipe; b. check a copy once, when it is kept, and trust it after. **Recommendation a**: a new app version may refuse an old copy (a checker change), and the user must see that, never a silent run.
7. **The audit recipe: a second stored copy, or derived?** D-0953 speaks of "the second copy for audit". Options: a. derived: the audit recipe is the session's copy plus the audit steps, made in memory as today and written only in the export (`audit_recipe/<id>_audited.yaml`); b. a second file kept in the session. **Recommendation a**: one source of truth; D-0040 ("copy minus audit steps = original") holds by construction.
8. **Retention of the only copy of a recipe version or a data file** (D-0722, D-0931). A session may hold the only copy of an old template version, and after W5 the only copy of a data file. Deleting the session deletes them (D-0722). Options: a. as decided: the confirmation of the delete names them and says when one is the only copy; b. keep them apart from the sessions. **Recommendation a**: decided in substance; only the sentence is new (PROPOSED: "This is the only copy of the template '<name>' as it was on <date>." and "This is the only copy of <file> (<date>, <size>); your own file, if you still have it, is not touched.").

9. **The data paths of the session's recipe copy (W5; Eve, 2026-12-02: "So it means that the original path of the default data need to be removed from the recipe and adapted to the path within the session in the session recipe...").** OPEN. Two options:
   - a. **Rewrite the data paths inside the session's recipe copy** so they point to the copies in the store. Pro: the copy is self-contained; a reader of the copy alone sees where its data is. Con: its text and hash then differ from the template, so the template-changed notice (W3) must compare something else (the copy before the rewrite); the store paths depend on the machine and the app folder, so the copy is not portable in a zip without a second rewrite; the original path is lost unless recorded elsewhere; same content no longer gives the same recipe hash (ADR-089 still holds for the tables, which are keyed by data content).
   - b. **Keep the recipe copy byte-identical to the template, and keep a mapping in the session register**: table -> stored copy (hash, original name, original path), resolved through the one seam that already serves uploads (`locate_dataset_file`, S5, D-0720). Pro: the hash comparison with the template keeps working (W3); the original path stays as provenance; the store is by hash, so the mapping is portable in a zip; the export writes in its recipe the paths of the data files in the bundle (as it does today for an upload). Con: the copy alone does not say where its data is: the register is needed beside it (the session is the unit, D-0966).
   - **What is built today (READ):** the mapping of option b exists for uploads. `DataOrchestrator.locate_dataset_file` returns the stored copy first when the table is in the per-session mapping (`dev` `orchestrator.py:245`, `:259`; `task/session-d5` `:276`, `:290`), set by `set_session_files` (`dev` `:231`; branch `:262`); the mapping is rebuilt from a register by `data_store.session_files_of_register` (`dev` `data_store.py:198`; branch `:227`), whose records hold `sha256`, `original_name` and `store_path` (`data_store.py:56-61` on `dev`, `SessionFile`; `session_register.py:121-139` on `dev`, `describe_files`). The original PATH is not recorded today.
   - **Recommendation b (the coordinator's, and this page's):** it reuses the seam already built and tested for uploads, keeps W3's comparison by hash, keeps the provenance, and keeps the copy identical to what Eve chose. It removes the original path from what the session READS (the reader asks the register first) without rewriting the recipe text, which meets the intent of her sentence. W5 adds only the original path to the register records.

**Not asked (answered by the ledger):**
- Which recipe BLUEPRINT edits: the templates or its own drafts, never a session's copy. D-0847 requires that BLUEPRINT's recipes differ from HOME's; D-0954 makes HOME run copies; BLUEPRINT is not used until it is designed (D-0848). CONFIRM only, nothing to build now.
- What the export hashes: the session's copy (D-0954: the export works on the copy). PROPOSED detail: the export also writes the template's hash now and whether it differs, as information (S6b already writes the disk hash, `recipe_run.py:159`).
- An "update to the current recipe" act: deferred (D-0958).
- Running a session's recipe on another engine: not possible (D-0963).
