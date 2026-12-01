## Heatmap (Tile)

> 📊 Comparison · 🔢 1 Numeric, 2 Categorical · 📈 Intermediate · ⚙️ geom_tile · 🎯 relationship · 📏 any

### Suitability
Shows one value for each pair of two categories as a colour. Here each tile is the mean growth index of the isolates of one species and one antibiotic class; the number in the tile is how many isolates the mean rests on.

### Data Schema (Tier 1)
- `example_data.tsv` contains headers: id, species, amr_class, growth_index (one row for each isolate, 100 rows). The growth index is in arbitrary units.

### Transformation Logic (Tier 1)
- The recipe groups the rows by species and class and takes the mean (`polars_group_by`). A tile can show only one value; with one row for each isolate, six to thirteen rows were drawn on top of each other in a tile and the last one won, so the colour was one arbitrary isolate.

### Interpretations
- Compare the colours of the tiles; a pale or dark tile with a small number (few isolates) is less certain than one with a large number.
- A tile is a mean: it hides the spread of the isolates behind it.

### About the data
The data are invented for this example; no number here is a measurement.

### Inspiration & Resources
- [Inspired by R Graph Gallery](https://r-graph-gallery.com/heatmap.html)
