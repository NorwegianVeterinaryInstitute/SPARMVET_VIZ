# Questions and texts waiting for the owner, sorted (2026-11-19)

This is a sorting proposal by an agent (a read-only scout), not decisions. Each row is sorted by the principle of M336 point 3 (channel `tmpAI/agent_channel.md`). No answer is recommended here. Facts are given with file:line. Nothing was run. Saved by the coordinator from the scout's report, text unchanged apart from this paragraph. Note of the coordinator: the harness put a warning on the scout's report ("unsanctioned communication"); the scout has read-only tools; the coordinator read the report and found a table and no instruction in it; the rows are NOT verified by a second agent.

**Already decided, so not on this page:** the first six items of `tmpAI/panel/QUESTIONS_for_eve_2026-11-18.md` (container, gallery shape, plot files, title line, rename, big build go-ahead) are answered by D-0250 to D-0255 (`.claude/logs/handoffs/handoff_active.md:89`). Item 8 of that page (`set_sorted`) and item 11 (types that crash a formula) are answered by D-0257 and D-0259 (handoff lines 95 and 105). See the last section.

## STANDS: decides vision, correctness, or what she sees

| Item | Where | What is asked | Class | Why |
|---|---|---|---|---|
| Path check: which folders and file types the app opens | `tmpAI/panel/path_use_cases/PANEL_for_eve_2026-11-18.md`; ledger `.claude/knowledge/decision_ledger.md:420-421` | Should the app read only the picked folder and only the file types the reader reads (`.tsv`, `.parquet`)? | STANDS | Decides which files are read (safety, correctness). She asked first for a study of her usage cases (ledger:420). |
| Formula study, and the allowed-list approval | `tmpAI/panel/formula_d/PANEL_for_eve_2026-11-18.md`; `QUESTIONS_for_eve_2026-11-18.md:289-300` (item 18); `.claude/tasks/tasks.md:166` (RECIPE-FORMULAS-1) | Keep formulas as text with a check (A), or study a YAML structure (B) or a small own language (C)? Also: approve the allowed list of Polars functions. | STANDS | Decides how recipe authors write formulas. A study changes nothing in the app (page line 298). |
| Axis text in a custom theme (her "question 13", ledger version) | `decision_ledger.md:417`; `QUESTIONS_for_eve_2026-11-18.md:216-226`; `tmpAI/panel/axis_text/PANEL_for_eve_2026-11-18.md` | How should axis text behave when the app shrinks the labels for many samples, and should `theme_custom` win? Options A and B on the page. | STANDS | Decides the size of text the user sees. Two versions of "question 13" exist; see the last section. |
| Named theme: extra settings (page "item 14") | `QUESTIONS_for_eve_2026-11-18.md:228-238`; `tmpAI/panel/theme_snippets/DESIGN_NOTE_for_eve.md` | Refuse legend position and panel spacing on a named theme inside a plot (A), or accept them as the drawing does (B)? | STANDS | Decides what a recipe author may write. The ledger's "question 14" is a different question; see the last section. |
| Label keywords (`label` / `ui_label`) | `decision_ledger.md:422` (M300); `decision_ledger.md:382` (M301); `tmpAI/panel/label_trace/LABELS.md`; `tmpAI/panel/READINESS_for_demo_2026-11-18_v2.md:41` | Which label keys stay `label`, and which become `ui_label` (recipe name, tables and joins, input columns)? | STANDS | Decides the name the UI shows. Her words: she decides the keywords after reading the trace (ledger:382). It gates the merge (READINESS:41). |
| Gallery points 1 to 6 | `tmpAI/panel/gallery_check/REPORT.md:10` (F1), `:12` (F2), `:14` (F3), `:16` (F4), `:18` (F5), `:20` (F6); `tmpAI/coordinator/progress_2026-11-14_session3.md:148` | F1: a guidance link leaves the app in the same tab (new tab or keep). F2: the Gallery forgets filters and selection on leaving (keep, or say it restarts; contract section 13). F3: card text promises a copy action that does not exist. F4: banner promises a request path that does not exist. F5: no copy button. F6: an empty result has no reason line and no clear button. | STANDS | What she sees in the Gallery. Reasoned: the six numbered points are F1 to F6; the channel message M292 that numbers them is not in the files read. F2's cause is the sidebar rebuild (F2 text), so recheck it after the Gallery build. |
| Texts to approve | `progress_2026-11-14_session3.md:148` (Export button, function block, Gallery card and banner, filters-cleared notice); `tmpAI/agent_channel.md:2870` (text of the disabled "Active plot" choice); `progress_2026-11-14_session3.md:166` (three Export texts) | Does she approve each plain text the user reads? | STANDS | The exact words the user reads. |
| Export: a fast click can lose the reproducibility tick or the label (item 20) | `QUESTIONS_for_eve_2026-11-18.md:313-334`; READINESS row 4 (`tmpAI/panel/READINESS_for_demo_2026-11-18_v2.md:14`) | Which of options A to E for the Export button right after a tick? Page default: A now, B later. | STANDS | Decides what the exported bundle contains. The page itself says A does not close the race (line 329). |
| Export collects the warnings of its own pictures (item 19) | `QUESTIONS_for_eve_2026-11-18.md:302-311` | Should the export collect plot warnings and write them into its record (A) or not (B)? | STANDS | What the published record holds. Page default A. |
| Division through zero in a plot (item 12) | `QUESTIONS_for_eve_2026-11-18.md:203-214` | A plain message and no plot (A), leave it (B), or silently drop bad points (C)? | STANDS | No silent error is the rule (page line 212). |
| Gene list: count empty, missing and repeated cells (item 17) | `QUESTIONS_for_eve_2026-11-18.md:265-287` | Keep the three steps (A), or add one step that reports the counts (B)? | STANDS | What the user is told about the data. |
| Date or true/false keys, plus the wording of "entity key" (item 9; ledger "question 9") | `QUESTIONS_for_eve_2026-11-18.md:166-177`; `decision_ledger.md:415`; `.claude/design/exploration/2026-11-18_date_keys_and_joins.md`; ledger M236 and M238 (`decision_ledger.md:411`); `.claude/tasks/tasks.md:241` (TEMPLATE-KEY-TYPE-1) | Strict: keys are text or category only (A), or allowed with their own rules (B)? | STANDS | Decides which joins are safe. Held for her answer (ledger:415). |
| `numpy.` prefix in plot functions (item 10; ledger "question 10") | `QUESTIONS_for_eve_2026-11-18.md:179-188`; `decision_ledger.md:416`; `tmpAI/panel/stat_function_polars/REPORT.md` | Keep `numpy.` accepted (A), or refuse it with "write np" (B)? Her words: first find out whether Polars has a way (ledger:416). | STANDS | Which spellings a formula accepts. Study report exists. |
| Argument passing for components (ledger "question 6", with 7 and 9) | `decision_ledger.md:395-402` (M208 to M213), `:408` (M229) | How can a recipe pass arguments and built objects to a component? Her idea: args as a dictionary. May functions, expressions, imports and file reads be forbidden? | STANDS | Decides what recipe authors can write and what is safe. Research owed, no answer yet. Its numbering is not on the QUESTIONS page. |
| Sensitive metadata warning (M225) | `decision_ledger.md:405` | Should the app warn about sensitive metadata at export or publication, and what does the user see? | STANDS | What she sees at export. |
| Common metadata standard (M227) | `decision_ledger.md:406` | Which standard (CITATION.cff, codemeta, schema.org, RO-Crate, DataCite), which fields are required, what about several authors? | STANDS | Shapes what a user must fill in. Research first. |
| Runtime warning for a ResFinder tie (M141) | `decision_ledger.md:367` | Should the app warn at run time when a tie may mean a duplicate entry? | STANDS | What the user is told. |
| Session use case (M175) | `decision_ledger.md:385` | How does the user pick a dataset, what identifies a session, is there a comment per session, can sessions sit side by side, what does a data change do to audit steps? | STANDS | Vision of sessions. Part is decided (D-0298, handoff line 40). |
| Theme description wording and the default theme (M252, M251) | `decision_ledger.md:413-414`; `plot_config_resolver.py:63` (as cited in ledger) | Which of "dashboard" text and `theme_bw` size 11 is right? | STANDS | A wrong description the user reads. Small. Note: D-0258 names `theme_bw` as the default (handoff:95). |
| Speed study: one line for parallel test runs in `pyproject.toml` | `decision_ledger.md:381` (M303); `tmpAI/panel/test_speed/REPORT.md`; `tmpAI/agent_channel.md:2201` (M303, M304) | Accept the one-line change that installs parallel test runs (pytest-xdist)? | STANDS | How she runs controls. Study is partial (progress line 173). Nothing is installed without her yes. |
| Hook strength, sentence D (M171) | `decision_ledger.md:384` | Is the hook's rule too strong; should the model have flexibility? | STANDS | Affects how agents are checked. Reasoned: the simplest version is her call. |

