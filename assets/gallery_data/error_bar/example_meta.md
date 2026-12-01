## Error Bar / Point Range

> 📊 Comparison · 🔢 1 Numeric, 1 Categorical · 📈 Intermediate · ⚙️ geom_pointrange · 🎯 uncertainty · 📏 any

### Suitability
Shows estimated means with their uncertainty. Ideal for summarised data where the individual values are not available: it shows both the central estimate and its precision.

### Data Schema
| Column | Type | Description |
|--------|------|-------------|
| species | Categorical | Organism group |
| mean_mic | Numeric | Mean log2 MIC (the mean of a log2 value is the log of the geometric mean) |
| ci_low | Numeric | Lower bound of the 95% confidence interval of the mean |
| ci_high | Numeric | Upper bound of the 95% confidence interval of the mean |

### Interpretation
The bar is the confidence interval of the mean, not the spread of the individual isolates. A longer bar = a less certain mean (fewer isolates or more variation).
Two intervals that overlap can still belong to means that differ, so do not use overlap as a test; two intervals that do not overlap are a rough sign of a difference (Cumming and Finch 2005, doi:10.1037/0003-066X.60.2.170).
The table holds the summary only: the number of isolates behind each interval is not shown.

### About the data
The data are invented for this example; no number here is a measurement.

### R Graph Gallery
[Error Bar](https://r-graph-gallery.com/4-barplot-with-error-bar.html)
