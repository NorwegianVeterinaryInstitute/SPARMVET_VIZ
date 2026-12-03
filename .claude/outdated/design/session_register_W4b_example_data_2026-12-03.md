Replaced on 2026-12-03 by slice W4b (D-1022, D-0966; live file `.claude/design/session_register.md`, sections 5 and 9o). Archive, not a rule.

Old title line:

# A session is a register (design; slices S1 to S10 built, S6 replaced by W2, the store of S5 replaced by W4a; the rest NOT built)

Old last bullet of section 5:

- **Not in the session folder** (unchanged): the stored Parquet tables (a shared cache keyed by content, ADR-089; rebuilt when missing, on another machine too: D-1036 points 8, 9), the audit log and the id log (`logs/`), the imported bundles (`imports/`). A table with no upload is read at its usual place until W4b (example data) and W6 (pipeline data) import it.
