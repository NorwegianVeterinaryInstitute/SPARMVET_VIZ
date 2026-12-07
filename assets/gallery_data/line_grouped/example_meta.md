## Line Chart (Grouped)

> 📊 Evolution · 🔢 1 Year, 1 Numeric, 1 Categorical · 📈 Intermediate · ⚙️ geom_line · 🎯 trend · 📏 medium+

### Suitability
Compare resistance trends of several organisms or drug classes at the same time. Shows diverging or converging trajectories that one overall line would hide.

### Data Schema (Tier 1)
- `year`: integer year
- `species`: categorical, the grouping variable (one line for each value)
- `mean_resistance`: numeric, the percentage of resistant isolates for each species and year

### Transformation Logic (Tier 2)
- Requires one row for each (year, species) combination: group and aggregate if you start from isolate-level data.

### Interpretations
- Lines that rise together may suggest a common influence, such as broad antibiotic use; they do not show it.
- A species-specific jump may suggest local spread or selection, but a yearly value rests on few isolates and may be chance. The table holds no number of isolates and no interval, so no conclusion can be drawn from one year.

### About the data
The data are invented for this example; no number here is a measurement.

### Inspiration & Resources
- [R Graph Gallery — Line chart with multiple groups](https://r-graph-gallery.com/line-plot.html)
