# Questions for Eve (one list, pin this file)

Owner: the coordinator. Last refreshed: 2026-11-30 (scribe: Eve's answers of 2026-11-30 processed, D-0837 to D-0859; the open items, the new confirm item and her before-demo requests); 2026-11-29 late, clarifications (coordinator: Q-017, Q-018 and Q-042 clarified; Q-044 added; D-0836 deferred and recorded); 2026-11-29 late (coordinator's agent: Eve's answers of the evening processed, D-0802 to D-0835; clarify list `tmpAI/reports/questions_to_clarify_2026-11-29.md`); 2026-11-29 evening (scribe: Q-043 closed; layout B recorded, D-0801); 2026-11-29 (scribe, seventh batch: Q-007 answered (D-0790); Q-043 decided in part (D-0787 to D-0789), c and d with the review session (channel M744); scribe, sixth batch: Q-019 study block added and Q-043 point d added; scribe, fifth batch: Q-014 answered and removed (D-0784); Q-043 added to section 1; Q-007 mechanic D-0782 and D-0783, point c open; Q-019 D-0785; Q-034 parked D-0786; scribe, fourth batch: Q-007 replaced by the study's mechanic (draft in tmpAI/panel/audit_entry_redesign/Q-007_draft.md); Q-014 answered; scribe, third batch: Q-015 and Q-016 answered (D-0778 to D-0781), Q-007 and Q-014 updated; scribe: Q-007 rewritten (reason box and Add button: options a, b, c); Q-041 answered, D-0776 and D-0777; Q-013 obsolete; Q-014 and Q-015 rewritten; Q-007 and Q-039 noted; Q-042 added; Q-009 answered, D-0775; Q-041 added to section 1; Q-008, Q-010, Q-011 and Q-012 answered, D-0771 to D-0774; her section-1 line recorded as D-0770; Q-007 corrected, Q-009 directed, Q-013 and Q-014 adapted to the current design; earlier: Q-038 answered, D-0766 to D-0769; Q-007 and Q-008 updated with her proposal and input; Q-036 and Q-037 answered; Q-038 rewritten to its open points; Q-040 added); 2026-11-28 evening (Q-038 added, D1 + D2 split of the data checks; Q-036 rewritten with the cause found; Q-037 added; Q-035 answered, D-0749; her answers of Q-001 to Q-006 and Q-033 recorded in the ledger; Q-036 added; the logs row of Q-029 updated to D-0748).

**Upkeep rule.** A scribe updates this file after every dispatch, report and merge. Every agent adds a question here the moment it finds one that only Eve can decide, and removes it when she answers; the answer goes to the ledger (`.claude/knowledge/decision_ledger.md`), never stays only here. A question the ledger already answers is not listed.

**When Eve is answering, no agent writes in this file.** Agents write here only after she says she is done ("process those"), and the coordinator tells her when the file is free again (2026-11-29: a save of hers was refused because a scribe wrote at the same time).

How a question is written: what it is, why it matters, the options with pros and cons, the coordinator's recommendation (a recommendation, not a decision), and what waits for the answer. Until you answer, the build goes on with the recommendation and marks it PROVISIONAL.

## Answered on 2026-11-30 (recorded in the ledger, D-0837 to D-0859; her original words are in git, commit b5ed50ab)
- Q-017 o, a Try is a test and is never recorded; the screen says "Try is a test. To apply, press Add.": D-0837.
- Q-017 p, a reason is needed only to Add, not to Try; a typed reason is dropped with the trial: D-0838.
- Q-017 q, showing another item keeps the condition and the trial (option A); a change of the condition or of the places still ends the trial: D-0839.
- Q-017 s, Try stays disabled with one sentence in three cases; to be revisited when it is used: D-0840.
- Q-017 t, the step bar stays as built until your manual test; your order on dropping columns on the data table is kept for after the demo test: D-0841.
- Q-018 a, a source table can be opened read-only from the lineage; no step can be written there, and the screen says so: D-0842.
- Q-018 e, in a full join the other table's key is shown red "cannot yet follow" and is not offered for "remove from all", until the walk follows full joins: D-0844.
- Q-018 h, a step that removes no row warns, never blocks, with both readings in one line: D-0845.
- Q-026, BLUEPRINT is visible and loads, but no recipe is made in it until it is designed: D-0848.
- Q-042 b, c, d, these wait for the BLUEPRINT design; BLUEPRINT must not disturb the work of HOME: D-0846, D-0847.
- Q-044, after a reload: Restore before the demo if there is time, otherwise HOME reopens the last session by itself after the demo: D-0849.
- Q-045 points 1 to 3, a table shows its plot only when it is that plot's own target table; the list of plots stays as information; "has plot data" means drawn directly from the table; no plot list for a table with no plot: D-0850 (refines D-0808).
- Your orders for after the demo: plots as a place that is not selectable yet (D-0853); a legend in "Path of the data" (D-0854); better selecting and showing on the lineage map (D-0855); engine specificity and the Gallery engine choice (D-0856); BLUEPRINT engine specificity and its study (D-0857); automatic visuals, axes and labels (D-0858); T1, T2, T3 instead of Level 1, 2, 3 on the lineage map, before the demo if there is time (D-0859).
- Your before-demo wishes (the place of "Table to view": D-0851; centring the mode control: D-0852) are in section 1 for a yes or no.
- D-0843 (a drop of a join key) is recorded but not answered as settled: see the confirm item first in section 2.

