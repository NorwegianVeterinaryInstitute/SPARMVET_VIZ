# cgMLST recipe plan (demo)

This page holds the recipe plan for the demo. It was moved here from the draft
`FOR_EVE/202611_demo_requirement.md` (her draft lines 81 to 119, "Goals and material" to the
Hamming plot). The draft is kept as written.

---

## Eve's plan

Verbatim from her draft (lines 81 to 119).

- [ ] Goals and material:  create a cgMLST results recipe [This part will be moved in cgMLST_recipe_description - to keep overview of the demo clearer]
  - data: one table: hamming distances + "metadata file"
    - rename : "metadata file" it is not a real metadata file but supplementary information that should be added - repeateadly  : 3 columns to the data in T1 (we have no real metadata yet for this recipe)
    - We have 2 datasets - same structure - different number of rows. We will build the recipe using the small dataset and verify it works for both datasets. **Showing how a same recipe can be reused for different datasets is part of the demo**
  - [ ] Steps (for each data sets): convertion data set - format : LAB script (current script needs to be updated to support those kind of conversions)
    - input files : 
      - <*.metadata.txt> -> text file needs to be transformed to tabular format with tsv extension. rows contain <columns: content> - the Species : must become part of the file name (also in next file - with "_" in the name for the space) - filename in tabular format: <date>_<species>_additional_information.tsv> table : "Additional information" 
      - <*.cgmlst_hamming_dist*.tabulear> -> Table "Hamming distance" -> current format : tsv BUT with .tabular extension  -> reformat to <date>_<species>_hamming_distance.tsv> -> this will be "Hamming distance table" under data schema in the recipe. species is
    - steps: 
      - T1 : Table : "Hamming distances"
        - input : All Columns - display on table/plots in ui "_" becomes space (more redeable) - text remains step all numbers are integer types (straightforward)
        - on import table: if empty row: delete - means extra line
        - missing data : I do not think they are but no id is missing, and 0 means 0 -  
        - combine Hamming distance table to "Additional information" so that the 2 tables have complete information on all rows
         
      - T2 (a) : table T1 must be reformated, Table: Typing QC
        - remove columns indicative compared pair : hamming, compared_alleles_pair, typed_alleles_pair, missing_alleles_pair
        - Then for corresponding rows - we transform so the rows of 2 columns are concatenated under one column
          - Isolate1 and Isolate2 -> must be merged under -> Isolate -> [Isolate is now ID ]
          - typed_alleles_isolate1 typed_alleles_isolate2 -> Typed alleles Isolate   
          - missing_alleles_isolate1, missing_alleles_isolate2 -> Missing alleles Isolate
        - then filter so only unique Isolate are reported 
        - then crosss join; Schema Size : Typed alleles Isolate + Missing alleles Isolate (should be the same for all isolates - Pairs isolate to the additional table)
      - T3a
        - Create categories for countig rows where we say to which category an Isolate has missing alleles - Categories an Isolate belong (of Missing Alleles Isolate) are:  0-10, 11-20, 21-30, 31+
        - Compute scheme size (missing + typed) per isolate -> should all be the same (to verify)
        - Compute % of missing alleles (missing / scheme size)
      - Plot a1 (from T3a) : plot category QC - plot title: "Count of missing alleles per Isolates" 
        - y -> Missing alleles Isolate x -> count of missing values by categories 0
      - Question: Assuming we would want to use T3a or T2a to find out eg which Isolates to remove and have efficient plotting we could either - T3a aggregate and keep only the counts table and filter manually in T2a by Missing Alleles Isolate for those eg. > 30 then the table will show of Isolates that are bad and need to remove from analysis - Or We could keep T3a steps and filter by 31+ category to have same list of ids from T3a. 
        - Plot a2 (from T3a) : plot category QC - plot title: "% of alleles typed per Isolate (relative to scheme size)" 
          - question: could we eventually add at plot a1 if we are using facet?
      
      - T2b : Table: 
        - create "pair ID" column : concatenation of columns sorted (ID1+ID2) so that the concatenation is alphabetically sorted
        - unique "pair ID" : ensuring that "pair ID" is unique
      - Plot (from T2b) : Title : Haming distances" - scatterplot  
        - y -> hamming x distance per pair  x -> missing_alleles_pair. size : proportional to count of pairs. Alpha transparency 0.3 so we can see where density 

---

## Review notes

Sources: the scientist review (`tmpAI/panel/demo_plan/scientist.md`), the statistician
review (`statistician.md`) and the architect review (`architect.md`), all of 2026-11-30.
Every point below is a **suggestion** or an **OPEN** question. None is decided. Eve decides.
The step numbers follow her plan above.

### A. Stacking Isolate1 and Isolate2 (T2 (a), "Then for corresponding rows")

- **Problem:** no action in the registered list concatenates or stacks two columns into one
  (68 registered actions, `.claude/rules/rules_agent_role_bioscientist.md` section 8).
  `polars_unpivot` gives one value column, so the typed and missing values would end up in
  separate long tables with no key tying them to the same side and row.
