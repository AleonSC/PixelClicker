"""The device kit: machines made in Blender, hung on the parts the game builds in code (README.md; the game side is PixelDeviceModels.cs).

    @device("Recycler", scale=1.6)
    def recycler(k):
        k.box(...)                                          # goes into the body
        lid = k.piece("Lid", at="Lid Pivot")                # a piece of its own that moves with the code's 'Lid Pivot'
        k.box(..., part=lid)

Axes: X = the game's X, Y = the game's Z (most fronts look to -Y), Z up; metres, at the device's default size; the origin is the device's root on the floor.
Everything is drawn where it stands on the finished machine as the code builds it (tools/device-models/README.md: how to see that). A piece says where it hangs and how it is coloured:
  at     the name of the code-built part it belongs to ("" = the device itself, "Wheel#2" = the second Wheel).
  swap   the piece takes the PLACE of that part's own mesh (lamps, buttons, bars: the code keeps moving, scaling, hiding and recolouring them).
  open   the part is folded up when built (a lid scaled to nothing): draw the piece unfolded.
  home   = (where the part stands, its scale (x, y, z)) for a part whose place differs from build to build (the Funnel's cone hangs under the cube): draw the piece there, the file keeps it in the part's own space.
  fit    = (where one of the parts stands, its size (x, y, z)) for parts that come in several sizes or any number (belts, posts, rails): the piece takes the place of EVERY part of that name (at="Post" or
         "Launch Rail|Landing Rail"), drawn round that spot in the part's OWN axes (as if it were not turned). A part of another size keeps the piece's ends as drawn and stretches its middle; along the axes in
         'tile' ("x", "z", "xy"...) the piece is REPEATED instead, so draw those ends flat, to be joined.
         round_=True: a cylinder that comes in other radii (the hose adapter): it simply gets wider, no kept ends across.
  mat    "tex" = its own texture; "tint" = its texture times the device's colour (draw it in greys / whites); "see" = see-through (alpha);
         "own" = only the shape is new, the colour stays what the code gives it (a lamp that changes colour; needs swap).
Code-built parts that must stay as they are: device(..., keep=("Name", ...)).
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "block-models"))
import common, kit
from kit import *

common.OUT = OUT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "Assets", "Resources", "DeviceModels"))
DEVICES = {}
MATS = dict(tex=0, tint=1, see=2, own=3)

def device(name, scale=1.0, size=1024, glow=1.0, keep=(), quality=88, ao=0.7):
    """Registers a recipe. scale = how many times a block's size it is (keeps the surface patterns in proportion), size = texture size, glow = how strongly its glowing spots shine, keep = code-built parts that stay."""
    def reg(fn): DEVICES[name] = (fn, dict(scale=scale, size=size, glow=glow, keep=tuple(keep), quality=quality, ao=ao)); return fn
    return reg

# ---------------------------------------------------------------- materials for machines

def edges(n, radius=0.02, lo=0.03, hi=0.22):
    """1 along the sharp edges of the piece, 0 on its flat sides (where paint rubs off and light catches)."""
    b = n.node("ShaderNodeBevel", samples=4); n.put(b.inputs["Radius"], radius / n.SC); d = n.node("ShaderNodeVectorMath", operation="DOT_PRODUCT"); n.put(d.inputs[0], b.outputs[0]); n.put(d.inputs[1], n.normal()); return n.range(n.sub(1.0, d.outputs[1]), lo * 0.35, hi * 0.6)

def grime(n, c, amount=0.35, low=None):
    """Soft blotches of dirt, more of it towards the floor (low = the height where it starts)."""
    f = n.fbm(3.2, 5, 0.62); m = n.range(f, 0.52, 0.78); z = n.xyz(n.pos())[2]
    if low is not None: m = n.max(m, n.mul(n.range(z, 0.0, low, 1, 0), n.range(f, 0.30, 0.62)))
    return n.mix(c, (0.045, 0.040, 0.036), n.mul(m, amount))

