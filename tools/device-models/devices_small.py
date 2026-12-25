"""Fittings and things you carry: Coupling (+ its hose adapter and floor plate), Delivery Crate, Bait Bucket, and the shop items (Combo Fuel, Pesticide Spray, Focus Potion, Ghost Bait, Pet Treat, hose coil, belt, Gauntlet)."""
from dkit import *
from devices_belts import spots, striped

STEEL, DARK, YELLOW = lin("#b4bcc8"), lin("#2b2f38"), lin("#f7bf2a"); GREY = (0.86, 0.86, 0.86)
def bolts_(): return steel(lin("#c9d0da"), 0.2)
def hole_(): return smooth((0.010, 0.010, 0.012), 0.95, 0.0, bump=0)
def ring_of(n, r, start=0.0): return [(start + i * 2 * math.pi / n, V(math.cos(start + i * 2 * math.pi / n), math.sin(start + i * 2 * math.pi / n), 0) * r) for i in range(n)]

# ---------------------------------------------------------------- couplings (cylinders lie along their own axis, drawn upright: +z = out of the machine)

@device("Coupling", scale=0.7, size=512)
def coupling(k):
    fit = spots(k, 1.0); body = steel(GREY, 0.28, dirt=0.3); mid = steel((0.42, 0.42, 0.44), 0.34, dirt=0.3); rb = rubber(); bolt = bolts_(); hole = hole_(); own = smooth((1, 1, 1))
    p, c = fit("Flange", (0.46, 0.46, 0.035), mat="tint", at="Coupling Flange"); k.turn([(0.10, -0.035), (0.225, -0.035), (0.232, -0.028), (0.232, 0.018), (0.222, 0.030), (0.200, 0.035), (0.185, 0.040), (0.10, 0.040)], c, (0, 0, 1), body, p, 32); k.ring(c + V(0, 0, 0.036), (0, 0, 1), 0.180, 0.008, mid, p, 32, 6)
    for a, o in ring_of(8, 0.208, 0.39): k.turn([(0.014, 0), (0.014, 0.008), (0.009, 0.013), (0, 0.013)], c + o + V(0, 0, 0.030), (0, 0, 1), mid, p, 6, soft=False)
    p, c = fit("Collar", (0.34, 0.34, 0.075), mat="tint", at="Coupling Collar"); k.turn([(0.122, 0.070), (0.135, 0.078), (0.160, 0.078), (0.172, 0.068), (0.172, 0.030), (0.160, 0.020), (0.160, -0.075), (0.122, -0.075), (0.122, 0.070)], c, (0, 0, 1), mid, p, 32); [k.box(c + 1.0 * o + V(0, 0, -0.012), (0.018, 0.035, 0.075), body, 0.005, p, (0, 0, math.degrees(a))) for a, o in ring_of(12, 0.163)]
    p, c = fit("Opening", (0.24, 0.24, 0.08), at="Coupling Opening"); k.turn([(0.122, 0.074), (0.115, 0.066), (0.110, 0.02), (0.105, 0.0), (0, 0.0)][::-1], c, (0, 0, 1), hole, p, 28); k.ring(c + V(0, 0, 0.066), (0, 0, 1), 0.116, 0.008, rb, p, 28, 6); [k.box(c + o + V(0, 0, 0.030), (0.080, 0.010, 0.020), rb, 0.003, p, (0, 20, math.degrees(a))) for a, o in ring_of(6, 0.075)]
    p, c = fit("Lip", (0.475, 0.25, 0.05), at="Coupling Lip"); k.box(c + V(0, 0, -0.006), (0.475, 0.25, 0.036), paint(DARK, 0.42, wear=0.5, low=None), 0.010, p); [k.box(c + V(x, 0, 0.013), (0.012, 0.22, 0.012), steel(STEEL, 0.25), 0.004, p) for x in np.linspace(-0.18, 0.18, 9)]; [k.box(c + V(s * 0.225, 0, 0.008), (0.026, 0.25, 0.036), striped(0.07), 0.007, p) for s in (-1, 1)]
    p, c = fit("Bolt", (0.05, 0.05, 0.015), at="Coupling Bolt"); k.turn([(0.024, -0.015), (0.024, 0.004), (0.017, 0.014), (0, 0.015)], c, (0, 0, 1), bolt, p, 6, soft=False)
    p, c = fit("Arrow", (0.045, 0.19, 0.035), mat="own", at="Coupling Arrow In Arm|Coupling Arrow Out Arm"); k.box(c, (0.046, 0.195, 0.036), own, 0.011, p)

