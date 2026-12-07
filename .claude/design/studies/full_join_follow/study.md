# Study: following a full join in the lineage walk (LINEAGE-FULL-JOIN-FOLLOW-1)

Asked by Eve on 2026-12-01 (D-0887: a study first, she reviews, then decides before or after the demo). Builds on D-0452, D-0454, D-0486, D-0844.
Author: a study agent (Opus). Nothing here is decided. Labels: **[checked: file:line]**, **[checked: run]** (scratch under `tmpAI/panel/full_join/`, output in `*_output.txt` there), **[reasoned]**, **[not checked]**.

## 1. What the user sees today, and why

Example: table AMR (`sample_id`: S1, S2, S3) and table QC (`sample_id`: S2, S3, S4), joined with `how: full`.

- The walk follows only left, inner and semi joins [checked: `libs/utils/src/utils/step_effects.py:68`]. Full, right, anti and cross are "not followed YET" [checked: `step_effects.py:73`].
- Every link across such a join is uncertain, so every place behind it is red and cannot be ticked [checked: `lineage_walk.py:45-54`, `:252-257`].
- The key of the other table (QC `sample_id`, or `isolate` with `left_on`/`right_on`) gets an uncertain link to the first table's key, so it is shown red, never silently absent [checked: `lineage_walk.py:274-296`; tests `libs/utils/tests/test_lineage_unfollowed_join_keys.py`].
- "Remove from all the data" writes nothing at QC and lists it in `not_reached` [checked: `remove_from_all.py:33`]. This is D-0844.
- A column drop whose column crosses such a join is refused with the "cannot YET follow" sentence [checked: `key_drop.py:18`; called at Try, `app/handlers/trial_handlers.py:230`].
- A filter written at a place the user chooses in "Path of the data" does NOT use the walk: it is written where she chose and runs [reasoned from `trial_handlers.py` and the place model; not run in the app].

## 2. What a full join does to keys and rows (Polars 1.40.1)

All results below **[checked: run, `tmpAI/panel/full_join/full_join_check_output.txt`, `clash_check_output.txt`]**.

| Case | Columns after the join | Rows |
|---|---|---|
| full, `on: sample_id`, no `coalesce` (the default) | `sample_id`, `gene`, `sample_id_right`, `depth` | S1 (QC part empty), S2, S3, and a row where `sample_id` is EMPTY and `sample_id_right` = S4 |
| full, `on`, `coalesce: true` | `sample_id`, `gene`, `depth` | S1, S2, S3, S4: one key column, filled from either side |
| full, `left_on: sample_id`, `right_on: isolate`, default | `sample_id`, `gene`, `isolate`, `depth` | as the first line; the second key keeps its own name |
| full, `left_on`/`right_on`, `coalesce: true` | `sample_id`, `gene`, `depth` | one key, named as the FIRST table's key |
| right, `on`, default | `gene`, `sample_id`, `depth` | only QC's ids (S2, S3, S4): the second table leads |
| right, `left_on`/`right_on`, default | `gene`, `isolate`, `depth` | the key takes the SECOND table's name |

Facts that matter for science:

1. **By default a full join keeps two key columns.** The id of an entity is then in one column or the other, never guaranteed in `sample_id`.
2. **A later filter on `sample_id` can lose rows silently.** After a default full join, `sample_id != S2` (rows with no value removed) dropped the S4 row, whose `sample_id` is empty. With "keep rows with no value" S4 stays. [checked: run]
3. **Removing an entity on ONE side of a full join does not remove its row.** Removing S2 from AMR only, S2 is still in the joined table, with empty AMR columns (`coalesce: true`: in `sample_id`; default: only in `sample_id_right`). Removing it from BOTH inputs removes it. [checked: run]
4. A recipe can write `coalesce` today: the action passes it to Polars [checked: run, the params of `polars_join`; `libs/transformer/src/transformer/actions/polars_calls.py:291-298`]. It is not a required parameter [checked: `polars_calls.py:60`].
5. The engine's plan (what the walk checks every reading against) comes from Polars itself, so it already shows these columns [checked: `app/modules/plan_composer.py:10, 84`; the lazy schema in the run].

Point 3 is different from a left join, where removing S2 from the first table removes S2 from the result. With a full join, a sample stays unless it is removed on both sides.

## 3. Options

