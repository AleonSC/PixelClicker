"""Great Oak block: a cube-shaped piece of an old oak. Parts 0..4 = five wedges that split apart along the grain as the block is hit (what stands on a wedge moves with it)."""
from common import *
from scipy.spatial import cKDTree
import random

VOXEL = float(os.environ.get("VOXEL", "0.005"))
HALF, TOP, PITH = 0.408, 0.405, np.array([0.02, 0.025])
CUTS = [math.radians(a) for a in (-126, -50, 20, 92, 163)]       # where the trunk splits (the front, -90, stays whole: the bird's hollow is there)
rng = np.random.default_rng(4); rnd = random.Random(4)
HOLE, HOLLOW = np.array([-0.015, -0.425, 0.035]), np.array([0.108, 0.180, 0.134])

# ---------------------------------------------------------------- shape

def flare(z): return smoothstep(-0.20, -0.52, z)

def side(p):
    """Distance to the plain trunk's side: a round-cornered square that spreads into roots at the foot."""
    fl = flare(p[:, 2]); ang = np.arctan2(p[:, 1], p[:, 0]); roots = np.maximum(0, np.cos(4 * (ang - math.pi / 4))) ** 0.7
    h = HALF + 0.012 * (vnoise(p * [1, 1, 0.6], 3.0, 8) - 0.5) + fl * (0.030 + 0.036 * roots)
    q = np.abs(p[:, :2]) - (h - 0.20)[:, None]
    return np.linalg.norm(np.maximum(q, 0), axis=1) + np.minimum(q.max(1), 0) - 0.20

# bark plates: cells stretched along the trunk; the furrows run where two cells meet
_S = rng.uniform(-0.62, 0.62, (1050, 3)); _S = _S[np.abs(np.max(np.abs(_S[:, :2]), 1) - 0.43) < 0.10]
STRETCH = np.array([1, 1, 0.27]); _T = cKDTree(_S * STRETCH * [1, 1, 1])

def furrows(p):
    """0 in the bottom of a furrow, 1 on a plate; plus the plate's own number 0..1."""
    w = np.stack([vnoise(p * [1, 1, 0.45], 9, 21), vnoise(p * [1, 1, 0.45], 9, 22), vnoise(p, 7, 23)], -1) - 0.5
    q = (p + w * [0.055, 0.055, 0.10]) * STRETCH; d, i = _T.query(q, k=2)
    return smoothstep(0.003, 0.040, d[:, 1] - d[:, 0]), (i[:, 0] * 0.618034) % 1.0

def bark_relief(p):
    """How far the bark stands out from (or sinks into) the plain trunk."""
    f, num = furrows(p); fibre = vnoise(p * [1, 1, 0.12], 60, 40) - 0.5; flake = vnoise(p * [1, 1, 0.5], 26, 41) - 0.5
    return -0.042 * (1 - f) + 0.004 + 0.018 * (num - 0.5) * f + 0.012 * fibre + 0.014 * flake

def moss_height(p, s):
    """Moss thickness: on the rim, on the back-left (its 'north' side) and round the foot."""
    n = fbm(p, 5.0, 3, 90); north = smoothstep(0.15, 0.55, (-p[:, 0] * 0.6 + p[:, 1] * 0.75) * 1.1); rim = smoothstep(0.30, 0.44, p[:, 2]); foot = smoothstep(-0.34, -0.48, p[:, 2])
    want = np.clip(0.75 * north * (0.45 + 0.55 * rim) + 0.55 * rim * smoothstep(0.42, 0.62, vnoise(p, 3.1, 93)) + 0.55 * foot, 0, 1)
    m = smoothstep(0.60, 0.86, n * 0.75 + want * 0.62); clump = 0.55 + 0.75 * vnoise(p, 30, 95)
    return m * clump * 0.030 * smoothstep(0.075, 0.02, -s)

