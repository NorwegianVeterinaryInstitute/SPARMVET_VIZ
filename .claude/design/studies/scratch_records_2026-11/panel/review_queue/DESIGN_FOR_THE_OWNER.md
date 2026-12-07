# The review list: try a step, look at what it changes, then apply (design page, 2026-11-26)

For the owner. Nothing is built. Brief: your five decisions of today (the staged places are a list to review, one item shown at a time; the effect of a pending step is computed before commit and reused; the checks reset on a change; "all checked" is advice; no plot tabs in Audit mode). Two viewpoints, one round, read-only: a user who is not a developer (with web sources: step-by-step staging in a version-control tool, tracked changes in a text editor, the change history of two data-cleaning tools) and a software architect (read the code; ran one small timing on two recipes, outside the app). The recommendation is the coordinator's; you decide.

## Flags first
1. **The trap in "apply the checked items".** A step written at a table changes EVERY table and plot built from it. No tick can spare one. If you tick 3 of 12 affected plots and apply, the other 9 change too. Both viewpoints say: a tick can only mean "I looked at this", never "include this". Your decision 1 as worded ("applies the checked items") therefore needs one change of meaning. See question 1.
2. **A plot must never slip into the places.** A plot is itself a possible place (its own tier 3). If "add the plots affected" put plots among the places the step is written at, a place would sit below another on one path, against your rule of one place on a path. The code will keep two separate kinds: where the step is WRITTEN, and what it CHANGES (to look at).
3. **A tried step must never be taken for an applied one.** Today nothing computes a step before it is applied; a faulty step shows its error only after Apply. Trying first is a gain. But a tried table must not be reachable by the export or by the audited views. The architect found the exact way it could go wrong (one folder and one memory slot shared by tried and applied tables) and the remedy: tried tables get their own folder and their own reader; the export then cannot reach them, and a test proves the export is byte-for-byte the same with and without a trial open.
4. **Decided lines this touches:** the dialog with all places ticked (D-0316) is replaced by the list and the form; "no downstream detail" in the dialog (D-0501) is kept in spirit, the detail being asked for by a button; the audited views (D-0622) show the TRIED state while a trial is open, labelled; Compare (D-0018) changes its right pane during a trial; only applied steps are saved (D-0302): kept, nothing of a trial is saved; one undo control (D-0314): kept, plus "discard the trial" for a step that does not exist yet.
5. **Two faults that exist today, found on the way:** the date written as "committed at" is the moment the step was staged, not the moment it was applied; and if a step is removed between a trial and its apply, the "rows removed" shown would be stale. Both are fixed in this build (the date is stamped at apply; apply refuses and recomputes when anything changed since the trial).

## How it works, in the user's order
1. **Choose** one or more places in "Path of the data" (this only stages).
2. **Show** one, and **build the condition** on its table.
3. **Try** (working label "Review the effect"): the step is computed, not applied. The list appears under two headings:
   - **"Where your step is written"**: the places you chose, each with the rows removed there.
   - **"What it changes: look at these before you apply"**: the plots built from those places (after "add the plots affected"), each tagged "table changed" or "no row changed", each with "Show" and a mark "looked at".
4. **Look**: one item at a time. Every table and figure carries one of three labels, in words and a frame, never colour alone: "Original (as read)", "Audited: your N applied steps", "TRIAL: with the step you are trying. Not applied, not saved, not exported."
5. **Apply**: one form: where the step is written, what it reaches, rows removed, "3 of 12 looked at; all 12 change, whatever you tick", the reason (required), and the button "Add to audit pipeline". The result computed at step 3 is reused.

Changing the condition or the places discards the trial and clears the marks, with a notice that stays ("You changed the condition. The 3 marks were for the earlier condition and are cleared."). Editing the reason clears nothing. Leaving Audit mode, restoring a session or closing with a trial open: the trial is gone, and you are told before you leave.

