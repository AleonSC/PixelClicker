"""Draws a picture of the UI skin without Unity: the scene below goes through the game's own PixelUISkinShapes (UiPreview.dll) and its triangles
are painted here the way a Linear colour space project would. Usage: render.py <out.png> [old]   ('old' = the look before the skin)."""
import subprocess, sys, os, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
W, H, SCALE = 1920, 1080, int(os.environ.get("SCALE", 1))   # (SCALE=2 = a sharp picture to show someone)
OUT, OLD = sys.argv[1], len(sys.argv) > 2 and sys.argv[2] == "old"
FONT = "/usr/share/fonts/opentype/inter/"
lin = lambda v: np.where(v <= 0.04045, v / 12.92, ((np.maximum(v, 0) + 0.055) / 1.055) ** 2.4)
gam = lambda v: np.where(v <= 0.0031308, v * 12.92, 1.055 * np.maximum(v, 0) ** (1 / 2.4) - 0.055)
frame = np.zeros((H * SCALE, W * SCALE, 3))


def blend(y0, x0, rgb, a):
    h, w = a.shape
    part = frame[y0:y0 + h, x0:x0 + w]
    part += (rgb - part) * a[..., None]


# ---- the skin's mesh ----
def mips(tex):
    out = [tex]
    while min(out[-1].shape[:2]) > 1:
        t = out[-1]
        out.append((t[::2, ::2] + t[1::2, ::2] + t[::2, 1::2] + t[1::2, 1::2]) / 4)
    return out


def sample(levels, u, v, level):
    t = levels[min(level, len(levels) - 1)]
    h, w = t.shape[:2]
    x, y = u * w - 0.5, v * h - 0.5
    x0, y0 = np.floor(x).astype(int), np.floor(y).astype(int)
    fx, fy = (x - x0)[..., None], (y - y0)[..., None]
    g = lambda yy, xx: t[np.clip(yy, 0, h - 1), np.clip(xx, 0, w - 1)]
    return (g(y0, x0) * (1 - fx) + g(y0, x0 + 1) * fx) * (1 - fy) + (g(y0 + 1, x0) * (1 - fx) + g(y0 + 1, x0 + 1) * fx) * fy


def triangle(p, uv, col, levels, texsize):
    """p: 3 x 2 screen pixels (y down), uv 3 x 2, col 3 x 4 (already linear)."""
    x0, y0 = max(int(p[:, 0].min()), 0), max(int(p[:, 1].min()), 0)
    x1, y1 = min(int(math.ceil(p[:, 0].max())), frame.shape[1]), min(int(math.ceil(p[:, 1].max())), frame.shape[0])
    if x1 <= x0 or y1 <= y0:
        return
    (ax, ay), (bx, by), (cx, cy) = p
    area = (bx - ax) * (cy - ay) - (by - ay) * (cx - ax)
    if abs(area) < 1e-6:
        return
    if area < 0:
        p, uv, col = p[[0, 2, 1]], uv[[0, 2, 1]], col[[0, 2, 1]]
        (ax, ay), (bx, by), (cx, cy) = p
        area = -area
    X, Y = np.meshgrid(np.arange(x0, x1) + 0.5, np.arange(y0, y1) + 0.5)

    def edge(px, py, qx, qy):
        e = (qx - px) * (Y - py) - (qy - py) * (X - px)
        top_left = (qy < py) or (qy == py and qx > px)
        return e, (e > 0) | ((e == 0) & top_left)
    w0, i0 = edge(bx, by, cx, cy)
    w1, i1 = edge(cx, cy, ax, ay)
    w2, i2 = edge(ax, ay, bx, by)
    inside = i0 & i1 & i2
    if not inside.any():
        return
    k = np.stack([w0, w1, w2], -1) / area
    UV, C = k @ uv, k @ col
    d = np.abs(np.linalg.solve(np.stack([p[1] - p[0], p[2] - p[0]]), np.stack([uv[1] - uv[0], uv[2] - uv[0]]))) * np.array(texsize)
    T = sample(levels, UV[..., 0], UV[..., 1], max(0, int(round(math.log2(max(d.max(), 1e-6))))))
    blend(y0, x0, C[..., :3] * T[..., :1], np.where(inside, C[..., 3] * T[..., 1], 0))


