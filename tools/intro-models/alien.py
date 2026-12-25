"""The studio intro's cube alien -> Assets/Resources/IntroModels/Alien.*. Rest pose: feet on z 0, facing -Y (the camera). Its right hand is at -X.
Arms, legs and antennae are bendy tubes drawn from the performance (show.py), so they are not modelled here. NODES = what show.py poses."""
from rig import *

# ---------------------------------------------------------------- the body's shape (a soft cube)
A, B, C, ZC, POW = 0.27, 0.225, 0.25, 0.39, 4.2
BODY_PIVOT = (0, 0, 0.14)
EYE_X, EYE_Y, EYE_Z, EYE_R = 0.100, -0.192, 0.462, 0.080
SKIN = lin("#58d65c")

def heavy(z): return 1 + 0.07 * np.clip(-(z - ZC) / C, 0, 1)                      # (a touch wider at the bottom)

def front(x, z, lift=0.0):
    """The y of the body's front at (x, z), 'lift' in front of it."""
    k = heavy(z); inside = 1 - np.abs(x / (A * k)) ** POW - np.abs((z - ZC) / C) ** POW
    return -B * k * np.clip(inside, 0, 1) ** (1 / POW) - lift

def body_mesh(mat, n=26):
    verts, index, faces = [], {}, []
    def vert(d):
        key = tuple(np.round(d, 5))
        if key not in index:
            u = d / np.linalg.norm(d); t = 1 / np.sum(np.abs(u / [A, B, C]) ** POW) ** (1 / POW); p = u * t + [0, 0, ZC]
            p[:2] *= heavy(p[2]); index[key] = len(verts); verts.append(p)
        return index[key]
    g = np.tan(np.linspace(-1, 1, n + 1) * math.pi / 4)                            # (even steps over the sphere)
    for axis in range(3):
        for side in (-1, 1):
            ids = [[vert(np.insert(np.array([g[i], g[j]]), axis, side)) for j in range(n + 1)] for i in range(n + 1)]
            flip = (side > 0) != (axis != 1)
            for i in range(n):
                for j in range(n):
                    f = (ids[i][j], ids[i + 1][j], ids[i + 1][j + 1], ids[i][j + 1])
                    faces.append(f[::-1] if flip else f)
    ob = new_mesh("body", verts, faces, mat); fix_normals(ob); return ob

# ---------------------------------------------------------------- materials

def skin():
    n = M("Skin"); x, y, z = n.x, n.y, n.z; blot = n.fbm(9, 4, 0.6); pores = n.fbm(70, 2, 0.6)
    c = n.ramp(n.add(n.range(z, 0.14, 0.66, 0, 1, False), n.mul(n.sub(blot, 0.5), 0.45)), [(0.0, lin("#3fbf62")), (0.45, SKIN), (1.0, lin("#86e84f"))])
    def dist(ax, az, sx=1.0, sz=1.0, mirror=True):
        dx = n.mul(n.sub(n.abs(x) if mirror else x, ax), sx); dz = n.mul(n.sub(z, az), sz)
        return n.math("SQRT", n.add(n.mul(dx, dx), n.mul(dz, dz)))
    face = n.range(y, -0.10, -0.16)                                                # (1 on the front)
    belly = n.mul(n.range(dist(0.0, 0.205, 1.0, 1.7, False), 0.14, 0.11), face)
    c = n.mix(c, lin("#c9f59a"), belly)
    cheek = n.mul(n.range(dist(0.180, 0.368, 1.0, 1.5), 0.062, 0.012), face)
    c = n.mix(c, lin("#ff7f8f"), n.mul(cheek, 0.8))
    spots = n.mul(n.range(n.voronoi(n.p, 13), 0.24, 0.30, 1, 0), n.sat(n.add(n.range(y, -0.02, 0.10), n.range(z, 0.56, 0.62))))
    c = n.mix(c, lin("#2f9e54"), n.mul(spots, 0.85))
    return n.done(c, 0.0, n.add(0.36, n.mul(blot, 0.16)), normal=n.bump(n.add(n.mul(pores, 0.6), n.mul(spots, -0.8)), 0.14, 0.004))

