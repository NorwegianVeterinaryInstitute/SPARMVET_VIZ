# Questions for Eve

2026-12-03 (fourth round): section 7 rewritten in plain words; 20, 21, 33, 34, 35 moved to agent tasks.

Owner: the coordinator. Scribe refresh 2026-12-02: reorganised into the sections Eve asked for (1. Blocking, 2. Recipe for the demo, 3. HOME, not blocking, 4. GALLERY, not blocking, 5. BLUEPRINT, 6. TEST_LAB, 7. Other). Earlier refreshes are in git.

**Rules (short).**
- A question is listed here only when the ledger (`.claude/knowledge/decision_ledger.md`) does not answer it. Search the ledger first and name the lines checked.
- Only Eve decides. Until she answers, the build goes on with the recommendation, marked PROVISIONAL.
- When Eve is answering, no agent writes in this file. Agents write here only after she says she is done.
- Her answers go to the ledger. They never stay only here.

## 1. Blocking

Items that block a branch, a slice, or work planned now. Each item says what it blocks.

No blocking item today. Item 72 is answered (2026-12-03, option a); see the answered index.



 


## 2. Recipe for the demo

About the demo recipe or the demo data.

No open item today.

## 3. HOME, not blocking

About HOME: the sessions, the id log, the audit, the Filters, the lineage ("Path of the data") and the HOME screen.

Items 19, 22 to 25, 30, 40 to 59, 62 to 64, 66 to 69 are answered (2026-12-02 and 2026-12-03), except 65, which is deferred (see "Deferred after 2 - DEMO"); see the answered index. Items 60 and 61 (section 1) are answered too. Items 73 and 74 are answered too (2026-12-03: D-1043 to D-1045).

**Item 73. W7, the notice when a template has changed: confirm six choices (not blocking). Answered 2026-12-03: Recorded D-1043, D-1044.**

- What it is. When you edit a template after a session was made from it, HOME now shows a notice: the template's name, the day it changed, which parts changed, and two buttons, "Keep my copy" and "Start a new session on the new template". "Start a new session" first asks to delete the old session and names its audit steps (your rule D-1028). A broken template offers only "Keep my copy".
- The builder made six choices that no decision of yours covers. Each is built with PROVISIONAL words. For each, say "keep" or what you want instead.
  1. The data stays the same. "Start a new session" keeps exactly the data of the old session, including the files you uploaded and the current metadata version. Only the template changes. Without this, the app could delete the copy of your upload and run the new session on the template's own data. Recommendation: keep.
  2. "What changed" is the list of the template's top-level parts that differ (for example the tables, the joins, the plots). Recommendation: keep for now.
  3. "Keep my copy" is remembered. The notice does not come back until the template changes again. Recommendation: keep.
  4. "The day it changed" is the last time the template's files (the file and its included files) were saved. The app records no other date, so it is the last edit, not the first. Recommendation: keep.
  5. A broken template counts as "kept" until its file changes again.
  6. The notice appears the next time HOME is drawn (choosing a template, opening HOME, reloading the page), not at the moment the file is saved. The app does not watch the file. This is written down as a known limit.
- Where to see it: once W7 is merged, edit a template in `testing/recipes`, then open HOME on that template.

@eve: [old] if the recipe has changed the user should have the possibility to create a new session without deleting the old one. (defered part follow : later to convert to the new recipe. We will need to have a log of recipe changes, for recipes that will be deployed - we might refactor recipes after demo) . For the demo keep as is - this will not happen - we will just delete old sessions. 

    
@eve: ok to all 6



**Item 74. W4a, the session as its own folder: the old logs, and two choices of the builder (not blocking). Answered 2026-12-03: Recorded D-1045.**

