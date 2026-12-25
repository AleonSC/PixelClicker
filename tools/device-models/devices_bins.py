"""Containers that take husks in: Recycler, Sorting Hopper, Junction Box, Storage Crate, Quantum Organizer."""
from dkit import *

def port(k, at, size, frame, dark, out=(0, -1, 0), bolt=None):
    """A coupling hole: a dark opening in a bolted frame ('size' = the whole frame)."""
    o = V(*out); a = np.array(at, float); s = size / 2; w = size * 0.15; side = np.cross(o, V(0, 0, 1)); flat = lambda p, q, d: np.abs(side) * p + V(0, 0, q) + np.abs(o) * d
    for e in (-1, 1): k.box(a + V(0, 0, e * (s - w / 2)), flat(size, w, 0.03), frame, 0.008); k.box(a + side * e * (s - w / 2), flat(w, size - w * 2.02, 0.03), frame, 0.008)
    k.box(a - o * 0.008, flat(size - w, size - w, 0.012), dark, 0)
    if bolt: k.bolts([a + side * i * (s - w / 2) + V(0, 0, j * (s - w / 2)) + o * 0.013 for i in (-1, 1) for j in (-1, 1)], o, bolt, w * 0.28, 0.012)

@device("Recycler", scale=2.0, size=1280, keep=("Band Front", "Band Back", "Band Left", "Band Right"))
def recycler(k):
    green = lin("#2f8a49"); deep = lin("#1c4a2a"); body = paint(green, wear=0.6); inside = paint(deep, 0.5, wear=0.35, dirt=0.6, low=1.2); st = steel(lin("#a9b2ba")); dk = rubber(lin("#1d2226")); bolt = steel(lin("#8a939b"), 0.25); hole = smooth((0.002, 0.002, 0.002), 0.9)
    w, d, h, t = 2.5, 2.0, 1.8, 0.125
    k.box((0, 0, 0.075), (2.875, 2.375, 0.1), dk, 0.03)
    for x in (-1, 1):
        for y in (-1, 1): k.turn([(0.11, 0), (0.12, 0.02), (0.10, 0.05)], (x * 1.36, y * 1.11, -0.012), (0, 0, 1), st)
    k.box((0, 0, 0.138), (2.7, 2.2, 0.05), inside, 0.01)
    # walls: painted sheet with pressed ribs, a darker liner inside
    def wall(c, s, y): k.box(c, s, body, 0.02); inn = np.array(s, float); inn[1] = 0.08; k.box((c[0], c[1] - math.copysign(0.032, c[1]), c[2]), inn * [0.99, 1, 0.98], inside, 0.006)
    wall((0, -1.062, 0.9), (2.7, 0.125, 1.78), 0); [wall((x * 0.9, 1.062, 0.9), (0.95, 0.125, 1.78), 0) for x in (-1, 1)]; wall((0, 1.062, 0.235), (0.85, 0.125, 0.43), 0); wall((0, 1.062, 1.42), (0.85, 0.125, 0.74), 0)
    for x in (-1, 1):
        k.box((x * 1.312, 0, 0.9), (0.125, 2.06, 1.78), body, 0.02); k.box((x * 1.28, 0, 0.9), (0.08, 2.0, 1.75), inside, 0.006)
        for y in (-0.66, -0.33, 0, 0.33, 0.66): k.box((x * 1.378, y, 1.42), (0.03, 0.11, 0.52), body, 0.014)
        for y in (-0.6, 0.6): k.box((x * 1.378, y, 0.30), (0.03, 0.5, 0.26), body, 0.014)
    for x in (-1.0, 1.0): k.box((x, 1.13, 1.15), (0.36, 0.03, 0.9), body, 0.014)
    for i in range(5): k.box((0.62, -1.128, 1.02 + i * 0.12), (0.62, 0.03, 0.05), dk, 0.012, turn=(28, 0, 0))       # cooling slots
    k.box((0.62, -1.122, 1.26), (0.78, 0.02, 0.70), st, 0.008); k.box((0.62, -1.131, 1.26), (0.68, 0.012, 0.60), dk, 0.004)
    k.bolts([(0.62 + a * 0.35, -1.13, 1.26 + b * 0.31) for a in (-1, 1) for b in (-1, 1)], (0, -1, 0), bolt, 0.022, 0.014)
    # the frame: corner posts, rim, rails for the light band
    for x in (-1, 1):
        for y in (-1, 1):
            k.box((x * 1.312, y * 1.062, 0.98), (0.19, 0.19, 1.90), st, 0.03); k.box((x * 1.312, y * 1.062, 1.945), (0.215, 0.215, 0.06), st, 0.02); k.box((x * 1.312, y * 1.062, 0.17), (0.215, 0.215, 0.10), dk, 0.02)
            k.bolts([(x * 1.312, y * 1.16, z) for z in (0.36, 0.90, 1.62)], (0, y, 0), bolt, 0.032, 0.02); k.bolts([(x * 1.41, y * 1.062, z) for z in (0.36, 0.90, 1.62)], (x, 0, 0), bolt, 0.032, 0.02)
    for y in (-1, 1): k.box((0, y * 1.062, 1.812), (2.46, 0.17, 0.05), st, 0.018); k.box((0, y * 1.02, 1.845), (2.44, 0.05, 0.025), dk, 0.01)
    for x in (-1, 1): k.box((x * 1.312, 0, 1.812), (0.17, 1.96, 0.05), st, 0.018); k.box((x * 1.27, 0, 1.845), (0.05, 1.94, 0.025), dk, 0.01)
    for z in (0.545, 0.607):
        for y in (-1, 1): k.box((0, y * 1.133, z), (2.44, 0.04, 0.022), st, 0.006)
        for x in (-1, 1): k.box((x * 1.382, 0, z), (0.04, 1.94, 0.022), st, 0.006)
    for x in (-0.9, -0.3, 0.3, 0.9): port(k, (x, -1.135, 0.275), 0.4, st, hole, bolt=bolt)
    # the arrows, cut from glowing plate
    k.turn([(0.47, 0), (0.47, 0.015), (0.45, 0.022), (0, 0.022)], (-0.42, -1.12, 1.26), (0, -1, 0), dk, seg=28); k.ring((-0.42, -1.14, 1.26), (0, 1, 0), 0.46, 0.016, st, seg=28)
    k.recycle((-0.42, -1.14, 1.235), 0.215, lit(lin("#8dffb0"), 0.85), (90, 0, 0), 0.022)
    # the hatch at the back
    for z in (0.435, 1.065): k.box((0, 1.133, z), (0.95, 0.03, 0.05), st, 0.01)
    for x in (-1, 1): k.box((x * 0.45, 1.133, 0.75), (0.05, 0.03, 0.62), st, 0.01)
    k.bolts([(x * 0.45, 1.146, z) for x in (-1, 1) for z in (0.435, 1.065)], (0, 1, 0), bolt, 0.018, 0.012)
    door = paint(lin("#25713b"), wear=0.7); ha = k.piece("Hatch", at="Hatch Pivot")
    for i in range(4): k.box((0, 1.062, 0.975 - i * 0.15), (0.85, 0.075, 0.144), door, 0.02, ha); k.box((0, 1.102, 0.975 - i * 0.15), (0.8, 0.02, 0.05), st, 0.008, ha)
    k.tube([(-0.12, 1.10, 0.54), (-0.12, 1.16, 0.55), (0.12, 1.16, 0.55), (0.12, 1.10, 0.54)], 0.016, st, ha, ring=6)
    lid = k.piece("Lid", at="Lid Pivot", open=True)
    for i in range(6): y = 1.0 - (i + 0.5) / 6 * 2.0; k.box((0, y, 1.781), (2.5, 0.318, 0.045), door, 0.014, lid); k.box((0, y, 1.806), (2.3, 0.07, 0.016), st, 0.006, lid); k.box((0, y, 1.756), (2.3, 0.07, 0.016), st, 0.006, lid)
    # lamp and button: their shapes only, the code colours and moves them
    k.turn([(0.085, 0), (0.085, 0.02), (0.065, 0.03), (0.065, 0.045)], (-1.312, 1.062, 1.972), (0, 0, 1), dk)
    k.ball((-1.312, 1.062, 2.03), (0.055, 0.055, 0.05), smooth((1, 1, 1)), k.piece("Lamp", at="Lamp", mat="own", swap=True))
    k.turn([(0.17, 0), (0.18, 0.02), (0.18, 0.07), (0.145, 0.09), (0.145, 0.1)], (0.8, -1.062, 1.83), (0, 0, 1), dk, k.piece("Button Base", at="Button Base", swap=True))
    k.turn([(0.12, 0), (0.12, 0.08), (0.10, 0.105), (0, 0.11)], (0.8, -1.062, 1.90), (0, 0, 1), smooth((1, 1, 1)), k.piece("Button", at="Button", mat="own", swap=True))
    k.handles(1.406, 2.0, 0.99, 0.34, dk, st)