def eyeball():
    n = M("EyeWhite"); d = n.math("SQRT", n.add(n.mul(n.x, n.x), n.mul(n.z, n.z)))
    c = n.ramp(n.range(d, 0.02, 0.078, 0, 1, False), [(0.45, lin("#ffffff")), (1.0, lin("#b9c6e8"))])
    return n.done(c, 0.0, 0.10, emit=n.mix((0, 0, 0), c, 0.10))

def iris():
    """gc = direction from the eye's middle: the angle off 'straight ahead' picks pupil, iris and its dark rim."""
    n = M("Iris"); side = n.math("SQRT", n.add(n.mul(n.x, n.x), n.mul(n.z, n.z))); a = n.math("ARCTAN2", side, n.mul(n.y, -1.0))
    low = n.range(n.z, 0.35, -0.45)
    ring = n.mix(lin("#3a1d8f"), lin("#1fd6c8"), low); ring = n.tint(ring, n.fbm(9, 3), 0.75, 1.3)
    c = n.mix(lin("#0a0614"), ring, n.range(a, 0.30, 0.34)); c = n.mix(c, lin("#160a3a"), n.range(a, 0.54, 0.58))
    return n.done(c, 0.0, 0.08, emit=n.mix((0, 0, 0), c, 0.22))

def flat(name, color, rough=0.45, glow=0.0, metalness=0.0):
    n = M(name); return n.done(color, metalness, rough, shade(color, glow) if glow else (0, 0, 0))

def shade(c, f): return tuple(min(1.0, v * f) for v in c)

def lid_material():
    """gc = (across -1..1, down the lid 0..1): a lash line along the rim."""
    n = M("Lid"); c = n.mix(SKIN, lin("#1c5c33"), n.range(n.y, 0.035, 0.075, 1, 0))
    return n.done(c, 0.0, 0.4)

def boot_material():
    n = M("Boot"); blot = n.fbm(16, 4); c = n.tint(lin("#ff7a1f"), blot, 0.85, 1.12)
    c = n.mix(c, lin("#ffe9c9"), n.range(n.abs(n.sub(n.z, 0.066)), 0.006, 0.009, 1, 0))
    return n.done(c, 0.05, 0.3, normal=n.bump(n.fbm(60, 2), 0.15, 0.003))

# ---------------------------------------------------------------- pieces

def sphere_patch(centre, r, mat, psi, phi0, phi1, nx=20, ny=16):
    """Part of a sphere round a side-to-side axis: psi = half width (degrees), phi = 0 ahead (-Y), 90 up. Returns (object, (across, down))."""
    vs, gc, fs = [], [], []
    for j in range(ny + 1):
        ph = math.radians(phi0 + (phi1 - phi0) * j / ny)
        for i in range(nx + 1):
            ps = math.radians(psi * (2 * i / nx - 1))
            vs.append(np.array(centre) + r * np.array([math.sin(ps), -math.cos(ps) * math.cos(ph), math.cos(ps) * math.sin(ph)]))
            gc.append((2 * i / nx - 1, j / ny, 0))
    W = nx + 1
    for j in range(ny):
        for i in range(nx):
            a = j * W + i; fs.append((a, a + 1, a + W + 1, a + W))
    ob = new_mesh("patch", vs, fs, mat)
    p = ob.data.polygons[len(fs) // 2]
    if np.dot(p.normal, np.array(p.center) - centre) < 0: ob.data.flip_normals()
    return ob, np.array(gc)

def cap(centre, r, mat, angle, rings=8, seg=28):
    """A round cap of a sphere facing -Y. gc = direction from the middle."""
    prof = [(r * math.sin(math.radians(angle * i / rings)), r * math.cos(math.radians(angle * i / rings))) for i in range(rings + 1)][::-1]
    ob = lathe_mesh(prof, centre, (0, -1, 0), mat, seg)
    p = ob.data.polygons[0]
    if np.dot(p.normal, np.array(p.center) - centre) < 0: ob.data.flip_normals()
    return ob, (coords(ob) - centre) / r

def face_patch(outline, mat, lift, rings=5):
    """A filled shape drawn on the face: outline = [(x, z)...] going round."""
    o = np.array(outline, float); mid = o.mean(0); n = len(o); vs, fs = [], []
    vs.append((mid[0], front(mid[0], mid[1], lift), mid[1]))
    for k in range(1, rings + 1):
        for p in mid + (o - mid) * (k / rings): vs.append((p[0], front(p[0], p[1], lift), p[1]))
    for i in range(n):
        fs.append((0, 1 + i, 1 + (i + 1) % n))
    for k in range(rings - 1):
        a, b = 1 + k * n, 1 + (k + 1) * n
        for i in range(n): fs.append((a + i, b + i, b + (i + 1) % n, a + (i + 1) % n))
    ob = new_mesh("face", vs, fs, mat)
    if np.mean([p.normal[1] for p in ob.data.polygons]) > 0: ob.data.flip_normals()
    return ob

def face_line(points, radius, mat, lift=0.006):
    """A round stroke on the face through (x, z) points; its ends taper."""
    P = curve([(x, 0, z) for x, z in points], 24); P[:, 1] = front(P[:, 0], P[:, 2], lift)
    r = radius * np.clip(np.sin(np.linspace(0.12, math.pi - 0.12, len(P))) * 2.0, 0, 1)
    return tube_mesh(P, r, mat, 10)

def ball(at, r, mat, seg=20):
    r = np.broadcast_to(np.asarray(r, float), 3); m = seg // 2
    ob = lathe_mesh([(math.sin(math.pi * i / m), -math.cos(math.pi * i / m)) for i in range(m + 1)], (0, 0, 0), (0, 0, 1), mat, seg)
    set_coords(ob, coords(ob) * r + np.asarray(at, float)); return ob

def rounded(at, half, r, mat, segments=3):
    """A rounded box."""
    h = np.array(half, float)
    v = np.array([(x, y, z) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)], float) * h
    ob = new_mesh("box", v, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], mat); fix_normals(ob)
    modify(ob, "BEVEL", width=min(r, h.min() * 0.95), segments=segments, limit_method="NONE", harden_normals=True)
    set_coords(ob, coords(ob) + np.asarray(at, float)); return ob

