"""Shared toolkit of the Blender block models (see README.md): node helpers, baking, the .bytes model file and previews.

A model script (chest.py, meteor.py, oak.py) builds a HIGH mesh (all the detail) and a LOW mesh (the game mesh), both made of rigid
PARTS (vertex attribute 'part'); bake() draws the high mesh's surface into the low mesh's textures; export() writes the game files.
Blender: Z up, the block's front looks to -Y, the block fills -0.5..0.5. Unity: Y up, front looks to +Z (see to_unity).
"""
import math, os, struct, sys
import bpy, bmesh
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(REPO, "Assets", "Resources", "BlockModels")
WORK = os.environ.get("BLOCK_WORK", os.path.join(HERE, ".work"))
os.makedirs(WORK, exist_ok=True)

# ---------------------------------------------------------------- scene / meshes

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    s.cycles.device = "CPU"
    s.cycles.use_adaptive_sampling = True
    s.view_settings.view_transform = "Standard"
    return s

def activate(ob, others=()):
    bpy.ops.object.select_all(action="DESELECT")
    for o in others: o.select_set(True)
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob

def new_mesh(name, verts, faces, mat=None, smooth=True):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], [tuple(int(i) for i in f) for f in faces])
    me.update()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    if mat is not None: me.materials.append(mat)
    if smooth: me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool))
    return ob

def fast_mesh(name, verts, tris, mat=None):
    """Like new_mesh for big triangle meshes (numpy arrays)."""
    me = bpy.data.meshes.new(name)
    n, m = len(verts), len(tris)
    me.vertices.add(n); me.vertices.foreach_set("co", np.asarray(verts, np.float32).ravel())
    me.loops.add(m * 3); me.loops.foreach_set("vertex_index", np.asarray(tris, np.int32).ravel())
    me.polygons.add(m)
    me.polygons.foreach_set("loop_start", np.arange(0, m * 3, 3, dtype=np.int32))
    me.update(calc_edges=True); me.validate()
    me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool))
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    if mat is not None: me.materials.append(mat)
    return ob

def set_attr(ob, name, values, kind="FLOAT"):
    """A per-vertex attribute (FLOAT = n values, FLOAT_VECTOR = n x 3)."""
    me = ob.data
    a = me.attributes.get(name) or me.attributes.new(name, kind, "POINT")
    v = np.asarray(values, np.float32)
    if v.ndim == 0: v = np.full(len(me.vertices), float(v), np.float32)
    a.data.foreach_set("vector" if kind == "FLOAT_VECTOR" else "value", v.ravel())

def get_attr(ob, name, dim=1):
    me = ob.data
    out = np.zeros(len(me.vertices) * dim, np.float32)
    a = me.attributes.get(name)
    if a is not None: a.data.foreach_get("vector" if dim == 3 else "value", out)
    return out if dim == 1 else out.reshape(-1, 3)

def coords(ob):
    out = np.zeros(len(ob.data.vertices) * 3, np.float32)
    ob.data.vertices.foreach_get("co", out)
    return out.reshape(-1, 3)

def set_coords(ob, co):
    ob.data.vertices.foreach_set("co", np.asarray(co, np.float32).ravel()); ob.data.update()

def join(obs, name):
    obs = [o for o in obs if o is not None]
    activate(obs[0], obs)
    if len(obs) > 1: bpy.ops.object.join()
    ob = bpy.context.view_layer.objects.active
    ob.name = name
    return ob

def modify(ob, kind, **settings):
    m = ob.modifiers.new(kind, kind)
    for k, v in settings.items(): setattr(m, k, v)
    activate(ob)
    bpy.ops.object.modifier_apply(modifier=m.name)

def drop_hidden(ob, parts, damages=(0.0, 0.5, 1.0), rays=26):
    """Deletes the faces nobody can ever see (backs of planks, undersides of coins...) in any of these poses: fewer triangles, more texture for the rest."""
    from mathutils.bvhtree import BVHTree
    from mathutils import Vector
    rest = coords(ob); me = ob.data; n = len(me.polygons); seen = np.zeros(n, bool)
    k = np.arange(rays) + 0.5; ph = np.arccos(1 - 2 * k / rays); th = math.pi * (1 + 5 ** 0.5) * k
    dirs = np.stack([np.cos(th) * np.sin(ph), np.sin(th) * np.sin(ph), np.cos(ph)], 1)
    for dmg in damages:
        pose(ob, parts, dmg, rest); co = coords(ob); polys = [tuple(p.vertices) for p in me.polygons]
        tree = BVHTree.FromPolygons([tuple(v) for v in co], polys)
        for i, p in enumerate(me.polygons):
            if seen[i]: continue
            nrm = np.array(p.normal); mid = np.array(p.center); pts = [mid] + [mid * 0.15 + co[v] * 0.85 for v in p.vertices[:4]]
            for d in dirs:
                if d @ nrm < 0.06: continue
                if any(tree.ray_cast(Vector(q + nrm * 0.0007), Vector(d), 3.0)[0] is None for q in pts): seen[i] = True; break
    set_coords(ob, rest)
    bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[bm.faces[i] for i in np.nonzero(~seen)[0]], context="FACES"); bm.to_mesh(me); bm.free(); me.update()
    print(f"  hidden faces dropped: {n - seen.sum()} of {n}", flush=True)

