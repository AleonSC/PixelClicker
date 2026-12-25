"""Treasure block: an iron-and-gold bound chest. Part 0 = the chest and its gold, part 1 = the lid (swings open on its back hinge as the block is hit)."""
from common import *
import random

BODY, LID = 0, 1
SEAM = 0.085                       # height of the lid seam
R0 = (0.425, 0.33)                 # lid arc: half depth, rise
rnd = random.Random(7)
pieces = []

# ---------------------------------------------------------------- materials

def wood_material():
    n = Nodes("Wood"); g = n.attr("gc", True); tone = n.attr("tone")
    x, y, z = n.xyz(g)                                       # x runs along the plank
    warp = n.noise(n.vscale(g, (1.6, 5, 5)), 1.0, 2)
    rings = n.math("SINE", n.add(n.mul(y, 95), n.mul(warp, 16)))
    grain = n.noise(n.vscale(g, (5, 75, 75)), 1.0, 5, 0.62)
    fine = n.noise(n.vscale(g, (14, 260, 260)), 1.0, 2, 0.6)
    knots = n.range(n.voronoi(n.vscale(g, (3.2, 9, 9)), 1.0), 0.0, 0.16, 1, 0)
    wear = n.attr("wear")
    f = n.add(n.mul(grain, 0.75), n.add(n.mul(rings, 0.10), n.mul(fine, 0.18)))
    c = n.ramp(f, [(0.18, (0.040, 0.0125, 0.0045)), (0.42, (0.135, 0.047, 0.0155)), (0.62, (0.255, 0.098, 0.033)), (0.86, (0.40, 0.18, 0.070))])
    c = n.mix(c, n.mix(c, (0.55, 0.26, 0.10), 0.75, "MULTIPLY"), knots)
    c = n.mix(c, n.ramp(tone, [(0, (0.62, 0.58, 0.56)), (0.5, (1, 1, 1)), (1, (1.42, 1.28, 1.12))]), 1.0, "MULTIPLY")
    c = n.mix(c, (0.52, 0.27, 0.115), n.mul(wear, n.range(n.noise(g, 28, 4), 0.38, 0.62, 0.15, 0.85)))      # rubbed edges show paler wood
    h = n.add(n.add(n.mul(grain, 0.6), n.mul(fine, 0.35)), n.mul(rings, 0.05))
    return n.done(c, 0.0, n.range(grain, 0.2, 0.8, 0.44, 0.66), normal=n.bump(h, 0.85, 0.010))

def metal_material(name, dark, mid, light, hammered=1.0, rough=(0.2, 0.42), metal=0.85):
    n = Nodes(name); p = n.pos(); wear = n.attr("wear")
    dents = n.voronoi(p, 34, "SMOOTH_F1"); blot = n.noise(p, 9, 5, 0.6); scr = n.noise(n.vscale(p, (9, 9, 120)), 1.0, 2)
    f = n.add(n.mul(blot, 0.75), n.mul(wear, 0.42))
    c = n.ramp(f, [(0.22, dark), (0.46, mid), (0.78, light)])
    r = n.range(n.add(blot, n.mul(scr, 0.25)), 0.35, 0.85, rough[1], rough[0])
    return n.done(c, metal, r, normal=n.bump(n.add(n.mul(dents, 0.8 * hammered), n.mul(scr, 0.06)), 0.55, 0.012))

def gem_material(name, deep, mid, hot):
    n = Nodes(name); p = n.pos(); face = n.attr("tone")
    c = n.mix(n.ramp(face, [(0, deep), (0.5, mid), (1, hot)], "LINEAR"), (1, 1, 1), 0.0)
    return n.done(c, 0.1, 0.08, emit=n.mix(c, (0, 0, 0), 0.72))

