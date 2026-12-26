"""The recipe kit: makes a block model a short function (see README.md). A recipe gets a Kit 'k', builds pieces with it (k.sculpt / k.box / k.turn / k.ball /
k.tube / k.leaf / k.add), and the kit does the rest: game mesh, UVs, baking, occlusion, files.

    @block("Copper", glow=(1, 2), husk=0.3)
    def copper(k): ...

Blender axes: Z up, front -Y, the block fills -0.5..0.5. Every piece carries 'gc' = its own coordinates for the materials (so a pattern sticks to the piece)
and 'id' = a random number per piece (so a hundred twigs are not all one colour).
"""
from common import *
from PIL import ImageDraw, ImageFilter, ImageFont
import random, time

BLOCKS = {}

def block(name, size=1024, see=False, flat=False, glow=(1.0, 1.0), husk=0.0, quality=88, ao=0.75, hide=True):
    """Registers a recipe. size = texture size, see = see-through, flat = it has the plain cube's flat sides, glow = shine whole / about to break, husk = how broken its husks look."""
    def reg(fn): BLOCKS[name] = (fn, dict(size=size, see=see, flat=flat, glow=glow, husk=husk, quality=quality, ao=ao, hide=hide)); return fn
    return reg

# ---------------------------------------------------------------- shapes as distance fields (p = n x 3, inside is negative)

V = lambda *a: np.array(a, np.float32)
length = lambda v: np.linalg.norm(v, axis=-1)
def sd_box(p, half, r=0.05, at=(0, 0, 0)): return rounded_box(p - V(*at), np.broadcast_to(np.asarray(half, np.float32), 3), r)
def sd_ball(p, r, at=(0, 0, 0)): return length(p - V(*at)) - r
def sd_egg(p, radii, at=(0, 0, 0)):
    q = p - V(*at); r = V(*radii); a = length(q / r); return a * (a - 1) / np.maximum(length(q / (r * r)), 1e-6)
def sd_line(p, a, b, ra, rb=None):
    a, b = V(*a), V(*b); ab = b - a; t = np.clip(((p - a) @ ab) / (ab @ ab), 0, 1); return length(p - a - t[..., None] * ab) - (ra if rb is None else ra + (rb - ra) * t)
def sd_can(p, r, half, round_=0.03, at=(0, 0, 0), axis=2):
    q = p - V(*at); o = [i for i in range(3) if i != axis]; d = np.stack([length(q[..., o]) - r + round_, np.abs(q[..., axis]) - half + round_], -1)
    return length(np.maximum(d, 0)) + np.minimum(d.max(-1), 0) - round_
def sd_ring(p, R, r, at=(0, 0, 0), axis=2):
    q = p - V(*at); o = [i for i in range(3) if i != axis]; return np.hypot(length(q[..., o]) - R, q[..., axis]) - r
def super_ball(p, r, power=4.0):
    """Between a ball (2) and a cube (8+)."""
    return (np.sum(np.abs(p) ** power, -1) ** (1 / power)) - r
def face_uv(p):
    """(u, v, face 0..5) on the cube side each point belongs to; u, v in -0.5..0.5."""
    a = np.abs(p); ax = a.argmax(-1); s = np.take_along_axis(p, ax[:, None], 1)[:, 0] > 0
    u = np.where(ax == 0, p[:, 1], p[:, 0]); v = np.where(ax == 2, p[:, 1], p[:, 2]); return u, v, ax * 2 + s
def crack_cells(p, scale, seed=0, squash=(1, 1, 1), jitter=0.9):
    """Cells: distance to the nearest border and the cell's own number 0..1."""
    q = p * scale * V(*squash); base = np.floor(q); best = np.full((len(p), 2), 9.0, np.float32); num = np.zeros(len(p))
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            for dz in (-1, 0, 1):
                c = base + [dx, dy, dz]; i = c.astype(np.int64); j = np.stack([_h(i, seed + s) for s in (0, 1, 2)], -1); d = length(c + 0.5 + (j - 0.5) * jitter - q)
                n = d < best[:, 0]; best[:, 1] = np.where(n, best[:, 0], np.minimum(best[:, 1], d)); best[:, 0] = np.where(n, d, best[:, 0]); num = np.where(n, _h(i, seed + 7), num)
    return (best[:, 1] - best[:, 0]) / scale, num
