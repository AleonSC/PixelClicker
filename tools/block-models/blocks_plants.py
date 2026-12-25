"""Foraging (Berry, Mushroom, Herb, Truffle, Weeds, Mold, Toadstool) and Farming (Dirt, Seed, Fertilizer, Pollen, Wheat, Weevil, Pest, Golden Fruit)."""
from kit import *
from blocks_wood import leaf_material

GREEN = lambda: leaf_material(lin("#24601c"), lin("#46972f"), lin("#93c94d"), lin("#d2e88f"))

# ---------------------------------------------------------------- foraging

@block("Berry")
def berry(k):
    """One plump raspberry, its green star on top."""
    n = M("Drupelet"); f = n.fbm(9, 3); d = n.math("SQRT", n.add(n.mul(n.x, n.x), n.add(n.mul(n.y, n.y), n.mul(n.z, n.z)))); c = n.ramp(n.add(n.mul(n.id, 0.6), n.mul(f, 0.4)), [(0.15, lin("#8c0f34")), (0.5, lin("#c4204c")), (0.9, lin("#ec4a6e"))]); m = n.done(c, 0, 0.12, normal=n.bump(f, 0.1, 0.004)); k.ball((0, 0, -0.02), (0.40, 0.40, 0.42), smooth(lin("#5c0820"), 0.5), seg=12); N = 62
    for i in range(N):
        z = 1 - 2 * (i + 0.5) / N; a = i * 2.39996; r = math.sqrt(1 - z * z); d = np.array([math.cos(a) * r, math.sin(a) * r, z]); p = d / (np.abs(d) ** 4.0).sum() ** 0.25 * V(0.405, 0.405, 0.41); s = k.rng.uniform(0.098, 0.114)
        if z < 0.90: k.ball(p, s, m, seg=8)
    g = GREEN()
    for i in range(7): k.leaf((0, 0, 0.455), i * 360 / 7, 8, 0.33, g, width=lambda t: 0.20 * math.sin(math.pi * min(1, t * 0.8 + 0.2)), bend=-0.30 + 0.25 * (i % 2), n=5, half=1, thick=0.03)
    k.tube([(0, 0, 0.44), (0.01, 0, 0.50), (0.04, 0.02, 0.56)], [0.040, 0.028, 0.032], smooth(lin("#6e9a3a"), 0.6), ring=6)

def grass_blade(k, at, h, lean, m, w=0.05):
    k.leaf(at, lean, 80, h, m, width=lambda t: w / h * (1 - t * 0.85), bend=-0.35, n=4, half=1, fold=0.3, thick=0.02)

def mushroom(k, cap, stem, gill, at=(0, 0), z0=-0.47, stem_r=0.15, cap_r=0.46, cap_z=0.02, cap_h=0.42, tilt=(0, 0, 1), part=0, curl=0.10):
    a = np.array(tilt, float); a /= np.linalg.norm(a); b = np.array([at[0], at[1], z0], float); L = (cap_z - z0) / a[2]
    k.turn([(stem_r * 1.25, 0.0), (stem_r * 1.45, 0.07), (stem_r * 1.05, L * 0.45), (stem_r * 0.92, L + 0.06)], b, a, stem, part, 14, local=True); c = b + a * L; R, H = cap_r, cap_h
    k.turn([(stem_r * 0.8, 0.035), (R * 0.55, 0.045), (R * 0.93, -curl * 0.35)], c, a, gill, part, 22, local=True); k.turn([(R * 0.93, -curl * 0.35), (R, -curl * 0.1), (R * 1.0, H * 0.18), (R * 0.90, H * 0.50), (R * 0.68, H * 0.78), (R * 0.38, H * 0.95), (0.0, H)], c, a, cap, part, 22, local=True); return c, a

def cap_mat(c0, c1, edge, spots=None, rough=0.3, glow=None):
    n = M("Cap"); r = n.math("SQRT", n.add(n.mul(n.x, n.x), n.mul(n.y, n.y))); f = n.fbm(5, 4); st = n.noise(n.vec(n.mul(n.math("ARCTAN2", n.y, n.x), 5), n.mul(r, 2.0), 0.0), 2.4, 4); c = n.mix(c0, c1, n.range(n.add(n.mul(f, 0.4), n.mul(st, 0.55)), 0.3, 0.65)); c = n.mix(c, edge, n.range(r, 0.34, 0.47)); h = n.mul(st, 0.25); em = (0, 0, 0)
    if spots:
        v = n.voronoi(n.vec(n.x, n.y, n.mul(n.z, 0.8)), 8.0); s = n.range(n.add(v, n.mul(n.sub(n.fbm(26, 2), 0.5), 0.10)), 0.26, 0.20, 0, 1); c = n.mix(c, spots, s); h = n.add(h, n.mul(s, 0.8)); em = n.mix((0, 0, 0), glow, s) if glow else em
    return n.done(c, 0, rough, em, n.bump(h, 0.7, 0.012))
def stem_mat(c0, c1): n = M("Stem"); f = n.fbm(1.0, 4, 0.65, (34, 34, 4)); c = n.mix(c0, c1, n.range(f, 0.3, 0.65)); return n.done(n.mix(c, shade(c0, 0.6), n.range(n.z, 0.12, 0.0)), 0, 0.75, normal=n.bump(f, 0.6, 0.007))
def gill_mat(c0, c1, emit=None): n = M("Gills"); g = n.abs(n.sin(n.mul(n.math("ARCTAN2", n.y, n.x), 34))); return n.done(n.mix(c0, c1, g), 0, 0.8, n.mix((0, 0, 0), emit, g) if emit else (0, 0, 0), n.bump(g, 1.0, 0.012))