def coin_material():
    n = Nodes("Coin"); p = n.pos(); tone = n.attr("tone"); blot = n.noise(p, 14, 3); x, y, face = n.xyz(n.attr("gc", True))
    ax, ay = n.math("ABSOLUTE", x), n.math("ABSOLUTE", y); sq = n.math("MAXIMUM", ax, ay); rad = n.math("SQRT", n.add(n.mul(x, x), n.mul(y, y)))
    stamp = n.mul(n.range(sq, 0.38, 0.44, 1, 0), face); rim = n.mul(n.range(rad, 0.74, 0.82), face); groove = n.mul(n.sub(n.range(sq, 0.38, 0.44, 1, 0), n.range(sq, 0.26, 0.32, 1, 0)), face)
    c = n.ramp(n.add(n.mul(tone, 0.75), n.mul(blot, 0.3)), [(0.15, (0.44, 0.17, 0.014)), (0.5, (0.86, 0.43, 0.045)), (0.9, (1.0, 0.72, 0.20))])
    c = n.mix(c, (1.0, 0.82, 0.36), n.mul(n.add(stamp, rim), 0.55)); c = n.mix(c, (0.32, 0.11, 0.006), n.mul(groove, 0.45))
    return n.done(c, 0.6, 0.26, emit=n.mix(c, (1.0, 0.42, 0.05), 0.35), normal=n.bump(n.add(n.add(stamp, rim), n.mul(blot, 0.2)), 0.8, 0.004))

def flat_material(name, color, rough=0.9):
    n = Nodes(name); return n.done(color, 0.0, rough)

# ---------------------------------------------------------------- building blocks

def finish(ob, part, gc=None, tone=0.5, wear=None):
    nv = len(ob.data.vertices)
    set_attr(ob, "part", np.full(nv, part)); set_attr(ob, "tone", np.full(nv, tone) if np.isscalar(tone) else tone)
    set_attr(ob, "gc", np.zeros((nv, 3)) if gc is None else gc, "FLOAT_VECTOR")
    set_attr(ob, "wear", np.zeros(nv) if wear is None else wear)
    pieces.append(ob); return ob

def bevel_box(size, bevel=0.008, segments=2, cuts=(1, 1, 1)):
    """A bevelled box as (vertices, faces, wear): wear is 1 on the bevels."""
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts: v.co = (v.co.x * size[0], v.co.y * size[1], v.co.z * size[2])
    if max(cuts) > 1:
        for ax, c in enumerate(cuts):
            for k in range(1, c):
                pos = [0, 0, 0]; no = [0, 0, 0]; pos[ax] = -size[ax] / 2 + size[ax] * k / c; no[ax] = 1
                bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=pos, plane_no=no)
    edges = [e for e in bm.edges if len(e.link_faces) == 2 and e.link_faces[0].normal.dot(e.link_faces[1].normal) < 0.5]
    bmesh.ops.bevel(bm, geom=edges, offset=min(bevel, min(size) * 0.3), segments=segments, profile=0.6, affect="EDGES")
    bm.verts.ensure_lookup_table()
    v = np.array([x.co[:] for x in bm.verts]); f = [[x.index for x in q.verts] for q in bm.faces]
    half = np.array(size) / 2; near = (half - np.abs(v) < min(bevel, min(size) * 0.3) * 0.75).sum(1)
    bm.free(); return v, f, (near >= 2).astype(float)

def plank(center, size, part, mat, along=0, curve=None, cuts=1, tone=None):
    """A plank: 'along' = the axis the grain follows. curve(v) bends the finished vertices."""
    cc = [1, 1, 1]; cc[along] = cuts
    v, f, w = bevel_box(size, 0.0075, 1, cc)
    off = np.array([rnd.uniform(-9, 9) for _ in range(3)])
    order = [along] + [a for a in range(3) if a != along]
    gc = v[:, order] + off
    v = v * (1 + 0.0) + np.array(center)
    if curve: v = curve(v)
    return finish(new_mesh("plank", v, f, mat), part, gc, rnd.uniform(0.15, 0.9) if tone is None else tone, w)

def block(center, size, part, mat, bevel=0.007, curve=None, cuts=(1, 1, 1), rot=None):
    v, f, w = bevel_box(size, bevel, 1, cuts)
    if rot is not None: v = v @ np.array(rot).T
    v = v + np.array(center)
    if curve: v = curve(v)
    return finish(new_mesh("block", v, f, mat), part, wear=w)

def lathe(profile, center, axis, part, mat, seg=12, tone=0.5, spin=0.0):
    ob = lathe_mesh(profile, center, axis, mat, seg, spin); return finish(ob, part, tone=tone, wear=np.full(len(ob.data.vertices), 0.5))

def rivet(p, axis, part, mat, r=0.0135): return lathe([(r * 1.18, 0), (r * 0.84, r * 0.60), (0, r * 0.88)], p, axis, part, mat, 7)

