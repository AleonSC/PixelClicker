"""The rares: seven Dragon Cubes, three God Cubes, six Prime Cubes + the Prime Cubelette, the Golden Snitch and the relics (Golden Axe, Market Charm).
The game keeps adding its own effects (lightning, flames, sun, mist, wings)."""
from kit import *

GOLD = lambda rough=0.2, emit=0.10: polished(lin("#c97a10"), lin("#ffc83a"), lin("#fff0a8"), rough, emit)

def polished(dark, mid, light, rough=0.2, emit=0.10, half=0.5):
    """Polished metal with its reflections painted in: light from above, a bright horizon band."""
    n = M("Polished"); f = n.fbm(3, 3, 0.5, distort=0.6); s = n.fbm(40, 3, 0.7); d = n.add(n.mul(n.z, 0.55), n.add(n.mul(n.y, 0.35), n.mul(n.x, -0.22))); h = n.add(n.add(0.5, d), n.add(n.mul(n.sub(f, 0.5), 0.55), n.mul(n.sub(s, 0.5), 0.10))); c = n.ramp(h, [(0.12, shade(dark, 0.6)), (0.38, dark), (0.58, mid), (0.76, light), (0.88, mid), (1.0, light)])
    return n.done(c, 0.5, n.add(rough - 0.05, n.mul(s, 0.10)), n.mix((0, 0, 0), mid, emit), n.bump(s, 0.10, 0.004))

def wire_cube(k, q, t, mat, bevel=0.012, corner=None, corner_mat=None, part=0, low_seg=1):
    """The twelve edges of a cube (and eight corner blocks if wanted)."""
    L = 2 * q - t if corner is None else 2 * q - corner
    for a in range(3):
        for s1 in (-1, 1):
            for s2 in (-1, 1): at = [s1 * q, s2 * q]; at.insert(a, 0); size = [t, t]; size.insert(a, L + (t * 2 if corner is None else 0.01)); k.box(at, size, mat, bevel, part, low_seg=low_seg)
    if corner:
        for x in (-1, 1):
            for y in (-1, 1):
                for z in (-1, 1): k.box((x * q, y * q, z * q), (corner,) * 3, corner_mat or mat, bevel * 1.5, part)

# ---------------------------------------------------------------- the Dragon Cubes: n small cubes in amber glass

STARS = {1: [(0, 0)], 2: [(-.13, -.09), (.13, .09)], 3: [(-.15, -.11), (.15, -.11), (0, .15)], 4: [(-.14, -.14), (.14, -.14), (-.14, .14), (.14, .14)], 5: [(0, 0), (-.19, -.17), (.19, -.17), (-.19, .17), (.19, .17)],
         6: [(-.13, -.21), (.13, -.21), (-.13, 0), (.13, 0), (-.13, .21), (.13, .21)], 7: [(0, 0), (-.13, -.21), (.13, -.21), (-.24, 0), (.24, 0), (-.13, .21), (.13, .21)]}

def dragon(count):
    def make(k):
        n = M("Amber"); e = n.edge(0.10); r = n.math("SQRT", n.add(n.mul(n.x, n.x), n.add(n.mul(n.y, n.y), n.mul(n.z, n.z)))); d = n.frac(n.mul(n.add(n.add(n.x, n.mul(n.y, 0.8)), n.mul(n.z, 0.9)), 1.25)); f = n.fbm(2.4, 4, 0.55, distort=1.4); s = n.mul(n.add(n.mul(n.range(d, 0.10, 0.18), n.range(d, 0.30, 0.34, 1, 0)), n.mul(n.range(d, 0.39, 0.42), n.range(d, 0.47, 0.49, 1, 0))), 0.55)
        c = n.mix(n.mix(lin("#ff8a12"), lin("#ffc04a"), f), lin("#ffe2a0"), n.max(n.mul(e, 0.85), s)); m = n.done(c, 0, 0.03, n.mix((0.16, 0.055, 0.004), (0.55, 0.26, 0.04), e), n.bump(f, 0.05, 0.01), n.add(n.add(0.26, n.mul(f, 0.10)), n.max(n.mul(e, 0.45), n.mul(s, 0.45)))); k.box((0, 0, 0), (1, 1, 1), m, 0.085, low_seg=2, shell=True)
        red = polished(lin("#7a0d06"), lin("#d3260f"), lin("#ff8a5c"), 0.15, 0.30); size = 0.185 if count < 5 else 0.150
        for i, (x, y) in enumerate(STARS[count]): k.box((x, y, 0.16 + 0.05 * math.sin(i * 2.1)), (size,) * 3, red, 0.022, turn=(14 * math.sin(i * 1.7), 14 * math.cos(i * 2.3), 45 if count == 1 else 20 * math.sin(i * 3.1 + 1)))
        k.ball((0, 0, -0.18), (0.30, 0.30, 0.18), smooth(lin("#ff9a1e"), 0.6, emit=(0.50, 0.17, 0.01)), seg=12); g = smooth((1, 0.85, 0.5), 0.2, emit=(1.0, 0.62, 0.20))
        for i in range(12): k.ball(k.rng.uniform(-0.38, 0.38, 3), k.rng.uniform(0.007, 0.014), g, seg=4)
    make.__doc__ = f"Amber glass with {count} small red cube(s) inside."; return make
