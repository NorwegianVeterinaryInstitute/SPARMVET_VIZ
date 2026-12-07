SPARMVET-VIZ: examples to play with
===================================

This folder is part of the app. Nothing here is used unless you ask for it, so you cannot break the app by
looking. Paths below are relative to the app folder (the folder that holds start.sh / start.bat and this
"examples" folder). In the container, the app folder is /sparmvet/app.

What is here
------------
custom.css                      A short override of the look: the main button and tab colour is changed from blue to
                                green. The comments in the file explain it.
sparmvet_settings.example.yaml  A copy of sparmvet_settings.yaml that uses custom.css and lists all three recipes.
README.txt                      This file.

The recipes of the release (in the "recipes" folder; the settings list says which are offered)
---------------------------------------------------------------------------------------------
1_test_data_ST22_dummy   Demo recipe with its example data (made up for the tests of the project).
figshare_integration     Recipe with its example data (public data of a published study).
cgmlst_hamming           Recipe for cgMLST hamming distances. It ships WITHOUT data: the data belongs to people who
                         work with it in the consortium, and no made-up substitute is shipped. Choose it in the app;
                         the page says which files are missing. Upload your own two files (see "cgMLST files").

How to play
-----------
1. Switch the look.
   Start the app with the example settings (the settings file is the "deployment file"):
     Linux:   ./start.sh --settings examples/sparmvet_settings.example.yaml
     Windows: start.bat --settings examples\sparmvet_settings.example.yaml
     uv way:  ./start-uv.sh --settings examples/sparmvet_settings.example.yaml
   Buttons and tabs are green. To make your own look: copy custom.css, change the colours, and write its path in
   your settings file as  branding: theme_css: "examples/my_look.css"  (a missing file stops the start with an error).
   Only the rules you change are needed: the app's own theme is always loaded first.

2. Switch the configuration.
   Copy sparmvet_settings.yaml to a new name, change it (it is commented), and start with  --settings <your file>.
   The list listed_data_analysis_recipes decides which recipes are offered; a name in the list that is not in the
   recipes folder stops the app. user_data and data_analysis_recipes say where your files and recipes are.
   Which features you see (Audit, Export, Gallery, Data Import ...) is the app features file named by
   default_app_features. This release ships one, "release". No simpler one is shipped: the simple files of the
   project hide the recipe list and need a fixed recipe, which would need more settings than a first example should.

3. Add your own recipe.
   Put your recipe file (name.yaml, and its folder of included files if it has one) in the recipes folder and add
   its name (without .yaml) to listed_data_analysis_recipes. Its data has two ways in:
   a) Upload your files in the Data Import panel in the app, and assign each file to its table. Works from any folder.
   b) Give the recipe an example-data file next to it: name.data.yaml, which lists the file of each table. These
      paths are relative to the APP folder, and the files must be INSIDE the app folder (for example in
      example_data/). An absolute path, or a path with "..", is refused. Look at
      recipes/figshare_integration.data.yaml as a model. In the container, mount your data under /sparmvet/app
      (for example -v "$PWD/my_files:/sparmvet/app/example_data/mine") and list it as ./example_data/mine/file.tsv.
   When the app asks, "Continue" uses the example data; "Replace it" lets you upload your own.

cgMLST files (for the recipe cgmlst_hamming)
--------------------------------------------
Two tab-separated text files (.tsv, first line = column names, UTF-8). Column names must match exactly. In the app,
Data Import, assign each file to its table, then Validate and Apply.

Table "hamming": one line per pair of isolates. Header line:
isolate1<TAB>isolate2<TAB>hamming<TAB>compared_alleles_pair<TAB>typed_alleles_pair<TAB>missing_alleles_pair<TAB>typed_alleles_isolate1<TAB>typed_alleles_isolate2<TAB>missing_alleles_isolate1<TAB>missing_alleles_isolate2
isolate1 and isolate2 are text (ids); every other column is a whole number.

Table "additional_information": exactly ONE data line for the whole set. Header line:
Species<TAB>Schema<TAB>Schema origin
All three are text.

(<TAB> stands for one tab character. These are only the header lines; no data lines are shipped.)
