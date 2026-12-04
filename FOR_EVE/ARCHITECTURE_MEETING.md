# Architecture meeting (30 minutes, for bioinformaticians, after the demo)

Outline written 2026-12-04. It is conceptual: no code tour, no file names on the slides. It is a separate meeting, held after the demo and only on request. The demo itself has no architecture, except one line at the end.

**Audience:** bioinformaticians who may build, run or maintain the app, or add to it.
**Goal of the meeting:** the audience understands how the app works now, what stays, what must change, where it is weak, and brings ideas on the open questions.
**Honest line to open with:** "The app works. The code is too big. We want your view before we change it."

**How facts are marked.** *verified* = read or counted on 2026-12-04 in this repository. *workbench* = from the renewal workbench (`VIZAPP_RENEWAL/WORKBENCH`), where the numbers are the workbench's, not rechecked here. *not checked* = from an older page or from memory.

Sources: `.claude/design/session_register.md`, `session_workspace.md`, `current_limits.md`, `engine_boundary_map.md`, `maps_advanced_geo.md`, `feature_extension/`, `docs/UML/risks_and_technical_debt.md`, `FOR_EVE/AFTER_DEMO_PROFESSIONALISATION.md` and the workbench (`GOALS_AND_CONSTRAINTS.md`, `WEAKNESSES_AND_FIXES.md`, `STATE.md`; read only).

| Minutes | Block |
|---|---|
| 0:00 to 2:00 | 0. Why this meeting |
| 2:00 to 8:00 | 1. How recipes work now |
| 8:00 to 13:00 | 2. The principles that stay |
| 13:00 to 18:00 | 3. What must change |
| 18:00 to 23:00 | 4. Limits and a plain critique of the current code |
| 23:00 to 26:00 | 5. What we would like to add |
| 26:00 to 30:00 | 6. Your ideas: open questions |

---

## 0. Why this meeting (2 min)

Key sentences:

- "You saw what the app does. Now: how it is built, and where it is going."
- "The app was built fast, one request at a time, mostly with AI help. It works for the demo. It is bigger than one person can review. We are planning a renewal and the plan is not final."
- "Nothing here is a decision yet, unless it says so."

---

## 1. How recipes work now (6 min)

Key sentences:

- "A **recipe** is a text file (YAML). It says how tables are loaded, cleaned, joined and drawn. It is declarative: the user never writes a program."
- "The recipe is the single record of the science. The same recipe on the same data gives the same figures."
- "A **template** is a recipe that is ready to use. It holds the method only and names no data file. Its example data are named in a separate small file next to it (`<id>.data.yaml`). A pipeline hands data to the app with a file of the same kind."
- "Choosing a template opens a **session**. A session is a folder. It holds its own flat copy of the template, its own copies of every data file it was given, the register (what happened, when), and the saved audit steps. If the template changes later the user is told and chooses."
- "A table goes through **tiers**: T1 (load, clean, join), T2 (reshape), T3 (the plot's own last steps). The plot reads the last table. The tiers are written in the recipe."
- "An **audit step** is a filter or a column drop with a written reason. It is written at a **place**: a table at T1 or T2, or the Result data (T3) of a plot. What is built from that place changes. What is not, does not."
- "The audit recipe is the session's copy plus the audit steps, written as ordinary steps. It is a recipe: the export holds it."

Diagram 1: the files and the session

```
 template (recipe, YAML)        example data file / pipeline data file
        |                                   |
        +-------------- open ---------------+
                          |
                          v
        SESSION (a folder)
          - register (events, versions, hashes)
          - flat copy of the template
          - copies of the data files
          - audits/ (saved audit steps)
                          |
                          v
        EXPORT (a bundle): plots, tables, audit recipe,
        audit steps with reasons, audit log, README with versions
```

Diagram 2: tiers and the place of an audit step

```
 source files --> T1 table --> T2 table --> T3 (per plot) --> figure
                    ^            ^              ^
                    |            |              |
                 audit step   audit step     audit step
                 at T1:<table> at T2:<table>  at T3:<plot>
 (a step changes everything built from its place, nothing else)
```

