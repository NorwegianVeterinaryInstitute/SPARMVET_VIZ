# Replaced on 2026-12-03 by D-1038 (tombstones are deleted one week after their date, not after two phases). Live file: .claude/rules/rules_legacy_management.md, sections 1, 2c and 5.

Archived wording (old text of the changed places of `rules_legacy_management.md`, kept for history; not a rule).

## Section 1, the table row of the Tombstone state (old)

| **Tombstone** | No | No | Temporarily | `> REMOVED` banner + expiry phase |

## Section 2c, the example of a tombstone (old)

```markdown
> **REMOVED (ADR-083, Phase 33, 2026-05-20):**
> `factory_id` has been removed from the engine. Data analysis recipes using it will receive a
> `PipelineError` with migration instructions.
> **Migration tool:** `assets/scripts/migrate_plot_specs.py --apply`
> **Tombstone expires:** Phase 35 (delete this block after two phases)
```

## Section 2c, the expiry paragraph (old)

**Tombstone expiry:** After two major phases, tombstones are deleted. They are not
permanent documentation — that role belongs to the ADR log and the archive.
Add a tasks.md entry when creating a tombstone: `- [ ] Delete factory_id tombstone (Phase 35)`.

## Section 5, check 3 (old)

```bash
# 3. Find tombstones past their expiry phase
grep -rn "Tombstone expires" .claude/rules/ .claude/knowledge/ docs/
```
