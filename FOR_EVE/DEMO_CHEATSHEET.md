# Demo cheat sheet (Monday 2026-12-07)

The one page to keep open. Written 2026-12-04 by a worker, from the app as it is on `dev` (the final full run on `dev` passed on 2026-12-04, commit `fe296b37`).

**How it was checked.** Every instance below was started for real with the command written here, and every screen text in quotes was read on a running app. Exception: for the demo deployment and the two cgMLST deployments the check used a scratch copy of the deployment file that only changes `user_data` to a scratch folder (so that nothing was written in your `USER_DIRECTORY/`); the command is otherwise the same. Things not looked at on screen are marked **(not checked)**.

Your audience: scientists, the users. No architecture here. The architecture is a separate 30-minute meeting afterwards (see the end of section D; outline in [ARCHITECTURE_MEETING.md](ARCHITECTURE_MEETING.md)).

The demo plan: 30 minutes of essentials (B), then 15 minutes of details you pick from (C), then 15 minutes of questions (D). If something goes wrong: section E.

---

## A. Preparation (before the demo)

All commands are written from the repository root of the main checkout, one terminal per instance. Stop an instance with Ctrl+C in its terminal.

### A1. The instances

`PYTHONPATH=.` is part of every command. Each instance has its own port.

| # | Port | What it is for | Command (after `PYTHONPATH=.`) | What you see at the top |
|---|---|---|---|---|
| 1 | 8000 | **The full demo.** HOME and GALLERY, every audit function. The walk of block B uses it. | `SPARMVET_DEPLOYMENT=testing/deployments/202612_demo_deployment.yaml ./.venv/bin/shiny run app/src/main.py --port 8000` | No banner. Top left "Home" and "Gallery", then "Active: Workflow Developer (developer)". |
| 2 | 8001 | **Static page with branding** (what the institute's users get). Fixed recipe, no selector, no mode, no export. | `SPARMVET_DEPLOYMENT=testing/deployments/demo-vetinst.yaml ./.venv/bin/shiny run app/src/main.py --port 8001` | Dark blue banner, logo "Veterinærinstituttet", title "AMR Surveillance — Overview", right "Norwegian Veterinary Institute". |
| 3 | 8002 | **What a pipeline user sees (static).** The pipeline hands over the data; the user only looks. Default look. | `SPARMVET_DEPLOYMENT=testing/deployments/pipeline_test.yaml SPARMVET_APP_FEATURES=pipeline-static ./.venv/bin/shiny run app/src/main.py --port 8002` | No banner. "Active: Automated Pipeline - Static (pipeline-static)". Panels: Alerts, Info, Export / Import. |
| 4 | 8003 | **What a pipeline user sees (simple exploration).** Same pipeline data, plus "Table to view" and Filters. | `SPARMVET_DEPLOYMENT=testing/deployments/pipeline_test.yaml SPARMVET_APP_FEATURES=pipeline-exploration-simple ./.venv/bin/shiny run app/src/main.py --port 8003` | No banner. Panels: Alerts, Info, Deployment, Filters. |
| 5 | 8004 | **Web demo.** Exploration filters, no audit, no export, no selector. Brings little beyond instance 4: only a light green banner. Optional. | `SPARMVET_DEPLOYMENT=testing/deployments/web-demo.yaml ./.venv/bin/shiny run app/src/main.py --port 8004` | A light green banner with the small logo and no text. Panels: Alerts, Info, Deployment, Filters. |
| 6 | 8005 | **Branded static, big data.** The figshare recipe (203,146 rows in the table). Optional. | `SPARMVET_DEPLOYMENT=testing/deployments/demo-vetinst-figshare.yaml ./.venv/bin/shiny run app/src/main.py --port 8005` | Same banner style, title "AMR Surveillance — Resistance Genes and Phenotypes". Plot tabs "Plot A Phenotype Bar", "Plot B Genotype Bar", "Plot C Resistance Class". |
| 7 | 8011 | **cgMLST, branded static.** Only if tested on Saturday. | `SPARMVET_DEPLOYMENT=assets/demo_recipes/deployments/cgmlst_branded_static.yaml ./.venv/bin/shiny run app/src/main.py --port 8011` | Banner title "cgMLST Overview: Streptococcus uberis". Group "Typing QC" with "Isolates with missing alleles" and "Percent of alleles typed per isolate"; group "Hamming distances". |
| 8 | 8012 | **cgMLST, full.** Developer features, default look. Only if tested on Saturday. | `SPARMVET_DEPLOYMENT=assets/demo_recipes/deployments/cgmlst_full_default.yaml ./.venv/bin/shiny run app/src/main.py --port 8012` | No banner; the same recipe with the Mode control "Exploration / Audit". |

URL for each: `http://127.0.0.1:<port>/`.

Notes, all seen in the check:

- The deployment path may be relative (the docs say absolute; relative works from the repository root).
- The first start prints `[Bootloader] Deployment resolved ...` and `[Bootloader] App features: ...`. If the app features name is not the one in the table, stop.
- **The question "Replace it / Continue".** The first time a template with example data opens on a clean folder, HOME shows: "This session uses example data from the template. It is not your own data. Replace it or continue." Press **Continue**. On instances 2, 5 and 6 (no Data Import panel) the page says "This deployment has no Data Import panel, so the example data cannot be replaced here." and only "Continue" is offered. Instances 3 and 4 (pipeline) do not ask: the pipeline handed the data.
- **The red block "Check the ids before you use these results."** It appears for the demo recipe on every instance. It is deliberate: the demo data lack 4 ResFinder entities and 1 PlasmidFinder entity. The app tells, it does not decide. Press "I have read this" (then it shrinks to "Id warnings read on <date>. Show again").
- **Instances that share a folder share their session.** Instances 2, 5, 6 use `tmp/DEMO/user/`. Instances 3, 4 use `tmp/pipeline_test/user/`. Instances 1, 7, 8 use `USER_DIRECTORY/`. The same recipe on the same data reopens the same session, so the question "Replace it / Continue" is asked only once per folder and recipe (seen: instance 5 did not ask after instance 2 had).
- The first opening of the demo recipe builds all its tables and draws every plot once. Wait for it before you say anything (about 20 to 60 seconds in the check; the progress line "tables 12 of 24, plots 5 of 17" is the design, **not checked**).

### A2. Start from a clean state

Sessions made before this week cannot be opened (the app refuses them; their card offers Delete). Use `mv`, so nothing is lost.

| Instances | Folder to move away | Command (repository root) |
|---|---|---|
| 1, 7, 8 | `USER_DIRECTORY/SPARMVET-VIZ_APP` | `mv USER_DIRECTORY/SPARMVET-VIZ_APP USER_DIRECTORY/SPARMVET-VIZ_APP.before_demo` |
| 2, 5, 6 | `tmp/DEMO` | `mv tmp/DEMO tmp/DEMO.before_demo` |
| 3, 4 | `tmp/pipeline_test` | `mv tmp/pipeline_test tmp/pipeline_test.before_demo` |

The app builds the folder again at start (seen: "The app folder ... created ... sessions, tables, audit_tables, audit_trial, logs ..."). On 2026-12-04 your `USER_DIRECTORY/SPARMVET-VIZ_APP/sessions` was empty already.

If you moved a folder away, a second `.before_demo` for the same name needs a new name.

### A3. Checklist

- [ ] On branch `dev`, clean (`git status`). Instances 1 to 4 up and each open once (Continue pressed, red block read).
- [ ] Browser: one window, one tab for each instance, labelled with its port. Checked at a window of 1600 x 1000 pixels; the layout at other sizes is **not checked**. Zoom 100% (**not checked** at other zooms).
- [ ] Data files present: `testing/data/1_test_data_ST22_dummy/` (11 tsv files and `Virulence_genes_APEC/`), `config/references/amr_phenotypes/test_amr_categories_phenotype.tsv`, `testing/data/by_dataset_id/` (the pipeline's files), `libs/transformer/tests/data/fg_*.tsv` (figshare).
- [ ] If you show cgMLST: `USER_DIRECTORY/demo_data/converted/small/` and `.../large/` present (both seen present on 2026-12-04).
- [ ] The export of the audit walk made on Sunday, kept on the desktop (zip and unzipped folder). See E.
- [ ] A bad file for the refusal demo (C2): `printf 'sample_id\tfoo\nx1\t1\n' > /tmp/bad.tsv`.
- [ ] A changed metadata file for C3: `sed 's/Norway/Sweden/' testing/data/1_test_data_ST22_dummy/test_metadata_20260307_105756.tsv > /tmp/test_metadata_new.tsv`.
- [ ] Notifications and chat off; your own bookmarks hidden.

### A4. cgMLST in the full demo (only if you want it in instance 1)

Instance 1 lists only `1_test_data_ST22_dummy` (key `listed_data_analysis_recipes`). To add the cgMLST recipe (verified on a scratch copy of the recipes folder):

1. `cp assets/demo_recipes/cgmlst_hamming.yaml assets/demo_recipes/cgmlst_hamming.data.yaml testing/recipes/` (the recipe moves with its example-data file; without it the recipe has no data).
2. In `testing/deployments/202612_demo_deployment.yaml` add the line `  - cgmlst_hamming` under `listed_data_analysis_recipes:`.
3. Restart instance 1.

Do not commit these two changes. Revert after the demo: `git checkout testing/deployments/202612_demo_deployment.yaml` and `rm testing/recipes/cgmlst_hamming.yaml testing/recipes/cgmlst_hamming.data.yaml`.

---

## B. The 30 minutes of essentials

The story for scientists: *one app, many settings; you choose a recipe and its data; you look; you adjust with a written reason; the app keeps your work; the export lets someone else redo it.*

The walk uses instance 1 (port 8000), the recipe `1_test_data_ST22_dummy` (dummy data, 42 samples: say it aloud, and that no group can be compared with them).

| Minutes | Block |
|---|---|
| 0:00 to 1:00 | B0 The problem |
| 1:00 to 5:00 | B1 One app, different settings (who gets which app) |
| 5:00 to 8:00 | B2 Choose a recipe and its data |
| 8:00 to 11:00 | B3 Look around |
| 11:00 to 15:00 | B4 Exploration: filters that never change a plot |
| 15:00 to 22:00 | B5 Audit: a step with a reason |
| 22:00 to 25:00 | B6 Sessions: your work is kept |
| 25:00 to 29:00 | B7 Export: someone else can redo it |
| 29:00 to 30:00 | B8 Close |

### B0 The problem (1 min, no clicks)

Say: "A pipeline gives you tables, again and again. You make the same plots by hand every time. A bad sample can slip through. This app shows the same checked figures every time. The data are dummy data."
**Message:** the same figures every time, and no silent changes.

### B1 One app, different settings (4 min)

Show three tabs, in this order.

1. Instance 3 (8002, pipeline static). It opens at once, with plots and tables. No recipe list, no filters, no mode. Panels: "Alerts", "Info", "Export / Import".
2. Instance 2 (8001, branded). Same kind of page with the institute's banner "AMR Surveillance — Overview". Say: "Logo, colours and title are settings of the deployment, not code."
3. Instance 1 (8000, full). "Home" and "Gallery", a list of recipes, filters, import, sessions.

Say: "One installed app. A **deployment file** says where the recipes and data are and how it looks. An **app features file** says what the user may do. Same app, different people."
**Message:** the people who run the app decide what each user can do; the user is told.

### B2 Choose a recipe and its data (3 min)

On instance 1:

1. Left panel "Data analysis templates": the list "Data analysis template" says "Choose a data analysis template". Pick `1_test_data_ST22_dummy`.
2. The page asks: "This session uses example data from the template. It is not your own data. Replace it or continue." with the table and file for each table. Say: "A template holds the method. The example data are named in a separate file. Your own data would go in with 'Replace it'. Nothing is built before you answer."
3. Press **Continue**. Wait for the plots.
4. The line "This session runs on its copy of the template 'ST22 Dummy Dataset' (taken <date>). An edit of the template file does not change this session's tables, plots or export." Say: "Your session keeps its own copy of the recipe."
5. The red block: say "The app checks the ids across the tables, tells you, and never repairs." Press "I have read this".

**Message:** the recipe is the method; the data are yours; the session keeps a copy of both.

### B3 Look around (3 min)

1. Title row "ST22 Dummy Dataset" with the Mode control. Group tabs: "📊 Quality Control", "AMR Profiling Insight", "Plasmid Dynamics", "❓ Curiosity plots", "💊 AMR and ☠️ Virulence", "🐱 Cat". Plot tabs inside: "QC Reads Horizontal Barplot", "Assembly Quality Dotplot".
2. Under the plot: "Data Preview (max. first 100 rows)" with "42 rows".
3. Under the plot, "Table to view": "Source (as read from the file)", "T1 (after tier 1)", "T2 (after tier 2)", "T3 (the table the plot shows)". Say: "T1, T2, T3 are the steps your table went through: load and clean, reshape, summarise." (Say "tier" only if asked.)
4. Left panel, open one at a time: "Info" (the recipe's description and contact), "Filters", "Data Import", "Export / Import", "Session Management". One sentence each.

**Message:** you can follow what happened to every table.

### B4 Exploration: filters that never change a plot (4 min)

Mode is "Exploration". Caption: "Exploration: look at the data. Filters change the table you view, never a plot. Nothing here is saved."

1. Table to view: T3. The preview says "42 rows".
2. Left panel "Filters". Under "Add filter row:" choose the column `total_reads`, the operator "≥ greater or equal", type `3000000`, press "+ Add", then "Apply (1)".
3. The preview says "1 preview filter(s) on, not saved; they change this table only, never a plot" and "11 rows". The plot did not change.
4. Press "Reset".

Say: "This is looking, not changing. Nothing here is saved or exported."
**Message:** exploring is safe: it never touches a result.

### B5 Audit: a step with a reason (7 min)

The story: *sample 16632098 had a failed run. We want it out of the resistance results, but we keep it in the quality results.* (Dummy data: say so.)

1. Press **Audit** in the Mode control. Caption: "Audit: your steps change the plot and the export, and are saved with the session." The group tabs go away: one plot is shown at a time ("Plot shown: QC Reads Horizontal Barplot"). The Compare switch "Compare with the original" and the right panel "Pipeline Audit" appear.
2. The panel "Path of the data" shows how the tables are built (legend: square = table, circle = figure; grey, teal, red, black, yellow; "*" = holds an audit step). Say: "This is the list of the steps your table went through. The lineage view may still have rough edges."
3. In the list click "ResFinder: Table, T1". Under "Chosen places" press **Show**. The band says "Shown: ResFinder: Table, T1. Original Recipe"; the preview says "Viewing: T1, original" and "57 rows". The plot area says "No figure: ResFinder: Table, T1 is a table, not the Result data (T3) of a plot." and "7 plots are built from it".
4. Left panel "Filters": column `sample_id`, operator "∉ none of", value `16632098` (pick it from the list), "+ Add". The bar above the table ("Create an audit step", switch "Condition on rows" / "Drop columns") says "sample_id ≠ 16632098 (rows with no sample_id records are kept)".
5. Press **Try**. The fold-out says: "TRIAL: Nothing applied, saved, nor exported." and "ResFinder: Table, T1: the step removes 5 rows of 57 here (table changed)." and "Try is a test. To apply, press Add."
6. Right panel "Pipeline Audit", "Add the step to the audit pipeline": type the reason in "Reason for this step (required, one for all places)", for example "failed run, removed from the resistance results only". Optionally your initials. Until there is a reason the button says: "Write a reason to add this step. A step is never added without one."
7. Press **Confirm and add**. Notice: "Step added to the audit pipeline at ResFinder: Table, T1. Written at 1 of 1 place." The card: "Written at ResFinder: Table, T1", "7 plots are built from there.", "User verified (<date time>)", "Reason: ...".
8. In "Path of the data" click "AMR Heatmap: Result data, T3" and **Show**. Badge "Plot: Audited"; "1 audited step(s) on this plot"; "its table changed". The preview says "Viewing: T3 (audited)" and "52 rows" (it was 57).
9. Switch **Compare with the original**: two panes "Original (before your audit steps)" and "Audited (after 1 step)". Switch it off.
10. Show "QC Reads Horizontal Barplot: Result data, T3": "42 rows", "no audited step for this plot yet: identical to the Result". Say: "The same sample is still in the quality results."

Say: "A condition keeps the rows that match it. Every step needs a reason. The app does not judge the reason. It tells you how many rows go and where."
**Message:** you can correct a result, in the open, and the correction is written down with its reason.

Checked on 2026-12-04 (5 of 57, 57 to 52, 42 unchanged).

### B6 Sessions: your work is kept (3 min)

1. Left panel "Session Management": a card "1_test_data_ST22_dummy" with the data files and dates, "metadata m1: ...", and "Audit of ST22 Dummy Dataset: ...: 1 step(s), saved 1 time(s)". Buttons "Restore", "Delete Session", "Export Active Session (.zip)".
2. Press F5 (reload). The recipe is not chosen yet. Choose `1_test_data_ST22_dummy` again (no question this time). The step is not on screen yet. Open "Session Management" and press **Restore**. The band says "Restored session: 1 audit step is applied." and the Mode is Audit.

Say: "A session is a folder: the recipe copy, the data copies, your steps. Nothing is lost on reload. A session made on other data is another session."
**Message:** your work is saved with the recipe and the data it was made on.

### B7 Export: someone else can redo it (4 min)

1. Left panel "Export / Import". Type a name in "Bundle label / name". Optional: tick "Also include a reproducibility/reimport bundle". Press **💾 Export Bundle** and wait for the download (the time was not measured).
2. Open the zip (`YYYYMMDD_HHMMSS_<name>_results.zip`). Say what is inside (seen on 2026-12-04): `plots/` (one picture each), `<table>/T1_data.tsv` and, where your step changed the table, `T1_data_audited.tsv`; `audit_steps.yaml` (your step with its reason and "user_verified"); `audit_recipe/1_test_data_ST22_dummy_audit.yaml` (the recipe with your step written in); `audit_log.md` and `audit_log.jsonl`; `id_log.yaml`; `effective_run.yaml`; `README.txt`; `report.qmd` and `report.html`.
3. Open `README.txt`: it records the software versions (app, python, polars, plotnine), the git commit and the recipe copy the figures ran on. Say: "Same data, same recipe, same versions: the same result."

**Message:** the export holds the result and what you changed and why. Exploration is never exported.

### B8 Close (1 min)

"Today you saw HOME. There is also a Gallery of examples (I can show it in the details). The app is still in development and there may be bugs. A separate 30-minute meeting afterwards covers how it is built, for those who want it."

---

## C. The 15 minutes of details (pick what the room asks for)

Each topic is 2 to 4 minutes. Pick from the menu; do not do all.

| # | Topic | Instance | Minutes |
|---|---|---|---|
| C1 | Gallery | 1 | 2 |
| C2 | Your own data, and a refusal in plain words | 1 | 3 |
| C3 | Metadata update: steps re-measured | 1 | 3 |
| C4 | A pipeline hands its data to the app | 3 and 4 | 2 |
| C5 | The recipe changed: "Keep my copy" | 1 | 3 |
| C6 | cgMLST recipe (**only if tested on Saturday**) | 8 (or 7) | 4 |
| C7 | The big data example (figshare) | 6 | 1 |

### C1 Gallery

Top left "Gallery". Left panel "Example" with "Select an Example" (for example "2D Bin Density"); "🔍 Gallery Taxonomy" with "Family (Purpose)", "Data Pattern", "Difficulty", "Primary Geom", "What it Shows", "Sample Size", and the buttons "Clear all ticks" and "Apply". Tabs in the centre: "Plot Preview", "Data Sample", "YAML Example"; below "Visual Cookbook: Guidance".
Say: "Inspiration: what the app can already draw. The data are invented. To use an example you copy its recipe text by hand."
**Message:** you can see what is possible before you ask for it.

### C2 Your own data, and a refusal

Left panel "Data Import": "Data file(s) — assign each file to a dataset below", "Browse...". Choose `/tmp/bad.tsv`. It says "Upload complete" and "Assign each file to a dataset:". Pick the dataset `ResFinder`, press "✅ Validate & Apply".
The panel names the file and the reason: "Column(s) ['gene', 'identity', 'overlap', 'predicted_phenotype'] declared in input_fields for 'ResFinder' not found in the source file (expected file headers: ['%Identity', '%Overlap', 'Gene', 'Predicted Phenotype'])." and "Correct the column headers of the file so that they are spelled exactly as the expected file headers above (upper and lower case count), then upload it again." Notice: "⚠️ Nothing was imported: 1 of 1 file(s) cannot be used — see the reasons above."
The page also says: "CSV and Excel files are refused: convert them to a tab-separated file first."
Say: "All files pass or none is imported. Your file is never changed; the app keeps a copy in the session."
**Message:** a wrong file is refused in words you can act on.

### C3 Metadata update: steps re-measured

First add the step of B5 (so there is one). Then "Data Import", "Browse...", choose `/tmp/test_metadata_new.tsv` (same ids, one country changed), assign `metadata_schema`, press "✅ Validate & Apply". Notice: "Metadata of this session: m1 -> m2: a new metadata file, test_metadata_new.tsv (<date>), uploaded in Data Import. The tables that read it (metadata_schema, QA_aggregated_no_key, QA_year_types) are built again from it, and so is every table and plot built from them; the audit steps of the session are applied again and re-measured." The result block starts "Last metadata update: '<file>'".
Say: "New metadata, same ids: your steps are applied again on the new metadata and measured again. If a step cannot run any more it is set aside and told, never silently dropped." (The card wording "Applied again on metadata m2 ..." and "SET ASIDE" comes from the design page: **not checked on screen**.)
If you upload the same file twice the app says it is already in use (seen in red under the file).
**Message:** a change of the data never silently changes your steps.

### C4 A pipeline hands its data to the app

Show instance 3 (static) and instance 4 (simple). Neither asked a question: the deployment file (`testing/deployments/pipeline_test.yaml`) names a data file the pipeline wrote (`pipeline_data:`, here `testing/data/by_dataset_id/pipeline_data.yaml`). HOME copies every file in it into a session, with no question. If one file is missing, nothing is imported and the page says so.
Say: "The pipeline user never uploads anything. Instance 4 adds 'Table to view' and Filters."
**Message:** the same app can sit at the end of a pipeline.

### C5 The recipe changed

Safe way to show it live (checked on a scratch copy of the recipes folder, same flow):
1. In `testing/recipes/1_test_data_ST22_dummy.yaml` change `version: '1.8'` to `version: '1.9'`.
2. F5, choose the template again.
3. An amber notice: "The template 'ST22 Dummy Dataset' has changed since this session took its copy (the template file was last changed on <date>). Parts that differ: the recipe's info (info). This session goes on with its own copy until you choose. 'Keep my copy' hides this notice until the template changes again. 'Start a new session on the new template' deletes this session first, and the new session starts without audit steps." Buttons "Keep my copy" and "Start a new session on the new template".
4. Afterwards: `git checkout testing/recipes/1_test_data_ST22_dummy.yaml`.

Say: "The session does not change by itself. You choose."
**Message:** nothing changes your work behind your back.

### C6 cgMLST recipe (only if tested on Saturday)

Instance 8 (full) or 7 (static). Group "Typing QC": plot "Isolates with missing alleles" (title "Number of isolates per category of missing alleles", note "Counts only; the categories are not a standard."; small set: bars 2 and 1, categories 11-20 and 21-30). Group "Hamming distances". The small set has 3 isolates.
**Second dataset:** in instance 8, "Data Import", choose `USER_DIRECTORY/demo_data/converted/large/2026-11-27_Streptococcus_dysgalactiae_hamming_distance.tsv`, assign `hamming`, "✅ Validate & Apply". The page asks "This starts a new session": "These files are other main data than the session you are on ... This starts a new session on the original recipe. Your audit stays in the session '...'". Press "Apply: start a new session" (or "Cancel: change nothing"). The preview then shows 3 rows of categories (large set).
**Known gap (checked):** the Data Import list offers only the table `hamming` for this recipe; the file "additional information" cannot be replaced from the screen, so the second dataset is shown with the small set's additional information. **Open question for you.**
Say: "The same recipe on another dataset. No new app, no new script."
**Message:** a recipe is reusable.

### C7 The big data example

Instance 6 (8005, branded): "Showing 100 of 203146 rows". Say: "A plot of more than a million rows only warns; nothing is refused."

---

## D. The last 15 minutes: questions

Short answers. Say "I do not know yet" when it is so.

| Question | Answer |
|---|---|
| Can I trust the result? | The app cannot make a result true. It shows every step, needs a reason for every change, and the same data and recipe give the same result. The README of an export holds the versions and the git commit. Trust is yours, after checking. |
| Is it safe to run a recipe? | A recipe is code. The app runs only a list of registered actions and checks formulas against an allowed list. Not proven secure: use recipes from people you trust. |
| Can I use my own data? | Yes, in Data Import, where the deployment allows it. Tab-separated files only, with the headers the recipe reads. CSV and Excel are refused: convert first. The app keeps a copy; your file is not changed. |
| Can I write my own recipe? | Recipes are YAML files, written by a recipe maker. A visual helper (BLUEPRINT) exists but is being redesigned and is not shown. |
| Can I change colours or add a plot in HOME? | No. A plot is what the recipe says. Only the seed of a random layer can be changed (Reshuffle). |
| I made a mistake in a step. | The bin on its card removes the step at that place. Other places of the same decision keep it until you remove it there (**not checked on screen**). |
| What does "keep" mean in a condition? | A condition keeps the rows that match it. The app writes it in words, for example "(rows with no identity records are removed)", and counts the rows. |
| Does it do statistics? | No. It shows tables and plots. The limits of a category, such as "31+", are the recipe maker's choice. |
| Is it multi-user? | No login. One user folder for one deployment. A deployment shared by many people needs care (not solved). |
| How big can the data be? | A plot of more than 1,000,000 rows only warns. With invented data a histogram of 2,000,000 pairs opened in about 10 seconds. The figshare table (203,146 rows) opened in the check. |
| Does it run in Galaxy? | Designed for it, not proven on a platform. The Galaxy and IRIDA connectors are not working integrations yet. |
| Where are the maps, R and trees? | Planned, not built. This is for the architecture meeting. |
| Can the export be run without the app? | The audit recipe in the bundle is a recipe. To run it alone its data files must be listed next to it, or you tick "Also include a reproducibility/reimport bundle". |
| Who do I contact? | The recipe's `info.contact` (the Info panel), else the deployment's contact. Open source and contribution: **your answer** (the repository is not settled, see `FOR_EVE/demo/README.md`). |

**Known limits to say honestly** (from `.claude/design/current_limits.md`, only what a scientist meets):

- After a reload your steps are not on screen: press Restore in "Session Management".
- A step is written at one place (a table or a plot's Result data) and removed at that place. There is no "all plots" shortcut.
- The id check reads one id column per table. A table with two isolate columns (pair table, as in cgMLST) is not checked on the second column.
- The lineage view does not follow some joins (anti, right, full, cross); it says so. It may have rough edges.
- Only tab-separated files can be imported.
- No colour, shape or alpha changes in HOME.
- A "static page" is the same app with interactivity off, not a static HTML file.
- Initials in the audit are typed, not checked: the app has no user identity.
- The export does not hold the original recipe beside the audit recipe as a baseline.
- BLUEPRINT and LAB are not shown at this demo (BLUEPRINT is out of date and being rebuilt).
- Sessions made before this week cannot be opened.

**Last line of the session.** "A separate 30-minute meeting for bioinformaticians covers how it is built. Tell me if you want it."

---

## E. If something goes wrong

| Problem | What to do |
|---|---|
| An instance does not answer | Look at its terminal for a line starting `ERROR` or `Traceback`. Ctrl+C, run the same command again (the commands are in A1). A busy port: `ss -ltnp \| grep :8000` shows the process; `kill <PID>` (**not run**). Or pick another port. |
| The first opening is slow | Wait for it. Talk about the problem (B0) meanwhile. A second instance already open (section A3) is the fall-back. |
| The audit walk fails | Say what happened. Show instance 3 (static), the exploration filter (B4), and the **export you made on Sunday** (zip and README, section A3). |
| The red id block gets in the way | Press "I have read this". |
| A wrong state (a leftover session) | Stop the instance, move the folder (A2), start again. Sessions can also be deleted in "Session Management" ("Delete Session"). |
| The question "Replace it / Continue" does not appear | A session of the folder already exists: the page opens at once. That is normal. |
| You lose the thread | Go back to the message of the block (they are listed in B). |

Restart commands: section A1. Clean state: section A2.

---

## F. Open points for you (from the check)

1. cgMLST second dataset: Data Import offers only the table `hamming`; "additional information" cannot be replaced from the screen (C6). Is the demo OK with the small set's additional information, or do you want it replaceable?
2. The figshare recipe is not in the list of instance 1 (`listed_data_analysis_recipes` holds only the ST22 recipe), although your requirement says "choose figshare first". It runs on instance 6 (branded static). Add it to the list of instance 1? (**not checked** in instance 1.)
3. Instances 2, 5, 6 share one session folder (`tmp/DEMO/user/`) and instances 3, 4 another: the question "Replace it / Continue" is asked once per folder. Do you want them separate (needs a deployment copy for each)?
4. `docs/reference/environment_variables.qmd` says `SPARMVET_DEPLOYMENT` must be an absolute path; a relative path works (checked). The docs line is not changed here.
5. `FOR_EVE/CHEATSHEET.md` and `USER_DIRECTORY/cheatsheet_demo.md` name `config/deployment/demo/...`, which does not exist now (the file is `testing/deployments/202612_demo_deployment.yaml`). `FOR_EVE/CHEATSHEET.md` is corrected in this change; `USER_DIRECTORY/cheatsheet_demo.md` is yours and not touched.
6. The pages in `FOR_EVE/demo/` say the demo is Tuesday 2026-12-08; this plan uses Monday 2026-12-07 as told.
