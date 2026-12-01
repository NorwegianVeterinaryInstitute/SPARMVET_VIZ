## Boxplot

> 📊 Distribution · 🔢 1 Numeric, 1 Categorical · 📈 Simple · ⚙️ geom_boxplot · 🎯 distribution · 📏 medium+

### Suitability
Summarises the distribution of a number for each group: median, quartiles and unusual values.

### Data Schema (Tier 1)
- `example_data.tsv` contains headers: id, amr_class, mic_value, species. Only `amr_class` and `mic_value` are drawn.

### Transformation Logic (Tier 2)
- None. One box is drawn for each antibiotic class (20 to 30 isolates each).

### Interpretations
- Box = quartiles, line = median, whiskers reach 1.5 x IQR, points beyond them are unusual values, not errors.
- A boxplot hides the number of values and the shape; add the points (see jitter_strip) when the groups are small.
- The y axis is a log2 scale: each step of the ticks is a doubling of the MIC, so equal distances mean equal fold changes. On a plain axis the large values would squash the shapes of the small ones.

### About the data
The data are invented for this example; no number here is a measurement. The earlier picture also coloured the boxes by species, which split each class into small boxes; the colour was removed.

### Inspiration & Resources
- [Inspired by R Graph Gallery](https://r-graph-gallery.com/boxplot.html)
