# Block models (Blender)

**Every block in the game is a Blender model**, one per pixel type and named after it (`PixelType.Copper` -> `Copper`). The models are built from code (no .blend files to keep); the scripts bake the textures and write the game files into `Assets/Resources/BlockModels/`. The game side is `Assets/Scripts/PixelBlockModels.cs`; the old looks stay in the game as a backup (see there).

## Setup (once per machine)

Blender runs as a Python module, no Blender install needed (about 1 GB):

    python3 -m venv venv && venv/bin/pip install bpy numpy scipy scikit-image pillow

## Rebuild and look

    PYTHON=venv/bin/python tools/block-models/build.sh Copper Tin        # some blocks (10-90 seconds each); no name = every block (about 25 minutes on 4 cores)
    venv/bin/python tools/block-models/sheet.py Copper out.png           # one block: 3/4 view + straight down, untouched / half broken / about to break
    venv/bin/python tools/block-models/sheet.py -o out.png -d 0.85 Copper Tin Iron    # many blocks in one picture, 85% broken

`sheet.py` reads the **exported** files, so it shows what the game gets. Look at every block you changed, whole AND damaged.

Settings (environment variables): `BAKE` = texture size (512 for a quick draft), `COARSE` = coarser sculpting (1.5 for a draft), `BLOCK_WORK` = folder for previews (default `.work/`, git-ignored), `COLS` / `RES` / `SPP` = columns, size and quality of the preview. **Never commit draft files.**

`export()` prints a check: 'facing out' and 'tangents right' must be about 0.95 or more (0.99 for smooth shapes). Lower = inside-out or twisted triangles.

## Where the recipes are

| File | Blocks |
|---|---|
| `blocks_basic.py` | White, Gray, Black, Red, Green, Blue, Glass, Obsidian, Luminescent, Mirror, Vacuum, Ghost, Singularity, Solar, Electric, Water, Fire, Nuclear |
| `blocks_ore.py` | the eight ores, Rock (Stone), Bedrock, GasPocket |
| `blocks_wood.py` | Woodcutting |
| `blocks_plants.py` | Foraging and Farming |
| `blocks_sea.py` | Fishing |
| `blocks_electric.py` | Electrician |
| `blocks_fire.py` | Firemaking |
| `blocks_rare.py` | Dragon Cubes, God Cubes, Prime Cubes, Prime Cubelette, Golden Snitch, relics |
| `chest.py`, `meteor.py`, `oak.py` | Treasure, Meteor, GreatOak: the three big hand-made ones (own scripts, 2048 textures, 3-10 minutes each) |

`kit.py` = the recipe kit (shapes, materials, moving parts, baking), `common.py` = what is under it (meshes, noise, baking, the file format, previews).

## A recipe

    @block("Copper", glow=(1, 2), husk=0.3)
    def copper(k): ...

`k.box / turn / ball / tube / leaf` add simple pieces, `k.sculpt(base, relief, material)` a sculpted lump from a distance field (`seeds` cut it into pieces), `k.part(...)` makes a piece move with damage, `k.burst(...)` gives every broken piece its own push. Materials: `metal`, `smooth`, `timber`, `glass`, or your own with `M()` (its docstrings list the shortcuts). Options of `@block`: `size` (texture), `see` (see-through), `flat` (the plain cube's flat sides: the moving shine and colour-blind marks are drawn on it), `glow` (shine whole / about to break), `husk` (how broken its husks look).

Rules that keep them looking right in the game:

- The block fills -0.5..0.5 (Blender: Z up, front to -Y) and still reads as a CUBE; bits may stick out to about 0.56.
- The camera looks almost straight down: the TOP must carry the look and show the damage.
- Hundreds of husks lie on the floor: keep simple blocks at 100-1,500 triangles and tough ones under about 3,000.
- Metal at most ~0.55 metallic, with its reflections painted in: a build has no reflections, so real metal goes dark.
- See-through blocks: mark the glass with `shell=True`; everything else is solid and shows through it.
- The game adds its own moving effects (flames, lightning, wind, motes, sparks): don't model those.

## Files

- `<Type>.bytes`: 'PBM2', vertex count, index count, part count, flags (int32; 1 = see-through, 2 = flat), glow whole, glow about to break, husk damage (float32), then positions, normals (3 x int16 / 32767), tangents (4 x int16), uvs (2 x uint16), part numbers (byte), triangles (uint16, so at most 65,535 vertices), parts (12 floats: pivot, move, axis, angle, start, end). Already in Unity's axes (`to_unity`).
- `<Type>_Color.jpg` (`.png` with alpha when see-through), `_Normal.jpg`, `_Mask.png` (metal in red, smoothness in alpha), `_Glow.jpg` (only if something shines).

## A new block

Add a recipe under the pixel type's exact name, build it, look at it, commit the files. Nothing to wire: hits, husks, the gallery pictures and the Look Studio pick it up (the type's `PixelLook` only adds effects and husk behaviour).