@device("CouplingHose", scale=0.7, size=512, keep=("Coupling Hose Bell",))
def coupling_hose(k):
    fit = spots(k, 1.0); rb = rubber(lin("#2b2d33"), 0.6); st = steel(lin("#cdd4de"), 0.18, dirt=0.15); bolt = steel(lin("#80868f"), 0.3)
    p, c = fit("Sleeve", (0.39, 0.39, 0.08), at="Coupling Hose Sleeve", round_=True); k.turn([(0.17, -0.08), (0.19, -0.08), (0.195, -0.07), (0.195, 0.07), (0.19, 0.08), (0.17, 0.08)], c, (0, 0, 1), rb, p, 32); [k.ring(c + V(0, 0, z), (0, 0, 1), 0.195, 0.009, rb, p, 32, 6) for z in np.linspace(-0.06, 0.06, 5)]
    p, c = fit("Ring", (0.42, 0.42, 0.015), at="Coupling Hose Ring", round_=True); k.turn([(0.18, -0.015), (0.205, -0.015), (0.211, -0.008), (0.211, 0.008), (0.205, 0.015), (0.18, 0.015)], c, (0, 0, 1), st, p, 32)
    p, c = fit("Clamp", (0.72, 0.72, 0.0325), at="Coupling Hose Clamp", round_=True); k.turn([(0.33, -0.032), (0.356, -0.032), (0.360, -0.026), (0.352, -0.020), (0.352, 0.020), (0.360, 0.026), (0.356, 0.032), (0.33, 0.032)], c, (0, 0, 1), st, p, 40); [k.box(c + o, (0.008, 0.020, 0.030), st, 0.002, p, (0, 0, math.degrees(a))) for a, o in ring_of(36, 0.353)]
    p, c = fit("Clamp Screw", (0.065, 0.10, 0.05), at="Coupling Hose Clamp Screw"); k.box(c, (0.062, 0.095, 0.048), st, 0.014, p); k.box(c + V(0, 0, 0.022), (0.034, 0.07, 0.012), bolt, 0.004, p)
    p, c = fit("Clamp Bolt", (0.035, 0.035, 0.08), at="Coupling Hose Clamp Bolt"); k.turn([(0.010, -0.075), (0.010, 0.055), (0.018, 0.056), (0.018, 0.076), (0.012, 0.080), (0, 0.080)], c, (0, 0, 1), bolt, p, 10)

@device("CouplingPlate", scale=0.7, size=256)
def coupling_plate(k):
    fit = spots(k, 1.0); dk = paint(DARK, 0.42, wear=0.5, low=None); bolt = bolts_(); own = smooth((1, 1, 1))
    p, c = fit("Base", (0.4, 0.225, 0.02), at="Coupling Plate Base"); k.box(c, (0.4, 0.225, 0.02), dk, 0.008, p); k.bolts([c + V(sx * 0.186, sy * 0.10, 0.009) for sx in (-1, 1) for sy in (-1, 1)], (0, 0, 1), bolt, 0.009, 0.006, p)
    p, c = fit("Rim", (0.35, 0.18, 0.006), mat="own", at="Coupling Plate Rim"); k.box(c, (0.35, 0.18, 0.006), own, 0.002, p); p, c = fit("Arrow", (0.03, 0.12, 0.0075), mat="own", at="Coupling Plate Arrow"); k.box(c, (0.031, 0.122, 0.010), own, 0.004, p)

# ---------------------------------------------------------------- the delivery crate (any number of sections wide; the rim takes the vendor's colour)

@device("DeliveryCrate", scale=1.4, keep=("Fill",))
def delivery_crate(k):
    fit = spots(k, 1.7); wx, wy = timber(lin("#c08a50"), lin("#7c5128"), 0), timber(lin("#c08a50"), lin("#7c5128"), 1); dx, dy = timber(lin("#94632f"), lin("#5a3a1a"), 0), timber(lin("#94632f"), lin("#5a3a1a"), 1); iron = steel(lin("#6b717c"), 0.36, dirt=0.4); bolt = steel(lin("#a8aeb8"), 0.25); own = smooth((1, 1, 1)); tint = paint(GREY, 0.36, wear=0.5, under=(0.9, 0.9, 0.9), low=None)
    p, c = fit("Skid", (1.15, 0.09, 0.06)); k.box(c, (1.15, 0.088, 0.06), dx, 0.012, p); p, c = fit("Floor", (1.1, 0.8, 0.04)); [k.box(c + V(0, y, 0), (1.1, 0.152, 0.036), wx, 0.007, p) for y in np.linspace(-0.32, 0.32, 5)]
    for n, sz, m, ax in (("Plank", (1.1, 0.05, 0.1433), wx, 0), ("Plank Side", (0.05, 0.8, 0.1433), wy, 1)):
        p, c = fit(n, sz); k.box(c, sz, m, 0.012, p); L = sz[ax] / 2 - 0.055
        for e in (-1, 1): [k.turn([(0.010, 0), (0.008, 0.004), (0, 0.005)], c + (V(e * L, s * 0.025, z) if ax == 0 else V(s * 0.025, e * L, z)), (0, s, 0) if ax == 0 else (s, 0, 0), iron, p, 8) for z in (-0.035, 0.035) for s in (-1, 1)]
    p, c = fit("Post", (0.07, 0.07, 0.525)); k.box(c, (0.074, 0.074, 0.525), iron, 0.012, p); [k.box(c + V(0, 0, z), (0.086, 0.086, 0.05), iron, 0.010, p) for z in (-0.235, 0.225)]; k.box(c + V(0, 0, 0.292), (0.094, 0.094, 0.040), iron, 0.010, p); [k.bolts([c + V(ax_ * 0.037, ay_ * 0.037, z) for z in (-0.10, 0.10)], (ax_, ay_, 0), bolt, 0.012, 0.007, p) for ax_, ay_ in ((1, 0), (-1, 0), (0, 1), (0, -1))]
    for n, sz, ax in (("Rim", (1.12, 0.07, 0.035), 0), ("Rim Side", (0.07, 0.82, 0.035), 1)):
        p, c = fit(n, sz, mat="tint"); k.box(c + V(0, 0, 0.010), tuple(V(*sz) + V(0, 0, 0.022)), tint, 0.011, p); [k.bolts([c + (V(e * (sz[0] / 2 - 0.10), 0, 0.037) if ax == 0 else V(0, e * (sz[1] / 2 - 0.12), 0.037))], (0, 0, 1), bolt, 0.013, 0.008, p) for e in (-1, 1)]
    p, c = fit("Divider", (0.025, 0.7, 0.45)); k.box(c, (0.025, 0.7, 0.45), dy, 0.006, p); [k.box(c + V(0, 0, z), (0.029, 0.7, 0.006), dy, 0.0, p) for z in (-0.075, 0.075)]
    p, c = fit("Tab", (0.3575, 0.015, 0.11), mat="own"); k.box(c, (0.3575, 0.020, 0.11), own, 0.007, p)

