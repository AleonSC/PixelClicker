"""The basic pixels and the special blocks (Glass, Vacuum, Ghost, Obsidian, Luminescent, Singularity, Solar, Electric, Mirror, Water, Fire, Nuclear)."""
from kit import *

# ---------------------------------------------------------------- the six basic pixels: clean cubes, cheap to draw (hundreds of them lie on the floor)

@block("White", size=512, flat=True)
def white(k):
    n = M("Porcelain"); f = n.frame(0.085, 0.013); sp = n.range(n.fbm(38, 2), 0.63, 0.70); cloud = n.fbm(3.2, 5, 0.6, distort=0.6); vein = n.range(n.abs(n.sub(n.fbm(2.6, 5, 0.62, distort=1.2), 0.5)), 0.0, 0.028, 1, 0)
    c = n.mix((0.86, 0.87, 0.90), (0.97, 0.97, 0.97), n.range(cloud, 0.35, 0.6)); c = n.mix(c, (0.66, 0.68, 0.73), n.mul(vein, 0.42)); c = n.mix(c, (0.60, 0.62, 0.67), n.mul(sp, 0.35)); c = n.mix(c, (0.50, 0.52, 0.58), n.mul(f, 0.75))
    k.box((0, 0, 0), (1, 1, 1), n.done(c, 0.0, n.add(0.20, n.mul(sp, 0.25)), normal=n.bump(n.mul(f, -1.0), 0.8, 0.012)), 0.05, low_seg=2)

@block("Gray", size=512, flat=True)
def gray(k):
    n = M("Steel"); f = n.frame(0.105, 0.012); top = n.range(n.abs(n.z), 0.47, 0.48)
    br = n.mix(n.fbm(1.0, 4, 0.7, (4, 90, 90)), n.fbm(1.0, 4, 0.7, (3, 90, 90)), top); blot = n.fbm(4, 4)
    # a rivet in every corner of every side
    a, b, c_ = n.abs(n.x), n.abs(n.y), n.abs(n.z); hi = n.max(a, n.max(b, c_)); lo = n.min(a, n.min(b, c_)); mid = n.sub(n.add(a, n.add(b, c_)), n.add(hi, lo)); r = n.math("SQRT", n.add(n.math("POWER", n.sub(mid, 0.33), 2.0), n.math("POWER", n.sub(lo, 0.33), 2.0)))
    rivet, ring = n.range(r, 0.026, 0.034, 1, 0), n.mul(n.range(r, 0.030, 0.036), n.range(r, 0.042, 0.052, 1, 0))
    c = n.mix((0.16, 0.165, 0.18), (0.44, 0.45, 0.47), n.range(n.add(n.mul(br, 0.8), n.mul(blot, 0.3)), 0.3, 0.78)); c = n.mix(c, (0.62, 0.63, 0.66), n.mul(rivet, 0.7)); c = n.mix(c, (0.05, 0.05, 0.06), n.mul(n.max(f, ring), 0.85))
    k.box((0, 0, 0), (1, 1, 1), n.done(c, 0.5, n.add(0.26, n.mul(br, 0.2)), normal=n.bump(n.add(n.add(n.mul(br, 0.12), n.mul(rivet, 0.9)), n.mul(n.max(f, ring), -0.9)), 0.8, 0.012)), 0.045, low_seg=2)

@block("Black", size=512, flat=True)
def black(k):
    n = M("Lacquer"); f = n.frame(0.10, 0.011); weave = n.sin(n.mul(n.add(n.add(n.x, n.y), n.z), 150)); weave2 = n.sin(n.mul(n.sub(n.sub(n.x, n.y), n.z), 150)); w = n.range(n.mul(weave, weave2), -0.2, 0.2)
    inside = n.inv(n.edge(0.11)); d = n.add(n.add(n.x, n.mul(n.y, 0.7)), n.z); sheen = n.mul(n.range(d, -0.55, -0.05), n.range(d, 0.0, 0.5, 1, 0))
    c = n.mix((0.010, 0.010, 0.013), (0.034, 0.034, 0.042), n.mul(w, inside)); c = n.mix(c, (0.075, 0.078, 0.10), n.mul(sheen, 0.45)); c = n.mix(c, (0.13, 0.13, 0.16), n.mul(f, 0.65))
    k.box((0, 0, 0), (1, 1, 1), n.done(c, 0.2, n.mix(0.10, 0.22, n.mul(w, inside)), normal=n.bump(n.add(n.mul(f, -1), n.mul(n.mul(w, inside), 0.12)), 0.7, 0.010)), 0.05, low_seg=2)