def lathe_mesh(profile, center, axis, mat, seg=12, spin=0.0):
    """profile = [(radius, height)...], turned round 'axis' at 'center' (facing out). A profile that ends where it began makes a closed ring."""
    loop = len(profile) > 3 and tuple(profile[0]) == tuple(profile[-1]) and profile[0][0] > 1e-6
    if loop: profile = profile[:-1]
    a = np.array(axis, float); a /= np.linalg.norm(a)
    u = np.cross(a, [0, 0, 1] if abs(a[2]) < 0.9 else [1, 0, 0]); u /= np.linalg.norm(u); w = np.cross(a, u)
    vs, fs, rings = [], [], []
    for r, h in profile:
        if r < 1e-6: rings.append([len(vs)]); vs.append(np.array(center) + a * h); continue
        rings.append(list(range(len(vs), len(vs) + seg)))
        for k in range(seg):
            t = 2 * math.pi * k / seg + spin
            vs.append(np.array(center) + a * h + r * (math.cos(t) * u + math.sin(t) * w))
    for A, B in zip(rings, rings[1:] + (rings[:1] if loop else [])):
        for k in range(seg):
            k2 = (k + 1) % seg
            if len(A) == 1 and len(B) == 1: continue
            if len(A) == 1: fs.append((A[0], B[k], B[k2]))
            elif len(B) == 1: fs.append((A[k], B[0], A[k2]))
            else: fs.append((A[k], B[k], B[k2], A[k2]))
    ob = new_mesh("lathe", vs, fs, mat); m = ob.data
    fix_normals(ob)
    if loop:
        if sum(np.array(p.normal) @ (np.array(p.center) - np.array(center)) * p.area for p in m.polygons) < 0: m.flip_normals()
        return ob
    r_ends, r_most = max(profile[0][0], profile[-1][0]), max(r for r, _ in profile)
    if min(profile[0][0], profile[-1][0]) > 1e-6 and len(profile) > 2 and r_ends <= min(r for r, _ in profile[1:-1]) and r_ends < r_most * 0.995:     # a disc or collar round a shaft (both ends on the shaft): it faces outwards
        if sum(np.array(p.normal) @ (np.array(p.center) - np.array(center) - a * ((np.array(p.center) - np.array(center)) @ a)) * p.area for p in m.polygons) < 0: m.flip_normals()
        return ob
    # an open shape can come out inside out: a cup or bell must face away from its axis, a flat plate along it
    out, up = 0.0, 0.0
    for p in m.polygons:
        q = np.array(p.center) - np.array(center); r = q - a * (q @ a); n = np.array(p.normal); up += p.area * (n @ a); out += p.area * (n @ r) / max(1e-6, np.linalg.norm(r))
    if (out if len(rings[0]) == 1 and rings[0] != rings[-1] and abs(out) > 1.2 * abs(up) else up) < -1e-7: m.flip_normals()
    return ob

def fix_normals(ob):
    bm = bmesh.new(); bm.from_mesh(ob.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(ob.data); bm.free()

def tube_mesh(points, radii, mat, ring=6, closed=False):
    """A tube along the points (radii: one number or one per point)."""
    P = np.array(points, float); n = len(P); radii = np.full(n, radii) if np.isscalar(radii) else np.array(radii); vs, fs = [], []
    u = np.array([0.31, 0.17, 0.93])
    for i in range(n):
        t = P[(i + 1) % n] - P[i - 1] if closed or 0 < i < n - 1 else (P[1] - P[0] if i == 0 else P[-1] - P[-2]); t /= np.linalg.norm(t)
        u = u - t * (u @ t); u /= np.linalg.norm(u); w = np.cross(t, u)          # (the frame is carried along, so the tube never twists)
        for k in range(ring): q = 2 * math.pi * k / ring; vs.append(P[i] + radii[i] * (math.cos(q) * u + math.sin(q) * w))
    for i in range(n if closed else n - 1):
        for k in range(ring): a, b, k2 = i * ring, ((i + 1) % n) * ring, (k + 1) % ring; fs.append((a + k, a + k2, b + k2, b + k))
    if not closed: fs += [tuple(range(ring)), tuple(range((n - 1) * ring, n * ring))]
    ob = new_mesh("tube", vs, fs, mat); fix_normals(ob); return ob

def tri_count(ob): return sum(len(p.vertices) - 2 for p in ob.data.polygons)

# ---------------------------------------------------------------- numpy noise (tileable is not needed)

def _hash(ix, iy, iz, seed):
    h = (ix.astype(np.int64) * 374761393 + iy.astype(np.int64) * 668265263 + iz.astype(np.int64) * 2147483647 + seed * 1274126177) & 0xFFFFFFFF
    h = ((h ^ (h >> 13)) * 1274126177) & 0xFFFFFFFF
    h = ((h ^ (h >> 16)) * 2246822519) & 0xFFFFFFFF
    return ((h ^ (h >> 13)) & 0xFFFFFF) / float(0xFFFFFF)

def vnoise(p, scale, seed=0):
    """Smooth value noise 0..1 at points p (n x 3)."""
    q = p * scale
    i = np.floor(q).astype(np.int64); f = q - i
    u = f * f * f * (f * (f * 6 - 15) + 10)
    r = 0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                w = (u[..., 0] if dx else 1 - u[..., 0]) * (u[..., 1] if dy else 1 - u[..., 1]) * (u[..., 2] if dz else 1 - u[..., 2])
                r = r + w * _hash(i[..., 0] + dx, i[..., 1] + dy, i[..., 2] + dz, seed)
    return r

def fbm(p, scale, octaves=4, seed=0, gain=0.5):
    a, s, t = 1.0, 0.0, 0.0
    for o in range(octaves):
        s = s + a * vnoise(p, scale * 2 ** o, seed + o * 17); t += a; a *= gain
    return s / t

def smoothstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)

def smin(a, b, k):
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1)
    return b * (1 - h) + a * h - k * h * (1 - h)

def smax(a, b, k): return -smin(-a, -b, k)

# ---------------------------------------------------------------- shader nodes