- **Options:**
  1. **Long route with registered actions:** add a row number (`polars_with_row_index`), three
     unpivots (isolate, typed, missing), a side marker (1 or 2) from the column name
     (`polars_str_replace_all`), then two left joins on (pair number, side). Correct, but 8 to 10
     steps and easy to misalign.
  2. **A stacking action:** a new registered action (a handoff to the architect). The honest tool.
  3. **Prepare the stacked table outside the app:** not reproducible inside the app. Not advised.
- **OPEN:** option 1 or 2 for the demo?

### B. Dedup check: "only unique Isolate are reported"

`polars_unique` on the Isolate column alone keeps one row, and the other values are dropped
without a word. Use the checks below. Show the result, do not hide it.

| Check | How | What the user sees |
|---|---|---|
| Typed and missing counts agree for each isolate | group by Isolate; min and max of typed and of missing | a table of isolates where min is not max. It must be empty. If not, it is shown |
| The rows are unique on the whole row | unique on Isolate + typed + missing, then count isolates against unique rows | more rows than isolates is a visible failure |
| Count of isolates before and after | count before, count after | the two numbers, side by side |

### C. Empty rows: "if empty row: delete" (T1)

- Scientifically fine, but a deleted line is a change of the data. Say it. The recipe should show
  "n empty lines removed".
- A `polars_drop_nulls` with a subset removes a line that has **one** missing value, not only an
  empty line. That is a silent loss if the wrong tool is chosen.
- **OPEN:** which step? A filter on the id column, or a drop on the whole row? Show the count.

### D. "0 means 0; no id is missing" (T1)

- This is a statement of the recipe maker. It is not checked. A reviewer will ask how you know.
- Suggestion: a visible step: a table of null counts per column (`polars_null_count`).
- **OPEN:** does Eve want the null count table in the demo?

### E. Integer types (T1)

- Cast with `polars_cast`. TSV inference may give Int64; that is fine.
- A "-" in an allele count column makes the column text. It is loud only if the cast fails.
  Declare `null_values` for it.

### F. Combine with "Additional information" (T1, "combine ... so that the 2 tables have complete information")

- The additional information is a second table about the isolates. That is **metadata** in the
  app's sense. It should be declared as `metadata_schema`, and joined **with a left join from the
  hamming table** in tier 1 (rule J16; D-0636).
- **Cross join (T2 (a), "then crosss join")**: refused by the app (J16, J17). Say: left join from
  the isolate table. Isolates that are missing in the additional table get a missing marker, and
  the id log shows them. In the demo this is a good example of a warning, not a defect.
- **Which id column is the entity id?** The hamming table has two id columns (Isolate1, Isolate2).
  The completion of ids may miss isolates that appear only in Isolate2. Stacking first, then
  joining the metadata to the isolate table, is the better order for the science.
  **OPEN:** does the tier 1 order allow it? A builder must check. Not run.
- **Name:** "rename metadata file" (T1, first bullet). Suggestion: call it "Additional information".
  The app uses the word "metadata" for the role. **OPEN:** Eve's wording or the app's.

### G. Scheme size: "should all be the same (to verify)" (T2 (a), T3a)

- Compute it, then show the minimum, the maximum and the number of distinct values (group by scheme
  size, with counts).
- A violation shows as more than one row in that table. Do **not** filter or repair it silently.
- A green tick alone is not enough: the count table is the evidence.
- A different scheme size usually means a different scheme version or a different species. It
  changes "% missing", so the percentages are then not comparable between those isolates.

### H. Percent missing: "missing / scheme size" (T3a)

- A zero or null scheme size gives infinity or a null. Test it; it is impossible in theory.
- Label the unit: a fraction or a percent.
- Statistician: "% missing" is comparable across schemes of different size; the integer count is
  not. Offer both and say which one is the axis. **OPEN.**

### I. Categories "0-10, 11-20, 21-30, 31+" (T3a)

- The bins are a **user choice**, not a standard. Show them as "chosen by the recipe maker", with
  the edges in the caption and the number of isolates on each bar (statistician).
- Integer counts: closed edges are fine. State the edges in the label ("0 to 10 inclusive").
- **Risk:** `pl.when` with `otherwise("31+")` sends a null to "31+", because a null condition counts
  as false. Add an explicit **"missing"** category, or check for null first. The plot must show it.
- The counts per category must add up to the number of isolates. Show that sum.
- An empty category must still show on the axis (0 bars). Otherwise the reader thinks it does not
  exist. **OPEN:** how the app's discrete axis handles an empty level.
- The first bin (0 to 10) hides the difference between 0 and 10. The caption can say so.

### J. Plot a1 (from T3a)

- "y -> Missing alleles Isolate, x -> count of missing values by categories" is unclear. The plot
  is a bar chart of the **number of isolates** per category.
- The title "Count of missing alleles per Isolates" counts **isolates**, not alleles. Suggested
  title: "Number of isolates per category of missing alleles". **OPEN:** keep or change?
