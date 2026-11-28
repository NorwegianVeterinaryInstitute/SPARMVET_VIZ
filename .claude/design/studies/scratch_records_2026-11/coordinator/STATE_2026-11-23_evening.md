# Coordinator state, 2026-11-23 night, AUTONOMOUS BUILD (newest; read with the handoff bullet "2026-11-23 EVENING", sub-points A to Q, and `.claude/design/studies/whole_picture_2026-11/WHOLE_PICTURE.md`)

Ledger runs to D-0612 (25ac6a4f); D-0613 (her build order) being written. dev head 7c5ccac3 + later; NOT pushed (she pushes; agents never push).

## Her order in force (D-0613; channel blocks M675, M676)
- T0 is dropped. Tiers are the nodes; the first place is tier 1; the completion runs when the files are read, before tier 1.
- BUILD NOW, AUTONOMOUSLY, for the demo: as functional as possible; the audit can be improved after the demo; HOME and the Gallery first; BLUEPRINT held.
- Open small points: take the agents' lean as PROVISIONAL, write it down, go on. Ask her only for a real blocker or something irreversible.
- ResFinder data file: NOT changed; its 4 missing ids stay; her verification pending (note it in `demo_deliberate_oddities.md`).
- No more quotations of her words: a decision is written once, in plain words, with its ledger number. In briefs, quote the plain sentence from the ledger line's decision field (the hook accepts it). The hook and the rule files are NOT changed (the simplest form was accepted).
- Quota: Sonnet or smaller only; no Opus; few agents; short reports (D-0580, D-0600, D-0601).
- After the build: update WHOLE_PICTURE.md and tasks.md in place; then clean the studies folder (separate commit listing what was removed; quotations removed). Scratch worktrees and scratch files are NOT part of it.
- Guards: commit by file name; a reviewer before every merge; full headless suite after merges; browser tests after the mechanical build; then her manual test.

## BUILD ORDER (accepted; the dependency is real: no join rewritten before the completion exists)
1. RENAME `is_entity_key` -> `is_entity_id`: RUNNING: builder a97f7dbabccb69c4f, worktree ../SPARMVET_VIZ_wt_entity_id, branch task/rename-is-entity-id. Next: reviewer; merge; headless suite.
2. THE NAMES PASS (display names; task NAMES-UI-LABEL-EVERYWHERE in tasks.md; `assets/scripts/migrate_display_names.py`; 524 changes; 3 places no rule covers: leave `info.subtitle`, reword the comments). After 1 (same files).
3. PIECE 2: the three id checks in the data check: numbers and unmatched ids per table; warnings only; the log written automatically. PROVISIONAL: the log in a sub-folder of the user folder; when it cannot be written: the export and the console, with the red warning.
4. PIECE 4: the completion: a required block in the recipe on every result table that declares an entity id, read by the app, before the recipe's own tier-1 steps, reading the metadata as read from its file; marker = a yes/no column (`not_in_original_data`, `not_in_metadata`), required meaning (a few words the check knows); the union of all ids; the third check as a test. PROVISIONAL leans throughout.
5. THE ONE BIG MOVE of the recipes (after 4): the 5 joins rewritten data first (left join on the metadata); `QA_year_types`, `QA_aggregated_no_key` and `VirulenceFinder` into the data schemas; the entity id `sample_id` declared for the six tables of `2_test_data_ST22_dummy` and `figshare_integration`; the marker columns carried, table by table from the original data (scan: tmp/2026-11-23/scan_metadata_joins_and_fixed_lists.md); `2_test_data_ST22_dummy` inner joins with the metadata (her rule: left); the three `demo_abromics` lines stay; the APEC list stays a look-up; Gallery ids postponed.
6. PIECE 7: the red warning with the "I have read this" button in HOME; the export points to the log.
7. PIECE 6: the audit at the chosen places (branch task/audit-slice1-effects-log, wip 42d5ae6d, to continue on the rule of places): as far as it serves the demo.
8. Browser tests; WHOLE_PICTURE.md and tasks updated in place; the cleaning of the studies; report to her; her manual test.

## Rules I keep
- An independent agent checks a signed text on disk before I commit it; a reading is never written as a fact.
- Before committing a ledger line: grep one phrase of the line myself.
- Every brief that runs something: no `pgrep -f` waiter; foreground or PID with a time limit; "I leave no process behind".
- Worktrees have no .venv: tests run with the main tree's interpreter and PYTHONPATH set to the worktree's `libs/*/src` (the reviewer prints the imported file).
- Max 3 agents at once; one branch merged at a time.

## Held
- BLUEPRINT; the two D-0534 builds (reviews to redo); every feasibility run of the study files (now replaced by real tests as the code is built); cleaning of scratch worktrees and 3.2 GB scratch (ask her separately).
