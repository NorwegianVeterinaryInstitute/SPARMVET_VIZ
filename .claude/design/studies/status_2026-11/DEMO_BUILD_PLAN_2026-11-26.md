# Demo build plan (revised late 2026-11-26: about ten days, the review list is built BEFORE the demo)

Written by the coordinator. Design: `tmpAI/panel/header_strip_audit/DESIGN_FOR_THE_OWNER.md` (the two dated updates at its top hold her decisions). The review-list study is running and lands in `tmpAI/panel/review_queue/`. Costs are in builder sessions (one session = one builder until its report, then a reviewer); they are estimates, not measured. Every merge is reviewed first; she tests in between; she pushes. All agents are Sonnet, at most three at once.

## LATEST (night of 2026-11-26): THE HOLD IS RELEASED. This block wins over everything below.
She answered the open points of the behaviour page: a step is written at all the places chosen ("N of M places user verified", advice); the mark is "User verified" and is kept in the log; Compare shows "before this step" beside the trial, with a switch to the original; the separate Apply with staged cards GOES: steps are tried and added one at a time through one entry, the step bar. Decided, not built.
**Merged on `dev` today:** the lineage panel look; the one reader (slice 2); the records and the ledger lines; cleanup wave 1.
**Running:** slice 1 with the fix round and the walk test; Q1 (the engine side of a trial).
**Order from here** (lane A is one worktree, one slice after the other; days are counted from 2026-11-27 = day 2):
| Day | Lane A (screen) | Beside it | The demo if work stopped here |
|---|---|---|---|
| 2 | slice 1 merged; 3a starts | Q1 finished and merged; the tasks wave of the cleanup; the audit-log design page | F1: lineage panel with her items, toggle beside the title, Compare in the plot header, today's pop-up |
| 3 | 3a (the shown item, the staged list with "Show", the table follows the shown item) | | F1 |
| 4 | 3a merged after its full browser run; 3b starts | UML and rule sections 2, 5, 12g.6 brought to the model | F2: + choosing stages, "Show", the preview and the filter form follow the shown item |
| 5 | 3b (one plot area in Audit, no tabs; the right panel follows the shown item) | | F2 |
| 6 | FLOW-1: Try from the Filters panel button; the places with rows removed and what each reaches; the three labels; Compare beside a trial (uses Q1) | | F3: + one plot area in Audit, no tabs |
| 7 | FLOW-2: the summary with the reason and "Add to audit pipeline" (applies and reuses the trial); "User verified" marks, "N of M"; the reset on a change | | F4: + a step can be tried and seen before it is applied |
| 8 | FLOW-3: the old way removed: the pop-up with its plot choices, the staged cards and Apply, the colour pop-up, the small form under the lineage; the stored names renamed with ONE new session format number; only the per-place list in the export file (about 20 test files change) | | F5: + try, verify, reason, add: the whole new flow, with the old buttons still present beside it |
| 9 | S-bar: the step bar next to the preview title replaces the Filters panel button and the lineage button; it carries the column drop | the user guide's audit section rewritten | F6: + only the new flow exists |
| 10 | The full check: every suite, the walk; her last test; fixes only | | F7, the target: + the step bar as the one entry |
**Fall-back rule unchanged:** a state counts only when merged, its suites pass, and the walk of the demo recipe in Audit mode passes on it. **Where the risk sits:** 3a (the largest change of HOME) and FLOW-3 (the removal: many tests, and a new session format number, so older session files are refused from that day). If a day is lost, S-bar moves after the demo first (F6 is a full story: the flow starts from the Filters panel button), then FLOW-3's rename.
**The audit log** (her new requirements: readable and searchable, in every export): design page first (a study is running); built after the demo flow, or beside it by a free builder in new files only.