def split_warp(p):
    """The bent space the splits are flat in, so a crack wanders and shows torn fibres (both sides match)."""
    a = np.stack([fbm(p * [1, 1, 0.5], 3.6, 3, 71), fbm(p * [1, 1, 0.5], 3.6, 3, 72)], -1) - 0.5; b = np.stack([vnoise(p * [1, 1, 0.09], 46, 73), vnoise(p * [1, 1, 0.09], 46, 74)], -1) - 0.5
    return p[:, :2] + 0.13 * a + 0.014 * b

def wedge(p, i):
    q = split_warp(p) - PITH; a, b = CUTS[i], CUTS[(i + 1) % len(CUTS)]
    return np.maximum(q[:, 0] * math.sin(a) - q[:, 1] * math.cos(a), -q[:, 0] * math.sin(b) + q[:, 1] * math.cos(b))

def ring_of(p):
    """0 at the pith .. 1 under the bark: round rings in the middle, the trunk's own shape outside."""
    q = p[:, :2] - PITH * (1 - np.clip(np.linalg.norm(p[:, :2], axis=1) / 0.4, 0, 1))[:, None]
    r = np.linalg.norm(q, axis=1) / HALF; sq = 1 + side(p) / HALF; t = smoothstep(0.1, 0.95, sq); w = fbm(p * [1, 1, 0.25], 4.5, 3, 60) - 0.5
    return r * (1 - t) + sq * t + 0.055 * w

# ---------------------------------------------------------------- materials

def oak_material():
    n = Nodes("Oak"); p = n.attr("gc", True); x, y, z = n.xyz(p); fur = n.attr("fur"); num = n.attr("num"); wood = n.attr("wood"); endg = n.attr("end"); moss = n.attr("moss"); ring = n.attr("ring"); hollow = n.attr("hollow")
    fib = n.noise(n.vscale(p, (70, 70, 7)), 1.0, 5, 0.65); blot = n.noise(p, 7, 5, 0.6); fine = n.noise(p, 75, 3, 0.7)
    # bark
    b = n.ramp(n.add(n.mul(fur, 0.55), n.add(n.mul(fib, 0.36), n.mul(blot, 0.16))), [(0.16, (0.014, 0.0085, 0.0055)), (0.42, (0.088, 0.052, 0.031)), (0.66, (0.215, 0.138, 0.086)), (0.90, (0.42, 0.315, 0.215))])
    b = n.mix(b, n.ramp(num, [(0, (0.70, 0.66, 0.64)), (0.5, (1, 1, 1)), (1, (1.30, 1.20, 1.08))]), 1.0, "MULTIPLY")
    lich = n.mul(n.mul(n.range(n.noise(p, 12, 5, 0.7), 0.56, 0.66), n.range(n.noise(p, 2.7, 2), 0.46, 0.60)), n.range(fur, 0.4, 0.9)); b = n.mix(b, n.mix((0.30, 0.36, 0.27), (0.42, 0.44, 0.36), fine), n.mul(lich, 0.75))
    # end grain: growth rings, dark late wood, pale rays, saw marks
    ph = n.math("FRACT", n.mul(ring, 21.0)); late = n.mul(n.range(ph, 0.45, 0.93), n.range(ph, 0.94, 1.0, 1, 0)); wide = n.math("FRACT", n.mul(ring, 7.0)); heart = n.range(n.add(ring, n.mul(n.sub(blot, 0.5), 0.10)), 0.60, 0.72, 1, 0)
    ang = n.math("ARCTAN2", n.sub(y, 0.02), n.sub(x, 0.02)); ray = n.mul(n.range(n.noise(n.vec(n.mul(ang, 26), n.mul(ring, 1.6), 0.0), 1.0, 2, 0.5), 0.58, 0.70), n.range(ring, 0.05, 0.4)); pores = n.range(n.noise(p, 130, 2), 0.42, 0.56)
    e = n.mix((0.66, 0.40, 0.185), (0.44, 0.205, 0.075), heart); e = n.mix(e, (0.215, 0.085, 0.028), n.mul(late, n.range(n.noise(p, 9, 3), 0.25, 0.7, 0.55, 0.95))); e = n.mix(e, (0.80, 0.55, 0.30), n.mul(ray, 0.45))
    e = n.mix(e, n.mix(e, (0.62, 0.55, 0.50), 1.0, "MULTIPLY"), n.mul(n.sub(1.0, pores), 0.5)); e = n.mix(e, (0.10, 0.045, 0.020), n.range(ring, 0.905, 0.965)); e = n.mix(e, (0.16, 0.066, 0.024), n.range(ring, 0.0, 0.035, 0.9, 0))
    # the torn inside of a split: fresh, pale, stringy
    s = n.ramp(n.add(n.mul(fib, 0.85), n.mul(blot, 0.2)), [(0.25, (0.33, 0.150, 0.050)), (0.50, (0.66, 0.375, 0.150)), (0.80, (0.90, 0.63, 0.34))]); s = n.mix(s, n.mix(s, (0.80, 0.58, 0.42), 1.0, "MULTIPLY"), heart); s = n.mix(s, (0.10, 0.045, 0.02), n.range(ring, 0.93, 0.99))
    w = n.mix(s, e, endg); c = n.mix(b, w, wood); c = n.mix(c, (0.020, 0.011, 0.007), n.mul(hollow, 0.85))
    g = n.ramp(n.add(n.mul(fine, 0.7), n.mul(n.noise(p, 22, 3), 0.42)), [(0.32, (0.018, 0.040, 0.005)), (0.54, (0.075, 0.150, 0.014)), (0.80, (0.24, 0.36, 0.045))]); c = n.mix(c, g, moss)
    saw = n.math("SINE", n.add(n.mul(n.add(x, n.mul(y, 0.35)), 210), n.mul(blot, 5)))
    h_end = n.add(n.add(n.mul(late, 0.28), n.mul(pores, 0.16)), n.mul(saw, 0.05)); h = n.mix(n.mul(fib, 0.9), h_end, n.mul(wood, endg)); h = n.mix(h, n.mul(fine, 1.5), moss)
    return n.done(c, 0.0, n.mix(n.mix(0.86, 0.62, n.mul(wood, endg)), 0.96, moss), normal=n.bump(h, 0.85, 0.009))

