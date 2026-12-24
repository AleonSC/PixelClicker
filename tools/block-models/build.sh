#!/usr/bin/env bash
# Builds the Blender block models into Assets/Resources/BlockModels (full quality, 3-10 minutes each on 4 cores): build.sh [chest] [meteor] [oak]
# Needs Blender as a Python module once: python3 -m venv venv && venv/bin/pip install bpy numpy scipy scikit-image pillow   (PYTHON=venv/bin/python)
set -e
cd "$(dirname "$0")"
for m in ${@:-chest meteor oak}; do "${PYTHON:-python3}" "$m.py"; done