for _i in range(1, 8): block(f"DragonCube{_i}", size=512, see=True, flat=True, glow=(0.9, 0.9))(dragon(_i))

# ---------------------------------------------------------------- the God Cubes

@block("GodSlifer", see=True, size=1024, glow=(1.0, 1.0))
def slifer(k):
    """The red dragon: scales coiling round a glass cube of storm light, gold claws holding its corners."""
    k.box((0, 0, 0), (0.86, 0.86, 0.86), glass((0.45, 0.008, 0.010), 0.38, 0.7, 0.04, half=0.43, w=0.10, streaks=0.30, rim=(1.0, 0.20, 0.10), emit=(0.22, 0.010, 0.006)), 0.04, shell=True, low_seg=2)
    core = smooth((1, 0.85, 0.5), 0.3, emit=(1.0, 0.62, 0.22), vary=0.2); k.ball((0, 0, 0), 0.10, core, seg=10)
    for i in range(8): e = V(*[(1 if i >> b & 1 else -1) for b in range(3)]) * 0.32; k.tube([e * t + k.rng.uniform(-0.05, 0.05, 3) * (0 < t < 1) for t in np.linspace(0.2, 1, 6)], [0.015, 0.012, 0.013, 0.009, 0.010, 0.006], core, ring=4)
    n = M("Scales"); h, num = n.shingles(n.mul(n.y, 9), n.mul(n.x, 60)); belly = n.range(n.abs(n.sub(n.y, 0.5)), 0.13, 0.18, 1, 0); c = n.ramp(num, [(0, lin("#8a0a0c")), (0.5, lin("#c81a16")), (1, lin("#f0503a"))]); c = n.mix(shade(lin("#6a0508"), 0.5), c, n.range(h, 0.02, 0.3)); c = n.mix(c, n.mix(lin("#3a2a22"), lin("#d9b98a"), n.range(n.sin(n.mul(n.x, 330)), -0.4, 0.5)), belly); body = n.done(c, 0.2, 0.25, n.mix((0, 0, 0), (0.10, 0.006, 0.004), h), n.bump(n.mul(h, n.inv(belly)), 0.8, 0.012))
    path = []; H = 0.452
    for i in range(33): t = i / 32; a = -0.6 + t * 2 * math.pi * 2.0; sx = lambda v: math.copysign(abs(v) ** 0.42, v); path.append((H * sx(math.cos(a)), H * sx(math.sin(a)), -0.40 + 0.80 * t))
    k.tube(path + [(0.36, -0.34, 0.47), (0.20, -0.24, 0.485), (0.06, -0.12, 0.49)], [0.012, 0.035] + [0.058] * 30 + [0.062, 0.066, 0.07, 0.07], body, ring=8, local=True); au = GOLD(0.2, 0.18)
    hd = np.array([-0.05, -0.02, 0.49]); hs = smooth(lin("#c81a16"), 0.25, 0.2, emit=(0.05, 0.003, 0.002)); k.sculpt(lambda p: smin(smin(sd_egg(p, (0.125, 0.125, 0.070), hd), sd_egg(p, (0.075, 0.110, 0.050), hd + [-0.11, 0.085, -0.005]), 0.05), sd_egg(p, (0.05, 0.05, 0.04), hd + [-0.17, 0.13, 0.01]), 0.03), lambda p: 0.010 * (vnoise(p, 30, 3) - 0.5), hs, tris=260, box=0.62, voxel=0.010)
    for s in (-1, 1):
        o = V(0.62, 0.78, 0) * s * 0.062; k.ball(hd + [-0.055, 0.045, 0.048] + o, 0.020, smooth((1, 0.8, 0.2), 0.1, emit=(1.0, 0.65, 0.08)), seg=7); k.tube([hd + [0.03, -0.02, 0.035] + o, hd + [0.12, -0.09, 0.075] + o * 1.7, hd + [0.21, -0.12, 0.065] + o * 2.3], [0.022, 0.015, 0.003], au, ring=5); k.tube([hd + [-0.15, 0.12, 0.0] + o * 0.6, hd + [-0.19, 0.10, 0.03] + o * 2.0, hd + [-0.12, 0.10, 0.02] + o * 3.4], [0.008, 0.006, 0.002], au, ring=4)
    for x in (-1, 1):
        for y in (-1, 1):
            for z in (-1, 1): k.box((x * 0.445, y * 0.445, z * 0.445), (0.115,) * 3, au, 0.02)

@block("GodRa", glow=(1.0, 1.0), ao=0.5)
def ra(k):
    """The sun god: a gold cube of stepped plates, the winged sun disc on every face, rays all round its top."""
    au, hot = GOLD(0.18, 0.12), smooth(lin("#ffdf7a"), 0.25, emit=(1.0, 0.62, 0.12), vary=0.08)
    n = M("Plate"); a, b, c_ = n.abs(n.x), n.abs(n.y), n.abs(n.z); r = n.math("SQRT", n.sub(n.add(n.mul(n.x, n.x), n.add(n.mul(n.y, n.y), n.mul(n.z, n.z))), 0.2116)); hi = n.max(a, n.max(b, c_)); hx = n.xyz(n.vadd(n.p, (0, 0, 0))); top = n.range(c_, 0.45, 0.456); side = n.range(a, 0.45, 0.456); u = n.mix(n.x, n.y, side); v = n.mix(n.z, n.y, top); an = n.math("ARCTAN2", v, u); rays = n.range(n.sin(n.mul(an, 16)), -0.25, 0.25); ring = n.range(n.abs(n.sub(r, 0.395)), 0.008, 0.016, 1, 0); f = n.fbm(3, 3); gl = n.fbm(50, 2)
    rr = n.mul(rays, n.mul(n.range(r, 0.20, 0.22), n.range(r, 0.385, 0.375, 0, 1))); c = n.mix(lin("#a86208"), lin("#ffc93c"), n.max(rr, n.range(r, 0.41, 0.42))); c = n.mix(c, lin("#fff0ae"), ring); c = n.tint(c, f, 0.8, 1.18); k.box((0, 0, 0), (0.92, 0.92, 0.92), n.done(c, 0.45, n.add(0.18, n.mul(gl, 0.1)), n.mix((0.05, 0.022, 0.0), (0.42, 0.24, 0.04), n.max(n.mul(rr, 0.35), ring)), n.bump(n.add(rr, ring), 0.8, 0.012)), 0.03, low_seg=2)
    wire_cube(k, 0.455, 0.09, au, 0.016, 0.135)
    for d in (V(0, 0, 1), V(1, 0, 0), V(-1, 0, 0), V(0, 1, 0), V(0, -1, 0)):
        k.turn([(0.0, 0.060), (0.085, 0.054), (0.140, 0.034), (0.160, 0.0)], d * 0.455, d, hot, seg=20); k.turn([(0.158, 0.0), (0.158, 0.030), (0.180, 0.040), (0.200, 0.028), (0.205, 0.0)], d * 0.455, d, au, seg=20)
    blue = smooth(lin("#2f6fe0"), 0.15, 0.1, emit=(0.02, 0.08, 0.25)); w = lambda t: 0.17 * (1 - 0.35 * t)
    for s in (-1, 1):
        for i in range(5): k.leaf((s * 0.175, 0.0 + 0.010 * i, 0.476 + 0.002 * i), 90 - s * (66 - i * 17 + 14), 3, 0.235 - 0.018 * i, au if i % 2 == 0 else blue, width=w, bend=0.0, fold=0.10, n=2, half=1, thick=0.05)

