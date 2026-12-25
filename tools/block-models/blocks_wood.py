"""Woodcutting: Wood, Bark, Sap, Leaf, Heartwood, Twig, Pinecone, Moss, the Termite Hive (HornetNest), Acorn, Pesticide, Whetstone, Wood Chips and Charcoal. (The Great Oak: oak.py.)"""
from kit import *

BARK = [(0.16, (0.016, 0.010, 0.006)), (0.42, (0.080, 0.047, 0.028)), (0.66, (0.200, 0.126, 0.077)), (0.92, (0.40, 0.29, 0.19))]

def trunk_side(p, half=0.44, r=0.20):
    q = np.abs(p[:, :2]) - (half - r); return length(np.maximum(q, 0)) + np.minimum(q.max(-1), 0) - r
def furrow(p, scale=5.2, stretch=0.27, seed=3):
    """(0 in a furrow .. 1 on a bark plate, the plate's number): plates stretched along Z."""
    w = np.stack([vnoise(p * V(1, 1, 0.45), 9, 21), vnoise(p * V(1, 1, 0.45), 9, 22), vnoise(p, 7, 23)], -1) - 0.5; d, num = crack_cells(p + w * V(0.05, 0.05, 0.10), scale, seed, (1, 1, stretch)); return smoothstep(0.006, 0.050, d), num

def log_material(name="Log", bark=BARK, light=(0.66, 0.40, 0.185), heart=(0.44, 0.205, 0.075), ring=(0.215, 0.085, 0.028), rings=15.0, rough=0.86, glow=None):
    """Bark outside, year rings on sawn ends ('end'), torn fibres where it split ('cut'); 'ring' = 0 at the pith .. 1 under the bark."""
    n = M(name); fur, num, end, cut, rg = n.attr("fur"), n.attr("num"), n.attr("end"), n.attr("cut"), n.attr("ring"); fib = n.fbm(1.0, 5, 0.65, (62, 62, 7)); blot = n.fbm(7, 5, 0.6); fine = n.fbm(75, 3, 0.7)
    b = n.tint(n.ramp(n.add(n.mul(fur, 0.55), n.add(n.mul(fib, 0.36), n.mul(blot, 0.16))), bark), num, 0.72, 1.25)
    r = n.add(rg, n.mul(n.sub(n.fbm(4, 3), 0.5), 0.09)); ph = n.frac(n.mul(r, rings)); late = n.mul(n.range(ph, 0.40, 0.92), n.range(ph, 0.94, 1.0, 1, 0)); w = n.mix(light, heart, n.range(r, 0.62, 0.40)); e = n.mix(w, ring, n.mul(late, 0.8)); e = n.mix(e, shade(ring, 0.55), n.range(rg, 0.90, 0.96)); e = n.mix(e, shade(ring, 0.8), n.range(rg, 0.05, 0.0))
    ang = n.math("ARCTAN2", n.y, n.x); chk = n.mul(n.range(n.noise(n.vec(n.mul(ang, 5), 0.0, 0.0), 1.0, 1), 0.66, 0.70), n.range(rg, 0.75, 0.2)); e = n.mix(e, shade(ring, 0.25), n.mul(chk, 0.85))
    s = n.mix(n.ramp(n.add(n.mul(fib, 0.85), n.mul(blot, 0.2)), [(0.25, shade(heart, 0.8)), (0.5, light), (0.8, shade(light, 1.35))]), w, 0.25); c = n.mix(n.mix(b, s, cut), e, end); h = n.mix(n.mul(fib, 0.9), n.add(n.mul(late, 0.35), n.mul(fine, 0.2)), end)
    em = n.mix((0, 0, 0), glow, n.max(n.mul(chk, end), n.mul(n.mul(late, end), n.range(rg, 0.55, 0.0, 0, 0.7)))) if glow else (0, 0, 0); return n.done(c, 0, n.mix(rough, rough - 0.22, end), em, n.bump(h, 0.85, 0.009))

def log_attrs(half=0.44, r=0.20, top=0.47):
    def at(v):
        s = trunk_side(v, half, r); f, num = furrow(v); in_ = smoothstep(-0.028, -0.036, s); return dict(fur=f, num=num, end=in_ * smoothstep(top - 0.022, top - 0.012, np.abs(v[:, 2])), ring=np.clip(1 + s / half, 0, 1))
    return at

@block("Wood", husk=0.0)
def wood(k):
    """A sawn log; it splits down the middle."""
    S = np.array([(-0.22, 0.06, 0), (0.22, -0.06, 0)]); parts = [k.part(pivot=(s[0] * 0.7, s[1], -0.47), move=(s[0] * 0.16, 0, 0), axis=(0, 1, 0), angle=7 * np.sign(s[0]), start=0.1, end=0.9) for s in S]
    base = lambda p: smax(trunk_side(p), np.abs(p[:, 2]) - 0.47, 0.012)
    def rel(p): f, num = furrow(p); on = smoothstep(-0.05, -0.02, trunk_side(p)); return on * (0.034 * f - 0.022 + 0.014 * (num - 0.5) + 0.012 * (vnoise(p * V(1, 1, 0.5), 26, 41) - 0.5))
    k.sculpt(base, rel, log_material(), log_attrs(), tris=1700, seeds=S, parts=parts, warp=0.035, gap=0.002, round_=0.002)