def paint(color, rough=0.38, wear=0.55, dirt=0.30, under=(0.55, 0.57, 0.60), low=0.35, emit=None, metalness=0.0, pattern=None):
    """Enamel paint on metal: lighter, chipped edges with bare metal showing, a little dirt. pattern(n, colour) may draw stripes or decals on the paint."""
    n = M("Paint"); e = edges(n); f = n.fbm(9, 5, 0.65); fine = n.fbm(55, 3, 0.7); c = n.tint(color, n.fbm(2.5, 4), 0.86, 1.12); c = n.tint(c, n.id, 0.93, 1.07)
    if pattern: c = pattern(n, c)
    c = grime(n, c, dirt, low); c = n.mix(c, blend(color, (1, 1, 1), 0.35), n.mul(e, 0.45)); chip = n.mul(n.range(e, 0.35, 0.8), n.range(n.add(f, n.mul(fine, 0.25)), 0.66 - 0.16 * wear, 0.74 - 0.16 * wear)); chip = n.mul(chip, min(1.0, wear * 1.6)); c = n.mix(c, under, chip)
    return n.done(c, n.add(metalness, n.mul(chip, 0.5)), n.add(rough - 0.05, n.add(n.mul(f, 0.10), n.mul(chip, 0.08))), emit or (0, 0, 0), n.bump(fine, 0.10, 0.003))

def steel(color=(0.50, 0.53, 0.57), rough=0.30, brushed=None, metalness=0.55, dirt=0.25, low=None):
    """Bare metal with bright edges."""
    n = M("Steel"); e = edges(n); sq = [60, 60, 60]
    if brushed is not None: sq[brushed] = 2.0
    fine = n.fbm(1.0, 4, 0.7, sq) if brushed is not None else n.fbm(50, 3, 0.7); blot = n.fbm(4, 5, 0.6); c = n.mix(shade(color, 0.62), color, n.range(n.add(n.mul(blot, 0.6), n.mul(fine, 0.4)), 0.25, 0.62)); c = n.tint(c, n.id, 0.92, 1.08); c = grime(n, c, dirt, low); c = n.mix(c, blend(color, (1, 1, 1), 0.6), n.mul(e, 0.6))
    return n.done(c, metalness, n.add(rough - 0.06, n.add(n.mul(blot, 0.14), n.mul(fine, 0.08))), normal=n.bump(fine, 0.18, 0.003))

def rubber(color=(0.030, 0.031, 0.034), rough=0.75, ribs=None):
    """Rubber or dark plastic; ribs = (axis, how many per metre) for grip lines."""
    n = M("Rubber"); e = edges(n); f = n.fbm(30, 3, 0.7); c = n.tint(color, f, 0.8, 1.25); c = n.mix(c, blend(color, (1, 1, 1), 0.16), n.mul(e, 0.8)); h = n.mul(f, 0.3)
    if ribs: h = n.add(h, n.range(n.sin(n.mul((n.x, n.y, n.z)[ribs[0]], ribs[1] * 2 * math.pi)), -0.3, 0.3))
    return n.done(c, 0.0, rough, normal=n.bump(h, 0.5, 0.008))

def lit(color, strength=1.0, rough=0.25, base=0.5):
    """A shining surface (lamps, bands, screens): 'color' is what it shines."""
    n = M("Lit"); f = n.fbm(6, 3); c = n.tint(shade(color, base), f, 0.9, 1.1); return n.done(c, 0.0, rough, shade(color, strength))

def hazard(n, c, along, width=0.5, a=(0.85, 0.52, 0.02), b=(0.02, 0.02, 0.022)):
    """Slanted warning stripes; 'along' = the number they step with (e.g. n.add(n.x, n.z)), width = metres per pair."""
    return n.mix(a, b, n.range(n.abs(n.sub(n.frac(n.math("DIVIDE", along, width)), 0.5)), 0.24, 0.26))

