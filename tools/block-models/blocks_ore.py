"""Mining: the ores, Stone (Rock), Bedrock and the Gas Pocket."""
from kit import *

ROCK = dict(dark=(0.030, 0.027, 0.027), mid=(0.105, 0.097, 0.094), light=(0.235, 0.220, 0.210))

def ore(k, host, metal_a, metal_b, lumps, vein, pieces=6, rough=0.3, shine=0.55, patina=None, tris=2600, bed=0.0, glint=0.0):
    """A chunk of rock with metal in it. lumps(p, centre, i) = the distance to nugget / crystal i; vein = (how wide, how winding) or None; patina = a colour that gathers round the metal."""
    S = k.rng.uniform(-0.34, 0.34, (pieces, 3)); S[0] = (0.22, -0.22, 0.30); S[1] = (-0.26, 0.10, 0.28); S[2] = (0.18, 0.28, 0.20); sp = k.spots(17, 0.21, (1, 1, 1, 1, 2.2, 0.4), 0.455, len(k.name)); C = np.array([c for c, _ in sp], np.float32); size = k.rng.uniform(0.75, 1.3, len(C))
    def metals(p):
        d = np.full(len(p), 9.0, np.float32); num = np.zeros(len(p))
        for i, c in enumerate(C):
            m = length(p - c) < 0.17
            if m.any(): q = lumps(p[m] - c, i, size[i]); b = d[m]; num[m] = np.where(q < b, i / len(C), num[m]); d[m] = np.minimum(b, q)
        return d, num
    def rock_relief(p):
        d, num = crack_cells(p + 0.05 * np.stack([vnoise(p, 6, s) for s in (1, 2, 3)], -1), 3.4, 5, (1, 1, 1 + bed)); return 0.034 * smoothstep(0, 0.07, d) + 0.055 * (num - 0.5) + 0.035 * (fbm(p, 8, 4, 9) - 0.5) - 0.014
    def base(p): return np.minimum(sd_box(p, 0.462, 0.04), metals(p)[0])
    plain = lambda p: sd_box(p, 0.462, 0.04)
    def relief(p): d, _ = metals(p); return rock_relief(p) * smoothstep(-0.002, 0.03, d - np.maximum(plain(p), -0.03))
    def veins(p):
        if vein is None: return np.zeros(len(p))
        w, bend = vein; q = p + (np.stack([fbm(p, 3, 3, s) for s in (31, 32, 33)], -1) - 0.5) * bend; f = np.minimum(np.abs(q @ V(0.75, 0.35, 0.60) - 0.06), np.abs(q @ V(-0.45, 0.80, 0.42) + 0.13)); return smoothstep(w, w * 0.45, f + 0.03 * (vnoise(p, 22, 35) - 0.5))
    def attrs(v): d, num = metals(v); r = plain(v) - rock_relief(v); return dict(ore=smoothstep(0.004, -0.004, d - np.maximum(r, -0.02) * 0.6), num=num, halo=smoothstep(0.055, 0.0, d), vein=veins(v))
    n = M(k.name); a, cut, num, halo, ve = n.attr("ore"), n.attr("cut"), n.attr("num"), n.attr("halo"), n.attr("vein")
    f = n.fbm(7, 5, 0.65, (1, 1, 1 + bed)); g = n.fbm(55, 3, 0.7); c = n.ramp(n.add(n.mul(f, 0.8), n.mul(g, 0.28)), [(0.28, host["dark"]), (0.55, host["mid"]), (0.82, host["light"])]); c = n.mix(c, shade(host["mid"], 0.55), n.mul(cut, 0.55))
    fleck = n.mul(n.range(n.voronoi(n.p, 34), 0.10, 0.22, 1, 0), n.range(n.fbm(5, 2), 0.48, 0.60)); ve2 = n.sat(n.max(n.mul(ve, n.range(n.fbm(16, 3), 0.34, 0.50)), n.mul(fleck, n.add(0.55, n.mul(cut, 0.4))))); me = n.max(a, ve2)
    if patina: c = n.mix(c, patina, n.mul(n.mul(halo, n.inv(a)), n.range(n.fbm(12, 4), 0.38, 0.62)))
    mt = n.mix(metal_b, metal_a, n.range(n.add(n.mul(n.fbm(11, 4), 0.8), n.mul(g, 0.25)), 0.36, 0.68)); mt = n.tint(mt, num, 0.82, 1.18)
    if patina: mt = n.mix(mt, patina, n.mul(n.range(n.fbm(9, 4), 0.56, 0.68), 0.75))
    glow_ = n.mix((0, 0, 0), shade(metal_a, glint), n.mul(me, n.range(n.voronoi(n.p, 21), 0.05, 0.14, 1, 0))) if glint else (0, 0, 0)
    mat = n.done(n.mix(c, mt, me), n.mul(me, shine), n.mix(n.add(0.62, n.mul(g, 0.25)), n.add(rough, n.mul(g, 0.12)), me), glow_, n.bump(n.add(n.mul(f, n.mix(0.8, 0.2, me)), n.add(n.mul(g, 0.4), n.mul(ve2, 0.3))), 0.8, 0.010))
    k.sculpt(base, relief, mat, attrs, tris=tris, seeds=S, parts=k.burst(S, 0.052, 7), warp=0.05)

