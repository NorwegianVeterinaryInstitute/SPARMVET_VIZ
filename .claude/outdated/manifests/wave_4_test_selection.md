# Wave 4: the browser test run (manifest, 2026-11-29)

Order: Eve's, ledger `D-0798` (before a merge: the full headless suite and the browser tests a script selects plus a fixed smoke set; the full browser list at night on `dev` and before the demo). Task TEST-SELECTION, branch `task/test-selection`.

| Old wording | Moved to | Replaced by |
|---|---|---|
| `rules_verification_testing.md` section 8: "Browser tests: all the files the script lists, ONE process at a time ... about an hour" and its command | `.claude/outdated/rules/rules_verification_testing_browser_run_2026-11-29.md` | the paragraph "Browser tests before a merge and at night" of the same section |
| `agent_dispatch_howto.md` section 7: "When the full test suite runs (Eve, 2026-11-28; ... M741)" | `.claude/outdated/workflows/agent_dispatch_howto_test_runs_2026-11-29.md` | the paragraph "The controls before a merge, and the nightly run" of the same section |
| `eve-test-env.md` section 3: the bullet on D-0285 ("the full run before a merge or a push") | stays here: the bullet now says the browser part is changed by `D-0798`; old text: "Ledger D-0285: pytest-xdist only for tests that can run in parallel; no duplicate full runs; targeted runs per change; the full run before a merge or a push." | section 6 of the same file |
| `CLAUDE.md` section 2.1, the sentence "the coordinator merges one branch at a time and has the `reviewer` run the full test suite after each merge." | stays here: "... after each merge." | "... run the full headless suite and the selected browser tests before each merge; the full browser list runs on dev every night (D-0798)." |
