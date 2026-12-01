> **OUTDATED (2026-11-29).** Old wording of `.claude/rules/rules_data_analysis_recipe_structure.md` section 11 (11, 11a, 11b), as it was on branch `task/d1-d2-checks-split` at `24ab67a0`. Replaced in place by the rewrite that follows ADR-107 (ledger D-0760 to D-0768). Not a rule; archive only (D-0769, D-0770).

## 11. Data analysis recipe Load Errors (ADR-087, extended by ADR-094)

> **Implementation status (2026-11-08):** HOME's automatic load gate (below) is implemented
> and is how ADR-087's promise is actually kept today. `ConfigManager` itself is unchanged —
> it still calls `exit_if_errors` (`sys.exit`) on a broken data analysis recipe. What changed
> is that HOME never hands it one: every recipe is checked once at `Bootloader` startup, and a
> recipe that fails never reaches `ConfigManager` through HOME's normal path. BLUEPRINT's own
> recipe-load path is intentionally untouched — BLUEPRINT is meant to show you the error, not
> hide it (see §11a).

### 11a. HOME's automatic load gate (ADR-094) — different rule for HOME than for BLUEPRINT

HOME and BLUEPRINT need opposite failure behaviour, not the same one: HOME runs an
already-built recipe for a user who may not be able to fix it; BLUEPRINT is where errors are
the expected, normal state while building one.

- **HOME — automatic, blocking, no button to press.** `Bootloader` (module-level singleton,
  created once per app process) runs `validate_data_analysis_recipe()` (structure) and
  `validate_data_analysis_recipe_data()` (data vs. declared contract) against every discovered
  recipe once at startup. A recipe that fails either check is excluded from
  `bootloader.available_data_analysis_recipes` — it can never be selected, never becomes the
  default — and recorded in `bootloader.rejected_data_analysis_recipes` with its problems and a
  resolved contact. HOME's "Data analysis recipe Choice" panel shows rejected recipes beneath
  the selector. The app never crashes because of a bad recipe; a bad recipe is simply not an
  option, with a visible reason.
- **BLUEPRINT — manual, advisory, unchanged.** The "Validate" action (`btn_bp_validate`,
  BP-VALIDATE-1 / VALIDATE-UI-1) runs the same two checks on demand. Nothing is excluded or
  blocked — BLUEPRINT's job is to help you see and fix the problem, not hide the recipe from you.
- **Contact resolution, two tiers, no fabrication.** `resolve_contact()`
  (`data_analysis_recipe_validator.py`): the rejected recipe's own `info.contact` first, else
  the deployment's `branding.contact` (`config/deployment/.../*.yaml`), else nothing shown.
  `info.contact` is a recommended (not required) field in a recipe's `info:` block — the only
  way a HOME user can reach a real contact when BLUEPRINT is not part of that deployment
  (`blueprint_enabled: false`, e.g. `pipeline-static`, `pipeline-exploration-simple`).
  `read_data_analysis_recipe_header(path)` reads `info.contact` via a bare `yaml.safe_load` —
  no `ConfigManager`, no engine — so it survives a recipe broken badly enough to fail every
  other check.
- **The operator-named default gets the same gate, not a bypass.** If
  `default_data_analysis_recipe` names a recipe that exists but fails the gate: selector
  visible → HOME falls through to the first recipe that passes, never silently opens the broken
  one; selector hidden (no escape hatch for the user) → still fatal at startup, same as a
  genuine "not found" typo, but the message names the real cause and the contact instead of
  suggesting a spelling fix.
- **Scope boundary — closed (issue #38, 2026-11-09; updated by D2, 2026-11-29, D-0741):**
  `Bootloader.get_default_data_analysis_recipe()` no longer raises: it returns the name of the recipe
  HOME opens with, or None when none is chosen (a visible selector and no recipe named; or no recipe
  passed the gate). `bootloader.has_usable_data_analysis_recipe` says whether any recipe passed.
  `active_cfg()` (`app/src/server.py`) returns an empty stand-in when no recipe is open, and HOME
  shows a plain line instead of tabs: "No data analysis recipe is chosen yet. Choose one in the list
  \"Data analysis recipe\" on the left." when recipes exist, and "No data analysis recipes yet"
  (pointing at Blueprint/Test Lab, whichever this deployment enables) when none passed the gate. See ADR-094 point 6's
  closure note for the full list of what changed.
- **Pre-release deployment testing is a separate, earlier line of defense**, not replaced by
  this gate — the gate is the second line, for drift after release.

### 11b. The underlying checks

- A problem in a data analysis recipe's own shape (missing `analysis_groups:`, missing
  `!include` file, bad step list shape) raises `DeploymentFailure` inside
  `validate_data_analysis_recipe()` (caught internally — `ConfigManager`'s own `sys.exit` on
  this path is intercepted and turned into a reported problem, never propagates).
- Command-line scripts and audits catch load problems directly, print the block and exit
  non-zero themselves — unchanged.
- To check a data analysis recipe without loading it into the app, use
  `validate_data_analysis_recipe()` (`app/modules/data_analysis_recipe_validator.py`).
- `validate_data_analysis_recipe_data(path, raw_data_dir)` (same module) also reads the data
  files and reports a dataset that cannot be loaded (missing file, missing input column, a value
  that does not fit its type) and a wrangling step that cannot run on the declared types (issue #18).
  `output_fields` no longer exists (D-0034; section 5).
  `app/tests/test_data_analysis_recipe_data_check.py` runs it on every shipped data analysis
  recipe; `app/tests/test_data_analysis_recipe_load_gate.py` runs the full gate.
- **Where a recipe fails (DECIDED, not built; D-0338, D-0342):** one function turns the place of a problem (the table or join, the tier, the step) into the file and the line where it is written, also inside an included file, and every error that names a place uses it: the recipe check, the load gate, the build at opening, the writing of the audit file. Not decided (D-0342): the form of the sentence, whether the path of keys stays in the message, the guard when a file changed between the check and the message, and how a problem met only when the data is read names its place. The line shown when the check itself fails is kept as built, provisional (D-0338).
- A dataset that the requested collection needs and that cannot be loaded makes
  `materialize_tier1` raise `IngestionError` naming the dataset and the reason. Before issue #18
  it was dropped and the join steps that used it were skipped with a console line.

