# Audit mode: how a step is made, in the owner's model (behaviour page, 2026-11-26)

For the owner. Nothing is built from this page. It replaces the flow of `DESIGN_FOR_THE_OWNER.md` in this folder (the study), which still carried old thinking; section 6 says what the study had wrong. The picture: `mock_flow.html` in this folder (six small screens, in the order of section 2). Words on screen are provisional. Where you have not decided, the page says so and does not choose.

## 1. The model, in six sentences
1. An audit step is applied in **data**, never "in a plot". The plot's own drawing steps are not changed.
2. **Where** it is applied is a **place**: a table after its tier 1 (T1), after its tier 2 (T2), or the Result data of a plot (T3, the data that arrives at that plot).
3. The **scope** of a step is the place or places you choose in "Path of the data". Nothing else says where a step goes: there is no question "this plot only, all plots, all plots except".
4. What is built from a place (later tables, plots) **follows by the recipe**. It is shown as information: "what the step reaches". It is not chosen and not ticked.
5. To have a step in several plots separately, you choose the Result data (T3) of each of those plots as a place: each is its own scope.
6. What you **verify** is the table at the place. A mark on a place means: "I verified the table at this place and I accept its scope."

## 2. What the user does (one sequence)
| Step | What you do | What you see | What it does |
|---|---|---|---|
| 1. Choose | Click one or more places in "Path of the data" (a circle = a table at T1 or T2; a square = a plot and its Result data, T3) | The places are listed under "Places chosen", each with "Show"; what is built from each is highlighted in the map | Stages only. Nothing is shown or changed yet |
| 2. Show | Press "Show" on a place | A table place: its table below, and in the plot area a note "this table is not a plot's final data; N plots are built from it". A plot place: the plot, and below it its Result data (T3). The title line says what is shown | Displays. One item at a time |
| 3. Build the condition | In the Filters panel, on the columns of the table shown | The condition in words, with the place it was built on | Nothing is applied |
| 4. Try | One button (see section 4: where it sits is not decided) | For EACH place chosen: rows before and after at that table; and one line of information: "Reaches: N tables and M plots", which opens into their names, each with "Show". Everything shown now carries the label "TRIAL: not applied, not saved, not exported" | Computes the step without applying it. A step that cannot run says so here, before anything is written |
| 5. Verify | Show each place; look at its table with the step tried; mark it "verified". You may also look at anything it reaches | "2 of 3 places verified" | Your record. See section 5 for what an unverified place means at the next step |
| 6. Add to audit pipeline | Type the reason (required); press "Add to audit pipeline" | One summary: the places the step is written at, the rows removed at each, what it reaches, the reason | The step is applied. The result computed at step 4 is reused, not computed again. The step appears under "My adjustments" with its table and tier; the place is marked in the lineage |

**If you only use the Filters panel and choose nothing in the lineage:** the place is the item shown. On entering Audit mode that is the plot you had open, so the place is that plot's Result data (T3). The step then touches that plot's data only. The screen names the place before you try or apply.

**If you change your mind:** changing the condition or the places discards the trial and clears the marks, and a notice that stays says so. Editing the reason clears nothing. Leaving Audit mode or closing with a trial open: you are told the trial is not saved.

## 3. The three states, always labelled
Every table and every figure on screen in Audit mode says which it is, in words and a frame, not by colour alone:
- **Original (as read)**
- **Audited: your applied steps**
- **TRIAL: with the step you are trying. Not applied, not saved, not exported.**
The export holds applied steps only. While a trial is open, a line beside the Export button says so.

## 4. One entry, not two (you have not said which)
Today a step can be started from two buttons: "Send to Audit" in the Filters panel, and "Create an audit step here..." in "Path of the data". One goes. In this model both would open the same thing (step 4, Try), so the choice is only where the button sits:

| Option | For | Against |
|---|---|---|
| The button sits with the condition, in the Filters panel | You press it where you just built the condition; the place is named beside it | The lineage panel has no button of its own for making a step |
| The button sits with the places, in "Path of the data" | You press it where the scope is chosen and listed | The condition is built in another panel; you go back to the middle to press |

