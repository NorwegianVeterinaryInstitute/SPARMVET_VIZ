# Demo recipes

`cgmlst_hamming.yaml`: the cgMLST demo recipe (hamming distances of pairs of isolates plus one line of additional
information). Built by agents from Eve's first thoughts and the checks on the real data; for Eve's review.

PROVISIONAL: this folder is deliberately NOT under `config/data_analysis_recipes/`, because the data paths in the recipe
point into `USER_DIRECTORY/demo_data/` (git-ignored, D-0882) and `app/tests/test_every_recipe_follows_the_spec.py` would fail
on a machine without that folder. To run it, point a deployment's `locations.data_analysis_recipes` at this folder.
The paths of the small set are listed in its example-data file `cgmlst_hamming.data.yaml` (W5: a recipe names no data file); for the large set only the two file names there change.

## Start the app on this recipe

Run from the repository root (needs `USER_DIRECTORY/demo_data/` on this machine; the deployments write the app's sessions and logs to `USER_DIRECTORY/`).

Branded, static look (VetInst CSS and logo, read-only HOME, recipe fixed):

    PYTHONPATH=. SPARMVET_DEPLOYMENT=assets/demo_recipes/deployments/cgmlst_branded_static.yaml ./.venv/bin/shiny run app/src/main.py --port 8011

Full app, default look (developer app features, recipe selector visible):

    PYTHONPATH=. SPARMVET_DEPLOYMENT=assets/demo_recipes/deployments/cgmlst_full_default.yaml ./.venv/bin/shiny run app/src/main.py --port 8012

The data is read from `USER_DIRECTORY/demo_data/converted/small/`. For the large set, change the two file names in `cgmlst_hamming.data.yaml`.
The branded one uses `demo-vetinst` (static: interactivity off, selector hidden) because it is the shipped static features file the VetInst demo already uses.

Moving a recipe (for example `cgmlst_hamming.yaml` into `testing/recipes/`) moves its example-data file `<id>.data.yaml` with it: without that file the recipe has no data.