class Nodes:
    """A small wrapper that makes node graphs readable: every method returns an output socket (or takes numbers)."""
    def __init__(self, name):
        self.mat = bpy.data.materials.new(name)
        self.mat.use_nodes = True
        self.t = self.mat.node_tree
        self.t.nodes.clear()
        self.channels = {}
    def node(self, kind, **props):
        n = self.t.nodes.new(kind)
        for k, v in props.items(): setattr(n, k, v)
        return n
    def put(self, sock, v):
        if v is None: return
        if isinstance(v, bpy.types.NodeSocket): self.t.links.new(v, sock)
        elif sock.type == "RGBA" and not np.isscalar(v): sock.default_value = tuple(v) + ((1.0,) if len(v) == 3 else ())
        elif sock.type == "RGBA": sock.default_value = (v, v, v, 1)
        elif sock.type == "VECTOR" and np.isscalar(v): sock.default_value = (v, v, v)
        else: sock.default_value = v
    def attr(self, name, vector=False):
        n = self.node("ShaderNodeAttribute", attribute_name=name)
        return n.outputs["Vector"] if vector else n.outputs["Fac"]
    def pos(self): return self.node("ShaderNodeTexCoord").outputs["Object"]
    def normal(self): return self.node("ShaderNodeNewGeometry").outputs["True Normal"]
    def pointiness(self): return self.node("ShaderNodeNewGeometry").outputs["Pointiness"]
    def math(self, op, a, b=None, c=None, clamp=False):
        n = self.node("ShaderNodeMath", operation=op, use_clamp=clamp)
        self.put(n.inputs[0], a); self.put(n.inputs[1], b)
        if c is not None: self.put(n.inputs[2], c)
        return n.outputs[0]
    def add(self, a, b): return self.math("ADD", a, b)
    def sub(self, a, b): return self.math("SUBTRACT", a, b)
    def mul(self, a, b): return self.math("MULTIPLY", a, b)
    def sat(self, a): return self.math("MULTIPLY", a, 1.0, clamp=True)
    def range(self, v, a, b, c=0.0, d=1.0, smooth=True):
        n = self.node("ShaderNodeMapRange", interpolation_type="SMOOTHSTEP" if smooth else "LINEAR")
        for i, x in enumerate((v, a, b, c, d)): self.put(n.inputs[i], x)
        return n.outputs[0]
    def vscale(self, v, s):
        n = self.node("ShaderNodeVectorMath", operation="MULTIPLY")
        self.put(n.inputs[0], v); self.put(n.inputs[1], s if not np.isscalar(s) else (s, s, s))
        return n.outputs[0]
    def vadd(self, v, s):
        n = self.node("ShaderNodeVectorMath", operation="ADD")
        self.put(n.inputs[0], v); self.put(n.inputs[1], s)
        return n.outputs[0]
    def xyz(self, v):
        n = self.node("ShaderNodeSeparateXYZ"); self.put(n.inputs[0], v)
        return n.outputs[0], n.outputs[1], n.outputs[2]
    def vec(self, x, y, z):
        n = self.node("ShaderNodeCombineXYZ")
        for i, a in enumerate((x, y, z)): self.put(n.inputs[i], a)
        return n.outputs[0]
    def noise(self, v, scale=5.0, detail=4.0, rough=0.55, distort=0.0, ridged=False):
        n = self.node("ShaderNodeTexNoise")
        if ridged: n.noise_type = "RIDGED_MULTIFRACTAL"
        self.put(n.inputs["Vector"], v)
        for k, x in (("Scale", scale), ("Detail", detail), ("Roughness", rough), ("Distortion", distort)): self.put(n.inputs[k], x)
        return n.outputs[0]
    def voronoi(self, v, scale=5.0, feature="F1", rnd=1.0, out="Distance"):
        n = self.node("ShaderNodeTexVoronoi", feature=feature)
        self.put(n.inputs["Vector"], v); self.put(n.inputs["Scale"], scale); self.put(n.inputs["Randomness"], rnd)
        return n.outputs[out]
    def ramp(self, fac, stops, mode="LINEAR"):
        n = self.node("ShaderNodeValToRGB"); r = n.color_ramp; r.interpolation = mode
        while len(r.elements) < len(stops): r.elements.new(1.0)
        for e, (p, c) in zip(r.elements, sorted(stops, key=lambda s: s[0])):
            e.position = p; e.color = tuple(c) + (1.0,) if not np.isscalar(c) else (c, c, c, 1.0)
        self.put(n.inputs[0], fac)
        return n.outputs[0]
    def mix(self, a, b, f, blend="MIX"):
        n = self.node("ShaderNodeMix", data_type="RGBA", blend_type=blend, clamp_factor=True)
        self.put(n.inputs[0], f); self.put(n.inputs[6], a); self.put(n.inputs[7], b)
        return n.outputs[2]
    def bump(self, height, strength=1.0, distance=0.01, normal=None):
        n = self.node("ShaderNodeBump"); self.put(n.inputs["Height"], height)
        self.put(n.inputs["Strength"], strength); self.put(n.inputs["Distance"], distance)
        if normal is not None: self.put(n.inputs["Normal"], normal)
        return n.outputs[0]
    def done(self, color, metal=0.0, rough=0.5, emit=(0, 0, 0), normal=None, alpha=1.0):
        """The finished surface. show() switches what the material outputs (the whole surface, or one channel for baking; 'mra' = metal, rough and alpha in one)."""
        self.channels = dict(color=color, metal=metal, rough=rough, emit=emit, alpha=alpha, mra=self.vec(metal, rough, alpha))
        self.out = self.node("ShaderNodeOutputMaterial")
        self.bsdf = self.node("ShaderNodeBsdfPrincipled")
        self.emi = self.node("ShaderNodeEmission")
        self.put(self.bsdf.inputs["Base Color"], color); self.put(self.bsdf.inputs["Metallic"], metal)
        self.put(self.bsdf.inputs["Roughness"], rough); self.put(self.bsdf.inputs["Normal"], normal)
        self.put(self.bsdf.inputs["Emission Color"], emit); self.bsdf.inputs["Emission Strength"].default_value = 1.0
        self.put(self.bsdf.inputs["Alpha"], alpha)
        ALL.append(self)
        self.show("pbr")
        return self.mat
    def show(self, channel):
        for l in list(self.emi.inputs[0].links): self.t.links.remove(l)
        if channel in ("pbr", "solid"):      # (solid = the same surface without its see-through: clear parts have no direction to bake)
            a = self.bsdf.inputs["Alpha"]
            for l in list(a.links): self.t.links.remove(l)
            self.put(a, self.channels["alpha"] if channel == "pbr" else 1.0); self.t.links.new(self.bsdf.outputs[0], self.out.inputs[0]); return
        v = self.channels[channel]
        self.put(self.emi.inputs[0], v if isinstance(v, bpy.types.NodeSocket) or not np.isscalar(v) else (v, v, v))
        self.t.links.new(self.emi.outputs[0], self.out.inputs[0])

