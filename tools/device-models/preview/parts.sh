#!/bin/bash
# parts.sh [-old] [Name...] : builds the game's machines with the game's own code, without Unity, and writes their parts to .cache/new/<Name>.json (-old: the old looks, to .cache/old).
# No name = everything the Runner knows. The first run sets the stand-in engine up (a minute or two).
cd "$(dirname "$0")" || exit 1
build() { dotnet build -v q -nologo "$1" 2>&1 | grep -E "error" | sed -E 's#^.*/Assets/Scripts/##' | sort -u | head -20; }
[ -d ../../compile-check/.cache/unity ] || ../../compile-check/check.sh > /dev/null
# The engine's own code comes from the Linux editor's download (the compile check's Unity files are empty shells): only its UnityEngine*.dll are kept, and the rest of the download is cut off.
if [ ! -f .cache/editor/UnityEngine.dll ]; then
  rm -rf .cache/editor .cache/fetch; mkdir -p .cache/fetch
  curl -sS https://download.unity3d.com/download_unity/ee5a2aa03ab2/LinuxEditorInstaller/Unity-2021.3.33f1.tar.xz 2> /dev/null | tar -xJ -C .cache/fetch --wildcards '*/Managed/UnityEngine/UnityEngine*.dll' 2> /dev/null & 
  from=.cache/fetch/Editor/Data/Managed/UnityEngine; before=-1; now=0
  for i in $(seq 60); do sleep 5; now=$(ls $from 2> /dev/null | wc -l); [ "$now" -gt 60 ] && [ "$now" = "$before" ] && break; before=$now; done
  kill %1 2> /dev/null; [ "$now" -gt 60 ] || { echo "could not fetch the Unity files (download.unity3d.com)"; exit 1; }
  mv $from .cache/editor; rm -rf .cache/fetch .cache/unity
fi
if [ ! -d .cache/unity ] || [ engine/Fake.cs -nt .cache/unity ] || [ patch/Patch.cs -nt .cache/unity ]; then
  build engine; build patch; rm -rf .cache/unity
  dotnet .cache/patch/bin/patch.dll .cache/editor .cache/FakeUnity/bin/FakeUnity.dll .cache/unity | tail -1; touch .cache/unity
fi
build run; cp -u .cache/unity/*.dll .cache/run/bin/
dir=new; [ "$1" = "-old" ] && dir=old
timeout 100 dotnet .cache/run/bin/run.dll "$PWD/.cache/$dir" "$@" 2>&1 | cut -c1-420