@block("GodObelisk", glow=(1.0, 1.0))
def obelisk(k):
    """The tormentor: carved blue stone, plates like armour, a cold light in the grooves and one great gem."""
    def carve(p):
        u, v, f = face_uv(p); a, b = np.abs(u), np.abs(v); hi, lo = np.maximum(a, b), np.minimum(a, b); g = np.minimum(np.abs(hi - 0.335), np.where(hi > 0.335, np.abs(lo - 0.115) + 0.0, 9)); d2 = np.abs(a + b - 0.36); return np.minimum(g, np.where(hi < 0.325, d2, 9.0))
    n = M("GodStone"); d = n.attr("groove"); g = n.range(d, 0.006, 0.014, 1, 0); f = n.fbm(6, 5, 0.65); fi = n.fbm(44, 3, 0.75); v = n.range(n.abs(n.sub(n.fbm(3, 4, 0.6, distort=1.0), 0.5)), 0, 0.02, 1, 0); c = n.ramp(n.add(n.mul(f, 0.75), n.mul(fi, 0.28)), [(0.28, lin("#101d52")), (0.55, lin("#2440a0")), (0.82, lin("#4f78e0"))]); c = n.mix(c, lin("#9ec4ff"), n.mul(v, 0.35)); rim = n.mul(n.range(d, 0.012, 0.022), n.range(d, 0.040, 0.028, 0, 1)); c = n.mix(c, lin("#6f9bf5"), n.mul(rim, 0.55)); c = n.mix(c, (0.01, 0.03, 0.06), g)
    k.sculpt(lambda p: sd_box(p, 0.482, 0.045), lambda p: -0.024 * smoothstep(0.020, 0.008, carve(p)) + 0.014 * (fbm(p, 9, 4, 3) - 0.5) - 0.020 * smoothstep(0.60, 0.68, vnoise(p, 11, 5)), n.done(c, 0.1, 0.42, n.mix((0, 0, 0), (0.12, 0.72, 1.0), g), n.bump(n.add(n.mul(f, 0.6), n.mul(fi, 0.5)), 0.7, 0.008)), lambda p: dict(groove=carve(p)), tris=1500)
    st, gem = metal(lin("#8fa6d8"), 0.25, None, 0.4, 0.5), M("Gem"); fa = gem.voronoi(gem.p, 9, out="Color"); t = gem.xyz(fa)[0]; e = gem.mix((0.02, 0.28, 0.75), (0.40, 0.95, 1.0), t); gm = gem.done(gem.mix(e, (0.9, 1, 1), 0.15), 0, 0.05, e)
    for d in (V(0, 0, 1), V(1, 0, 0), V(-1, 0, 0), V(0, 1, 0), V(0, -1, 0)): k.turn([(0.0, 0.075), (0.070, 0.070), (0.115, 0.035), (0.118, 0.0)], d * 0.478, d, gm, seg=8, soft=False); k.turn([(0.114, 0.0), (0.114, 0.032), (0.150, 0.034), (0.168, 0.0)], d * 0.478, d, st, seg=8, soft=False)
    for x in (-1, 1):
        for y in (-1, 1): k.tube([(x * 0.40, y * 0.40, 0.42), (x * 0.455, y * 0.455, 0.50), (x * 0.42, y * 0.42, 0.565)], [0.058, 0.040, 0.004], st, ring=6)

# ---------------------------------------------------------------- the Prime Cubes: a cut gem with a small bright cube in it

