#!/bin/sh
# Catalog gate. Always runs the local contract check.
# Set LORESAMA_ROOT to a checkout of sitasp/loresama to also run the Rust screener.
set -eu
root=$(CDPATH= cd -- "$(dirname "$0")/.." && pwd)
cd "$root"
python3 scripts/screen.py