Show or say once: "Exploration filters change only the table you look at, never a plot, and are never exported."

---

## 2. The principles that stay (5 min)

Key sentences:

- "**Separation of concerns.** The data engine, the plotting, and the app are separate parts. The libraries are headless: they run without the user interface. There are nine libraries under `libs/` (verified). One base library holds what they share."
- "**The recipe is the one record of the science.** Everything that changes a result is written in it, or in an audit step with its place and reason."
- "**Science is transparent and reproducible.** Same data, same recipe, same versions: same result. Nothing changes a result silently. The software informs; the user decides."
- "**Audit and interactivity stay at least as they are now.** Maybe more. Exploration never changes a result; only an audit step does, and it needs a reason."
- "No data is changed in place. The user's own files are never written."

Diagram 3: the parts today

```
        +------------------ app (Shiny, the screens) ------------------+
        |   handlers (reactive wiring)      modules (app logic)        |
        +--------------------------+-----------------------------------+
                                   | one place chooses the engine
              +--------------------+--------------------+
              v                                         v
   data engine library                          plot engine library
   (transformer, Polars)                        (viz_factory, plotnine)
              \                                         /
               \------------ base library (utils) ------/
   other libraries: blueprint_arch, connector, id_reconciliation,
   ingestion, test_lab, viz_gallery
```

Ask the audience: "Which of these principles would you not give up?"

---

## 3. What must change (5 min)

Key sentences:

- "**Smaller and more maintainable code.** The product code is about 36,500 lines in `app/` and 31,100 in `libs/` (verified, lines of Python outside tests). The tests are about 110,000 lines (verified; the workbench says 107,000). The workbench counts 10 to 15 concepts a person must hold. Our target is: small enough that one person can read it and say 'I could have written this'."
- "**Really different engines.** Today the data engine is Polars and the plot engine is plotnine. The recipe names its engines. The app chooses the engine in one place. The engine table has two rows (verified). But what crosses the boundary is still the engine's own object: a Polars table, a plotnine figure."
- "We recorded every file that uses an engine library: 93 places, each marked (verified, the generated table in the engine boundary map). We have **not** moved any of them. The ten hardest places are listed."
- "Principle from Eve (2026-11-21): the language of the recipe will be the language of each engine. Differences between engines are expected, not defects."
- "The plan is a rewrite that reuses what passes a gate (direction stated by Eve on 2026-12-04; the details are not decided; workbench)."

Diagram 4: the engine boundary, today and wanted

```
 TODAY    recipe -> app (orchestrator) -> Polars table -> plotnine figure
                      (engine objects cross every boundary)

 WANTED   recipe -> app -> [data engine A | data engine B]
                              | neutral table |
                           [plot engine A | plot engine B]
          (what crosses is NOT decided; this is a question for you)
```

Ask the audience: "What should be the neutral thing that crosses: a table, a file, a query?"

---

## 4. Limits and a plain critique of the current code (5 min)

Say it plainly. These are facts of the code today, with their source.

Limits a user meets (`current_limits.md`):

- The id checks read one id column per table. A table with two isolate columns (a pair table, like cgMLST) is not checked on the second column.
- Recipes run formulas as code after a check against an allowed list. Not proven secure. (The risk register lists code execution of recipe text as the highest risk; the register dates from 2026-11, *not checked* since.)
- Only tab-separated files can be imported.
- Sessions are refused when made with another app, polars or plotnine version. Every release would strand saved audits (workbench A11).
- The lineage view does not follow some joins (anti, right, full, cross).
- Not proven on Galaxy or IRIDA; those connectors are not working integrations (risk register, *not checked* since 2026-11).

Critique of the code and of how it was built (workbench `WEAKNESSES_AND_FIXES.md`, labelled there as proposal, to be confirmed by Eve):