@device("SortingHopper", scale=2.4, size=1280, keep=("Stripe Front", "Stripe Back", "Stripe Left", "Stripe Right"))
def sorting_hopper(k):
    body = paint(lin("#565d6b"), wear=0.6); plate = steel(lin("#5b616b"), 0.4, dirt=0.5); st = steel(lin("#a9b2ba")); dk = rubber(lin("#1b1e21")); bolt = steel(lin("#8a939b"), 0.25); yellow = paint(lin("#e0a21c"), wear=0.8); hole = smooth((0.003, 0.003, 0.003), 0.9)
    k.box((0, 0, 2.15), (2.18, 2.18, 0.1), body, 0.02)
    for s in (-1, 1):
        k.box((0, s * 1.05, 2.5), (2.18, 0.1, 0.78), body, 0.018); k.box((s * 1.05, 0, 2.5), (0.1, 2.18, 0.78), body, 0.018)
        k.box((0, s * 1.05, 2.92), (2.26, 0.15, 0.045), st, 0.016); k.box((s * 1.05, 0, 2.92), (0.15, 2.0, 0.045), st, 0.016)
        for z in (2.445, 2.515): k.box((0, s * 1.103, z), (2.1, 0.02, 0.016), st, 0.005); k.box((s * 1.103, 0, z), (0.02, 2.1, 0.016), st, 0.005)
        for i in range(5):                                   # stiffening ribs
            x = -0.8 + i * 0.4; k.box((x, s * 1.105, 2.71), (0.08, 0.035, 0.30), body, 0.014); k.box((s * 1.105, x, 2.71), (0.035, 0.08, 0.30), body, 0.014)
            k.box((x, s * 1.105, 2.28), (0.08, 0.035, 0.24), body, 0.014)
            if abs(x) > 0.5: k.box((s * 1.105, x, 2.28), (0.035, 0.08, 0.24), body, 0.014)
        k.box((0, s * 0.675, 2.525), (2.0, 0.885, 0.06), plate, 0.012, turn=(s * 42.7, 0, 0)); k.box((s * 0.675, 0, 2.525), (0.885, 2.0, 0.06), plate, 0.012, turn=(0, -s * 42.7, 0))
        for e in (-1, 1): k.box((e * 1.07, s * 1.07, 2.5), (0.17, 0.17, 0.80), st, 0.025); k.bolts([(e * 1.07, s * 1.157, z) for z in (2.2, 2.8)], (0, s, 0), bolt, 0.03, 0.018); k.bolts([(e * 1.157, s * 1.07, z) for z in (2.2, 2.8)], (e, 0, 0), bolt, 0.03, 0.018)
    k.box((0, 0, 2.205), (0.7, 0.7, 0.012), hole, 0); [k.box((x * 0.36, y * 0.36, 2.225), (0.05 if x else 0.74, 0.05 if y else 0.74, 0.03), yellow, 0.01) for x, y in ((1, 0), (-1, 0), (0, 1), (0, -1))]
    k.box((0, 0, 1.92), (1.5, 1.5, 0.38), body, 0.05); k.box((0, 0, 1.525), (1.5, 1.5, 0.42), body, 0.03, turn=(180, 0, 0), taper=0.36); k.box((0, 0, 1.73), (1.56, 1.56, 0.05), st, 0.016)
    k.box((0, 0, 1.24), (0.45, 0.45, 0.24), dk, 0.03); k.box((0, 0, 1.33), (0.56, 0.56, 0.05), st, 0.016); k.box((0, 0, 1.128), (0.5, 0.5, 0.035), st, 0.012); k.box((0, 0, 1.107), (0.31, 0.31, 0.012), hole, 0)
    k.bolts([(x * 0.68, s * 0.752, 1.92 + z * 0.12) for x in (-1, 1) for s in (-1, 1) for z in (-1, 1)], (0, 1, 0), bolt, 0.03, 0.018); k.box((0.752, -0.3, 1.93), (0.02, 0.5, 0.24), yellow, 0.008); k.box((0.762, -0.3, 1.93), (0.012, 0.42, 0.16), dk, 0.004)
    for x in (-1, 1):
        for y in (-1, 1):
            k.box((x, y, 1.06), (0.12, 0.12, 2.08), st, 0.02); k.box((x, y, 0.045), (0.24, 0.24, 0.05), dk, 0.02); k.turn([(0.10, 0), (0.09, 0.03), (0.05, 0.045)], (x, y, 0.065), (0, 0, 1), st, seg=12); k.box((x, y, 2.05), (0.2, 0.2, 0.08), dk, 0.02)
        k.tube([(x, -1, 1.35), (x, 0, 2.05)], 0.035, st); k.tube([(x, 1, 1.35), (x, 0, 2.05)], 0.035, st); k.box((x, 0, 0.42), (0.06, 1.95, 0.06), st, 0.015)
    k.box((0, 1, 0.42), (1.95, 0.06, 0.06), st, 0.015)
    # feed pipe and side pipes: the code stretches and turns them, so each has its own piece
    rib = steel(lin("#a9b2ba"), 0.28, brushed=2)
    def pipe(name, at, d, length_, r): u = V(*d); k.turn([(r * 1.0, 0)] + [(r * q, length_ * z) for z, q in ((0.02, 1.18), (0.08, 1.18), (0.09, 1.0), (0.45, 1.0), (0.46, 1.09), (0.50, 1.09), (0.51, 1.0), (0.91, 1.0), (0.92, 1.18), (0.98, 1.18))] + [(r, length_)], np.array(at) - u * length_ / 2, d, rib, k.piece(name, at=name, swap=True), 16)
    def mouth(name, at): x, y, z = at; k.turn([(0.12, 0.40), (0.165, 0.39), (0.165, 0.24), (0.175, 0.23), (0.175, 0.20), (0.165, 0.19), (0.165, 0.0), (0.13, 0.0), (0.13, 0.05), (0, 0.05)][::-1], (x, y, z - 0.195), (0, 0, 1), rib, k.piece(name, at=name, swap=True), 16); 
    def own(name, at, d, r, length_, bulge): u = V(*d); k.turn([(r * 0.86, 0), (r, length_ * 0.12), (r * bulge, length_ * 0.5), (r, length_ * 0.88), (r * 0.86, length_)], np.array(at) - u * length_ / 2, d, smooth((1, 1, 1)), k.piece(name, at=name, mat="own", swap=True), 18)
    pipe("Feed Pipe", (0, -1.25, 2.025), (0, 1, 0), 1.10, 0.15); mouth("Feed Mouth", (0, -1.8, 1.89)); own("Feed Mouth Ring", (0, -1.8, 1.74), (0, 0, 1), 0.225, 0.10, 1.0); own("Feed Band", (0, -1.25, 2.025), (0, 1, 0), 0.188, 0.30, 1.0)
    for i, (x, y) in enumerate(((-1, 0), (1, 0), (0, 1))):
        n = "" if i == 0 else f"#{i + 1}"; pipe("Side Pipe" + n, (x * 1.175, y * 1.175, 2.025), (x, y, 0), 0.95, 0.15); mouth("Side Mouth" + n, (x * 1.65, y * 1.65, 1.89)); own("Side Mouth Ring" + n, (x * 1.65, y * 1.65, 1.74), (0, 0, 1), 0.225, 0.10, 1.0); own("Side Band" + n, (x * 1.175, y * 1.175, 2.025), (x, y, 0), 0.188, 0.30, 1.0)
    k.turn([(0.045, 0), (0.045, 0.04), (0.022, 0.06), (0.022, 0.98), (0.04, 0.99), (0.03, 1.03), (0, 1.04)], (-1.05, 1.05, 2.93), (0, 0, 1), st, seg=10)
    f = k.piece("Flag", at="Flag", mat="own", swap=True); n = 9; v = [(x / (n - 1) * 0.5, 0.028 * math.sin(x / (n - 1) * 6.0) + s * 0.006, z * 0.15 * (1 - 0.12 * x / (n - 1))) for s in (-1, 1) for z in (-1, 1) for x in range(n)]
    q = [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)]; q += [tuple(2 * n + j for j in a[::-1]) for a in q]; k.add(new_mesh("flag", np.array(v) + [-1.025, 1.05, 3.725], q, smooth((1, 1, 1))), f)
    k.handles(1.2, 1.21, 2.5, 0.35, dk, st)