def leaf_material():
    n = Nodes("Leaf"); g = n.attr("gc", True); u, v, k = n.xyz(g); p = n.pos(); av = n.math("ABSOLUTE", v)
    mid = n.range(av, 0.0, 0.05, 1, 0); q = n.math("FRACT", n.sub(n.mul(u, 5.0), n.mul(av, 1.9))); vein = n.mul(n.add(n.range(q, 0.0, 0.07, 1, 0), n.range(q, 0.93, 1.0)), n.range(av, 0.02, 0.08))
    c = n.ramp(n.add(n.mul(k, 0.62), n.mul(n.noise(p, 34, 3), 0.42)), [(0.15, (0.028, 0.085, 0.010)), (0.45, (0.085, 0.215, 0.018)), (0.75, (0.25, 0.39, 0.035)), (0.98, (0.62, 0.42, 0.05))]); c = n.mix(c, (0.46, 0.56, 0.15), n.mul(n.sat(n.add(mid, n.mul(vein, 0.7))), 0.60))
    return n.done(c, 0.0, 0.48, normal=n.bump(n.sub(n.mul(n.noise(p, 45, 2), 0.3), n.add(mid, n.mul(vein, 0.7))), 0.7, 0.004))

def nut_material():
    n = Nodes("Acorn"); g = n.attr("gc", True); u, v, k = n.xyz(g); p = n.pos(); st = n.noise(n.vscale(g, (22, 2.5, 1)), 1.0, 3)
    nut = n.ramp(n.add(n.mul(v, 0.6), n.mul(st, 0.45)), [(0.2, (0.115, 0.036, 0.008)), (0.55, (0.37, 0.150, 0.032)), (0.9, (0.66, 0.35, 0.105))]); sc = n.voronoi(p, 130); cap = n.ramp(sc, [(0.0, (0.36, 0.235, 0.120)), (0.6, (0.085, 0.045, 0.020))])
    return n.done(n.mix(nut, cap, k), 0.0, n.mix(0.24, 0.85, k), normal=n.bump(n.mul(n.sub(1.0, sc), k), 0.9, 0.006))