def mosaic(k, dark, mid, light):
    """Enamel cube made of little raised squares: pixels on a pixel."""
    n = M("Mosaic"); g, r = n.tiles(6, 0.075); gl = n.range(n.fbm(3, 3), 0.3, 0.7); c = n.ramp(r, [(0.0, dark), (0.45, mid), (0.85, light), (1.0, blend(light, (1, 1, 1), 0.22))]); c = n.tint(c, gl, 0.88, 1.1); c = n.mix(shade(dark, 0.22), c, g)
    k.box((0, 0, 0), (1, 1, 1), n.done(c, 0.0, n.mix(0.7, n.add(0.10, n.mul(r, 0.16)), g), normal=n.bump(n.add(n.mul(g, 0.75), n.mul(r, 0.4)), 0.9, 0.014)), 0.04, low_seg=2)

@block("Red", size=512, flat=True)
def red(k): mosaic(k, lin("#8f0d12"), lin("#d3171c"), lin("#f0463f"))
@block("Green", size=512, flat=True)
def green(k): mosaic(k, lin("#0f6e22"), lin("#1fae35"), lin("#57d95a"))
@block("Blue", size=512, flat=True)
def blue(k): mosaic(k, lin("#12309a"), lin("#1f55dc"), lin("#4f8dff"))

# ---------------------------------------------------------------- special blocks

@block("Glass", size=512, see=True, flat=True)
def glass_block(k):
    g = glass((0.62, 0.86, 0.95), 0.13, 0.62, 0.03, w=0.06, streaks=0.55, rim=(0.88, 0.98, 1.0)); k.box((0, 0, 0), (1, 1, 1), g, 0.06, low_seg=2, shell=True)
    n = M("Inner"); k.box((0, 0, 0), (0.80, 0.80, 0.80), glass((0.75, 0.93, 1.0), 0.05, 0.42, 0.05, half=0.40, w=0.035, streaks=0.0), 0.05, shell=True)

@block("Obsidian", husk=0.35)
def obsidian(k):
    S = k.rng.uniform(-0.36, 0.36, (7, 3)); S[0] = (0.24, -0.22, 0.30); S[1] = (-0.27, 0.05, 0.28); S[2] = (0.15, 0.30, 0.25)
    F = np.array([v / np.linalg.norm(v) for v in k.rng.normal(size=(38, 3))]); H = 0.545 + k.rng.uniform(-0.03, 0.05, 38)
    def base(p): return np.maximum(sd_box(p, 0.5, 0.02), (p @ F.T.astype(np.float32) - H * 1.12).max(-1))
    def scoops(p):      # shell-shaped breaks with fine ripples running round them
        out = np.zeros(len(p)); r = np.random.default_rng(9)
        for i in range(16):
            c = r.uniform(-0.5, 0.5, 3); a = r.integers(3); c[a] = r.choice([-1, 1]) * r.uniform(0.60, 0.70); R = r.uniform(0.16, 0.30); d = length(p - V(*c)); out = np.maximum(out, np.maximum(0, R - d) * 0.55 + 0.0025 * np.sin(d * 150) * (d < R))
        return -out
    n = M("Obsidian"); cut = n.attr("cut"); fl = n.fbm(2.2, 3, 0.5, (1, 1, 3.0), 0.8); band = n.range(n.abs(n.sub(fl, 0.5)), 0.0, 0.035, 1, 0); snow = n.mul(n.range(n.voronoi(n.p, 15), 0.10, 0.24, 1, 0), n.range(n.fbm(7, 2), 0.56, 0.62))
    c = n.ramp(fl, [(0.25, (0.004, 0.003, 0.008)), (0.60, (0.011, 0.008, 0.020)), (0.85, (0.050, 0.024, 0.090))]); c = n.mix(c, (0.16, 0.10, 0.27), n.mul(band, 0.10)); c = n.mix(c, (0.44, 0.43, 0.48), n.mul(snow, 0.30)); c = n.mix(c, (0.13, 0.055, 0.23), n.mul(cut, 0.6))
    mat = n.done(c, 0.0, n.add(0.05, n.mul(snow, 0.35)), n.mix((0, 0, 0), (0.30, 0.09, 0.60), n.mul(cut, n.range(fl, 0.35, 0.65))), n.bump(n.sin(n.mul(fl, 70)), 0.10, 0.004))
    k.sculpt(base, scoops, mat, tris=2200, seeds=S, parts=k.burst(S, 0.050, 7), warp=0.02, gap=0.003, soft=0)

