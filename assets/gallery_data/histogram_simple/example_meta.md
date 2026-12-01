## Histogram

> 📊 Distribution · 🔢 1 Numeric · 📈 Simple · ⚙️ geom_histogram · 🎯 frequency · 📏 medium+

### Suitability
Shows how often values fall in each range (bin) of one numeric variable.

### Data Schema (Tier 1)
- `example_data.tsv` contains headers: id, mic_value, amr_class. Only `mic_value` is drawn (100 isolates).

### Transformation Logic (Tier 2)
- None. `geom_histogram` counts the values in 12 equal bins.

### Interpretations
- The shape depends on the number of bins (here 12): try other numbers before you trust a bump. With 30 bins, as used before, the 100 values were only about 3 in each bin.
- A stacked fill by class hides the shape of each class (no common baseline), so the plot has none; draw one histogram for each class (facets) to compare them.

### About the data
The data are invented for this example; no number here is a measurement. The MIC values are continuous here; real MIC values come in two-fold dilution steps.

### Inspiration & Resources
- [Inspired by R Graph Gallery](https://r-graph-gallery.com/histogram.html)