@block("Heartwood", glow=(0.9, 1.9), husk=0.25)
def heartwood(k):
    """The red heart of an old tree, stripped of its bark, warm light in its cracks; it splits into quarters."""
    S = np.array([(0.24, 0.2, 0), (-0.2, 0.25, 0), (-0.24, -0.2, 0), (0.2, -0.25, 0)]); parts = []
    for i, s in enumerate(S): o = s / np.linalg.norm(s); parts.append(k.part(pivot=(s[0] * 1.5, s[1] * 1.5, -0.47), move=o * 0.030, axis=np.cross([0, 0, 1], o), angle=7, start=0.08 * i, end=0.85 + 0.05 * i))
    base = lambda p: smax(trunk_side(p, 0.475, 0.17), np.abs(p[:, 2]) - 0.48, 0.03); rel = lambda p: 0.022 * (fbm(p * V(1, 1, 0.16), 10, 3, 5) - 0.5) * smoothstep(-0.05, -0.02, trunk_side(p, 0.475, 0.17)) - 0.03 * smoothstep(0.62, 0.78, fbm(p * V(1, 1, 0.3), 4, 2, 9)) * smoothstep(0.45, 0.38, np.abs(p[:, 2]))
    red = [(0.16, (0.060, 0.010, 0.006)), (0.42, (0.200, 0.038, 0.018)), (0.66, (0.420, 0.105, 0.042)), (0.92, (0.68, 0.26, 0.11))]
    at0 = log_attrs(0.475, 0.17, 0.48)
    def at(v): a = at0(v); a["fur"] = np.full(len(v), 0.62); a["num"] = np.full(len(v), 0.5); return a
    k.sculpt(base, rel, log_material("Heart", red, (0.62, 0.20, 0.075), (0.44, 0.060, 0.022), (0.150, 0.016, 0.008), 13.0, 0.42, (1.0, 0.30, 0.05)), at, tris=1900, seeds=S, parts=parts, warp=0.03, gap=0.002, round_=0.003)

@block("Bark")
def bark(k):
    """Thick, rough slabs of bark, laid one over the other."""
    n = M("Slab"); f = n.fbm(1.0, 5, 0.65, (16, 5, 40)); ed = n.attr("edge"); fur, num = n.attr("fur"), n.attr("num"); fine = n.fbm(60, 3, 0.7); c = n.tint(n.ramp(n.add(n.mul(fur, 0.55), n.add(n.mul(n.fbm(22, 4, 0.7), 0.34), n.mul(fine, 0.16))), BARK), num, 0.7, 1.3); c = n.mix(c, n.ramp(n.frac(n.mul(n.z, 34)), [(0, (0.30, 0.125, 0.050)), (0.6, (0.50, 0.25, 0.11)), (1, (0.22, 0.085, 0.035))]), ed); c = n.mix(c, (0.30, 0.36, 0.22), n.mul(n.mul(n.range(n.fbm(11, 4, 0.7), 0.55, 0.65), n.range(n.fbm(3, 2), 0.45, 0.58)), n.mul(n.inv(ed), 0.8)))
    m = n.done(c, 0, 0.88, normal=n.bump(n.add(f, n.mul(fine, 0.5)), 0.8, 0.010)); z = -0.47
    for i, (t, ang, dx, dy, w) in enumerate(((0.27, 4, 0.0, 0.0, 0.47), (0.24, -7, 0.015, -0.02, 0.455), (0.23, 6, -0.02, 0.015, 0.46), (0.23, -3, 0.01, 0.0, 0.45))):
        R = rot(0, 0, ang).astype(np.float32); zc = z + t / 2; z += t
        def loc(p, R=R, zc=zc, dx=dx, dy=dy): q = (p - V(dx, dy, zc)) @ R; q[:, 2] += 0.16 * (q[:, 0] ** 2) - 0.018; return q
        def cells(q, i=i): u = np.stack([q[:, 0], q[:, 2] * 0.4 + i, q[:, 1]], -1); return furrow(u, 5.4, 0.34, 5 + i)
        base = lambda p, w=w, t=t: sd_box(loc(p), (w, w, t / 2 - 0.004), 0.025)
        def rel(p, t=t): q = loc(p); fr, nm = cells(q); up = smoothstep(t * 0.15, t * 0.42, q[:, 2]); sd = np.abs(q[:, :2]).max(-1); return up * (0.050 * fr - 0.030 + 0.030 * (nm - 0.5)) + (1 - up) * 0.045 * (vnoise(q * V(1, 1, 3.5), 9, 30) - 0.5) * smoothstep(0.40, 0.44, sd)
        def at(v, t=t): q = loc(v); fr, nm = cells(q); return dict(fur=fr, num=nm, edge=smoothstep(t * 0.30, t * 0.12, q[:, 2]))
        k.sculpt(base, rel, m, at, tris=640 if i == 3 else 330, voxel=0.0095)