# ---- the scene: a list of things to draw, positions from the top left ----
items = []
A, B = (0.25, 0.85, 1.0), (0.62, 0.35, 1.0)      # PixelUITheme: accentColor, accentColor2
P = dict(neutral=(.20, .23, .33), primary=(.25, .42, .95), selected=(.10, .50, .95), success=(.10, .60, .40), danger=(.72, .18, .30),
         window=(.065, .075, .125, .98), tool=(.07, .09, .16, .96), row=(.16, .16, .2), card=(.17, .17, .21), track=(.05, .05, .08),
         dim=(.68, .74, .88), text=(1, 1, 1))
if OLD:
    P = dict(neutral=(.3, .3, .35), primary=(.25, .45, .8), selected=(.2, .45, .9), success=(.2, .55, .3), danger=(.5, .22, .22),
             window=(.1, .1, .13, .97), tool=(.1, .12, .2, .95), row=(.16, .16, .2), card=(.17, .17, .21), track=(.05, .05, .08), dim=(.7, .75, .85), text=(1, 1, 1))


def rgba(c):
    c = P[c] if isinstance(c, str) else c
    return tuple(c) + (1.0,) if len(c) == 3 else tuple(c)


def skin(kind, x, y, w, h, color, header=0, line=0, flash=0, hover=0, pulse=0, shine=0):
    items.append(("skin", kind, x, y, w, h, rgba(color), header, line, flash, hover, pulse, shine))


def text(s, x, y, w, h, size, color="text", align="c", bold=True, spacing=0.0, gradient=None):
    items.append(("text", s, x, y, w, h, size, rgba(color), align, bold, spacing, gradient))


def button(s, x, y, w, h, role, size=26, **k):
    skin("Button", x, y, w, h, role, **k)
    text(s, x, y, w, h, size)


def window(title, x, y, w, h, color="window", header=90, size=48, flash=0, close=70, line=True, lap=.1):
    skin("Window", x, y, w, h, color, header=0 if OLD else header, line=1, flash=flash)
    if not OLD:
        skin("Lights", x, y, w, h, color, header=header, hover=lap, pulse=.9, shine=.8)
    text(title, x, y, w, header, size, spacing=0 if OLD else 0.04, gradient=None if OLD else ((1, 1, 1), (.72, .84, 1)))
    button("X", x + w - close - 14 * close / 70, y + 12 * close / 70, close, close, "neutral", close * .4)
    if line and OLD:
        items.append(("line", x + 30, y + header, w - 60))


def bar(x, y, w, h, t, color, track="track"):
    skin("Track", x, y, w, h, track)
    skin("Bar", x + 3, y + 3, (w - 6) * t, h - 6, color)


def ball(cx, cy, r, c):
    items.append(("ball", cx, cy, r, c))


