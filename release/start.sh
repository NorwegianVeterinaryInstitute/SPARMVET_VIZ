#!/bin/sh
# SPARMVET-VIZ: run this file to start the app. Nothing is installed on your computer.
cd "$(dirname "$0")" || exit 1
PYTHONUTF8=1 ./python/bin/python3 launch.py "$@"