def shelf_material():
    n = Nodes("Bracket"); g = n.attr("gc", True); r, up, _ = n.xyz(g); p = n.pos(); w = n.add(r, n.mul(n.sub(n.noise(p, 26, 3), 0.5), 0.12))
    top = n.ramp(w, [(0.10, (0.075, 0.030, 0.014)), (0.36, (0.215, 0.075, 0.022)), (0.50, (0.46, 0.185, 0.045)), (0.60, (0.17, 0.060, 0.020)), (0.76, (0.62, 0.30, 0.075)), (0.90, (0.80, 0.55, 0.22)), (0.97, (0.92, 0.82, 0.58))])
    band = n.math("SINE", n.mul(w, 46)); return n.done(n.mix((0.74, 0.62, 0.42), top, up), 0.0, 0.45, normal=n.bump(n.add(n.mul(band, 0.2), n.mul(n.noise(p, 60, 2), 0.3)), 0.6, 0.006))

def plain_material(name, a, b, rough, scale=60, bump=0.3):
    n = Nodes(name); p = n.pos(); k = n.noise(p, scale, 3, 0.7); return n.done(n.mix(a, b, n.range(k, 0.3, 0.7)), 0.0, rough, normal=n.bump(k, bump, 0.004))

# ---------------------------------------------------------------- build

pairs = []

def add(ob, part, gc=None, low=None):
    """A small thing on a wedge: it is its own game mesh (or 'low'), baked onto itself."""
    nv = len(ob.data.vertices); set_attr(ob, "part", part); set_attr(ob, "gc", coords(ob) if gc is None else gc, "FLOAT_VECTOR")
    if low is None: low = ob.copy(); low.data = ob.data.copy(); bpy.context.scene.collection.objects.link(low)
    pairs.append((ob, low))

def wedge_of(x, y):
    """Which wedge stands under this spot (by angle round the pith)."""
    a = math.atan2(y - PITH[1], x - PITH[0])
    for i in range(len(CUTS)):
        lo, hi = CUTS[i], CUTS[(i + 1) % len(CUTS)]; span = (hi - lo) % (2 * math.pi)
        if (a - lo) % (2 * math.pi) < span: return i
    return 0