ALL = []

def show_all(channel):
    for n in ALL: n.show(channel)

# ---------------------------------------------------------------- UVs and baking

def unwrap(ob, margin=0.004, angle=60):
    me = ob.data
    if not me.uv_layers: me.uv_layers.new(name="UV")
    activate(ob)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(angle), island_margin=margin, area_weight=0.0, correct_aspect=False, scale_to_bounds=False)
    bpy.ops.object.mode_set(mode="OBJECT")

def weight_uvs(ob, weight_of_face, margin=0.004):
    """Scales every UV island by its faces' weight (more texture where the player looks) and packs again."""
    import collections
    me = ob.data; uv = me.uv_layers.active.data
    bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); l = bm.loops.layers.uv.active
    seen = set()
    for f in bm.faces:
        if f.index in seen: continue
        isl, stack = [], [f]; seen.add(f.index)
        while stack:
            a = stack.pop(); isl.append(a)
            for lp in a.loops:
                for o in lp.link_loops:
                    if o.face.index in seen: continue
                    if (o[l].uv - lp.link_loop_next[l].uv).length < 1e-5 and (o.link_loop_next[l].uv - lp[l].uv).length < 1e-5:
                        seen.add(o.face.index); stack.append(o.face)
        w = float(np.mean([weight_of_face(a) for a in isl]))
        for a in isl:
            for lp in a.loops: lp[l].uv *= w
    bm.to_mesh(me); bm.free()
    activate(ob)
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.uv.select_all(action="SELECT")
    bpy.ops.uv.pack_islands(rotate=True, scale=True, margin_method="FRACTION", margin=margin)
    bpy.ops.object.mode_set(mode="OBJECT")

BAKE_MAT = None

def _bake_target(low, size, name):
    img = bpy.data.images.new(name, size, size, alpha=True, float_buffer=True)
    img.colorspace_settings.name = "Non-Color"
    for m in low.data.materials:
        t = m.node_tree
        n = t.nodes.get("BAKE") or t.nodes.new("ShaderNodeTexImage")
        n.name = "BAKE"; n.image = img
        for o in t.nodes: o.select = False
        n.select = True; t.nodes.active = n
    return img

def _pixels(img):
    a = np.zeros(img.size[0] * img.size[1] * 4, np.float32); img.pixels.foreach_get(a)
    return a.reshape(img.size[1], img.size[0], 4)

