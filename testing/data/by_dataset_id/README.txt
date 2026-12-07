Purpose
-------
This directory simulates the output of one pipeline run, used to test a pipeline
deployment (testing/deployments/pipeline_test.yaml). Since slice W6 (2026-12-03;
D-0974, D-0976, D-1007) the pipeline hands its data to the app with ONE file,
pipeline_data.yaml (the form of a template's example-data file: recipe_id and, per
table, the file). The deployment names it in its setting pipeline_data; the
environment variable SPARMVET_PIPELINE_DATA overrides it for one run. HOME copies
every listed file into a session with no question, all or none. Before W6 the app
found these files by their name (data_lookup: by_dataset_id); no shipped deployment
does that any more.

The files keep their clean names (table id + .tsv); the names no longer matter to the
app, only the paths that pipeline_data.yaml lists. The 1_test_data_ST22_dummy directory
keeps the original timestamped files (same bytes) for the template's example data.

Naming convention
-----------------
Files are named after their table id (+ .tsv); pipeline_data.yaml lists each of them:

  Summary.tsv              ← schema: Summary
  Summary_quality.tsv      ← schema: Summary_quality (copy of Summary.tsv)
  Quality_metrics.tsv      ← schema: Quality_metrics
  FastP.tsv                ← schema: FastP
  Quast.tsv                ← schema: Quast
  Bracken.tsv              ← schema: Bracken
  ResFinder.tsv            ← schema: ResFinder
  MLST.tsv                 ← schema: MLST
  metadata_schema.tsv      ← schema: metadata_schema
  QA_year_types.tsv        ← schema: QA_year_types (copy of metadata_schema.tsv: a table of the recipe made from the metadata file, D-0610)
  QA_aggregated_no_key.tsv ← schema: QA_aggregated_no_key (copy of metadata_schema.tsv, same reason)
  PlasmidFinder.tsv        ← schema: PlasmidFinder (the plasmid tables of the demo recipe, 2026-11-29)
  AMR_phenotype_reference.tsv ← the additional table AMR_phenotype_reference: a copy of config/references/amr_phenotypes/test_amr_categories_phenotype.tsv (the drug-category reference of the multi-resistance count)

  VirulenceFinder.tsv, APEC_STEC_virulence_genes.tsv ← the virulence tables of the demo recipe

Launch commands (see EVE_WORK/notes/cheatsheat.md)
---------------------------------------------------
Used with pipeline_test.yaml (pipeline_data: testing/data/by_dataset_id/pipeline_data.yaml):

  pipeline-static app features:
    SPARMVET_DEPLOYMENT=$ROOT/testing/deployments/pipeline_test.yaml \
    SPARMVET_APP_FEATURES=$ROOT/config/app_features/pipeline-static.yaml \
      $ROOT/.venv/bin/python -m shiny run $ROOT/app/src/main.py --port 8001

  pipeline-exploration-simple app features:
    SPARMVET_DEPLOYMENT=$ROOT/testing/deployments/pipeline_test.yaml \
    SPARMVET_APP_FEATURES=$ROOT/config/app_features/pipeline-exploration-simple.yaml \
      $ROOT/.venv/bin/python -m shiny run $ROOT/app/src/main.py --port 8001

Origin
------
Made from 1_test_data_ST22_dummy (same data, files named by table id).
Original generation scripts are documented in 1_test_data_ST22_dummy/README.txt.
