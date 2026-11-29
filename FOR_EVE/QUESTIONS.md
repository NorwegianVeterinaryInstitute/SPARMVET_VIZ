# Questions for Eve (one list, pin this file)

Owner: the coordinator. Last refreshed: 2026-11-29 (scribe, sixth batch: Q-019 study block added and Q-043 point d added; scribe, fifth batch: Q-014 answered and removed (D-0784); Q-043 added to section 1; Q-007 mechanic D-0782 and D-0783, point c open; Q-019 D-0785; Q-034 parked D-0786; scribe, fourth batch: Q-007 replaced by the study's mechanic (draft in tmpAI/panel/audit_entry_redesign/Q-007_draft.md); Q-014 answered; scribe, third batch: Q-015 and Q-016 answered (D-0778 to D-0781), Q-007 and Q-014 updated; scribe: Q-007 rewritten (reason box and Add button: options a, b, c); Q-041 answered, D-0776 and D-0777; Q-013 obsolete; Q-014 and Q-015 rewritten; Q-007 and Q-039 noted; Q-042 added; Q-009 answered, D-0775; Q-041 added to section 1; Q-008, Q-010, Q-011 and Q-012 answered, D-0771 to D-0774; her section-1 line recorded as D-0770; Q-007 corrected, Q-009 directed, Q-013 and Q-014 adapted to the current design; earlier: Q-038 answered, D-0766 to D-0769; Q-007 and Q-008 updated with her proposal and input; Q-036 and Q-037 answered; Q-038 rewritten to its open points; Q-040 added); 2026-11-28 evening (Q-038 added, D1 + D2 split of the data checks; Q-036 rewritten with the cause found; Q-037 added; Q-035 answered, D-0749; her answers of Q-001 to Q-006 and Q-033 recorded in the ledger; Q-036 added; the logs row of Q-029 updated to D-0748).

**Upkeep rule.** A scribe updates this file after every dispatch, report and merge. Every agent adds a question here the moment it finds one that only Eve can decide, and removes it when she answers; the answer goes to the ledger (`.claude/knowledge/decision_ledger.md`), never stays only here. A question the ledger already answers is not listed.

**When Eve is answering, no agent writes in this file.** Agents write here only after she says she is done ("process those"), and the coordinator tells her when the file is free again (2026-11-29: a save of hers was refused because a scribe wrote at the same time).

How a question is written: what it is, why it matters, the options with pros and cons, the coordinator's recommendation (a recommendation, not a decision), and what waits for the answer. Until you answer, the build goes on with the recommendation and marks it PROVISIONAL.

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

## Order
1. Blocks a task that is running or next (answer first)
2. HOME
3. GALLERY
4. BLUEPRINT
5. TEST_LAB
6. Session management workspace (planned)
7. Tests and housekeeping (not a user space)

Counts: group 1 = 1 (Q-043), HOME = 6 (Q-007, Q-017 to Q-019, Q-034, Q-042), GALLERY = 6 (Q-020 to Q-025), BLUEPRINT = 2, TEST_LAB = 1, sessions = 1, tests and housekeeping = 4 (Q-030, Q-031, Q-039, Q-040). Total 21.

---

## 1. Blocks current or next tasks (the demo path: DEMO_SEQUENCE.md)

### Q-043. How the demo figures show a sample with no hit above the thresholds
- **What.** Your rule is built on branch `task/demo-best-hit` (b74eafd6, not merged; D-0757, D-0776, D-0777): the 12 samples with no ResFinder hit above identity 90 / overlap 80 are back in every count, with one line "no hit above threshold" (wording PROVISIONAL); the 4 samples absent from the file keep the app's line "Not Found". Multi-resistance is again counted over 38 samples (8 multi-resistant). Numbers: `.claude/worktrees/demo-best-hit/tmp/2026-11-29/demo_best_hit/before_after.md`.
- **Three things the figures now do that you should judge.**
  - a. `amr_heatmap` puts every empty gene under one tile "NOT DETECTED": the 12 "no hit above threshold" samples and the 4 "Not Found" samples share it, so the figure cannot tell "tested, nothing above threshold" from "not in the ResFinder file". Options: keep one tile; or two tiles ("no hit above threshold", "not in file"). Recommendation: two tiles.
  - b. The bar plots of recipe 2 count rows, so a "no hit above threshold" line adds one to the bar of its sample as if it were a hit. Options: count only detected hits (a not-detected sample shows 0); or keep counting rows. Recommendation: count only detected hits; a bar of hits must not count a line that says there is none.
  - c. Recipe 2's hit tables had no status column; the builder added one (`status`: Detected / no hit above threshold) to both hit tables and to the last select of both joins. Confirm. Recommendation: yes.
  - d. The anchor table (`ST22_Anchor`) joins ResFinder (k rows per sample) with VirulenceFinder (m rows per sample), so a sample has k x m rows, and `virulence_count` (`wrangling/ST22_Anchor_wrangling_tier2.yaml:7`) counts those rows, not virulence genes (sample 87128979: 14 where about 7 genes); the inner join on the APEC whitelist may drop samples without a word. Options: count distinct virulence genes per sample in the VirulenceFinder table before the join and join the count (one row per sample on that side); or keep the long join and count distinct genes; and say plainly which samples the whitelist drops. Recommendation: count distinct genes per sample before the join, and report the samples the whitelist drops. (GitHub issue #67 stays open until this is done.)
- **Waits for it.** The merge of the demo recipe change (it also closes the doubled rows of #67 except its "virulence count", which still counts rows: checked before closing).

---

## 2. HOME

### Q-007. Removing an audit step that is written at several places
- **Decided (ledger numbers).** The mechanic of the study, points a and b (D-0782, D-0783); only added steps are recorded.
- **Your question.** Can the user get a helper to remove a step written at several places; should it use the comment or an `audit_comment` field?
- **Proposal.** The helper uses the step id, not the comment. The app already writes an id on every audit step in the audit recipe, `audit_<8 hex>_<k>`: the 8 hex characters are the decision, `<k>` the place (DEC18, `libs/utils/src/utils/audit_copy.py`). So the app can always find the other places of a decision, also in an audit recipe read back from a file. In the right panel a step card says "This decision is also written at: T2 ResFinder, T3 AMR heatmap" with "Remove here" and "Remove at the other places too"; the second goes through the places one at a time (D-0780), each with its own "Remove" and the counter "removed at 1 of 3 places". The reason stays the step's `comment` (free text for the reader); no `audit_comment` field is needed. To be verified when built: that the id survives every writer (the audit recipe, the reproducibility recipe, the session file).
- **Answer needed.** Yes to the proposal, or the `audit_comment` field instead.



 
 **Answered 2026-11-29: Q-013 obsolete, no answer needed** (other data is a new session, D-0712; every audit step is written in the audit recipe at its place, D-0662; the original recipe never changes under an audit).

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

- **Study (2026-11-29).** Today: the session register and audit saves carry one format number (7) and any other is refused as a whole (D-0312); the export bundle carries no format number, only the app release (`effective_run.yaml`) and is not refused when old; recipes carry `spec_version: 1`, but format 1 was amended without raising the number (D-0236, D-0354, D-0469), so the number alone cannot tell an older recipe.
- **Options.**
  - a. One format number per kind of file; any other number is refused; the release note lists breaking changes. Simple; already decided for sessions. The user is not told why.
  - b. As a, plus each file records the app release and the recipe format (and the recipe's hash) as information, and a refusal names both ("saved by release X with recipe format Y; this app reads format Z"). Plainer and auditable. Note: a gate on the release itself would refuse every file, because the release label changes at each commit; the format number stays the gate.
  - c. A tool that converts old files (Galaxy, Jupyter, databases do this). Against D-0312 for sessions; it fits export bundles, which are records. Large effort.
  - d. Move old files to a dated archive folder instead of deleting. Keeps the work; a second store with no owner and no end.
- **Names.** Files are named after what they hold, not after the old tiers: `audit_steps.yaml` (was `t3_steps.yaml`), `audits/<id>/audit_<time>.json` (was `t3_<time>.json`); `session.json` stays. A rename raises the session format to 8; old names are refused, never read as well.
- **Clean-up now.** Old session files are deleted through the session panel (list first, report after, as D-0312 says); recipes, data and exports are kept.
- **Recommendation.** Now, in development: a, with the renames and format 8. Long term: b, plus a format number for export bundles, and c for bundles only (a new decision then).
- **Answer needed.** Yes to the recommendation, or other options.  

### Q-034. A data file changed by hand: where is it written down?
- **What.** Slice S4 (the records of a session's data; built on a branch, not merged) tells you once, when you open a recipe whose data file differs from what an earlier session of the same recipe recorded, that the file was changed by hand. The data is opened as another session, and the earlier session's steps are not applied. The event "found on disk" is written only in the new session.
- **Why it matters.** The earlier session must stay exactly as it was saved (blocks M722 and M727). Whoever reopens the earlier session does not see that its file was later replaced.
- **Options.**
  - a. Only in the new session, as built. Pro: the earlier session stays untouched. Con: reopening the earlier session shows no sign that its file was replaced.
  - b. Also in the earlier session. Pro: the earlier session tells its own story. Con: the earlier session is changed after it was saved; a test of S1 checks that it is not.
- **Recommendation.** a, because the earlier session must stay untouched. The session panel can still show that a later session exists on other data (slice S3).
- **Waits for it.** Nothing for the demo. S3 if you choose b.
- **Changed 2026-11-28 (D-0742, D-0744).** You decided that a change by hand is not the app's to guarantee (the integrity of the file system is the deployment's job; a changed file is uploaded again and makes a new session). The question stays only for the note "found on disk": which session carries it.

**2026-11-29.** Parked until the session behaviour is built and tested (D-0786). 
---

### Q-042. Four small choices left by the new recipe gate (D1 + D2)
Your decisions D-0765 to D-0768 are built. These four points follow from them.

- **a. A recipe bug reported as a file problem.** A step that cannot run (for example, selecting a column that does not exist) is reported today as a problem of the FILE, with "if the file is right, the recipe may need a change". The app cannot yet tell the two apart (D-0765; study RECIPE-PRODUCTION-TESTING-STUDY). Keep this wording until the study? Recommendation: yes.
- **b. A "Check again" button.** With no periodic check (D-0768), a file changed on disk, or a recipe saved in BLUEPRINT by another session, is seen only when you choose a recipe or change user space. Choosing the same recipe again does nothing. Add a "Check again" button? Recommendation: yes, small.
- **c. The open recipe disappears after a BLUEPRINT save** (it no longer passes its structure check). HOME today moves to the first recipe that works, with a notice. Go to the empty choice instead, as for a named default (D-0767)? Recommendation: the empty choice.
- **d. Plots that failed at opening.** Today: a toast, the Alerts log, and each plot's own error. Add a lasting line above the plots that lists them? Recommendation: yes.

Two smaller points:
- **Contradiction to confirm.** D-0581 says the id checks only warn and never block; D-0775 refuses a metadata file with duplicated ids. The coordinator reads D-0775 as an intended exception for duplicated ids only. Correct?
- **CLAUDE.md.** Add one line in its section 3 saying that `.claude/outdated/` is an archive, not current rules (D-0770)? Today this is said in the archive's README and in two rule pages; a CLAUDE.md line reaches every session. Recommendation: yes.

- **Waits for it.** Nothing; the build goes on with the recommendations (PROVISIONAL).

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

**2026-11-29.** The review found that D-0748 answers where the logs go. What remains is D-0685's rule that the app refuses to start without a logs setting; that rule is not built.

### Q-040. Limits of the test machine: confirm the rules
- **What.** The new page `.claude/workflows/eve-test-env.md` (2026-11-29) records the machine: 12 threads, 30 GiB of RAM but the 8 GiB swap almost full, and a load of about 3 at rest (VS Code and Brave). It proposes rules: three weights of task (light, medium, heavy); at most one heavy task at a time on the whole machine (full test suite, browser tests, a running app); start a heavy task only when the load is below 6 and memory is free; note the load when a browser test fails.
- **Why it matters.** Too many heavy checks at once probably caused the flaky browser tests.
- **Options.** a. Confirm the rules and thresholds as written. b. Change the numbers. c. Also tighten the written rule "load below 10" for the headless suite (rules_verification_testing.md section 8) to 6.
- **Recommendation.** a and c. Until you answer, the coordinator follows the page (PROVISIONAL).
- **Waits for it.** Nothing; the coordinator applies it now.

@eve:
