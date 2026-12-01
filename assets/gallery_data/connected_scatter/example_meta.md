## Connected Scatter Plot

> 📊 Correlation · 🔢 2 Numeric · 📈 Intermediate · ⚙️ geom_path · 🎯 trend · 📏 any

### Suitability
Joins scatter points with a line, one point after the other. Shows how two numbers move together over time, for each group.

### Data Schema
| Column | Type | Description |
|--------|------|-------------|
| drug_class | Categorical | Antibiotic class |
| year | Integer | Year; labels each point |
| resistance_rate | Numeric | Resistant isolates (%) |
| consumption_ddd | Numeric | Consumption in DDD (defined daily doses) per 1000 inhabitants per day |

### Transformation Logic (Tier 2)
- None, but the order of the rows matters: `geom_path` joins the points in the order of the rows of the table, not in the order of a column. The data file lists each class in year order; if you start from unsorted data, sort it by year first, or the path will be tangled.

### Interpretation
Each path follows one antibiotic class through time; the label next to each point is its year, so the direction can be read. Moving right = more resistance, moving up = more consumption.
Two series that both rise over time move together without one causing the other; the plot shows co-movement, not cause.

### About the data
The data are invented for this example; no number here is a measurement.

### R Graph Gallery
[Connected Scatter](https://r-graph-gallery.com/connected-scatterplot.html)