## PARKED: the answer changes when a refactor step lands

### Parked by the merge of the big recipe change (`task/engine-keys`)

| Item | Where | What is asked | Class | Why |
|---|---|---|---|---|
| Rename of the plot components (her item 5; ten answers) | `tmpAI/panel/viz_rename/MODIF_LIST_2026-11-18.md`; `handoff_active.md:107`; `READINESS_..._v2.md:41` | Whether the rename goes into the same merge; the ten answers. | PARKED by the merge of the big recipe change | Readiness says the merge can be smaller without it (second, small migration). Reasoned. |
| Orphan fragment: delete or migrate (ORPHAN-FRAGMENT-1) | `.claude/tasks/tasks.md:59` | Delete `ResFinder_Abromics_wrangling.yaml` or migrate it. | PARKED by the big recipe change (recipe rewrite) | Conflicts with RECIPES-SMALL-1 (`tasks.md:187`: "do not delete it"). See the last section. |
| Beeswarm example left out (GALLERY-FLAGS-1) | `.claude/tasks/tasks.md:60`; `tasks.md:187` (RECIPES-SMALL-1) | Her decision on the shipped `beeswarm_sina` example. | PARKED by the big recipe change (conversion) | Conversion is part of the rewrite. Conflicts with `tasks.md:187`. |
| Hashes and the engine name (M216) | `decision_ledger.md:402` | Her view that the recipe and its tiers will change for another engine. | PARKED by the big recipe change | Reasoned: the hash keys depend on the new shape. Not a decision. |
| UML second batch (arrows, one stale test tag, the audit script reads only the last tag) | `tmpAI/coordinator/progress_2026-11-14_session3.md:125` | Is the UML batch approved? | PARKED by the big recipe change merge | Rule E, step 4 (`.claude/workflows/decision_compliance.md:43`): the UML sync follows a behaviour-changing merge. Reasoned. |

