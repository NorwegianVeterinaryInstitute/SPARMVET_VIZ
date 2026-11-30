# OUTDATED: the old demo words of HOME's Audit mode. Replaced by D-0803 and D-0806, merge b4c27ae9 (2026-11-30). The live file is `.claude/rules/ui_implementation_contract.md` (section 2, the shown item and the trial); the words now in code are `STATE_WORDS` (`app/modules/audit_place_view.py`) and `_others_words` and `selection_problem` (`app/modules/audit_shown.py`).

This file is history. Nothing here is a rule.

Each replaced phrase, with the sentence it stood in (the old sentences; the new wording is in the live files).

## ui_implementation_contract.md (section 2, the shown item, and the trial)

- "...and "N other places chosen, not shown" for the places that are chosen and not shown..." (the band line; replaced by D-0803: "First clicked shown, N other places not shown. Select individually to show.")
- "...Try" of the Filters panel and of the column drop refuse with "Show your selection first" when places are chosen in the lineage and the place shown is not among them (...)" (replaced by D-0803: "First clicked shown, N other places not shown. Select individually to show. Nothing was tried.")
- "...(else "Show your selection first") and the step is tried at ALL of them (D-0669)..." (same replacement)
- "...the rule "Show your selection first" stays..." (in the trial part; same replacement)
- "...(else "Show your selection first"), and "Try" writes the step at all of them..." (in the step bar part; same replacement)
- "...the band ("TRIAL: with the step you are trying. Not applied, not saved, not exported.", a dashed frame)..." (replaced by D-0806: "TRIAL: Nothing applied, saved, nor exported.")
- "Visualization: Until the step is added, what is on screen is the TRIAL, labelled "TRIAL: with the step you are trying. Not applied, not saved, not exported." (section 2)." (section 3 of the contract; replaced by D-0806)

## home_audit_what_is_true_now.md (design file)

- "...the band above the preview says what is shown (original or audited, "N other places chosen, not shown")..." (replaced by D-0803)
- "...the Filters-panel button and the column drop refuse with "Show your selection first" when the chosen places do not include the one shown..." (replaced by D-0803)
- "The three states are always in words: "Original (as read)", "Audited: your applied steps", "TRIAL: with the step you are trying. Not applied, not saved, not exported."" (replaced by D-0806: "Original Recipe", "Audited: Steps applied to Recipe", "TRIAL: Nothing applied, saved, nor exported.")
- "...the item shown shows "Audited: your applied steps"..." (replaced by D-0806: "Audited: Steps applied to Recipe")
- "...(all of them, D-0669; else "Show your selection first")..." (replaced by D-0803)
