# Demo cheat sheet (Monday 2026-12-07)

## The plan: 
- 30 minutes of essentials 
- 15 minutes of details picked from a menu (if people want)
- 15 minutes of questions (can be more - people should ask while I make the demo - do not wait!)
- known limits (and started to collect what could be potential solutions)

## Why this app

### The constrains
- Installation app: we do not administrative rights on system we must use (galaxy EU)
  - We need to have administrator install a tool before we can use it (can be long)
  - We cannot ask administrators to re-install the tool everytime we want minor modifications

- The project timeline: 
  - We need to start developping visualisations BUT
    - The several pipelines producing the data for each specific species in addition to one general pipeline (some results will need to be taken from the general pipeline and some will need to be taken from the species specific pipeline)
      - We need to visualize the results are not done yet :
        - We do not know what the data will look like
        - We do not know what people want to look at (this often arise when we need to publish)
    - The allocated time to do visualisation:
      - Different apps (eg. shiny) would mean adapting to each case at the end of the project (we could do one or 2 but not 6-7) - would be a lot for galaxy administrators - would not be reusable.
- We do science: we need transparency - reproducibility - reliability ...
- Different types of users:
  - Some users are datascientists - they can do the code - they can decide of good practices
  - Some users read the results - they might want to remove poor quality data from the results or verify some information - but they are not data scientists. We need to ensure that they can work independently with some guidances and simple guidelines. Those user might want to be able to use the results in official reports for the authorities.
    - Usage cases might differe: at the end of pipeline VS as stand-alone. 

### The idea
- One app that allow to implement different visualisation, combine results from different pipelines, providing the results each species group wants - discarding results they do not want (incl. results from poor samples)
- An app where decisions on what data is used for is delayed
- One app to allow visualize every results you produced without having to ask administrators to install and update many times
- And app that allows role separation of the users - and gated functionality (different roles, different usages).

### Problems with this idea
- It means a software / complex app - not a single shiny adapted to each specific case 
- We have limited time / budget - we cant spent years to developp
- I do not have the competences for complex software - those competences require years to acquire

### Opportunities and risks
- AI is getting much better a writing code (it helps for small codes but can we build a full software with it?) ... Fun but risky ... 
- I am no software architect nor software developper ... just a "spagetti" data scientist - but can I learn enough - fast enough ? good enough ? to make something that "works.

### Decided choice 
- Take risk - learn as you go (fail and improve until you succed!)
- Focus on HOW and WHAT you want the app to work, the functional requirements and have the user usage in mind.  
- Learn to use AI for more than a little code chunk - find solutions how to bypass current limitations - leverage information gathering to allow faster decision taking - ensure that decisions taken are as informed as possible, recorded and can be changed. 

## THE APP (at demo stage)

### THE GOOD: IT WORKS

- A pipeline gives tables again and again; the same plots are made by hand each time
- Here: the same checked figures every time, written once in a recipe (a text file)
- Exploring never changes a figure
- A change to a figure is a visible step, with a written reason
- Your work is kept (sessions); someone else can redo it (export)
- The app tells you about problems in the data; it does not decide for you
- One app, with different switches for different users

### BAD: 
- Discussion at the end ... We do not spoil the whole presentation !

### DEMO 

- One app installation 
- A **deployment file** (more a launch file)
    - paths used (templates, user eg. data, save sessions, exports, branding configuration eg. banner, logo, style, path app features file)
-  An **app features file** 
   -  switch on/off functionalities: what the user sees and can do

Table 1: Gated features 

| Panel | What the user can do | 1. Branding example | 2. Simple exploration | 3. Full developer |
|---|---|---|---|---|
| Home | Choose the recipe in a list | no | no | yes |
| Home | See plots and tables of a fixed recipe | yes | yes | yes |
| Home | Explore: "Table to view" and filters (never change a plot) | no | yes | yes |
| Home | Audit mode: try a step, add it with a reason, compare original / audited | no | no | yes |
| Home | Sessions: save, restore, export and import a session | no | no | yes |
| Home | Export bundle (plots, data, report, audit trail) | no | yes | yes |
| Home | Data Import: upload your own files, replace example data | no | no | yes |
| Gallery | browse example plots | no | no | yes |
| Blueprint | build and edit recipes (to revise) | no | no | yes |
| Lab | helpers: create synthetic data, ID matching, recipe scaffolding (to revise) | no | no | yes |
| UI (general) | Own banner, logo, title (set by the deployment) | yes | no | no |