- What it is. W4a is built and in review. Each session is now one folder. It holds the register, the saves of the audit, its copy of the template (one file named by the template id) and its own copy of every data file. The shared store of the app is gone (your decision D-1034). At the merge an agent deletes the earlier sessions (your decision D-1024): every session folder, and the old store folders `data_hashed/` and `recipe_copies/`, in each app folder (yours in `USER_DIRECTORY/` and the test ones under `tmp/`). You will get the list of what was deleted.
  1. The logs of the deleted sessions. Each session also has an audit log (`logs/audit_logs/<session id>.audit_log.jsonl`) and an id log (`logs/id_logs/<session id>...`). D-1024 does not name them. When you delete a session in the Session panel, the app already deletes its audit log too, and the confirmation says so; the exports already made keep their copy. Options: a. delete them with the sessions, as the panel does; b. keep them. Recommendation: a. Until you answer, the agent leaves the logs in place.
  2. A waiting folder. An upload and the template copy exist a moment before the session's register is written. They wait in a folder per open page (`SPARMVET-VIZ_APP/session_intake/<page>/`). It is emptied when the page closes and when the app starts. Recommendation: keep.
  3. A session zip that lacks one of its copies is refused as a whole, with one plain line; nothing is imported. Recommendation: keep.

@eve: [old] 1a. 2 and 3 keep 
@eve: 1a 2 keep 3 keep

## 4. GALLERY, not blocking









About the GALLERY user space: the Gallery texts, the info fields, the pictures.

No open question in this section today. Item 39 is answered (2026-12-02); see the answered index.


## 5. BLUEPRINT

About the BLUEPRINT user space. No open question in this section today. BLUEPRINT is on hold until its design (see "Deferred after 2 - DEMO").

## 6. TEST_LAB

About the TEST_LAB user space. No open question in this section today.

## 7. Other (records, documents, process)

**What this section is.** These items are NOT about sessions or the app's behaviour. They are housekeeping of the project's own documents, scripts and records, found by a documentation review on 2026-12-02. Your session redesign does not touch them.

**Reworked 2026-12-03.** Six of the nine earlier items (20, 21, 33, 34, 35, and the reference part of 36) are already settled by existing rules, so they should not have been asked:
- documentation must match the code and the rules ("sync mandate", `rules_documentation_aesthetics.md` section 1);
- the UML model is kept in step with the app (`workspace_standard.md`, "UML & ADR Sync Law");
- contradictions in the records are fixed by agents.
They are now tasks for agents, after the demo (task DOC-HOUSEKEEPING-2026-12 in `tasks.md`). Only the items below need you, because they touch your own file, your own rule, your own documents, or your licence.

**Item 75. Four old branches that were never merged: keep, rebuild later, or delete? (not blocking, after the demo)**

- **Why you.** Deleting a branch loses its work; agents do not delete work without your yes.
- **What.** Four branches from 18 and 23 November hold finished or trial work that is not in `dev`. Each is a separate piece of work. All four are far behind `dev` now (1100 to 1900 commits), and three of them no longer merge cleanly.
  1. `task/blueprint-duplicate-id` (23 Nov). A decided fix (D-0534): BLUEPRINT showed the wrong plot when one plot id is written in two groups of a recipe, and said nothing until Validate. Built with tests; its review was stopped on 23 Nov to free the machine and never redone. Conflicts with `dev` in 2 files. Not used in the demo (BLUEPRINT).
@eve: delete - We will need to adapt blueprint to new functioning anyway

  2. `task/plot-id-across-recipes` (23 Nov). Decided (D-0534): the app refuses a recipe whose plot id another recipe of the same deployment also uses. Built with tests; review also stopped. It was then parked because two decisions disagree: dated copies of one recipe (D-0390, D-0393: `name_date` files) carry the same plot ids, so the second copy would be refused (task DATED-COPIES-VS-UNIQUE-PLOT-IDS, not decided). Conflicts in 8 files.
@eve: I do not think this matters anymore due to the revised session functioning - verify but it is likely it will need deletion

  3. `task/one-python` (18 Nov). Decided (D-0263): the app uses the Python that runs it; the unused `python_interpreter` key is removed from the deployment files and a file that still has it is refused. Built and partly reviewed; it waited for the expiry date of its removal notice, which your one-week rule (D-1038) now settles. Conflicts in 3 files. Touches the deployment files the demo uses.

@eve: ok remove


  4. `trial/formula-d` (18 Nov). A trial only, made never to be merged: building recipe formulas without running the text (D-0267). Its evidence is written up in `tmpAI/panel/formula_d/`. It waits for your answer on the formula page (task FORMULA-BUILD-D-1).