# ---------------------------------------------------------------- the bait bucket (its own units: 1.5 wide, 1 high)

@device("BaitBucket", scale=1.6)
def bait_bucket(k):
    def fish(d, w, h):
        f = (246, 238, 220, 255); d.ellipse((w * .08, h * .22, w * .70, h * .78), fill=f); d.polygon([(w * .62, h * .5), (w * .95, h * .20), (w * .87, h * .5), (w * .95, h * .80)], fill=f); d.ellipse((w * .19, h * .38, w * .26, h * .50), fill=(150, 36, 34, 255)); d.arc((w * .22, h * .30, w * .42, h * .70), -60, 60, fill=(150, 36, 34, 255), width=max(1, int(h * .035)))
    img = picture(fish, 256, 150); red = paint(lin("#d23a38"), 0.26, wear=0.5, dirt=0.35, low=0.4, under=(0.75, 0.76, 0.78), pattern=lambda n, c: sticker(img, ("-x", "z"), (0, 0.44), 0.62, 0.36, ("y", 0.3, 1))(n, sticker(img, ("x", "z"), (0, 0.44), 0.62, 0.36, ("y", -0.3, -1))(n, c))); cream = paint(lin("#f3e7d2"), 0.28, wear=0.55, dirt=0.25, low=None); st = steel(lin("#a7b0bd"), 0.28, dirt=0.3); wood = timber(lin("#b27a43"), lin("#6f4722"), 0); inn = steel(lin("#8a94a2"), 0.4, dirt=0.4)
    k.turn([(0.60, 0.0), (0.625, 0.0), (0.64, 0.03), (0.64, 0.06), (0.655, 0.075), (0.735, 0.90), (0.75, 0.98)], (0, 0, 0), (0, 0, 1), red, seg=36); k.turn([(0.75, 0.94), (0.79, 0.955), (0.812, 0.99), (0.80, 1.025), (0.765, 1.04), (0.735, 1.02), (0.73, 0.96)], (0, 0, 0), (0, 0, 1), cream, seg=40); k.turn([(0.735, 1.0), (0.66, 0.50), (0.62, 0.30), (0, 0.30)][::-1], (0, 0, 0), (0, 0, 1), inn, seg=32)
    for z, r in ((0.17, 0.668), (0.78, 0.726)): k.ring((0, 0, z), (0, 0, 1), r, 0.018, red, seg=36, ring=6)
    k.ring((0, 0, 0.045), (0, 0, 1), 0.642, 0.022, st, seg=36, ring=6)
    for s in (-1, 1): k.box((s * 0.752, 0, 0.86), (0.035, 0.20, 0.20), st, 0.014); k.bolts([(s * 0.768, y, 0.80) for y in (-0.06, 0.06)], (s, 0, 0), st, 0.022, 0.014); k.ring((s * 0.790, 0, 0.92), (1, 0, 0), 0.042, 0.014, st, seg=16, ring=6)
    k.tube([(-0.80, 0, 0.92), (-0.815, 0, 1.12), (-0.74, 0, 1.34), (-0.50, 0, 1.425), (0, 0, 1.44), (0.50, 0, 1.425), (0.74, 0, 1.34), (0.815, 0, 1.12), (0.80, 0, 0.92)], 0.022, st, ring=8, steps=36); k.turn([(0.034, -0.27), (0.052, -0.25), (0.060, -0.12), (0.062, 0), (0.060, 0.12), (0.052, 0.25), (0.034, 0.27)], (0, 0, 1.44), (1, 0, 0), wood, seg=16)
    w = k.piece("Water", at="Water"); blue = smooth(lin("#3f9ff0"), 0.06, 0.25, bump=0.3); k.turn([(0.675, -0.02), (0.672, 0.004), (0.60, 0.012), (0, 0.014)], (0, 0, 0.62), (0, 0, 1), blue, w, 32); [k.ring((x, y, 0.632), (0, 0, 1), r, 0.006, smooth(lin("#a9dcff"), 0.1, 0.1), w, 26, 4, 0.5) for x, y, r in ((0.15, -0.12, 0.20), (0.15, -0.12, 0.10), (-0.28, 0.22, 0.13))]

