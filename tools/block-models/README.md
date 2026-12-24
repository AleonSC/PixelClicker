# Block models (Blender)

Blocks modelled in Blender: **Treasure** (`chest.py`), **Meteor** (`meteor.py`), **Great Oak** (`oak.py`). Each script builds its model from code (no .blend files to keep), bakes the textures and writes the game files into `Assets/Resources/BlockModels/`. The game side is `Assets/Scripts/PixelBlockModels.cs`.

## Setup (once per machine)

Blender runs as a Python module, no Blender install needed (about 1 GB):

    python3 -m venv venv && venv/bin/pip install bpy numpy scipy scikit-image pillow

## Rebuild and look

    PYTHON=venv/bin/python tools/block-models/build.sh [chest] [meteor] [oak]     # full quality, 3-10 minutes each on 4 cores; no name = all three
    venv/bin/python tools/block-models/sheet.py Meteor out.png                    # picture of the exported game files

`sheet.py` reads the **exported** files, so it shows what the game gets: top row 3/4 view, bottom row straight down (how the game's camera sees the cube), columns = untouched / half broken / about to break.

Settings (environment variables): `BAKE` = texture size (default 2048; 1024 for a quick draft), `VOXEL` = detail of the sculpted meshes (meteor 0.0052, oak 0.005; 0.0085 for a draft), `BLOCK_WORK` = folder for previews (default `.work/`, git-ignored), `RES` / `SPP` = size and quality of the preview. Never commit draft files.

`export()` prints a check: 'facing out' and 'tangents right' must be about 0.99 or more. Lower = inside-out or twisted triangles.

## How a model is made

1. A HIGH mesh with all the detail and a LOW mesh for the game (10-20k triangles), both filling -0.5..0.5, Z up, front to -Y.
2. Both carry the vertex attribute `part` (0, 1, 2...): the rigid pieces.
3. `PARTS` says how each piece moves with damage (0 = whole, 1 = about to break): `Part(pivot, move, axis, angle, start, end)`. Lid opens, plates lift, wedges split.
4. `bake` / `bake_apart` (pieces pulled apart first, so hidden inner faces bake cleanly), `save_maps`, `export`.

Design rule: the camera looks almost straight down, so the TOP must carry the look and show the damage.

## Files

- `<Name>.bytes`: 'PBM1', vertex count, index count, part count (int32), then positions, normals (3 x int16 / 32767), tangents (4 x int16), uvs (2 x uint16), part numbers (byte), triangles (uint16, so at most 65,535 vertices), parts (12 floats: pivot, move, axis, angle, start, end). Already in Unity's axes (`to_unity`).
- `<Name>_Color.jpg`, `_Normal.jpg`, `_Mask.png` (metal in red, smoothness in alpha), `_Glow.jpg` (only if something shines).

## A new model

1. New script here (copy the closest one), exporting under a new name; add it to `build.sh`.
2. Add that name at the END of `PixelLook.BlockModel` (`PixelLooksLook.cs`): the enum name is the file name.
3. Set `blockModel` (and the glow / husk damage) on the type's look in `PixelLooksDefaults.cs`, plus a `looksVersion` step in `PixelClickerLookFixups.cs` (step 66 is the example).

Nothing else to wire: hits, husks, the gallery pictures and the Look Studio pick it up.
