> **OUTDATED (2026-11-29).** Old wording of `.claude/workflows/retest_procedure.md` (section 0, the lines on the recipes offered by the selector; section 4, the load gate, RT-30 and RT-31), as it was on branch `task/d1-d2-checks-split` at `24ab67a0`. Replaced in place after ADR-107 (ledger D-0760 to D-0768). Not a current procedure; archive only (D-0769, D-0770).

The qa app features has every feature on (filters, My view, T3, export). The retest set has four data analysis recipes.
In the left panel "Data analysis recipe Choice" the selector offers two: `retest_tier2` and `retest_top_n_other`. The other
two are broken on purpose and are listed beneath the selector as unavailable: `retest_broken_header` and
`retest_bad_select_column` (section 4).

## 4. The load gate: a recipe that fails its checks is refused and listed

The gate runs once per process, at startup (ADR-094): a recipe that fails the structure check or the data check is not offered in the selector and appears beneath it, with its problems and a contact. After you fix a file, **restart the server** (F5 is not enough for this check).

- [ ] **RT-30 Renamed header.** Launch deployment B (section 0) and open any retest recipe. Beneath the selector "Data analysis recipe" the panel says it lists unavailable recipes and shows `retest_broken_header` in red with
  *"data_schemas.Genes: dataset cannot be loaded: Column(s) ['predicted_phenotype'] declared in input_fields for 'Genes' not found in the source file (expected file headers: ['predicted_phenotype'])"*. It cannot be selected. In `retest_broken_header.yaml` change the path to `genes.tsv` (`EDIT HERE`), restart: the recipe is selectable and its plot "Genes" appears.
- [ ] **RT-31 Select step with a misspelled column.** The same list shows `retest_bad_select_column` with
  *"data_schemas.Genes: dataset cannot be loaded: unable to find column "phenotype"; valid columns: ["sample_id", "gene", "predicted_phenotype"]"* (the message of the engine). It cannot be selected.
  In the `polars_select` step of the file (`EDIT HERE`) change `phenotype` to `predicted_phenotype`, restart: it is selectable. The same check runs on demand in BLUEPRINT with "Validate data analysis recipe" (advisory there: nothing is hidden).

| The load gate refuses a failing recipe and lists it | `test_data_analysis_recipe_load_gate.py` |
