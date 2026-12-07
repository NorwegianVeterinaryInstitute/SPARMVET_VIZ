## Density Plot

> 📊 Distribution · 🔢 1 Numeric · 📈 Simple · ⚙️ geom_density · 🎯 distribution · 📏 medium+

### Suitability
Shows the smooth distribution of a single numeric variable, for several groups drawn over each other.

### Data Schema (Tier 1)
- `example_data.tsv` contains headers: id, growth_index, species. The growth index is in arbitrary units.

### Transformation Logic (Tier 2)
- None. `geom_density` smooths the values of each species; the fills are transparent (`alpha` 0.4) so that no group hides another.

### Interpretations
- The area under each curve is 1, so the height shows where values are likely, not how many isolates there are: groups of different size look equally tall.
- The smoothing (a bandwidth chosen by a rule of thumb) can draw bumps that 20 to 30 values do not support, and the curve runs past the smallest and largest value.

### About the data
The data are invented for this example; no number here is a measurement.

### Inspiration & Resources
- [Inspired by R Graph Gallery](https://r-graph-gallery.com/density-plot.html)
