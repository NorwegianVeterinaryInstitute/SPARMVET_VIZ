# The audit log: a record a person can read and search, in every export (design page, 2026-11-26)

**STATE (channel block M712): the owner ACCEPTED this design.** Decided with it: the last hash of the log is written in the exports; the mark is written "user verified - marked"; "who" is initials typed once per session ("typed in the app, not checked", else "not recorded"); the log goes with the session (deleting a session deletes its log: question 3 = a); removing an applied step needs NO reason (a short record: who, when: question 2 = none); one log per session. The fault "a removed step is not saved" is fixed with the removal of the old Apply, not as an emergency. THE BUILD WAITS: the demo flow has priority. Decided after that: the ids of the removed rows: CORRECTED by her: ALWAYS ALL the ids, complete (question 4 = always; provisional until the review session has confirmed its reading). How the human view stays readable with long lists is not decided: see "All the ids: keeping the view readable" at the end of this page; the log place: the key `locations.logs`, required for a shared deployment (the app refuses to start without it), the write test at start on for this place (questions 6, 7, 8 = yes); how a deployment says it is shared is decided with the deployment study after the demo (question 9). Nothing of this page is open any more except that number and question 9.

For the owner. Nothing is built. Your requirements (channel blocks M707, M708): the log is human-readable and easy to search when long; it is in EVERY export, with or without an audit; it keeps what, where, why, who, when, what the step reached, rows removed, the warnings shown, which places were user verified; removed steps stay in it; a step only tried is not logged. Two viewpoints, one round, read-only: a scientist and data scientist (with sources: the FDA data-integrity guidance and the EU GMP Annex 11 were read as primary texts; the rest partly through summaries, marked in their report) and a software architect (read the code; ran three small checks on scratch files). Their scratch and mocks are in this folder. The recommendation is the coordinator's; you decide.

## Flags first
1. **It widens a decision of yours.** D-0478: the log is exported beside the audit recipe, in the bundle of an audit. Now: in every export, at the top level of the bundle. It needs its own ledger line. (D-0315 and D-0340 are kept: the log is written in the session, in the audit folder inside the session folder.)
2. **A fault that exists today, found on the way, independent of the log: removing an applied step does not save the session.** The removal only changes the screen's state (`app/handlers/audit_stack.py:688-743`); a session file is written only at Apply. After a reload, restoring the session would bring the removed step back (read in the code, not run). To fix with the log, or sooner.
3. **A log inside the session folder is deleted with the session** (deleting a session removes its whole folder). See question 3.
4. **Times.** A step's time is written today without a time zone, and it is the time the step was STAGED, not applied; the id log writes local time with a zone. The new log uses one form everywhere, with the zone, and the apply time (the second is being fixed now with the trial code).
5. **"Not a number" values.** A filter's choice for rows with no value does not touch "not a number" values (your decision D-0042). The scientist ran it: with "rows with no value are removed", the condition "greater than 8" keeps such a row and "smaller than 8" removes it. That is as decided, but the plain sentence of a step hides it. The log should count empty and not-a-number rows separately at each place.
6. **What a log can honestly prove.** Each record can carry a hash of the one before, so an edit or a removed record in the middle is detected. It does NOT detect a cut at the end or a fully recomputed file unless the last hash was written somewhere else (the run file of an export, the README, the screen at export); and it can never prove who typed the initials or that the computer's clock was right. The human view should say this in two sentences.
7. **"User verified" is a mark the user sets; the app cannot know she looked.** The log says "marked user verified".
8. **Row counts depend on the order of steps.** When an earlier step is removed, the "before and after" of the later ones change. The removal record carries the re-measured numbers of the steps still in force.

