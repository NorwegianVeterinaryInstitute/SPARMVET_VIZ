# Open points for Eve (moved out of the demo cheat sheet, 2026-12-06)

1. `docs/reference/environment_variables.qmd` says `SPARMVET_DEPLOYMENT` must be an absolute path; a relative path works (checked). The docs line is not changed.
2. `FOR_EVE/CHEATSHEET.md` and `USER_DIRECTORY/cheatsheet_demo.md` name `config/deployment/demo/...`, which does not exist now (the file is `testing/deployments/202612_demo_deployment.yaml`). `USER_DIRECTORY/cheatsheet_demo.md` is yours and not touched.
3. The pages in `FOR_EVE/demo/` say the demo is Tuesday 2026-12-08; the cheat sheet uses Monday 2026-12-07.
4. Not tested: the metadata update (S7) of an already open recipe after the change of 2026-12-05 (the recipe-run counter is raised after every upload); no test yet for "Replace it, then upload".
5. Not opened in a browser: `figshare_integration` in the full developer instance.
6. `assets/demo_recipes` is still named in `assets/scripts/move_data_paths.py` and `join_identity.py`.
