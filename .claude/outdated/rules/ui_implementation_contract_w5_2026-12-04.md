Replaced on 2026-12-04 by slice W5 (the recipe holds no data path; no fallback; identity by hash; D-0967 to D-0970, D-1000); live text: `.claude/rules/ui_implementation_contract.md` section 9. Archive, not a rule.

Old wording:

> 3. **The format of the file.** The file must have the format of the file the dataset is usually read from: `.tsv` for a tab-separated dataset, `.parquet` for a Parquet one. A comma-separated or Excel file is refused with a plain line that says why and what to do (convert it to a tab-separated file first). Converting a file for the user is NOT decided and is not built.

Old wording:

> two files assigned to one dataset, or to two tables that read the same data file, are both refused. When the file replaced is also the data file of other tables of the recipe (the demo recipe: `Summary` and `Summary_quality`), every one of those tables must read it too, or the file is refused with the table named.

Old wording:

> Only then does the view read the copies (the per-session mapping of the orchestrator, every table of the file: the assigned one and those that share its usual file).

Old wording:

> 5. **Nothing is written at the usual place (S5, D-0720, D-0746; built 2026-11-29).** The usual place of a dataset (`DataOrchestrator.file_place`: the recipe's `source.path`; with `data_lookup: by_dataset_id` (no shipped deployment since W6) the file the pipeline delivers in `raw_data`; for a recipe imported from a bundle the file in the folder of its import) only gives the format of the table and which tables share one file. The two refusals of before are lifted (D-0746): a deployment that finds its data by table name and a recipe imported from a bundle take an upload like any other recipe, since the pipeline's folder and the bundle's folder are never written. The view reads the copy through `locate_dataset_file`, the one function every reader of HOME asks (the tables, the keys, the export, the opening, the audit run, the trial, the data check of the chosen recipe); a copy that was deleted outside the app is told plainly where the table is read, never replaced by the recipe's file.

Old wording:

> In HOME such a template is read ONLY from the session: a table with no file in the session has none (its `source.path`, kept in the templates until W5, is never read in its place, D-0968) and waits, named "has no data file in this session yet" (D-0764).

Old wording:

> A pipeline deployment (one that names a pipeline data file, W6, below) and a recipe imported from a bundle are not offered example data (W5).

Old wording:

> In such a deployment HOME reads EVERY recipe only from the session (no `source.path`, no lookup by table name, D-0968) and never offers example data.

Old wording:

> A deployment that names a pipeline data file and `data_lookup: by_dataset_id` does not start. `testing/deployments/pipeline_test.yaml` uses it (`testing/data/by_dataset_id/pipeline_data.yaml`) instead of the lookup by table name.



## Section 12d, Restore, the last sentence of "The session's own data"

"The tables the session read at the recipe's place must be there unchanged."
