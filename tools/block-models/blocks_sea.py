"""Fishing: Fish, Seaweed, Shell, Pearl, Driftwood, Jellyfish, Bait, the Message in a Bottle and the Whale. Heads look to the front (-Y)."""
from kit import *

def fin(c0, c1, rays=9.0, rough=0.35):
    """A fin's skin: rays running out along it, darker at the root."""
    n = M("Fin"); u, v = n.x, n.y; r = n.math("POWER", n.abs(n.sin(n.mul(v, rays))), 0.6); c = n.mix(c0, c1, n.range(u, 0.05, 0.9)); c = n.mix(shade(c0, 0.45), c, n.add(0.35, n.mul(r, 0.65))); return n.done(c, 0.15, rough, normal=n.bump(r, 0.5, 0.008))

def eye(k, at, r, turn, part=0, iris=(0.95, 0.70, 0.12)):
    n = M("Eye"); d = n.math("SQRT", n.add(n.mul(n.x, n.x), n.mul(n.y, n.y))); c = n.ramp(n.mul(d, 1 / r), [(0.0, (0.004, 0.004, 0.006)), (0.48, (0.004, 0.004, 0.006)), (0.53, iris), (0.78, shade(iris, 0.7)), (0.84, (0.02, 0.02, 0.03)), (0.95, (0.8, 0.82, 0.85))]); k.ball(at, r, n.done(c, 0, 0.05), part, 12, turn, True)
    R = rot(*turn); k.ball(np.array(at) + R @ np.array([-0.30 * r, 0.32 * r, 0.86 * r]), r * 0.18, smooth((1, 1, 1), 0.2, emit=(0.5, 0.5, 0.5)), part, 6)

@block("Fish")
def fish(k):
    def base(p):
        t = smoothstep(-0.10, 0.42, p[:, 1]); q = p * V(1, 1, 1); s = 1 - 0.55 * t; nose = smoothstep(-0.20, -0.50, p[:, 1]); s = s * (1 - 0.24 * nose); q[:, 0] /= s; q[:, 2] = (q[:, 2] + 0.02) / s; q[:, 1] = p[:, 1] * 1.06 + 0.02
        d = super_ball(q * V(1.10, 1.0, 1.06), 0.455, 3.6) * 0.8; return smax(d, -(sd_egg(p, (0.20, 0.10, 0.028), (0, -0.485, -0.10))), 0.02)
    n = M("Scales"); a = n.math("ARCTAN2", n.x, n.z); h, num = n.shingles(n.mul(a, 26 / (2 * math.pi)), n.mul(n.y, -13.0)); head = n.range(n.y, -0.16, -0.20, 0, 1); belly = n.range(n.z, 0.02, -0.26, 0, 1); h2 = n.mul(h, n.inv(head)); band = n.range(n.sin(n.add(n.mul(n.y, 17), n.mul(n.fbm(3, 2), 5))), 0.2, 0.7)
    c = n.ramp(num, [(0.0, lin("#2f6fa8")), (0.5, lin("#4a93cc")), (1.0, lin("#7cc0ea"))]); c = n.mix(c, lin("#1d4c7c"), n.mul(band, n.mul(n.range(n.z, -0.05, 0.25), 0.65))); c = n.mix(c, lin("#3f86bd"), head); c = n.mix(c, lin("#e6eef2"), n.mul(belly, 0.92)); c = n.mix(shade(lin("#214e78"), 0.6), c, n.max(n.range(h, 0.02, 0.22), n.max(head, n.mul(belly, 0.75))))
    gill = n.range(n.abs(n.add(n.add(n.y, 0.185), n.mul(n.mul(n.z, n.z), 0.5))), 0.007, 0.016, 1, 0); c = n.mix(c, lin("#16324d"), n.mul(gill, 0.8)); mouth = n.range(n.y, -0.462, -0.44, 1, 0); c = n.mix(c, lin("#e59a8c"), n.mul(n.mul(mouth, n.range(n.abs(n.add(n.z, 0.10)), 0.05, 0.075, 1, 0)), 0.75))
    k.sculpt(base, None, n.done(c, 0.25, n.mix(0.32, 0.18, h2), normal=n.bump(n.add(h2, n.mul(gill, -1)), 0.8, 0.012)), tris=1500)
    f = fin(lin("#e0752e"), lin("#ffc14f"))
    for s in (-1, 1):
        eye(k, (s * 0.305, -0.265, 0.155), 0.092, (0, 0, 0) if False else (22, s * 62, 0)); k.leaf((s * 0.33, -0.10, -0.12), 90 - s * 60, 12, 0.24, f, width=lambda t: 0.12 + 0.36 * t ** 0.8 * (1 - max(0, t - 0.85) * 3), n=4, bend=-0.3, fold=0.0, thick=0.02)
    for a, l in ((38, 0.27), (-38, 0.27), (0, 0.15)): k.leaf((0, 0.345, -0.02), 90, a, l, f, roll=90, width=lambda t: 0.16 + 0.26 * t ** 0.9 * (1 - max(0, t - 0.8) * 2.5), n=5, bend=0.0, fold=0, thick=0.022)
    k.leaf((0, -0.17, 0.33), 90, 14, 0.46, f, roll=90, width=lambda t: 0.30 * math.sin(math.pi * min(1, 0.12 + t * 0.86)) ** 0.7, n=6, bend=0, fold=0, thick=0.024)