def prime(c, line):
    def make(k):
        hot, pale = blend(c, (1, 1, 1), 0.45), blend(c, (1, 1, 1), 0.25); n = M("Prime"); e = n.edge(0.13); a, b, z = n.abs(n.x), n.abs(n.y), n.abs(n.z); hi = n.max(a, n.max(b, z)); f = n.fbm(2.2, 4, 0.55, distort=1.6); fac = n.voronoi(n.p, 3.6, "DISTANCE_TO_EDGE"); fl = n.range(fac, 0.0, 0.05, 1, 0); num = n.xyz(n.voronoi(n.p, 3.6, out="Color"))[0]; d = n.frac(n.mul(n.add(n.add(n.x, n.mul(n.y, 0.8)), n.mul(n.z, 0.9)), 1.25)); s = n.mul(n.range(d, 0.10, 0.18), n.range(d, 0.30, 0.34, 1, 0))
        col = n.mix(n.mix(shade(c, 0.45), pale, n.add(n.mul(num, 0.6), n.mul(f, 0.35))), hot, n.max(n.mul(fl, 0.55), n.max(n.mul(e, 0.75), n.mul(s, 0.45)))); m = n.done(col, 0, 0.03, n.mix(shade(c, 0.16), shade(hot, 0.75), n.max(n.mul(fl, 0.30), n.mul(e, 0.8))), n.bump(n.mul(fac, 1.0), 0.35, 0.03), n.add(n.add(0.36, n.mul(num, 0.12)), n.max(n.mul(e, 0.38), n.max(n.mul(fl, 0.15), n.mul(s, 0.25)))))
        k.box((0, 0, 0), (1, 1, 1), m, 0.115, low_seg=1, shell=True); core = smooth(blend(c, (1, 1, 1), 0.6), 0.2, emit=blend(shade(c, 0.9), (1, 1, 1), 0.35), vary=0.06); k.box((0, 0, 0.02), (0.27, 0.27, 0.27), core, 0.03, turn=(35, 20, 30)); w = smooth(blend(c, (1, 1, 1), 0.4), 0.3, emit=shade(blend(c, (1, 1, 1), 0.2), 0.8), vary=0.05); line(k, w)
        for i in range(8): k.ball(k.rng.uniform(-0.36, 0.36, 3), k.rng.uniform(0.007, 0.014), core, seg=4)
    return make

def _circle(R, tilt, n=26): Q = rot(*tilt); return [Q @ np.array([R * math.cos(t), R * math.sin(t), 0]) for t in np.linspace(0, 2 * math.pi, n + 1)[:-1]]
def _space(k, w): [k.tube(_circle(0.33, t), 0.008, w, ring=4, closed=True) for t in ((60, 0, 0), (60, 0, 60), (60, 0, 120))]
def _mind(k, w): [k.tube([np.array([math.cos(t) * r, math.sin(t) * r, 0.05 * math.sin(t * 2 + i)]) for r, t in [(0.20 + 0.16 * j / 14, j / 14 * 3.0 + i * math.pi / 2) for j in range(15)]], [0.012] * 12 + [0.008, 0.005, 0.002], w, ring=4) for i in range(4)]
def _reality(k, w): [k.tube([np.array(rot(0, 0, i * 60) @ V(0.20 + 0.16 * j / 8, 0.05 * math.sin(j * 1.3), 0.22 * math.sin(j / 8 * 3.0) - 0.1)) for j in range(9)], [0.014, 0.012, 0.010, 0.009, 0.008, 0.007, 0.006, 0.004, 0.002], w, ring=4) for i in range(6)]
def _power(k, w):
    for i in range(7): d = k.rng.normal(size=3); d /= np.linalg.norm(d); k.tube([d * 0.18 + k.rng.uniform(-0.04, 0.04, 3) * (j > 0) + d * 0.055 * j for j in range(5)], [0.014, 0.012, 0.010, 0.008, 0.004], w, ring=4)
def _time(k, w): k.tube(_circle(0.31, (18, 12, 0), 28), 0.014, w, ring=4, closed=True); [k.box(rot(18, 12, 0) @ V(0.31 * math.cos(a), 0.31 * math.sin(a), 0), (0.075 if i % 3 == 0 else 0.045, 0.018, 0.018), w, 0.004, turn=(18, 12, math.degrees(a))) for i in range(12) for a in [i * math.pi / 6]]
def _soul(k, w): [k.tube([np.array([(0.22 + 0.05 * math.sin(j * 0.6)) * math.cos(i * 2.09 + j * 0.42), (0.22 + 0.05 * math.sin(j * 0.6)) * math.sin(i * 2.09 + j * 0.42), -0.34 + 0.050 * j]) for j in range(14)], [0.004, 0.010] + [0.014] * 8 + [0.011, 0.008, 0.005, 0.002], w, ring=4) for i in range(3)]
PRIME = dict(Space=("#3373ff", _space), Mind=("#ffd926", _mind), Reality=("#f21a1a", _reality), Power=("#ad38f2", _power), Time=("#33e659", _time), Soul=("#ff8c1a", _soul))
for _n, (_c, _l) in PRIME.items(): block("Stone" + _n, size=512, see=True, flat=False, glow=(0.95, 0.95))(prime(lin(_c), _l))

