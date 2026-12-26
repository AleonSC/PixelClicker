"""Power: the Biomass Generators, the Power Bank and the Solar Panel."""
from dkit import *

def embers():
    """Glowing coals: dark lumps with fire between them."""
    n = M("Embers"); d = n.voronoi(n.vscale(n.p, (1, 1, 1)), 11 * n.SC, "DISTANCE_TO_EDGE"); f = n.fbm(5, 4); hot = n.mul(n.range(d, 0.16, 0.0), n.range(f, 0.25, 0.6)); c = n.mix((0.03, 0.022, 0.02), lin("#ff7a1c"), hot)
    e = n.ramp(hot, [(0.0, (0.02, 0.003, 0.0)), (0.45, (0.75, 0.10, 0.01)), (1.0, (1.0, 0.55, 0.12))]); return n.done(c, 0.0, 0.8, e, n.bump(d, 0.7, 0.02))

def generator(k, u, fw, low):
    """The round tank with a firebox on top. u = the machine's unit, fw = the firebox's width (it always fits a husk)."""
    green = lin("#567a3c"); body = paint(green, wear=0.6, low=low); st = steel(lin("#a4aab0")); dk = paint(lin("#26282a"), 0.5, wear=0.5); rb = rubber(); bolt = steel(lin("#8a939b"), 0.25); copper = steel(lin("#c77a45"), 0.28); brick = smooth(lin("#6e4a3a"), 0.85, 0.3, bump=0.5); wood = timber(lin("#a8713c"), lin("#5e3a1e"), 0, 0.7)
    k.box((0, 0, 0.13 * u), (2.6 * u, 2.6 * u, 0.22 * u), dk, 0.05 * u)
    for x in (-1, 1):
        for y in (-1, 1): k.turn([(0.17 * u, 0), (0.19 * u, 0.03 * u), (0.15 * u, 0.07 * u)], (x * 1.13 * u, y * 1.13 * u, 0), (0, 0, 1), rb, seg=12); k.bolts([(x * 1.12 * u, y * 1.12 * u, 0.235 * u)], (0, 0, 1), bolt, 0.075 * u, 0.045 * u)
    k.turn([(1.08 * u, 0), (1.08 * u, 0.08 * u), (1.0 * u, 0.13 * u), (0.99 * u, 0.62 * u), (0.99 * u, 1.24 * u), (0.99 * u, 1.80 * u), (0.90 * u, 1.93 * u), (0.60 * u, 2.0 * u)], (0, 0, 0.24 * u), (0, 0, 1), body, seg=24)
    for z in (0.86, 1.44): k.ring((0, 0, z * u), (0, 0, 1), 1.0 * u, 0.045 * u, st, seg=24, ring=6)
    k.piece("Band", at="Glow Band", mat="own", swap=True); k.turn([(0.98 * u, 0), (1.03 * u, 0.05 * u), (1.05 * u, 0.22 * u), (1.03 * u, 0.39 * u), (0.98 * u, 0.44 * u)], (0, 0, 0.93 * u), (0, 0, 1), smooth((1, 1, 1)), len(k.pieces) - 1, 24)
    # door with a grate and a dial on the front
    k.turn([(0.42 * u, 0), (0.42 * u, 0.06 * u), (0.36 * u, 0.09 * u), (0, 0.09 * u)], (0, -0.96 * u, 1.75 * u), (0, -1, 0), st, seg=18); k.turn([(0.31 * u, 0), (0.31 * u, 0.02 * u), (0, 0.02 * u)], (0, -1.05 * u, 1.75 * u), (0, -1, 0), smooth((0.8, 0.8, 0.76), 0.3), seg=18)
    k.box((0.07 * u, -1.075 * u, 1.80 * u), (0.22 * u, 0.012 * u, 0.028 * u), smooth(lin("#c22a1c"), 0.4), 0, turn=(0, -40, 0)); k.turn([(0.045 * u, 0), (0.03 * u, 0.02 * u), (0, 0.02 * u)], (0, -1.07 * u, 1.75 * u), (0, -1, 0), dk, seg=8)
    k.box((0, -1.0 * u, 0.56 * u), (0.80 * u, 0.12 * u, 0.42 * u), dk, 0.03 * u); [k.box((x * 0.13 * u, -1.065 * u, 0.56 * u), (0.05 * u, 0.03 * u, 0.30 * u), st, 0.01 * u) for x in range(-2, 3)]
    # a gas bottle on each side, piped into the tank
    for s in (-1, 1):
        x = s * 1.15 * u; blue = k.__dict__.setdefault("_blue", paint(lin("#4a93e8"), 0.3, wear=0.35, low=None)); k.turn([(0.19 * u, 0), (0.22 * u, 0.05 * u), (0.22 * u, 1.30 * u), (0.17 * u, 1.47 * u), (0.09 * u, 1.54 * u)], (x, 0, 0.42 * u), (0, 0, 1), blue, seg=14); k.turn([(0.10 * u, 0), (0.10 * u, 0.07 * u), (0.055 * u, 0.09 * u), (0.055 * u, 0.20 * u), (0, 0.20 * u)], (x, 0, 1.94 * u), (0, 0, 1), copper, seg=10)
        k.tube([(x, 0, 2.10 * u), (x * 1.0, 0, 2.20 * u), (x * 0.92, 0, 2.22 * u), (x * 0.72, 0, 2.12 * u)], 0.045 * u, copper, steps=9); k.turn([(0.27 * u, 0), (0.29 * u, 0.03 * u), (0.27 * u, 0.12 * u)], (x, 0, 0.26 * u), (0, 0, 1), rb, seg=14)
        for z in (0.75, 1.62): k.ring((x, 0, z * u), (0, 0, 1), 0.225 * u, 0.028 * u, st, seg=14, ring=5); k.box((s * 1.0 * u, 0, z * u), (0.12 * u, 0.10 * u, 0.07 * u), st, 0.015 * u)
        k.bolts([(s * math.sin(a) * 1.0 * u, -math.cos(a) * 1.0 * u, z * u) for a in (0.6, 0.95) for z in (0.68, 1.62)], (s * 0.7, -0.7, 0), bolt, 0.05 * u, 0.035 * u)
    # the firebox: brick-lined steel box with coals
    z0, z1, w = 2.24 * u, 3.0 * u, fw / 2; t = 0.12 * u
    k.box((0, 0, 2.30 * u), (fw + 0.10 * u, fw + 0.10 * u, 0.12 * u), dk, 0.03 * u)
    for s in (-1, 1):
        k.box((0, s * w, (z0 + z1) / 2 + 0.03 * u), (fw + t, t, 0.70 * u), st, 0.025 * u); k.box((s * w, 0, (z0 + z1) / 2 + 0.03 * u), (t, fw - t, 0.70 * u), st, 0.025 * u); k.box((0, s * (w - t * 0.7), 2.62 * u), (fw - t * 1.6, t * 0.7, 0.60 * u), brick, 0.01 * u); k.box((s * (w - t * 0.7), 0, 2.62 * u), (t * 0.7, fw - t * 1.6, 0.60 * u), brick, 0.01 * u)
        for e in (-1, 1): k.box((e * w, s * w, 2.66 * u), (0.2 * u, 0.2 * u, 0.80 * u), dk, 0.03 * u)
        k.bolts([(x * w * 0.55, s * (w + t / 2), 2.45 * u) for x in (-1, 0, 1)], (0, s, 0), bolt, 0.045 * u, 0.03 * u); k.bolts([(s * (w + t / 2), y * w * 0.55, 2.45 * u) for y in (-1, 0, 1)], (s, 0, 0), bolt, 0.045 * u, 0.03 * u)
    for x in (-1, 0, 1): k.box((x * fw * 0.3, -w, 3.05 * u), (fw * 0.22, 0.20 * u, 0.09 * u), wood, 0.02 * u)
    g = [(x, y) for x in np.linspace(-1, 1, 15) for y in np.linspace(-1, 1, 15)]; r = np.random.default_rng(3); s = fw / 2 - t
    v = [(x * s, y * s, 2.36 * u + 0.05 * u * r.random()) for x, y in g]; f = [(i * 15 + j, (i + 1) * 15 + j, (i + 1) * 15 + j + 1, i * 15 + j + 1) for i in range(14) for j in range(14)]; k.add(new_mesh("coals", v, f, embers()))
    # the chimney with its cap
    x, y = (0.55 * u, 0.75 * u); k.turn([(0.21 * u, 0), (0.21 * u, 0.06 * u), (0.16 * u, 0.10 * u), (0.16 * u, 0.82 * u), (0.20 * u, 0.86 * u), (0.20 * u, 0.98 * u), (0.12 * u, 0.98 * u), (0.12 * u, 0.80 * u), (0, 0.80 * u)], (x, y, 2.47 * u), (0, 0, 1), dk, seg=14); k.ring((x, y, 2.92 * u), (0, 0, 1), 0.165 * u, 0.02 * u, st, seg=14, ring=5)

