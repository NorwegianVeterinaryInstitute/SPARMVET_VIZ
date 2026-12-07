#!/bin/sh
# SPARMVET-VIZ: run this file to start the app. Nothing is installed on your computer.
cd "$(dirname "$0")" || exit 1
# -I: only this release's Python and libraries; never the user site-packages or a PYTHONPATH of the computer
PYTHONUTF8=1 ./python/bin/python3 -I -X utf8 launch.py "$@"