@block("Mushroom", husk=0.0)
def mushrooms(k):
    """A fat brown cap with two little ones in the moss; the big one cracks open."""
    cap, st, gl = cap_mat(lin("#8f3d22"), lin("#c8633c"), lin("#e6a779"), lin("#f0d9b8")), stem_mat(lin("#d8c3a0"), lin("#f5ead2")), gill_mat(lin("#8d6a48"), lin("#e9d2ab")); wob = k.part(pivot=(0, 0, -0.45), axis=(1, 0.4, 0), angle=11, start=0.1, end=0.9)
    mushroom(k, cap, st, gl, (0.0, 0.04), stem_r=0.185, cap_r=0.475, cap_z=0.03, cap_h=0.43, tilt=(-0.05, -0.08, 1), part=wob); mushroom(k, cap, st, gl, (0.31, -0.33), stem_r=0.075, cap_r=0.165, cap_z=-0.17, cap_h=0.17, tilt=(0.12, -0.12, 1)); mushroom(k, cap, st, gl, (-0.33, -0.34), stem_r=0.060, cap_r=0.130, cap_z=-0.26, cap_h=0.14, tilt=(-0.12, -0.12, 1)); soil(k)
    g = GREEN(); [grass_blade(k, (*p, -0.40), k.rng.uniform(0.18, 0.34), k.rng.uniform(0, 360), g) for p in k.rng.uniform(-0.42, 0.42, (16, 2)) if np.abs(p).max() > 0.28]

def soil(k, c=("#3a2616", "#6b4a2c", "#8d6b42"), green=0.7, z=-0.415, tris=420):
    """A slab of ground under a plant."""
    n = M("Soil"); f = n.fbm(11, 5, 0.7); g = n.fbm(60, 3, 0.75); c0 = n.ramp(n.add(n.mul(f, 0.75), n.mul(g, 0.3)), [(0.28, lin(c[0])), (0.55, lin(c[1])), (0.82, lin(c[2]))]); top = n.mul(n.range(n.add(n.z, n.mul(n.sub(f, 0.5), 0.05)), z - 0.005, z + 0.015), green); c0 = n.mix(c0, n.ramp(n.add(n.mul(g, 0.6), n.mul(f, 0.4)), [(0.3, lin("#2c4a15")), (0.6, lin("#5c8c2a")), (0.85, lin("#a3c552"))]), top)
    k.sculpt(lambda p: sd_box(p, (0.485, 0.485, 0.07), 0.045, (0, 0, z)), lambda p: 0.045 * (fbm(p, 8, 4, 3) - 0.5) + 0.012 * (vnoise(p, 36, 4) - 0.5), n.done(c0, 0, 0.93, normal=n.bump(n.add(f, n.mul(g, 0.7)), 0.8, 0.010)), tris=tris, voxel=0.0095)

@block("Toadstool", glow=(0.9, 0.9))
def toadstool(k):
    """A violet cap with sickly glowing warts, and its spawn round its foot."""
    cap, st, gl = cap_mat(lin("#5a1f73"), lin("#9b3fae"), lin("#d06ad2"), lin("#d9ff8a"), 0.22, (0.55, 0.95, 0.12)), stem_mat(lin("#a78fb4"), lin("#e6d8ea")), gill_mat(lin("#3d1450"), lin("#b06cc4"), (0.10, 0.18, 0.02))
    c, a = mushroom(k, cap, st, gl, (0.02, 0.05), stem_r=0.135, cap_r=0.470, cap_z=0.02, cap_h=0.44, tilt=(0.05, -0.10, 1), curl=0.16); mushroom(k, cap, st, gl, (-0.33, -0.33), stem_r=0.055, cap_r=0.150, cap_z=-0.17, cap_h=0.20, tilt=(-0.10, -0.15, 1)); mushroom(k, cap, st, gl, (0.36, -0.36), stem_r=0.042, cap_r=0.105, cap_z=-0.27, cap_h=0.15, tilt=(0.1, -0.1, 1))
    sk = smooth(lin("#cdb7d6"), 0.7); k.turn([(0.130, 0.10), (0.20, 0.02), (0.235, -0.05), (0.215, -0.055), (0.135, 0.02)], np.array([0.02, 0.05, -0.47]) + a * 0.30, a, sk, seg=16); soil(k, ("#241a26", "#463248", "#6d4f6b"), 0.35)

@block("Herb")
def herb(k):
    """A fresh bunch of herbs: small leaves on many stems, tied with string, three blue flowers."""
    g = leaf_material(lin("#1f5f2a"), lin("#3c9a45"), lin("#8ed46a"), lin("#c6eea0"), 0.45, 4.0); st = smooth(lin("#6d9b45"), 0.6); w = lambda t: 0.34 * math.sin(math.pi * min(1, t * 0.9 + 0.08)); core = smooth(lin("#1d4a20"), 0.9); k.box((0, 0, 0.07), (0.62, 0.62, 0.54), core, 0.12)
    for i in range(13): a = i * 2.4; r = 0.04 + 0.011 * i; x, y = r * math.cos(a), r * math.sin(a); k.tube([(x * 1.7, y * 1.7, -0.49), (x * 0.8, y * 0.8, -0.27), (x * 1.6, y * 1.6, -0.05)], 0.020, st, ring=5)
    sg = smooth(lin("#d9b87a"), 0.9, fine=120, bump=0.5); [k.turn([(0.165, -0.022), (0.185, 0.0), (0.165, 0.022)], (0, 0, -0.285 + j * 0.038), (0.05 * j, 0, 1), sg, seg=14) for j in (-1, 0, 1)]
    for p, d in k.spots(58, 0.115, (1, 1, 1, 1, 2.0, 0), 0.31, 7, 0.34):
        p = p + [0, 0, 0.085]; o = np.array([p[0], p[1], max(0.0, p[2]) * (1.2 if d[2] else 0.4)]) + d * 0.2; yaw = math.degrees(math.atan2(o[1], o[0])) + k.rng.uniform(-35, 35); pitch = math.degrees(math.atan2(o[2], math.hypot(o[0], o[1]))) * 0.75 + k.rng.uniform(-10, 22); k.leaf(p * V(0.95, 0.95, 1), yaw, pitch, k.rng.uniform(0.20, 0.28), g, width=w, bend=-0.35, fold=0.2, n=4, half=1, roll=k.rng.uniform(-20, 20), thick=0.02)
    for i in range(15): r = 0.045 * i ** 0.62; a = i * 137.5; k.leaf((r * math.cos(math.radians(a)), r * math.sin(math.radians(a)), 0.375 - 0.10 * r), a, 48 - 2.2 * i, 0.25, g, width=w, bend=-0.25, fold=0.2, n=4, half=1, thick=0.02)
    pet, eye_ = smooth(lin("#7a8cf0"), 0.5, 0.2), smooth(lin("#f6d64a"), 0.5)
    for x, y, z in ((0.12, -0.13, 0.535), (-0.17, 0.09, 0.53), (0.20, 0.20, 0.515)):
        for j in range(5): an = math.radians(j * 72 + x * 300); k.ball((x + 0.040 * math.cos(an), y + 0.040 * math.sin(an), z), (0.034, 0.024, 0.012), pet, seg=6, turn=(0, 0, math.degrees(an)))
        k.ball((x, y, z + 0.008), 0.018, eye_, seg=6)

