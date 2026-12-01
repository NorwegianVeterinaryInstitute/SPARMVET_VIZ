# Questions for Eve (one list, pin this file)

Owner: the coordinator. Last refreshed: 2026-12-01 night (scribe: item 4 column drop added to Blocking now; N-7 times line added to Not blocking; counts updated), after Eve's answers to items 1 to 9, and the recipe id survey added under item 1 (scribe: answered items moved to "Answered on 2026-12-01 evening", ledger D-0914 to D-0922; open: item 1 mechanism, item 2 range line, two points of item 3). Earlier: 2026-12-01 (scribe: Eve's answers to the Blocking list, items 1 to 11, recorded D-0896 to D-0913; coordinator's restructure: blocking questions on top, in the order the build needs them; duplicates removed; answered lists and deferred list kept; the ledger line D-0895 (all big HOME and GALLERY changes before the demo) is applied to every item below). Earlier refreshes, newest first: 2026-12-01 (scribe: H-10, H-11, H-12 added from the builder reports of branch task/lane-r-checks and task/gallery-review; H-9 added from study b65bd282, D-0887; Q-039 answered, D-0894; H-1 to H-8 answered, D-0886 to D-0893; D-1 answered, D-0882); 2026-11-30 (Eve's second and first answers, D-0837 to D-0868 and D-0870 to D-0879); 2026-11-29 (answers D-0742 to D-0835 and D-0775 to D-0801); 2026-11-28 (D-0742 to D-0749 and the first questions).

Rule (coordinator, 2026-12-01): before a question is added here, the ledger and the answered lists below are searched for it; each new question names the ledger lines checked (or "none found").

**Upkeep rule.** A scribe updates this file after every dispatch, report and merge. Every agent adds a question here the moment it finds one that only Eve can decide, and removes it when she answers; the answer goes to the ledger (`.claude/knowledge/decision_ledger.md`), never stays only here. A question the ledger already answers is not listed.

**When Eve is answering, no agent writes in this file.** Agents write here only after she says she is done ("process those"), and the coordinator tells her when the file is free again.

How a question is written: What (what the user sees first), Options (with pros and cons), Recommendation (a recommendation, not a decision), Waits for it. Until you answer, the build goes on with the recommendation and marks it PROVISIONAL.

## Blocking now (answer first)

Rule for this list (coordinator, 2026-12-01, ledger D-0895): all big HOME and GALLERY changes are built before the demo (Tuesday 2026-12-08); the fall-back is the tag `demo-1-minimum`. So "before or after the demo" is no longer asked: a question blocks when its CONTENT is not decided. Until you answer, the build goes on with the recommendation, marked PROVISIONAL. The audit batch has no open question (D-0886). Order: what the build needs first.

@eve : what we can do now is all in home and gallery - Blueprint and LAB remain defered. 

Ledger checked for this list: D-0452, D-0454, D-0499, D-0501, D-0613, D-0632, D-0771, D-0801, D-0830, D-0842, D-0844, D-0854, D-0860, D-0862, D-0882, D-0887, D-0888, D-0889, D-0892, D-0895.

### 1. H-10. Stored files of two recipes (D-0771)
- **What.** Today two recipes can share a stored file name. Nothing is mixed up (each stored file carries its key), but opening one recipe deletes a stored file of the other, so it is built again.
- **Options.** a. The recipe id in the file name, as your decision D-0771 says (about 30 code places and 300 test places; old files removed at the first opening). b. One sub-folder per recipe (fewer changes, same separation; differs from your wording).
- **Recommendation.** a. It is built as a unless you say b.
- **Waits for it.** The build of the stored file names (after the audit batch is merged).
- Answer in chat: not a session problem; stored tables are a cache rebuilt from the data; option a built (branch task/stored-files-per-recipe) — keep a?
- Coordinator's answer in chat 2026-12-01; awaits her reply.