@device("JunctionBox", scale=1.8, size=1024, keep=("Band Front", "Band Back", "Band Left", "Band Right"))
def junction_box(k):
    teal = lin("#3b6f86"); body = paint(teal, wear=0.55); lidm = paint(lin("#2b5263"), 0.42, wear=0.7); st = steel(lin("#a9b2ba")); dk = rubber(lin("#1b1f22")); bolt = steel(lin("#8a939b"), 0.25); hole = smooth((0.002, 0.002, 0.003), 0.9); cy = lit(lin("#4cf2f2"), 0.9)
    k.box((0, 0, 0.075), (2.375, 2.375, 0.1), dk, 0.03); k.box((0, 0, 0.66), (2.2, 2.2, 1.24), body, 0.03)
    for x in (-1, 1):
        for y in (-1, 1):
            k.turn([(0.11, 0), (0.12, 0.02), (0.10, 0.05)], (x * 1.11, y * 1.11, -0.012), (0, 0, 1), st); k.box((x * 1.062, y * 1.062, 0.70), (0.19, 0.19, 1.24), st, 0.03); k.box((x * 1.062, y * 1.062, 1.335), (0.215, 0.215, 0.055), st, 0.02); k.box((x * 1.062, y * 1.062, 0.16), (0.215, 0.215, 0.09), dk, 0.02)
            k.bolts([(x * 1.062, y * 1.16, z) for z in (0.36, 1.12)], (0, y, 0), bolt, 0.032, 0.02); k.bolts([(x * 1.16, y * 1.062, z) for z in (0.36, 1.12)], (x, 0, 0), bolt, 0.032, 0.02)
    # the top: four plates round a lit opening, arrows running in to it
    for s in (-1, 1): k.box((0, s * 0.769, 1.312), (2.16, 0.70, 0.05), lidm, 0.018); k.box((s * 0.769, 0, 1.312), (0.70, 0.80, 0.05), lidm, 0.018); k.box((0, s * 0.445, 1.337), (0.98, 0.09, 0.03), st, 0.01); k.box((s * 0.445, 0, 1.337), (0.09, 0.80, 0.03), st, 0.01)
    k.box((0, 0, 1.302), (0.80, 0.80, 0.01), hole, 0)
    for i in range(4):
        d = rot(0, 0, i * 90) @ V(1, 0, 0); k.arrow(d * 0.74 + V(0, 0, 1.335), 0.26, 0.06, 0.12, 0.014, cy, (0, 0, i * 90 + 180)); p = k.piece(f"Ring{i}", at="Opening Ring" + ("" if i == 0 else f"#{i + 1}"), mat="own", swap=True); e = ((0, -1), (0, 1), (-1, 0), (1, 0))[i]
        k.box((e[0] * 0.415, e[1] * 0.415, 1.352), (0.875 if e[1] else 0.03, 0.875 if e[0] else 0.03, 0.018), smooth((1, 1, 1)), 0.006, p)
    k.bolts([(x * 0.86, y * 0.52, 1.337) for x in (-1, 1) for y in (-1, 1)] + [(x * 0.52, y * 0.86, 1.337) for x in (-1, 1) for y in (-1, 1)], (0, 0, 1), bolt, 0.03, 0.016)
    for z in (0.775, 0.837):
        for s in (-1, 1): k.box((0, s * 1.118, z), (1.95, 0.05, 0.022), st, 0.006); k.box((s * 1.118, 0, z), (0.05, 1.95, 0.022), st, 0.006)
    # every side: two coupling holes and a pressed panel with a little light
    for i in range(4):
        d = rot(0, 0, i * 90); o = tuple(np.rint(d @ V(0, -1, 0)))
        for x in (-0.5, 0.5): port(k, d @ V(x, -1.115, 0.27), 0.46, st, hole, o, bolt)
        k.box(d @ V(0, -1.10, 1.06), np.abs(d @ V(1.2, 0.05, 0.28)), body, 0.02)
        for j in range(3): k.box(d @ V(-0.36 + j * 0.13, -1.13, 1.06), np.abs(d @ V(0.07, 0.02, 0.16)), dk, 0.008)
        k.box(d @ V(0.34, -1.13, 1.06), np.abs(d @ V(0.26, 0.02, 0.09)), cy, 0.008)
    k.handles(1.156, 1.40, 0.91, 0.30, dk, st)