@block("Truffle", husk=0.35)
def truffle(k):
    """A black, warty truffle with its marbled heart showing where it was cut; it breaks into pieces."""
    S = np.array([(0.26, -0.2, 0.22), (-0.24, 0.12, 0.24), (0.12, 0.28, -0.05), (-0.15, -0.26, -0.22), (0.24, 0.08, -0.3)]); W = lambda p: p + 0.03 * (np.stack([vnoise(p, 7, s) for s in (1, 2, 3)], -1) - 0.5); warts = lambda p: crack_cells(W(p), 8.5, 4, jitter=0.75); flat = lambda p: (p @ V(-0.42, -0.35, 0.835)) - 0.405
    base = lambda p: smax(super_ball(p, 0.470, 4.0) - 0.10 * (fbm(p, 2.6, 2, 3) - 0.55), flat(p), 0.006); sk = lambda p: smoothstep(-0.02, -0.035, flat(p))
    def rel(p): d, num = warts(p); return sk(p) * (0.045 * smoothstep(0, 0.055, d) - 0.030 + 0.020 * (num - 0.5))
    n = M("Truffle"); d, num, s, cut = n.attr("d"), n.attr("num"), n.attr("skin"), n.attr("cut"); f = n.fbm(20, 4, 0.7); c = n.tint(n.mix((0.005, 0.0035, 0.003), n.ramp(f, [(0.3, (0.018, 0.011, 0.008)), (0.7, (0.070, 0.044, 0.030))]), d), num, 0.7, 1.4)
    b = n.vadd(n.p, n.vscale(n.vec(n.fbm(5, 3), n.noise(n.vadd(n.p, (3, 1, 2)), 5, 3), n.noise(n.vadd(n.p, (5, 9, 2)), 5, 3)), 0.42)); ve = n.range(n.voronoi(b, 7.0, "DISTANCE_TO_EDGE"), 0.0, 0.055, 1, 0); fine = n.range(n.voronoi(b, 17, "DISTANCE_TO_EDGE"), 0.0, 0.05, 0.6, 0); ins = n.mix(n.mix(lin("#3b2418"), lin("#5d3c26"), f), lin("#ecdcc0"), n.max(ve, n.mul(fine, 0.7))); inside = n.max(n.inv(s), cut); c = n.mix(c, ins, inside); gold = n.mul(n.range(n.voronoi(n.p, 19), 0.03, 0.08, 1, 0), n.inv(inside)); c = n.mix(c, lin("#f2c04a"), gold)
    k.sculpt(base, rel, n.done(c, n.mul(gold, 0.6), n.mix(0.30, 0.42, inside), n.mix((0, 0, 0), (0.5, 0.32, 0.05), gold), n.bump(n.mix(f, n.mul(ve, 0.4), inside), 0.6, 0.008)), lambda v: dict(d=smoothstep(0, 0.055, warts(v)[0]), num=warts(v)[1], skin=sk(v)), tris=2200, seeds=S, parts=k.burst(S, 0.055, 9), warp=0.05, gap=0.002, round_=0.003)

@block("Weeds")
def weeds(k):
    """A scruffy tuft: dry blades every which way, a dandelion and its clock."""
    a, b = leaf_material(lin("#5a6b2a"), lin("#8d9a45"), lin("#c9bf72"), lin("#e4deaa"), 0.7, 0.5), leaf_material(lin("#3f5a22"), lin("#6f8a35"), lin("#a5b255"), lin("#d3d891"), 0.7, 5.0); soil(k, green=0.35)
    for i in range(62):
        x, y = k.rng.uniform(-0.40, 0.40, 2); h = k.rng.uniform(0.55, 0.88) * (1 - 0.25 * max(abs(x), abs(y))); yaw = math.degrees(math.atan2(y, x)) + k.rng.uniform(-60, 60); k.leaf((x, y, -0.41), yaw, k.rng.uniform(76, 89), h, a if i % 3 else b, width=lambda t, h=h: 0.052 / h * (1 - t * 0.85), bend=-k.rng.uniform(0.10, 0.45) * (1 - 0.6 * max(abs(x), abs(y)) / 0.4), n=4, half=1, fold=0.35, thick=0.012)
    for i in range(9): k.leaf((0.05, -0.08, -0.32 + 0.02 * i), i * 137, 24, 0.44, b, width=lambda t: (0.10 + 0.11 * t) * (1 - max(0, t - 0.8) * 4) * (0.75 + 0.4 * abs(math.sin(t * 14))), bend=-0.12, n=7, half=1, thick=0.015)
    st, y0, y1 = smooth(lin("#9cb05a"), 0.6), smooth(lin("#f5c81e"), 0.6, 0.3), smooth(lin("#f3f1e6"), 0.8, 0.1); k.tube([(0.06, -0.12, -0.38), (0.10, -0.16, 0.05), (0.13, -0.14, 0.42)], 0.017, st, ring=5, steps=6); k.tube([(-0.05, 0.05, -0.38), (-0.12, 0.12, 0.05), (-0.17, 0.12, 0.33)], 0.016, st, ring=5, steps=6)
    for i in range(24): an = i * 2.4; r = 0.014 * math.sqrt(i); k.leaf((0.13 + r * math.cos(an) * 0.4, -0.14 + r * math.sin(an) * 0.4, 0.425), math.degrees(an), 72 - i * 2.9, 0.105, y0, width=lambda t: 0.16, n=2, half=1, bend=0.1, thick=0.03)
    k.ball((-0.17, 0.12, 0.40), 0.026, smooth(lin("#8a6a3a"), 0.8), seg=7)
    for i in range(46): z = 1 - 2 * (i + 0.5) / 46; r = math.sqrt(1 - z * z); d = np.array([r * math.cos(i * 2.4), r * math.sin(i * 2.4), z]); c0 = np.array([-0.17, 0.12, 0.40]); k.ball(c0 + d * 0.092, 0.017, y1, seg=4)