@device("BiomassGenerator", scale=1.6)
def biomass(k): generator(k, 0.6, 0.9, 0.5)

@device("PocketBiomassGenerator", scale=1.0)
def pocket(k): generator(k, 0.35, 0.9, 0.3)

@device("PowerBank", scale=2.2, size=1024)
def power_bank(k):
    navy = lin("#33476a"); body = paint(navy, 0.32, wear=0.45); dk = paint(lin("#242a36"), 0.42, wear=0.5); st = steel(lin("#bac4d4"), 0.24); rb = rubber(); bolt = steel(lin("#8a939b"), 0.25); blue = lit(lin("#72d8ff"), 0.9)
    copper = steel(lin("#d08a50"), 0.25); red = paint(lin("#d62a20"), 0.3, wear=0.4, low=None); black = rubber(lin("#1b1b20"), 0.4); warn = paint(lin("#e8b21e"), wear=0.4, low=None)
    k.turn([(1.02, 0), (1.12, 0.01), (1.15, 0.05), (1.15, 0.13), (1.13, 0.145), (1.13, 0.205), (1.15, 0.22), (1.13, 0.25), (1.02, 0.27), (0, 0.27)], (0, 0, 0), (0, 0, 1), dk, seg=36)
    b = k.piece("Plinth Band", at="Plinth Band", mat="own", swap=True); k.turn([(1.12, 0), (1.158, 0.008), (1.158, 0.047), (1.12, 0.055)], (0, 0, 0.1475), (0, 0, 1), smooth((1, 1, 1)), b, 36)
    for i in range(12): a = i * math.pi / 6 + 0.26; k.bolts([(1.06 * math.cos(a), 1.06 * math.sin(a), 0.262)], (0, 0, 1), bolt, 0.035, 0.022)
    k.turn([(0.26, 0), (0.24, 0.05), (0.225, 0.08), (0.225, 1.52), (0.24, 1.55), (0.26, 1.6)], (0, 0, 0.25), (0, 0, 1), body, seg=16); [k.ring((0, 0, z), (0, 0, 1), 0.23, 0.022, copper, seg=16, ring=5) for z in np.linspace(0.55, 1.55, 9)]
    glass_ = pane(lin("#bfe9ff"), 0.10, 0.45, streaks=0.35, every=0.7); clear = k.piece("Glass", mat="see")
    for i, (x, y) in enumerate(((-0.525, 0.225), (0.525, 0.225), (0, -0.45))):
        for z, up in ((0.25, 1), (1.85, -1)): k.turn([(0.40, 0), (0.41, 0.02), (0.41, 0.09), (0.385, 0.115), (0.365, 0.15), (0.30, 0.15), (0.30, 0.10), (0, 0.10)], (x, y, z), (0, 0, up), st, seg=22); k.ring((x, y, z + up * 0.055), (0, 0, 1), 0.41, 0.014, rb, seg=22, ring=5)
        k.turn([(0.345, 0), (0.345, 0.65), (0.345, 1.30)], (x, y, 0.40), (0, 0, 1), glass_, clear, 24, shell=True)
        core = k.piece(f"Core {i}", at=f"Core {i}", mat="own", swap=True, home=((x, y, 0.4), (0.55, 0.55, 0.65))); k.turn([(0, 0), (0.22, 0), (0.265, 0.05), (0.265, 1.25), (0.22, 1.30), (0, 1.30)], (x, y, 0.4 - 0.65), (0, 0, 1), smooth((1, 1, 1)), core, 18)
        for a in range(4): q = math.radians(45 + 90 * a); k.tube([(x + 0.372 * math.cos(q), y + 0.372 * math.sin(q), 0.36), (x + 0.372 * math.cos(q), y + 0.372 * math.sin(q), 1.74)], 0.02, st)
        for z in (0.83, 1.27): k.ring((x, y, z), (0, 0, 1), 0.362, 0.014, st, seg=22, ring=5)
    k.turn([(0.95, 0), (1.02, 0.015), (1.035, 0.05), (1.035, 0.08), (1.0, 0.11), (0.66, 0.125), (0.66, 0.10), (0, 0.10)], (0, 0, 1.85), (0, 0, 1), body, seg=36); k.ring((0, 0, 1.91), (0, 0, 1), 1.035, 0.02, st, seg=36, ring=5)
    g = k.piece("Lid Glow", at="Lid Glow", mat="own", swap=True); k.turn([(0, 0), (0.60, 0), (0.62, 0.02), (0.60, 0.045), (0, 0.045)], (0, 0, 1.955), (0, 0, 1), smooth((1, 1, 1)), g, 30)
    for i in range(8): a = i * math.pi / 4 + math.pi / 8; k.box((0.39 * math.cos(a), 0.39 * math.sin(a), 2.012), (0.46, 0.035, 0.03), st, 0.008, turn=(0, 0, math.degrees(a)))
    k.ring((0, 0, 2.008), (0, 0, 1), 0.42, 0.018, st, seg=30, ring=6); k.ring((0, 0, 1.99), (0, 0, 1), 0.635, 0.03, st, seg=30, ring=6)
    for i in range(8): a = i * math.pi / 4 + 0.2; k.bolts([(0.86 * math.cos(a), 0.86 * math.sin(a), 1.965)], (0, 0, 1), bolt, 0.035, 0.02)
    for a in range(3): q = math.radians(30 + 120 * a); k.box((0.80 * math.cos(q), 0.80 * math.sin(q), 1.975), (0.22, 0.10, 0.025), warn, 0.008, turn=(0, 0, 30 + 120 * a))
    for s, m in ((-1, red), (1, black)):
        k.turn([(0.12, 0), (0.12, 0.04), (0.07, 0.07), (0.07, 0.28), (0.10, 0.30), (0.10, 0.33)], (s * 0.275, 0, 1.99), (0, 0, 1), st, seg=12); [k.ring((s * 0.275, 0, 2.10 + j * 0.055), (0, 0, 1), 0.075, 0.018, copper, seg=12, ring=5) for j in range(3)]
        k.turn([(0.09, 0), (0.115, 0.02), (0.115, 0.09), (0.08, 0.13), (0, 0.14)], (s * 0.275, 0, 2.31), (0, 0, 1), m, seg=12)
    t = k.piece("Terminal Glow", at="Terminal Glow", mat="own", swap=True); k.ball((0, 0, 2.225), 0.10, smooth((1, 1, 1)), t, 10); k.turn([(0.12, 0), (0.12, 0.03), (0.05, 0.06), (0.05, 0.15)], (0, 0, 1.99), (0, 0, 1), st, seg=12)

