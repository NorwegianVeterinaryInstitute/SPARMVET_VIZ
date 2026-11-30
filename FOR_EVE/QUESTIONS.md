# Questions for Eve (one list, pin this file)

Owner: the coordinator. Last refreshed: 2026-11-29 late, clarifications (coordinator: Q-017, Q-018 and Q-042 clarified; Q-044 added; D-0836 deferred and recorded); 2026-11-29 late (coordinator's agent: Eve's answers of the evening processed, D-0802 to D-0835; clarify list `tmpAI/reports/questions_to_clarify_2026-11-29.md`); 2026-11-29 evening (scribe: Q-043 closed; layout B recorded, D-0801); 2026-11-29 (scribe, seventh batch: Q-007 answered (D-0790); Q-043 decided in part (D-0787 to D-0789), c and d with the review session (channel M744); scribe, sixth batch: Q-019 study block added and Q-043 point d added; scribe, fifth batch: Q-014 answered and removed (D-0784); Q-043 added to section 1; Q-007 mechanic D-0782 and D-0783, point c open; Q-019 D-0785; Q-034 parked D-0786; scribe, fourth batch: Q-007 replaced by the study's mechanic (draft in tmpAI/panel/audit_entry_redesign/Q-007_draft.md); Q-014 answered; scribe, third batch: Q-015 and Q-016 answered (D-0778 to D-0781), Q-007 and Q-014 updated; scribe: Q-007 rewritten (reason box and Add button: options a, b, c); Q-041 answered, D-0776 and D-0777; Q-013 obsolete; Q-014 and Q-015 rewritten; Q-007 and Q-039 noted; Q-042 added; Q-009 answered, D-0775; Q-041 added to section 1; Q-008, Q-010, Q-011 and Q-012 answered, D-0771 to D-0774; her section-1 line recorded as D-0770; Q-007 corrected, Q-009 directed, Q-013 and Q-014 adapted to the current design; earlier: Q-038 answered, D-0766 to D-0769; Q-007 and Q-008 updated with her proposal and input; Q-036 and Q-037 answered; Q-038 rewritten to its open points; Q-040 added); 2026-11-28 evening (Q-038 added, D1 + D2 split of the data checks; Q-036 rewritten with the cause found; Q-037 added; Q-035 answered, D-0749; her answers of Q-001 to Q-006 and Q-033 recorded in the ledger; Q-036 added; the logs row of Q-029 updated to D-0748).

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

Counts (2026-11-29, after the clarifications): group 1 = 0, HOME = 4 (Q-017 o, p, q, s, t; Q-018 a, c, d, e, f, g, h, m; Q-042 b, c, d; Q-044), GALLERY = 0, BLUEPRINT = 2, TEST_LAB = 1, sessions = 1, tests and housekeeping = 4 (Q-030, Q-031, Q-039, Q-040). Total 12 open. Deferred after the demo: see the section at the end.

---

## 1. Blocks current or next tasks (the demo path: DEMO_SEQUENCE.md)

(none open: 2026-11-29)
@eve : Question : IN the UI :  I am looking at home exploration - would it be possible to show the panel "Table to view:" after the plot panel, above "Data Preview" - That would make the user work flow - if possible and not too much work - to do before the demo.


@eve: Question: IN the UI : I am looking in audit mode - whole recipe - I select several places - then there is many button that say Show (as many as places selected) and there is one "Show selection" button - we cannot show many tables - Those show only show on the map - and they are not clear - something is not build logically - I think we have old mechanism still not cleaned - it might be also that the build is not finished yet. 

@eve : Question : on the lineage map - Tiers and named Level - Can we have T1, T2, T3 instead of Level 1, Level 2, Level 3. - can be after demo if time limited

@eve : please add for after demo : can we also have a place that is not selectable yet for plots (in term we will have plots as a place likely so we can adjust plots) . Can we also have a little legend in "Path of the data" what is circle vs what is scare and that is green vs greyed and blue ? Needs to be placed judiciously. If much work after demo. 

@eve: Conditions on rows are filters - so the Try should go with the filter - The drop column is when we drop a column . and the try should be on the data table and send to audit as previously - might not be build yet (This would remove some lines from "Step: to Try button in the central panel") and be clearer. With the add reason on the right panel - I just think its because its not yet build. 

@eve: after demo: UI map lineage - improve selection on off and show of the lineage map - a bit clunkin 


@eve : after demo : Plan Engine specificity refactoring & efficiency + gallery : choice engine. 
@eve : after demo : Plan Bluepring - ensuring engine specificity - block adding element  and accordeon right panel ? - need study

@eve : after demo - work on improvement of visuals automatic (axes and labels on axes) 

@eve : button exploration/ audit - center vertically in the banner - text centred eg. audit is aligned right

---

## 2. HOME

 
 **Answered 2026-11-29: Q-013 obsolete, no answer needed** (other data is a new session, D-0712; every audit step is written in the audit recipe at its place, D-0662; the original recipe never changes under an audit).

### Q-017. Choices of the new Audit flow built on a recommendation: judge them on screen
These were built PROVISIONAL and nothing waits for them; they are for your manual test. Answer by exception: say which you want changed.

| # | What | Built as |
|---|---|---|
| o | A new Try of the same condition at the same places | ticks reset | @eve meaning ? already applied ? or not can try several times...
| p | A reason typed when a trial ends without Add | kept as a draft until an Add | @eve - if possible otherwise drop. But why would a trial end without apply ? 
| q | Showing another item while a trial exists | does not clear the condition; cleared when the trial ends | @eve : another condition must be choosen but that ends the trial that is not applied.  @eve : we need to think the logical order here. Ask again if unsure 
| s | "Try" disabled with one sentence instead of hidden | as built | @eve : when is try diseabled ? 
| t | The switch "Condition on rows / Drop columns" | plain switch | @eve : the drop columns is down in the table - trial and send to audit button (similar to what we had before) - the filters is also very similar to what is was before - comme back to be if unsure, 

- **To clarify (coordinator, 2026-11-29):** o: can a trial of the same condition at the same places be repeated, and does a repeat change anything (agent: scout, `audit_try.py`). p: the ways a trial ends after a reason was typed (scout, `audit_try.end_cause`). q: the order of "another item shown" and "another condition" (panel-user, two options). s: the list of the cases that disable Try (scout, `step_bar.py`). t: this asks back to the drop and button placement of before, which conflicts with the step bar chosen on 2026-11-26 (M703, D-0672); Eve to decide whether that choice is reversed. The list is in `tmpAI/reports/questions_to_clarify_2026-11-29.md`.

- **Clarified (2026-11-29), Q-017 o:** A Try can be repeated as often as you like, and a Try applies nothing. Each Try is a fresh test with its own marks and reason, so an older Try's marks never carry over. **Proposed:** keep it, and show one sentence on screen: "Each Try is a fresh test. Nothing is applied until you press Add."
@eve: for me a try as its not applied should not be recorded. But a sentence of the screen "Try is a test. To apply press Add"

- **Clarified (2026-11-29), Q-017 p:** A trial ends without Add when you leave Audit mode, open another recipe, the data changes, a session is restored, a step is applied or removed, or the places or the condition change. Most often it is your own action after you typed the reason. **Proposed:** drop the typed reason with the trial (simpler, as you wrote), or keep the draft until the next Add? Recommendation: drop it.
@eve : you do not need reason to try : drop - you only need reason to Add/Apply. 

- **Clarified (2026-11-29), Q-017 q:** Today showing another item keeps the condition, and the trial ends only when the condition or the places change. **Proposed:** which do you want? A: keep this (recommended: showing another item loses no work). B: showing another item ends the trial and says so. Your remark asks for the order: a new condition ends the trial, which was not applied anyway.
@eve : ok we can try A - ensure it does not affect work eg. choosing another condition or place change. 

- **Clarified (2026-11-29), Q-017 s:** Try is disabled, with one sentence, in three cases: no condition row is staged ("Add a condition row first"); drop mode while the item shown is not the Result data (T3) of a plot; drop mode while no column is deselected. **Proposed:** keep it. Tell me which case is unclear, or whether Try should be hidden instead of disabled.
@eve : ok keep. (Will see at usage if need to be changed)

- **Clarified (2026-11-29), Q-017 t. Conflict with a decision:** on 2026-11-26 you chose one step bar with the switch "Condition on rows / Drop columns" (D-0663, D-0672). Your new words describe the drop inside the table, with its own trial and send button, as before. That is a second way to create a step. **Proposed:** keep the bar (no extra time, low risk), unless you reverse your 2026-11-26 choice. Your answer: keep the bar, or reverse it?
- **Recommendation.** Keep all as built unless your test shows a problem. Reason: each is small and reversible.
- **Waits for it.** Your manual test (DEMO_SEQUENCE step 6).
@eve : wait for manual test - we might keep until after demo


### Q-018. Small points of the lineage walk and the trial panel that are still alive
From the lineage question list. The old audit dialog (and with it the ticks, the line per table and its questions) was replaced by the place model (D-0675), so only the points that still apply to the trial are kept. Each is a one-line answer.

| # | Question | Recommendation |
|---|---|---|
| a | Is a source table's line its tier 1 (own steps) or the source file? | its tier 1 | @eve : I think source file is the source file - we can only modify from T1 but we should be able to inspect the source file no ? 
| c | After unpivot, are the created names read, or grey? | grey with a reason (D-0449) | @eve: more information required - what was the encoding reason we said ? We had decisions on that already - find session chat - was grey refused and red warning ? 
| d | A drop of a join key: grey with the reason, or not offered? | grey with the reason (the refusal is already by place, D-0358) | @eve: see above if still not clear comme back with this questions
| e | In a full join with keys of different names, is the other table's key offered for "remove from all"? | yes | @eve : then we need to have the names of the columns it joint by no ? I am not sure I understand the case. 
| f | Is a 32-bit and a 64-bit whole number "another type"? | no, same kind; say it only when the kind differs | @eve follow how polars do I think its a different type - verify 
| g | When the no-value count is 0 with `null_values: []`, is the user told that empty text is not missing? | yes, one line | @eve - yes - but needs to be clearer - suggestions ? 
| h | A step that removes every row of a table: warn, block, or show the count only? | warn in the trial, never block (D-0501: zero is the signal of a wrong place) | @eve : zero could also be the signal of nothing detected - which is a true result
| m | Order of lines: data flow only, or the place she looks at first? | data flow, the chosen place marked | @eve : unsure what you mean - but the chosen place marked - in the audit ... on exploration ... I think we had solved that no ?

- **To clarify (coordinator, 2026-11-29):** a: is the source file inspectable, and may steps be written only at T1 (lineage code check, then a yes/no to her). c: the reason for "grey" after an unpivot, from the ledger and the session notes (scout, D-0449). d: waits for c. e: a worked example of a full join with two key names (panel-user). f: whether Polars treats Int32 and Int64 as another type (a run, builder or scout). g: a clearer line for the empty-text case, two or three suggestions (panel-user). h: when zero removed rows is a true result (panel-scientist). m: the solved point on marking the chosen place (scout, ledger). The list is in `tmpAI/reports/questions_to_clarify_2026-11-29.md`.

- **Clarified (2026-11-29), Q-018 a:** The source file is never a place and no screen opens it. A source table's line is its tier 1. **Proposed:** keep the line as tier 1. Question: should the source file be shown or openable from the lineage (yes or no)?
@eve : we should be able to see the source place table but not to modify it. so yes source table openable from the lineage - but not possible to add steps here. This should be clearly stated. 


- **Clarified (2026-11-29), Q-018 c:** No decision says whether names created by an unpivot are grey or plain. What is decided: a drop after an unpivot is allowed with a warning (D-0449); the warning is not built yet. The earlier recommendation (grey) cited D-0449, which does not decide the colour. **Proposed:** plain names, with the warning on the drop. Question: plain, or grey with a reason?
@eve : what I mean is what the color codes means - there is no legend and I do not remember. Then I can decide. 

- **Clarified (2026-11-29), Q-018 d:** A join key can be dropped only where no later step needs it (D-0358, built). **Proposed:** where a later step needs the key, show the choice grey with the reason (recommended), or do not offer it? Your answer to Q-018 c decides this too.
@eve : show reaspm. Note other steps can still be added so we cannot block audid steps to be added ... user responsible of its choices - can still remove the drop so ok. 


- **Clarified (2026-11-29), Q-018 e. Conflict with a decision:** the recorded "yes" conflicts with D-0452. Full joins are not followed by the lineage walk yet; the other table's key shows a red warning "cannot yet follow". Example: table A has `sample_id`, table B has `sample_id_B`, the full join uses left_on `sample_id` and right_on `sample_id_B`. **Proposed:** is B's key offered for "remove from all", or shown in red as not followed (D-0452)? Recommendation: red, until the walk follows full joins.
@eve : ok - until we manage to follow full joins. - add to find solutions after demo. 

- **Clarified (2026-11-29), Q-018 f:** Polars treats Int32 and Int64 as different types. The app treats every whole number as one kind and says "another type" only when the kind differs. **Proposed:** keep one kind for whole numbers (recommended); the builder checks this with a run before the change is final. Your answer: is one kind right?
@eve : treat as polars - our decision. Suggest review of the recipe to change to whole number (integer) if whole number detected - would that work ? Remember - we do not make decisions for the data preparation for the user but we can inform. 

- **Clarified (2026-11-29), Q-018 g:** In this recipe no text counts as missing (`null_values: []`), so empty text is kept as text. You asked for a clearer line. **Proposed:** choose one: (1) "Empty text is not counted as missing: this recipe lists no missing-value text." (2) "0 missing. Cells that are empty text are kept as text, not as missing." (3) "0 missing, because no text counts as missing in this recipe. Empty cells are still there as empty text." Recommendation: 3.
@eve can we make those those messages more generic : Empty <column> without missing. Treated as <xx> missing  ?

- **Clarified (2026-11-29), Q-018 h:** The app warns when a step removes every row, and never blocks it (D-0501). Zero can also be a true result: nothing matched. **Proposed:** choose one: (1) warn with both readings: "No row was removed here. Either nothing matched, or the step is at a wrong place." (recommended); (2) show the count only.
@eve : (1)

- **Clarified (2026-11-29), Q-018 m:** The exact decision is not found. The lines follow the data flow, and the chosen place is marked (M324, D-0675). **Proposed:** is this what you meant? If yes, nothing changes.
@eve : context ? unclear - explain more . eg use case

- **Waits for it.** Nothing builds on it; each is a sentence in the trial panel.

---

### Q-042. Four small choices left by the new recipe gate (D1 + D2)
Your decisions D-0765 to D-0768 are built. These four points follow from them.

- **b. A "Check again" button.** With no periodic check (D-0768), a file changed on disk, or a recipe saved in BLUEPRINT by another session, is seen only when you choose a recipe or change user space. Choosing the same recipe again does nothing. Add a "Check again" button? Recommendation: yes, small.
@eve : yes

- **c. The open recipe disappears after a BLUEPRINT save** (it no longer passes its structure check). HOME today moves to the first recipe that works, with a notice. Go to the empty choice instead, as for a named default (D-0767)? Recommendation: the empty choice.
@eve - Wait until blueprint - blueprint should not be able to mess up home work - so recipes to be working on should be different than recipes used in home. 

- **d. Plots that failed at opening.** Today: a toast, the Alerts log, and each plot's own error. Add a lasting line above the plots that lists them? Recommendation: yes.
@eve : use case ? do we have some ? I do not understand

- **To clarify (coordinator, 2026-11-29):** Eve: "Those questions might be outdated - review? And what is blueprint is not home ... I will need to understand more what you mean - its unclear - use cases?". Point a is answered (D-0827): keep the file-problem wording. b, c and d wait for use cases (panel-user) and a review against the Blueprint decisions (scout). The list is in `tmpAI/reports/questions_to_clarify_2026-11-29.md`.  

Answered (see the list "Answered" at the top): the contradiction of D-0581 and D-0775 (D-0828), and the CLAUDE.md line (D-0829).

- **Clarified (2026-11-29), Q-042 b:** Since D-0768 there is no periodic check. A changed file, or a recipe saved in BLUEPRINT by another session, is seen only when you choose a recipe or change user space; choosing the same recipe again does nothing. **Proposed:** add a "Check again" button? Recommendation: yes, a small button.
@eve : this is blueprint - which should not mess up the work of home - add that to a requirement for blueprint. then we deal with that when we build blueprint


- **Clarified (2026-11-29), Q-042 c:** After a BLUEPRINT save the open recipe may fail its structure check. HOME then moves to the first working recipe and shows a notice. **Proposed:** go to the empty choice instead, as for a broken named default (D-0767)? Recommendation: the empty choice.
@eve : again not our problem yet - blueprint is not really used - and we are working on home and gallery right now. 

- **Clarified (2026-11-29), Q-042 d:** A plot that fails at opening shows a toast that vanishes, an entry in the Alerts log, and the error inside the plot. **Proposed:** add a lasting line above the plots that lists the failed ones? Recommendation: yes. Your remark asked for use cases and a review against the BLUEPRINT decisions; that review is pending (D-0827 says b, c and d are not decided).
@eve : again not our problem yet - blueprint is not really used - and we are working on home and gallery right now. 

- **Waits for it.** Nothing; the build goes on with the recommendations (PROVISIONAL).

---

### Q-044. After a page reload, HOME shows the recipe's own data; an upload comes back only with Restore (PROVISIONAL)
- **What.** After an upload and a page reload, the uploaded data comes back only when you restore its session (built on branch `task/register-s5-store`, PROVISIONAL). Until then HOME shows the recipe's own data.

- **Why it matters.** For the demo: a user who reloads sees the recipe's own data, not the upload, until they press Restore.
- **Options.** a. Keep it: after a reload, the user presses Restore. b. HOME reopens the last session by itself after a reload (new work, after the demo, D-0800).
- **Recommendation.** a before the demo; b after the demo.
@eve : if time before the demo, but otherwise yes after. 

- **Waits for it.** Your answer. Source: `tmpAI/reports/register-s5_builder.md` point 7.

---

### Q-045. "No plot for this table": three readings of your decision D-0808
- **What.** You decided: in Audit mode a table that has plot data shows its plot; a table no plot is built from shows "No plot for this table" (D-0808). Today a table shown gives "No figure: <name> is a table, not the Result data (T3) of a plot.", then a list of the plots built from it (`app/modules/audit_shown.py:119`). Three points are not settled:
  1. A table that feeds several plots: (a) show the first plot in recipe order; (b) show a plot only when the table is that plot's own table (its target table); (c) keep the list of the plots built from it, as information. Recommendation: (b) together with (c).
  2. "Has plot data" means: (a) a plot is drawn directly from this table; (b) any table a plot is built from further down. Recommendation: (a).
  3. For a table with no plot, the list of plots under "No plot for this table" is removed. Recommendation: remove it.
- **Why it matters.** It is what the demo shows when you show a table in Audit mode.
- **Waits for it.** HOME-NO-PLOT-NOTE-1 (before the demo). Your words "No plot for this table" will be used exactly. Source: `tmpAI/reports/home-demo-small_builder.md`.

@eve : a table can be a result as well as a plot. A table data for a plot is a result in itself - the plot is only a nice way to show some data that is contained in a table...  1: b+c , 2: a 3: ok - But how can we see the table when there are no plots - I think that was the meaning of having an empty plot holder no ? 

---

### Q-046. Whole numbers in a decimal column: where else? (D-0812)
- **What.** Built (branch `task/home-demo-small`, not merged yet): in the Filters dialog, a decimal column whose values are all whole is shown as "2024", not "2024.0" (the value list and the line "The column runs from X to Y"). Stored and compared values are unchanged; the export files are unchanged.
- **Options.** a. Filters dialog only (as your decision's topic says). b. Also the data preview table and the band above it.
- **Recommendation.** a before the demo; b only if you see "2024.0" in the preview during your test.
- **Waits for it.** Nothing; the Filters part goes on.

@eve : answered in another question - this should be logic following of previous answer. 
---

## 3. GALLERY

(The Gallery is down-prioritised, D-0580. Nothing here stops HOME or the demo.) On 2026-11-29 every Gallery question was answered or deferred (see "Answered" and "Deferred by Eve"); the section is empty.


## 4. BLUEPRINT

(Blueprint is on hold except where the big recipe change forces it, D-0271.)

@eve : just make sure that blueprint is visible and load - but we wont use it to make any recipe until its properly design. 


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