def torus_arc(center, R, r, a0, a1, u, w, part, mat, seg=16, ring=8):
    u, w = np.array(u, float), np.array(w, float); ax = np.cross(u, w); vs, fs = [], []
    closed = abs(a1 - a0) >= 359.9; cnt = seg if closed else seg + 1
    for i in range(cnt):
        t = math.radians(a0 + (a1 - a0) * i / seg); d = math.cos(t) * u + math.sin(t) * w
        for k in range(ring):
            q = 2 * math.pi * k / ring
            vs.append(np.array(center) + d * (R + r * math.cos(q)) + ax * r * math.sin(q))
    for i in range(cnt if closed else cnt - 1):
        for k in range(ring):
            a, b = i * ring, ((i + 1) % cnt) * ring; k2 = (k + 1) % ring
            fs.append((a + k, a + k2, b + k2, b + k))
    ob = new_mesh("torus", vs, fs, mat)
    bm = bmesh.new(); bm.from_mesh(ob.data)
    if not closed: bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(ob.data); bm.free()
    return finish(ob, part, wear=np.full(len(vs), 0.5))

# ---------------------------------------------------------------- the lid's arc

def arc_point(s, lift=0.0):
    """s = -1 (front edge) .. 1 (back edge) over the lid; returns (y, z) and the outward normal. A flattened barrel, so the block still reads as a cube from above."""
    t = s * math.pi / 2; e = 0.62
    f = lambda q: (R0[0] * math.copysign(abs(math.sin(q)) ** e, math.sin(q)), SEAM + 0.075 + (R0[1] - 0.075) * abs(math.cos(q)) ** e)
    y, z = f(t); y1, z1 = f(max(-math.pi / 2, t - 0.02)); y2, z2 = f(min(math.pi / 2, t + 0.02))
    nl = math.hypot(z1 - z2, y2 - y1) or 1; ny, nz = (z1 - z2) / nl, (y2 - y1) / nl
    return y + ny * lift, z + nz * lift, ny, nz

# the arc walked at even steps (the formula above bunches up at the corners)
_S = np.linspace(-1, 1, 1601); _P = np.array([arc_point(s)[:2] for s in _S]); _L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(_P, axis=0), axis=1))])
ARC = _L[-1]
def arc_at(d, lift=0.0): return arc_point(float(np.interp(d, _L, _S)), lift)

def bend(v):
    """Vertices given as (x, distance along the arc, lift) are laid onto the lid."""
    out = np.empty_like(v)
    for i, (x, d, h) in enumerate(v):
        if d < 0: y, z, ny, nz = arc_at(0); out[i] = (x, y + ny * h, z + d + nz * h)
        elif d > ARC: y, z, ny, nz = arc_at(ARC); out[i] = (x, y + ny * h, z - (d - ARC) + nz * h)
        else: y, z, ny, nz = arc_at(d, h); out[i] = (x, y, z)
    return out

# ---------------------------------------------------------------- build

