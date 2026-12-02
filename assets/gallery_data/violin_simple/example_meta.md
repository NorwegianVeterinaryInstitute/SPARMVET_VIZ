## Violin Plot

> 📊 Distribution · 🔢 1 Numeric, 1 Categorical · 📈 Simple · ⚙️ geom_violin · 🎯 distribution · 📏 medium+

### Suitability
Shows the shape of a distribution for each group as a mirrored, smoothed density: the width is where the values are dense. It is a density only; it does not show the median or the quartiles (add a boxplot for those, see violin_boxplot).

### Data Schema (Tier 1)
- `example_data.tsv` contains headers: id, amr_class, mic_value (100 isolates)

### Transformation Logic (Tier 2)
- None. Each violin is drawn from the 20 to 28 values of its class.

### Interpretations
- The tails are trimmed: each violin ends at the lowest and the highest real value of its group (`trim: true`), so the outline is never drawn past the data.
- Width = smoothed density (a gaussian kernel with a bandwidth chosen by a rule of thumb); the outline rests on 20 to 28 values, so small bumps may be noise.
- The colour repeats the x axis, so its legend is hidden.
- The y axis is a log2 scale: each step of the ticks is a doubling of the MIC, so equal distances mean equal fold changes. On a plain axis the large values would squash the shapes of the small ones.

### About the data
The data are invented for this example; no number here is a measurement. The MIC values are continuous here; real MIC values come in two-fold dilution steps.

### Inspiration & Resources
- [Inspired by R Graph Gallery](https://r-graph-gallery.com/violin.html)