@block("InfinityCubelette", see=True, size=768, glow=(1.0, 1.0))
def cubelette(k):
    """All six Primes in one: a gold lattice, a gem in every face, white light in its heart."""
    k.box((0, 0, 0), (0.88, 0.88, 0.88), glass((1.0, 0.86, 0.45), 0.20, 0.5, 0.03, half=0.44, w=0.08, streaks=0.5, rim=(1, 0.95, 0.75), emit=(0.10, 0.06, 0.015)), 0.05, shell=True, low_seg=2); au = GOLD(0.18, 0.14); wire_cube(k, 0.455, 0.085, au, 0.016, 0.130); k.box((0, 0, 0), (0.24, 0.24, 0.24), smooth((1, 0.98, 0.9), 0.2, emit=(1.0, 0.92, 0.72)), 0.03, turn=(35, 20, 45))
    for d, c in zip((V(0, 0, 1), V(0, -1, 0), V(1, 0, 0), V(-1, 0, 0), V(0, 1, 0), V(0, 0, -1)), [lin(PRIME[q][0]) for q in ("Power", "Space", "Mind", "Reality", "Time", "Soul")]):
        n = M("Gem"); t = n.xyz(n.voronoi(n.p, 8, out="Color"))[0]; e = n.mix(shade(c, 0.45), blend(c, (1, 1, 1), 0.35), t); g = n.done(n.mix(e, (1, 1, 1), 0.15), 0, 0.04, e); k.turn([(0.0, 0.085), (0.085, 0.080), (0.140, 0.035), (0.145, 0.0), (0.0, -0.10)], d * 0.432, d, g, seg=8, soft=False); k.turn([(0.138, 0.0), (0.138, 0.038), (0.172, 0.042), (0.188, 0.0), (0.138, -0.02)], d * 0.432, d, au, seg=16)
        u = np.cross(d, [0.577, 0.577, 0.577]); s1 = V(*np.roll(np.abs(d), 1)); s2 = np.cross(d, s1)
        for q in (s1, -s1, s2, -s2): k.tube([d * 0.445 + q * 0.17, d * 0.445 + q * 0.43], 0.021, au, ring=6)

# ---------------------------------------------------------------- the Snitch and the relics

@block("GoldenSnitch", glow=(0.8, 0.8), flat=True, ao=0.6)
def snitch(k):
    """An engraved gold cube: fine swirls, the folded wings drawn into its sides."""
    n = M("Snitch"); a, b, c_ = n.abs(n.x), n.abs(n.y), n.abs(n.z); top = n.range(c_, 0.47, 0.476); side = n.range(a, 0.47, 0.476); u = n.mix(n.x, n.y, side); v = n.mix(n.z, n.y, top); au_ = n.abs(u); fr = n.frame(0.075, 0.013); seam = n.max(n.range(n.abs(n.sub(n.add(n.mul(v, v), n.mul(u, u)), 0.026)), 0.0022, 0.0042, 1, 0), n.mul(n.range(au_, 0.007, 0.013, 1, 0), n.range(n.abs(v), 0.16, 0.17)))
    sw = n.sin(n.add(n.mul(n.math("SQRT", n.add(n.math("POWER", n.sub(au_, 0.27), 2.0), n.math("POWER", n.sub(n.abs(v), 0.25), 2.0))), 150), n.math("ARCTAN2", n.sub(n.abs(v), 0.25), n.sub(au_, 0.27)))); inside = n.mul(n.range(n.math("SQRT", n.add(n.math("POWER", n.sub(au_, 0.27), 2.0), n.math("POWER", n.sub(n.abs(v), 0.25), 2.0))), 0.135, 0.125, 0, 1), n.inv(n.edge(0.09))); sw = n.mul(n.range(sw, 0.25, 0.6), inside); feather = n.mul(n.mul(n.range(n.abs(v), 0.105, 0.095, 0, 1), n.range(au_, 0.19, 0.20)), n.mul(n.range(au_, 0.40, 0.39, 0, 1), n.range(n.sin(n.add(n.mul(v, 190), n.mul(au_, 26))), 0.3, 0.6))); g = n.max(fr, n.max(seam, n.max(sw, feather)))
    f = n.fbm(2.6, 3, distort=0.6); s = n.fbm(46, 3, 0.7); d = n.add(n.mul(n.z, 0.45), n.add(n.mul(n.y, 0.4), n.mul(n.x, -0.25))); h = n.add(n.add(0.55, d), n.mul(n.sub(f, 0.5), 0.7)); c = n.ramp(h, [(0.1, lin("#b26a0c")), (0.35, lin("#eba51e")), (0.58, lin("#ffcf4a")), (0.75, lin("#fff2b0")), (0.88, lin("#ffcf4a")), (1.0, lin("#ffeb9a"))]); c = n.mix(c, lin("#7a4306"), n.mul(g, 0.85))
    k.box((0, 0, 0), (1, 1, 1), n.done(c, 0.5, n.add(0.14, n.mul(s, 0.10)), n.mix((0.08, 0.035, 0.002), (0.45, 0.22, 0.02), n.mul(g, 0.6)), n.bump(n.mul(g, -1), 0.9, 0.012)), 0.055, low_seg=2)

