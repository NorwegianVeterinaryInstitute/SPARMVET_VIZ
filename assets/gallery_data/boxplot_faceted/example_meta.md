## Faceted Boxplot

> 📊 Comparison · 🔢 1 Numeric, 2 Categorical (Faceted) · 📈 Intermediate · ⚙️ geom_boxplot · 🎯 distribution · 📏 medium+

### Suitability
Compares the distribution of a number between antibiotic classes, with one panel for each species.

### Data Schema (Tier 1)
- `example_data.tsv` contains headers: id, amr_class, mic_value, species. There are 20 isolates in each box (4 species x 4 classes, 320 rows).

### Transformation Logic (Tier 2)
- None. `facet_wrap` splits the table by species; each panel draws one box for each antibiotic class.

### Interpretations
- Box = quartiles, line = median, points beyond the whiskers (1.5 x IQR) are unusual values, not errors.
- A box rests on its 20 values; with fewer than about 5 the box would say nothing, so check the number of rows in each panel before you facet.
- The colour repeats the x axis, so its legend is hidden.
- The y axis is a log2 scale: each step of the ticks is a doubling of the MIC, so equal distances mean equal fold changes. On a plain axis the large values would squash the shapes of the small ones.

### About the data
The data are invented for this example; no number here is a measurement. The data file was regenerated with 20 values in each box; the earlier file held 2 to 11 values in each box, too few for a boxplot. Made by `assets/scripts/gallery_synthetic_data.py`, with a fixed seed (20261201).

### Inspiration & Resources
- [Inspired by R Graph Gallery](https://r-graph-gallery.com/boxplot.html)
