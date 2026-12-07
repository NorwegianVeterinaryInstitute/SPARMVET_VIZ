## Correlation Matrix (Heatmap)

> 📊 Correlation · 🔢 3 Numeric (Matrix) · 📈 Advanced · ⚙️ geom_tile · 🎯 relationship · 📏 any

### Suitability
Shows how strongly pairs of variables move together. Each tile is one pair of drugs; the colour and the number are the correlation coefficient.

### Data Schema (Tier 1)
- **Format:** long format: the matrix is written as one row for each pair of variables, with 3 columns: `var1`, `var2` and the numeric `correlation`.
- **Headers:** id, var1, var2, correlation
- A correlation matrix is symmetric (the value for A,B equals the one for B,A) and has 1 on the diagonal (each drug with itself). The table of this example holds all 16 pairs and obeys both rules.

### Transformation Logic (Tier 2)
- None. The tile colour is the supplied value; nothing is computed in the plot. If you start from isolate-level data, compute the coefficients first (for example Pearson's r, with the number of isolates written next to the figure).

### Interpretations
- The colour scale runs from -1 (blue) through 0 (white) to +1 (red). The number in the tile is the coefficient, not a measure of significance.
- A strong coefficient between two drugs is an association, not a cause, and it says nothing about the mechanism.

### About the data
The data are invented for this example; no number here is a measurement. The matrix was computed from 200 invented isolates and rounded to two decimals; the earlier file was not a valid correlation matrix (diagonal not 1, not symmetric) and was replaced. Made by `assets/scripts/gallery_synthetic_data.py`, with a fixed seed (20261201): 200 invented isolates with four MIC variables are drawn and their correlation matrix is computed.

### Inspiration & Resources
- [Inspired by R Graph Gallery](https://r-graph-gallery.com/199-correlation-matrix-with-ggally.html)
