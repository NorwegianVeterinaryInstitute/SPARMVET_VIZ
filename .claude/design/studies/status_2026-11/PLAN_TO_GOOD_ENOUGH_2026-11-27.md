# Plan to "good enough": HOME and the Gallery (written 2026-11-27, evening, by the coordinator)

For the owner. Estimates come from what the last six slices really took (a builder 1.5 to 5 hours, a review with the one full browser run about 2 hours, a fix round 0.5 to 1 hour). They are estimates, not promises. "Good enough" below is my proposal: correct it.

## Overview
- **HOME, the audit flow:** five of seven slices are merged; the sixth (the old way removed) is in its fix round; the seventh (the step bar) is next. With the guardrails document and the full check, HOME's audit is "good enough" in about **3 builder sessions, 16 to 22 wall-clock hours**, so around the evening of 2026-11-28 or the morning of 2026-11-29, if nothing large is found.
- **HOME, your demo case** (a recipe with no data, two uploads, back to each session) is NOT possible today and is not in that number. It needs your choice on the options page first, then about **3 to 5 builder sessions**.
- **The Gallery:** what needs none of your words is about **2 sessions**. The rest waits for your answers to the Gallery questions; its size is not known until then.
- **What limits us until tomorrow 13:00 is the quota** (about 91% used), not the clock: one builder at a time, one full browser run per merge.

## "Good enough" for HOME: checklist
| # | Item | State |
|---|---|---|
| 1 | Audit mode: the toggle, "Path of the data", choose then Show, one plot area, the right panel follows what is shown | merged |
| 2 | Try a step before applying; rows removed per place; the three labelled states; Compare beside a trial | merged |
| 3 | "User verified", the reason, "Add to audit pipeline" (reuses the trial) | merged |
| 4 | One way only: the old pop-up, staged cards and Apply removed; the column drop through Try; one rename, session format 6 | built; fix round running (one blocker: importing a bundle with audit steps); then merge |
| 5 | The step bar next to the preview title as the single entry (condition, place, reach, Try, reason, Add; the column drop) | not started; next |
| 6 | The guardrails document (one source of truth) and the UML diagram fixed from it | not started; after 5 |
| 7 | Records pass: ledger lines of 2026-11-27, tasks reworded ("remove from all the data" by the scope), the limits page checked against the code, UML and user guide in line | not started; with 6 |
| 8 | The full check: every suite on the final head, the walk of the demo recipe | after 7 |
| 9 | Your manual test of the whole flow, and the fixes it brings | yours; then one fix slice |
| 10 | Known and accepted as limits (on the limits page): a column drop only at a plot's Result data (T3); no audit log yet; no "who"; steps can mix across datasets at Restore (a warning only) | accepted for now, unless you say one must be fixed first |

Not in "good enough" unless you say so: the audit log build; the recipe switch; "no recipe selected at app start"; the list of id columns for a pair table; your demo upload case (separate line below).

## "Good enough" for the Gallery: checklist (proposal)
| # | Item | Needs your words? |
|---|---|---|
| G-a | Every example passes the recipe check, has a current picture and a picture key; the index is rebuilt; links answer (offline form test exists; the online check before a release) | no |
| G-b | The Gallery tests and the browser filter tests are green and not flaky (one flaky filter test is known) | no |
| G-c | The guidance texts: every claim (biology, EUCAST, statistics) VERIFIED by sources and runs, by the statistician and the scientist viewpoints; corrections proposed to you, shown first | the review needs none; every changed text is shown to you first |
| G-d | Anything that changes a picture or a name of an example | yes: show first |
| G-e | Your open Gallery questions (`tmpAI/status/QUESTIONS_GALLERY_2026-11-26.md`, G1 to G8) | yes |

## Time
One builder session = one builder until its report; each merge then needs a review with one full browser run.

