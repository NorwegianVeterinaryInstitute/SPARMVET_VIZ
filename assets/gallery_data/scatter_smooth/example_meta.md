## Scatter Plot with Smoother

> 📊 Correlation · 🔢 2 Numeric, 1 Categorical · 📈 Simple · ⚙️ geom_point · 🎯 relationship · 📏 individual points

### Suitability
Adds a straight line (a linear model fitted by least squares) with its 95% confidence band to a scatter plot. Shows the direction of the trend and the uncertainty of the line for each group. Only the linear fit is drawn here; a LOESS smoother is another option of `geom_smooth`.

### Data Schema
| Column | Type | Description |
|--------|------|-------------|
| species | Categorical | Organism or group |
| year | Numeric (integer) | Year of observation |
| resistance_rate | Numeric | Resistant isolates (%) |

### Interpretation
An upward slope means the percentage rose over the years. The shaded band is the 95% confidence interval of the line (the mean trend), not the range in which a new observation would fall.
There are 9 points for each species, and yearly values of one series are not independent, so the band is too narrow: do not extend the line beyond the years shown (a straight line through a percentage can pass 100). Comparing slopes across species needs a test of the difference between slopes; the picture alone does not give one.

### About the data
The data are invented for this example; no number here is a measurement.

### R Graph Gallery
[Scatter with Smoother](https://r-graph-gallery.com/50-51-52-scatter-plot-with-ggplot2.html)
