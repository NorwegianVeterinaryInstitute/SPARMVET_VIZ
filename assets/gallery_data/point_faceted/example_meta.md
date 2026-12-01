## Faceted Scatter

> 📊 Evolution · 🔢 1 Year, 1 Numeric, 1 Categorical · 📈 Intermediate · ⚙️ geom_point · 🎯 trend · 📏 individual points

### Suitability
Compares the same measurement over time in several groups by giving each group a panel of its own. Use it when one colour scale would crowd a single panel.

### Data Schema (Tier 1)
- `example_data.tsv` contains headers: id, date, growth_index, species, amr_class. The column `date` is read as a date; `amr_class` is not drawn.

### Transformation Logic (Tier 2)
- None. `facet_wrap` splits the table by species (four panels of about 25 dots each). An earlier version also split by antibiotic class: 16 panels of 2 to 11 dots, too few to read a pattern in.

### Interpretations
- Compare the pattern over time between panels; all panels share the same axes.
- Check how many dots a panel holds before you read a pattern in it.

### About the data
The data are invented for this example; no number here is a measurement. Made by `assets/scripts/gallery_synthetic_data.py`, with a fixed seed (20261203): 100 invented isolates; `date` is a day from 1 January 2024 on.

### Inspiration & Resources
- [Inspired by R Graph Gallery](https://r-graph-gallery.com/scatterplot.html)
