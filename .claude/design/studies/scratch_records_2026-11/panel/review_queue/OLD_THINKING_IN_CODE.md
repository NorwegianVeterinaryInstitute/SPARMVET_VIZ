# Old thinking in the built code: where a step goes "by plot" (scout survey of 2026-11-26, condensed by the coordinator)

Read-only survey of `dev` (after merge 0a6965ae). Nothing was run. Yardstick: the owner's model (a step is applied in data at a place: T1 or T2 of a table, or the Result data T3 of a plot; the scope is the place chosen in "Path of the data"; a plot is only viewed). Line numbers are those of the day; they move with every merge.

## First: this model was already decided, several times
The three option words ("This plot only", "All plots", "All plots except") are in NO ledger line. They come from an older design record (ADR-049) and from the rule file. The ledger says the opposite, repeatedly:
| Line | Date | What it says |
|---|---|---|
| D-0022 | 2026-11-12 | a step is written at ONE of T1 or T2 of a table, or T3 of a plot |
| D-0093 | 2026-11-15 | the lineage offers the nodes; the user ticks where a step is written; the app does not decide the scope |
| D-0507 | 2026-11-22 | on "Send to Audit": the correct tier must be sent |
| D-0535 | 2026-11-23 | the T3-only audit is replaced by steps at each tier; the user chooses the place |
| D-0553 | 2026-11-23 | at most one place on a path; the rest is derived |
| D-0621 | 2026-11-24 | the placement is chosen on the lineage, in the screen |
| ADR-105 | | says ADR-049 (the propagation dialog, `plot_scope`) is superseded |
One line kept the old dialog alive on purpose, for a time: D-0634 (2026-11-25): "the existing dialog stays for the step itself until the view replaces its choice". That time has come.

## 1. The pop-up and its plot choices (`app/handlers/filter_and_audit_handlers.py`)
| What | Lines | In the owner's model |
|---|---|---|
| `_open_propagation_modal`: the radio "This plot only / All plots / All plots except...", plus "At a table this plot is built from"; the multiselect of plots to skip; its show/hide script; the title "choose scope" | 1044-1241 | remove the plot choices, the multiselect, the script; the place part is what stays, in the new flow |
| `_handle_propagation_confirm`: the branches "this", "all", "except" (one node per plot at its T3), the "skipped plots" notice | 1243-1311 | remove the plot branches |
| `_column_presence_per_plot`, `_plot_has_column` (does each plot have the column) | 983-1025, 1351-1372 | remove: the place lines already check the column |
| `_confirm_places`, `_places_offered`, `_stage_nodes` (the place branch) | 1319-1349, 1027-1042, 1313-1317 | keep |
| `_can_write_audit_step`: Audit mode AND T3 viewed | 162-165 | the "T3 viewed" half goes when the condition is built on the shown place |
| Input ids of the pop-up: `propagation_choice`, `propagation_except`, `propagation_places`, `propagation_confirm` and their wrappers | | the first two go |

## 2. FOUR entries that create a step, not two
| Entry | Where | Note |
|---|---|---|
| "Send to Audit (N)" in the Filters panel | `filter_and_audit_handlers.py:708-712`, handler 836-907 | opens the pop-up |
| "Create an audit step here..." in "Path of the data" | `app/src/www/lineage_view.js:172`, handler `filter_and_audit_handlers.py:841-848` | opens the same pop-up, with the lineage's places ticked |
| "Audit drops (n)" under the column chooser (a column DROP) | `app/handlers/home_theater.py:1919-1939`, handler `filter_and_audit_handlers.py:918-979` | opens the same pop-up; only while T3 is viewed |
| The small form for a table no plot reads | `app/handlers/lineage_handlers.py:126-212`, `app/modules/lineage_step.py:100-112` | writes without the pop-up |
The owner's "one entry" therefore has to say what happens to the column-drop button too (same flow, by the model).

