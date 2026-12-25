"""Preview of exported models: python sheet.py <Name> [out.png] = one model, 3/4 view and straight down, untouched / half broken / about to break.
python sheet.py -o out.png <Name> <Name>... = many models in one picture (every one from above-front, then the same straight down; -d 0.5 = half broken)."""
from common import *

def overview(names, path, damage=0.0, cols=6, res=230, samples=20):
    rows = []; count = math.ceil(len(names) / cols)
    for pitch in (48, 89):
        s = stage(samples, 100); s.render.resolution_x, s.render.resolution_y = res * cols, res * count; ground()
        gap = 1.62; cam = s.camera; cam.data.type = "ORTHO"; cam.data.ortho_scale = gap * max(cols, count); step = gap / math.sin(math.radians(pitch))
        for i, n in enumerate(names): place(n, damage, at=((i % cols - (cols - 1) / 2) * gap, ((count - 1) / 2 - i // cols) * step, 0), turn=20 if pitch < 80 else 0)
        look_from(0, pitch, 14); shoot(path); rows.append(np.asarray(Image.open(path).convert("RGB")))
    Image.fromarray(np.concatenate(rows, 0)).save(path); print("overview", path, flush=True)

if __name__ == "__main__":
    a = sys.argv[1:]; res, spp = int(os.environ.get("RES", "0")), int(os.environ.get("SPP", "20"))
    if a[0] == "-o":
        path = a[1]; a = a[2:]; dmg = 0.0
        if a[0] == "-d": dmg = float(a[1]); a = a[2:]
        overview(a, path, dmg, int(os.environ.get("COLS", "6")), res or 230, spp)
    else: sheet(a[0], a[1] if len(a) > 1 else f"{WORK}/{a[0]}.png", res=res or 420, samples=spp)
