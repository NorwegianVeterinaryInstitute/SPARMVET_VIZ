"""Add `contact` and `source_url` to the `info:` block of every Gallery bundle (D-0937). Text edit: comments and every other line stay.

`contact` is the same for every bundle (--contact). `source_url` is the first link of the "Inspiration & Resources" or
"R Graph Gallery" section of the bundle's `example_meta.md` (the page the method came from; PROVISIONAL reading). A bundle with no such link is listed and left unchanged:
no source is invented. A key that is already in `info` is not rewritten. Without --apply nothing is written.

  ./.venv/bin/python assets/scripts/gallery_add_info.py --help
  ./.venv/bin/python assets/scripts/gallery_add_info.py --gallery assets/gallery_data --apply
"""
import argparse
import re
import sys
from pathlib import Path

LINK = re.compile(r"\]\((https?://[^)\s]+)\)")
SECTION = re.compile(r"^###\s+(Inspiration|R Graph|Reference|Resources)", re.M)


def source_of(meta: str):
    match = SECTION.search(meta)
    if not match:
        return None
    link = LINK.search(meta[match.start():])
    return link.group(1) if link else None


def edit(recipe: str, contact: str, source: str):
    """The recipe text with the two keys added at the end of its `info:` block; (text, keys added)."""
    lines = recipe.split("\n")
    start = next((i for i, line in enumerate(lines) if line.rstrip() == "info:"), None)
    if start is None:
        raise ValueError("no `info:` block")
    end = start + 1
    while end < len(lines) and (lines[end].startswith(" ") or lines[end] == ""):
        end += 1
    while lines[end - 1] == "":
        end -= 1
    block = "\n".join(lines[start:end])
    added, new = [], []
    for key, value in (("contact", contact), ("source_url", source)):
        if re.search(rf"^  {key}:", block, re.M):
            continue
        new.append(f"  {key}: {value}")
        added.append(key)
    lines[end:end] = new
    return "\n".join(lines), added


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--gallery", default="assets/gallery_data", help="the folder of the bundles (default: %(default)s)")
    parser.add_argument("--contact", default="https://github.com/evezeyl/SPARMVET_VIZ/issues", help="the contact written in every bundle (default: %(default)s)")
    parser.add_argument("--apply", action="store_true", help="write the files; without it only report")
    args = parser.parse_args(argv)
    no_source = []
    for folder in sorted(p for p in Path(args.gallery).iterdir() if (p / "data_analysis_recipe.yaml").exists()):
        recipe_file = folder / "data_analysis_recipe.yaml"
        source = source_of((folder / "example_meta.md").read_text(encoding="utf-8"))
        if source is None:
            no_source.append(folder.name)
            continue
        text, added = edit(recipe_file.read_text(encoding="utf-8"), args.contact, source)
        print(f"{folder.name}: {', '.join(added) or 'nothing to add'}")
        if args.apply and added:
            recipe_file.write_text(text, encoding="utf-8")
    if no_source:
        print("no source link, left unchanged: " + ", ".join(no_source))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
