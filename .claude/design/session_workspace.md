# A session works on its own copy of the recipe (design; NOTHING of it is built)

**Status (2026-12-02).** Design page of task SESSION-WORKSPACE-BUILD, written before the demo as Eve asked (D-0957). The build is after the demo (D-0954, D-0957). It builds on the sessions code of branch `task/session-d5` (slices S3, S6, S6b, S9, S10), which is merged into `dev` first (D-0957). Every `file:line` below was READ on `task/session-d5` at commit `029fcef9` unless it says `dev`.
**Tags.** DECIDED (a ledger line taken by EVE), PROPOSED (the author's; Eve accepts or changes it; nothing is built from it before she does), OPEN (a question for Eve, section 6). **Evidence words:** READ (file:line), RAN (a command was run), REASONED.
**Read with:** `.claude/design/session_register.md` (the register, the store, the slices S1 to S11), ADR-107 (the recipe gate of HOME), ADR-089 and ADR-101 (keys by content), `.claude/design/home_audit_what_is_true_now.md` (the audit).

## 1. The model in five sentences

1. The list of recipes in HOME's left panel is a list of **templates**, named "data analysis templates" (D-0954, D-0955).
2. Choosing a template, with its data, **opens a session**; the session keeps **its own copy** of the recipe (D-0954, D-0721).
3. HOME, the audit and the export **work on the session's copy**, from the first open, not only after a Restore (D-0954; today only a Restore runs on the copy, D-0947).
4. When the template changes later, the user **is told** and chooses "Keep my copy" or "Start a new session on the new template"; nothing is forced and there is no "update" act for now (D-0954, D-0958).
5. A session records the app, polars and plotnine versions it was made with, and an **imported** session made with another version is **refused**, for now (D-0956).

What the user sees: the left panel says "Data analysis templates"; a line at the top of HOME says which copy the session runs on (the template's name, the day the copy was taken); when the template changed, a notice with the two choices; at an import of another version, one plain refusal that names both versions.

## 2. What is decided, what is not

### Decided (ledger lines taken by EVE, read 2026-12-02)

| Line | What it says, in one line |
|---|---|
| D-0954 | Option c: a session works on its own copy of the recipe; choosing a recipe from the list opens a session; HOME, the audit and the export work on the copy; the list serves as templates; a changed template is told, with "Keep my copy" / "Start a new session on the new template"; nothing forced. |
| D-0955 | The recipe list in HOME's left panel and its panel title are named "data analysis templates". When the rename is built, and whether other places change, is NOT decided. |
| D-0956 | An imported session made with another app version or another engine version (polars, plotnine) is refused, for now; to be reviewed later. |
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

- D-0954 point (iii), recording the versions: D-0956 implies it (the agent's reading in the ledger, "to be confirmed"). This page treats W1 as needed by D-0956 and asks Eve to confirm (section 6, question 1).
- What "app version" means (the root package is not installed: RAN, `importlib.metadata` finds no `SPARMVET_VIZ`; `pyproject.toml:7` says `0.1.0`; release labels are deferred, D-0824). Section 6, question 2.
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
| D-0947 | A RESTORED session runs on its kept copy. | EVERY session runs on its copy; there is no run on the disk recipe in HOME. S6b's button "Use the recipe on disk" (`recipe_run_handlers.py:23-24`, `:49-60`) goes: it runs saved steps on another recipe, which is an update act that D-0958 defers. | Ledger note (reading of D-0954 and D-0958; see the finding at the end of section 5). |

### Draft ADR (PROPOSED, for Eve; NOT added to `architecture_decisions.md`)

> **ADR-108 (draft): A session works on its own copy of the recipe; the recipe list is a list of templates (2026-12-02)**
>
> **Status:** PROPOSED. Decided in substance by Eve on 2026-12-02 (D-0954, D-0955, D-0956, D-0958); this text is an agent's and waits for her yes. **Extends:** ADR-107 (the gate also checks a session's copy), D-0947 (from "a restored session" to "every session"). **Reconsiders:** D-0102 on what HOME opens; D-0723 on the identity of a session (once Eve answers section 6, question 3).
>
> **Context.** A session kept a copy of the recipe (D-0721) but HOME ran the recipe on disk, except after a Restore (D-0947). One session could therefore run two recipe versions depending on the route, and an edit of the recipe on disk changed the tables of an open session with only an event in its register (`session_register.py:319` `note_recipe`). Eve asked whether HOME should work from the session (D-0953) and chose option c (D-0954).
>
> **Decision.**
> 1. The recipes the deployment offers in HOME are **templates** ("data analysis templates", D-0955). A template is never run by HOME itself.
> 2. When the user chooses a template and its data is there, the app takes a **copy** of the template's files (the snapshot of D-0721, by hash) and finds or makes the session; the session's register points to that copy.
> 3. **Every reader of the recipe in HOME, the audit and the export reads the session's copy**, through one function (`DataOrchestrator.recipe_file`). The audit recipe is the copy plus the audit steps (D-0102, D-0120, D-0040).
> 4. The copy is checked like a recipe on disk (structure and data, ADR-107) before it runs; a copy that fails is shown with its reason and runs nothing.
> 5. When the template's hash differs from the session's copy, HOME tells the user and offers "Keep my copy" and "Start a new session on the new template". Nothing is forced. There is no "update" act (D-0958).
> 6. A session records the app version and the engine versions (polars, plotnine) it was made with. An imported session made with other versions is refused, for now (D-0956).
> 7. The same content gives the same keys (ADR-089, ADR-101): a copy whose files equal the template gives the same stored tables.
>
> **Consequences.** A fixed template reaches only a new session. Old sessions stay reproducible on their own copy. BLUEPRINT edits templates, never a session's copy (D-0847). The disk recipe is read only to take a copy and to compare it with a session's copy.

## 4. The places that change (READ on `task/session-d5`, grouped by slice)

The scout's list (`tmpAI/reports/session_workspace_scout.md` section 4, 20 places, read on `dev`) was checked on the branch. Most readers already go through the one seam since S6b: `DataOrchestrator.recipe_file` (`orchestrator.py:218-225`), guarded by `app/tests/test_recipe_file_authority.py` (a reader that builds a recipe path itself fails it). Those readers need no change: `opening_handlers.py:108`, `home_theater.py:391`, `:431`, `audit_view.py:69`, `:98`, `:115`, `audit_trial.py:270`, `:392`, `audit_run.py:463`, `export_handlers.py:1685`, `:1877`.

**W1 (versions recorded)**
- `app/modules/session_register.py:224-258` `new_register` (a `versions` record beside `recipe_snapshots`, line 242).
- `app/modules/session_manager.py:477-531` `ensure_register` (writes the record; an event when the versions of the running app differ from the register's).
- `app/modules/audit_log_use.py:22-25` `APP_VERSION` (RAN: "unknown" in this checkout).
- `libs/utils/src/utils/engines.py:60-73` `engine_versions` (the one reader of library versions; `dev`).
- `app/handlers/export_handlers.py:192-194` (`sw_versions`: python, polars, shiny, plotnine read with `__version__`) and `:2609` `_session_record` (the bundle's `session` block); `app/modules/engine_record.py:86-96` (`library_versions`).
- `pyproject.toml:7` (`version = "0.1.0"`; `dev`).

**W2 (the session's copy is the only run)**
- `app/src/server.py:96-105` `active_cfg`, and `app/handlers/recipe_gate_handlers.py:132-154` `usable_config`: the branch for "no run" (`:147-154`) loads the disk recipe (`:152` builds the path itself); with W2 a view that has data always has a run.
- `app/modules/orchestrator.py:218-245` `recipe_file`, `recipe_disk_file`, `set_recipe_run`: the seam stays; the disk path is returned only for a template that has no session yet (nothing is built then).
- `app/handlers/home_theater.py:2127-2200` `_sync_session_provenance`: today it reads `active_cfg()` (`:2150`) BEFORE it finds or makes the register (`:2177`); the order must become: copy, then session, then run, then read.
- `app/modules/session_manager.py:477-531` `ensure_register`: today an existing session follows the disk recipe (`note_recipe` at `:523`, a new snapshot at `:530`); with W2 it keeps its copy.
- `app/modules/session_register.py:319` `note_recipe` (the event `recipe_change` changes meaning: the template changed, the session did not).
- `app/handlers/session_handlers.py:700-705`, `:780-816`, `:848`, `:900` (Restore sets the run; the code that ends a run when the session was saved on the disk recipe goes, because every session has a copy).
- `app/modules/recipe_run.py:147-160` (`run_banner_words`, `run_record`: the "recipe on disk" branch of the export record goes; the banner becomes the line "this session runs on its copy of the template ...").
- `app/handlers/recipe_run_handlers.py` (the button "Use the recipe on disk" goes, see section 3).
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

## 5. The slices, one after another

Never in parallel: they share `session_manager.py`, `session_register.py`, `home_theater.py` and the export.

**Order (PROPOSED).**
1. Merge `task/session-d5` into `dev` (before the demo, D-0957). Everything below builds on it.
2. The demo (2026-12-08).
3. The `testing/` folder move (D-0801, D-0870 to D-0876), when no branch is open: between the demo and W1. It moves the recipe folders and the test fixtures that W2 reads; doing it first avoids a rebase of W2 over moved files. RECORD CONTRADICTION (rule H, not resolved here): D-0895 moves the timing of this move (Q-050 a) to "before the demo", while `tasks.md:635` says its timing "waits for Eve". The coordinator settles it; if it is not done before the demo, it goes here.
4. W1, W2, W3, W4, in this order.
5. Items 26 to 28 (slice S7, the metadata update) after W2, because S7 re-runs the steps on the session's recipe and W2 changes which recipe that is; S7 has no update part (D-0958). S7 waits for Eve's answers anyway.

### W1: record the app, polars and plotnine versions `[sonnet/medium]`

- **What changes.** The register records, when it is made, the app version and the engine versions (python, polars, plotnine; PROPOSED: also shiny and the other libraries `engine_versions` lists), read from the installed packages, never typed. The export writes the register's versions and the running app's versions side by side (it already writes the running ones, `export_handlers.py:192-194`). When the running app differs from the register's versions, the register gets one event and HOME says it once (PROPOSED: a notice, not a refusal; section 6, question 5). What "app version" is waits for section 6, question 2.
- **Format number.** PROPOSED: the field is optional, so the number stays 8 (as S6 did for `recipe_snapshots`); a register without it reads "versions not recorded". The alternative (9, refusing every earlier session) is section 6, question 6.
- **Tests that must fail first.** A new register holds the versions read from `importlib.metadata` (monkeypatched, so the test fails if they are typed in); a register made under polars X opened under polars Y writes one event and the notice names both; a register without the field reads "not recorded" and is not refused; the export's `session` block holds both sets; an "unknown" app version is written as "unknown", never as a number.
- **Risk.** Low. An "unknown" app version makes W4 meaningless until question 2 is answered.
- **Must not touch.** The keys of stored tables (the versions are not part of a table key: ADR-101; PROPOSED); the audit log format.

### W2: HOME, the audit and the export run on the session's copy; the rename `[opus/high]`

- **What changes.** One order at every open, through the one seam: (1) the user chooses a template; (2) the app takes the snapshot of its files in memory and writes the copy folder (`recipe_copies/<hash>/`, derived data, cleaned at start: `recipe_run.py:134`); (3) the structure and data checks run on that copy (`copy_gate`, `data_status(recipe_path=)`); (4) when the data is usable, the session is found or made and the snapshot is kept in the store with the register's pointer (D-0721); (5) the run is set (`set_recipe_run`) and only then is anything read or built. PROPOSED: between step 2 and step 5 nothing reads the disk recipe again, so the check, the session and the build read the same bytes; a snapshot is written to the store only when a session refers to it (no orphan in the store, D-0722). A session found with another copy keeps its copy (W3 tells the user). The banner becomes one line: "This session runs on its copy of the template '<name>' (taken <date>)." (PROPOSED words). The button "Use the recipe on disk" goes. The left panel and its label say "Data analysis templates" (D-0955; PROPOSED: HOME's left panel only, docs updated in the same change).
- **Tests that must fail first.** (a) A session opened from a template whose file is then edited on disk keeps building the same rows and the same picture (fails today: the open session follows the disk, `note_recipe`). (b) Every reader of the recipe in a view with data reads the copy: extend `test_recipe_file_authority.py` so that `recipe_file` returns the disk path only when no session exists. (c) Same content, same key: a copy whose files equal the template gives the same stored-table keys and rebuilds nothing (ADR-089; the S6b test checks the recipe hash only). (d) Two sessions on the same recipe id with different copies, in two views: no mixing of rows (D-0771 hazard test, extended to versions). (e) The export names the copy's hash and the copy runs alone (`test_audit_recipe_runs_alone.py` on a copy). (f) A copy that fails its structure check runs nothing and says why. (g) The label text: the test that reads the label fails until it says "Data analysis templates". Edge cases: a template removed from disk after the session was made (the session still runs and restores); a template that fails its gate now (the session runs on its copy, the notice says the template has a problem); a recipe with an include above its own folder (`test_recipe_run.py:117`).
- **Risk.** High: it changes what every view runs. Two copies of one recipe id rebuild the stored tables alternately (`<recipe id>@<table>` with a key check: correct, slower; REASONED, not measured). The opening order (copy before `active_cfg`) touches the reactive order of `home_theater.py`. Browser tests of the opening and the audit must run (the `reviewer`'s selection, D-0798).
- **Must not touch.** BLUEPRINT (it edits the templates on disk; D-0847, D-0848). The audit engine (`audit_view`, `audit_trial`, `audit_run` already read through the seam). The stored-table naming (D-0771). The data store and its retention (D-0722, D-0931). The session format number, unless Eve answers question 6 otherwise.

### W3: the template changed: "Keep my copy" / "Start a new session on the new template" `[sonnet/high]`

- **What changes.** When a session's copy and the template on disk differ (by hash), HOME shows one notice: the template's name, the day it changed (the file's date), which files differ (`difference_words`), and two buttons. "Keep my copy" closes the notice for this session and this template hash (PROPOSED: kept in the register as an event, so it is not asked again until the template changes again). "Start a new session on the new template" makes a new session on the same main data with a copy of the new template, without the audit steps of the old one; the old session stays and can be restored (PROPOSED; depends on question 3). No update button (D-0958). When the template now fails its gate, the notice says so and offers only "Keep my copy".
- **Tests that must fail first.** The notice appears only when the hashes differ, and names the files; "Keep my copy" changes no row; "Start a new session" makes a second register whose copy is the new template, and the first register is unchanged (its file bytes equal before and after); a template that fails its gate offers no new session; the notice is not shown when the template is unchanged; the notice comes back after a second edit of the template.
- **Risk.** Medium: the two sessions on one main data meet the duplicate check (`session_manager.py:504-511`, `DuplicateSessions`); question 3 decides the rule.
- **Must not touch.** The run of the current session (W2), the audit steps, the data store.

### W4: refuse an imported session of another app or engine version `[sonnet/medium]`

- **What changes.** `import_session_zip` compares the versions in the imported register with the running app, before anything is written, next to the format check (`session_manager.py:853`). A difference is refused with one plain line that names each version on both sides ("This session was made with polars 1.40.1 and plotnine 0.15.4; this app has polars 1.41.0 and plotnine 0.15.4. A session from another version is not imported, for now."; PROPOSED words). A register with no versions recorded (made before W1) is refused too (PROPOSED: the versions cannot be shown to be equal).
- **Tests that must fail first.** Same versions: imported; one engine differs: refused, nothing written (the sessions folder and the store are byte-equal before and after); app version differs: refused; versions missing: refused; an "unknown" app version on both sides: behaviour per question 2 (the test is written after the answer).
- **Risk.** Low in code; high for usability while the app version is not defined (question 2).
- **Must not touch.** The checks of D-0743 and D-0281 (an import equal to a stored session, the member names), the local sessions (question 5).

### A finding for the merge of `task/session-d5` (before the demo)

S6b adds the button "Use the recipe on disk" (`recipe_run_handlers.py:23-24`, `:49-60`): it runs the saved audit steps of a restored session on the recipe on disk, which they were not made on. D-0958 (2026-12-02) says the user has only "Keep my copy" or "Start a new session on the new template", and no update act. The button is the builder's (PROVISIONAL); no ledger line decided it. W2 removes it. Whether it ships in the demo is for the coordinator and Eve (REASONED: under D-0954 and D-0958 it is an update act without the re-measure that D-0721 asked for).

## 6. Questions for Eve (checked against the ledger on 2026-12-02; none is answered there)

1. **Recording the versions (D-0954 point iii).** D-0956 needs it; the ledger marks this as the agent's reading. Options: a. record them (W1); b. do not record, and refuse every import. **Recommendation a**: without a record, D-0956 refuses every import.
2. **What is "the app version"?** Today it is "unknown" (RAN: the root package is not installed) and `pyproject.toml` says `0.1.0`, never raised; release labels are deferred (D-0824). Options: a. the version in `pyproject.toml`, raised by hand at each release, and the app reads it from that file when the package is not installed; b. the git commit (every commit is a new version: every import between two development commits is refused); c. compare only the engine versions until the release labels exist (D-0824). **Recommendation c for now, then a with the release labels**: b blocks every exchange during development, and a is only honest once someone raises the number.
3. **Two sessions on one recipe and one main data (D-0723).** "Start a new session on the new template" makes a second session on the same data. Options: a. the identity of a session becomes the template VERSION (its hash) plus the main data; the old session stays and can be restored; b. keep D-0723 strictly: the user deletes the old session first (export it before if needed), then the new one is made. **Recommendation a**: the old session stays reproducible and nothing is lost; b deletes work to follow a template. Label: the template's date tells them apart.
4. **Other main data (D-0713) starts "from the original recipe": which one?** Options: a. the template as it is now (a notice says when it differs from the copy of the session the user leaves); b. the copy of the session the user leaves, so both datasets run on the same version. **Recommendation a**, the plain reading of D-0713 and D-0954; b is a new feature (a choice of version) that can come later.
5. **A LOCAL session after the app or an engine is upgraded.** D-0956 is about imports only. Options: a. refuse it like an import; b. run it, with a notice that names both versions, and the export writes both. **Recommendation b**: refusing would make every session unusable after each engine upgrade with no way to keep the work; the notice and the export keep it transparent. a is the consistent choice with D-0956 if Eve prefers it.
6. **The session format number.** W1 adds an optional field and W2 changes the meaning of a session (it always runs its copy). Options: a. stay at 8 (a session without a copy or versions is told as such: S6 did this); b. raise to 9 and refuse every earlier session (D-0312). **Recommendation a**: the earlier sessions are few and can still be restored; b deletes work without need. (This is the open part of item 18 that D-0953 to D-0958 did not answer.)
7. **A session without a copy** (made before S6, or imported without its copy, item 22). Under W2 it cannot run. Options: a. it is listed, cannot be opened, and says why; b. the app takes a copy of the template when the template's hash equals the hash the session recorded (S9 does this for a missing copy: `session_manager.py:535-551`), else a. **Recommendation b**: a copy that reproduces the recorded hash is exact, so nothing changes silently. Item 22 (do the copies travel in the zip) decides how often this happens: under W2, recommendation b of item 22 (the copies travel) becomes needed for an import to run at all.
8. **The gate on a copy (ADR-107).** S6b checks a copy at every open, cached by size and date (`bootloader.py:533-543`). Options: a. keep this: a copy is checked like any recipe; b. check a copy once, when it is kept, and trust it after. **Recommendation a**: a new app version may refuse an old copy (a checker change), and the user must see that, never a silent run.
9. **The audit recipe: a second stored copy, or derived?** D-0953 speaks of "the second copy for audit". Options: a. derived: the audit recipe is the session's copy plus the audit steps, made in memory as today and written only in the export (`audit_recipe/<id>_audited.yaml`); b. a second file kept in the session. **Recommendation a**: one source of truth; D-0040 ("copy minus audit steps = original") holds by construction.
10. **Retention of the only copy of a recipe version** (D-0722, D-0931). A session may hold the only copy of an old template version. Deleting the session deletes the copy (D-0722). Options: a. as decided: the confirmation of the delete names the copy and says it is the only one of that version; b. keep the copies of templates apart from the sessions. **Recommendation a**: already decided in substance; only the sentence is new (PROPOSED: "This is the only copy of the template '<name>' as it was on <date>.").

**Not asked (answered by the ledger):**
- Which recipe BLUEPRINT edits: the templates or its own drafts, never a session's copy. D-0847 requires that BLUEPRINT's recipes differ from HOME's; D-0954 makes HOME run copies; BLUEPRINT is not used until it is designed (D-0848). CONFIRM only, nothing to build now.
- What the export hashes: the session's copy (D-0954: the export works on the copy). PROPOSED detail: the export also writes the template's hash now and whether it differs, as information (S6b already writes the disk hash, `recipe_run.py:159`).
- An "update to the current recipe" act: deferred (D-0958).