| Step | Builder sessions | Wall-clock | When |
|---|---|---|---|
| FLOW-3 fix round and merge | (running) | 1 to 2 h | tonight, before the reset |
| The step bar: build, review, fixes, merge | 1 | 6 to 9 h | tonight into tomorrow morning; this uses most of what is left of the quota |
| The guardrails document (a scout for file:line, then a builder) and the records pass | 1 | 3 to 4 h | starts before the reset only if quota is left; else right after 13:00 |
| The full check and the walk; fixes | 0.5 to 1 | 3 to 5 h | after the reset |
| **HOME audit "good enough"** | **about 3** | **16 to 22 h** | **evening of 2026-11-28 or morning of 2026-11-29** |
| Gallery G-a and G-b | 1 | 3 to 4 h | after the reset, in a second lane beside HOME (other files) |
| Gallery G-c, the text review (two read-only viewpoints per batch of examples, 34 examples) | 1 to 2 | 4 to 8 h | after the reset, second lane; results to you as one table |
| The sessions options page (part 2 of the demo study; read-only) | 0.5 | 2 to 3 h | after the reset, third lane |
| Your demo case built (after your choice): split of the two checks, the choice at upload, a session that brings its data, the Restore guardrail | 3 to 5 | 2 to 3 days | after your choice; touches the files that open recipes, so one slice at a time |
| The list of id columns for a pair table (after your three answers) | 1 | 5 to 7 h | after HOME's audit; small |

After the reset, three lanes can run side by side without colliding: HOME (one worktree, one slice after another), the Gallery (its own files), and read-only studies. Before the reset: one lane only.

## What only you can decide or do, fewest first
1. **Is the checklist of "good enough" for HOME right** (items 1 to 10), and is your demo upload case part of it or after it?
2. **Push `dev`** when you want: the last checked head was 1136ab1a (headless green; one browser test failed once, now explained as a test fault). After the FLOW-3 merge, session files saved before it are refused: delete your old ones from the session panel.
3. **Your manual test** after the step bar is merged (the whole new flow, on the demo recipe): 30 to 45 minutes; it decides the last fix slice.
4. **The sessions options page**, when it is written: your choice among the options (the user's choice at upload; a session that brings its data; a snapshot of the recipe in the session).
5. **Three small answers for the pair-table ids** (the page `tmpAI/demo_upload_study/PAIR_TABLE_IDS_OPTIONS.md`): no hurry; your recipe works today without them.
6. **The Gallery questions** G1 to G8, and each proposed text correction when the review is done.
7. **The return list** `tmpAI/status/FOR_HER_RETURN.md` (47 points, none blocks): in a few sittings by section, after the demo flow is merged.
8. **The `panel-security` agent**: your word typed in the coordinator session when its file is written (after the reset).

## UPDATE, late evening of 2026-11-27 (relayed): the plan is accepted; the demo case mechanisms that are decided are built after the step bar
In small slices that each leave the app working: D1 the split of the checks (a recipe with no data is selectable, with an empty state; taken back when its data appears); D2 "no recipe selected at app start"; D3 the record of each upload (original name, date, hash) with the session; D4 the choice at upload "Update this session / Start a new session" with the notice on steps made on other data; D5 the guardrail at Restore (steps never mix silently across datasets). Estimate: D1 with D2 one slice (1 to 1.5 sessions), D3 with D5 one slice (1 session), D4 one slice (1 to 1.5 sessions): about 3 to 4 sessions, each with its review, so 2 to 3 days in the HOME lane after the step bar and the guardrails document.
NOT built until you choose: where the data of a session lives and how you go back to a previous session. The options page with a recommendation is written in a read-only lane right after the reset.

## Where the risk sits
- The step bar touches the two largest HOME files again; a slice of that size has needed one fix round each time.
- The browser suite has four tests that fail now and then under load (a mode click, two downloads, a Gallery filter): they cost a re-run, not a fault of the app so far; two are being fixed in the running fix round.
- Your demo case is the largest unknown: it changes how recipes open and what a session is.
