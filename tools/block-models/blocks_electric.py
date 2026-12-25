"""Electrician: Wire, Battery, Capacitor, Resistor, Transistor, Fuse, Bulb."""
from kit import *

COPPER = lambda: metal(lin("#e08a4c"), 0.22, None, 0.35, 0.5)
STEEL = lambda: metal(lin("#c3cad4"), 0.24, None, 0.35, 0.5)

def ribbed(color, count=60.0, rough=0.45, axis="z"):
    """Black plastic with fine grip lines."""
    n = M("Ribbed"); r = n.range(n.sin(n.mul(getattr(n, axis), count)), -0.2, 0.5); f = n.fbm(9, 3); return n.done(n.tint(n.mix(shade(color, 0.45), color, r), f, 0.85, 1.12), 0, rough, normal=n.bump(r, 0.6, 0.008))

@block("Wire")
def wire(k):
    """A square spool wound full of copper wire, its loose end curling out."""
    n = M("Coil"); w = n.mul(n.add(n.z, 0.5), 21); fr = n.abs(n.sub(n.frac(w), 0.5)); row = n.math("FLOOR", w); h = n.math("SQRT", n.sat(n.sub(1.0, n.math("POWER", n.mul(fr, 2.0), 2.0)))); along = n.fbm(1.0, 3, 0.6, (5, 5, 60)); up = n.range(n.sub(n.frac(w), 0.5), -0.4, 0.5)
    c = n.mix(lin("#5a2510"), n.ramp(n.add(n.mul(up, 0.7), n.mul(along, 0.45)), [(0.15, lin("#a4511f")), (0.5, lin("#df8240")), (0.9, lin("#ffd0a0"))]), n.range(h, 0.15, 0.65)); coil = n.done(c, 0.5, 0.2, normal=n.bump(h, 1.0, 0.016))
    k.box((0, 0, 0), (0.86, 0.86, 0.72), coil, 0.10, low_seg=2)
    p = M("Flange"); r = p.math("SQRT", p.add(p.mul(p.x, p.x), p.mul(p.y, p.y))); f = p.fbm(10, 4); ring = p.range(p.abs(p.sub(r, 0.37)), 0.006, 0.014, 1, 0); c = p.mix(p.tint(lin("#2c3038"), f, 0.75, 1.3), lin("#f0b429"), p.mul(p.range(p.abs(p.sub(r, 0.315)), 0.016, 0.022, 1, 0), 0.9)); pl = p.done(p.mix(c, (0.01, 0.01, 0.012), ring), 0, 0.35, normal=p.bump(p.mul(ring, -1), 0.6, 0.01))
    for s in (-1, 1): k.box((0, 0, s * 0.435), (1.0, 1.0, 0.13), pl, 0.035, low_seg=2)
    st = STEEL(); k.turn([(0.0, 0.0), (0.125, 0.0), (0.125, 0.030), (0.175, 0.030), (0.195, 0.012), (0.195, -0.02)], (0, 0, 0.498), (0, 0, 1), st, seg=18)
    for a in range(4): an = math.radians(45 + a * 90); k.turn([(0.0, 0.016), (0.034, 0.012), (0.042, 0.0), (0.042, -0.01)], (math.cos(an) * 0.56, math.sin(an) * 0.56, 0.498), (0, 0, 1), st, seg=6)
    cu = COPPER(); k.tube([(0.18, -0.42, 0.22), (0.33, -0.47, 0.32), (0.42, -0.515, 0.44), (0.36, -0.46, 0.535), (0.20, -0.36, 0.530), (0.10, -0.24, 0.525), (0.22, -0.20, 0.530), (0.24, -0.30, 0.545), (0.10, -0.40, 0.535)], 0.021, cu, ring=6, steps=24)

def print_label(size, draw):
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0)); draw(ImageDraw.Draw(im), size); return im

