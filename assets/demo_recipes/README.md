# Demo recipes

`cgmlst_hamming.yaml`: the cgMLST demo recipe (hamming distances of pairs of isolates plus one line of additional
information). Built by agents from Eve's first thoughts and the checks on the real data; for Eve's review.

PROVISIONAL: this folder is deliberately NOT under `config/data_analysis_recipes/`, because the data paths in the recipe
point into `USER_DIRECTORY/demo_data/` (git-ignored, D-0882) and `app/tests/test_every_recipe_follows_the_spec.py` would fail
on a machine without that folder. To run it, point a deployment's `locations.data_analysis_recipes` at this folder.
The path of the small set is written in the recipe; for the large set only the two file names under `source.path` change.
