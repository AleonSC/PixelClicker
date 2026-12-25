"""Firemaking: Tinder, Kindling, Firewood, Flint, Ember, Ash and the Wildfire hazard (Fire itself is in blocks_basic, Charcoal in blocks_wood)."""
from kit import *
import blocks_wood as bw

@block("Tinder")
def tinder(k):
    """A nest of dry grass, bark curls and wood shavings."""
    n = M("Nest"); a = n.noise(n.vadd(n.vscale(n.p, (55, 8, 55)), n.vscale(n.vec(n.fbm(3, 2), n.fbm(4, 2), n.fbm(5, 2)), 9)), 1.0, 3, 0.7); b = n.noise(n.vadd(n.vscale(n.p, (8, 55, 40)), n.vscale(n.vec(n.fbm(4, 2), n.fbm(3, 2), n.fbm(5, 2)), 9)), 1.0, 3, 0.7); h = n.max(a, b); m = n.done(n.ramp(h, [(0.38, lin("#4a3618")), (0.52, lin("#a98440")), (0.68, lin("#e3c67e"))]), 0, 0.85, normal=n.bump(h, 1.0, 0.014))
    k.sculpt(lambda p: super_ball(p, 0.435, 4.5), lambda p: 0.06 * (fbm(p, 6, 3, 3) - 0.5), m, tris=500, voxel=0.0105); st = [smooth(lin(c), 0.7, 0.25) for c in ("#ecd08a", "#c79a4c", "#9a7434")]
    for i in range(90):
        p, d = k.spots(1, 0.0, (1, 1, 1, 1, 2.2, 0), 0.435, 100 + i, 0.40)[0]; t = np.cross(d, k.rng.normal(size=3)); t /= np.linalg.norm(t); s = np.cross(d, t); L = k.rng.uniform(0.18, 0.36); o = k.rng.uniform(-0.10, 0.10); q = [p - t * L * 0.5 - d * 0.03, p - t * L * 0.15 + s * o * 0.6 + d * 0.035, p + t * L * 0.2 + s * o + d * 0.045, p + t * L * 0.5 + d * k.rng.uniform(-0.03, 0.07)]; k.tube([np.clip(x, -0.535, 0.535) for x in q], [0.007, 0.010, 0.009, 0.004], st[i % 3], ring=3)
    w = timber(lin("#f3dcae"), lin("#c08a4e"), 0, 0.7, 1.4)
    for x, y, a in ((-0.20, -0.18, 20), (0.22, 0.12, 130), (0.05, -0.32, 80), (-0.16, 0.26, 200)):
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a)); vs, fs, N = [], [], 16
        for i in range(N + 1): t = i / N * 1.6 * 2 * math.pi; r = 0.075 - 0.030 * i / N; [vs.append((r * math.cos(t), j * 0.055, 0.075 + r * math.sin(t))) for j in (-1, 1)]
        fs = [(i * 2, i * 2 + 1, i * 2 + 3, i * 2 + 2) for i in range(N)]; ob = new_mesh("curl", np.array(vs) @ np.array([[ca, sa, 0], [-sa, ca, 0], [0, 0, 1]]) + [x, y, 0.415], fs, w); modify(ob, "SOLIDIFY", thickness=0.012, offset=0); fix_normals(ob); k.add(ob)