- **Options.**
  a. Keep all four until after the demo. Then: rebuild 1 and 3 on the current `dev`, each with a review (an agent uses the old commit as a guide); 2 waits for your decision on dated copies; 4 stays as a reference until FORMULA-BUILD-D-1 is decided, then is deleted.
  b. Delete 4 now (its evidence is written up); the rest as in a.
  c. Something else per branch (say which).
- **Recommendation.** a. Nothing here is needed for the demo, and 3 changes deployment files the demo uses.

@eve: a - delete I think we can rebuild after - but as there is a likely refactor this will branch will not be necessary

Recorded: D-1047 (2026-12-04). The branch task/plot-id-across-recipes is not deleted yet: task PLOT-ID-BRANCH-VERIFY checks it first.

**Item 76. Pipeline data file: what are its file paths relative to? (not blocking, after the demo)**

- **Why you.** A real pipeline (Galaxy) writes its files outside the project. Today the app cannot name them.
- **What.** The pipeline data file (W6) lists the path of each table. Built: the paths are relative to the project root, as for the example data (PROVISIONAL). Absolute paths are refused today (check PA01).
- **Options.**
  a. Project root (as built).
  b. The folder of the pipeline file.
  c. Absolute paths allowed in a pipeline file.
- **Recommendation.** a. for the demo; decide in the Galaxy study (your D-0976 puts the location in the Galaxy study after the demo).

@eve: a for demo (study will be done after the demo and will likely have a refactor and will likely be c)

Recorded: D-1048 (2026-12-04).

**Item 77. Example data and pipeline data behave differently when one file has a problem (not blocking, after the demo)**

- **Why you.** Two kinds of data file now refuse in two ways, and that is not the same rule.
- **What.** Example data (W4b): the usable files are imported, and the missing ones are named; each table waits for its file. Pipeline data (W6): if anything is wrong (a file missing, a table not listed, a file for another recipe), nothing is imported and every reason is named.
- **Options.**
  a. Keep the two: a pipeline runs automatically, so all or none is safer; a person can complete example data by hand.
  b. Both all or none.
  c. Both partial.
- **Recommendation.** a.

@eve: a 

Recorded: D-1049 (2026-12-04).

**Item 78. Two tables share the metadata's file: the register names the metadata's path (not blocking, after the demo)**

- **Why you.** In the session register and in the export, two tables (the two QA tables in the pipeline test) show the metadata's file path, not the path the pipeline file lists for them.
- **What.** The data are the same bytes, and D-1018 keeps one copy, so no result changes. Only the information of which listed path fed each table is lost.
- **Options.**
  a. Keep as is, and say it in the known limits (`.claude/design/current_limits.md`).
  b. Record each table's own listed path beside the shared copy.
- **Recommendation.** b, after the demo. The line in `current_limits.md` is added now.

@eve: I do not understand what is the problem as the metadata is copied in the session and the session contains the template copy that is used as recipe - all listed paths fed each table is contain - because the copy define what is used and where ...

Recorded: D-1050 (2026-12-04): NOT STATED. Item 78 stays open; the coordinator explains the point again.

Agent explanation (not her words; the data are right):
- One copy is kept per identical file (D-1018). Nothing is lost in the results.
- The only thing lost is a label: the register says the two QA tables came from the metadata's file name, while the pipeline file listed them under their own file name (for example `QA_year_types.tsv`).
- So someone who reads the register later cannot see which listed file fed those tables.
- Options: a. keep as is, and say it in the known limits; b. record each table's own listed path beside the shared copy.
@eve: b

Recorded: D-1056 (2026-12-04).

**Item 79. The exported audit recipe names no data file now (not blocking, after the demo)**

- **Why you.** Since W5 a recipe names no data file. The exported audit recipe `<id>_audit` therefore runs on its own only when someone writes its `<id>_audit.data.yaml` by hand; the app says so.
- **What.** The files the recipe needs are the session's data files. Nothing in the bundle names them for the recipe.
- **Options.**
  a. The export writes that file too, listing the data files of the session (paths inside the bundle when the data is carried).
  b. Keep as is.
- **Recommendation.** a.