@block("Mold", glow=(0.8, 0.8))
def mold(k):
    """Pale fur grown right over a slice of something; spore heads stand up out of it."""
    def colony(p): d, num = crack_cells(p + 0.06 * (np.stack([vnoise(p, 6, s) for s in (1, 2, 3)], -1) - 0.5), 3.0, 21); return smoothstep(0.0, 0.20, d), num
    n = M("Mold"); cl, num = n.attr("cl"), n.attr("num"); st = n.range(n.voronoi(n.p, 58), 0.05, 0.45, 1, 0); f = n.fbm(6, 5, 0.65); fz = n.fbm(80, 3, 0.8); h = n.add(n.mul(cl, 0.55), n.add(n.mul(st, 0.22), n.mul(f, 0.30))); c = n.ramp(h, [(0.20, lin("#8a6b4a")), (0.34, lin("#4f8f7c")), (0.55, lin("#7fc9ab")), (0.78, lin("#c8f2dc")), (0.95, lin("#f4fff8"))]); c = n.mix(c, lin("#7d9fc4"), n.mul(n.range(num, 0.62, 0.70), 0.45))
    k.sculpt(lambda p: super_ball(p, 0.462, 5), lambda p: (lambda q: 0.075 * np.sqrt(q[0]) - 0.050 + 0.03 * (q[1] - 0.5))(colony(p)) + 0.016 * (vnoise(p, 32, 4) - 0.5) + 0.010 * (vnoise(p, 64, 5) - 0.5), n.done(c, 0, 0.98, n.mix((0, 0, 0), (0.05, 0.20, 0.14), n.range(h, 0.4, 0.9)), n.bump(n.add(st, n.mul(fz, 0.7)), 1.0, 0.012)), lambda v: dict(cl=colony(v)[0], num=colony(v)[1]), tris=1300)
    s, hd = smooth(lin("#dff5ea"), 0.7), smooth(lin("#2f6b5e"), 0.6, 0.3, emit=(0.02, 0.16, 0.10))
    for p, d in k.spots(24, 0.10, (0.6, 0.6, 0.6, 0.6, 2, 0), 0.44, 9, 0.38): o = p + d * k.rng.uniform(0.08, 0.13) + k.rng.uniform(-0.03, 0.03, 3); k.tube([p, o], 0.006, s, ring=3); k.ball(o, k.rng.uniform(0.016, 0.026), hd, seg=6)

# ---------------------------------------------------------------- farming

@block("Dirt", husk=0.0)
def dirt(k):
    """A clod of dark earth with pebbles, roots and a worm; it falls apart."""
    S = np.array([(0.24, -0.22, 0.18), (-0.24, -0.1, 0.22), (0.02, 0.28, 0.12), (0.05, 0.0, -0.32)]); C = [(p, r) for (p, d), r in zip(k.spots(13, 0.23, (1, 1, 1, 1, 2, 0.3), 0.455, 8), k.rng.uniform(0.045, 0.085, 13))]; peb = lambda p: np.min([sd_egg(p, (r, r * 0.85, r * 0.75), c) for c, r in C], 0); base0 = lambda p: sd_box(p, 0.470, 0.05); base = lambda p: np.minimum(base0(p), peb(p))
    def rel(p): d, num = crack_cells(p, 4.6, 6); return (0.040 * smoothstep(0, 0.10, d) - 0.028 + 0.050 * (fbm(p, 8, 4, 5) - 0.5) + 0.016 * (vnoise(p, 36, 4) - 0.5)) * smoothstep(0.0, 0.03, peb(p) - np.maximum(base0(p), -0.03))
    n = M("Earth"); st, cut, num = n.attr("st"), n.attr("cut"), n.attr("num"); f = n.fbm(8, 5, 0.7); g = n.fbm(55, 3, 0.8); cr = n.range(n.voronoi(n.p, 34), 0.10, 0.40, 1, 0); c = n.ramp(n.add(n.mul(f, 0.65), n.add(n.mul(g, 0.22), n.mul(cr, 0.16))), [(0.28, lin("#2c1a0e")), (0.52, lin("#5b3a20")), (0.80, lin("#8f6238"))]); c = n.mix(c, lin("#3a2212"), n.mul(cut, 0.5)); c = n.mix(c, n.tint(n.ramp(f, [(0.3, lin("#7e7468")), (0.7, lin("#b9ad9c"))]), num, 0.75, 1.15), st)
    k.sculpt(base, rel, n.done(c, 0, n.mix(0.95, 0.6, st), normal=n.bump(n.mix(n.add(f, n.add(n.mul(g, 0.6), n.mul(cr, 0.5))), n.mul(g, 0.3), st), 0.8, 0.010)), lambda v: dict(st=smoothstep(0.004, -0.004, peb(v) - np.maximum(base0(v) - 0.0, -0.02)), num=np.argmin([sd_egg(v, (r, r * 0.85, r * 0.75), c) for c, r in C], 0) * 0.618 % 1), tris=1500, seeds=S, parts=(P := k.burst(S, 0.05, 8)), warp=0.06)
    ro = smooth(lin("#b48a58"), 0.8)
    for i in range(6): x, y = k.rng.uniform(-0.36, 0.36, 2); a = k.rng.uniform(0, 6.28); d = V(math.cos(a), math.sin(a), 0); pn = P[int(((S - [x, y, 0.45]) ** 2).sum(1).argmin())]; k.tube([V(x, y, 0.45) - d * 0.05, V(x, y, 0.505), V(x, y, 0.505) + d * 0.08 + [0.02, 0, 0], V(x, y, 0.45) + d * 0.15], [0.012, 0.010, 0.008, 0.005], ro, pn, 4)