@block("Kindling", husk=0.0)
def kindling(k):
    """A bundle of split sticks tied with twine; hits shake it loose."""
    B = [timber(lin(a), lin(b), 1, 0.75, 1.3) for a, b in (("#d9ad72", "#8a5a2e"), ("#b98a52", "#6b4322"), ("#e6c491", "#a87440"))]; bark = timber(lin("#6e5034"), lin("#2f2015"), 1, 0.9, 1.6, 1.0); N = 5; g = 0.186
    loose = [k.part(pivot=(sx * 0.3, 0, 0.3), move=(sx * 0.04, k.rng.uniform(-0.05, 0.05), 0.03), axis=(k.rng.uniform(-0.4, 0.4), 0.3, sx), angle=8 * sx, start=0.1 * i, end=0.95) for i, sx in enumerate((-1, 1))]
    for i in range(N):
        for j in range(N):
            if 0 < i < N - 1 and 0 < j < N - 1: continue
            x, z = (i - 2) * g + k.rng.uniform(-0.008, 0.008), (j - 2) * g + k.rng.uniform(-0.008, 0.008); L = k.rng.uniform(0.90, 1.02); pn = loose[0] if (j == N - 1 and i < 2) else loose[1] if (j == N - 1 and i > 2) else 0
            s = k.rng.uniform(0.155, 0.185, 2); k.box((x, k.rng.uniform(-0.03, 0.03), z), (s[0], L, s[1]), bark if k.rng.random() < 0.24 else B[k.rng.integers(3)], 0.022, pn, (k.rng.uniform(-2, 2), k.rng.uniform(-14, 14), k.rng.uniform(-3, 3)))
    k.box((0, 0, 0), (0.62, 0.86, 0.62), smooth(lin("#3a2414"), 0.9), 0.02); tw = smooth(lin("#d8bd86"), 0.9, fine=130, bump=0.6)
    for y in (-0.24, 0.24):
        for o in (-0.020, 0.020): k.tube([(0.492 * math.copysign(abs(math.cos(t)) ** 0.28, math.cos(t)), y + o, 0.492 * math.copysign(abs(math.sin(t)) ** 0.28, math.sin(t))) for t in np.linspace(0, 2 * math.pi, 21)[:-1]], 0.019, tw, ring=5, closed=True)
    for s in (-1, 1): k.tube([(0.02 * s, -0.24, 0.51), (0.09 * s, -0.27, 0.545), (0.13 * s, -0.20, 0.53), (0.05 * s, -0.225, 0.52)], 0.013, tw, ring=5, steps=8); k.tube([(0.01 * s, -0.24, 0.515), (0.07 * s, -0.34, 0.525), (0.10 * s, -0.42, 0.51)], [0.013, 0.012, 0.009], tw, ring=5)

@block("Firewood", husk=0.0)
def firewood(k):
    """A stack of split logs: pale hearts, rough bark, ends showing their rings; it tumbles apart."""
    def quarter(cx, cz, turn, pn, seed):
        R = rot(0, turn, 0).astype(np.float32); r0 = 0.44
        def base(p): q = (p - V(cx, 0, cz)) @ R; rad = np.hypot(q[:, 0], q[:, 2]); return smax(smax(rad - r0, np.maximum(-q[:, 0], -q[:, 2]) , 0.02), np.abs(q[:, 1]) - 0.485, 0.015)
        def rel(p): q = (p - V(cx, 0, cz)) @ R; rad = np.hypot(q[:, 0], q[:, 2]); a = np.arctan2(q[:, 2], q[:, 0]); bk = smoothstep(r0 - 0.03, r0 - 0.008, rad); fr = fbm(np.stack([a * 1.2, q[:, 1] * 0.35, rad * 0], -1), 7, 4, seed); return bk * (0.075 * (1 - np.abs(2 * fr - 1)) - 0.052) + (1 - bk) * 0.018 * (fbm(q * V(1, 0.12, 1), 15, 3, seed + 3) - 0.5)
        def at(v): q = (v - V(cx, 0, cz)) @ R; rad = np.hypot(q[:, 0], q[:, 2]); return dict(rad=rad, ang=np.arctan2(q[:, 2], q[:, 0]), bark=smoothstep(r0 - 0.050, r0 - 0.030, rad), end=smoothstep(0.462, 0.474, np.abs(q[:, 1])))
        k.sculpt(base, rel, m, at, tris=430, part=pn, voxel=0.0095)
    n = M("Log"); rad, ang, bk, en = n.attr("rad"), n.attr("ang"), n.attr("bark"), n.attr("end"); g = n.fbm(1.0, 5, 0.65, (24, 2.0, 24)); fi = n.fbm(1.0, 3, 0.7, (90, 5, 90)); ring = n.range(n.sin(n.add(n.mul(rad, 125), n.mul(n.fbm(3, 3), 9))), -0.4, 0.9); face = n.ramp(n.add(n.mul(g, 0.75), n.mul(fi, 0.28)), [(0.3, lin("#8f5b2f")), (0.52, lin("#cf985a")), (0.75, lin("#efc78d"))]); ends = n.mix(lin("#dcae72"), lin("#94602f"), n.mul(ring, 0.65)); ends = n.mix(ends, lin("#7a4722"), n.range(rad, 0.12, 0.02)); crack = n.mul(n.range(n.abs(n.sin(n.add(n.mul(ang, 6), n.mul(n.fbm(5, 2), 4)))), 0.0, 0.07, 1, 0), n.range(rad, 0.05, 0.35)); ends = n.mix(ends, lin("#3b2110"), n.mul(crack, 0.8))
    rough_ = n.fbm(1.0, 5, 0.7, (20, 5, 20)); brk = n.ramp(n.add(n.mul(rough_, 0.8), n.mul(fi, 0.2)), [(0.3, lin("#1f140c")), (0.5, lin("#4f3521")), (0.78, lin("#8b6a49"))]); brk = n.mix(brk, lin("#7f9455"), n.mul(n.range(n.fbm(4, 4), 0.58, 0.66), 0.5)); c = n.mix(n.mix(face, ends, en), brk, bk); m = n.done(c, 0, 0.8, normal=n.bump(n.mix(n.add(g, n.mul(fi, 0.5)), rough_, bk), 0.8, 0.010))
    P = [0] + [k.part(pivot=(x, 0, z), move=(x * 0.14, y, z * 0.10), axis=(0.2, 1, 0.3), angle=a, start=0.08 * i, end=0.95) for i, (x, y, z, a) in enumerate(((0.3, -0.05, 0.2, 9), (-0.3, 0.04, 0.2, -10), (0.0, 0.03, -0.2, 5)))]
    quarter(-0.455, -0.475, 0, 0, 5); quarter(0.470, -0.470, -90, P[3], 6); quarter(0.468, 0.02, -90, P[1], 7) if False else quarter(0.465, 0.455, 180, P[1], 7); quarter(-0.465, 0.460, 90, P[2], 8); k.box((0, 0, 0), (0.30, 0.86, 0.30), smooth(lin("#2a1a0f"), 0.9), 0.02)
    f = M("Pale"); bw_ = timber(lin("#e9bd80"), lin("#a86e3a"), 1, 0.75); [k.box((x, y, z), (0.05, L, 0.02), bw_, 0.006, 0, (0, a, b)) for x, y, z, L, a, b in ((0.10, -0.1, 0.44, 0.30, 25, 20), (-0.13, 0.12, 0.45, 0.22, -20, -35))]