### Parked by the rule-sentence change (after the big merge, M336 point 1)

| Item | Where | What is asked | Class | Why |
|---|---|---|---|---|
| Rule sentences R1 to R45 | `tmpAI/engine_keys/RULE_SENTENCES_for_eve_2026-11-19.md`; `handoff_active.md:11`; M336 | Approve the sentence text, later, as its own change. | PARKED by the rule-sentence change | She decided the merge goes first without them (M336 point 1). Out-of-date sentences are marked. |
| One interpreter for the app (`task/one-python`, head `5bb9f719`) | `handoff_active.md:27`; `progress_...session3.md:93`; `tmpAI/panel/one_python/REVIEW.md` | Merge the branch, with its rule-section-5 wording. | PARKED by the rule-sentence change | The branch edits a rule file (rules_runtime_environment.md section 5). |
| Interpreter path: change the rule or build the setting (item 16) | `QUESTIONS_for_eve_2026-11-18.md:253-263` | Option A: rule says "the Python that runs the app". B: build the setting. | PARKED by the rule-sentence change | A rule text change, or a build. |
| Recipe placement guideline and recipe docs (DOC-RECIPE-PLACEMENT-1, RECIPE-DOCS-1) | `tasks.md:148`; `tasks.md:180` | Approve rule-file text (her double confirmation). | PARKED by the rule-sentence change | Rule files need a diff first. |
| No-path-hack rule: test-runner path setting (M239, M243) | `decision_ledger.md:412` | Does the rule allow a test-runner path setting? | PARKED by the rule-sentence change | Rule text is not changed before her answer. |
| Routine audits and the branch they switch to (AUDITS-REACTIVATE-1) | `tasks.md:204` | Keep the branch switch in `run_audits.sh`? | PARKED after the refactor | Routines are rechecked after the refactor. |

### Parked by the audit redesign slices (she sees the slice plan first, D-0304)