@block("Battery", glow=(1.0, 0.6), husk=0.2)
def battery(k):
    """A chunky power cell: two terminals on top, a charge bar glowing between them; the lid is knocked loose."""
    n = M("Case"); f = n.fbm(8, 4); ln = n.range(n.abs(n.z), 0.0, 0.0); band = n.range(n.z, 0.045, 0.05); rib = n.mul(n.inv(band), n.range(n.sin(n.mul(n.add(n.x, n.y), 0.0)), 0, 1)); g = n.fbm(60, 2); c = n.mix(n.tint(lin("#20242c"), f, 0.75, 1.3), n.tint(lin("#74cf3a"), f, 0.85, 1.12), band); line = n.range(n.abs(n.sub(n.z, 0.045)), 0.008, 0.014, 1, 0); c = n.mix(c, lin("#e8edf0"), line)
    b = Image.new("RGBA", (512, 512), (0, 0, 0, 0)); d = ImageDraw.Draw(b); d.polygon([(292, 20), (96, 292), (236, 292), (200, 492), (416, 200), (270, 200)], fill=(245, 250, 235, 255)); img, a = n.decal(b, n.add(n.mul(n.x, 2.1), 0.5), n.add(n.mul(n.add(n.z, 0.215), 2.1), 0.5)); c = n.mix(c, img, n.mul(a, n.range(n.y, -0.44, -0.46, 0, 1)))
    k.box((0, 0, -0.06), (0.96, 0.96, 0.86), n.done(c, 0.05, 0.30, normal=n.bump(n.add(n.mul(g, 0.1), n.mul(line, 0.6)), 0.4, 0.008)), 0.06, low_seg=2)
    lid = k.part(pivot=(-0.40, 0.40, 0.36), move=(0, 0, 0.03), axis=(0.8, 1.0, 0), angle=-9, start=0.25, end=0.95); dk = smooth(lin("#2b303a"), 0.35, bump=0.2); k.box((0, 0, 0.385), (1.0, 1.0, 0.11), dk, 0.035, lid, low_seg=2)
    bar = M("Charge"); cell = bar.range(bar.abs(bar.sub(bar.frac(bar.mul(bar.add(bar.x, 0.30), 8.333)), 0.5)), 0.36, 0.41, 1, 0); hue = bar.ramp(bar.add(bar.x, 0.5), [(0.2, (0.85, 0.10, 0.01)), (0.45, (0.95, 0.62, 0.02)), (0.68, (0.20, 0.95, 0.06)), (0.85, (0.10, 0.95, 0.25))]); k.box((0, -0.26, 0.446), (0.62, 0.17, 0.02), bar.done(bar.mix((0.01, 0.012, 0.015), hue, bar.mul(cell, 0.5)), 0, 0.15, bar.mix((0, 0, 0), hue, cell)), 0.006, lid)
    for s, col, sign in ((-1, "#d8372b", True), (1, "#3b6fd6", False)):
        k.turn([(0.150, 0.0), (0.150, 0.026), (0.132, 0.038), (0.088, 0.038)], (s * 0.235, 0.14, 0.436), (0, 0, 1), smooth(lin(col), 0.3), lid, 16); k.turn([(0.088, 0.02), (0.088, 0.075), (0.074, 0.092), (0.0, 0.092)], (s * 0.235, 0.14, 0.436), (0, 0, 1), STEEL(), lid, 14)
        w = smooth(lin("#f4f4f2"), 0.4); k.box((s * 0.235, 0.355, 0.442), (0.115, 0.032, 0.014), w, 0.003, lid); sign and k.box((s * 0.235, 0.355, 0.442), (0.032, 0.115, 0.015), w, 0.003, lid)
    k.tube([(-0.235, 0.14, 0.50), (-0.30, 0.02, 0.535), (-0.46, -0.06, 0.50), (-0.515, -0.10, 0.36), (-0.500, -0.14, 0.16)], 0.026, smooth(lin("#c9281f"), 0.35), lid, 6, 9)