def build():
    reset(); ALL.clear(); pieces.clear()
    wood = wood_material()
    gold = metal_material("Gold", (0.33, 0.13, 0.014), (0.86, 0.45, 0.065), (1.0, 0.74, 0.27), 0.8, (0.18, 0.38), 0.82)
    iron = metal_material("Iron", (0.030, 0.031, 0.038), (0.085, 0.088, 0.105), (0.26, 0.27, 0.30), 1.2, (0.30, 0.52), 0.7)
    gem = gem_material("Gem", (0.0, 0.055, 0.16), (0.0, 0.32, 0.62), (0.35, 0.90, 1.0))
    ruby = gem_material("Ruby", (0.16, 0.0, 0.012), (0.62, 0.012, 0.03), (1.0, 0.25, 0.22))
    leaf = gem_material("Emerald", (0.0, 0.08, 0.02), (0.01, 0.42, 0.11), (0.35, 1.0, 0.45))
    coin = coin_material(); dark = flat_material("Dark", (0.006, 0.004, 0.003)); inner = flat_material("Inside", (0.075, 0.03, 0.012), 0.8)
    X = 0.437; bottom = -0.455

    # body: four planks a side, corner posts, base and rim bands
    rows = [(-0.375, 0.128), (-0.245, 0.124), (-0.118, 0.122), (0.007, 0.120)]
    for zc, h in rows:
        j = lambda: rnd.uniform(-0.004, 0.003)
        plank((0, -X + 0.02 + j(), zc), (0.86, 0.045, h - 0.006), BODY, wood, 0)
        plank((0, X - 0.02 + j(), zc), (0.86, 0.045, h - 0.006), BODY, wood, 0)
        plank((-X + 0.02 + j(), 0, zc), (0.045, 0.80, h - 0.006), BODY, wood, 1)
        plank((X - 0.02 + j(), 0, zc), (0.045, 0.80, h - 0.006), BODY, wood, 1)
    plank((0, 0, bottom + 0.012), (0.86, 0.86, 0.03), BODY, wood, 0, tone=0.2)
    for i in range(5): plank((0, -0.35 + i * 0.175, bottom - 0.004), (0.86, 0.168, 0.02), BODY, wood, 0, tone=0.25 + 0.1 * (i % 3))
    # the back wall behind the boards, seen when the lid is open
    for sx, sy, lx, ly in ((0, 1, 0.80, 0.02), (0, -1, 0.80, 0.02), (1, 0, 0.02, 0.80), (-1, 0, 0.02, 0.80)):
        block((sx * 0.392, sy * 0.392, -0.02), (lx, ly, 0.17), BODY, inner, 0.003)

    O = 0.452
    for sx in (-1, 1):
        for sy in (-1, 1):
            block((sx * (O - 0.034), sy * O, -0.19), (0.092, 0.036, 0.52), BODY, gold, 0.008)
            block((sx * O, sy * (O - 0.034), -0.19), (0.036, 0.092, 0.52), BODY, gold, 0.008)
            block((sx * (O - 0.030), sy * (O - 0.030), -0.4675), (0.118, 0.118, 0.065), BODY, gold, 0.012)       # feet
            for z in (-0.32, -0.19, -0.06):
                rivet((sx * (O - 0.046), sy * (O + 0.018), z), (0, sy, 0), BODY, iron); rivet((sx * (O + 0.018), sy * (O - 0.046), z), (sx, 0, 0), BODY, iron)
    for z, h in ((-0.408, 0.066), (SEAM - 0.033, 0.054)):
        for sy in (-1, 1): block((0, sy * (O - 0.002), z), (0.86, 0.034, h), BODY, iron, 0.007)
        for sx in (-1, 1): block((sx * (O - 0.002), 0, z), (0.034, 0.86, h), BODY, iron, 0.007)
    # straps down the front and back
    for x in (-0.205, 0.205):
        for sy in (-1, 1):
            block((x, sy * (O + 0.004), -0.19), (0.074, 0.034, 0.50), BODY, gold, 0.008)
            for z in (-0.405, -0.295, -0.185, -0.075, 0.045): rivet((x, sy * (O + 0.021), z), (0, sy, 0), BODY, iron if z not in (-0.405, 0.045) else gold)

    # lid: staves over the arc, iron rims, gold end hoops and two straps running over the top
    n_st = 9; w = ARC / n_st
    for i in range(n_st):
        d = w * (i + 0.5)
        plank((0, d, -0.020 + rnd.uniform(-0.003, 0.003)), (0.86, w - 0.006, 0.040), LID, wood, 0, bend)
    y0 = R0[0]
    for sy in (-1, 1): plank((0, sy * (y0 - 0.020), SEAM + 0.047), (0.86, 0.040, 0.070), LID, wood, 0)
    for sx in (-1, 1):                                                    # the end walls: upright boards cut to the arc
        nb = 6
        for k in range(nb):
            ya, yb = -0.395 + 0.79 * k / nb + 0.003, -0.395 + 0.79 * (k + 1) / nb - 0.003
            top = lambda y: np.interp(y, _P[:, 0], _P[:, 1]) - 0.018
            def shape(v, ya=ya, yb=yb):
                v = v.copy(); k = (v[:, 2] + 0.5); v[:, 2] = SEAM + 0.012 + k * (top(v[:, 1]) - SEAM - 0.012); return v
            plank((sx * 0.415, (ya + yb) / 2, 0), (0.038, yb - ya, 1.0), LID, wood, 2, shape, cuts=1)
        hoop = lambda x, width, th, mat: block((x, ARC / 2, th), (width, ARC, 0.032), LID, mat, 0.007, bend, (1, 20, 1))
        hoop(sx * 0.4275, 0.090, 0.012, gold); hoop(sx * 0.205, 0.074, 0.012, gold)
        for sy in (-1, 1):                                                # the straps' and hoops' straight feet down to the seam
            for x, wd in ((sx * 0.4275, 0.090), (sx * 0.205, 0.074)): block((x, sy * (y0 + 0.012), SEAM + 0.046), (wd, 0.032, 0.080), LID, gold, 0.007)
        # hoop faces on the side: a gold rim following the arc
        steps = np.linspace(0.0, ARC, 21); vs, fs = [], []
        for d in steps:
            for lift in (0.026, -0.052):
                y, z, _, _ = arc_at(d, lift)
                for xx in (0.437, 0.4715): vs.append((sx * xx, y, max(z, SEAM + 0.055)))
        for i in range(len(steps) - 1):
            a, b = i * 4, i * 4 + 4
            for q in ((0, 1), (1, 3), (3, 2)): fs.append((a + q[0], a + q[1], b + q[1], b + q[0]))
        ob = new_mesh("rim", vs, fs, gold, smooth=False); bm = bmesh.new(); bm.from_mesh(ob.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.normal_update(); s = sum(f.normal.x * f.calc_area() for f in bm.faces)
        if s * sx < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces)
        bm.to_mesh(ob.data); bm.free(); finish(ob, LID, wear=np.full(len(vs), 0.35))
        for d in np.linspace(0.05, ARC - 0.05, 9):
            y, z, ny, nz = arc_at(d, 0.028); rivet((sx * 0.4275, y, z), (0, ny, nz), LID, iron)
            if min(abs(d - q) for q in (ARC / 2,)) > 0.001: rivet((sx * 0.205, y, z), (0, ny, nz), LID, iron, 0.0115)
            y, z, ny, nz = arc_at(d, -0.014); rivet((sx * 0.4715, y, z), (sx, 0, 0), LID, iron, 0.011)
        block((sx * (O - 0.002), 0, SEAM + 0.028), (0.036, 0.90, 0.050), LID, iron, 0.007)
        for y in (-0.42, 0.42): block((sx * (O - 0.0), y, SEAM + 0.040), (0.040, 0.092, 0.078), LID, gold, 0.008)
    for sy in (-1, 1): block((0, sy * (O - 0.004), SEAM + 0.028), (0.87, 0.034, 0.050), LID, iron, 0.007)

    # the lid's crest: a square cut gem in a gold setting, right in the middle (the player looks straight down on it)
    top = arc_at(ARC / 2)[1]
    block((0, 0, top + 0.010), (0.235, 0.235, 0.030), LID, gold, 0.010)
    block((0, 0, top + 0.022), (0.185, 0.185, 0.026), LID, iron, 0.006)
    for sx in (-1, 1):
        for sy in (-1, 1):
            rivet((sx * 0.100, sy * 0.100, top + 0.024), (0, 0, 1), LID, gold, 0.0135)
            block((sx * 0.058, sy * 0.058, top + 0.042), (0.036, 0.036, 0.032), LID, gold, 0.010, rot=[[math.cos(.785), -math.sin(.785), 0], [math.sin(.785), math.cos(.785), 0], [0, 0, 1]])
    cut_gem((0, 0, top + 0.030), 0.066, 0.040, LID, gem)

    # lock: a plate on the body, a hasp from the lid
    fy = -(O + 0.012)
    block((0, fy - 0.004, -0.045), (0.170, 0.030, 0.190), BODY, gold, 0.012)
    block((0, fy - 0.015, -0.045), (0.128, 0.026, 0.146), BODY, iron, 0.008)
    lathe([(0.044, 0), (0.044, 0.010), (0.034, 0.014), (0.028, 0.010), (0, 0.010)], (0, fy - 0.026, -0.036), (0, -1, 0), BODY, gold, 16)
    kz = -0.036; ky = fy - 0.0372
    circle = [(0.0115 * math.cos(t), ky, kz + 0.006 + 0.0115 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 13)[:-1]]
    finish(new_mesh("key", circle, [list(range(12))], dark), BODY)
    finish(new_mesh("slot", [(-0.0045, ky, kz + 0.002), (-0.009, ky, kz - 0.022), (0.009, ky, kz - 0.022), (0.0045, ky, kz + 0.002)], [(0, 1, 2, 3)], dark), BODY)
    block((0, fy - 0.004, SEAM + 0.046), (0.110, 0.036, 0.100), LID, gold, 0.011)
    block((0, fy - 0.024, SEAM - 0.012), (0.060, 0.020, 0.070), LID, gold, 0.007)
    rivet((0, fy - 0.022, SEAM + 0.062), (0, -1, 0), LID, iron, 0.017)
    for sx in (-1, 1):
        for z in (-0.122, 0.032): rivet((sx * 0.069, fy - 0.019, z), (0, -1, 0), BODY, iron, 0.010)

    # ring handles on the sides, hinges on the back
    for sx in (-1, 1):
        block((sx * (O - 0.002), 0, -0.135), (0.030, 0.150, 0.066), BODY, gold, 0.009)
        torus_arc((sx * (O + 0.022), 0, -0.155), 0.066, 0.0115, 180, 360, (0, 1, 0), (0, 0, 1), BODY, iron, 14, 7)
        for y in (-0.066, 0.066): lathe([(0.018, 0), (0.018, 0.028), (0.011, 0.034), (0, 0.034)], (sx * (O + 0.004), y, -0.150), (sx, 0, 0), BODY, gold, 10)
    for x in (-0.205, 0.205): lathe([(0, -0.052), (0.021, -0.052), (0.024, -0.046), (0.024, 0.046), (0.021, 0.052), (0, 0.052)], (x, O + 0.014, SEAM), (1, 0, 0), BODY, iron, 10)

    treasure(coin, gem, ruby, leaf)
    return pieces

