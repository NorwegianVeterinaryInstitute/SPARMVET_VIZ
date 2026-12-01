## Frequency Polygon

> 📊 Distribution · 🔢 1 Numeric, 1 Categorical · 📈 Simple · ⚙️ geom_freqpoly · 🎯 frequency · 📏 individual points

### Suitability
A line-based alternative to the histogram. It joins the bin counts with lines instead of bars, which makes it easy to overlay several groups without the clutter of overlapping bars.

### Data Schema
| Column | Type | Description |
|--------|------|-------------|
| species | Categorical | Organism or group |
| mic_value | Numeric | MIC value (two-fold dilution steps) |
| log2_mic | Numeric | log2 of `mic_value`, already in the data file (one step is one dilution) |

### Interpretation
Peaks mark the most common values. The lines show counts, not densities: compare groups of equal size only (here 15 isolates each).
MIC values come in two-fold steps, so the data file holds the log2 of the MIC (`log2_mic`) and `binwidth: 1` makes one bin one dilution step. A bin width of 0.5 on the raw values, used before, gave spikes and empty bins.

### About the data
The data are invented for this example; no number here is a measurement. Made by `assets/scripts/gallery_synthetic_data.py` (the values are written in the script).

### R Graph Gallery
[Frequency Polygon](https://r-graph-gallery.com/frequency-polygon.html)
