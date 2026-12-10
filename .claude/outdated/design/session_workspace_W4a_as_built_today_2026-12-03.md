Replaced on 2026-12-03 by slice W4a (SESSION-SANDBOX; D-1034, D-1024, D-1036): the lines below said that the store `data_hashed/` was as built today and that W4a was not built; live text: `.claude/design/session_workspace.md` and `.claude/design/session_register.md` section 9n. Archive, not a rule.

# A session works on its own copy of the recipe and its own data (design; Z, W1, W3 and W2 built, the rest NOT built)

is **imported** into the session's own folder and read from there (DECIDED, D-1034; as built today it is imported into the app's store, being moved in W4a); there is no hidden fallback

| D-0966 | Every data file a session uses is imported into the session (D-1034: its own copy in the session folder; as built today, the store, being moved in W4a). NOT decided

(D-1034, DECIDED: the snapshot is the session's own file named by the template id, in the session folder; as built today, the store; being built in W4a.) |

(D-1034, DECIDED: the store goes; deleting a session deletes its folder. The Parquet cache stays shared, keyed by content.) |

| D-0720, D-0744, D-0764 | Uploads are copied into the session folder (D-1034; as built today, the store); the hash

kept in the session folder as one file named by the template id (DECIDED, D-1034; as built today, kept by hash in the store, being moved in W4a); the register points to it.

read from there through one function (`locate_dataset_file`) (DECIDED, D-1034; as built today, the store, being moved in W4a); there is no fallback

8. **W4a** SESSION-SANDBOX (DECIDED, D-1034, D-1024): the session folder layout, the store removed, the zip is the folder, format 10; earlier sessions are not converted and are deleted (D-1024). PROVISIONAL, D-1036: sessions made between W2 and W4 are deleted at the W4 merge; the Parquet cache is rebuilt on another machine.

- **Cost.** (DECIDED, D-1034: the same file used by several sessions is stored once per session, in each session folder; the zip is the folder (D-0981, D-1023). PROVISIONAL, D-1036: a file read by two tables of one session is copied once.) Former text: each distinct file once in the store, shared by every session that uses the same bytes. All test data

### W4: every data file into the session; the example-data file (D-0966, D-0967, D-0970) `[opus/high]` (split, DECIDED D-1034: W4a SESSION-SANDBOX, then W4b the example-data file, D-1022)

