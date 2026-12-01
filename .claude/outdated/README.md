# `.claude/outdated/`: what is no longer the source of truth

> **This folder is an archive. Do not read it as current information: nothing here is a rule, a decision, a design or an instruction, and no agent follows it** (Eve, 2026-11-29, ledger D-0770: "ensure that .claude/outdated is not read as still active information."). When a decision overwrites a rule, the new rule is written where the old one was and the old wording is moved here (D-0769); the live files win, always.

Created 2026-11-26, by the owner's order (channel block M704): one actualised source of truth; what is old, deprecated or not needed is moved here, and the history stays reachable.

- Nothing here is current. Nothing here is a rule, a decision or an instruction. Do not follow a path or a statement found here without checking the live files: the ledger (`.claude/knowledge/decision_ledger.md`), the ADR log, the rules and the code.
- The tree mirrors the old paths under `.claude/`: `.claude/design/studies/x` is now `.claude/outdated/design/studies/x`.
- The history of a file is in git: `git log --follow <path>`.
- Beside the mirror of `.claude/`, the old wording of a file outside `.claude/` keeps its path under this folder (`docs/x.qmd` -> `.claude/outdated/docs/...`). One file per source file and date, named `<file>_<subject>_<date>.md`, with one line at the top that says what replaced it.
- `manifests/` holds one manifest per wave: the list of what was kept, updated or moved, with the reason and what replaces it. A moved folder has its own `README.md` that says why.
- A one-line pointer file stays at an old path only while a live file still cites that path; it is removed when the citing file is actualised.
- Only files that no open task of `.claude/tasks/tasks.md` names as its source or waits on are moved here. A folder that an open task still waits on stays in the live tree until the task is done (wave 1 fix round, 2026-11-26).
- The archive is not scanned by `assets/scripts/audit_old_words.py` nor by `assets/scripts/build_dep_graph.py`.