@block("Flint", husk=0.0)
def flint(k):
    """A knapped lump of flint with its chalky rind, a steel striker lying on it."""
    S = np.array([(0.25, -0.22, 0.15), (-0.25, 0.1, 0.2), (0.1, 0.28, -0.1), (-0.05, -0.2, -0.28)]); r = np.random.default_rng(12); C = []
    for i in range(34): c = r.uniform(-0.47, 0.47, 3); a = r.integers(3); s = r.choice([-1, 1]); R = r.uniform(0.18, 0.40); c[a] = s * (0.475 + R * r.uniform(0.84, 0.93)); C.append((V(*c), R))
    rind = lambda p: smoothstep(0.10, 0.02, length((p - V(-0.30, 0.34, 0.30)) * V(1, 1, 1.2)) - 0.30 + 0.20 * (fbm(p, 6, 3, 9) - 0.5))
    def base(p): return smax(super_ball(p, 0.482, 6.0), *[(-(np.min([length(p - c) - R for c, R in C], 0)))], 0.004)
    n = M("Flint"); ri, cut = n.attr("rind"), n.attr("cut"); f = n.fbm(3, 5, 0.6, distort=1.4); w = n.range(n.sin(n.mul(f, 42)), 0.2, 0.9); sp = n.range(n.voronoi(n.p, 21), 0.05, 0.11, 1, 0); c = n.ramp(f, [(0.28, lin("#1c1e25")), (0.5, lin("#393d49")), (0.75, lin("#6d7382"))]); c = n.mix(c, lin("#8a91a3"), n.mul(w, 0.14)); c = n.mix(c, lin("#aab0bd"), n.mul(sp, 0.4)); g = n.fbm(22, 4, 0.7); c = n.mix(c, n.mix(lin("#a49a86"), lin("#ece4d2"), g), ri); m = n.done(c, 0, n.mix(0.18, 0.9, ri), normal=n.bump(n.mix(n.mul(w, 0.10), g, ri), 0.7, 0.008))
    k.sculpt(base, lambda p: 0.022 * rind(p) + 0.006 * rind(p) * (vnoise(p, 40, 3) - 0.5), m, lambda v: dict(rind=rind(v)), tris=1500, seeds=S, parts=(P := k.burst(S, 0.050, 8)), warp=0.03, soft=0)
    st = metal(lin("#aeb6c2"), 0.25, 0, 0.8, 0.4); d = [(-0.20, -0.30, 0.525), (-0.02, -0.335, 0.525), (0.16, -0.30, 0.525), (0.31, -0.18, 0.525)]
    k.tube([(-0.12, -0.18, 0.515), (-0.23, -0.20, 0.52), (-0.24, -0.30, 0.525), (-0.10, -0.355, 0.525), (0.10, -0.355, 0.525), (0.27, -0.25, 0.525), (0.29, -0.13, 0.52), (0.19, -0.08, 0.515)], [0.012, 0.022, 0.030, 0.038, 0.038, 0.030, 0.022, 0.012], st, P[0], 6, 18)