@block("Seed", glow=(0.4, 2.0), husk=0.0)
def seed(k):
    """A ridged seed pod; every hit opens it a little more on the green light and the sprout inside."""
    wedges = 6; ang = lambda p: np.arctan2(p[:, 1], p[:, 0]); body = lambda p: super_ball(p * V(1, 1, 1.0), 0.475, 3.2)
    ridge = lambda p: np.abs(np.cos(ang(p) * wedges / 2 * 1.0 + math.pi / 2)) ** 0.5
    n = M("Husk"); rd, ins = n.attr("ridge"), n.attr("in"); f = n.fbm(1.0, 5, 0.65, (10, 10, 3)); g = n.fbm(50, 3, 0.7); c = n.ramp(n.add(n.mul(rd, 0.42), n.add(n.mul(f, 0.5), n.mul(g, 0.15))), [(0.25, lin("#3a1f0d")), (0.55, lin("#84521f")), (0.85, lin("#c98f45"))]); sp = n.range(n.fbm(24, 3), 0.62, 0.68); c = n.mix(c, lin("#e7c788"), n.mul(sp, 0.35)); c = n.mix(c, lin("#d7e8a0"), ins); shell_ = n.done(c, 0, n.mix(0.28, 0.5, ins), n.mix((0, 0, 0), (0.16, 0.55, 0.06), ins), n.bump(n.add(n.mul(f, 0.6), n.mul(g, 0.3)), 0.5, 0.008))
    for i in range(wedges):
        a0 = (i + 0.5) * 2 * math.pi / wedges; o = V(math.cos(a0), math.sin(a0), 0); pn = k.part(pivot=(o[0] * 0.28, o[1] * 0.28, -0.44), move=o * 0.02, axis=np.cross([0, 0, 1], o), angle=30 + 5 * (i % 3), start=0.03 * (i % 3), end=1.0); cs, sn = math.cos(math.pi / wedges), math.sin(math.pi / wedges); R = np.array([[o[0], -o[1], 0], [o[1], o[0], 0], [0, 0, 1]], np.float32)
        def base(p, R=R): q = p @ R; return smax(smax(body(p), 0.385 - super_ball(p, 0, 3.2) if False else -(super_ball(p, 0.395, 3.2)), 0.012), np.abs(q[:, 1]) * cs - q[:, 0] * sn + 0.004, 0.012)
        k.sculpt(base, lambda p: 0.045 * (ridge(p) - 0.55) * smoothstep(0.42, 0.46, super_ball(p, 0, 3.2)) + 0.014 * (fbm(p, 9, 3, 5) - 0.5), shell_, lambda v: dict(ridge=ridge(v), **{"in": smoothstep(0.418, 0.402, super_ball(v, 0, 3.2))}), tris=230, voxel=0.0095, part=pn)
    n = M("Germ"); f = n.fbm(6, 4, 0.6, distort=1.0); e = n.ramp(f, [(0.3, (0.05, 0.30, 0.01)), (0.55, (0.25, 0.85, 0.05)), (0.8, (0.80, 1.0, 0.35))]); k.ball((0, 0, -0.08), (0.30, 0.30, 0.30), n.done(n.mix(e, (0, 0, 0), 0.4), 0, 0.3, e), seg=14); up = k.part(pivot=(0, 0, 0.0), move=(0, 0, 0.13), start=0.15, end=1.0); st = smooth(lin("#a6dd5a"), 0.4, emit=(0.08, 0.25, 0.02)); k.tube([(0, 0, 0.10), (0.02, 0, 0.24), (0, 0.01, 0.33)], [0.045, 0.034, 0.028], st, up, 7); g_ = leaf_material(lin("#3f8f22"), lin("#74c93a"), lin("#c4f07a"), lin("#eaffc0"), 0.4)
    for a in (10, 190): k.leaf((0, 0.01, 0.31), a, 38, 0.25, g_, up, width=lambda t: 0.34 * math.sin(math.pi * min(1, t * 0.9 + 0.08)), bend=-0.25, n=5, half=1, thick=0.04)

@block("Fertilizer")
def fertilizer(k):
    """A burlap sack, rolled open, full of green pellets, a sprout sign on its front."""
    im = Image.new("RGBA", (512, 512), (0, 0, 0, 0)); d = ImageDraw.Draw(im); ink = (44, 104, 40, 235); d.ellipse((36, 36, 476, 476), outline=ink, width=22); d.line([(256, 400), (256, 230)], fill=ink, width=24); d.polygon([(256, 262), (120, 236), (104, 128), (214, 146)], fill=ink); d.polygon([(256, 232), (384, 204), (406, 104), (296, 112)], fill=ink)
    sack = lambda p: sd_box(p * V(1, 1, 1), (0.47, 0.47, 0.42), 0.13, (0, 0, -0.07)); n = M("Burlap"); wx, wz = n.sin(n.mul(n.add(n.x, n.y), 210)), n.sin(n.mul(n.add(n.z, n.mul(n.y, n.range(n.abs(n.z), 0.32, 0.36))), 210)); we = n.mul(wx, wz); f = n.fbm(5, 4); c = n.ramp(n.add(n.mul(f, 0.7), n.mul(we, 0.14)), [(0.2, lin("#8a6a3c")), (0.5, lin("#c29d62")), (0.8, lin("#e2c590"))]); img, a = n.decal(im.filter(ImageFilter.GaussianBlur(1)), n.add(n.mul(n.x, 1.7), 0.5), n.add(n.mul(n.add(n.z, 0.10), 1.7), 0.5)); c = n.mix(c, img, n.mul(n.mul(a, n.range(n.y, -0.40, -0.43, 0, 1)), n.range(n.fbm(30, 3), 0.30, 0.45, 0.5, 0.95))); m = n.done(c, 0, 0.95, normal=n.bump(n.add(n.mul(we, 0.4), n.mul(f, 0.4)), 0.7, 0.006))
    k.sculpt(sack, lambda p: 0.040 * (fbm(p * V(1, 1, 0.6), 4.5, 3, 5) - 0.5) + 0.016 * np.sin(np.arctan2(p[:, 1], p[:, 0]) * 14 + 3 * vnoise(p, 4, 9)) * smoothstep(0.12, 0.34, p[:, 2]), m, tris=850, inner=lambda p: sd_box(p, (0.375, 0.375, 0.30), 0.08, (0, 0, 0.40)), voxel=0.0095); k.tube([(0.425 * math.copysign(abs(math.cos(t)) ** 0.45, math.cos(t)), 0.425 * math.copysign(abs(math.sin(t)) ** 0.45, math.sin(t)), 0.335 + 0.018 * math.sin(t * 5)) for t in np.linspace(0, 2 * math.pi, 25)[:-1]], 0.058, m, ring=7, closed=True)
    p1 = smooth(lin("#7fa63a"), 0.6, 0.35, emit=(0.02, 0.05, 0.0)); k.box((0, 0, 0.24), (0.72, 0.72, 0.16), smooth(lin("#4e6b22"), 0.9), 0.02)
    for p, d in k.spots(46, 0.088, (0, 0, 0, 0, 1, 0), 0.335, 11, 0.32): r = k.rng.uniform(0.052, 0.068); h = 0.07 * (1 - (np.linalg.norm(p[:2]) / 0.40) ** 2); k.ball(p + [0, 0, h], (r, r, r * 0.85), p1, seg=7)