## UPDATE of the evening of 2026-11-26 (superseded where the block above differs)
- **Her model** (`tmpAI/status/WHAT_IS_TRUE_NOW_HOME_AUDIT.md`): the scope of a step is the place chosen in "Path of the data" (T1, T2, or the Result data T3 of a plot); what it reaches is information; the mark means "the table at this place is verified". The study's "plots affected as items to tick" is withdrawn. Behaviour: `tmpAI/panel/review_queue/BEHAVIOUR.md`.
- **She chose C for the single entry:** a step bar next to the preview title (condition, place, reach, Try, reason, "Add to audit pipeline"); it also carries the column drop. Order: the flow first with the Filters panel button (lowest risk), the bar as the LAST slice; both old buttons removed at the end. C adds about one session; slice 4 then spans a day more.
- **ON HOLD until she has read the behaviour page and answered:** slice 4 (confirm and apply), Q2 (try on screen), Q3 (marks), the removal of the pop-up, of the staged cards and of Apply, the rename of the stored names with a new session format number.
- **NOT on hold, going on:** slice 1 with the fix round and the walk test (running); the review and merge of slice 2; slice 3a; Q1 (the engine side of a trial: its own folder and reader, the reuse at apply).
- **A records pass comes first among the non-code work:** plans, ledger (today's lines; old lines marked superseded), rule files, the user guide, the UML words, the handoff and memory, and the page "what is true now"; then a reviewer lists what still contradicts. Only after that, the list of questions that still block, fewest first.
- **New slices to place once she has answered:** S-bar (the step bar, last); S-old (remove the pop-up and its plot choices, the second pop-up for colour and shape, rename the stored names: one session format number); these replace "4" and "5" of the table below in name, not in size.
- **Her new idea, checked for feasibility only:** in Exploration, a switch "Recipe: Original | With my audit steps". Not in the plan until she decides.

## Lanes (what can run side by side)
- **Lane A, the screen:** slices 1, 3a, 3b, 4, Q2, Q3, 5 all edit the same two files (`app/handlers/home_theater.py`, `app/handlers/filter_and_audit_handlers.py`). They run ONE AFTER THE OTHER.
- **Lane B, pure code in new files:** slice 2 (built) and Q1 (the effect of a pending step, computed once and reused). They run beside lane A.
- **Lane C, reading and records:** the study, the records and ledger lines, the UML and ADR sync, the walk of the demo recipe. Beside both.

## The slices

| # | Slice | What it is | Lane | Cost |
|---|---|---|---|---|
| 0 | Lineage panel look | Her nine items, "My Adjustments" with table and tier, plain wording. Built; in review now. A small fix round after the review ("Result data, T3" in the list) | A | review + short fix |
| 2 | One reader, pure code | Built on its branch, with the no-plot cases. Review, merge | B | review |
| R | Records | Everything that disagrees with the code; the ledger lines of today's decisions | C | 1 short |
| S | Study of the review list | Two viewpoints (user, architect), her five decisions as the brief, plus how a pending step's effect is computed before commit and reused. One page for her with only the questions that block | C | running |
| W | The demo walk | One browser test that walks the demo recipe in Audit mode from opening to export. It grows with each slice and is run at every fall-back point | C | 1 short, then minutes per run |
| 1 | Toggle row and Compare switch | The toggle beside the recipe title; "Compare with the original" in the header of the plot area | A | 1 short |
| 3a | The shown item | Choosing stages; the staged places are a visible list with "Show" on each; the preview, column chooser, title and filter form follow the shown item; "Table to view" hidden in Audit; the amber band. Interim: tabs still exist in Audit | A | 2 + full browser run |
| 3b | One plot area in Audit, no tabs | The plot area shows the shown plot with its Compare, or a placeholder for a table; the right panel follows the shown item; the shown mark in the lineage | A | 1 to 2 + full browser run |
| Q1 | The effect of a pending step, computed once | Pure code: run the step not yet applied, key the result, and let the commit read that same result instead of computing again; clean what was tried and never applied | B | 1 to 2 |
| 4 | Confirm and apply, in one flow | The confirmation form, shaped by the study as the last act of the list: where written, what it reaches, rows removed, the reason, "Add to audit pipeline". Which older pieces go (the propagation dialog, the pending cards) is the study's answer | A | 1 to 2 |
| Q2 | Try before applying | On a click, the shown item shows the effect of the step being tried (uses Q1); three states are labelled: original, applied, tried | A | 1 to 2 |
| Q3 | Checked marks | Mark an item checked; "3 of 5 checked" as advice; the marks reset when the condition or the places change; "add the plots affected" | A | 1 |
| 5 | Remove the small form under the lineage | One way instead of two | A | 1 short |
| T | Full check | Every suite on `dev`; the walk; UML wireframes of HOME and the ADR note in line with the new screen | C | 1 reviewer run + 1 short |

## Day by day (day 1 = 2026-11-26, already under way)

| Day | Lane A (screen) | Lane B / C (beside it) | If work stopped at the end of this day, the demo is |
|---|---|---|---|
| 1 | 0: review of the lineage panel look | S study running; 2 built | **F0:** today's `dev`: lineage panel as first built, today's dialog. Works |
| 2 | 0 merged with its fix round; 1 toggle and Compare | R records; review and merge of 2; W the walk (first version); S delivered, her answers | **F1:** lineage panel with her nine items, "My Adjustments", toggle beside the title, Compare in the plot header, today's dialog |
| 3 | 3a, first session | Q1, first session (after her answers on the study) | F1 |
| 4 | 3a, second session, full browser run, merge | Q1 finished, reviewed, merged (nothing on screen yet) | **F2:** F1 + choosing stages, the staged list with "Show", the table follows the shown item, the band. Tabs still there in Audit; the plot area shows the open tab's plot and says so |
| 5 | 3b | W extended; UML wireframes drafted | F2 |
| 6 | 3b merged after its browser run; 4 confirm and apply | | **F3:** F2 + one plot area in Audit with no tabs, the right panel follows the shown item |
| 7 | 4 merged; Q2 try before applying | | **F4:** F3 + the confirmation as one flow (where written, what it reaches, rows removed, reason) |
| 8 | Q2 merged; Q3 checked marks and "add the plots affected" | | **F5:** F4 + the effect of a step seen before it is applied |
| 9 | Q3 merged; 5 remove the small form | T full check; W the full walk; records; UML and ADR sync | **F6, the target:** F5 + checked marks, "3 of 5 checked", "add the plots affected" |
| 10 | Fixes from her last test only | | F6, or the last F that passed its walk |

**Rule for a fall-back:** a state counts only when it is merged, its suites pass, and the walk W of the demo recipe in Audit mode passes on it. The demo is the highest F that holds on day 10. Nothing unmerged is demonstrated.
**Where the risk sits:** 3a (the largest change of HOME), then Q1 and Q2 (computing a tried step and reusing it at commit touches the stored tables and their keys: a mistake there would be a wrong table, so its tests compare with a fresh computation every time). If 3a slips a day, Q3 and 5 are the first to move after the demo; F5 is still a full story.

## What I need from her, and when
| When | What |
|---|---|
| Day 2 | Her answers to the study's blocking questions (expected: at most five). The first is already visible: a step written at an early table changes ALL plots built from it, so checking 3 of 12 plots cannot spare the other 9. Does the list separate "where the step is written" from "what it changes, to verify"? |
| Days 2, 4, 6, 7, 8, 9 | A manual test after each merge (F1 to F6). A short test is enough: the walk covers the mechanics; her eye is for words, colours and what confuses |
| Any time, blocks nothing | The column headings of the lineage ("Level N"); the wording A to D for rows with no value; "2024" or "2024.0"; the label "Show selection"; the three provisional choices (the right panel for a table item, what a restored session shows first, Exploration keeps its own tab) |
| Not answered, kept as it is | A recipe of tables only stays refused |
| Day 9 or 10 | Her push of `dev` |

## Standing rule from 2026-11-27 (her): review findings and the limits page
A review finding is fixed where we can; what stays becomes a row of `.claude/design/current_limits.md`. The page is updated at each merge that changes a limit (the reviewer checks it), and the whole page is checked against the code with the full check before the demo; its "read, not run" rows are verified when the work reaches them.

## Order from 2026-11-27 (her relays M714, M716): after FLOW-3
1. The step bar. 2. The guardrails document (M714 point 5) and the records pass. 3. The full check and the walk. 4. STUDY for the demo, before any Gallery work (M716 B): a recipe with no default data, a small then a much larger uploaded dataset, returning to each session; one page with a recommendation; nothing built until she has read it. 5. The Gallery work that needs none of her words. The `panel-security` agent file can be written beside these; its merge waits for her word.

## Registered 2026-11-27 for after HOME and the Gallery (her order, M715 with the addenda of M716 A; not started)
PROTOTYPE-SAFE-SHARING-STUDY: how to make the unfinished prototype available to colleagues for testing safely: a local clone with a locked install, a rootless container run with Apptainer, a small hosted demo; assurance for system administrators; restrictions of the app itself; a new verification of the recipe-eval risk (AR1). A study (scout, web search, panel), then options for her.

## After the demo (not needed for it)
| Item | Question it waits for |
|---|---|
| "All checked" required instead of advised; the checked marks in the audit log | her decision 4, later |
| Column drops at every place | header-strip 5 |
| The audit log and the audit record in the session and the export | H3 |
| Data Import: the confirmation, the record of the uploaded file, picking a file from a declared place | H4 |
| The plot-id check in the app; two versions of one recipe side by side | H5 |
| Tables no plot reads in Exploration; a recipe of tables only | H6, her answer on the refusal |
| A warning for a duplicated id in the metadata (the demo metadata has none) | H7 |
| Filters between T1 and T2 of the same table; a metadata table no joined table uses; comparisons on dates and durations; the reshuffle as an audit step | H8 to H11 |
| "Remove from all the data" as a screen | what is left of H2 |
| Where a recipe fails, with file and line; the prefixed names of plot components | none (decided) |
| The whole Gallery list | G1 to G8 |
| BLUEPRINT | held |