def bake(low, high=None, size=2048, extrusion=0.03, ray=0.0, samples=4, channels=("normal", "color", "metal", "rough", "emit"), small=()):
    """Bakes the high mesh's channels into the low mesh's UVs (high None = the low mesh's own materials); 'small' = the ones that do with half the size. Returns {channel: float image}."""
    s = bpy.context.scene
    s.cycles.samples = samples; s.cycles.use_denoising = False
    s.render.bake.margin = 8; s.render.bake.margin_type = "EXTEND"
    s.render.bake.use_selected_to_active = high is not None
    s.render.bake.cage_extrusion = extrusion; s.render.bake.max_ray_distance = ray
    out = {}
    if high is not None: activate(low, [high])
    else: activate(low)
    for c in channels:
        img = _bake_target(low, size // 2 if c in small else size, "bake_" + c)
        if c == "normal":
            show_all("solid")
            bpy.ops.object.bake(type="NORMAL", normal_space="TANGENT")
        else:
            show_all(c)
            bpy.ops.object.bake(type="EMIT")
        out[c] = _pixels(img).copy(); bpy.data.images.remove(img)
        print("  baked", c, flush=True)
    show_all("pbr")
    if "mra" in out:                         # (three numbers baked in one go)
        m = out.pop("mra")
        for i, k in enumerate(("metal", "rough", "alpha")): out[k] = np.repeat(m[..., i:i + 1], 3, -1)
    return out

def bake_ao(low, size=1024, samples=48, distance=0.25):
    """Ambient occlusion of the low mesh as it stands now (call it with the parts where you want them)."""
    s = bpy.context.scene
    if s.world is None: s.world = bpy.data.worlds.new("W")
    s.world.light_settings.distance = distance
    s.cycles.samples = samples; s.cycles.use_denoising = False
    s.render.bake.use_selected_to_active = False; s.render.bake.margin = 8
    activate(low)
    img = _bake_target(low, size, "bake_ao")
    bpy.ops.object.bake(type="AO")
    a = _pixels(img)[..., 0].copy(); bpy.data.images.remove(img)
    print("  baked ao", flush=True)
    return a

def resize(a, size):
    if a.shape[0] == size: return a
    ch = [np.asarray(Image.fromarray(a[..., i].astype(np.float32), "F").resize((size, size), Image.BOX if a.shape[0] % size == 0 else Image.BICUBIC)) for i in range(a.shape[2])] if a.ndim == 3 \
        else np.asarray(Image.fromarray(a.astype(np.float32), "F").resize((size, size), Image.BICUBIC if a.shape[0] < size else Image.BOX))
    return np.stack(ch, -1) if a.ndim == 3 else ch

def to_srgb(x):
    x = np.clip(x, 0, 1)
    return np.where(x <= 0.0031308, x * 12.92, 1.055 * np.power(np.maximum(x, 1e-8), 1 / 2.4) - 0.055)

def save_maps(name, maps, ao=None, size=2048, ao_in_color=0.75, emit_scale=1.0, emit_ao=0.0, see=False, quality=93):
    """Writes <name>_Color / _Normal / _Mask (metallic in red, smoothness in alpha) / _Glow into Assets/Resources/BlockModels. 'see' = see-through: the colour is a PNG with alpha."""
    os.makedirs(OUT, exist_ok=True)
    def img(a): return Image.fromarray((np.clip(a, 0, 1)[::-1] * 255 + 0.5).astype(np.uint8))
    col = resize(maps["color"][..., :3], size)
    if ao is not None:
        a = resize(ao, size)[..., None]
        # coloured occlusion: dark corners keep the surface's own hue instead of turning grey
        a = np.clip(a, 0, 1); a = 1 - ao_in_color + ao_in_color * a
        col = col * np.power(a, np.clip(1.55 - 0.9 * col / np.maximum(col.max(-1, keepdims=True), 1e-4), 0.6, 1.6))
    n = resize(maps["normal"][..., :3], size) * 2 - 1
    lost = np.abs(np.linalg.norm(n, axis=-1) - 1) > 0.6; n[lost] = (0, 0, 1)      # (places no ray reached: flat, not a random slant)
    n /= np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-6)
    half = size // 2                         # (metal / smoothness / glow are soft: half the size is plenty)
    mask = np.zeros((half, half, 4), np.float32)
    mask[..., 0] = resize(maps["metal"][..., 0], half); mask[..., 1] = 1.0
    mask[..., 3] = 1 - resize(maps["rough"][..., 0], half)
    glow = resize(maps["emit"][..., :3], half) * emit_scale
    if emit_ao > 0 and ao is not None: glow = glow * (1 - emit_ao + emit_ao * np.clip(resize(ao, half), 0, 1) ** 1.6)[..., None]
    if see: glow = glow * np.clip(resize(maps["alpha"][..., :1], half), 0, 1)     # (Unity adds glow at full strength, also on clear glass)
    for old in (f"{name}_Color.jpg", f"{name}_Color.png", f"{name}_Glow.jpg"):
        if os.path.exists(f"{OUT}/{old}"): os.remove(f"{OUT}/{old}")
    if see: img(np.concatenate([to_srgb(col), resize(maps["alpha"][..., :1], size)], -1)).save(f"{OUT}/{name}_Color.png", optimize=True)
    else: img(to_srgb(col)).save(f"{OUT}/{name}_Color.jpg", quality=quality, subsampling=0)
    img(n * 0.5 + 0.5).save(f"{OUT}/{name}_Normal.jpg", quality=95 if quality >= 93 else quality - 4, subsampling=0)
    img(mask).save(f"{OUT}/{name}_Mask.png", optimize=True)
    if glow.max() > 0.02: img(to_srgb(glow)).save(f"{OUT}/{name}_Glow.jpg", quality=90)

# ---------------------------------------------------------------- the model file

def to_unity(v):
    """Blender (right-handed, Z up, front -Y) -> Unity (left-handed, Y up, front +Z)."""
    v = np.asarray(v, np.float64)
    return np.stack([-v[..., 0], v[..., 2], -v[..., 1]], -1)

class Part:
    """How one rigid part moves while the block is hit: turns 'angle' degrees round 'axis' through 'pivot' and shifts by 'move', from damage 'start' to 'end' (0..1)."""
    def __init__(self, pivot=(0, 0, 0), move=(0, 0, 0), axis=(0, 0, 1), angle=0.0, start=0.0, end=1.0):
        self.pivot, self.move, self.axis, self.angle, self.start, self.end = map(lambda x: np.asarray(x, np.float64) if not np.isscalar(x) else float(x), (pivot, move, axis, angle, start, end))
        self.axis = self.axis / max(1e-9, np.linalg.norm(self.axis))

def part_matrix(part, damage):
    k = np.clip((damage - part.start) / max(1e-5, part.end - part.start), 0, 1); k = k * k * (3 - 2 * k)
    a = part.axis / max(1e-9, np.linalg.norm(part.axis)); th = math.radians(part.angle) * k
    K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]])
    R = np.eye(3) + math.sin(th) * K + (1 - math.cos(th)) * K @ K
    return R, part.pivot + part.move * k

def pose(ob, parts, damage, rest):
    """Moves the vertices of 'ob' (rest = its untouched coordinates) to where the parts stand at this damage."""
    idx = np.rint(get_attr(ob, "part")).astype(int); out = rest.copy()
    for i, p in enumerate(parts):
        m = idx == i
        if m.any():
            R, t = part_matrix(p, damage)
            out[m] = (rest[m] - p.pivot) @ R.T + t
    set_coords(ob, out)

SEE, FLAT = 1, 2      # model flags: see-through (alpha in the colour picture); flat cube sides (the game's overlays on the cube's faces fit it)

