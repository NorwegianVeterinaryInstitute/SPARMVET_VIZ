> REPLACED on 2026-12-03 by D-1034 (the store `data_hashed/` goes; each session folder holds its copies). Live file: `.claude/rules/ui_implementation_contract.md` sections 9 and 12d. Archive, not a rule.

Old wording of the changed sentences (as they stood before 2026-12-03):

- Section 9 (Metadata Ingestion): "since S5 the app KEEPS A COPY of the upload in its store `SPARMVET-VIZ_APP/data_hashed` and this view reads it from there (...)".
- Section 12d (W2 paragraph): "the view runs that session's OWN copy of the template: ONE flat file ... kept in the store as `data_hashed/<hash>.recipe.yaml` (one file per content, deleted with the last session that refers to it) and pointed to by the register (`recipe_copy`)."
