## Proportion Bar Chart

> 📊 Part-to-Whole · 🔢 1 Numeric, 2 Categorical · 📈 Intermediate · ⚙️ geom_col · 🎯 proportion · 📏 any

### Suitability
Compare the composition across groups when the total counts differ and the share matters more than the absolute value. Here it shows how the recorded resistances of each species divide between antibiotic classes.

### Data Schema (Tier 1)
- `species`: primary categorical axis
- `amr_class`: fill grouping variable
- `count`: the number of recorded resistances of that species and class; `position_fill` turns the counts into shares of each bar

### Transformation Logic (Tier 2)
- Same data structure as stacked_bar. `position_fill` does the normalisation in the plot.
- All bars become equal height; the y axis shows 0 to 1.

### Interpretations
- Equal bar heights remove the total: only composition is visible, and the total behind each bar is not shown (see stacked_bar).
- A bar is the share of the recorded resistances of a species that fall in each class. It is not the share of isolates that are resistant to a class: one isolate can be resistant to several classes and be counted in each, and the table has no row for each isolate.

### About the data
The data are invented for this example; no number here is a measurement.

### Inspiration & Resources
- [R Graph Gallery — 100% stacked barplot](https://r-graph-gallery.com/stacked-barplot.html)
