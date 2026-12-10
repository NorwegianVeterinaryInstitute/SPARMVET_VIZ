## Violin + Boxplot Overlay

> 📊 Distribution · 🔢 1 Numeric, 1 Categorical · 📈 Intermediate · ⚙️ geom_violin · 🎯 distribution · 📏 individual points

### Suitability
Combines the smoothed density outline of a violin with the quartile summary of a boxplot: the outline shows where the values are dense, the box shows the median and the quartiles.

### Data Schema
| Column | Type | Description |
|--------|------|-------------|
| species | Categorical | Organism or group |
| mic_value | Numeric | MIC value (two-fold dilution steps) |

### Interpretation
The violin width is the smoothed density at each value. The inner boxplot shows the median (middle line), the quartiles (box) and the whiskers (1.5 x IQR).
There are only 10 values for each species. With so few the outline is a smoothing guess (each violin is trimmed: it ends at the smallest and the largest real value of its species, `trim: true`, so the tails are not drawn past the data), and a bimodal shape cannot be seen reliably; draw the points on top, or use a jitter plot, when a group has fewer than about 30 values.
The y axis is a log2 scale: each step of the ticks is a doubling of the MIC, so equal distances mean equal fold changes.

### About the data
The data are invented for this example; no number here is a measurement.

### R Graph Gallery
[Violin + Boxplot](https://r-graph-gallery.com/violin_and_boxplot_ggplot2.html)