def trunk(mat):
    g = Grid((-0.53, -0.53, -0.515), (0.53, 0.53, 0.515), VOXEL); shape = g.p.shape[:3]; P = g.p.reshape(-1, 3)
    rough = rounded_box(g.p, (0.50, 0.50, 0.52), 0.15).reshape(-1); m = rough < 0.03; p = P[m]
    s = np.concatenate([side(p[i:i + 800000]) for i in range(0, len(p), 800000)]); d = s.copy(); near = np.abs(s) < 0.085; q = p[near]
    relief = bark_relief(q); mo = moss_height(q, s[near]); hill = np.linalg.norm((q - HOLE) * [1, 0.55, 0.78], axis=1); burl = 0.034 * np.exp(-((hill - 0.146) / 0.030) ** 2); relief = np.where(relief < 0, relief * smoothstep(0.125, 0.19, hill), relief)
    d[near] = s[near] - np.maximum(relief + mo, -0.05) - burl * (1 + 0.5 * (vnoise(q, 24, 50) - 0.5))
    # the sawn top sits a little inside a ragged rim of bark
    rim = TOP + 0.040 + 0.030 * (vnoise(p, 13, 51) - 0.5) + 0.018 * (vnoise(p, 34, 52) - 0.5); sawn = TOP + 0.004 * (vnoise(p, 5, 53) - 0.5); topz = np.where(s > -0.040, rim, sawn)
    d = smax(d, p[:, 2] - topz, 0.010); d = np.maximum(d, -0.494 - p[:, 2])
    hollow = np.linalg.norm((p - HOLE) / HOLLOW, axis=1) - 1; d = smax(d, -hollow * 0.110, 0.014)
    for i in range(len(CUTS)):
        dd = np.full(len(P), 0.05, np.float32); dd[m] = smax(d, wedge(p, i) + 0.0022 + 0.0035 * smoothstep(0.1, 0.45, p[:, 2]) * vnoise(p, 6, 88), 0.004)
        v, f = g.mesh(dd.reshape(shape)); hi = fast_mesh(f"wedge{i}", v, f, mat); modify(hi, "SMOOTH", factor=0.4, iterations=1); v = coords(hi)
        s = side(v); fu, num = furrows(v); cut = wedge(v, i); hol = np.linalg.norm((v - HOLE) / HOLLOW, axis=1)
        nz = np.zeros(len(v) * 3, np.float32); hi.data.vertices.foreach_get("normal", nz); nz = nz.reshape(-1, 3)[:, 2]
        inner = smoothstep(-0.038, -0.045, s) * np.maximum(v[:, 2] > TOP - 0.022, v[:, 2] < -0.485); split = smoothstep(-0.011, -0.006, cut) * smoothstep(-0.034, -0.042, s)
        endg = smoothstep(0.55, 0.8, np.abs(nz)) * (1 - split * (np.abs(nz) < 0.8)) * inner; wood = np.maximum(inner, split)
        set_attr(hi, "gc", v, "FLOAT_VECTOR"); set_attr(hi, "part", i); set_attr(hi, "fur", fu); set_attr(hi, "num", num); set_attr(hi, "wood", wood); set_attr(hi, "end", endg); set_attr(hi, "ring", ring_of(v))
        set_attr(hi, "moss", smoothstep(0.0035, 0.010, moss_height(v, s)) * (1 - wood)); set_attr(hi, "hollow", smoothstep(1.12, 0.98, hol))
        area = (np.linalg.norm(np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]), axis=1) / 2).sum()
        pairs.append((hi, low_from(hi, int(1050 * area), f"low{i}")))

