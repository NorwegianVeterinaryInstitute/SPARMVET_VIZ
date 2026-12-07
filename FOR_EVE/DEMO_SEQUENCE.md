# The demo sequence (Monday 2026-12-07)

Rewritten 2026-12-04. The page used to be the order of work of the build (steps 0 to 6, with the places where the coordinator stops). The build is finished, so it now holds the order of the demo. The clicks, the exact labels and the commands are in [DEMO_CHEATSHEET.md](DEMO_CHEATSHEET.md). The days are in [DEMO_TIMELINE.md](DEMO_TIMELINE.md). The old text is in git history.

## The hour

| Minutes | Part | What happens | Where in the cheat sheet |
|---|---|---|---|
| 0 to 30 | **Essentials** | The story for scientists: one app and many settings; choose a recipe and its data; look; exploration; audit with a reason; sessions; export | section B |
| 30 to 45 | **Details** | A menu: Gallery, own data and a refusal, metadata update, pipeline handoff, the recipe changed, cgMLST (only if tested on Saturday), the big data example | section C |
| 45 to 60 | **Questions** | Likely questions with short answers; the limits said honestly | section D |
| after | **Architecture meeting** (separate, on request, 30 minutes, for bioinformaticians) | How it is built, what must change | [ARCHITECTURE_MEETING.md](ARCHITECTURE_MEETING.md) |

## The essentials in one line each

| Minutes | Block | Message to keep |
|---|---|---|
| 0:00 to 1:00 | The problem | the same figures every time, no silent changes |
| 1:00 to 5:00 | One app, different settings (pipeline static, branded static, full) | the people who run the app decide what each user can do |
| 5:00 to 8:00 | Choose a recipe and its data ("Replace it" or "Continue") | the recipe is the method; the data are yours; the session keeps a copy of both |
| 8:00 to 11:00 | Look around (groups, plots, "Table to view", the left panels) | you can follow what happened to every table |
| 11:00 to 15:00 | Exploration (a filter changes the table, never a plot) | exploring is safe |
| 15:00 to 22:00 | Audit: remove sample 16632098 from the resistance results, keep it in the quality results | you correct a result in the open, with a reason |
| 22:00 to 25:00 | Sessions (reload, Restore) | your work is kept with the recipe and the data it was made on |
| 25:00 to 29:00 | Export (what the bundle holds, the README with the versions) | someone else can redo it |
| 29:00 to 30:00 | Close | still in development; the architecture meeting exists |

## The instances

Eight instances can run at once, one terminal and one port each. The full list with the commands is section A of the cheat sheet. The ones the walk needs: instance 1 (port 8000, full demo), instance 2 (8001, branded static) and instance 3 (8002, pipeline static). Instance 4 (8003, pipeline simple), 5 (8004, web demo), 6 (8005, figshare branded), and the two cgMLST ones (8011, 8012) are for the details.

## What changed in the app this week that the demo shows

- A session is its own folder with its own copy of the template and of its data.
- Choosing a template that has example data asks "Replace it" or "Continue".
- A refused data file names the file and the reason, and nothing is imported unless every file passes.
- A changed template gives the notice with "Keep my copy" and "Start a new session on the new template".
- A pipeline deployment hands its data with a data file (`pipeline_data:`), and the user is not asked.
- A recipe names no data path; its example data is in `<id>.data.yaml`.
- Other main data starts a new session, after a question ("This starts a new session").
- Sessions made before this week cannot be opened.