@block("Seaweed", size=768, see=True)
def seaweed(k):
    """A cube of green sea with kelp swaying in it and curling out of the top."""
    n = M("Sea"); ca = n.range(n.voronoi(n.vadd(n.p, n.vscale(n.vec(n.fbm(5, 2), n.noise(n.vadd(n.p, (3, 1, 2)), 5, 2), 0.0), 0.2)), 4.2, "DISTANCE_TO_EDGE"), 0, 0.07, 1, 0); e = n.edge(0.11, 0.47); c = n.mix(n.mix((0.01, 0.20, 0.14), (0.08, 0.48, 0.34), n.range(n.z, -0.45, 0.4)), (0.6, 0.95, 0.8), n.max(n.mul(ca, 0.4), n.mul(e, 0.45)))
    k.sculpt(lambda p: sd_box(p, (0.465, 0.465, 0.43), 0.08, (0, 0, -0.04)), lambda p: 0.022 * (fbm(p, 3.5, 2, 4) - 0.5), n.done(c, 0, 0.05, normal=n.bump(ca, 0.2, 0.01), alpha=n.add(0.26, n.max(n.mul(ca, 0.13), n.mul(e, 0.24)))), tris=900, shell=True, voxel=0.011)
    g = M("Kelp"); u, v = g.x, g.y; mid = g.range(g.abs(v), 0.03, 0.14, 1, 0); f = g.fbm(7, 3); c = g.ramp(g.add(g.mul(g.id, 0.7), g.mul(f, 0.35)), [(0.1, lin("#1d5a2a")), (0.5, lin("#3f9a45")), (0.9, lin("#a5c94a"))]); c = g.mix(c, lin("#d6e08a"), g.mul(mid, 0.5)); kelp = g.done(c, 0, 0.28, normal=g.bump(g.add(g.mul(mid, 0.8), g.sin(g.mul(u, 40))), 0.4, 0.006))
    for i in range(15):
        x, y = k.rng.uniform(-0.31, 0.31, 2); a = k.rng.uniform(0, 360)
        k.leaf((x, y, -0.43), a, 82, k.rng.uniform(0.72, 0.98), kelp, width=lambda t: 0.075 * min(1, t * 5 + 0.3) * (1 - max(0, t - 0.7) * 2.6), bend=k.rng.uniform(-0.28, -0.05), fold=0.25, wave=0.05, n=9, half=1, thick=0.012)
    for i in range(9): k.leaf((*k.rng.uniform(-0.26, 0.26, 2), 0.375), i * 40 + k.rng.uniform(-15, 15), 24, k.rng.uniform(0.24, 0.36), kelp, width=lambda t: 0.17 * math.sin(math.pi * min(1, t * 0.9 + 0.1)), bend=-0.35, fold=0.2, wave=0.07, n=6, half=1, thick=0.02)
    b = smooth((0.7, 1.0, 0.85), 0.1, 0.05)
    for i in range(6): k.ball((*k.rng.uniform(-0.3, 0.3, 2), k.rng.uniform(-0.3, 0.3)), k.rng.uniform(0.02, 0.038), b, seg=6)

