"""Machines of the factory and the yard: Control Lever, Trash Can, Vacuum Cleaner (and its nozzle), Husk Source, Kiln, Crafting Cube, Wood Chipper."""
from dkit import *

STEEL, DARK, YELLOW = lin("#b4bcc8"), lin("#2b2f38"), lin("#f7bf2a"); BLACK = lin("#141416")

def striped(width=0.09, a=YELLOW, b=BLACK, wear=0.4):
    return paint(a, 0.42, wear=wear, low=None, pattern=lambda n, c: hazard(n, c, n.add(n.x, n.add(n.y, n.z)), width, a, b))
def dark_hole(): return smooth((0.010, 0.010, 0.012), 0.95, 0.0, bump=0)
def around(n, r, start=0.0): return [(start + i * 2 * math.pi / n, V(math.cos(start + i * 2 * math.pi / n), math.sin(start + i * 2 * math.pi / n), 0) * r) for i in range(n)]

def bricks(light, dark, mortar=(0.30, 0.27, 0.24), size=(0.21, 0.085), joint=0.010):
    """Laid bricks on every upright side (and across the tops), with sunk mortar lines."""
    n = M("Bricks"); up = n.abs(n.xyz(n.normal())[2]); flat = n.math("GREATER_THAN", up, 0.6); u = n.add(n.mul(n.add(n.x, n.y), n.inv(flat)), n.mul(n.x, flat)); v = n.add(n.mul(n.z, n.inv(flat)), n.mul(n.y, flat))
    row = n.math("FLOOR", n.math("DIVIDE", v, size[1])); a = n.add(n.math("DIVIDE", u, size[0]), n.mul(n.frac(n.mul(row, 0.5)), 1.0)); fu, fv = n.frac(a), n.frac(n.math("DIVIDE", v, size[1])); du = n.mul(n.min(fu, n.inv(fu)), size[0]); dv = n.mul(n.min(fv, n.inv(fv)), size[1]); wob = n.mul(n.sub(n.fbm(22, 3), 0.5), 0.010); d = n.add(n.min(du, dv), wob)
    face = n.range(d, joint * 0.35, joint * 0.95); each = n.node("ShaderNodeTexWhiteNoise", noise_dimensions="2D"); n.put(each.inputs["Vector"], n.vec(n.math("FLOOR", a), row, 0.0)); f = n.fbm(16, 5, 0.65); c = n.mix(dark, light, n.add(n.mul(each.outputs["Value"], 0.75), n.mul(f, 0.25))); c = n.tint(c, f, 0.72, 1.22); c = n.mix(n.tint(mortar, f, 0.7, 1.15), c, face)
    c = n.mix(c, (0.02, 0.018, 0.016), n.mul(n.range(n.fbm(2.2, 4), 0.55, 0.8), 0.4)); h = n.add(n.mul(face, 0.8), n.mul(f, 0.35)); return n.done(c, 0.0, 0.86, normal=n.bump(h, 0.9, 0.012))

def stone(color, rough=0.8, dirt=0.35):
    n = M("Stone"); f, g = n.fbm(7, 6, 0.65), n.fbm(40, 3, 0.7); e = edges(n, 0.03); c = n.tint(color, f, 0.72, 1.22); c = n.tint(c, n.id, 0.92, 1.08); c = n.tint(c, g, 0.86, 1.12); c = grime(n, c, dirt); c = n.mix(c, blend(color, (1, 1, 1), 0.35), n.mul(e, 0.5)); return n.done(c, 0.0, rough, normal=n.bump(n.add(f, n.mul(g, 0.5)), 0.6, 0.010))