@block("Luminescent", size=512, glow=(1.0, 1.0), flat=True)
def luminescent(k):
    """A lantern cube: a pale frosted core glowing through a slim white frame, crystals of light in it."""
    n = M("Light"); e = n.edge(0.10); cr = n.voronoi(n.p, 5.5, "DISTANCE_TO_EDGE"); line = n.range(cr, 0.0, 0.05, 1, 0); num = n.voronoi(n.p, 5.5, out="Color"); t = n.xyz(num)[0]
    c = n.mix((0.10, 0.36, 0.38), (0.26, 0.42, 0.30), t); soft = n.range(cr, 0.0, 0.32, 1, 0.12); em = n.mix(n.mix((0.02, 0.36, 0.42), (0.20, 0.62, 0.34), t), (0.70, 1.0, 0.86), n.mul(n.max(line, n.mul(soft, 0.55)), 0.9)); fr = n.range(e, 0.05, 0.12)
    k.box((0, 0, 0), (1, 1, 1), n.done(n.mix(c, (0.34, 0.42, 0.45), fr), 0.0, n.mix(0.22, 0.35, fr), n.mix(em, (0.0, 0.03, 0.03), fr), n.bump(n.add(n.mul(line, -0.6), n.mul(fr, 1.0)), 0.7, 0.012)), 0.05, low_seg=2)

@block("Mirror", size=512, flat=True, ao=0.4)
def mirror(k):
    """Polished chrome: the sky, a bright horizon and dark ground are painted in (the game has no real reflections)."""
    n = M("Chrome"); a, b, c_ = n.abs(n.x), n.abs(n.y), n.abs(n.z); top = n.range(c_, 0.47, 0.48); h = n.mix(n.z, n.add(n.mul(n.y, 0.8), n.mul(n.x, 0.45)), top); h = n.add(n.add(h, 0.5), n.mul(n.sub(n.fbm(1.7, 2, 0.4, distort=0.5), 0.5), 0.35))
    c = n.ramp(h, [(0.0, (0.035, 0.040, 0.055)), (0.30, (0.10, 0.115, 0.15)), (0.46, (0.30, 0.33, 0.39)), (0.50, (0.98, 0.99, 1.0)), (0.56, (0.70, 0.80, 0.92)), (0.80, (0.24, 0.42, 0.70)), (1.0, (0.10, 0.22, 0.50))])
    fr = n.range(n.edge(0.075), 0.02, 0.09); ln = n.frame(0.085, 0.010); d = n.frac(n.mul(n.add(n.add(n.x, n.y), n.z), 1.6)); gl = n.add(n.mul(n.range(d, 0.2, 0.28), n.range(d, 0.42, 0.46, 1, 0)), n.mul(n.range(d, 0.52, 0.54), n.range(d, 0.58, 0.60, 1, 0)))
    c = n.mix(c, (1, 1, 1), n.mul(gl, 0.35)); c = n.mix(c, n.mix((0.45, 0.47, 0.52), (0.92, 0.94, 0.97), n.range(n.fbm(3, 2), 0.35, 0.65)), fr); c = n.mix(c, (0.03, 0.035, 0.05), ln)
    k.box((0, 0, 0), (1, 1, 1), n.done(c, 0.25, 0.06, normal=n.bump(n.mul(ln, -1), 0.8, 0.012)), 0.055, low_seg=2)

