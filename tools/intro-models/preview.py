"""Renders the performance from the EXPORTED files, the way the game puts it together.
    python preview.py sheet out.png 0 1.5 2.3 2.9 ...     stills at those seconds, on one picture
    python preview.py video out.mp4                        the whole thing (needs: pip install imageio-ffmpeg)
Settings (environment): RES = picture width (default 640 for stills, 960 for video), SPP = samples, STEP = every n-th frame (video).
The screen's picture is a stand-in (the game films its own galaxy), and the lights only come close to Unity's."""
from rig import *
import show
from mathutils import Matrix, Vector
from PIL import ImageFont

def screen_picture(path, stage):
    """What the arcade screen shows: 0 = plain space, 1 = GAME OVER, 2 = PRESS START, 3 = GET READY."""
    W, H = 640, 360; img = Image.new("RGB", (W, H), (4, 2, 14)); d = ImageDraw.Draw(img); rng = np.random.default_rng(4)
    for i in range(1400):
        k = rng.random(); a = (i & 1) * math.pi + k * 3.4 * math.pi + rng.normal() * 0.18; r = 20 + 210 * k
        x, y = W / 2 + r * math.cos(a), H / 2 + r * math.sin(a) * 0.62
        d.ellipse([x - 1, y - 1, x + 1, y + 1], fill=(int(255 - 110 * k), int(220 - 50 * k), int(170 + 85 * k)))
    font = lambda s: ImageFont.load_default(size=s)
    if stage:
        mid = ("", "GAME OVER", "PRESS START", "GET READY")[stage]
        d.text((W / 2 - 2, H / 2), mid, font=font(70), fill=(255, 64, 76) if stage == 1 else (255, 217, 76), anchor="mm")
        d.text((W / 2, 24), "1UP  004730          HI  999990", font=font(22), fill=(255, 217, 76), anchor="mm")
        d.text((W / 2, H - 34), "INSERT COIN" if stage == 1 else "CREDIT 01", font=font(28), fill=(255, 217, 76), anchor="mm")
    img.save(path)

def emissive(name, color, strength):
    m = Nodes(name); mat = m.done(color, 0, 0.4, color); m.bsdf.inputs["Emission Strength"].default_value = strength; return mat

