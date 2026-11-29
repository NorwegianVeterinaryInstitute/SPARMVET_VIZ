# Questions for Eve (one list, pin this file)

Owner: the coordinator. Last refreshed: 2026-11-29 (Q-038 updated after the review; Q-039 added, the logs setting); 2026-11-28 evening (Q-038 added, D1 + D2 split of the data checks; Q-036 rewritten with the cause found; Q-037 added; Q-035 answered, D-0749; a line added to Q-036; her answers of Q-001 to Q-006 and Q-033 recorded in the ledger; Q-036 added; the logs row of Q-029 updated to D-0748).

**Upkeep rule.** A scribe updates this file after every dispatch, report and merge. Every agent adds a question here the moment it finds one that only Eve can decide, and removes it when she answers; the answer goes to the ledger (`.claude/knowledge/decision_ledger.md`), never stays only here. A question the ledger already answers is not listed.

How a question is written: what it is, why it matters, the options with pros and cons, the coordinator's recommendation (a recommendation, not a decision), and what waits for the answer. Until you answer, the build goes on with the recommendation and marks it PROVISIONAL.

## Answered on 2026-11-28 (recorded in the ledger; ids are not reused)
- Q-001 hand-copied session folder: refused, the sessions subfolder is the app's, document it: D-0742.
- Q-002 "keep both" on an equal session import: refused, reuse or delete first, document it: D-0743.
- Q-003 hash of a stored file at every read: no (checked at upload and the integrity of the file system is the deployment's job): D-0744 (replaces the proposal D-0730).
- Q-004 a table with zero rows: valid, warn in plain words, document it: D-0745.
- Q-005 the two upload refusals: both lifted, with thorough tests: D-0746.
- Q-006 exact duplicate rows in the demo recipe: remove in the recipe as a visible step, and a new control for exact duplicates in input files: D-0747.
- Q-033 where the logs go: `SPARMVET-VIZ_APP/logs`, in the exports too: D-0748.
- Q-035 three parked branches: delete trial/path-check and trial/axis-text; carry the facet fix first, then delete task/audit-slice1-effects-log: D-0749.

## Order
1. Blocks a task that is running or next (answer first)
2. HOME
3. GALLERY
4. BLUEPRINT
5. TEST_LAB
6. Session management workspace (planned)
7. Tests and housekeeping (not a user space)

Counts: group 1 = 3 (Q-036, Q-037, Q-038), HOME = 14 (Q-007 to Q-019, Q-034), GALLERY = 6 (Q-020 to Q-025), BLUEPRINT = 2, TEST_LAB = 1, sessions = 1, tests and housekeeping = 3 (Q-030, Q-031, Q-039). Total 30.

---

## 1. Blocks current or next tasks (the demo path: DEMO_SEQUENCE.md)

### Q-036. Rows that look doubled after a join in the demo (not in the input files)
- **What.** The cause is found. No row is an exact duplicate in the input files, and none is one before the last select. The rows become identical at the select that drops the columns that told them apart. `ST22_Anchor`: 14 rows = 7 pairs, all sample 87128979, which has two ResFinder hits for blaTEM-1B / trimethoprim: contig00016 (identity 95.805, overlap 92.581) and contig00038 (identity 98.401, overlap 76.717). Each pair meets 7 virulence genes (hlyF, ompT, tsh, iss, iroN, iucC, iutA). The dropping step is `config/data_analysis_recipes/pipelines/1_test_data_ST22_dummy/wrangling/ST22_Anchor_wrangling_tier1.yaml:48-49`; contig, start and end are not even declared in `ResFinder_input_fields.yaml`, so the table cannot publish them. `Plasmid_Profile_Joint`: 4 rows = 2 pairs. Sample 99275906 has IncY AP005147 on contig00027 and contig00022; sample 58753373 has IncFII(pHN7A8) AP009242 on contig00045 and contig00016. They are dropped at `2_test_data_ST22_dummy/assembly/Plasmid_Profile_Joint.yaml:29-30`.
- **Why it matters.** Each pair is two real hits. A count per row counts them as two, and a count per sample and gene counts them as two too. Whether the figure should count hits or genes is a science choice, and nothing should hide a real second hit.
- **Options.**
  - 1. Keep one row per hit and publish the distinguishing columns (identity and overlap, and contig if it is declared) in the last select. Pro: nothing hidden or lost; the rows are visibly different. Con: a wider table; the plot still counts hits unless it says so.
  - 2. Count per sample and gene with a visible step before the select. Pro: one row per sample and gene; the bar says what it counts. Con: the table becomes a count and loses identity and overlap per hit; the bar of sample 87128979 in `virulence_bar` goes 28 -> 14.
  - 3. Remove the duplicates after the select. Pro: tiny. Con: it hides real hits as if they were data errors, and goes against D-0747. Not recommended.
- **Recommendation.** 1. Reason: the repeats are real hits, and option 1 hides nothing. Choose 2 only if you want "genes per sample".
- **Waits for it.** The walk of the demo case. Evidence: `tmpAI/reports/demo-duplicates-redo_builder.md`, `tmp/2026-11-28/demo_duplicates/before_after.md`.
- 2026-11-28: Eve: the cause must be found (likely a column that told the rows apart is removed after the join); a builder is finding it; the question will then say the cause and how to treat it (D-0752, task JOIN-DUPLICATES-CAUSE).

### Q-037. The demo recipe has a step that only hid bad data: remove it?
- **What.** The last step of the VirulenceFinder tier 1 is a `polars_unique` (remove exact repeated rows), `config/data_analysis_recipes/pipelines/1_test_data_ST22_dummy/wrangling/VirulenceFinder_wrangling.yaml`, last step. The input file had 331 exact repeated rows; they are now removed from the data file itself (D-0751; branch `task/demo-duplicate-rows`, not merged). On the clean file the step changes nothing: every table is equal with and without it. On the old file without it, ST22_Anchor grew from 617 to 911 rows, AR1_MLST_Serotype_Virulence from 342 to 493 and QA_fanout_exhibit from 1731 to 2339. So the step only compensated for bad data, and the recipe is outdated (D-0753).
- **Why it matters.** The step names a repeat as if it were normal work. It also hides any future exact duplicate in the input, which D-0747 calls a data error.
- **Options.**
  - a. Remove the step. Pro: the recipe states only real work; a future duplicate in the input is caught by the coming duplicate control (task INPUT-EXACT-DUPLICATES-CHECK), with the rows named, not hidden. Con: until that control is built, a duplicated input would double counts silently.
  - b. Keep it as a guard. Pro: counts stay right if bad data comes back. Con: it hides duplicates silently, which your rule wants named.
- **Recommendation.** a, after the duplicate control is built, so that nothing is ever hidden or doubled silently.
- **Waits for it.** Nothing for the demo. Evidence: `tmp/2026-11-28/demo_duplicates/before_after.md`, `tmpAI/reports/demo-duplicates-redo_builder.md`.

### Q-038. Which data problems make a recipe wait for its data, and which refuse it?
- **What.** With the split of the checks (D1, built on branch `task/d1-d2-checks-split`, not merged), a recipe whose structure is right is listed even when its data is not usable. It shows what is missing and opens by itself when the data appears (about 2 seconds, no restart). As built, EVERY data problem makes it wait: a missing file, and also a value that does not fit its type, or a wrong column, each with its reason. Only a recipe that cannot be loaded at all (a missing include, a YAML error) or fails its structure check is removed from the list.
- **Why it matters.** It decides whether a recipe can disappear from the list because of its data, and whether a wrong file is shown as an error at once.
- **What the review found.**
  - A wrong column, a wrong type or a bad value is a fault in the recipe or in the file. A restart does not cure it, and neither does waiting. Only a corrected file does.
  - As built, such a recipe shows the sentence "HOME opens the recipe by itself when the data is found", which is misleading in that case.
  - It also shows a yellow note instead of the red "not available" with its contact.
  - The rule (ADR-094, the recipe rules section 11a) still says that a recipe whose data check fails is refused. Option (a) changes that rule; option (b) keeps it.
  - The two broken test recipes the tester uses (a wrong column, a broken header) are now listed and waiting instead of refused with their reason, and their test fails.
- **Options.**
  - a. As built: every data problem waits, with its reason. Pro: a recipe never disappears because of its data; the user sees why. Con: a recipe with broken data stays in the list until it is fixed.
  - b. Only a MISSING file waits; a file that is there but wrong (bad value, wrong type) refuses the recipe with its reason, as before. Pro: a wrong file is flagged as an error at once. Con: a recipe refused for a bad file comes back by itself only if the 2-second check also watches the files of refused recipes. This is a small addition, and it would be built with (b).
- **Recommendation (changed after the review).** b. A missing file is the normal case before an upload, and waiting is right for it. A wrong file is an error that waiting does not cure: showing it at once as an error, with its reason and contact, tells the user the truth. It also keeps the rule that is already decided (ADR-094). The earlier recommendation was a.
- **Waits for it.** The merge of D1 + D2. It is built as (a); (b) would be a small change. The other findings of the review are being fixed now; this answer is the last thing before the merge.

**Other choices of D1 + D2, PROVISIONAL, for your information (no answer needed unless you disagree):**
- The data check runs at start and when the 2-second poll sees a data file change. It is not tied to an upload yet (the upload slices are not built).
- A named default recipe that fails its structure check falls through to the first available one when the selector is visible (as ADR-094 already did).
- The user can go back to the empty choice "Choose a data analysis recipe".
- All the words on screen are provisional.

(Section 1 holds three open questions: Q-036, Q-037 and Q-038; the rest are answered, see the list at the top.)

---

## 2. HOME

### Q-007. Where the form that builds a filter condition lives (step bar)
- **What.** The step bar (above the preview title) holds "Try", the places, the mark, the reason and "Add to audit pipeline". The form that builds the condition (column, operator, value, "+ Add") could not be moved into it: it stays in the Filters panel on the left. Moving it at each mode switch made the browser report duplicate elements.
- **Why it matters.** D-0663 says the bar carries the condition. As built, you build the condition on the left and try it in the bar.
- **Options.**
  - a. Leave as built. Pro: works, tested. Con: two places for one step.
  - b. One form in the bar in BOTH modes; the Filters panel says one line. Pro: one place; cleanest. Con: changes Exploration (its form moves above the table).
  - c. A two-step mount at each mode switch. Pro: keeps both screens as they are. Con: about one more session, slower at the switch, risk for the typed value.
- **Recommendation.** a, use it in your manual test, then choose; b is cleanest if you accept the change in Exploration.
- **Waits for it.** Nothing builds on it; your manual test.

### Q-008. One plot id, how widely unique? Two versions of one recipe side by side
- **What.** A plot id is unique across the recipes of a deployment, enforced (D-0534). A saved recipe carries its date and old dated recipes stay beside the new one (D-0390, D-0393). Two versions of one recipe repeat every plot id, and the audit recipe of an export repeats its original's ids.
- **Why it matters.** The app-side check is on a parked branch because of this clash. The automatic test is stricter than your decision (unique across all recipe folders, not per deployment).
- **Options.**
  - a. Refuse: of two recipes with the same plot ids in one deployment the second is left out with a plain reason. Pro: D-0534 as written. Con: dated versions cannot sit side by side.
  - b. Versions of one recipe are exempt (same name before the date, or an audit recipe that names its original). Pro: D-0390 works. Con: a rule to define and test; first verify the app can hold two recipes with the same plot ids.
  - c. Decide it inside the open study of where recipes are saved (D-0394); until then a.
- **Recommendation.** c, and keep the stricter test. Reason: one decision for names, places and ids.
- **Waits for it.** Merge of the plot-id check into the app.

### Q-009. A duplicated id in the metadata doubles rows without a word
- **What.** The metadata is joined onto a data table with a left join. If the metadata holds the same id twice, every row of that id is doubled (measured: 3 rows became 5). The id checks look for missing ids only.
- **Why it matters.** It changes a result silently. The demo is safe (42 lines, 42 distinct ids). A person who uploads a corrected metadata file (D-0714 allows updates) may introduce it.
- **Options.**
  - a. A warning in the red id block and the id log: "the metadata holds N ids more than once"; nothing is blocked (follows D-0581). Pro: visible, never blocks. Con: the user must read it.
  - b. The data check refuses the recipe. Pro: no doubled rows. Con: blocks, against "nothing blocks".
  - c. Nothing in the app; the guide tells the recipe maker to use the join's own uniqueness option (not verified).
- **Recommendation.** a, for the metadata only (a data table may rightly hold many rows per id). Reason: it informs and the user decides.
- **Waits for it.** Not urgent for the demo; the metadata update (D-0714).
- **Changed 2026-11-28 (D-0747).** The new control for exact duplicate rows in input files catches a metadata row that repeats over all columns, but not the same id with different values; this question is about the second case and stays open.

### Q-010. Filters when you switch between T1 and T2 of a table that has no tier-2 steps
- **What.** D-0311 says exploration filters are cleared when the viewed tier changes. D-0506 (later) says the filter belongs to the table: the same table keeps its filter. With no tier-2 steps, T1 and T2 are the same table.
- **Why it matters.** Today they are cleared with a notice; your later words suggest keeping them.
- **Options.** a. Keep the filters (follows the later line). b. Clear as built (one rule for every change of the data choice).
- **Recommendation.** a. Reason: the later decision, and the tables are the same.
- **Waits for it.** A small fix.

### Q-011. A metadata table that no joined table uses at all
- **What.** Refused today only when the recipe has no data table, or when a joined table lists the metadata without joining it. Declared and never used: allowed, not decided (D-0637 says "NOT decided").
- **Options.** a. Refuse. b. Allow.
- **Recommendation.** a, by your own argument of D-0637 (no join, no reason to declare it). No shipped recipe does it.
- **Waits for it.** A recipe-check rule.

### Q-012. Comparisons on dates, times and durations in a filter
- **What.** "Greater", "smaller" and "between" are offered on numbers, dates, dates with time, times of day and durations; not on text, categories or true/false. For the four date and time kinds this was an agent's choice. A duration is typed as a number and one of eight units (weeks down to nanoseconds), also an agent's choice.
- **Options.** a. Keep as built. b. Offer comparisons on numbers only. c. Change the units list.
- **Recommendation.** a (a date without "before" and "after" is of little use); judge the duration units in your test.
- **Waits for it.** Your manual test.

### Q-013. The re-base before an audit export
- **What.** Two decided lines (D-0088): the export of an audit is refused until the user re-bases after the original changed, and a broken step blocks the export. Nothing builds it, and the place model (D-0662, D-0675) changes its shape.
- **Why it matters.** The trial already shows a step that cannot run, and the export already refuses when a step cannot be written.
- **Options.** a. Keep as decided and build it in the new flow. b. Replace it by the two checks that exist. c. Decide after the demo.
- **Recommendation.** c. Reason: with "other data = a new session" (D-0712) the original cannot change under an audit any more, so most of the case may be gone.
- **Waits for it.** The export of an audit.

### Q-014. The export when an audit step cannot be written as a recipe step
- **What.** The builder chose: the export refuses (nothing is exported) when an audit step cannot be written as a recipe step.
- **Options.** a. Refuse (as built). b. Leave that plot out and name it.
- **Recommendation.** a. Reason: a bundle that silently lacks a plot is not what the user validated.
- **Waits for it.** Nothing.

### Q-015. One ordered list of all steps of a table, still wanted?
- **What.** A list that shows the recipe steps and the audit steps of a table together, with the insertion point visible and counts per table, was asked for before the lineage panel and "My adjustments" existed.
- **Options.** a. Still wanted: build it. b. The lineage panel and the list of adjustments cover it.
- **Recommendation.** Ask after you have used the new flow (not before).
- **Waits for it.** Nothing.

### Q-016. A column drop is tried and added only at a plot's Result data (T3)
- **What.** A column drop works like a condition but only at a plot's Result data (T3), as before. A row of the limits page says so.
- **Options.** a. T3 only for now. b. Every place at once (needs the walk of a dropped column through later joins, D-0358, D-0371, D-0449).
- **Recommendation.** a for the demo; b after it. Reason: b carries the risk of a wrong table.
- **Waits for it.** After the demo.

### Q-017. Choices of the new Audit flow built on a recommendation: judge them on screen
These were built PROVISIONAL and nothing waits for them; they are for your manual test. Answer by exception: say which you want changed.

| # | What | Built as |
|---|---|---|
| a | Leaving Audit mode: does Exploration follow the last plot shown in Audit? | keeps its own tab |
| b | Several places chosen: which is shown? | the first clicked; the title says "N other places chosen, not shown" |
| c | Table A shown, condition built, B chosen but not shown, then Try | refused with "Show your selection first" |
| d | Label of the button that shows the selection | "Show selection" |
| e | The three state words ("Original (as read)", "Audited: your applied steps", "TRIAL: ... Not applied, not saved, not exported.") | as proposed |
| f | The right panel while a TABLE is shown | steps written at that table or above it |
| g | While a table is shown the plot area holds a note, no plot is open | as built |
| h | Words of the plot area ("Plot shown: ...", "Table shown", "To see a figure, ...") | as built |
| i | Headings above the map of the lineage | "Original tables / Level N" with a hover text |
| j | Words for rows with no value in a filter | "rows with no year record are removed" |
| k | A whole decimal for a decimal column | shown "2024" (display only) |
| l | A short tag for what a joined table is made of ("= A + B + meta") | not built |
| m | On a change of recipe, steps are set aside for their own recipe and come back with a notice | set aside |
| n | "User verified": the time written | the moment you ticked |
| o | A new Try of the same condition at the same places | ticks reset |
| p | A reason typed when a trial ends without Add | kept as a draft until an Add |
| q | Showing another item while a trial exists | does not clear the condition; cleared when the trial ends |
| r | A step that removes no row | says so plainly; not shown as a trial |
| s | "Try" disabled with one sentence instead of hidden | as built |
| t | The switch "Condition on rows / Drop columns" | plain switch |
| u | Removing an applied step needs no reason and saves the session | as built |

- **Recommendation.** Keep all as built unless your test shows a problem. Reason: each is small and reversible.
- **Waits for it.** Your manual test (DEMO_SEQUENCE step 6).

### Q-018. Small points of the lineage walk and the trial panel that are still alive
From the lineage question list. The old audit dialog (and with it the ticks, the line per table and its questions) was replaced by the place model (D-0675), so only the points that still apply to the trial are kept. Each is a one-line answer.

| # | Question | Recommendation |
|---|---|---|
| a | Is a source table's line its tier 1 (own steps) or the source file? | its tier 1 |
| b | A join has no tier 2 steps and the user picks T2: may a step create its tier 2? | yes, written in its tier 2 (an empty tier is the same table, D-0346) |
| c | After unpivot, are the created names read, or grey? | grey with a reason (D-0449) |
| d | A drop of a join key: grey with the reason, or not offered? | grey with the reason (the refusal is already by place, D-0358) |
| e | In a full join with keys of different names, is the other table's key offered for "remove from all"? | yes |
| f | Is a 32-bit and a 64-bit whole number "another type"? | no, same kind; say it only when the kind differs |
| g | When the no-value count is 0 with `null_values: []`, is the user told that empty text is not missing? | yes, one line |
| h | A step that removes every row of a table: warn, block, or show the count only? | warn in the trial, never block (D-0501: zero is the signal of a wrong place) |
| i | The same step added a second time | accepted, the trial shows 0 rows removed |
| j | A value computed earlier in the tier (z-score, mean, rank) still includes removed rows: must the line say so? | yes, one sentence |
| k | A removal after `head`, `sample` or `unique` does not bring other rows in: must the user be told? | yes, one sentence |
| l | Does "picture changed" count rows the plot drops for missing values or by its own filter? | no, only rows the step changed |
| m | Order of lines: data flow only, or the place she looks at first? | data flow, the chosen place marked |

- **Waits for it.** Nothing builds on it; each is a sentence in the trial panel.

### Q-019. The audit log and the old session files: names to confirm
- **What.** The one flat list of audit steps is called `audit_pipeline` in the state and the session file (`audit_steps` is already a recipe key, so it would be confused). The export and session file names `t3_steps.yaml` and `t3_<time>.json` still say "t3" though they hold steps of every tier. The notes "removed" in the rule files expire at "Phase 40" (the builder's guess).
- **Options.** a. Keep all as built; rename the "t3" files with the audit log build. b. Rename now.
- **Recommendation.** a. For the expiry, give a date or say "Phase 40" is fine.
- **Waits for it.** The audit log build (D-0679).

### Q-034. A data file changed by hand: where is it written down?
- **What.** Slice S4 (the records of a session's data; built on a branch, not merged) tells you once, when you open a recipe whose data file differs from what an earlier session of the same recipe recorded, that the file was changed by hand. The data is opened as another session, and the earlier session's steps are not applied. The event "found on disk" is written only in the new session.
- **Why it matters.** The earlier session must stay exactly as it was saved (blocks M722 and M727). Whoever reopens the earlier session does not see that its file was later replaced.
- **Options.**
  - a. Only in the new session, as built. Pro: the earlier session stays untouched. Con: reopening the earlier session shows no sign that its file was replaced.
  - b. Also in the earlier session. Pro: the earlier session tells its own story. Con: the earlier session is changed after it was saved; a test of S1 checks that it is not.
- **Recommendation.** a, because the earlier session must stay untouched. The session panel can still show that a later session exists on other data (slice S3).
- **Waits for it.** Nothing for the demo. S3 if you choose b.
- **Changed 2026-11-28 (D-0742, D-0744).** You decided that a change by hand is not the app's to guarantee (the integrity of the file system is the deployment's job; a changed file is uploaded again and makes a new session). The question stays only for the note "found on disk": which session carries it.

---

## 3. GALLERY

(The Gallery is down-prioritised, D-0580. Nothing here stops HOME or the demo.)

### Q-020. The taxonomy review: do the axes themselves change? (also decides map examples)
- **What.** A finished study proposes to merge the axes "family" and "what it shows" and to redefine "difficulty" and "sample size" (`.claude/tasks/tasks.md`, taxonomy review). It reconsiders two of your decisions as information (D-0398, D-0402). Map examples have no family either; decide that inside this question.
- **Options.** a. Read the study and decide the axes now (one sitting; after the demo). b. Keep the six axes, add Chart type; no reopening.
- **Recommendation.** a, after the demo. Reason: Q-021, the tag checks (D-0402, D-0403) and the filter meanings (D-0404) all follow from it.
- **Waits for it.** Q-021, the checks of three tags, the meanings on the filter terms.

### Q-021. Your table of "Chart type" words
- **What.** A new filter "Chart type" with several words per example, and the "geom" filter listing all drawing layers, is decided (D-0398). No build before your table of words (D-0399). A draft of about 24 words exists in `tmpAI/panel/gallery_study/Q2_CHART_TYPE_DRAFT.md`.
- **Options.** a. You correct the draft; the corrected draft is the table. b. You write your own table. c. Decide Q-020 first, then the words.
- **Recommendation.** c, then a. Reason: Q-020 may merge two axes; choosing words first risks doing it twice.
- **Waits for it.** The Chart type filter, the "geom" filter over all layers, the generated cheatsheet.

### Q-022. `beeswarm_sina`: was dropping its filter what you meant?
- **What.** The example is converted to the new form (D-0062). The conversion dropped the filter because it selected all 100 rows (the smallest value is 0.12). The content problem of the example is separate (D-0732).
- **Options.** a. Confirm dropping a filter that removes nothing. b. Put it back as a visible tier-1 step documenting "only positive concentrations".
- **Recommendation.** a. Reason: a step that does nothing teaches nothing.
- **Waits for it.** Nothing.

### Q-023. Where the list of left-out examples is shown
- **What.** Under the filters: "N example(s) not shown, failed the check" with the reasons. The place was the builder's choice. Today no example is left out, so you will not see it unless one is broken on purpose.
- **Options.** a. Keep. b. Move to a line under the taxonomy explorer.
- **Recommendation.** a. Reason: it is where a user looks for an example she does not find.
- **Waits for it.** Nothing.

### Q-024. A Gallery folder that cannot be written
- **What.** A failing example is removed from the list in memory and the notice says the folder is read-only. Not verified: whether the index file on disk is rewritten.
- **Options.** a. Leave out (as built). b. Keep listed with a warning.
- **Recommendation.** a; what is listed must draw. If you agree, an agent verifies the index-file point and adds a test.
- **Waits for it.** Nothing.

### Q-025. The Gallery library does not declare plotnine in its package file
- **What.** `libs/viz_gallery` reads plotnine without declaring it in its own `pyproject.toml`. Packaging files are yours to write by hand (your learning plan).
- **Options.** a. You write the line. b. A builder writes it and you review.
- **Recommendation.** a (it is one line and part of your packaging practice).
- **Waits for it.** A clean install of the Gallery library.

---

## 4. BLUEPRINT

(Blueprint is on hold except where the big recipe change forces it, D-0271.)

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

@eve:
