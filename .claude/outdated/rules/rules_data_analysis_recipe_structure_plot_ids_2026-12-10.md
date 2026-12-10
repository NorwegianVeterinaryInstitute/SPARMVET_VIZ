Replaced on 2026-12-10 by D-0771 (2026-11-29, plot ids): the live text is in `.claude/rules/rules_data_analysis_recipe_structure.md` (section 8, and the plot entry comment). Old wording, kept for history only; not a rule.

Old comment in the `analysis_groups` example:
      <plot_id>:                      # Snake_case; unique across ALL data analysis recipes

Old rule:
- `plot_id` must be snake_case (ASCII identifier — letters, digits, underscore) and **globally unique across all data analysis recipes** (the app registers `@render.plot` by ID at startup).

Old sentence of the rule on a plot id in two groups:
`info.audit_of` (...) changes nothing in X5: D-0534 stands unchanged.