@device("ControlLever", scale=0.6)
def control_lever(k):
    dk = paint(DARK, 0.42, wear=0.55, low=None); st = steel(STEEL, 0.22); bolt = steel(lin("#c9d0da"), 0.2); rb = rubber(); red = paint(lin("#e02a20"), 0.2, wear=0.12, dirt=0.1, low=None); slot = dark_hole(); haz = striped(0.07)
    def signs(d, w, h, on=0.74):      # the lever leans to +Y when it is on: ON stands on that end of both sides
        d.rounded_rectangle((w * .03, h * .06, w * .97, h * .94), h * .12, fill=(24, 25, 29, 255)); f = font(h * 0.55); d.text((w * (1 - on), h * .5), "OFF", fill=(255, 120, 105, 255), font=f, anchor="mm"); d.text((w * on, h * .5), "ON", fill=(120, 255, 140, 255), font=f, anchor="mm")
    img, img2 = picture(signs, 200, 70), picture(lambda d, w, h: signs(d, w, h, 0.26), 200, 70); yel = paint(YELLOW, 0.32, wear=0.5, low=0.1, pattern=lambda n, c: sticker(img, ("y", "z"), (0, 0.150), 0.24, 0.075, ("x", 0.12, 1))(n, sticker(img2, ("-y", "z"), (0, 0.150), 0.24, 0.075, ("x", -0.12, -1))(n, c)))
    k.box((0, 0, 0.014), (0.46, 0.56, 0.028), rb, 0.012); k.box((0, 0, 0.03), (0.44, 0.54, 0.022), dk, 0.010); k.bolts([(sx * 0.18, sy * 0.23, 0.04) for sx in (-1, 1) for sy in (-1, 1)], (0, 0, 1), bolt, 0.024, 0.014)
    k.box((0, 0, 0.068), (0.30, 0.40, 0.055), dk, 0.014); k.box((0, 0, 0.142), (0.272, 0.372, 0.13), yel, 0.022, taper=0.04); k.box((0, 0, 0.094), (0.285, 0.385, 0.018), haz, 0.006); k.box((0, 0, 0.212), (0.24, 0.345, 0.05), dk, 0.020)
    k.box((0, 0, 0.237), (0.115, 0.31, 0.012), st, 0.005); k.box((0, 0, 0.2415), (0.058, 0.26, 0.006), slot, 0.0)
    for s in (-1, 1): k.box((s * 0.075, 0, 0.245), (0.022, 0.085, 0.075), st, 0.010); k.turn([(0.030, 0), (0.030, 0.014), (0.022, 0.020), (0, 0.020)], (s * 0.086, 0, 0.25), (s, 0, 0), bolt, seg=6, soft=False)
    k.turn([(0.030, -0.064), (0.036, -0.058), (0.036, 0.058), (0.030, 0.064)], (0, 0, 0.25), (1, 0, 0), dk, seg=16)
    h = k.piece("Handle", at="Handle"); a = math.radians(35); d = V(0, math.sin(a), math.cos(a)); P = V(0, 0, 0.25)
    k.turn([(0.030, 0.02), (0.030, 0.06), (0.020, 0.075), (0.0185, 0.24), (0.025, 0.25), (0.025, 0.262), (0.017, 0.27), (0.016, 0.37)], P, d, st, h, 14); k.turn([(0.024, 0.255), (0.027, 0.262), (0.027, 0.335), (0.022, 0.345)], P, d, rb, h, 14); k.ball(P + d * 0.41, 0.067, red, h, 18); k.ring(P + d * 0.352, d, 0.030, 0.007, st, h, 16, 5)
    l = k.piece("Lamp", at="Lamp", mat="own", swap=True); k.ball((0.1, -0.15, 0.262), (0.030, 0.030, 0.034), smooth((1, 1, 1)), l, 14); k.turn([(0.040, 0), (0.040, 0.012), (0.032, 0.020)], (0.1, -0.15, 0.234), (0, 0, 1), st, seg=16)