@block("Sap", size=512, see=True, glow=(0.9, 0.9))
def sap(k):
    """A lump of amber sap, running down over itself, with an ant caught in it."""
    drips = [(k.rng.uniform(-0.38, 0.38), k.rng.choice([-1, 1]) * 0.42, i % 2, k.rng.uniform(-0.38, -0.05)) for i in range(12)]
    def base(p):
        d = super_ball((p - V(0, 0, 0.03)) * V(1.02, 1.02, 1.06), 0.455, 4.0)
        for a, b, ax, z in drips: x, y = (a, b) if ax else (b, a); d = smin(d, sd_line(p, (x, y, 0.25), (x * 1.02, y * 1.02, z), 0.045, 0.062), 0.06)
        return d
    n = M("Amber"); f = n.fbm(2.6, 4, 0.55, distort=1.3); st = n.range(n.fbm(1.0, 3, 0.5, (9, 9, 2)), 0.55, 0.66); up = n.range(n.z, -0.45, 0.45); c = n.mix(n.mix(lin("#a4480a"), lin("#f08a14"), up), lin("#ffcf57"), n.range(f, 0.42, 0.68)); c = n.mix(c, lin("#fff0b8"), n.mul(st, 0.25))
    k.sculpt(base, None, n.done(c, 0, 0.04, n.mix((0.10, 0.030, 0.002), (0.42, 0.18, 0.015), n.range(f, 0.40, 0.70)), n.bump(f, 0.1, 0.02), n.add(0.50, n.mul(f, 0.22))), tris=1200, shell=True, soft=2)
    b = smooth(lin("#fff2c0"), 0.1, emit=(0.35, 0.2, 0.05))
    for i in range(9): k.ball((*k.rng.uniform(-0.28, 0.28, 2), k.rng.uniform(-0.25, 0.3)), k.rng.uniform(0.014, 0.034), b, seg=6)
    ant = smooth((0.022, 0.008, 0.005), 0.35)
    for at, r in (((0.0, 0.02, 0.28), (0.085, 0.060, 0.055)), ((-0.115, 0.045, 0.285), (0.045, 0.036, 0.036)), ((-0.195, 0.075, 0.29), (0.050, 0.046, 0.040))): k.ball(at, r, ant, seg=8, turn=(0, 0, -18))
    for s in (-1, 1):
        for i in (-1, 0, 1): k.tube([(-0.115 + i * 0.02, 0.045 + s * 0.02, 0.29), (-0.115 + i * 0.075, 0.045 + s * 0.095, 0.325), (-0.115 + i * 0.12, 0.045 + s * 0.165, 0.25)], [0.010, 0.009, 0.005], ant, ring=4)
        k.tube([(-0.225, 0.08 + s * 0.02, 0.30), (-0.275, 0.09 + s * 0.06, 0.34), (-0.31, 0.10 + s * 0.05, 0.31)], [0.007, 0.006, 0.004], ant, ring=4)

def leaf_material(c0, c1, c2, vein, rough=0.5, veins=6.0):
    """u along the leaf, v across it, z = its own tone."""
    n = M("Leaf"); u, v, t = n.x, n.y, n.z; av = n.abs(v); mid = n.range(av, 0.0, 0.07, 1, 0); q = n.frac(n.sub(n.mul(u, veins), n.mul(av, 1.7))); side = n.mul(n.max(n.range(q, 0.0, 0.10, 1, 0), n.range(q, 0.90, 1.0)), n.range(av, 0.03, 0.10)); vn = n.sat(n.add(mid, n.mul(side, 0.7)))
    f = n.noise(n.vec(n.mul(u, 3), n.mul(v, 1.2), n.mul(t, 9)), 2.0, 4); c = n.ramp(n.add(n.mul(t, 0.62), n.mul(f, 0.40)), [(0.12, c0), (0.5, c1), (0.92, c2)]); c = n.tint(c, u, 0.72, 1.12); return n.done(n.mix(c, vein, n.mul(vn, 0.6)), 0, rough, normal=n.bump(n.sub(n.mul(f, 0.3), vn), 0.7, 0.005))

@block("Leaf")
def leaf(k):
    """A cube wrapped in big fresh leaves, a rosette on top."""
    m = leaf_material(lin("#1f6a1c"), lin("#3da336"), lin("#8fd04a"), lin("#cdeb8a")); k.box((0, 0, 0), (0.80, 0.80, 0.80), smooth(lin("#174d16"), 0.7), 0.05); w = lambda t: 0.40 * math.sin(math.pi * min(1, t * 0.93 + 0.05)) ** 0.85
    for face in range(4):
        R = rot(0, 0, face * 90)
        for x, z, a, l in ((-0.26, -0.40, 78, 0.55), (0.27, -0.42, 104, 0.52), (0.0, -0.30, 90, 0.60), (-0.32, 0.0, 60, 0.44), (0.33, 0.02, 122, 0.44), (0.02, 0.06, 88, 0.46)):
            i = len(k.pairs); k.leaf((0, 0, 0), a, 0, l, m, width=w, bend=0.10, fold=0.12, n=5, half=1, thick=0.012)
            for ob in k.pairs[i]: v = coords(ob); v = np.stack([v[:, 0] + x, -0.415 - v[:, 2] - 0.02 * (l < 0.5), v[:, 1] + z], -1); set_coords(ob, v @ R.T)
    for ring, (cnt, l, p, z, r0) in enumerate(((8, 0.50, 8, 0.405, 0.10), (6, 0.40, 22, 0.425, 0.05), (4, 0.27, 40, 0.435, 0.02))):
        for i in range(cnt): a = i * 360 / cnt + ring * 25; k.leaf((r0 * math.cos(math.radians(a)), r0 * math.sin(math.radians(a)), z), a, p, l, m, width=w, bend=-0.22, fold=0.16, n=5, half=1, thick=0.012)
    k.ball((0, 0, 0.455), 0.03, smooth(lin("#cfe58a"), 0.5), seg=6)

