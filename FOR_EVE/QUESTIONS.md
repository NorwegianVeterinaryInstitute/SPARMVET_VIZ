# Questions for Eve (one list, pin this file)

Owner: the coordinator. Last refreshed: 2026-11-28 (first fill, from the older lists).

**Upkeep rule.** A scribe updates this file after every dispatch, report and merge. Every agent adds a question here the moment it finds one that only Eve can decide, and removes it when she answers; the answer goes to the ledger (`.claude/knowledge/decision_ledger.md`), never stays only here. A question the ledger already answers is not listed.

How a question is written: what it is, why it matters, the options with pros and cons, the coordinator's recommendation (a recommendation, not a decision), and what waits for the answer. Until you answer, the build goes on with the recommendation and marks it PROVISIONAL.

## Order
1. Blocks a task that is running or next (answer first)
2. HOME
3. GALLERY
4. BLUEPRINT
5. TEST_LAB
6. Session management workspace (planned)
7. Tests and housekeeping (not a user space)

Counts: group 1 = 7 (Q-001 to Q-006, Q-033), HOME = 14 (Q-007 to Q-019, Q-034), GALLERY = 6 (Q-020 to Q-025), BLUEPRINT = 2, TEST_LAB = 1, sessions = 1, tests and housekeeping = 2. Total 33.

---

## 1. Blocks current or next tasks (the demo path: DEMO_SEQUENCE.md)

### Q-001. A session folder copied or renamed by hand
- **What.** The session register (slice S1, branch `task/register-s1`) records an id inside `session.json`. If you copy or rename the folder by hand, the id inside no longer equals the folder name.
- **Why it matters.** You decided that a hand-copied folder is allowed (D-0729). The app must then do something sensible, and the next slices (S2 app root, S5 store) build on it.
- **Options.**
  - a. Refuse (built, PROVISIONAL): the session shows as a red card "copied or renamed by hand ... cannot be opened", with a Delete button; the original folder stays normal. Pro: nothing is guessed, no two folders can claim one id. Con: a renamed folder is lost to the app until you rename it back.
  - b. Adopt the folder name as the id. Pro: a renamed folder simply works. Con: a copied folder then has two sessions with the same content; the app must choose which is "the" session for the same recipe and data (D-0723 says one register).
- **Recommendation.** a, because a copy would otherwise make two registers for one recipe and data, against D-0723. Reason: refusing loses nothing (the original is intact).
- **Waits for it.** Merge of S1; the wording of the card is PROVISIONAL.

### Q-002. "Keep both" when importing a session zip that equals a stored session
- **What.** Importing a session zip with the same recipe and the same main data as a stored session, with "keep both", makes a second register for the same recipe and data.
- **Why it matters.** D-0723 says the same recipe and the same main data reopen the SAME register. With two, the next load raises "duplicate sessions": audit steps cannot be saved until one is deleted. Not changed in S1.
- **Options.**
  - a. Refuse "keep both" when recipe and main data are equal; the user chooses replace or cancel. Pro: follows D-0723, no duplicate state. Con: one less option for the user.
  - b. Accept duplicates and let the user pick the open one. Pro: nothing refused. Con: against D-0723; two sessions that look the same.
  - c. Keep as built (duplicates, a plain line says which one to delete). Pro: no work. Con: steps cannot be saved until the user acts.
- **Recommendation.** a. Reason: it is the only option that keeps the one-register rule.
- **Waits for it.** Merge of S1 (the builder lists it as open) and slice S8 (upload of other main data).

### Q-003. Is the hash of a stored file checked every time it is read?
- **What.** The review session proposed that the hash of a stored data file is verified at every read. It is recorded PROVISIONAL (D-0730): it is the agent's proposal, you did not object, and it is not decided until you confirm.
- **Why it matters.** The store (S4, S5) copies uploaded files by hash. If a file in the store is changed by hand (D-0729 allows deleting; nothing stops editing), a session would silently use other data.
- **Options.**
  - a. Verify at every read. Pro: a changed file is always caught and named. Con: a hash of a big file at every read costs time.
  - b. Verify at upload and at Restore only. Pro: cheap. Con: a change between is missed during a running session.
  - c. Never verify. Pro: simplest. Con: a silent change of data under an audit; against "nothing changes a result silently".
- **Recommendation.** a, with the hash read from the store index first and the file hashed only when its size or date differs. Reason: protects the audit without a full hash each time.
- **Waits for it.** Slices S4 and S5 (keep and bring back the data; the store).