def export(ob, name, parts, glow=(1.0, 1.0), husk=0.0, flags=0):
    """<name>.bytes: header 'PBM2', counts, flags, glow whole / broken, husk damage, then positions, normals, tangents, uvs, part numbers, triangles, parts.
    Read by PixelBlockModels.cs. See-through: the vertex attribute 'shell' marks the glass; its far side is drawn first, then what is inside, then its near side."""
    me = ob.data
    if any(len(p.vertices) > 3 for p in me.polygons):
        modify(ob, "TRIANGULATE", keep_custom_normals=True)
        me = ob.data
    me.calc_tangents()
    n = len(me.loops)
    vi = np.zeros(n, np.int32); me.loops.foreach_get("vertex_index", vi)
    co = coords(ob)[vi]
    no = np.zeros(n * 3, np.float32); me.loops.foreach_get("normal", no); no = no.reshape(-1, 3)
    ta = np.zeros(n * 3, np.float32); me.loops.foreach_get("tangent", ta); ta = ta.reshape(-1, 3)
    bs = np.zeros(n, np.float32); me.loops.foreach_get("bitangent_sign", bs)
    uv = np.zeros(n * 2, np.float32); me.uv_layers.active.data.foreach_get("uv", uv); uv = uv.reshape(-1, 2)
    part = np.rint(get_attr(ob, "part")[vi]).astype(np.uint8)
    P, N, T = to_unity(co), to_unity(no), to_unity(ta)
    W = -bs                                     # (the axis swap mirrors the space, which flips the bitangent and the winding)
    key = np.concatenate([np.rint(P * 30000), np.rint(N * 500), np.rint(T * 60), W[:, None], np.rint(uv * 16000), part[:, None]], 1).astype(np.int32)
    _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True)
    inv = inv.reshape(-1); tris = inv.reshape(-1, 3)[:, ::-1]
    shell = get_attr(ob, "shell")[vi][first] > 0.5
    P, N, T, W, uv, part = P[first], N[first], T[first], W[first], uv[first], part[first]
    if flags & SEE:                             # (one mesh, drawn in this order, looks right from every side)
        glass = shell[tris].all(1); far = tris[glass]; used, back = np.unique(far, return_inverse=True); k = len(P)
        P, N, T, W, uv, part = (np.concatenate([a, a[used] * s]) for a, s in ((P, 1), (N, -1), (T, 1), (W, -1), (uv, 1), (part, 1)))
        part = part.astype(np.uint8); tris = np.concatenate([(back.reshape(-1, 3) + k)[:, ::-1], tris[~glass], tris[glass]])
    assert len(P) < 65000 and np.abs(P).max() < 0.999, (len(P), np.abs(P).max())
    q = lambda a: np.clip(np.rint(np.asarray(a) * 32767), -32767, 32767).astype("<i2").tobytes()
    os.makedirs(OUT, exist_ok=True)
    with open(f"{OUT}/{name}.bytes", "wb") as f:
        f.write(b"PBM2" + struct.pack("<iiiifff", len(P), tris.size, len(parts), flags, glow[0], glow[1], husk))
        f.write(q(P)); f.write(q(N)); f.write(q(np.concatenate([T, W[:, None]], 1)))
        f.write(np.clip(np.rint(uv * 65535), 0, 65535).astype("<u2").tobytes())
        f.write(part.tobytes()); f.write(tris.astype("<u2").tobytes())
        for p in parts:   # (a mirrored space turns the other way round the mirrored axis)
            f.write(struct.pack("<12f", *to_unity(p.pivot), *to_unity(p.move), *to_unity(p.axis), -p.angle, p.start, p.end))
    # self-check in Unity's own maths: every triangle faces out the way its normals do, and the tangent frame agrees with the UVs
    a, b, c = P[tris[:, 0]], P[tris[:, 1]], P[tris[:, 2]]
    g = np.cross(b - a, c - a); area = np.linalg.norm(g, axis=1); ok = area > 1e-9
    face = (np.einsum("ij,ij->i", g, N[tris].mean(1)) > 0)[ok].mean()
    d1, d2 = uv[tris[:, 1]] - uv[tris[:, 0]], uv[tris[:, 2]] - uv[tris[:, 0]]
    det = d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]; good = ok & (np.abs(det) > 1e-10)
    dpdv = ((c - a) * d1[:, :1] - (b - a) * d2[:, :1]) / np.where(np.abs(det) > 1e-10, det, 1)[:, None]
    bit = np.cross(N[tris[:, 0]], T[tris[:, 0]]) * W[tris[:, 0]][:, None]
    tang = (np.einsum("ij,ij->i", dpdv, bit) > 0)[good].mean()
    print(f"EXPORT {name}: {len(P)} vertices, {len(tris)} triangles, {len(parts)} parts, {os.path.getsize(f'{OUT}/{name}.bytes')//1024} KB; "
          f"facing out {face:.4f}, tangents right {tang:.4f}, bounds {P.min(0).round(3)} {P.max(0).round(3)}", flush=True)

def load_model(name):
    """Reads the .bytes file back (exactly like the game does)."""
    d = open(f"{OUT}/{name}.bytes", "rb").read(); assert d[:4] == b"PBM2"
    nv, ni, np_, flags, glow, broken, husk = struct.unpack_from("<iiiifff", d, 4); o = 32
    def take(dt, count):
        nonlocal o
        a = np.frombuffer(d, dt, count, o); o += a.nbytes; return a
    P = take("<i2", nv * 3).reshape(-1, 3) / 32767; N = take("<i2", nv * 3).reshape(-1, 3) / 32767; T = take("<i2", nv * 4).reshape(-1, 4) / 32767
    uv = take("<u2", nv * 2).reshape(-1, 2) / 65535; part = take("u1", nv); tris = take("<u2", ni).reshape(-1, 3); parts = take("<f4", np_ * 12).reshape(-1, 12)
    assert o == len(d)
    return dict(P=P, N=N, T=T, uv=uv, part=part, tris=tris.astype(np.int64), parts=parts.astype(np.float64), flags=flags, glow=glow, broken=broken, husk=husk)

