# Demo of 2026-12-08: pages

Written 2026-11-30 from Eve's draft `FOR_EVE/202611_demo_requirement.md` (kept as written).
Review sources: `tmpAI/panel/demo_plan/` (scientist, statistician, architect). Every reviewer
suggestion is marked as a suggestion. Nothing here is decided. Eve decides.

The demo has two sessions on Tuesday 2026-12-08:
1. **Users** (biologists, little data-science background): what the app is for and what they can
   do with it.
2. **Design and community** (technical): the main design choices, how they serve the goals, how
   the app is built, and how the community can help. Done now is kept apart from the vision.

## Pages

- `00_overview.md`: purpose, goals, rules, modules, vision; the Done / Partly / Planned table.
- `01_session1_users.md`: the script for session 1 (the biologists), with deployments and app features.
- `02_session2_design_and_community.md`: the script for session 2 (design, mechanisms, community).
- `03_cgmlst_recipe_plan.md`: the cgMLST recipe plan, verbatim, then the review notes per step.

## Open for Eve

One question per line. Each is from one of the three reviews.

**Recipe (page 03)**
- Stacking Isolate1 and Isolate2: a new stacking action (a handoff to the architect), or the long
  route with registered actions (8 to 10 steps) for the demo?
- Empty rows: which step removes them, and should the count of removed lines be shown?
- Should the null count per column be shown as a table, to back "0 means 0"?
- Stack the pairs first, then join the additional information, or join first (the order of tier 1)?
- Should the dedup checks (min and max per isolate, count before and after) be shown in the recipe?
- Categories: how should a missing value and an empty category appear on the axis?
- Plot a1: keep the title "Count of missing alleles per Isolates", or "Number of isolates per
  category of missing alleles"?
- Question 1: the list of bad isolates from T3a (keep rows, filter 31+) or from T2a (filter above 30)?
- Question 2: facets, or two plots side by side in one group?
- Species: a column in the table and in the file name, or in the file name only?
- The name: "Additional information" or "metadata file"?
- Hamming title: "Hamming" (typo fixed). Any other words for the title?
- Percent missing or the integer count as the axis? Both?

**Statistics and wording (pages 00, 01, 03)**
- The bins 0-10, 11-20, 21-30, 31+: caption with the edges and the number of isolates per bin: yes?
- The threshold for a bad isolate: "chosen by the user; the count above it is shown". Accept?
- The hamming scatter: state that pairs are not independent and that size means number of pairs?
- Which tool made the hamming table, and does it count a missing locus as ignored or as a difference?
- The multi-resistance page: use the suggested sentence on the interval ("it does not correct for
  how the isolates were chosen")?
- Session 1: say aloud that the demo data are dummy data (42 samples)?

**Security and claims (pages 00, 02)**
- Security wording: use "recipes are code; the app runs a list of registered actions; not proven
  secure; use recipes you trust"?
- The claims "data agnostic", "consistent manner", "results you can trust": accept the suggested
  wording (marked `[reviewer wording, check]` in page 00)?
- Static page: say "the same app with interactivity off", or build a real static HTML export first?

**Session 1 (page 01)**
- Show the lineage view in session 1, or only in session 2? (It may be buggy.)
- For the biologists: say "documented adjustment" and keep "audit" for later?
- The demo deployment name and the two recipe file names (figshare, 1_ST22): which are they?

**Session 2 and community (page 02)**
- Which remote is the public home: the evezeyl fork or the upstream repository? Eve: we will have to choose (still open).
- CONTRIBUTING.md and issue templates: before the demo, or after?
- CI: the workflows are disabled. Turn them on before the demo, or not?
- Stale issues (last activity 2026-11-08): close or update before the demo?
- A statement on AI-assisted development in the demo: include it?
- Which diagrams to show in session 2 (the names are on page 02)?

**Reproducibility (pages 00, 01, 02)**
- Is the app version stored with an export? (Needed for "same data, same recipe, same app version".)
- Should the original recipe and the audit log be built before the demo, or shown as not built?
- The export: which files are shown in session 1 (the adjusted recipe, the README, the table files)?
