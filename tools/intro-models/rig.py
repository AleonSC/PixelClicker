"""Shared bits of the studio intro's Blender models (see README.md): rigged models (named nodes, one texture atlas per model), the two
files the game reads ('PIM1' = a model, 'PIA1' = the performance) and reading them back for the previews. The game side is Assets/Scripts/PixelIntroModel.cs.

Blender axes: X right, Z up, -Y towards the camera. Unity: X right, Y up, -Z towards the camera, so (x, y, z) -> (x, z, y) (to_unity). Read and
written the same way by C#'s BinaryReader (little-endian; a string = one length byte + ASCII)."""
import math, os, struct, sys
HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.environ.setdefault("BLOCK_WORK", os.environ.get("INTRO_WORK", os.path.join(HERE, ".work")))
sys.path.insert(0, os.path.join(HERE, "..", "block-models"))
import common
from common import *
from kit import M, lin, rot, curve, smooth, metal
from PIL import Image, ImageDraw, ImageFilter

OUT = os.path.join(common.REPO, "Assets", "Resources", "IntroModels")

def to_unity(v):
    """Blender -> Unity (and back: the swap is its own opposite)."""
    v = np.asarray(v, np.float64)
    return np.stack([v[..., 0], v[..., 2], v[..., 1]], -1)

def text(s):
    b = s.encode("ascii"); assert len(b) < 128
    return struct.pack("<B", len(b)) + b

# ---------------------------------------------------------------- building a model

