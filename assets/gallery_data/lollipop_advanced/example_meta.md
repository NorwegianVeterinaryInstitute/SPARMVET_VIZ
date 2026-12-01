## Lollipop Chart

> 📊 Ranking · 🔢 1 Numeric, 1 Categorical · 📈 Intermediate · ⚙️ geom_pointrange · 🎯 ranking · 📏 any

### Suitability
A cleaner alternative to a bar chart, especially for many categories. It puts the weight on the dot, which sits at the value, and uses a thin line to show the distance from zero.

### Data Schema (Tier 1)
- **Format:** assumes the data are already summarised (one value for each species).
- **Headers:** id, species, avg_growth, y_zero. `y_zero` is a helper column that holds 0 for every row: it is where each line starts.

### Transformation Logic (Tier 2)
- None. The order of the species is written in the recipe: `scale_x_discrete` with `limits` lists them from the smallest to the largest average; sorting the rows alone does not order the axis. If you change the data, change this list too.
- `geom_pointrange` draws the dot at `avg_growth` and the line from `y_zero` to `avg_growth`; `coord_flip` lays it on its side. (An earlier version drew the dots at 0, on the wrong end of the line.)

### Interpretations
- The dot is the value. The species are in order of size, the largest at the top.
- Each value is an average with no number of isolates and no interval: small differences may be chance.

### About the data
The data are invented for this example; no number here is a measurement.

### Inspiration & Resources
- [Inspired by R Graph Gallery](https://r-graph-gallery.com/lollipop-plot.html)
