RETIRED 2026-11-28: every open question moved to FOR_EVE/QUESTIONS.md (ids Q-...); answered ones are in the ledger.

# Gallery: questions for the owner, 2026-11-26

Written by the coordinator from a read-only survey of 2026-11-26 (files and ledger read, nothing run). It replaces the Gallery lines of `QUESTIONS_for_the_owner_2026-11-25.md`. The HOME questions are in `QUESTIONS_HOME_2026-11-26.md` (same folder). The recommendations are the coordinator's; the owner decides.

## What changed since the list of 2026-11-25
- The old list did not hold your Gallery decisions of 2026-11-20 to 11-23 (D-0387 to D-0405, D-0580). They answer or reshape several questions.
- The lineage and the new metadata rules changed nothing for the Gallery: no example declares a metadata table or joins a table (search of the 34 bundles).
- Count: 6 old Gallery questions: 5 kept and rewritten (G1, G4, G5, G6, G8), 1 answered and already done (G7). 2 new (G2, G3). Result: 2 questions that stop a build, 5 that stop nothing, 1 closed.
- The Gallery is down-prioritised (D-0580: Gallery recipes only if necessary). Nothing below stops HOME or the demo.

## The Gallery today, in one paragraph
The Gallery lists 34 examples; the folder holds 34 bundles; none is rejected (`assets/gallery_data/gallery_index.json:4`, `:10`). The filter panel has six axes; the "geom" filter knows only the first drawing layer of an example (`libs/viz_gallery/src/viz_gallery/taxonomy.py:33-36`). An example that fails the check is left out of the list, and a notice under the filters says how many and why (`app/modules/gallery_viewer.py:161-163`, `app/modules/gallery_listing.py:54-59`). Every example passes the recipe check by the test that walks all recipes, with no exception (`app/tests/test_every_recipe_follows_the_spec.py:44`, `:223-235`).

## A. Questions that stop a build

### G1. Your table of "Chart type" words  [BLOCKS BUILD]
- **Decided:** a new filter "Chart type", several words per example, with the allowed words and a one-line meaning each in the recipe specification; the "geom" filter must list all drawing layers, not only the first (D-0398). No build before your table of words (D-0399).
- **Today:** neither is built. No "Chart type" exists anywhere in the Gallery; the "geom" filter shows the first layer only.
- **What exists to help:** a draft list of about 24 words with meanings, "also called" names and the number of examples per word: `tmpAI/panel/gallery_study/Q2_CHART_TYPE_DRAFT.md`. It is a draft, not a decision.
- **Options:**

| Option | For | Against |
|---|---|---|
| a. You read the draft and correct it; the corrected draft is your table | fastest; you judge real words on real examples | the draft may steer you |
| b. You write your own table from nothing | fully yours | more of your time |
| c. Decide G2 (the taxonomy review) first, then the words | the words are chosen once, on the final axes | the build waits longer |
- **Recommendation:** c then a. G2 may merge two axes; choosing Chart type words before that risks doing it twice.
- **Unblocks:** the Chart type filter, the "geom" filter over all layers, the generated cheatsheet.

### G2. The taxonomy review: do the axes themselves change?  [BLOCKS BUILD] (new on the list)
- **Context:** a study, done and waiting for you, proposes to merge the axes "family" and "what it shows" and to redefine "difficulty" and "sample size" (`.claude/tasks/tasks.md:847`). FLAG: it reconsiders two of your decisions as information (D-0398, D-0402).
- **Options:**

| Option | For | Against |
|---|---|---|
| a. Read the study and decide the axes now | G1, the tag checks and the content pass are then done once | a session of your time |
| b. Keep the six axes as they are, add Chart type | no reopening; G1 can start | two overlapping axes stay; the tag checks are built on them |
- **Recommendation:** a, but after the demo: it is one sitting, and everything else in the Gallery follows from it.
- **Unblocks:** G1, the checks of three tags against recipe and data (D-0402, D-0403: decided, not built, each counting rule to be proposed to you first), and the meanings shown on the filter terms (D-0404).

## B. Questions that stop nothing

### G3. The 18 examples judged wrong or misleading  (new on the list)
- **Decided:** all 34 examples were verified; corrections are made in one pass after the names, the chart types and the tags; no picture changes before you have seen it (D-0401). 13 names take the words of their heading (D-0397).
- **Today:** 18 of 34 are judged wrong or misleading (`tmpAI/panel/gallery_verify/TABLE_FOR_THE_OWNER.md`). Example: `beeswarm_sina` draws about 18 distinct dots for 100 rows (ties), on a linear axis for a concentration.
- **Question:** do you want to read that table before or after G1 and G2? The decided order says after.
- **Recommendation:** keep the decided order; read the table when G2 is settled. One exception to consider: an example you would show in the demo should be checked against that table first.