## What is proposed, in six sentences
1. ONE history file per session, `audit_log.jsonl`: one record per event, one line per record, fixed field names, added to and never rewritten.
2. A closed list of events: the log is opened; a step is added; a step is removed; a session is restored; an export is made. Nothing else (no trial, no exploration filter, no change of view).
3. A human-readable view, `audit_log.md`, generated from that file at each export and never edited: a summary at the top, the list of steps with their state, then the events in order; it shows every field of every record and says which file it was made from.
4. Both files are at the top level of EVERY export, beside `id_log.yaml`. With no step the view opens with: "NO AUDIT STEP WAS APPLIED in this session. The tables and figures are the result of the recipe as written. Exploration filters are for looking only: they are not logged and changed no table or figure."
5. The log is the HISTORY; the file of the steps in force and the audit recipe stay the STATE. At restore and at export the two are compared, and a difference is shown, never repaired silently.
6. The id log stays its own file (your decision D-0576: a separate log; it is automatic and per recipe, the audit log is your acts and per session); the audit log's view opens with one line that says what the id log holds, so there is one place to start reading.

## Why one record per line, and not YAML
The architect cut a record in the middle, as a crash would: the YAML file read back a shortened reason without any error; the line-per-record file refused the cut line. The scientist showed that YAML read by hand turns ids such as `NO`, `1.10`, `0123` and dates into other values. A line-per-record file can be added to safely and opened in any text editor; the generated view is what a person reads.

## What a record holds (the list you gave, plus what a reader needs a year later)
| Yours | Added, with the reason |
|---|---|
| what (the condition or the dropped columns), in words and as data | the action exactly as it is written in the recipe, so that it can be compared with the audit recipe |
| where: the place or places | |
| why: the reason | |
| who, when | when: with the time zone; an order number, so that order does not depend on the clock |
| what it reached: tables and plots | |
| rows removed per place | rows BEFORE and AFTER at each place; how many were removed by the condition, how many because they had no value, how many "not a number" values the column holds |
| the warnings shown | the sentence as shown AND a short stable name for the kind of warning (so that it can be searched and survives a change of wording) |
| which places were user verified, by whom, when | |
| a step removed later: who, when | a reason for the removal (question 2); the re-measured numbers of the steps still in force |
| | the recipe and the data the step was made on (their hashes) and the version of the app, once, in the record that opens the log |
| | an export as an event: which steps were in force, the hashes of that export |
| | whether a new step repeats one that was removed earlier (the history shows both; the log says so and prevents nothing) |
Kept OUT of the log: file paths with a user name, machine names, the name of the computer's user. Found on the way: today's run file and README of an export already write full paths of the data files; that is a separate small fix to decide.

## What the reader sees (the human view; mock)
```
AUDIT LOG  session "Plate 12 review"  recipe amr_demo
Made from audit_log.jsonl (7 records). Do not edit: it is made again from the file. Last record hash: 5e0c...
Id log: id_log.yaml, 2 warnings, read on 2026-11-26

SUMMARY
  Steps added: 2    removed later: 1    in force now: 1 (S2)
  Exports: 2 (X1 on 26 Nov 10:07 with S2; X2 on 27 Nov 08:41 with S2)
  Places not marked user verified when a step was added: 1 (S1 at Resistance: Table, T1)
  Exploration filters are not in this log and change no table or figure.

STEPS
  S1  rows with no sample_id are removed      REMOVED 26 Nov 10:05 (event 4)
  S2  rows where mic > 64 are removed         in force

EVENTS
[2] 2026-11-26 09:12 +01:00  STEP ADDED  S1  by AB (typed in the app, not checked)
      What:   rows with no sample_id are removed
      Why:    plate 7 contaminated
      Place:  Isolates: Table, T1      120 -> 118 (2 removed: 0 by the condition, 2 with no value)   marked USER VERIFIED by AB 09:10
      Place:  Resistance: Table, T1    960 -> 944 (16 removed)                                       NOT USER VERIFIED
      Reaches: 1 table and 2 plots (Resistance T2; heatmap_amr, bars_mic)
      WARNING shown (join key): "sample_id is a join key; tables joined to it change"
[4] 2026-11-26 10:05 +01:00  STEP REMOVED  S1  by AB
      Why:    samples were not lost; the data owner confirmed
      Now:    S2 at heatmap_amr: Result data (T3) is 960 -> 916 (was 944 -> 900)
[5] 2026-11-26 10:07 +01:00  EXPORT MADE  X1   steps in force: S2
...
WHAT THIS LOG CAN AND CANNOT SHOW: a change to the file after an export shows if you hold that export's last record hash. It cannot show who typed the initials, or that the computer's clock was right.
```
The words in capitals are fixed, so that a text search finds every event of a kind. The machine file behind it (one line per event; a real example is in `scientist/mock_audit_log.jsonl` in this folder).