@block("Ember", glow=(1.1, 1.1), husk=0.0)
def ember(k):
    """A glowing coal: ash-grey crust, fire in every crack."""
    W = lambda p: p + 0.035 * (np.stack([vnoise(p, 7, s) for s in (1, 2, 3)], -1) - 0.5); cr = lambda p: crack_cells(W(p), 4.6, 12)
    n = M("Coal"); d, num = n.attr("d"), n.attr("num"); f = n.fbm(10, 5, 0.7); g = n.fbm(38, 3, 0.75); hot = n.fbm(2.4, 3, 0.5); c = n.ramp(n.add(n.mul(f, 0.7), n.mul(g, 0.3)), [(0.3, (0.010, 0.006, 0.005)), (0.55, (0.055, 0.035, 0.030)), (0.8, (0.30, 0.25, 0.22))]); ash = n.mul(n.range(n.add(n.mul(g, 0.6), n.mul(f, 0.5)), 0.56, 0.68), n.range(d, 0.35, 0.8)); c = n.mix(c, lin("#b9aea4"), n.mul(ash, 0.75))
    heat = n.add(n.mul(n.inv(d), 1.05), n.add(n.mul(n.sub(hot, 0.5), 1.0), n.mul(n.sub(f, 0.5), 0.55))); e = n.ramp(heat, [(0.22, (0, 0, 0)), (0.42, (0.35, 0.022, 0.0)), (0.62, (1.0, 0.15, 0.006)), (0.85, (1.0, 0.42, 0.04)), (1.0, (1.0, 0.80, 0.30))]); e = n.mix(e, (0, 0, 0), n.mul(ash, 0.85))
    k.sculpt(lambda p: super_ball(p, 0.470, 5.0), lambda p: (lambda q: 0.050 * smoothstep(0, 0.09, q[0]) - 0.034 + 0.030 * (q[1] - 0.5))(cr(p)) + 0.022 * (fbm(p, 12, 3, 4) - 0.5), n.done(c, 0, 0.85, e, n.bump(n.add(f, n.mul(g, 0.7)), 0.8, 0.010)), lambda v: dict(d=smoothstep(0, 0.085, cr(v)[0]), num=cr(v)[1]), tris=1300)

@block("Ash", size=768, glow=(0.7, 0.7))
def ash(k):
    """A soft heap of pale ash holding its cube shape, burnt scraps and a last few sparks in it."""
    n = M("Ash"); f = n.fbm(6, 5, 0.65); g = n.fbm(44, 4, 0.8); v = n.voronoi(n.p, 21); fl = n.range(v, 0.12, 0.40, 1, 0); c = n.ramp(n.add(n.mul(f, 0.55), n.add(n.mul(g, 0.35), n.mul(fl, 0.12))), [(0.30, lin("#5e5a58")), (0.50, lin("#9c9793")), (0.72, lin("#cfcac4")), (0.9, lin("#efebe6"))]); bits = n.range(n.voronoi(n.vadd(n.p, (3.1, 1.7, 0.4)), 15), 0.05, 0.10, 1, 0); c = n.mix(c, lin("#241f1d"), bits); sp = n.range(n.voronoi(n.vadd(n.p, (7.3, 2.2, 5.0)), 6.5), 0.030, 0.062, 1, 0)
    k.sculpt(lambda p: super_ball(p, 0.472, 5.5), lambda p: 0.060 * (fbm(p, 5, 4, 3) - 0.5) + 0.020 * (vnoise(p, 28, 4) - 0.5) + 0.012 * (vnoise(p, 60, 5) - 0.5), n.done(c, 0, 0.97, n.mix((0, 0, 0), (1.0, 0.26, 0.03), sp), n.bump(n.add(n.mul(g, 0.9), n.mul(fl, 0.5)), 1.0, 0.010)), tris=850)
    fk, fw = smooth(lin("#2a2523"), 0.85, 0.3), smooth(lin("#dcd7d1"), 0.95, 0.12)
    for i, (p, d) in enumerate(k.spots(22, 0.10, (1, 1, 1, 1, 2.5, 0), 0.468, 5)): s = k.rng.uniform(0.05, 0.11); k.box(p, (s, s * k.rng.uniform(0.5, 0.9), 0.012), fk if i % 3 == 0 else fw, 0.004, turn=(90 * abs(d[1]) + k.rng.uniform(-25, 25), 90 * abs(d[0]) + k.rng.uniform(-25, 25), k.rng.uniform(0, 180)))