@device("TrashCan", scale=0.85, keep=("Reach Ring",))
def trash_can(k):
    zinc = steel(lin("#97a1af"), 0.34, dirt=0.35, low=0.12); dk = paint(DARK, 0.42, wear=0.5, low=None); st = steel(STEEL, 0.22); rb = rubber(); teal = lit(lin("#33e5d8"), 0.95); hole = dark_hole(); bolt = steel(lin("#c9d0da"), 0.2)
    def art(d, w, h):      # a little cube falling into a bin
        c = (225, 250, 248, 255); d.rounded_rectangle((0, 0, w, h), w * .12, fill=(16, 78, 82, 255)); d.polygon([(w * .28, h * .52), (w * .72, h * .52), (w * .66, h * .88), (w * .34, h * .88)], fill=c); d.rectangle((w * .23, h * .44, w * .77, h * .49), fill=c); d.polygon([(w * .5, h * .10), (w * .62, h * .18), (w * .5, h * .27), (w * .38, h * .18)], fill=c); [d.rectangle((w * x, h * .58, w * (x + .04), h * .82), fill=(16, 78, 82, 255)) for x in (.40, .48, .56)]
    img = picture(art, 128, 128); plate = paint(lin("#10444a"), 0.35, wear=0.2, low=None, pattern=sticker(img, ("x", "z"), (0, 0.30), 0.17, 0.17, ("y", -0.2, -1)))
    prof = [(0.265, 0.03), (0.285, 0.045), (0.288, 0.09), (0.302, 0.10), (0.302, 0.112), (0.290, 0.122), (0.298, 0.39), (0.312, 0.40), (0.312, 0.414), (0.300, 0.424), (0.302, 0.485)]; k.turn(prof, (0, 0, 0), (0, 0, 1), zinc, seg=32); k.turn([(0.29, 0), (0.300, 0.006), (0.300, 0.034), (0.285, 0.045)], (0, 0, 0), (0, 0, 1), rb, seg=32)
    for i in range(16):
        a, p = around(16, 0.296, 0.196)[i]
        if abs(p[1] + 0.29) > 0.035: k.box(p + V(0, 0, 0.256), (0.020, 0.040, 0.25), zinc, 0.008, turn=(0, 0, math.degrees(a)))
    k.turn([(0.300, 0.47), (0.335, 0.478), (0.345, 0.495), (0.345, 0.515), (0.330, 0.530), (0.285, 0.530), (0.262, 0.522), (0.262, 0.50)], (0, 0, 0), (0, 0, 1), dk, seg=36); k.ring((0, 0, 0.523), (0, 0, 1), 0.262, 0.010, teal, seg=36, ring=6)
    k.turn([(0.258, 0.515), (0.21, 0.47), (0.13, 0.42), (0.11, 0.40), (0, 0.40)][::-1], (0, 0, 0), (0, 0, 1), hole, seg=30)
    for i in range(6): a, p = around(6, 0.18)[i]; k.box(p + V(0, 0, 0.468), (0.16, 0.014, 0.045), dk, 0.004, turn=(0, 30, math.degrees(a) + 14))
    for a, p in around(8, 0.312, 0.39): k.bolts([p + V(0, 0, 0.528)], (0, 0, 1), bolt, 0.014, 0.008)
    for s in (-1, 1): k.tube([(s * 0.305, -0.07, 0.36), (s * 0.352, -0.065, 0.352), (s * 0.366, 0, 0.345), (s * 0.352, 0.065, 0.352), (s * 0.305, 0.07, 0.36)], 0.012, st, ring=6, steps=14); [k.box((s * 0.303, y, 0.36), (0.014, 0.05, 0.05), st, 0.006) for y in (-0.07, 0.07)]
    k.box((0, -0.298, 0.30), (0.215, 0.030, 0.215), plate, 0.012); k.bolts([(sx * 0.092, -0.312, 0.30 + sz * 0.092) for sx in (-1, 1) for sz in (-1, 1)], (0, -1, 0), bolt, 0.010, 0.006)