@device("SolarPanel", scale=1.4)
def solar(k):
    frame = steel(lin("#a2a9b8"), 0.25); dk = paint(lin("#23262f"), 0.5, wear=0.4); rb = rubber()
    def cells():
        n = M("Cell"); bus = n.max(n.range(n.abs(n.sub(n.abs(n.x), 0.09)), 0.0065, 0.004), 0.0); fine = n.mul(n.range(n.abs(n.sub(n.frac(n.mul(n.y, 38)), 0.5)), 0.44, 0.48), 0.35); f = n.voronoi(n.p, 9 * n.SC, "F1", out="Color"); shimmer = n.xyz(f)[0]
        c = n.mix(lin("#0d2272"), lin("#2450c4"), n.mul(shimmer, 0.7)); c = n.mix(c, lin("#c6d2ee"), n.max(bus, fine)); d = n.add(n.add(n.x, n.mul(n.y, 0.8)), n.mul(n.id, 0.03)); return n.done(c, 0.15, 0.16, n.mix((0, 0, 0), lin("#1c3fae"), 0.10))
    k.box((0, 0, 0.045), (1.7, 1.2, 0.07), dk, 0.02); cell = cells()
    for s in (-1, 1): k.box((0, s * 0.575, 0.088), (1.7, 0.05, 0.05), frame, 0.012); k.box((s * 0.825, 0, 0.088), (0.05, 1.10, 0.05), frame, 0.012); [k.box((s * 0.825, e * 0.575, 0.092), (0.085, 0.085, 0.058), rb, 0.014) for e in (-1, 1)]
    for i in range(4):
        for j in range(3): k.box((-0.581 + 0.3875 * i, -0.35 + 0.35 * j, 0.096), (0.366, 0.330, 0.018), cell, 0.012, local=True)
    k.turn([(0.075, 0), (0.075, 0.03), (0.035, 0.05), (0.035, 0.34), (0.055, 0.36), (0.055, 0.39)], (0.8, 0.55, 0.075), (0, 0, 1), frame, seg=12); k.ball((0.8, 0.55, 0.5), (0.062, 0.062, 0.07), smooth((1, 1, 1)), k.piece("Lamp", at="Lamp", mat="own", swap=True), 10)
