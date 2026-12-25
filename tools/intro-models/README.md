# Studio intro models (Blender)

The alien, the arcade cabinet, the coin and **what they do** in the Galactic Arcade studio intro. Scripts here build the files in `Assets/Resources/IntroModels/`; the game reads them with `Assets/Scripts/PixelIntroModel.cs` and `PixelStudioIntro.cs` puts the scene together. Uses the block models' toolkit (`../block-models`, same setup: `pip install bpy numpy scipy scikit-image pillow`).

| File | Makes | Time |
|---|---|---|
| `alien.py` | `Alien.*`: body, eyes, lids, ^ ^ eyes, four mouths, mittens, boots, antenna tips | ~15 s |
| `arcade.py` | `Arcade.*`: the cabinet with its painted art, the coin, and empty nodes marking the screen, marquee, bulbs and slot | ~30 s |
| `show.py` | `Show.bytes`: the performance (poses, gestures, the coin, the camera) 30 times a second | 1 s |
| `preview.py` | stills (`sheet out.png 0 2.3 4.1`) or the whole thing (`video out.mp4`, needs `imageio-ffmpeg`), rendered from the exported files | |
| `rig.py` | the two file formats (PIM1 model, PIA1 performance) and the atlas baking | |

- **Change a pose or gesture:** edit the keys in `show.py`, run it, look with `preview.py`. No textures are re-baked.
- **Timing:** the markers (`alien`, `coin`, `presents`, `end`) split the performance into scenes; the intro stretches each to its Inspector length, so keep the Inspector defaults in step with them.
- **Arms, legs and antennae** are not modelled: the game draws a bendy tube through three points per frame (`HOSES` in `show.py`).
- **Node names** tie the three together (`HandL`, `Coin`, `Start1`, `Bulb00`, `Screen`...): rename in every place or not at all.
- The screen's size and place (`arcade.py` SCREEN) must match `ScreenW` / `ScreenH` in `PixelStudioIntro.cs`.
- Blender axes: Z up, -Y towards the camera; (x, y, z) becomes Unity (x, z, y). The preview's lights only come close to Unity's.
