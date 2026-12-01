## Jitter Strip Plot

> 📊 Comparison · 🔢 1 Numeric, 1 Categorical · 📈 Simple · ⚙️ geom_jitter · 🎯 distribution · 📏 individual points

### Suitability
Show individual data points across categories. Ideal for small to medium datasets, where you want to reveal the raw values rather than a summary; here 18 to 22 isolates per species. Pairs well with a boxplot overlay (see boxplot_simple).

### Data Schema (Tier 1)
- `id`: unique isolate identifier
- `species`: categorical grouping
- `resistance_pct`: numeric, one value for each isolate

### Transformation Logic (Tier 2)
- None: the plot draws the individual rows.
- With hundreds of points for each group the dots overlap; consider violin_simple or density_simple instead.

### Interpretations
- Dense clusters reveal the mode; isolated points reveal unusual values.
- The horizontal spread inside a species is random (`width: 0.2`); it carries no information and only stops the dots from overlapping.
- The colour repeats the x axis, so its legend is hidden.

### About the data
The data are invented for this example; no number here is a measurement.

### Inspiration & Resources
- [R Graph Gallery — Boxplot with individual data points (geom_jitter)](https://r-graph-gallery.com/89-box-and-scatter-plot-with-ggplot2.html)