def _h(i, s):
    from common import _hash
    return _hash(i[:, 0], i[:, 1], i[:, 2], s)

def rot(x=0, y=0, z=0):
    """Rotation matrix from degrees (x, then y, then z)."""
    from mathutils import Euler
    return np.array(Euler([math.radians(a) for a in (x, y, z)]).to_matrix())

def curve(points, n):
    """n points on a smooth curve through the points."""
    P = np.array(points, float); m = len(P); t = np.linspace(0, m - 1, n); i = np.clip(t.astype(int), 0, m - 2); f = (t - i)[:, None]
    g = lambda k: P[np.clip(k, 0, m - 1)]; a, b, c, d = g(i - 1), g(i), g(i + 1), g(i + 2)
    return 0.5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f ** 2 + (3 * b - a - 3 * c + d) * f ** 3)

# ---------------------------------------------------------------- materials

class M(Nodes):
    """Nodes with the kit's shortcuts: p = the piece's own coordinates, id = its random number. SC = how fine the patterns are (1 = made for a block one unit wide; the device kit sets it)."""
    SC = 1.0
    def __init__(self, name="Mat"):
        super().__init__(name); self.p = self.attr("gc", True); self.x, self.y, self.z = self.xyz(self.p); self.id = self.attr("id")
    def fbm(self, scale, detail=4, rough=0.6, squash=None, distort=0.0): return self.noise(self.p if squash is None else self.vscale(self.p, squash), scale * self.SC, detail, rough, distort)
    def bump(self, height, strength=1.0, distance=0.01, normal=None): return super().bump(height, strength, distance / self.SC, normal)
    def abs(self, a): return self.math("ABSOLUTE", a)
    def max(self, a, b): return self.math("MAXIMUM", a, b)
    def min(self, a, b): return self.math("MINIMUM", a, b)
    def inv(self, a): return self.sub(1.0, a)
    def frac(self, a): return self.math("FRACT", a)
    def sin(self, a): return self.math("SINE", a)
    def tint(self, c, f, dark=0.75, light=1.2): return self.mix(c, self.ramp(f, [(0.0, (dark,) * 3), (1.0, (light,) * 3)]), 1.0, "MULTIPLY")
    def edge(self, w=0.08, half=0.5):
        """1 on the cube's edges, 0 from 'w' inwards (a box round the origin)."""
        a, b, c = self.abs(self.x), self.abs(self.y), self.abs(self.z); hi = self.max(a, self.max(b, c)); lo = self.min(a, self.min(b, c)); mid = self.sub(self.add(a, self.add(b, c)), self.add(hi, lo))
        return self.range(mid, half - w, half)
    def tiles(self, count, gap=0.06):
        """Square tiles on every side of the cube: (0 in the grooves .. 1 on a tile, the tile's own number 0..1)."""
        groove = None; cell = []
        for a in (self.x, self.y, self.z):
            q = self.mul(self.add(self.mul(a, 0.998), 0.5), count); f = self.abs(self.sub(self.frac(q), 0.5)); on = self.range(self.abs(a), 0.468, 0.478); cell.append(self.math("FLOOR", q))
            g = self.max(on, self.range(f, 0.5 - gap, 0.5 - gap * 0.45, 1, 0)); groove = g if groove is None else self.min(groove, g)
        w = self.node("ShaderNodeTexWhiteNoise", noise_dimensions="3D"); self.put(w.inputs[0], self.vec(*cell)); return groove, w.outputs[0]
    def shingles(self, u, v):
        """Rows of round scales (u = across, v = along; one scale per 1.0, its tip towards +v): (0 at its rim .. 1 in its middle, its own number)."""
        row = self.math("FLOOR", v); q = self.add(u, self.mul(self.math("MODULO", self.add(row, 100.0), 2.0), 0.5)); col = self.math("FLOOR", q); fu = self.sub(self.sub(q, col), 0.5); fv = self.sub(v, row)
        d = self.math("SQRT", self.add(self.math("POWER", self.mul(fu, 1.9), 2.0), self.math("POWER", fv, 2.0))); w = self.node("ShaderNodeTexWhiteNoise", noise_dimensions="2D"); self.put(w.inputs[0], self.vec(col, row, 0.0)); return self.range(d, 1.02, 0.35), w.outputs[0]
    def frame(self, at=0.09, width=0.012, half=0.5):
        """A thin line running round every side of the cube, 'at' in from its edges."""
        a, b, c = self.abs(self.x), self.abs(self.y), self.abs(self.z); hi = self.max(a, self.max(b, c)); lo = self.min(a, self.min(b, c)); mid = self.sub(self.add(a, self.add(b, c)), self.add(hi, lo))
        d = self.abs(self.sub(mid, half - at)); return self.range(d, width * 0.4, width, 1, 0)
    def decal(self, img, u, v):
        """A drawn picture (PIL, RGBA) laid on by u, v (0..1, nothing outside). Returns (colour, alpha)."""
        im = bpy.data.images.new("decal", img.width, img.height, alpha=True); a = np.asarray(img.convert("RGBA"), np.float32)[::-1] / 255; im.pixels.foreach_set(a.ravel()); im.pack()
        t = self.node("ShaderNodeTexImage", extension="CLIP"); t.image = im; self.put(t.inputs[0], self.vec(u, v, 0.0)); return t.outputs[0], t.outputs[1]