### Demo launch 
> Eve's cheatcheat

- [ ] Remove `USER_DIRECTORY/SPARMVET-VIZ_APP` before launch = **Clean state**
- [ ] Browser check zoom (set at 100%)

The app builds the folder again at start.

- Paths for the demo: 
  - `USER_DIRECTORY/` - user data + will contain directories for the app (eg. sessions). All three instances save into `USER_DIRECTORY/SPARMVET-VIZ_APP/`, so they share sessions (the same recipe on the same data reopens the same session)
  - `testing/recipes/` -  recipes for the demo with associated default "test data" 


We perform the demo with 3 different configuration - features - instances. 
- Show how the app can look different
- Show how the app builds differently depending on feature selected (explain panels gradually)
- Finish with the feature for Home and gallery (used for most of the demo)

Table 2: Launch shortcut

| # | Port | What it is for | Command | What you see at the top |
|---|---|---|---|---|
| 1 | 8001 | **Branding example, big data.** The figshare recipe (203,146 rows in the table). Fixed recipe, no selector, no mode, no export. | `PYTHONPATH=. SPARMVET_DEPLOYMENT=testing/deployments/demo-vetinst-figshare.yaml ./.venv/bin/shiny run app/src/main.py --port 8001` | banner, logo, title, show info/deployement. 2 Plot tabs |
| 2 | 8002 | **Simple exploration.**  to understand the data; results do not change. Pipeline data, plus "Table to view" and Filters. | `PYTHONPATH=. SPARMVET_DEPLOYMENT=testing/deployments/pipeline_test.yaml SPARMVET_APP_FEATURES=pipeline-exploration-simple ./.venv/bin/shiny run app/src/main.py --port 8002` | Panels: Alerts, Info, Deployment, Filters. |
| 3 | 8003 | **Full developer.** HOME and GALLERY, every audit function. | `PYTHONPATH=. SPARMVET_DEPLOYMENT=testing/deployments/202612_demo_deployment.yaml ./.venv/bin/shiny run app/src/main.py --port 8003` | No banner. Top left "Home" and "Gallery", then "Active: Workflow Developer (developer)". The recipe list holds `1_test_data_ST22_dummy`, `figshare_integration`, `cgmlst_hamming`. |

URL for each: `http://127.0.0.1:<port>/`.

> Please Camilla and other - ensure I do not forget to show anything - interrupt and ask questions!