- The app's plot wording must not claim a threshold is standard. Caption: "the limit is chosen by
  the user; the count above it is shown".

### K. Plot a2 (% typed per isolate, from T3a)

- With many isolates (for example 1000), a histogram. With few, a dot strip, one point per isolate.
- Caption: state the axis range. A difference of 98 against 99.5 is small on a 0 to 100 axis.

### L. Question 1: T3a or T2a for the list of bad isolates

- **Option A:** T2a, keep the isolate table, filter "missing above 30". The threshold is written
  twice: in the categories and in the filter. A change in one is not seen in the other.
- **Option B:** keep the rows in T3a, filter the category "31+". The list uses the same
  definition as the plot, so plot and list cannot disagree. **T3a must keep the rows**: a counts
  table loses the isolate ids and cannot list them (REASONED).
- Either way, the **removal is an audit step with a reason**, in the app (the recipe filter removes
  the isolate for every reader with no trace in the audit). The QC table keeps all isolates.
- The threshold itself is the recipe maker's choice; the app informs.
- **OPEN:** which option does Eve want for the demo? Tell the audience the difference.

### M. Question 2: facets for a1 and a2

- a1 is a count per category, a2 is a per-isolate percentage. Different tables and different x
  axes. Facets need the **same table** for both. Splitting a fixed-bin count by facet is not the same
  plot.
- A faceted version would need a long table and free scales per facet. Check whether the plot spec
  supports free scales before promising it.
- **Simpler (suggestion):** two plots side by side in one group.
- Statistician: a facet by a metadata column (for example species or run) shows whether bad isolates
  cluster in one group. Show n per facet. Fixed y axis for comparison.
- **OPEN:** facets or two plots?

### N. Pair ID and unique pairs (T2b)

- Sorted concatenation gives one key per unordered pair. **Separator:** a character that cannot
  occur in an id. Check: "A_B" with "C" and "A" with "B_C" would collide.
- Uniqueness: count duplicates (group by pair ID, count above 1). Show the count before and after;
  do not drop them silently.
- The hamming matrix is symmetric: a pair can appear as (A, B) and as (B, A). Then the two hamming
  values must be equal. If not, show it.
- Self pairs (A, A): count them and decide. Show the count.

### O. Hamming scatter (T2b plot)

- Title: "Haming" is a typo, read "Hamming". **OPEN:** the title words.
- With n isolates there are n(n-1)/2 pairs. 1000 isolates give about 500,000 points, so overplotting
  is certain. The alpha 0.3 helps.
- "Size proportional to count of pairs" needs the pairs **counted per point** first: aggregate by
  (missing, hamming). Then size means "number of pairs at this exact point". Without the
  aggregation the size is constant.
- The legend must say "number of pairs". A reader may otherwise read size as an effect size.
- Large counts at hamming 0 are normal (outbreak clusters).
- **Pairs are not independent.** Each isolate is in n-1 pairs. No p-value, no correlation, no fitted
  line should be read from this plot. Say so in the caption.
- **Distance and missing alleles:** if the tool counts only loci that are called in both isolates,
  missing loci make distances look smaller. If it counts a missing locus as a difference, they make
  them larger. The relation in the plot may partly be a method artefact. Name the tool that made the
  table and say how it treats missing loci, in the **table description**, not in the plot title.
  (The tool is not named in the plan. Reviewers did not check it.)

### P. The conversion (LAB script, steps 1 and 2)

- Species: put it in a **column** of the table (visible), and in the file name. A file name that
  carries data is a reproducibility risk if the name changes. **OPEN.**
- The conversion must log what it did: rows in, rows out.
- Changing ".tabular" to ".tsv" changes the extension only, not the content. Say so.
- The LAB conversion for cgMLST is not built (`libs/test_lab`, partly).

### Q. Two datasets, one recipe (her point, "Showing how a same recipe can be reused")

- Build on the small dataset. On the larger one, the checks must **show** warnings, not pass
  silently.
- Report for each dataset: row count, isolate count, scheme sizes (min, max, distinct values).
- Different row counts are expected. A different scheme size is a finding to show.

### R. Title fixes

- "Haming" to "Hamming" (plot O).
- "Count of missing alleles per Isolates" to "Number of isolates per category of missing alleles"
  (plot J). **OPEN.**

---

## Not checked on the real data

The reviewers could **not** read the demo files (the data folder is not readable for them). These
checks are still to do, by Eve or a builder, on the small dataset:

- Columns and types of each table; empty rows.
- Typed and missing counts equal per isolate across its pairs.
- Scheme size equal for all isolates.
- Duplicate and reversed pairs; self pairs.
- Which side (Isolate1 or Isolate2) holds each isolate.
- Which tool made the hamming table, and how it treats missing loci.
- The rendering of each figure.

Also not run: the Polars behaviour of `pl.when` with nulls, `polars_unique` and the unpivot. These
are standard Polars behaviour from the reviewers' knowledge, not tested in this repository.
Run them on the small set before the demo.
