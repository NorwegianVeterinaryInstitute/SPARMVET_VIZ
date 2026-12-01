## ECDF Plot

> 📊 Distribution · 🔢 1 Numeric, 1 Categorical · 📈 Intermediate · ⚙️ stat_ecdf · 🎯 distribution · 📏 individual points

### Suitability
The empirical cumulative distribution function (ECDF) shows what fraction of the values are at or below any given threshold. Useful for comparing MIC distributions of several species without choosing bins.

### Data Schema
| Column | Type | Description |
|--------|------|-------------|
| species | Categorical | Organism or group |
| mic_value | Numeric | MIC value (two-fold dilution steps) |
| log2_mic | Numeric | log2 of `mic_value`, already in the data file (one step is one dilution) |

### Interpretation
Each step is the share of isolates at that value; MIC values repeat (ties), so a step can be tall. Read vertically at any log2 MIC: the proportion of isolates with a MIC at or below it. Curves further right = higher MICs.
To read the share susceptible you need the breakpoint of that drug and species, drawn as a line; compare curves of the same drug only.
There are 10 isolates per curve: the steps are coarse.

### About the data
The data are invented for this example; no number here is a measurement. Made by `assets/scripts/gallery_synthetic_data.py` (the values are written in the script).

### R Graph Gallery
[ECDF](https://r-graph-gallery.com/ecdf.html)
