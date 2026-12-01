## Stacked Area Chart

> 📊 Evolution · 🔢 1 Year, 1 Numeric, 1 Categorical · 📈 Intermediate · ⚙️ geom_area · 🎯 trend · 📏 medium+

### Suitability
Shows how the total and the composition of a count change over time. Useful for surveillance data where the overall trend and the contribution of each species both matter.

### Data Schema
| Column | Type | Description |
|--------|------|-------------|
| species | Categorical | Organism contributing to the count |
| year | Integer | Time point |
| count | Integer | Number of isolates of that species in that year |

### Interpretation
The top edge is the total of the species shown. The height of each coloured band is that species' count in that year. A growing total with bands of constant height ratio = a uniform increase; changing ratios = a shift of composition.
These are absolute counts: shares are hard to read in a stacked area (use proportion_bar for shares). Only the lowest band starts at zero, so it is the easiest to compare; the upper bands sit on top of the ones below.

### About the data
The data are invented for this example; no number here is a measurement.

### R Graph Gallery
[Stacked Area](https://r-graph-gallery.com/stacked-area-graph.html)