### Q-004. Is a table that is empty on purpose ever valid?
- **What.** A data file that reads as zero rows (header only). Should the app refuse it, or only warn?
- **Why it matters.** The split of the checks (D2, "the data check at upload", D-0698) must say what happens to such a file. A table with zero rows empties every table joined with an inner join and shows nothing, with no word.
- **Options.**
  - a. Never valid: refuse at upload and at start, with the file named. Pro: no silent empty plot. Con: a legitimate "no hit" result file (for example no resistance genes) cannot be loaded.
  - b. Valid: accept, warn in plain words ("this table has no rows"). Pro: real "no result" files work. Con: the user must read the warning.
- **Recommendation.** b, with the warning also in the id log, because "no hit" is a real scientific result; refusing would force people to fake a row. Reason: the software informs and the user decides.
- **Waits for it.** Slice D2 (data check at upload); the guardrail gap page `.claude/design/home_guardrail_gaps.md`.

### Q-005. Do the two upload refusals stay, now that the app keeps its own copy of uploaded data?
- **What.** Data Import today refuses (1) a deployment whose data is delivered by a pipeline (`data_lookup: by_dataset_id`), and (2) a recipe imported from a bundle. Both were chosen by agents, not by you. They were made because the old upload overwrote the recipe's data file in place with no copy.
- **Why it matters.** You decided since: the app copies an uploaded file into its own subfolder with an index (D-0720), records name, date and hash (D-0699), never changes the user's own files (D-0720, D-0729). With that the reason for both refusals may be gone. S4 and S8 build the upload.
- **Options.**
  - a. Keep both refusals. Pro: no change; pipeline-delivered data cannot be replaced from the screen. Con: a bundle recipe could never take other data, although "another dataset = a new session" (D-0712) now covers it.
  - b. Lift both: the upload goes into the app's own copy, so no original is touched. Pro: consistent with D-0712 and D-0720. Con: a deployment that wants "no upload at all" must say so in its configuration (upload is already off unless the deployment declares a receiving place, D-0440).
  - c. Keep the first, lift the second. Pro: a pipeline deployment stays read-only. Con: two rules.
- **Recommendation.** c; the first follows D-0440 (upload is off without a declared place), the second is no longer needed.
- **Waits for it.** S4 and S8.

### Q-006. The demo recipe has exact duplicate rows in four tables
- **What.** In the demo recipe: 14 rows in `ST22_Anchor` (ResFinder gene hits listed twice for one sample), 256 in `QA_fanout_exhibit`, 2 in `QA_AMR_per_sample`, 4 in `Plasmid_Profile_Joint`. The plot `virulence_bar` counts the 14. Task ST22-DUPLICATE-ROWS-1; no decision exists.
- **Why it matters.** It changes a plotted number in the demo, and the walk of your demo case (step 5) will show it.
- **Options.**
  - a. Remove them in the ResFinder wrangling (a visible step; changes the recipe). Pro: the plot is right and the step shows why. Con: it is your recipe's science; the duplicates may be real (two hits).
  - b. Keep them and say so in the plot description. Pro: no data change. Con: the figure still counts twice.
  - c. Leave as is. Pro: nothing to do. Con: a silent wrong count.
- **Recommendation.** a for `ST22_Anchor` only if you confirm the two hits are the same hit; otherwise b. The other three tables are test tables ("QA_"): leave them. Reason: only you know whether a repeated gene hit is real.
- **Waits for it.** The walk of the demo case (DEMO_SEQUENCE step 5).

### Q-033. Where do the logs go when a deployment sets `locations.logs`?
- **What.** The deployment key `locations.logs` (decided, D-0685: the place for the audit log and the id logs; required for a shared deployment) is not built. Slice S2 now puts the id logs always in `SPARMVET-VIZ_APP/id_logs`. A location key is a free path the deployment writes, so it cannot simply be a place under the app folder.
- **Why it matters.** Where the logs sit decides whether one shared place collects every user's logs (D-0685), or whether each user's logs stay in the app folder.
- **Options.**
  - a. `logs` is the deployment's own path: when it is set, the id logs and the audit log go there, outside the app folder; when it is not set they stay in `SPARMVET-VIZ_APP/id_logs`. Pro: a shared deployment can collect every user's logs in one place, as D-0685 wants; a single user changes nothing. Con: two places to look.
  - b. Drop the key and keep every log in the app folder. Pro: one place. Con: reopens D-0685; a shared deployment loses its central place.
- **Recommendation.** a, because it keeps D-0685 as decided and changes nothing for a single user.
- **Waits for it.** The audit log job; not the demo.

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