def scene():
    # the Shop: tabs, tiles, detail panel
    x, y, w, h = 60, 150, 1010, 780
    window("SHOP", x, y, w, h)
    for i, (s, role) in enumerate([("Packs", "neutral"), ("Upgrades", "selected"), ("Operation", "neutral"), ("Consumables", "neutral")]):
        button(s, x + 26 + i * 242, y + 106, 232, 60, role, 28, hover=1 if i == 2 else 0, shine=.55 if i == 2 else 0)
    names = ["Power Click", "Block Hold", "Magnet", "Sprinkler", "Crystal", "Storage", "Recycler", "Ruby Pack", "Vacuum", "Kiln", "Funnel", "Hose"]
    cols = [(.95, .75, .2), (.3, .7, 1), (.9, .25, .3), (.2, .8, .9), (.75, .4, 1), (.7, .5, .3), (.3, .8, .4), (1, .2, .4), (.5, .55, .65), (1, .5, .15), (.4, .5, .95), (.3, .75, .6)]
    for i in range(12):
        tx, ty = x + 26 + (i % 4) * 158, y + 184 + (i // 4) * 188
        c = "row" if i != 1 else ((.24, .27, .40) if not OLD else (.27, .27, .34))
        skin("Box", tx, ty, 148, 178, c)
        ball(tx + 74, ty + 70, 42, cols[i])
        text(names[i], tx + 6, ty + 138, 136, 26, 17)
        if i in (0, 1, 5):
            skin("Bar" if not OLD else "Plain", tx + 10, ty + 171, 128, 4, (.3, .9, .45))
    dx, dw = x + 26 + 4 * 158 + 6, 320
    skin("Box", dx, y + 184, dw, 554, "row")
    skin("Inset", dx + 85, y + 200, 150, 150, (.1, .1, .13))
    ball(dx + 160, y + 275, 55, cols[1])
    text("BLOCK HOLD", dx + 16, y + 360, 288, 40, 28, align="l")
    text("Upgrade  -  Level 3 / 10", dx + 16, y + 398, 288, 24, 18, (.55, .8, 1), align="l")
    for i, s in enumerate(["Hold the mouse on a block to", "keep collecting it. Each level", "makes the hold 10% faster."]):
        text(s, dx + 16, y + 434 + i * 27, 288, 26, 19, "dim", align="l", bold=False)
    skin("Swatch" if not OLD else "Box", dx + 104, y + 541, 22, 22, (.95, .3, .35))
    text("1,250", dx + 136, y + 540, 100, 24, 24, align="l")
    button("-", dx + 16, y + 584, 56, 52, "neutral", 30)
    skin("Inset", dx + 80, y + 584, 160, 52, "track")
    text("1", dx + 80, y + 584, 160, 52, 26)
    button("+", dx + 248, y + 584, 56, 52, "neutral", 30)
    button("BUY", dx + 16, y + 654, 288, 66, "success", 34)

    # the Skills-like window on the right, opening (flash)
    x, y, w, h = 1110, 150, 750, 560
    window("SKILLS", x, y, w, h, flash=0, lap=.3)
    text("Training: Mining  Lv 12", x + 30, y + 104, 500, 50, 30, align="l")
    bar(x + 30, y + 160, w - 60, 26, .64, (.3, .8, .45) if OLD else (.16, .85, .55))
    for i, (n, l, c, t) in enumerate([("Mining", "Lv 12", (.95, .6, .2), .64), ("Foraging", "Lv 7", (.35, .85, .4), .3), ("Fishing", "Lv 4", (.25, .65, 1), .8), ("Mastery", "Lv 2", (.8, .4, 1), .12)]):
        cy = y + 206 + i * 82
        skin("Box", x + 30, cy, 320, 72, "card" if i else ((.16, .26, .44) if not OLD else (.2, .3, .5)))
        skin("Inset", x + 40, cy + 10, 52, 52, (.08, .09, .14))
        ball(x + 66, cy + 36, 18, c)
        text(n, x + 106, cy + 8, 150, 32, 24, align="l")
        text(l, x + 230, cy + 8, 108, 32, 20, "dim", align="r")
        bar(x + 106, cy + 46, 230, 14, t, c)
    skin("Box", x + 366, y + 206, w - 396, 318, "card")
    text("MINING", x + 386, y + 216, 200, 44, 34, align="l")
    text("Next up: Lv 13 at 2,400 XP", x + 386, y + 260, 300, 28, 20, "dim", align="l", bold=False)
    for i, s in enumerate(["Lv 5   Sharper pick", "Lv 10  Ore sense", "Lv 15  Deep veins"]):
        button(s, x + 382, y + 300 + i * 48, w - 428, 42, "neutral", 20)
    button("TRAIN", x + 386, y + 452, w - 436, 56, "success", 28, hover=0)

    # a small tool window, a dialog, a tooltip, HUD buttons
    x, y = 1110, 750
    window("POCKET", x, y, 340, 180, "tool", 56, 30, close=44, line=False, lap=.62)
    for i in range(4):
        skin("Inset", x + 22 + i * 76, y + 76, 68, 68, "track")
        ball(x + 56 + i * 76, y + 110, 24, cols[i * 2])
    x, y = 1490, 750
    skin("Window", x, y, 370, 180, "window")
    text("Quit to the title?", x, y + 18, 370, 50, 30)
    button("QUIT", x + 24, y + 96, 155, 58, "danger", 26)
    button("STAY", x + 191, y + 96, 155, 58, "neutral", 26)
    for i, (s, r) in enumerate([("Shop", "selected"), ("Inventory", "neutral"), ("Skills", "neutral"), ("Log", "neutral"), ("Toggles", "neutral")]):
        button(s, 60 + i * 206, 1000, 194, 58, r, 26, pulse=.4 if i == 0 else 0)
    skin("Box" if OLD else "Tip", 520, 700, 330, 84, (.05, .05, .08, .97))
    text("<Magnet>", 534, 710, 300, 28, 21, align="l")
    text("Pulls husks towards it.", 534, 740, 300, 28, 19, "dim", align="l", bold=False)
    skin("Track" if not OLD else "Inset", 1110, 1012, 750, 34, "track")
    skin("Bar" if not OLD else "Plain", 1113, 1015, 430, 28, (.35, .55, 1) if not OLD else (.3, .5, .9))
    text("Mastery  57%", 1110, 1012, 750, 34, 20)


# ---- the old look (the sprites as they were before the skin) ----
def old_sprite(kind, color):
    n, r, border = {"Window": (64, 18, 26), "Button": (48, 10, 14)}.get(kind, (32, 8, 12))
    c = (n - 1) / 2
    yy, xx = np.mgrid[0:n, 0:n]
    q = lambda v: np.maximum(np.abs(v - c) - (c - r), 0)
    d = np.sqrt(q(xx) ** 2 + q(yy) ** 2) - r
    depth, t = -d, yy / (n - 1)
    out = np.zeros((n, n, 4))
    out[..., 3] = np.clip(0.5 - d, 0, 1)
    if kind == "Window":
        body = np.array(color[:3])
        edge = body + (np.array([.45, .85, 1]) - body) * 0.8
        col = (body * 0.8)[None, None] + (body * 0.45)[None, None] * t[..., None]
        k = np.clip((depth - 1.2) / 0.8, 0, 1)[..., None]
        k2 = (0.35 * (1 - (depth - 2) / 2.5))[..., None]
        out[..., :3] = np.where((depth < 2)[..., None], edge + (col - edge) * k, np.where((depth < 4.5)[..., None], col + (edge - col) * k2, col))
        return out, border, (1, 1, 1, color[3])
    if kind == "Button":
        s = 0.7 + 0.3 * t
        s = np.where(depth < 2.2, 0.42 + (s - 0.42) * np.clip(depth - 1, 0, 1), np.where((depth < 5) & (t > .5), np.minimum(1.25, s + .22 * (1 - (depth - 2.2) / 2.8)), np.where((depth < 4) & (t < .35), s * .88, s)))
    elif kind in ("Inset", "Track"):
        s = np.where(depth < 1.6, 1.5 - t, (1.1 - .32 * t) * np.where(depth < 3.2, .9, 1))
    else:
        s = np.where(depth < 1.6, .55 + t, .8 + .28 * t)
    out[..., :3] = np.clip(s, 0, 1)[..., None]
    return out, border, color


def draw_old(kind, x, y, w, h, color):
    if kind in ("Bar", "Plain"):
        blend(int(y * SCALE), int(x * SCALE), lin(np.array(color[:3])), np.full((int(h * SCALE), int(w * SCALE)), color[3]))
        return
    tex, b, tint = old_sprite(kind, color)
    n = tex.shape[0]

    def axis(size):
        count = int(round(size * SCALE)); p = (np.arange(count) + 0.5) / SCALE; e = min(b, size / 2)
        return np.where(p < e, p * b / e, np.where(p > size - e, n - (size - p) * b / e, b + (p - e) / max(size - 2 * e, 1e-6) * (n - 2 * b)))
    u, v = np.meshgrid(axis(w), axis(h)[::-1])
    full = np.concatenate([lin(tex[..., :3]), tex[..., 3:]], -1)
    s = sample([full], u / n, v / n, 0)
    blend(int(y * SCALE), int(x * SCALE), s[..., :3] * lin(np.array(tint[:3])), s[..., 3] * tint[3])


def draw_text(s, x, y, w, h, size, color, align, bold, spacing, gradient):
    f = ImageFont.truetype(FONT + ("Inter-Bold.otf" if bold else "Inter-Regular.otf"), int(round(size * SCALE)))
    widths = [f.getlength(ch) + size * SCALE * spacing for ch in s]
    total = sum(widths) - size * SCALE * spacing if spacing else f.getlength(s)
    im = Image.new("L", (int(w * SCALE), int(h * SCALE)))
    d = ImageDraw.Draw(im)
    x0 = 0 if align == "l" else (w * SCALE - total) / (2 if align == "c" else 1)
    if spacing:
        for ch, cw in zip(s, widths):
            d.text((x0, h * SCALE / 2), ch, 255, f, "lm"); x0 += cw
    else:
        d.text((x0, h * SCALE / 2), s, 255, f, "lm")
    m = np.asarray(im) / 255.0
    rgb = lin(np.array(color[:3]))
    if gradient:
        t = np.clip((np.arange(m.shape[0]) / m.shape[0] - .5) * h / size + .5, 0, 1)[:, None, None]
        rgb = lin(np.array(gradient[0])) * (1 - t) + lin(np.array(gradient[1])) * t
    blend(int(y * SCALE), int(x * SCALE), rgb, m * color[3])


def draw_ball(cx, cy, r, c):
    x0, y0, n = int((cx - r) * SCALE), int((cy - r) * SCALE), int(2 * r * SCALE)
    yy, xx = (np.mgrid[0:n, 0:n] + .5) / n * 2 - 1
    d = np.sqrt(xx ** 2 + yy ** 2)
    light = np.clip(1.15 - .75 * np.sqrt((xx + .35) ** 2 + (yy + .4) ** 2), .15, 1.2)[..., None]
    blend(y0, x0, np.minimum(lin(np.array(c)) * light + .25 * np.clip(1 - 4 * np.sqrt((xx + .35) ** 2 + (yy + .4) ** 2), 0, 1)[..., None], 1), np.clip((1 - d) * r * SCALE, 0, 1))


def draw_line(x, y, w):
    n = int(w * SCALE)
    t = np.linspace(0, 1, n)[None, :, None]
    fade = np.clip(np.minimum(t, 1 - t) * 6, 0, 1)[..., 0]
    if OLD:
        blend(int(y * SCALE), int(x * SCALE), lin(np.array([.45, .85, 1])), np.repeat(fade * .5, 2 * SCALE, 0))
    else:
        blend(int(y * SCALE), int(x * SCALE), lin(np.array(A)) * (1 - t) + lin(np.array(B)) * t, np.repeat(fade * .9, 2 * SCALE, 0))


def background():
    yy, xx = np.mgrid[0:H * SCALE, 0:W * SCALE] / SCALE
    t = (yy / H)[..., None]
    frame[:] = lin(np.array([.30, .45, .62])) * (1 - t) + lin(np.array([.62, .70, .72])) * t
    floor = (yy > 640)[..., None]
    frame[:] = np.where(floor, lin(np.array([.28, .33, .36])) * (.8 + .4 * t), frame)


background()
scene()
if not OLD:
    lines = [" ".join(str(v) for v in (i[1], i[2], H - i[3] - i[5], i[4], i[5], *((1, 1, 1, i[6][3]) if i[1] in ("Window", "Lights") else i[6]), *i[6], *A, 1, *B, 1, *i[7:])) for i in items if i[0] == "skin"]
    atlas_file = os.path.join(HERE, ".cache", "atlas.bin")
    out = subprocess.run(["dotnet", os.path.join(HERE, ".cache/out/UiPreview.dll"), atlas_file], input="\n".join(lines), capture_output=True, text=True, check=True).stdout.split("\n")
    raw = np.fromfile(atlas_file, np.uint8).reshape(256, 512, 2) / 255.0
    raw[..., 0] = lin(raw[..., 0])
    levels, at = mips(raw), 0
for i in items:
    if i[0] == "text": draw_text(*i[1:])
    elif i[0] == "ball": draw_ball(*i[1:])
    elif i[0] == "line": draw_line(*i[1:])
    elif OLD: draw_old(*i[1:7])
    else:
        nv, nt = map(int, out[at].split()[1:])
        v = np.array([list(map(float, s.split())) for s in out[at + 1:at + 1 + nv]]) if nv else None
        tris = np.array(out[at + 1 + nv].split(), int).reshape(-1, 3) if nt else []
        at += 1 + nv + (1 if nt else 0)
        if nv == 0: continue
        pos = np.stack([v[:, 0], H - v[:, 1]], -1) * SCALE
        col = np.concatenate([np.round(lin(v[:, 4:7] / 255) * 255) / 255, v[:, 7:] / 255], -1)   # (Unity rounds the linear colours to 8 bits too)
        for tri in tris: triangle(pos[tri], v[tri, 2:4], col[tri], levels, (512, 256))
Image.fromarray((np.clip(gam(frame), 0, 1) * 255 + 0.5).astype(np.uint8)).save(OUT)
