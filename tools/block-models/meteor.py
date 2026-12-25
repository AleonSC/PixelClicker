"""Meteor block: a cratered basalt crust in loose plates over a lava core. Part 0 = the core, parts 1.. = the plates (they lift apart as the block is hit)."""
from common import *

VOXEL = float(os.environ.get("VOXEL", "0.0052"))
SHELL, HALF = 0.105, 0.452
rng = np.random.default_rng(11)

def seeds(count=38):
    """Plate centres on the cube's skin, no two too close: big and small plates mixed (a small plate = two centres that came out near each other)."""
    pts = []
    while len(pts) < count:
        p = rng.uniform(-0.46, 0.46, 3); ax = rng.integers(3); p[ax] = 0.46 * rng.choice([-1, 1])
        if np.sort(np.abs(p))[1] > 0.40: continue                      # (never right on an edge: plates wrap round it instead)
        if all(np.linalg.norm(p - q) > rng.uniform(0.17, 0.33) for q in pts): pts.append(p)
    return np.array(pts, np.float32)

SEEDS = seeds()
# craters: (centre on the skin, radius, depth); the top face gets the biggest, off the middle
CRATERS = [((0.10, -0.09, 0.47), 0.165, 0.052), ((-0.24, 0.21, 0.47), 0.095, 0.034), ((-0.27, -0.25, 0.47), 0.060, 0.022), ((0.30, 0.29, 0.47), 0.068, 0.026), ((0.02, 0.33, 0.47), 0.038, 0.014), ((-0.10, 0.02, 0.47), 0.030, 0.012),
           ((-0.13, -0.47, 0.10), 0.135, 0.045), ((0.25, -0.47, -0.20), 0.080, 0.030), ((0.24, -0.47, 0.26), 0.045, 0.017), ((0.47, 0.12, -0.05), 0.145, 0.048), ((0.47, -0.27, 0.22), 0.070, 0.026), ((0.47, -0.20, -0.30), 0.045, 0.016),
           ((-0.47, -0.10, 0.13), 0.120, 0.042), ((-0.47, 0.25, -0.20), 0.085, 0.030), ((-0.47, -0.28, -0.27), 0.050, 0.018), ((0.05, 0.47, 0.12), 0.130, 0.044), ((-0.28, 0.47, -0.22), 0.075, 0.028), ((0.31, 0.47, -0.26), 0.055, 0.020),
           ((0.08, 0.05, -0.47), 0.150, 0.045), ((-0.27, -0.22, -0.47), 0.070, 0.025)]

def crater_height(p):
    """(height change of the skin, crater floor mask) at points p."""
    h = np.zeros(len(p), np.float32); floor = np.zeros(len(p), np.float32)
    wob = 1 + 0.22 * (vnoise(p, 11, 5) - 0.5)
    for c, r, d in CRATERS:
        q = np.linalg.norm(p - np.array(c, np.float32), axis=1) / (r * wob); m = q < 1.7
        bowl = np.where(q < 1, -d * (1 - q ** 2.4), 0); rim = d * 0.46 * np.exp(-((q - 1.02) / 0.14) ** 2)
        h[m] += (bowl + rim)[m]; floor = np.maximum(floor, 1 - smoothstep(0.55, 1.0, q))
    return h, floor

def crater_rim(p):
    out = np.zeros(len(p), np.float32); wob = 1 + 0.22 * (vnoise(p, 11, 5) - 0.5)
    for c, r, d in CRATERS: q = np.linalg.norm(p - np.array(c, np.float32), axis=1) / (r * wob); out = np.maximum(out, np.exp(-((q - 1.0) / 0.13) ** 2))
    return out

from scipy.spatial import cKDTree
_FP = rng.uniform(-0.56, 0.56, (900, 3)); _FN = rng.normal(size=(900, 3)); _FN /= np.linalg.norm(_FN, axis=1)[:, None]; _FT = cKDTree(_FP)