# ---------------------------------------------------------------- items (shop and inventory pictures)

@device("ItemComboFuel", scale=1.1, size=512)
def combo_fuel(k):
    blue = paint(lin("#2fb0f2"), 0.22, wear=0.35, dirt=0.15, low=None); dk = paint(lin("#1f3c4c"), 0.38, wear=0.45, low=None); st = steel(STEEL, 0.22); gl = pane(lin("#8fe4ff"), 0.22, 0.6, streaks=0.2, every=2.0); fire, hot = lit(lin("#33b7ff"), 0.9), lit(lin("#d9f7ff"), 1.0); rb = rubber()
    k.turn([(0.21, 0), (0.245, 0.015), (0.255, 0.05), (0.255, 0.09), (0.24, 0.105)], (0, 0, 0), (0, 0, 1), dk, seg=26); k.turn([(0.235, 0.09), (0.248, 0.12), (0.248, 0.29), (0.238, 0.31)], (0, 0, 0), (0, 0, 1), blue, seg=26); k.turn([(0.238, 0.59), (0.248, 0.61), (0.248, 0.76), (0.225, 0.83), (0.17, 0.875), (0.13, 0.885)], (0, 0, 0), (0, 0, 1), blue, seg=26); [k.turn([(0.236, z), (0.262, z + 0.006), (0.262, z + 0.034), (0.236, z + 0.04)], (0, 0, 0), (0, 0, 1), st, seg=26) for z in (0.29, 0.57)]
    k.turn([(0.17, 0.30), (0.195, 0.33), (0.195, 0.57), (0.17, 0.60)], (0, 0, 0), (0, 0, 1), fire, seg=20); w = k.piece("Window", mat="see"); k.turn([(0.236, 0.325), (0.240, 0.33), (0.240, 0.57), (0.236, 0.575)], (0, 0, 0), (0, 0, 1), gl, w, 26); [k.box(1.0 * o + V(0, 0, 0.45), (0.022, 0.030, 0.26), st, 0.006, turn=(0, 0, math.degrees(a))) for a, o in ring_of(5, 0.244, 0.3)]
    k.turn([(0.13, 0.87), (0.145, 0.885), (0.145, 0.955), (0.13, 0.97), (0.075, 0.98), (0.07, 1.01), (0.085, 1.02), (0.085, 1.05), (0.055, 1.055), (0.05, 1.02), (0, 1.02)], (0, 0, 0), (0, 0, 1), dk, seg=20); [k.box(o + V(0, 0, 0.92), (0.02, 0.03, 0.06), rb, 0.005, turn=(0, 0, math.degrees(a))) for a, o in ring_of(10, 0.145)]
    k.turn([(0, 1.03), (0.05, 1.045), (0.085, 1.08), (0.098, 1.13), (0.094, 1.18), (0.076, 1.24), (0.050, 1.295), (0.025, 1.35), (0, 1.41)], (0, 0, 0), (0, 0, 1), fire, seg=22); k.tube([(0.07, 0, 1.12), (0.10, 0.02, 1.20), (0.075, 0.03, 1.29)], (0.035, 0.028, 0.004), fire, ring=8); k.tube([(-0.06, -0.03, 1.10), (-0.10, -0.04, 1.17), (-0.09, -0.03, 1.25)], (0.035, 0.026, 0.004), hot, ring=8)
    k.tube([(0.235, 0, 0.72), (0.33, 0, 0.72), (0.35, 0, 0.66), (0.35, 0, 0.26), (0.33, 0, 0.20), (0.235, 0, 0.20)], 0.020, dk, ring=8, steps=26); k.tube([(0.35, 0, 0.60), (0.35, 0, 0.32)], 0.029, rb, ring=10)

