## Dumbbell Chart

> 📊 Comparison · 🔢 1 Numeric, 2 Categorical · 📈 Intermediate · ⚙️ geom_line · 🎯 change · 📏 any

### Suitability
Shows change between two states (e.g. two time points) for several categories. The dumbbell shape (line + two dots) emphasises the direction and size of the change for each group, and is more compact than two grouped bars.

### Data Schema
| Column | Type | Description |
|--------|------|-------------|
| species | Categorical | Organism (y-axis) |
| year_label | Categorical | The two time points, written as text ("2015 (first)", "2023 (last)") so that each gets its own colour |
| resistance_rate | Numeric | Resistant isolates (%) at each time point |

### Interpretation
The length of each dumbbell is the change between the two years, in percentage points. A longer line is a bigger change. No number of isolates and no interval is shown, so small changes may be chance.
`group=species` joins the two points of a species with a grey line. The species are in alphabetical order, not in order of change.

### About the data
The data are invented for this example; no number here is a measurement. The time point is written as text in the data file: as a bare number it drew a continuous colour scale, which is wrong for two time points. Made by `assets/scripts/gallery_synthetic_data.py` (the values are written in the script).

### R Graph Gallery
[Dumbbell Chart](https://r-graph-gallery.com/lollipop-plot.html)