def posed(m, damage):
    """The model's positions and normals at this damage, in Unity space with the file's own numbers (the same maths as PixelBlockModels.Pose)."""
    P, N = m["P"].copy(), m["N"].copy()
    for i, q in enumerate(m["parts"]):
        s = m["part"] == i
        # Unity turns clockwise seen along the axis in its left-handed space = the usual formula with the same numbers
        R, t = part_matrix(Part(q[0:3], q[3:6], q[6:9], q[9], q[10], q[11]), damage)
        P[s] = (P[s] - q[0:3]) @ R.T + t; N[s] = N[s] @ R.T
    return P, N

# ---------------------------------------------------------------- previews (rendered from the EXPORTED files, not from the source meshes)

def stage(samples=64, res=700, bg=(0.045, 0.05, 0.07), sun=3.2):
    s = reset(); s.cycles.samples = samples; s.cycles.use_denoising = True
    s.render.resolution_x = s.render.resolution_y = res
    w = bpy.data.worlds.new("W"); s.world = w; w.use_nodes = True; t = w.node_tree; t.nodes.clear()
    # a soft sky for the light and reflections, a plain dark backdrop for the camera
    out = t.nodes.new("ShaderNodeOutputWorld"); mix = t.nodes.new("ShaderNodeMixShader"); lp = t.nodes.new("ShaderNodeLightPath")
    sky = t.nodes.new("ShaderNodeBackground"); flat = t.nodes.new("ShaderNodeBackground"); flat.inputs[0].default_value = (*bg, 1)
    ramp = t.nodes.new("ShaderNodeValToRGB"); tc = t.nodes.new("ShaderNodeTexCoord"); sep = t.nodes.new("ShaderNodeSeparateXYZ"); mr = t.nodes.new("ShaderNodeMapRange")
    mr.inputs[1].default_value = -1
    ramp.color_ramp.elements[0].color = (0.10, 0.09, 0.09, 1); ramp.color_ramp.elements[1].color = (0.75, 0.88, 1.1, 1)
    e = ramp.color_ramp.elements.new(0.52); e.color = (0.55, 0.55, 0.56, 1)
    L = t.links.new
    L(tc.outputs["Generated"], sep.inputs[0]); L(sep.outputs[2], mr.inputs[0]); L(mr.outputs[0], ramp.inputs[0]); L(ramp.outputs[0], sky.inputs[0])
    sky.inputs[1].default_value = 0.55
    L(lp.outputs["Is Camera Ray"], mix.inputs[0]); L(sky.outputs[0], mix.inputs[1]); L(flat.outputs[0], mix.inputs[2]); L(mix.outputs[0], out.inputs[0])
    l = bpy.data.lights.new("Sun", "SUN"); l.energy = sun; l.angle = 0.06; l.color = (1, 0.96, 0.9)
    lo = bpy.data.objects.new("Sun", l); lo.rotation_euler = (math.radians(38), math.radians(-14), math.radians(28)); s.collection.objects.link(lo)
    cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam")); s.collection.objects.link(cam); s.camera = cam
    cam.data.type = "PERSP"; cam.data.lens = 70
    return s

def look_from(yaw, pitch, dist=4.6, at=(0, 0, 0)):
    from mathutils import Vector
    c = bpy.context.scene.camera; y, p = math.radians(yaw), math.radians(pitch)
    d = Vector((math.sin(y) * math.cos(p), -math.cos(y) * math.cos(p), math.sin(p)))
    c.location = Vector(at) + d * dist
    c.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler() if pitch < 88 else (0, 0, y)

