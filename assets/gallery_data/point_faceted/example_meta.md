## Faceted Scatter

> 📊 Evolution · 🔢 2 Numeric, 1 Categorical (Faceted) · 📈 Intermediate · ⚙️ geom_point · 🎯 trend · 📏 individual points

### Suitability
Compares the same measurement over time in several groups by giving each group a panel of its own. Use it when one colour scale would crowd a single panel.

### Data Schema (Tier 1)
- `example_data.tsv` contains headers: id, day, growth_index, species, amr_class. `day` is a number: the days since 1 January 2024 (the earlier file held the date as text, so each date was its own category). `amr_class` is not drawn.

### Transformation Logic (Tier 2)
- None. `facet_wrap` splits the table by species (four panels of about 25 dots each). An earlier version also split by antibiotic class: 16 panels of 2 to 11 dots, too few to read a pattern in.

### Interpretations
- Compare the pattern over time between panels; all panels share the same axes.
- Check how many dots a panel holds before you read a pattern in it.

### About the data
The data are invented for this example; no number here is a measurement. Made by `assets/scripts/gallery_synthetic_data.py`, with a fixed seed (20261203): 100 invented isolates; `day` is the number of days since 1 January 2024.

### Inspiration & Resources
- [Inspired by R Graph Gallery](https://r-graph-gallery.com/scatterplot.html)
