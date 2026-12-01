# Feasibility: a switch of the RECIPE HOME reads, original or audit recipe (2026-11-26, second version)

For the owner. This replaces `FEASIBILITY_exploration_switch.md` (same folder, kept as history: it answered another idea, a mode flag inside Exploration). A scout read the code in your framing; nothing was run and nothing is built. Not decided.

## Your idea
The switch changes only which recipe HOME reads: the original, or the audit recipe (the original with your applied audit steps written in as ordinary steps). The same panels and tools of Exploration, built from whichever recipe is read, with its own keys and hashes: as if you had exported the audit recipe and imported it again. Read-only.

## Verdict: the idea is clean; the app is not ready for it. Medium to large, after the demo.
Your framing does remove the risks I listed before: the title is the recipe's name (the audit recipe is already written with "<name> (audited)"), the filters are cleared by the change of recipe, the session, the stored tables and the id log are its own. What stands in the way is not the audit: it is how the app holds RECIPES.

## What blocks, in order of weight
1. **The list of recipes is made once, when the app starts, for everybody.** Recipes are found only in the deployment's recipes folder, once, by the one object every session of the running app shares (`app/src/bootloader.py:421-432`, `:1065`). A recipe file written while the app runs is listed for nobody until the app restarts, and then for every user of that app. So "write the audit recipe and select it" cannot work per user, per session, today.
2. **There is no place of the user's own for recipes.** The only place recipes are read from is the common folder. Where a user's recipes live is your open study (D-0394, D-0393); the dated-name rule (D-0390) is not built.
3. **A recipe added after the start is not checked.** The load gate (the structure check and the data check) runs at start only.
4. **The data references.** The audit recipe carries the original's file paths as written. The app uses such a path as it stands, relative to where the app was started, not to the recipe's folder (`app/modules/orchestrator.py:203-204`); and a recipe that came in by import reads only its own import folder, so its audit recipe would be cut off from its data. The existing test "the audit recipe runs alone" hands the data folder in by hand, so it does not prove this route.
5. **Audit mode on an audit recipe** is not prevented: the mode toggle looks at the app's features only, not at the recipe. Steps on steps would be possible. The key that would say "this is the audit recipe of X" (`info.audit_of`, D-0354) is neither written by the export nor read or refused by the app today.
6. **Keeping the file current.** The audit recipe file is written only by an export. Nothing rewrites it when a step is added or removed, and nothing removes it.
7. **Plot ids.** The audit recipe repeats every plot id of its original. Drawing does not break (the app registers one drawing function per id and resolves the open recipe's plot at draw time), but your rule "a plot id is unique across the recipes of a deployment" (D-0534) is then broken by design: versions of one recipe need an exemption, which is the open question H5.

## A second route, checked and not smaller
HOME already holds the audit copy in memory. Making HOME read that copy "as its recipe" in one place does not work as one place: the engine and about 15 readers take the recipe from the FILE by its id (the tables, the keys, the audit, the opening, the load gate, the export). It avoids the restart and the common folder; it is the same amount of work, and it keeps risks 5 and 7.

## Found on the way: two things in today's app, to verify before anything else
1. **Applied audit steps may survive a change of recipe.** The scout found no place where the list of applied steps is emptied when another recipe is selected: the state is kept and only the keys are rewritten (`app/handlers/home_theater.py:1587-1615`). A step is written at a place by NAME (a table, a plot). So if recipe B has a table or a plot of the same name as recipe A, a step of A's session could apply to B. Reasoned from the code, NOT run. Restoring a session of another recipe is refused; selecting another recipe is another path. This needs one browser test now, whatever is decided about the switch: it would be a result changed without a word.
2. **The message after a bundle import says "reload (F5) to see it in the selector"** (`app/handlers/export_handlers.py:990`). By the code the list is made once per app start, so a reload of the page would not show it; only a restart does. Reasoned, not run. A small fix of words or of behaviour.

## What it would take
| Version | What is built | Size | Leaves open |
|---|---|---|---|
| Small and shared | the export's audit recipe placed by hand in the common recipes folder; the app restarted; it is in the selector for everyone | no build: it works today, if the data paths resolve from there (to try once) | everything above; not a switch |
| The switch, properly | a user's own place for recipes (D-0394); the recipe list per session, refreshed without a restart; the load gate run on a recipe added while running; data paths resolved the same from any folder; the audit recipe written at the switch from the applied steps and replaced when they change; `info.audit_of` written and read: no Audit mode on an audit recipe, and versions of one recipe exempt from the plot-id rule | large: about 5 to 7 builder sessions, in the files that open recipes (`bootloader.py`, `orchestrator.py`, `home_theater.py`, the opening, the gate, the export): the same files the demo flow is changing | |
| In memory (second route) | about 15 readers take the recipe from a session-held copy instead of the file | about the same | risks 5 and 7 |

## Recommendation
After the demo, and together with the study of where recipes are saved (D-0394): the switch is that study's natural first use (a recipe of the user's own, made by the app, listed for her alone). Before the demo: no build. For the demo itself, what you describe can be SHOWN with what exists: export in Audit mode; the bundle holds `<id>_audited.yaml`; that file opens as a recipe of its own (to try once beforehand with the demo data paths).
Now, independent of the switch: one browser test of point 1 under "Found on the way". I propose to give it to the builder of the next HOME slice, since that slice rewires how HOME reads what is shown.