Eve's note (2026-12-01, kept as written): Question: is it not a session problem ? We need to ensure that there is a mechanism that prevent deleting stored files that are shared by recipes. Which means we should should have a mechanism (at a minimum a warning) so that deletion only deletes files that are not necessary to other recipes - my thoughts are that the solution is a the session level - that the session delete files that are specific to this session and and  keeps files that are used by other sessions. Or did I missunderstadn the problem ? 

@eve: ok - putting recipe id fixes that. a) can be kept as build. BUT then we need to ensure that no recipe can have same id. Which means we will need a check of recipes id in the directories that are read -> this could be eg. done at app launch - reading recipes by time added in the directories - and then refusing recipes that are newer if they have same id as an older recipe OR a system when adding recipes to the directory (the problem is that the app cannot really control that if not launched). Tell me if you have better suggestions - a script a person adding a recipe to a directory runs for a control ? could be eg, in lab - and a check at save later on when we build blueprint ? 

**Survey result for item 1 (scout, 2026-12-01; detail: `tmpAI/reports/recipe_id_unique_scout.md`)**
- Today HOME reads recipes from one folder per deployment (`locations.data_analysis_recipes`), not from its subfolders (`app/src/bootloader.py:462`). Two files in one folder cannot have the same name, so two recipes with the same id cannot be open together in one app today.
- A clash can still happen in three places:
  1. Two deployments with two recipe folders that share one app folder. Their stored tables could share a name. The key check of each stored file stops a wrong reuse. The recipe id in the file name does not separate them if the ids are equal.
  2. An audit copy and its original. A test comment says they clash today. The audit copy has its own folder.
  3. A bundle import gets an id with the suffix `_imported_<time>`, so it never clashes.
- No check of duplicate recipe ids exists today. File dates cannot tell which recipe is the newer: a git checkout or a copy resets them.
- Options:
  - a. Nothing more at start, because one folder already makes the ids unique. Add a check when a deployment's recipes are added: a script `assets/scripts/check_recipe_ids.py` lists the ids of the folders given and refuses duplicates. Later also from TEST_LAB and at save in BLUEPRINT.
  - b. a, plus: the app folder remembers which deployment folder each recipe id came from, and refuses at start a recipe whose id was already seen from another folder. It names both files and opens neither.
  - c. Keep the older one by file date. Not recommended: dates are unreliable, and the app would choose for the user.
- Recommendation: a now; b if one app folder is shared by several deployments.
@eve (second round): a. now.  + b : plan for a "several deployement" and make sure that this be gatter and explicitely written in the deployement configuration file which type of deployement is used. so b can be activated / deactivated depending on deployement (or if we see we also need it in normal deployement)   



### 2. Q-050 f. The range line of the filter dialog on unusual columns
- **What.** Beside the value boxes the dialog shows the range of the column. An empty decimal column shows "0.0 to 1.0" (a range that does not exist); a column with one value only is shown widened around it.
- **Options.** a. Say it plainly: "no values" for an empty column, "all values are X" for a constant column. b. Leave as built.
- **Recommendation.** a.
- **Waits for it.** The range line fix.
- Use case in chat: an all-empty column shows "0.0 to 1.0", a one-year column shows "2018.5 to 2019.5"; fix the text only (yes/no)?
- Coordinator's answer in chat 2026-12-01; awaits her reply.

Eve's note (2026-12-01, kept as written): ok - will that ever exist ? what would that change for the selection process - if all the range is fixed value is not the range value-value ? or missing-missing ? I do not understand what is the use case problem. 

@eve: Well it should not say anything false - so the problem is to find out why it says something false. Is it because the sentences have been predetermined and adjusted to a specific case ?  I do not understand why it can say something is false - it means we have an important mechanism that has not been identified and corrected. Please investigate and find out the cause. Your given example is still not clear. Use data scientist and user to find out from the different perspectives. 