def cut_gem(c, r, h, part, mat, turn=0.0):
    """A square step-cut gem, flat shaded; each facet gets its own brightness (tone) so it sparkles even in dull light."""
    prof = [(1.0, 0.0), (1.0, 0.30), (0.74, 0.78), (0.52, 1.0)]; vs, fs, tones = [], [], []
    octo = []
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2 + turn
        for d in (-0.20, 0.20): octo.append((math.cos(a + d), math.sin(a + d)))
    rings = [[(c[0] + x * r * q * 1.32, c[1] + y * r * q * 1.32, c[2] + z * h) for x, y in octo] for q, z in prof]
    shade = random.Random(3)
    for A, B, b in zip(rings, rings[1:], (0.15, 0.45, 0.65)):
        for k in range(8):
            i = len(vs); vs += [A[k], A[(k + 1) % 8], B[(k + 1) % 8], B[k]]; fs.append((i, i + 1, i + 2, i + 3)); tones += [min(1, max(0, b + shade.uniform(-0.28, 0.3)))] * 4
    i = len(vs); vs += rings[-1]; fs.append(tuple(range(i, i + 8))); tones += [0.75, 0.9, 0.62, 0.5, 0.42, 0.55, 0.62, 0.85]
    return finish(new_mesh("gem", vs, fs, mat, smooth=False), part, tone=np.array(tones))