def nugget(p, i, s, seed=0):
    """A rounded, knobbly nugget."""
    q = p * V(1, 1.0 + 0.3 * math.sin(i * 5), 1.0 + 0.3 * math.cos(i * 3)); return length(q) - 0.074 * s - 0.040 * (vnoise(p + i * 3.1, 17, 70 + seed) - 0.5) - 0.012 * (vnoise(p + i, 40, 71) - 0.5)
def crystal(p, i, s, r=0.056, twist=1.0):
    """Two grown-together cubes."""
    a = rot(i * 77 * twist, i * 41 * twist, i * 29); b = rot(i * 13 + 30, i * 91, i * 57 + 40); return np.minimum(sd_box(p @ a.astype(np.float32), r * s, 0.004), sd_box((p - V(0.03, 0.02, 0.01) * s) @ b.astype(np.float32), r * 0.72 * s, 0.004))
def plate(p, i, s):
    """Stacked flat blades."""
    q = p @ rot(i * 47, i * 31, i * 83).astype(np.float32); d = np.full(len(p), 9.0, np.float32)
    for j in (-1, 0, 1): d = np.minimum(d, sd_box(q, (0.080 * s, 0.056 * s, 0.013), 0.005, (0.014 * j, 0.012 * j, 0.031 * j)))
    return d
def curl(p, i, s):
    """A curl of wire (native silver grows like this)."""
    q = p @ rot(i * 47, i * 31, i * 83).astype(np.float32); return np.minimum(sd_ring(q, 0.055 * s, 0.019, (0, 0, 0), 0), np.minimum(sd_ring(q, 0.042 * s, 0.015, (0.03, 0.025, 0.02), 1), length(p) - 0.036 * s))
def spike(p, i, s):
    """Pointed six-sided crystals."""
    d = np.full(len(p), 9.0, np.float32)
    for j in range(4):
        q = p @ rot(i * 47 + j * 33 - 40, i * 31 + j * 47 - 60, j * 20).astype(np.float32); a = np.arctan2(q[:, 1], q[:, 0]); r = length(q[:, :2]) * np.cos((a % (math.pi / 3)) - math.pi / 6); d = np.minimum(d, np.maximum(np.maximum(r - 0.024 * s, -q[:, 2] - 0.03), (r - 0.024 * s) * 0.55 + (q[:, 2] - 0.085 * s) * 0.55 + 0.012))
    return d