@eve your answer in chat "**Range line:** the reviewer found the fix itself correct. The sentence comes only from the data, and the box limits are never narrower than the data. But two browser tests of the filter dialog now fail. Their helper waits for the old pre-filled value in the number box, and the box now starts empty by design. So these are old tests, not an app bug. A builder is changing the helpers to wait for the box and then type the value they need, without weakening what each test checks." So nothing to do for me. 


### 3. Lineage map scheme: second round (ledger D-0916; D-0898, D-0899 refined)
- Answered and recorded in D-0916: the legend, grey sources, teal, red, black, "*", squares and circles, the layout, the meaning said once in the legend. A yellow highlight instead of the blue ring is wanted if not too hard (feasibility to check).
- Still open, each with an empty answer line below.
- Open point 1, red places: "Is a red place editable today?"
@eve:  ok I see the answer its yes

- Open point 2, hover and focus: "Hover: no colour change; but a keyboard user needs a visible focus mark (accessibility): keep only a keyboard focus outline?"
@eve: no put both with yes outline would be good


### 4. Column drop: refuse when a later step or plot reads the column? (built on branch task/audit-followups, not merged)
- What. In Audit mode you can drop a column at a table. Until today the app refused only a join key that a later join needs (D-0358), and otherwise let a later step fail (D-0371). Your decision D-0782 point b says: refuse when a later step or plot needs the column. That is now built: Try refuses such a drop with one sentence; any other drop gets a warning that the app cannot read formulas inside steps, so check the later steps yourself.
- What changes in the demo. Dropping `gene` at ResFinder T1 is now refused (a later step reads it); dropping `sample_id` at ResFinder T2 is refused (a plot draws it). Dropping `overlap` at QA_AMR_per_sample T1 (the demo walk) still works.
- Options. A. Refuse (built, follows D-0782 b; replaces D-0371 on this point). B. Allow with a warning only (as before, the later step fails).
- Recommendation. A: a drop that breaks a plot is caught before it is written.
- Ledger checked: D-0358, D-0371, D-0449, D-0781, D-0782.
@eve: A


## Not blocking

The build goes on. Your answer can change the words later.