## Questions for you (the ones that block the build)
| # | Question | Options | Recommendation |
|---|---|---|---|
| 1 | "Who". The app has no login. You decided initials in the log (D-0315) | a. Initials typed once per session, shown ("acting as AB, change"), written with "typed in the app, not checked"; without them the log says "not recorded". b. Initials required before the first step. c. Always "in the app" | a. Honest, and it never blocks. The log never takes a name from the computer's user or the recipe's contact |
| 2 | Removing an applied step: a reason? | required / optional / none | Required: a removal changes the result as much as an addition, and the practice read (Annex 11) asks a reason for a deletion. A reason is never edited afterwards; a correction would be a new record |
| 3 | The log and a deleted session | a. Deleting a session says in its confirmation that the log goes with it (exports already made keep their copy). b. The log is kept outside the session folder (reopens D-0340). c. Silent | a |
| 4 | The ids of the removed rows in the log (not only their count) | always / up to a size, then a count and a pointer to the audited table file / a count only | Up to a size (for example 200 per place), then the count: the ids make the log answer "which samples", and they are already in the step's values and in the exported tables. They travel with every export: a sample id can point to a farm or a person, the same as the tables do |
| 5 | The scope of one log | per session (one recipe on one data batch) / across sessions | Per session: "no audit step was applied" is then a claim about exactly the data and recipe named at the top |
Not blocking, taken as proposed unless you say otherwise: the two files at the top level of every bundle; warnings kept as sentence plus a stable name; the export itself is an event kept in the session's log (so no two bundles are byte-identical: already true because of their dates); no log viewer in the app for now (the Pipeline Audit panel and the export are enough); the log is written even when a deployment switches the automatic session save off.

## The build, and when
New files only, so it can be built beside the demo flow by a free builder: (1) the record, the writer, the reader, the check of the chain, with tests that cut, edit and race the file; (2) the human view with fixed-text tests, including the "no audit step" case. Then, touching the app: (3) the events for a removed step and a restored session, with the fix of flag 2; (4) the event for an added step: this one waits for the new flow (the trial gives the rows, the reach and the warnings; the marks give "user verified"), and must not be wired to the old Apply, which goes; (5) the export: both files in every bundle, the README and the report section, the last hash in the run file in a block of its own (not among the fields compared to prove "same analysis"). If (5) came before (4), an export with applied steps would have a log that does not hold them: so (5) follows (4), or the view says plainly "N applied steps have no record (made before the log existed)".
Order: (1) and (2) now or when a builder is free; (3) to (5) after the flow's "Add to audit pipeline" exists (day 7 of the plan) or right after the demo.

## UPDATE (night of 2026-11-26): "who" is decided; a place for the logs in the deployment (new requirement, not for the demo)
**Decided:** question 1 above: initials typed once per session, written as "typed in the app, not checked"; "not recorded" when none; a solution for several people later. Questions 2 to 5 are still yours.

**Your new requirement (channel block M711):** the logs need a configurable place in the deployment: the user's own session path when the deployment is per user; otherwise a required configured path, owned by whoever deploys or watches the app.