@block("Copper", husk=0.3)
def copper(k): ore(k, ROCK, lin("#e58a52"), lin("#a04a22"), nugget, (0.030, 0.5), patina=lin("#3fa08a"))
@block("Tin", husk=0.3)
def tin(k): ore(k, dict(dark=(0.030, 0.034, 0.040), mid=(0.100, 0.112, 0.128), light=(0.235, 0.255, 0.280)), lin("#dfe6ea"), lin("#8b98a3"), plate, (0.020, 0.35), rough=0.22)
@block("Iron", husk=0.3)
def iron(k): ore(k, dict(dark=(0.050, 0.018, 0.012), mid=(0.165, 0.062, 0.038), light=(0.330, 0.140, 0.082)), lin("#8d8890"), lin("#4d4247"), nugget, (0.060, 0.25), pieces=7, rough=0.38, bed=1.6, patina=lin("#b0522a"))
@block("Lead", husk=0.3)
def lead(k): ore(k, dict(dark=(0.060, 0.058, 0.055), mid=(0.190, 0.185, 0.175), light=(0.400, 0.390, 0.370)), lin("#8a97b8"), lin("#424c66"), crystal, (0.016, 0.4), pieces=7, rough=0.20)
@block("Zinc", husk=0.3)
def zinc(k): ore(k, dict(dark=(0.036, 0.040, 0.050), mid=(0.115, 0.125, 0.150), light=(0.250, 0.270, 0.310)), lin("#c8f0fb"), lin("#6fb4cc"), spike, (0.022, 0.5), pieces=7, rough=0.10, shine=0.25, glint=0.35)
@block("Nickel", husk=0.3)
def nickel(k): ore(k, dict(dark=(0.028, 0.032, 0.022), mid=(0.092, 0.105, 0.072), light=(0.215, 0.235, 0.160)), lin("#e3d5a2"), lin("#94875a"), lambda p, i, s: crystal(p, i, s, 0.050) if i % 2 else nugget(p, i, s), (0.026, 0.45), pieces=7, rough=0.24, patina=lin("#7fae5a"))
@block("Silver", husk=0.3)
def silver(k): ore(k, dict(dark=(0.016, 0.017, 0.022), mid=(0.052, 0.056, 0.070), light=(0.140, 0.148, 0.175)), lin("#f4f6fb"), lin("#a3abbd"), curl, (0.030, 0.7), pieces=8, rough=0.16, glint=0.25, tris=3400)
@block("Gold", husk=0.3)
def gold(k): ore(k, dict(dark=(0.170, 0.150, 0.130), mid=(0.430, 0.400, 0.360), light=(0.760, 0.730, 0.690)), lin("#ffd34a"), lin("#c98a12"), lambda p, i, s: nugget(p, i, s * 1.15), (0.038, 0.7), pieces=8, rough=0.18, glint=0.30, tris=3000)

@block("Rock", size=1024)
def rock(k):
    """Stone: a wall block of chiselled cobbles (the common filler: few triangles)."""
    def cob(p): return crack_cells(p + 0.03 * np.stack([vnoise(p, 5, s) for s in (1, 2, 3)], -1), 2.7, 17, jitter=0.62)
    def rel(p): d, num = cob(p); return 0.050 * smoothstep(0.0, 0.085, d) - 0.044 + 0.030 * (num - 0.5) + 0.018 * (fbm(p, 9, 3, 4) - 0.5)
    n = M("Cobble"); ed, num = n.attr("edge"), n.attr("num"); f = n.fbm(8, 5, 0.65); g = n.fbm(60, 3, 0.7); c = n.ramp(n.add(n.mul(f, 0.75), n.mul(g, 0.32)), [(0.30, (0.115, 0.115, 0.125)), (0.55, (0.245, 0.245, 0.260)), (0.8, (0.43, 0.43, 0.44))]); c = n.tint(c, num, 0.68, 1.28)
    c = n.mix((0.055, 0.052, 0.052), c, n.range(ed, 0.05, 0.6)); c = n.mix(c, (0.13, 0.17, 0.08), n.mul(n.mul(n.range(ed, 0.7, 0.2), n.range(n.fbm(5, 3), 0.52, 0.62)), 0.7))
    k.sculpt(lambda p: sd_box(p, 0.485, 0.06), rel, n.done(c, 0, n.add(0.68, n.mul(g, 0.2)), normal=n.bump(n.add(f, n.mul(g, 0.6)), 0.7, 0.009)), lambda v: dict(edge=smoothstep(0.0, 0.085, cob(v)[0]), num=cob(v)[1]), tris=1500)