@device("ItemPesticideSpray", scale=1.0, size=512)
def pesticide_spray(k):
    def art(d, w, h):
        d.rectangle((0, 0, w, h), fill=(240, 246, 214, 255)); d.rectangle((0, 0, w, h * .10), fill=(66, 92, 20, 255)); d.rectangle((0, h * .90, w, h), fill=(66, 92, 20, 255)); c = (40, 52, 18, 255); x, y, r = w * .5, h * .50, h * .27; d.ellipse((x - r * .52, y - r * .55, x + r * .52, y + r * .85), fill=c); d.ellipse((x - r * .30, y - r * .95, x + r * .30, y - r * .40), fill=c)
        for s in (-1, 1): [d.line([(x, y + r * q), (x + s * r * .95, y + r * (q - .25)), (x + s * r * 1.15, y + r * (q + .15))], fill=c, width=int(h * .028)) for q in (-.2, .15, .5)]
        d.ellipse((x - r * 1.35, y - r * 1.35, x + r * 1.35, y + r * 1.35), outline=(214, 40, 32, 255), width=int(h * .05)); d.line([(x - r * .95, y - r * .95), (x + r * .95, y + r * .95)], fill=(214, 40, 32, 255), width=int(h * .05))
    img = picture(art, 260, 240); lime = paint(lin("#b5d334"), 0.22, wear=0.3, dirt=0.12, low=None, pattern=lambda n, c: n.mix(*(lambda q: (c, q[0], n.mul(q[1], n.mul(n.math("LESS_THAN", n.y, 0.02), n.mul(n.math("GREATER_THAN", n.z, 0.22), n.math("LESS_THAN", n.z, 0.62))))))(n.decal(img, n.add(n.mul(n.math("ARCTAN2", n.x, n.mul(n.y, -1.0)), 0.50), 0.5), n.math("DIVIDE", n.sub(n.z, 0.22), 0.40))))); dk = paint(lin("#3f4d18"), 0.36, wear=0.3, low=None); st = steel(STEEL, 0.2); red = paint(lin("#d8281f"), 0.3, wear=0.2, low=None); hole = hole_()
    k.turn([(0.17, 0), (0.205, 0.004), (0.218, 0.018), (0.218, 0.036), (0.208, 0.046)], (0, 0, 0), (0, 0, 1), st, seg=28); k.turn([(0.208, 0.04), (0.210, 0.05), (0.210, 0.73), (0.195, 0.79), (0.165, 0.825)], (0, 0, 0), (0, 0, 1), lime, seg=28); k.turn([(0.165, 0.815), (0.180, 0.822), (0.180, 0.840), (0.160, 0.848), (0.12, 0.850)], (0, 0, 0), (0, 0, 1), st, seg=28)
    k.turn([(0.13, 0.84), (0.150, 0.85), (0.150, 0.92), (0.138, 0.955), (0.10, 0.97), (0, 0.97)], (0, 0, 0), (0, 0, 1), dk, seg=24); k.box((0, -0.05, 0.99), (0.10, 0.22, 0.07), dk, 0.022); k.turn([(0.034, 0), (0.034, 0.035), (0.026, 0.05), (0, 0.05)], (0, -0.155, 0.99), (0, -1, 0), red, seg=14); k.turn([(0.010, 0), (0, 0.001)], (0, -0.206, 0.99), (0, -1, 0), hole, seg=10); k.box((0, -0.115, 0.915), (0.05, 0.03, 0.10), red, 0.010, turn=(-18, 0, 0)); [k.box((0, 0.02 + 0.022 * i, 1.026), (0.07, 0.010, 0.010), dk, 0.003) for i in range(3)]

@device("ItemFocusPotion", scale=1.0, size=512)
def focus_potion(k):
    gl = pane(lin("#c9ffc0"), 0.16, 0.6, streaks=0.35, every=1.5); liquid = smooth(lin("#55d63c"), 0.15, 0.3, bump=0.1, emit=shade(lin("#46c92e"), 0.35)); cork = smooth(lin("#a87646"), 0.85, 0.5, bump=1.2); rope = timber(lin("#d6b77d"), lin("#8d6c3b"), 0); gold = steel(lin("#f2c64c"), 0.2, dirt=0.15); bub = lit(lin("#d6ffb8"), 0.8); tag = smooth(lin("#efe2c0"), 0.8, 0.25, bump=0.3); ink = smooth(lin("#2f5a23"), 0.6, 0.1)
    k.turn([(0, 0.055), (0.17, 0.065), (0.27, 0.15), (0.318, 0.28), (0.322, 0.40), (0.305, 0.47), (0, 0.475)], (0, 0, 0), (0, 0, 1), liquid, seg=28); [k.ball(p, r, bub, seg=10) for p, r in (((0.08, -0.20, 0.478), 0.030), ((-0.12, -0.08, 0.48), 0.040), ((0.16, 0.05, 0.478), 0.024), ((-0.02, 0.15, 0.48), 0.034), ((-0.03, -0.15, 0.476), 0.018))]
    s = k.piece("Glass", mat="see"); k.turn([(0, 0.02), (0.18, 0.025), (0.28, 0.10), (0.340, 0.24), (0.348, 0.38), (0.31, 0.54), (0.20, 0.67), (0.125, 0.72), (0.108, 0.76), (0.105, 0.98)], (0, 0, 0), (0, 0, 1), gl, s, 30); k.turn([(0.10, 0.965), (0.132, 0.972), (0.138, 0.995), (0.132, 1.018), (0.10, 1.025)], (0, 0, 0), (0, 0, 1), gl, s, 26)
    k.turn([(0.075, 0.92), (0.088, 0.94), (0.094, 1.05), (0.106, 1.14), (0.098, 1.165), (0, 1.168)], (0, 0, 0), (0, 0, 1), cork, seg=20); [k.ring((0, 0, z), (0, 0, 1), 0.116, 0.014, rope, seg=24, ring=6) for z in (0.755, 0.780, 0.805)]; k.turn([(0.335, 0.36), (0.358, 0.365), (0.358, 0.395), (0.335, 0.40)], (0, 0, 0), (0, 0, 1), gold, seg=36)
    k.tube([(0, -0.12, 0.78), (0.06, -0.20, 0.72), (0.09, -0.27, 0.64)], 0.008, rope, ring=5); k.box((0.10, -0.355, 0.52), (0.16, 0.012, 0.20), tag, 0.004, turn=(-16, 10, 0)); k.ring((0.10, -0.366, 0.52), (0, -0.96, 0.27), 0.045, 0.006, ink, seg=20, ring=4); k.ball((0.10, -0.368, 0.521), (0.018, 0.006, 0.018), ink, seg=10); k.turn([(0.055, 0), (0.045, 0.014), (0, 0.022)], (0, -0.350, 0.38), (0, -1, 0), gold, seg=8, soft=False)