class Model:
    """Named nodes with pivots; every object added belongs to one node. finish() bakes ONE atlas for all of them and writes <name>.bytes + pictures."""
    def __init__(self, name, seed=1):
        self.name, self.nodes, self.objs = name, [], []
        self.rng = np.random.default_rng(seed)

    def node(self, name, at=(0, 0, 0), parent=None):
        """A new node; 'at' = its pivot (in the model's rest pose), parent = an earlier node's number (None = a root)."""
        self.nodes.append(dict(name=name, pivot=np.array(at, float), parent=-1 if parent is None else parent))
        return len(self.nodes) - 1

    def add(self, node, ob, gc=None, weight=1.0, id=None):
        """A finished object (with its material) becomes part of a node. gc = the coordinates its material sees (default: the model's own),
        weight = how much texture it gets."""
        n = len(ob.data.vertices)
        set_attr(ob, "node", np.full(n, node)); set_attr(ob, "part", 0.0); set_attr(ob, "shell", 0.0)
        set_attr(ob, "gc", coords(ob) if gc is None else gc, "FLOAT_VECTOR")
        set_attr(ob, "id", float(self.rng.random()) if id is None else id)
        set_attr(ob, "tw", weight)
        self.objs.append(ob)
        return ob

    def finish(self, size, apart=False, hidden=False, ao=0.6, quality=90):
        """apart = occlusion is baked with every node on its own spot (for things that move: no stuck shadows); hidden = drop faces nobody can see."""
        ob = join(self.objs, self.name)
        if hidden: drop_hidden(ob, [Part()], (0.0,), 22)
        unwrap(ob, 0.003, 66)
        tw = get_attr(ob, "tw"); face_weight = [float(tw[p.vertices[0]]) for p in ob.data.polygons]
        weight_uvs(ob, lambda f: face_weight[f.index], 0.003)
        maps = bake(ob, None, size, channels=("normal", "color", "mra", "emit"))
        rest = coords(ob).copy()
        if apart:
            node = np.rint(get_attr(ob, "node")).astype(int)
            set_coords(ob, rest + np.stack([(node % 6) * 1.5, (node // 6) * 1.5, node * 0.0], -1))
        occlusion = bake_ao(ob, size // 2, 32, 0.12)
        set_coords(ob, rest)
        common.OUT = OUT
        save_maps(self.name, maps, occlusion, size, ao, quality=quality)
        self.export(ob)
        return ob

    def export(self, ob):
        """'PIM1', node count; per node: name, parent, place relative to the parent, vertex and index count, positions (float, round the pivot),
        normals and tangents (int16), uvs (uint16), triangles (uint16)."""
        if any(len(p.vertices) > 3 for p in ob.data.polygons): modify(ob, "TRIANGULATE", keep_custom_normals=True)
        me = ob.data; me.calc_tangents(); n = len(me.loops)
        vi = np.zeros(n, np.int32); me.loops.foreach_get("vertex_index", vi)
        co = coords(ob)[vi]
        def loops(attr, dim):
            a = np.zeros(n * dim, np.float32); me.loops.foreach_get(attr, a); return a.reshape(-1, dim)
        no, ta, bs = loops("normal", 3), loops("tangent", 3), loops("bitangent_sign", 1)[:, 0]
        uv = np.zeros(n * 2, np.float32); me.uv_layers.active.data.foreach_get("uv", uv); uv = uv.reshape(-1, 2)
        node = np.rint(get_attr(ob, "node")[vi]).astype(int)
        q = lambda a: np.clip(np.rint(np.asarray(a) * 32767), -32767, 32767).astype("<i2").tobytes()
        out = bytearray(b"PIM1" + struct.pack("<i", len(self.nodes))); total = [0, 0]; bad = []
        for i, nd in enumerate(self.nodes):
            local = nd["pivot"] - (self.nodes[nd["parent"]]["pivot"] if nd["parent"] >= 0 else 0)
            out += text(nd["name"]) + struct.pack("<i3f", nd["parent"], *to_unity(local))
            use = np.nonzero(node == i)[0]                       # (whole triangles: a triangle's three loops share a node)
            if len(use) == 0: out += struct.pack("<ii", 0, 0); continue
            P, N, T = to_unity(co[use] - nd["pivot"]), to_unity(no[use]), to_unity(ta[use])
            W = -bs[use]                                          # (the axis swap mirrors the space, which flips the bitangent and the winding)
            U = uv[use]
            key = np.concatenate([np.rint(P * 20000), np.rint(N * 500), np.rint(T * 60), W[:, None], np.rint(U * 16000)], 1).astype(np.int32)
            _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True)
            tris = inv.reshape(-1, 3)[:, ::-1]
            P, N, T, W, U = P[first], N[first], T[first], W[first], U[first]
            assert len(P) < 65000, (nd["name"], len(P))
            out += struct.pack("<ii", len(P), tris.size) + P.astype("<f4").tobytes() + q(N) + q(np.concatenate([T, W[:, None]], 1))
            out += np.clip(np.rint(U * 65535), 0, 65535).astype("<u2").tobytes() + tris.astype("<u2").tobytes()
            total[0] += len(P); total[1] += len(tris)
            a, b, c = P[tris[:, 0]], P[tris[:, 1]], P[tris[:, 2]]
            g = np.cross(b - a, c - a); ok = np.linalg.norm(g, axis=1) > 1e-10
            bad.append(1 - (np.einsum("ij,ij->i", g, N[tris].mean(1)) > 0)[ok])
        os.makedirs(OUT, exist_ok=True)
        with open(f"{OUT}/{self.name}.bytes", "wb") as f: f.write(out)
        print(f"EXPORT {self.name}: {len(self.nodes)} nodes, {total[0]} vertices, {total[1]} triangles, {len(out) // 1024} KB; "
              f"facing out {1 - np.concatenate(bad).mean():.4f}", flush=True)

# ---------------------------------------------------------------- reading the files back (previews: what the game gets)

class Reader:
    def __init__(self, path): self.d, self.at = open(path, "rb").read(), 0
    def get(self, fmt):
        v = struct.unpack_from("<" + fmt, self.d, self.at); self.at += struct.calcsize("<" + fmt); return v
    def arr(self, dtype, count):
        a = np.frombuffer(self.d, dtype, count, self.at); self.at += a.nbytes; return a
    def text(self):
        n = self.get("B")[0]; s = self.d[self.at:self.at + n].decode("ascii"); self.at += n; return s

def load_model(name):
    r = Reader(f"{OUT}/{name}.bytes"); assert r.arr("S4", 1)[0] == b"PIM1"
    nodes = []
    for _ in range(r.get("i")[0]):
        nd = dict(name=r.text()); nd["parent"] = r.get("i")[0]; nd["pos"] = np.array(r.get("3f")); nv, ni = r.get("ii"); nd["nv"] = nv
        if nv:
            nd["P"] = r.arr("<f4", nv * 3).reshape(-1, 3); nd["N"] = r.arr("<i2", nv * 3).reshape(-1, 3) / 32767
            r.arr("<i2", nv * 4); nd["uv"] = r.arr("<u2", nv * 2).reshape(-1, 2) / 65535; nd["tris"] = r.arr("<u2", ni).reshape(-1, 3).astype(np.int64)
        nodes.append(nd)
    assert r.at == len(r.d)
    return nodes

def baked_material(name):
    """The model's pictures as a Blender material (like the game's)."""
    n = Nodes(name + " baked")
    def tex(suffix, data):
        t = n.node("ShaderNodeTexImage"); t.image = bpy.data.images.load(f"{OUT}/{name}_{suffix}"); t.image.colorspace_settings.name = "Non-Color" if data else "sRGB"; return t
    mask = tex("Mask.png", True); sep = n.node("ShaderNodeSeparateColor"); n.put(sep.inputs[0], mask.outputs[0])
    nm = n.node("ShaderNodeNormalMap"); n.put(nm.inputs[1], tex("Normal.jpg", True).outputs[0])
    shine = tex("Glow.jpg", False).outputs[0] if os.path.exists(f"{OUT}/{name}_Glow.jpg") else (0, 0, 0)
    return n.done(tex("Color.jpg", False).outputs[0], sep.outputs[0], n.math("SUBTRACT", 1.0, mask.outputs[1]), shine, nm.outputs[0])

def place_model(name, parent=None):
    """Builds the model's nodes in the scene, in their rest places. Returns {node name: object}."""
    mat, made, objs = baked_material(name), {}, []
    for nd in load_model(name):
        if nd["nv"]:
            ob = fast_mesh(nd["name"], to_unity(nd["P"]), nd["tris"][:, ::-1])
            me = ob.data; uvl = me.uv_layers.new(name="UV"); vi = np.zeros(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", vi)
            uvl.data.foreach_set("uv", nd["uv"][vi].astype(np.float32).ravel())
            me.normals_split_custom_set_from_vertices(to_unity(nd["N"]))
            me.materials.append(mat)
        else:
            ob = bpy.data.objects.new(nd["name"], None); bpy.context.scene.collection.objects.link(ob)
        ob.parent = objs[nd["parent"]] if nd["parent"] >= 0 else parent
        ob.location = to_unity(nd["pos"])
        objs.append(ob); made[nd["name"]] = ob
    return made
