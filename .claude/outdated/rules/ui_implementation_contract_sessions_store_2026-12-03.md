Replaced on 2026-12-03 by slice W4a (SESSION-SANDBOX; D-1034, D-1024, D-1036): the shared store `data_hashed/`, the run folder `recipe_copies/` and the zip without copies are gone; live text: `.claude/rules/ui_implementation_contract.md` sections 9 and 12d. Archive, not a rule.

(since S5 the app KEEPS A COPY of the upload (as built today in its store `SPARMVET-VIZ_APP/data_hashed`; decided, being built in W4a: the session's own folder, D-1034) and this view reads it from there:

When all pass, each file is COPIED into the app's store (`app/modules/data_store.py`: named by the hash of its content, taken once at upload, D-0744; the same bytes kept once); a copy that cannot be made removes the copies made before it in that Apply, and nothing is imported. Only then does the view read the copies (the per-session mapping of the orchestrator, every table of the file: the assigned one and those that share its usual file).

its sync records the upload in the session (the register: `stored`, `store_path`, the uploaded name, the event `data_kept`);

**Status:** the check (a full read of the file), the format refusal, the all-or-nothing Apply, the shared files, the copy in the store and its record are built (steps 2 to 8 above).

the names, the format number 9 (since 2026-12-03, D-0978; 8 since D-0823; 7 at S1) and every sentence are PROVISIONAL)

A session is a REGISTER: `{app folder}/sessions/<session_id>/session.json`, in a folder named by a **stable id**

The register holds (format number 9 since 2026-12-03, D-0978, slice W2: the session holds one flat copy of its template; it was 8 since D-0823, when the saves were renamed `audit_<time>.json`): `schema_version` (9),

`main_data` (`data_hash` and per table `original_name`, `date`, `size`, `sha256`, `stored`),

with the export's one-file writer (`flat_recipe`), as built today: kept in the store as `data_hashed/<hash>.recipe.yaml` (one file per content, deleted with the last session that refers to it); decided, being built in W4a (D-1034): kept in the session folder as one file named by the template id, deleted with the session folder and pointed to by the register (`recipe_copy`).

`DataOrchestrator.recipe_file` is the one function that names the recipe file a view runs (the run file of the copy, `recipe_copies/<hash>/<recipe id>.yaml`, derived); no reader builds the path itself

a copy that cannot be used (gone or changed outside the app, not carried by a zip) or that fails its checks runs nothing

read from the app's copy when that version was uploaded.

**The session's own data (S5, built 2026-11-29):** the tables the session got by upload are read from the copies the app kept (`data_store`);

- **Export session** — downloads the full `SPARMVET-VIZ_APP/sessions/{session_id}/` directory (the register `session.json` and its saves) as a `.zip` for archiving or sharing. Includes the register and all saves (no data bytes).

the sessions folder and the store are byte-equal;

(S10, 2026-12-01) The zip carries the register and the saves, never the data files or the copy of the recipe: the import writes the event `imported` naming the copies this app does not have, tells it in one warning, and a Restore of that session says "imported without its copy" (never "deleted outside the app"); the same file uploaded again puts the copy back. An export bundle

 Whether the copies should travel is a question for the owner (`.claude/design/session_register.md` section 9g).

Validates the session id and the format number, registers in the local `_sessions/` store (an older format is refused, D-0312).

- **Delete session** — removes the session directory and all its ghosts, and the copies in the app's store that ONLY this session used (S5, D-0722); the confirmation names those copies with their size and the day they were kept (a copy another session uses stays). A view that read a deleted copy reads the recipe's own data again, with a notice.
