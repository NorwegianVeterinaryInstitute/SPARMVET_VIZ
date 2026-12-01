## Stacked Bar Chart

> 📊 Part-to-Whole · 🔢 1 Numeric, 2 Categorical · 📈 Intermediate · ⚙️ geom_col · 🎯 frequency · 📏 any

### Suitability
Show absolute counts broken down by a second category. Useful for seeing both the total of each primary category and how the sub-categories add up to it. Here: the recorded resistances of each species, split by antibiotic class.

### Data Schema (Tier 1)
- `species`: primary categorical axis
- `amr_class`: fill / stack grouping variable
- `count`: the number of recorded resistances for each (species, amr_class) combination

### Transformation Logic (Tier 2)
- One row for each (species, amr_class) combination. Count the rows of isolate-level data per group to make it.
- Ordering the species by total count makes the chart easier to read; this example keeps the order of the table.

### Interpretations
- Total bar height = the number of recorded resistances of that species. If one isolate can be resistant to several classes and is counted in each, this is more than the number of isolates.
- Each segment is the count of one class. Comparing segment sizes across bars is difficult; use proportion_bar to compare composition.

### About the data
The data are invented for this example; no number here is a measurement.

### Inspiration & Resources
- [R Graph Gallery — Stacked barplot](https://r-graph-gallery.com/stacked-barplot.html)
