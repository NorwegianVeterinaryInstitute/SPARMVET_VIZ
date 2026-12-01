RETIRED 2026-11-28: every open question moved to FOR_EVE/QUESTIONS.md (ids Q-...); answered ones are in the ledger.

# HOME: questions for the owner, 2026-11-26

Written by the coordinator from a read-only survey of 2026-11-26 (code, rule files and ledger read up to D-0637; nothing run). It replaces the HOME lines of `QUESTIONS_for_the_owner_2026-11-25.md`. The Gallery questions are in `QUESTIONS_GALLERY_2026-11-26.md` (same folder). The recommendations are the coordinator's; the owner decides. "Ledger" is `.claude/knowledge/decision_ledger.md`; "contract" is `.claude/rules/ui_implementation_contract.md`.

## What changed since the list of 2026-11-25
The old list was written from records that were behind the code and the ledger. Checked again:
- **Dropped, already answered or done (4):** the upload over an existing data file (you decided it, D-0434; my old option "keep the old file" was wrong: you decided no copy); the empty recipe file (deleted); the three templates without data (they have example data now); the number of rows for the big-data warning (you decided 1,000,000, D-0363, and it is built).
- **Merged (3 into others):** the retest plot ids and "the audit recipe beside its original" are one question now (H5); "where a step at a table no plot reads is listed" is part of H6; the screen of "remove from all the data" is part of H2.
- **Changed (4):** the ticks of the dialog (H2), the audit log (H3), where uploaded data is saved (H4), the filters between T1 and T2 (H8).
- **New (4):** one flow or two for the lineage panel and the dialog (H1); the tables no plot reads as a whole (H6); a duplicated id in the metadata (H7); the upload of a recipe under an existing name (section B; no screen does it today).
- **Records that were wrong and that an agent corrects:** the opening of a recipe with its progress line is built; the check that an audit recipe holds only filters and drops is built where HOME writes a step; three ledger notes describe code that has since changed.

Result: 6 questions that stop a build, 5 that stop nothing, and a list of small points for your manual test.

## HOME today, for these questions
In Audit mode a panel "Path of the data" shows the lineage of the recipe: a list and a map of every table (after its tier 1, after its tier 2) and every plot. You choose a place there; the count line says how many tables and plots are built from it. An audit step is written at a place: tier 1 or tier 2 of a table, or tier 3 of a plot. Rule: at most one place on a path (D-0553). The metadata is not a place (D-0632). "Remove from all the data" exists as code with no screen.

---

## A. Questions that stop a build (in the order that unblocks most)

### H1. The lineage panel and "Send to Audit": one way to create a step, or two?  [BLOCKS BUILD] (new)
- **Today there are three ways in, one writer:**
  1. The Filters panel: build the condition, press "Send to Audit", a dialog asks where (`app/handlers/filter_and_audit_handlers.py:850-863`).
  2. The lineage panel: choose a place, press "Create an audit step here...". This only works when a condition is already staged in the Filters panel; it opens the same dialog with your place ticked (`filter_and_audit_handlers.py:843-848`).
  3. A small form under the lineage panel, only when the place chosen is one table that no plot reads (`app/modules/lineage_step.py:8-17`).
- **What this means for the user:** the condition is always built on the table of the open plot (way 1 and 2). The lineage chooses the place but cannot build the condition, except for the special form of way 3. Consequence, checked in the code by a reviewer: a column that exists early on the path and is gone in the plot's table cannot be filtered at its early place through way 1 or 2 (the filter form offers only the columns of the viewed table, `filter_and_audit_handlers.py:294-309`, `:395-415`).
- **The rules differ too:** the lineage lets you choose one place for each independent graph (or all first places of a graph); the server accepts more (any set where no place lies below another, for example two plots) (contract section 2, the lineage paragraph).
- **Options:**

| Option | For | Against |
|---|---|---|
| a. Keep as built: Filters panel builds the condition, the lineage or the dialog chooses the place | built and tested; fine for the demo | two screens for one decision; the special form stays a third way |
| b. Lineage first: choose the place in the lineage, then build the condition there, on the columns of that place; the Filters panel's "Send to Audit" becomes a shortcut that opens the same thing with the plot's place chosen | one flow; works for every place, also tables no plot reads; the user builds the condition on the table she changes | a rebuild of the dialog; after the demo |
| c. Dialog first: remove the lineage button; the lineage only shows | simplest screen | the lineage could no longer choose a place, which you decided it does (D-0627, D-0630) |
- **Recommendation:** a for the demo, b as the target. b also removes the need for H6's special form.
- **Unblocks:** the final dialog (H2), the form for tables no plot reads (H6).