- **Too much code, too many concepts.** About 68,000 lines of product code and more than 107,000 lines of tests (workbench A1; our count above agrees). Features were added one request at a time.
- **No enforced boundaries.** The base library is named `utils` and holds 14,000 lines (verified: 14,252). Boundaries were rules in documents, not checks (workbench A4).
- **Costly UI state.** 144 reactive values, 113 effects, 117 dynamic outputs; rules R1 to R4 were written after bugs (workbench A5).
- **A wide surface.** 68 actions and about 191 plot components are wrapped; the shipped recipes use few of them (workbench A2).
- **No CI.** The four workflow files exist and are empty, in a folder named `_disabled_workflows` (verified: 0 bytes each). Quality depended on tests run by hand; the full browser run takes about 2 hours.
- **Tests tied to structure.** More lines of tests than of product (verified).
- **Packaging not reproducible.** Dependencies are listed in many files; no lock file (workbench A8, not rechecked).
- **Records outgrew the product.** About 1,000 decision lines, 111 decision records, hundreds of design files (workbench A6). We counted 42 design files at the top of `.claude/design/` (verified); the workbench counts all levels.
- **One person in every role.** Developer, owner, user and reviewer (workbench A14).

Ask the audience: "Which of these would stop you from using or contributing?"

---

## 5. What we would like to add (3 min)

Key sentences:

- "**Maps.** A design exists for real geographic maps with a geometry library and plotnine. It is a proposal, not scheduled (design page of 2026-05-22). That page says the first claim that plotnine cannot do it was false."
- "**R and ggplot2 as a second plot engine,** and with it tree plots (ggtree) for isolate phylogenies with annotation strips. Exploratory only: nothing decided. For annotated phylogenies there is no good Python equal (design page, 2026-05-22)."
- "**Time series, alluvial and flow plots.** Planned, not built."
- "**dplyr as a second data engine,** eventually."
- "**Non-tabular data** such as trees. The scope is not defined."
- "**A recipe that runs without a person,** inside a pipeline or a workflow, and gives the same kind of result. An idea of Eve (2026-12-03, workbench); open: is it the recipe's steps only, or can a stored audit be replayed on new data?"
- "The redesign and these additions are being worked out together. A new engine must fit the engine boundary of block 3, so we decide them in that order."

Diagram 5: the order

```
 engine boundary (neutral thing, interface)  -->  second plot engine (R)
                                             -->  maps, trees, new plots
                                             -->  second data engine (dplyr)
```

---

## 6. Your ideas: open questions (4 min)

Put these to the audience. Write the answers down.

1. **Engines.** What should cross between the data engine and the plot engine: a table, a file, a query? Which second engine matters most to you: R and ggplot2, or dplyr?
2. **The recipe language.** YAML with formula strings, as now? Own, borrowed from an existing tool, or mixed? Which grammar would you trust for recipes written by others?
3. **Where you would run it.** Galaxy, a server, a laptop, a container? One user or many per instance? What do you need to see before you deploy it?
4. **Pipelines.** Do you want a recipe to run headless at the end of a workflow? Should a stored audit be replayed on new data, and what should happen to a step that no longer fits?
5. **Scope.** What would you drop from the app to make the code small? What would you keep at any cost?
6. **Plots.** Which three plot types or maps would you use at once?
7. **Audit.** Is a reason per decision enough? Would you want a second person to confirm?
8. **Review.** Would you review parts of the code? In which form: small libraries, a spec with tests, a short document?
9. **Hosting and licence.** Which repository is the public home? Under which licence? (Not settled; Eve decides.)
10. **Contributing.** What would make you add a recipe, a plot component or a connector?

Close with: "Thank you. The answers go into the renewal plan. Nothing starts before Eve says go."

---

## Not verified (read this before the meeting)

- The numbers of the workbench (66,000 or 68,000 lines, 144 reactive values, 15 weaknesses) are its own counts, not rechecked here. Only the line counts, the number of libraries, the 93 marked places, the empty workflow files and the engine table were checked on 2026-12-04.
- The risk register (`docs/UML/risks_and_technical_debt.md`) is dated 2026-11; its numbers (for example the 61 outdated packages) are not rechecked.
- The weakness register is a proposal that Eve approved temporarily and will review; the direction "rewrite with reuse" is hers (2026-12-04) with details open.
- No slide material was made. Diagrams are in text so that you can redraw them.