class Scene:
    def __init__(self, width, samples):
        s = reset(); ALL.clear(); self.s = s; self.show = show.load()
        s.cycles.samples = samples; s.cycles.use_denoising = True; s.cycles.max_bounces = 4
        s.render.resolution_x, s.render.resolution_y = width, width * 9 // 16
        s.render.use_persistent_data = True
        w = bpy.data.worlds.new("W"); s.world = w; w.use_nodes = True; t = w.node_tree
        bg = t.nodes["Background"]; bg.inputs[0].default_value = (0.055, 0.05, 0.085, 1); bg.inputs[1].default_value = 1.0
        # the camera sees a deep space colour, the models get a soft ambient
        out = t.nodes["World Output"]; lp = t.nodes.new("ShaderNodeLightPath"); mix = t.nodes.new("ShaderNodeMixShader"); dark = t.nodes.new("ShaderNodeBackground")
        dark.inputs[0].default_value = (0.0035, 0.0028, 0.012, 1)
        t.links.new(lp.outputs["Is Camera Ray"], mix.inputs[0]); t.links.new(bg.outputs[0], mix.inputs[1]); t.links.new(dark.outputs[0], mix.inputs[2]); t.links.new(mix.outputs[0], out.inputs[0])

        arcade = place_model("Arcade"); self.nodes = dict(arcade)
        root = bpy.data.objects.new("AlienRoot", None); s.collection.objects.link(root); self.nodes["AlienRoot"] = root
        self.nodes.update(place_model("Alien", parent=root))

        # the screen
        self.screens = []
        for i in range(4): p = f"{WORK}/_screen{i}.png"; screen_picture(p, i); self.screens.append(bpy.data.images.load(p))
        q = new_mesh("screen", [(-0.4, -0.172, 1.075), (0.4, -0.172, 1.075), (0.4, -0.172, 1.525), (-0.4, -0.172, 1.525)], [(0, 1, 2, 3)], smooth=False)
        uv = q.data.uv_layers.new(name="UV")
        for i, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))): uv.data[i].uv = c
        n = Nodes("Screen"); tex = n.node("ShaderNodeTexImage"); tex.image = self.screens[0]; self.screen_tex = tex
        q.data.materials.append(n.done((0, 0, 0), 0, 1.0, tex.outputs[0]))
        # the marquee's name (TextMeshPro in the game)
        cu = bpy.data.curves.new("name", "FONT"); cu.body = "GALACTIC ARCADE"; cu.align_x = "CENTER"; cu.align_y = "CENTER"; cu.size = 0.078; cu.offset = 0.0016
        label = bpy.data.objects.new("name", cu); s.collection.objects.link(label); label.location = (0, -0.3035, 1.78); label.rotation_euler = (math.pi / 2, 0, 0)
        label.data.materials.append(flat_mat("Name", lin("#1f0d40")))
        # bulbs
        self.bulb_on, self.bulb_off = emissive("on", lin("#fff2b2"), 2.4), emissive("off", lin("#8a7f55"), 0.25)
        self.bulbs = []
        for i in range(22):
            b = sphere("bulb", 0.0125); b.parent = self.nodes["Bulb%02d" % i]; self.bulbs.append(b)

        # stars round the cabinet
        rng = np.random.default_rng(8080); star = emissive("star", (0.75, 0.82, 1.0), 1.6)
        for i in range(260):
            o = sphere("s", 0.006 + rng.random() ** 4 * 0.022, 8); o.location = ((rng.random() - 0.5) * 30, 6 + rng.random() * 10, (rng.random() - 0.4) * 18); o.data.materials.clear(); o.data.materials.append(star)

        for name, at, colour, power in (("marquee", (0, -0.6, 1.95), lin("#ffc033"), 9), ("screen", (0, -0.7, 1.3), (0.45, 0.55, 1.0), 6),
                                        ("front", (-1.5, -2.5, 1.6), (1, 1, 1), 55), ("pink", (0.9, 1.3, 1.9), lin("#ff4dbf"), 40),
                                        ("cyan", (-1.1, 1.1, 0.4), lin("#33f2ff"), 26), ("fill", (-2.4, -0.8, 0.9), (0.6, 0.65, 1.0), 14)):
            l = bpy.data.lights.new(name, "POINT"); l.energy = power; l.color = colour; l.shadow_soft_size = 0.25
            o = bpy.data.objects.new(name, l); o.location = at; s.collection.objects.link(o)
        cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam")); s.collection.objects.link(cam); s.camera = cam
        cam.data.sensor_fit = "VERTICAL"; cam.data.angle = math.radians(50); cam.data.clip_start = 0.02; self.cam = cam

        self.hose_mats = []
        for n, r0, r1, colour, gloss in self.show["hoses"]:
            self.hose_mats.append(flat_mat(n, lin(*[c / 255 for c in colour]), 1 - gloss))
        self.hoses = [None] * len(self.hose_mats)

    def pose(self, t):
        sh = self.show; i = min(len(sh["frames"]) - 1, int(round(t * sh["fps"])))
        cam, hoses, tracks = sh["frames"][i]
        off = set()
        for name, v in tracks.items():
            o = self.nodes.get(name)
            if o is None: continue
            pos, q, sc, on = v[0:3], v[3:7], v[7:10], v[10]
            o.location = to_unity(pos); o.rotation_mode = "QUATERNION"; o.rotation_quaternion = (q[3], -q[0], -q[2], -q[1])
            o.scale = (sc[0], sc[2], sc[1])
            if not on: off.add(o)
        for o in self.nodes.values():                        # (a hidden node hides what hangs under it, like Unity)
            x = o
            while x is not None and x not in off: x = x.parent
            o.hide_render = x is not None
        root = self.nodes["AlienRoot"]
        for k, pts in enumerate(hoses):
            if self.hoses[k] is not None:
                me = self.hoses[k].data; bpy.data.objects.remove(self.hoses[k]); bpy.data.meshes.remove(me)
            n, r0, r1, _, _ = sh["hoses"][k]
            a, m, b = (to_unity(p) for p in pts)
            s = np.linspace(0, 1, 16)[:, None]
            P = show.hose_point(a, m, b, s)
            self.hoses[k] = tube_mesh(P, np.linspace(r0, r1, 16), self.hose_mats[k], 12); self.hoses[k].parent = root
        coinIn, press = sh["markers"]["coinIn"], sh["markers"]["startPress"]
        self.screen_tex.image = self.screens[1 if t < coinIn else 2 if t < press else 3]
        pos, aim = Vector(to_unity(cam[0:3])), Vector(to_unity(cam[3:6]))
        self.cam.location = pos; self.cam.rotation_euler = (aim - pos).to_track_quat("-Z", "Y").to_euler()
        step = int(t * (14 if t >= sh["markers"]["presents"] else 7))
        for k, b in enumerate(self.bulbs):
            b.data.materials.clear(); b.data.materials.append(self.bulb_on if (k + step) % 3 == 0 else self.bulb_off)

    def render(self, t, path):
        self.pose(t); self.s.render.filepath = path; bpy.ops.render.render(write_still=True)

def flat_mat(name, color, rough=0.4):
    m = Nodes(name); return m.done(color, 0.0, rough)

def sphere(name, r, seg=16):
    m = seg // 2
    ob = lathe_mesh([(r * math.sin(math.pi * i / m), -r * math.cos(math.pi * i / m)) for i in range(m + 1)], (0, 0, 0), (0, 0, 1), emissive(name, (1, 1, 1), 1), seg)
    return ob

if __name__ == "__main__":
    mode, path, rest = sys.argv[1], sys.argv[2], sys.argv[3:]
    if mode == "sheet":
        times = [float(x) for x in rest]; sc = Scene(int(os.environ.get("RES", "640")), int(os.environ.get("SPP", "16")))
        pics = []
        for t in times:
            f = f"{WORK}/_still.png"; sc.render(t, f); im = Image.open(f).convert("RGB"); ImageDraw.Draw(im).text((8, 6), f"{t:.2f}", fill=(255, 255, 0), font=ImageFont.load_default(size=22)); pics.append(np.asarray(im))
        cols = int(os.environ.get("COLS", "3"))
        while len(pics) % cols: pics.append(np.zeros_like(pics[0]))
        Image.fromarray(np.concatenate([np.concatenate(pics[i:i + cols], 1) for i in range(0, len(pics), cols)], 0)).save(path)
    else:
        import imageio_ffmpeg
        sc = Scene(int(os.environ.get("RES", "960")), int(os.environ.get("SPP", "12"))); step = int(os.environ.get("STEP", "1"))
        fps = sc.show["fps"] / step; w, h = sc.s.render.resolution_x, sc.s.render.resolution_y
        out = imageio_ffmpeg.write_frames(path, (w, h), fps=fps, quality=8, macro_block_size=2); out.send(None)
        for i in range(0, len(sc.show["frames"]), step):
            f = f"{WORK}/_video.png"; sc.render(i / sc.show["fps"], f)
            out.send(np.asarray(Image.open(f).convert("RGB")).tobytes())
        out.close()
    print("PREVIEW", path, flush=True)