- **N-1. Item 9: a table with plot data.** D-0808 says such a table shows its plot. D-0877, the later line, says that part stays not built. We follow D-0877. Confirm?
- **N-2. Item 8: does HOME reopen the last session by itself after a reload?** D-0849 b says yes, after the demo. The session design page says it is not decided. We follow D-0849, the later line, and fix the page. Confirm? Item 8 is not in a lane until you confirm.
- **N-3. Item 5: the tag of a joined table,** for example "= A + B + meta". Is this format fine? (D-0813 is the after-the-demo line for this tag.)
- **N-4. Session names are PROVISIONAL** (see Q-029). Old sessions are refused by the new format (D-0823, D-0824).
- **N-5. Item 26: the note for ids that differ only by capitals or spaces.** Its wording is to be seen when it is built.
- **N-6. Gallery was put after HOME (D-0580).** The Gallery text review now runs before the demo, in parallel, and each changed text is shown to you first (D-0895). Is that fine?
- **N-7. Times: every time the app writes (session, export, audit log) is now local time with its offset,** for example 2026-12-01T21:05:00+01:00 (no decision named the form; built on task/audit-followups).
- **Q-026. BLUEPRINT offers only the recipes of the app folder.** Blueprint lists only recipes of the app folder; HOME reads the deployment's recipe location. Options: a. decide inside the D-0394 study (one decision for HOME, Blueprint and saving); b. make Blueprint read the same places as HOME now. Recommendation a (the places are not decided; b would be built twice). Waits for the recipes-places study. BLUEPRINT is on hold (D-0848).
- **Q-027. The button "Add plot wrangling" in Blueprint.** D-0305 says the button stays. On branch `task/engine-keys` it was removed. Options: a. keep it removed; b. restore it as D-0305 says. Recommendation: a until Blueprint is picked up again. Waits for the Blueprint pass after HOME and Gallery.
- **Q-028. Test Lab uses `sample_id` when the join key field is left empty** (`app/handlers/test_lab_handlers.py:422,424`). Options: a. keep the default and say it in the hint; b. require the user to type the key; c. keep silent (as built). Recommendation b (a is the minimum). Waits for nothing.
- **Q-029. Names and numbers of the session register that are PROVISIONAL.** Builder's choices; nothing waits for them; you may change them: logs folder `SPARMVET-VIZ_APP/logs/id_logs/` (the folder `logs` is D-0748; the subfolder is the builder's choice); stored data folder `data_hashed/`; session id `s_<date>T<time>_<6 hex>`; default label at most 120 characters; growth notices (app folder above 1 GB, strong above 5 GB; sessions above 30, strong above 100; a sentence for sessions unused for 6 months when they use more than 100 MB); a stale disk does not refuse an add; concurrent writes retry 3 times. Recommendation: keep as built. Waits for nothing.
- **Q-030. Tests whose expected error type is unsure, and one import.** `app/tests/test_data_import_check.py:436` (one error type, `IngestionError`, recommended); `app/tests/test_export_ready_button.py:222`, `:249` (narrow to Playwright `TimeoutError`, recommended); `libs/viz_factory/tests/test_registry_audit_vs_plotnine.py:499`; `libs/viz_factory/src/viz_factory/scales/__init__.py:1` (import the module, recommended). Waits for nothing.
- **Q-031. Small things only you can authorize.** `CLAUDE.md`: add the page `.claude/design/home_audit_what_is_true_now.md` to its table (add, recommended); `.aiignore` rule: add one sentence on reading the archive manifest (add, recommended); the 406 dated audit reports under `.claude/logs/` (leave, recommended); UML "(PROV.)" names, components in both models, HOME-VIEW-MATRIX and HOME-AUDIT-GUARDRAILS redraws, merge of two HOME wireframes (after the demo, recommended); Gallery picture changes one by one (per D-0401, D-0732: no picture changes without your yes per example; see H-12).
- **Q-040. Limits of the test machine: confirm the rules.** `.claude/workflows/eve-test-env.md` (2026-11-29): three weights of task; at most one heavy task at a time; start a heavy task only when the load is below 6 and memory is free; note the load when a browser test fails; the headless suite threshold "load below 10" to 6. Options: a. confirm; b. change the numbers; c. tighten the headless threshold to 6. Recommendation a and c. The coordinator follows the page until you answer (PROVISIONAL).

