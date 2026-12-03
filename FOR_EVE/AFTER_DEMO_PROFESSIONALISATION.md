# After the demo: making SPARMVET_VIZ professional software (thinking notes)

Written 2026-12-03 from a talk with Eve. Status: **THINKING ONLY.** Nothing in this file is decided, and nothing is
touched, moved or renamed before the demo (Eve's rule). After the demo: first a thorough examination of what needs to be
done, then a plan for how to do it. This file keeps the questions so that nothing is lost.

## 1. What Eve wants (her points, grouped)

1. **A professional app, built by a team.** Today one deployer; soon several. Bugs fixed fast, new deployments pushed fast.
2. **A clean repository.** Too many unrelated files and too many commits (3,952 on 2026-12-03). Only what is needed, in the
   right place.
3. **Clean design and decisions.** Better organised, and containing only the information that is needed.
4. **Rules for Claude development** put in order too.
5. **A place for Eve's own notes** (where should they live?).
6. **Reusable libraries.** `transformer` and `viz_factory` become independent libraries, own repositories (Eve expects to
   use git submodules; see 4, workstream C). Possible renaming by engine, for example `transformer_python_polars` and
   `viz_factory_python_plotnine`.
7. **The app refactored so that it can take different engines** for transformation and plotting (stage 0 exists: engine
   marks and `.claude/design/engine_boundary_map.md`; the stages that move code are not decided).
8. **Several deployments:** container first; Posit Connect wanted by a colleague; Galaxy/IRIDA is already in the design.
9. **"Things I do not think about now."** A gap list is part of the examination (workstream H).

## 2. What was measured on 2026-12-03 (facts, `dev` branch)

| Fact | Value |
|---|---|
| Commits | 3,952 |
| Tracked files | 3,709; `.claude/` alone holds 1,804 (design 967, logs 424, outdated 279) |
| `.git` size | 135 MB |
| Libraries | 9 (`blueprint_arch`, `connector`, `id_reconciliation`, `ingestion`, `test_lab`, `transformer`, `utils`, `viz_factory`, `viz_gallery`); each has a `pyproject.toml` |
| Code vs tests | `app/`: about 35k lines of code, 75k lines of tests. `utils`: 14k lines (the biggest lib; 373 imports from `app/`). `transformer`: 2.5k lines, 6.3k lines of tests. |
| Library imports | `transformer` and `viz_factory` import only themselves and `utils`: they are close to extractable. |
| Heavy tracked files | `docs/UML/app.mdj` 3.9 MB; test data duplicated in `testing/data` and `libs/transformer/tests/data`; a 1 MB scratch log in `.claude/logs` |
| Agent rules loaded every session | `CLAUDE.md` 23 KB + 21 rule files = about 500 KB |
| Decision records | `architecture_decisions.md` 516 KB (111 ADRs); `decision_ledger.md` 1.09 MB (about 1,000 lines) |
| Posit Connect groundwork | `manifest.json`, `requirements-connect.txt`, `assets/scripts/bundle_connect.sh` exist |

## 3. Working idea, to be examined (NOT decided)

- **Separate the product from the development record.** The product repository holds code, tests, operator and developer
  documentation and the decisions still in force. The record (ledger, studies, logs, handoffs, FOR_EVE) lives elsewhere.
- **Release from a clean snapshot** instead of rewriting 3,952 commits in place; the current repository stays as the
  archive. Conventional Commits from then on.
- **The investigation comes before any move.** Read-only, one written result per workstream.

## 4. Investigation workstreams

Each ends in one written result in `.claude/design/studies/professionalisation_2026-12/` (proposed place). Open choices go
to the decision panel; the panel recommends, Eve decides.

| # | Question | Tag |
|---|---|---|
| A | **Target architecture.** What is an independent library and what stays in the app? Criteria first, then a verdict for each of the 9 libs, including how to split `utils`. | `[opus/high]`, scout first |
| B | **Engine abstraction.** The contract between the app and a transformation or plot engine; naming by engine; the places to move (builds on stage 0). | `[opus/high]` |
| C | **Packaging and consumption.** Separate repos are the plan. How does the app consume them: **git submodule**, versioned dependency (git tag or private index), or a uv workspace? Compare for a team, for CI and for Posit Connect. Eve's current expectation is submodules; the comparison decides, and Eve decides. Semantic versioning; how a lib fix reaches the app fast. | `[sonnet/high]` + research |
| D | **Deployment targets.** Container, Posit Connect, Galaxy/IRIDA: what each imposes (build, Python version, writable folders, auth, secrets); what must be configuration and not code. Check whether Connect accepts submodules and local paths (not verified). | `[sonnet/medium]` + research |
| E | **Team workflow.** Branching, PR review rules, CODEOWNERS, CI/CD, releases and hotfixes, rollback, changelog from Conventional Commits, dependency updates, security scanning. Aim: a bug fixed and deployed in hours. | `[sonnet/medium]` |
| F | **Repo content.** For every top-level folder: product, development record, or scratch. A keep / move / archive list. Onboarding documents for a new developer and a new deployer. | `[sonnet/medium]` |
| G | **Code and test audit,** one module at a time (Eve's "could I have written this?" check). Dead code, shims, duplicate tests. After A. | later |
| H | **Gaps.** Licences of dependencies; handling of colleagues' data on shared deployments; configuration and secrets; logging and monitoring; versioning of the recipe format (old recipes must keep working); who owns each library; support for the other deployers; the bus factor. | `[sonnet/medium]` scout |
| I | **Decisions and design organisation.** Today three sources: the ADR log (516 KB), the decision ledger (1.09 MB) and the design files (967 files). Questions: which decisions are still in force; one format and one place for ADRs (one file each, a status field, superseded ones archived); a short "what is true now" view per user space; what the ledger is for after cleaning (an audit trail of Eve's words, kept in the record, not in the product). | `[opus/high]` |
| J | **Rules for Claude development.** About 500 KB of rules are loaded in every session, mixing three things: (1) rules every contributor needs (code standards, boundaries, tests): they belong in the product repo as human documents (CONTRIBUTING, ARCHITECTURE); (2) rules for how agents work (coordinator, panels, channel, Eve's vocabulary): the development record; (3) the history of decisions inside the rule files. Questions: what an agent needs for each kind of task (load by task, not everything); a short `CLAUDE.md`; a test that rules do not contradict each other. | `[opus/high]` |
| K | **Where Eve's own notes live.** Candidates: a private dev-notes repository; `my-mentoring` (learning notes); a git-ignored folder. Until this is decided, `FOR_EVE/` stays where it is. | `[sonnet/low]` |

Order: A and B decide most of the rest. C and D can run in parallel with them. E, F, I, J and K are independent. G comes
after A. H runs once at the start and once at the end.

## 4b. Modularisation: first sketch for workstream A (added 2026-12-03; a starting point to test, NOT a design)

What was measured (file counts, lines and Shiny imports only; coupling between modules was NOT measured yet):

- `libs/utils` has 51 modules and 14k lines. It is not "utilities": the big ones are the **recipe model** (`recipe_check` 1,470
  lines, `recipe_graph`, `lineage_walk`, `lineage_data`, `recipe_tiers`, `audit_copy`, `id_completion`, `formula_check`, the
  migrations). It is the core of the app under a generic name, and every other lib and the app depend on it.
- `app/modules` has 73 files and 18k lines, and only 8 of them import Shiny. About 65 files (sessions, audit run and log,
  orchestrator, cache keys, data-import check, export logic) are logic with no UI, sitting in the app.
- `app/handlers` has 15k lines; three files hold 9k of them (`home_theater` 3.5k, `blueprint_handlers` 2.9k, `export_handlers` 2.7k).

Candidate layers (the dependency rule: arrows point inward, nothing in an inner layer imports an outer one):

| Layer | Content today (where) | Possible form |
|---|---|---|
| 1. Recipe core (engine-neutral) | the recipe model in `utils`: format, check, graph, lineage, ids, audit copy, migrations | one library with a stable, versioned contract; recipes must keep working across versions |
| 2. Engine ports and adapters | `transformer`, `viz_factory`; engine-specific parts of `utils` (Polars/plotnine names, `step_effects`, engine key migration) | `transformer_python_polars`, `viz_factory_python_plotnine`; the app asks for an engine through the port of layer 1 |
| 3. Application services (no UI) | about 65 files of `app/modules` | a headless library: runs a session, an audit, an export without Shiny; testable and usable by a CLI or a batch job |
| 4. UI (Shiny) | `app/handlers`, the 8 Shiny modules, `ui.py`, `server.py` | one package per user space (HOME, BLUEPRINT, GALLERY, TEST_LAB), mounted only when its app features flag is on (already the rule, ADR-071) |
| 5. Deployment shells | container, Posit Connect, Galaxy | thin entry points plus configuration; no logic |
| Optional tools | `test_lab`, `blueprint_arch`, `id_reconciliation`, `viz_gallery` | separate optional packages, not needed in a minimal deployment |

Criteria to judge each cut (to agree in workstream A): reason to change (cohesion), who reuses it, release speed it needs,
what a deployment must carry (size on Posit Connect), whether it can be tested alone.

Cautions:
- Cutting too early gives a **distributed monolith**: libraries that must always be released together, with the cost of
  several repos and none of the benefit. Proposed order: first enforce the boundaries inside the one repository (a test or
  lint rule on imports, for example `import-linter`), then cut repositories along boundaries that have held. `transformer`
  and `viz_factory` are already nearly clean, so they can go first.
- The contract between the app and each engine library needs **contract tests**, run in both repositories.
- The three 3k-line handler files and `wrangle_studio.py` (2.3k lines) are the first candidates for a split inside the app.

## 5. Open questions for Eve (answer after the demo)

1. Which of A to K are a must before the first deployment by a second person, and which can wait?
2. Who are the other deployers, and does the Posit Connect deployment have to exist at the first release or later?
3. Is the plan to keep one private development repository and publish a clean product repository, or to clean this one?
4. Names of the libraries (`transformer_python_polars` and so on): decide in workstream B, or earlier?

## 6. Next step

After the demo: Eve says "go" and a coordinator session writes `PLAN.md` and the briefs for A to D (read-only), then E to K.