@block("Vacuum", size=512, see=True, glow=(0.5, 0.5))
def vacuum(k):
    """A lavender glass tank in a violet frame, with a round mouth in each of its four sides (the game blows its suction wind into all four)."""
    n = M("Tank"); hole = n.mul(n.range(n.abs(n.z), 0.30, 0.31, 1, 0), n.range(n.math("SQRT", n.add(n.math("POWER", n.min(n.abs(n.x), n.abs(n.y)), 2.0), n.mul(n.z, n.z))), 0.220, 0.225, 1, 0)); d = n.frac(n.mul(n.add(n.add(n.x, n.mul(n.y, 0.8)), n.z), 1.3)); s = n.mul(n.range(d, 0.1, 0.2), n.range(d, 0.32, 0.36, 1, 0))
    c = n.mix((0.40, 0.28, 0.90), (1, 1, 1), n.mul(s, 0.6)); k.box((0, 0, 0), (0.93, 0.93, 0.93), n.done(c, 0.0, 0.05, (0.05, 0.02, 0.14), alpha=n.mul(n.add(0.20, n.mul(s, 0.14)), n.inv(hole))), 0.03, shell=True)
    fr = metal(lin("#7a45e0"), 0.28, None, 0.35, 0.6); cap = metal(lin("#c9b6ff"), 0.2, None, 0.2, 0.7); t = 0.075; q = 0.5 - t / 2
    for a in range(3):
        for s1 in (-1, 1):
            for s2 in (-1, 1):
                at = [s1 * q, s2 * q]; at.insert(a, 0); size = [t, t]; size.insert(a, 1 - 2 * t); k.box(at, size, fr, 0.012)
    for x in (-1, 1):
        for y in (-1, 1):
            for z in (-1, 1): k.box((x * 0.453, y * 0.453, z * 0.453), (0.094,) * 3, cap, 0.02)
    deep = smooth(lin("#2a1460"), 0.5)
    for d in (V(0, -1, 0), V(1, 0, 0), V(0, 1, 0), V(-1, 0, 0)):
        k.turn([(0.210, 0.0), (0.218, 0.032), (0.252, 0.042), (0.282, 0.018), (0.282, -0.025), (0.210, -0.025), (0.210, 0.0)], d * 0.455, d, cap, seg=18); k.turn([(0.207, 0.0), (0.165, -0.085), (0.207, -0.085), (0.210, 0.0)], d * 0.455, d, deep, seg=14)