| Item | Where | What is asked | Class | Why |
|---|---|---|---|---|
| Lost column pick, options A to D (FILTER-FORM-LOST-PICK-1, fault 2) | `handoff_active.md:11` and `:17`; `tasks.md` (FILTER-FORM-LOST-PICK-1); M336 point 4 | Which option for a column pick lost right after a real change of columns. | PARKED by M336 (named in M336 point 4) | The filter form is rebuilt by the audit redesign. |
| My view and Compare, and the small HOME points (view choice after a recipe switch, "Active plot" with no open tab, column box that snaps back) | `decision_ledger.md:380` (M302 withdrawn; hold stays); `tmpAI/panel/READINESS_for_demo_2026-11-18_v2.md:20` (row 10); M335 point 4 | Her small points on My view and Compare. | PARKED by the audit redesign slices | She says My view is replaced by the tiers view and Compare lives in audit (M335 point 4). |
| Filter rule: the filter applies at the lowest lineage level (M187) and the got-you case; lineage of a column type (M190); rounding 2002.5 to 2002 (M191) | `decision_ledger.md:388-392` | Her idea, and the questions on the rule. | PARKED by the audit redesign slices | Part of the filter vision (M335 point 4). M191: see UNSURE. |
| Audit dialog: check other plots before the removal (M185) | `decision_ledger.md:387` | Can the user check other plots and tables before committing? | PARKED by the audit redesign slices | Dialog is in the redesign. |
| Audit between steps, a readable summary of audit steps, a help button in the audit dialog (M155 points 9, 11, 13) | `decision_ledger.md:375-377` | Options and pros and cons she asked for. | PARKED by the audit redesign slices | The dialog is redesigned. |
| Filter picker points (FILTER-PICKERS-1) | `tasks.md:97`; points file in the worktree `tmpAI/filter_pickers_points_for_eve.md` | Her choices on the filter pickers. | PARKED by the audit redesign slices | Reasoned from the redesign of the filter form. The points file is not in the main tree. |

### Parked by "HOME and GALLERY built" (M336 point 2)

| Item | Where | What is asked | Class | Why |
|---|---|---|---|---|
| Configuration and flag review (D-0303) | `decision_ledger.md:337`; `handoff_active.md:41`; `agent_channel.md:2500` | She decides when it starts, just before her own test of HOME and BLUEPRINT. | PARKED by HOME and GALLERY built, and the recipes good | Her timing (D-0303). |
| Blueprint proof: tier 1 and tier 2 still build (BLUEPRINT_T1_T2_PROOF) | `tmpAI/engine_keys/BLUEPRINT_T1_T2_PROOF.md`; `handoff_active.md:26`; M336 point 2 | Read the proof. | PARKED by HOME and GALLERY built | M336 point 2: a check after HOME and GALLERY, not a condition now. |

### Parked by the Blueprint design pass (D-0309: gap report, global picture, evaluation, build plan)

| Item | Where | What is asked | Class | Why |
|---|---|---|---|---|
| Blueprint open points, section 5 (decided, to confirm, open) | `tmpAI/panel/blueprint_gap/GAP_DIGEST_for_eve.md:60-88` | For example: a tier 2 step saved into a tier 1 file (line 80); building a whole recipe from empty (81); how a table enters a recipe (82); plot defaults fields (83); branch node (84); each step's tier and file shown (85); column or columns (86); "Categorical" (87); how the engine reads tier 3 (88). | PARKED by the Blueprint design pass | D-0309 says design first. Her decision is needed after the global picture. |
| Blueprint records that contradict each other, C1 to C14 | `GAP_DIGEST_for_eve.md:90-131` | Which record is right in each of 14 pairs. | PARKED by the Blueprint design pass | Reasoned: the pairs are settled by the design. Rule H (contradictions reported at once) still applies. |
| Blueprint open choices, section 8 | `GAP_DIGEST_for_eve.md:147-158` | Pick the option for each choice (refuse or write, two files, guide the order, and others). | PARKED by the Blueprint design pass | Same design pass. |
| Tier-3 button "Add plot wrangling" (options A to C) | `tmpAI/engine_keys/TIER3_facts_2026-11-18.md`; `handoff_active.md:18`; D-0305 (`handoff_active.md:42`) | Option A: build the tier 3 reader; B: honest text; C: stays removed. | PARKED (named by the review session as parked by M336; M336 itself does not name it) | Reasoned: the button belongs to the Blueprint design pass. |

