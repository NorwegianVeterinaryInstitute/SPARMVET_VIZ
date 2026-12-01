## Bar Chart

> 📊 Comparison · 🔢 1 Numeric, 1 Categorical · 📈 Simple · ⚙️ geom_bar · 🎯 frequency · 📏 any

### Suitability
Counts rows per category. Use it to compare how many isolates fall in each group.

### Data Schema (Tier 1)
- `example_data.tsv` contains headers: id, species, amr_class, value. Only `species` and `amr_class` are used; the column `value` is not mapped.

### Transformation Logic (Tier 2)
- None. `geom_bar` counts the rows of each species itself; the fill splits each bar by antibiotic class.

### Interpretations
- Bar height = the number of rows (isolates) of that species. The coloured parts are the counts of each antibiotic class, stacked.
- The bars are in alphabetical order of species, not in order of size.

### About the data
The data are invented for this example; no number here is a measurement.

### Inspiration & Resources
- [Inspired by R Graph Gallery](https://r-graph-gallery.com/barplot.html)
