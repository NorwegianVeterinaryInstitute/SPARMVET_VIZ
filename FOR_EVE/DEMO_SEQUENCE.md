# Order of work for the demo, and where the coordinator must stop

Written 2026-11-28 by the review session from `tmpAI/coordinator/STATE_NOW.md` (PRIORITY ORDER, block M736), `.claude/design/studies/status_2026-11/PLAN_TO_GOOD_ENOUGH_2026-11-27.md` and `.claude/design/session_register.md` section 8. It sorts the demo path only, not the whole task list (413 open lines in [tasks.md](../.claude/tasks/tasks.md); 146 of them wait for you).

Who builds: the coordinator only plans and dispatches. Builders (Sonnet) write the code, the reviewer (Sonnet) checks it. So the coordinator's model decides the quality of briefs and merges, not of the code. All steps below are DECIDED, so Opus can run steps 0 to 5 in one go. A stop is needed only where it says YOU.

| Step | What | Lanes | Builder tag | Stops for you? |
|---|---|---|---|---|
| 0 | Review and merge register slice S1 (builder finished, reviewer was running) | 1 | reviewer sonnet/medium + the one full browser run | no |
| 1 | A: S2 app root and index (about 3 sessions); B: S4 keep and bring back the data (about 2) | 2 | sonnet/high (they open recipes and sessions) | no |
| 2 | A: split of the checks D1 + D2 "no recipe at app start" (1 to 1.5); B: free lane (ruff gate, Gallery G-a/G-b) | 2 | sonnet/medium to high | B: ruff needs YOU (install it and approve the `pyproject.toml` config, or say a builder may) |
| 3 | S5 the store and the per-session mapping (about 5), ONE lane, touches the files that open recipes | 1 | sonnet/high | no |
| 4 | S8 upload of other main data as another session (about 2) | 1 | sonnet/high | no |
| 5 | Full check and the walk of your demo case (about 1) | reviewer | sonnet/medium | no |
| 6 | Your manual test of the whole flow (30 to 45 min), then one fix slice | | sonnet/medium | YES: your test |
| Side | Gallery text review G-c (read-only viewpoints) and your Gallery questions G1 to G8 | 1 read-only | panel sonnet/medium | YES: each changed text and G1 to G8 are shown to you first |

NOT for the demo (STATE_NOW): S3, S6, S7, S9 to S12, own recipes in two places, the audit log, the pair-table id list.
Fall-back if S5 slips: steps 0 to 2 plus the guard; you upload the identical small files again and the session reopens.
About 14 to 15 builder sessions in 5 to 6 working days (estimate of the coordinator, not a promise). Quota: three lanes at most, one full browser run per merge.

Where Fable earns its cost: not here. Use it for the one pass of step 5 if the Opus coordinator's review misses things, or when an open choice appears that needs a panel.