def lin(r, g=None, b=None):
    """An sRGB colour (0..1 or '#rrggbb') as the linear numbers Blender wants."""
    if isinstance(r, str): r, g, b = (int(r[i:i + 2], 16) / 255 for i in (1, 3, 5))
    return tuple(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in (r, g, b))

shade = lambda c, f: tuple(min(1.0, x * f) for x in c)
blend = lambda a, b, t: tuple(x + (y - x) * t for x, y in zip(a, b))

def metal(color, rough=0.32, brushed=None, wear=0.5, dark=0.45, bump=0.25, metalness=0.55, emit=None):
    """Metal (only half metallic: real metal goes dark in a build, which has no reflections): brushed = the axis the strokes run along (0..2) or None; wear = blotches and scratches."""
    n = M("Metal"); sq = [70, 70, 70]
    if brushed is not None: sq[brushed] = 2.5
    fine = n.fbm(1.0, 4, 0.7, sq) if brushed is not None else n.fbm(60, 3, 0.7); blot = n.fbm(5, 5, 0.65); scr = n.range(n.fbm(1.0, 2, 0.5, (9, 90, 45)), 0.66, 0.72)
    c = n.mix(shade(color, dark), color, n.range(n.add(n.mul(blot, wear), n.mul(fine, 0.35)), 0.10, 0.36 + 0.22 * wear)); c = n.tint(c, n.id, 0.86, 1.12); c = n.mix(c, blend(color, (1, 1, 1), 0.45), n.mul(scr, 0.35 * wear))
    return n.done(c, metalness, n.add(rough - 0.10, n.add(n.mul(blot, 0.18), n.mul(fine, 0.10))), n.mix((0, 0, 0), color, emit) if emit else (0, 0, 0), n.bump(n.add(n.mul(fine, 0.5), n.mul(scr, -0.6)), bump, 0.004))

def smooth(color, rough=0.4, vary=0.15, scale=14, bump=0.12, metalness=0.0, emit=None, fine=70):
    """Plastic, enamel, clay...: one colour with a little life in it."""
    n = M("Smooth"); a = n.fbm(scale, 4, 0.6); f = n.fbm(fine, 3, 0.7); c = n.tint(n.tint(color, a, 1 - vary * 1.6, 1 + vary), n.id, 1 - vary, 1 + vary)
    return n.done(c, metalness, n.add(rough - 0.06, n.mul(a, 0.12)), shade(emit, 1) if emit else (0, 0, 0), n.bump(n.add(n.mul(f, 0.6), n.mul(a, 0.4)), bump, 0.004))

def timber(light, dark, axis=2, rough=0.75, scale=1.0, bump=0.7, knots=True):
    """Wood grain running along an axis."""
    n = M("Timber"); sq = [26 * scale] * 3; sq[axis] = 2.2 * scale; g = n.fbm(1.0, 6, 0.65, sq, 0.6); sq2 = [95 * scale] * 3; sq2[axis] = 5 * scale; f = n.fbm(1.0, 3, 0.7, sq2); blot = n.fbm(3.5, 3)
    c = n.ramp(n.add(n.mul(g, 0.75), n.mul(f, 0.28)), [(0.30, dark), (0.52, blend(dark, light, 0.62)), (0.74, light)]); c = n.tint(c, n.id, 0.72, 1.22); c = n.tint(c, blot, 0.8, 1.15)
    return n.done(c, 0.0, n.add(rough - 0.1, n.mul(g, 0.2)), normal=n.bump(n.add(g, n.mul(f, 0.5)), bump, 0.006))