def coin_piece(p, ax, r, mat, tone, spin):
    """A coin; gc = where on its face a point lies (-1..1), so the material can stamp a rim and the game's square pixel on it."""
    ob = lathe_mesh([(r, -0.002), (r, 0.0085), (r * 0.90, 0.0108), (0, 0.0108)], p, ax, mat, 11, spin); v = coords(ob) - np.array(p); ax = np.array(ax)
    u = np.cross(ax, [0.3, 0.9, 0.1]); u /= np.linalg.norm(u); w = np.cross(ax, u)
    return finish(ob, BODY, np.stack([v @ u / r, v @ w / r, np.ones(len(v))], 1), tone, np.full(len(v), 0.5))

def treasure(coin, gem, ruby, leaf):
    """The heap inside: a mounded bed of gold with coins, cut gems and little loose pixels (cubes) on top."""
    N = 22; g = np.linspace(-0.385, 0.385, N); vs, fs = [], []
    hill = lambda x, y: 0.050 + 0.105 * math.exp(-((x / 0.27) ** 2 + ((y + 0.03) / 0.25) ** 2)) + 0.014 * math.sin(x * 31 + y * 17) * math.cos(y * 27)
    for y in g:
        for x in g: vs.append((x, y, hill(x, y) - 0.012))
    for j in range(N - 1):
        for i in range(N - 1): a = j * N + i; fs.append((a, a + 1, a + N + 1, a + N))
    t = [0.12 + 0.35 * rnd.random() for _ in vs]
    finish(new_mesh("bed", vs, fs, coin), BODY, tone=np.array(t))
    spots = []
    for _ in range(4000):
        if len(spots) >= 84: break
        x, y = rnd.uniform(-0.345, 0.345), rnd.uniform(-0.345, 0.345)
        if all((x - a) ** 2 + (y - b) ** 2 > 0.050 ** 2 for a, b in spots): spots.append((x, y))
    special = {5: ruby, 14: leaf, 23: gem, 37: ruby, 52: gem, 66: leaf, 80: ruby}
    for i, (x, y) in enumerate(spots):
        e = 0.01; nx, ny = -(hill(x + e, y) - hill(x - e, y)) / (2 * e), -(hill(x, y + e) - hill(x, y - e)) / (2 * e)
        ax = np.array([nx * 0.8 + rnd.uniform(-0.42, 0.42), ny * 0.8 + rnd.uniform(-0.42, 0.42), 1.0]); ax /= np.linalg.norm(ax); z = hill(x, y)
        if i in special:
            if i % 2: cut_gem((x, y, z - 0.004), 0.034, 0.034, BODY, special[i], rnd.uniform(0, 1.5))
            else:     # a loose pixel: the game's own little cube
                a = rnd.uniform(0, 1.5); b = rnd.uniform(0.2, 0.6); ca, sa, cb, sb = math.cos(a), math.sin(a), math.cos(b), math.sin(b)
                R = np.array([[ca, -sa, 0], [sa, ca, 0], [0, 0, 1]]) @ np.array([[1, 0, 0], [0, cb, -sb], [0, sb, cb]])
                v, f, w = bevel_box((0.056, 0.056, 0.056), 0.006, 1); finish(new_mesh("pixel", v @ R.T + np.array((x, y, z + 0.014)), f, special[i]), BODY, tone=np.clip(0.55 + v[:, 2] * 9, 0, 1))
        else:
            r = rnd.uniform(0.036, 0.046); coin_piece((x, y, z), ax, r, coin, rnd.uniform(0.2, 1.0), rnd.uniform(0, 1.5))