Either way the pop-up that asks "this plot only / all plots / all plots except / at a table" is removed: the places chosen are the answer.

## 5. What is still yours to decide (after you have read the behaviour)
1. **Which button stays** (section 4).
2. **A place that is not marked "verified" when you press "Add to audit pipeline": DECIDED 2026-11-26, option a.** The step is written at ALL the places chosen, also those not marked verified; the summary shows "N of M places verified" and the log records which were not. The mark is advice; making it required can be added later.
3. **The word for the mark: DECIDED 2026-11-26: "User verified".** On a place a short abbreviation or a symbol is fine if a legend explains it; in the summary "N of M places user verified"; in the log `user_verified` (who, when). Open inside it: "who": the app has no user identity today (the id warning writes "read in the app" for the same reason); initials typed by the user, or "in the app"?
4. **During a trial, Compare for a plot: DECIDED 2026-11-26.** The left pane is "before this step" (the audited state as it is now: the original plus the earlier steps), the right pane is the trial; a switch shows the original on the left instead. With no earlier step the two left choices are the same. Three labelled states always: original, audited, trial.
5. **Is the mark kept in the audit log** (which places were verified when the step was applied)?
6. **The two-step way of today: DECIDED 2026-11-26: it goes.** The separate "Apply" with the staged cards is removed. Steps are tried and added one at a time, in sequence, through one entry: the step bar carries the reason and "Add to audit pipeline".

**State of this list on the evening of 2026-11-26:** points 2 to 6 are decided (2: written at all places chosen, "N of M places user verified"; 3: the mark is "User verified"; 4: Compare shows "before this step" beside the trial, with a switch to the original; 5: the mark is kept in the log; 6: Apply goes). Point 1 is decided too: the step bar (neither old button stays). Open: what "who" holds in the log; the audit log's structure (a study is running).

## 6. What the study had wrong, or said in old terms
| In the study | In your model |
|---|---|
| "Add the plots affected" put plots in the list as items to tick | What a place reaches is information under that place ("Reaches: N tables and M plots"), each viewable. Not items, no marks |
| The mark meant "I looked at everything it changes"; the sentence "3 of 12 looked at; all 12 change, whatever you tick" | The mark is on a PLACE and means "I verified the table at this place and accept its scope". The count is "2 of 3 places verified" |
| Question 1 "what does a tick mean", with "a tick selects what is applied" as an option for plots | Gone as asked. What remains is question 2 of section 5, about places only |
| Question 2 "what does add the plots affected put in the list" | Gone. What is reached is shown, each plot or table tagged "changed" or "no row changed" by the trial |
| The old dialog's "This plot only / All plots / All plots except" appeared as a thing to replace bit by bit | Removed. The place is the scope |
| Flag 2: "a plot must never slip into the places" | Reworded: what a place REACHES never becomes a place by itself. A plot's Result data (T3) is a place when YOU choose it. The rule of at most one place on a path still holds and is checked |
| Flag 3: a tried step must never be taken for an applied one (own folder and reader for tried tables; the export cannot reach them) | Holds unchanged |
| Flag 1 as a fact: a step at a table changes everything built from it | Holds; it is now said as "what the step reaches", per place, not as a warning about ticks |
| The reuse of the tried result at apply, and its check by a run | Holds unchanged |

## 7. What does not change
A step needs a reason before it is applied. At most one place on a path. The metadata is not a place. Only applied steps are saved; nothing of a trial is saved. One way to remove an applied step (the bin of the step). Exploration is untouched: its filters change only the table viewed, never a plot, and nothing is exported.

## 8. What in the built code is old thinking
A scout is listing it with file and line (the pop-up and its plot choices, the fields that speak of plots as scope, the two entries, the staged cards and the Apply button, the rule files and tests that describe them). The list is added to this folder as `OLD_THINKING_IN_CODE.md` when it reports.