def glass(color, alpha=0.22, edge=0.75, rough=0.06, half=0.5, w=0.07, streaks=0.35, emit=None, rim=None):
    """See-through glass: clearer in the middle of a side, thick at the cube's edges, with painted soft reflections (the game has no real ones)."""
    n = M("Glass"); e = n.edge(w, half); d = n.add(n.add(n.x, n.mul(n.y, 0.8)), n.mul(n.z, 0.9)); wob = n.mul(n.sub(n.fbm(2.0, 2), 0.5), 0.25)
    b = n.frac(n.mul(n.add(d, wob), 1.35)); s = n.mul(n.add(n.mul(n.range(b, 0.10, 0.20), n.range(b, 0.32, 0.36, 1, 0)), n.mul(n.range(b, 0.42, 0.45), n.range(b, 0.50, 0.53, 1, 0))), streaks)
    c = n.mix(n.mix(color, rim or blend(color, (1, 1, 1), 0.35), e), (1, 1, 1), n.mul(s, 0.8)); a = n.max(n.add(alpha, n.mul(e, max(0.0, edge - alpha))), n.add(alpha, n.mul(s, 0.45)))
    return n.done(c, 0.0, rough, n.mix((0, 0, 0), emit, n.add(0.25, n.mul(e, 0.75))) if emit else (0, 0, 0), n.bump(n.fbm(3.0, 2), 0.05, 0.01), n.sat(a))

# ---------------------------------------------------------------- the kit

