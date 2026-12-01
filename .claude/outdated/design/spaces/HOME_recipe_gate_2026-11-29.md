> **OUTDATED (2026-11-29).** Old lines of `.claude/design/spaces/HOME.md` (the row "Select data analysis recipe" and the point "Fail instead of warn"), as they were on branch `task/d1-d2-checks-split` at `24ab67a0`. Replaced in place after ADR-107 (ledger D-0760 to D-0768). Not current design; archive only (D-0769, D-0770).

| **Select data analysis recipe** | choose a recipe that passed the load gate; rejected recipes are listed with the reason | built |

- **Fail instead of warn:** everything written in a recipe is executed or the recipe is rejected with the reason; HOME rejects at the load gate, BLUEPRINT reports and never blocks building.