@eve: a

Recorded: D-1051 (2026-12-04).

**Item 80. Where there is no session, a template's data comes from its example-data file (not blocking, after the demo)**

- **Why you.** Scripts and BLUEPRINT's check have no session. They read a template's data from its example-data file (`<template id>.data.yaml`).
- **Options.**
  a. Keep (built, PROVISIONAL).
  b. Refuse without a session.
- **Recommendation.** a.

@eve: a (provisional)

Recorded: D-1052 (2026-12-04), provisional by her.

**Item 81. Data of an imported bundle stays in the bundle's own import folder (not blocking, after the demo)**

- **Why you.** An imported bundle's data stays in its import folder. An upload, by contrast, is copied into a session folder.
- **Options.**
  a. Import a bundle's data into the session like an upload (the sandbox of D-1034).
  b. Keep as is.
- **Recommendation.** a, after the demo.

@eve: a import bundle should become its own session session

Recorded: D-1053 (2026-12-04).

**Item 82. Two different data files with identical bytes count as one file (not blocking, after the demo)**

- **Why you.** Two data files with the same bytes are kept once, with one table identity.
- **Options.**
  a. Keep (built): the content is the same, so the results are the same.
  b. Keep them apart by name.
- **Recommendation.** a.

@eve: a - need to ensure that they are exactly identical but yes 

Recorded: D-1054 (2026-12-04): the identity check must be exact (full content hash).

**Item 83. The `raw_data` location in the deployment file is read by nothing since W5 (not blocking, after the demo)**

- **Why you.** The deployment file still requires a `raw_data` location. Since W5 nothing reads it.
- **Options.**
  a. Remove the key. A deployment file that still has it is refused with a plain line, as other removed keys are.
  b. Keep it for later.
- **Recommendation.** a, after the demo.

@eve: a

Recorded: D-1055 (2026-12-04).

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
- Every session restorable, a session on the recipe's own data: D-0836 (SESSION-DEFAULT-DATA-RESTORABLE-STUDY). Status 2026-12-03: its premise (a session on the recipe's own data, not copied) changes under D-1034, where every session holds its own copy of its data; to be re-read before it is built.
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

- 2026-12-03, item 74 (W4a: the old session logs deleted with the sessions, the waiting folder kept, a zip without a copy refused, option a for the logs; "1a. 2 and 3 keep"): Recorded (2026-12-03): D-1045.
- 2026-12-03, item 73 (W7 for the demo kept as built; a changed template: a new session without deleting the old one after the demo, a later conversion and a log of template changes): Recorded (2026-12-03): D-1043, D-1044.
- 2026-12-03, item 72 (the ledger history check starts at 22c8a395, option a): Recorded (2026-12-03): D-1042.
- 2026-12-03, item 47 (the UML diagram pictures: no export for now, the model will be refactored): Recorded (2026-12-03): D-1040.
- 2026-12-03, item 36 (five scratch files: the demo build plan moves to the studies folder, option a; the sorting note is temporary and stays; files 3 to 5 stay in scratch): Recorded (2026-12-03): D-1039.
- 2026-12-03, item 32 (old notices: a tombstone is deleted one week after its date, option a, with her change: while development is active): Recorded (2026-12-03): D-1038.
- 2026-12-03, item 31 (three knowledge files added to the list in CLAUDE.md section 3.4, option a): Recorded (2026-12-03): D-1037.

- 20, 21, 33, 34, 35 (2026-12-03): not questions for Eve; settled by existing rules (documentation sync, UML sync, records fixed by agents); task DOC-HOUSEKEEPING-2026-12.

- 2026-12-03, item 70 (the session as a sandbox: its own folder holds its template copy and its data; the shared store goes; option a): Recorded (2026-12-03): D-1034; readings D-1036 (PROVISIONAL).
- 2026-12-03, item 71 (the cgMLST template: Eve moves it into `testing/recipes/`, then an agent checks the demo, option a): Recorded (2026-12-03): D-1035.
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

Today (2026-12-03, checked against the file): no open item in sections 1 to 7; item 65 is deferred (see "Deferred after 2 - DEMO"); items 60 to 64, 66 to 71 and 31, 32, 36, 47 are answered.