def torus(at, R, r, mat, seg=28, ring=10):
    t = np.linspace(0, 2 * math.pi, seg, endpoint=False)
    P = np.stack([R * np.cos(t), R * np.sin(t), 0 * t], 1) + np.asarray(at, float)
    return tube_mesh(P, r, mat, ring, closed=True)

# ---------------------------------------------------------------- the alien

def build():
    reset(); ALL.clear()
    m = Model("Alien", seed=11)
    body = m.node("Body", BODY_PIVOT)
    m.add(body, body_mesh(skin()), weight=1.0, id=0.5)
    stud = flat("Stud", lin("#2f9e54"))
    for x in (-0.11, 0.11):                                                        # where the antennae grow
        m.add(body, torus((x, 0.0, ZC + C - 0.012), 0.022, 0.011, stud))

    white, iris_mat, lid_mat, glint = eyeball(), iris(), lid_material(), flat("Glint", lin("#ffffff"), 0.2, 0.9)
    happy = flat("Ink", lin("#10301c"), 0.3)
    for side, tag in ((-1, "R"), (1, "L")):
        c = np.array((side * EYE_X, EYE_Y, EYE_Z))
        eye = m.node("Eye" + tag, c, body)
        ob = ball(c, EYE_R, white, 36); m.add(eye, ob, gc=coords(ob) - c, weight=1.4)
        for off, r in (((-0.022, -0.078, 0.030), 0.0145), ((0.024, -0.079, -0.022), 0.0070)):
            m.add(eye, ball(c + off, (r, r * 0.5, r), glint, 12), weight=0.6)
        ir = m.node("Iris" + tag, c, eye)
        ob, d = cap(c, EYE_R + 0.0012, iris_mat, 36); m.add(ir, ob, gc=d, weight=2.4)
        lid = m.node("Lid" + tag, c, eye)
        ob, g = sphere_patch(c, EYE_R + 0.0065, lid_mat, 90, 50, 222, 24, 22); m.add(lid, ob, gc=g, weight=1.0)
        hp = m.node("Happy" + tag, c, body)                                        # the ^ ^ eyes
        m.add(hp, face_line([(c[0] - 0.062, EYE_Z - 0.022), (c[0] - 0.032, EYE_Z + 0.014), (c[0], EYE_Z + 0.027), (c[0] + 0.032, EYE_Z + 0.014), (c[0] + 0.062, EYE_Z - 0.022)],
                              0.0135, happy, 0.012), weight=0.8)

    ink, dark, tongue, tooth = flat("Mouth", lin("#143a22"), 0.3), flat("Throat", lin("#4a0d24"), 0.5), flat("Tongue", lin("#ff6f86"), 0.35), flat("Tooth", lin("#fffbe8"), 0.2, 0.08)
    MZ = 0.335
    sad = m.node("MouthSad", (0, -B, MZ), body)
    m.add(sad, face_line([(-0.062, MZ - 0.030), (-0.035, MZ - 0.008), (0, MZ), (0.035, MZ - 0.008), (0.062, MZ - 0.030)], 0.0095, ink), weight=1.2)
    smile = m.node("MouthSmile", (0, -B, MZ), body)
    m.add(smile, face_line([(-0.072, MZ + 0.012), (-0.040, MZ - 0.020), (0, MZ - 0.031), (0.040, MZ - 0.020), (0.072, MZ + 0.012)], 0.0105, ink), weight=1.2)
    opened = m.node("MouthOpen", (0, -B, MZ), body)
    top = [(x, MZ + 0.004 - 0.010 * (1 - (x / 0.076) ** 2)) for x in np.linspace(-0.076, 0.076, 14)]
    low = [(0.076 * math.cos(a), MZ + 0.004 - 0.082 * math.sin(a)) for a in np.linspace(0, math.pi, 22)[1:-1]]
    m.add(opened, face_patch(top + low, dark, 0.004), weight=1.4)
    m.add(opened, face_patch([(0.044 * math.cos(a), MZ - 0.056 + 0.019 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 24, endpoint=False)], tongue, 0.0075, 3), weight=1.0)
    m.add(opened, rounded((-0.020, front(-0.02, MZ - 0.012, 0.010), MZ - 0.016), (0.014, 0.005, 0.013), 0.004, tooth), weight=0.6)
    m.add(opened, face_line(top + low[:1], 0.0065, ink, 0.008), weight=0.6)
    gasp = m.node("MouthO", (0, -B, MZ), body)
    m.add(gasp, face_patch([(0.030 * math.cos(a), MZ - 0.022 + 0.036 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 28, endpoint=False)], dark, 0.006), weight=1.2)

    # Mittens: the wrist is the pivot, the hand hangs down -Z from it (show.py turns it along the arm).
    glove, cuff = flat("Glove", lin("#8ff06a"), 0.38), flat("Cuff", lin("#ff7a1f"), 0.3)
    for side, tag in ((-1, "R"), (1, "L")):
        w = np.array((side * 0.36, -0.02, 0.24))
        hand = m.node("Hand" + tag, w)
        m.add(hand, ball(w + (0, 0, -0.050), (0.056, 0.042, 0.062), glove, 24), weight=0.9)
        thumb = tube_mesh([w + (-side * 0.030, -0.006, -0.030), w + (-side * 0.060, -0.016, -0.044), w + (-side * 0.070, -0.020, -0.066)], [0.021, 0.019, 0.016], glove, 10)
        m.add(hand, thumb, weight=0.6); m.add(hand, ball(w + (-side * 0.070, -0.020, -0.066), 0.016, glove, 10), weight=0.4)
        m.add(hand, torus(w + (0, 0, -0.002), 0.031, 0.015, cuff), weight=0.6)

    boot, sole = boot_material(), flat("Sole", lin("#f6f2ff"), 0.5)
    for side, tag in ((-1, "R"), (1, "L")):
        foot = np.array((side * 0.12, 0.0, 0.0))
        node = m.node("Boot" + tag, foot)
        m.add(node, ball(foot + (0, -0.028, 0.048), (0.070, 0.100, 0.046), boot, 24), weight=0.9)
        m.add(node, tube_mesh([foot + (0, 0.004, 0.035), foot + (0, 0.004, 0.105)], 0.052, boot, 20), weight=0.7)
        m.add(node, torus(foot + (0, 0.004, 0.105), 0.040, 0.016, sole), weight=0.4)
        m.add(node, rounded(foot + (0, -0.024, 0.014), (0.076, 0.110, 0.015), 0.015, sole), weight=0.6)

    tip = flat("Tip", lin("#e8ff6a"), 0.2, 1.0)
    for side, tag in ((-1, "R"), (1, "L")):
        at = np.array((side * 0.17, 0.0, 0.84))
        m.add(m.node("Tip" + tag, at), ball(at, 0.043, tip, 24), weight=0.5)

    m.finish(1024, apart=True, ao=0.45)

if __name__ == "__main__":
    build()
