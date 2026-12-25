# Device models (Blender)

**Every device, machine and carried item wears a model made in Blender.** The code still builds the whole machine out of plain parts (colliders, sockets, moving parts, sizes); the last line of its build, `PixelDeviceModels.Dress(...)`, hangs the Blender pieces on those parts **by name** and hides the plain ones. The plain parts are the old look, kept as a backup (`Use Blender Models` on PixelClicker). Game side: `Assets/Scripts/PixelDeviceModels.cs`; files: `Assets/Resources/DeviceModels/`.

Shapes, materials and baking come from the block kit (`tools/block-models/`, its README has the setup of the Blender Python); `dkit.py` adds machine bits and the pieces.

## Look at what the code builds

    preview/parts.sh -old Recycler            # the plain parts as the game's own code builds them, without Unity (first run: a minute or two)
    venv/bin/python preview/parts.py Recycler # lists them: name, shape, place and size in the recipe's axes, colour, E = shines, OFF = hidden
    preview/parts.sh Recycler                 # the same machine dressed in its model
    venv/bin/python preview/picture.py out.png -c 2 -r 700 Recycler Recycler@old    # pictures, new next to old

`parts.sh` knows every shop device and the machines listed in `preview/run/Runner.cs` (add a line there for another). It runs the real game code on a small stand-in for Unity (`preview/engine/Fake.cs`): a Unity call that is missing there does nothing or gives zero, so add it if a machine comes out odd.

## Build

    venv/bin/python tools/device-models/dkit.py Recycler Fan    # 20-90 seconds each; no name = all (about 15 minutes, three at a time)
    BAKE=768 ...                                                # smaller pictures for a draft. Never commit drafts.

It prints every piece with 'facing out' (0.95 or more; lower = inside out). Then look at it through `parts.sh` + `picture.py`, from two sides (`-t 140`).

| File | Devices |
|---|---|
| `devices_bins.py` | Recycler, SortingHopper, JunctionBox, StorageCrate, QuantumOrganizer |
| `devices_power.py` | BiomassGenerator, PocketBiomassGenerator, PowerBank, SolarPanel |
| `devices_husk.py` | Sweeper, Funnel |
| `devices_field.py` | Vacuum, Fan, Magnet, Sprinkler, ChargeBooster, LightningRod |
| `devices_belts.py` | Conveyor, ConveyorShroud, ConveyorJoint, ConveyorElevator, BeltJump, BeltSorter, ConveyorCombiner |
| `devices_factory.py` | ControlLever, TrashCan, VacuumCleaner, VacuumNozzle, HuskSource, Kiln, CraftingCube |
| `devices_chipper.py` | WoodChipper |
| `devices_small.py` | Coupling, CouplingHose, CouplingPlate, DeliveryCrate, BaitBucket, and the items (`Item` + the kind: ItemComboFuel ...) |

## A recipe

    @device("Fan", scale=1.0)               # scale = about how big it is (metres): how fine the patterns are
    def fan(k):
        k.box(...)                          # stands still: the body
        blades = k.piece("Blades", at="Blades")     # moves with the code's part 'Blades'
        k.blade(..., part=blades)

Axes: X = the game's X, Y = the game's Z (most fronts look to -Y), Z up; metres, drawn **exactly where the parts stand** in the list above. The kinds of piece (swap, open, home, fit, tint, see, own) are explained at the top of `dkit.py`. In short:

- The code moves, hides or scales a part -> give it a piece of its own on that part.
- The code recolours it (lamps, screens) -> `mat="own", swap=True`.
- The device has a colour of its own (attuned devices, vendors) -> `mat="tint"`, drawn in greys.
- It comes in any size or number (belts, posts, planks) -> `fit=`.
- A text, bar or ring the code draws or pulses -> name it in `keep=`.

## A new device

1. Build it in code out of plain parts with clear names (parts that differ in shape need different names: `Plank` / `Plank Side`).
2. End the build with `PixelDeviceModels.Dress(clicker, root, "Name", ghost, alpha, tint, scale)`; scale = its size next to the size it was drawn at. A machine that rebuilds itself calls `PixelDeviceModels.ClearParts(transform)` first.
3. Write the recipe, build it, look at it. Until the files exist the plain parts simply show.

## Files

`<Name>.bytes` ('PDM1', described at `write()` in `dkit.py`), `_Color.jpg` (`.png` when see-through), `_Normal.jpg`, `_Mask.png` (metal in red, smoothness in alpha), `_Glow.jpg` (only if something shines).