@block("GoldenAxe", glow=(0.8, 0.8), ao=0.6)
def axe(k):
    """Big Tim's golden axe, sunk in a chopping block."""
    import blocks_wood as bw
    n = M("Stump"); r = n.math("SQRT", n.add(n.mul(n.x, n.x), n.mul(n.y, n.y))); top = n.attr("top"); w = n.fbm(4, 4); ring = n.range(n.sin(n.add(n.mul(r, 120), n.mul(w, 9))), -0.3, 0.9); a = n.math("ARCTAN2", n.y, n.x); ck = n.mul(n.range(n.abs(n.sin(n.add(n.mul(a, 4), n.mul(w, 5)))), 0, 0.05, 1, 0), n.range(r, 0.08, 0.4)); f = n.fbm(1.0, 5, 0.7, (17, 17, 3.0)); fi = n.fbm(1.0, 3, 0.7, (80, 80, 9)); face = n.mix(n.mix(lin("#e0b27a"), lin("#a06a38"), n.mul(ring, 0.65)), lin("#4a2b14"), n.mul(ck, 0.8)); bark = n.ramp(n.add(n.mul(f, 0.8), n.mul(fi, 0.25)), [(0.3, lin("#22150c")), (0.52, lin("#573a24")), (0.8, lin("#94704c"))]); m = n.done(n.mix(bark, face, top), 0, 0.8, normal=n.bump(n.mix(f, n.mul(ring, 0.3), top), 0.8, 0.012))
    def base(p): q = np.concatenate([p[:, :2], p[:, 2:] * 0], 1); return smax(smax(super_ball(q, 0.470, 4.0), np.abs(p[:, 2] + 0.13) - 0.355, 0.02), 0.022 - sd_line(p, (-0.42, -0.02, 0.24), (0.30, -0.02, 0.24), 0.0) if False else -1.0 * (sd_box(p, (0.30, 0.012, 0.05), 0.004, (-0.10, 0.02, 0.23))), 0.005)
    bk = lambda p: smoothstep(0.445, 0.460, super_ball(np.concatenate([p[:, :2], p[:, 2:] * 0], 1), 0, 4.0)); fr = lambda p: 1 - np.abs(2 * fbm(np.stack([np.cos(np.arctan2(p[:, 1], p[:, 0])), np.sin(np.arctan2(p[:, 1], p[:, 0])), p[:, 2] * 0.45], -1), 4.5, 4, 3) - 1)
    k.sculpt(base, lambda p: bk(p) * (0.08 * fr(p) - 0.055), m, lambda v: dict(top=smoothstep(0.20, 0.215, v[:, 2]) * (1 - bk(v) * 0.7)), tris=700, voxel=0.0095); au = GOLD(0.15, 0.16)
    def head(p):        # the blade: a fan in the x-z plane, thin at its edge, bitten into the wood
        q = (p - V(-0.02, 0.02, 0.0)) ; x, y, z = q[:, 0], np.abs(q[:, 1]), q[:, 2]; t = np.clip((0.50 - z) / 0.32, 0, 1); half = 0.095 + 0.20 * t ** 1.7; arc = length(np.stack([x, z - 0.52], -1)) - 0.335; return smax(smax(np.abs(x + 0.0) - half, np.maximum(arc, z - 0.505), 0.012), y - (0.062 * (1 - t) + 0.006), 0.008) * 0.8
    k.sculpt(head, lambda p: -0.006 * smoothstep(0.010, 0.004, np.abs(length(np.stack([p[:, 0] + 0.02, p[:, 2] - 0.52], -1)) - 0.27)), au, tris=360, voxel=0.0075); wood = timber(lin("#7a4a22"), lin("#3a1f0c"), 1, 0.45); k.tube([(-0.02, -0.12, 0.44), (-0.02, 0.10, 0.445), (0.0, 0.30, 0.46), (0.02, 0.49, 0.485)], [0.044, 0.042, 0.038, 0.046], wood, ring=8, steps=7); k.turn([(0.0, 0.03), (0.052, 0.024), (0.060, 0.0), (0.054, -0.03)], (-0.02, -0.13, 0.44), (0, -1, 0), au, seg=10); k.turn([(0.050, -0.03), (0.056, 0.0), (0.050, 0.03)], (0.012, 0.42, 0.476), (0.1, 1, 0.12), au, seg=10)