@block("Shell")
def shell(k):
    """A closed scallop: ribs fanning out from the hinge, a pearl showing in the gap."""
    H = V(0, 0.52, 0); ribs = 11
    def polar(p): q = p[:, :2] - H[:2]; return np.arctan2(q[:, 0], -q[:, 1]), length(q)
    def outline(a): return 0.97 * np.minimum(1.0, 1.0 / np.maximum(np.maximum(np.abs(np.sin(a)) / 0.53, np.cos(a) / 1.0), 1e-3) * 1.02) + 0.018 * np.cos(a * ribs * 2.0)
    def valve(sgn):
        def base(p):
            a, r = polar(p); R = outline(a); t = np.clip(r / R, 0, 1.4); h = 0.46 * np.sqrt(np.clip(1 - np.clip(t * 1.0, 0, 1) ** 4.5, 0, 1)) * smoothstep(-0.02, 0.36, r) ** 0.6 + 0.03; z = sgn * p[:, 2]; rib = 0.030 * (np.abs(np.cos(a * ribs)) ** 0.7 - 0.5) * smoothstep(0.1, 0.4, r)
            return smax(smax((z - h - rib) * 0.62, 0.030 + 0.022 * np.cos(a * ribs * 2.0) * smoothstep(0.7, 1.0, t) - z, 0.01), (r - R) * 0.7, 0.03)
        return base
    n = M("Shell"); dx, dy = n.x, n.sub(0.52, n.y); a = n.math("ARCTAN2", dx, dy); r = n.math("SQRT", n.add(n.mul(dx, dx), n.mul(dy, dy))); rib = n.math("POWER", n.abs(n.math("COSINE", n.mul(a, ribs))), 0.7); ring = n.range(n.sin(n.add(n.mul(r, 46), n.mul(n.fbm(4, 3), 6))), 0.0, 0.9); f = n.fbm(12, 4)
    c = n.ramp(r, [(0.05, lin("#fff1e8")), (0.35, lin("#f7b6b6")), (0.62, lin("#ee8d9d")), (0.85, lin("#f9c7be")), (1.0, lin("#fff3ea"))]); c = n.mix(c, lin("#d3607c"), n.mul(ring, 0.38)); c = n.mix(shade(lin("#c4566f"), 0.6), c, n.add(0.42, n.mul(rib, 0.58))); c = n.tint(c, f, 0.86, 1.12)
    m = n.done(c, 0.0, 0.24, normal=n.bump(n.add(n.mul(rib, 0.6), n.mul(ring, 0.35)), 0.5, 0.010))
    for s in (1, -1): k.sculpt(valve(s), None, m, tris=750, soft=1)
    k.ball((0, -0.30, 0.0), 0.085, smooth((0.93, 0.90, 0.92), 0.08, 0.04), seg=10)
    for s in (-1, 1): k.box((s * 0.15, 0.455, 0.0), (0.20, 0.075, 0.16), m, 0.03)

def nacre(emit=0.0, rough=0.08):
    """Mother of pearl: soft pinks, greens and blues drifting over white."""
    n = M("Nacre"); f = n.fbm(2.3, 3, 0.5, distort=0.9); up = n.mul(n.add(n.z, n.mul(n.x, 0.5)), 0.9); t = n.frac(n.add(n.mul(f, 2.0), up)); c = n.ramp(t, [(0.0, lin("#f6f1f4")), (0.22, lin("#f5d3e2")), (0.45, lin("#e9f2ee")), (0.65, lin("#cfe9ee")), (0.84, lin("#d9d2f2")), (1.0, lin("#f6f1f4"))]); return n.done(n.mix(c, (0.93, 0.92, 0.94), 0.35), 0.1, rough, n.mix((0, 0, 0), shade((0.9, 0.85, 1.0), emit), n.range(n.z, -0.3, 0.45)) if emit else (0, 0, 0))

