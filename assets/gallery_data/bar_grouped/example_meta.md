## Grouped Bar Chart

> 📊 Comparison · 🔢 1 Numeric, 2 Categorical · 📈 Intermediate · ⚙️ geom_col · 🎯 comparison · 📏 any

### Suitability
Compares a numeric value across combinations of two categorical variables. Best when you want to compare both between categories on the x-axis AND between sub-groups (fill) within each category.

### Data Schema
| Column | Type | Description |
|--------|------|-------------|
| species | Categorical | Organism (x-axis) |
| drug_class | Categorical | Antibiotic class (fill/groups) |
| resistance_rate | Numeric | Resistant isolates (%) |

### Interpretation
Each cluster of bars represents one species. Within each cluster, bars show resistance to each antibiotic class. Useful for spotting which species and antibiotic class combinations have the highest resistance and comparing resistance profiles across organisms.
Each bar is one value; no number of isolates (n) and no interval is shown, so compare only large gaps. The bars follow the order of the classes in the table, not their size.

### About the data
The data are invented for this example; no number here is a measurement. In particular, E. faecalis is shown with 0 % resistance to cephalosporins; do not read it as a biological fact.

### R Graph Gallery
[Grouped Bar Chart](https://r-graph-gallery.com/48-grouped-barplot-with-ggplot2.html)