@block("MarketCharm", glow=(1.0, 1.0), see=False, ao=0.6)
def charm(k):
    """A gold amulet round a violet stone, coin rims stacked on its sides."""
    au = GOLD(0.18, 0.12); n = M("Coins"); w = n.frac(n.mul(n.add(n.z, 0.5), 11)); g = n.range(n.abs(n.sub(w, 0.5)), 0.38, 0.46, 1, 0); a = n.add(n.mul(n.x, 1), n.mul(n.y, 1)); rd = n.range(n.sin(n.mul(a, 230)), -0.2, 0.3); f = n.fbm(4, 3); c = n.mix(lin("#5a2f06"), n.mix(lin("#d98d18"), lin("#ffd252"), n.add(n.mul(rd, 0.5), n.mul(f, 0.5))), g); k.box((0, 0, -0.03), (0.90, 0.90, 0.84), n.done(c, 0.45, 0.24, n.mix((0, 0, 0), (0.06, 0.03, 0.0), g), n.bump(n.mul(g, n.add(0.7, n.mul(rd, 0.3))), 0.9, 0.014)), 0.10, low_seg=2); dk = polished(lin("#3a1466"), lin("#6a2cb8"), lin("#c08cff"), 0.2, 0.12)
    k.box((0, 0, 0.40), (0.98, 0.98, 0.13), dk, 0.06, low_seg=2); k.turn([(0.24, 0.0), (0.24, 0.048), (0.275, 0.066), (0.330, 0.058), (0.365, 0.030), (0.372, 0.0)], (0, 0, 0.462), (0, 0, 1), au, seg=28)
    m = M("Charm"); t = m.xyz(m.voronoi(m.p, 6.5, out="Color"))[0]; f = m.fbm(5, 4, 0.6, distort=1.5); e = m.ramp(m.add(m.mul(t, 0.55), m.mul(f, 0.5)), [(0.2, (0.10, 0.012, 0.30)), (0.5, (0.42, 0.10, 0.95)), (0.8, (0.88, 0.60, 1.0))]); k.turn([(0.0, 0.100), (0.110, 0.092), (0.195, 0.050), (0.245, 0.0)], (0, 0, 0.480), (0, 0, 1), m.done(m.mix(e, (1, 1, 1), 0.12), 0, 0.04, e), seg=8, soft=False)
    gem = lambda c: smooth(lin(c), 0.06, 0.1, emit=shade(lin(c), 0.35))
    for i, c in enumerate(("#ff5a7a", "#48d6ff", "#7dff8a", "#ffd24a")): a = math.radians(45 + 90 * i); k.ball((math.cos(a) * 0.52, math.sin(a) * 0.52, 0.470), (0.052, 0.052, 0.030), gem(c), seg=8); k.turn([(0.050, 0.0), (0.052, 0.020), (0.070, 0.018), (0.075, 0.0)], (math.cos(a) * 0.52, math.sin(a) * 0.52, 0.464), (0, 0, 1), au, seg=12)
    for d in (V(1, 0, 0), V(-1, 0, 0), V(0, 1, 0), V(0, -1, 0)): k.turn([(0.0, 0.055), (0.085, 0.045), (0.120, 0.0)], d * 0.448 + V(0, 0, -0.05), d, m.done(m.mix(e, (1, 1, 1), 0.12), 0, 0.04, e) if False else dk, seg=8, soft=False); k.turn([(0.115, 0.0), (0.120, 0.030), (0.160, 0.028), (0.170, 0.0)], d * 0.448 + V(0, 0, -0.05), d, au, seg=16)