@block("Pearl", glow=(0.8, 1.7))
def pearl(k):
    """A huge pearl in an oyster cup; the cup's four sides open as you hit it."""
    k.ball((0, 0, 0.055), 0.375, nacre(0.16), seg=22)
    n = M("Oyster"); ins = n.attr("in"); lay = n.sin(n.add(n.mul(n.z, 55), n.mul(n.fbm(5, 4), 16))); f = n.fbm(9, 5, 0.7); c = n.ramp(n.add(n.mul(f, 0.75), n.mul(lay, 0.12)), [(0.25, lin("#38343a")), (0.5, lin("#6d6468")), (0.8, lin("#b3a69c"))]); t = n.frac(n.mul(n.fbm(3, 3), 3)); pearl_ = n.ramp(t, [(0, lin("#f2e9ee")), (0.35, lin("#e8c9dc")), (0.7, lin("#c5e2e6")), (1, lin("#f2e9ee"))]); m = n.done(n.mix(c, pearl_, ins), 0, n.mix(0.65, 0.12, ins), normal=n.bump(n.mul(n.add(n.mul(lay, 0.4), f), n.inv(ins)), 0.8, 0.012))
    def base(p):
        a = np.arctan2(p[:, 1], p[:, 0]); rim = 0.02 + 0.055 * np.sin(a * 6 + 1) + 0.03 * np.sin(a * 11); out = sd_box(p, (0.485, 0.485, 0.485), 0.16); return smax(smax(out, -(length(p - V(0, 0, 0.055)) - 0.392), 0.008), p[:, 2] - rim, 0.012)
    rel = lambda p: 0.030 * (fbm(p * V(1, 1, 3.0), 5, 4, 5) - 0.5) * smoothstep(0.38, 0.44, length(p - V(0, 0, 0.055)))
    S = np.array([(0.3, 0.3, -0.2), (-0.3, 0.3, -0.2), (-0.3, -0.3, -0.2), (0.3, -0.3, -0.2)]); parts = [k.part(pivot=(s[0] * 1.2, s[1] * 1.2, -0.46), move=(s[0] * 0.10, s[1] * 0.10, 0), axis=np.cross([0, 0, 1], [s[0], s[1], 0]), angle=17, start=0.06 * i, end=1.0) for i, s in enumerate(S)]
    k.sculpt(base, rel, m, lambda v: {"in": smoothstep(0.412, 0.398, length(v - V(0, 0, 0.055)))}, tris=1500, seeds=S, parts=parts, warp=0.03)