def facets(p, amount):
    """Broken-stone faces: every random cell of space tilts the skin its own way, so the rock is chipped flat instead of lumpy."""
    q = p + 0.03 * (np.stack([vnoise(p, 9, 61), vnoise(p, 9, 62), vnoise(p, 9, 63)], -1) - 0.5)
    d, i = _FT.query(q, k=2); h = np.einsum("nkj,nkj->nk", q[:, None] - _FP[i], _FN[i]); t = smoothstep(0.0, 0.012, d[:, 1] - d[:, 0]) * 0.5 + 0.5
    return amount * (h[:, 0] * t + h[:, 1] * (1 - t))

def skin_noise(p):
    lumps = (fbm(p, 4.2, 3, 3) - 0.5) * 0.050; stone = (fbm(p, 15, 3, 9) - 0.5) * 0.020 + facets(p, 0.42)
    ridge = -np.abs(fbm(p, 8.5, 3, 31) - 0.5) * 0.034 + 0.004
    return -(lumps + stone + ridge)

def warp(p):
    s = 5.5; return p + 0.055 * np.stack([fbm(p, s, 3, 101), fbm(p, s, 3, 202), fbm(p, s, 3, 303)], -1).astype(np.float32) - 0.0275

def cells(p):
    """Signed distance to every plate's border (n x plates), measured in bent space so the cracks wander."""
    w = warp(p); D = ((w[:, None, :] - SEEDS[None]) ** 2).sum(-1); S = np.linalg.norm(SEEDS[:, None] - SEEDS[None], axis=-1); out = np.full(D.shape, -9.0, np.float32)
    for i in range(len(SEEDS)):
        for j in range(len(SEEDS)):
            if i != j: out[:, i] = np.maximum(out[:, i], (D[:, i] - D[:, j]) / (2 * S[i, j]))
    return out

def rock_material():
    n = Nodes("Basalt"); p = n.attr("gc", True); heat = n.attr("heat"); floor = n.attr("floor"); edge = n.attr("edge"); high = n.attr("high")
    blot = n.noise(p, 6, 6, 0.62); grit = n.noise(p, 60, 4, 0.7); pits = n.voronoi(p, 46); pit = n.range(pits, 0.10, 0.34, 1, 0); some = n.range(n.noise(p, 11, 2), 0.46, 0.60)
    pit = n.mul(pit, some); fleck = n.mul(n.range(n.voronoi(p, 85), 0.05, 0.16, 1, 0), n.range(n.noise(p, 23, 2), 0.55, 0.65))
    c = n.ramp(n.add(n.mul(blot, 0.8), n.mul(grit, 0.25)), [(0.25, (0.010, 0.009, 0.012)), (0.48, (0.030, 0.026, 0.030)), (0.68, (0.070, 0.060, 0.062)), (0.9, (0.150, 0.130, 0.126))])
    c = n.mix(c, (0.15, 0.062, 0.034), n.mul(n.range(n.noise(p, 3.6, 4), 0.50, 0.68), 0.45))                         # rusty iron stains
    c = n.mix(c, (0.20, 0.178, 0.172), n.mul(high, 0.55)); c = n.mix(c, (0.018, 0.015, 0.018), n.mul(floor, 0.62)); c = n.mix(c, (0.012, 0.010, 0.012), n.mul(pit, 0.8))
    c = n.mix(c, (0.40, 0.36, 0.33), n.mul(edge, n.range(grit, 0.40, 0.64, 0.1, 0.75))); c = n.mix(c, (0.62, 0.60, 0.66), fleck)
    c = n.mix(c, (0.035, 0.012, 0.008), n.range(heat, 0.05, 0.5))
    # fine cracks in the plates, the deepest ones still glowing
    bent = n.vadd(p, n.vscale(n.vec(n.noise(p, 9, 3), n.noise(n.vadd(p, (4, 1, 7)), 9, 3), n.noise(n.vadd(p, (9, 5, 2)), 9, 3)), 0.16))
    crack = n.range(n.voronoi(bent, 7.5, "DISTANCE_TO_EDGE"), 0.0, 0.020, 1, 0); live = n.range(n.noise(p, 3.1, 2), 0.50, 0.64)
    c = n.mix(c, (0.010, 0.007, 0.008), n.mul(crack, 0.85))
    hot = n.ramp(n.add(heat, n.mul(n.noise(p, 26, 3), 0.18)), [(0.12, (0, 0, 0)), (0.36, (0.16, 0.008, 0.0)), (0.60, (0.85, 0.105, 0.004)), (0.85, (1.0, 0.42, 0.045)), (1.0, (1.0, 0.70, 0.20))])
    emit = n.mix(hot, (0.80, 0.115, 0.008), n.mul(n.mul(crack, live), 0.9), "ADD")
    hgt = n.add(n.add(n.mul(grit, 0.32), n.mul(blot, 0.45)), n.add(n.mul(pit, -0.75), n.mul(crack, -0.8)))
    return n.done(c, n.mul(fleck, 0.6), n.range(n.add(n.mul(grit, 0.4), n.mul(floor, -0.35)), -0.2, 0.4, 0.50, 0.90), emit, n.bump(hgt, 0.9, 0.010))