@block("Bedrock", husk=0.3)
def bedrock(k):
    """Six-sided columns of near-black basalt, a cold light deep between them; they shear apart."""
    pts = np.array([(x + (0.5 if j % 2 else 0), j * 0.866) for j in range(-3, 4) for x in range(-3, 4)], float) * 0.315 + k.rng.uniform(-0.035, 0.035, (49, 2)); pts = pts[np.abs(pts).max(1) < 0.55]; top = k.rng.uniform(-0.075, 0.0, len(pts))
    P2 = pts.astype(np.float32)
    n = M("Basalt"); ed, cut, num = n.attr("edge"), n.attr("side"), n.attr("num"); f = n.fbm(9, 5, 0.65, (1, 1, 0.5)); g = n.fbm(60, 3, 0.7); c = n.ramp(n.add(n.mul(f, 0.8), n.mul(g, 0.3)), [(0.28, (0.012, 0.012, 0.018)), (0.55, (0.042, 0.043, 0.060)), (0.82, (0.125, 0.128, 0.165))]); c = n.tint(c, num, 0.75, 1.3); c = n.mix(c, (0.24, 0.25, 0.31), n.mul(ed, n.range(g, 0.35, 0.65, 0.2, 0.8)))
    line = n.sin(n.mul(n.add(n.z, n.mul(f, 0.05)), 85)); em = n.mix((0, 0, 0), (0.05, 0.16, 0.42), n.mul(cut, n.range(n.z, 0.30, -0.35, 0, 1)))
    mat = n.done(c, 0.1, n.add(0.42, n.mul(g, 0.3)), em, n.bump(n.add(n.add(f, n.mul(g, 0.5)), n.mul(line, 0.12)), 0.8, 0.010))
    def cells(p):
        D = length(p[:, None, :2] - P2[None]); o = np.sort(D, 1); return D, o
    for i, c in enumerate(P2):
        def base(p, i=i):
            d = np.full(len(p), -9.0, np.float32); a = ((p[:, :2] - P2[i]) ** 2).sum(-1)
            for j in range(len(P2)):
                l = np.linalg.norm(P2[i] - P2[j])
                if j != i and l < 0.72: d = np.maximum(d, (a - ((p[:, :2] - P2[j]) ** 2).sum(-1)) / (2 * l))
            return smax(smax(d + 0.006, sd_box(p, (0.492, 0.492, 0.492), 0.02), 0.012), p[:, 2] - 0.49 - top[i], 0.014)
        o = V(c[0], c[1], 0); r = float(np.linalg.norm(c)); st = float(k.rng.uniform(0, 0.4)); pn = k.part(pivot=(c[0], c[1], -0.4), move=(c[0] * 0.10, c[1] * 0.10, k.rng.uniform(-0.05, 0.075)), axis=np.cross([0, 0, 1], o) if r > 0.05 else (1, 0, 0), angle=k.rng.uniform(1.5, 5) * (r > 0.05), start=st, end=min(1, st + 0.6))
        k.sculpt(base, lambda p: 0.020 * (fbm(p * V(1, 1, 0.7), 8, 3, 6) - 0.5), mat, lambda v, i=i, b=base: dict(num=float((i * 0.618) % 1), side=smoothstep(-0.02, 0.0, _side(v, P2, i)) * smoothstep(0.485, 0.44, np.abs(v[:, :2]).max(1)), edge=smoothstep(0.46 + top[i], 0.485 + top[i], v[:, 2]) * smoothstep(-0.05, -0.01, _side(v, P2, i))), tris=130, voxel=0.0095, part=pn)