@device("VacuumCleaner", scale=2.0, size=1280, keep=("Drive Ring", "Vacuum Hose"))
def vacuum_cleaner(k):
    red = paint(lin("#e2313c"), 0.16, wear=0.12, dirt=0.15, low=None); dk = paint(lin("#24262e"), 0.4, wear=0.3, low=None); st = steel(lin("#cdd4de"), 0.18, dirt=0.12); rb = rubber(); teal = lit(lin("#33e5d8"), 0.95); hole = dark_hole(); gl = smooth(lin("#16323c"), 0.08, 0.05, bump=0); bolt = steel(lin("#c9d0da"), 0.2); dust = smooth(lin("#7b6a55"), 0.9, 0.3, bump=0.5)
    # the canister (it lies along Y) with a band, a clear dust window on top and louvres at the back
    k.turn([(0, -1.0), (0.10, -0.996), (0.20, -0.985), (0.29, -0.957), (0.36, -0.92), (0.47, -0.80), (0.535, -0.62), (0.55, -0.44), (0.55, 0.22), (0.535, 0.40), (0.47, 0.58), (0.36, 0.70), (0.20, 0.765), (0, 0.78)], (0, 0, 0.605), (0, 1, 0), red, seg=40)
    for y in (-0.46, 0.24): k.ring((0, y, 0.605), (0, 1, 0), 0.553, 0.022, dk, seg=34, ring=6)
    k.ring((0, 0.265, 0.605), (0, 1, 0), 0.551, 0.010, st, seg=34, ring=5); k.box((0, -0.14, 1.135), (0.42, 0.52, 0.07), dk, 0.03); k.box((0, -0.14, 1.172), (0.34, 0.44, 0.03), gl, 0.012); [k.box((0, y, 1.189), (0.30, 0.012, 0.008), st, 0.003) for y in (-0.27, -0.01)]
    for i in range(5): a = math.radians(-28 + i * 14); k.box((0.30 * math.sin(a), -0.955 + 0.10 * abs(math.sin(a)), 0.60 + 0.02), (0.045, 0.06, 0.26), dk, 0.012, turn=(0, 0, 0))
    for s in (-1, 1): k.box((s * 0.545, -0.11, 0.66), (0.03, 0.50, 0.09), dk, 0.014); k.box((s * 0.562, -0.11, 0.66), (0.012, 0.42, 0.035), teal, 0.004)
    # the skirt, wheels and the floor head in front
    k.box((0, -0.11, 0.20), (0.98, 1.58, 0.15), dk, 0.06); k.box((0, -0.11, 0.285), (0.90, 1.44, 0.10), dk, 0.04, taper=0.08); k.box((0, -0.91, 0.20), (0.80, 0.06, 0.09), rb, 0.025)
    for s in (-1, 1):
        for y in (-0.66, 0.44):
            k.turn([(0.09, -0.055), (0.145, -0.055), (0.163, -0.035), (0.165, 0), (0.163, 0.035), (0.145, 0.055), (0.09, 0.055)], (s * 0.55, y, 0.165), (1, 0, 0), rb, seg=24); k.turn([(0.105, 0), (0.105, 0.012), (0.08, 0.020), (0.045, 0.020), (0.04, 0.032), (0, 0.034)], (s * 0.592, y, 0.165), (s, 0, 0), red, seg=20); k.turn([(0.10, 0), (0, 0.001)], (s * 0.508, y, 0.165), (-s, 0, 0), dk, seg=16)
            k.box((s * 0.47, y, 0.30), (0.14, 0.34, 0.09), dk, 0.03)
    k.box((0, 0.88, 0.105), (1.43, 0.33, 0.135), red, 0.05, taper=0.08); k.box((0, 0.88, 0.055), (1.45, 0.345, 0.05), rb, 0.02); k.box((0, 1.050, 0.075), (1.24, 0.022, 0.085), hole, 0.004); k.box((0, 0.875, 0.178), (1.26, 0.055, 0.022), teal, 0.008)
    for x in np.linspace(-0.56, 0.56, 11): k.box((x, 1.054, 0.045), (0.022, 0.03, 0.055), rb, 0.006)
    k.tube([(0, 0.60, 0.40), (0, 0.72, 0.30), (0, 0.82, 0.19)], (0.13, 0.125, 0.12), rb, ring=14, steps=8); [k.ring((0, 0.635 + 0.045 * i, 0.375 - 0.045 * i), (0, 0.72, -0.62), 0.128, 0.012, dk, seg=18, ring=5) for i in range(4)]
    # the hose outlet and the carrying handle
    k.turn([(0.215, -0.02), (0.21, 0.03), (0.165, 0.05), (0.142, 0.06), (0.140, 0.16), (0.155, 0.165), (0.155, 0.195), (0.14, 0.20), (0.112, 0.20), (0.108, 0.17)], (0, 0.165, 1.0), (0, 0, 1), st, seg=26); k.turn([(0.11, 0), (0, 0.001)], (0, 0.165, 1.175), (0, 0, 1), hole, seg=20)
    k.tube([(0, -0.66, 1.02), (0, -0.67, 1.22), (0, -0.63, 1.34), (0, -0.50, 1.385), (0, -0.30, 1.385), (0, -0.18, 1.34), (0, -0.15, 1.24)], 0.048, dk, ring=10, steps=18); k.tube([(0, -0.55, 1.385), (0, -0.25, 1.385)], 0.060, rb, ring=12); [k.ring((0, y, 1.385), (0, 1, 0), 0.058, 0.010, rb, seg=14, ring=5) for y in np.linspace(-0.53, -0.27, 7)]; k.turn([(0.085, 0), (0.08, 0.03), (0.055, 0.05)], (0, -0.655, 1.03), (0, 0, 1), dk, seg=16)
    k.turn([(0.05, 0), (0.05, 0.025), (0.035, 0.035), (0, 0.035)], (0.20, -0.62, 1.055), (0.35, 0, 0.94), teal, seg=16)

@device("VacuumNozzle", scale=0.6, size=512)
def vacuum_nozzle(k):
    st = steel(lin("#d3dae4"), 0.18, dirt=0.12); dk = paint(lin("#24262e"), 0.4, wear=0.3, low=None); rb = rubber(); hole = dark_hole(); teal = lit(lin("#33e5d8"), 0.95)
    k.turn([(0.055, -0.115), (0.077, -0.11), (0.077, 0.20), (0.083, 0.205), (0.083, 0.225), (0.074, 0.23), (0.072, 0.36), (0.077, 0.44)], (0, 0, 0), (0, 1, 0), st, seg=20); k.turn([(0.088, -0.09), (0.092, -0.08), (0.092, 0.07), (0.088, 0.08)], (0, 0, 0), (0, 1, 0), rb, seg=20); [k.ring((0, y, 0), (0, 1, 0), 0.092, 0.006, rb, seg=20, ring=5) for y in np.linspace(-0.07, 0.06, 7)]
    k.turn([(0.085, 0.41), (0.108, 0.43), (0.116, 0.46), (0.116, 0.495), (0.092, 0.497), (0.085, 0.47)], (0, 0, 0), (0, 1, 0), dk, seg=22); k.turn([(0.09, 0), (0, 0.001)], (0, 0.475, 0), (0, 1, 0), hole, seg=18); k.ring((0, 0.432, 0), (0, 1, 0), 0.107, 0.007, teal, seg=22, ring=5); k.box((0, 0.10, 0.092), (0.05, 0.10, 0.03), dk, 0.012); k.box((0, 0.10, 0.110), (0.022, 0.05, 0.012), teal, 0.004)

