> REPLACED on 2026-12-03 by D-1034 (sessions as sandboxes: the session folder holds its template copy and its data copies; the shared store `data_hashed/` goes; W4a SESSION-SANDBOX). Live file: `.claude/design/session_workspace.md`. Archive, not a rule.

Old wording of the changed lines (as they stood before 2026-12-03):

- line 12: "every data file it uses ... is **imported** into the app's store and read from there".
- D-0966 row: "Every data file a session uses is imported into the session (store, referred to by the session)."
- D-0721 row: "A session keeps a snapshot of the recipe by hash in the store."
- D-0722, D-0931 row: "A stored file or snapshot is deleted only when no session refers to it."
- D-0720, D-0744, D-0764 row: "Uploads are copied into the store; the hash is taken once; a missing file waits and is named."
- D-0720, D-0836 row (mapping): "Every data file is imported into the session (D-0966)..."; unchanged in meaning.
- Line 89 (W2): "the template is resolved ONCE into **one flat recipe file** (D-0975), kept by hash in the store; the register points to it."
- Line 91 (point 4): "**Every data file** of a session is imported into the store and read from there through one function (`locate_dataset_file`)".
- W4 Cost paragraph: "Each distinct file once in the store, shared by every session that uses the same bytes. All test data is 4.3 MB ... Large pipeline data is doubled on disk (question 8)".
- Order list items 8 (W4) and 12: "**W4** data into the session and the example-data file (needs question 4)." and "Items 26 to 28 (S7, the metadata update) after W4".
- W5 risk: "unless the import is rewritten to the session store in the same slice".
