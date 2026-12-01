## Heatmap (Tile)

> 📊 Comparison · 🔢 1 Numeric, 2 Categorical · 📈 Simple · ⚙️ geom_tile · 🎯 relationship · 📏 any

### Suitability
Shows one value for each pair of two categories as a colour. Here each tile is the mean growth index of the isolates of one species and one antibiotic class; the number in the tile is how many isolates the mean rests on.

### Data Schema (Tier 1)
- `example_data.tsv` contains headers: species, amr_class, mean_growth_index, isolates. There is one row for each tile (16 rows). The growth index is in arbitrary units.

### Transformation Logic (Tier 2)
- The data file is already summarised: it holds the mean of the invented isolates of each species and class and the number of isolates behind it. A tile can show only one value: if you start from one row for each isolate, group by species and class and take the mean first (`polars_group_by`); otherwise several rows are drawn on top of each other in a tile and the last one wins, so the colour is one arbitrary isolate (the earlier version of this example did this).

### Interpretations
- Compare the colours of the tiles; a tile with a small number (few isolates) is less certain than one with a large number.
- A tile is a mean: it hides the spread of the isolates behind it.

### About the data
The data are invented for this example; no number here is a measurement. The data file holds 16 means with the number of isolates behind each; these are invented values, not computed from a larger file here. Made by `assets/scripts/gallery_synthetic_data.py` (the 16 means and counts are written in the script).

### Inspiration & Resources
- [Inspired by R Graph Gallery](https://r-graph-gallery.com/heatmap.html)