@block("Twig")
def twig(k):
    """A bundle of dry twigs tied with twine."""
    m = timber(lin("#d8b98a"), lin("#7b5836"), 0, 0.85, 1.4, 0.8); cutm = smooth(lin("#efd9ae"), 0.8, 0.15); pts = []
    for _ in range(3000):
        q = k.rng.uniform(-0.40, 0.40, 2)
        if all(np.linalg.norm(q - o) > 0.118 for o in pts): pts.append(q)
    for i, (y, z) in enumerate(pts):
        r = k.rng.uniform(0.046, 0.062); L = k.rng.uniform(0.42, 0.497); j = lambda s=0.02: k.rng.uniform(-s, s, 2); a, b, c, d = j(), j(0.012), j(0.012), j(); inside = max(abs(y), abs(z)) < 0.26
        P = [(-L, y + a[0], z + a[1]), (-0.18, y + b[0], z + b[1]), (0.18, y + c[0], z + c[1]), (L, y + d[0], z + d[1])]; k.tube(P, [r * 0.95, r, r * 0.95, r * 0.75], m, ring=5 if not inside else 4)
        if not inside and i % 3 == 0: s = k.rng.choice([-1, 1]); o = np.array([0, y, z]) / max(0.01, math.hypot(y, z)); k.tube([np.array([s * 0.24, y, z]) + o * 0.02, np.array([s * 0.33, y, z]) + o * 0.075], [0.022, 0.012], m, ring=4)
    tw = smooth(lin("#c8a15c"), 0.9, 0.2, fine=120, bump=0.6)
    for x in (-0.235, 0.225):
        for o in (-0.02, 0.02): k.tube([(x + o, 0.475 * math.copysign(abs(math.cos(t)) ** 0.5, math.cos(t)), 0.475 * math.copysign(abs(math.sin(t)) ** 0.5, math.sin(t))) for t in np.linspace(0, 2 * math.pi, 17)[:-1]], 0.020, tw, ring=5, closed=True)
    k.tube([(-0.235, 0.05, 0.49), (-0.20, 0.13, 0.50), (-0.13, 0.17, 0.49)], [0.018, 0.016, 0.010], tw, ring=5); k.tube([(-0.235, 0.05, 0.49), (-0.29, 0.13, 0.50), (-0.35, 0.15, 0.49)], [0.018, 0.016, 0.010], tw, ring=5); k.ball((-0.235, 0.05, 0.49), 0.034, tw, seg=6)

@block("Pinecone")
def pinecone(k):
    """A fat cone, its woody scales in a spiral."""
    n = M("Scale"); u, v = n.x, n.y; f = n.noise(n.vec(n.mul(u, 2), n.mul(v, 5), n.mul(n.id, 20)), 2.0, 4); tip = n.range(u, 0.70, 0.95); c = n.ramp(n.add(n.mul(f, 0.7), n.mul(u, 0.35)), [(0.2, lin("#3c2112")), (0.55, lin("#7d4c28")), (0.95, lin("#b98552"))]); c = n.mix(c, lin("#dcb98a"), n.mul(tip, 0.65)); c = n.tint(c, n.id, 0.75, 1.2); m = n.done(c, 0, 0.72, normal=n.bump(n.add(f, n.mul(n.range(n.abs(v), 0, 0.2, 1, 0), 0.6)), 0.7, 0.008))
    k.ball((0, 0, -0.12), (0.34, 0.34, 0.34), smooth(lin("#2c170c"), 0.9), seg=12); N = 86
    for i in range(N):
        t = (i + 0.5) / N; z = -0.44 + 0.90 * t; a = i * 137.508; r = 0.40 * math.sqrt(max(0.0, 1 - ((z + 0.06) / 0.53) ** 2)) ** 0.75; size = 0.135 + 0.09 * math.sin(math.pi * min(1, 0.25 + t * 0.72)); pitch = -22 + 34 * t ** 1.8; d = np.array([math.cos(math.radians(a)), math.sin(math.radians(a)), 0]); sq = 1 + 0.10 * abs(math.sin(2 * math.radians(a)))
        k.leaf(d * max(0.0, r * sq - size * 0.45) + [0, 0, z - 0.02], a, pitch, size, m, width=lambda t: 0.62 * min(1, 0.5 + t) * (1 - max(0, t - 0.72) * 2.4), n=3, half=1, bend=0.22, fold=-0.16, thick=0.17)
    for i in range(9): k.leaf((0, 0, 0.40 + 0.010 * i), i * 137.508, 24 + 5.5 * i, 0.115 - 0.005 * i, m, width=lambda t: 0.66 * min(1, 0.5 + t) * (1 - max(0, t - 0.72) * 2.4), n=3, half=1, bend=0.10, fold=-0.16, thick=0.17)

