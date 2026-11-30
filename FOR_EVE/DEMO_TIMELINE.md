# Demo timeline (demo Tuesday 2026-12-08)

Status: plan, written 2026-11-30 evening. Dates and sizes are estimates unless marked as decided.
Questions for you: `FOR_EVE/QUESTIONS.md`, question Q-050 (eight short questions, a to h).

## (a) Where we are

Steps from `FOR_EVE/DEMO_SEQUENCE.md`:

| Step | What | State (2026-11-30) |
|---|---|---|
| 0 | Review and merge the register slice S1 | merged |
| 1 | S2 app root and index; S4 keep and bring back the data | merged |
| 2 | Split of the data checks (D1, D2); ruff gate and Gallery text (G-a, G-b) | merged |
| 3 | S5 the store and the per-session mapping | merged |
| 4 | S8 other main data starts a new session, with a message before Apply | built, waits for review |
| 5 | Full check and a walk of your demo case | not started; after step 4 |
| 6 | Your manual test (30 to 45 minutes), then one fix slice | not started; Sat 5 Dec |

Also running, not in the list above:

- Drops at the first and second stage, T1 and T2 (D-0878, Q-049): in build.
- HOME batch: strip position (D-0851), centred mode control (D-0852), "No plot for this table" holder (D-0867), the Try sentence (D-0837), audit tests, fixes of flaky tests. In review, with the full browser list.

## (b) The minimum demo point

When the drops at T1 and T2 and S8 are both merged, and the headless suite and the selected browser tests pass, the coordinator makes a commit "1. DEMO Minimum demo ready" with a tag on `dev`.

You can test from that tag while building goes on.

Estimate: Wednesday 2 or Thursday 3 Dec.

## (c) Bundles before the demo

Each bundle is one group of small, decided pieces. Sizes are estimates (S under 2 hours, M half a day, L a day or more).

**H. HOME late** (the same screen as your demo walk)

- Right panel opens at the table shown (D-0807). You see: in Audit mode the right panel opens on the table you show. Size M. Risk medium. A browser test of the demo walk runs in each slice.
- Missing-value words (D-0865). You see: an empty column is not counted as missing; the dialog uses the missing-value list of the recipe. Size S. Risk low to medium.
- Source table read-only from the lineage (D-0842; D-0860 says after the demo, earlier if the work finishes early). You see: a source table opens read-only, and the screen says no step can be written there. Size M. Only if there is time. Risk medium.

**T. Trial sentences** (D-0820, D-0821)

- One sentence for a value computed earlier in the tier.
- One sentence for a removal after head, sample or unique.
- Size S plus S. Risk low. They only add a sentence; they never block.

**L. Lineage headings** (D-0859)

- Columns on the map show T1, T2, T3 instead of Level 1, 2, 3.
- Open point: one column can hold several tiers. What its heading says is question c of Q-050.
- Size S. Risk low.

**Test-only fillers**

- GALLERY-INDEX-FILE-TEST-1: a test only. Note: the ledger put this one after the demo (D-0834). It is included only if you agree (Q-050 b).
- BLUEPRINT-VISIBLE-LOAD-1: a check that BLUEPRINT loads. Size S. Risk none.

**S3. Sessions panel** (stretch, cut first)

- Session cards, Restore and Delete per audit, a growth warning.
- You see: a card for each session.
- Size M (estimate). Risk medium. The design is decided, but the numbers are provisional (Q-029).
- Note: DEMO_SEQUENCE.md says it is not for the demo. It runs only if you want it (Q-050 b).

## (d) Lanes, Wednesday 2 to Monday 7 Dec

Three builders at most, on files that do not overlap. One reviewer. One heavy test run at a time.

| Day | Lane 1: HOME and audit | Lane 2: sessions | Lane 3: lineage and tests | Reviewer and night run |
|---|---|---|---|---|
| Wed 2 | Drops at T1 and T2 (continues) | S8 (continues) | Test-only fillers; the heading L if Q-050 c is answered | Review the HOME batch and merge; night run on dev |
| Thu 3 | Drops merge. Then H: right panel | S8 merges. Then S3 (stretch) | L; then T (after the drops merge) | Review drops, S8; tag "1. DEMO Minimum demo ready" |
| Fri 4 | H: missing words, then source table if time | S3 finishes or is cut | T | Review H, T, S3. FEATURE FREEZE 18:00 (estimate); night run |
| Sat 5 | Fixes from your test only | none | none | Your test; fix slice reviewed; night run |
| Sun 6 | none | none | none | Buffer. Read the night result; fix only if red. No feature |
| Mon 7 | | | | Final headless run. Freeze (your latest day) |

Rules: the heavy browser run runs once a night on dev (about 2 hours). In the day only the targeted tests and the headless suite before each merge.

## (e) Cut order if time is short

First cut first:

1. S3 sessions panel.
2. Source table read-only.
3. The two trial sentences (T).
4. The lineage headings (L).
5. Missing-value words.
6. Right panel opens at the table shown. If it is cut, you are told.

Never cut: the HOME batch, the drops at T1 and T2, S8, the fixes of flaky tests, the night run.

If the drops are not merged by Thursday night, they move after the demo. The refusal stays as it is now (D-0861), and you are told early.

## (f) After the demo: the big bundles

One line each. None of these starts before the demo.

- A: audit entry redesign, audit log, accordion per place, show several places, joined-table tag (large, 2 days or more).
- E: sessions S6 (snapshot), S7 (metadata update, re-runs the steps), S9 (id log), S10 (export and import), S12 (removal of the old way).
- M: lineage map pass (legend, colours, plot place, select and show).
- F: full joins followed by the walk (study first, D-0844).
- X: move of the test and demo files into `testing/` (Q-048, Q-050 a).
- V: visuals, axes and labels (D-0858).
- R: recipe-check refusals (D-0797).

## (g) Questions

Eight short questions for you: `FOR_EVE/QUESTIONS.md`, Q-050, questions a to h. They decide the order of bundles (b, c, f) and the last week.
