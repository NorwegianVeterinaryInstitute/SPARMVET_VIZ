# Vendor Manifest
**Last updated:** 2026-12-07
**Rule:** ADR-071 — all frontend assets must be vendored locally. No CDN links anywhere in the codebase.

When adding a new asset: download at a pinned version, place here, update this file, and add the licence text of that exact version (from the project's own repository) to `licenses/`.
When upgrading: re-download, update version and date below, replace the licence text, test app.
The licence texts travel with the app in every build (zip, uv way, container); `THIRD_PARTY_LICENSES/README.md` of a release points here (D-1086). A test (`app/tests/test_licence_release.py`) fails when a file of this folder is not in the table or has no licence text.

| File | Version | Downloaded from | Licence | Licence text (this folder) | Date vendored |
|---|---|---|---|---|---|
| `cytoscape.min.js` | 3.29.2 | https://cdn.jsdelivr.net/npm/cytoscape@3.29.2/dist/cytoscape.min.js | MIT | `licenses/cytoscape-3.29.2-LICENSE-MIT.txt` (https://github.com/cytoscape/cytoscape.js/blob/v3.29.2/LICENSE) | 2026-05-05 |
| `dagre.min.js` | 0.8.5 | https://cdn.jsdelivr.net/npm/dagre@0.8.5/dist/dagre.min.js | MIT | `licenses/dagre-0.8.5-LICENSE-MIT.txt` (https://github.com/dagrejs/dagre/blob/v0.8.5/LICENSE) | 2026-05-05 |
| `cytoscape-dagre.js` | 2.5.0 | https://cdn.jsdelivr.net/npm/cytoscape-dagre@2.5.0/cytoscape-dagre.js | MIT | `licenses/cytoscape-dagre-2.5.0-LICENSE-MIT.txt` (https://github.com/cytoscape/cytoscape.js-dagre/blob/v2.5.0/LICENSE) | 2026-05-05 |
| `bootstrap-icons.css` + `fonts/` | 1.11.1 | https://cdn.jsdelivr.net/npm/bootstrap-icons@1.11.1/font/ | MIT | `licenses/bootstrap-icons-1.11.1-LICENSE-MIT.txt` (https://github.com/twbs/icons/blob/v1.11.1/LICENSE) | 2026-05-05 |

Licence texts retrieved 2026-12-07 from the tags named above (the version in each file name). The licence column was first the project's own claim; the texts are now the upstream ones.

**Notices inside the files.** The distribution files keep the notices of the libraries they bundle, unchanged: `cytoscape.min.js` carries (besides The Cytoscape Consortium) notices of Ralf S. Engelschall, Gaetan Renaudeau (bezier-easing) and Koen Bok, all MIT; `dagre.min.js` carries the dagre notice (Chris Pettitt, MIT) and a second notice of Chris Pettitt (2014, BSD style) for the graph library bundled in it. These are read from the files; the upstream licences of those bundled libraries were not fetched separately.