@block("Moss")
def moss(k):
    """A springy cushion of moss, little spore stalks standing on it."""
    def clumps(p): d, num = crack_cells(p, 5.0, 8, jitter=0.8); return smoothstep(0, 0.16, d), num
    def rel(p): c, num = clumps(p); return 0.055 * np.sqrt(c) - 0.036 + 0.030 * (num - 0.5) + 0.016 * (vnoise(p, 30, 4) - 0.5) + 0.010 * (vnoise(p, 62, 5) - 0.5)
    n = M("Moss"); cl, num = n.attr("cl"), n.attr("num"); fz = n.fbm(70, 3, 0.8); f = n.fbm(9, 4); st = n.range(n.voronoi(n.p, 62), 0.05, 0.42, 1, 0); c = n.ramp(n.add(n.mul(st, 0.42), n.add(n.mul(cl, 0.28), n.mul(f, 0.34))), [(0.18, lin("#1c3a10")), (0.48, lin("#3f7420")), (0.72, lin("#7aae34")), (0.95, lin("#c0dc6a"))]); c = n.tint(c, num, 0.8, 1.2)
    k.sculpt(lambda p: super_ball(p, 0.468, 5.5), rel, n.done(c, 0, 0.95, normal=n.bump(n.add(st, n.mul(fz, 0.6)), 1.0, 0.012)), lambda v: dict(cl=clumps(v)[0], num=clumps(v)[1]), tris=1300)
    s, cap = smooth(lin("#b06a35"), 0.6), smooth(lin("#e09a4a"), 0.5)
    for p, d in k.spots(11, 0.13, (0, 0, 0, 0, 1, 0), 0.43, 4, 0.36): o = p + [k.rng.uniform(-0.05, 0.05), k.rng.uniform(-0.05, 0.05), k.rng.uniform(0.09, 0.15)]; k.tube([p, (p + o) / 2 + [0.01, 0, 0.01], o], 0.007, s, ring=4); k.ball(o, (0.017, 0.017, 0.030), cap, seg=6, turn=(k.rng.uniform(-40, 40), k.rng.uniform(-40, 40), 0))

@block("HornetNest", husk=0.35)
def hive(k):
    """The Termite Hive: a baked mud mound riddled with tunnels, termites on patrol; it crumbles."""
    H = [(p, r) for (p, d), r in zip(k.spots(17, 0.20, (1, 1, 1, 1, 2, 0.2), 0.48, 6, 0.36), k.rng.uniform(0.050, 0.098, 17))]; S = k.rng.uniform(-0.33, 0.33, (6, 3)); S[0] = (0.2, -0.2, 0.3); S[1] = (-0.25, 0.15, 0.3)
    def holes(p): return np.min([sd_egg(p, (r, r, r) if abs(c[2]) < 0.4 else (r, r, r * 1.6), c) for c, r in H], 0)
    def base(p): return smax(sd_box(p, 0.468, 0.10), -holes(p), 0.022)
    def rel(p): h = holes(p); lump = fbm(p * V(1, 1, 0.8), 5.5, 4, 3); rim = np.exp(-((h - 0.012) / 0.020) ** 2); return 0.070 * (lump - 0.5) * smoothstep(0.0, 0.05, h) + 0.020 * rim + 0.012 * (vnoise(p, 34, 7) - 0.5)
    n = M("Mud"); ho, cut = n.attr("hole"), n.attr("cut"); f = n.fbm(8, 5, 0.65); g = n.fbm(55, 3, 0.75); pel = n.range(n.voronoi(n.p, 42), 0.08, 0.35, 1, 0); c = n.ramp(n.add(n.mul(f, 0.65), n.add(n.mul(g, 0.2), n.mul(pel, 0.2))), [(0.25, lin("#6b4526")), (0.52, lin("#a9743f")), (0.8, lin("#dcae6c"))]); c = n.mix(c, lin("#58341a"), n.mul(cut, 0.6)); c = n.mix(c, (0.010, 0.005, 0.003), n.mul(ho, 0.93))
    k.sculpt(base, rel, n.done(c, 0, 0.92, normal=n.bump(n.add(f, n.add(n.mul(g, 0.5), n.mul(pel, 0.5))), 0.8, 0.010)), lambda v: dict(hole=smoothstep(0.445, 0.36, np.abs(v).max(-1)) * smoothstep(0.012, 0.0, holes(v))), tris=3000, seeds=S, parts=(P := k.burst(S, 0.055, 9)), warp=0.05)
    body, head = smooth(lin("#f0d9a4"), 0.25), smooth(lin("#b5551c"), 0.25)
    for x, y, a in ((0.12, -0.05, 30), (-0.14, -0.28, 200), (-0.05, 0.22, 110), (0.30, 0.20, 300)):
        d = np.array([math.cos(math.radians(a)), math.sin(math.radians(a)), 0]); c = np.array([x, y, 0.500]); pn = P[int(((S - c) ** 2).sum(1).argmin())]; k.ball(c - d * 0.045, (0.050, 0.030, 0.028), body, pn, 7, (0, 0, a)); k.ball(c + d * 0.012, 0.022, body, pn, 6); k.ball(c + d * 0.052, (0.028, 0.024, 0.020), head, pn, 7, (0, 0, a))