@block("Capacitor", husk=0.0)
def capacitor(k):
    """A fat blue capacitor: aluminium top scored with a cross (it bulges and splits), silver stripe, two legs."""
    n = M("Sleeve"); an = n.math("ARCTAN2", n.y, n.x); front = n.range(n.abs(n.add(n.x, 0.16)), 0.115, 0.125, 1, 0); front = n.mul(front, n.range(n.y, -0.3, -0.32, 0, 1)); f = n.fbm(7, 4); c = n.tint(lin("#2f6be0"), f, 0.82, 1.14); c = n.mix(c, lin("#d9e2ee"), front); mi = n.mul(front, n.mul(n.range(n.abs(n.add(n.x, 0.16)), 0.070, 0.078, 1, 0), n.range(n.abs(n.sub(n.frac(n.mul(n.z, 4.2)), 0.5)), 0.10, 0.12, 1, 0))); c = n.mix(c, lin("#25356b"), mi); sheen = n.range(n.sin(n.add(n.mul(an, 2), 1.0)), 0.80, 0.98); c = n.mix(c, lin("#8fb8ff"), n.mul(sheen, 0.30))
    def text(d, s): d.text((s / 2, s / 2), "1000 uF", font=ImageFont.load_default(s * 0.30), fill=(240, 246, 255, 255), anchor="mm")
    img, a = n.decal(print_label(512, text), n.add(n.mul(n.sub(n.x, 0.16), 2.2), 0.5), n.add(n.mul(n.sub(n.z, 0.06), 2.2), 0.5)); c = n.mix(c, img, n.mul(a, n.range(n.y, -0.2, -0.25, 0, 1)))
    sq = lambda r, z, m=5.0: [(r, z)]; body = n.done(c, 0, 0.22, normal=n.bump(n.fbm(3, 2), 0.05, 0.01))
    k.sculpt(lambda p: smax(smax(super_ball(np.concatenate([p[:, :2], p[:, 2:] * 0], 1), 0.478, 4.0), np.abs(p[:, 2] + 0.01) - 0.44, 0.045), 0.0 - super_ball(np.concatenate([p[:, :2] * 1.0, (p[:, 2:] - 0.56) * 2.6], 1), 0.40, 4.0), 0.012) + 0.022 * np.exp(-((p[:, 2] - 0.335) / 0.022) ** 2), None, body, tris=850, voxel=0.0095)
    al = metal(lin("#d3dae4"), 0.25, 0, 0.4, 0.55); inside = smooth(lin("#5c3a18"), 0.8, emit=(0.02, 0.01, 0.0)); k.box((0, 0, 0.29), (0.76, 0.76, 0.10), inside, 0.03)
    S = np.array([(0.2, 0.2, 0.38), (-0.2, 0.2, 0.38), (-0.2, -0.2, 0.38), (0.2, -0.2, 0.38)]); P = [k.part(pivot=(s[0] * 1.9, s[1] * 1.9, 0.38), move=(0, 0, 0.015), axis=np.cross([0, 0, 1], [s[0], s[1], 0]), angle=27, start=0.05 * i, end=0.95) for i, s in enumerate(S)]
    k.sculpt(lambda p: smax(super_ball(np.concatenate([p[:, :2], p[:, 2:] * 0], 1), 0.400, 4.0), np.abs(p[:, 2] - 0.375 - 0.075 * (1 - np.clip(length(p[:, :2]) / 0.45, 0, 1) ** 2)) - 0.016, 0.006), lambda p: -0.012 * smoothstep(0.018, 0.006, np.minimum(np.abs(p[:, 0]), np.abs(p[:, 1]))), al, tris=420, seeds=S, parts=P, warp=0.0, gap=0.002, round_=0.002, voxel=0.0075)
    for s in (-1, 1): k.tube([(s * 0.15, 0, -0.44), (s * 0.15, 0, -0.50)], 0.024, STEEL(), ring=6)

@block("Resistor", husk=0.0)
def resistor(k):
    """A stubby resistor standing on its lead: a ceramic barrel with its colour rings; it cracks open."""
    n = M("Ceramic"); f = n.fbm(9, 4); sp = n.range(n.fbm(44, 2), 0.62, 0.68); c = n.tint(lin("#d8b57c"), f, 0.84, 1.12); c = n.mix(c, lin("#a8804a"), n.mul(sp, 0.4)); cut = n.attr("cut")
    for x, w, col in ((-0.335, 0.052, "#7a3d18"), (-0.165, 0.046, "#e0261c"), (0.005, 0.046, "#f59a16"), (0.325, 0.052, "#e8c04a")): c = n.mix(c, lin(col), n.range(n.abs(n.sub(n.x, x)), w, w + 0.007, 1, 0))
    c = n.mix(c, n.mix(lin("#f3e6cc"), lin("#c9a97a"), n.fbm(20, 3)), cut); m = n.done(c, 0.0, n.mix(0.20, 0.8, cut), normal=n.bump(n.fbm(30, 3), 0.15, 0.005))
    def base(p): x = np.abs(p[:, 0]); r = 0.415 + 0.060 * smoothstep(0.20, 0.27, x); q = np.concatenate([p[:, 1:], p[:, :1] * 0], 1); return smax(super_ball(q, 0, 4.0) - r, x - 0.468, 0.07) * 0.85
    S = np.array([(-0.32, 0.05, 0.1), (0.02, -0.1, 0.25), (0.05, 0.1, -0.25), (0.34, -0.05, 0.1)]); k.sculpt(base, None, m, tris=1100, seeds=S, parts=k.burst(S, 0.050, 8), warp=0.05, gap=0.002, round_=0.003)
    st = STEEL()
    for s in (-1, 1): k.turn([(0.155, 0.0), (0.155, 0.022), (0.090, 0.035), (0.045, 0.036), (0.045, 0.062), (0.0, 0.064)], (s * 0.455, 0, 0), (s, 0, 0), st, seg=12)