@block("Driftwood")
def driftwood(k):
    """Bleached, sea-worn branches knotted into a block."""
    L = [((-0.38, -0.34, -0.30), (0.38, 0.34, -0.26), 0.24, 0.21), ((0.36, -0.36, -0.22), (-0.38, 0.34, -0.12), 0.21, 0.23), ((-0.42, -0.26, 0.20), (0.40, -0.32, 0.24), 0.20, 0.16), ((-0.36, 0.34, 0.18), (0.42, 0.26, 0.26), 0.19, 0.21), ((-0.40, 0.04, 0.32), (0.38, -0.02, 0.36), 0.12, 0.13), ((-0.10, -0.40, -0.20), (0.02, -0.38, 0.40), 0.14, 0.08), ((0.38, 0.05, -0.2), (0.42, 0.0, 0.40), 0.15, 0.07), ((-0.38, 0.1, -0.3), (-0.40, 0.08, 0.36), 0.16, 0.09)]
    A = np.array([(np.array(b) - np.array(a)) / np.linalg.norm(np.array(b) - np.array(a)) for a, b, _, _ in L], np.float32); knots = [V(0.20, -0.30, 0.38), V(-0.22, -0.18, 0.40), V(0.12, 0.30, 0.42), V(-0.40, -0.30, -0.1), V(0.0, -0.46, -0.2)]
    def all_(p): return np.stack([sd_line(p, *l) for l in L], -1)
    def base(p):
        d = np.full(len(p), 9.0, np.float32)
        for l in L: d = smin(d, sd_line(p, *l), 0.05)
        return smax(d, sd_box(p, 0.497, 0.08), 0.02)
    def grain(p): i = all_(p).argmin(-1); a = A[i]; al = (p * a).sum(-1); q = p - a * al[:, None]; return q + a * (al * 0.11)[:, None], al
    def rel(p): g, al = grain(p); r = 0.030 * (fbm(g, 13, 3, 5) - 0.5) + 0.016 * (vnoise(g, 34, 7) - 0.5); return r - sum(0.055 * smoothstep(0.075, 0.02, length(p - c)) for c in knots)
    n = M("Drift"); gr = n.attr("g", True); f = n.noise(gr, 16, 5, 0.65); fi = n.noise(gr, 70, 3, 0.7); kn = n.attr("knot"); c = n.ramp(n.add(n.mul(f, 0.8), n.mul(fi, 0.25)), [(0.28, lin("#5d5346")), (0.50, lin("#a3957f")), (0.78, lin("#d9cfba"))]); c = n.mix(c, lin("#3a3027"), n.mul(kn, 0.8)); c = n.mix(c, lin("#7f9a86"), n.mul(n.range(n.fbm(3, 3), 0.56, 0.66), 0.35))
    m = n.done(c, 0, 0.8, normal=n.bump(n.add(f, n.mul(fi, 0.6)), 0.8, 0.010))
    def at(v): g, _ = grain(v); return dict(knot=np.max([smoothstep(0.070, 0.02, length(v - c)) for c in knots], 0))
    hi0 = len(k.pairs); k.sculpt(base, rel, m, at, tris=1900)
    for hi, _ in k.pairs[hi0:]: set_attr(hi, "g", grain(coords(hi))[0], "FLOAT_VECTOR")
    b = smooth(lin("#e8e2d6"), 0.6, 0.2)
    for x, y, z in ((0.05, -0.20, 0.425), (0.10, -0.24, 0.415), (0.02, -0.26, 0.41), (-0.30, 0.30, 0.31)): k.turn([(0.036, -0.02), (0.030, 0.012), (0.017, 0.030), (0.010, 0.024), (0.0, 0.012)], (x, y, z), (x * 0.4, y * 0.4, 1), b, seg=8)

@block("Jellyfish", size=768, see=True, glow=(0.7, 2.0))
def jellyfish(k):
    """A pink bell over four glowing rings; the tentacles flare as it charges up."""
    def base(p):
        a = np.arctan2(p[:, 1], p[:, 0]); d = super_ball((p - V(0, 0, -0.02)) * V(1, 1, 0.98), 0.47, 2.9); hem = 0.02 + 0.030 * np.cos(a * 12); return smax(smax(d, -(super_ball((p - V(0, 0, -0.10)) * V(1, 1, 1.05), 0.41, 2.9)), 0.02), -hem - p[:, 2], 0.03)
    n = M("Bell"); a = n.math("ARCTAN2", n.y, n.x); r = n.math("SQRT", n.add(n.mul(n.x, n.x), n.mul(n.y, n.y))); ray = n.range(n.abs(n.sin(n.mul(a, 8))), 0.0, 0.22, 1, 0); hem = n.range(n.z, 0.10, -0.04, 0, 1); c = n.mix(n.mix(lin("#f7b6ec"), lin("#cf4fb4"), n.range(r, 0.1, 0.5)), (1, 0.9, 1), n.mul(ray, 0.5)); dots = n.range(n.voronoi(n.p, 13), 0.10, 0.18, 1, 0)
    k.sculpt(base, None, n.done(n.mix(c, lin("#7a1f6e"), n.mul(dots, 0.4)), 0, 0.06, n.mix((0.10, 0.02, 0.09), (0.75, 0.25, 0.65), n.max(n.mul(ray, 0.5), n.mul(hem, 0.6))), n.bump(ray, 0.2, 0.01), n.add(n.add(0.34, n.mul(ray, 0.2)), n.mul(hem, 0.28))), tris=1300, shell=True, voxel=0.0095)
    org = smooth(lin("#ff8fe0"), 0.3, emit=(1.0, 0.28, 0.72), vary=0.2)
    for i in range(4): an = math.radians(45 + i * 90); cx, cy = 0.155 * math.cos(an), 0.155 * math.sin(an); k.tube([(cx + 0.088 * math.cos(an + t), cy + 0.088 * math.sin(an + t), 0.20) for t in np.linspace(-2.5, 2.5, 11)], [0.018, 0.026, 0.030, 0.031, 0.032, 0.032, 0.032, 0.031, 0.030, 0.026, 0.018], org, ring=6)
    ten = smooth(lin("#f08ad8"), 0.25, emit=(0.50, 0.08, 0.38), vary=0.3); fr = M("Frill"); arm = fr.done(fr.mix(lin("#ffd3f3"), lin("#e060c0"), fr.x), 0, 0.3, (0.16, 0.03, 0.12))
    for i in range(8):
        an = math.radians(i * 45 + 10); o = V(math.cos(an), math.sin(an), 0); pn = k.part(pivot=o * 0.36, axis=np.cross([0, 0, 1], o), angle=-24, start=0.03 * i, end=0.9)
        for j in (-1, 1): b = an + j * 0.17; q = V(math.cos(b), math.sin(b), 0); k.tube([q * 0.40 + [0, 0, 0.0], q * 0.41 + [0, 0, -0.14], q * 0.36 + [0.02 * j, 0, -0.27], q * 0.40 + [0, 0.02 * j, -0.38], q * 0.37 + [0, 0, -0.475]], [0.017, 0.015, 0.012, 0.009, 0.005], ten, pn, 4, 7)
    for i in range(4): k.leaf((0, 0, 0.12), i * 90, -78, 0.58, arm, width=lambda t: 0.16 * (1 - t * 0.6), wave=0.10, fold=0.1, bend=0.0, n=8, half=1, thick=0.02)