def cap_material(light, dark):
    """An acorn's cup: small overlapping scales."""
    n = M("Cup"); a = n.math("ARCTAN2", n.y, n.x); r = n.math("SQRT", n.add(n.mul(n.x, n.x), n.mul(n.y, n.y))); h, num = n.shingles(n.mul(a, 22 / (2 * math.pi)), n.mul(r, 21)); c = n.tint(n.mix(shade(dark, 0.5), n.mix(dark, light, num), n.range(h, 0.0, 0.5)), n.fbm(20, 3), 0.8, 1.15); return n.done(c, 0, 0.85, normal=n.bump(h, 1.0, 0.014))

@block("Acorn")
def acorn(k):
    """One big acorn leaning in its cup, on two oak leaves."""
    ax = V(-0.55, 0.62, 0.55); a = np.array(ax / np.linalg.norm(ax), float); c0 = np.array([0.0, 0.0, -0.05]) - 0.47 * a; n = M("Nut"); st = n.noise(n.vscale(n.p, (26, 26, 2.2)), 1.0, 4); c = n.ramp(n.add(n.mul(st, 0.55), n.mul(n.z, 0.55)), [(0.2, lin("#8a5320")), (0.5, lin("#bb7c33")), (0.85, lin("#e2b45e"))]); c = n.mix(c, lin("#e9cf94"), n.mul(n.range(n.z, 0.12, 0.0), 0.8)); nut = n.done(c, 0, 0.16, normal=n.bump(st, 0.12, 0.004))
    k.turn([(0.0, 0.0), (0.045, 0.004), (0.060, 0.030), (0.18, 0.075), (0.30, 0.18), (0.365, 0.33), (0.375, 0.50), (0.355, 0.62)], c0, a, nut, seg=20, local=True)
    q = c0 + a * 0.56; k.turn([(0.345, -0.02), (0.405, -0.035), (0.442, 0.02), (0.425, 0.12), (0.335, 0.225), (0.19, 0.285), (0.075, 0.305), (0.0, 0.308)], q, a, cap_material(lin("#c39a63"), lin("#6f4a26")), seg=22, local=True); k.tube([q + a * 0.29, q + a * 0.35 + [0.01, 0, 0], q + a * 0.41 + [0.045, 0.02, 0]], [0.045, 0.034, 0.040], timber(lin("#9a7548"), lin("#5a3d20"), 2, 0.85), ring=7)
    m = leaf_material(lin("#4b7a1e"), lin("#8f9a2a"), lin("#d3962e"), lin("#ecd488")); lob = lambda t: (0.12 + 0.24 * math.sin(math.pi * min(1, t * 0.86 + 0.06)) ** 0.8 * (0.70 + 0.42 * math.sin(t * math.pi * 7.4 - 0.9))) * (1 if t < 0.97 else 0.5)
    for i, (x, y, yaw, l) in enumerate(((-0.02, -0.02, 226, 0.66), (0.02, 0.02, 46, 0.66), (-0.05, -0.08, 268, 0.52))): k.leaf((x, y, -0.445 + i * 0.008), yaw, 4, l, m, width=lob, bend=-0.06, fold=0.10, n=14, half=1, thick=0.02)

def bug_sign(size=256):
    """A no-bugs sign: a beetle under a red crossed ring."""
    S = size * 4; im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = S / 2; u = S / 256; d.ellipse((6 * u, 6 * u, S - 6 * u, S - 6 * u), fill=(250, 248, 236, 255)); k_ = (26, 28, 22, 255)
    for s in (-1, 1):
        for i, y in enumerate((-22, 8, 38)): d.line([(c, c + y * u), (c + s * 50 * u, c + (y - 12 + i * 8) * u), (c + s * 68 * u, c + (y + (-2 + i * 12)) * u)], fill=k_, width=int(8 * u))
        d.line([(c + s * 8 * u, c - 56 * u), (c + s * 24 * u, c - 84 * u)], fill=k_, width=int(6 * u))
    d.ellipse((c - 38 * u, c - 34 * u, c + 38 * u, c + 72 * u), fill=k_); d.ellipse((c - 24 * u, c - 66 * u, c + 24 * u, c - 24 * u), fill=k_); d.line([(c, c - 24 * u), (c, c + 70 * u)], fill=(250, 248, 236, 255), width=int(5 * u)); r = c - 16 * u; d.ellipse((c - r, c - r, c + r, c + r), outline=(208, 34, 30, 255), width=int(20 * u)); q = r * 0.70; d.line([(c - q, c - q), (c + q, c + q)], fill=(208, 34, 30, 255), width=int(20 * u)); return im.resize((size, size), Image.LANCZOS)

