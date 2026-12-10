Replaced on 2026-12-06 by D-1057 to D-1063 and D-1053 (section 9r of the live file); live file: .claude/design/session_register.md. Old wording, an archive, not a rule.

---
D-0999 (one session per template and the exact same set of main data files), D-1002

---
(`local.yaml` user_data = `tmp/UI_TEST/user/`, demo `tmp/DEMO/user/`, retest `tmp/RETEST/user/`, pipeline_test `tmp/pipeline_test/user/`, the templates `sessions/`)

---
A new page reads the recipe's own data until a session is restored: HOME does not reopen the last session by itself: the user always presses Restore (D-0950, which replaces D-0849 on this point).

---
a `DataStore` component (`app/modules/data_store.py`) beside `SessionManager`

---
so the next read opens the copy of the session of the data now read (the same copy when only the metadata changed).

---
(`SessionManager.hand_over_to_intake`), and the new session holds its own copies of them. The rest of this section stands.

---
D-0999 (one session per template and the exact same set of main data files), D-1028 (a new session on the new template first asks to delete the old session, naming its audit steps; a development rule)

---
It looks again when the run, the data, or the register (Keep) changes and when HOME is entered; the app does not watch the template file, so a template edited while HOME stays open shows the notice at the next of these (choosing the recipe, leaving and entering HOME, a reload).

---
- **W7** (item 73, PROVISIONAL reading of D-1028): "Start a new session on the new template" first copies the data the view reads from the old folder into the view's intake (`hand_over_to_intake`; a copy that fails refuses, nothing deleted), then deletes the old folder; HOME's sync gives the new session its own copies.

---
the question is asked only when no session of this template exists on exactly its example files as they are now (D-0999). When one exists and holds its own copies, a new page reads that session's copies at once, without the question (`example_session`, `follow_example_session`, effect `_follow_existing`, priority so that it runs before the outputs of the same flush), as a reopening (D-0723; the saved steps are applied only by Restore, D-0950).

---
- **"Start a new session on the new template"** (D-1028): offered only when the template passes its gate (`bootloader.copy_gate`, ADR-107). It opens a question (`session_handlers._ask_new_session_on_template`) that names the old session (its label), its audit steps (how many and where they are written: `new_session_question`, read from the newest save, read only), the audit log that goes with it, the copies the deletion also deletes (the old session's copy of its template; the same block as the Delete question) and says that THE DATA STAYS THE SAME. Cancel (or closing the question) changes nothing: the register is byte-equal (tested in the browser). The yes (`template_notice.start_new_session`) checks that the view is still on that session and that the template still passes its gate, deletes the old session (`session_manager.delete_session(keep=)`: its folder, its audit log, the copies only it used EXCEPT the ones the view reads), makes the view forget the run on the old copy, and gives the view the template as it is now (`recipe_run`: no session of this template on these data exists, so the opener imports it fresh). HOME's sync then writes the register of the new session with that copy (the same path as every new session, D-1006), with no audit steps; the handler clears the deleted session's steps from the view's state (they went with the session: they are not "set aside for later"). A refusal (the view is on another session, the template fails its gate, the folder cannot be written) deletes nothing.

---
- **The data stays the same** (review F1; PROVISIONAL, a coordinator reading of D-1028: "only the template changes"; to be confirmed by Eve): the uploaded main data and the current metadata the view reads (its per-session mapping, `orchestrator.session_files`) are left as they are, and the copies they name are not deleted although only the old session used them (`session_manager.delete_session(keep=)`, `stored_files_only_of(keep=)`). HOME's sync then makes the new session on the same files and records the same copies (the same path as an upload), so the new session has the same main data identity (D-0999) and the same current metadata version. What is deleted is the old session, its audit steps and its audit log, its copy of the old template and its earlier metadata versions. A copy another session uses stays as before. W4a (D-1034) moves copies into the session folder: the new session will then need the copies handed over, and `keep=` is the one place to change. The copies stay in the store, referenced by no session, from the deletion until HOME's sync writes the new register (a moment); if that write fails they show in the store index as a copy no session uses.

---
- **Seen while building (not W7):** deleting the OPEN session with the plain Delete leaves its audit steps in the view's state, and the next sync says "The audit steps ... stay in the session of the earlier data ... they are back when that data is loaded again", which is false after a deletion. W7 clears the view in its own flow; the plain Delete is reported to the owner.