def lava_material():
    n = Nodes("Lava"); p = n.attr("gc", True)
    flow = n.noise(p, 5.2, 5, 0.6, 1.4); skin = n.voronoi(n.vadd(p, n.vscale(n.vec(n.noise(p, 7, 3), n.noise(n.vadd(p, (3, 8, 1)), 7, 3), n.noise(n.vadd(p, (6, 2, 9)), 7, 3)), 0.22)), 8.5, "DISTANCE_TO_EDGE")
    f = n.add(n.mul(flow, 0.95), n.range(skin, 0.0, 0.16, 0.36, -0.10))
    e = n.ramp(f, [(0.28, (0.22, 0.012, 0.0)), (0.44, (0.80, 0.085, 0.004)), (0.60, (1.0, 0.30, 0.018)), (0.76, (1.0, 0.62, 0.12)), (0.95, (1.0, 0.90, 0.50))])
    return n.done(n.mix(e, (0.05, 0.01, 0.0), 0.7), 0.0, 0.55, e, n.bump(f, 0.6, 0.02))

def build():
    reset(); ALL.clear(); rock, lava = rock_material(), lava_material()
    g = Grid((-0.56,) * 3, (0.56,) * 3, VOXEL)
    base = rounded_box(g.p, (HALF,) * 3, 0.055)
    skin = g.near(base, 0.09, lambda p: skin_noise(p) - crater_height(p)[0]); np.maximum(skin, base - 0.032, out=skin)
    # bitten corners: a few big chips
    for c, r in (((0.52, -0.50, 0.50), 0.15), ((-0.53, 0.50, 0.49), 0.13), ((-0.50, -0.53, -0.45), 0.15), ((0.51, 0.52, -0.52), 0.17), ((-0.53, -0.48, 0.53), 0.10), ((0.55, 0.02, 0.53), 0.11), ((-0.08, -0.54, -0.53), 0.12)):
        skin = smax(skin, r - np.linalg.norm(g.p - np.array(c, np.float32), axis=-1), 0.02)
    core_d = rounded_box(g.p, (HALF - SHELL,) * 3, 0.07)
    m = (skin < 0.02) & (core_d > -0.03); pts = g.p[m]
    cd = np.concatenate([cells(pts[i:i + 400000]) for i in range(0, len(pts), 400000)]); gap = 0.0035 + 0.0075 * smoothstep(0.42, 0.66, vnoise(pts, 3.4, 77)); depth_band = -skin[m]
    pairs = []
    for i in range(len(SEEDS)):
        d = np.full(skin.shape, 0.05, np.float32)
        # the cracks widen a little towards the lava, and the plates' upper edges are worn round
        d[m] = smax(smax(skin[m], cd[:, i] + gap, 0.012), -core_d[m] - 0.004, 0.006)
        if (d < 0).sum() < 400: print("  plate", i, "is empty"); continue
        v, f = g.mesh(d); hi = fast_mesh(f"plate{i}", v, f, rock)
        modify(hi, "SMOOTH", factor=0.5, iterations=1)
        v = coords(hi); box = rounded_box(v, (HALF,) * 3, 0.055); deep = -box
        ci = np.concatenate([cells(v[k:k + 400000]) for k in range(0, len(v), 400000)])[:, i]
        _, floor = crater_height(v); lum = fbm(v, 4.2, 3, 3)
        set_attr(hi, "gc", v, "FLOAT_VECTOR"); set_attr(hi, "heat", smoothstep(0.035, SHELL + 0.01, deep) * smoothstep(-0.040, -0.012, ci)); set_attr(hi, "floor", floor * smoothstep(0.07, 0.03, deep))
        set_attr(hi, "edge", smoothstep(-0.026, -0.010, ci) * smoothstep(0.030, 0.012, deep) * 0.8); set_attr(hi, "high", np.maximum(smoothstep(0.56, 0.80, lum) * 0.7, crater_rim(v) * smoothstep(0.06, 0.02, deep))); set_attr(hi, "part", len(pairs) + 1)
        area = (np.linalg.norm(np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]), axis=1) / 2).sum()
        lo = low_from(hi, max(110, int(1150 * area)), f"low{i}"); pairs.append((hi, lo))
    inner = core_d + 0.004 + g.near(np.zeros_like(core_d) + core_d, 0.05, lambda p: (fbm(p, 6, 3, 55) - 0.5) * 0.035) - core_d
    v, f = g.mesh(inner); hi = fast_mesh("core", v, f, lava); modify(hi, "SMOOTH", factor=0.5, iterations=2); v = coords(hi)
    set_attr(hi, "gc", v, "FLOAT_VECTOR"); set_attr(hi, "part", 0); pairs.insert(0, (hi, low_from(hi, 1000, "lowcore")))
    return pairs