### G4. `beeswarm_sina`: was dropping its filter what you meant?  (was question 5; changed)
- **Fact, settled:** the example is listed (34 of 34), its recipe holds no filter and no tier-3 steps (`assets/gallery_data/beeswarm_sina/data_analysis_recipe.yaml:22`), and it passes the check. Its data holds no value of zero or below, so the old filter removed no row.
- **Decided:** the example is converted to the new form; find out what its actions were and convert the recipe accordingly (D-0062). The conversion dropped the filter because it selected all 100 rows (the smallest value in the data is 0.12).
- **Question:** confirm that dropping a filter that removes nothing is the right reading. Options: confirm / put the filter back as a visible tier-1 step (it documents the intent "only positive concentrations").
- **Recommendation:** confirm. A step that does nothing in an example teaches nothing. The content problem of this example is G3, not the filter.
- **Records job, no question:** three records still say "not converted, the Gallery shows 33". An agent corrects them.

### G5. Where the list of left-out examples is shown  (was question 6; built)
- **Today:** under the filters in the left panel, a notice "N example(s) not shown, failed the check" with the reasons; absent when none failed. A second block names examples whose picture is not current.
- **Decided:** left out with the reason shown, as in HOME. The place was the builder's choice.
- **Options:** keep under the filters / move to a line under the taxonomy explorer.
- **Recommendation:** keep. It is where a user looks for an example she does not find. Judge it in your Gallery test; today no example is left out, so you will not see it unless one is broken on purpose.

### G6. A Gallery folder that cannot be written: is a failing example listed from the old index?  (kept)
- **Today:** a failing example is removed from the list in memory and the notice adds a line saying the folder is read-only (`app/modules/gallery_listing.py:49-58`). Not verified: whether the index file on disk is rewritten.
- **Options:** leave out (as built) / keep listed with a warning.
- **Recommendation:** leave out: what is listed must draw. If you agree, an agent verifies the index-file point and adds a test.

### G7. `submit_example` and the dead submission code  (CLOSED: decided and done)
- You decided that `submit_example` stays and the dead submission code goes (D-0046). It was done on 2026-11-18: the unused submission form was removed (commit `963644e4`); `submit_example` stays and is called by tests only. No question remains. The task and the design page that still ask are corrected by an agent.

### G8. Map examples: a new family or an existing one  (kept; after the demo)
- No decision exists; the six families hold nothing spatial; no map example among the 34. It only blocks a task that is deferred anyway. Decide it inside G2.

## C. Decided, not built: no question, only a go and an order
- Names: 13 names take the heading words; headings rewritten; one line shown (D-0397). Draft: `tmpAI/panel/gallery_study/Q1_NAMES_AND_HEADINGS_DRAFT.md`.
- The checks of three tags against recipe and data, as advice (D-0402, D-0403); the meanings of the filter terms on hover or click (D-0404).
- Redrawing the pictures automatically (D-0400): low priority. Not decided inside it: which changes make a picture stale.
- A plot id unique across the recipes of a deployment, enforced in the app (D-0534): the Gallery set passes it; the app-side check is on a parked branch. See the HOME file.

## D. Small points for your Gallery test or for an agent (no decision needed unless marked)
- Eight changed pictures: accept or reject each was asked earlier and no answer is recorded (`.claude/tasks/tasks.md:206`). YOURS: look at them in your test.
- `info.label`: your words say "a bit longer" than `ui_label`; the specification calls it the short name (D-0405). YOURS: one word settles it.
- The picture key holds the recipe, the data and the plotnine version; not fonts, picture size or matplotlib (PROVISIONAL). The Gallery library reads plotnine without declaring it in its own package file: a packaging gap, and that file is yours to write.
- Not verified in code: the dead links fixed in 7 examples (D-0379); the selected example and filters kept when you leave and come back (D-0368). An agent can verify both.
- Records and documents to correct by an agent: two open tasks that are in fact done; the Gallery rule file names a preview script that does not exist (the real one is `assets/scripts/gallery_previews.py`); the cheatsheet says `info.family` where the taxonomy sits on the plot entry.
- Not built and not decided, parked: keyword search; "request or contribute an example"; the content of the Gallery's right panel.

## What the survey did not check
No test, checker or picture comparison was run; the reports of earlier reviewers are cited as reported. A reviewer checked the ledger numbers and the code citations of this file on 2026-11-26 and its corrections are in. Parts of D-0398 and D-0402 are the review session's reading of your words, as the ledger marks them. The start-up check of the Gallery was not read (G6).