@block("Wildfire", glow=(1.1, 2.0), husk=0.0)
def wildfire(k):
    """An angry fire: a charred block split by white-hot cracks, tall ragged flames licking out of it."""
    S = np.array([(0.24, -0.22, 0.15), (-0.24, -0.15, 0.2), (0.05, 0.27, 0.15), (0.0, 0.0, -0.3)]); cr = lambda p: crack_cells(p + 0.05 * (np.stack([vnoise(p, 6, s) for s in (1, 2, 3)], -1) - 0.5), 3.7, 31); n = M("Char"); d, cut = n.attr("d"), n.attr("cut"); f = n.fbm(11, 5, 0.7); hot = n.fbm(2.8, 3); c = n.ramp(f, [(0.3, (0.004, 0.003, 0.003)), (0.6, (0.030, 0.020, 0.018)), (0.85, (0.13, 0.09, 0.08))]); heat = n.max(cut, n.add(n.mul(n.inv(d), 1.15), n.mul(n.sub(hot, 0.5), 0.7))); e = n.ramp(heat, [(0.35, (0, 0, 0)), (0.52, (0.55, 0.02, 0.0)), (0.72, (1.0, 0.13, 0.005)), (0.92, (1.0, 0.45, 0.04)), (1.0, (1.0, 0.88, 0.45))])
    k.sculpt(lambda p: sd_box(p, (0.455, 0.455, 0.43), 0.06, (0, 0, -0.05)), lambda p: 0.045 * smoothstep(0, 0.07, cr(p)[0]) - 0.03 + 0.030 * (fbm(p, 10, 3, 4) - 0.5), n.done(c, 0, 0.75, e, n.bump(f, 0.8, 0.012)), lambda v: dict(d=smoothstep(0, 0.075, cr(v)[0])), tris=1100, seeds=S, parts=k.burst(S, 0.055, 9), warp=0.05)
    F = M("Flame"); t = F.x; a = F.y; fl = F.noise(F.vec(F.mul(t, 2.2), F.mul(a, 1.2), F.mul(F.id, 20)), 2.6, 3); h = F.sub(F.sub(F.add(0.98, F.mul(F.sub(fl, 0.5), 0.6)), F.mul(t, 0.80)), F.mul(F.abs(a), 0.22)); e2 = F.ramp(h, [(0.05, (0.42, 0.010, 0.0)), (0.35, (1.0, 0.09, 0.003)), (0.60, (1.0, 0.30, 0.015)), (0.85, (1.0, 0.72, 0.18))]); fm = F.done(F.mix(e2, (0, 0, 0), 0.6), 0, 0.8, e2)
    for i in range(30):
        an = i * 2.4; r = 0.10 + 0.31 * (i / 30) ** 0.6; x, y = np.clip(r * 1.18 * math.cos(an), -0.38, 0.38), np.clip(r * 1.18 * math.sin(an), -0.38, 0.38); L = k.rng.uniform(0.16, 0.30); k.leaf((x, y, 0.33), math.degrees(an) + k.rng.uniform(-50, 50), k.rng.uniform(58, 86), L, fm, width=lambda t: 0.27 * (1 - t) ** 0.8 * (0.55 + 0.9 * math.sin(math.pi * min(1, t * 1.5 + 0.15))), bend=k.rng.uniform(-0.35, 0.2), fold=0.25, wave=0.06, n=5, half=1, thick=0.05)
    for i in range(18): s = i % 4; dr = [V(1, 0, 0), V(-1, 0, 0), V(0, 1, 0), V(0, -1, 0)][s]; u = k.rng.uniform(-0.36, 0.36); p = dr * 0.445 + (V(0, u, 0) if s < 2 else V(u, 0, 0)) + V(0, 0, k.rng.uniform(-0.42, 0.10)); k.leaf(p, math.degrees(math.atan2(dr[1], dr[0])) + k.rng.uniform(-25, 25), 78, k.rng.uniform(0.20, 0.34), fm, width=lambda t: 0.27 * (1 - t) ** 0.8 * (0.55 + 0.9 * math.sin(math.pi * min(1, t * 1.5 + 0.15))), bend=0.12, fold=0.15, wave=0.05, n=5, half=1, thick=0.05)