## UPDATE: her direction (2026-11-26, night), and the estimate on that basis. This section wins over "What it would take" and "Recommendation" above.
**Her direction (not built):** (1) an additional READ PLACE for the audit recipe; the switch lives with that place; the recipe with the applied steps is SAVED to it. (2) The audit recipe is a copy of the original plus the audit steps, so its plot ids are the original's by construction: the uniqueness check treats a recipe that names its original (`info.audit_of`) as a copy, not a clash (this changes D-0534: flagged). (3) No audit on an audit recipe: to change steps she goes back to the original, adds or removes the step, and writes the audit recipe again. (4) Writing is an explicit act: a button "Write audit recipe"; no automatic regeneration. (5) The switch exists only where the configuration allows the audit (the audit flags).

**What this settles of the blockers above:** 2 (a place: the new read place), 5 (no Audit mode on an audit recipe), 6 (no staleness problem to solve: she writes it when she wants; the screen only needs to say when the written file is older than the steps), 7 (the exemption). What remains to build is blocker 1 (the list of recipes is made once per app start for everybody), 3 (checking a recipe written while the app runs) and 4 (the data paths).

**The pieces**
| # | Piece | Files | Size |
|---|---|---|---|
| a | The read place for audit recipes: under the user's own place (for example `<user place>/audit_recipes/`), written by the app only; no new deployment key unless you want one (the open study D-0394 can move it later) | `bootloader.py`, the deployment documentation | half a session |
| b | The button "Write audit recipe" in Audit mode (where the applied steps are listed): writes `<id>_audited.yaml` from the applied steps with the function the export uses, with `info.audit_of`, the date and the hash of the steps it was written from; replaces the earlier file of the same original | `audit_places.py`, `audit_stack.py` or the step bar | half a session |
| c | The recipe list for a session = the common recipes + the audit recipes of the user's place, known without restarting the app; the structure check and the data check run on the file when it is written (a failure is shown and the file is not offered) | `bootloader.py`, the selector in `home_theater.py`, the recipe gate | 1 to 1.5 sessions: the heaviest piece, it changes the one shared list |
| d | The switch itself: beside the recipe title, "Recipe: Original / Audit recipe (written <date>)", shown only when the audit is allowed and a written audit recipe of the open original exists; choosing it is a change of recipe (filters cleared, own session and tables); a line says when the applied steps have changed since it was written | `home_theater.py`, `recipe_banner.py` | half to 1 session |
| e | The audit recipe finds the original's data: same paths resolved the same way; for a recipe that came by import, the original's import folder (through `info.audit_of`) | `orchestrator.py` | half to 1 session |
| f | `info.audit_of` read: the Audit toggle is absent for such a recipe (with one line saying why and how to change steps); the plot-id check treats it as a copy of its original; the recipe check accepts the key only in such a recipe (D-0354) | `recipe_check.py`, `home_theater.py`, the set check | 1 session; the check part is pure code |
| g | The fault found on the way (applied steps may survive a change of recipe): the test, and the fix if it fails. Needed for this switch in any case, and by itself | `home_theater.py` | half a session |
| h | Tests in the browser, the walk of every recipe with an audit recipe beside its original, the rule files, the user guide | | 1 session |
Total: about 5 to 6 builder sessions.

**Before or after the demo: after.** Pieces c, d, e and g are in the same files as the demo flow (slices 3a to S-bar), whose plan has no free day; c changes how every recipe is listed, which is the wrong thing to shake in the last days before a demo. What CAN be done before, beside the flow, without colliding: piece f's pure part (the key written by the export and the uniqueness check that treats a named copy as a copy) and piece g's test: about 1 session, when a builder is free. Then the switch is the first build after the demo: about 4 to 5 sessions.
For the demo, the idea can be SHOWN with what exists: export in Audit mode; the bundle holds the audit recipe; it opens as a recipe of its own when placed in the recipes folder and the app is restarted (to try once beforehand).

**Open with it, for her (not blocking anything now):** the place: under the user's own place with no new key (proposed), or a named place in the deployment file like `locations.logs`; whether an audit recipe written earlier is kept when a new one is written (proposed: replaced; her dated-name rule D-0390 would keep each); what the export of an audit recipe says about its origin (proposed: "audit recipe of <original>, written <date> from N steps", from `info.audit_of`).

## Decided lines it touches
Exploration has one plot, the Result, and no selector of a plot version (D-0019, D-0180): in your framing these are kept in the letter (each recipe has one plot per id; the switch selects a recipe, not a plot version); say if you read them so. The audit never changes the recipe's own steps (D-0021); the original and the audit recipe are two recipes (D-0102): kept, and the audit recipe gets a third use beside the export. The audit keys legal only in an audit recipe (D-0354): to build. Plot ids unique across a deployment (D-0534): needs the exemption for versions. Where recipes are saved, the dated name (D-0390, D-0393, D-0394): open, and this needs them.

## Not checked
Nothing was run. Not read: BLUEPRINT's own recipe list, Test Lab, the export's README when made from an audit recipe, whether the loader ignores recipe keys it does not know.
