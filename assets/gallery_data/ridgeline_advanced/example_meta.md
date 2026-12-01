## Density in Stacked Panels

> 📊 Distribution · 🔢 1 Numeric, 1 Categorical · 📈 Advanced · ⚙️ geom_density · 🎯 distribution · 📏 medium+

### Suitability
Draws one density curve for each group in its own panel, stacked vertically, so that the shapes can be compared side by side. The panels do not overlap: a true ridgeline plot draws overlapping curves in one panel, and this example does not do that.

### Credits
Inspired by the R Graph Gallery (r-graph-gallery.com)

### Data Schema (Tier 1)
- **Format:** long format: each observation is a row in the `growth_index` column, with a `species` label.
- **Headers:** id, growth_index, species. The growth index is in arbitrary units.

### Transformation Logic (Tier 2)
- None. `facet_grid` puts each species in its own row; `scales: free_y` gives each row its own height scale.

### Interpretations
- The area under each curve is 1. Because each row has its own height scale (`free_y`), compare the shapes and the positions of the peaks, not the heights.
- With 45 to 56 values per species the smoothing is reasonable; the curve runs a little past the smallest and largest value.
- The colour repeats the species label of the row, so its legend is hidden.

### About the data
The data are invented for this example; no number here is a measurement.

### Inspiration & Resources
- [Inspired by R Graph Gallery](https://r-graph-gallery.com/ridgeline-plot.html)
