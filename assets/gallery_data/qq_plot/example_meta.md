## Q-Q Plot (Quantile-Quantile)

> 📊 Distribution · 🔢 1 Numeric, 1 Categorical · 📈 Advanced · ⚙️ geom_qq · 🎯 normality · 📏 individual points

### Suitability
A visual check of how close a distribution is to the normal distribution. Points near the reference line mean the values look roughly normal. It is a picture to look at, not a statistical test.

### Data Schema
| Column | Type | Description |
|--------|------|-------------|
| species | Categorical | Organism or group |
| mic_value | Numeric | Raw MIC value |
| log_mic | Numeric | log2(mic_value), already in the data file |

### Interpretation
If the points follow the line, the values look roughly normal. A one-sided bow (convex or concave arc) suggests skewness; points that leave the line at both ends in an S shape suggest light or heavy tails. MIC values are usually log-transformed before this check.
With 15 values per species a straight line does not prove normality. MIC values come in two-fold steps, so many values are tied and the points stack in rows. Normality matters for the residuals of a model more than for the raw groups: check the residuals of your model.

### About the data
The data are invented for this example; no number here is a measurement.

### R Graph Gallery
[QQ Plot](https://r-graph-gallery.com/qqplot-with-r-and-ggplot2.html)