## 3. Names and fields that speak of plots as the scope
| Name | Where | Still decides something? | Implies |
|---|---|---|---|
| `plot_scope` on every step | written `session_manager.py:62, 105`; all writers pass the one value `__places__` | only as the name of the one list | rename or remove; needs a new session format number (the contract already says "a rename is a later format number") |
| `"__all__"` as a default | `session_manager.py:75`; compared in `export_handlers.py:556-569` | no | remove |
| `t3_audit_steps_by_plot` (the store of all steps) | `audit_stack.py`, `session_manager.py`, `export_handlers.py` | yes, it holds the steps; the name is wrong (one list, every tier) | rename with the format number |
| `_pending_t3_nodes` | `audit_stack.py`, `lineage_step.py` | yes (the staged steps) | goes or is renamed with her open point on the staged cards |
| The badge "Applied to N plots" | `audit_stack.py:553-556` | display | replace by the place line and its reach |
| The bin's tooltip "removes from all plots" | `audit_stack.py:593` | display | reword to places |
| Texts of the pop-up: "which samples appear in joined plots", "A skipped plot is NOT filtered", "All plots have this column" | `filter_and_audit_handlers.py:1077-1121` | display | go with the pop-up |
| Export: `t3_steps.yaml` holds a per-plot list `t3_steps` beside `steps_by_place`; README and report sentences with "(plot: ...)" | `export_handlers.py:1599-1617`, `:529-569` | export text and a file's shape | keep `steps_by_place`; decide whether the per-plot list stays (it changes a file a reader may use) |
| `started_from_plot` | `session_manager.py`, exported | information only | keep as information, or drop: the owner's call |
| The bucket `__legacy__` for very old session files | `session_manager.py:601-629`, `audit_stack.py:504` | shows orphans | to check against the decision that an old session file is refused, not converted |

## 4. The colour and shape overrides ("Plot Style")
A second pop-up with "This plot only / All plots / All plots except" exists for colour, shape and fill (`audit_stack.py:827-1015`). Its panel is not mounted, so it cannot be reached in the running app; the code is still loaded and one test builds such a node. The rule file still describes it as current (section 12g.9). In the model: remove it with its rule text, unless the owner wants the feature back later.

## 5. The right-hand panel: staged cards and Apply (her open point)
The staged cards with their reason boxes (`t3_reason_<id>`), the button `btn_apply`, `handle_apply` (`audit_stack.py:216-324`), the gate "no step without a reason". Nothing here speaks of plots; it is the two-step way (stage, then Apply). Whether it goes is her open point 6 of the behaviour page.

## 6. Tests that name the old things (files, not test functions)
`btn_apply` 13; `propagation_*` ids 13; `t3_reason_` 12; `_pending_t3_nodes` 5; `plot_scope` 19; the words "This plot only" / "All plots" 5 (four of them assert the old options and are rewritten).

## 7. Rule files, guides and the model that describe the old scope as current
- `.claude/rules/ui_implementation_contract.md`: section 2 (the paragraph on the three choices), section 4 (the row "Send to Audit ... via the propagation modal"), section 8 (the scope choice), section 12g.4 (the three options; it already holds a paragraph "DECIDED, not built: the dialog that replaces this one"), 12g.5, 12g.6 ("Applied to N plots"), 12g.7, 12g.9 (the overrides), 12g.10: about 27 places.
- `.claude/rules/rules_ui_dashboard.md` (3 places), `rules_app_structure.md` (1), `rules_viz_factory.md` (1: "plot_scope MUST be a single plot_id"), `app/README.md` (1).
- The user guide: `docs/user_guide/audit_pipeline.qmd` has a whole section "Per-plot vs. all-plots: the propagation choice"; `docs/workflows/ui_app_features.qmd` (2 places); the help text `app/src/help/home.md` (1).
- ADR-049 (the old dialog) is marked "to be amended"; ADR-105 supersedes it.
- The UML model: 33 places name the propagation dialog or `plot_scope`; the plan names the diagrams HOME-AUDIT-SCOPE and HOME-FILTER-FLOW/MATRIX. Not parsed further.

## Not checked
The status of D-0318, the text of D-0346 and D-0347; the old-session conversion in `session_manager.py:601-629`; which UML diagram draws the pop-up; whether the override handlers can fire (reasoned from the missing mount, not run); libraries other than the one named.
