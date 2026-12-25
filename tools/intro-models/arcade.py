"""The studio intro's arcade cabinet (and the coin) -> Assets/Resources/IntroModels/Arcade.*. Blender axes: foot of the cabinet at 0, front to -Y.
The game draws the screen (16:9, SCREEN_W x SCREEN_H at SCREEN), the marquee's name, the bulbs and the START blink: empty nodes mark their places."""
from rig import *
import random
from alien import ball, rounded, torus
from PIL import ImageFont

SCREEN, SCREEN_W, SCREEN_H = (0.0, -0.172, 1.3), 0.8, 0.45
SLOT = (-0.07, -0.19, 0.62)
START1, START2 = (-0.058, -0.452, 1.012), (0.058, -0.452, 1.012)
STICKS = ((-0.355, -0.33), (0.115, -0.33))
BUTTONS = ([(-0.245, -0.335), (-0.172, -0.300), (-0.095, -0.305)], [(0.228, -0.335), (0.302, -0.300), (0.385, -0.305)])
PROFILE = [(-0.17, 0.0), (-0.17, 0.86), (-0.53, 0.925), (-0.535, 1.0), (-0.225, 1.06), (-0.21, 1.62), (-0.33, 1.665), (-0.33, 1.90), (-0.25, 1.975),
           (0.46, 1.975), (0.65, 1.78), (0.65, 0.0)]                                 # the side panel's outline (y, z)

PURPLE, PINK, CYAN, YELLOW = lin("#2b1766"), lin("#ff3fb4"), lin("#22e6ff"), lin("#ffd23a")

# ---------------------------------------------------------------- painted pictures

