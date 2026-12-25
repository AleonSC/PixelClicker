#!/bin/sh
# Draws tools/ui-preview/out/new.png (the UI skin as it is now) and out/old.png (the look before the skin). See README.md.
set -e
cd "$(dirname "$0")"
mkdir -p out
dotnet build UiPreview.csproj -nologo -v q -clp:NoSummary
python3 render.py out/new.png & python3 render.py out/old.png old & wait
echo "Drawn: $(pwd)/out/new.png and old.png"