@device("StorageCrate", scale=1.6, size=1024)
def storage_crate(k):
    a, b = lin("#c08a50"), lin("#6b4425"); long_, deep_ = timber(a, b, 0, 0.62), timber(a, b, 1, 0.62); pale = timber(lin("#e3c07c"), lin("#a27a40"), 0, 0.6); pale2 = timber(lin("#e3c07c"), lin("#a27a40"), 1, 0.6); floor = timber(lin("#7d5530"), lin("#432a17"), 0, 0.7); st = steel(lin("#8f969e")); dk = rubber(lin("#25272c")); bolt = steel(lin("#c9b26a"), 0.25)
    for i in range(5): k.box((0, -0.44 + i * 0.22, 0.035), (2.56, 0.212, 0.05), floor, 0.012)
    for s in (-1, 1):
        for z, h in ((0.085, 0.142), (0.232, 0.142)): k.box((0, s * 0.53, z), (2.60, 0.062, h), long_, 0.012); k.box((s * 1.28, 0, z), (0.062, 1.0, h), deep_, 0.012)
        k.box((0, s * 0.53, 0.312), (2.62, 0.084, 0.026), pale, 0.010); k.box((s * 1.28, 0, 0.312), (0.084, 0.98, 0.026), pale2, 0.010)
        for e in (-1, 1):                                    # iron corners
            k.box((e * 1.245, s * 0.565, 0.17), (0.16, 0.014, 0.30), st, 0.005); k.box((e * 1.315, s * 0.50, 0.17), (0.014, 0.144, 0.30), st, 0.005); k.box((e * 1.245, s * 0.495, 0.328), (0.16, 0.154, 0.012), st, 0.004)
            k.bolts([(e * 1.245, s * 0.572, z) for z in (0.08, 0.26)], (0, s, 0), bolt, 0.018, 0.012); k.bolts([(e * 1.322, s * 0.50, z) for z in (0.08, 0.26)], (e, 0, 0), bolt, 0.018, 0.012)
        for x in (-0.5, 0, 0.5): k.box((x, s * 0.567, 0.16), (0.07, 0.016, 0.28), st, 0.005); k.bolts([(x, s * 0.575, z) for z in (0.07, 0.25)], (0, s, 0), bolt, 0.016, 0.01)
    k.box((0, 0, 0.16), (2.5, 0.042, 0.23), pale, 0.010)
    for x in (-0.75, -0.25, 0.25, 0.75): k.box((x, 0, 0.155), (0.042, 1.0, 0.23), pale2, 0.010)
    k.handles(1.31, 1.0, 0.165, 0.34, dk, st)