def side_art():
    """Pixel art for the side panels, drawn small and blown up: (y -0.54..0.66, z 0..2)."""
    w, h = 60, 100
    img = Image.new("RGBA", (w, h)); d = ImageDraw.Draw(img); rnd = random.Random(5)
    for y in range(h):
        t = y / (h - 1); d.line([(0, y), (w, y)], fill=(int(28 + 34 * t), int(10 + 6 * t), int(74 + 40 * (1 - t)), 255))
    for _ in range(130):
        x, y = rnd.randrange(w), rnd.randrange(h); d.point((x, y), fill=rnd.choice([(255, 255, 255, 255), (150, 190, 255, 255), (255, 170, 230, 255)]))
    for k, colour in enumerate(((34, 230, 255), (255, 63, 180), (255, 210, 58))):       # three speed stripes climbing to the back
        y = 74 + k * 7
        d.polygon([(0, y), (w, y - 30), (w, y - 26), (0, y + 4)], fill=colour + (255,))
    # a ringed planet
    d.ellipse([22, 17, 46, 41], fill=(255, 140, 60, 255)); d.ellipse([22, 17, 42, 37], fill=(255, 176, 78, 255)); d.ellipse([26, 20, 34, 27], fill=(255, 222, 140, 255))
    d.arc([14, 23, 54, 37], 0, 180, fill=(120, 245, 255, 255), width=2); d.arc([14, 23, 54, 37], 180, 215, fill=(120, 245, 255, 255), width=2); d.arc([14, 23, 54, 37], 325, 360, fill=(120, 245, 255, 255), width=2)
    for x, y, s, c in ((8, 12, 5, (90, 235, 110)), (10, 44, 4, (255, 80, 100)), (47, 55, 6, (70, 150, 255))):   # little game blocks with a lit top
        d.rectangle([x, y, x + s, y + s], fill=c + (255,)); d.rectangle([x, y, x + s, y + 1], fill=tuple(min(255, v + 90) for v in c) + (255,)); d.line([(x + s, y), (x + s, y + s)], fill=tuple(v // 2 for v in c) + (255,))
    return img.resize((w * 10, h * 10), Image.NEAREST)

def deck_art():
    """The control deck from above: (x -0.48..0.48, y -0.52..-0.15)."""
    W, H = 1152, 444; img = Image.new("RGBA", (W, H), (24, 12, 60, 255)); d = ImageDraw.Draw(img); rnd = random.Random(9)
    px = lambda x, y: ((x + 0.48) / 0.96 * W, H - (y + 0.52) / 0.37 * H)
    for gx in range(0, W, 48): d.line([(gx, 0), (gx, H)], fill=(52, 30, 112, 255), width=3)
    for gy in range(0, H, 48): d.line([(0, gy), (W, gy)], fill=(52, 30, 112, 255), width=3)
    for _ in range(90):
        x, y = rnd.randrange(W), rnd.randrange(H); s = rnd.choice((4, 6, 9)); d.rectangle([x, y, x + s, y + s], fill=rnd.choice([(255, 255, 255, 255), (34, 230, 255, 255), (255, 63, 180, 255)]))
    def ring(at, r, colour, width=8):
        x, y = px(*at); d.ellipse([x - r, y - r, x + r, y + r], outline=colour, width=width)
    for p, (stick, colour) in enumerate(zip(STICKS, ((255, 63, 180, 255), (34, 230, 255, 255)))):
        ring(stick, 66, colour, 12); ring(stick, 86, (255, 210, 58, 255), 5)
        for b in BUTTONS[p]: ring(b, 41, colour)
        x, y = px(stick[0], -0.467); d.text((x, y), ("1P", "2P")[p], font=ImageFont.load_default(size=44), fill=colour, anchor="mm")
    for s in (START1, START2): ring(s[:2], 31, (255, 255, 255, 255), 6)
    x, y = px(0.0, -0.20); d.text((x, y), "START", font=ImageFont.load_default(size=40), fill=(255, 210, 58, 255), anchor="mm")
    return img

def bezel_art():
    """The black surround of the screen: (x -0.48..0.48, z 1.04..1.62)."""
    W, H = 960, 580; img = Image.new("RGBA", (W, H), (8, 7, 16, 255)); d = ImageDraw.Draw(img)
    px = lambda x, z: ((x + 0.48) / 0.96 * W, H - (z - 1.04) / 0.58 * H)
    for side in (-1, 1):
        for k, colour in enumerate(((255, 63, 180, 255), (255, 210, 58, 255), (34, 230, 255, 255))):
            x = side * (0.443 + k * 0.011); d.line([px(x, 1.09), px(x, 1.40 - k * 0.04)], fill=colour, width=6)
    f = ImageFont.load_default(size=26)
    d.text(px(-0.22, 1.057), "1 PLAYER", font=f, fill=(255, 210, 58, 255), anchor="mm"); d.text(px(0.22, 1.057), "2 PLAYERS", font=f, fill=(34, 230, 255, 255), anchor="mm")
    d.text(px(0.0, 1.57), "\u2022  INSERT COIN TO PLAY  \u2022", font=ImageFont.load_default(size=22), fill=(150, 140, 200, 255), anchor="mm")
    return img

def marquee_art():
    """The lit sign behind the name: a sunburst."""
    W, H = 1024, 220; img = Image.new("RGBA", (W, H), (255, 176, 36, 255)); d = ImageDraw.Draw(img)
    cx, cy = W / 2, H / 2
    for k in range(28):
        a, b = k / 28 * math.tau, (k + 0.5) / 28 * math.tau
        d.polygon([(cx, cy), (cx + 900 * math.cos(a), cy + 900 * math.sin(a)), (cx + 900 * math.cos(b), cy + 900 * math.sin(b))], fill=(255, 205, 70, 255))
    glow = Image.new("L", (W, H), 0); ImageDraw.Draw(glow).ellipse([cx - 420, cy - 130, cx + 420, cy + 130], fill=255); glow = glow.filter(ImageFilter.GaussianBlur(70))
    img = Image.composite(Image.new("RGBA", (W, H), (255, 244, 190, 255)), img, glow); d = ImageDraw.Draw(img)
    for x, y, r in ((60, 50, 22), (964, 60, 16), (92, 168, 13), (930, 160, 22)):
        d.polygon([(x + (r if i % 2 == 0 else r * 0.3) * math.cos(i * math.pi / 4), y + (r if i % 2 == 0 else r * 0.3) * math.sin(i * math.pi / 4)) for i in range(8)], fill=(255, 63, 140, 255))
    d.rectangle([0, 0, W, 12], fill=(255, 63, 180, 255)); d.rectangle([0, H - 12, W, H], fill=(34, 210, 255, 255))
    return img

# ---------------------------------------------------------------- materials

def painted(name, img, u, v, rough=0.28, glow=0.0, base=None, metalness=0.0, where=None):
    """A lacquered surface with a picture on it (u, v = functions of the material giving 0..1)."""
    n = M(name); c, a = n.decal(img, u(n), v(n))
    if base is not None: c = n.mix(base, c, a if where is None else n.mul(a, where(n)))
    c = n.tint(c, n.fbm(3.0, 3), 0.94, 1.05)
    return n.done(c, metalness, n.add(rough, n.mul(n.fbm(8, 3), 0.08)), n.mix((0, 0, 0), c, glow) if glow else (0, 0, 0), n.bump(n.fbm(90, 2), 0.04, 0.003))

def flat(name, color, rough=0.45, glow=0.0, metalness=0.0):
    n = M(name); return n.done(color, metalness, rough, tuple(min(1.0, v * glow) for v in color) if glow else (0, 0, 0))

def grille_material():
    n = M("Grille"); fx = n.abs(n.sub(n.frac(n.mul(n.x, 62)), 0.5)); fz = n.abs(n.sub(n.frac(n.mul(n.z, 62)), 0.5))
    d = n.math("SQRT", n.add(n.mul(fx, fx), n.mul(fz, fz))); hole = n.range(d, 0.26, 0.36, 1, 0)
    c = n.mix(lin("#3a3650"), lin("#020203"), hole)
    return n.done(c, n.mix(0.5, 0.0, hole), n.range(hole, 0, 1, 0.35, 0.8), normal=n.bump(n.mul(hole, -1.0), 0.8, 0.006))

# ---------------------------------------------------------------- shapes

def prism(outline, x0, x1, mat, bevel=0.006):
    """A (y, z) outline pushed from x0 to x1."""
    n = len(outline); v = [(x0, y, z) for y, z in outline] + [(x1, y, z) for y, z in outline]
    fs = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)]
    ob = new_mesh("prism", v, fs, mat); fix_normals(ob)
    if bevel: modify(ob, "BEVEL", width=bevel, segments=2, limit_method="ANGLE", angle_limit=math.radians(30), harden_normals=True)
    return ob

