#!/bin/bash
set -e
python3 ocean/patch.py
git add ocean
bash scripts/modes/ocean.sh