@device("ItemGhostBait", scale=1.0, size=512)
def ghost_bait(k):
    ghost = smooth(lin("#dfe6ff"), 0.45, 0.15, bump=0.15, emit=shade(lin("#9fb4ff"), 0.28)); eye = smooth(lin("#12121c"), 0.1, 0.0, bump=0); shine = lit(lin("#ffffff"), 0.9); pink = smooth(lin("#ff9fc0"), 0.5, 0.1, emit=shade(lin("#ff9fc0"), 0.2)); st = steel(lin("#b9c2d2"), 0.2); glow = lit(lin("#8fa8ff"), 0.9)
    k.turn([(0.30, 0.16), (0.365, 0.20), (0.385, 0.30), (0.392, 0.42)] + [(0.395 * math.cos(q), 0.50 + 0.42 * math.sin(q)) for q in np.linspace(0, math.pi / 2, 12)], (0, 0, 0), (0, 0, 1), ghost, seg=40)
    for a, o in ring_of(8, 0.305, 0.2): k.ball(o + V(0, 0, 0.17), (0.105, 0.105, 0.13), ghost, seg=14)
    for s in (-1, 1): k.ball((s * 0.145, -0.345, 0.60), (0.060, 0.034, 0.085), eye, seg=16, turn=(0, 0, s * 22)); k.ball((s * 0.145 + 0.018, -0.375, 0.635), 0.018, shine, seg=8); k.ball((s * 0.245, -0.315, 0.49), (0.045, 0.018, 0.026), pink, seg=12, turn=(0, 0, s * 38)); k.tube([(s * 0.36, -0.06, 0.48), (s * 0.44, -0.12, 0.46), (s * 0.48, -0.16, 0.52)], (0.065, 0.055, 0.030), ghost, ring=10)
    k.ball((0, -0.385, 0.475), (0.040, 0.018, 0.050), eye, seg=14); k.tube([(0, 0, 0.91), (0, 0.0, 1.02), (0, 0.05, 1.10), (0, 0.13, 1.10), (0, 0.17, 1.03), (0, 0.14, 0.97)], 0.014, st, ring=7, steps=18); k.ring((0, 0, 0.92), (0, 0, 1), 0.040, 0.012, st, seg=16, ring=6); k.ring((0, 0, 0.055), (0, 0, 1), 0.27, 0.014, glow, seg=36, ring=6); k.ring((0, 0, 0.025), (0, 0, 1), 0.18, 0.010, glow, seg=30, ring=6)

@device("ItemPetTreat", scale=1.0, size=512)
def pet_treat(k):
    n = M("Biscuit"); f, g = n.fbm(9, 5, 0.65), n.fbm(45, 3, 0.7); e = edges(n, 0.05); c = n.mix(lin("#b8742c"), lin("#eab45c"), n.range(f, 0.3, 0.65)); c = n.tint(c, g, 0.8, 1.15); c = n.mix(c, lin("#8f5218"), n.mul(e, 0.35)); biscuit = n.done(c, 0.0, 0.75, normal=n.bump(n.add(f, n.mul(g, 0.6)), 0.7, 0.012)); icing = smooth(lin("#fff3dc"), 0.35, 0.1, bump=0.1); dots = [smooth(lin(h), 0.3, 0.1) for h in ("#ff6b7d", "#62c4ff", "#ffd64a")]
    k.tube([(-0.55, 0, 0.40), (-0.30, 0, 0.40), (0, 0, 0.40), (0.30, 0, 0.40), (0.55, 0, 0.40)], (0.15, 0.125, 0.115, 0.125, 0.15), biscuit, ring=18, steps=12); [k.ball((sx * 0.52, sy * 0.125, 0.40), (0.165, 0.155, 0.118), biscuit, seg=20) for sx in (-1, 1) for sy in (-1, 1)]
    k.tube([(-0.44, 0, 0.500), (-0.2, 0.012, 0.497), (0, -0.012, 0.497), (0.2, 0.012, 0.497), (0.44, 0, 0.500)], 0.036, icing, ring=10, steps=16); [k.ball((sx * 0.50, sy * 0.105, 0.505), (0.090, 0.085, 0.020), icing, seg=16) for sx in (-1, 1) for sy in (-1, 1)]; [k.box((x, y * 0.5 if abs(x) < 0.45 else y, 0.528), (0.045, 0.013, 0.012), dots[i % 3], 0.005, turn=(0, 0, a)) for i, (x, y, a) in enumerate(((-0.33, 0.02, 30), (-0.21, -0.03, -40), (-0.08, 0.03, 70), (0.05, -0.02, 15), (0.17, 0.03, -60), (0.31, -0.01, 45), (-0.50, 0.11, 10), (0.51, 0.10, -30), (-0.51, -0.10, 60), (0.49, -0.11, 85)))]