@block("Bait")
def bait(k):
    """A pressed cube of bait pellets with two worms on it."""
    n = M("Pellet"); f = n.fbm(16, 4, 0.7); g = n.fbm(60, 2, 0.7); c = n.ramp(n.id, [(0, lin("#8a4a22")), (0.35, lin("#b8733a")), (0.7, lin("#d39a55")), (1, lin("#9c3f2c"))]); c = n.tint(c, f, 0.7, 1.25); fl = n.range(n.voronoi(n.p, 40), 0.1, 0.2, 1, 0); c = n.mix(c, lin("#f0d9a0"), n.mul(fl, 0.4)); m = n.done(c, 0, 0.62, normal=n.bump(n.add(f, n.mul(g, 0.6)), 0.7, 0.010))
    k.box((0, 0, 0), (0.80, 0.80, 0.80), smooth(lin("#5a3018"), 0.8), 0.05)
    for p, d in k.spots(92, 0.128, (1, 1, 1, 1, 1.5, 0.4), 0.400, 3, 0.425): r = k.rng.uniform(0.070, 0.092); k.ball(p, (r, r * 0.95, r * 0.9), m, seg=6, turn=k.rng.uniform(0, 180, 3))
    w = M("Worm"); ring = w.sin(w.mul(w.x, 105)); band = w.mul(w.range(w.x, 0.28, 0.31), w.range(w.x, 0.42, 0.45, 1, 0)); c = w.mix(w.mix(lin("#c8586a"), lin("#e98f92"), w.range(ring, -0.6, 0.8)), lin("#f3b9a8"), band); worm = w.done(c, 0, 0.22, normal=w.bump(ring, 0.4, 0.004))
    k.tube([(-0.33, 0.02, 0.44), (-0.22, 0.12, 0.505), (-0.10, 0.02, 0.50), (0.02, 0.10, 0.515), (0.14, 0.22, 0.50), (0.28, 0.16, 0.50), (0.36, 0.24, 0.455)], [0.010, 0.030, 0.034, 0.034, 0.033, 0.028, 0.008], worm, ring=7, steps=17, local=True)
    k.tube([(0.30, -0.36, 0.45), (0.20, -0.24, 0.505), (0.06, -0.28, 0.50), (-0.06, -0.20, 0.505), (-0.16, -0.30, 0.49), (-0.30, -0.34, 0.44)], [0.008, 0.027, 0.031, 0.031, 0.027, 0.008], worm, ring=7, steps=15, local=True)