@device("HuskSource", scale=1.7, keep=("Display",))
def husk_source(k):
    pur = paint(lin("#5b4a8c"), 0.32, wear=0.4, low=0.3); dk = paint(lin("#1f1f27"), 0.42, wear=0.5, low=None); st = steel(STEEL, 0.22); glow = lit(lin("#cc7fff"), 1.0); hole = dark_hole(); bolt = steel(lin("#c9d0da"), 0.2); gl = smooth(lin("#1b1230"), 0.1, 0.05, bump=0)
    k.box((0, 0, 0.03), (1.27, 1.27, 0.06), rubber(), 0.02); k.box((0, 0, 0.065), (1.22, 1.22, 0.05), dk, 0.02); k.box((0, 0, 0.36), (1.06, 1.06, 0.56), pur, 0.03); k.box((0, 0, 0.785), (1.06, 1.06, 0.17), pur, 0.03); k.box((0, 0, 0.67), (1.03, 1.03, 0.10), dk, 0.0); k.box((0, 0, 0.68), (1.085, 1.085, 0.036), glow, 0.010)
    for sx in (-1, 1):
        for sy in (-1, 1): k.box((sx * 0.535, sy * 0.535, 0.485), (0.095, 0.095, 0.83), st, 0.02); k.box((sx * 0.54, sy * 0.54, 0.885), (0.125, 0.125, 0.05), dk, 0.018); k.box((sx * 0.54, sy * 0.54, 0.10), (0.135, 0.135, 0.06), dk, 0.018); [k.bolts([(sx * 0.583, sy * 0.535, z)], (sx, 0, 0), bolt, 0.018, 0.010) for z in (0.30, 0.55)]; [k.bolts([(sx * 0.535, sy * 0.583, z)], (0, sy, 0), bolt, 0.018, 0.010) for z in (0.30, 0.55)]
    for a in range(4):
        R = rot(0, 0, 90 * a); q = lambda x, y, z: tuple(R @ V(x, y, z)); w = lambda x, y, z: (x, y, z) if a % 2 == 0 else (y, x, z)
        k.box(q(0, -0.53, 0.33), w(0.52, 0.04, 0.42), st, 0.018); k.box(q(0, -0.545, 0.33), w(0.44, 0.03, 0.34), hole, 0.004); [k.box(q(0, -0.555, z), w(0.44, 0.016, 0.022), dk, 0.005, turn=(0, 0, 0)) for z in (0.42, 0.36, 0.30, 0.24)]; k.box(q(0, -0.556, 0.485), w(0.40, 0.012, 0.016), glow, 0.003)
        for s in (-1, 1): k.box(q(s * 0.36, -0.533, 0.36), w(0.10, 0.02, 0.34), dk, 0.010); [k.box(q(s * 0.36, -0.545, z), w(0.06, 0.012, 0.014), glow if i == 1 else st, 0.003) for i, z in enumerate((0.27, 0.36, 0.45))]; k.box(q(s * 0.25, -0.535, 0.79), w(0.30, 0.02, 0.07), dk, 0.010)
    k.box((0, 0, 0.895), (0.94, 0.94, 0.05), st, 0.02); k.box((0, 0, 0.918), (0.80, 0.80, 0.02), dk, 0.010); k.turn([(0.30, 0), (0.30, 0.018), (0.25, 0.032), (0.21, 0.035)], (0, 0, 0.922), (0, 0, 1), st, seg=32); k.turn([(0.205, 0), (0.205, 0.030), (0.185, 0.040), (0, 0.040)], (0, 0, 0.935), (0, 0, 1), gl, seg=30); k.ring((0, 0, 0.965), (0, 0, 1), 0.205, 0.012, glow, seg=32, ring=6); k.ring((0, 0, 0.974), (0, 0, 1), 0.10, 0.006, glow, seg=24, ring=5)
    for i in range(4): a = math.pi / 4 + i * math.pi / 2; o = V(math.cos(a), math.sin(a), 0); k.box(o * 0.40 + V(0, 0, 0.94), (0.17, 0.05, 0.035), dk, 0.012, turn=(0, 0, math.degrees(a))); k.ball(o * 0.46 + V(0, 0, 0.962), 0.020, glow, seg=10)

