# Session 1: demo script for users (biologists)

Audience: biologists with little data-science and computing background. The goal is that they
understand what the app is for and what they can do with it, so that they want to adopt it.

Timings are **suggestions** from the scientist review. Eve decides the order and the length.
The order is also a suggestion (scientist review, section B), not a decision.

---

## Rules for this session

- Start with **their problem**, not with the architecture.
- Do not show the internal steps called tier 1, tier 2 and tier 3. Say "load and clean",
  "reshape", "summarise".
- Say **"documented adjustment"** before the word "audit". Define it once: "in this app, an
  audit is your own documented adjustment, with a reason. It is not an inspection by someone else."
- Say **"analysis description file"** once, then "recipe". Say "the list of steps your table
  went through" for "lineage". The word "hash" is for session 2.
- Present warnings as: **"the app tells you; it does not decide."**
- Say aloud that the **demo data are dummy data (42 samples)**. No country or group can be
  compared with them. (statistician review)
- Say what works **now**, and what is still in development (see the list at the end).

## Why you would use it (three lines, to say in the first minutes)

1. You get the same checked figures and tables every time new results arrive, without redoing
   them by hand.
2. When a sample looks bad, you can take it out of the results with a written reason, and anybody
   can reproduce what you did.
3. The app shows you what changed. It does not change your data behind your back.

---

## The script

Suggested total: about 45 minutes, with questions.

### Step 1. The problem in their words (about 3 minutes)

- Say: "The pipeline gives you tables. You look at them in Excel. Every run you redo the same
  plots by hand. A bad sample can slip through."
- Show the **static page** of the cgMLST results: two plots and a table. No click is needed.
- Say: "This page does not change. It shows the same way of looking at every new run."

Uses: deployment for the static page; app features `pipeline-static` (interactivity off, no
recipe selector, no audit).

### Step 2. One finding (about 4 minutes)

- In the QC plot of missing alleles per isolate, point to the category **31+**: a few isolates
  have more than 30 missing alleles.
- Go to the table: these are the isolates to look at.
- Say: "The limit 31+ is a choice of the recipe maker. The app shows the count above it."
  (statistician review: no standard threshold has been verified; the user chooses it)

Uses: `pipeline-exploration-simple` (filters on a table are allowed; they do not change any result).

### Step 3. Exploration: filter without changing anything (about 4 minutes)

- Build a filter on the table, for example "missing alleles 31 or more". The table changes, the
  plot does not.
- Say: "This is looking, not changing. Nothing here is saved or exported."

Uses: `pipeline-exploration-simple`. Exploration filters never reach a plot (rule D-0327).

### Step 4. A documented adjustment (about 8 minutes)

- Move to the adjustment mode. Keep those isolates in the **quality results** (the QC table) and
  remove them from the **results** that are used for the analysis.
- Write the **reason** (for example "poor sequencing quality, see lab notes"). The app requires a
  reason. It does not judge it.
- Show the plot before and after (the Compare switch). Say: "Your removal is written down with
  your reason."

Uses: `standalone` or `developer` (the audit mode needs `t3_sandbox_enabled`; `pipeline-exploration-advanced` also has it).

**Rehearse this step exactly.** The reviewers say the lineage and audit path "might still be a bit
buggy". Run the path the day before, and once on the morning of the demo.

### Step 5. The export (about 5 minutes)

- Export the results bundle. Open the folder and say what is in it: the plots, the data files,
  the adjusted recipe (the copy with your removal), and the README.
- Say: "Someone else can redo this exactly, with the same data, the same recipe and the same app
  version." (The app version is an OPEN point: see `README.md`.)

Uses: `export_enabled` (true in `pipeline-static`, `pipeline-exploration-simple`, `standalone`
and `developer`; false only in the `demo-vetinst` and `web-demo` app features files).

### Step 6. Choose a recipe, then the same recipe on the second dataset (about 8 minutes)

- Recipe choice (her item): choosing a different recipe **rebuilds the whole screen**. Choose the
  figshare recipe first, then the 1_ST22 recipe. Show the groups and plots in the central panel.
- Navigate the central panel: between groups, plots and tables.
- Then the **second dataset**: upload the other files with the same recipe (Data Import). Show
  the same figures. Say: "This is the same recipe, with new data. No new app, no new script."
- The app checks the ids across the tables. Show the warnings in the red block: "the app tells
  you; it does not decide".

Uses: `standalone` (recipe selector shown; Data Import with `import_helper_enabled` and `data_ingestion_enabled`).
The recipe names are in `config/` as the deployment names them; **confirm the exact file names
before the demo**.

### Step 7. The left panel, one part at a time (about 5 minutes)

Her items, in order: information about the recipe, alerts, data upload, filters, export,
sessions. Say what each one does, in one sentence.

Uses: `standalone`. Sessions are shown by name only in session 1 (`session_management_enabled`).

### Step 8. Gallery: "what could I get" (about 4 minutes)

- Open the Gallery. Show one example with its taxonomy filter. Say: "This is inspiration: what the
  app can already draw."

Uses: `standalone` or `developer` (`gallery_enabled`).

### Step 9. Ongoing parts, one sentence each (about 2 minutes)

- BLUEPRINT: "a visual helper to write recipes. Development is ongoing."
- LAB: "tools to prepare data. Development is ongoing."
- Do not show them in detail.

Uses: `developer` (all panels). The other app features files do not have them.

### Step 10. Questions (about 5 minutes)

---

## What to rehearse

- Step 2 to 4 in one path, on the dataset the audience will see. Note the exact click path.
- The second dataset: check that the figures and the warnings come up. A warning that shows is
  not a defect; a missing warning is.
- The export: open the folder before the demo and read the README aloud in one minute.
- Have a fall-back: if the audit path fails on the day, show the static page, the exploration
  filter and the export of a finished run. Say what happened and do not hide it.

## What works now, and what does not (say it once, early)

Works now: the static page, the exploration filters, the documented adjustment with a reason,
the export with the adjusted recipe, the recipe choice, the id warnings, the Gallery.

Not yet, or partly: the lineage view (may be buggy), BLUEPRINT (redesign), LAB (redesign),
sessions beyond the basics, the original recipe beside the export, the audit log.

Caveat for the audience (her words): the app is still in development, and there may be bugs.

## Deployment and app features used in session 1 (summary)

| Step | Deployment | App features (`config/app_features/`) |
|---|---|---|
| 1 static page | the demo deployment (name to choose) | `pipeline-static` |
| 2 finding, 3 exploration | same | `pipeline-exploration-simple` |
| 4 adjustment, 5 export | same | `standalone` (or `developer`) |
| 6 recipe choice, second dataset, 7 left panel | same | `standalone` |
| 8 Gallery, 9 Blueprint and Lab | same | `developer` |

Deployment files live in `config/deployment/`. The demo deployment name is not decided: it is a
task for Eve (see `README.md`).

## Open for session 1 (from the reviews)

- Show the lineage view in session 1, or only in session 2? (see `README.md`)
- Say "documented adjustment" or keep "audit" for the biologists?