## Answered on 2026-12-01 evening (items 1-9 of the Blocking list; ledger D-0914 to D-0922)
- Item 1 (H-10, stored files): recipe id in the stored file name kept as built; no two recipes may share an id; the mechanism is still open (in the Blocking list): D-0914.
- Item 2 (Q-050 f, range line): it must never say something false; the cause is to be found (still open, in the Blocking list): D-0915.
- Item 3 (lineage map scheme): legend as written, grey sources, teal, red, black, "*", squares and circles, layout, legend once; yellow highlight wanted if not too hard. Red editability, hover colour and focus outline still open (in the Blocking list): D-0916.
- Item 4 (Gallery info view): shown like the HOME info, at the same place; the list of fields is not decided: D-0917.
- Item 5 (virulence): per-sample form in the bar plot's own tier 3, as built, no effect on the other plot: D-0918.
- Item 6 (violins): trimmed to the real lowest and highest value; the guidance text says so: D-0919.
- Item 7 (reason of several places): same reason at all places; the user is told at deletion; one place at a time (coordinator's reading, PROVISIONAL): D-0920.
- Item 8 (lollipop, simple box plot): both changes kept, fill colour added to the simple box plot: D-0921.
- Item 9 (ledger history test): option a, with a note; the cause is still to be found: D-0922.

## Answered on 2026-12-01 (ledger D-0896 to D-0913; items 2, 3, 6, 7, 8, 9, 10, 11 of the Blocking list)
- Item 2 (H-9, full join): no change now; a study of use cases first, one of the last steps, maybe after 2 - DEMO. D-0897.
- Item 3 (read-only source files): dots at the start of the map, another colour (green in her item; see item 12); the metadata is never a place and shows only as "+ meta". D-0898, D-0899.
- Item 6 (Gallery review): examples kept; steps in recipes where the data needs them; info view wanted (fields open, item 13); tags added; log2 axis for MIC box and violin. D-0900 to D-0904.
- Item 7 (virulence bar plot): no colour by gene; genes joined ", " alphabetical; only the 11 APEC/STEC genes; per-sample form in the correct tier (build to confirm). D-0905, D-0906.
- Item 8 (demo recipes): FIG-1 no demo setting; CGM-1 no entity now, no "missing" on the axis, title "Isolates with missing alleles". D-0907 to D-0910.
- Item 9 (D-2): the two isolate columns stacked under "Isolate" accepted; schema and schema_origin must have a value on every line. D-0911.
- Item 10 (D-3): her fork first, then the Norwegian Veterinary Institute; public afterwards. D-0912.
- Item 11 (D-4): option c, the contributing guide, issue templates and tests right after 2 - DEMO. D-0913.
- Build scope: HOME and GALLERY now; BLUEPRINT and TEST_LAB deferred. D-0896.

## Answered on 2026-12-01 (H-1 to H-8, Q-039, Q-050 b, c, e, g, h; ledger D-0886 to D-0894)
- Q-050 a, the testing folder move (`testing/`): before the demo, D-0895.
- D-1 the demo data: agents may read `USER_DIRECTORY/` (read only; nothing from it goes into git without your yes): D-0882.
- H-1 audit entry redesign and audit log before the demo: option a, yes. Recorded: D-0886.
- H-2 full join follow: a study first, then you decide before or after the demo. Recorded: D-0887 (item 3 above).
- H-3 repeated id in the metadata: the file is refused, not the recipe; the user verifies and fixes the metadata. Recorded: D-0888.
- H-4 virulence count: first check identity and coverage; if present, the AMR best-hit filters; if not, one row per id with the unique genes as a string. Recorded: D-0889 (see item 8).
- H-5 several chosen places: one place at a time to view; several places chosen, then the step added to all of them. Recorded: D-0890.
- H-6 heading of a column that mixes tiers: withdrawn, already decided by D-0810. Recorded: D-0891.
- H-7 Gallery axes, chart types and axis labels: the data science and statistician panels choose; labels human readable. Recorded: D-0892 (see item 7).
- H-8 form in the step bar: the filter form stays in the left panel; the column drop is near the table. Recorded: D-0893.
- Q-039 the logs setting: option a, the logs stay in the app folder, no separate setting: D-0894.
- Q-050 b (which extras go before the demo): built, D-0883. Q-050 c (the heading of a mixed column): H-6 withdrawn, D-0810. Q-050 e (audit log and quotas): H-1, D-0886. Q-050 g (full joins): H-2, D-0887. Q-050 h (Gallery visuals): H-7, D-0892.

## Answered on 2026-11-30 (ledger D-0837 to D-0879; her original words are in git, commit b5ed50ab)
- Q-017 o, a Try is a test and is never recorded; "Try is a test. To apply, press Add.": D-0837.
- Q-017 p, a reason is needed only to Add, not to Try; a typed reason is dropped with the trial: D-0838.
- Q-017 q, showing another item keeps the condition and the trial (option A); a change of the condition or of the places still ends the trial: D-0839.
- Q-017 s, Try stays disabled with one sentence in three cases; to be revisited when it is used: D-0840.
- Q-017 t, the step bar stays as built until your manual test; your order on dropping columns on the data table is kept for after the demo test: D-0841.
- Q-018 a, a source table can be opened read-only from the lineage; no step can be written there, and the screen says so: D-0842.
- Q-018 e, in a full join the other table's key is shown red "cannot yet follow" and is not offered for "remove from all", until the walk follows full joins: D-0844.
- Q-018 h, a step that removes no row warns, never blocks, with both readings in one line: D-0845.
- Q-026 (BLUEPRINT), visible and loads, but no recipe is made in it until it is designed: D-0848.
- Q-042 b, c, d, these wait for the BLUEPRINT design; BLUEPRINT must not disturb the work of HOME: D-0846, D-0847.
- Q-044, after a reload: Restore before the demo if there is time, otherwise HOME reopens the last session by itself after the demo: D-0849.
- Q-045 points 1 to 3, a table shows its plot only when it is that plot's own target table; the list of plots stays as information; no plot list for a table with no plot: D-0850 (refines D-0808).
- Your orders for after the demo: plots as a place that is not selectable yet (D-0853); a legend in "Path of the data" (D-0854); better selecting and showing on the lineage map (D-0855); engine specificity and the Gallery engine choice (D-0856); BLUEPRINT engine specificity and its study (D-0857); automatic visuals, axes and labels (D-0858); T1, T2, T3 instead of Level 1, 2, 3 on the lineage map, before the demo if there is time (D-0859).
- Before the demo: the place of "Table to view" below the plot area (D-0851), centring the mode control (D-0852), and the Try sentence (D-0837): yes, before the demo (D-0860).
- Source table read-only from the lineage (D-0842): after the demo, reviewed earlier if the work finishes earlier (D-0860).
- Q-018 d, a drop of a join key that a later step needs: stays refused as before (D-0358), the reason shown; refusing it does not block the rest of the audit (D-0861).
- Q-018 c, names made by an unpivot: plain; the colour meaning and symbols of the lineage map are reviewed after the demo (D-0862).
- Q-018 f, the filters follow the types of the recipe's columns; how a whole value is shown does not matter as long as the choices are correct (D-0863).
- Q-046, the data preview shows the true types: yes, recorded as D-0869 (see below).
- Q-018 g, wording (2) for an empty column not counted as missing; the dialog gets the recipe's missing-value list (D-0865).
- Q-018 m, the lines of the list follow the data flow, as now (D-0866).
- Q-045 follow-up, option b: an empty plot holder with "No plot for this table", the table below it (D-0867).
- Show buttons: kept for the demo; a better way to select and show after the demo (D-0868).
- Q-047, a table with no plot can be shown, and the screen says that no plot exists (the holder "No plot for this table"; not a defect of the app): D-0877.
- Q-049, a column drop is also offered at a first-stage (T1) and a second-stage (T2) place, with the refusal of a key that a later join needs shown on the screen; before the demo if possible: D-0878.
- Q-048, the testing layout: O1 move the dev deployment file to `testing/deployments/`: D-0870; O7 the folder `config/deployment/local/` moves with it, and the local deployment keeps working for you: D-0871; O2 for now HOME hides the test-only recipes through the deployment's list of recipes: D-0872; O3 branding to `testing/branding/`: D-0873; O4 delete `demo_high_integrity`, `1_test_replacement_data` and `tiny` after one more full search for readers: D-0874; O5 production image and deployment after the demo: D-0875; O6 remove the four old templates `audit`, `complex`, `e_coli` and `simple`: D-0876. Point (0), the move before or after the demo, is item 1 above.
- Your order, an approximate build timeline before the demo: D-0879 (in the chat and in `FOR_EVE/DEMO_TIMELINE.md`, coming).

## Answered on 2026-11-28 and 2026-11-29 (recorded in the ledger; ids are not reused)
- Q-001 hand-copied session folder: refused, the sessions subfolder is the app's, document it: D-0742.
- Q-002 "keep both" on an equal session import: refused, reuse or delete first, document it: D-0743.
- Q-003 hash of a stored file at every read: no (checked at upload; the integrity of the file system is the deployment's job): D-0744.
- Q-004 a table with zero rows: valid, warn in plain words, document it: D-0745.
- Q-005 the two upload refusals: both lifted, with thorough tests: D-0746.
- Q-006 exact duplicate rows in the demo recipe: remove in the recipe as a visible step, and a new control for exact duplicates in input files: D-0747.
- Q-008 plot ids: the stored files of a plot belong to their recipe, plot ids may be shared between recipes, hazards tested first: D-0771 (replaces D-0534). Its build is item 2 (H-10).
- Q-010 exploration filters when the data choice changes between T1 and T2 of a table with no tier-2 steps: cleared, as built: D-0772 (confirms D-0311).
- Q-011 a metadata table that no joined table uses: refused in HOME, allowed in BLUEPRINT while a recipe is built: D-0773.
- Q-012 comparisons on dates, times and durations: kept as built, the unit list may be reduced after testing: D-0774.
- Q-013 the re-base before an audit export: obsolete, no answer needed (D-0712, D-0662).
- Q-014 the export re-runs the checks of Add (built, not merged: branch task/export-recheck): D-0784.
- Q-015 one ordered list of a table's steps: the place is selected in the centre and its recipe and audit steps are shown per tier: D-0779.
- Q-016 a column drop at every tier, scoped by the place selected, with a warning: D-0781.
- Q-007 the reason box and "Add to audit pipeline": D-0778, D-0779, D-0780; the mechanic of "User verified" and "Add": D-0782, D-0783; point c (how a removal finds the other places): D-0790.
- Q-019 the direction (audit steps and logs follow the current recipe specification; renaming; old session files removed; a refusal rule): D-0785. Names: the "t3" files are renamed with the audit log build D-0823 (release and format numbers deferred: D-0824).
- Q-020, Q-021: after the demo, D-0830, D-0831. Q-022 (drop the filter that removes nothing): D-0832. Q-023 (keep the list of left-out examples): D-0833. Q-024 (leave out a failing example): D-0834. Q-025 (builder writes the plotnine declaration): D-0835.
- Q-033 where the logs go: `SPARMVET-VIZ_APP/logs`, in the exports too: D-0748.
- Q-034 parked until the session behaviour is built and tested: D-0786; the earlier session stays untouched: D-0825 (the tag: D-0826, after the demo).
- Q-035 three parked branches: delete trial/path-check and trial/axis-text; carry the facet fix first, then delete task/audit-slice1-effects-log: D-0749.
- Q-036 rows that look doubled after a join: best hit per sample and gene before the join (identity above 90, overlap above 80), and identity and overlap shown after the join: D-0757, D-0758.
- Q-037 the VirulenceFinder `polars_unique` step: removed: D-0759.
- Q-038 the recipe with a bug (option a), the named default recipe with a bug (option b), the data checked only when the user chooses a recipe and its data: D-0766 to D-0768; the rule for rules overwritten by a decision: D-0769. Section 1 (`.claude/outdated/` is not active information): D-0770.
- Q-009 a duplicated id in the metadata: refused at the data check, the user uploads a corrected file: D-0775.
- Q-041 samples with no hit above the thresholds: a sample keeps a "no hit above threshold" line, Not detected: D-0776; the filters of `Detailed_summary` take the D-0757 values: D-0777.
- Q-043 the wording "no hit", "Not Found" and "no hit" shown together, and bars counting only detected hits: D-0787 to D-0789; the counting of the multi-resistance plots: D-0792 to D-0794; recipes: D-0801. Q-043 d (virulence genes): postponed until after the demo: D-0797.
- The layout of the demo and test data: B, one set in `testing/`: D-0801.
- Q-042 point a kept: D-0827; the duplicated-id exception for the metadata file: D-0828; the CLAUDE.md line: D-0829.
- Q-017 (HOME, Audit flow, 2026-11-29 evening): D-0802 to D-0817; Q-018 (lineage walk and trial): D-0818 to D-0822; Q-044 and Q-045 as above.

## Answered on 2026-11-29 (earlier answers; ledger D-0779 to D-0801 as listed above)
- Q-013 obsolete, no answer needed: see above.
- Q-046 (the data preview shows the true types): D-0869 (yes).

## Deferred by Eve (after the demo)

One line each: what she deferred, the ledger line, the task (all in `.claude/tasks/tasks.md`).

- Q-017 b, a way to show several chosen places: D-0804, task HOME-CHOSEN-SEVERAL-1 (after the demo). D-0890 confirms it stays unbuilt.
- Q-017 f, accordion per tier place in the right panel: D-0807, task HOME-PLACE-ACCORDION-1 (after the demo).
- Q-017 l, short tag "= A + B + meta" for a joined table: D-0813, task HOME-JOIN-TAG-1 (after the demo).
- Q-017 u, the removal marked in the audit log, and the renames of the audit files with format 8: D-0817 and D-0823, task HOME-AUDIT-LOG-MARK-1 (with AUDIT-LOG-DESIGN-AND-BUILD).
- Q-018 j, one sentence for values computed earlier in the tier: D-0820, task HOME-VALUE-SENTENCE-1 (after the demo).
- Q-018 k, one sentence for a removal after head, sample or unique: D-0821, task HOME-REMOVAL-AFTER-HEAD-1 (after the demo).
- Q-019, release versioning and a format number for export bundles: D-0824, task RELEASE-FORMAT-NUMBER-1 (before the release and after the demo).
- Q-020, read the taxonomy study and decide the axes: D-0830, task GALLERY-AXES-STUDY-1 (after the demo; the Gallery pictures are now before the demo by D-0895, see item 7).
- Q-021, Chart type words: D-0831, task GALLERY-CHART-TYPE-1 (after the demo).
- Q-024, verify whether the index file is rewritten for a read-only folder, and a test: D-0834, task GALLERY-INDEX-FILE-TEST-1 (after the demo).
- Q-034, the tag on an earlier session whose data was changed by hand: D-0826, task HOME-TAG-EARLIER-SESSION-1 (after the demo).
- Every session to be restorable (a session on the recipe's own data is not copied; Restore refuses it when that file changed): D-0836, task SESSION-DEFAULT-DATA-RESTORABLE-STUDY (after the demo).

## Order
1. Blocking now (the list at the top; order inside it by what the build needs first)
2. Not blocking: HOME, GALLERY, BLUEPRINT, TEST_LAB, session management, tests and housekeeping
3. Answered lists, then the deferred list

## Counts (2026-12-01, after Eve's answers of 2026-12-01, ledger D-0896 to D-0913)
Blocking now after the scribe's item 4 of 2026-12-01: 4 (4 column drop refusal, built on task/audit-followups; the three items of the evening answers D-0914 to D-0922 follow: 1 H-10 mechanism of the unique recipe id; 2 range line, cause; 3 two open points of the lineage legend: red editability, hover and focus). Earlier count before those answers: 9 (1 H-10 stored files; 2 Q-050 f range line; 3 lineage map scheme; 4 Gallery info view; 5 virulence tier; 6 violins on the log2 axis; 7 reason of a decision locked for several places; 8 lollipop and simple box plot; 9 ledger history test; the answered items 2, 3, 4, 6 to 11 were removed from the list, see "Answered on 2026-12-01"). Earlier count, before her answers: 11 (items 1 to 11 at the top: H-10, H-9, the read-only source files (item 4, source not in this file), Q-050 d, Q-050 f, H-12, H-11, FIG-1 (source not in this file), CGM-1 (source not in this file), D-2, D-3, D-4). Not blocking: N-1 to N-6 and Q-026 to Q-031 and Q-040 (BLUEPRINT and TEST_LAB on hold; the tests and housekeeping items wait for nothing). Answered: see the three answered lists. Deferred after the demo: the list at the end. D-1 answered (D-0882). Q-048 point 0 merged into item 1 (Q-050 a).