@device("Kiln", scale=2.2, size=1280)
def kiln(k):
    br = bricks(lin("#b9543c"), lin("#7d3225")); br2 = bricks(lin("#8a3a2b"), lin("#5b241b"), size=(0.17, 0.085)); so = stone(lin("#99938a")); iron = steel(lin("#5a5d64"), 0.42, dirt=0.5); hole = smooth((0.014, 0.010, 0.008), 0.95, 0.1, bump=0.2); haz = striped(0.14); fire = lit(lin("#ff7a1c"), 1.0); hot = lit(lin("#ffc04a"), 1.0); coal = smooth(lin("#1c1512"), 0.9, 0.4, bump=1.0); rust = steel(lin("#7b4a35"), 0.6, dirt=0.5)
    for i in range(7):       # the base: big stones
        for s in (-1, 1): k.box((-0.75 + i * 0.25, s * 0.55, 0.06), (0.246, 0.16, 0.13 + 0.008 * (i % 2)), so, 0.022)
    for j in range(4): [k.box((s * 0.80, -0.36 + j * 0.24, 0.06), (0.16, 0.236, 0.132), so, 0.022) for s in (-1, 1)]
    k.box((0, 0, 0.055), (1.5, 1.0, 0.11), so, 0.0); k.box((0, 0, 0.525), (1.35, 1.05, 0.85), br, 0.012)
    for z in (0.31, 0.78): k.box((0, 0, z), (1.385, 1.085, 0.055), iron, 0.010); [k.bolts([(x, s * 0.545, z) for x in (-0.5, 0, 0.5)], (0, s, 0), iron, 0.026, 0.014) for s in (-1, 1)]
    for sx in (-1, 1): [k.box((sx * 0.672, sy * 0.522, 0.53), (0.075, 0.075, 0.84), iron, 0.012) for sy in (-1, 1)]
    k.box((0, 0, 0.955), (1.42, 1.12, 0.06), so, 0.020); k.box((0, 0, 1.03), (1.17, 0.92, 0.13), br2, 0.012); k.box((-0.02, 0, 1.10), (1.21, 0.96, 0.04), so, 0.015); k.box((-0.05, 0, 1.165), (0.86, 0.71, 0.11), br2, 0.012); k.box((-0.05, 0, 1.225), (0.90, 0.75, 0.03), so, 0.012)
    # the mouth on +X: an arch of stones, the fire inside, an iron grate
    k.box((0.672, 0, 0.36), (0.02, 0.56, 0.52), hole, 0.0); mouth = k.piece("Fire Glow", at="Fire Glow"); k.box((0.688, 0, 0.21), (0.012, 0.50, 0.15), fire, 0.004, mouth)
    for y, h_, m in ((-0.18, 0.16, fire), (-0.07, 0.25, hot), (0.05, 0.19, fire), (0.15, 0.24, hot), (0.21, 0.13, fire)): k.turn([(0, -0.02), (0.052, 0.02), (0.058, 0.06), (0.034, 0.60 * h_), (0, h_)], (0.692, y, 0.22), (0, 0, 1), m, mouth, 8)
    for y, r in ((-0.17, 0.055), (-0.06, 0.065), (0.06, 0.06), (0.17, 0.055)): k.tube([(0.70, y - 0.07, 0.175), (0.705, y + 0.07, 0.185)], r * 0.75, coal, ring=7)
    for s in (-1, 1): [k.box((0.700, s * 0.325, 0.155 + i * 0.125), (0.11, 0.115, 0.118), so, 0.020) for i in range(4)]
    for i in range(7): a = math.radians(-66 + i * 22); k.box((0.702, 0.315 * math.sin(a), 0.55 + 0.20 * math.cos(a)), (0.115, 0.125, 0.12), so, 0.018, turn=(-math.degrees(a), 0, 0))
    k.box((0.735, 0, 0.145), (0.05, 0.56, 0.035), iron, 0.010); [k.tube([(0.735, y, 0.14), (0.735, y, 0.255), (0.760, y, 0.275)], 0.010, iron, ring=5) for y in np.linspace(-0.22, 0.22, 6)]
    k.box((1.0, 0, 0.025), (0.60, 0.80, 0.05), so, 0.014); [k.box((1.0, y, 0.052), (0.58, 0.012, 0.004), coal, 0.0) for y in (-0.2, 0.0, 0.2)]; k.box((0.79, 0, 0.056), (0.065, 0.78, 0.012), haz, 0.004); k.box((1.285, 0, 0.05), (0.03, 0.80, 0.03), iron, 0.008)
    # the chimney and the charcoal chute at the back
    k.turn([(0.175, 0), (0.175, 0.06), (0.150, 0.08), (0.142, 0.66), (0.142, 0.72)], (-0.325, 0.225, 1.20), (0, 0, 1), br2, seg=24); k.turn([(0.142, 0), (0.185, 0.02), (0.195, 0.05), (0.195, 0.09), (0.18, 0.11), (0.115, 0.11), (0.11, 0.06)], (-0.325, 0.225, 1.86), (0, 0, 1), so, seg=24); k.turn([(0.115, 0), (0, 0.001)], (-0.325, 0.225, 1.91), (0, 0, 1), hole, seg=18)
    for z in (1.42, 1.68): k.ring((-0.325, 0.225, z), (0, 0, 1), 0.150, 0.012, iron, seg=24, ring=5)
    k.box((-0.80, 0, 0.47), (0.27, 0.47, 0.04), iron, 0.010); [k.box((-0.80, s * 0.215, 0.27), (0.27, 0.04, 0.38), iron, 0.010) for s in (-1, 1)]; k.box((-0.72, 0, 0.28), (0.10, 0.40, 0.36), hole, 0.0); k.box((-0.965, 0, 0.19), (0.36, 0.41, 0.03), rust, 0.008, turn=(0, -14, 0)); [k.box((-0.965, s * 0.215, 0.215), (0.36, 0.03, 0.09), iron, 0.010, turn=(0, -14, 0)) for s in (-1, 1)]
    k.box((-0.945, 0, 0.44), (0.03, 0.44, 0.10), iron, 0.010); k.bolts([(-0.962, y, 0.44) for y in (-0.15, 0, 0.15)], (-1, 0, 0), iron, 0.020, 0.012)