**What exists today (a scout read the code; nothing was run):**
- A deployment declares five places (`locations`: the raw data, the recipes, the cache, the user's place `user_data`, the Gallery). The start checks that the five keys are there and that three of the folders exist. It does NOT test that any place can be written. An unknown key in a deployment file is not refused.
- Everything the app writes goes under `user_data`: the id log (`_id_logs`, one file per recipe), the sessions (`_sessions`), the stored tables, the audit tables, imports. There is no application log file at all: messages go to the console.
- A static deployment DOES write today: the id log at every opening of a recipe, in every kind of app; a session folder at each connection; the stored tables.
- When the id log cannot be written, the app goes on and the red warning block says so. When the session folder cannot be written, a warning says sessions cannot be saved. For the stored tables an earlier study reports a blank grey page when the user's place is read-only (from that study's run; not re-run).
- The id log is rewritten whole at each entry. The architect raced two writers: of 80 entries 41 were kept. Rare with human clicks, real when many people open a static deployment.
- Decided lines that bear on it: logs "must be written automatically in a specific directory", the directory not decided (D-0581); a static deployment needs a person who reads the logs, to be said in the documentation (D-0585); an order for a study of an app-owned read-write place for a static deployment, not tied to a user (D-0428: this is "choice 5" of the deployment study, the one choice still without an answer); a write test at start, with its conditions, off by default (D-0440, D-0441); a user place per person, a shared place only if the administrator declares it (D-0429). And: "no new configuration variable for now" for the audit folder (D-0340).

**Proposal**
| Point | Proposed | Why |
|---|---|---|
| The key | a sixth named place in the deployment file: `locations.logs` | it sits with the other places and gets the same checks; one word, plain |
| Per-user deployment, key absent | the logs stay where they are decided: the id log under the user's place, the audit log in the audit folder inside the session folder (D-0340) | nothing changes for a user's own deployment; no key to write |
| Static or shared deployment | `logs` is REQUIRED; without it the app refuses to start with one plain line naming the key | your requirement; a log nobody owns is read by nobody (D-0585) |
| How the app knows a deployment is shared | the deployment says so. This word does not exist yet: it is the declaration D-0429 asks for ("a shared place only if the administrator declares it") and belongs to choice 5 of the deployment study | the app cannot guess it: a static app-features file can run on one person's machine |
| What is written there | in a shared deployment: the id log of each recipe, and later the application's own log; the audit log does not exist there (no audit without a user's session) | |
| The write test at start | ON for `logs` when it is required: the conditions you decided (a random name, exclusive, no execute, removed at once, stops on a link or an existing name); if it fails the app does not start, with a plain line | FLAG: your decision D-0441 sets the general write test OFF by default. A required log place that cannot be written is the case where a silent start is worst: recommend ON for this one place |
| While running, the place stops being writable | as today for the id log: the app goes on and the warning says the log could not be written; nothing blocks (D-0581) | |
| Several people at once | the id log is written by adding a line under a lock, not by rewriting the file (the same safe writer as the audit log) | the race found above |
| Who owns it | the documentation of the deployment says: the `logs` place belongs to the person who deploys or watches the app, and that person reads it | D-0585, your words of today |

**Flags:** it adds a configuration key where D-0340 said "no new configuration variable for now" (that line was about the audit folder; this is the place for a deployment with no user: say if the same key may also redirect the logs of a per-user deployment). It makes one write test on by default against D-0441. It needs the "shared" declaration of D-0429, which is not built.

**Where it fits:** in the deployment study, as the answer to its open choice 5 (what the app does when it has no user place to write in), together with the standard list of keys (D-0413) and the refusal of unknown keys. Not for the demo. The safe line-adding writer is built with the audit log's first slice, so the id log can move to it then.

**Questions for you (not blocking the demo):** (6) the key name `logs`, and may a per-user deployment also set it? (7) Required for a shared deployment, the app refusing to start without it: yes? (8) The write test on by default for this place, the app refusing to start when it fails: yes? (9) How a deployment says it is shared: with the deployment study, or now as one word in the file?

## All the ids: keeping the view readable (options, not decided)
With every removed id in the log, a step that removes 5 000 rows at three places writes 15 000 ids, and every export carries the whole log. The machine file can hold that; the page a person reads cannot show it all and stay readable. Two facts first: (1) what is removed is known as ROWS; "ids" means the value of the entity id column of each removed row. A table with no entity id column (or a row with no usable id) has no id to write: the log must then say so and give the count, not invent a row number. (2) When a table has several rows per id (long format), a removed row and a removed entity are different things: the log should give both numbers (rows removed; distinct ids among them; and how many ids lost ALL their rows at that place, which is what "sample removed" means).

