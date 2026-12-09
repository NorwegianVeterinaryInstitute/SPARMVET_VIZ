#!/bin/sh
# SPARMVET-VIZ with uv: uv fetches Python and the libraries the first time (internet needed then).
cd "$(dirname "$0")" || exit 1
command -v uv >/dev/null 2>&1 || PATH="$HOME/.local/bin:$PATH"
# -I: only the libraries of uv.lock; never the user site-packages or a PYTHONPATH of the computer. --fetch-quarto, --fetch-tinytex and --fetch-chromium: the pinned Quarto, LaTeX (TinyTeX) and headless browser are downloaded at the first start.
PYTHONUTF8=1 uv run --frozen --no-dev python -I -X utf8 launch.py --fetch-quarto --fetch-tinytex --fetch-chromium "$@"
