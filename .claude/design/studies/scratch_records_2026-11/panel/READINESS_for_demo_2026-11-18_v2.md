# The way to a demo, in the order Eve decided (asked again in the review session's message of 11:34)

Coordinator, 2026-11-18 (corrected at 12:42 by the clock: an earlier version of this page carried a wrong clock time; the durations below are measured run times of the agents and were not affected). It replaces the first readiness page of this morning. Evidence only. No dates.
Decided: HOME and GALLERY first; the big recipe change in parallel on its branch, merged after those; the demo AFTER the big recipe change; Blueprint and Test Lab only what the big change forces; the demo recipe is `1_test_data_ST22_dummy`, with switching between recipes, and no file gets special treatment.
Times are working time of the agents measured today, not calendar time. A piece that comes back from review runs again. A full control run takes about 1.5 hours on this machine when it is busy.

## Phase 1: HOME and GALLERY settled on `dev`, so that Eve can test

| # | What | State tonight | What is left |
|---|---|---|---|
| 1 | Filters cleared when the recipe changes; the silent error in the Send to Audit dialog | built; review and full controls passed; its new test read the table too early (a defect of the test, cause shown) | the corrected test passes 10 times in a row; merge |
| 2 | Formula refusals (questions 8 and 11) | merged in `dev` | covered by the control run of line 9 |
| 3 | The rest of the worktree import work (question 15) | merged in `dev` | covered by the control run of line 9 |
| 4 | The Export button waits until the values are held (question 20) | in work | build, review; Eve reads the button texts before it ships |
| 5 | The export writes the warnings of the pictures it draws (question 19) | in work, same builder, after line 4 | build, review |
| 6 | One Python for the whole app (question 16) | built on its branch | review and controls |
| 7 | A function curve written as text is refused for now (decided today) | not started | small build, review |
| 8 | Gallery check in a browser: every example opens and draws, switching works | not started | one reviewer run; fixes only for what it finds |
| 9 | One full control run on `dev` after these merges; then Eve can push and test | owed | about 1.5 hours |
| 10 | The small HOME points that wait for her word (after a recipe switch: Data and Plot to show, the Export label, the tab on return; "Active plot" with no open tab; the column box that snaps back after the change to My view) | proposals with defaults, posted to her | each is small once she says yes |

Measured today for pieces of this size: a small fix 3 to 20 minutes of building; a review with the automatic tests about 40 minutes; with the browser tests about 1.5 hours.
What can lengthen it: what the Gallery check finds; her change requests after testing (she said she will have some).

## Phase 2: the big recipe change, on its branch, in parallel

| Step | What | State | Measured or expected |
|---|---|---|---|
| 0 | Picture comparison and the reference pictures | done | 6 minutes |
| 1 | The checker knows the new shape and refuses the old one | done | 60 minutes |
| 2 and 3 | The rewrite tool, then the rewrite of every recipe, fragment, plot file and gallery bundle | done | 52 minutes (measured) |
| 4a | The path from recipe to tables and pictures reads the new shape; the picture proof | running | part of step 4 |
| 4 | Every reader and writer (HOME, Export, Blueprint, Gallery, the Test Lab's recipe writers, scripts; about 20 files) | not started | the largest step: 2 to 4 hours, two or three workers one after the other |
| 5 | The engine field and the engine checks | not started | 1 to 2 hours |
| 6 | Cache keys | not started | under 1 hour |
| 7 | The export record (engine, versions, theme per plot) | not started | under 1 hour |
| 8 | Format text, rules, docs | not started | 1 to 2 hours |
| 9 | Final checks, review of the whole diff, full controls, the pictures proven identical | not started | 2.5 to 3 hours |

What remains: about 9 to 15 hours of agent work if nothing comes back; one or two steps usually do. One worker at a time on that branch.
Before it can merge, from her: the three `label` places (a one-line change and a re-run once she answers); whether the rename of the plot components goes in the same merge (it needs her ten answers; without it the merge is smaller and the rename is a second, small migration).
After the merge: the changes of `dev` made in phase 1 are joined with it (the branch takes `dev` in before its final controls), and one full control run on the result.

## Phase 3: Eve tests HOME and GALLERY on the new recipe form; the demo branch is cut

1. She tests on `dev` with the big change merged. Her change requests are built as small fixes.
2. A reviewer runs her demo path in a browser with screenshots (she gives the path in a few lines).
3. The demo branch is cut as in `tmpAI/panel/DEMO_BRANCH_PLAN_2026-11-18.md` (its own folder, data, session folder and port; only fixes she asks for are copied in).
4. She prepares what she says and shows. The time for that is hers and is not in any number above.

## Open points that touch the demo recipe

| Point | State |
|---|---|
| A safe way for the formulas of `1_test_data_ST22_dummy` (16 formula lines in 14 files) | an evidence report is owed first (decided today): today's check on every formula and on the hostile lines; whether the study option gives the same results on the real data; what stays unproven. No change of the formula code without her yes |
| The axis text the app adjusts by itself (question 13) | panel page ready; waits for her |
| One plot of `complex_template` whose picture depends on a random setting of Python | reported; waits for her word; it is not a plot of the demo recipe |
| A raw technical text shown when Polars fails | plan ready, design not decided; a demo on working recipes does not meet it |

## Not for this demo (decided: after)

Blueprint's plot-defaults form and theme fields; the 15 Test Lab fixes (do not show scaffolding); the three templates without data; a theme builder; the container recipe.

## What I cannot say from evidence

How many of her change requests will come after testing, and how large. Whether the pictures stay identical after step 4 at the first try. Both decide more of the remaining time than any step listed here.