| Option | The machine file | The human view | For | Against |
|---|---|---|---|---|
| a. Everything inline | every id inside the step's record | the first 20 ids per place, then "and N more: see audit_log.jsonl, event 2" | one file holds everything; simplest to build and to verify (one chain of hashes) | a record can become one very long line; the file grows with every big step; text editors struggle with lines of megabytes |
| b. A side file of ids per step | the record holds the counts and the name and hash of a side file `audit_log_ids/S1.tsv` (place, id), written once when the step is applied | the first 20 ids per place, then "and N more: see audit_log_ids/S1.tsv" | the log stays small and readable; the ids open in any spreadsheet as a table; the hash in the record proves the side file was not changed | more files in every export; a side file can be lost when someone copies only the log |
| c. Point to the audited tables | the record holds the counts only; the ids are found by comparing the original and the audited table files of the export | "N removed: compare T1_data.tsv with T1_data_audited.tsv" | nothing new stored | not "complete in the log": it needs both table files and work; an export made in Exploration mode does not write the audited table files; fails her requirement |

Recommendation: b. It is complete (every id, always), the page stays readable, and the ids are in the form a scientist uses (a table). The number shown in the view (20) is only a display choice, to be set once. If she prefers one file above all, a works for the sizes of the demo data and can move to b later without changing what the log says.
Open with it: for a column DROP no row is removed, so there are no ids: the record lists the columns.

## DECIDED on the ids (2026-11-26, late): all of them, inside the record; a warning about size (proposal for the limits and the words)
**Decided:** every id of the removed rows is in the log, complete. They are stored inside the step's record in `audit_log.jsonl`, as ONE structured list per place (a list of ids, not one line per id). If size becomes a problem this is reviewed (then a side file per step, without changing what the log says). A warning system tells the user when the log or one record gets large.

**Proposal for the warning (not decided: the numbers and the words are provisional)**
| What is measured | Notice (yellow) | Strong warning (red) | Why these numbers |
|---|---|---|---|
| One step's record | more than 1 MB (about 50 000 ids of 20 characters) | more than 10 MB | a line of 1 MB still opens in a text editor; at 10 MB many editors freeze |
| The whole log file | more than 10 MB | more than 50 MB | the log travels in every export; 50 MB makes a bundle slow to send and to open |
Nothing is ever blocked or cut: the log stays complete (your decision). The limits are named in one place in the code, so they can be changed without a rebuild of anything else.

**Where it shows, and the words (provisional)**
- **When a step is tried** (the summary before "Add to audit pipeline"): "This step removes 61 240 rows at 2 places. Their ids are written in the audit log: about 1.3 MB for this step." (shown only above the notice limit; it is the moment she can still choose another place or condition).
- **In the Pipeline Audit panel**, one quiet line under "My adjustments" when the notice limit is passed: "Audit log: 12 MB (3 steps hold long lists of ids). It is in every export."; in the red colour above the strong limit.
- **In the Export panel**, beside the line about the id log: "This export includes the audit log: 12 MB." and above the strong limit: "The audit log is large (54 MB): the bundle will be slow to send and open. The log is complete; nothing is left out."
- **In the README of the export and at the top of the human view:** the size of the log and the number of ids it holds, always (not only above a limit), so a reader knows before opening.
- **In the human view** the lists are shortened for reading (the first 20 ids per place, then "and N more: see audit_log.jsonl, event E"); the machine file always holds all.
Still to settle with the build: ids are written exactly as the table holds them (never trimmed or changed in case); a table with no entity id column has no ids to write: the record says so and gives the counts.

## Not checked
Neither viewpoint ran the app. Not checked: behaviour on a network file system; whether every session has a name; how a deployment could supply an identity; what an imported bundle does with a log (a new session starts; the old log is not carried); several of the web sources were read as summaries only (listed in the scientist's report).