@block("Ghost", size=512, see=True, glow=(0.35, 0.35))
def ghost(k):
    """A soft see-through sheet: round head, wavy hem, two dark eyes looking up."""
    def base(p):
        a = np.arctan2(p[:, 1], p[:, 0]); low = smoothstep(0.05, -0.5, p[:, 2]); q = p.copy(); q[:, :2] = p[:, :2] / (1 + (0.05 * np.sin(a * 7 + 0.6) + 0.02) * low)[:, None]
        d = super_ball(q * V(1, 1, 0.9) - V(0, 0, -0.03), 0.455, 3.6); return smax(d, -0.44 + 0.055 * np.sin(a * 7 + 1.4) * smoothstep(0.20, 0.38, np.hypot(p[:, 0], p[:, 1])) - p[:, 2], 0.05)
    n = M("Ghost"); lo = n.range(n.z, 0.05, -0.45, 0, 1); f = n.fbm(3.2, 3, 0.5, distort=0.8); side = n.math("SQRT", n.add(n.mul(n.x, n.x), n.mul(n.y, n.y))); c = n.mix((0.60, 0.68, 0.80), (0.90, 0.95, 1.0), n.range(f, 0.35, 0.7))
    gel = n.done(c, 0.0, 0.12, (0.10, 0.13, 0.18), n.bump(f, 0.25, 0.02), n.add(n.add(0.40, n.mul(n.range(side, 0.0, 0.52), 0.18)), n.add(n.mul(lo, 0.14), n.mul(f, 0.10))))
    k.sculpt(base, None, gel, tris=1300, shell=True, soft=2); eye, shine_ = smooth((0.012, 0.014, 0.03), 0.12), smooth((0.9, 0.95, 1), 0.2, emit=(0.7, 0.8, 0.9))
    for s in (-1, 1): k.ball((s * 0.150, -0.402, 0.325), (0.080, 0.050, 0.122), eye, turn=(-40, 0, s * 8)); k.ball((s * 0.150 + 0.028, -0.402, 0.402), 0.024, shine_, seg=6)
    k.ball((0, -0.450, 0.135), (0.056, 0.034, 0.070), eye, turn=(-12, 0, 0))

@block("Singularity", size=512, see=True, glow=(0.9, 0.9))
def singularity(k):
    """A dark glass box: a black hole with its burning disc caught inside, held by neon edges."""
    k.box((0, 0, 0), (0.97, 0.97, 0.97), glass((0.05, 0.012, 0.11), 0.34, 0.7, 0.04, half=0.485, w=0.10, streaks=0.10, rim=(0.10, 0.02, 0.22)), 0.03, shell=True)
    neon = smooth((0.55, 0.22, 0.95), 0.3, emit=(0.42, 0.09, 1.0), vary=0.05); q = 0.485
    for a in range(3):
        for s1 in (-1, 1):
            for s2 in (-1, 1): at = [s1 * q, s2 * q]; at.insert(a, 0); size = [0.026, 0.026]; size.insert(a, 0.99); k.box(at, size, neon, 0.006)
    k.ball((0, 0, 0), 0.155, smooth((0.0, 0.0, 0.0), 0.9, 0), seg=18)
    n = M("Disc"); ang = n.math("ARCTAN2", n.y, n.x); r = n.math("SQRT", n.add(n.mul(n.x, n.x), n.mul(n.y, n.y))); sw = n.noise(n.vec(n.mul(n.sin(n.add(ang, n.mul(r, 9))), 1.6), n.mul(r, 26), n.math("COSINE", n.add(ang, n.mul(r, 9)))), 1.6, 5, 0.65); heat = n.mul(n.range(r, 0.17, 0.43, 1, 0), n.add(0.35, sw))
    e = n.ramp(heat, [(0.05, (0.05, 0.0, 0.12)), (0.30, (0.36, 0.05, 0.75)), (0.55, (0.95, 0.35, 0.75)), (0.85, (1.0, 0.86, 0.70))]); disc = n.done(n.mix(e, (0, 0, 0), 0.6), 0, 0.6, e)
    ob = k.turn([(0.172, 0.004), (0.30, 0.016), (0.42, 0.003), (0.42, -0.003), (0.30, -0.016), (0.172, -0.004)], (0, 0, 0), (0.30, -0.42, 1), disc, seg=30, local=True)
    k.turn([(0.158, 0.0), (0.172, 0.010), (0.182, 0.0), (0.172, -0.010), (0.158, 0.0)], (0, 0, 0), (-0.35, -0.9, 0.55), smooth((1, 0.8, 0.9), 0.4, emit=(1.0, 0.72, 0.85)), seg=26)