def _side(p, P2, i):
    a = ((p[:, :2] - P2[i]) ** 2).sum(-1); d = np.full(len(p), -9.0)
    for j in range(len(P2)):
        l = np.linalg.norm(P2[i] - P2[j])
        if j != i and l < 0.72: d = np.maximum(d, (a - ((p[:, :2] - P2[j]) ** 2).sum(-1)) / (2 * l))
    return d

@block("GasPocket", size=512, see=True, glow=(0.7, 1.6), husk=0.0)
def gas_pocket(k):
    """A swollen bubble of yellow gas held by a broken crust; the crust gives way as you hit it."""
    n = M("Gas"); sw = n.fbm(2.6, 5, 0.6, distort=2.2); c = n.mix(lin("#8f9c12"), lin("#e9f06a"), n.range(sw, 0.35, 0.65)); L = n.range(n.fbm(3, 2), 0.62, 0.66)
    k.sculpt(lambda p: super_ball(p, 0.455, 3.4), lambda p: 0.05 * (fbm(p, 3.5, 2, 3) - 0.45), n.done(c, 0, 0.08, n.mix((0.05, 0.07, 0.0), (0.42, 0.50, 0.04), n.range(sw, 0.4, 0.7)), n.bump(sw, 0.2, 0.02), n.add(0.36, n.mul(n.range(sw, 0.35, 0.65), 0.34))), tris=900, shell=True, voxel=0.011)
    b = smooth(lin("#f4f79a"), 0.2, emit=(0.45, 0.52, 0.06))
    for i in range(9): k.ball(k.rng.uniform(-0.25, 0.25, 3), k.rng.uniform(0.025, 0.07), b, seg=8)
    n = M("Crust"); f = n.fbm(9, 5, 0.65); g = n.fbm(50, 3, 0.7); e = n.attr("low"); c = n.ramp(n.add(n.mul(f, 0.8), n.mul(g, 0.3)), [(0.3, (0.040, 0.038, 0.026)), (0.6, (0.130, 0.122, 0.085)), (0.85, (0.30, 0.285, 0.19))]); c = n.mix(c, lin("#c9cf3a"), n.mul(e, n.range(f, 0.35, 0.6)))
    mat = n.done(c, 0, 0.8, n.mix((0, 0, 0), (0.25, 0.30, 0.02), n.mul(e, 0.7)), n.bump(n.add(f, n.mul(g, 0.5)), 0.8, 0.010)); r = np.random.default_rng(12)
    D = [V(x, y, z) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)] + [V(0, -1, -0.7), V(1, 0.1, -0.6), V(-1, 0, 0.55), V(0.1, 1, 0.5)]
    for i, d in enumerate(D):
        c0 = d * 0.36; pn = k.part(pivot=c0, move=d / np.linalg.norm(d) * r.uniform(0.05, 0.10), axis=r.normal(size=3), angle=r.uniform(8, 20), start=r.uniform(0, 0.4), end=1.0); size = r.uniform(0.16, 0.23)
        def base(p, c0=c0, size=size): return smax(smax(sd_box(p, 0.478, 0.05), -(super_ball(p, 0.425, 3.4)), 0.01), length((p - c0) * V(1, 1, 1)) - size - 0.05 * (vnoise(p, 9, 5 + i) - 0.5), 0.01)
        k.sculpt(base, lambda p: 0.035 * (fbm(p, 9, 3, 6) - 0.5), mat, lambda v: dict(low=smoothstep(0.45, 0.42, super_ball(v, 0, 3.4))), tris=110, voxel=0.010, part=pn)