def leaf(base, yaw, pitch, roll, length, tone, mat, part):
    """One lobed oak leaf, bent a little; both sides are drawn (a second, flipped layer)."""
    N, half = 15, 3; vs, gc = [], []
    lobes = lambda t: (0.10 + 0.27 * math.sin(math.pi * min(1, t * 0.86 + 0.06)) ** 0.8 * (0.70 + 0.42 * math.sin(t * math.pi * 7.4 - 0.9))) * (1 if t < 0.97 else 0.45) * min(1, 0.22 + t * 3.4)
    for i in range(N + 1):
        t = i / N; w = lobes(t)
        for j in range(-half, half + 1):
            s = j / half; x, y = t, w * s; z = -0.30 * t * t + 0.10 * t + 0.11 * abs(y) * 2 - 0.05 * math.sin(t * 15) * abs(s) ** 2; vs.append((x * length, y * length, z * length)); gc.append((t, s, tone))
    W = 2 * half + 1; fs = [(a, a + W, a + W + 1, a + 1) for i in range(N) for j in range(2 * half) for a in (i * W + j,)]
    v = np.array(vs); n0 = len(v); under = v - [0, 0, 0.0022]; v = np.concatenate([v, under]); fs += [tuple(n0 + q for q in f[::-1]) for f in fs]
    c, s = math.cos, math.sin; Rz = np.array([[c(yaw), -s(yaw), 0], [s(yaw), c(yaw), 0], [0, 0, 1]]); Ry = np.array([[c(pitch), 0, -s(pitch)], [0, 1, 0], [s(pitch), 0, c(pitch)]]); Rx = np.array([[1, 0, 0], [0, c(roll), -s(roll)], [0, s(roll), c(roll)]])
    ob = new_mesh("leaf", v @ (Rz @ Ry @ Rx).T + np.array(base), fs, mat)
    if np.mean([q.normal.z for q in ob.data.polygons][:len(fs) // 2]) < 0: ob.data.flip_normals()
    add(ob, part, np.array(gc + gc))

def lathe_gc(ob, base, axis, height):
    """gc for turned things: (angle, height 0..1, 0)."""
    a = np.array(axis, float); a /= np.linalg.norm(a); v = coords(ob) - np.array(base); u = np.cross(a, [0.2, 0.1, 0.97]); u /= np.linalg.norm(u); w = np.cross(a, u)
    return np.stack([np.arctan2(v @ w, v @ u), (v @ a) / height, np.zeros(len(v))], 1)

def acorn(base, axis, size, part, mat):
    a = np.array(axis, float); a /= np.linalg.norm(a); b = np.array(base, float)
    nut = lathe_mesh([(0.40 * size, 0.0), (0.47 * size, 0.28 * size), (0.43 * size, 0.66 * size), (0.27 * size, 0.96 * size), (0.09 * size, 1.09 * size), (0, 1.20 * size)], b, a, mat, 12); add(nut, part, lathe_gc(nut, b, a, 1.2 * size))
    cap = lathe_mesh([(0, -0.40 * size), (0.09 * size, -0.36 * size), (0.10 * size, -0.22 * size), (0.42 * size, -0.12 * size), (0.57 * size, 0.08 * size), (0.55 * size, 0.24 * size), (0.45 * size, 0.24 * size)], b, a, mat, 12)
    q = lathe_gc(cap, b, a, 1.0); q[:, 2] = 1; add(cap, part, q)

def bracket(pos, out, r, part, mat):
    """A shelf fungus: half of it sits inside the bark."""
    o = np.array([out[0], out[1], 0.0]); o /= np.linalg.norm(o); prof = [(0, 0.30), (0.42, 0.27), (0.78, 0.16), (0.96, 0.05), (1.0, -0.02), (0.92, -0.07), (0.5, -0.14), (0, -0.20)]
    ob = lathe_mesh([(q * r, h * r) for q, h in prof], np.array(pos) - [0, 0, 0], (o[0] * 0.10, o[1] * 0.10, 1), mat, 20); v = coords(ob); rel = v - np.array(pos); rr = np.linalg.norm(rel[:, :2], axis=1) / r
    ang = np.arctan2(rel[:, 1], rel[:, 0]); wav = 1 + 0.07 * np.sin(ang * 5 + r * 90) + 0.04 * np.sin(ang * 9); v[:, :2] = np.array(pos)[:2] + rel[:, :2] * wav[:, None]; v[:, 2] -= 0.10 * r * rr ** 2 * np.sin(ang * 3 + 1)
    set_coords(ob, v); add(ob, part, np.stack([rr, (rel[:, 2] / r > -0.045).astype(float), rr * 0], 1))

def build():
    reset(); ALL.clear(); pairs.clear()
    oak, leafm, nut, shelf = oak_material(), leaf_material(), nut_material(), shelf_material()
    twig = plain_material("Twig", (0.085, 0.045, 0.022), (0.26, 0.165, 0.085), 0.85, 90, 0.8); egg = plain_material("Egg", (0.13, 0.46, 0.52), (0.22, 0.62, 0.66), 0.35, 40, 0.05)
    trunk(oak)
    # the bird's hollow: a woven nest and three eggs
    front = wedge_of(HOLE[0], -0.42); nc = HOLE + [0, 0.056, -0.088]
    for k in range(9):
        a0 = rnd.uniform(0, 6.28); r = rnd.uniform(0.052, 0.073); lift = rnd.uniform(-0.012, 0.022); tilt = rnd.uniform(-0.18, 0.18)
        ring = [nc + [r * math.cos(a0 + t), r * 0.95 * math.sin(a0 + t), lift + tilt * r * math.cos(t * 1.0 + a0) + 0.004 * math.sin(3 * t + k)] for t in np.linspace(0, 2 * math.pi, 15)[:-1]]
        add(tube_mesh(ring, 0.0062, twig, 5, True), front)
    for dx, dy, rz in ((-0.026, -0.010, 0.2), (0.024, -0.014, -0.3), (0.0, 0.026, 0.1)):
        e = lathe_mesh([(0, -0.024), (0.013, -0.019), (0.0205, -0.006), (0.0205, 0.006), (0.0145, 0.019), (0.007, 0.0265), (0, 0.029)], nc + [dx, dy, 0.012], (rz, 0.35, 1), egg, 12); add(e, front)
    # shelf fungi climbing one corner, one on the far side
    for pos, out, r in (((0.400, -0.185, -0.010), (1, -0.1), 0.098), ((0.418, -0.070, -0.125), (1, 0.1), 0.074), ((0.408, -0.245, -0.190), (1, -0.3), 0.060), ((-0.225, 0.412, -0.090), (-0.1, 1), 0.088), ((-0.115, 0.420, 0.030), (0.1, 1), 0.062)):
        bracket(pos, out, r, wedge_of(pos[0], pos[1]), shelf)
    # an oak sprig lying on the sawn top: a twig, leaves and two acorns
    b = np.array([0.255, 0.225, TOP + 0.006]); part = wedge_of(0.24, 0.21)
    add(tube_mesh([b + [0.075, 0.110, 0.012], b + [0.045, 0.060, 0.020], b + [0.010, 0.012, 0.020], b + [-0.040, -0.030, 0.016], b + [-0.095, -0.050, 0.013]], [0.0095, 0.0085, 0.0075, 0.006, 0.004], twig, 7), part)
    for (dx, dy), yaw, pitch, roll, ln, tone in (((-0.080, -0.046), 3.45, 0.30, 0.10, 0.215, 0.35), ((-0.045, -0.030), 4.65, 0.30, -0.25, 0.200, 0.62), ((0.000, 0.005), 2.55, 0.34, 0.2, 0.195, 0.10), ((0.018, 0.022), 5.65, 0.30, -0.15, 0.165, 0.86), ((0.045, 0.062), 1.95, 0.30, 0.2, 0.150, 0.48)):
        leaf(b + [dx, dy, 0.020], yaw, pitch, roll, ln, tone, leafm, part)
    acorn(b + [0.030, -0.040, 0.029], (0.75, -0.8, 0.10), 0.060, part, nut); acorn(b + [-0.012, -0.074, 0.028], (-0.10, -1, 0.06), 0.054, part, nut)
    return pairs

def wedge_parts():
    """Every wedge leans out over its own foot; they let go one after the other."""
    out = []
    for i in range(len(CUTS)):
        a, b = CUTS[i], CUTS[(i + 1) % len(CUTS)]; m = a + ((b - a) % (2 * math.pi)) / 2; o = np.array([math.cos(m), math.sin(m), 0.0]); st = (0.0, 0.14, 0.05, 0.22, 0.10)[i]
        out.append(Part(pivot=o * 0.36 + [0, 0, -0.49], move=o * 0.020, axis=np.cross([0, 0, 1], o), angle=(5.4, 4.6, 5.2, 4.4, 5.6)[i], start=st, end=(0.92, 1.0, 0.95, 1.0, 0.98)[i]))
    return out

if __name__ == "__main__":
    size = int(os.environ.get("BAKE", "2048"))
    build(); parts = wedge_parts()
    print("high", sum(len(h.data.polygons) for h, _ in pairs), "low", sum(tri_count(l) for _, l in pairs), flush=True)
    def uvs(low): drop_hidden(low, parts); unwrap(low, 0.002, 60); weight_uvs(low, lambda f: 0.45 if f.calc_center_median().z < -0.485 else 1.25 if (f.normal.z > 0.6 and f.calc_center_median().z > 0.38) else 1.0, 0.002)
    low, maps = bake_apart(pairs, "GreatOak", uvs, size, 0.018, 0.045)
    rest = coords(low); pose(low, parts, 0.0, rest); shut = bake_ao(low, size // 2, 40, 0.20); pose(low, parts, 1.0, rest); wide = bake_ao(low, size // 2, 40, 0.20); set_coords(low, rest)
    save_maps("GreatOak", maps, np.where(shut < 0.10, wide, np.minimum(1, 0.65 * shut + 0.35 * wide)), size, 0.75)
    export(low, "GreatOak", parts, (0.0, 0.0), 0.35)
    if os.environ.get("SAVE_BLEND"): bpy.ops.wm.save_as_mainfile(filepath=os.environ["SAVE_BLEND"], compress=True)