def pane(color, alpha=0.25, edge=0.8, rough=0.06, streaks=0.4, emit=None, every=1.0):
    """See-through glass for any shape: clear where you look straight through, thick at the rims, with painted soft reflections."""
    n = M("Pane"); e = edges(n, 0.03); q = n.add(n.add(n.x, n.mul(n.y, 0.7)), n.mul(n.z, 0.9)); b = n.frac(n.math("DIVIDE", n.add(q, n.mul(n.fbm(2.0, 2), 0.2 / n.SC)), every)); s = n.mul(n.add(n.mul(n.range(b, 0.10, 0.18), n.range(b, 0.30, 0.34, 1, 0)), n.mul(n.range(b, 0.42, 0.45), n.range(b, 0.50, 0.53, 1, 0))), streaks)
    c = n.mix(n.mix(color, blend(color, (1, 1, 1), 0.4), e), (1, 1, 1), n.mul(s, 0.8)); a = n.max(n.add(alpha, n.mul(e, max(0.0, edge - alpha))), n.add(alpha, n.mul(s, 0.4))); return n.done(c, 0.0, rough, n.mix((0, 0, 0), emit, n.add(0.3, n.mul(e, 0.7))) if emit else (0, 0, 0), None, n.sat(a))

def picture(draw, w, h, bg=(0, 0, 0, 0), up=4):
    """A drawn picture for a decal: draw(d, w, h) gets a PIL drawing 'up' times too big (w and h already are)."""
    im = Image.new("RGBA", (w * up, h * up), bg); draw(ImageDraw.Draw(im), w * up, h * up); return im.resize((w, h), Image.LANCZOS)

def font(size, bold=True):
    for f in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "DejaVuSans-Bold.ttf"):
        try: return ImageFont.truetype(f, int(size))
        except OSError: pass
    return ImageFont.load_default(int(size))

def sticker(img, axes, centre, wide, high, back=None):
    """pattern for paint(): lays a picture on the paint. axes = which numbers run across and up, e.g. ("x", "z") or ("-x", "z"); centre, wide, high in metres; back = (axis, where, side): only where that number is beyond 'where'."""
    def draw(n, c):
        g = lambda a: n.mul({"x": n.x, "y": n.y, "z": n.z}[a[-1]], -1.0 if a[0] == "-" else 1.0); s = lambda a, v: -v if a[0] == "-" else v
        u = n.add(n.math("DIVIDE", n.sub(g(axes[0]), s(axes[0], centre[0])), wide), 0.5); v = n.add(n.math("DIVIDE", n.sub(g(axes[1]), s(axes[1], centre[1])), high), 0.5); col, a = n.decal(img, u, v)
        if back: q = {"x": n.x, "y": n.y, "z": n.z}[back[0]]; a = n.mul(a, n.math("GREATER_THAN", q, back[1]) if back[2] > 0 else n.math("LESS_THAN", q, back[1]))
        return n.mix(c, col, a)
    return draw

# ---------------------------------------------------------------- the kit