def grid_field(color, cells=8.0, half=1.2):
    """The Quantum Organizer's pad: dark glass with glowing lines, brighter towards the middle and at some crossings."""
    n = M("Field"); f = lambda a: n.abs(n.sub(n.frac(n.mul(n.add(a, half), cells / (2 * half))), 0.5)); g = n.max(n.range(f(n.x), 0.455, 0.492), n.range(f(n.y), 0.455, 0.492)); c = n.max(n.range(n.abs(n.x), 0.03, 0.012), n.range(n.abs(n.y), 0.03, 0.012)); r = n.math("SQRT", n.add(n.mul(n.x, n.x), n.mul(n.y, n.y)))
    ring = n.max(n.range(n.abs(n.sub(r, 0.62)), 0.028, 0.010), n.range(n.abs(n.sub(r, 0.30)), 0.022, 0.008)); w = n.node("ShaderNodeTexWhiteNoise", noise_dimensions="2D"); cell = lambda a: n.math("FLOOR", n.mul(n.add(a, half), cells / (2 * half))); n.put(w.inputs[0], n.vec(cell(n.x), cell(n.y), 0.0)); tile = n.mul(n.range(w.outputs[0], 0.5, 1.0), 0.20)
    e = n.add(n.add(n.mul(g, 0.45), tile), n.add(n.max(c, ring), n.range(r, 1.3, 0.0, 0.0, 0.18))); return n.done(n.mix(shade(color, 0.06), shade(color, 0.7), e), 0.1, 0.18, n.mix((0, 0, 0), color, e))

