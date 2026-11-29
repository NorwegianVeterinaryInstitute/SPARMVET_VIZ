# Wave 3: the recipe gate of HOME after the owner's answers of 2026-11-29 (manifest)

Order: the owner's answers to Q-038 (ledger D-0760 to D-0768) and her rule for overwritten rules: "Old rules moved to archive, there is a place for that (and they can be anyway recovered via git)" (D-0769); "ensure that .claude/outdated is not read as still active information." (D-0770). Task RULES-SUPERSEDED-SWEEP, part 1, on branch `task/d1-d2-checks-split` (the code is at `24ab67a0`).

## The rule of this wave

- The new rule is written where the old one was. The old wording of each changed passage is copied, as it was at `24ab67a0`, into one file under `.claude/outdated/` at the mirrored path, with one line at the top that says what replaced it and the date.
- An ADR is not moved: ADR-107 is added to the log and ADR-094 is marked "Superseded by ADR-107" in place, with the parts that are no longer true named (CLAUDE.md: never violate an ADR without a superseding one; the log keeps its history).
- A design text that is a dated record (marked HISTORICAL) or a study of a past state is not moved: it gets a one-line note, or its outdated statements are marked in place.

## What changed

| Live file | What was replaced | Old wording now in |
|---|---|---|
| `.claude/knowledge/architecture_decisions.md` | ADR-107 added; ADR-094 marked superseded (status, points 1, 2, 5, first consequence); ADR-087 status points to ADR-107 | (not moved: the log keeps its history) |
| `.claude/rules/rules_data_analysis_recipe_structure.md` | section 11 banner, 11a, one bullet of 11b | `rules/rules_data_analysis_recipe_structure_section11_2026-11-29.md` |
| `.claude/rules/rules_data_engine.md` | "The opening of a recipe" (a plot that cannot be drawn no longer refuses the recipe) | `rules/rules_data_engine_opening_of_a_recipe_2026-11-29.md` |
| `.claude/rules/rules_agent_role_bioscientist.md` | 3-A "Strict import" (who reports a missing column) | `rules/rules_agent_role_bioscientist_strict_import_2026-11-29.md` |
| `.claude/rules/ui_implementation_contract.md` | 11d, the row `data_analysis_recipe_choice` (it did not state the gate; it now does) | `rules/ui_implementation_contract_recipe_choice_row_2026-11-29.md` |
| `.claude/design/home_guardrails.md` | rows of section 7 (export of an unavailable recipe), section 8 (gate, data, opening), G13; the "Last check" line | `design/home_guardrails_recipe_gate_2026-11-29.md` |
| `.claude/design/current_limits.md` | the rows on missing data and on the start with no recipe; one row added (bug or file cannot always be told apart) | `design/current_limits_recipe_gate_2026-11-29.md` |
| `.claude/design/spaces/HOME.md` | the row "Select data analysis recipe" and the point "Fail instead of warn" | `design/spaces/HOME_recipe_gate_2026-11-29.md` |
| `.claude/workflows/retest_procedure.md` | section 0 (what the selector offers), section 4 (RT-30, RT-31), the row of section 6 | `workflows/retest_procedure_recipe_gate_2026-11-29.md` |
| `docs/UML/data_contract_and_failures.md` | the HOME sections, the contact section, the runtime paragraph, "What is still open" | `docs/UML/data_contract_and_failures_2026-11-29.md` (the whole old page) |
| `docs/deployment/deployment_guide.qmd` | the row `branding.contact` | `docs/deployment/deployment_guide_recipe_gate_2026-11-29.md` |
| `docs/reference/environment_variables.qmd` | the row `SPARMVET_DATA_ANALYSIS_RECIPE`, the paragraph under `default_data_analysis_recipe` | `docs/reference/environment_variables_recipe_gate_2026-11-29.md` |

## Notes only (dated records, not moved)

`.claude/design/home_audit_what_is_true_now.md` (one sentence added to the opening line), `home_redesign_intent_and_consequences.md`, `home_stage2_mechanism_spec.md`, `home_audit_steps.md` (decision 19), `home_audit_reading_guide.md`, `home_guardrail_gaps.md` (G13), and the study `.claude/design/studies/demo_upload_study_2026-11/WHAT_HAPPENS_TODAY.md` (a banner and [OUTDATED] marks).

## Also changed

`.claude/outdated/README.md` (the archive is not current information, D-0770; where the old wording of a file outside `.claude/` goes); `.claude/rules/workspace_standard.md` and `.claude/rules/rules_runtime_environment.md` section 2 (one line each: agents do not read `.claude/outdated/` as current rules).

## Looked at, nothing to change

`.claude/knowledge/data_analysis_recipe_data_contract_rules.md` (no statement of the gate found; the scout's four hits are about the checker), `docs/workflows/blueprint_architect.qmd` (Validate still runs both checks), `.claude/design/recipe_format_spec.md` and `.claude/design/session_register.md` (they speak of the gate as the structure check, still true), the studies under `.claude/design/studies/` other than the one above (records of their day).
