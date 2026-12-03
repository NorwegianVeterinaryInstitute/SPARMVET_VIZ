# After the demo: making SPARMVET_VIZ professional software (thinking notes)

Written 2026-12-03 from a talk with Eve. Status: **THINKING ONLY.** Nothing in this file is decided, and nothing is
touched, moved or renamed before the demo (Eve's rule). After the demo: first a thorough examination of what needs to be
done, then a plan for how to do it. This file keeps the questions so that nothing is lost.

**Snapshot warning (Eve, 2026-12-03): the demo is not finished, so the code keeps changing.** Every number in this file
(sections 2, 4b, 4d) is a snapshot of 2026-12-03 and must be measured again after the demo, before any plan rests on it. The
commands that produced them are in appendix A, so that the measurements can be repeated the same way. The demo can also change
the needs (R), the state of HOME (M) and the list of what is built, so the whole file is re-read after the demo, not only the numbers.

**Scope rule (Eve, 2026-12-03): this file is the ONLY place for the cleanup and professionalisation work, and it is kept apart
from the demo work.** The demo work lives in its own files (`.claude/tasks/tasks.md`, `FOR_EVE/QUESTIONS.md`, the handoff, the
agent channel, the decision ledger) and nothing from this file is copied there until Eve says "go". An idea about cleanup that
turns up during the demo work is not acted on and not put in the demo files: it is added as one line to section 7 (the parking
lot) of this file.

**This file holds three things:** the **plan** (sections 3, 4, 4b, 4c, 6), the **questions** to answer (section 5) and **how to
do it** (the methods of 3d, 4d to 4h and appendix A).

**Contents.** 1 goals; 2 measurements; 3 working idea; 3b needs before architecture (R); 3c major lines, the new model, the agent's
role; 3d what the process needs (P); 3e developer versus user; 3f the digital pilot; 3g and 3h words, configuration and
deployment; 4 the workstreams P to M; 4d component dossier; 4e placement rules; 4f decoupling of logic and UI; 4g reusability by
recombination; 4h missed cases and how to write modular chunks; 4b and 4c modularisation sketch and warnings; 5 register of
questions to answer; 6 draft plan in phases; 6b how to run the planning sessions; 6c weaknesses of the agent and countermeasures; 6d the planner agent; 6e the workbench repository; 7 parking lot; appendix A measuring commands.

## 1. What Eve wants (her points, grouped)

1. **A professional app, built by a team.** Today one deployer; soon several. Bugs fixed fast, new deployments pushed fast.
2. **A clean repository.** Too many unrelated files and too many commits (3,952 on 2026-12-03). Only what is needed, in the
   right place.
3. **Clean design and decisions.** Better organised, and containing only the information that is needed.
4. **Rules for Claude development** put in order too.
5. **A place for Eve's own notes** (where should they live?).
6. **Reusable libraries.** `transformer` and `viz_factory` become independent libraries, own repositories (Eve expects to
   use git submodules; see 4, workstream C). Possible renaming by engine, for example `transformer_python_polars` and could be engine names also engine_python_polar
   `viz_factory_python_plotnine`.  engine_python_plotnine (as given in the data analysis recipes)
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

## 3b. Principle: needs and vision before architecture (Eve, 2026-12-03)

Eve: part of the preparation is to clarify what she really wants: the needs, the vision for the app, the features for
different kinds of users. Sometimes what one asks for is not what one needs. The aim is a professional software that does
not have to be redesigned or refactored again afterwards.

- **Order of work:** users and needs (R) -> vision and priorities -> quality requirements -> architecture drivers ->
  architecture (A, B, L, M) -> plan. Today the app was built feature by feature, from requests; the examination reverses
  this once, so that the architecture follows from the needs.
- **Ask about the problem, not the solution.** For every "I need X": what are you trying to do, what happens today, what
  goes wrong, how often, for whom? Sort each statement as a need, a feature or a solution. A solution that arrives first
  (for example "a second panel") is kept, but it is checked against the need behind it.
- **Evidence beyond Eve's own view:** the demo (what people do, hesitate on, never use), colleagues who will deploy or use
  it, the existing records (the demo requirements in `FOR_EVE/`, the requirement diagram in `docs/UML/diagrams/`, and the
  ~1,000 decisions of the ledger, which hold many stated needs mixed with solutions), and small prototypes where a need is
  unclear.
- **Different users, different features.** The app already has 8 app features files, so the need for different feature sets
  was seen once; R makes it explicit (which role needs which features, and why).
- **What "no more redesign" can honestly mean.** Nobody gets the design right once: needs change. The achievable aim is to make
  change cheap: put the boundaries where change is likely (a list of what is likely to change, from R), keep contracts
  stable (the recipe format, the engine ports), keep decisions with their reasons, keep tests. Designing everything in
  advance fails too; a thin first slice (a walking skeleton, the guiding principle of this project) tests the assumptions early,
  for example one minimal deployment given to a colleague.
- **Learning link (Eve's goals):** DES-02 to DES-04 (modelling with requirements in StarUML, requirement IDs carried into
  diagrams, code and test names). This is real work to practise them on.

## 3c. The major lines first, the model, and the agent's role in R (Eve, 2026-12-03)

- **Cheap change needs the major lines first.** Eve agrees, with this condition: change is cheap only when the big lines are
  clear (users and roles, vision, the quality requirements, the system context, the main parts and what flows between them).
  R therefore ends with the major lines, and no detail below them is designed before they are agreed. Detail follows
  after the architecture (A, B, L, M), part by part.
- **A new, clean StarUML model (later).** The model is the shared picture of those major lines. Proposal: a NEW model file
  built from R and the architecture (requirements first with IDs, then C4 context and containers, then components only
  where needed), built with the native StarUML API (rule of `modeling.md`: no Mermaid shortcut). The current model
  `docs/UML/app.mdj` (3.9 MB, with old words, see `QUESTIONS.md` item 33) stays as an archive and a source of facts; it is not
  edited now and not copied wholesale. The licence question (`QUESTIONS.md` item 47) must be settled before the new model is
  built.
- **How the agent helps in R** (the agent structures; Eve and the users decide):
  1. one question at a time, about the situation and the problem first, never a solution first;
  2. says back what it understood in plain words and asks "is that right?" before writing anything down;
  3. sorts each statement into need, feature, solution, constraint or quality requirement, and says which;
  4. points out when two statements contradict, or when a stated solution may not meet the stated need (and argues why,
     then Eve decides);
  5. never guesses: what is unclear stays a question in the list, with an owner;
  6. keeps the running picture in two places: a numbered needs list and the model (a diagram shown back to Eve at each
     round), so that she can see her own thinking and correct it;
  7. keeps the open questions apart from the decided points, with dates.
  Session form: short rounds (one theme each: one user role, one quality requirement, one deployment), each ending with
  what is now clear, what is still open, and what to ask the colleagues.

## 3d. Catching what we did not think of (Eve, 2026-12-03)

Eve: find out first what this whole process needs in order to succeed, build that into the process, and work with her on it.
This is workstream P. It runs FIRST (before R), is short, and is repeated at the end of every phase.

**Honest limit:** research alone cannot find what nobody has met. It finds what other projects already hit (the "known
unknowns" of the field). The rest is caught by four habits built into the process:

1. **Research of the field (read-only, with sources a reader can check).** How research and scientific software
   projects succeed or fail when they professionalise: research software engineering practice (RSE community,
   "best practices" and "good enough practices" for scientific computing, FAIR for research software, software maturity
   models); requirements work for research software; evolutionary architecture and how a rewrite or a split is done safely;
   quality models (ISO/IEC 25010 as the checklist of quality requirements); the guidelines of the target platforms (Posit
   Connect administration, Galaxy and IRIDA tool development); case studies of failed rewrites and of failed multi-repo
   splits. Output: a checklist of success conditions and of failure modes, each with its source.
2. **A pre-mortem.** Imagine it is twelve months from now and the project has failed. List why, before it happens (Eve, the
   agent, and colleagues separately, then merge). Each plausible reason becomes either a safeguard in the process or a
   question in R.
3. **An independent review of the plan** by agents and people that did not write it, each with a different view (an
   architect, a scientist, a user, a security person, someone who will have to deploy it); the plan is changed or the
   disagreement is recorded for Eve to decide. People outside this project (colleagues, an RSE community or a deployer of a
   similar tool) are asked where possible.
4. **A standing "not thought of" log and a check at every phase end.** One short file; at the end of each phase one question:
   what happened that we did not plan for, and what does it change in the next phase? A gate at the end of each phase says
   "done" only when the safeguards from 1 and 2 hold.

**Seeds for the pre-mortem (from this project's own facts; to confirm or drop in P, not conclusions):**
- **Time and capacity.** Eve works on this with no dedicated study time. A plan sized for a team that does not exist yet
  fails quietly. The process must fit the real hours, and say what it drops when hours are short.
- **Understanding the code (bus factor).** Much of the code was written by agents. A team-ready app needs people who
  understand it: the review rule "could I have written this, or only recognise it?" belongs in the process, and so do
  onboarding documents tested on a new reader.
- **Scientific validity across versions.** After a refactor, do the same data and recipe still give the same figures and
  tables? A set of "golden" results, kept and compared at every change, is probably the strongest safeguard against a silent
  change of results.
- **Data and policy.** Whose data it is, where it may be hosted, who approves a deployment (the institution's IT and data
  protection), and who administers Posit Connect. These can block a deployment months after the code is ready.
- **Ownership and support.** Who fixes a bug in a library used by three deployments, who answers the users, and what happens
  when the person who built a part is away.
- **Licences, security and secrets** of dependencies and deployments; **citation and versions** so that a published figure can
  name the version that made it (research software needs this).
- **Regulated or accredited use,** if results are used that way: what must be validated and documented. (Not known; to ask.)
- **The cost of the process itself:** the quota used by agents, and the risk of the plan growing larger than the work.
- **Scope creep and the demo effect:** new requests arriving during the examination; a rule for what is parked and how it
  is reviewed.

## 3e. Limits: software development vs the user (Eve, 2026-12-03: "I am both")

Eve is at the same time the developer, the owner of the requirements, a scientist who uses the app, a recipe author, the
deployer and the reviewer of her own audits. Mixing these roles is normal in a one-person project and becomes a problem when
a team arrives. Two different limits need to be drawn (both belong to R):

**1. The limit between people's roles ("hats"), in the process.**
- Name the hats: user (does an analysis), recipe author, auditor or reviewer, deployer or operator, developer, product
  owner (decides what is built and in which order).
- **One hat at a time.** Each session, request and decision says which hat it is for. The same sentence means different
  things in different hats: "this is too slow" (user) is not "this module is too slow" (developer).
- **Risks of the mix (to check in P and R):** requirements shaped by the developer's convenience or by the last problem met
  at the screen; a user test that proves nothing because the tester knows how the app works (the knowledge of the builder
  hides the confusion of a new user); decisions taken as the developer that should be the user's, and the other way round;
  the product owner and the reviewer being the same person who built it.
- **A real separation that costs little:** when Eve works as a *user* on real analyses, she uses a **released version in a
  stable environment** (production), not the `dev` branch where she builds. Development, testing and production are three
  places (environment separation). Today there is probably one.
- The ledger records decisions as Eve's; it could also say in which hat. People other than Eve (colleagues, deployers) are
  the ones who can test the user hat honestly.

**2. The limit inside the product: what a user may do without a developer.**
- Three kinds of change, to separate on purpose: **use** (analysis, audit, export), **configure** (recipes, app features
  files, deployment files, palettes, which is data and configuration and needs no release), and **develop** (new engine,
  new action or plot component, changed code, which needs a release and tests).
- A recipe is written in YAML and holds steps and formulas: recipe authoring is a kind of programming by users. Where does
  the app stop being "use" and start being "develop"? BLUEPRINT and TEST_LAB are developer-near tools, and the `developer` and
  `qa` app features files exist for this. R decides which hat each user space serves, and which features belong to which
  role.
- This limit is also an architecture line: what is extension through configuration (stable format, versioned, validated)
  and what is extension through code (libraries, engines). It decides the boundary between the app and the libraries, and
  what a deployer may change without asking a developer.
- **Agreed 2026-12-03 (Eve): a new feature is development.** It needs a release and tests. A new recipe is not a feature: it
  is configuration.

## 3f. The digital pilot: a second use case and the evidence source for R (found 2026-12-03)

Eve has a project that asks the same questions as R, from the user side: how the app could become usable for more users,
what it would need, and a roadmap. Files (all under `OBSWORK/10_ACTIVE_PROJECTS/INCUBATOR/`):
`01_Issues/Digital_pilot_sparmvet_viz_NVI.md` (issue INC-22, state "To Define" when read, due date 2026-05-15 already past),
and in `06_Docs/digital_pilots/`: `draft_sparmvet_viz_digital_pilot.md`, `SPARMVET_VIZ_difference_PowerBI.md`,
`DIGITAL_PILOT_PROJECT_mandat.md` (the call: up to 10 months, typically 25,000 to 75,000 NOK, short report at the end) and the
application drafts in `søknad/`. **Status (Eve, 2026-12-03): the first pilot (SPARMVET_VIZ, positioned against Power BI) was ACCEPTED**, so the field work with
the pilot partners is funded and the demo is part of it. The second pilot (AI validation) was not sent.

What it already says (from the draft and the issue):
- **Goal:** find the needs of different users, where the app helps them, its limits of usability, and which feature roadmap
  to prioritise (a need and market analysis plus a cost/benefit analysis of possible features). Outputs wanted: a general
  presentation of the system and a "best feature" roadmap.
- **Method:** work in depth with two pilot partners from other sections whose daily work is not known beforehand (both work
  with tabular data), have them try the app on their own or invented data of the same shape, and talk to more people about
  repeated tasks they wish they could visualise or explore.
- **Raw needs already noted** (to sort in R as need / feature / solution): monthly samples and counts of positives; tabular
  data produced daily by technicians and investigators with entry that is not validated; a question whether the app could
  serve as data entry; the limits of the LIMS and of Excel; template locations; whether non-bioinformaticians can use it.
- **The second pilot (not sent):** validating AI models (rules and audit to decide when a model can be trusted). Eve
  (2026-12-03): it will be **independent of the app**; similar work will come this year, so the text may be reused later.
  It is NOT a use case for the app and is not a source of requirements for R.
- **The positioning against Power BI:** auditable, reproducible research analysis versus dashboards; useful as part of the
  vision in R.

How it fits: the pilot is the field part of R (users, needs, limits, priorities) and the first real second use case for A
(what to extract first, what must be stable). The demo with potential users is its first data point. Capacity: the pilot has
its own deadlines and reporting, so P must count it in Eve's hours.

## 3g. Vocabulary: "deployment" and "configuration" are confused (Eve, 2026-12-03)

Eve sees confusion in the terms. Checked in the repo: **"deployment" has at least three meanings** and **"configuration"
covers at least four different things.** A shared vocabulary is part of R and I, and is fixed BEFORE the new model and the
new documents are written (the repository already keeps one vocabulary table, `CLAUDE.md` section 1, "user space" versus
"code module").

| Word today | What it means in different places |
|---|---|
| **deployment** | (1) the **act**: putting a release on a platform ("push a new deployment fast"); (2) the **place**: container, Posit Connect, Galaxy/IRIDA ("different deployments"); (3) the **file** `config/deployment/*.yaml` (data locations, branding and contact, default recipe, default app features, `app_features_override`); also "deployment context" in the docs and `SPARMVET_DEPLOYMENT` |
| **environment** | development, test, production (section 3e); but also the Python environment `.venv` and the environment variables |
| **configuration** | the deployment file; the app features file (`config/app_features/`, which features users see); the recipe (`config/data_analysis_recipes/`, the user's analysis); palettes and UI theme; environment variables (`SPARMVET_*`, secrets such as a token) |

The wider collection of confused words, the separation of the kinds of configuration and the way the words are fixed are in section 3h.

**Eve, 2026-12-03: these terms are decided during the refactoring**, not now. Until then the old words stay in use, and
the notes use "deployment" for the place or the act and "deployment file" for the file, saying which each time.

Proposal to examine (NOT decided; names are only candidates):

| Idea | Candidate word | Today's thing |
|---|---|---|
| What is produced and shipped | **release** (a versioned package: container image or Connect bundle) | not named |
| Putting a release somewhere (verb) | **to deploy** | "deployment" (act) |
| What it runs on | **platform** (container, Posit Connect, Galaxy/IRIDA) | "deployment" (place) |
| One running copy for a group of users | **instance** | "deployment" (place) |
| Settings of one instance: where data lives, branding, contact, defaults | **instance configuration** | the deployment file |
| Which features the users of an instance see | **feature profile** | the app features file |
| The user's analysis content | **recipe** (unchanged) | the data analysis recipe |
| Values injected at launch, including secrets | **environment variables** | `SPARMVET_*` |
| Dev, test, production | **stage** (to avoid "environment") | not named |

Who owns what (links to the hats of 3e): the deployer owns the instance configuration, the product owner decides the
feature profiles, the recipe author owns recipes, a developer owns the release. Secrets live only in environment variables,
never in a file.

## 3h. Separating configuration, content and deployment, and fixing the words (Eve, 2026-12-03)

Eve: configuration and deployment must be separated, and the vocabulary clarified so that words are not mixed from place to place.
She is not (yet) a professional and needs help with this: the agent explains each term in plain words when it is used and
adds it to the glossary of `my-mentoring` (`glossary.md`), with resources to read (`resources.md`). The words themselves are
decided during the refactoring (3g); this section collects what must be settled by then.

**A. The professional idea behind the separation (names to learn).**
- **Build, release, run** (a stage model, from "The Twelve-Factor App"): *build* turns the code into a package (a container
  image, a Connect bundle); a *release* is that package plus one instance's configuration, with a number; *run* starts it. The same
  build is used for test and production, **only the configuration differs.** This is what makes a deployment fast and safe, and a
  rollback possible (start the previous release).
- **Configuration is everything that differs between installs, kept apart from the code** (not inside it, not in the product
  repository when it belongs to one instance). **Secrets** (tokens, passwords) are configuration of the strictest kind: environment
  variables or a secret store, never a file in git (this project's rule 3 of `CLAUDE.md` section 8 already says so).
- **Defaults and overrides:** one documented order (for example environment variable over instance file over built-in default),
  checked at start: a wrong or missing value stops the app with a plain message (the validators exist already).

**B. At least six kinds of "configuration" are mixed today; they have different owners and lifetimes** (to confirm in R):

| Kind | Owner | Changes | In the repository today | Question |
|---|---|---|---|---|
| Packaging (dependencies, Python version, build) | developer | per release | `pyproject.toml`, `requirements-connect.txt`, `manifest.json` | one source for all platforms? |
| **Instance configuration** (data locations, branding, contact, defaults, platform settings) | deployer | per install | `config/deployment/` (templates, a Connect template; the dev fallback is in `testing/`) | where does each deployer keep theirs? Not in the product repo |
| **Feature profile** (which features users see) | product owner or admin | per release or per instance | `config/app_features/` (8 files) | a product decision or an instance setting, or both? |
| **User content** (recipes, sessions, data, exports) | user, recipe author | daily | recipes in `config/data_analysis_recipes/` (inside `config/`); sessions in the app folder | a recipe is content, not configuration: should it live apart from `config/`? |
| **Secrets** | operator | rarely | environment variables only (`SPARMVET_IRIDA_TOKEN` and others) | which secret store on each platform? |
| Presentation assets (theme, palettes, sidebar slot lists) | developer or instance | per release or per instance | `config/ui/`, `config/palettes.yaml` | is the CSS configuration or code? |

**C. Words that collide today** (found in the rules and the code; each needs one meaning, or two different words):

| Word | Meanings found |
|---|---|
| deployment | the act, the place (container, Connect), the file (3g) |
| environment | development / test / production; the Python `.venv`; the environment variables |
| configuration | the six kinds above |
| session | a session of the app (a register of a recipe on its data) **and** a Claude agent session (coordinator, builder); the word search on "session" counts both |
| module | a Python file ("code module", `CLAUDE.md` section 1), a feature or capability, and the parts named in the planned structure |
| workspace / user space / panel / theater | HOME, BLUEPRINT, GALLERY, TEST_LAB are "user spaces" in `CLAUDE.md` but `workspaces:` in the app features files and the slot registry |
| template / recipe / copy | the list says "data analysis template", the files say recipe, the session holds a "copy of its template", the export an "audit recipe" |
| tier / place / level / step | T1, T2, T3 as tiers, as places for an audit step, and "Level N" in the lineage map |
| library / package / engine / adapter | `libs/*` are called libraries; the engine entry files are adapters; a "package" is the installable unit |
| audit | audit mode, an audit step, an audit recipe, an audit log, and the scheduled "audits" of code hygiene |

**D. A ladder of names for the size of a piece of code** (so that "module" stops meaning four things; candidates for 4e):
function, **file (Python module)**, **package** (a folder of files with one purpose), **library** (a package that can be
installed and versioned on its own), **capability** (what a user or another part can ask it to do), **service** (a capability
with a stable interface), **application** (what a user starts), **platform** (where it runs), **instance** (one running copy for
a group of users).

**E. How the words get fixed, and stay fixed** (the formal name is "ubiquitous language", from domain-driven design):
one glossary file in the product repository (one definition for each term, the words *not* to use, an example); the same words
in the code, the configuration keys, the documents and the screens; the glossary is checked when a word appears in the UI or
a file name (a test can look for the banned words, as `audit_old_words.py` already does for retired configuration words).
Renaming is part of the refactoring, done once, with the migration helpers the project already uses for key names.

## 4. Investigation workstreams

Each ends in one written result in `.claude/design/studies/professionalisation_2026-12/` (proposed place). Open choices go
to the decision panel; the panel recommends, Eve decides.

| # | Question | Tag |
|---|---|---|
| P | **What the process needs to succeed (comes before R; repeated at the end of every phase; see 3d).** Research of the field with checkable sources (research software practice, FAIR for research software, quality model ISO/IEC 25010, evolutionary architecture, safe rewrites and splits, case studies of failures, the guidelines of Posit Connect and Galaxy/IRIDA); a pre-mortem; an independent review of the plan from several views; a standing "not thought of" log and a gate at each phase end. Output: a checklist of success conditions and failure modes, safeguards built into the plan, and the questions they add to R. | `[sonnet/high]` + web research; review by `[opus]` panel |
| R | **Needs, vision and users (comes FIRST after P, before A, B, L and M; see 3b).** Who the users are (roles: scientist who explores, recipe author, auditor or reviewer, deployer, developer) and what each is trying to do, and the limits between the roles and between use, configuration and development (see 3e; Eve is several of them); the needs behind the requests ("I need X": what is the situation, what happens today, what goes wrong?); a one-page vision (for whom, which problem, what the app is NOT); the features per role, prioritised; the quality requirements (reproducibility, auditability, scale, security and data handling, deployability, maintainability, team size). Output: vision, user roles, a numbered needs list, quality scenarios, and a short list of **architecture drivers** that A, B, L and M must satisfy. | `[opus/high]`, Eve decides; interview style, one question at a time |
| A | **Target architecture.** What is an independent library and what stays in the app? Criteria first, then a verdict for each of the 9 libs, including how to split `utils`. | `[opus/high]`, scout first |
| B | **Engine abstraction.** The contract between the app and a transformation or plot engine; naming by engine; the places to move (builds on stage 0). | `[opus/high]` |
| C | **Packaging and consumption.** Separate repos are the plan. How does the app consume them: **git submodule**, versioned dependency (git tag or private index), or a uv workspace? Compare for a team, for CI and for Posit Connect. Eve's current expectation is submodules; the comparison decides, and Eve decides. Semantic versioning; how a lib fix reaches the app fast. | `[sonnet/high]` + research |
| D | **Deployment targets.** Container, Posit Connect, Galaxy/IRIDA: what each imposes (build, Python version, writable folders, auth, secrets); what must be configuration and not code. Check whether Connect accepts submodules and local paths (not verified). | `[sonnet/medium]` + research |
| E | **Team workflow.** Branching, PR review rules, CODEOWNERS, CI/CD, releases and hotfixes, rollback, changelog from Conventional Commits, dependency updates, security scanning. Aim: a bug fixed and deployed in hours. | `[sonnet/medium]` |
| F | **Repo content.** For every top-level folder: product, development record, or scratch. A keep / move / archive list. Onboarding documents for a new developer and a new deployer. | `[sonnet/medium]` |
| G | **Component review, one functionality at a time (see 4d).** For each functionality (sessions, audit, export, data import, lineage, recipe check, orchestrator and cache, Gallery, BLUEPRINT, TEST_LAB and so on) a "dossier": where its code is spread, how it is organised, what it owns, how it connects to the others, what protects it, and a verdict (keep, move, split, merge, rewrite). Includes Eve's "could I have written this?" check, dead code, shims and duplicate tests. Pilot on one functionality (sessions) to fix the template, then the others. After A and R. | `[sonnet/high]` scouts, verdicts by `[opus]` panel |
| H | **Gaps.** Licences of dependencies; handling of colleagues' data on shared deployments; configuration and secrets; logging and monitoring; versioning of the recipe format (old recipes must keep working); who owns each library; support for the other deployers; the bus factor. | `[sonnet/medium]` scout |
| I | **Decisions and design organisation.** Today three sources: the ADR log (516 KB), the decision ledger (1.09 MB) and the design files (967 files). Questions: which decisions are still in force; one format and one place for ADRs (one file each, a status field, superseded ones archived); a short "what is true now" view per user space; what the ledger is for after cleaning (an audit trail of Eve's words, kept in the record, not in the product). | `[opus/high]` |
| J | **Rules for Claude development.** About 500 KB of rules are loaded in every session, mixing three things: (1) rules every contributor needs (code standards, boundaries, tests): they belong in the product repo as human documents (CONTRIBUTING, ARCHITECTURE); (2) rules for how agents work (coordinator, panels, channel, Eve's vocabulary): the development record; (3) the history of decisions inside the rule files. Questions: what an agent needs for each kind of task (load by task, not everything); a short `CLAUDE.md`; a test that rules do not contradict each other. | `[opus/high]` |
| K | **Where Eve's own notes live.** Candidates: a private dev-notes repository; `my-mentoring` (learning notes); a git-ignored folder. Until this is decided, `FOR_EVE/` stays where it is. | `[sonnet/low]` |
| L | **Simplification: is the app too convoluted?** Eve's worry (2026-12-03): the app may be too complex and some code may need to be rewritten. Method, read-only: (1) a **feature inventory** per user space (what a user can do; which flags gate it; what is used in the demo and in a real deployment), to find what is not needed for a first deployable product; (2) **measures of complexity** (module size, functions that are long or deeply branched, import graph, circular imports, number of reactive values and states, number of ways to do the same thing) so that the worst places are named from numbers and not from feeling; (3) **concept count**: tiers, places, sessions, registers, audits, trials, flags, app features files, deployments: which concepts a new developer must learn, and which could be merged or removed; (4) **a verdict per module: keep, refactor, or rewrite**, with the reason, the tests that protect it and the effort. The question "what is the smallest app that does the job well?" comes before "how do we split it?", because splitting a convoluted design only spreads the convolution over several repositories. | `[opus/high]`, scout and metrics first |
| M | **The HOME model of working (Eve, 2026-12-03: she is considering changing the Exploration / Audit separation, or building a new independent panel).** A decision to take on paper, before any refactoring of HOME. Questions: what exactly is the pain (the interaction, or what an audit step means and what is exported)? A replacement of HOME or a second way of working beside it (Eve's leaning, 2026-12-03: probably a second way of working)? Which recorded decisions it reopens (D-0016, D-0019, D-0310, D-0327 and the audit entries of the ledger; reopening is allowed, on purpose and recorded)? Which parts of the audit domain change in meaning (audit copy, trial, log, export) and which only in presentation? Evidence to use: what the demo shows (where people hesitate, what they ask for, what they never use). | `[opus/max]` panel (new user-space design) |

Sequencing of the HOME change (proposed, not decided): (1) decide the model on paper in M, early, because it sets what L
keeps and what it rewrites; (2) after the demo, freeze the structure of HOME (bug fixes only) until M is decided; (3) refactor
the lower layers first, bottom-up (recipe core, engines, headless services), after separating changes of meaning from
changes of presentation; (4) build the new HOME or panel on the cleaned services, next to the old one, gated by an app
features flag (user spaces are already independent, ADR-071), then switch and delete the old one. The first deployment can
ship with the current HOME, so the redesign never holds up "fix bugs fast, deploy fast". Refactoring the current HOME
handlers before M is decided would probably be wasted work.

Order: **P comes first** (short), then **R**: what the users need decides what the architecture must support. Then A and B decide most of the
rest, and **L and M come with them**: what is simplified or removed changes what is worth moving. C and D can run in parallel. E, F, I, J and K are independent. G comes after A and L. H runs once at the start and
once at the end.

## 4d. The component dossier (Eve, 2026-12-03: investigate each functionality closely: is the code spread, how is it organised, should it be reorganised)

Method for workstream G, read-only, one dossier per functionality, the same template for all so that they can be compared:

1. **Purpose:** what it is for, which users and which needs of R it serves.
2. **Spread map:** every file that holds a part of it: logic, UI wiring (handlers), storage format, tests, documents and
   decisions. Found by imports and searches, not by file names alone.
3. **What it owns:** files it writes, formats, caches, reactive values; who else reads or writes them (one owner per piece of state).
4. **Interfaces and layer:** what it offers, what it calls, which layer it sits in (recipe core, engines, application
   services, UI); imports that go the wrong way (an inner layer knowing an outer one); circular imports.
5. **Logic quality:** the same logic in two places, functions that live in the wrong module, dead code, shims, tombstones.
6. **Tests:** what protects it, what does not, tests that are tied to the present design and would need rewriting.
7. **Decisions and documents:** which ADRs and decisions are in force, which contradict each other or the code.
8. **Complexity:** size, branching, number of concepts and states a reader must hold.
9. **Verdict:** keep, move (to which layer or library), split, merge, or rewrite; why; effort; risk; what must come before.
10. **Links:** which other dossiers it depends on, to fix the order of the work (bottom-up).

Pilot: **sessions.** A first look (file names, imports and word counts only; leads to check, NOT findings):
- The main session code is in 4 files of about 3,000 lines (`session_manager` 1,355, `session_handlers` 972, `session_register`
  636, `audit_session_save` 66), plus `data_import_session` and `session_growth`.
- 14 non-test files import the session modules, among them `orchestrator`, `cache_keys`, `bootloader`, `server` and several
  handlers. Whether the low-level data code should know about sessions at all is a question for item 4.
- A comment in `libs/utils/src/utils/join_keys.py` says the HOME audit asks the same question through
  `session_manager.extract_primary_keys`: join-key logic may live in two places (item 5).
- 35 test files are about sessions. A crude word search finds "session" in 435 of the 967 design files (the word is also
  used for agent sessions, so this number is noisy).

Order of work: sessions first as the pilot, review of the template by Eve and a panel, then the other functionalities in
parallel (scouts, read-only, at most 3 or 5 at once under the agent rules), then a matrix "functionality by layer" that
shows the whole picture and feeds A, L and M.

## 4e. Where logic lives: placement rules and the complete placement table (Eve, 2026-12-03: for the whole project; find the best logical solution)

Sessions was only an example. The dossiers (4d) cover EVERY functionality of the project, and they all answer one question:
**where should this logic live, so that it is correct, reusable and easy to find?** To answer it the same way everywhere, the
rules of placement are written first, then applied.

1. **Placement rules (written and agreed before any verdict).** A piece of logic belongs where its reason to change is. Draft
   questions, in order: does it need a UI (then it is UI, and nothing else may import it)? Does it name an engine (then it is
   an engine adapter)? Does it define or check the recipe, the audit or the lineage independent of any engine (then it is the
   core)? Does it orchestrate steps for a user action without a UI (then it is an application service)? Is it needed by only
   one functionality (then it stays with that functionality, not in a shared "utils")? Is it shared by two or more (then it
   moves to the lowest layer that all of them may import)? A shared "utils" with no owner is the thing to avoid.
2. **Organise by layer or by feature? A real choice for workstream A.** Today the code is by layer (handlers, modules,
   libs), so one functionality is spread across all of them (sessions is). Organising by feature keeps one functionality's code
   together and easier to change, but can weaken reuse of the lower layers. A likely compromise to examine: reusable libraries
   by layer (core, engines, application services), the app organised by feature (one package for each user space, and each
   functionality's UI next to its tests). Candidates are compared against the criteria of 4b by a panel; Eve decides.
3. **What makes logic reusable (a checklist for the libraries):** no UI import; no hidden global state (inputs and outputs are
   explicit); one stable public interface (what is exported, everything else is internal); tested alone; documented for a user
   who has not seen the app; a version number and a rule for what counts as a breaking change; proven by a second consumer
   (a command-line use, a batch job, or the second project). A piece of logic that fails the checklist is not ready to leave
   the repository.
4. **A complete placement table.** One table that lists every code file (and every test and document that belongs to a
   functionality) with: functionality, layer today, layer and package it should be in, verdict (keep, move, split, merge,
   delete, rewrite), order, and the dossier that decided it. Nothing is left without a row, and no file has two homes. It is
   the plan for the moves and the check afterwards that all moves were made.
5. **A rule of predictability.** A new developer should be able to guess where a piece of code lives from its name and its
   job. The structure is judged by that test, on a person who has not seen the code (workstream P, independent review).
6. **"Best solution" means: the best that can be shown against stated criteria, not the perfect one.** Two or three
   structures are compared on the same criteria (change cost, reuse, clarity, deployment size, effort to reach it); the table
   shows the trade-offs; the choice and its reasons are recorded as an ADR in the new format (workstream I).

## 4f. How decoupled must logic be to be reusable? Can another UI use the same libraries? (Eve, 2026-12-03)

**The ladder of decoupling** (each level needs the one before; the level needed depends on the kind of reuse):

| Level | What it means | Needed for |
|---|---|---|
| 0 | Logic sits inside UI callbacks (reads `input.x`, writes `output`) | nothing: not reusable |
| 1 | **Importable without the UI framework** (no Shiny import) | a command line, a batch job, a test |
| 2 | **No hidden state:** everything it needs comes in as parameters; no reactive values, no session object, no module-level singleton | a second UI, or two users at once |
| 3 | **Plain data in and out** (tables, dataclasses, dicts), a small stable public interface, no UI objects in return values | a different UI that behaves differently |
| 4 | **Own package:** declared dependencies, version number, tests that run alone | use from another repository |
| 5 | **Contract tests** run by each consumer | several repositories that change separately |

Rule of thumb: the libraries and the headless application logic need level 3 to serve a different UI; level 4 and 5 only
matter when code leaves the repository.

**Evidence measured on 2026-12-03** (imports and file reading only; behaviour was NOT tested; see the snapshot warning):
- `libs/*/src`: **no file imports Shiny.** The libraries are at level 1 (levels 2 and 3 are not checked).
- `app/modules`: 9 of about 73 files import Shiny (the UI-helper classes `wrangle_studio`, `gallery_viewer`,
  `test_lab_studio`, `info_view`, `help_registry`, `notification_utils`, `plot_issue_reporter`, `flush_now`, and
  `orchestrator_helpers`, which only uses one Shiny exception type). The rest, including `orchestrator`, `cache_keys`, the session
  and audit modules, is Shiny-free. No module imports a handler (the direction is right).
- **A headless path already runs the engine:** `assets/scripts/gallery_previews.py`, `golden_baseline.py` and
  `recipe_pictures.py` use the orchestrator and the plot rendering without the UI.
- **Logic also lives in handler files.** `export_handlers.py` has 45 functions, only 12 of them Shiny-decorated; tests import
  from it 30 times (for example `audited_frame`, `plot_content_rules`). `home_theater.py` has 157 functions, 81 decorated.
  `opening_handlers` imports `recipe_gate_handlers.view_data_status`. Reusing such logic means importing a Shiny handler file.
- **Likely missing layer (a lead, to confirm in the dossiers):** the engine and the audit computations are headless, but the
  *workflows* (choose a place, try a step, check the places, add a step place by place, recompute what is pending; restore
  a session; the opening of a recipe) seem to be held as state in reactive values inside the handlers. A different UI could
  reuse the computations but would have to rewrite those workflows. These are the "application services" of 4b, layer 3.

**Where the mechanisms of the UI are** (from `rules_app_structure.md` and the file layout; to be checked in the dossiers):
`app/src/server.py` (shared state and the calls to the handlers), `ui.py` (static shell) and `bootloader.py` (configuration,
flags, one singleton); `app/handlers/` (the reactive wiring, about 15k lines, `home_theater.py` the largest); `app/src/www/*.js`
and `config/ui/theme.css` (browser behaviour and style); `config/app_features/` and `config/ui/sidebars/` (which panels exist, the
slot registry); `home_state` and the reactive values (the shape of the state, section 13 of the UI contract).

**Link to M:** a "second way of working" next to HOME is exactly a second UI on the same engine. The test of success for the
refactoring is therefore concrete: a small second front end (for example a command-line run of a recipe with an audit
step, or a minimal second panel) that uses only levels 1 to 3 and imports no handler.

## 4g. Reusability by recombination: scenarios, variation axes and the size of a chunk (Eve, 2026-12-03)

Eve's question: find the right level of "code chunk" so that parts can be reused and recombined, and still work together.
Examples she gave: a new UI; a different type of deployment; a new or a different engine; "I want this functionality and not
that one". The method: **let the scenarios decide where the chunks end.** A chunk boundary is right when the scenarios that
must be possible can be done by changing ONE chunk (or adding one) and touching nothing else.

**1. Change cases (scenarios), a list made in R and kept up to date.** Each is a sentence: "someone wants X; what must they
touch?". Starting list from Eve: (a) a second UI that works differently; (b) a deployment on another platform (Posit
Connect, Galaxy/IRIDA) or another kind of instance; (c) a new data engine or plot engine; (d) an install with some
functionalities and without others; (e) another project that reuses the engines or the recipe model; (f) a command-line or
batch run with no UI. R and the pilot (3f) will add more, from the users.

**2. The variation axes behind them, and what exists today** (read from the repository on 2026-12-03; behaviour not tested):

| Axis | Mechanism today | Gap |
|---|---|---|
| **Engine** | the best of the four. `app/modules/engine_registry.py` is the one place that joins the engine libraries; each engine library has an entry file (`transformer/engine_python_polars.py`, `viz_factory/engine_python_plotnine.py`, which already carry the engine-based names Eve considers) with the interface in `utils.engines`; a recipe names `data_engine` and `plot_engine`; an engine with no library is refused in plain words | the registry lists the two entries in code (`REGISTRY`), so a third engine means editing the app; a plug-in discovery would remove that. The interface lives in `utils`. |
| **Functionality** | feature flags and the panel slot registry choose what is shown at run time (positive inclusion, ADR-071) | all code is installed and imported either way (`home_theater.py` imports six handler modules at the top). The flags select, they do not make an install smaller. Core code knows optional capabilities: `orchestrator.py` imports `data_store.SessionFile` (the per-session data mapping), so "the engine without sessions" is not possible. |
| **Deployment** | the deployment file (data locations, branding, defaults), environment variables, the `connector` library, `bundle_connect.sh`; platform = container or Connect | "deployment" is two things (platform and instance, section 3g); the Connect and the Galaxy paths are not yet shown to work end to end (workstream D) |
| **UI** | no port yet (4f): the computations are headless, the workflows sit in the handlers | the missing application-service layer |

**3. Heuristics for the size of a chunk (to test, not rules yet):**
- One **capability** (what a user or another chunk can ask it to do), one **reason to change**, its **own data and state**,
  a **narrow interface**, and **tests that run alone**.
- Small enough for one person to hold in the head; large enough to be useful alone. Too coarse (today's `utils`, 14k lines,
  recipe model and migrations and lineage together) means "I want only the recipe check" is impossible. Too fine (a package per
  function) means many versions to keep in step and dependency problems; the cost of a boundary is paid at every change across it.
- **Optional capabilities depend on the core, never the other way round** (export, sessions, audit, gallery, BLUEPRINT,
  TEST_LAB: each can be left out; the core does not import them). Capabilities talk through interfaces and plain data, not by
  importing each other's internals.
- **They work together through one wiring place** (a composition root: the one place that picks the engine, the storage,
  the capabilities and the UI, and passes them to each other). Today `server.py` and `bootloader.py` play that role in part.
  Wiring in one place is what makes "this and not that" a choice of configuration and not a code change.

**4. How to find the chunks from evidence (read-only; for workstreams A, G and L):**
1. **Scenario by capability matrix:** rows = capabilities, columns = the change cases; each cell says what must be separable or
   replaceable. It shows which boundaries are needed and which are not.
2. **A real import graph** (not text matches) grouped into clusters, to see the natural chunks and the wrong-way imports,
   such as the core importing an optional capability.
3. **Co-change analysis of the git history:** which files change together in the same commits (about 4,000 commits are
   evidence of what really moves together, and which "separate" files are tied in practice). Cheap and objective.
4. **Walk each scenario on paper against the result:** if a scenario needs changes in many chunks, the cut is wrong.
5. **Try one in practice:** one small second front end, and one capability moved out (for example sessions), to test the boundary
   before cutting everything.

## 4h. What did we not think of? Completing the change cases, and how chunks are written to be modular (Eve, 2026-12-03)

The list of change cases (4g) decides where the chunks end, so a missing case means a missing boundary. Eve expects to have
missed some. Six ways to find them (part of workstreams P and R):

1. **Mine what the project already says.** Places that already hold wanted or deferred changes (to read in R, read-only):
   `.claude/design/feature_extension/` (R backend, composite dashboard "HOME2", dashboard front-end topology, Sankey and flow
   geoms, bioinformatics visualisation), `.claude/design/home_observations_and_future.md`, `.claude/design/spaces/FUTURE_SPACES.md`,
   the "Deferred after the demo" list of `FOR_EVE/QUESTIONS.md`, and `libs/connector/` (four data-source adapters already:
   base, filesystem, Galaxy, IRIDA, so the data-source axis was seen once).
2. **Mine what changed in the past.** Every reversed or reworded decision of the ledger (about 1,000), and the files that
   change most in the ~4,000 commits, are change cases that really happened. The things that were redesigned several
   times (the audit flow, sessions, the names) show where the design was weak and the variation real.
3. **Walk through the life of the software,** not only its features: install, first run, upgrade, migrate old recipes and
   sessions, back up, restore, move to another machine, hand over to a colleague, retire. Each step is a change case.
4. **Walk through each user role** (R) on a typical day and on a bad day, including the second pilot's colleagues.
5. **Compare with other tools** (Power BI, Galaxy tools, Posit apps, notebooks): what do their users change that ours cannot?
6. **The pre-mortem (3d).** "Twelve months later it failed: what did someone want that we could not give them?"

**A generic checklist of axes to ask about** (each is a question, not a claim that it applies):
who (single user, several, roles and permissions, institutions, languages, accessibility) / what data (new source types,
size beyond memory, refreshed data, images or other non-tabular data, several projects at once, data of different sensitivity) /
what analysis (new actions, new plot kinds, other engine families, an R backend, maps and trees, static or interactive plots) /
what outputs (other export formats, a report for journals, an API to results, scheduled or automatic reports, embedding in
another site, notebooks) / where it runs (platforms, offline, a server shared by many, resource limits) / how it is operated
(configuration, secrets, logging, monitoring, updates, rollback, backup, support) / how it ages (new versions of Polars and
plotnine, a new Python, a new UI framework, old recipes and sessions that must still open, results that must be
reproducible years later) / how people work together (sharing recipes, reviewing another person's audit, importing a
bundle, a community Gallery) / how developers extend it (adding an action or a plot component or an engine without
touching the core, testing a recipe in CI, recipes written by an AI agent or a generator) / rules (data protection,
accreditation, licences, citation).

**Hypotheses to confirm or drop with Eve (from the generic list and the repository; NOT requirements):** another UI
framework or an API-only mode; a command-line recipe runner for pipelines; recipes validated in CI before a release; an R or
other engine family; large data (`dasharch.md` already names more than 10k isolates); a shared multi-user instance with
authentication; Norwegian or other languages in the UI; a different storage place per instance (object storage); a
read-only "published" instance that only shows finished results (the `pipeline-static` flavour); upgrading an engine
version without changing old results; a plug-in for a new engine or action from outside the repository.

**How a chunk is written so that it is modular** (techniques, with their formal names; to examine in A and B and to turn into
the placement rules of 4e):
- **Program to an interface (a port):** the chunk states what it needs and offers as a small interface (a Python `Protocol`),
  not as a concrete class from another chunk. The engine entry (`DataEngineEntry`) is an example already in the repository.
- **Dependency injection:** collaborators come in as parameters (or from one wiring place), they are not imported inside.
- **Registration instead of a hard-coded list:** chunks announce themselves (Python entry points or a registry), so adding one
  does not edit the core. Today `engine_registry.REGISTRY` is a hard-coded table.
- **Functional core, imperative shell:** the logic is pure functions on plain data (a recipe, a table, a result); reading
  files, the session, the UI and the network stay at the edge. This is what lets the same logic serve a UI, a command line
  and a test.
- **Plain data contracts:** typed dataclasses or schemas at every boundary (versioned when they are stored), no UI objects.
- **Hooks or events for optional features:** an optional capability attaches to a hook, and the core never imports it.
- **Configuration over code** for what differs per instance; a schema for every configuration file.
- **An explicit public interface** (`__all__`, a documented list) and a rule that everything else is internal.
- **Architecture tests:** a test that fails when a forbidden import appears (for example `import-linter`; the repository
  already has a test of engine imports, `test_engine_boundary.py`), so the modularity does not erode again.
- **Contract tests** between a chunk and each thing that plugs into it.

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

The three 3k-line handler files and `wrangle_studio.py` (2.3k lines) are the first candidates for a split inside the app.
The warnings that go with this sketch are in section 4c.

## 4c. Warnings (added 2026-12-03, to keep in front of every plan)

1. **Distributed monolith.** Cutting repositories before the boundaries are proven gives libraries that must always be
   released together: the cost of several repos and none of the benefit. Proposed order: first enforce the boundaries inside
   the one repository (a test or lint rule on imports, for example `import-linter`), then cut repositories along boundaries
   that have held. `transformer` and `viz_factory` are already nearly clean, so they can go first.
2. **Contract tests.** The contract between the app and each engine library needs tests that run in both repositories;
   otherwise a library change breaks the app without anyone seeing it.
3. **Recipes must keep working.** The recipe format is the contract with every user. A change of it needs a version number and
   a migration, and the old recipes are test data forever.
4. **Submodules are a team cost.** Each contributor must keep them in step, CI and deployment must fetch them, and Posit
   Connect may not accept them (not verified). Compare with versioned dependencies before deciding (workstream C).
5. **No big-bang rewrite.** Rewriting everything at once is the classic way to lose a working system. If code is rewritten,
   one module at a time, behind tests that describe today's behaviour (the 75k lines of tests of `app/` are an asset for
   this), with the old and the new running side by side until the new one passes.
6. **Do not lose the reasons.** Cleaning decisions and design must keep why a rule exists, not only what it says. Archive
   before deleting; a decision that is dropped is dropped on purpose and recorded.
7. **Do not rewrite the history in place.** Release from a clean snapshot and keep the current repository as the archive
   (issue links, commit references and the ledger all point into it).
8. **Nothing before the demo, and nothing without the examination.** Moves come after the investigation, one step at a
   time, each reviewed.

## 5. Register of questions to answer (updated 2026-12-03; answer after the demo unless it says otherwise)

Each question has an ID so that answers can be recorded and linked to the workstream that needs them. "Who" says who can
answer; "Status" is `open`, `leaning` (Eve has said which way she tends) or `answered`.

| ID | Question | Why it matters / for | Who | Status |
|---|---|---|---|---|
| Q1 | Do the read-only investigation steps count as "new work" before the demo ends, or does everything wait? | timing; P, R | Eve | open (assumed: everything waits) |
| Q2 | Which of P, R and A to M must be done before a second person deploys, and which can wait? | the plan; all | Eve | open |
| Q3 | Who are the other deployers? Who is the colleague who wants Posit Connect, and must that exist at the first release or later? | D, C, E | Eve, colleagues | open |
| Q4 | One private development repository plus a clean published product repository, or clean this one? | 3, F, I | Eve | open |
| Q5 | Names of the libraries: `transformer_python_polars` or `engine_python_polars` (the engine value in recipes is `python-plotnine`, with a hyphen that a Python package name cannot hold)? Decide in B or earlier? | B | Eve | open |
| Q6 | Which of the hypotheses in 4h would you drop at once? | R, 4g | Eve | open |
| Q7 | Hours per week available, and the dates of the accepted pilot (start, partners, report)? | P (capacity), R | Eve | open |
| Q8 | HOME: is the pain in the interaction or in what an audit step means? A replacement or a second way of working? | M | Eve | leaning: a second way |
| Q9 | For future features, who is the user: someone who analyses data, or someone who writes recipes? | R | Eve, pilot partners | open |
| Q10 | Are results used in an accredited or regulated setting? Who approves hosting, data protection and a new deployment at the institution? | P, H, D | Eve, IT, data protection | open |
| Q11 | In which languages must the UI work (for example Norwegian)? | R, 4h | Eve, users | open |
| Q12 | Where do Eve's own notes live (private dev-notes repository, `my-mentoring`, an ignored folder)? | K | Eve | open |
| Q13 | StarUML licence settled before the new model is built (`QUESTIONS.md` item 47)? | 3c | Eve | open |
| Q14 | Git submodules or versioned dependencies, after the comparison? | C | Eve | leaning: submodules, to compare |
| Q15 | Which meaning of "deployment" is used most (the act, the place, the file)? | 3g, 3h | Eve | answered: decided during the refactoring |
| Q16 | Is a recipe content or configuration, and should recipes live apart from `config/`? | 3h, F | Eve | open |
| Q17 | Where does each deployer keep their instance configuration (outside the product repository)? | 3h, E, D | Eve, deployers | open |
| Q18 | Who owns each library and each functionality long term, and who reviews changes? | H, E | Eve | open |
| Q19 | Which stages exist (development, test, production)? Can Eve use a released version for her own real analyses? | 3e, E | Eve | open |
| Q20 | What is a "release", how is it numbered, and does the export bundle carry the release number (`QUESTIONS.md` Q-019)? | 3h, E | Eve | open |
| Q21 | What is the first deployment target and its date after the demo? | D, plan | Eve | open |
| Q22 | Do the feature profiles (`app_features`) belong to the product or to each instance? | 3h, R | Eve | open |
| Q23 | Which words in section 3h, C must get one meaning first (session, module, workspace, template)? | 3h | Eve | open (decided during the refactoring) |
| Q24 | Create the workbench repository (name; private on GitHub or local only at first) and when do the notes move there: now or after the demo? Siblings and not nested? | 6e | Eve | open |
| Q25 | The planner agent: a new agent in the workbench (6d), or the existing coordinator? Which model for the interviews? | 6d | Eve | open |
| Q26 | Which of the proposed countermeasures (6c) should be written into the rules of every session? | 6c | Eve | open |

## 6. Draft plan in phases (to refine; NOT decided, nothing started)

Each phase ends with a gate. At every gate the "not thought of" log is read, the pre-mortem is checked again (3d) and Eve
decides whether to go on. Models and effort tags are in section 4.

| Phase | What | Output | Gate |
|---|---|---|---|
| 0. End of the demo | tag `dev` as the baseline; freeze the structure of HOME (bug fixes only); measure again (appendix A); move parked ideas (section 7) into the right workstream | baseline tag, fresh numbers, a clean section 7 | the demo is finished and its feedback is written down |
| 1. Understand | P (research, pre-mortem) and R (users, needs, vision, change cases, quality requirements, vocabulary list) with the pilot field work | vision, roles, numbered needs, change cases, architecture drivers, checklist of success and failure conditions | the major lines are agreed by Eve (3c) |
| 2. Examine (read-only) | A, B, C, D, L, M, then I, J, E, F; the component dossiers (4d), starting with sessions as the pilot; the import graph and the co-change analysis (4g) | one written result per workstream; the options table for every open choice; the matrix of functionality by layer; the placement table (4e) | every open choice has an options table and a panel recommendation |
| 3. Decide | Eve decides the open choices: structure, repositories and packaging, names, the vocabulary, the HOME model, configuration and deployment separation, what to drop | decisions recorded as ADRs in the new format; the glossary of the product | all decisions recorded with their reasons |
| 4. Plan the work | order the moves bottom-up in small, safe steps; golden results and tests that guard each step; owners and effort; independent review of the plan | the roadmap of the refactoring and a new plan file for it | an independent review has no unresolved objection |
| 5. Do it | one step at a time, each tested and reviewed (not planned in this file: it gets its own plan) | the clean product repository, the libraries, the deployments | per step: tests pass, golden results unchanged |

Next step after the demo: Eve says "go"; a coordinator session writes `PLAN.md` and the briefs for phases 0 and 1 (read-only), then 2.
The examination is deep and comes first; the plan for the organisation and the work that follows comes from its results, not before.

## 6b. How to run the planning sessions: from the whole picture to the detail (recommendation of 2026-12-03; NOT decided)

Eve's need: a good planning session to find the right scope, going from general to detailed questions until the whole picture
is solved. Her question: how to start, how to use Claude, which models and how much thinking, and how to iterate.

**1. The shape: diverge, then converge, at four zoom levels.** (The formal name is the "double diamond": discover, define,
develop, deliver. Phases 1 to 4 of section 6 follow it.) Do not go to the next level before the gate of the level holds; going
back up is allowed and expected.

| Zoom level | Question | Output (one file each) | Gate |
|---|---|---|---|
| 0. Purpose and scope | Why professionalise, for whom, what is IN and what is OUT of this effort, what does "done" look like in six months (three concrete scenes)? Candidates for the scope: repository cleanup; libraries split; engine-neutral app; several deployments; a new HOME or second front end; decisions and design reorganised; rules for Claude; documentation. Rank them by value, effort, risk and dependency (MoSCoW: must, should, could, won't now) | `SCOPE.md` (1 page) | Eve signs the scope and the success scenes |
| 1. Context | Users and roles, platforms, the other systems around (Galaxy, IRIDA, Posit Connect), constraints (institution, data protection, hours) | `CONTEXT.md`, the first change cases | the context is agreed; the change cases list is first-complete |
| 2. Main parts | Capabilities, variation axes, quality requirements, candidate structures compared on the same criteria | options tables, the matrix of capabilities by change cases | Eve has chosen the structure and the packaging |
| 3. Details | the component dossiers, the placement table, the order of the moves, tests that guard each move | dossiers, `PLACEMENT.md`, `ROADMAP.md` | independent review without unresolved objections |

**2. The rhythm: short rounds, one theme each,** about 45 to 60 minutes (Eve has no dedicated study time; her real hours
decide, Q7). A round: the agent states what is already known, asks ONE question at a time, says back what it understood,
sorts the answer (need, feature, solution, constraint, quality requirement), and ends with: what is now clear, what is open, what
to ask others. Each round ends by writing its result in the files above, because a session disappears when closed and a long
conversation is summarised and loses detail. The files are the memory.

**3. Where the state lives.** One short file, `STATE.md` (one screen: the level we are at, what is decided, the open
questions, the next round), in the studies folder `.claude/design/studies/professionalisation_2026-12/` (planned location). This
file (`AFTER_DEMO_PROFESSIONALISATION.md`) is already about 700 lines, too long for a session to read at the start; in phase 0 it is
cut into that folder: a one-page index, `STATE.md`, the questions, the methods, and the old text kept as an archive.

**4. Which model and how much thinking** (from the project's own table, `CLAUDE.md` section 2; Eve chooses in the drop-down):

| Activity | Model and effort | Why |
|---|---|---|
| Interview partner for scope, R, the HOME model, the structure | `[opus/high]`; `[opus/max]` only for the two or three hardest decisions (the structure, the HOME model); Fable if Eve prefers it for this session (heavy on the quota) | ambiguous and cross-cutting: the table says opus |
| Coordinator for phase 2 (fan-out of read-only work) | Eve's choice of Fable or Opus, with `-coordinate`; it plans and reads reports, it does not do the work | the rules for coordinators |
| Scouts: measurements, import graph, co-change, dossiers, listing | `[sonnet/medium]` or `[sonnet/high]`; `[haiku/low]` for mechanical lists; up to 5 at once, read-only | cheap and parallel |
| Web research for P | Sonnet, high effort; a search in "standard" mode, "extended" only for hard or recent facts | checkable sources |
| Panel viewpoints (architect, developer, user, scientist) | Sonnet by default; `opus` named in the call, one at a time, for A, B and M | project rules |
| Independent review of a plan | a NEW session, a different model from the author (the author on Opus, the reviewer on Sonnet or Fable), with a persona (`-researcher <persona>`) | independence |
| Records (state, index, tasks) | `[haiku/low]` scribe | mechanical |

**5. What Claude does well here, and where it needs a check.**
- Does well: structuring many scattered statements, finding what is inconsistent in 1,000 decisions, listing options with their
  trade-offs, reading the whole repository for facts, drafting methods and templates, playing several viewpoints, asking the
  next useful question, keeping the records.
- Needs a check: it can sound sure while guessing (rule: verify and cite file and line, label evidence); it produces more
  documents than a person can read (rule: one page per level, a state file, no duplicate files); it drifts toward the
  solution (rule: ask about the problem first); it agrees too easily (rule: it must argue when it sees a missing consequence,
  then Eve decides); a plan written and reviewed by the same model shares its blind spots (rule: independent review).
- Useful surfaces: the repository file for the lasting plan; a whiteboard page (boxes, arrows and sticky notes that Eve can
  move) as a thinking surface for the change cases and the capabilities; the new StarUML model only later, once the major lines
  are agreed (3c).

**6. A proposed first session (about 60 minutes, interview style, opus high):** (a) read this file and `STATE.md`; (b) zoom
level 0: what is in and out of the scope, ranked; (c) three scenes of "done in six months"; (d) the hours Eve really has (Q7)
and the first deployment target (Q21); (e) agree the rhythm and the files; (f) the agent writes `SCOPE.md` and `STATE.md`
and says what it will do between sessions (scouts for the measurements, P research in the background). Then P and R rounds.

## 6c. Known weaknesses of the agent, and the standing countermeasures (Eve, 2026-12-03: "exactly true")

Eve confirmed the list of weaknesses given in 6b. They become standing rules for every planning session and every agent of this
effort. Eve can check each one without reading code.

| Weakness | Countermeasure (rule) | How Eve checks |
|---|---|---|
| Sounds sure while guessing | every fact carries its evidence (file and line, command, source) and a label: verified / read but not run / from memory / guess; "I do not know" is allowed | ask "where is that, and did you run it?" |
| Produces more documents than a person can read | one page per zoom level; a one-screen `STATE.md`; no new file when an existing one can hold it; a long file is cut, not extended | the page count, and the state file fits one screen |
| Drifts toward the solution before the problem is clear | ask about the situation and the problem first; sort each statement into need, feature, solution, constraint, quality requirement | every round shows the sorted list |
| Agrees too easily | when it sees a missing consequence it must argue why and how, then Eve decides; it states the best objection to its own recommendation | ask "what is the strongest argument against this?" |
| A plan written and reviewed by the same model shares its blind spots | an independent review by a NEW session, a different model and a persona, before every gate | the review file exists and its objections are answered |
| Forgets in a long conversation | the lasting state lives in files; each round starts by reading `STATE.md` and ends by updating it | `STATE.md` is current |
| Plans bigger than Eve's real hours | every proposal states its effort in hours of Eve's time; a rule for what is dropped when hours are short (Q7) | the effort column exists |
| Builds ahead (scope creep) | nothing is built or moved before the gate; new ideas go to the parking lot (section 7) | no repository change before "go" |
| Hides a decision inside a recommendation | open choices are shown as options with pro and con, flagged when they reopen a decision or change a result silently; Eve decides | the options table exists before every decision |

## 6d. The planner agent (Eve, 2026-12-03: she expects to need one at the start; proposal, NOT decided)

**What it is for:** the thinking phases (0 to 4 of section 6). It runs the planning rounds of 6b, keeps `STATE.md` and the
level files, writes the briefs for scouts and for the decision panel, runs the gates and the independent reviews, and keeps
the parking lot. It is not the coordinator: the `coordinator` of the product repository plans and merges *code* changes through
worktrees, runs on Fable, has no Write tool on purpose and is tied to the demo's hooks; the planner is a facilitator and a writer
of plans. When phase 5 (doing the moves) starts, a coordinator takes over the code work.

**Proposed definition** (to write in phase 0, in the workbench repository of 6e, not in the product repository):
- model `opus`, effort `high` (`max` only on request for the structure and the HOME model); the model and effort stay the choice of Eve;
- tools: read and search; write and edit **inside the workbench only**; git in the workbench; read-only commands against the
  baseline; web search; may start `scout`, `scribe` and the `panel-*` viewpoints (read-only, at most 5 at once, Sonnet or Haiku);
- rules: the countermeasures of 6c; one question at a time; say back and ask "is that right?"; ask about the problem first;
  verify and cite; never decide an open choice; never edit the product repository; stop at every gate for Eve.
- first act of every session: read `STATE.md`; last act: update it.

## 6e. A separate repository for this work: the workbench (Eve, 2026-12-03; proposal, NOT decided)

Eve: organise all this work in a different repository (and what else will be needed), so that the current repository is not
contaminated by things that will become waste in the long term.

**Why:** the notes, the measurements, the research and the throw-away analysis scripts belong to the effort, not to the
product. They would age in the product repository, add to its 3,952 commits and 3,709 files, and have to be cleaned out again.
A separate repository can be archived when the effort ends, and what must last is moved on purpose.

**Proposal:** a private repository, a sibling in `OBSWORK/20_GITS/` like `my-mentoring` and `SPARMVET_VIZ` (the folder
convention is already there, and OBSWORK registers such repositories as submodules in `.gitmodules`). Candidate names:
`SPARMVET_WORKBENCH` or `SPARMVET_RENEWAL` (Eve chooses). Draft layout:

```
SPARMVET_WORKBENCH/
  README.md            what this is, how to start a session, the scope rule
  STATE.md             one screen: the zoom level, what is decided, what is open, the next round
  SCOPE.md CONTEXT.md  the level files of 6b
  PLAN.md              the phases of section 6, refined
  QUESTIONS.md         the register of section 5
  METHODS/             the dossier template, the scenario matrix, the review checklist, the pre-mortem
  STUDIES/             one folder for each workstream (P, R, A to M) with its written result
  DOSSIERS/            one file for each functionality (4d); PLACEMENT.md
  TOOLS/               the throw-away analysis scripts: measurements, import graph, co-change, the placement table
  baseline/            a read-only checkout of the demo tag of the product repository (a git worktree, not a copy)
  .claude/agents/      the planner agent (6d) and the personas for reviews
  PARKING_LOT.md       ideas that arrive during the demo work
  ARCHIVE/             old text of these notes, superseded drafts
```

**The measurement tools live in the workbench and run on `baseline/`,** so no analysis script is added to the product repository.

**Sub-repositories.** Nested repositories inside one another are hard to manage; the proposal is **siblings, not nesting**.
The workbench holds the plans and the extraction scripts; the repositories it will create are siblings in `20_GITS/`, made in
phase 5 from a clean snapshot of the baseline: the clean product repository, and one for each independent library that was
decided (for example the recipe core, the data engine, the plot engine). A workspace file ties the siblings together in the editor.

**Where each kind of thing goes (one rule for all):**

| It is... | It goes to | Example |
|---|---|---|
| needed to run, test or deploy the product | the product repository | code, tests, user and operator documents, the ADRs still in force |
| needed to build the plan, then waste | the workbench | measurements, research notes, dossiers, scripts, this file |
| a record that must last about how the product was decided | the product repository, as ADRs in the new format, written once from the workbench results | the choice of structure and packaging |
| Eve's own learning and notes | `my-mentoring` or the place chosen in K | glossary, resources |

**What happens to what is already committed here.** This file and its pointer in `FOR_EVE/INDEX.md` are in the product
repository today (14 `docs(for-eve)` commits on `dev`). When the workbench exists they move there, the pointer stays as one line
until the cleanup replaces it, and the commits stay in the history of the demo repository (history is not rewritten). At the end
of the effort the workbench is archived. Two stray folders next to the product repository (`SPARMVET_VIZ_wt_bp_dup`,
`SPARMVET_VIZ_wt_id_across`, apparently git worktrees) are part of the repository content review (F).

## 7. Parking lot: cleanup ideas that turn up during the demo work (one line each, date and where it came up)

(empty on 2026-12-03)

## Appendix A. How the numbers were measured (2026-12-03, from the repository root, read-only)

```bash
git rev-list --count HEAD                                   # commits
git ls-files | wc -l                                        # tracked files
git ls-files | awk -F/ '{print $1}' | sort | uniq -c | sort -rn      # by top-level folder
git ls-files .claude | awk -F/ '{print $2}' | sort | uniq -c | sort -rn   # inside .claude
du -sh .git                                                 # repository size
for d in libs/*/; do echo "$(git ls-files $d | wc -l) $d"; done        # files per library
cnt(){ find "$@" -name '*.py' -print0 | xargs -0 cat | wc -l; }       # lines of Python
cnt app -not -path '*/tests/*'; cnt app/tests; cnt libs/utils/src; cnt libs/utils/tests   # code and tests, repeat per lib
wc -l libs/utils/src/utils/*.py | sort -rn | head -25       # biggest utils modules
wc -l app/modules/*.py | sort -rn | head; wc -l app/handlers/*.py | sort -rn | head -4
grep -l "^from shiny\|^import shiny\|^from htmltools" app/modules/*.py | wc -l   # modules that use Shiny
grep -rhoE "^(from|import) (transformer|viz_factory|ingestion|blueprint_arch|connector|utils|id_reconciliation|test_lab)\b" app --include=*.py | awk '{print $2}' | sort | uniq -c | sort -rn   # what app imports
wc -c CLAUDE.md .claude/rules/*.md | tail -1                # size of the agent rules
grep -c '^## ADR-\|^### ADR-' .claude/knowledge/architecture_decisions.md   # number of ADRs
wc -c .claude/knowledge/architecture_decisions.md .claude/knowledge/decision_ledger.md
```

Limits of these numbers: line counts include blank lines and comments; "imports" are text matches, not a real dependency
analysis (the plan needs a proper import graph); the word search for "session" is noisy. A scripted, repeatable version of this
appendix is a candidate task for workstream L (measures of complexity).