@block("Solar", glow=(1.1, 1.1), ao=0.2)
def solar(k):
    """A cube of sun: boiling cells, dark spots, loops of plasma."""
    base = lambda p: super_ball(p, 0.478, 7.0); spots = [V(0.22, -0.18, 0.47), V(-0.26, 0.20, 0.47), V(-0.2, -0.47, 0.1), V(0.47, 0.15, -0.1), V(0.1, 0.47, 0.2)]
    def spot(p): return np.max([smoothstep(0.105, 0.035, length(p - s) + (vnoise(p, 14, 4) - 0.5) * 0.05) for s in spots], 0)
    def rel(p): d, m = crack_cells(p + 0.03 * np.stack([vnoise(p, 7, s) for s in (1, 2, 3)], -1), 7.5, 3); return 0.016 * smoothstep(0.0, 0.05, d) - 0.022 * spot(p) + 0.02 * (fbm(p, 3, 3, 8) - 0.5)
    n = M("Sun"); sp = n.attr("spot"); cell = n.attr("cell"); f = n.fbm(9, 5, 0.65, distort=1.5); fine = n.fbm(34, 3, 0.7)
    h = n.sub(n.add(n.mul(cell, 0.42), n.add(n.mul(f, 0.52), n.mul(fine, 0.16))), n.mul(sp, 0.62)); e = n.ramp(h, [(0.02, (0.16, 0.012, 0.0)), (0.22, (0.75, 0.11, 0.004)), (0.42, (1.0, 0.33, 0.02)), (0.62, (1.0, 0.60, 0.10)), (0.90, (1.0, 0.92, 0.55))])
    k.sculpt(base, rel, n.done(n.mix(e, (0.10, 0.02, 0.0), 0.6), 0, 0.6, e, n.bump(h, 0.6, 0.012)), lambda v: dict(spot=spot(v), cell=smoothstep(0.0, 0.07, crack_cells(v + 0.03 * np.stack([vnoise(v, 7, s) for s in (1, 2, 3)], -1), 7.5, 3)[0])), tris=1500)
    loop = smooth((1.0, 0.5, 0.1), 0.6, emit=(1.0, 0.52, 0.10), vary=0.25)
    for (x, y), a, r in (((0.10, 0.22), 0.5, 0.12), ((-0.16, -0.22), 2.2, 0.10), ((0.30, 0.02), 1.4, 0.07)):
        k.tube([(x + math.cos(a) * r * math.cos(t), y + math.sin(a) * r * math.cos(t), 0.455 + r * 0.95 * math.sin(t) ** 0.8 if 0 < t < math.pi else 0.44) for t in np.linspace(0, math.pi, 9)], [0.022, 0.017, 0.013, 0.010, 0.009, 0.010, 0.013, 0.017, 0.022], loop, ring=5)

@block("Electric", size=512, see=True, glow=(1.0, 1.0))
def electric(k):
    """Dark blue glass with steel corners round a crackling core."""
    k.box((0, 0, 0), (0.94, 0.94, 0.94), glass((0.02, 0.10, 0.30), 0.26, 0.6, 0.05, half=0.47, w=0.09, streaks=0.25, rim=(0.05, 0.30, 0.65), emit=(0.0, 0.04, 0.12)), 0.04, shell=True)
    cap, dark = metal(lin("#8fa3bd"), 0.25, None, 0.4), metal(lin("#2d3850"), 0.4)
    for x in (-1, 1):
        for y in (-1, 1):
            for z in (-1, 1): k.box((x * 0.43, y * 0.43, z * 0.43), (0.145,) * 3, cap, 0.03); k.ball((x * 0.36, y * 0.36, z * 0.36), 0.03, dark, seg=6)
    core = smooth((0.5, 0.9, 1.0), 0.3, emit=(0.30, 0.80, 1.0), vary=0.2); k.ball((0, 0, 0), 0.115, core, seg=12); bolt = smooth((0.7, 0.95, 1.0), 0.3, emit=(0.42, 0.88, 1.0), vary=0.05)
    for x in (-1, 1):
        for y in (-1, 1):
            for z in (-1, 1):
                if (x * y * z) > 0 or z > 0:
                    e = V(x, y, z) * 0.35; pts = [V(0, 0, 0) + e * t + k.rng.uniform(-0.055, 0.055, 3) * (0 < t < 1) for t in np.linspace(0.2, 1, 7)]; k.tube(pts, [0.017, 0.013, 0.015, 0.010, 0.012, 0.008, 0.010], bolt, ring=4)

