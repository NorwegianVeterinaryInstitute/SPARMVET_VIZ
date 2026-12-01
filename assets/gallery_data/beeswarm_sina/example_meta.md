## Beeswarm / Sina Plot

> 📊 Distribution · 🔢 1 Numeric, 1 Categorical · 📈 Intermediate · ⚙️ geom_sina · 🎯 distribution · 📏 individual points

### Suitability
Shows individual data points distributed within a category using a jittered-violin hybrid. Better than a boxplot alone when the sample size is small to medium and individual values matter.

### Data Schema
| Column | Type | Description |
|--------|------|-------------|
| species | Categorical | Organism or group |
| mic_value | Numeric | MIC (minimum inhibitory concentration: the lowest concentration of an antibiotic that stops visible growth in a lab test) |

### Interpretation
Each dot is one observation. The horizontal position inside a species is random within the outline of the density (it is not a measurement); the width follows the density, so denser regions widen. The vertical position is the measured value.
MIC values come in two-fold dilution steps, so the dots form rows (ties) and the axis is drawn on a log2 scale, where each step has the same distance.
There are 20 to 30 dots per species; compare shapes only roughly.

### About the data
The data are invented for this example; no number here is a measurement.

### R Graph Gallery
[Beeswarm / Violin](https://r-graph-gallery.com/violin_and_boxplot_ggplot2.html)