@block("Pesticide", husk=0.0)
def pesticide(k):
    """A squat jerrycan of lime-green spray: warning label, sprayer on top; the lid pops as you hit it."""
    n = M("Can"); f = n.fbm(8, 4); front = n.range(n.y, -0.43, -0.44, 0, 1); back = n.range(n.y, 0.43, 0.44); u = n.add(n.mul(n.x, 1.75), 0.5); img, a = n.decal(bug_sign(), u, n.add(n.mul(n.add(n.z, 0.09), 1.75), 0.5)); st = n.range(n.sin(n.mul(n.add(n.x, n.add(n.y, n.z)), 60)), -0.1, 0.1); band = n.mul(n.range(n.z, -0.47, -0.465), n.range(n.z, -0.395, -0.39, 1, 0)); c = n.tint(n.mix(lin("#9fc31c"), lin("#d3ea45"), n.range(n.z, -0.5, 0.4)), f, 0.85, 1.12); c = n.mix(c, n.mix((0.02, 0.02, 0.018), lin("#f2c21a"), st), band); c = n.mix(c, img, n.mul(a, n.max(front, back)))
    groove = n.mul(n.range(n.abs(n.sub(n.max(n.abs(n.x), n.abs(n.y)), 0.0)), 0.40, 0.44), n.range(n.sin(n.mul(n.z, 42)), 0.75, 0.95)); body = n.done(c, 0.0, 0.26, normal=n.bump(n.mul(groove, -0.4), 0.5, 0.01)); k.box((0, 0, -0.075), (0.92, 0.92, 0.83), body, 0.085, low_seg=2)
    dark, grey, red = smooth(lin("#23282b"), 0.4), metal(lin("#aab4ba"), 0.3), smooth(lin("#d23a2a"), 0.3); lid = k.part(pivot=(0.13, 0.20, 0.34), move=(0, 0, 0.075), axis=(1, 0.3, 0), angle=-16, start=0.15, end=1.0)
    n = M("TopLabel"); img, a = n.decal(bug_sign(), n.add(n.mul(n.sub(n.x, -0.19), 2.35), 0.5), n.add(n.mul(n.add(n.y, 0.18), 2.35), 0.5)); k.box((-0.19, -0.18, 0.345), (0.46, 0.46, 0.02), n.done(n.mix(lin("#c0dc34"), img, a), 0, 0.3), 0.008)
    k.turn([(0.17, 0.0), (0.17, 0.03), (0.15, 0.045), (0.15, 0.085), (0.0, 0.085)], (0.22, 0.20, 0.34), (0, 0, 1), dark, lid, 16); k.turn([(0.07, 0.0), (0.07, 0.03), (0.0, 0.03)], (0.22, 0.20, 0.42), (0, 0, 1), grey, lid, 12); k.box((0.18, 0.13, 0.468), (0.10, 0.26, 0.055), red, 0.018, lid, (0, 0, -18)); k.turn([(0.028, 0), (0.028, 0.035), (0.012, 0.045), (0.0, 0.04)], (0.142, 0.012, 0.468), (-0.31, -0.95, 0), grey, lid, 8)
    k.tube([(-0.37, 0.20, 0.33), (-0.36, 0.20, 0.42), (-0.24, 0.20, 0.455), (-0.10, 0.20, 0.42), (-0.09, 0.20, 0.33)], 0.038, dark, ring=7, steps=11); k.turn([(0.075, 0), (0.075, 0.05), (0.0, 0.055)], (0.28, -0.26, 0.34), (0, 0, 1), red, seg=12)

@block("Whetstone", husk=0.2)
def whetstone(k):
    """A two-grit sharpening stone in a wooden cradle, wet and worn hollow; it breaks across."""
    S = np.array([(-0.30, 0, 0.1), (0.02, 0.05, 0.1), (0.33, 0, 0.1)]); worn = lambda p: 0.040 * np.exp(-((p[:, 0] / 0.30) ** 2)) * smoothstep(0.1, 0.3, p[:, 2])
    n = M("Stone"); z = n.add(n.z, n.mul(n.sub(n.fbm(6, 2), 0.5), 0.01)); up = n.range(z, 0.128, 0.134); g = n.fbm(85, 2, 0.8); f = n.fbm(5, 4); c = n.mix(n.ramp(g, [(0.3, lin("#7e3f22")), (0.7, lin("#c4703c"))]), n.ramp(n.add(n.mul(g, 0.5), n.mul(f, 0.5)), [(0.3, lin("#6d8298")), (0.7, lin("#aebfcf"))]), up); scr = n.range(n.fbm(1.0, 2, 0.5, (70, 7, 20)), 0.60, 0.68); c = n.mix(c, lin("#dfe9f1"), n.mul(n.mul(scr, up), 0.5)); wet = n.mul(up, n.range(n.fbm(3, 3), 0.48, 0.54)); c = n.mix(c, n.mix(c, (0.45, 0.52, 0.60), 1.0, "MULTIPLY"), n.mul(wet, 0.75))
    k.sculpt(lambda p: sd_box(p, (0.455, 0.36, 0.30), 0.03, (0, 0, 0.17)) + worn(p), lambda p: 0.008 * (vnoise(p, 14, 3) - 0.5), n.done(c, 0, n.mix(0.72, 0.10, wet), normal=n.bump(n.add(n.mul(g, 0.6), n.mul(scr, -0.5)), 0.5, 0.005)), tris=1000, seeds=S, parts=[k.part(pivot=(-0.45, 0, -0.1), axis=(0, 1, 0), angle=-5, move=(-0.02, 0, 0), start=0.3, end=1), k.part(pivot=(0, 0, 0), move=(0, 0, 0.022), axis=(0, 0, 1), angle=3, start=0.1, end=0.8), k.part(pivot=(0.45, 0, -0.1), axis=(0, 1, 0), angle=6, move=(0.02, 0, 0), start=0.0, end=0.8)], warp=0.04, gap=0.0015, round_=0.002)
    w, st = timber(lin("#a8743f"), lin("#5c3518"), 0, 0.6), metal(lin("#c2a15a"), 0.3); k.box((0, 0, -0.33), (0.99, 0.94, 0.33), w, 0.03)
    for s in (-1, 1): k.box((0, s * 0.425, -0.12), (0.99, 0.095, 0.17), w, 0.022); k.box((s * 0.475, 0, -0.10), (0.05, 0.76, 0.20), w, 0.015); [k.ball((x, s * 0.478, -0.12), (0.030, 0.012, 0.030), st, seg=7) for x in (-0.36, 0, 0.36)]
    d = smooth((0.55, 0.75, 0.9), 0.03, 0.02)
    for x, y, r in ((0.32, -0.18, 0.030), (0.37, -0.08, 0.017), (-0.30, 0.20, 0.026), (-0.36, 0.12, 0.014)): k.ball((x, y, 0.465), (r, r, r * 0.5), d, seg=8)

