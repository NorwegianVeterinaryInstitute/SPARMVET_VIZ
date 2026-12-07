> REPLACED on 2026-12-03 by D-1034 (the store `data_hashed/` goes; the session folder holds the session's copies; register paths relative to the session folder, D-1036). Live file: `.claude/design/session_register.md` section 5 and decision 6. Archive, not a rule.

Old wording of the changed lines (as they stood before 2026-12-03):

- Row 6: "...holding EVERYTHING the app writes there: `data_hashed/`, the sessions, ..."
- Decision 6: "The data a session needs is kept by the app, copied at upload into `data_hashed/` and read by hash (section 5); the user's own files are never replaced."
- Section 5 heading: "## 5. The data a session needs: a store, read by hash (HER DIRECTION, relayed 2026-11-28; M729; the details are PROVISIONAL)"
- Section 5 layout: "**Layout (PROVISIONAL).** `data_hashed/<sha[:2]>/<sha>.<ext>`, one copy per distinct file whatever the number of sessions; `data_hashed/INDEX.md` ... reference counting ..."
- Register note: "The register records per main table and per metadata version `stored` and `store_path`; ..."
