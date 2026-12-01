## Horizontal Bar Chart

> 📊 Ranking · 🔢 1 Numeric, 1 Categorical · 📈 Simple · ⚙️ geom_col · 🎯 ranking · 📏 any

### Suitability
Rank categories by a numeric value when category labels are long or numerous. The horizontal layout prevents label overlap and makes left-to-right reading natural.

### Data Schema (Tier 1)
- `amr_class`: categorical, the ranked items
- `mean_resistance`: numeric, the mean percentage of resistant isolates in that class (the value determining rank)

### Transformation Logic (Tier 2)
- None. A bar chart orders its categories alphabetically, and sorting the rows of the table does not change that. The order of the bars is written in the recipe: `scale_x_discrete` with `limits` lists the classes from the smallest to the largest value (`coord_flip` then puts the largest at the top). If you change the data, change this list too.

### Interpretations
- Longest bar = highest value, read from the top: the bars are in order of size.
- The bars show a mean with no number of isolates and no interval, so do not read small gaps as differences.
- Consider adding a threshold line (geom_vline) at a clinically relevant cut-off.

### About the data
The data are invented for this example; no number here is a measurement.

### Inspiration & Resources
- [R Graph Gallery — Horizontal barplot](https://r-graph-gallery.com/barplot.html)