@block("WoodChips")
def wood_chips(k):
    """A heap of fresh chips pressed into a block."""
    k.box((0, 0, 0), (0.80, 0.80, 0.80), smooth(lin("#8a5a2a"), 0.9), 0.03); ms = [timber(lin("#f2d7a0"), lin("#c08a48"), a, 0.8, 1.2) for a in range(2)]
    for p, d in k.spots(120, 0.088, (1, 1, 1, 1, 1.9, 0.5), 0.425, 5, 0.40):
        t = k.rng.uniform(-26, 26, 3); t[2] = k.rng.uniform(0, 180); s = (k.rng.uniform(0.17, 0.30), k.rng.uniform(0.10, 0.17), k.rng.uniform(0.028, 0.05)); R = rot(*(t if abs(d[2]) > 0.5 else (90 + t[0], t[1] * 0.5 + (90 if False else t[2] * 0.0), 0 if abs(d[1]) > 0.5 else 90)))
        from mathutils import Matrix
        e = [math.degrees(q) for q in Matrix(R.tolist()).to_euler()]; k.box(p, s, ms[int(k.rng.integers(2))], 0.008, 0, e, True, low_seg=0, taper=k.rng.uniform(0, 0.25))

@block("Charcoal", glow=(0.8, 2.2), husk=0.3)
def charcoal(k):
    """A charred log end, cracked into squares, embers still alive in the cracks."""
    S = np.array([(0.25, -0.22, 0.2), (-0.25, -0.1, 0.25), (0.05, 0.28, 0.1), (0.0, -0.05, -0.32)]); W = lambda p: p + 0.05 * (np.stack([vnoise(p, 6, s) for s in (1, 2, 3)], -1) - 0.5)
    def crack(p): return crack_cells(W(p), 5.2, 12, (1, 1, 0.72), 0.55)
    def rel(p): d, num = crack(p); return 0.040 * smoothstep(0.0, 0.055, d) - 0.034 + 0.030 * (num - 0.5) + 0.012 * (vnoise(p * V(1, 1, 0.3), 34, 9) - 0.5)
    n = M("Char"); d, num, cut = n.attr("d"), n.attr("num"), n.attr("cut"); f = n.fbm(1.0, 4, 0.7, (55, 55, 9)); g = n.fbm(9, 4); c = n.tint(n.ramp(n.add(n.mul(f, 0.65), n.mul(g, 0.3)), [(0.28, (0.007, 0.007, 0.008)), (0.55, (0.028, 0.027, 0.029)), (0.8, (0.085, 0.083, 0.088))]), num, 0.7, 1.4); ash = n.mul(n.range(d, 0.5, 0.95), n.range(n.fbm(14, 4, 0.7), 0.56, 0.66)); c = n.mix(c, (0.34, 0.33, 0.33), n.mul(ash, 0.55)); sheen = n.range(n.fbm(6, 2), 0.55, 0.65)
    hot = n.mul(n.max(n.mul(n.range(d, 0.42, 0.0), n.range(n.fbm(3.0, 2), 0.47, 0.60)), n.mul(cut, 0.55)), n.range(n.fbm(18, 3), 0.25, 0.6, 0.35, 1.0)); em = n.ramp(hot, [(0.0, (0, 0, 0)), (0.3, (0.22, 0.012, 0)), (0.65, (0.95, 0.14, 0.006)), (1.0, (1.0, 0.45, 0.06))])
    k.sculpt(lambda p: super_ball(p, 0.478, 9), rel, n.done(c, 0.05, n.mix(0.72, 0.34, sheen), em, n.bump(n.add(f, n.mul(g, 0.4)), 0.8, 0.010)), lambda v: dict(d=smoothstep(0, 0.055, crack(v)[0]), num=crack(v)[1]), tris=2300, seeds=S, parts=k.burst(S, 0.05, 7), warp=0.05)
