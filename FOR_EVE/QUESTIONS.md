# Questions for Eve

Owner: the coordinator. Scribe refresh 2026-12-01 night, after Eve's answers of that night (commit 538f9053). Earlier refreshes are in git.

**Rules (short).**
- A question is listed here only when the ledger (`.claude/knowledge/decision_ledger.md`) does not answer it. Search the ledger first and name the lines checked.
- Only Eve decides. Until she answers, the build goes on with the recommendation, marked PROVISIONAL.
- When Eve is answering, no agent writes in this file. Agents write here only after she says she is done.
- Her answers go to the ledger. They never stay only here.

## Open questions

### 4. Times written by the app
- **What.** Every time the app writes (session, export, audit log) is now local time with its offset, for example 2026-12-01T21:05:00+01:00. No decision named the form. Built on the branch task/audit-followups.
- **Question.** Is this form fine?
- **Ledger checked.** none found.

@eve: Explain pros and cons - if we deploy with an app eg in different countries on different time zones. One possible solution would be a "universal time" and give the user the correspondance eg +2 h -2h depending on its time zone ? 

Coordinator's answer (2026-12-02):
- **Local time with offset (today, D-0928).** For: readable at the place where it was written. Against: the files cannot be sorted correctly as plain text when their offsets differ.
- **Universal time (UTC, written with `Z`) in all files, shown on screen in the browser's own time zone with the offset written.** For: comparing and sorting give the same result in every country, and the time never shifts at daylight saving. Against: a raw file is harder to read by eye; showing the reader's own time needs a small browser script that tells the server the time zone.
- **Options.** a. Keep D-0928 (local time with offset). b. Universal time in the files, local time on screen. c. Keep D-0928 now, decide b after the demo.
- **Recommendation.** b. It would replace D-0928 in its form for the files; the screen shows the reader's time with its offset. Nothing changes before her answer.
- **Ledger checked.** D-0928 (the one form of the app's times).

### 7. Test expected-error types (housekeeping)
- **What.** Four tests whose expected error type is unsure: `app/tests/test_data_import_check.py` (one error type, `IngestionError`, recommended); `app/tests/test_export_ready_button.py` (narrow to the Playwright timeout, recommended); `libs/viz_factory/tests/test_registry_audit_vs_plotnine.py`; `libs/viz_factory/src/viz_factory/scales/__init__.py` (import the module, recommended). Agent housekeeping: the build goes on with the recommendation.
- **Ledger checked.** none found.

@eve: yes : recommendations with pro and cons of the different choices, agent architect and data scientist.

Status (2026-12-02): the viewpoints are in `tmpAI/panel/q7_expected_errors/architect.md` and `scientist.md`. Sites 2 and 3 are merged (commit 5bdb1ed1); one site was already done. Site 1, the data-import test, waits for her choice: four of its seven damaged-file cases raise a raw Polars error (ComputeError) when the data is read, not the app's IngestionError with a tip. So "IngestionError only" cannot pass without a change in the engine (ADR-034).
- **Options for site 1.** a. Wrap the engine's read errors now, then narrow the test. b. Now: each case expects the error type it raises today. After the demo: the engine wrap, then narrow the test.
- **Recommendation.** b.
- **Ledger checked.** D-0936 (the recommendations of this item are decided; the choice for the data-import test is not in the ledger). 

### 9. Which deployments load Blueprint (does not block the demo)
- **What.** D-0848 (2026-11-30): Blueprint must stay visible and load, but it is not used to make recipes until it is designed. D-0884 (2026-11-30): the demo deployment loads neither Blueprint nor Test Lab. The ledger does not say which other deployments load Blueprint.
- **Options.** a. Every deployment except the demo loads Blueprint (the coordinator's reading of D-0848 and D-0884). b. Only the developer deployment loads Blueprint; the others do not. c. Say nothing in the records; the choice stays as the deployment files set it.
- **Recommendation.** a. The demo is not affected: its deployment is fixed by D-0884 whatever you answer.
- **Ledger checked.** D-0848, D-0884, D-0846, D-0847.

@eve:

### 10. Growth warning of the sessions panel: keep the limits and the words? (does not block the demo)
- **What.** The sessions panel warns when the app folder or the sessions grow large (session_growth.py, LIMITS). The warning only tells: it deletes and blocks nothing (D-0722). Limits as built, all PROVISIONAL: app folder above 1 GB (strong above 5 GB); above 30 sessions (strong above 100); a sentence for sessions not used for 6 months when they use more than 100 MB.
- **Options.** a. Keep these limits and words. b. Change the numbers (name them). c. Remove the warning.
- **Recommendation.** a, to be checked on real data after the demo.
- **Ledger checked.** D-0722 (deletes nothing by the warning); the limits are not in the ledger.

@eve:

### 11. Restore and Delete per audit inside a session? (does not block the demo)
- **What.** Today Restore and Delete work per session. A session shows one audit on screen. Should Restore and Delete also work for one audit inside a session, when a session holds more than one?
- **Options.** a. No: per session only, as built. b. Yes: each audit of a session has its own Restore and Delete.
- **Recommendation.** a until a session really holds several audits in use.
- **Ledger checked.** no decision found on this point.

@eve:

### 12. Does the lookup of a session use the new index? (does not block the demo)
- **What.** The session register is the truth; the new index only speeds up the sessions panel and the growth warning. The lookup of a session (ensure_register) still reads the registers.
- **Options.** a. Keep reading the registers for the lookup (safe: the index can never give a wrong answer). b. Let the lookup use the index (faster on many sessions; a stale index would need a check).
- **Recommendation.** a.
- **Ledger checked.** S3 slice of session_register.md; no decision found on the lookup.

@eve:

### 13. Does HOME reopen the last session by itself after a reload? (N-2; does not block the demo)
- **What.** D-0849 (2026-11-30) option a: before the demo the user presses Restore after a reload, if there is time; option b: HOME reopens the last session by itself, after the demo. The session design page says this is not decided. The coordinator follows D-0849 (the later line) and will correct the page.
- **Options.** a. Yes, as D-0849 says: option b after the demo. b. No: the user always presses Restore.
- **Recommendation.** a. Item 8 of the handoff waits for this answer and is not placed in any lane until you confirm.
- **Ledger checked.** D-0849.

@eve:

### 14. Format of the tag of a joined table, for example "= A + B + meta" (N-3; does not block the demo)
- **What.** A short tag shows what a joined table is made of (D-0813, after the demo: "yes would be nice"). Question: is this format fine?
- **Options.** a. Yes, the format "= A + B + meta". b. Another format: please write it.
- **Recommendation.** a.
- **Ledger checked.** D-0813.

@eve:

### 15. Session names and the refusal of old session files (N-4; does not block the demo)
- **What.** The session names are PROVISIONAL (see the open point Q-029 of the earlier question list). Old session files are refused by the new format (D-0823, D-0824): they are not read and not converted.
- **Options.** a. Keep the names and the refusal of old files as built. b. Change the names (name them), or allow old files to be read.
- **Recommendation.** a.
- **Ledger checked.** D-0823, D-0824.

@eve:

### 16. Wording for two metadata ids that differ only by capitals or spaces (N-5; does not block the demo)
- **What.** The refusal of a duplicated metadata id is decided (D-0888). The note for ids that differ only by capitals or spaces is not yet written; its wording is to be seen when it is built.
- **Options.** a. Say so, and name both ids and their lines. b. Say nothing about it.
- **Recommendation.** a. The wording itself is checked on screen when it is built.
- **Ledger checked.** D-0888, D-0775.

@eve:

### 17. Restore on an edited recipe (BLOCKING the merge of the session branch, D-0721)
- **What.** Session slice S6 (branch `task/session-s6`, commit fe7a0c53, not merged) keeps a copy of the recipe each session was opened on. At Restore, when the recipe on disk differs, one warning names the files that differ. The steps still run on the recipe ON DISK. D-0721 says that a Restore uses the recipe that was used, so as built D-0721 is met only in part.
- **Options.**
  - a. Keep as built: the warning tells, the steps run on the disk recipe. Least risk before the demo. It departs from D-0721 until option c is built. The scientist accepts it only as an interim, with three conditions: (1) the export names the hash of the recipe saved and the hash of the recipe run, and the names of the differing files, inside the export files; (2) the warning stays visible in the view, not as a one-time message; (3) per step on a differing recipe, the rows it removes now are shown against the rows when it was written.
  - b. Refuse Restore when the recipe differs. Small and never wrong, but every session of an edited recipe is unusable until S7. It also departs from D-0721, which chose the snapshot and not the refusal (D-0721, option b not chosen).
  - c. Run the session on the kept copy, as its own slice S6b. The only option that meets D-0721. It needs one function that gives the recipe file of a session, used at 16 places; plot slots from every kept copy; the gate, the export and BLUEPRINT working on that path. About 2 days with browser tests; high risk before a freeze.
- **Recommendation.** a for the demo, with conditions (1) and (2) built before the merge, and the demo script that edits a recipe, restores it and checks the export text. Then c as S6b right after the demo and before S7. Both the architect and the scientist reject b.
- **What waits for it.** The merge of `task/session-s6`; the wording of the limit in `current_limits.md` ("not built" for a Restore on the copy); the demo script. Sub-questions for you: what BLUEPRINT and the export show for an old copy; whether a missing or damaged copy refuses Restore once option c exists (item 19).
- **Ledger checked.** D-0721 (the snapshot, option b not chosen), D-0716, D-0744, D-0722. Sources: `tmpAI/panel/s6-restore-copy/architect.md`, `scientist.md`, `tmpAI/reports/session-s6_builder.md`.

@eve:

### 18. Session format number after the copy of the recipe (not blocking)
- **What.** S6 added the field `recipe_snapshots` to the session register without raising the format number. Older sessions stay usable and get a copy the next time they are seen.
- **Options.** a. No raise (as built): older sessions keep working. b. Raise to number 9: every earlier session is refused as a whole (D-0312).
- **Recommendation.** a.
- **What waits for it.** Nothing; the merge of `task/session-s6` goes on either way.
- **Ledger checked.** D-0312, D-0721, D-0823 (the format number 8).

@eve:

### 19. A missing or damaged recipe copy at Restore (not blocking)
- **What.** When the kept copy of a recipe is missing or damaged, Restore tells the user but does not refuse. Nothing depends on the copy yet, because the session still runs on the disk recipe (item 17).
- **Options.** a. Keep: tell, do not refuse (as built). b. Refuse Restore once, like a missing data copy, when option c of item 17 exists.
- **Recommendation.** b, but only once option c is built.
- **What waits for it.** Item 17 (option c). Nothing before.
- **Ledger checked.** D-0744 (the check at Restore), D-0050 (no silent error), D-0721.

@eve:

### 20. Should the script `check_recipe_ids.py` also flag an `id:` that differs from its file name (not blocking)
- **What.** The new script `assets/scripts/check_recipe_ids.py` (branch `task/data-checks`, commit b0c1201b) checks the ids of the recipe files. ADR-092 already makes the recipe check report an `id:` that differs from the file name, so the same finding can be reported twice.
- **Options.** a. No: the script checks what its name says, the recipe check keeps the file name rule (as the builder proposes). b. Yes: the script also reports the difference.
- **Recommendation.** a.
- **What waits for it.** Nothing; the branch can be merged either way.
- **Ledger checked.** ADR-092 (`rules_data_analysis_recipe_structure.md` section 12). The builder's report names D-0924 (option b, key name) as not built; the coordinator did not re-read that line in this pass.

@eve:

### 21. Which recipe folders the pre-merge routine checks with `check_recipe_ids.py` (not blocking)
- **What.** The script takes the folders as arguments and has no folder of its own. Someone must name the folders each time the routine runs.
- **Options.** a. Name the folders in the pre-merge routine (for example the pipelines, the retest, the templates and the deployment folders). The script stays general. b. Put a default list of folders into the script.
- **Recommendation.** a.
- **What waits for it.** Nothing; the routine can be written after the merge of `task/data-checks`.
- **Ledger checked.** none found in this pass (the builder's recommendation, `tmpAI/reports/data-checks_builder.md`).

@eve:

### 22. Session zip: do the kept copies travel in it? (does not block the demo)
- **What.** The session zip holds the register and the saves, and no data bytes (built on branch `task/session-s10`, commit 5378ce2c, not merged). After an import the recipe copy and the data are missing: the data must be uploaded again, and the recipe notice says so.
- **Options.** a. As built: nothing travels. b. The recipe copies travel (they are small); the data does not. c. Both travel, with a size warning and a tick "include my data files", as in D-0301.
- **Recommendation.** b. The recipe notice then works after an import, and "no data bytes" still holds.
- **What waits for it.** Nothing is merged or changed until you answer. Item 24 (where the id log of an old session is found) depends on this answer.
- **Ledger checked.** No line on what the zip holds. Related: D-0720 (copies in the app's store), D-0722 (what is deleted), D-0301 (the model for option c).

@eve:

### 23. Deleting a session also deletes its id log? (does not block the demo)
- **What.** The id log of a session (`logs/id_logs/<session id>.id_log.yaml`, S9) stays when the session is deleted. The audit log of a session goes with it (D-0683).
- **Options.** a. Yes: the id log goes with the session, and the confirmation says so. b. No: the id log stays.
- **Recommendation.** a, with one sentence in the confirmation. Exports made before keep their own copy of the id log.
- **What waits for it.** The merge of `task/session-s9` (commit 066eebf4) does not change the deletion until you answer.
- **Ledger checked.** D-0683 (the audit log goes with its session), D-0748 (the logs), D-0894 (the logs stay in the app folder).

@eve:

### 24. Where is the id log of an older or deleted session found? (does not block the demo)
- **What.** Today the id log of a session is found only in the app folder. Once the session is deleted (item 23), its id log can no longer be found there. Sessions can also be moved to another machine by the zip.
- **Options.** a. The app folder only (as built). b. Carried in the session zip. c. Listed in the Session Management panel.
- **Recommendation.** b.
- **What waits for it.** Items 22 and 23.
- **Ledger checked.** D-0748, D-0894 (the logs in the app folder), D-0683.

@eve:

### 25. Old id logs named by recipe: leave them? (does not block the demo)
- **What.** Id logs written before S9 are named by recipe. They stay where they are, the app no longer reads them, and the click "I have read this" is asked again for the session.
- **Options.** a. Leave them (as built). b. Note them in the README of the app folder.
- **Recommendation.** a.
- **What waits for it.** Nothing.
- **Ledger checked.** None found on the names of the old id logs. Related: D-0582, D-0585 (the id warning).

@eve:

### 26. S7 (metadata update of a session): which set of ids may a new metadata file use? (BLOCKS SLICE S7)
- **What.** D-0714 says an id that is not in the session's total set is refused and named. The total set is not defined yet.
- **Options.** a. The ids of the main tables plus the ids of the previous metadata (the union D-0572 already uses). b. The ids of the main tables only.
- **Recommendation.** a.
- **What waits for it.** Slice S7 (size 4, state "design") cannot be dispatched until this is answered.
- **Ledger checked.** D-0714 (option A: entities left undescribed are allowed), D-0572 (the union of the ids), D-0713 (the session model).

@eve:

### 27. S7: a metadata update refuses a new id; does that fit "nothing blocks"? (BLOCKS SLICE S7)
- **What.** D-0714 says a new id is refused and named. D-0715 says a metadata update never blocks. Reading of the builder: the refusal applies to that uploaded file only; the user corrects the file and uploads it again; nothing in the session is blocked.
- **Options.** a. Yes, that reading holds: the file is refused, the session is not. b. No: a new id is accepted and only warned about. c. Another rule (name it).
- **Recommendation.** a. It matches D-0763 (a wrong file is refused as a file) and keeps the session usable.
- **What waits for it.** Slice S7.
- **Ledger checked.** D-0714, D-0715 (never blocks), D-0763 (a wrong file refused as a file).

@eve:

### 28. S7: where are the re-measured rows and the steps that cannot run shown? (BLOCKS SLICE S7)
- **What.** D-0715: after a metadata update each audit step is applied again, the rows it removes are measured again and shown, and a step that cannot run is set aside. Today a step that cannot run raises one error on the plots it reaches; nothing is set aside.
- **Options.** a. On the card of the step in the audit panel. b. In the result of Data Import. c. In both places.
- **Recommendation.** a.
- **What waits for it.** Slice S7.
- **Ledger checked.** D-0715 (the re-measure and the set-aside). The present error behaviour is the audit run as built (`rules_data_engine.md`, the audit places).

@eve:

### 29. S7: is "update to the current recipe" part of S7, or its own slice? (BLOCKS SLICE S7; tied to item 17)
- **What.** A session keeps a copy of the recipe it was opened on (S6, item 17). "Update to the current recipe" would move a session to the recipe on disk. D-0721 says a recipe fix reaches an old session only through an explicit update.
- **Options.** a. Part of S7. b. Its own slice, after the answer to item 17 (recommended). 
- **Recommendation.** b: the update needs the copy mechanism that item 17 decides.
- **What waits for it.** Slice S7 and item 17.
- **Ledger checked.** D-0721 (the snapshot and the explicit update), D-0716, D-0744.

@eve:

### 30. Wording of an empty text in the Filters dialog (HOME-MISSING-WORDS-1; PROVISIONAL; does not block the demo)
- **What.** A text column can hold empty cells (no characters). The Filters dialog says what they are. The ledger line D-0865 (decided by you) has the template "Treated as {the recipe's missing-value list, or 'text'}". With a non-empty list that would be false: an empty text stays text, and only the words of the list count as missing. Built on branch `task/filter-dialog-words` (1832a6f5), not merged.
- **Today's wording (PROVISIONAL).** "Empty {column}: N rows, not counted as missing. Treated as text in this recipe; only 'NA' count as missing." The words in quotes are the recipe's own list, so the sentence is true for that recipe. With an empty list the sentence would name no word and must be reworded (builder's open point).
- **Options.** a. Keep this wording (it is true for every recipe that lists words). b. Other words of your choice, for example "Empty {column}: N rows, kept as text, not counted as missing." (the words of the recipe's list then stay out of the sentence).
- **Recommendation.** a, with the empty-list case worded separately ("no word counts as missing") once you have chosen.
- **What waits for it.** The final wording of the Filters dialog (HOME-MISSING-WORDS-1, before the demo if time).
- **Ledger checked.** D-0865 (the empty column wording, decided by you, built); D-0863 (the filters follow the recipe's types). Source: `tmpAI/reports/filter-dialog-words_builder.md`.

@eve:

### 31. CLAUDE.md file lists: add three knowledge files? (not blocking)
- **What.** Section 3 of `CLAUDE.md` does not name `.claude/knowledge/decision_ledger.md`, `.claude/knowledge/test_quality_register.md` or `.claude/knowledge/demo_deliberate_oddities.md`. All three files exist (checked 2026-12-02). Agents may not change `CLAUDE.md` without your yes.
- **Options.** a. Add the three to section 3.4. b. Leave as is.
- **Recommendation.** a. The ledger is read by every agent through `decision_compliance.md`.
- **Ledger checked.** The survey report `tmpAI/reports/doc_review_survey*.md` (the section 3 gap is its finding; `CLAUDE.md` itself was not re-read for this item).

@eve:

### 32. Which phase is the project in? Tombstone expiry (not blocking)
- **What.** `implementation_plan_master.md` does not say the current phase. Tombstones say "expires Phase 36" in some files and "Phase 40" in others (`ui_implementation_contract.md`, `rules_css_style_spec.md`, the plan around line 36). Without a current phase no agent can tell which tombstones to delete.
- **Options.** a. Eve names the current phase in the plan. b. Tombstones get a date instead of a phase.
- **Recommendation.** b. Phases are no longer used for planning, so a date is easier to check (reasoned, not decided).
- **Ledger checked.** Survey report `tmpAI/reports/doc_review_survey*.md`. No ledger line on the current phase found in this pass.

@eve:

### 33. UML model still has old words (not blocking)
- **What.** `docs/UML/app.mdj` still uses old words in 36 places (for example "My view", "Send to Audit", "Apply"). Updating it needs StarUML running with the project open.
- **Options.** a. Update before the demo. b. Update after the demo.
- **Recommendation.** b. The demo shows the app, not the model.
- **Ledger checked.** Survey report `tmpAI/reports/doc_review_survey*.md`.

@eve:

### 34. Two numberings of the app features flag groups (not blocking)
- **What.** `docs/workflows/ui_app_features.qmd` line 161 uses letters A to E (C = right sidebar, D = ingestion, E = developer). `.claude/rules/rules_app_features_flags.md` uses C = ingestion, D = developer.
- **Options.** a. The user page follows the rule file (one numbering). b. Drop the letters in the user page.
- **Recommendation.** a.
- **Ledger checked.** Survey report `tmpAI/reports/doc_review_survey*.md`.

@eve:

### 35. HOME layout in the style guide shows old ids (not blocking)
- **What.** `docs/reference/ui_style_guide.qmd`, VIEW 1 (HOME layout), still names old ids: `#filter_try`, `#col_drop_try` and the Pending badge. These no longer exist after FLOW-3.
- **Options.** a. Rewrite VIEW 1 from `ui_implementation_contract.md` section 2 (a builder, after the demo). b. Replace VIEW 1 with a pointer to the contract now.
- **Recommendation.** b now (a small change), and a after the demo.
- **Ledger checked.** Survey report `tmpAI/reports/doc_review_survey*.md`; contract section 2 and section 16 (step bar, D-0672).

@eve:

### 36. Permanent documents still in scratch (D-0419, D-0421; not blocking)
- **What.** Eve's rule: no permanent document stays only in `tmpAI/` or `tmp/`; a study goes to `.claude/design/studies/`. Nothing moves before she has seen the list (`rules_runtime_environment.md` section 2). The list so far is PARTIAL: `.claude/tasks/tasks.md` was read only for its first 75 tmpAI hits (source: `tmpAI/reports/doc_review_home_contradictions.md`, part B).
- **Found in this checkout (five).** B1 `tmpAI/status/DEMO_BUILD_PLAN_2026-11-26.md` (named by `home_audit_what_is_true_now.md:83` and `tasks.md:10`; proposed `.claude/design/studies/status_2026-11/`). B2 `tmpAI/TMPAI_SORT_2026-11-28.md` (named by `studies/scratch_records_2026-11/README.md:77`; proposed the same study folder). B3 `tmpAI/test_selection/browser_map.json` (named by `rules_verification_testing.md:161`, `rules_toolchain.md:29`; a generated input: keep it as a tool input, or regenerate by script). B4 `tmpAI/progress.md` and `tmpAI/agent_channel.md` (working state; stay in scratch by rule). B5 `tmpAI/coordinator/permanent_documents/TABLE_FOR_THE_OWNER.md` (named by ledger D-0421; a copy is already in `.claude/design/studies/scratch_records_2026-11/`).
- **Named but missing (six).** B6 `tmpAI/panel/header_strip_audit/DESIGN_FOR_THE_OWNER.md` (named by `home_audit_what_is_true_now.md:82`). B7 `tmpAI/panel/audit_log/DESIGN_FOR_THE_OWNER.md` (named by `session_register.md:162`; a copy is in the studies folder, so that path needs fixing). B8 `tmpAI/demo_upload_study/` (two files, named by `current_limits.md:7`). B9 `tmpAI/filter_pickers_points_for_eve.md` (named by `tasks.md:111`). B10 `tmpAI/panel/QUESTIONS_for_eve_2026-11-18.md` (named by `tasks.md:791` and the ledger header). B11 `BRANCHES_DELETED.md` (ledger D-0750 says it must leave `tmpAI/`; not found there).
- **Options.** a. Eve reads the list, and an agent moves the files she approves. b. An agent first completes the list (all of `tasks.md` and all of `tmpAI/`), then Eve reads it, then (a).
- **Recommendation.** b, then a.
- **For the six missing files.** The source names a file that does not exist. The way out is to remove the reference or to find the file in git history; no agent guesses which.
- **Complete list (2026-12-02).** The complete list is in `tmpAI/reports/scratch_permanent_list.md`: 31 candidates, 5 still in tmpAI, 26 missing. The two most important: `deployment_io/TABLE_FOR_THE_OWNER.md` (basis of D-0418) and `BRANCHES_DELETED.md` (D-0750), which is not found.
- **Ledger checked.** D-0419, D-0421, D-0750.

@eve:

### 38. Gallery picture fingerprints (blocks the Gallery info branch)
- **What.** Each Gallery picture stores a fingerprint of its recipe file (`libs/viz_gallery/src/viz_gallery/picture_key.py:62-64`, D-0400). Adding the contact and the source link to the `info` block changes that fingerprint. The app then names all 34 examples "not current", although no picture changes.
- **Options.** a. Rewrite the fingerprints now; the pixels stay identical. b. Leave `info` out of the fingerprint; the fingerprints are rewritten once. c. Accept the notice.
- **Recommendation.** b.
- **What waits for it.** The Gallery info branch `task/gallery-info` waits for this answer.
- **Ledger checked.** D-0400 (the picture key), D-0937 (the Gallery info fields).

@eve:

### 39. The label "Method source" in the Gallery info (not blocking)
- **What.** The Gallery info field "link to the source" holds the page each example took its method from. All examples use invented data, so the method page is the only source. The field is labelled "Method source".
- **Options.** a. Yes, "Method source" is the meaning. b. Another label or meaning (name it).
- **Recommendation.** a.
- **Ledger checked.** D-0937 (the field list, option b).

@eve:

### 40. The right panel after a round trip (not blocking)
- **What.** If she opens or closes the right panel by hand, should it stay that way after GALLERY and back to HOME? Today it follows the mode: closed in Exploration, open in Audit mode.
- **Options.** a. Keep her choice after a round trip. b. Follow the mode, as built.
- **Recommendation.** b, reasoned: the mode decides the panel today; a change needs her yes.
- **Ledger checked.** D-0381, D-0385 (the panel follows the mode), D-0938 (return to HOME).

@eve:

### 41. The "Step to create" switch after she leaves Audit mode (not blocking)
- **What.** Since the fix of item 37, the switch "Condition on rows" or "Drop columns" is remembered when she leaves Audit mode and comes back.
- **Options.** a. Keep it remembered. b. Reset it at each entry into Audit mode. c. Keep it only for a round trip to another user space (GALLERY and back).
- **Recommendation.** c.
- **Ledger checked.** D-0672 (one kind at a time), D-0938 (return to HOME).

@eve:

### 42. A value typed in the add-row form after a round trip (not blocking)
- **What.** A value typed in the Filters add-row form, and not yet added, is lost after a round trip to GALLERY. The column and the operator stay.
- **Options.** a. Keep the typed value too. b. Keep as built (the value is lost).
- **Recommendation.** a, the same rule as D-0938 (the previous open state comes back).
- **Ledger checked.** D-0938.

@eve:

### 43. The growth limit "10 G" read as 10 sessions (not blocking)
- **What.** In her answer to item 2, "10 G" was read as 10 sessions: the strong notice is above 10 sessions. D-0932 marks this reading PROVISIONAL.
- **Options.** a. Yes, 10 sessions. b. No, another number (name it).
- **Recommendation.** a.
- **Ledger checked.** D-0932.

@eve:

## Deferred after 2 - DEMO

One line each: what, the ledger number, the task or the place.

- BLUEPRINT and TEST_LAB are on hold until the BLUEPRINT design (D-0848, D-0846, D-0847). Q-026 (Blueprint lists only the recipes of the app folder; decide with the recipe-places study, D-0394), Q-027 (the button "Add plot wrangling", D-0305), Q-028 (Test Lab uses `sample_id` when the join key is empty; recommendation b).
- Q-017 b, several chosen places shown: D-0804, D-0890 (HOME-CHOSEN-SEVERAL-1).
- Q-017 l, short tag "= A + B + meta" for a joined table: D-0813 (HOME-JOIN-TAG-1).
- Q-018 j, one sentence for values computed earlier in the tier: D-0820 (HOME-VALUE-SENTENCE-1).
- Q-018 k, one sentence for a removal after head, sample or unique: D-0821 (HOME-REMOVAL-AFTER-HEAD-1).
- Q-018 e follow-up: a full join followed by "remove from all" and the study of full joins: D-0844, D-0887, D-0897 (H-2, a study first; maybe after the demo).
- Q-019, release versioning and a format number for export bundles: D-0824 (RELEASE-FORMAT-NUMBER-1).
- Q-020, the taxonomy study and the axes: D-0830, D-0858 (GALLERY-AXES-STUDY-1).
- Q-021, chart type words: D-0831 (GALLERY-CHART-TYPE-1).
- Q-024, the index file for a read-only folder and its test: D-0834 (GALLERY-INDEX-FILE-TEST-1).
- Q-034, the tag on an earlier session whose data was changed by hand: D-0826 (HOME-TAG-EARLIER-SESSION-1).
- Every session restorable, a session on the recipe's own data: D-0836 (SESSION-DEFAULT-DATA-RESTORABLE-STUDY).
- Q-044, HOME reopens the last session by itself after a reload: D-0849 (after the demo).
- Source table read-only from the lineage: D-0842 (after the demo; built earlier if the work finishes earlier, D-0860).
- Plots as a place that is not selectable yet: D-0853.
- A legend in "Path of the data": D-0854 (the legend itself is built, D-0916).
- Better selecting and showing on the lineage map: D-0855; the Show buttons stay for the demo: D-0868.
- Engine specificity and the Gallery engine choice: D-0856; BLUEPRINT engine specificity and its study: D-0857.
- The colour meaning and symbols of the lineage map, reviewed after the demo: D-0862.
- Virulence genes (Q-043 d): D-0797.
- D-3 publishing the demo data: her fork first, then the Norwegian Veterinary Institute, public afterwards: D-0912.
- D-4 contributing guide, issue templates and tests: D-0913.
- Q-020 and Q-021 (Gallery axes and chart type words): D-0830, D-0831.
- Q-049 and D-0878: a column drop at the table, the wording of the chooser; the drop at T1 and T2 is built before the demo, the rest after.

## Answered index

One line per answer, newest first. Her words are in git and in the ledger.

- 2026-12-02, item 1 (deleting a session's stored files): A, consistent with D-0722; D-0931.
- 2026-12-02, item 2 (growth notices, limits set in the deployment file; reading "10 G" as 10 sessions PROVISIONAL): D-0932.
- 2026-12-02, item 3 (Gallery texts shown after the demo, from Tuesday 2026-12-08): D-0933.
- 2026-12-02, item 5 (recommendations for CLAUDE.md, .aiignore, reports, Gallery pictures; superseded decisions are not current context): D-0934; the UML order of the same day: D-0939.
- 2026-12-02, item 6 (limits of the test machine, page eve-test-env.md confirmed; headless threshold stays load below 10): D-0935.
- 2026-12-02, item 8 (Gallery info fields: option b, contact required; brings forward the guide and the issue templates of D-0913): D-0937.
- 2026-12-02, item 37 (HOME returns to its previous open state after a visit to Gallery; fix now): D-0938.
- 2026-12-01, the D5 points of the session review (not questions; source: `tmpAI/reports/session-d5_builder.md`): D5 (b), carrying steps to other data, refused by her on 2026-11-28 (ledger D-0712: option C refused); D5 (c), where a session's data lives, answered by S5 (D-0720: the app keeps a copy of each upload); D5 (d), a running session follows a change of data or recipe, built by S1 (test `app/tests/test_steps_cannot_mix_live.py`); D5 (e), the metadata update, is slice S7: items 26 to 29.
- 2026-12-01, lost questions recovered (the cleanup of commit e84bfcc6 had removed them; texts from git 9b6083ba^ and 538f9053): Q-050 d, map colours: D-0898 (refined by D-0916, D-0925, D-0926). Q-050 f, range line: the principle is D-0915 (it must never say something false); the cause and the fix are open as task RANGE-LINE-CAUSE-1 (merged 28df5dd1). N-1, a table with plot data: D-0877 (D-0808 is the earlier line; the part that shows a table's own plot stays not built). N-6, Gallery after HOME: timing D-0895 (the big HOME and GALLERY changes before the demo); each changed picture is shown to her first, D-0892.

- 2026-12-01 night: unique recipe id, option a now, option b planned (D-0923, D-0924); red places are editable (D-0925); hover and keyboard focus get an outline (D-0926); column drop refused when a later step or plot reads the column (D-0927, replaces in part D-0371).
- 2026-12-01 evening: H-10 recipe id in the stored file name kept, unique id needed (D-0914); range line must never say something false, cause open as a task (D-0915); lineage map legend, colours and layout (D-0916); Gallery info view like HOME info, the field list open (D-0917); virulence per-sample form in the bar plot's own tier 3 (D-0918); violins trimmed to the real values (D-0919); the same reason at all places, information at deletion (D-0920); lollipop kept, fill colour on the simple box plot (D-0921); ledger history test, option a with a note (D-0922).
- 2026-12-01: Gallery data and the list of Gallery changes (D-0896 build scope: HOME and GALLERY now, BLUEPRINT and TEST_LAB deferred); read-only source files (D-0898, D-0899); Gallery review examples kept, steps where the data needs them, tags, log2 for MIC box and violin (D-0900 to D-0904); virulence bar plot without colour by gene, genes joined alphabetically, only the 11 APEC/STEC genes (D-0905, D-0906); demo recipes FIG-1 and CGM-1 (D-0907 to D-0910); D-2 two isolate columns (D-0911); D-3 (D-0912); D-4 (D-0913); the H-9 full join study (D-0897); the metadata repeated id refused in the file (D-0888); H-1 audit entry redesign and audit log before the demo (D-0886); H-2 (D-0887); H-3 (D-0888); H-4 virulence count (D-0889); H-5 several places, one at a time to view (D-0890); H-6 withdrawn (D-0891); H-7 Gallery axes and labels (D-0892); H-8 filter form stays in the left panel (D-0893); the logs stay in the app folder (D-0894, Q-039); the testing folder move before the demo (D-0895, Q-050 a); the agents read `USER_DIRECTORY/` read only (D-0882); which extras go before the demo (Q-050 b, built, D-0883); D-0884 and D-0885 (their wording is in the ledger, not re-checked in this pass).
- 2026-11-30: a Try is a test, never recorded (D-0837); a reason is needed only to Add (D-0838); showing another item keeps the condition and the trial (D-0839); Try disabled with one sentence in three cases (D-0840); the step bar as built until the manual test (D-0841); a source table read-only from the lineage (D-0842); a full join's other key shown red (D-0844); a step that removes no row warns (D-0845); BLUEPRINT and Test Lab rules (D-0846, D-0847, D-0848); reload and session (D-0849); a table shows its plot only when it is its target (D-0850, refines D-0808); the "Table to view" below the plot area and the centred mode control before the demo (D-0851, D-0852, D-0860); the Try sentence (D-0837); a join key drop refused, the reason shown (D-0861); unpivot names plain (D-0862); filters follow the recipe's types (D-0863); the empty column wording (D-0865); the lines follow the data flow (D-0866); the empty plot holder "No plot for this table" (D-0867); a table with no plot can be shown (D-0877); a column drop at T1 and T2 (D-0878); the build timeline (D-0879); the testing layout (D-0870 to D-0876, Q-048); the orders for after the demo (D-0853 to D-0859); the Show buttons (D-0868).
- 2026-11-28 and 2026-11-29: the hand-copied session folder refused (D-0742); "keep both" on an equal session import refused (D-0743); no hash of a stored file at every read (D-0744); a table with zero rows is valid (D-0745); both upload refusals lifted (D-0746); exact duplicate rows removed as a visible step (D-0747); the stored file of a plot belongs to its recipe (D-0771, replaces D-0534); exploration filters cleared when the data choice changes (D-0772); a metadata table no join uses refused in HOME (D-0773); date and time comparisons kept (D-0774); a duplicated id in the metadata refused at the data check (D-0775); samples with no hit get a line (D-0776, D-0777); the no-hit wording and the counts (D-0787 to D-0794, D-0801); the ledger of the export re-runs the checks of Add (D-0784); one ordered list of a table's steps (D-0779); a column drop at every tier with a warning (D-0781); the reason box and Add (D-0778 to D-0780, D-0782, D-0783, D-0790); the audit log and the session names (D-0785, D-0823); the logs in the app folder (D-0748); the parked session (D-0786, D-0825); the three parked branches (D-0749); the rows that look doubled after a join (D-0757, D-0758); the VirulenceFinder step removed (D-0759); the recipe with a bug and the data checked only when chosen (D-0766 to D-0768, D-0769, D-0770); HOME's Audit flow (D-0802 to D-0817); the lineage walk and the trial (D-0818 to D-0822); the layout of the test data (D-0801); the recipe of the names (D-0827 to D-0829).

## Counts

2026-12-02, after D-0939 and the new items 38 to 43: open questions 36 (items 4, 7, 9 to 36 and 38 to 43; items 1, 2, 3, 5, 6, 8 and 37 were answered on 2026-12-02 and moved to the answered index; items 4 and 7 now carry the coordinator's answer and wait for her); before that the count was 37 (items 1 to 37 above; item 37 added 2026-12-02 from the review of 60ff01ac; item 36 added 2026-12-02 from the doc review, part B; items 31 to 35 added 2026-12-02 from the documentation review D-0930; item 30 added 2026-12-02 from the filter-dialog builder report; items 22 to 29 added 2026-12-01 from the reports of sessions S9, S10 and D5; items 17 to 21 added from the S6 and data-checks reports; items 8 to 16 added after D-0930; items 10 to 12 from the session S3 builder report; items 13 to 16 are the open ones among N-2 to N-5; N-1 and N-6 and Q-050 d and f are answered, see the answered index); deferred after the demo 23 lines (BLUEPRINT and Test Lab on hold included); answered index 9 lines of 2026-12-01 and 2 older groups. Ledger total 939 (EVE 921, AGENT 12, NOT STATED 2, REVIEW SESSION 4).
