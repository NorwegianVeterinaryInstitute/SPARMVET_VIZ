# What stands between the app today and a state Eve can demo (asked in channel M268)

Written by the coordinator, 2026-11-18, 13:40. Evidence only. No dates.
The effort tags say how big a piece of work is, not how long it takes: [sonnet/low] is small, [sonnet/medium] is a few files, [sonnet/high] crosses files, [opus/high] needs design.
The demo: mainly the recipe `1_test_data_ST22_dummy`, plus switching between recipes. No file gets special treatment (D-0255).

## A. What works today on `dev`, with the evidence

- The last full controls on the code of `dev` passed: 10471 automatic tests, 140 browser tests, every app features starts, tables identical, 34 gallery pictures identical. Since then only records and reports changed on `dev`.
- Switching between the 7 offered recipes works with no error, under three app features (`tmpAI/switch_check/REPORT.md`).
- Every plot of `1_test_data_ST22_dummy` draws (17 plots) and its pictures are stored as a reference.
- The Export panel keeps its fields when the plot tab changes; the README of a bundle tells the truth about the reproducibility part.

## B. In work now: needed before a demo, in this order

| # | What | Why a demo could hit it | State | Effort left |
|---|---|---|---|---|
| 1 | Filters of the previous recipe stay after a recipe switch and can silently filter the new recipe | She switches recipes in the demo | Built on a branch; in review with the full controls | review + merge |
| 2 | The big recipe change (new recipe shape, engine keys, `ui_label` / `ui_title`, default theme of plotnine, `theme_bw` written into the recipes) | Not a defect. It is the decided shape of every recipe she will show. Showing the old shape would show something that is about to change | Step 0 done (picture reference). Step 1 of 9 running. Steps 2 to 9 are larger: the rewrite tool, the rewrite of every recipe and bundle, every reader and writer, the engine field, cache keys, export record, docs | the largest piece: several [sonnet/high] steps, then review and full controls |
| 3 | The two formula refusals (questions 8 and 11) | Small; closes two ways to a wrong result or a crash | Built on a branch; in review | review + merge |

Open choice for her on line 2: demo BEFORE or AFTER the big recipe change is merged. Before: the app of today works and can be shown, but the recipes on screen have the old shape. After: she shows the final shape, and the date depends on steps 2 to 9. The rename of the plot components (`plotnine_`, `modif_`) can be left out of the first merge; it waits for her ten answers anyway.

## C. Defects a demo could hit that are NOT in work, most likely first

| # | What the user sees | Decided? | Effort |
|---|---|---|---|
| 1 | Export pressed within about 0.3 s of ticking the box or typing the label: the bundle can use the old values (question 20) | waits for her answer; my suggestion is the greyed Export button | [sonnet/medium] |
| 2 | After a recipe switch, "Data to show" and "Plot to show" stay on My view; the Export label typed on the other recipe stays; on return the first tab is shown | not decided (channel M274) | [sonnet/low] each |
| 3 | "Active plot" chosen in Export with no plot tab open exports everything without saying so; three more small Export findings | "to confirm with Eve" in the tasks | [sonnet/low] each |
| 4 | A Polars failure shows raw technical text on a plot, in the data preview or in the box "Data Assembly Failed" | goal decided (D-0260), design not; a demo on correct recipes does not meet it | design [opus/high], build [sonnet/high]; not needed for a demo on working recipes |
| 5 | The automatic axis text (size and turn chosen from the data) is not recorded in the export | not decided (`tmpAI/panel/plot_defaults/BUILTIN_DEFAULTS_2026-11-18.md`) | depends on her choice |
| 6 | The plot function crashes with a raw error on `1/x` across 0 (old way of writing it) | decided: gap and visible warning (D-0261); not built | [sonnet/medium]; only matters if the demo shows a function curve |
| 7 | Test Lab: a scaffolded recipe cannot be opened; several silent behaviours | review done, fixes wait for her reading | 15 fixes; do NOT show scaffolding in a demo before they are done |
| 8 | Three templates cannot be opened (no data files): `audit`, `e_coli`, `simple_template` | waits for her | [haiku/low] once decided |
| 9 | Blueprint plot-defaults form writes a theme the user did not choose and drops two settings (known defect) | decided to repair (D-0246); held with the big change | [sonnet/medium] |

Not checked for a demo: Gallery, Blueprint and Test Lab switching; Compare mode; the Session panel; app features without a recipe selector.

## D. What I would do for the shortest safe path (my recommendation; she decides)

1. Merge line B1 and B3 when their reviews pass (today's work).
2. She answers the three small questions of C2 and question 20 (C1); those four are small builds and remove the surprises of a demo that switches recipes and exports.
3. The big recipe change continues on its branch in parallel. She chooses "before or after" (section B) when steps 2 to 4 are done and the pictures are proven identical; at that point the remaining work can be judged from evidence.
4. A dry run of the demo path by a reviewer in a browser (her script: open ST22, filters, My view, audit one step, export, switch recipe, back), with screenshots, before she prepares what she says.

## E. Her preparation needs (from her words, D-0255)

30 minutes, at most 1 hour of presentation. She needs time after the app is ready to prepare what she says and shows. Nothing here sets that time.