2026-12-03 (fifth round): 31, 32, 36, 47 recorded (D-1037 to D-1040). No open question.

2026-12-03: new items 60 to 69 added (section 1 Blocking: 60, 61; section 3 HOME: 62 to 69). Open questions 19: section 1 Blocking 2; section 2 0; section 3 HOME 8; section 4 0; section 5 0; section 6 0; section 7 Other 9 (20, 21, 31, 32, 33, 34, 35, 36, 47).

2026-12-02, fourth round: 12 items answered (44, 49, 50, 51, 52, 53, 54, 55, 56, 57, 58, 59), recorded as D-0998 to D-1009 (D-0998 was already recorded). Open questions 9: section 1 Blocking 0; section 2 Recipe for the demo 0; section 3 HOME 0; section 4 GALLERY 0; section 5 BLUEPRINT 0; section 6 TEST_LAB 0; section 7 Other 9 (20, 21, 31, 32, 33, 34, 35, 36, 47). Ledger total 1009 (EVE 990, AGENT 13, NOT STATED 2, REVIEW SESSION 4).

2026-12-02, after the coordinator's addition: item 43 refined by D-0997 (10 GB is the total of all the app's storage, 20 sessions, both settable); item 44 has its options; new items 49 to 59 (section 3, HOME): open questions 21 (section 1: 0; section 3: 12, items 44 and 49 to 59; section 4: 0; section 7: 9). Ledger total 997 (EVE 978, AGENT 13, NOT STATED 2, REVIEW SESSION 4).

2026-12-02, third round: 17 items answered (19, 22 to 28, 30, 38 to 43, 45, 46), recorded as D-0980 to D-0996 (the state of the counts is the paragraph above).

2026-12-02, after the reorganisation into the sections 1 to 7 (items 12, 13, 14 and 16 moved to the answered index; item 18 answered in its main part by D-0954, its sub-question open; new items 44 to 48): open questions 27 (items 18, 29 and 48 closed later the same day by D-0956, D-0958 and D-0957; moved to the answered index). Section 1 Blocking 4 (26, 27, 28, 38); section 2 Recipe for the demo 0; section 3 HOME 13 (19, 22, 23, 24, 25, 30, 40, 41, 42, 43, 44, 45, 46); section 4 GALLERY 1 (39); section 5 BLUEPRINT 0; section 6 TEST_LAB 0; section 7 Other 9 (20, 21, 31, 32, 33, 34, 35, 36, 47). Ledger total 958 (EVE 940, AGENT 13, NOT STATED 2, REVIEW SESSION 4), with D-0955 to D-0958 added.
Before that, 2026-12-02, after D-0947 (second round: items 4, 7, 9, 10, 11, 15 and 17 answered and moved to the answered index; items 12, 13, 14 and 16 stay open with a line "In progress"): open questions 29 (items 12 to 14, 16, 18 to 36 and 38 to 43). Before that, 2026-12-02, after D-0939 and the new items 38 to 43: open questions 36 (items 4, 7, 9 to 36 and 38 to 43; items 1, 2, 3, 5, 6, 8 and 37 were answered on 2026-12-02 and moved to the answered index; items 4 and 7 now carry the coordinator's answer and wait for her); before that the count was 37 (items 1 to 37 above; item 37 added 2026-12-02 from the review of 60ff01ac; item 36 added 2026-12-02 from the doc review, part B; items 31 to 35 added 2026-12-02 from the documentation review D-0930; item 30 added 2026-12-02 from the filter-dialog builder report; items 22 to 29 added 2026-12-01 from the reports of sessions S9, S10 and D5; items 17 to 21 added from the S6 and data-checks reports; items 8 to 16 added after D-0930; items 10 to 12 from the session S3 builder report; items 13 to 16 are the open ones among N-2 to N-5; N-1 and N-6 and Q-050 d and f are answered, see the answered index); deferred after the demo 23 lines (BLUEPRINT and Test Lab on hold included); answered index 9 lines of 2026-12-01 and 2 older groups. Ledger total 939 (EVE 921, AGENT 12, NOT STATED 2, REVIEW SESSION 4).