@block("Pollen", glow=(0.7, 0.7))
def pollen(k):
    """A cluster of spiky pollen grains, golden and faintly shining."""
    n = M("Grain"); d = n.math("SQRT", n.add(n.mul(n.x, n.x), n.add(n.mul(n.y, n.y), n.mul(n.z, n.z)))); tip = n.attr("tip"); f = n.fbm(12, 3); c = n.mix(n.mix(lin("#c9800e"), lin("#f7b51e"), f), lin("#fff2a0"), tip); c = n.tint(c, n.id, 0.82, 1.15); m = n.done(c, 0, 0.55, n.mix((0.10, 0.045, 0.0), (0.60, 0.42, 0.08), tip), n.bump(n.fbm(40, 2), 0.4, 0.006)); k.ball((0, 0, 0), 0.30, smooth(lin("#a86a0c"), 0.8), seg=8)
    G = [((s1 * 0.255, s2 * 0.255, s3 * 0.255), 0.180) for s1 in (-1, 1) for s2 in (-1, 1) for s3 in (-1, 1)] + [((0, 0, 0.32), 0.150), ((0, -0.33, 0), 0.145), ((0.33, 0, 0.02), 0.145), ((-0.33, 0, 0), 0.145), ((0, 0.33, 0), 0.140)]
    for gi, (c0, r) in enumerate(G):
        R = rot(*k.rng.uniform(0, 360, 3)); D = np.array([(math.sqrt(1 - z * z) * math.cos(i * 2.4), math.sqrt(1 - z * z) * math.sin(i * 2.4), z) for i in range(26) for z in [1 - 2 * (i + 0.5) / 26]]) @ R.T; made = []
        for sg, sp in ((22, 5), (8, 3)):
            obs = [lathe_mesh([(math.sin(math.pi * i / (sg // 2)) * r, -math.cos(math.pi * i / (sg // 2)) * r) for i in range(sg // 2 + 1)], c0, (0, 0, 1), m, sg)] + [lathe_mesh([(r * 0.21, r * 0.90), (0, r * 1.42)], c0, d, m, sp) for d in D if np.abs(np.array(c0) + d * r * 1.3).max() > 0.30 or sg == 22]; ob = join(obs, "grain"); made.append(ob)
        v = coords(made[0]); set_attr(made[0], "tip", smoothstep(r * 1.02, r * 1.4, length(v - np.array(c0)))); k.add(made[0], 0, v - np.array(c0), made[1])

@block("Wheat", husk=0.0)
def wheat(k):
    """A straw bale bound with twine, ears of wheat lying on it; it bursts its strings."""
    n = M("Straw"); top = n.range(n.abs(n.z), 0.44, 0.46); sq = n.fbm(1.0, 4, 0.7, (5, 95, 95)); sq2 = n.noise(n.vadd(n.vscale(n.p, (14, 80, 80)), n.vscale(n.vec(n.fbm(4, 2), n.fbm(5, 2), 0.0), 6)), 1.0, 3); h = n.add(n.mul(sq, 0.55), n.mul(sq2, 0.5)); lay = n.range(n.abs(n.sin(n.mul(n.x, 21))), 0.0, 0.15, 1, 0); c = n.ramp(h, [(0.32, lin("#7d5518")), (0.48, lin("#c99632")), (0.62, lin("#ebc35c")), (0.8, lin("#fbe79c"))]); c = n.mix(c, lin("#6d4a16"), n.mul(lay, 0.35)); m = n.done(c, 0, 0.75, normal=n.bump(h, 1.0, 0.012)); S = np.array([(-0.32, 0, 0), (0.0, 0, 0), (0.32, 0, 0)]); P = [k.part(pivot=(-0.30, 0, -0.47), axis=(0, 1, 0), angle=-8, move=(-0.025, 0, 0), start=0, end=0.9), 0, k.part(pivot=(0.30, 0, -0.47), axis=(0, 1, 0), angle=8, move=(0.025, 0, 0), start=0.1, end=1)]
    k.sculpt(lambda p: sd_box(p, (0.485, 0.465, 0.44), 0.07, (0, 0, -0.035)), lambda p: 0.040 * (fbm(p * V(0.35, 1, 1), 16, 3, 4) - 0.5) + 0.020 * (vnoise(p, 9, 5) - 0.5) - 0.022 * np.exp(-((np.abs(p[:, 0]) - 0.165) / 0.022) ** 2), m, tris=1100, seeds=S, parts=P, warp=0.02, gap=0.002, round_=0.003)
    tw = smooth(lin("#a5392a"), 0.8, fine=130, bump=0.5); [k.tube([(s * 0.165, 0.468 * math.copysign(abs(math.cos(t)) ** 0.3, math.cos(t)), -0.035 + 0.443 * math.copysign(abs(math.sin(t)) ** 0.3, math.sin(t))) for t in np.linspace(0, 2 * math.pi, 21)[:-1]], 0.013, tw, 0, 4, closed=True) for s in (-1, 1)]
    gr, stm = smooth(lin("#eab63e"), 0.5, 0.25), smooth(lin("#d9b65a"), 0.7)
    for a, x, y in ((25, 0.03, -0.10), (-18, 0.05, 0.08), (4, -0.02, 0.22)):
        d = V(math.cos(math.radians(a)), math.sin(math.radians(a)), 0); s = V(-d[1], d[0], 0); b = V(x, y, 0.435); k.tube([b - d * 0.42, b + d * 0.02], 0.010, stm, ring=4)
        for i in range(7):
            for sd in (-1, 0, 1): q = b + d * (0.02 + i * 0.047 + 0.02 * (sd == 0)) + s * sd * 0.030 + [0, 0, 0.022 if sd == 0 else 0.006]; k.ball(q, (0.036, 0.016, 0.017), gr, seg=6, turn=(0, 0, a + sd * 24))
        for i in range(5): e = b + d * 0.34; k.tube([e, e + d * 0.10 + s * (i - 2) * 0.035 + [0, 0, 0.01]], [0.005, 0.002], stm, ring=3)

def beetle_shell(c0, c1, stripe=None, rough=0.18, bumps=28.0, seam=True):
    """Wing cases: fine pits in rows, a seam down the back, stripes across if wanted."""
    n = M("Shell"); f = n.fbm(5, 4); rows = n.abs(n.sin(n.mul(n.x, bumps))); pits = n.mul(n.range(rows, 0.0, 0.35, 1, 0), n.range(n.sin(n.mul(n.y, 95)), -0.1, 0.5)); c = n.mix(c0, c1, n.range(n.add(f, n.mul(n.z, 0.25)), 0.35, 0.72)); c = n.mix(c, shade(c0, 0.35), n.mul(pits, 0.6))
    if stripe: st = n.range(n.sin(n.add(n.mul(n.y, 21), n.mul(n.abs(n.x), -9))), 0.15, 0.30); c = n.mix(c, stripe, st)
    s = n.range(n.abs(n.x), 0.0, 0.010, 1, 0) if seam else 0.0; c = n.mix(c, (0.004, 0.003, 0.003), n.mul(s, 0.8)); return n.done(c, 0.2, rough, normal=n.bump(n.add(n.mul(pits, -0.5), n.mul(s, -0.8)), 0.6, 0.008))

def leg(k, side, y, reach, m, r=0.030, part=0): k.tube([(side * 0.33, y, -0.24), (side * 0.44, y + reach * 0.4, -0.16), (side * 0.485, y + reach * 0.8, -0.34), (side * 0.49, y + reach, -0.485)], [r * 1.2, r * 1.1, r * 0.8, r * 0.45], m, part, 5)

@block("Weevil", husk=0.0)
def weevil(k):
    """A boxy little weevil: long snout, bent feelers, pitted wing cases that lift when hit."""
    cs = beetle_shell(lin("#2e1c12"), lin("#6b4528"), None, 0.30); dk = smooth(lin("#1d120b"), 0.35); q0 = lambda p: super_ball((p - V(0, 0.10, 0.02)) * V(1.06, 1.18, 1.03), 0.462, 3.6) * 0.85
    for s in (-1, 1): pn = k.part(pivot=(s * 0.12, -0.18, 0.20), axis=(0.55, 0, -s * 1.0), angle=24, move=(0, 0, 0.02), start=0.0, end=0.9); k.sculpt(lambda p, s=s: smax(smax(q0(p), -s * p[:, 0] + 0.003, 0.012), smax(-0.16 - p[:, 2], -0.20 - p[:, 1], 0.02), 0.02), None, cs, tris=420, part=pn, voxel=0.0095)
    k.ball((0, 0.10, -0.03), (0.38, 0.35, 0.37), dk, seg=14); k.sculpt(lambda p: super_ball((p - V(0, -0.23, -0.05)) * V(1.15, 1.7, 1.2), 0.40, 3.0) * 0.8, lambda p: 0.014 * (vnoise(p, 34, 3) - 0.5), beetle_shell(lin("#3a2416"), lin("#7d5330"), None, 0.35, seam=False), tris=420, voxel=0.0095)
    k.tube([(0, -0.36, -0.02), (0, -0.45, -0.02), (0, -0.50, -0.14), (0, -0.515, -0.30)], [0.105, 0.085, 0.060, 0.066], dk, ring=9, steps=8)
    for s in (-1, 1):
        eye(k, (s * 0.145, -0.405, 0.075), 0.062, (28, s * 52, 0)); k.tube([(s * 0.05, -0.50, -0.10), (s * 0.20, -0.505, 0.02), (s * 0.26, -0.515, -0.12)], [0.014, 0.012, 0.012], dk, ring=4); k.ball((s * 0.265, -0.515, -0.14), 0.028, dk, seg=6); [leg(k, s, y, r, dk) for y, r in ((-0.26, -0.12), (0.03, 0.02), (0.28, 0.14))]

def eye(k, at, r, turn, part=0):
    import blocks_sea
    blocks_sea.eye(k, at, r, turn, part, iris=(0.62, 0.36, 0.06))

@block("Pest", glow=(0.8, 2.4), husk=0.0)
def pest(k):
    """A nasty armoured bug in warning stripes: red eyes, spines, plates that flare open the angrier it gets."""
    cs = beetle_shell((0.012, 0.011, 0.010), (0.045, 0.042, 0.030), lin("#e2b70e"), 0.16); dk = smooth((0.014, 0.013, 0.012), 0.25); red = smooth(lin("#ff3a1a"), 0.1, emit=(1.0, 0.07, 0.015), vary=0.1); body = lambda p: super_ball(p * V(1.03, 1.03, 1.06), 0.470, 4.2) * 0.85; n = M("Flesh"); f = n.fbm(6, 4, 0.6, distort=1); e = n.ramp(f, [(0.35, (0.05, 0.0, 0.0)), (0.6, (0.65, 0.05, 0.01)), (0.8, (1.0, 0.30, 0.04))]); k.ball((0, 0.04, -0.02), (0.36, 0.36, 0.34), n.done(n.mix(e, (0.02, 0, 0), 0.6), 0, 0.3, e), seg=14); plates = ((-0.02, 0.20), (0.18, 0.36), (0.34, 0.52)); sp = smooth(lin("#f0d25a"), 0.3)
    for s in (-1, 1):
        for i, (y0, y1) in enumerate(plates):
            pn = k.part(pivot=(s * 0.38, (y0 + y1) / 2, 0.05), move=(s * 0.035, 0, 0.02), axis=(0.3 * (i - 1), s * 1.0, 0), angle=19 + 3 * i, start=0.05 * i, end=1.0); k.sculpt(lambda p, s=s, y0=y0, y1=y1: smax(smax(smax(body(p), -(body(p) + 0.085), 0.01), -s * p[:, 0] + 0.004, 0.008), np.maximum(y0 + 0.004 - p[:, 1], p[:, 1] - y1), 0.012), None, cs, tris=200, part=pn, voxel=0.0095)
            for x, z in ((0.20, 0.455), (0.445, 0.20)): a = V(s * x, (y0 + min(y1, 0.42)) / 2, z); d = V(s * x * 0.8, 0.25 + i * 0.1, z); d /= np.linalg.norm(d); k.tube([a - d * 0.03, a + d * 0.05, a + d * 0.115], [0.034, 0.022, 0.003], sp, pn, 5)
    hd = beetle_shell((0.014, 0.013, 0.012), (0.05, 0.045, 0.032), None, 0.22, seam=False); k.sculpt(lambda p: smax(body(p), p[:, 1] + 0.030, 0.012), lambda p: 0.012 * (fbm(p, 14, 3, 3) - 0.5), hd, tris=520, voxel=0.0095)
    for x, z, r in ((0.19, 0.20, 0.085), (0.36, 0.28, 0.050), (0.09, 0.36, 0.045), (0.33, 0.08, 0.042), (0.24, 0.40, 0.036)): [k.ball((s * x, -0.455 + (0.05 if z > 0.3 else 0) + (0.05 if x > 0.3 else 0), z), r, red, seg=9) for s in (-1, 1)]
    for s in (-1, 1): jaw = k.part(pivot=(s * 0.16, -0.44, -0.16), axis=(0, 0, 1), angle=s * 24, start=0.0, end=0.7); k.tube([(s * 0.16, -0.44, -0.16), (s * 0.22, -0.51, -0.20), (s * 0.12, -0.545, -0.24), (s * 0.03, -0.525, -0.26)], [0.050, 0.042, 0.028, 0.006], sp, jaw, 6); [leg(k, s, y, r, dk, 0.034) for y, r in ((-0.30, -0.14), (0.02, 0.02), (0.30, 0.14))]; k.tube([(s * 0.10, -0.36, 0.42), (s * 0.20, -0.43, 0.52), (s * 0.34, -0.50, 0.50)], [0.018, 0.013, 0.008], dk, ring=4)

@block("GoldenFruit", glow=(0.9, 0.9), ao=0.5)
def golden_fruit(k):
    """A golden apple."""
    def base(p): r = length(p[:, :2]); d = super_ball((p + V(0, 0, 0.03)) * V(1, 1, 1.03), 0.465, 3.0); a = np.arctan2(p[:, 1], p[:, 0]); d = d + 0.022 * np.cos(a * 5) * smoothstep(0.1, -0.45, p[:, 2]); d = smax(d, 0.23 - length((p - V(0, 0, 0.545)) * V(1, 1, 1.15)), 0.10); return smax(d, 0.12 - length(p + V(0, 0, 0.54)), 0.06)
    n = M("Gold"); r = n.math("SQRT", n.add(n.mul(n.x, n.x), n.mul(n.y, n.y))); f = n.fbm(3, 4, 0.5, distort=0.6); st = n.noise(n.vec(n.mul(n.math("ARCTAN2", n.y, n.x), 7), n.mul(n.z, 1.2), 0.0), 2.4, 4); d = n.add(n.mul(n.z, 0.8), n.mul(n.sub(n.y, n.x), 0.25)); c = n.ramp(n.add(n.add(0.42, n.mul(d, 0.62)), n.mul(n.sub(st, 0.5), 0.35)), [(0.10, lin("#a85a08")), (0.38, lin("#e79a14")), (0.62, lin("#ffcf3d")), (0.90, lin("#fff3b0"))]); sp = n.range(n.voronoi(n.p, 26), 0.04, 0.10, 1, 0); c = n.mix(c, lin("#fff9d8"), n.mul(sp, 0.6)); c = n.mix(c, lin("#9a5f10"), n.range(r, 0.12, 0.02))
    k.sculpt(base, None, n.done(c, 0.45, 0.14, n.mix((0.14, 0.065, 0.004), (0.55, 0.36, 0.08), n.max(sp, n.range(d, 0.15, 0.5, 0, 0.45))), n.bump(st, 0.05, 0.006)), tris=1100, soft=2); k.tube([(0, 0, 0.30), (0.015, 0.0, 0.42), (0.06, 0.02, 0.53)], [0.026, 0.024, 0.036], timber(lin("#a8743a"), lin("#5c3818"), 2, 0.7), ring=7)
    g = leaf_material(lin("#a87a10"), lin("#e8b92e"), lin("#ffe88a"), lin("#fff8d0"), 0.2); k.leaf((0.02, 0.0, 0.43), 215, 18, 0.36, g, bend=-0.35, n=7, half=2, thick=0.03); k.leaf((0.03, 0.0, 0.42), 330, 10, 0.24, g, bend=-0.35, n=6, half=2, thick=0.03)