**Option A. Follow a full join only when the recipe writes `coalesce: true`; also follow a right join (default form).**
- What the user sees: with `coalesce: true`, the places behind the join are normal (tickable); both input tables are linked to the one key column. "Remove from all" writes at both inputs, so the sample is gone from the result [reasoned; the result of removing on both sides is checked by run]. A full join without `coalesce: true` (and a right join with `coalesce: false`) stays red as today.
- Science risks: rows that exist on one side only get empty values on the other side, as with a left join today: natural. The real pitfall is point 3: if the user unticks one input in "remove from all" (allowed, D-0499), or writes the removal at one input only, the sample stays in the joined table with empty values. The trial would show the joined table as "table changed", not as "sample still there" [reasoned]. Whether the app says so is a choice for Eve (see "flags").
- Work: in `step_effects.py` read `coalesce`, add one branch to `predict` (key column from both sides; the second table's other columns copied with the suffix rule; for a right join the key takes the second table's name and its suffix falls on the second table's clashing columns, as the run shows); the list of followed kinds becomes a list of (kind, coalesce) pairs. The walk code itself needs little: it already links both key sides for a followed join (`lineage_walk.py:317-344`). Every reading is still checked against the engine's plan, so a wrong reading turns grey, never green [checked: `step_effects.py:227-251`].
- Tests: an engine-proof test per kind and per `coalesce` value (like the semi join's), with `on` and with `left_on`/`right_on`, clashing names, rows on one side only; the walk ticks both inputs; "remove from all" writes at both and the result has no S2; removal at one side leaves S2 (the test of point 3); a drop of a key before the join is refused, a drop of another column is allowed; the partition test of kinds is rewritten; the sentence test (D-0454) for the forms still red.

**Option B. Follow a full join in both forms (with and without `coalesce`).**
- What the user sees: every full join tickable. After a default full join the id lives in two columns.
- Science risks: higher. A removal or filter written AT or AFTER the join on one key column misses rows whose id is only in the other column (point 2). "Remove from all" at such a place would need a condition on two columns, which an audit step cannot write today (one column per filter) [reasoned]. So places after the join would still need a special rule.
- Work and tests: Option A plus two-column handling in "remove from all" and in the drop gate; more cases to prove. Not recommended.

**Option C. Do nothing now.** Full joins stay red (D-0452, D-0844). The recipe documentation keeps saying not to use them and why (D-0486). No risk to the demo.

**Flags (decisions an option touches).**
- A narrows D-0452 and D-0844 for `coalesce: true` (the purpose of D-0887). The sentence of D-0454 would list "full join without `coalesce: true`" instead of "full"; the docs of D-0486 change for these forms.
- A does not make `coalesce` required (that would reopen the required-parameter list of D-0036). A checker advice "write `coalesce: true` to have this join followed" would be new; D-0452 lists a checker advice as NOT decided.
- Point 3 meets D-0501 (no warnings for natural downstream consequences) and D-0499 (the user may untick). Is "the sample stays in the joined table" a natural consequence, or a fact to tell at the moment of the untick? OPEN, for Eve.
- A metadata join must be a left join (J16) [checked: `recipe_check.py:942-950`], so a full join can only join data tables. With the id completion (every table that declares the entity id gets the union of the ids before its steps, `rules_data_analysis_recipe_structure.md` section 13), two such tables hold the same ids at the start; a full join then differs from an inner join only where recipe or audit steps removed rows on one side. That is exactly point 3 [reasoned].

## 4. Shipped recipes that use a full join

None. **[checked: grep]** Over every YAML under `config/`, `assets/` (Gallery bundles, demo recipes, templates), `testing/`, `libs/`, `app/`: the join kinds written are `left` (40) and `inner` (2); no `full`, `outer`, `right`, `anti` or `cross`. The demo deployment reads `config/data_analysis_recipes/pipelines/` [checked: `config/deployment/demo/202612_demo_deployment.yaml:48`]; the cgMLST demo recipe uses `left` only [checked: `assets/demo_recipes/cgmlst_hamming.yaml:134, 178`]. `USER_DIRECTORY` holds no recipe with these kinds [checked: grep]. **The demo is not affected.** Full joins appear only in the unit tests of the walk.

## 5. Recommendation

- **Option A, built after the demo.** It follows the only full-join form where the id stays one column, keeps the plan check as the safety net, and adds the right join at small extra cost. Option B is not recommended (two key columns break the one-column audit step).
- **Why after:** no demo recipe uses a full join, so the demo gains nothing; and A changes the reading the drop gate uses at Try (`trial_handlers.py:230`), which is on the demo path, three days before the freeze (Friday 2026-12-04 18:00). Build time is not the argument (D-0268); the argument is risk on the demo path with no benefit for it.
- **Two answers needed from Eve before building A:** (1) follow only with `coalesce: true` (and keep the default form red), yes or no; (2) whether the app tells the user, at an untick or a one-sided removal, that a full join keeps the sample in the joined table (point 3).
