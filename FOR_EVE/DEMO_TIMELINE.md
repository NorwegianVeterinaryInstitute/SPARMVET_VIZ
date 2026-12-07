# Demo timeline (demo Monday 2026-12-07)

Rewritten 2026-12-04 (Friday). The old plan (bundles, lanes, cut order, Q-050) is finished or replaced; it is in git history. Dates other than today are plans, not promises.

The demo day is Monday 2026-12-07 (as told on 2026-12-04). The pages in `FOR_EVE/demo/` still say Tuesday 2026-12-08.

## Where we are (Friday 2026-12-04)

- The build is finished. The final full run on `dev` passed (commit `fe296b37`); one load flake was recorded.
- Steps 0 to 5 of the old build order are merged: the session register and its folder per session, the copy of the template, example data and the question "Replace it" or "Continue", data refusals that name the file, the notice "Keep my copy" or "Start a new session", the pipeline handoff, the audit entry one place at a time.
- Nothing new is built before the demo.
- The demo plan is [DEMO_CHEATSHEET.md](DEMO_CHEATSHEET.md): 30 minutes of essentials, 15 minutes of details, 15 minutes of questions. The architecture talk is a separate meeting after the demo, on request: [ARCHITECTURE_MEETING.md](ARCHITECTURE_MEETING.md).

## The days

| Day | What | Who |
|---|---|---|
| **Fri 4 Dec** | Build finished; final full run on `dev` passed. The demo plan is written and every command and screen text in it was checked on a running app. | done |
| **Sat 5 Dec** | **You test the cgMLST recipe** (instances 7 and 8: the plots draw, the small and the large set; the second dataset through Data Import, section C6). If it passes, decide whether it goes into the full demo (section A4). Also read section F of the cheat sheet (six open points). | you |
| **Sun 6 Dec** | **Rehearsal.** Start the instances from a clean state (section A2). Walk block B twice, with the clock. Make the export of the audit walk and keep it (zip and unzipped folder) as the fall-back. Walk two or three topics of section C. Say the answers of section D aloud once. | you |
| **Mon 7 Dec** | **The demo.** An hour before: clean state, start instances 1 to 4 (and 6, 7, 8 if you show them), open each once, press "Continue" and "I have read this". Then 30 + 15 + 15 minutes. | you |
| **After** | The architecture meeting, 30 minutes, on request. Nothing of the renewal starts before you say "go". | you |

## Rules for the days before

- No new feature. A bug found on Saturday or Sunday is written down; it is fixed only if it breaks a block of section B.
- The check of the app before the demo is the one of Friday. A run with a full browser list takes about 2 hours: do not start one on the morning of the demo.
- If something differs from the cheat sheet (a label, a number), the screen wins; correct the page.

## After the demo (nothing of this starts before the demo)

One line each. The bundles of the old plan that are not built.

- A: audit entry redesign, audit log, accordion per place, show several places, joined-table tag (large, 2 days or more).
- E: sessions S6 (snapshot), S7 (metadata update, re-runs the steps), S9 (id log), S10 (export and import), S12 (removal of the old way). Several of these were built since; the list is in `.claude/design/session_register.md`.
- M: lineage map pass (legend, colours, plot place, select and show).
- F: full joins followed by the walk (study first, D-0844).
- X: move of the test and demo files into `testing/`.
- V: visuals, axes and labels (D-0858).
- R: recipe-check refusals (D-0797).
- The cleanup and renewal plan lives in its own repository: [AFTER_DEMO_PROFESSIONALISATION.md](AFTER_DEMO_PROFESSIONALISATION.md) (pointer).

The list A to R is as of 2026-11-30; **not rechecked** against what was built since.