@device("QuantumOrganizer", scale=2.0, size=1024, glow=1.0)
def quantum(k):
    vio = lin("#6f49e0"); wall = paint(vio, 0.28, wear=0.12, dirt=0.12, under=lin("#b9b6ff"), metalness=0.2); dk = paint(lin("#1c1833"), 0.35, wear=0.2, under=lin("#6b62b0"), dirt=0.1); cy = lit(lin("#59ecff"), 0.95); st = steel(lin("#aeb6d8"), 0.22)
    k.box((0, 0, 0.028), (2.74, 2.74, 0.056), dk, 0.02); k.box((0, 0, 0.058), (2.42, 2.42, 0.024), grid_field(lin("#35dcff")), 0.004)
    for s in (-1, 1):
        for L, t in ((lambda c, z: (c, s * 1.26, z), lambda l, w, h: (l, w, h)), (lambda c, z: (s * 1.26, c, z), lambda l, w, h: (w, l, h))):
            k.box(L(0, 0.27), t(2.4, 0.12, 0.44), wall, 0.022); k.box(L(0, 0.505), t(2.36, 0.10, 0.035), st, 0.012); k.box(L(0, 0.525), t(2.3, 0.035, 0.02), cy, 0.006)
            for c in (-0.8, 0, 0.8): k.box(L(c, 0.27), t(0.62, 0.138, 0.24), dk, 0.012); k.box(L(c, 0.27), t(0.50, 0.146, 0.025), cy, 0.006); k.box(L(c - 0.2, 0.325), t(0.10, 0.146, 0.022), cy, 0.006); k.box(L(c + 0.17, 0.215), t(0.16, 0.146, 0.022), cy, 0.006)
        for e in (-1, 1):
            k.box((e * 1.26, s * 1.26, 0.27), (0.23, 0.23, 0.44), dk, 0.03); k.box((e * 1.26, s * 1.26, 0.30), (0.243, 0.243, 0.03), cy, 0.006); k.box((e * 1.26, s * 1.26, 0.50), (0.17, 0.17, 0.05), st, 0.016)
            k.ball((e * 1.26, s * 1.26, 0.585), (0.062, 0.062, 0.085), lit(lin("#a6fbff"), 1.0), seg=6)