def slab(x0, x1, y0, y1, z0, z1, mat, bevel=0.006):
    return rounded(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), ((x1 - x0) / 2, (y1 - y0) / 2, (z1 - z0) / 2), bevel, mat, 2)

def disc(at, r, height, mat, axis=(0, 0, 1), bevel=0.004, seg=28):
    """A short cylinder with rounded rims, standing from 'at' along 'axis'."""
    b = min(bevel, r * 0.5, height * 0.5)
    return lathe_mesh([(0, 0), (r - b, 0), (r, b), (r, height - b), (r - b, height), (0, height)], at, axis, mat, seg)

def deck_z(y): return 1.0 + (y + 0.52) / 0.37 * 0.055                                  # the deck's top: rises to the back

# ---------------------------------------------------------------- the cabinet

def build():
    reset(); ALL.clear()
    m = Model("Arcade", seed=23)
    cab = m.node("Cabinet")
    lacquer = flat("Lacquer", PURPLE, 0.26)
    art = side_art()
    side_mat = painted("Side", art, lambda n: n.mul(n.add(n.y, 0.54), 1 / 1.2), lambda n: n.mul(n.z, 0.5), 0.24, 0.10, PURPLE)
    pink = flat("Molding", PINK, 0.18, 0.55)
    black = flat("Black", lin("#0b0a14"), 0.5)
    steel = metal(lin("#9c9fb0"), rough=0.3, brushed=0, wear=0.25, dark=0.7, bump=0.1)
    chrome = metal(lin("#e4e8f4"), rough=0.14, wear=0.15, dark=0.8, bump=0.05)

    for sx in (-1, 1):                                                                 # side panels and their pink T-moulding
        m.add(cab, prism(PROFILE, sx * 0.478, sx * 0.532, side_mat), weight=1.5 if sx < 0 else 0.6)
        edge = [(sx * 0.505, y, z) for y, z in PROFILE[:-2]] + [(sx * 0.505, 0.65, 1.78), (sx * 0.505, 0.65, 0.02)]
        P = []
        for a, b in zip(edge, edge[1:]): P += [np.array(a) + (np.array(b) - np.array(a)) * t for t in np.linspace(0, 1, 6)[:-1]]
        m.add(cab, tube_mesh(P + [np.array(edge[-1])], 0.0165, pink, 10), weight=0.35)

    # the body between them
    m.add(cab, slab(-0.48, 0.48, -0.15, 0.62, 0.0, 0.93, lacquer), weight=0.7)
    m.add(cab, slab(-0.48, 0.48, -0.14, 0.62, 0.93, 1.66, lacquer), weight=0.3)
    m.add(cab, slab(-0.48, 0.48, -0.20, 0.50, 1.885, 1.955, lacquer), weight=0.5)
    m.add(cab, slab(-0.48, 0.48, -0.16, 0.60, 1.66, 1.89, black), weight=0.2)

    # the bezel round the screen: four strips, their front at y -0.170
    bez = painted("Bezel", bezel_art(), lambda n: n.mul(n.add(n.x, 0.48), 1 / 0.96), lambda n: n.mul(n.sub(n.z, 1.04), 1 / 0.58), 0.18)
    hw, hh = SCREEN_W / 2, SCREEN_H / 2; z = SCREEN[2]
    for x0, x1, z0, z1 in ((-0.48, 0.48, 1.04, z - hh), (-0.48, 0.48, z + hh, 1.615), (-0.48, -hw, z - hh, z + hh), (hw, 0.48, z - hh, z + hh)):
        m.add(cab, slab(x0, x1, -0.170, -0.14, z0, z1, bez, 0.002), weight=1.7)
    m.add(cab, slab(-hw, hw, -0.150, -0.138, z - hh, z + hh, black, 0.001), weight=0.1)

    neon = m.node("Neon")                                                              # a glowing tube round the screen, corners rounded
    cyan = flat("Neon", CYAN, 0.2, 1.0)
    path, rx, rz, r = [], 0.428, 0.247, 0.035
    for cx, cz, a0 in ((rx - r, rz - r, 0), (-rx + r, rz - r, 90), (-rx + r, -rz + r, 180), (rx - r, -rz + r, 270)):
        path += [(cx + r * math.cos(math.radians(a0 + a)), -0.175, z + cz + r * math.sin(math.radians(a0 + a))) for a in range(0, 91, 15)]
    m.add(neon, tube_mesh(path, 0.0068, cyan, 10, closed=True), weight=0.5)

    # speaker strip above the screen
    m.add(cab, slab(-0.48, 0.48, -0.185, -0.14, 1.615, 1.668, black, 0.008), weight=0.6)
    grille = grille_material()
    for sx in (-1, 1):
        m.add(cab, slab(sx * 0.26 - 0.15, sx * 0.26 + 0.15, -0.192, -0.18, 1.622, 1.661, grille, 0.004), weight=1.4)
        for x in (sx * 0.43, sx * 0.09): m.add(cab, disc((x, -0.184, 1.641), 0.008, 0.008, chrome, (0, -1, 0), seg=14), weight=0.3)

    # the marquee: lit sign in a dark frame, bulb sockets all round
    marquee = m.node("Marquee")
    sign = painted("Sign", marquee_art(), lambda n: n.mul(n.add(n.x, 0.45), 1 / 0.9), lambda n: n.mul(n.sub(n.z, 1.70), 1 / 0.16), 0.2, 0.85)
    m.add(marquee, slab(-0.45, 0.45, -0.30, -0.16, 1.70, 1.86, sign, 0.006), weight=1.5)
    frame = flat("Frame", lin("#17102f"), 0.25)
    for x0, x1, z0, z1 in ((-0.48, 0.48, 1.668, 1.70), (-0.48, 0.48, 1.86, 1.895), (-0.48, -0.45, 1.70, 1.86), (0.45, 0.48, 1.70, 1.86)):
        m.add(marquee, slab(x0, x1, -0.315, -0.16, z0, z1, frame, 0.006), weight=0.8)
    bulbs = [(-0.44 + i * 0.11, 1.878) for i in range(9)] + [(0.465, 1.82), (0.465, 1.74)] + [(0.44 - i * 0.11, 1.684) for i in range(9)] + [(-0.465, 1.74), (-0.465, 1.82)]
    for i, (x, bz) in enumerate(bulbs):
        m.add(marquee, torus_y((x, -0.317, bz), 0.0135, 0.0045, chrome), weight=0.3)
        m.node("Bulb%02d" % i, (x, -0.320, bz))

    # the control deck
    deck = m.node("Deck")
    deck_mat = painted("Deck", deck_art(), lambda n: n.mul(n.add(n.x, 0.48), 1 / 0.96), lambda n: n.mul(n.add(n.y, 0.52), 1 / 0.37), 0.2, 0.12)
    m.add(deck, prism([(-0.14, 0.90), (-0.515, 0.93), (-0.525, deck_z(-0.525) - 0.008), (-0.515, deck_z(-0.515)), (-0.14, deck_z(-0.14))], -0.48, 0.48, deck_mat, 0.006), weight=1.9)
    m.add(deck, tube_mesh([(-0.485, -0.522, 0.962), (0.485, -0.522, 0.962)], 0.017, pink, 12), weight=0.4)
    for p, (sx_, sy_) in enumerate(STICKS):
        base = (sx_, sy_, deck_z(sy_) - 0.004)
        m.add(deck, disc(base, 0.046, 0.014, black), weight=0.8)
        stick = m.node("Stick" + ("L", "R")[p], base)
        m.add(stick, tube_mesh([(sx_, sy_, base[2]), (sx_, sy_, base[2] + 0.058)], 0.0105, chrome, 12), weight=0.5)
        m.add(stick, ball((sx_, sy_, base[2] + 0.075), 0.031, flat("Knob", lin("#ff2f4f") if p == 0 else lin("#2f8bff"), 0.14), 24), weight=0.9)
    colours = (lin("#ff2f4f"), lin("#ffd21f"), lin("#2f8bff"))
    for p in range(2):
        for k, (bx, by) in enumerate(BUTTONS[p]):
            at = (bx, by, deck_z(by) - 0.004)
            m.add(deck, disc(at, 0.031, 0.012, chrome), weight=0.5)
            m.add(deck, disc((at[0], at[1], at[2] + 0.008), 0.0235, 0.022, flat("Push", colours[k], 0.15, 0.12), bevel=0.01), weight=0.9)
    white = flat("StartCap", lin("#e9ecf5"), 0.18)
    for i, s in enumerate((START1, START2)):
        base = (s[0], s[1], deck_z(s[1]) - 0.004)
        m.add(deck, disc(base, 0.027, 0.010, chrome), weight=0.5)
        cap_ = m.node("Start%d" % (i + 1), (s[0], s[1], base[2] + 0.006))
        m.add(cap_, disc((s[0], s[1], base[2] + 0.006), 0.020, 0.020, white, bevel=0.009), weight=0.8)

    # the coin door
    door = m.node("CoinDoor")
    plate = metal(lin("#73768a"), rough=0.34, brushed=2, wear=0.3, dark=0.65, bump=0.1)
    m.add(door, slab(-0.17, 0.17, -0.176, -0.14, 0.40, 0.73, plate, 0.012), weight=1.2)
    red = flat("SlotGlow", lin("#ff4a2a"), 0.3, 1.0)
    for sx in (-1, 1):
        x = sx * 0.07
        m.add(door, slab(x - 0.042, x + 0.042, -0.186, -0.17, 0.585, 0.665, black, 0.008), weight=1.4)
        m.add(door, slab(x - 0.0085, x + 0.0085, -0.1885, -0.18, 0.595, 0.655, red, 0.002), weight=0.8)
        m.add(door, slab(x - 0.031, x + 0.031, -0.186, -0.17, 0.455, 0.51, black, 0.01), weight=0.8)
        m.add(door, slab(x - 0.022, x + 0.022, -0.189, -0.183, 0.462, 0.474, chrome, 0.004), weight=0.5)
    for x in (-0.145, 0.145):
        for zz in (0.43, 0.70): m.add(door, disc((x, -0.174, zz), 0.010, 0.009, chrome, (0, -1, 0), seg=14), weight=0.4)
    m.add(door, disc((0.0, -0.174, 0.555), 0.016, 0.012, chrome, (0, -1, 0), seg=18), weight=0.5)
    m.add(door, slab(-0.002, 0.002, -0.1875, -0.183, 0.546, 0.564, black, 0.001), weight=0.3)

    # kick plate and its stripe
    m.add(cab, slab(-0.49, 0.49, -0.185, -0.14, 0.0, 0.135, steel, 0.008), weight=1.0)
    for i in range(9): m.add(cab, disc((-0.44 + i * 0.11, -0.184, 0.118), 0.0075, 0.007, chrome, (0, -1, 0), seg=12), weight=0.25)
    m.add(cab, slab(-0.48, 0.48, -0.170, -0.14, 0.145, 0.16, pink, 0.003), weight=0.3)

    # the coin (its own root: the performance flies it about)
    coin = m.node("Coin", (0, 0, 0))
    gold = metal(lin("#ffc330"), rough=0.22, wear=0.2, dark=0.75, bump=0.1, metalness=0.5, emit=0.07)
    bright = flat("CoinStar", lin("#fff0a0"), 0.2, 0.35, 0.4)
    R = 0.066
    m.add(coin, disc((0, -0.007, 0), R, 0.014, gold, (0, 1, 0), 0.004, 36), weight=1.6)
    for yy in (-0.0088, 0.0088):
        m.add(coin, tube_mesh([(0.8 * R * math.cos(a), yy, 0.8 * R * math.sin(a)) for a in np.linspace(0, math.tau, 36, endpoint=False)], 0.0052, gold, 8, closed=True), weight=0.6)
        pts = [(math.cos(math.pi / 2 + i * math.pi / 5) * R * (0.54 if i % 2 == 0 else 0.24), yy * 1.05, math.sin(math.pi / 2 + i * math.pi / 5) * R * (0.54 if i % 2 == 0 else 0.24)) for i in range(10)]
        star = new_mesh("star", pts + [(0, yy * 1.25, 0)], [(i, (i + 1) % 10, 10) for i in range(10)], bright, smooth=False)
        if star.data.polygons[0].normal[1] * yy < 0: star.data.flip_normals()
        m.add(coin, star, weight=1.0)

    # places the game needs
    m.node("Screen", SCREEN); m.node("MarqueeText", (0, -0.304, 1.78)); m.node("Slot", SLOT)

    m.finish(2048, hidden=True, ao=0.7, quality=88)

def torus_y(at, R, r, mat):
    t = np.linspace(0, math.tau, 16, endpoint=False)
    return tube_mesh(np.stack([R * np.cos(t), 0 * t, R * np.sin(t)], 1) + np.asarray(at, float), r, mat, 6, closed=True)

if __name__ == "__main__":
    build()