## UNSURE: the files do not show it

| Item | Where | What is asked | Missing fact |
|---|---|---|---|
| Audit slice plan (`SLICES_v3`) | `tmpAI/panel/audit_redesign/SLICES_v3_2026-11-18.md`; D-0304 (`handoff_active.md:42`); M335 point 4 | Approve the slice plan before any slice starts. | Whether the seven points of slice 0 stand after HOME is built. The plan is the plan of the refactor step itself. |
| Upload flow | `tmpAI/panel/export_fields_per_session/UPLOAD_FLOW_facts.md`; `progress_...session3.md:103`; `agent_channel.md:2903` (M322) | What she is asked is not stated in the files read. | The question text was not read; the facts file was not opened. |
| Named themes: a lab adds a theme by file (item 7 a to g) | `QUESTIONS_for_eve_2026-11-18.md:130-152`; `handoff_active.md:91` (D-0256 dropped theme files) | Theme folder, file format, copy into a recipe. | D-0256 dropped the theme files and folder. Whether item 7 still stands is not verified. |
| Test-setup branch: merge the rest? (item 15) | `QUESTIONS_for_eve_2026-11-18.md:240-251` | Merge the gallery package init and the check file (A), or wait for her look (B). | Whether the page's "waiting for your look" still holds is not verified. |
| VIZ-STANDARD-1: twelve questions V1 to V12 | `tasks.md:61` | Decide each of V1 to V12. | The twelve questions are not in the files read. |
| Plot defaults: four questions | `tmpAI/panel/plot_defaults/BUILTIN_DEFAULTS_2026-11-18.md` | Four questions on built-in defaults. | Not read. D-0258 answers part (`theme_bw`). |
| Old ledger items A01 to A16 | `decision_ledger.md:349-364` | Carried-over asks. | Not checked one by one against later lines; some are answered later. |
| Demo recipe: which one is the demo recipe | `agent_channel.md:1869` | Which recipe is the demo? | The date of the message is not checked; it may be answered. |
| Entity declaration reading (M224) | `decision_ledger.md:404` | Read as "yes" by the review session; she did not repeat it. | Her answer is not in the files. |
| Lookup table design (M220): "it seems fine" | `decision_ledger.md:403` | Data scientist check is still owed. | Not done in the files. |
| Rounding 2002.5 to 2002 (M191) | `decision_ledger.md:392` | Are two values one value after rounding? | D-0203 (one-to-one warning) may answer it; not verified. |

## Found in more than one place, with different wording

1. Question 8. The QUESTIONS page item 8 is `set_sorted` (`QUESTIONS_for_eve_2026-11-18.md:154`). The ledger and the handoff call question 8 the path check (`decision_ledger.md:420`).
2. Question 13. The page: axis text in `theme_custom` loses to automatic adjustment (`QUESTIONS_for_eve_2026-11-18.md:216`). The ledger: axis text against the automatic size for many samples (`decision_ledger.md:417`).
3. Question 14. The page: extra settings on a named theme (`QUESTIONS_for_eve_2026-11-18.md:228`). The ledger: matching with plotnine (`decision_ledger.md:418`).
4. When dev may be pushed. M335 point 5: after the rule sentences are decided. M336 point 5: after the merge. The handoff says the same as M335 (`handoff_active.md:11`).
5. Orphan fragment. `tasks.md:59` says delete or migrate. `tasks.md:187` says the owner said do not delete.
6. Beeswarm example. `tasks.md:60` says it waits for her decision. `tasks.md:187` says convert it (2026-11-15).
7. Set_sorted. The page asks it (`QUESTIONS_for_eve_2026-11-18.md:154`). D-0257 already refuses both (`handoff_active.md:95`). M234 (ledger:410) still lists it as open.
8. Types that crash a formula. The page asks (`QUESTIONS_for_eve_2026-11-18.md:190`). D-0259 decided refusal, "to build" (`handoff_active.md:105`).
9. Labels. D-0253 says `label` becomes `ui_label` (`handoff_active.md:89`). The same handoff lists "which label keys are renamed" as open (`handoff_active.md:94`).
10. Questions 1 to 6 of the page are answered by D-0250 to D-0255 (`handoff_active.md:89`), but the page still lists them as questions.
