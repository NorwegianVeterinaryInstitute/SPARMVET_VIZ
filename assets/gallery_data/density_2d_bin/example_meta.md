## 2D Bin Density

> 📊 Correlation · 🔢 2 Numeric · 📈 Intermediate · ⚙️ geom_bin_2d · 🎯 relationship · 📏 medium+

### Suitability
Counts the isolates in each rectangle of a grid laid over two numeric variables. The colour is the count. With hundreds of points it avoids the overplotting of a scatter plot; with a few dozen points, as here, a scatter plot with jitter is just as clear.

### Data Schema
| Column | Type | Description |
|--------|------|-------------|
| log_mic_drug_a | Numeric | log2 of the MIC for drug A (a whole number: one step is one two-fold dilution) |
| log_mic_drug_b | Numeric | log2 of the MIC for drug B |

### Interpretation
Each rectangle is one dilution step on each axis (bin edges halfway between whole numbers), so the rectangles fit the whole-number grid of the data. Light (yellow) rectangles hold more isolates (up to 4 here); dark rectangles hold one.
Rectangles along a diagonal show that isolates with a high MIC for one drug tend to have a high MIC for the other; this is an association, no coefficient is computed, and it does not say why.
There are 60 isolates in total: small for a 2D density.

### About the data
The data are invented for this example; no number here is a measurement.

### R Graph Gallery
[2D Density](https://r-graph-gallery.com/2d-density-chart.html)