def place(name, damage=0.0, glow=None, at=(0, 0, 0), turn=0.0):
    m = load_model(name); P, N = posed(m, damage)
    if glow is None: glow = m["glow"] + (m["broken"] - m["glow"]) * damage
    back = lambda v: np.stack([-v[:, 0], -v[:, 2], v[:, 1]], -1)
    ob = fast_mesh(name, back(P), m["tris"][:, ::-1])
    me = ob.data
    uvl = me.uv_layers.new(name="UV"); vi = np.zeros(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", vi)
    uvl.data.foreach_set("uv", m["uv"][vi].astype(np.float32).ravel())
    me.normals_split_custom_set_from_vertices(back(N))
    n = Nodes(name + " baked")
    def tex(suffix, data):
        t = n.node("ShaderNodeTexImage"); t.image = bpy.data.images.load(f"{OUT}/{name}_{suffix}"); t.image.colorspace_settings.name = "Non-Color" if data else "sRGB"; return t
    mask = tex("Mask.png", True); sep = n.node("ShaderNodeSeparateColor"); n.put(sep.inputs[0], mask.outputs[0])
    nm = n.node("ShaderNodeNormalMap"); n.put(nm.inputs[1], tex("Normal.jpg", True).outputs[0])
    rough = n.math("SUBTRACT", 1.0, mask.outputs[1])
    see = m["flags"] & SEE; col = tex("Color.png" if see else "Color.jpg", False)
    shine = tex("Glow.jpg", False).outputs[0] if os.path.exists(f"{OUT}/{name}_Glow.jpg") else (0, 0, 0)
    if see and not isinstance(shine, tuple): d = n.node("ShaderNodeVectorMath"); d.operation = "DIVIDE"; n.put(d.inputs[0], shine); n.put(d.inputs[1], n.math("MAXIMUM", col.outputs[1], 0.05)); shine = d.outputs[0]    # (Blender dims glow on clear parts, Unity does not: save_maps)
    mat = n.done(col.outputs[0], sep.outputs[0], rough, shine, nm.outputs[0], col.outputs[1] if see else 1.0)
    n.bsdf.inputs["Emission Strength"].default_value = glow
    me.materials.append(mat)
    ob.location = at; ob.rotation_euler = (0, 0, math.radians(turn))
    return ob

def ground(z=-0.5, color=(0.09, 0.1, 0.13)):
    ob = new_mesh("Ground", [(-30, -30, z), (30, -30, z), (30, 30, z), (-30, 30, z)], [(0, 1, 2, 3)])
    n = Nodes("Ground"); ob.data.materials.append(n.done(color, 0, 0.6)); return ob

def shoot(path):
    bpy.context.scene.render.filepath = path; bpy.ops.render.render(write_still=True)

def sheet(name, path, damages=(0, 0.5, 1), glow=lambda d: None, res=460, samples=40, turn=-32):
    """A contact sheet: 3/4 view and straight down, one column per damage."""
    rows = []
    for yaw, pitch, dist in ((turn, 32, 4.7), (0, 89, 4.7)):
        row = []
        for d in damages:
            stage(samples, res); ground(); place(name, d, glow(d)); look_from(yaw, pitch, dist, (0, 0, 0.06))
            p = f"{WORK}/_{name}_{pitch}_{d}.png"; shoot(p); row.append(np.asarray(Image.open(p).convert("RGB")))
        rows.append(np.concatenate(row, 1))
    Image.fromarray(np.concatenate(rows, 0)).save(path)
    print("sheet", path, flush=True)

# ---------------------------------------------------------------- sculpting with distance fields (meteor, oak)

class Grid:
    """A box of sample points; field values are numpy arrays of its shape."""
    def __init__(self, lo, hi, voxel):
        self.lo = np.array(lo, np.float32); self.v = voxel
        self.n = np.ceil((np.array(hi) - lo) / voxel).astype(int) + 1
        ax = [self.lo[i] + voxel * np.arange(self.n[i], dtype=np.float32) for i in range(3)]
        self.p = np.stack(np.meshgrid(*ax, indexing="ij"), -1)
    def near(self, coarse, band, fn):
        """coarse + fn(points) where |coarse| < band (the slow detail is only worked out close to the surface)."""
        out = coarse.copy(); m = np.abs(coarse) < band
        out[m] += fn(self.p[m]); return out
    def mesh(self, d, pad=2):
        """The surface d = 0 (inside is negative) as (vertices, triangles facing out)."""
        from skimage.measure import marching_cubes, label
        lumps = label(d < 0, connectivity=1); big = np.bincount(lumps.ravel())[1:].argmax() + 1
        d = np.where((lumps != big) & (d < 0), 0.004, d)                          # crumbs floating next to the piece are dropped
        inside = np.argwhere(lumps == big)
        a = np.maximum(inside.min(0) - pad, 0); b = np.minimum(inside.max(0) + pad + 1, self.n)
        box = d[a[0]:b[0], a[1]:b[1], a[2]:b[2]]
        box = np.pad(box, 1, constant_values=1.0)
        v, f, _, _ = marching_cubes(box, 0.0)
        return (v - 1 + a) * self.v + self.lo, f[:, ::-1] if _outward(v, f) < 0 else f

def _outward(v, f):
    a, b, c = v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]
    return float(np.einsum("ij,ij->i", a, np.cross(b, c)).sum())     # signed volume

def rounded_box(p, half, r):
    q = np.abs(p) - (np.asarray(half, np.float32) - r)
    return np.linalg.norm(np.maximum(q, 0), axis=-1) + np.minimum(q.max(-1), 0) - r

def low_from(high, tris, name, calm=0):
    """A game mesh with about 'tris' triangles that keeps the high mesh's shape and part numbers. calm = smoothing rounds first, so tiny steps and folds don't eat the triangles (the bake still shows them)."""
    ob = high.copy(); ob.data = high.data.copy(); ob.name = name; bpy.context.scene.collection.objects.link(ob)
    if calm: modify(ob, "SMOOTH", factor=0.5, iterations=calm)
    modify(ob, "DECIMATE", ratio=min(1.0, tris / max(1, len(ob.data.polygons))))
    ob.data.polygons.foreach_set("use_smooth", np.ones(len(ob.data.polygons), bool)); ob.data.update()
    return ob

def bake_apart(pairs, name, unwrapping, size, extrusion, ray, channels=("normal", "color", "metal", "rough", "emit"), gap=1.7, small=()):
    """Bakes [(high, low)...]: every pair stands on its own spot while baking, so rays never hit a neighbour. Returns the joined low mesh (back in place) and the maps."""
    spot = lambda k: np.stack([(k % 8) * gap, (k // 8) * gap, k * 0.0], -1)
    for i, pair in enumerate(pairs):
        for ob in pair: set_attr(ob, "slot", i); set_coords(ob, coords(ob) + spot(np.array([i])))
    high = join([h for h, _ in pairs], "High"); low = join([l for _, l in pairs], name)
    off = spot(np.rint(get_attr(low, "slot")).astype(int))
    # hidden faces go first (judged with the pieces in place), then the UVs
    set_coords(low, coords(low) - off); unwrapping(low); off = spot(np.rint(get_attr(low, "slot")).astype(int)); rest = coords(low)
    set_coords(low, rest + off)
    maps = bake(low, high, size, extrusion, ray, channels=channels, small=small)
    bpy.data.objects.remove(high); set_coords(low, rest)
    return low, maps
