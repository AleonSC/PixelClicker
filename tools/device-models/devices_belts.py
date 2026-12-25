"""Machines that come in any size, made of FIT pieces (dkit.py): the Conveyor Belt and its shroud, Conveyor Elevator, Belt Jump, Belt Sorter, Conveyor Combiner.
Each piece is drawn on its own spot of a grid, in its part's own axes; the game puts it on every part of that name, at that part's size."""
from dkit import *

STEEL, DARK, YELLOW = lin("#aab2bf"), lin("#2b2f38"), lin("#f7bf2a")

def spots(k, step=1.4, row=5):
    """fit(name, size, tile, mat, at) -> (part number, the spot it is drawn round)."""
    n = [0]
    def fit(name, size, tile="", mat="tex", at=None, round_=False):
        c = V((n[0] % row) * step, (n[0] // row) * step, 0); n[0] += 1; return k.piece(name, at=at or name, mat=mat, fit=(tuple(c), size), tile=tile, round_=round_), c
    return fit

def striped(width=0.09, a=YELLOW, b=lin("#17171a"), rough=0.42, wear=0.4):
    return paint(a, rough, wear=wear, low=None, pattern=lambda n, c: hazard(n, c, n.add(n.x, n.add(n.y, n.z)), width, a, b))

@device("Conveyor", scale=1.0)
def conveyor(k):
    fit = spots(k); belt = smooth(lin("#25272c"), 0.68, 0.06, bump=0.12); hem = rubber(lin("#33363d"), 0.6); st = steel(STEEL, 0.26); dk = paint(DARK, 0.42, wear=0.5, low=None); bolt = steel(lin("#c9d0da"), 0.2); glow = lit(YELLOW, 0.75); cleat = rubber(lin("#17181b"), 0.55)
    p, c = fit("Belt", (0.675, 1.0, 0.08), "y"); k.box(c, (0.675, 1.0, 0.08), belt, 0, p)
    for s in (-1, 1): k.box(c + V(s * 0.322, 0, 0.041), (0.028, 1.0, 0.008), hem, 0, p); k.box(c + V(s * 0.306, 0, 0.0405), (0.004, 1.0, 0.004), glow, 0, p)
    p, c = fit("Rail", (0.065, 1.0, 0.17), "y", at="Rail L|Rail R"); k.box(c + V(0, 0, -0.012), (0.050, 1.0, 0.146), st, 0.004, p); k.box(c + V(0, 0, 0.068), (0.066, 1.0, 0.034), st, 0.013, p); k.box(c + V(0, 0, -0.066), (0.062, 1.0, 0.03), dk, 0.006, p)
    for y in (-0.25, 0.25): k.box(c + V(0, y, 0.0), (0.056, 0.30, 0.055), dk, 0.012, p)
    p, c = fit("Frame", (0.091, 1.0, 0.104), "y"); k.box(c + V(0, 0, 0.036), (0.091, 1.0, 0.032), dk, 0.006, p); k.box(c + V(0, 0, -0.040), (0.091, 1.0, 0.024), dk, 0.006, p); k.box(c, (0.05, 1.0, 0.09), dk, 0.0, p)
    for y in np.arange(4) * 0.25 - 0.375: k.box(c + V(0, y, 0), (0.084, 0.028, 0.076), dk, 0.006, p); [k.bolts([c + V(s * 0.026, y + 0.125, 0.0)], (s, 0, 0), bolt, 0.013, 0.008, p) for s in (-1, 1)]
    p, c = fit("Trim", (0.006, 1.0, 0.025), "y"); k.box(c, (0.010, 1.0, 0.022), glow, 0.0, p)
    p, c = fit("Roller", (0.096, 0.096, 0.3445), at="Roller A|Roller B"); k.turn([(0, -0.3445), (0.040, -0.3445), (0.047, -0.335), (0.047, 0.335), (0.040, 0.3445), (0, 0.3445)], c, (0, 0, 1), st, p, 20)
    for z in np.linspace(-0.30, 0.30, 13): k.ring(c + V(0, 0, z), (0, 0, 1), 0.0465, 0.0035, cleat, p, 20, 4)
    p, c = fit("Roller Cap", (0.136, 0.136, 0.01)); k.turn([(0, -0.016), (0.022, -0.016), (0.026, -0.011), (0.055, -0.010), (0.067, -0.005), (0.067, 0.005), (0.055, 0.010), (0.026, 0.011), (0.022, 0.016), (0, 0.016)], c, (0, 0, 1), dk, p, 22)
    for s in (-1, 1): k.turn([(0.017, 0), (0.017, 0.006), (0.012, 0.009), (0, 0.009)], c + V(0, 0, s * 0.015), (0, 0, s), bolt, p, 6, soft=False); [k.bolts([c + V(0.046 * math.cos(a), 0.046 * math.sin(a), s * 0.010)], (0, 0, s), bolt, 0.007, 0.004, p) for a in np.arange(5) * math.pi * 0.4]
    p, c = fit("Bolt", (0.035, 0.035, 0.0075)); k.turn([(0.017, -0.0075), (0.017, 0.0), (0.012, 0.006), (0, 0.0075)], c, (0, 0, 1), bolt, p, 6, soft=False)
    p, c = fit("Chevron Bar", (0.2835, 0.035, 0.006), mat="own", at="Bar"); k.box(c + V(0, 0, 0.001), (0.2835, 0.036, 0.011), smooth((1, 1, 1)), 0.004, p)
    p, c = fit("Cleat", (0.648, 0.015, 0.004), at="Seam"); k.box(c + V(0, 0, 0.001), (0.60, 0.016, 0.010), cleat, 0.004, p)
    p, c = fit("Post", (0.07, 0.07, 0.5), "z"); k.box(c, (0.058, 0.058, 0.5), st, 0.008, p); [k.box(c + V(sx * 0.026, sy * 0.026, 0), (0.016, 0.016, 0.5), st, 0.004, p) for sx in (-1, 1) for sy in (-1, 1)]
    for z in (-0.125, 0.125): [k.turn([(0.011, 0), (0.011, 0.002), (0, 0.002)], c + V(ax * 0.0285, ay * 0.0285, z), (ax, ay, 0), dk, p, 10) for ax, ay in ((1, 0), (-1, 0), (0, 1), (0, -1))]
    p, c = fit("Foot", (0.225, 0.225, 0.02)); k.box(c, (0.225, 0.225, 0.02), dk, 0.007, p); k.box(c + V(0, 0, 0.022), (0.105, 0.105, 0.035), dk, 0.010, p); k.bolts([c + V(sx * 0.082, sy * 0.082, 0.009) for sx in (-1, 1) for sy in (-1, 1)], (0, 0, 1), bolt, 0.014, 0.010, p)

@device("ConveyorShroud", scale=1.2, size=512)
def shroud(k):
    """The box a belt runs through into a machine (in the machine's colour)."""
    G = (0.86, 0.86, 0.86); fit = spots(k, 2.0); body = paint(G, 0.36, wear=0.4, under=(0.9, 0.9, 0.9), low=None); tr = paint((0.42, 0.42, 0.42), 0.36, wear=0.5, under=(0.8, 0.8, 0.8), low=None); bolt = steel((0.7, 0.7, 0.7), 0.25); black = smooth((0.012, 0.012, 0.014), 0.9, 0.0, bump=0)
    p, c = fit("Roof", (0.975, 0.575, 0.06), mat="tint", at="Shroud Roof"); k.box(c, (0.975, 0.575, 0.06), body, 0.012, p); [k.box(c + V(x, -0.05, 0.034), (0.035, 0.36, 0.014), body, 0.006, p) for x in (-0.28, -0.14, 0.0, 0.14, 0.28)]; k.bolts([c + V(sx * 0.42, sy * 0.21, 0.03) for sx in (-1, 1) for sy in (-1, 1)], (0, 0, 1), bolt, 0.015, 0.010, p)
    p, c = fit("Side", (0.06, 0.575, 0.685), mat="tint", at="Shroud Side"); k.box(c, (0.06, 0.575, 0.685), body, 0.012, p); [k.box(c + V(s * 0.03, -0.06, 0), (0.014, 0.30, 0.42), body, 0.007, p) for s in (-1, 1)]; [k.bolts([c + V(s * 0.03, y, z) for y in (-0.24, 0.13) for z in (-0.27, 0.27)], (s, 0, 0), bolt, 0.014, 0.010, p) for s in (-1, 1)]
    p, c = fit("Lip Top", (1.011, 0.12, 0.096), mat="tint", at="Shroud Lip Top"); k.box(c, (1.011, 0.12, 0.096), tr, 0.018, p); [k.bolts([c + V(x, s * 0.06, 0) for x in (-0.36, -0.12, 0.12, 0.36)], (0, s, 0), bolt, 0.013, 0.009, p) for s in (-1, 1)]
    p, c = fit("Lip Side", (0.096, 0.12, 0.721), mat="tint", at="Shroud Lip Side"); k.box(c, (0.096, 0.12, 0.721), tr, 0.018, p); [k.bolts([c + V(0, s * 0.06, z) for z in (-0.24, 0, 0.24)], (0, s, 0), bolt, 0.013, 0.009, p) for s in (-1, 1)]
    p, c = fit("Tunnel", (0.855, 0.06, 0.625), at="Shroud Tunnel"); k.box(c, (0.855, 0.06, 0.625), black, 0, p); p, c = fit("Floor", (0.855, 0.345, 0.02), at="Shroud Floor"); k.box(c, (0.855, 0.345, 0.02), black, 0, p)

@device("ConveyorJoint", scale=0.8, size=512, keep=("Slab",))
def joint(k):
    """The round corner between two belts (its slab is made in code: every corner has another shape)."""
    fit = spots(k, 1.0); belt = smooth(lin("#25272c"), 0.68, 0.06, bump=0.12); st = steel(STEEL, 0.26); dk = paint(DARK, 0.42, wear=0.5, low=None); bolt = steel(lin("#c9d0da"), 0.2); glow = lit(YELLOW, 0.75)
    p, c = fit("Table", (0.6615, 0.6615, 0.003), at="Turntable", round_=True); k.turn([(0.329, -0.003), (0.329, 0.003), (0.322, 0.006), (0.300, 0.006), (0.296, 0.003), (0, 0.003)], c, (0, 0, 1), belt, p, 40); k.ring(c + V(0, 0, 0.003), (0, 0, 1), 0.309, 0.004, glow, p, 40, 4, 0.6); [k.box(c + V(math.cos(a), math.sin(a), 0) * 0.245 + V(0, 0, 0.0035), (0.075, 0.010, 0.005), belt, 0.002, p, (0, 0, math.degrees(a))) for a in np.arange(16) * math.pi / 8]
    p, c = fit("Ring", (0.4185, 0.4185, 0.003), at="Turntable Ring", round_=True); k.turn([(0.209, -0.003), (0.209, 0.004), (0.203, 0.007), (0.168, 0.007), (0.163, 0.003), (0, 0.003)], c, (0, 0, 1), dk, p, 36); k.bolts([c + V(math.cos(a), math.sin(a), 0) * 0.186 + V(0, 0, 0.006) for a in np.arange(8) * math.pi / 4], (0, 0, 1), bolt, 0.011, 0.005, p)
    p, c = fit("Hub", (0.108, 0.108, 0.0075), at="Turntable Hub", round_=True); k.turn([(0.054, -0.0075), (0.054, 0.002), (0.047, 0.009), (0.024, 0.011), (0.021, 0.015), (0, 0.016)], c, (0, 0, 1), st, p, 24)
    p, c = fit("Rail", (0.065, 0.118, 0.17), "y", at="Corner Rail"); k.box(c + V(0, 0, -0.012), (0.050, 0.118, 0.146), st, 0.004, p); k.box(c + V(0, 0, 0.068), (0.066, 0.118, 0.034), st, 0.008, p); k.box(c + V(0, 0, -0.066), (0.062, 0.118, 0.03), dk, 0.006, p)

@device("ConveyorElevator", scale=1.3)
def elevator(k):
    fit = spots(k); st = steel(STEEL, 0.26); dk = paint(DARK, 0.42, wear=0.5, low=None); yel = paint(YELLOW, 0.36, wear=0.4, low=None); bolt = steel(lin("#c9d0da"), 0.2); haz = striped(0.10); rb = rubber(); glow = lit(lin("#ffcf4a"), 0.9); mesh = smooth(lin("#15171c"), 0.7, 0.08, bump=0.1)
    p, c = fit("Plate", (0.85, 0.85, 0.08), at="Base Plate|Top Plate"); k.box(c + V(0, 0, -0.012), (0.85, 0.85, 0.056), dk, 0.012, p)
    for s in (-1, 1): k.box(c + V(0, s * 0.375, 0.022), (0.85, 0.10, 0.034), haz, 0.010, p); k.box(c + V(s * 0.375, 0, 0.022), (0.10, 0.66, 0.034), haz, 0.010, p)
    k.box(c + V(0, 0, 0.017), (0.60, 0.60, 0.006), mesh, 0, p); [k.box(c + V(x, 0, 0.024), (0.014, 0.62, 0.014), st, 0.004, p) for x in np.linspace(-0.27, 0.27, 9)]; [k.box(c + V(0, y, 0.021), (0.62, 0.012, 0.010), st, 0.003, p) for y in (-0.2, 0, 0.2)]
    k.bolts([c + V(sx * 0.31, sy * 0.375, 0.038) for sx in (-1, 1) for sy in (-1, 1)], (0, 0, 1), bolt, 0.018, 0.012, p)
    p, c = fit("Post", (0.07, 0.07, 0.5), "z"); k.box(c, (0.052, 0.052, 0.5), dk, 0, p); [k.box(c + V(sx * 0.026, sy * 0.026, 0), (0.019, 0.019, 0.5), st, 0.004, p) for sx in (-1, 1) for sy in (-1, 1)]
    for z in (-0.1875, -0.0625, 0.0625, 0.1875): k.box(c + V(0, 0, z), (0.066, 0.066, 0.018), st, 0.004, p)
    for n, sz in (("Frame", (0.85, 0.03, 0.03)), ("Frame Side", (0.03, 0.85, 0.03))):
        p, c = fit(n, sz); long = V(1, 0, 0) if n == "Frame" else V(0, 1, 0); k.box(c, sz, st, 0.006, p); [k.box(c + long * s * 0.375, tuple(0.10 * long + V(0.044, 0.044, 0.09) * (1 - long)), dk, 0.010, p) for s in (-1, 1)]; k.box(c, tuple(0.16 * long + V(0.036, 0.036, 0.05) * (1 - long)), yel, 0.008, p)
    # the head frame with the hoist motor on it
    p, c = fit("Header", (0.85, 0.85, 0.04)); [(k.box(c + V(0, s * 0.385, 0), (0.85, 0.08, 0.05), st, 0.010, p), k.box(c + V(s * 0.385, 0, 0), (0.08, 0.70, 0.05), st, 0.010, p)) for s in (-1, 1)]
    k.box(c + V(0, 0, 0.0), (0.14, 0.72, 0.045), dk, 0.010, p); k.box(c + V(0, 0, 0.0), (0.72, 0.10, 0.04), dk, 0.010, p); k.box(c + V(0, 0, 0.045), (0.30, 0.30, 0.05), dk, 0.014, p)
    k.turn([(0, 0), (0.085, 0), (0.105, 0.012), (0.105, 0.24), (0.085, 0.26), (0.05, 0.265), (0.05, 0.285), (0, 0.285)], c + V(-0.13, 0, 0.165), (1, 0, 0), yel, p, 22); [k.ring(c + V(x, 0, 0.165), (1, 0, 0), 0.105, 0.008, yel, p, 22, 5) for x in (-0.085, -0.045, -0.005, 0.035, 0.075)]
    k.box(c + V(-0.01, 0, 0.085), (0.20, 0.16, 0.05), dk, 0.012, p); k.box(c + V(-0.02, -0.06, 0.265), (0.10, 0.09, 0.05), dk, 0.012, p); k.ball(c + V(-0.02, -0.06, 0.295), 0.02, glow, p, 10); k.turn([(0.075, 0), (0.082, 0.008), (0.066, 0.018), (0.066, 0.030), (0.082, 0.040), (0.075, 0.048), (0, 0.048)], c + V(0.155, 0, 0.165), (1, 0, 0), st, p, 22)
    k.bolts([c + V(sx * 0.385, sy * 0.385, 0.024) for sx in (-1, 1) for sy in (-1, 1)], (0, 0, 1), bolt, 0.022, 0.014, p)
    p, c = fit("Pad", (0.45, 0.45, 0.025)); k.box(c, (0.45, 0.45, 0.025), yel, 0.009, p); k.box(c + V(0, 0, 0.014), (0.36, 0.36, 0.010), rb, 0.004, p); [k.box(c + V(0, y, 0.021), (0.34, 0.014, 0.008), rb, 0.003, p) for y in np.linspace(-0.14, 0.14, 7)]; k.box(c + V(0, 0, -0.022), (0.30, 0.06, 0.03), st, 0.008, p); k.box(c + V(0, 0, -0.022), (0.06, 0.30, 0.03), st, 0.008, p)
    [k.box(c + V(sx * 0.215, sy * 0.215, 0.004), (0.05, 0.05, 0.034), dk, 0.010, p) for sx in (-1, 1) for sy in (-1, 1)]

@device("BeltJump", scale=1.1)
def belt_jump(k):
    fit = spots(k); st = steel(STEEL, 0.26); dk = paint(DARK, 0.42, wear=0.5, low=None); bolt = steel(lin("#c9d0da"), 0.2); haz = striped(0.10); rb = rubber(lin("#24262b"), 0.62); glow = lit(YELLOW, 0.8); blue = paint(lin("#2e7fb8"), 0.34, wear=0.45, low=None)
    p, c = fit("Plate", (0.675, 0.631, 0.05), at="Launch Plate|Landing Plate"); k.box(c, (0.675, 0.631, 0.05), rb, 0.006, p); [k.box(c + V(s * 0.315, 0, 0.026), (0.03, 0.625, 0.012), st, 0.005, p) for s in (-1, 1)]; [k.box(c + V(0, y, 0.026), (0.56, 0.010, 0.006), dk, 0.002, p) for y in np.linspace(-0.27, 0.27, 10)]
    p, c = fit("Rail", (0.06, 0.631, 0.15), at="Launch Rail|Landing Rail"); k.box(c + V(0, 0, -0.005), (0.046, 0.625, 0.13), blue, 0.010, p); k.box(c + V(0, 0, 0.063), (0.062, 0.631, 0.03), st, 0.012, p); k.box(c + V(0, 0, -0.064), (0.060, 0.631, 0.022), st, 0.008, p)
    for s in (-1, 1): k.box(c + V(s * 0.0235, 0, 0.0), (0.008, 0.50, 0.018), glow, 0.003, p); k.bolts([c + V(s * 0.023, y, -0.03) for y in (-0.22, 0, 0.22)], (s, 0, 0), bolt, 0.013, 0.008, p)
    p, c = fit("Lip", (0.675, 0.06, 0.03), at="Launch Lip|Landing Lip"); k.box(c, (0.675, 0.062, 0.030), haz, 0.010, p); k.box(c + V(0, 0, 0.0145), (0.64, 0.012, 0.006), glow, 0.002, p)
    p, c = fit("Skirt", (0.675, 0.04, 0.275), at="Launch Skirt|Landing Skirt"); k.box(c, (0.675, 0.03, 0.275), dk, 0.006, p)
    for s in (-1, 1): [k.box(c + V(x, s * 0.012, 0.0), (0.14, 0.018, 0.17), dk, 0.010, p) for x in (-0.2, 0, 0.2)]; k.bolts([c + V(x, s * 0.015, z) for x in (-0.30, 0.30) for z in (-0.1, 0.1)], (0, s, 0), bolt, 0.012, 0.008, p)
    p, c = fit("Stop", (0.805, 0.05, 0.06), at="Landing Stop"); k.box(c, (0.805, 0.045, 0.055), dk, 0.010, p); k.box(c + V(0, 0.022, 0), (0.70, 0.022, 0.046), rb, 0.010, p); k.box(c + V(0, -0.018, 0.0), (0.72, 0.022, 0.05), haz, 0.008, p)
    p, c = fit("Leg", (0.05, 0.05, 0.275)); k.box(c, (0.042, 0.042, 0.275), st, 0.008, p); k.box(c + V(0, 0, -0.128), (0.085, 0.085, 0.018), dk, 0.007, p); k.box(c + V(0, 0, 0.10), (0.056, 0.056, 0.05), dk, 0.010, p); k.bolts([c + V(s * 0.03, s * 0.03, -0.12) for s in (-1, 1)], (0, 0, 1), bolt, 0.009, 0.008, p)
    p, c = fit("Booster Bar", (0.2228, 0.04, 0.0075), mat="own", at="Bar"); k.box(c + V(0, 0, 0.002), (0.2228, 0.042, 0.014), smooth((1, 1, 1)), 0.005, p)

@device("BeltSorter", scale=1.1)
def belt_sorter(k):
    fit = spots(k); st = steel(STEEL, 0.26); dk = paint(lin("#2f3950"), 0.38, wear=0.5, low=None); teal = paint(lin("#2fc9be"), 0.3, wear=0.4, low=None); bolt = steel(lin("#c9d0da"), 0.2); haz = striped(0.085); rb = rubber(); glow = lit(lin("#46f0e2"), 0.85); black = smooth((0.012, 0.013, 0.016), 0.35, 0.0, bump=0)
    p, c = fit("Post", (0.09, 0.144, 0.75)); k.box(c, (0.07, 0.115, 0.75), st, 0.010, p); k.box(c + V(0, 0, -0.355), (0.12, 0.20, 0.04), dk, 0.010, p); k.box(c + V(0, 0, 0.27), (0.094, 0.15, 0.12), dk, 0.014, p); k.box(c + V(0, 0, -0.06), (0.080, 0.05, 0.44), dk, 0.010, p)
    for s in (-1, 1): k.box(c + V(s * 0.041, 0, -0.06), (0.006, 0.016, 0.36), glow, 0.002, p); k.bolts([c + V(0, s * 0.082, -0.337)], (0, 0, 1), bolt, 0.013, 0.010, p); k.bolts([c + V(s * 0.047, y, 0.27) for y in (-0.05, 0.05)], (s, 0, 0), bolt, 0.013, 0.009, p)
    p, c = fit("Beam", (0.975, 0.2, 0.12)); k.box(c, (0.975, 0.19, 0.115), dk, 0.016, p)
    for s in (-1, 1): k.box(c + V(0, s * 0.092, 0), (0.80, 0.018, 0.06), black, 0.006, p); k.box(c + V(0, s * 0.100, 0.0), (0.72, 0.008, 0.014), glow, 0.002, p); k.box(c + V(s * 0.47, 0, 0), (0.05, 0.206, 0.126), st, 0.010, p); k.bolts([c + V(s * 0.495, y, 0) for y in (-0.06, 0.06)], (s, 0, 0), bolt, 0.014, 0.010, p)
    p, c = fit("Strip", (0.925, 0.08, 0.015)); k.box(c, (0.90, 0.08, 0.014), haz, 0.004, p)
    p, c = fit("Paddle", (0.05, 0.25, 0.5)); k.box(c + V(0, 0, -0.09), (0.045, 0.25, 0.32), teal, 0.014, p); k.box(c + V(0, 0, 0.16), (0.036, 0.07, 0.20), st, 0.010, p); k.turn([(0, 0), (0.034, 0), (0.038, 0.006), (0.038, 0.064), (0.034, 0.07), (0, 0.07)], c + V(0, -0.035, 0.215), (0, 1, 0), dk, p, 16)
    for s in (-1, 1): k.box(c + V(s * 0.022, 0, -0.11), (0.012, 0.21, 0.23), rb, 0.005, p); [k.box(c + V(s * 0.029, 0, z), (0.006, 0.19, 0.016), rb, 0.002, p) for z in (-0.19, -0.15, -0.11, -0.07, -0.03)]; k.bolts([c + V(s * 0.022, y, 0.035) for y in (-0.09, 0.09)], (s, 0, 0), bolt, 0.012, 0.008, p)
    p, c = fit("Chute", (0.55, 0.45, 0.035)); k.box(c, (0.55, 0.45, 0.032), st, 0.008, p); [k.box(c + V(0, y, 0.018), (0.52, 0.012, 0.010), st, 0.004, p) for y in np.linspace(-0.15, 0.15, 5)]; k.box(c + V(0.262, 0, 0.010), (0.03, 0.45, 0.032), haz, 0.008, p)
    p, c = fit("Chute Wall", (0.55, 0.035, 0.15), at="Chute Wall F|Chute Wall B"); k.box(c, (0.55, 0.026, 0.14), dk, 0.008, p); k.box(c + V(0, 0, 0.065), (0.552, 0.038, 0.022), st, 0.008, p); [k.bolts([c + V(x, s * 0.013, -0.02) for x in (-0.2, 0, 0.2)], (0, s, 0), bolt, 0.012, 0.008, p) for s in (-1, 1)]
    p, c = fit("Tray", (0.4, 0.4, 0.035)); k.box(c, (0.4, 0.4, 0.034), dk, 0.010, p); k.box(c + V(0, 0, 0.018), (0.32, 0.32, 0.006), black, 0.0, p)
    p, c = fit("Tray Rim", (0.43, 0.43, 0.01)); [(k.box(c + V(0, s * 0.196, 0), (0.43, 0.038, 0.022), teal, 0.007, p), k.box(c + V(s * 0.196, 0, 0), (0.038, 0.36, 0.022), teal, 0.007, p)) for s in (-1, 1)]; k.ring(c, (0, 0, 1), 0.115, 0.006, glow, p, 32, 5); [k.box(c + V(sx * 0.196, sy * 0.196, 0.003), (0.05, 0.05, 0.028), st, 0.009, p) for sx in (-1, 1) for sy in (-1, 1)]

@device("ConveyorCombiner", scale=1.2)
def combiner(k):
    fit = spots(k); st = steel(STEEL, 0.26); body = paint(lin("#3f5a70"), 0.38, wear=0.45, low=None); dk = paint(DARK, 0.42, wear=0.5, low=None); bolt = steel(lin("#c9d0da"), 0.2); haz = striped(0.10); rb = rubber(lin("#1a1b1e"), 0.6); glow = lit(lin("#59ff8c"), 0.85)
    p, c = fit("Roof", (1.045, 0.8, 0.06)); k.box(c, (1.045, 0.8, 0.058), body, 0.014, p); [k.box(c + V(0, s * 0.29, 0.032), (0.86, 0.11, 0.016), body, 0.008, p) for s in (-1, 1)]; [k.box(c + V(x, s * 0.29, 0.041), (0.016, 0.085, 0.008), dk, 0.003, p) for x in np.linspace(-0.34, 0.34, 9) for s in (-1, 1)]; k.bolts([c + V(sx * 0.48, sy * 0.35, 0.029) for sx in (-1, 1) for sy in (-1, 1)], (0, 0, 1), bolt, 0.018, 0.012, p)
    p, c = fit("Roof Strip", (0.925, 0.24, 0.01)); k.box(c + V(0, 0, 0.002), (0.90, 0.22, 0.014), dk, 0.005, p); [k.box(c + V(0, s * 0.102, 0.008), (0.90, 0.026, 0.014), haz, 0.004, p) for s in (-1, 1)]
    for s in (-1, 1): k.arrow(c + V(s * 0.25, 0, 0.012), 0.24, 0.05, 0.09, 0.010, glow, (0, 0, 180 if s > 0 else 0), p, 0.003)
    k.box(c + V(0, 0, 0.012), (0.05, 0.13, 0.010), glow, 0.004, p)
    p, c = fit("Wall Top", (0.06, 0.8, 0.2)); k.box(c, (0.056, 0.8, 0.2), body, 0.010, p); [k.box(c + V(s * 0.028, 0, -0.085), (0.012, 0.62, 0.024), haz, 0.004, p) for s in (-1, 1)]
    p, c = fit("Wall Side", (0.06, 0.1, 0.45)); k.box(c, (0.056, 0.1, 0.45), body, 0.010, p); [k.box(c + V(s * 0.029, 0, 0.02), (0.010, 0.05, 0.30), dk, 0.004, p) for s in (-1, 1)]
    p, c = fit("Inlet Frame", (0.024, 0.66, 0.036)); k.box(c, (0.034, 0.66, 0.04), st, 0.010, p); k.bolts([c + V(s * 0.017, y, 0) for y in (-0.27, 0, 0.27) for s in (-1, 1)], (1, 0, 0), bolt, 0.011, 0.006, p); [k.box(c + V(0, s * 0.315, -0.20), (0.034, 0.04, 0.40), st, 0.010, p) for s in (-1, 1)]
    p, c = fit("Inlet Lip", (0.45, 0.6, 0.03)); k.box(c, (0.45, 0.6, 0.028), rb, 0.008, p); [k.box(c + V(x, 0, 0.015), (0.012, 0.54, 0.008), dk, 0.003, p) for x in np.linspace(-0.19, 0.19, 9)]; [k.box(c + V(0, s * 0.288, 0.012), (0.45, 0.026, 0.030), st, 0.008, p) for s in (-1, 1)]
    p, c = fit("Inlet Arrow", (0.01, 0.16, 0.035), mat="own"); k.box(c, (0.018, 0.16, 0.034), smooth((1, 1, 1)), 0.006, p)
    p, c = fit("End Frame", (1.045, 0.036, 0.048)); k.box(c, (1.05, 0.042, 0.054), st, 0.012, p); [k.box(c + V(0, s * 0.020, 0), (0.70, 0.010, 0.024), haz, 0.003, p) for s in (-1, 1)]
    p, c = fit("End Post", (0.072, 0.036, 0.65)); k.box(c, (0.074, 0.042, 0.65), st, 0.012, p); k.box(c + V(0, 0, -0.31), (0.11, 0.09, 0.03), dk, 0.010, p); [k.bolts([c + V(0, s * 0.021, z) for z in (-0.2, 0.05, 0.27)], (0, s, 0), bolt, 0.014, 0.008, p) for s in (-1, 1)]
