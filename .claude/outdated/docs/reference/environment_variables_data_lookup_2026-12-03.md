Replaced on 2026-12-03 by slice W6 (the pipeline data handoff; D-0974, D-0976, D-1007, D-1022); live text: `docs/reference/environment_variables.qmd` (`SPARMVET_PIPELINE_DATA`, `pipeline_data`, `data_lookup`). Archive, not a rule.

### `data_lookup`

```yaml
data_lookup: by_dataset_id    # data_analysis_recipe_paths (default, when absent) | by_dataset_id
```

With `by_dataset_id`, the orchestrator strips `source` blocks from data analysis recipe schema entries before ingest. The ingestor discovers data files in `raw_data_dir` by schema ID name (`*{schema_id}*.tsv`) instead of reading an explicit path.

Use this on any deployment that simulates or implements production connector delivery (pipeline delivers data to `raw_data_dir`). Do NOT set on the local dev fallback deployment — developers rely on `source.path` to run data analysis recipes against arbitrary test data.

The `source.path` field in data analysis recipe schema entries is a development shortcut only. It is never used when `data_lookup: by_dataset_id`, and is never used in production (Galaxy, IRIDA) with that setting.

See `docs/workflows/connector.qmd` for the full connector lifecycle and per-deployment guidance.
