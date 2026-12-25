#!/usr/bin/env bash
# Builds the Blender block models into Assets/Resources/BlockModels at full quality: build.sh [block names, e.g. Copper Tin | chest | meteor | oak]; no name = every block.
# Needs Blender as a Python module once: python3 -m venv venv && venv/bin/pip install bpy numpy scipy scikit-image pillow   (PYTHON=venv/bin/python)
set -e
cd "$(dirname "$0")"
PY="${PYTHON:-python3}"; blocks=()
[ $# -eq 0 ] && set -- $("$PY" kit.py --list) chest meteor oak
for m in "$@"; do case "$m" in chest|meteor|oak) "$PY" "$m.py";; *) blocks+=("$m");; esac; done
# (three at a time: baking already uses more than one core)
[ ${#blocks[@]} -eq 0 ] || printf '%s\n' "${blocks[@]}" | xargs -P 3 -n 6 "$PY" kit.py