def plate_parts(pairs):
    out = [Part()]; r = np.random.default_rng(5)
    for hi, _ in pairs[1:]:
        c = coords(hi).mean(0); k = np.abs(c) / np.abs(c).max(); d = c * k ** 2; d /= np.linalg.norm(d)      # mostly straight out of its face
        ax = r.normal(size=3); s = r.uniform(0.0, 0.30)
        out.append(Part(pivot=c, move=d * r.uniform(0.034, 0.066), axis=ax, angle=r.uniform(4, 9) * r.choice([-1, 1]), start=s, end=min(1.0, s + r.uniform(0.60, 0.75))))
    return out

if __name__ == "__main__":
    size = int(os.environ.get("BAKE", "2048"))
    pairs = build(); parts = plate_parts(pairs)
    print("high", sum(len(h.data.polygons) for h, _ in pairs), "low", sum(len(l.data.polygons) for _, l in pairs), flush=True)
    def uvs(low): drop_hidden(low, parts); unwrap(low, 0.002, 60); weight_uvs(low, lambda f: 0.7 if f.calc_center_median().length < 0.36 else 1.0, 0.002)
    low, maps = bake_apart(pairs, "Meteor", uvs, size, 0.022, 0.05)
    rest = coords(low); pose(low, parts, 0.35, rest); ao = bake_ao(low, size // 2, 48, 0.16); set_coords(low, rest)
    save_maps("Meteor", maps, ao, size, 0.7)
    export(low, "Meteor", parts, (0.6, 2.6), 1.0)
    if os.environ.get("SAVE_BLEND"): bpy.ops.wm.save_as_mainfile(filepath=os.environ["SAVE_BLEND"], compress=True)