## The reuse at commit, checked
- The keys of the stored tables hold the operations and their order, and no reason, no id, no date (read in the code, and run: a trial with a placeholder reason and the applied step with the real reason got equal keys). So the tables computed for the trial are the tables the applied step needs: the commit reads them and builds nothing (run: the list of tables built at commit was empty).
- A stored table is only ever served when its key matches. So a mistake in the reuse costs time, never a wrong table.
- It covers tables (tier 1 and tier 2). The Result data of a plot (T3) of an audit is not stored today and is recomputed when read.
- Cost measured on the demo recipe (57 places, 17 plots), outside the app: a trial 0.4 s; a commit with reuse 0.3 s, without 0.5 s. On data of this size the reuse saves about 0.2 s; its worth is on large data, which is not measured.
- Nothing is left behind: the trial's folder is emptied at discard, at apply, at every change, on leaving Audit mode, at restore, at a change of recipe and at app start; a test checks each.

## Questions for you (the ones that block a build)

| # | Question | Options | For / against | Recommendation |
|---|---|---|---|---|
| 1 | What does a tick mean? | a. "I looked at this" only; Apply writes the step at the places you chose, whatever is ticked. b. A tick selects what is applied. | b cannot be true for an affected plot (flag 1) and would make "3 of 5" a gate, not advice. a fits your decision 4. | a, with the word "looked at" instead of "checked", and the sentence "all 12 change, whatever you tick" |
| 2 | What does "add the plots affected" put in the list? | a. Every plot built from the places, each tagged "table changed" / "no row changed". b. Only the plots whose table changed. c. Also the tables in between. | On the demo a step reached several plots and changed the content of 1 of 17: "built from" and "changed" differ a lot. b hides plots without saying so. c makes the list long (9 tables for one place). | a; the tables in between as one line ("9 tables are built from here"); result tables no plot reads listed as items |
| 3 | During a trial, what does Compare show? | a. Original beside the trial. b. Before this step (your applied steps) beside the trial. c. Three panes. | a mixes the applied and the tried effect. b shows exactly what you are deciding on (the user viewpoint's pick); the original stays one click away. c is too much on a laptop. | b by default, with a switch to "original"; rows removed by this step alone shown in the form |
| 4 | One act instead of two? Today: stage (a card without a reason in the right panel), then Apply. Proposed: Try, look, give the reason, "Add to audit pipeline". The Apply button, the pending cards and the place dialog go | a. One act (the list and the form). b. Keep Apply as well. | a is one flow; it loses "stage several different steps, then one Apply". b keeps two ways to do one thing. With a, a reason of an applied step can no longer be edited at the next Apply | a; applied reasons become read-only (to change one: remove the step and add it again), unless you want a logged "edit reason" |
| 5 | Is "looked at" kept in the audit log, with the names of the items? | a. Yes, when the log is built (it is your claim, not a proof). b. No, it is only help on screen. | a lets a colleague see what was verified; it joins the open question of what the log holds. | a, written down now, built with the log (after the demo) |

**Not blocking, built on the recommendation as provisional:** one trial at a time (starting another says "this replaces your trial; nothing is saved"); "looked at" cannot be set before that item's trial figure was shown; last click wins while an item is computing, with "Computing the effect on ..."; a line beside the Export button during a trial ("the export holds applied steps only, not this trial"); column drops go through the same flow; the Result data of a plot of an audit stays not stored.

## What it means for the build
- The confirmation form you approved IS step 5 of this flow: it is built once, here. "Rows removed" comes from the trial itself, not from a second calculation.
- Two parts are pure code or engine-side and can be built now, beside the screen slices: the two kinds of item with the marks and their reset; and the trial's own folder and reader with the reuse at apply.
- The screen parts come after slices 3a and 3b, in the same files: the list and the form; the three labels and Compare; then the removal of the Apply button, the pending cards and the place dialog (about 20 test files change with that last one: it is the largest piece).
- The smallest set worth showing if time runs out: the trial with its honest label and the reuse at apply, with today's Apply kept and no marks yet.

## Not checked
Neither viewpoint ran the app. Not checked: whether the row count the Filters panel shows and the row count of the audit agree (they are computed by two different pieces of code: to test before both numbers are shown); whether two sessions share the folder where tried tables would go (if so it is named per session); speed on large data; how removing an earlier step affects later ones.
