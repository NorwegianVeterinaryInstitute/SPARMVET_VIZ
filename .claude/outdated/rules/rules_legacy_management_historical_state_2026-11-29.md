> **OUTDATED (2026-11-29).** Old wording of `.claude/rules/rules_legacy_management.md`: the core principle, section 1 (state table), 2b (Historical), 3 (where each state appears), the checklist grep of section 5 and step 7 of section 6, as they were at `222715f5`. Replaced in place: superseded rule content is no longer kept in the rule file under a HISTORICAL banner; it moves to `.claude/outdated/` (ledger D-0769, D-0770). Not a rule; archive only.

**Authority:** @dasharch
**Status:** ACTIVE — enforced immediately (2026-05-20).

**The core principle:** History is valuable. Confusion is not. Any content that is no longer

## 1. The Four Document States

Every piece of content in rules, knowledge, docs, and code belongs to exactly one state.
If the state is not obvious from context, it must be declared explicitly.

| State | In code? | Enforced? | Keep? | Marker required |
|---|---|---|---|---|
| **Active** | Yes | Yes | Yes | None — unmarked = active |
| **Deprecated** | Yes | No (warns) | Yes, until task ships | `> DEPRECATED` banner + task ID |
| **Historical** | No | No | Yes, indefinitely | `> HISTORICAL` banner |
| **Tombstone** | No | No | Temporarily | `> REMOVED` banner + expiry phase |


### 2b. Historical

Content that is no longer active but is kept because it explains *why* a decision was made,
records a prior approach, or provides useful context for understanding the current design.
Historical content is **never instructions** — it is documentation of the past.

**In rule/knowledge `.md` files** — blockquote banner wrapping the historical section:

```markdown
> **HISTORICAL (superseded by ADR-083, 2026-05-20):**
> The following describes the previous `factory_id` abstraction. It is no longer
> active — kept here to explain the migration rationale.
>
> [historical content follows, indented or in a fenced block]
```

**In ADR entries** — the ADR log already has date and decision context. Mark the
*specific section* that describes a superseded approach:

```markdown
> **HISTORICAL:** This section describes the pre-ADR-083 plot authoring model.
> Current authoring rules are in `rules_data_analysis_recipe_structure.md §8`.
```

**Rules for Historical content:**
- Never contains instructions (no "you MUST", "always use", "the rule is")
- Never contains code that should be copied into new work
- Always links to the current active replacement
- Has no expiry — historical context can be kept indefinitely

---

## 3. Where Each State Appears

| Location | Active | Deprecated | Historical | Tombstone |
|---|---|---|---|---|
| `.claude/rules/*.md` | Yes | Yes (banner) | Yes (banner) | Yes (banner + expiry) |
| `.claude/knowledge/architecture_decisions.md` | ADR context | ADR notes | ADR superseded sections | Rare |
| `.claude/knowledge/*.md` | Yes | Yes (banner) | Yes (banner) | Yes (banner + expiry) |
| `docs/appendix/*.yaml` | Yes | Yes (comment) | No — docs should stay current | Yes (comment + expiry) |
| `libs/**/*.py` | Yes | Yes (comment + warning) | No — delete, use git history | No — delete |
| `config/data_analysis_recipes/**/*.yaml` | Yes | No — migrate or delete | No — delete | No — delete |
| `assets/scripts/*.py` | Yes | Yes (comment) | No — delete | No — delete |
| `tasks.md` | Current tasks | Task for removal | No | No |

**Python and YAML files do not get Historical markers.** For code, git history is the
archive. Historical context belongs in ADR entries and knowledge files, not in source.


grep -rn "not supported\|no longer\|removed\|legacy" \
  .claude/rules/ .claude/knowledge/ docs/appendix/ \
  | grep -v "DEPRECATED\|HISTORICAL\|REMOVED\|architecture_decisions"


### Step 7 — ADR and architecture record

If the deprecation represents a significant architectural decision:
- Add or update an ADR entry confirming the removal is complete
- Update the DEPRECATED marker in the relevant rule file to a REMOVED / HISTORICAL marker
- Convert the tombstone text: explain what was removed and where to find the replacement