## Answered on 2026-11-28 and 2026-11-29 (recorded in the ledger; ids are not reused)
- Q-001 hand-copied session folder: refused, the sessions subfolder is the app's, document it: D-0742.
- Q-002 "keep both" on an equal session import: refused, reuse or delete first, document it: D-0743.
- Q-003 hash of a stored file at every read: no (checked at upload and the integrity of the file system is the deployment's job): D-0744 (replaces the proposal D-0730).
- Q-004 a table with zero rows: valid, warn in plain words, document it: D-0745.
- Q-005 the two upload refusals: both lifted, with thorough tests: D-0746.
- Q-006 exact duplicate rows in the demo recipe: remove in the recipe as a visible step, and a new control for exact duplicates in input files: D-0747.
- Q-008 plot ids: the stored files of a plot belong to their recipe, plot ids may be shared between recipes, hazards tested first: D-0771 (replaces D-0534).
- Q-010 exploration filters when the data choice changes between T1 and T2 of a table with no tier-2 steps: cleared, as built: D-0772 (confirms D-0311).
- Q-011 a metadata table that no joined table uses: refused in HOME, allowed in BLUEPRINT while a recipe is built: D-0773 (supersedes the NOT decided of D-0637).
- Q-012 comparisons on dates, times and durations: kept as built, the unit list may be reduced after testing: D-0774.
- Q-033 where the logs go: `SPARMVET-VIZ_APP/logs`, in the exports too: D-0748.
- Q-035 three parked branches: delete trial/path-check and trial/axis-text; carry the facet fix first, then delete task/audit-slice1-effects-log: D-0749.
- Q-036 rows that look doubled after a join (the hit steps before the join are missing): best hit per sample and gene before the join (identity above 90, overlap above 80), and identity and overlap shown after the join: D-0757, D-0758.
- Q-037 the VirulenceFinder `polars_unique` step: removed: D-0759.
- Q-038 the recipe with a bug (option a), the named default recipe with a bug (option b), the data checked only when the user chooses a recipe and its data: D-0766 to D-0768; the rule for rules overwritten by a decision: D-0769.
- Section 1 (`.claude/outdated/` must not be read as active information): D-0770.
- Q-009 a duplicated id in the metadata: refused at the data check, the duplicated ids and their lines named, the user uploads a corrected file; no case found that breaks it: D-0775.
- Q-041 samples with no hit above the thresholds: option b (a sample keeps a "no hit above threshold" line, Not detected): D-0776; the filters of `Detailed_summary` take the D-0757 values: D-0777.
- Q-013 the re-base before an audit export: obsolete, no answer needed (D-0712, D-0662).
- Q-014 the export re-runs the checks of Add (built, not merged: branch task/export-recheck): D-0784.
- Q-007 the mechanic of the study (points a and b; only added steps are recorded): D-0782, D-0783. Point c (how a removal finds the other places) stays open.
- Q-019 the direction (audit steps and logs follow the current recipe specification; renaming; old session files removed; a refusal rule): D-0785. The strategy for older files is a study.
- Q-034 parked until the session behaviour is built and tested: D-0786.
- Q-015 one ordered list of a table's steps: the place is selected in the centre and its recipe and audit steps are shown per tier: D-0779 (answers it).
- Q-016 a column drop at every tier, scoped by the place selected, with a warning: D-0781.
- Q-007 the reason box and "Add to audit pipeline": right panel (b): D-0778; the right panel per tier and the one-place-at-a-time rule: D-0779, D-0780; the mechanic of "User verified" and "Add" is open (see Q-007).
- Q-007 point c, the removal helper finds the other places of a decision by the step id the app writes (`audit_<8 hex>_<k>`); the reason stays the step's `comment`; no `audit_comment` field: D-0790 (her answer "yes to the proposal", 2026-11-29).
- Q-043 the wording "no hit", "Not Found" and "no hit" shown together, and bars counting only detected hits: D-0787 to D-0789 (points a, b; c and d are with the review session, channel M744).
- Q-043 a and b: D-0787, D-0788, D-0789; the counting of the multi-resistance plots (samples, 3 categories; replaces "bar plots count only detected hits"): D-0792 to D-0794. Q-043 c (recipes): decided through the review session, channel M745 to M752, and the layout D-0801. Q-043 d (virulence genes): postponed until after the demo: D-0797.
- The layout of the demo and test data (channel M753): B, one set in `testing/`: D-0801.

## Answered on 2026-11-29 evening (her answers in this file, processed by the coordinator; ledger D-0802 to D-0835)
- Q-017 (HOME, Audit flow): a keeps its tab D-0802; b the wording for the demo D-0803 (several chosen: "consider a way to show" later D-0804); c refused as in b D-0803; d "Show selection" D-0805; e the state words D-0806; f right panel open at the table shown D-0807 (accordion later); g "No plot for this table" D-0808; h plot-area words kept short D-0809; i map headings D-0810; j rows-with-no-value words D-0811; k whole decimals D-0812; l joined-table tag later D-0813; m steps come back on the right session and recipe D-0814; n "User verified" time D-0815; r a step that removes no row says so D-0816; u removal: no reason, logged, audit recipe and dependants tested D-0817.
- Q-018 (lineage walk and trial): b tier 2 of a join may be written D-0818; i warn on a second identical step D-0819; j and k one sentence each D-0820, D-0821; l picture is not an audit place D-0822.
- Q-019 names: the "t3" files are renamed with the audit log build D-0823 (release and format numbers deferred: D-0824).
- Q-034: the earlier session stays untouched D-0825 (the tag: D-0826, after the demo).
- Q-042: point a kept D-0827; the duplicated-id exception for the metadata file D-0828; the CLAUDE.md line D-0829.
- Q-020, Q-021: after the demo D-0830, D-0831. Q-022 (drop the filter that removes nothing) D-0832; Q-023 (keep the list of left-out examples) D-0833; Q-024 (leave out a failing example) D-0834; Q-025 (builder writes the plotnine declaration) D-0835.

## Order
1. Blocks a task that is running or next (answer first)
2. HOME
3. GALLERY
4. BLUEPRINT
5. TEST_LAB
6. Session management workspace (planned)
7. Tests and housekeeping (not a user space)

Counts (2026-11-30, after Eve's answers of 2026-11-30): group 1 = 0 open, HOME = 8 (the confirm item Q-018 d first; Q-018 c, f, g, m; Q-045 follow-up; Show buttons; Q-046), GALLERY = 0, BLUEPRINT = 2 (Q-026, Q-027), TEST_LAB = 1, sessions = 1, tests and housekeeping = 4 (Q-030, Q-031, Q-039, Q-040). Total 16 open items. Plus 4 small requests before the demo waiting for a yes or no (section 1). Deferred after the demo: see the section at the end.

---

## 1. Blocks current or next tasks (the demo path: DEMO_SEQUENCE.md)

(none open: 2026-11-30)

**Your requests before the demo (your rule: nothing new before the demo, D-0800).** Each one is small. Please answer yes or no to each. Estimates are from the code reading; none is built.

1. Move "Table to view" below the plot area, just above "Data Preview". Estimate: small (one element moves; two position tests need their order changed). Proposed: yes, before the demo (D-0851). @eve : ok before demo
2. 
3. Centre the control "Exploration | Audit" vertically in the banner, and centre its text (it looks right-aligned now). Estimate: small; the cause is not yet checked in a browser. Proposed: yes, before the demo (D-0852). @eve : ok before demo
4. Show the sentence "Try is a test. To apply, press Add." on the screen. Estimate: small (D-0837). Proposed: yes, before the demo. @eve : ok before demo
5. Make a source table viewable read-only from the lineage, with no step possible there. Estimate: medium (D-0842). Proposed: after the demo.
@eve : ok after demo (we can review if we are finished earlier)
---

## 2. HOME

 **Answered 2026-11-29: Q-013 obsolete, no answer needed** (other data is a new session, D-0712; every audit step is written in the audit recipe at its place, D-0662; the original recipe never changes under an audit).

### Q-018 d (NEW, to confirm first). A drop of a join key that a later step needs
- **What the ledger says now (D-0843, recorded 2026-11-30 from your answer).** Where a later step needs a join key, the drop choice shows the reason. It is not refused. Steps are not blocked: you are responsible for your choice, and you can remove the drop again.
- **What it was before (D-0358).** Such a drop was refused, with the reason.
- **What changes.** A drop of a key that a later join needs can make that join fail or change its rows. The error would show only in the plots built from it, after the drop is made.
- **Your question.** Is that what you meant? (a) Allowed, with the reason shown (as recorded now). (b) Refused, with the reason shown, as before (D-0358).
- **Waits for it.** The rule for drops of join keys. Nothing else is decided on it.
- @eve : now I understand better - if a step needs the column after we cannot drop. But my point is that we can add other steps in audit - that it does not block the full audit. So I think it should be as before (D-0358)

### Q-018 c. Names created by an unpivot: plain or grey?
- **What you see today.** The lineage list and map show no colour for names made by an unpivot; the names appear only in the text of a node. The legend that explains the colours is not on the screen yet (after the demo, D-0854).
- **The legend as it is built now.** A circle is a table; a square is a plot. Grey is a table's first stage (tier 1), blue its second stage (tier 2), teal a result (a plot, or a table that nothing is built from). A thick dark ring is the chosen place. A blue ring marks what is built from the chosen place. A star (*) means the place holds an audit step. The word "shown" marks the item on the screen. A grey name cannot be chosen. The tag "no plot" means that no plot reads this table. No item is red today.
- **Why it matters.** No rule yet says how a name made by an unpivot looks. A drop after an unpivot is allowed with a warning (D-0449); the warning is not built yet. The grey idea came from an earlier recommendation that cited D-0449; D-0449 decides the warning, not the colour.
- **Your question.** What should names made by an unpivot look like: (a) plain, with the warning on the drop (proposed), or (b) grey, with a reason?
- **Waits for it.** The colour rule for these names.

@eve : a plain. I think we will need to review our coloring meaning and symbols also after the demo - The tiers are in columns - id rather use the coloring to indicate eg. risky places or so or that contains steps that can be followed. 

### Q-018 f and Q-046. Whole numbers: one kind, or Polars types?
- **Your answer so far (recorded).** Treat types as Polars does. Inform the user; do not decide for the data preparation. The app may suggest a change of the recipe to an integer type.
- **Today.** The filter form treats every whole number (Int32, Int64, and so on) as one kind, and says "another type" only when the kind differs. The check whether a condition fits a place already compares the exact Polars type text: an Int32 column and an Int64 condition are refused there with "another type". So the two rules differ.
- **Example.** In the demo recipe the metadata year is declared as a decimal (Float64). Its values are whole years stored as decimals (2024.0). The filter form shows them as 2024 (D-0812); the stored value stays 2024.0.
- **No suggestion yet.** No text in the app suggests an integer type today.
- **Question 1 (Q-018 f).** Should the filter form follow Polars types too, or keep one kind for whole numbers? (a) Keep one kind for whole numbers in the form (proposed; a decimal is still refused for whole-number columns). (b) Use the exact Polars type in the form, as the step check does.
@eve : the filter follow the types of the recipe. As long as the user can make correct choices, it does not matter for the user if it shows 2024 while the value is be 2024.0 Int32 or Int64 ... do you understand the difference ? for a user 2024 is 2024.0. What is important is that the filters are treated according to the types of the columns

- **Question 2 (Q-046).** Your remark said the whole-number display is "logic following of the previous answer". Which reading do you mean? (a) Only in the Filters dialog, as the decision's topic says (recommended before the demo). (b) Also in the data preview table and the band above it (only if you see "2024.0" in the preview during your test).

@eve Data preview should show correct type - I still do not understand what the problem is. 

### Q-018 g. The words when no value is counted as missing
- **Today.** In this recipe no text counts as missing (its list of missing-value text is empty), so empty text is kept as text. The filter dialog says "No row has a missing value in <column>." The dialog does not know the recipe's list of missing-value text; that list is not passed to it.
- **Two generic wordings (proposed, not decided).** (1) "No row has no value in {column}. Empty text in {column} is kept as text: the recipe counts as missing only {null_values}." (2) "Empty {column}: {n} rows, not counted as missing. Treated as {null_values, or 'text'} in this recipe."
- **Your question.** Which one do you choose, or what would you write? Wording 2 is close to your own template ("Empty <column> without missing. Treated as <xx> missing"); it needs the recipe's list passed to the dialog first.
- **Waits for it.** Your choice of words; then the dialog gets the recipe's list.
@eve (2) 



### Q-018 m. The order of the lines in the list
- **Today.** The list follows the data flow: a table comes before the tables built from it, and the plots come last. The chosen place has a dark ring and the word "shown". The code has no other order, and no decision sets the order. (The ledger line M324 that was cited is about the export warning, not about line order.)
- **Example, demo recipe.** MLST_Metadata has a first stage (the join with the metadata) and a second stage (keeps 2023 to 2025, adds an era), then the plot that reads it. The list shows: the MLST source table, MLST_Metadata first stage, MLST_Metadata second stage, then the plot. If you choose the second stage to write a condition on year, that line is the marked one, in that order.
- **Your question.** In this example, which order do you want? (a) The data flow, as now (proposed). (b) The chosen place first. (c) Something else.
@eve : a) data flow - worse case we change after the demo. 

### Q-045 follow-up. Where a table appears when it has no plot
- **Your points are recorded (D-0850).** A table is a result in itself; a plot is one way to show the data it holds.
- **What you see today.** When you show such a table in Audit mode, the table is in the Data Preview below the plot area. The plot area above it shows a short note; today the note reads "No figure: <name> is a table ...", and your words "No plot for this table" are not on the screen yet (D-0808).
- **Your question.** Is that enough? (a) Keep the table below, with the note, and change the note to your words. (b) An empty plot holder with the sentence "No plot for this table", and the table below it (proposed: your own idea of an empty holder).

@eve : as long as its clear and we can see the table. - Id go for b though - it shows there is no plot (that its not an error)

### Show buttons (Audit mode, several places chosen)
- **What you see.** Each chosen place has its own Show button, and one button "Show selection". "Show selection" shows the first place you clicked.
- **Why.** Only one table is shown at a time, so each place needs its own Show to say which one. Choosing a place only stages it; a table is shown when you press Show (D-0655). The line above the preview says "First clicked shown, N other places not shown" (D-0803).
- **Old dialog?** I found no part of the old dialog left in the code.
- **Your wish.** A better way to select and show on the map, after the demo (D-0855).
- **Your question.** Keep it as it is for the demo? Yes or no.

@eve : yes we might want to have a better way to show - we can keep that for after the demo. 

---

## 3. GALLERY

(The Gallery is down-prioritised, D-0580. Nothing here stops HOME or the demo.) On 2026-11-29 every Gallery question was answered or deferred (see "Answered" and "Deferred by Eve"); the section is empty.


## 4. BLUEPRINT

(Blueprint is on hold except where the big recipe change forces it, D-0271.)

Answered 2026-11-30: BLUEPRINT must stay visible and load, but no recipe is made in it until it is properly designed (D-0848).


### Q-026. Blueprint offers only the recipes of the app folder
- **What.** Blueprint lists only recipes of the app folder; HOME reads the deployment's recipe location. A user of Blueprint cannot open the recipes HOME shows.
- **Why it matters.** It is the same question as where recipes are saved and who may write where (D-0394, D-0393, study open).
- **Options.** a. Decide inside the D-0394 study (one decision for HOME, Blueprint and saving). b. Make Blueprint read the same places as HOME now.
- **Recommendation.** a. Reason: the places are not decided yet; b would be built twice.
- **Waits for it.** The recipes-places study.

### Q-027. The button "Add plot wrangling" in Blueprint
- **What.** D-0305 decided the button stays and points the user to tier 3. On branch `task/engine-keys` an agent removed the button and the "Forward clear" hint (PROVISIONAL), because on `dev` a click only told the user to write a key that no code reads.
- **Options.** a. Keep it removed (the click did nothing real). b. Restore it as D-0305 says, pointing to the tier-3 steps that now exist.
- **Recommendation.** b only when Blueprint is picked up again; until then a. Reason: a button that promises nothing is worse than none.
- **Waits for it.** The Blueprint pass after HOME and Gallery.

---

## 5. TEST_LAB

### Q-028. Test Lab uses `sample_id` when the join key field is left empty
- **What.** In Test Lab, an empty "join key" field silently becomes `sample_id` (`app/handlers/test_lab_handlers.py:422,424`).
- **Why it matters.** A default that changes a result without a word (a different key joins other rows).
- **Options.** a. Keep the default and say it in the field's hint. b. Require the user to type the key. c. Keep silent (as built).
- **Recommendation.** b (the software informs and does not choose for the user); a is the minimum.
- **Waits for it.** Nothing.

---

## 6. Session management workspace (planned; design: `.claude/design/session_register.md`)

### Q-029. Names and numbers of the session register that are PROVISIONAL
These are the builder's choices; nothing waits for them; you may change them.

| What | Today |
|---|---|
| Folder of the logs | built on the S2 branch (commit ff7d9ec7) as `SPARMVET-VIZ_APP/logs/id_logs/`; the folder `logs` is D-0748 (the id logs now, the audit log later, also in the exports); the subfolder `id_logs` is the builder's choice |
| Name of the folder of stored data | `data_hashed/` inside `SPARMVET-VIZ_APP/` (the name `SPARMVET-VIZ_APP` is decided) |
| Id of a session | `s_<date>T<time>_<6 hex>` |
| Default session label | built from the recipe name and date, at most 120 characters |
| Growth warning, size of the app folder | notice above 1 GB, strong warning above 5 GB |
| Growth warning, number of sessions | notice above 30, strong above 100 |
| Sessions not used for 6 months | a sentence when they use more than 100 MB |
| Add during a stale disk | not refused (the view moves to the new session at once) |
| Concurrent writes | retry 3 times; two writers in the same instant are not covered |

- **Recommendation.** Keep as built; change a number when your own use shows it too noisy.
- **Waits for it.** Nothing.

---

## 7. Tests and housekeeping (not a user space)

### Q-030. Tests whose expected error type is unsure, and one import
From `.claude/knowledge/test_quality_register.md` (section 4). The ruff gate lists them as per-file entries to remove when you decide.

| Where | Question |
|---|---|
| `app/tests/test_data_import_check.py:436` | Which exception does the test promise: both `ComputeError` and `IngestionError`, or must the engine give one type? (recommend: one type, `IngestionError`, so the user sees one kind of message) |
| `app/tests/test_export_ready_button.py:222`, `:249` | May a builder with browser access narrow the expected error (probably Playwright `TimeoutError`)? (recommend: yes) |
| `libs/viz_factory/tests/test_registry_audit_vs_plotnine.py:499` | Which exception should the future fix raise? (recommend: the same plain error type the registry already uses for a wrong component name) |
| `libs/viz_factory/src/viz_factory/scales/__init__.py:1` | Replace `from viz_factory.scales.core import *` by `from viz_factory.scales import core` like the sibling packages? (recommend: yes) |

### Q-031. Small things only you can authorize
| What | Options | Recommendation |
|---|---|---|
| `CLAUDE.md`: add the page `.claude/design/home_audit_what_is_true_now.md` to its table of design files (agents may not edit that file) | add / leave | add (the line is in the records report) |
| `.aiignore` rule: the rule says agents strictly respect `.aiignore`, but the archive manifest in the ignored archive is meant to be read when a task names it | add one sentence to the rule / leave | add the sentence |
| The 406 dated audit reports under `.claude/logs/` | leave (the rule says logs are never replaced) / move the processed ones to outdated | leave |
| UML: "(PROV.)" in six names; eight components in both models; the redraws of HOME-VIEW-MATRIX and HOME-AUDIT-GUARDRAILS; merge the two HOME wireframes | now / after the demo | after the demo |
| Changed pictures in the Gallery: eight were to be accepted or rejected one by one | look at them in your Gallery test | (D-0401, D-0732: no picture changes without your yes per example) |

(The section is one question with five lines to answer by exception; ids Q-031.)

### Q-039. Is a separate deployment setting for the logs still needed?
Your answer to Q-033 puts the logs in the app folder (`SPARMVET-VIZ_APP/logs`), and that is what is built now. An earlier rule of 2026-11-26 (D-0685) said that every shared deployment must name a separate place for the logs (the setting `locations.logs`), and that the app refuses to start without it. Nothing uses that setting now.

Why it matters: it decides what a deployment file must contain, and whether a wrong or missing setting can stop the app. It matters when the audit log is built (task AUDIT-LOG-DESIGN-AND-BUILD); it blocks nothing now.

Options:
- (a) No separate setting. The logs always live in the app folder, which the deployment's user path already decides. This is what is built. Pro: simplest, and one place fewer can be set wrong. Con: the logs cannot go to a server-wide log disk on their own.
- (b) Keep the separate setting, required for a shared deployment, so the operator can put the logs somewhere else (for example on a server-wide log disk). Pro: the operator chooses. Con: one more required setting, and the app refuses to start without it.
- (c) An optional setting: the app folder by default, another place only if the deployment names one. Pro: the operator can choose, and nothing is required. Con: two places to look for the logs.

Recommendation: (a). It is the simplest, and it is what is built. Choose (b) or (c) only if a server-wide log place is needed.

Waits for it: the audit log build (AUDIT-LOG-DESIGN-AND-BUILD) and the deployment study. The id logs stay in the app folder either way.

**2026-11-29.** The review found that D-0748 answers where the logs go. What remains is D-0685's rule that the app refuses to start without a logs setting; that rule is not built.

### Q-040. Limits of the test machine: confirm the rules
- **What.** The new page `.claude/workflows/eve-test-env.md` (2026-11-29) records the machine: 12 threads, 30 GiB of RAM but the 8 GiB swap almost full, and a load of about 3 at rest (VS Code and Brave). It proposes rules: three weights of task (light, medium, heavy); at most one heavy task at a time on the whole machine (full test suite, browser tests, a running app); start a heavy task only when the load is below 6 and memory is free; note the load when a browser test fails.
- **Why it matters.** Too many heavy checks at once probably caused the flaky browser tests.
- **Options.** a. Confirm the rules and thresholds as written. b. Change the numbers. c. Also tighten the written rule "load below 10" for the headless suite (rules_verification_testing.md section 8) to 6.
- **Recommendation.** a and c. Until you answer, the coordinator follows the page (PROVISIONAL).
- **Waits for it.** Nothing; the coordinator applies it now.

@eve:

---

## Deferred by Eve (after the demo)

One line each: what she deferred, the ledger line, the task (all in `.claude/tasks/tasks.md`, section "From Eve's answers in FOR_EVE/QUESTIONS.md, 2026-11-29").

- Q-017 b, a way to show several chosen places: D-0804, task HOME-CHOSEN-SEVERAL-1 (after the demo).
- Q-017 f, accordion per tier place in the right panel: D-0807, task HOME-PLACE-ACCORDION-1 (after the demo).
- Q-017 l, short tag "= A + B + meta" for a joined table: D-0813, task HOME-JOIN-TAG-1 (after the demo).
- Q-017 u, the removal marked in the audit log, and the renames of the audit files with format 8: D-0817 and D-0823, task HOME-AUDIT-LOG-MARK-1 (with AUDIT-LOG-DESIGN-AND-BUILD).
- Q-018 j, one sentence for values computed earlier in the tier: D-0820, task HOME-VALUE-SENTENCE-1 (after the demo).
- Q-018 k, one sentence for a removal after head, sample or unique: D-0821, task HOME-REMOVAL-AFTER-HEAD-1 (after the demo).
- Q-019, release versioning and a format number for export bundles: D-0824, task RELEASE-FORMAT-NUMBER-1 (before the release and after the demo).
- Q-020, read the taxonomy study and decide the axes: D-0830, task GALLERY-AXES-STUDY-1 (after the demo).
- Q-021, Chart type words: D-0831, task GALLERY-CHART-TYPE-1 (after the demo).
- Q-024, verify whether the index file is rewritten for a read-only folder, and a test: D-0834, task GALLERY-INDEX-FILE-TEST-1 (after the demo).
- Q-034, the tag on an earlier session whose data was changed by hand: D-0826, task HOME-TAG-EARLIER-SESSION-1 (after the demo).
- Every session to be restorable (a session on the recipe's own data is not copied; Restore refuses it when that file changed): D-0836, task SESSION-DEFAULT-DATA-RESTORABLE-STUDY (after the demo).