@block("Water", size=512, see=True, glow=(0.5, 0.5))
def water(k):
    """A cube of water: a rippling top, light dancing in it, bubbles going up."""
    def base(p): return sd_box(p, (0.485, 0.485, 0.475), 0.085)
    def rel(p):
        r = length(p[:, :2] - V(0.10, -0.06)); top = smoothstep(0.38, 0.46, p[:, 2]); return top * 0.020 * np.sin(r * 38) * np.exp(-r * 2.6) + 0.018 * (fbm(p, 3.2, 2, 4) - 0.5)
    n = M("Water"); bent = n.vadd(n.p, n.vscale(n.vec(n.noise(n.p, 5, 2), n.noise(n.vadd(n.p, (3, 1, 2)), 5, 2), n.noise(n.vadd(n.p, (7, 5, 1)), 5, 2)), 0.22)); ca = n.range(n.voronoi(bent, 4.6, "DISTANCE_TO_EDGE"), 0.0, 0.075, 1, 0); e = n.edge(0.12, 0.49)
    c = n.mix(n.mix((0.02, 0.15, 0.55), (0.06, 0.42, 0.86), n.range(n.z, -0.45, 0.45)), (0.62, 0.92, 1.0), n.max(n.mul(ca, 0.34), n.mul(e, 0.50)))
    k.sculpt(base, rel, n.done(c, 0.0, 0.03, n.mix((0.0, 0.05, 0.13), (0.05, 0.28, 0.40), ca), n.bump(ca, 0.2, 0.01), n.add(0.42, n.max(n.mul(ca, 0.20), n.mul(e, 0.26)))), tris=1300, shell=True, soft=1)
    b = smooth((0.75, 0.95, 1.0), 0.05, 0.05, emit=(0.18, 0.42, 0.52))
    for i in range(11): k.ball((*k.rng.uniform(-0.32, 0.32, 2), k.rng.uniform(-0.32, 0.30)), k.rng.uniform(0.014, 0.042), b, seg=7)

@block("Fire", glow=(1.15, 1.15), ao=0.15)
def fire(k):
    """A block of flame: tongues curling up round it, hottest at the heart."""
    def flow(p): a = np.arctan2(p[:, 1], p[:, 0]); q = np.stack([p[:, 0], p[:, 1], p[:, 2] * 0.34], -1); w = np.stack([fbm(q, 3.4, 3, 1), fbm(q, 3.4, 3, 2), fbm(q, 3.4, 3, 3) * 0.5], -1) - 0.5; return 1 - np.abs(2 * fbm(q + w * 0.5, 4.2, 3, 11) - 1)
    tips = [(k.rng.uniform(-0.36, 0.36), k.rng.uniform(-0.36, 0.36), k.rng.uniform(0.07, 0.15)) for _ in range(11)]
    def base(p):
        d = sd_box(p, (0.44, 0.44, 0.45), 0.13, (0, 0, -0.05))
        for x, y, h in tips: d = smin(d, sd_line(p, (x, y, 0.28), (x * 0.86 + 0.04, y * 0.86, 0.40 + h), 0.10, 0.012), 0.07)
        return d
    n = M("Flame"); fl = n.attr("flow"); f = n.fbm(6, 4, 0.6, (1, 1, 0.35), 1.2); up = n.range(n.z, -0.5, 0.5); h = n.sub(n.add(n.mul(fl, 0.80), n.mul(f, 0.40)), n.mul(up, 0.18))
    e = n.ramp(h, [(0.22, (0.20, 0.010, 0.0)), (0.42, (0.80, 0.075, 0.002)), (0.60, (1.0, 0.26, 0.012)), (0.78, (1.0, 0.56, 0.06)), (0.96, (1.0, 0.92, 0.45))])
    k.sculpt(base, lambda p: 0.075 * (flow(p) - 0.62), n.done(n.mix(e, (0.05, 0.006, 0), 0.6), 0, 0.7, e, n.bump(h, 0.5, 0.012)), lambda v: dict(flow=flow(v)), tris=2300, soft=1)