class DKit(Kit):
    def __init__(self, name, opts):
        super().__init__(name, opts); self.s = opts["scale"]; M.SC = 1.0 / self.s; self.pieces = [dict(name="Body", at="", mat="tex", swap=False, open=False, home=None, fit=False, tile="", round=False)]
    def piece(self, name, at="", mat="tex", swap=False, open=False, home=None, fit=None, tile="", round_=False):
        """A piece of its own (see the top of this file); returns its number for part=."""
        swap = swap or fit is not None; assert mat != "own" or swap, name; self.pieces.append(dict(name=name, at=at, mat=mat, swap=swap, open=open, home=fit or home, fit=fit is not None, tile=tile, round=round_)); self.parts.append(Part()); return len(self.pieces) - 1
    # ---- machine bits
    def bolts(self, points, axis, mat, r=0.03, h=0.015, part=0, sides=6):
        """Bolt heads at the points, pointing along 'axis'."""
        for p in points: self.turn([(r, 0), (r, h * 0.75), (r * 0.8, h), (0, h)], p, axis, mat, part, sides, soft=False)
    def pipe(self, points, r, mat, part=0, ring=8, flange=None, steps=None):
        """A pipe through the points; flange = the material of a collar at both ends."""
        P = [np.array(p, float) for p in points]; self.tube(P, r, mat, part, ring, steps or (len(P) if len(P) == 2 else len(P) * 4))
        if flange:
            for a, b in ((P[0], P[1]), (P[-1], P[-2])): d = b - a; self.turn([(r * 1.5, 0), (r * 1.5, r * 0.5), (r * 1.02, r * 0.55)], a, d, flange, part, 12)
    def ring(self, at, axis, R, r, mat, part=0, seg=24, ring=8, squash=None):
        """A torus ('squash' = how flat it is along its axis)."""
        a = np.array(axis, float); a /= np.linalg.norm(a); u = np.cross(a, [0, 0, 1] if abs(a[2]) < 0.9 else [1, 0, 0]); u /= np.linalg.norm(u); w = np.cross(a, u); made = []
        for m, q in ((64, 12), (seg, ring)):
            v = []; f = []
            for i in range(m):
                t = 2 * math.pi * i / m; d = u * math.cos(t) + w * math.sin(t)
                for j in range(q): g = 2 * math.pi * j / q; v.append(np.array(at, float) + d * (R + r * math.cos(g)) + a * r * math.sin(g) * (squash or 1.0))
                f += [(i * q + j, ((i + 1) % m) * q + j, ((i + 1) % m) * q + (j + 1) % q, i * q + (j + 1) % q) for j in range(q)]
            ob = new_mesh("ring", v, f, mat); fix_normals(ob); made.append(ob)
        return self.add(made[0], part, None, made[1])
    def prism(self, outline, at, thick, mat, bevel=0.01, part=0, turn=(0, 0, 0), local=False):
        """A flat shape: the outline [(x, y)...] pulled up by 'thick' along Z (then turned and moved)."""
        R = rot(*turn); made = []; n = len(outline); o = [tuple(p) for p in outline]
        if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(o, o[1:] + o[:1])) < 0: o = o[::-1]
        for seg in (3, 1):
            v = [(x, y, 0) for x, y in o] + [(x, y, thick) for x, y in o]; f = [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
            ob = new_mesh("prism", v, f, mat)
            if bevel > 0: modify(ob, "BEVEL", width=bevel, segments=seg, limit_method="ANGLE", angle_limit=math.radians(40), harden_normals=seg > 1)
            else: ob.data.polygons.foreach_set("use_smooth", np.zeros(len(ob.data.polygons), bool))
            q = coords(ob).copy(); set_coords(ob, q @ R.T + np.asarray(at)); made.append((ob, q))
        return self.add(made[0][0], part, made[0][1] if local else None, made[1][0])
    def blade(self, at, axis, r0, r1, width, pitch, angle, mat, part=0, twist=0.0, thick=0.012, sweep=0.0, tip=0.7):
        """A fan / turbine blade: from radius r0 to r1 round 'axis' through 'at', 'width' wide (narrower at the root, rounded at the tip), pitched and twisted (degrees), at 'angle' round the axis."""
        a = V(*axis) / np.linalg.norm(axis); u = np.cross(a, [0, 0, 1] if abs(a[2]) < 0.9 else [1, 0, 0]); u /= np.linalg.norm(u); w = np.cross(a, u); t = math.radians(angle); out = u * math.cos(t) + w * math.sin(t); side = np.cross(a, out); made = []
        for n, m in ((18, 12), (6, 4)):
            v = []
            for i in range(n + 1):
                f = i / n; W = width * (0.55 + 0.45 * math.sin(math.pi * min(1, f * 0.75 + 0.05))) * (1 if f < tip else math.sqrt(max(0.02, 1 - ((f - tip) / (1 - tip)) ** 2 * 0.98))); p = math.radians(pitch + twist * f)
                for s in (1, -1):
                    for j in range(m + 1): q = (j / m - 0.5) * W; h = s * thick * 0.5 * (1 - (2 * j / m - 1) ** 2) ** 0.5 + 0.10 * width * (1 - (2 * j / m - 1) ** 2); v.append(V(*at) + out * (r0 + (r1 - r0) * f) + side * (q * math.cos(p) + sweep * f * f * width) + a * (q * math.sin(p) + h))
            R_ = 2 * (m + 1); f = [];  c = m + 1
            for i in range(n):
                for j in range(m): f += [(i * R_ + j, i * R_ + j + 1, (i + 1) * R_ + j + 1, (i + 1) * R_ + j), (i * R_ + c + j, (i + 1) * R_ + c + j, (i + 1) * R_ + c + j + 1, i * R_ + c + j + 1)]
            f += [tuple(range(0, m + 1)) + tuple(range(R_ - 1, m, -1)), tuple(n * R_ + x for x in (tuple(range(0, m + 1)) + tuple(range(R_ - 1, m, -1))))]; ob = new_mesh("blade", v, f, mat); modify(ob, "WELD", merge_threshold=1e-5); fix_normals(ob); made.append(ob)
        return self.add(made[0], part, None, made[1])
    def arrow(self, at, length_, width, head, thick, mat, turn=(0, 0, 0), part=0, bevel=0.006):
        """A flat arrow pointing along +X, centred on 'at', then turned."""
        a, w = length_ / 2, width / 2; return self.prism([(-a, -w), (a - head, -w), (a - head, -w * 2.1), (a, 0), (a - head, w * 2.1), (a - head, w), (-a, w)], at, thick, mat, bevel, part, turn)
    def recycle(self, at, r, mat, turn=(0, 0, 0), thick=0.02, width=0.26):
        """The three chasing arrows round 'at' (in the X-Y plane before turning), r = how far their middles are out."""
        R = rot(*turn)
        for i in range(3):
            a = i * 120 + 90; q = V(math.cos(math.radians(a)), math.sin(math.radians(a)), 0) * r; L, w, h = r * 2.0, r * width, r * 0.62
            o = [(-L * .5, -w), (L * .5 - h, -w), (L * .5 - h, -w * 2.0), (L * .5, w * .3), (L * .5 - h, w * 2.6), (L * .5 - h, w), (-L * .5 + w * 1.15, w)]; M_ = R @ rot(0, 0, a - 90)
            from mathutils import Matrix
            self.prism(o, np.asarray(at) + R @ q, thick, mat, 0.006, turn=tuple(math.degrees(x) for x in Matrix(M_.tolist()).to_euler()))
    def handles(self, half, depth, z, size, arm, grip):
        """The carry handles on both short ends (PixelCarryHandles.BuildParts: the same place and size)."""
        for s in (-1, 1):
            r = size * 0.13; x0, x1 = s * (half - 0.01), s * (half + size); y = depth * 0.22
            for e in (-1, 1): self.turn([(r * 1.9, 0), (r * 1.9, r * 0.7), (r * 1.2, r)], (x0, e * y, z), (s, 0, 0), arm, seg=12)
            self.tube([(x0, -y, z), (x1 - s * r * 1.5, -y, z), (x1, -y + r * 1.5, z), (x1, y - r * 1.5, z), (x1 - s * r * 1.5, y, z), (x0, y, z)], r, arm, ring=8, steps=22)
            self.turn([(r * 1.25, 0), (r * 1.55, r * 0.6), (r * 1.55, y * 1.5 - r * 0.6), (r * 1.25, y * 1.5)], (x1, -y * 0.75, z), (0, 1, 0), grip, seg=12)
    # ---- files
    def finish(self):
        o = self.o; size = int(os.environ.get("BAKE", o["size"])); t0 = time.time(); s = self.s; kind = [p["mat"] for p in self.pieces]
        part_of = lambda ob: int(round(get_attr(ob, "part")[0])); own = [(h, l) for h, l in self.pairs if kind[part_of(l)] == "own"]; pairs = [(h, l) for h, l in self.pairs if kind[part_of(l)] != "own"]
        solid = [i for i, p in enumerate(self.pieces) if p["mat"] in ("tex", "tint") and not p["at"]]; see = any(m == "see" for m in kind)
        def uvs(low):
            hide_inside(low, solid); unwrap(low, 0.003, 62); top = max(c[2] for c in low.bound_box); weight_uvs(low, lambda f: 0.35 if f.normal.z < -0.6 else 1.2 if f.normal.z > 0.5 and f.calc_center_median().z > top * 0.3 else 1.0, 0.003)
        shines = any(isinstance(n.channels["emit"], bpy.types.NodeSocket) or max(n.channels["emit"]) > 0 for n in ALL); final = None
        if pairs:
            wide = max(float((coords(h).max(0) - coords(h).min(0)).max()) for h, _ in pairs) * 1.15 + 0.2
            final, maps = bake_apart(pairs, self.name, uvs, size, 0.016 * s, 0.06 * s, ("normal", "color", "mra") + (("emit",) if shines else ()), gap=wide, small=("emit",) if see else ("emit", "mra"))
            if not shines: maps["emit"] = np.zeros((size, size, 4), np.float32)
            save_maps(self.name, maps, self._occlusion(final, kind, size // 2, s), size, o["ao"], see=see, quality=o["quality"])
        write(self.name, self.pieces, ([final] if final else []) + [l for _, l in own], o)
        kb = sum(os.path.getsize(f"{OUT}/{f}") for f in os.listdir(OUT) if f.startswith(self.name + ".") or f.startswith(self.name + "_")) // 1024
        print(f"  {self.name}: {kb} KB in all, baked in {time.time() - t0:.0f} s", flush=True)
    def _occlusion(self, low, kind, size, s):
        """Dark corners, without the see-through pieces (they neither get them nor cast them)."""
        ob = low.copy(); ob.data = low.data.copy(); bpy.context.scene.collection.objects.link(ob); low.hide_render = True; bad = [i for i, m in enumerate(kind) if m == "see"]
        if bad:
            pt = np.rint(get_attr(ob, "part")).astype(int); bm = bmesh.new(); bm.from_mesh(ob.data); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[v for v in bm.verts if pt[v.index] in bad], context="VERTS"); bm.to_mesh(ob.data); bm.free()
        if len(ob.data.polygons) == 0: bpy.data.objects.remove(ob); low.hide_render = False; return None
        sc = bpy.context.scene
        if sc.world is None: sc.world = bpy.data.worlds.new("W")
        sc.world.light_settings.distance = 0.16 * s; sc.cycles.samples = 24; sc.cycles.use_denoising = False; sc.render.bake.use_selected_to_active = False; sc.render.bake.margin = 8; activate(ob)
        img = common._bake_target(ob, size, "bake_ao"); bpy.ops.object.bake(type="AO"); a = common._pixels(img); bpy.data.images.remove(img); bpy.data.objects.remove(ob); low.hide_render = False
        return np.where(a[..., 3] > 0.01, a[..., 0], 1.0)

def hide_inside(low, solid, rays=20):
    """Deletes faces of the fixed solid pieces that nobody can ever see (buried in another piece). Moving and see-through pieces hide nothing and keep their faces."""
    from mathutils.bvhtree import BVHTree
    from mathutils import Vector
    me = low.data; co = coords(low); pt = np.rint(get_attr(low, "part")).astype(int); polys = [tuple(p.vertices) for p in me.polygons]; fixed = [i for i, p in enumerate(polys) if pt[p[0]] in solid]
    tree = BVHTree.FromPolygons([tuple(v) for v in co], [polys[i] for i in fixed]); drop = []
    def sphere(n): k = np.arange(n) + 0.5; ph = np.arccos(1 - 2 * k / n); th = math.pi * (1 + 5 ** 0.5) * k; return np.stack([np.cos(th) * np.sin(ph), np.sin(th) * np.sin(ph), np.cos(ph)], 1)
    few, many = sphere(rays), sphere(rays * 14)     # (a few directions settle most faces; one that seems hidden is tried again with many: narrow gaps between rings and discs)
    seen = lambda pts, nrm, dirs: any(d @ nrm >= 0.03 and any(tree.ray_cast(Vector(q + nrm * 0.0015), Vector(d), 9.0)[0] is None for q in pts) for d in dirs); rnd = np.random.default_rng(5); big = 0.004 * float(np.prod(np.sort(co.max(0) - co.min(0))[1:]))
    for i in fixed:
        p = me.polygons[i]; nrm = np.array(p.normal); mid = np.array(p.center); pts = [mid] + [mid * 0.15 + co[v] * 0.85 for v in p.vertices[:4]]
        if p.area > big: W_ = rnd.dirichlet(np.full(len(p.vertices), 0.8), int(min(60, 12 + 12 * p.area / big))); pts += list(W_ @ co[list(p.vertices)])
        if not seen(pts, nrm, few) and not seen(pts[:5], nrm, many): drop.append(i)
    bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.faces[i] for i in drop], context="FACES"); bm.to_mesh(me); bm.free(); me.update(); print(f"  hidden faces dropped: {len(drop)} of {len(polys)}", flush=True)

