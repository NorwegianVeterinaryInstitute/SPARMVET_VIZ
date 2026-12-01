# The ids of a pair table (cgMLST Hamming): the options

Part 2 of the study, for the owner. Read-only: no repository file was changed, scratch runs only under `tmpAI/demo_upload_study/`. Labels: RAN (I ran it, scratch recipe, 6 isolates so every line can be read), READ (code at file:line), REASONED (my inference), SIMULATED (computed with plain Polars, NOT the app's code, because the option needs a code change).

## 1. The problem in plain words

A cgMLST table of Hamming distances has one line per PAIR of isolates, with two isolate columns (`Isolate1`, `Isolate2`). When each pair is written once, the last isolate of the list appears only in `Isolate2`.

Today the rules of the ids look at ONE column of a table, the first one marked `is_entity_id` (READ `libs/utils/src/utils/id_completion.py:211`, `declared_id_columns(schema)[0]`; the docstring says "a table that declares several entity ids is completed on the first one written", and calls it PROVISIONAL, an agent's choice, line 41). So:

1. The isolate that is only in `Isolate2` looks "missing" from the table, and the app ADDS a line for it: empty distances, marker true. RAN: 15 pair lines became 16.
2. An isolate that is in `Isolate2` only and is in NO information line (a typo, for example `ISO99`) is never seen: no warning in the id log at all. RAN: id log "(no id warning)", 6 pair lines have no species.
3. "Remove isolate X from all the data" removes only the lines where X is `Isolate1`. RAN (simulated filter `isolate1 not in [ISO03]`): ISO03 stays in 3 pair lines as `Isolate2`.

## 2. Which option works TODAY, with no code change

**Option C: declare NO entity id on the pair table; only the information table has one.** RAN, both recipe shapes:
- The pair table is not touched: 15 lines in, 15 out, no marker column, no added line.
- The recipe check and the data check pass (no E04 to E07, no S07/J14/J16/J17 message).
- The information table is still completed against itself; the pair table takes no part in the checks.

What it costs (RAN):
- The check "an isolate of the pair table is not in the information table" is NOT made. In the typo case (`ISO99`) the id log is empty (the same as today's default, which also misses it, so nothing is lost compared with `isolate1` only).
- "Remove from all the data" is not offered for the pair table. It lists only the information table. The pair table does not appear in its list of tables not reached (RAN), so a removal by that option leaves the isolate in every pair line. She must write the removal by hand in the pair table, ONE step per isolate column (two steps).
- It leaves D-0589 ("as long as a metadata file is attached, all the original results should receive the ids") unmet for this table: a conscious exception for her to confirm.

Do NOT use today: `isolate1` alone as entity id (the false added line, the half removal, the invisible typo). Declaring BOTH `isolate1` and `isolate2` as `is_entity_id` is accepted by the recipe check and changes nothing in the completion (RAN: still 1 added line, since only the first is read); it only makes "remove from all" offered for each column in turn (RAN: two separate options, `isolate1` and `isolate2`).

## 3. The two recipe shapes, and the two joins (RAN)

- **(i) "Additional information" as an ordinary data table; (ii) as the metadata (`metadata_schema`).** In both I wrote the join "pair table, then the information table twice": `polars_join` left on `isolate1` and again left on `isolate2` with `suffix: "_2"`.
- The rules allow it today: recipe check "no problem" in both shapes (J16 is satisfied: the data table first, both steps `how: left`; J17 is satisfied: a join step exists). The result has `species` (from `isolate1`) and `species_2` (from `isolate2`), plus the marker columns of the information table twice (`..._not_in_original_data` and `..._2`).
- So a pair table needs two joins with the information table (once per isolate column). It works today; the cost is the doubled columns.
- A join makes the id key family contain `isolate1`, `isolate2` and the information `isolate`. Then "remove from all" lists the pair table and the join as NOT reached, with the reason `several_columns` (a table holds two columns of one key family), in every mode (RAN, shapes i and ii). It does not remove wrongly; it removes nothing there. Information table: reached in shape (i); in shape (ii) the metadata is left alone by decision (D-0632), so the option reaches no table at all.

## 4. Options, in one table

| Option | What she writes | What the app does | Pro | Con | Change needed | Decided lines touched |
|---|---|---|---|---|---|---|
| **C** no id on the pair table (today) | Only the information table has `is_entity_id`; the pair table has no `completion` block | Pair table takes no part: no line added, no marker. Checks only between the information table and itself (RAN) | Works now; the pair table is exactly the file; nothing silent added | No id check for the pair table (typo isolate invisible); "remove from all" does not reach it; D-0589 not met for this table | none | D-0589, D-0591 not met for this table (exception) |
| **today `isolate1` only** (the default she would write) | `is_entity_id` on `isolate1` | Adds a line for the isolate only in `isolate2`; isolate2-only typos invisible; "remove from all" half removes (RAN) | none over C | silent wrong results (3 of them) | none | none |
| **A** list of id columns; ids are the values of BOTH columns; a line is added only for an isolate in neither column | `is_entity_id` on both columns; the usual `completion` block | The table "has" an isolate if it is in either column. Pair case P: nothing added (SIMULATED). Typo case Q: `ISO99` found, a line "missing in original table" is added to the information table, and the warning "ISO99 is not in the metadata" appears (SIMULATED, the same result as a symmetric file, which I RAN, see D). An isolate with no pair at all gets a line in the first column, the other columns empty | Keeps every decided line; the same rule as for the other tables (D-0591, D-0589); no rows doubled | The added line for an isolate with no pair has an empty second column (it is true: "no pair"); "remove from all" for several columns of one table is a separate question (below) | `id_completion.py` (Participant holds a list, `read_ids` over all columns, `complete_table` fills the first), the page of the check specification, `orchestrator.py:297` (memo key), `id_log` text, their tests: about 4 to 6 files. The cache key already holds all the declared id columns (READ `id_completion.py:230`) | Changes only the provisional "first column" choice; D-0574, D-0586, D-0589, D-0590, D-0591, D-0597 are met, not reopened |
| **B** same union of both columns for the checks, but the table is never completed (no line, no marker) | both columns declared, plus a new mark such as "relation table" | The table is checked (both directions) and never changed | Pair table is always exactly the file; the typo is found | Needs a new key in the format and a new meaning for check 3 ("every table holds the union") | as A, plus the format key, plus the recipe check (E04 to E06 would not apply to such a table) | **Reopens** D-0574 ("required in the recipe on every result table"), D-0586 (the marker column is kept) and the wording of D-0590/D-0591 (every table holds the union) |
| **D** the file is already long (each pair twice, or each pair twice with a self pair) | `is_entity_id` on `isolate1`; the file comes from the lab script | One column holds every isolate: nothing added (RAN, `sym` and `selfsym`); the typo `ISO99` is found (RAN: "1 id not in the metadata: ISO99", a line added to the information table) | Works today with the present code | Rows doubled (below). Every plot of pairs counts each pair twice unless the recipe removes the mirror lines: a silent change of counts. A removal of isolate X still needs two filters (RAN: 5 lines with X remain as `isolate2`). A tier-1 reshape cannot do it: the completion reads the file BEFORE any step (READ the module docstring), and there is no concat action in the registry (RAN grep: no concat or vstack action; READ: `polars_unpivot` is limited to tier 2 and joins, `polars_calls.py:106`, context `T2ASM`, my reading of the name) | none in the app; the lab script (D-0596 puts data preparation in the Lab or the user's tools) | none |
| **E** "this table is a relation" marker that excludes it from the completion but includes it in the checks | as B | as B | as B | as B | as B | this is B |

Sizes of D (RAN, `size_run.py --sym`, whole opening):

| Isolates | Lines in the file (each pair twice) | TSV | Opening | Peak memory | Warning of 1,000,000 rows |
|---|---|---|---|---|---|
| 1,000 | 999,000 | 44 MB | 4.4 s | 891 MB | no (just under) |
| 2,000 | 3,998,000 | 176 MB | 15.1 s | 2.1 GB | yes |

(Each pair once: 500,000 lines and 22 MB, 2.8 s at 1,000 isolates; 2,000,000 lines and 88 MB, 10.4 s at 2,000.) A tile heatmap on the doubled table is slower again.

## 5. What each option means for "remove isolate X" (an audit filter on the id)

- A removal of an isolate in a pair table is TWO conditions, one per isolate column. Only the step "remove from all the data" is written for ONE key column (`removal_step(column, values)`, READ `remove_from_all.py:284-287`: one `modif_filter` on one column).
- C and `isolate1` only: the option does not fix this; with `isolate1` only it is worse: it is OFFERED for the pair table and removes half of the lines (RAN).
- A: the option would have to write two steps for a table with two declared columns, or be offered per column as today. That extension is NOT decided and NOT built; I flag it. Until then the user writes the two steps by hand, which is a visible step in the audit.
- D: the same two steps (RAN: the mirror lines remain after one).
- In every case the removal in the information table is a separate place (the ids of the information table are in a different table).

## 6. The risk of a silently wrong result, by option

| Option | Silent risk |
|---|---|
| today `isolate1` only | three (false line, invisible typo, half removal) |
| C | one: the typo isolate in `isolate2` is not checked; the option "remove from all" does not list the pair table, so a user may think the isolate is gone (it is not) |
| A | low: the added line for an isolate with no pair is marked and logged; "remove from all" for several columns must be fixed before it is offered for such a table (else half removal as today) |
| B | as A, without the added line |
| D | counts doubled in every plot of all pairs, unless the recipe removes mirror lines; half removal as above |

## 7. Recommendation

For her recipe NOW: **option C** (no entity id on the pair table), the two joins with `suffix`, and the removal written by hand on both isolate columns. It is the only choice with no silent changes of the table, and it needs no code.

For the app: **option A**. It meets every decided line without reopening one, no rows are doubled, and it finds the typo case that today is invisible. The size is modest (about 4 to 6 files and tests). It needs her decision on three small points, not decided anywhere I read: (1) that the first declared column is the one an added line is written in; (2) what "remove from all the data" does for a table with two declared columns (two steps, written together); (3) the wording of the log for a table with several id columns.

**Flag first:** option B (and E) reopens D-0574, D-0586 and the sentence of D-0590 that every table holds the union. I do not recommend it. Option D changes counts silently (doubled pairs) if the recipe does not remove the mirror lines. The status "provisional" of the "first column" choice (`id_completion.py:41`) means A changes nothing she decided.

## 8. What was NOT checked

- Options A, B and E are not implemented: their results are SIMULATED with Polars on the scratch files (two cases, P and Q); I did not touch the app's code.
- Only 6 to 7 isolates in the runs (plus the size test for D); a real cgMLST table has other columns (typed and missing alleles per isolate), they play no part in the ids.
- A pair table where every pair is written twice by the pipeline itself, or where self pairs exist, only through my synthetic files; her real file shape is unknown.
- The audit "remove from all" was run through `describe` (what it offers and reaches), not through `apply`.
- Nothing in a browser: the HOME warning block, the red text and the export of the id log for these cases are READ, not seen.
- A join with the information table through a tier-2 reshape (`polars_unpivot` in tier 2, then ONE join): not run.
- Whether the demo owner's real information table holds every isolate of the pair table: unknown.

## 9. Scratch files (all under `tmpAI/demo_upload_study/`)

`pair_ids_run.py` (cases: `--shape i|ii --ids first|none|both|sym|selfsym|noneall --data P|Q --join two|none`), `pair_union_sim.py` (the A and B simulation), and `size_run.py --sym` / `make_data.py --sym` (D sizes); the folder `work_pair/` (scratch recipes and data) and `work/size/n1000s`, `n2000s`.