def trefoil(size=256, fg=(20, 18, 10, 255), bg=None):
    """The radiation sign."""
    im = Image.new("RGBA", (size * 4,) * 2, bg or (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = size * 2; R = c * 0.94
    for a in (30, 150, 270): d.pieslice((c - R, c - R, c + R, c + R), a - 0, a + 60 - 0, fill=fg)
    hole = c * 0.28; d.ellipse((c - hole,) * 2 + (c + hole,) * 2, fill=bg or (0, 0, 0, 0)); r = c * 0.18; d.ellipse((c - r,) * 2 + (c + r,) * 2, fill=fg); return im.resize((size, size), Image.LANCZOS)

@block("Nuclear", glow=(1.1, 1.1))
def nuclear(k):
    """Glowing green goo in a steel cage with warning stripes and the radiation sign on its lid."""
    n = M("Goo"); f = n.fbm(4.5, 4, 0.6, distort=1.2); b = n.voronoi(n.p, 9); bub = n.range(b, 0.12, 0.30, 1, 0); h = n.add(n.mul(f, 0.75), n.mul(bub, 0.4)); e = n.ramp(h, [(0.25, (0.03, 0.25, 0.0)), (0.5, (0.16, 0.75, 0.02)), (0.8, (0.66, 1.0, 0.18))])
    k.box((0, 0, 0), (0.86, 0.86, 0.86), n.done(n.mix(e, (0, 0, 0), 0.5), 0, 0.15, e, n.bump(h, 0.6, 0.02)), 0.05)
    s = M("Stripes"); st = s.range(s.sin(s.mul(s.add(s.add(s.x, s.y), s.z), 34)), -0.12, 0.12); wear = s.range(s.fbm(14, 5, 0.7), 0.60, 0.70); c = s.mix((0.015, 0.014, 0.012), (0.90, 0.56, 0.02), st); c = s.mix(c, (0.20, 0.19, 0.18), s.mul(wear, 0.7)); stripes = s.done(c, 0.2, s.mix(0.38, 0.6, wear), normal=s.bump(s.mul(wear, -1), 0.4, 0.004))
    steel = metal(lin("#7d8591"), 0.35); q = 0.445
    for z in (-1, 1):
        for a in range(2):
            for s1 in (-1, 1): at = [0, 0, z * q]; size = [1.0, 1.0, 0.11]; at[a] = s1 * q; size[a] = 0.11; size[1 - a] = 1.0 if a == 0 else 0.78; k.box(at, size, stripes, 0.018)
    for x in (-1, 1):
        for y in (-1, 1): k.box((x * q, y * q, 0), (0.105, 0.105, 0.80), steel, 0.018)
    t = M("Lid"); img, al = t.decal(trefoil(256, (18, 14, 4, 255), (238, 178, 20, 255)), t.add(t.mul(t.x, 1.92), 0.5), t.add(t.mul(t.y, 1.92), 0.5)); gr = t.fbm(16, 5, 0.7); c = t.tint(t.mix((0.80, 0.46, 0.015), img, al), gr, 0.7, 1.12)
    k.turn([(0.0, 0.055), (0.262, 0.055), (0.285, 0.035), (0.285, -0.03), (0.0, -0.03)], (0, 0, 0.44), (0, 0, 1), t.done(c, 0.2, 0.4, normal=t.bump(gr, 0.2, 0.004)), seg=20, local=True)
    for a in range(4): an = math.radians(45 + a * 90); k.box((math.cos(an) * 0.36, math.sin(an) * 0.36, 0.452), (0.20, 0.055, 0.05), steel, 0.012, turn=(0, 0, 45 + a * 90))