### H2. Which places are ticked when the dialog opens?  [BLOCKS BUILD] (changed)
- **Decided lines that disagree, said first:** "every place the step can reach is ticked at opening" (D-0316, D-0359) against "at most one place on a path" (D-0553, later). With all ticked, two places of one path are ticked, and the confirm refuses that (`libs/utils/src/utils/recipe_graph.py:480-485`). Your later answer, "tick low, near the original table, so that by default it is propagated" (D-0508), fits D-0553. You had already said that your change of mind reopens D-0316 and that you lean to "the earliest place of each branch", with D-0316 standing until the review came back (D-0501); D-0508 is your answer after that review. No line yet says in so many words that D-0316 and D-0359 are replaced.
- **Today:** nothing is ticked unless you chose a place in the lineage; then that place is ticked. Without a lineage choice the dialog opens on "This plot only" (`filter_and_audit_handlers.py:1143-1181`). The lines show how many tables and plots are built from a place; they do not show how many rows the step removes there (not built; "rows removed here: N" is the review session's reading of D-0501, where your words ask to show the differences where the step is applied; see also D-0318).
- **Options (all respect D-0553):**

| Option | For | Against |
|---|---|---|
| a. Your D-0508: with no lineage choice, the earliest place of each branch where the column exists is ticked; a lineage choice always wins | the decision is applied to all the data by default: consistent results across plots | the default is the widest effect; a quick confirm changes every table and plot built from there |
| b. As built: nothing ticked, "This plot only" preselected | the narrowest default; nothing wide happens by accident | plots of the same data can then disagree unless the user thinks of it |
| c. Nothing ticked and nothing preselected: the user must choose before confirm is offered | no default to blame; the choice is always conscious | one more click every time |
- **Recommendation:** a, as you decided, with two conditions: (1) the line of each ticked place shows "rows removed here: N" before confirm (the review session's reading of D-0501, to build with it), because the widest default needs its effect in sight; (2) you say in one sentence that D-0316 and D-0359 are replaced. Still to settle inside a: your words were "low, near the original table"; the review session read it as "the first place of each branch". Confirm that reading.
- **Unblocks:** the final dialog; the screen of "remove from all the data" (today code only; without a list of ticks it writes at every place it reaches, which is not decided, `libs/utils/src/utils/remove_from_all.py:315-320`).

### H3. What does the audit log keep of a warning shown at a choice?  [BLOCKS BUILD] (changed)
- **Decided:** the log is written in the session (D-0315) and always travels with the export, with the warnings shown at each choice (D-0478). Not decided: what it holds of a warning. Your stated reasons: to show the user was warned and decided, and to review later what does not work and where.
- **Today:** no audit log is built. The warnings themselves are being reduced (D-0501, in the review session's reading: one line where a step cannot be written, "rows removed here: N" per table, one warning when N is 0); those are not built either, so the log waits for H2.
- **Options:**

| Option | For | Against |
|---|---|---|
| a. The sentence as shown | a person can read it later; meets both reasons | a later change of wording makes old and new logs differ |
| b. The facts as data (which warning, which place, N rows) plus the sentence | readable and countable; survives a change of wording | a little more to build |
| c. Only that a warning was shown | smallest | does not meet your second reason |
- **Recommendation:** b.
- **Unblocks:** the audit log in the session and the export, the audit record and its hash, the audit folder inside the session folder (D-0340).

### H4. Uploaded data: where it is saved, and picking a file from a declared place  [BLOCKS BUILD] (changed: narrower)
- **Decided since the study:** 12 of its 13 choices, among them: a data file is replaced only in the user's own writable place, after a plain confirmation, with no copy of the old file (D-0434; that the name of the uploaded file is recorded is the review session's report of the option you took). Your short answer "simple, A, B" (D-0439): A, the app reads the declared places and lets the user pick a file from a list; B, an upload goes into exactly one named read-write place, never a read place. Upload is off unless the deployment declares a receiving place (D-0440).
- **Today:** Data Import writes the file where the app reads it, replacing in place with no confirmation and no record (`app/modules/data_import_check.py:9-14`). Two refusals were chosen by agents, not by you: a deployment whose data is delivered by a pipeline, and a recipe imported from a bundle. FLAG: you said picking a file from a declared place already worked in HOME with one place (D-0440). A reviewer did not find it in the code: Data Import has an upload box and a table selector, nothing that lists the files of a place (`app/handlers/data_import_handlers.py:162`, `:219`). The only list of a place found is the recipe selector. Not verified by running the app.
- **Still open:**
  1. The wording of A and B in the ledger is the review session's, marked "to be confirmed": confirm it.
  2. A is then to build, not already there (see the flag): how the list looks and which places it lists.
  3. What does the app record of a file (name, date, hash)? (recommended: all three; the hash is what the cache key already uses.)
  4. Do the two agent-chosen refusals stand? (recommended: yes, both follow from D-0434: neither place is the user's own.)
- **Recommendation:** a short sitting on these four.
- **Unblocks:** the confirmation and the record of Data Import, and the deployment specification.

### H5. One plot id, how widely unique? And two versions of one recipe side by side  [BLOCKS BUILD] (merged, changed)
- **Decided:** a plot id is unique across the recipes of a deployment, enforced (D-0534). A saved recipe is named with its date and old dated recipes stay beside the new one (D-0390, D-0393).
- **These two disagree once the check runs:** two versions of one recipe in one folder repeat every plot id. The audit recipe of an export has the same plot ids as its original too, if someone puts it beside it.
- **Today:** inside one recipe a repeated id is refused. Across recipes the check exists but the app does not run it at start; it is on a parked branch. The automatic test is stricter than your decision: it wants ids unique across all recipe folders together, not per deployment (`app/tests/test_every_recipe_follows_the_spec.py:211-220`). The retest recipes were renamed to pass.
- **Options for the two versions:**

| Option | For | Against |
|---|---|---|
| a. Refuse: of two recipes with the same plot ids in one deployment, the second is left out with a plain reason, like any recipe that fails at start | simple; D-0534 as written | dated versions cannot sit side by side in one deployment |
| b. Versions of one recipe are exempt (same name before the date, or the audit recipe that names its original) | D-0390 works as you described it | a rule to define and test; to verify first that the app can hold two recipes with the same plot ids |
| c. Decide it inside the open study of where recipes are saved (D-0394); until then a | one decision for names, places and ids | later |
- **Recommendation:** c. And keep the stricter test (all folders): it costs nothing and catches a clash before a deployment is assembled.
- **Unblocks:** the merge of the parked check into the app.

### H6. Tables that no plot reads: one place to see them, step them, list and remove the step  [BLOCKS BUILD, after the demo] (new, merged)
- **Decided:** such a table is exported and must be viewable in the data preview (D-0457); it is a line of the audit dialog (D-0451); it can be chosen as a place (D-0627, D-0630). Not decided: how the user reaches it on the screen.
- **Today:** it is in the lineage and can be chosen there. A small form adds a filter step to ONE such table. The dialog never lists it, because the dialog starts from the open plot (`app/modules/audit_places.py:98-100`): D-0451 is not met there. Its step is listed on every plot's audit panel with a sentence that no figure changes, and removed there. The data preview cannot show the table. The form does not offer columns that hold a date and time, a time of day or a duration (it names them as left out); only the dialog has boxes for those.
- **Options:**

| Option | For | Against |
|---|---|---|
| a. Everything in the lineage panel: choose the table there, see its preview, add a step, see its steps, remove them | one place; follows H1 option b | a build after the demo |
| b. As built, plus the missing parts added one by one (several tables at once, the pickers, a preview entry) | small steps | the step stays listed on plots it does not change |
- **Recommendation:** a, together with H1 option b.
- **Unblocks:** D-0451 and D-0457 as decided.

---

## B. Decided, not built: no question, only a go and an order
- **Upload of a recipe under an existing name is refused; a saved recipe carries its date** (D-0390). Today no screen uploads a recipe. The only upload code would overwrite an existing file with no check (`app/handlers/ingestion_handlers.py:49-50`), but nothing reaches it: it is dead code, and a test says so (`app/tests/test_ingestion_handler_reachability.py:6-7`). Nobody can lose a file this way now. The rule waits for whichever recipe upload is built; the dead handler should be removed or rebuilt then, not reconnected as it is.
- **Data Import:** the confirmation and the record of the uploaded name (D-0434), after H4.
- **Where a recipe fails, with file and line** (D-0342). Not decided inside it: the form of the sentence.
- **The audit folder inside the session folder** (D-0340, D-0423); the audit log and record (after H3).
- **In the dialog:** "rows removed here: N" (D-0501) and "table changed / picture changed" per line (D-0318), with H2.
- **The plot-id check in the app** (D-0534), after H5.
- **The prefixed names of plot components** (D-0091, D-0210 to D-0218).
- **The check that an audit recipe holds only filters and column drops** (D-0322) is built where HOME writes a step; the same check on a recipe file is only run by tests today.
- Proposed order after your manual test: where a recipe fails, then H1 to H3 as one piece of work on the dialog, then Data Import (H4).

## C. Questions that stop nothing

### H7. A duplicated id in the metadata multiplies rows  (new; FLAG: it changes a result without a word)
- **Today:** the metadata is joined onto a data table with a left join. If the metadata holds the same id twice, every row of that id is doubled (measured by the BLUEPRINT panel: 3 rows became 5). Nothing checks it: the checks of the ids look for missing ids only (`libs/utils/src/utils/id_completion.py:303-405`).
- **No decision covers it.** The id checks follow "nothing blocks" (D-0581). A uniqueness check exists only for another thing, the key used to compare two result tables (D-0489, the review session's reading; a library not on any screen).
- **The demo is safe:** the demo metadata has 42 lines and 42 distinct ids (counted by the reviewer). The multiplication cannot show in the demo today.
- **What a recipe maker can already do:** the join step has an option that refuses a join when the id is not unique on one side (reported by the data scientist of the BLUEPRINT panel; not verified here).
- **Related and open:** the demo recipe has duplicate rows in four tables (14, 256, 2 and 4 rows), an open task with three options, not decided (`.claude/tasks/tasks.md:503`).
- **Options:** a. a warning in the red id block and the id log: "the metadata holds N ids more than once", nothing blocked / b. the data check refuses the recipe / c. nothing in the app; the guide tells the recipe maker to use the join's own option.
- **Recommendation:** a, for the metadata only (a data table may rightly hold many rows for one id). It follows "nothing blocks" and makes the fact visible to the person who uploads a corrected metadata file, who is not the recipe maker. Not urgent for the demo.

### H8. Filters when you switch between T1 and T2 of a table that has no tier-2 steps  (changed)
- **Decided lines that disagree:** "cleared when the viewed tier changes" (D-0311) against your later "if it is the same table it should not be a problem; the filter belongs to the table" (D-0506).
- **Today:** cleared, with a notice.
- **Options:** keep the filters (follows the later line) / clear as built (one rule for every change of the data choice).
- **Recommendation:** keep the filters. It is your later decision and the tables are the same table. (I recommended the opposite yesterday; the later line settles it.)

### H9. A metadata table that no joined table uses at all
- **Today:** refused only when the recipe has no data table, or when a joined table lists the metadata without joining it. Declared and never used: allowed, not decided.
- **Options:** refuse / allow. **Recommendation:** refuse, by your own argument of D-0637 (no join, no reason to declare it). No shipped recipe does it.

### H10. Filter values: "greater than" on dates, times and durations, and the duration box
- **Today:** "greater", "smaller" and "between" are offered on numbers, dates, dates with time, times of day and durations; not on text, categories or true/false (`app/modules/t3_audit_engine.py:346-361`). For the four date and time kinds this was an agent's choice that waits for you. A duration is typed as a number and one of eight units (weeks down to nanoseconds), also an agent's choice.
- **Questions:** keep the comparisons on dates, times and durations? Are the duration units right?
- **Recommendation:** keep them as built (a date without "before" and "after" is of little use); text and true/false stay without comparisons. Judge the duration units in your test.

### H11. How a reshuffle of a random layer is written as an audit step
- Not decided; you said a study follows and it is not critical (D-0341). After the demo.

## D. For your manual test (judge on screen; no build waits)
- The words and the three tier colours of "Path of the data".
- The default mode (Exploration) and the default table to view (T3).
- The scroll position after a switch between Exploration and Audit.
- The words of: the id warning and its "read" state; the refusal for the metadata as a place; the "Viewing: T1, audited" badge; the Data Import messages; the messages of the three new recipe checks.
- The row order of the `figshare_integration` table changed (same content); no plot depends on it. Accept, or add a sort step?
- Not a HOME matter, kept from the old list: the handoff archive folder, the nine parked branches, the commit that copied 789 scratch documents into the studies.

## E. Already answered: the old list was wrong to ask
- **"Not a number" values and the filter:** decided (D-0042). A filter's choice for rows with no value does not touch "not a number" values; the dialog says so and counts them; the recipe has its own steps to drop or fill them. Built as decided.
- **The big-data warning:** 1,000,000 rows (D-0363), built.

## What the survey did not check
Nothing was run except one count of the ids of the demo metadata, and no screen was seen: "built" means the code as read. A reviewer checked the ledger numbers and the code citations of this file on 2026-11-26 and its corrections are in. Not verified: the join option named in H7; the study folders of the default ticks and of the uploaded-data place; the prefixed plot component names; the row-order statement about `figshare_integration`.