class Kit:
    def __init__(self, name, opts):
        self.name, self.o = name, opts; seed = sum(ord(c) * (i + 3) for i, c in enumerate(name)); self.rng = np.random.default_rng(seed); self.rnd = random.Random(seed)
        self.pairs, self.parts = [], [Part()]
    # ---- pieces
    def add(self, ob, part=0, gc=None, low=None, shell=False, id=None):
        """A finished object becomes a piece of the block; 'low' = its game mesh (none = itself). shell = see-through glass."""
        nid = self.rnd.random() if id is None else id
        if low is None: low = ob.copy(); low.data = ob.data.copy(); bpy.context.scene.collection.objects.link(low)
        for o in (ob, low): set_attr(o, "part", part); set_attr(o, "id", nid); set_attr(o, "shell", 1.0 if shell else 0.0)
        if gc is not None or ob.data.attributes.get("gc") is None: set_attr(ob, "gc", coords(ob) if gc is None else gc, "FLOAT_VECTOR")
        self.pairs.append((ob, low)); return ob
    def part(self, **kw):
        """A new moving part (see common.Part); returns its number."""
        self.parts.append(Part(**kw)); return len(self.parts) - 1
    def box(self, at, size, mat, bevel=0.02, part=0, turn=(0, 0, 0), local=False, shell=False, low_seg=1, id=None, taper=0.0):
        """A bevelled box. local = its material sees the box's own coordinates (centre 0), else the block's. taper = how much narrower the top is (0..1)."""
        R, s = rot(*turn), np.asarray(size, float) / 2; made = []
        for seg in (4, low_seg):
            v = np.array([(x, y, z) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)], float) * s
            v[:, :2] *= np.where(v[:, 2:] > 0, 1 - taper, 1)
            ob = new_mesh("box", v, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], mat); fix_normals(ob)
            b = min(bevel, float(s.min()) * 0.95)
            if b > 0 and seg > 0: modify(ob, "BEVEL", width=b, segments=seg, limit_method="NONE", harden_normals=seg > 1)
            q = coords(ob).copy(); set_coords(ob, q @ R.T + np.asarray(at)); made.append((ob, q))
        hi, q = made[0]; return self.add(hi, part, q if local else None, made[1][0], shell, id)
    def turn(self, profile, at, axis, mat, part=0, seg=14, local=False, shell=False, id=None, soft=True):
        """A turned (lathe) piece: profile = [(radius, height)...] along 'axis' from 'at'. local = coordinates (x, y, height) round its own axis. soft = the bake rounds the profile."""
        at, a = np.array(at, float), np.array(axis, float); a /= np.linalg.norm(a); fine = _round_profile(profile) if soft else profile
        hi, lo = lathe_mesh(fine, at, a, mat, 48), lathe_mesh(profile, at, a, mat, seg); gc = None
        if _facing(hi, at, a) @ _facing(lo, at, a) < 0: hi.data.flip_normals()     # (rounding the profile can change which way lathe_mesh finds 'out': the recipe's own profile decides)
        if local:
            u = np.cross(a, [0, 0, 1] if abs(a[2]) < 0.9 else [1, 0, 0]); u /= np.linalg.norm(u); w = np.cross(a, u); q = coords(hi) - at; gc = np.stack([q @ u, q @ w, q @ a], 1)
        return self.add(hi, part, gc, lo, shell, id)
    def ball(self, at, r, mat, part=0, seg=10, turn=(0, 0, 0), local=False, shell=False, id=None):
        """A ball or egg (r = one number or three)."""
        r = np.broadcast_to(np.asarray(r, float), 3); R = rot(*turn); made = []
        for s in (28, seg):
            m = max(3, s // 2); ob = lathe_mesh([(math.sin(math.pi * i / m), -math.cos(math.pi * i / m)) for i in range(m + 1)], (0, 0, 0), (0, 0, 1), mat, s)
            q = coords(ob) * r; set_coords(ob, q @ R.T + np.asarray(at)); made.append((ob, q))
        return self.add(made[0][0], part, made[0][1] if local else None, made[1][0], shell, id)
    def tube(self, points, radii, mat, part=0, ring=6, steps=None, closed=False, id=None, local=False):
        """A round tube through the points (radii: one number or one per point). local = coordinates (along 0..1, round 0..1, 0)."""
        n = steps or max(len(points), 2); P = np.array(points, float) if closed or n == len(points) else curve(points, n); r = np.full(len(points), radii) if np.isscalar(radii) else np.array(radii, float)
        if len(r) != len(P): r = np.interp(np.linspace(0, 1, len(P)), np.linspace(0, 1, len(r)), r)
        hi, lo = tube_mesh(P, r, mat, 12, closed), tube_mesh(P, r, mat, ring, closed); gc = None
        if local: k = np.arange(len(coords(hi))); gc = np.stack([(k // 12) / max(1, len(P) - 1), (k % 12) / 12, k * 0.0], 1)
        return self.add(hi, part, gc, lo, id=id)
    def leaf(self, at, yaw, pitch, length_, mat, part=0, width=lambda t: 0.36 * math.sin(math.pi * min(1, t * 0.9 + 0.08)) ** 0.8, bend=-0.25, fold=0.18, roll=0, n=8, half=2, wave=0.0, id=None, thick=0.004):
        """A leaf / petal / feather growing from 'at': gc = (along 0..1, across -1..1, id). Drawn from both sides."""
        nid = self.rnd.random() if id is None else id; vs, gc = [], []
        for i in range(n + 1):
            t = i / n; w = max(0.004, width(t))
            for j in range(-half, half + 1):
                s = j / half; vs.append((t, w * s, bend * t * t + fold * abs(w * s) + wave * math.sin(t * 13 + s * 2) * abs(s))); gc.append((t, s, nid))
        W = 2 * half + 1; fs = [(a, a + W, a + W + 1, a + 1) for i in range(n) for j in range(2 * half) for a in (i * W + j,)]
        v = np.array(vs) * length_; k = len(v); v = np.concatenate([v, v - [0, 0, thick]]); up = [f[::-1] for f in fs]; fs = up + [tuple(k + q for q in f[::-1]) for f in up]
        R = rot(0, 0, yaw) @ rot(0, -pitch, 0) @ rot(roll, 0, 0); ob = new_mesh("leaf", v @ R.T + np.asarray(at), fs, mat)
        if np.mean([np.dot(q.normal, R[:, 2]) for q in ob.data.polygons][:len(up)]) < 0: ob.data.flip_normals()
        return self.add(ob, part, np.array(gc + gc), id=nid)
    def sculpt(self, base, relief, mat, attrs=None, tris=1800, voxel=0.0085, band=0.09, seeds=None, gap=0.004, warp=0.05, part=0, soft=1, box=0.545, shell=False, parts=None, inner=None, round_=0.006, calm=5):
        """A sculpted lump: base(p) = the plain shape's distance, relief(p) = how far its skin stands out, attrs(v) = {name: numbers} for the material.
        seeds (k x 3) cut it into k pieces that can move apart (parts = their part numbers); the material sees 'cut' = 1 on the fresh broken sides. inner(p) = hollow it out. calm = how much the game mesh smooths over tiny steps."""
        voxel *= float(os.environ.get("COARSE", "1")); g = Grid((-box,) * 3, (box,) * 3, voxel); shape = g.p.shape[:3]; P = g.p.reshape(-1, 3); d = base(P).astype(np.float32)
        m = np.abs(d) < band
        if relief is not None: d[m] -= relief(P[m])
        if inner is not None: d = smax(d, -inner(P), 0.01)
        near = d < 0.03; q = P[near]; S = None if seeds is None else np.asarray(seeds, np.float32); out = []
        w = lambda x: x + (np.stack([fbm(x, 4.0, 3, 501 + s) for s in range(3)], -1) - 0.5) * warp * 2 + (np.stack([vnoise(x, 26, 511 + s) for s in range(3)], -1) - 0.5) * warp * 0.25
        def cell(x, i):
            D = ((x[:, None] - S[None]) ** 2).sum(-1); r = np.full(len(x), -9.0, np.float32)
            for j in range(len(S)):
                if j != i: r = np.maximum(r, (D[:, i] - D[:, j]) / (2 * np.linalg.norm(S[i] - S[j])))
            return r
        qw = w(q) if S is not None else None
        for i in range(1 if S is None else len(S)):
            f = np.full(len(P), 0.05, np.float32); f[near] = d[near] if S is None else smax(d[near], cell(qw, i) + gap / 2, round_)
            if (f < 0).sum() < 60: print("  piece", i, "is empty"); continue
            v, t = g.mesh(f.reshape(shape)); hi = fast_mesh("lump", v, t, mat)
            if soft: modify(hi, "SMOOTH", factor=0.5, iterations=soft)
            v = coords(hi); dv = base(v)
            if relief is not None: dv = dv - np.where(np.abs(dv) < band, relief(v), 0)
            set_attr(hi, "gc", v, "FLOAT_VECTOR"); set_attr(hi, "cut", smoothstep(0.008, 0.022, -dv) if S is not None else 0.0)
            for a, x in (attrs(v) if attrs else {}).items(): set_attr(hi, a, x)
            area = (np.linalg.norm(np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]), axis=1) / 2).sum(); out.append((hi, area, i))
        total = sum(a for _, a, _ in out)
        for hi, a, i in out: self.add(hi, part if parts is None else parts[i], None, low_from(hi, max(60, int(tris * a / total)), "low", calm), shell)
        return [i for _, _, i in out]
    def burst(self, seeds, out=0.045, angle=6.0, first=0.0, centre=(0, 0, 0), spread=0.3, fixed=()):
        """One part per seed: each piece jolts away from the middle and tilts, one after the other. Returns their part numbers."""
        nums = []
        for i, s in enumerate(np.asarray(seeds, float)):
            if i in fixed: nums.append(0); continue
            d = s - np.asarray(centre); d = d / max(1e-6, np.linalg.norm(d)); st = first + self.rng.uniform(0, spread)
            nums.append(self.part(pivot=s, move=d * out * self.rng.uniform(0.75, 1.2), axis=self.rng.normal(size=3), angle=angle * self.rng.uniform(0.6, 1.2) * self.rng.choice([-1, 1]), start=st, end=min(1.0, st + 0.65)))
        return nums
    def spots(self, n, gap, sides=(1, 1, 1, 1, 1, 0), at=0.5, seed=0, reach=0.42):
        """Scattered places on the cube's sides (+x -x +y -y +z -z; 0 = none there): [(point, outward direction)...], at least 'gap' apart."""
        r = np.random.default_rng(1000 + seed); out = []; dirs = [V(1, 0, 0), V(-1, 0, 0), V(0, 1, 0), V(0, -1, 0), V(0, 0, 1), V(0, 0, -1)]; w = np.array(sides, float); w /= w.sum()
        for _ in range(n * 60):
            if len(out) >= n: break
            d = dirs[r.choice(6, p=w)]; q = r.uniform(-reach, reach, 3); q = q * (1 - np.abs(d)) + d * at
            if all(np.linalg.norm(q - o) > gap for o, _ in out): out.append((q, d))
        return out
    # ---- files
    def finish(self):
        o = self.o; size = int(os.environ.get("BAKE", o["size"])); t0 = time.time()
        def uvs(low):
            if o["hide"] and len(self.pairs) > 1 and not o["see"]: drop_hidden(low, self.parts, (0.0, 1.0) if len(self.parts) > 1 else (0.0,), 18)
            unwrap(low, 0.003, 62); weight_uvs(low, lambda f: 0.5 if f.normal.z < -0.6 and f.calc_center_median().z < -0.4 else 1.25 if f.normal.z > 0.5 and f.calc_center_median().z > 0.2 else 1.0, 0.003)
        shines = any(isinstance(n.channels["emit"], bpy.types.NodeSocket) or max(n.channels["emit"]) > 0 for n in ALL)
        low, maps = bake_apart(self.pairs, self.name, uvs, size, 0.016, 0.05, ("normal", "color", "mra") + (("emit",) if shines else ()))
        if not shines: maps["emit"] = np.zeros((size, size, 4), np.float32)
        ao = None
        if not o["see"]:
            ao = bake_ao(low, size // 2, 24, 0.16)
            if len(self.parts) > 1: rest = coords(low); pose(low, self.parts, 1.0, rest); wide = bake_ao(low, size // 2, 24, 0.16); set_coords(low, rest); ao = np.where(ao < 0.10, wide, np.minimum(1, 0.65 * ao + 0.35 * wide))
        save_maps(self.name, maps, ao, size, o["ao"], see=o["see"], quality=o["quality"])
        export(low, self.name, self.parts, o["glow"], o["husk"], (SEE if o["see"] else 0) | (FLAT if o["flat"] else 0))
        kb = sum(os.path.getsize(f"{OUT}/{f}") for f in os.listdir(OUT) if f.startswith(self.name + ".") or f.startswith(self.name + "_")) // 1024
        print(f"  {self.name}: {kb} KB in all, baked in {time.time() - t0:.0f} s", flush=True)

def _facing(ob, at, a):
    """Which way a turned shape faces on the whole: (along its axis, away from it)."""
    out = np.zeros(2)
    for p in ob.data.polygons: q = np.array(p.center) - at; r = q - a * (q @ a); n = np.array(p.normal); out += p.area * np.array([n @ a, (n @ r) / max(1e-6, np.linalg.norm(r))])
    return out

def _round_profile(profile):
    """The profile with its corners rounded a little (for the bake)."""
    p = np.array(profile, float); out = [p[0]]
    for a, b, c in zip(p, p[1:], p[2:]):
        la, lc = np.linalg.norm(a - b), np.linalg.norm(c - b); r = min(0.008, la * 0.4, lc * 0.4)
        if r < 1e-4 or la < 1e-6 or lc < 1e-6: out.append(b); continue
        s, e = b + (a - b) / la * r, b + (c - b) / lc * r; out += [s, 0.25 * s + 0.5 * b + 0.25 * e, e]
    return [tuple(q) for q in out + [p[-1]]]

def run(names):
    for name in names:
        t = time.time(); reset(); ALL.clear(); fn, opts = BLOCKS[name]; k = Kit(name, opts); fn(k)
        print(f"{name}: {len(k.pairs)} pieces, high {sum(len(h.data.polygons) for h, _ in k.pairs)}, low {sum(tri_count(l) for _, l in k.pairs)}, built in {time.time() - t:.0f} s", flush=True)
        k.finish()

if __name__ == "__main__":
    import importlib
    for f in sorted(os.listdir(HERE)):
        if f.startswith("blocks_") and f.endswith(".py"): importlib.import_module(f[:-3])
    import kit                                    # (the recipes registered themselves with the imported copy of this file)
    names = sys.argv[1:]
    if names == ["--list"]: print(" ".join(kit.BLOCKS)); sys.exit()
    kit.run(names or list(kit.BLOCKS))
