Replaced on 2026-12-03 by slice W4a (D-1034): the copies are in the session's own folder, not the store; live text: `.claude/design/home_guardrails.md`. Archive, not a rule.

An accepted file is KEPT as a copy in the app's store and read from there; the recipe's data file, the pipeline's folder and a bundle's folder are never written (S5) | `app/modules/data_import_check.py` (the check, `keep_all`, `apply_import`), `app/modules/data_store.py` (`put`)

| `app/modules/data_store.py` (`stored_data_problem`), `app/handlers/session_handlers.py` (`_restore_session`), `app/modules/orchestrator.py` (`StoredFileMissing`) | `test_data_store.py::

An upload is kept as a copy in the app's store, its name, date and hash are recorded in the session,

| `test_data_import_check.py`, `test_data_store.py` | D-0720, D-0746; S8 |
