## Faceted Violin

> 📊 Comparison · 🔢 1 Numeric, 2 Categorical (Faceted) · 📈 Intermediate · ⚙️ geom_violin · 🎯 distribution · 📏 medium+

### Suitability
Compares the distribution of a measurement between species, with one panel for each antibiotic class.

### Data Schema (Tier 1)
- `example_data.tsv` contains headers: id, species, mic_value, amr_class. There are 20 isolates in each violin (4 species x 4 classes, 320 rows).

### Transformation Logic (Tier 2)
- None. `facet_wrap` splits the table by antibiotic class; each panel draws one violin for each species.

### Interpretations
- The tails are trimmed: each violin ends at the lowest and the highest real value of its group (`trim: true`), so the outline is never drawn past the data.
- The violin width is a smoothed density; with 20 values the outline is still a rough guide. A violin on 2 to 5 values, as in the earlier file, is an artefact of the smoothing, so check the number of values in each panel before you facet.
- The colour repeats the x axis, so its legend is hidden.
- The y axis is a log2 scale: each step of the ticks is a doubling of the MIC, so equal distances mean equal fold changes. On a plain axis the large values would squash the shapes of the small ones.

### About the data
The data are invented for this example; no number here is a measurement. The data file was regenerated with 20 values in each violin; the earlier file held 2 to 12. Made by `assets/scripts/gallery_synthetic_data.py`, with a fixed seed (20261202).

### Inspiration & Resources
- [Inspired by R Graph Gallery](https://r-graph-gallery.com/violin.html)