def write(name, pieces, obs, o):
    """<name>.bytes, read by PixelDeviceModels.cs: 'PDM1', number of pieces, glow, the kept parts' names; then per piece: name, where it hangs, flags (1 swap, 2 open, 4 home, 8 fit, 16 / 32 / 64 repeats along the game's x / y / z, 128 round), material kind, the box its
    positions are packed in, and packed positions, normals, tangents, uvs, triangles. A see-through piece gets its inside drawn first."""
    data = {i: [] for i in range(len(pieces))}
    for ob in obs:
        if any(len(p.vertices) > 3 for p in ob.data.polygons): modify(ob, "TRIANGULATE", keep_custom_normals=True)
        me = ob.data
        if not me.uv_layers: me.uv_layers.new(name="UV")
        me.calc_tangents(); n = len(me.loops); vi = np.zeros(n, np.int32); me.loops.foreach_get("vertex_index", vi); co = coords(ob)[vi]
        def loop(what, dim): a = np.zeros(n * dim, np.float32); me.loops.foreach_get(what, a); return a.reshape(-1, dim)
        no, ta, bs = loop("normal", 3), loop("tangent", 3), loop("bitangent_sign", 1)[:, 0]; uv = np.zeros(n * 2, np.float32); me.uv_layers.active.data.foreach_get("uv", uv); uv = uv.reshape(-1, 2); pt = np.rint(get_attr(ob, "part")[vi]).astype(int)
        for i in np.unique(pt): m = pt == i; data[i].append((co[m], no[m], ta[m], bs[m], uv[m]))
    sw = lambda v: np.stack([v[:, 0], v[:, 2], v[:, 1]], -1)     # Blender -> the game: Y and Z change places (which mirrors: winding and bitangent flip)
    text = lambda f, t: f.write(bytes([len(t)]) + t.encode("ascii")); short = lambda a: np.clip(np.rint(np.asarray(a) * 32767), -32767, 32767).astype("<i2").tobytes(); total = 0; os.makedirs(OUT, exist_ok=True); used = [i for i in data if data[i]]
    with open(f"{OUT}/{name}.bytes", "wb") as f:
        f.write(b"PDM1" + struct.pack("<ifi", len(used), o["glow"], len(o["keep"])))
        for t in o["keep"]: text(f, t)
        for i in used:
            p = pieces[i]; co, no, ta, bs, uv = (np.concatenate(x) for x in zip(*data[i]))
            if p["home"]: at, sz = (np.array(q, float) for q in p["home"]); unit = lambda v: v / np.maximum(np.linalg.norm(v, axis=1, keepdims=True), 1e-9); co, no, ta = (co - at) / sz, unit(no * sz), unit(ta / sz)
            P, N, T, W = sw(co), sw(no), sw(ta), -bs
            key = np.concatenate([np.rint(P * 20000), np.rint(N * 500), np.rint(T * 60), W[:, None], np.rint(uv * 16000)], 1).astype(np.int64); _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); tris = inv.reshape(-1, 3)[:, ::-1]; P, N, T, W, uv = P[first], N[first], T[first], W[first], uv[first]
            if p["mat"] == "see": k = len(P); P, N, T, W, uv = np.concatenate([P, P]), np.concatenate([N, -N]), np.concatenate([T, T]), np.concatenate([W, -W]), np.concatenate([uv, uv]); tris = np.concatenate([(tris + k)[:, ::-1], tris])
            lo, hi = P.min(0), P.max(0); c, h = (lo + hi) / 2, np.maximum((hi - lo) / 2, 1e-4); assert len(P) < 65000; total += len(tris)
            g = np.cross(P[tris[:, 1]] - P[tris[:, 0]], P[tris[:, 2]] - P[tris[:, 0]]); ok = np.linalg.norm(g, axis=1) > 1e-9; face = (np.einsum("ij,ij->i", g, N[tris].mean(1)) > 0)[ok].mean()
            text(f, p["name"]); text(f, p["at"]); f.write(struct.pack("<i", int(p["swap"]) + 2 * int(p["open"]) + 4 * int(p["home"] is not None) + 8 * int(p["fit"]) + 16 * ("x" in p["tile"]) + 32 * ("z" in p["tile"]) + 64 * ("y" in p["tile"]) + 128 * int(p["round"]))); f.write(struct.pack("<3f", *sw(np.array([p["home"][1]], float))[0]) if p["fit"] else b""); f.write(struct.pack("<i3f3fii", MATS[p["mat"]], *c, *h, len(P), tris.size))
            f.write(short((P - c) / h)); f.write(short(N)); f.write(short(np.concatenate([T, W[:, None]], 1))); f.write(np.clip(np.rint(uv * 65535), 0, 65535).astype("<u2").tobytes()); f.write(tris.astype("<u2").tobytes())
            print(f"  piece {p['name']} on '{p['at']}' ({p['mat']}{', swap' if p['swap'] else ''}): {len(P)} vertices, {len(tris)} triangles, {lo.round(2)} to {hi.round(2)}, facing out {face:.3f}", flush=True)
    print(f"EXPORT {name}: {len(used)} pieces, {total} triangles, {os.path.getsize(f'{OUT}/{name}.bytes') // 1024} KB", flush=True)

def run_devices(names):
    import glob, importlib
    for f in sorted(glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)), "devices_*.py"))): importlib.import_module(os.path.basename(f)[:-3])
    for name in names or list(DEVICES):
        t = time.time(); reset(); ALL.clear(); fn, opts = DEVICES[name]; k = DKit(name, opts); fn(k); print(f"{name}: {len(k.pairs)} parts, high {sum(len(h.data.polygons) for h, _ in k.pairs)}, low {sum(tri_count(l) for _, l in k.pairs)}, built in {time.time() - t:.0f} s", flush=True); k.finish()

if __name__ == "__main__":
    import dkit; dkit.run_devices(sys.argv[1:])
