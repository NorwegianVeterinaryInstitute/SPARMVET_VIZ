#!/bin/sh
# SPARMVET-VIZ with uv: uv fetches Python and the libraries the first time (internet needed then).
cd "$(dirname "$0")" || exit 1
command -v uv >/dev/null 2>&1 || PATH="$HOME/.local/bin:$PATH"
PYTHONUTF8=1 uv run --frozen --no-dev python launch.py "$@"
