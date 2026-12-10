## Area Chart

> 📊 Evolution · 🔢 1 Year, 1 Numeric · 📈 Simple · ⚙️ geom_area · 🎯 trend · 📏 any

### Suitability
Shows a running total over time. A filled area fits a count that is added up year after year, here the resistant isolates recorded since 2018. A percentage or a rate is better drawn as a line (see line_simple), because the area under a rate means nothing.

### Data Schema (Tier 1)
- `year`: integer year
- `cumulative_resistant`: integer, the running total of resistant isolates recorded up to and including that year

### Transformation Logic (Tier 2)
- One row per time point. If you start from one row per isolate, count the isolates per year and add them up first.

### Interpretations
- Read the height of the top edge: it is the total so far. The filled area itself adds no information; it only draws the eye to the growth.
- A running total can only go up. Look at how steep it climbs, not at whether it climbs.
- Avoid stacked areas when the values are not parts of one whole; use line_grouped instead.

### About the data
The data are invented for this example; no number here is a measurement. The data file was regenerated to hold counts (cumulative), because the earlier version filled the area under a percentage. Made by `assets/scripts/gallery_synthetic_data.py` (the values are written in the script).

### Inspiration & Resources
- [R Graph Gallery — Area chart](https://r-graph-gallery.com/area-chart.html)
