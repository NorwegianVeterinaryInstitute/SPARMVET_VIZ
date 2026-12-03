# Questions for Eve

2026-12-03 (second round): answers to 61, 65, 67, 69 recorded (D-1028 onward); new items 70 (blocking W4) and 71 (cgMLST in the demo); section 7 checked.

Owner: the coordinator. Scribe refresh 2026-12-02: reorganised into the sections Eve asked for (1. Blocking, 2. Recipe for the demo, 3. HOME, not blocking, 4. GALLERY, not blocking, 5. BLUEPRINT, 6. TEST_LAB, 7. Other). Earlier refreshes are in git.

**Rules (short).**
- A question is listed here only when the ledger (`.claude/knowledge/decision_ledger.md`) does not answer it. Search the ledger first and name the lines checked.
- Only Eve decides. Until she answers, the build goes on with the recommendation, marked PROVISIONAL.
- When Eve is answering, no agent writes in this file. Agents write here only after she says she is done.
- Her answers go to the ledger. They never stay only here.

## 1. Blocking

Items that block a branch, a slice, or work planned now. Each item says what it blocks.

### 70. The session as a sandbox that holds everything (blocking W4 and the zip step; from your answer to 69 (4))
- **Your answer.** A session is an isolated sandbox that holds all it needs. The files are copied into the session when it is made, and all the work is done from there.
- **What the session redesign already says, and where it differs from your answer.** The redesign (D-0966, steps W1 to W8) already makes the session the unit of work: every file a session uses is copied in. But D-0966 and the plan put those copies in ONE shared store of the app (`data_hashed/`), each named by its content, with the session pointing to them. The same file used by two sessions is then kept only once (D-0720, D-0931). W2 (built) already keeps the template copy there, and W4 plans the data there. No step of the plan puts the copies inside the session's own folder. The extra "run file", cleared at each start, exists only because the store names files by content while the app finds a template by its id in the file name (ADR-092).
- **What your answer changes (to confirm).**
  1. Each session folder holds its own template copy as ONE file named by the template id. That file is both the record and the file that runs, so the extra run file and its clearing go away. This also answers 69 (4).
  2. Each session folder holds its own copy of every data file, uploads and example data alike. The shared store goes away.
  3. Deleting a session deletes its folder, and nothing else is checked. The session zip is simply the folder, so it carries the template copy and the data (D-0981, D-1023) with no extra code.
  4. **Cost:** the same file used in three sessions is stored three times. For the test data (4.3 MB) this does not matter. For large pipeline results it doubles disk use per session; the growth warning tells you (10 GB, 20 sessions).
  5. The stored tables (the Parquet files the app builds from the data) stay outside the session. They are a cache: keyed by content, rebuilt when missing, never a record. Alternative: inside the session too. That is simpler to reason about, but tables are rebuilt for each session.
- **Options.** a. Points 1 to 5 as written. b. As a, but the stored tables also go inside the session. c. Keep the shared store (as built).
- **Recommendation.** a. It does what you asked and keeps the one rebuildable cache shared. It reverses "the same bytes are kept once" (D-0720, D-0931). No old session needs converting: W4 raises the format to 10, and older sessions are deleted (D-1024).
- **What it changes in the plan.** W2 (built) moves its template copy into the session folder. W4 copies the data into the session folder instead of the store. The zip step (62) becomes "zip the folder". W5, W6 and W7 are unchanged.
- **What waits for it.** W4 and the zip step (62). W7 (the notice for a changed template) does not wait and can be built next.

@eve: 



 


## 2. Recipe for the demo

About the demo recipe or the demo data.

### 71. Your cgMLST template in the demo (not blocking yet; needed before 2026-12-08 if you want to show it)
- **What.** Your cgMLST template is `assets/demo_recipes/cgmlst_hamming.yaml`. The demo reads templates from `testing/recipes/`, so it cannot offer cgMLST from where it is now.
- **Options.** a. You move it into `testing/recipes/` when it is ready; then an agent checks that the demo offers it. b. An agent moves it now, as it is.
- **Recommendation.** a, since it is your work in progress.
- **What waits for it.** Showing cgMLST in the demo.

@eve:

## 3. HOME, not blocking

About HOME: the sessions, the id log, the audit, the Filters, the lineage ("Path of the data") and the HOME screen.

Items 19, 22 to 25, 30, 40 to 59, 62 to 64, 66 to 69 are answered (2026-12-02 and 2026-12-03), except 65, which is deferred (see "Deferred after 2 - DEMO"); see the answered index. Items 60 and 61 (section 1) are answered too.

    