@block("Transistor", glow=(1.0, 1.0))
def transistor(k):
    """A black chip with silver legs; the die shines through a window in its lid."""
    n = M("Epoxy"); f = n.fbm(70, 3, 0.75); blot = n.fbm(5, 3); r = n.math("SQRT", n.add(n.math("POWER", n.add(n.x, 0.31), 2.0), n.math("POWER", n.add(n.y, 0.31), 2.0))); dot = n.range(r, 0.036, 0.044, 1, 0); c = n.tint(n.mix(lin("#1f232c"), lin("#353b48"), n.range(f, 0.35, 0.65)), blot, 0.8, 1.2)
    def text(d, s): d.text((s / 2, s * 0.36), "PX-2N", font=ImageFont.load_default(s * 0.24), fill=(196, 205, 218, 235), anchor="mm"); d.text((s / 2, s * 0.62), "3904", font=ImageFont.load_default(s * 0.24), fill=(196, 205, 218, 235), anchor="mm")
    img, a = n.decal(print_label(512, text), n.add(n.mul(n.x, 1.35), 0.5), n.add(n.mul(n.add(n.z, 0.02), 1.35), 0.5)); c = n.mix(c, img, n.mul(a, n.range(n.y, -0.38, -0.40, 0, 1))); c = n.mix(c, lin("#0b0c10"), dot); k.box((0, 0, 0.0), (0.83, 0.83, 0.86), n.done(c, 0, 0.55, normal=n.bump(n.add(n.mul(f, 0.5), n.mul(dot, -1.2)), 0.4, 0.006)), 0.045, taper=0.03)
    st = STEEL(); q = 0.435
    for z in (0.24, -0.02, -0.28):
        for s in (-1, 1):
            for a in (0, 1): at = [s * q, 0, z]; size = [0.10, 0.17, 0.10]; (at.__setitem__(0, 0), at.__setitem__(1, s * q), size.__setitem__(0, 0.17), size.__setitem__(1, 0.10)) if a else None; [k.box(np.array(at) + (V(o, 0, 0) if a else V(0, o, 0)), size, st, 0.016) for o in (-0.25, 0.25) if not (a and s < 0)]
    for o in (-0.29, 0.0, 0.29): k.box((o, -q, -0.33), (0.13, 0.10, 0.27), st, 0.018)
    k.box((0, 0, 0.434), (0.52, 0.52, 0.03), metal(lin("#d9b45a"), 0.25, None, 0.3), 0.008)
    d = M("Die"); g, num = d.tiles(9, 0.10); gx = d.abs(d.x); e = d.mix(d.mix((0.02, 0.10, 0.30), (0.05, 0.55, 0.95), num), (0.55, 0.95, 1.0), d.range(num, 0.80, 0.86)); k.box((0, 0, 0.446), (0.42, 0.42, 0.03), d.done(d.mix((0.01, 0.02, 0.05), (0.08, 0.25, 0.45), g), 0.2, 0.15, d.mix((0.0, 0.02, 0.06), e, g), d.bump(g, 0.6, 0.006)), 0.004)
    au = metal(lin("#ffd873"), 0.2, None, 0.1)
    for i in range(12): s = (-1, 1)[i % 2]; o = (i // 4 - 1) * 0.13; a = (i // 2) % 2; p0, p1 = V(s * 0.195, o, 0.460), V(s * 0.240, o, 0.452); m = (p0 + p1) / 2 + V(0, 0, 0.022); pts = [p0, m, p1]; k.tube([p[[1, 0, 2]] if a else p for p in pts], 0.006, au, ring=4)

@block("Fuse", see=True, size=768, glow=(1.0, 0.0), husk=0.0)
def fuse(k):
    """A glass fuse: metal caps at both ends, a hot filament between them."""
    st, br = metal(lin("#cfd5de"), 0.22, None, 0.35, 0.5), metal(lin("#e0a24a"), 0.25, None, 0.3)
    for s in (-1, 1): k.box((s * 0.375, 0, 0), (0.25, 0.94, 0.94), st, 0.16, low_seg=2); k.box((s * 0.245, 0, 0), (0.035, 0.97, 0.97), br, 0.012, low_seg=1); k.turn([(0.0, 0.012), (0.15, 0.010), (0.17, -0.01)], (s * 0.495, 0, 0), (s, 0, 0), br, seg=14)
    k.box((0, 0, 0), (0.50, 0.86, 0.86), glass((0.75, 0.90, 1.0), 0.12, 0.5, 0.03, half=0.43, w=0.06, streaks=0.6, rim=(0.9, 0.97, 1)), 0.13, shell=True, low_seg=2)
    hot = smooth((1.0, 0.55, 0.18), 0.3, emit=(1.0, 0.42, 0.08), vary=0.1); pts = [(-0.30, 0, 0)] + [(-0.17 + 0.34 * t, 0.12 * math.cos(t * 6 * math.pi), 0.12 * math.sin(t * 6 * math.pi)) for t in np.linspace(0, 1, 29)] + [(0.30, 0, 0)]; k.tube(pts, 0.021, hot, ring=5)
    n = M("Amber"); k.ball((0, 0, 0), 0.052, smooth((1, 0.8, 0.4), 0.3, emit=(1.0, 0.70, 0.25)), seg=8)

@block("Bulb", see=True, size=768, glow=(1.0, 1.0), husk=0.0)
def bulb(k):
    """A light bulb: warm glass, a glowing filament, a brass screw foot."""
    def base(p): return smin(super_ball((p - V(0, 0, 0.055)) * V(1.0, 1.0, 1.04), 0.455, 3.4), sd_can(p, 0.255, 0.18, 0.05, (0, 0, -0.30)), 0.10)
    n = M("Bulb"); r = n.math("SQRT", n.add(n.mul(n.x, n.x), n.mul(n.y, n.y))); up = n.range(n.z, -0.35, 0.3); d = n.frac(n.mul(n.add(n.add(n.x, n.mul(n.y, 0.8)), n.mul(n.z, 0.9)), 1.2)); s = n.mul(n.add(n.mul(n.range(d, 0.60, 0.67), n.range(d, 0.76, 0.79, 1, 0)), n.mul(n.range(d, 0.83, 0.85), n.range(d, 0.88, 0.90, 1, 0))), n.range(r, 0.46, 0.30)); c = n.mix(lin("#ffe59a"), (1, 1, 1), s)
    k.sculpt(base, None, n.done(c, 0, 0.04, n.mix((0.20, 0.12, 0.02), (0.16, 0.10, 0.02), n.range(r, 0.0, 0.42)), alpha=n.add(n.add(0.15, n.mul(s, 0.35)), n.mul(n.range(r, 0.26, 0.47), 0.34))), tris=900, shell=True, voxel=0.0095, soft=2)
    br = metal(lin("#d9a648"), 0.25, None, 0.3); prof = [(0.0, -0.045), (0.10, -0.045), (0.13, 0.0)]
    for i in range(4): z = 0.012 + i * 0.045; prof += [(0.265, z), (0.290, z + 0.016), (0.265, z + 0.034)]
    k.turn(prof + [(0.275, 0.205), (0.20, 0.21)], (0, 0, -0.455), (0, 0, 1), br, seg=20); st = metal(lin("#aab2bc"), 0.3); hot = smooth((1, 0.85, 0.5), 0.3, emit=(1.0, 0.72, 0.25), vary=0.05)
    k.turn([(0.085, 0.0), (0.060, 0.12), (0.035, 0.18), (0.0, 0.19)], (0, 0, -0.25), (0, 0, 1), smooth((0.75, 0.85, 0.85), 0.1), seg=10)
    for s in (-1, 1): k.tube([(s * 0.03, 0, -0.10), (s * 0.10, 0, 0.02), (s * 0.19, 0, 0.13)], 0.010, st, ring=4)
    k.tube([(-0.19 + 0.38 * t, 0.070 * math.cos(t * 10 * math.pi), 0.13 + 0.070 * math.sin(t * 10 * math.pi) + 0.07 * math.sin(math.pi * t)) for t in np.linspace(0, 1, 41)], 0.027, hot, ring=5)