PARTS = [Part(), Part(pivot=(0, 0.466, SEAM), axis=(1, 0, 0), angle=-56, start=0.0, end=1.0)]

def look_weight(f):
    c = f.calc_center_median(); inside = abs(c.x) < 0.40 and abs(c.y) < 0.40
    return 0.4 if c.z < -0.44 else 0.5 if (inside and abs(f.normal.z) < 0.2) else 1.0

if __name__ == "__main__":
    size = int(os.environ.get("BAKE", "2048"))
    build(); low = join(pieces, "Chest"); print("triangles", tri_count(low))
    drop_hidden(low, PARTS, (0.0, 0.5, 1.0))
    activate(low); bpy.ops.object.shade_smooth_by_angle(angle=math.radians(62))
    modify(low, "WEIGHTED_NORMAL", keep_sharp=True, weight=80)                      # flat faces stay flat, the bevels catch the light
    print("triangles", tri_count(low), flush=True)
    unwrap(low, 0.0015, 66); weight_uvs(low, look_weight, 0.0015)
    maps = bake(low, None, size)
    rest = coords(low)
    pose(low, PARTS, 1.0, rest); ao_open = bake_ao(low, size // 2, 48, 0.22)
    pose(low, PARTS, 0.0, rest); ao_shut = bake_ao(low, size // 2, 48, 0.22)
    ao = np.where(ao_shut < 0.12, ao_open, np.minimum(1, ao_shut * 0.7 + ao_open * 0.3))   # the outside keeps the shut chest's shadows, the treasure the open one's
    save_maps("Treasure", maps, ao, size, 0.85, 0.5, 0.9)
    export(low, "Treasure", PARTS, (0.35, 1.6))
    if os.environ.get("SAVE_BLEND"): bpy.ops.wm.save_as_mainfile(filepath=os.environ["SAVE_BLEND"], compress=True)