@block("Bottle", size=768, see=True, glow=(0.5, 0.9), husk=0.0)
def bottle(k):
    """A square sea-glass bottle, corked, with a rolled message inside; the glass cracks into shards."""
    def outer(p):
        body = sd_box(p, (0.455, 0.455, 0.335), 0.13, (0, 0, -0.145)); neck = sd_can(p, 0.150, 0.16, 0.03, (0, 0, 0.30)); lip = sd_ring(p, 0.150, 0.034, (0, 0, 0.415)); return np.minimum(smin(body, neck, 0.10), lip)
    n = M("SeaGlass"); cut = n.attr("cut"); f = n.fbm(3.5, 3, 0.5, distort=0.8); d = n.frac(n.mul(n.add(n.add(n.x, n.mul(n.y, 0.8)), n.z), 1.25)); s = n.mul(n.range(d, 0.08, 0.2), n.range(d, 0.34, 0.38, 1, 0)); e = n.edge(0.16, 0.45); c = n.mix(n.mix(lin("#3d9a86"), lin("#8fe0c8"), f), (0.95, 1, 0.98), n.max(n.mul(s, 0.6), n.mul(e, 0.4)))
    g = n.done(c, 0, 0.05, (0.01, 0.05, 0.04), alpha=n.mix(n.add(0.26, n.add(n.mul(s, 0.14), n.mul(e, 0.22))), 0.05, cut)); S = k.rng.uniform(-0.40, 0.40, (8, 3)); S[:, 2] -= 0.08; S[0] = (0.25, -0.3, 0.1); S[1] = (-0.28, -0.25, 0.12); S[2] = (0.0, 0.0, 0.42)
    k.sculpt(outer, None, g, tris=1500, seeds=S, parts=k.burst(S, 0.045, 6, fixed=(2,)), shell=True, inner=lambda p: outer(p) + 0.034, warp=0.02, gap=0.002, round_=0.002, soft=1)
    k.turn([(0.0, -0.12), (0.112, -0.12), (0.122, 0.0), (0.135, 0.085), (0.120, 0.10), (0.0, 0.10)], (0, 0, 0.39), (0, 0, 1), timber(lin("#d8b07a"), lin("#9a6c3c"), 2, 0.85, 1.6), seg=14)
    p = M("Paper"); f = p.fbm(7, 4); st = p.range(p.sin(p.mul(p.z, 70)), 0.5, 0.8); par = p.done(p.mix(p.mix(lin("#c79a58"), lin("#efd9a4"), p.range(f, 0.3, 0.65)), lin("#8a5a2c"), p.mul(st, 0.25)), 0, 0.8, (0.05, 0.035, 0.012), p.bump(f, 0.5, 0.01)); ax = (0.62, -0.30, 0.42); c0 = np.array([-0.21, 0.10, -0.27])
    k.turn([(0.0, 0.0), (0.105, 0.0), (0.118, 0.02), (0.112, 0.27), (0.118, 0.52), (0.105, 0.54), (0.06, 0.52), (0.0, 0.53)], c0, ax, par, seg=14, local=True); a = np.array(ax) / np.linalg.norm(ax)
    red = smooth(lin("#c22a2a"), 0.4, emit=(0.06, 0.0, 0.0)); k.turn([(0.114, -0.03), (0.128, -0.026), (0.128, 0.026), (0.114, 0.03)], c0 + a * 0.27, ax, red, seg=14); k.ball(c0 + a * 0.27 + [0.03, -0.06, 0.105], (0.05, 0.05, 0.022), red, seg=8)

