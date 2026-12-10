## Line Chart (Simple)

> 📊 Evolution · 🔢 1 Year, 1 Numeric · 📈 Simple · ⚙️ geom_line · 🎯 trend · 📏 any

### Suitability
Use it when one number is measured over time and you want to show the trend. Ideal for yearly resistance rates and other values already summarised to one number for each time point.

### Data Schema (Tier 1)
- `year`: integer year (or any ordinal time axis)
- `mean_resistance`: numeric, the percentage of resistant isolates in that year
- `n_isolates`: integer, the isolates behind each point (56 to 116 here); it is in the table for reference and is not drawn

### Transformation Logic (Tier 2)
- The data should be pre-aggregated (one row for each time point).
- If you start from isolate-level data, count and average in a step of the recipe before the plot.

### Interpretations
- A rising line shows that the share of resistant isolates rose from year to year: a surveillance signal.
- A line does not show why it moves: a change after an intervention may have other causes, and there is no control or interval here. Each point rests on a different number of isolates (see `n_isolates`), which the line does not show.

### About the data
The data are invented for this example; no number here is a measurement.

### Inspiration & Resources
- [R Graph Gallery — Line chart](https://r-graph-gallery.com/line-plot.html)
