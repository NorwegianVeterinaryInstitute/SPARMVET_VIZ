## Step Chart

> 📊 Evolution · 🔢 1 Year, 1 Numeric, 1 Categorical · 📈 Simple · ⚙️ geom_step · 🎯 trend · 📏 any

### Suitability
Ideal for values that change abruptly at set moments and stay constant in between. Clinical breakpoints, regulatory thresholds and policy decisions change in steps; the step chart shows these jumps and does not draw a slope between two revisions.

### Data Schema
| Column | Type | Description |
|--------|------|-------------|
| drug_class | Categorical | Antibiotic class |
| year | Integer | Year of the revision |
| breakpoint_change | Numeric | The breakpoint value valid from that year (the value, not the change) |

### Interpretation
Horizontal segments are periods without change; vertical jumps are the moment and size of a revision. A downward step of a susceptible breakpoint is a stricter limit (fewer isolates called susceptible). `geom_step` keeps the value until the next revision; `geom_line` would draw a slope that never existed.
Lines can hide each other: Fluoroquinolones and Carbapenems have the same value in 2016 and 2019 here, so only one of the two is visible there.

### About the data
The data are invented for this example; no number here is a measurement. The values are made up to show a step chart; they are not the breakpoints published by EUCAST, and the table does not say for which organism a breakpoint is.

### R Graph Gallery
[Step Chart](https://r-graph-gallery.com/line-chart-several-groups-ggplot2.html)
