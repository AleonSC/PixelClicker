# UI preview

Draws a picture of the game's UI look without Unity. It runs the game's own drawing maths (`Assets/Scripts/PixelUISkinShapes.cs` + `PixelUISkinShapesLights.cs`) on a mock-up
of a few windows and paints the result the way a Linear colour space project blends it.

```bash
tools/ui-preview/preview.sh
```

Output: `tools/ui-preview/out/new.png` (the skin as it is now) and `old.png` (the look before the skin, for comparison). Not committed. `SCALE=2 tools/ui-preview/preview.sh` draws them at double size.

- Change the look in the `Build...` methods of `PixelUISkinShapes.cs`, run it, look at the picture.
- The mock-up (windows, colours) is the `scene()` function in `render.py`; its colours are copies of `PixelUITheme`'s defaults.
- It is a mock-up: positions, texts and the font are not the game's. It shows the look of the pieces, it does not test the game.
- Needs the .NET 8 SDK (as `tools/compile-check`) and Python with `numpy` + `Pillow`, and the Inter font in `/usr/share/fonts/opentype/inter`.
