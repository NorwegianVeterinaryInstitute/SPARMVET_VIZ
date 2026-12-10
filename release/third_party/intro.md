# Third-party licences of SPARMVET-VIZ

SPARMVET-VIZ is licensed under the Apache License 2.0 (file `LICENSE`, copyright 2026 Norwegian Veterinary Institute, file `NOTICE`).
That licence covers our own work only. This release also contains the third-party components listed below. Each keeps its own licence,
which is not changed by ours. This file says what they are, under which licence, where their licence texts are in this release, and
where to get their source code where a licence asks for that. Credits for example data are in `DATA_SOURCES.md`.

Everything is included unmodified, in the form its authors publish. Our code and these programs are separate files; the programs
are run by our code as separate programs or libraries and are not part of our work.

Where to find things in this folder:

| Folder or file | What it holds |
|---|---|
| `python-packages/<platform>/<package>-<version>/` | the licence and notice files that each Python package of this release carries (taken from the package itself) |
| `python-runtime/<platform>/` | the licence texts of the Python runtime and of the C libraries built into it (from the Python build of the python-build-standalone project) |
| `quarto/` | the licence files of Quarto, as the official archive has them |
| `texlive/` | the LaTeX (TinyTeX) of the PDF report: the licence and revision of every TeX package and whether its files are shipped (`texlive-packages.txt`), the packages of each licence name (`texlive-licences.txt`), TeX Live's `LICENSE.TL` and `LICENSE.CTAN`, and `ARCHIVE.txt` (which archives it is made of) |
| `chromium/` | the headless browser (Chromium) that draws the diagram of the PDF and Word reports: its licence file (`LICENSE.headless_shell`, the licence of Chromium and of every component inside it), the list of its components (`chromium-components.txt`), `ARCHIVE.txt`, and in the Linux build the copyright files (`libs/`) and the source addresses (`ubuntu-packages.txt`) of the bundled system libraries |
| `texts/` | the licence texts of the other components, each from the project's own repository at the version named below |
| `app/src/www/vendor/licenses/` (in the app folder) | the licence texts of the JavaScript, style sheets and icon fonts of the app |

The tables below are made by the build from the files of this release; a build stops when a Python package of the lock file has no
licence file here.

## Written offer of source code (GNU General Public License version 2, section 3)

This release contains the program Pandoc (version given below), licensed under the GNU General Public License version 2 or later,
unmodified, and the programs of TeX Live (LuaHBTeX, pdfTeX and others, under GPL-2.0-or-later, GPL-3.0-or-later and LGPL-2.1-or-later, unmodified; entry TinyTeX below), [[windows]]on Windows the Perl of TeX Live (Perl 5.42.0, GPL-1.0-or-later or the Artistic License; entry Perl below), [[/windows]]and the headless browser Chromium (BSD-3-Clause, with components under LGPL-2.1 (FFmpeg and others), MPL-2.0 and many others, unmodified; entry Chromium below). Their source code is available from the links in the table below (the source release of each exact version; for TeX Live the source release of TeX Live 2026). On request to
the contact below, the Norwegian Veterinary Institute will provide a complete machine-readable copy of that source code on a medium
customarily used for software interchange, for a charge no more than the cost of physically performing the distribution, for three
years from the date of this release. The same offer covers the source code of the TeX Live programs, the source code of the LGPL and MPL components of Chromium (FFmpeg, WebKit and the others named in `chromium/chromium-components.txt`; Google publishes it with the Chromium source of the exact version, linked below), [[linux]]the source code of the libraries `libgfortran` and `libquadmath` (GNU
GCC, GPL with the GCC Runtime Library Exception and LGPL-2.1-or-later) that the numpy and scipy packages contain in the Linux builds, [[/linux]]and the source
code of the packages under the Mozilla Public License 2.0 (certifi, orjson), whose source is also linked below.
[[linux]]It covers, in the same way, the source code of the system packages that are named one by one in the section "Source code of the system packages" at the end of this file
(made by the build from what the release holds): in the Linux zip the Ubuntu 22.04 packages in `chromium/lib/`, and in the container image the Debian packages that the image
installs and the Debian base of the image, whose source Debian and Ubuntu publish (addresses given there).[[/linux]]

Contact: https://github.com/evezeyl/SPARMVET_VIZ/issues (the issues of the project's repository), or the contact of the
Norwegian Veterinary Institute named on the repository page.

(The wording of this offer follows GPL-2.0 section 3(b) and MPL-2.0 section 3.2; it is a technical description of what the release
holds and not legal advice.)
