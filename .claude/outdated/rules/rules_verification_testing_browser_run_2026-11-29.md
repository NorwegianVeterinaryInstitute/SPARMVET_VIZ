> Replaced on 2026-11-29 (ledger D-0798) by the paragraph "Browser tests before a merge and at night" of `.claude/rules/rules_verification_testing.md` section 8. Archive: not a rule, not read as active (D-0770).

Old wording of section 8 (browser run: the full list every time):

Browser tests: all the files the script lists, ONE process at a time (never several browser runs side by side), under the `qa` app features (`test_every_app_features_starts.py` launches each shipped app features by itself). The run takes about an hour (34 of the files took 1 h 9 min on 2026-11-26 on a machine busy with other work); a single file or test takes from under a minute to a few minutes:

```bash
PYTHONPATH=. SPARMVET_APP_FEATURES=qa ./.venv/bin/python -m pytest \
  $(./.venv/bin/python assets/scripts/list_browser_tests.py --browser) -q --durations=10
```