@block("Whale", husk=0.4)
def whale(k):
    """A chunky blue whale: pleated belly, blowhole, flukes and flippers that beat harder with every hit."""
    def body(p):
        t = smoothstep(0.05, 0.50, p[:, 1]); s = 1 - 0.50 * t; q = p.copy(); q[:, 0] /= s; q[:, 2] = (p[:, 2] + 0.03 - 0.05 * t) / (1 - 0.42 * t); return super_ball(q * V(1.05, 1.02, 1.16) + V(0, 0.02, 0), 0.475, 4.2) * 0.8
    jaw_z = lambda p: -0.10 - 0.10 * smoothstep(-0.50, -0.05, p[:, 1]) + 0.03 * smoothstep(0.2, 0.45, np.abs(p[:, 0]))
    upper = lambda p: smax(smax(body(p), -np.maximum(p[:, 2] - jaw_z(p) - 0.006, p[:, 1] + 0.02), 0.01), -sd_egg(p, (0.045, 0.026, 0.05), (0, 0.02, 0.41)), 0.01); lower = lambda p: smax(smax(body(p) + 0.004, p[:, 2] - jaw_z(p) + 0.004, 0.01), p[:, 1] + 0.024, 0.01)
    pleat = lambda p: np.abs(np.sin(p[:, 0] * 38)) ** 0.7 * smoothstep(-0.10, -0.24, p[:, 2]) * smoothstep(0.30, 0.10, p[:, 1])
    n = M("Whale"); f = n.fbm(4, 5, 0.6); pl = n.attr("pleat"); belly = n.range(n.add(n.z, n.mul(n.sub(f, 0.5), 0.10)), -0.10, -0.16, 0, 1); spots = n.range(n.voronoi(n.p, 11), 0.10, 0.17, 1, 0); some = n.range(n.fbm(2.6, 2), 0.50, 0.58); c = n.mix(lin("#1d4775"), lin("#3f7fb8"), n.range(n.add(n.mul(f, 0.7), n.mul(n.z, 0.4)), 0.2, 0.62)); c = n.mix(c, lin("#9cc8e6"), n.mul(n.mul(spots, some), 0.6)); w = n.mix(lin("#8fb0c6"), lin("#eef4f6"), pl); c = n.mix(c, w, belly)
    skin = n.done(c, 0.0, 0.22, normal=n.bump(n.fbm(30, 3), 0.15, 0.006)); at = lambda v: dict(pleat=pleat(v)); rel = lambda p: 0.022 * (pleat(p) - 0.5) * smoothstep(-0.10, -0.2, p[:, 2])
    k.sculpt(upper, rel, skin, at, tris=1500); jaw = k.part(pivot=(0, -0.02, -0.2), axis=(1, 0, 0), angle=13, start=0.1, end=0.9); k.sculpt(lower, rel, skin, at, tris=700, part=jaw)
    k.box((0, -0.24, -0.155), (0.62, 0.38, 0.05), smooth(lin("#7a2638"), 0.35), 0.02); fl = M("Fluke"); ff = fl.fbm(5, 4); mf = fl.done(fl.mix(lin("#1d4775"), lin("#3f7fb8"), ff), 0, 0.25, normal=fl.bump(ff, 0.2, 0.01))
    tail = k.part(pivot=(0, 0.36, 0.0), axis=(1, 0, 0), angle=34, start=0.0, end=1.0)
    def flukes(p): x = np.abs(p[:, 0]); y0 = 0.40 + 0.10 * smoothstep(0, 0.30, x) - 0.16 * smoothstep(0.2, 0.42, x); r = 0.105 * (1 - smoothstep(0.10, 0.44, x)) + 0.012; return smax(np.hypot((p[:, 1] - y0) * 0.62, (p[:, 2] - 0.08 - x * 0.16) * 2.4) - r, x - 0.43, 0.02)
    k.sculpt(flukes, None, mf, tris=360, part=tail, voxel=0.010)
    for s in (-1, 1):
        fp = k.part(pivot=(s * 0.40, -0.05, -0.16), axis=(0, 1, 0), angle=-s * 38, start=0.0, end=0.8); k.sculpt(lambda p, s=s: sd_egg((p - V(s * 0.445, 0.06, -0.20)) @ rot(-20, s * 18, s * 14).astype(np.float32), (0.042, 0.20, 0.10)), None, mf, tris=170, part=fp, voxel=0.011)
        eye(k, (s * 0.418, -0.255, -0.03), 0.052, (10, s * 78, 0), iris=(0.10, 0.28, 0.48))
    b = smooth(lin("#d8d3c4"), 0.7, 0.2)
    for x, y, z in ((0.20, -0.36, 0.33), (0.25, -0.32, 0.35), (0.17, -0.31, 0.375), (-0.27, -0.10, 0.375), (-0.23, -0.05, 0.385)): k.turn([(0.034, -0.02), (0.028, 0.010), (0.016, 0.024), (0.010, 0.018), (0.0, 0.008)], (x, y, z), (x, y * 0.6, 1), b, seg=7)
