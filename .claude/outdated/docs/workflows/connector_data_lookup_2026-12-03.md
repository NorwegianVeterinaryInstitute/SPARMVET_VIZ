Replaced on 2026-12-03 by slice W6 (the pipeline data handoff; D-0974, D-0976, D-1007, D-1022): no shipped deployment finds its data by table name any more; a pipeline names its data in `pipeline_data`; live text: `docs/workflows/connector.qmd` (section "pipeline_data"). Archive, not a rule.

# `data_lookup` — Deployment Field

**Optional field** (2026-05-02, ADR-048 §12; renamed from `prefer_discovery` by ADR-091):

```yaml
data_lookup: by_dataset_id    # data_analysis_recipe_paths (default, when absent) | by_dataset_id
```

With `by_dataset_id`, the orchestrator (`materialize_tier1`) strips the `source` block from each data analysis recipe schema entry before passing it to the ingestor. The ingestor then falls back to filename discovery in `raw_data_dir`, finding `*{schema_id}*.tsv` files.

This mirrors production connector behaviour: in Galaxy and IRIDA, pipeline output is delivered to `raw_data_dir` by the pipeline. The ingestor discovers files by schema ID name.

**`source.path` in data analysis recipes is a development shortcut only.** It provides a concrete example data path so developers can run the data analysis recipe locally. In production, `source.path` is never used — data is always discovered in `raw_data_dir`. The field is ignored when `data_lookup: by_dataset_id`.

**When to set `data_lookup: by_dataset_id`:**

| Deployment | Set? | Reason |
|---|---|---|
| `testing/deployments/pipeline_test.yaml` | Yes | Simulates production connector delivery for pipeline app features testing |
| Galaxy / IRIDA production deployments | Yes | Pipeline delivers data to `raw_data_dir` |
| `testing/deployments/local.yaml` (dev fallback) | No | Developers use `source.path` to point at arbitrary test data locations |