@device("ItemContainerHose", scale=1.1, size=512)
def container_hose(k):
    gl = pane(lin("#9fe6ff"), 0.22, 0.65, streaks=0.2, every=1.0); st = steel(STEEL, 0.2); wire = steel(lin("#5fb8dc"), 0.25); rb = rubber(); strap = paint(lin("#e07a1e"), 0.5, wear=0.2, low=None)
    n = 132; path = [((0.50 + 0.012 * math.sin(i * 0.05)) * math.cos(i / n * 2 * math.pi * 2.6), (0.50 + 0.012 * math.sin(i * 0.05)) * math.sin(i / n * 2 * math.pi * 2.6), 0.115 + 0.56 * i / n) for i in range(n + 1)]
    s = k.piece("Tube", mat="see"); k.tube(path, 0.088, gl, s, 10, 84); P = np.array(path); m = 330; tt = np.linspace(0, n - 0.001, m); C = np.stack([np.interp(tt, np.arange(n + 1), P[:, j]) for j in range(3)], 1); T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); U = np.cross(T, [0, 0, 1]); U /= np.linalg.norm(U, axis=1, keepdims=True); W = np.cross(T, U); ang = np.arange(m) * 2 * math.pi / 11; k.tube([tuple(q) for q in C + 0.086 * (U * np.cos(ang)[:, None] + W * np.sin(ang)[:, None])], 0.0075, wire, 0, 3)
    for end, nxt in ((P[0], P[1]), (P[-1], P[-2])): d = (end - nxt) / np.linalg.norm(end - nxt); k.turn([(0.088, -0.06), (0.108, -0.05), (0.108, 0.02), (0.118, 0.03), (0.118, 0.07), (0.095, 0.08), (0.08, 0.075), (0.08, 0.02)], tuple(end), tuple(d), st, seg=20); k.ring(tuple(end + d * -0.02), tuple(d), 0.110, 0.010, rb, seg=20, ring=5)
    for a in (0.9, 3.3):     # straps that hold the coil together
        c_, o = V(0.505 * math.cos(a), 0.505 * math.sin(a), 0.39), V(math.cos(a), math.sin(a), 0); k.tube([tuple(c_ + o * x + V(0, 0, z)) for x, z in ((0.105, -0.30), (0.115, 0), (0.105, 0.30), (0, 0.385), (-0.105, 0.30), (-0.115, 0), (-0.105, -0.30), (0, -0.375), (0.105, -0.30))], 0.020, strap, ring=6, steps=24)

@device("ItemConveyorBelt", scale=1.2, size=512)
def item_belt(k):
    rb = rubber(lin("#26282d"), 0.7); st = steel(lin("#aab2bf"), 0.24); dk = paint(DARK, 0.42, wear=0.5, low=None); glow = lit(YELLOW, 0.85); bolt = bolts_(); haz = striped(0.09)
    k.box((0, 0, 0.255), (1.36, 0.50, 0.03), rb, 0.010); k.box((0, 0, 0.145), (1.36, 0.50, 0.03), rb, 0.010); [k.turn([(0, -0.25), (0.066, -0.25), (0.070, -0.24), (0.070, 0.24), (0.066, 0.25), (0, 0.25)], (x, 0, 0.20), (0, 1, 0), rb, seg=20) for x in (-0.68, 0.68)]; k.box((0, 0, 0.20), (1.30, 0.44, 0.08), dk, 0.0)
    for s in (-1, 1): k.box((0, s * 0.285, 0.215), (1.42, 0.05, 0.15), st, 0.014); k.box((0, s * 0.313, 0.215), (1.10, 0.010, 0.030), glow, 0.003); k.box((0, s * 0.285, 0.125), (1.42, 0.07, 0.05), dk, 0.010); [(k.turn([(0.085, 0), (0.085, 0.012), (0.05, 0.024), (0, 0.026)], (x, s * 0.308, 0.205), (0, s, 0), dk, seg=20), k.bolts([(x, s * 0.330, 0.205)], (0, s, 0), bolt, 0.028, 0.016)) for x in (-0.68, 0.68)]; [k.box((x, s * 0.285, 0.055), (0.06, 0.05, 0.11), st, 0.008) for x in (-0.45, 0.45)]; [k.box((x, s * 0.285, 0.010), (0.14, 0.11, 0.020), dk, 0.007) for x in (-0.45, 0.45)]
    for i in range(4):
        x = -0.48 + i * 0.32
        for s in (-1, 1): k.box((x - 0.045, s * 0.085, 0.275), (0.20, 0.035, 0.014), glow, 0.005, turn=(0, 0, -s * 40))
        k.box((x + 0.16, 0, 0.274), (0.016, 0.47, 0.012), rb, 0.004) if i < 3 else None

