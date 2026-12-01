## Bubble Chart

> 📊 Correlation · 🔢 2 Numeric, 1 Categorical · 📈 Intermediate · ⚙️ geom_point · 🎯 relationship · 📏 any

### Suitability
Encode three numeric variables at once: position (x, y) and size of the bubble. Use it to show two continuous axes and a third quantity (here the fraction of resistant isolates) for a few groups.

### Data Schema (Tier 1)
- `species`: categorical, the colour of the bubble
- `sample_size`: numeric, x axis, the number of isolates tested (collection effort)
- `mean_resistance`: numeric, y axis, percentage of resistant isolates
- `pct_resistant`: numeric, bubble size; it is a fraction between 0 and 1, not a percentage

### Transformation Logic (Tier 2)
- One row per group (here, per species). Requires pre-aggregation from isolate-level data.
- `scale_size(range=[4, 20])` controls bubble area; adjust to prevent overlap.

### Interpretations
- There are only five points: no correlation between the two axes can be claimed from them. The x axis is how many isolates were tested, a property of the sampling, not of the bacteria.
- Bubble overlap is common: use alpha < 1 and consider log-scaling the x axis for wide ranges.

### About the data
The data are invented for this example; no number here is a measurement.

### Inspiration & Resources
- [R Graph Gallery — Bubble chart](https://r-graph-gallery.com/bubble-chart.html)