## 4. GALLERY, not blocking









About the GALLERY user space: the Gallery texts, the info fields, the pictures.

No open question in this section today. Item 39 is answered (2026-12-02); see the answered index.


## 5. BLUEPRINT

About the BLUEPRINT user space. No open question in this section today. BLUEPRINT is on hold until its design (see "Deferred after 2 - DEMO").

## 6. TEST_LAB

About the TEST_LAB user space. No open question in this section today.

## 7. Other (records, documents, process)

Items that fit none of the sections above: the records, the documents, the scripts and the process.

Checked 2026-12-03: all nine still open; 20, 21, 33, 35 and 36 updated to today's state.

### 20. Should the script `check_recipe_ids.py` also flag an `id:` that differs from its file name (not blocking)
- **What.** The script `assets/scripts/check_recipe_ids.py` is merged (tasks.md:739). It checks duplicate ids across the recipe files; it takes a file's root `id:` and falls back to the file name (script lines 37-45), and it does not compare the two. ADR-092 already makes the recipe check report an `id:` that differs from the file name (`.claude/rules/rules_data_analysis_recipe_structure.md:364-366`), so the same finding could be reported twice.
- **Options.** a. No: the script checks what its name says, the recipe check keeps the file name rule (as the builder proposes). b. Yes: the script also reports the difference.
- **Recommendation.** a.
- **What waits for it.** Nothing; the branch can be merged either way.
- **Ledger checked.** ADR-092 (`rules_data_analysis_recipe_structure.md` section 12). No ledger line for the id-versus-file-name point (checked 2026-12-03). D-0924 is the cross-folder memory of ids (ledger line 1079), not this point. D-0923 (ledger line 1078) is about duplicate ids only.

@eve:

### 21. Which recipe folders the pre-merge routine checks with `check_recipe_ids.py` (not blocking)
- **What.** The script takes the folders as arguments and has no folder of its own. Someone must name the folders each time the routine runs. Checked 2026-12-03: the recipe folder is now `testing/recipes` (D-0801), and the script's own example uses `testing/recipes` and `testing/recipes/retest` (`assets/scripts/check_recipe_ids.py:12`); no routine names folders yet (`.claude/rules/rules_toolchain.md:31`).
- **Options.** a. Name the folders in the pre-merge routine (for example the pipelines, the retest, the templates and the deployment folders). The script stays general. b. Put a default list of folders into the script.
- **Recommendation.** a.
- **What waits for it.** Nothing; the routine can be written after the merge of `task/data-checks`.
- **Ledger checked.** none found in this pass (the builder's recommendation, `tmpAI/reports/data-checks_builder.md`).

@eve:

### 31. CLAUDE.md file lists: add three knowledge files? (not blocking)
- **What.** Section 3 of `CLAUDE.md` does not name `.claude/knowledge/decision_ledger.md`, `.claude/knowledge/test_quality_register.md` or `.claude/knowledge/demo_deliberate_oddities.md`. All three files exist (checked 2026-12-02). Agents may not change `CLAUDE.md` without your yes.
- **Options.** a. Add the three to section 3.4. b. Leave as is.
- **Recommendation.** a. The ledger is read by every agent through `decision_compliance.md`.
- **Ledger checked.** The survey report `tmpAI/reports/doc_review_survey*.md` (the section 3 gap is its finding; `CLAUDE.md` itself was not re-read for this item).

@eve:

### 32. Which phase is the project in? Tombstone expiry (not blocking)
- **What.** `implementation_plan_master.md` does not say the current phase. Tombstones say "expires Phase 36" in some files and "Phase 40" in others (`ui_implementation_contract.md`, `rules_css_style_spec.md`, the plan around line 36). Without a current phase no agent can tell which tombstones to delete.
- **Options.** a. Eve names the current phase in the plan. b. Tombstones get a date instead of a phase.
- **Recommendation.** b. Phases are no longer used for planning, so a date is easier to check (reasoned, not decided).
- **Ledger checked.** Survey report `tmpAI/reports/doc_review_survey*.md`. No ledger line on the current phase found in this pass.

@eve:

### 33. UML model still has old words (not blocking)
- **What.** `docs/UML/app.mdj` still uses old words in 36 places (for example "My view", "Send to Audit", "Apply"). Checked 2026-12-03: no hit for "My view", "Send to Audit", "filter_try" or "col_drop_try" in the model; "Apply" matches 60 lines, most of them current labels (e.g. app.mdj:12493). The old-word check `assets/scripts/audit_old_words.py --check` is cited as failing (`.claude/logs/handoffs/handoff_active.md`). Updating the model needs StarUML running with the project open.
- **Options.** a. Update before the demo. b. Update after the demo.
- **Recommendation.** b. The demo shows the app, not the model.
- **Ledger checked.** Survey report `tmpAI/reports/doc_review_survey*.md`.

@eve:

### 34. Two numberings of the app features flag groups (not blocking)
- **What.** `docs/workflows/ui_app_features.qmd` line 161 uses letters A to E (C = right sidebar, D = ingestion, E = developer). `.claude/rules/rules_app_features_flags.md` uses C = ingestion, D = developer.
- **Options.** a. The user page follows the rule file (one numbering). b. Drop the letters in the user page.
- **Recommendation.** a.
- **Ledger checked.** Survey report `tmpAI/reports/doc_review_survey*.md`.

@eve:

### 35. HOME layout in the style guide shows old ids (not blocking)
- **What.** `docs/reference/ui_style_guide.qmd`, VIEW 1 (HOME layout). Checked 2026-12-03: the old ids (`#filter_try`, `#col_drop_try`, the Pending badge) are gone from the file; line 290 only says the pending badge was removed (FLOW-3). VIEW 1 (lines 101-130) is still a full layout diagram that names panels, and it has not been compared with `ui_implementation_contract.md` section 2.
- **Options.** a. Rewrite VIEW 1 from `ui_implementation_contract.md` section 2 (a builder, after the demo). b. Replace VIEW 1 with a pointer to the contract now.
- **Recommendation.** b now (a small change), and a after the demo.
- **Ledger checked.** Survey report `tmpAI/reports/doc_review_survey*.md`; contract section 2 and section 16 (step bar, D-0672).

@eve:

### 36. Permanent documents still in scratch (D-0419, D-0421; not blocking)
- **What.** Eve's rule: no permanent document stays only in `tmpAI/` or `tmp/`; a study goes to `.claude/design/studies/`. Nothing moves before she has seen the list (`rules_runtime_environment.md` section 2). The list so far is PARTIAL: `.claude/tasks/tasks.md` was read only for its first 75 tmpAI hits (source: `tmpAI/reports/doc_review_home_contradictions.md`, part B).
- **Found in this checkout (five).** B1 `tmpAI/status/DEMO_BUILD_PLAN_2026-11-26.md` (named by `home_audit_what_is_true_now.md:83` and `tasks.md:10`; proposed `.claude/design/studies/status_2026-11/`). B2 `tmpAI/TMPAI_SORT_2026-11-28.md` (named by `studies/scratch_records_2026-11/README.md:77`; proposed the same study folder). B3 `tmpAI/test_selection/browser_map.json` (named by `rules_verification_testing.md:161`, `rules_toolchain.md:29`; a generated input: keep it as a tool input, or regenerate by script). B4 `tmpAI/progress.md` and `tmpAI/agent_channel.md` (working state; stay in scratch by rule). B5 `tmpAI/coordinator/permanent_documents/TABLE_FOR_THE_OWNER.md` (named by ledger D-0421; a copy is already in `.claude/design/studies/scratch_records_2026-11/`).
- **Named but missing (six).** B6 `tmpAI/panel/header_strip_audit/DESIGN_FOR_THE_OWNER.md` (named by `home_audit_what_is_true_now.md:82`). B7 `tmpAI/panel/audit_log/DESIGN_FOR_THE_OWNER.md` (named by `session_register.md:162`; a copy is in the studies folder, so that path needs fixing). B8 `tmpAI/demo_upload_study/` (two files, named by `current_limits.md:7`). B9 `tmpAI/filter_pickers_points_for_eve.md` (named by `tasks.md:111`). B10 `tmpAI/panel/QUESTIONS_for_eve_2026-11-18.md` (named by `tasks.md:791` and the ledger header). B11 `BRANCHES_DELETED.md` (ledger D-0750 says it must leave `tmpAI/`; not found there).
- **Options.** a. Eve reads the list, and an agent moves the files she approves. b. An agent first completes the list (all of `tasks.md` and all of `tmpAI/`), then Eve reads it, then (a).
- **Recommendation.** b, then a.
- **For the six missing files.** The source names a file that does not exist. The way out is to remove the reference or to find the file in git history; no agent guesses which.
- **Complete list (2026-12-02).** The complete list is in `tmpAI/reports/scratch_permanent_list.md`: 31 candidates, 5 still in tmpAI, 26 missing. The two most important: `deployment_io/TABLE_FOR_THE_OWNER.md` (basis of D-0418) and `BRANCHES_DELETED.md` (D-0750), which is not found.
- **Ledger checked.** D-0419, D-0421, D-0750. Checked 2026-12-03 (scout, Glob): B1 to B4 still in `tmpAI/`; B5, B6, B8, B9 and B10 absent; a copy of B7 is in `.claude/design/studies/scratch_records_2026-11/panel/audit_log/`; B11 `BRANCHES_DELETED.md` is not in `tmpAI/`, and `.claude/logs/branches_deleted.md` exists.

@eve:

### 47. UML diagram pictures: export now or after the licence? (not blocking)
- **What.** The pictures of `docs/UML/app.mdj` (`docs/UML/diagrams/*.png`) can be exported from StarUML. The StarUML trial (8.1, about 11 days left) stamps them "UNREGISTERED". An export started from Claude opens a StarUML dialog, so Eve would export them herself.
- **Options.** a. Export now: the pictures carry the trial stamp. b. Export after the licence.
- **Recommendation.** b. The pictures are the ones the docs show, so they should not carry a trial stamp.
- **What waits for it.** Nothing is blocked; the pictures stay as they are until then.
- **Ledger checked.** No ledger line found in this pass. Channel note M691 (2026-11-25): do not regenerate the pictures before the licence.

@eve:

## Deferred after 2 - DEMO

One line each: what, the ledger number, the task or the place.

- Item 65 (BLUEPRINT's sessions and draft recipes): back when BLUEPRINT is redesigned (D-1030, D-1025).

- BLUEPRINT and TEST_LAB are on hold until the BLUEPRINT design (D-0848, D-0846, D-0847). Q-026 (Blueprint lists only the recipes of the app folder; decide with the recipe-places study, D-0394), Q-027 (the button "Add plot wrangling", D-0305), Q-028 (Test Lab uses `sample_id` when the join key is empty; recommendation b).
- Q-017 b, several chosen places shown: D-0804, D-0890 (HOME-CHOSEN-SEVERAL-1).
- Q-017 l, short tag "= A + B + meta" for a joined table: D-0813 (HOME-JOIN-TAG-1).
- Q-018 j, one sentence for values computed earlier in the tier: D-0820 (HOME-VALUE-SENTENCE-1).
- Q-018 k, one sentence for a removal after head, sample or unique: D-0821 (HOME-REMOVAL-AFTER-HEAD-1).
- Q-018 e follow-up: a full join followed by "remove from all" and the study of full joins: D-0844, D-0887, D-0897 (H-2, a study first; maybe after the demo).
- Q-019, release versioning and a format number for export bundles: D-0824 (RELEASE-FORMAT-NUMBER-1).
- Q-020, the taxonomy study and the axes: D-0830, D-0858 (GALLERY-AXES-STUDY-1).
- Q-021, chart type words: D-0831 (GALLERY-CHART-TYPE-1).
- Q-024, the index file for a read-only folder and its test: D-0834 (GALLERY-INDEX-FILE-TEST-1).
- Q-034, the tag on an earlier session whose data was changed by hand: D-0826 (HOME-TAG-EARLIER-SESSION-1).
- Every session restorable, a session on the recipe's own data: D-0836 (SESSION-DEFAULT-DATA-RESTORABLE-STUDY).
- Q-044, HOME reopens the last session by itself after a reload: D-0849 (after the demo).
- Source table read-only from the lineage: D-0842 (after the demo; built earlier if the work finishes earlier, D-0860).
- Plots as a place that is not selectable yet: D-0853.
- A legend in "Path of the data": D-0854 (the legend itself is built, D-0916).
- Better selecting and showing on the lineage map: D-0855; the Show buttons stay for the demo: D-0868.
- Engine specificity and the Gallery engine choice: D-0856; BLUEPRINT engine specificity and its study: D-0857.
- The colour meaning and symbols of the lineage map, reviewed after the demo: D-0862.
- Virulence genes (Q-043 d): D-0797.
- D-3 publishing the demo data: her fork first, then the Norwegian Veterinary Institute, public afterwards: D-0912.
- D-4 contributing guide, issue templates and tests: D-0913.
- Q-020 and Q-021 (Gallery axes and chart type words): D-0830, D-0831.
- update to the current recipe, reconsider later: D-0958 (item 29; W3 has no update button; S7 has no update part).
- Q-049 and D-0878: a column drop at the table, the wording of the chooser; the drop at T1 and T2 is built before the demo, the rest after.

## Answered index

One line per answer, newest first. Her words are in git and in the ledger.

- 2026-12-03, item 61 (a changed template: question 1 a, the old session is deleted first; question 2 V3, after the demo): Recorded (2026-12-03): D-1028, D-1029.
- 2026-12-03, item 65 (where BLUEPRINT keeps its work): Deferred to the BLUEPRINT redesign (2026-12-03): D-1030.
- 2026-12-03, item 67 (which templates each installation offers; the launch command decides what runs; study after the demo; question 1 read as "not now" by an agent, to confirm; question 2 is item 71): Recorded (2026-12-03): D-1031.
- 2026-12-03, item 69 (the session copy: points 1 to 3 kept as built; point 4, the session as a sandbox, consequences in item 70): Recorded (2026-12-03): D-1032, D-1033.
- 2026-12-03, item 60 (the example-data file: a YAML file `<template id>.data.yaml` next to the template, option a): Recorded (2026-12-03): D-1022.
- 2026-12-03, item 62 (the session zip carries the template copy now, as a small slice before W4, option a): Recorded (2026-12-03): D-1023.
- 2026-12-03, item 63 (W4 raises the session format number to 10; the earlier sessions are deleted by an agent, option a): Recorded (2026-12-03): D-1024.
- 2026-12-03, item 64 (BLUEPRINT edits draft templates, with sessions; exports a production template after validation; answer: the session holds the recipe): Recorded (2026-12-03): D-1025.
- 2026-12-03, item 66 (a session made before the versions were recorded is refused, option b): Recorded (2026-12-03): D-1026.
- 2026-12-03, item 68 (every template, fixture and test-data folder must work under the new mechanism; the four options are replaced): Recorded (2026-12-03): D-1027.

- 2026-12-02, fourth round, item 59 (the coordinator gives Eve the exact folders for the old sessions and id logs; she deletes them): Recorded (2026-12-02): D-1009.
- 2026-12-02, fourth round, item 55 (deleting the only copy: the words name what goes and say the template and the user's own files stay): Recorded (2026-12-02): D-1008.
- 2026-12-02, fourth round, item 52 (the data file is named in a deployment setting that an environment variable can override): Recorded (2026-12-02): D-1007.
- 2026-12-02, fourth round, item 50 (a new session on other main data starts from the template in the list): Recorded (2026-12-02): D-1006.
- 2026-12-02, fourth round, item 58 (S7, the metadata update of a session, is built before the demo; overrides the recommendation b): Recorded (2026-12-02): D-1005.
- 2026-12-02, fourth round, item 57 (the export warns above the zip limit of 500 MB, monitored): Recorded (2026-12-02): D-1004.
- 2026-12-02, fourth round, item 56 (the 20 sessions and total size limits are a warning only): Recorded (2026-12-02): D-1003.
- 2026-12-02, fourth round, item 54 (the session's recipe copy is checked at every opening): Recorded (2026-12-02): D-1002.
- 2026-12-02, fourth round, item 53 (very large data is always copied into the session, with the growth warning): Recorded (2026-12-02): D-1001.
- 2026-12-02, fourth round, item 51 (source.type stays in the recipe; to be reviewed later): Recorded (2026-12-02): D-1000.
- 2026-12-02, fourth round, item 49 (one session per recipe and the exact same set of data files): Recorded (2026-12-02): D-0999.
- 2026-12-02, fourth round, item 44 (the joined-table tag marks only the joins the app does not follow): Recorded (2026-12-02): D-0998.
- 2026-12-02, third round, item 19 (a missing recipe copy at Restore: refused; the export carries the recipes): D-0980 (confirms D-0960).
- 2026-12-02, third round, item 22 (what the session export carries: recipe and TSV data, no tick, size warning above a limit): D-0981.
- 2026-12-02, third round, item 23 (deleting a session deletes its id log): D-0982.
- 2026-12-02, third round, item 24 (the id log of a session is carried in its zip): D-0983.
- 2026-12-02, third round, item 25 (all previous sessions and id logs are removed): D-0984.
- 2026-12-02, third round, item 26 (the ids of a metadata update: the union of D-0572): D-0985.
- 2026-12-02, third round, item 27 (the set of ids of a session does not change in an update): D-0986.
- 2026-12-02, third round, item 28 (re-measured rows and steps set aside: on the card and in Data Import): D-0987.
- 2026-12-02, third round, item 30 (empty text wording in the Filters dialog: kept; empty-list case open): D-0988.
- 2026-12-02, third round, item 38 (Gallery picture fingerprints: rewritten now, pixels identical): D-0989.
- 2026-12-02, third round, item 39 ("Method source" is the Gallery info label): D-0990.
- 2026-12-02, third round, item 40 (the right panel follows the mode after a round trip): D-0991.
- 2026-12-02, third round, item 41 (the Step to create switch kept only for a round trip to another space): D-0992.
- 2026-12-02, third round, item 42 (a value typed in the add-row form kept on a round trip): D-0993.
- 2026-12-02, third round, item 43 (growth limits 10 GB and 20 sessions, settable in the deployment file): D-0994 (replaces D-0932 and D-0943 on the numbers); refined by D-0997 (10 GB is the total of all the app's storage).
- 2026-12-02, third round, item 45 ("All rows" and the folded data panel kept at a recipe change; verify with the session change): D-0995.
- 2026-12-02, third round, item 46 (trimming of ids stays the recipe's strip; confirms D-0952): D-0996.
- 2026-12-02, item 48 (before the demo: the coordinator merges task/session-d5 and writes the design page for D-0954, no code): D-0957.
- 2026-12-02, item 29 (is "update to the current recipe" part of S7: for now no update, reconsider later): D-0958 (deferred, see "Deferred after 2 - DEMO").
- 2026-12-02, item 18 (session format number and the copy of the recipe: a session works on its own copy; an imported session of another app or engine version is refused for now): D-0954, D-0955, D-0956.
- 2026-12-02, item 16 (ids that differ only by capitals or spaces: the app warns, never changes an id; the checks also warn about capitals): D-0951 (after D-0946).
- 2026-12-02, item 13 (HOME does not reopen the last session by itself after a reload; the user presses Restore): b; D-0950 (replaces D-0849 on this point).
- 2026-12-02, item 12 (the lookup of a session keeps reading the session registers): a; D-0949.
- 2026-12-02, item 14 (tag of a joined table: the tables in join order, with the kind of each join; answered in chat): c + d; D-0948.
- 2026-12-02, second round, item 17 (Restore on an edited recipe: a restored session runs on its kept copy, Blueprint not part of it): option c, now; D-0947.
- 2026-12-02, second round, item 16 (trimming spaces around ids; reading PROVISIONAL, question back open): D-0946.
- 2026-12-02, second round, item 15 (session names and the refusal of old files): a, as built; D-0945.
- 2026-12-02, second round, item 11 (Restore and Delete per session; maintenance panel is SESSION-REGISTER-S11): a, as built; D-0944.
- 2026-12-02, second round, item 10 (growth notices: keep the limits of D-0932 and the words): a; D-0943.
- 2026-12-02, second round, item 9 (which deployments load Blueprint): b, no change to the deployment files now; D-0942.
- 2026-12-02, second round, item 7 (data-import test: wrap the engine's read errors, then narrow the test): D-0941.
- 2026-12-02, second round, item 4 (times written by the app: local time with offset kept): D-0940.
- 2026-12-02, item 1 (deleting a session's stored files): A, consistent with D-0722; D-0931.
- 2026-12-02, item 2 (growth notices, limits set in the deployment file; reading "10 G" as 10 sessions PROVISIONAL): D-0932.
- 2026-12-02, item 3 (Gallery texts shown after the demo, from Tuesday 2026-12-08): D-0933.
- 2026-12-02, item 5 (recommendations for CLAUDE.md, .aiignore, reports, Gallery pictures; superseded decisions are not current context): D-0934; the UML order of the same day: D-0939.
- 2026-12-02, item 6 (limits of the test machine, page eve-test-env.md confirmed; headless threshold stays load below 10): D-0935.
- 2026-12-02, item 8 (Gallery info fields: option b, contact required; brings forward the guide and the issue templates of D-0913): D-0937.
- 2026-12-02, item 37 (HOME returns to its previous open state after a visit to Gallery; fix now): D-0938.
- 2026-12-01, the D5 points of the session review (not questions; source: `tmpAI/reports/session-d5_builder.md`): D5 (b), carrying steps to other data, refused by her on 2026-11-28 (ledger D-0712: option C refused); D5 (c), where a session's data lives, answered by S5 (D-0720: the app keeps a copy of each upload); D5 (d), a running session follows a change of data or recipe, built by S1 (test `app/tests/test_steps_cannot_mix_live.py`); D5 (e), the metadata update, is slice S7: items 26 to 29.
- 2026-12-01, lost questions recovered (the cleanup of commit e84bfcc6 had removed them; texts from git 9b6083ba^ and 538f9053): Q-050 d, map colours: D-0898 (refined by D-0916, D-0925, D-0926). Q-050 f, range line: the principle is D-0915 (it must never say something false); the cause and the fix are open as task RANGE-LINE-CAUSE-1 (merged 28df5dd1). N-1, a table with plot data: D-0877 (D-0808 is the earlier line; the part that shows a table's own plot stays not built). N-6, Gallery after HOME: timing D-0895 (the big HOME and GALLERY changes before the demo); each changed picture is shown to her first, D-0892.
- 2026-12-01 night: unique recipe id, option a now, option b planned (D-0923, D-0924); red places are editable (D-0925); hover and keyboard focus get an outline (D-0926); column drop refused when a later step or plot reads the column (D-0927, replaces in part D-0371).
- 2026-12-01 evening: H-10 recipe id in the stored file name kept, unique id needed (D-0914); range line must never say something false, cause open as a task (D-0915); lineage map legend, colours and layout (D-0916); Gallery info view like HOME info, the field list open (D-0917); virulence per-sample form in the bar plot's own tier 3 (D-0918); violins trimmed to the real values (D-0919); the same reason at all places, information at deletion (D-0920); lollipop kept, fill colour on the simple box plot (D-0921); ledger history test, option a with a note (D-0922).
- 2026-12-01: Gallery data and the list of Gallery changes (D-0896 build scope: HOME and GALLERY now, BLUEPRINT and TEST_LAB deferred); read-only source files (D-0898, D-0899); Gallery review examples kept, steps where the data needs them, tags, log2 for MIC box and violin (D-0900 to D-0904); virulence bar plot without colour by gene, genes joined alphabetically, only the 11 APEC/STEC genes (D-0905, D-0906); demo recipes FIG-1 and CGM-1 (D-0907 to D-0910); D-2 two isolate columns (D-0911); D-3 (D-0912); D-4 (D-0913); the H-9 full join study (D-0897); the metadata repeated id refused in the file (D-0888); H-1 audit entry redesign and audit log before the demo (D-0886); H-2 (D-0887); H-3 (D-0888); H-4 virulence count (D-0889); H-5 several places, one at a time to view (D-0890); H-6 withdrawn (D-0891); H-7 Gallery axes and labels (D-0892); H-8 filter form stays in the left panel (D-0893); the logs stay in the app folder (D-0894, Q-039); the testing folder move before the demo (D-0895, Q-050 a); the agents read `USER_DIRECTORY/` read only (D-0882); which extras go before the demo (Q-050 b, built, D-0883); D-0884 and D-0885 (their wording is in the ledger, not re-checked in this pass).
- 2026-11-30: a Try is a test, never recorded (D-0837); a reason is needed only to Add (D-0838); showing another item keeps the condition and the trial (D-0839); Try disabled with one sentence in three cases (D-0840); the step bar as built until the manual test (D-0841); a source table read-only from the lineage (D-0842); a full join's other key shown red (D-0844); a step that removes no row warns (D-0845); BLUEPRINT and Test Lab rules (D-0846, D-0847, D-0848); reload and session (D-0849); a table shows its plot only when it is its target (D-0850, refines D-0808); the "Table to view" below the plot area and the centred mode control before the demo (D-0851, D-0852, D-0860); the Try sentence (D-0837); a join key drop refused, the reason shown (D-0861); unpivot names plain (D-0862); filters follow the recipe's types (D-0863); the empty column wording (D-0865); the lines follow the data flow (D-0866); the empty plot holder "No plot for this table" (D-0867); a table with no plot can be shown (D-0877); a column drop at T1 and T2 (D-0878); the build timeline (D-0879); the testing layout (D-0870 to D-0876, Q-048); the orders for after the demo (D-0853 to D-0859); the Show buttons (D-0868).
- 2026-11-28 and 2026-11-29: the hand-copied session folder refused (D-0742); "keep both" on an equal session import refused (D-0743); no hash of a stored file at every read (D-0744); a table with zero rows is valid (D-0745); both upload refusals lifted (D-0746); exact duplicate rows removed as a visible step (D-0747); the stored file of a plot belongs to its recipe (D-0771, replaces D-0534); exploration filters cleared when the data choice changes (D-0772); a metadata table no join uses refused in HOME (D-0773); date and time comparisons kept (D-0774); a duplicated id in the metadata refused at the data check (D-0775); samples with no hit get a line (D-0776, D-0777); the no-hit wording and the counts (D-0787 to D-0794, D-0801); the ledger of the export re-runs the checks of Add (D-0784); one ordered list of a table's steps (D-0779); a column drop at every tier with a warning (D-0781); the reason box and Add (D-0778 to D-0780, D-0782, D-0783, D-0790); the audit log and the session names (D-0785, D-0823); the logs in the app folder (D-0748); the parked session (D-0786, D-0825); the three parked branches (D-0749); the rows that look doubled after a join (D-0757, D-0758); the VirulenceFinder step removed (D-0759); the recipe with a bug and the data checked only when chosen (D-0766 to D-0768, D-0769, D-0770); HOME's Audit flow (D-0802 to D-0817); the lineage walk and the trial (D-0818 to D-0822); the layout of the test data (D-0801); the recipe of the names (D-0827 to D-0829).

## Counts

2026-12-03, after the answers: items 60, 62, 63, 66 and 68 answered and moved (D-1022 to D-1027); open items 61, 64, 65, 67 and 69 are being reworded by the coordinator.

2026-12-03: new items 60 to 69 added (section 1 Blocking: 60, 61; section 3 HOME: 62 to 69). Open questions 19: section 1 Blocking 2; section 2 0; section 3 HOME 8; section 4 0; section 5 0; section 6 0; section 7 Other 9 (20, 21, 31, 32, 33, 34, 35, 36, 47).

2026-12-02, fourth round: 12 items answered (44, 49, 50, 51, 52, 53, 54, 55, 56, 57, 58, 59), recorded as D-0998 to D-1009 (D-0998 was already recorded). Open questions 9: section 1 Blocking 0; section 2 Recipe for the demo 0; section 3 HOME 0; section 4 GALLERY 0; section 5 BLUEPRINT 0; section 6 TEST_LAB 0; section 7 Other 9 (20, 21, 31, 32, 33, 34, 35, 36, 47). Ledger total 1009 (EVE 990, AGENT 13, NOT STATED 2, REVIEW SESSION 4).

2026-12-02, after the coordinator's addition: item 43 refined by D-0997 (10 GB is the total of all the app's storage, 20 sessions, both settable); item 44 has its options; new items 49 to 59 (section 3, HOME): open questions 21 (section 1: 0; section 3: 12, items 44 and 49 to 59; section 4: 0; section 7: 9). Ledger total 997 (EVE 978, AGENT 13, NOT STATED 2, REVIEW SESSION 4).

2026-12-02, third round: 17 items answered (19, 22 to 28, 30, 38 to 43, 45, 46), recorded as D-0980 to D-0996 (the state of the counts is the paragraph above).

2026-12-02, after the reorganisation into the sections 1 to 7 (items 12, 13, 14 and 16 moved to the answered index; item 18 answered in its main part by D-0954, its sub-question open; new items 44 to 48): open questions 27 (items 18, 29 and 48 closed later the same day by D-0956, D-0958 and D-0957; moved to the answered index). Section 1 Blocking 4 (26, 27, 28, 38); section 2 Recipe for the demo 0; section 3 HOME 13 (19, 22, 23, 24, 25, 30, 40, 41, 42, 43, 44, 45, 46); section 4 GALLERY 1 (39); section 5 BLUEPRINT 0; section 6 TEST_LAB 0; section 7 Other 9 (20, 21, 31, 32, 33, 34, 35, 36, 47). Ledger total 958 (EVE 940, AGENT 13, NOT STATED 2, REVIEW SESSION 4), with D-0955 to D-0958 added.
Before that, 2026-12-02, after D-0947 (second round: items 4, 7, 9, 10, 11, 15 and 17 answered and moved to the answered index; items 12, 13, 14 and 16 stay open with a line "In progress"): open questions 29 (items 12 to 14, 16, 18 to 36 and 38 to 43). Before that, 2026-12-02, after D-0939 and the new items 38 to 43: open questions 36 (items 4, 7, 9 to 36 and 38 to 43; items 1, 2, 3, 5, 6, 8 and 37 were answered on 2026-12-02 and moved to the answered index; items 4 and 7 now carry the coordinator's answer and wait for her); before that the count was 37 (items 1 to 37 above; item 37 added 2026-12-02 from the review of 60ff01ac; item 36 added 2026-12-02 from the doc review, part B; items 31 to 35 added 2026-12-02 from the documentation review D-0930; item 30 added 2026-12-02 from the filter-dialog builder report; items 22 to 29 added 2026-12-01 from the reports of sessions S9, S10 and D5; items 17 to 21 added from the S6 and data-checks reports; items 8 to 16 added after D-0930; items 10 to 12 from the session S3 builder report; items 13 to 16 are the open ones among N-2 to N-5; N-1 and N-6 and Q-050 d and f are answered, see the answered index); deferred after the demo 23 lines (BLUEPRINT and Test Lab on hold included); answered index 9 lines of 2026-12-01 and 2 older groups. Ledger total 939 (EVE 921, AGENT 12, NOT STATED 2, REVIEW SESSION 4).