@device("ItemGauntlet", scale=1.0, size=1024)
def gauntlet(k):
    """The golden cube with its six stones."""
    gold = steel(lin("#f6c235"), 0.18, dirt=0.25, metalness=0.7); deep = steel(lin("#b97f1c"), 0.3, dirt=0.35, metalness=0.7); c = V(0, 0, 0.5); own = smooth((1, 1, 1))
    k.box(c, (0.74, 0.74, 0.74), deep, 0.03)
    for sx in (-1, 1):
        for sy in (-1, 1):
            for sz in (-1, 1): k.box(c + V(sx, sy, sz) * 0.335, (0.17, 0.17, 0.17), gold, 0.035)
    for ax in range(3):
        for s in (-1, 1):
            for t in (-1, 1): o = V(0, 0, 0); o[(ax + 1) % 3] = s * 0.355; o[(ax + 2) % 3] = t * 0.355; sz = V(0.09, 0.09, 0.09); sz[ax] = 0.60; k.box(c + o, tuple(sz), gold, 0.022)
    dirs = [(0, 0, 1), (0, 0, -1), (-1, 0, 0), (1, 0, 0), (0, 1, 0), (0, -1, 0)]
    for i, d in enumerate(dirs):
        D = V(*d); k.turn([(0.235, 0), (0.235, 0.018), (0.215, 0.034), (0.185, 0.040), (0.172, 0.028), (0.172, 0.0)], c + D * 0.362, d, gold, seg=30); u = np.cross(D, [0, 0, 1] if abs(D[2]) < 0.9 else [1, 0, 0]); w_ = np.cross(D, u)
        for a in np.arange(4) * math.pi / 2 + math.pi / 4: o = u * math.cos(a) + w_ * math.sin(a); k.ball(c + D * 0.395 + o * 0.165, 0.024, gold, seg=10); k.tube([c + D * 0.372 + o * 0.225, c + D * 0.372 + o * 0.31], 0.014, gold, ring=6)
        p = k.piece(f"Stone {i}", at="Socket" + ("" if i == 0 else f"#{i + 1}"), mat="own", swap=True); k.turn([(0.150, 0), (0.158, 0.012), (0.110, 0.062), (0.070, 0.078), (0, 0.080)], c + D * 0.375, d, own, p, 8, soft=False)

@device("ItemCoupling", scale=1.0, size=512)
def item_coupling(k):
    """The coupling as you buy it (the picture faces the game's +z = Blender +Y)."""
    st = steel(lin("#aeb8c6"), 0.24, dirt=0.25); mid = steel(lin("#4d535d"), 0.32, dirt=0.3); rb = rubber(); hole = hole_(); bolt = bolts_(); green = lit(lin("#5dff78"), 0.85); c, f = V(0, 0, 0.5), (0, 1, 0)
    k.turn([(0.20, -0.08), (0.435, -0.08), (0.45, -0.065), (0.45, 0.045), (0.43, 0.068), (0.38, 0.080), (0.20, 0.080), (0.20, -0.08)], c, f, st, seg=36)
    for i in range(8): a = math.pi / 8 + i * math.pi / 4; k.bolts([c + V(math.cos(a) * 0.385, 0.076, math.sin(a) * 0.385)], f, bolt, 0.038, 0.030); k.bolts([c + V(math.cos(a) * 0.385, -0.078, math.sin(a) * 0.385)], (0, -1, 0), bolt, 0.038, 0.026)
    k.turn([(0.225, 0.32), (0.25, 0.335), (0.295, 0.335), (0.315, 0.315), (0.315, 0.245), (0.295, 0.225), (0.295, 0.06), (0.225, 0.06), (0.225, 0.32)], c, f, mid, seg=34); k.ring(c + V(0, 0.32, 0), f, 0.225, 0.014, rb, seg=30, ring=6); k.turn([(0.228, 0.20), (0, 0.201)], c, f, hole, seg=26); k.turn([(0.228, -0.05), (0, -0.049)], c, (0, -1, 0), hole, seg=26)
    for i in range(12): a = i * math.pi / 6; k.box(c + V(math.cos(a) * 0.298, 0.145, math.sin(a) * 0.298), (0.030, 0.15, 0.05), st, 0.008, turn=(0, -math.degrees(a), 0))
    k.box((0, 0.08, 0.955), (0.20, 0.30, 0.05), mid, 0.014)
    for s in (-1, 1): k.box((s * 0.115, 0.10, 1.015), (0.10, 0.38, 0.07), green, 0.022, turn=(0, 0, s * 40))