@device("CraftingCube", scale=1.6, size=1280)
def crafting_cube(k):
    st = stone(lin("#75648a"), 0.72, 0.3); st2 = stone(lin("#5b4c6b"), 0.72, 0.3); br = steel(lin("#c89b55"), 0.28, dirt=0.35, metalness=0.6); wood = timber(lin("#9a6b3c"), lin("#5f3d1f")); leather = smooth(lin("#8b2f28"), 0.45, 0.35, bump=0.5); paper = smooth(lin("#f3ead0"), 0.8, 0.12, bump=0.15); edge = smooth(lin("#d9cba6"), 0.85, 0.3, bump=0.6); gold = steel(lin("#f2c64c"), 0.2, dirt=0.15); own = smooth((1, 1, 1))
    k.box((0, 0, 0.5), (0.965, 0.965, 0.965), st2, 0.0)
    for a in range(4):       # each side: a sunk panel between carved slabs, a brass ring round the rune
        R = rot(0, 0, 90 * a); q = lambda x, y, z: tuple(R @ V(x, y, z)); w = lambda x, y, z: (x, y, z) if a % 2 == 0 else (y, x, z)
        k.box(q(0, -0.488, 0.82), w(0.84, 0.026, 0.26), st, 0.014); [k.box(q(s * 0.31, -0.488, 0.32), w(0.23, 0.026, 0.46), st, 0.014) for s in (-1, 1)]; k.box(q(0, -0.488, 0.115), w(0.36, 0.026, 0.05), st, 0.010); k.box(q(0, -0.488, 0.555), w(0.36, 0.026, 0.03), st, 0.008)
        k.ring(q(0, -0.494, 0.35), q(0, -1, 0), 0.158, 0.016, br, seg=28, ring=6); [k.box(q(0.158 * math.cos(b), -0.500, 0.35 + 0.158 * math.sin(b)), w(0.045, 0.02, 0.045), br, 0.008) for b in np.arange(4) * math.pi / 2]
        for s in (-1, 1): k.box(q(s * 0.31, -0.503, 0.32), w(0.10, 0.012, 0.30), st2, 0.006); [k.box(q(s * 0.31, -0.509, z), w(0.05, 0.010, 0.012), br, 0.003) for z in (0.24, 0.32, 0.40)]
        k.box(q(0, -0.503, 0.82), w(0.62, 0.014, 0.12), st2, 0.006); [k.box(q(x, -0.510, 0.82), w(0.035, 0.012, 0.075), br, 0.004, turn=tuple(R @ V(0, 0, 0))) for x in (-0.24, -0.12, 0, 0.12, 0.24)]
    for a in (-1, 1):
        for b in (-1, 1):
            k.box((a * 0.5, b * 0.5, 0.5), (0.078, 0.078, 0.95), wood, 0.014)
            for z in (0.0, 1.0): k.box((a * 0.5, b * 0.5, z + (0.012 if z == 0 else 0)), (0.125, 0.125, 0.125), br, 0.022); k.bolts([(a * 0.563, b * 0.5, z + (0.012 if z == 0 else 0))], (a, 0, 0), gold, 0.022, 0.012); k.bolts([(a * 0.5, b * 0.563, z + (0.012 if z == 0 else 0))], (0, b, 0), gold, 0.022, 0.012)
            k.box((a * 0.5, 0, 0.012 if b < 0 else 1.0), (0.078, 0.95, 0.078), timber(lin("#9a6b3c"), lin("#5f3d1f"), 1), 0.014); k.box((0, a * 0.5, 0.012 if b < 0 else 1.0), (0.95, 0.078, 0.078), timber(lin("#9a6b3c"), lin("#5f3d1f"), 0), 0.014)
    p = k.piece("Rune Band", at="Rune Band", mat="own", swap=True); k.box((0, 0, 0.62), (0.992, 0.992, 0.030), own, 0.008, p)
    for i, d in enumerate(((0, 1), (1, 0), (0, -1), (-1, 0))): p = k.piece(f"Face Rune {i}", at="Face Rune" + ("" if i == 0 else f"#{i + 1}"), mat="own", swap=True); o = V(d[0], d[1], 0); k.turn([(0.125, 0), (0.125, 0.012), (0.088, 0.026), (0, 0.030)], o * 0.488 + V(0, 0, 0.35), tuple(o), own, p, 4, soft=False)
    k.box((0, 0, 1.03), (0.84, 0.84, 0.045), wood, 0.014); k.box((0, 0, 1.056), (0.62, 0.62, 0.012), st2, 0.004); [(k.box((0, s * 0.345, 1.056), (0.76, 0.05, 0.022), br, 0.008), k.box((s * 0.345, 0, 1.056), (0.05, 0.64, 0.022), br, 0.008)) for s in (-1, 1)]; k.ring((0, 0, 1.064), (0, 0, 1), 0.20, 0.010, br, seg=36, ring=5); k.ring((0, 0, 1.064), (0, 0, 1), 0.12, 0.006, br, seg=28, ring=5)
    # the book: every part in its own axes (it floats, turns and opens)
    fit = lambda name, size, at, mat="tex", spot=(0, 0): (k.piece(name, at=at, mat=mat, fit=((2.2 + spot[0], spot[1], 0.5), size)), V(2.2 + spot[0], spot[1], 0.5))
    p, c = fit("Cover", (0.31, 0.425, 0.025), "Back Cover|Front Cover"); k.box(c, (0.318, 0.435, 0.024), leather, 0.008, p); [k.box(c + V(0, s * 0.200, 0), (0.29, 0.012, 0.030), gold, 0.003, p) for s in (-1, 1)]; [k.box(c + V(sx * 0.135, sy * 0.192, 0), (0.05, 0.05, 0.032), gold, 0.007, p) for sx in (-1, 1) for sy in (-1, 1)]
    p, c = fit("Pages", (0.285, 0.391, 0.06), "Left Pages|Pages", spot=(0, 1)); k.box(c, (0.280, 0.386, 0.056), edge, 0.006, p); [k.box(c + V(0, 0, z), (0.285, 0.391, 0.003), paper, 0.0, p) for z in np.linspace(-0.024, 0.024, 7)]; k.box(c + V(0, 0, 0.0285), (0.276, 0.382, 0.004), paper, 0.001, p)
    p, c = fit("Spine", (0.06, 0.06, 0.2125), "Spine", spot=(1, 0)); k.turn([(0.024, -0.216), (0.033, -0.210), (0.033, 0.210), (0.024, 0.216)], c, (0, 0, 1), leather, p, 14); [k.ring(c + V(0, 0, z), (0, 0, 1), 0.033, 0.006, gold, p, 14, 5) for z in (-0.15, -0.05, 0.05, 0.15)]
    p, c = fit("Clasp", (0.03, 0.11, 0.04), "Clasp", spot=(1, 1)); k.box(c, (0.032, 0.085, 0.042), gold, 0.008, p); k.ring(c + V(0.014, 0, 0), (1, 0, 0), 0.016, 0.005, gold, p, 12, 5)
    p, c = fit("Emblem", (0.09, 0.09, 0.005), "Cover Emblem", spot=(2, 0)); k.box(c, (0.09, 0.09, 0.010), gold, 0.004, p); k.turn([(0.03, 0), (0.024, 0.008), (0, 0.010)], c + V(0, 0, -0.004), (0, 0, -1), smooth(lin("#a659ff"), 0.15, 0.1), p, 12)
    p, c = fit("Glyph", (0.12, 0.15, 0.0025), "Glyph", "own", spot=(2, 1)); k.ring(c, (0, 0, 1), 0.055, 0.004, own, p, 24, 4, 0.5) ; k.box(c, (0.012, 0.13, 0.003), own, 0.0, p); [k.box(c + V(0, s * 0.03, 0), (0.07, 0.010, 0.003), own, 0.0, p, (0, 0, s * 25)) for s in (-1, 1)]