| Minutes | Block (Eve's walk) |
|---|---|
| 0:00 to 1:00 | Why this app |
| 1:00 to 5:00 | The three instances: one app, different settings (why simple exploration) |
| 5:00 to 9:00 | cgMLST, small data: choose the template, upload (Data Import), plots and tables |
| 9:00 to 10:00 | The tiers (T1, T2, T3) |
| 10:00 to 13:00 | Lineage map and simple audit |
| 13:00 to 16:00 | The large data as a new session ("This starts a new session"), red close pairs |
| 16:00 to 17:00 | The session list of the template |
| 17:00 to 20:00 | The isolate with missing data (19098487_3_Stre_fasta) as the audit example |
| 20:00 to 24:00 | ST22 rebuild: groups, plots, its audit step |
| 24:00 to 27:00 | Session and export |
| 27:00 to 29:00 | Gallery |
| 29:00 to 30:00 | Close |

**Demo order (Eve, test of 2026-12-06 evening).** Show the lineage first on cgMLST (a simple lineage). Then ST22 Anchor as the complex example, if there is time. Rule of thumb: the simpler the lineage, the easier the audit.



- [ ] The walk of block 3: Load (2 first fast - just show case)
  - [ ] Explain choice of simple Exploration: Avoid recomputing - can be heavy and allow exploration without modification ensure you can check the data...(This might be improved if good solution found - at the end)
  - [ ] cgMLST first - explanations different elements - why the dialogues - errors ...
      - [ ] Small dataset 
        - [ ] choose `cgmlst_hamming`: it has NO example data, so nothing loads and the tables wait ("has no data file in this session yet"); no "Replace it / Continue" question here
        - [ ] show how to upload data: Data Import, the 2 small files from `USER_DIRECTORY/demo_data/converted/small/`, assign `hamming_distance` to `hamming` and `additional_information` to `additional_information`, "Validate & Apply" (new session)
        - [ ] show the plots (coloured; no red points on the small data) and tables 
      - [ ] Explain the tiers (somewhat arbitrary separation)
      - [ ] Show lineage map and simple audit
      - [ ] **Show import of new data (the large dataset)**: the 2 files of `USER_DIRECTORY/demo_data/converted/large/`; the app asks "This starts a new session" (other main data); the close pairs are red
      - [ ] Choose the template again: the list of its sessions ("Continue this session" / "Start a new session with data I choose"); nothing loads by itself
      - [ ] Show eg in cgMLST that one sample has missing data and has effect of having cgMLST distance <7 ... this sample should be removed - we can not trus it -> example for audit 19098487_3_Stre_fasta
  - [ ] Show rebuild when using more complex recipe `1_test_data_ST22_dummy`.
    - [ ] Show how it goes ... navigation groups ... plots
    - [ ] Show audit step
  - [ ] Session and export: continue the session (Audit mode again), export a bundle (it can take 60 to 85 seconds with no progress bar: say it aloud)
  - [ ] Gallery (top left "Gallery"): show it at the end of the 30 minutes, or in the details (C1)


<!-- 
### Eventually 

- [ ] The export of the audit walk made on Sunday, kept on the desktop (zip and unzipped folder). See E.
- [ ] A bad file for the refusal demo (C2): `printf 'sample_id\tfoo\nx1\t1\n' > /tmp/bad.tsv`.
- [ ] A changed metadata file for C3: `sed 's/Norway/Sweden/' testing/data/1_test_data_ST22_dummy/test_metadata_20260307_105756.tsv > /tmp/test_metadata_new.tsv`.
- [ ] Notifications and chat off; your own bookmarks hidden.
--> 

<!-- Notes, all seen in the check:

- The deployment path may be relative (the docs say absolute; relative works from the repository root).
- The first start prints `[Bootloader] Deployment resolved ...` and `[Bootloader] App features: ...`. If the app features name is not the one in the table, stop.
- **The question "Replace it / Continue".** The first time a template with example data opens on a clean folder, HOME shows: "This session uses example data from the template. It is not your own data. Replace it or continue." Press **Continue**. On instance 1 (no Data Import panel) the page says "This deployment has no Data Import panel, so the example data cannot be replaced here." and only "Continue" is offered. Instance 2 (pipeline) does not ask: the pipeline handed the data. `cgmlst_hamming` has no example data: choosing it loads nothing and does not ask; you upload its files in Data Import.
- **The red block "Check the ids before you use these results."** It appears for the ST22 demo recipe. It is deliberate: the demo data lack 4 ResFinder entities and 1 PlasmidFinder entity. The app tells, it does not decide. Press "I have read this" (then it shrinks to "Id warnings read on <date>. Show again").
- **All instances save into `USER_DIRECTORY/SPARMVET-VIZ_APP/`** (the three deployment files say `user_data: "USER_DIRECTORY/"`), so they share their sessions. The same recipe on the same data reopens the same session. When a template has sessions, choosing it shows their list and loads nothing by itself.
- The first opening of a recipe builds all its tables and draws every plot once. Wait for it before you say anything (about 20 to 60 seconds in the check; the progress line "tables 12 of 24, plots 5 of 17" is the design, **not checked**).
- **Replace it, then upload (fixed, commit 233e8063, on `dev`).** After "Replace it" the Data Import list offers every table of the recipe, and the recipe opens when you press Validate & Apply.

--> 


## BAD: OVERHEAD - THE REPO IS A MESS AND ITS TOO MUCH CODE to review !!

- Discussion at the end ... We do not spoil the whole presentation !
-  **Another round in my: "fail and improve until you succed!**"  
 

![Bad but it works](./code_sparrow.png)

This is the worse problem - there are other limits (can look at the end of the pdf)

**The report on this overhead (to open in the browser):** `/home/evezeyl/Documents/Insync/gdrive/OBSWORK/20_GITS/_SPARMVET_VIZ_BASELINE/discussion/report/report.html` (finished 2026-12-06). If it changes, render it again: `/home/evezeyl/Documents/Insync/gdrive/OBSWORK/20_GITS/_SPARMVET_VIZ_BASELINE/discussion/report/render.sh`.

**The report of an export** (a different report: the audit report of a bundle): in the Export panel the choice "Report format" is HTML (default), PDF or DOCX. The bundle then holds `report.html` (open it in the browser) or `report.pdf`; `report.qmd` is always there. To make the PDF later: in the unzipped bundle run `quarto render report.qmd --to pdf` (the layout file `report_pdf_layout.lua` is beside it; long hashes now break at the page edge, fixed 2026-12-06).

----

# Checklist for the colleague directing the demo

Tick when it has been SHOWN. Interrupt if something is missed. Detail of each block: `DEMO_DETAILS.md`.

**Why and settings (0:00 to 5:00)**
- [ ] Why this app: same figures every time, no silent change, dummy data
- [ ] Three instances: branding (8001), simple exploration (8002), full developer (8003)
- [ ] Exploration never changes a plot

**cgMLST, small data (5:00 to 13:00)**
- [ ] Template chosen; tables wait ("has no data file in this session yet"), no question
- [ ] Upload of the 2 small files in Data Import, "Validate & Apply"
- [ ] Plots and tables shown
- [ ] The tiers explained
- [ ] Lineage map shown (legend: square, circle, colours)
- [ ] A simple audit step: Try, reason, Confirm and add

**Large data and sessions (13:00 to 17:00)**
- [ ] Large data upload: "This starts a new session"
- [ ] Close pairs red
- [ ] Template chosen again: list of its sessions, nothing loads by itself

**Audit example (17:00 to 20:00)**
- [ ] Isolate 19098487_3_Stre_fasta: missing data makes it look close
- [ ] Removed by an audit step with a written reason; the red points go

**ST22 (20:00 to 24:00)**
- [ ] Template rebuilt; "session keeps its own copy" line
- [ ] Red id block ("I have read this"): the app tells, it does not decide
- [ ] Groups, plots, "Table to view" T1/T2/T3
- [ ] Audit step with a reason; Compare original / audited

**Session, export, Gallery, close (24:00 to 30:00)**
- [ ] Session continued (Audit mode again)
- [ ] Export bundle (60 to 85 s, say it aloud); README with versions
- [ ] Gallery shown
- [ ] Close: bugs possible, known limits listed below, architecture meeting offered

## If asked: main known limits

- Only tab-separated files can be imported (CSV and Excel: convert first)
- A step is a row filter, a column drop or a removal by key; no colours or shapes
- No user identity: initials are typed, not checked
- Recipes are YAML written by hand; Blueprint and Test Lab are being revised
- Recipe expressions run as code: use only recipes you trust
- No login; one user folder per deployment
- The lineage view does not follow some joins (anti, right, full, cross); it says so
- Not proven on Galaxy; no statistics, maps or trees
- Hosted free plan: session storage is lost on restart or redeploy; a config error can stop the app for all users (not yet fixed)
- A hosted copy is public, and its data and memory limits on the free plan are not verified
- Deployment needs extra files (a requirements file and an entry file) and one setting naming the deployment
- Deployment limits and how to deploy: CONNECT_CLOUD_DEPLOY.md

More detail (all blocks, questions, problems, all limits): `FOR_EVE/DEMO_DETAILS.md`.
