"""The studio intro's performance -> Assets/Resources/IntroModels/Show.bytes: what the alien, the coin, the START button and the camera do, 30 times a
second. Edit the keys, run this (seconds), look with preview.py. Blender axes (X right, Z up, -Y to the camera), the cabinet's foot at 0.

MARKERS: the game stretches each stretch between them to its own Inspector length, so a change of length needs no rebuild:
0 reveal (the camera pulls back) / 'alien' (perks up, winks) / 'coin' (flips it, pays, jumps on START) / 'presents' (waves, camera rises) / 'end'."""
from rig import *
from mathutils import Matrix, Vector

FPS = 30
ALIEN, COIN, PRESENTS, END, TAIL = 2.0, 3.6, 5.8, 7.4, 8.4
COIN_IN, PRESS = COIN + 1.15, COIN + 1.68

SHOULDER, HIP, ANT_BASE, BODY_PIVOT = (0.250, 0.0, 0.335), (0.115, 0.0, 0.175), (0.11, 0.0, 0.628), np.array((0.0, 0.0, 0.14))
SLOT, START = np.array((-0.07, -0.19, 0.62)), np.array((-0.058, -0.452, 1.012))
FILL = 0.45 * 0.5 / math.tan(math.radians(25)) * 0.97                                 # the camera's first distance from the screen (the game works out its own)
SCREEN = np.array((0.0, -0.172, 1.3))
HOSES = [("ArmR", 0.040, 0.032, "#55d15c", 0.55), ("ArmL", 0.040, 0.032, "#55d15c", 0.55), ("LegR", 0.050, 0.044, "#43bb60", 0.5), ("LegL", 0.050, 0.044, "#43bb60", 0.5),
         ("AntR", 0.018, 0.010, "#35a356", 0.5), ("AntL", 0.018, 0.010, "#35a356", 0.5)]

# ---------------------------------------------------------------- keys

def ease(kind, x):
    x = min(1.0, max(0.0, x))
    if kind == "lin": return x
    if kind == "in": return x * x
    if kind == "out": return 1 - (1 - x) ** 2
    if kind == "back": return 1 + 2.7 * (x - 1) ** 3 + 1.7 * (x - 1) ** 2            # (a little past, then settles)
    return x * x * (3 - 2 * x)

class K:
    """Keys (time, value[, ease into it]); value = number, list, or a function of the time (for things that move with the alien)."""
    def __init__(self, *keys): self.keys = keys
    def __call__(self, t):
        k = self.keys
        val = lambda v: np.asarray(v(t) if callable(v) else v, float)
        if t <= k[0][0]: return val(k[0][1])
        for a, b in zip(k, k[1:]):
            if t <= b[0]:
                f = ease(b[2] if len(b) > 2 else "smooth", (t - a[0]) / max(1e-6, b[0] - a[0]))
                return val(a[1]) * (1 - f) + val(b[1]) * f
        return val(k[-1][1])

def steps(t, *keys):
    """The last (time, value) not after t."""
    v = keys[0][1]
    for at, x in keys:
        if t >= at: v = x
    return v

def during(t, a, b): return 1.0 if a <= t < b else 0.0
def bump(t, a, b): return math.sin(math.pi * (t - a) / (b - a)) if a < t < b else 0.0
c = lambda s: COIN + s                                                                # a time inside the coin scene
p = lambda s: PRESENTS + s

# ---------------------------------------------------------------- where he stands, how he holds himself

ROOT = K((0, (-0.56, -0.60, 0)), (c(0.72), (-0.56, -0.60, 0)), (c(1.00), (-0.42, -0.55, 0)), (c(1.14), (-0.42, -0.55, 0)), (c(1.36), (-0.36, -0.75, 0)),
         (p(0.0), (-0.36, -0.75, 0)), (p(0.55), (-0.60, -0.70, 0)))
HOP = K((0, 0), (2.14, 0), (2.26, 0.075, "out"), (2.40, 0, "in"),                      # startled awake
        (c(0.75), 0), (c(0.81), 0.035, "out"), (c(0.87), 0, "in"), (c(0.93), 0.035, "out"), (c(1.00), 0, "in"),   # two little steps
        (c(1.48), 0), (c(1.66), 0.30, "out"), (c(1.74), 0.285), (c(1.93), 0, "in"),     # the jump on START
        (c(2.00), 0), (c(2.10), 0.15, "out"), (c(2.22), 0, "in"),
        (p(0.05), 0), (p(0.18), 0.10, "out"), (p(0.30), 0, "in"), (p(0.33), 0), (p(0.43), 0.08, "out"), (p(0.55), 0, "in"))
YAW = K((0, 6), (2.36, 14), (2.64, -24, "back"), (3.28, -20), (3.58, 34), (c(0.30), 14), (c(0.72), 14), (c(0.98), 48), (c(1.14), 48), (c(1.36), 32),
        (c(1.95), 30), (c(2.10), 16), (p(0.0), 16), (p(0.55), -18, "back"), (TAIL, -14))
PITCH = K((0, 9), (1.05, 8), (1.25, 3), (1.60, 12), (2.0, 9), (2.14, 8), (2.30, -7, "back"), (2.55, 0), (c(0.45), 0), (c(0.62), -9), (c(0.90), 5),
          (c(1.08), 7), (c(1.20), 0), (c(1.46), 9), (c(1.62), -10, "out"), (c(1.75), 3), (c(1.95), 6), (c(2.10), -6), (p(0.0), 0), (TAIL, -2))
ROLL = K((0, 0), (2.60, 0), (2.80, -7), (3.10, -7), (3.35, 0), (p(0.7), 0), (p(1.0), 6), (p(1.3), -5), (p(1.6), 5), (p(2.0), 0))
SQUASH = K((0, 0.955), (0.95, 0.955), (1.20, 1.055), (1.55, 0.885, "out"), (1.90, 0.95), (2.08, 0.90), (2.22, 1.17, "out"), (2.40, 0.90), (2.54, 1.04), (2.66, 1.0),
           (c(0.40), 1.0), (c(0.46), 1.06, "out"), (c(0.83), 1.0), (c(0.91), 0.91), (c(1.02), 1.0), (c(1.34), 1.0), (c(1.47), 0.81), (c(1.57), 1.19, "out"),
           (c(1.72), 1.05), (c(1.90), 1.10), (c(1.97), 0.78, "out"), (c(2.04), 1.12), (c(2.20), 1.06), (c(2.25), 0.84), (p(0.0), 1.0), (p(0.30), 0.90), (p(0.38), 1.06), (p(0.56), 0.90), (p(0.70), 1.0))

# ---------------------------------------------------------------- face

def lids(t):
    """(right, left) how far shut."""
    shut = float(K((0, 0.56), (1.45, 0.56), (1.62, 0.80), (1.90, 0.60), (2.08, 0.62), (2.18, 0.0, "out"), (c(1.34), 0.0), (c(1.46), 0.30), (c(1.66), 0.0))(t))
    for a in (2.46, c(0.10), p(0.75), p(1.95)): shut = max(shut, bump(t, a, a + 0.14))   # blinks
    return shut, shut

def happy(t):
    """(right, left) show ^ instead of the eye."""
    wink = during(t, 2.78, 3.10) or during(t, p(1.28), p(1.56))
    glad = during(t, c(2.00), p(0.16))
    return bool(wink or glad), bool(glad)

GAZE = K((0, (0, -22)), (2.08, (0, -22)), (2.20, (0, 4)), (2.40, (-12, 0)), (2.64, (0, 0)), (3.30, (0, 0)), (3.52, (14, 6)), (c(0.05), (-18, 0)),
         (c(0.30), (-14, 0)), (c(0.42), (-4, -20)), (c(0.62), (0, 26)), (c(0.80), (0, -14)), (c(0.98), (10, 2)), (c(1.15), (14, 4)), (c(1.34), (10, 20)),
         (c(1.95), (6, 16)), (c(2.05), (0, 0)), (p(0.6), (0, 0)), (p(0.82), (16, 24)), (p(1.12), (16, 24)), (p(1.24), (0, 0)))

def mouth(t):
    return steps(t, (0, "Sad"), (2.16, "O"), (2.52, "Smile"), (2.76, "Open"), (3.16, "Smile"), (c(0.46), "O"), (c(0.86), "Smile"), (c(1.20), "Smile"),
                 (c(1.50), "Open"), (c(1.90), "O"), (c(2.00), "Open"), (p(0.62), "Smile"), (p(1.26), "Open"), (p(1.70), "Smile"), (p(2.1), "Open"))

# ---------------------------------------------------------------- hands (alien space: its right hand is at -X)

def alien_space(world, t):
    """A place by the cabinet as the alien sees it at time t (its hops not counted, so a hand can stay on a button while he hangs from it)."""
    return rz(-float(YAW(t))) @ (np.asarray(world, float) - ROOT(t) - (0, 0, float(HOP(t))))

at_world = lambda w: (lambda t: alien_space(w, t))
def wave(x, y, z, rate=15, size=0.055): return lambda t: (x + size * math.sin(t * rate), y, z + 0.012 * math.cos(t * rate * 2))

R_REST, L_REST = (-0.345, -0.045, 0.215), (0.345, -0.045, 0.215)
HAND_R = K((0, (-0.305, -0.075, 0.125)), (2.08, (-0.305, -0.075, 0.125)), (2.22, (-0.43, -0.05, 0.36), "back"), (2.45, R_REST), (2.60, R_REST),
           (2.76, wave(-0.43, -0.13, 0.60), "back"), (3.12, wave(-0.43, -0.13, 0.60)), (3.36, R_REST),
           (c(0.45), R_REST), (c(0.62), (-0.38, -0.10, 0.30)), (c(1.00), R_REST), (c(1.34), (-0.38, -0.02, 0.26)), (c(1.47), (-0.40, 0.08, 0.20)),
           (c(1.64), (-0.47, -0.04, 0.50), "out"), (c(1.92), (-0.42, -0.08, 0.30)), (c(2.08), (-0.40, -0.10, 0.70), "back"), (c(2.22), (-0.40, -0.08, 0.60)),
           (p(0.0), (-0.40, -0.10, 0.66)), (p(0.55), R_REST), (p(0.72), wave(-0.43, -0.12, 0.62), "back"), (TAIL, wave(-0.43, -0.12, 0.62)))
HAND_L = K((0, (0.305, -0.075, 0.125)), (2.08, (0.305, -0.075, 0.125)), (2.22, (0.43, -0.05, 0.36), "back"), (2.45, L_REST), (2.76, (0.33, -0.14, 0.26)), (3.3, L_REST),
           (c(0.06), L_REST), (c(0.24), (0.17, 0.27, 0.30)), (c(0.32), (0.17, 0.27, 0.30)), (c(0.43), (0.24, -0.34, 0.34)), (c(0.48), (0.24, -0.34, 0.46), "out"),
           (c(0.66), (0.26, -0.32, 0.39)), (c(0.83), (0.24, -0.34, 0.43)), (c(0.90), (0.24, -0.34, 0.37), "out"),
           (c(1.00), at_world((-0.12, -0.46, 0.52))), (c(1.07), at_world((-0.08, -0.38, 0.64)), "out"), (c(1.16), at_world((-0.08, -0.38, 0.64))),
           (c(1.34), (0.38, -0.02, 0.26)), (c(1.47), (0.40, 0.08, 0.20)), (c(1.66), at_world(START + (0, 0, 0.075)), "out"),
           (c(1.71), at_world(START + (0, 0, 0.042)), "in"), (c(1.78), at_world(START + (0, 0, 0.050))), (c(1.92), (0.42, -0.08, 0.30)),
           (c(2.08), (0.40, -0.10, 0.70), "back"), (c(2.22), (0.40, -0.08, 0.60)), (p(0.0), (0.40, -0.10, 0.66)), (p(0.55), L_REST),
           (p(0.75), (0.30, -0.17, 0.27)), (TAIL, (0.30, -0.17, 0.27)))
BEND_R = K((0, (-0.035, -0.02, 0)), (2.6, (-0.035, -0.02, 0)), (2.76, (-0.10, -0.02, -0.07)), (3.12, (-0.10, -0.02, -0.07)), (3.36, (-0.05, -0.02, -0.02)),
           (c(1.66), (-0.08, -0.02, 0)), (c(2.08), (-0.11, -0.02, 0)), (p(0.55), (-0.05, -0.02, -0.02)), (p(0.75), (-0.11, -0.02, -0.07)))
BEND_L = K((0, (0.035, -0.02, 0)), (2.6, (0.05, -0.02, -0.02)), (c(0.24), (0.16, 0.06, 0)), (c(0.45), (0.08, -0.04, -0.06)), (c(1.00), (0.07, -0.05, -0.05)),
           (c(1.16), (0.07, -0.05, -0.05)), (c(1.45), (0.07, 0, -0.03)), (c(1.66), (0.10, -0.08, 0)), (c(1.80), (0.10, -0.08, 0)), (c(2.08), (0.11, -0.02, 0)), (p(0.6), (0.05, -0.04, -0.02)))

# ---------------------------------------------------------------- maths

def rz(deg):
    a = math.radians(deg); return np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]])
def rx(deg):
    a = math.radians(deg); return np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])
def ry(deg):
    a = math.radians(deg); return np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]])

def aim_down(d):
    """The turn that points a hand's -Z along d."""
    d = Vector(d).normalized(); return np.array(Vector((0, 0, -1)).rotation_difference(d).to_matrix())

def hose_point(a, m, b, s):
    ctrl = 2 * m - (a + b) / 2
    return (1 - s) ** 2 * a + 2 * (1 - s) * s * ctrl + s * s * b

# ---------------------------------------------------------------- one frame

class State:
    """Everything that carries over from frame to frame: the antennae swing on springs."""
    def __init__(self): self.tip = [None, None]; self.vel = [np.zeros(3), np.zeros(3)]; self.t = 0.0

def body_of(t):
    """(root place, root turn, body place in the root, body turn, body stretch)."""
    root = ROOT(t) + (0, 0, float(HOP(t))); turn = rz(float(YAW(t)))
    sq = float(SQUASH(t))
    if t >= p(0.6): sq += 0.035 * math.sin((t - p(0.6)) * 13)                         # bouncing with joy
    breathe = 0.008 * math.sin(t * 5.5)
    s = np.array((1 / math.sqrt(sq), 1 / math.sqrt(sq), sq + breathe))
    pos = BODY_PIVOT + (0, 0, -0.035 if t < 2.1 else 0.0)
    return root, turn, pos, rx(float(PITCH(t))) @ ry(float(ROLL(t))), s

def tip_target(i, t):
    """Where an antenna's tip wants to be (by the cabinet's numbers): up and out, or hanging when he is sad."""
    side = -1 if i == 0 else 1
    root, turn, pos, br, s = body_of(t)
    base = root + turn @ (pos + br @ (s * (np.array((side * ANT_BASE[0], ANT_BASE[1], ANT_BASE[2])) - BODY_PIVOT)))
    droop = float(K((0, 1), (2.06, 1), (2.16, 0))(t))
    out = np.array((side * 0.065, -0.01, 0.225)) * (1 - droop) + np.array((side * 0.17, -0.17, 0.075)) * droop
    return base, base + turn @ out, droop

def frame(t, state):
    root, turn, pos, br, stretch = body_of(t)
    body = lambda q: pos + br @ (stretch * (np.asarray(q, float) - BODY_PIVOT))        # a point of the resting body, in the alien's space
    inv = lambda w: turn.T @ (w - root)
    hoses, tracks = {}, {}
    put = lambda name, at, R=np.eye(3), scale=(1, 1, 1), on=True: tracks.__setitem__(name, (np.asarray(at, float), R, np.asarray(scale, float), on))

    put("AlienRoot", root, turn)
    put("Body", pos, br, stretch)
    shut = lids(t); glad = happy(t); gaze = GAZE(t)
    for i, tag in enumerate("RL"):
        side = -1 if i == 0 else 1
        eye = np.array((side * 0.100, -0.192, 0.462)) - BODY_PIVOT
        put("Eye" + tag, eye, on=not glad[i]); put("Happy" + tag, eye, on=glad[i])
        put("Iris" + tag, (0, 0, 0), rz(float(gaze[0]) * 0.75) @ rx(-float(gaze[1]) * 0.75))
        put("Lid" + tag, (0, 0, 0), rx(132 * shut[i]))
    for name in ("Sad", "Smile", "Open", "O"):
        put("Mouth" + name, np.array((0, -0.225, 0.335)) - BODY_PIVOT, on=mouth(t) == name)

    hands = {}
    for tag, key, bend in (("R", HAND_R, BEND_R), ("L", HAND_L, BEND_L)):
        side = -1 if tag == "R" else 1
        shoulder = body((side * SHOULDER[0], SHOULDER[1], SHOULDER[2]))
        wrist = key(t)
        mid = (shoulder + wrist) / 2 + bend(t)
        ctrl = 2 * mid - (shoulder + wrist) / 2
        along = wrist - ctrl
        if tag == "L" and c(0.42) < t < c(1.16): along = np.array((0.3 * side, -0.2, 1.0))      # palm up under the coin
        put("Hand" + tag, wrist, aim_down(along))
        hoses["Arm" + tag] = (shoulder, mid, wrist); hands[tag] = wrist

        hip = body((side * HIP[0], HIP[1], HIP[2]))
        lift = float(HOP(t))
        foot = np.array((side * 0.125, 0.0, 0.0))
        step = c(0.75 if tag == "L" else 0.87)
        foot[2] += 0.05 * bump(t, step, step + 0.12)
        if lift > 0.12: foot += (side * 0.02, 0.06 * (lift - 0.12) / 0.18, 0.02)      # legs trail in the big jump
        put("Boot" + tag, foot, rz(side * 9) @ rx(float(K((0, 0), (c(1.48), 0), (c(1.64), 28), (c(1.93), 0))(t))))
        ankle = foot + (0, 0.004, 0.095)
        hoses["Leg" + tag] = (hip, (hip + ankle) / 2 + (side * 0.018, -0.008, 0), ankle)

    # antennae: springs, stepped finely
    steps_ = max(1, int(round((t - state.t) / (1 / 240)))) if state.tip[0] is not None else 1
    dt = (t - state.t) / steps_
    for i, tag in enumerate("RL"):
        if state.tip[i] is None: state.tip[i] = tip_target(i, t)[1]
        for n in range(1, steps_ + 1):
            goal = tip_target(i, state.t + dt * n)[1]
            state.vel[i] += ((goal - state.tip[i]) * 260 - state.vel[i] * 13) * dt
            state.tip[i] = state.tip[i] + state.vel[i] * dt
        base, _, droop = tip_target(i, t)
        a, b = inv(base), inv(state.tip[i])
        mid = (a + b) / 2 + (0, -0.02 * droop, 0.045 + 0.045 * droop)
        pulse = 1 + 0.14 * math.sin(t * 8) * (1 - droop) + 0.45 * bump(t, 2.12, 2.42) + 0.35 * bump(t, PRESS, PRESS + 0.3) - 0.15 * droop
        put("Tip" + tag, b, scale=(pulse,) * 3)
        hoses["Ant" + tag] = (a, mid, b)
    state.t = t

    # the coin: out from behind his back, flipped, caught, flicked into the slot
    held = root + turn @ (hands["L"] + (0.0, -0.012, 0.070))
    spin = rz(90 + 8 * math.sin(t * 3))
    if t < c(0.28) or t >= COIN_IN: put("Coin", SLOT, on=False)
    elif t < c(0.48): put("Coin", held, rz(70))
    elif t < c(0.86):
        f = (t - c(0.48)) / 0.38
        put("Coin", held + (0, 0, 0.40 * 4 * f * (1 - f)), rz(70) @ rx(f * 1440))
    elif t < c(1.04): put("Coin", held, rz(70))
    else:
        f = (t - c(1.04)) / (COIN_IN - c(1.04))
        start = ROOT(c(1.04)) + rz(float(YAW(c(1.04)))) @ (HAND_L(c(1.04)) + (0, -0.012, 0.07))
        put("Coin", start * (1 - f) + SLOT * f + (0, 0, 0.09 * 4 * f * (1 - f)), rz(70 * (1 - f) + 90 * f) @ rx(f * 360))

    # the START button goes down under his hand, the sticks rattle when he lands
    pressed = float(K((0, 0), (PRESS - 0.01, 0), (PRESS + 0.04, 1), (PRESS + 0.2, 1), (PRESS + 0.3, 0))(t))
    y1 = -0.452; z1 = 1.0 + (y1 + 0.52) / 0.37 * 0.055 - 0.004 + 0.006
    put("Start1", (-0.058, y1, z1 - 0.012 * pressed))
    shake = math.exp(-max(0.0, t - PRESS) * 6) * (t > PRESS)
    for i, (tag, x) in enumerate((("L", -0.355), ("R", 0.115))):
        put("Stick" + tag, (x, -0.33, 1.0 + 0.19 / 0.37 * 0.055 - 0.004), ry(9 * shake * math.sin(t * 40 + i * 2)))

    # the camera
    cam = CAM_POS(t) + np.array((math.sin(t * 0.7), 0, math.sin(t * 0.9 + 1))) * 0.012 * float(K((0, 0), (ALIEN, 1))(t))
    jolt = 0.012 * math.exp(-max(0.0, t - PRESS) * 9) * (t > PRESS) * math.sin((t - PRESS) * 60)
    return (cam + (0, 0, jolt), CAM_AIM(t) + (0, 0, jolt)), hoses, tracks

CAM_POS = K((0, SCREEN + (0, -FILL, 0)), (ALIEN, (-1.18, -2.98, 1.20)), (2.08, (-1.18, -2.98, 1.20)), (2.75, (-1.12, -2.22, 0.90)), (3.45, (-1.06, -2.12, 0.88)),
            (4.15, (-0.60, -2.38, 1.06)), (PRESENTS, (-0.52, -2.46, 1.08)), (p(1.35), (-0.72, -3.04, 1.42)), (TAIL, (-0.64, -2.92, 1.44)))
CAM_AIM = K((0, SCREEN), (ALIEN, (-0.30, -0.28, 0.90)), (2.08, (-0.30, -0.28, 0.90)), (2.75, (-0.46, -0.55, 0.60)), (3.45, (-0.46, -0.55, 0.60)),
            (4.15, (-0.24, -0.45, 0.69)), (PRESENTS, (-0.21, -0.43, 0.69)), (p(1.35), (-0.24, -0.34, 0.98)), (TAIL, (-0.22, -0.32, 1.00)))

# ---------------------------------------------------------------- the file

def quat(R):
    q = Matrix(R.tolist()).to_quaternion(); return np.array((q.x, q.y, q.z, q.w))

def build():
    frames = int(TAIL * FPS) + 1
    state = State(); made = [frame(i / FPS, state) for i in range(frames)]
    names = list(made[0][2])
    markers = [("alien", ALIEN), ("coin", COIN), ("presents", PRESENTS), ("end", END), ("coinIn", COIN_IN), ("startPress", PRESS)]
    out = bytearray(b"PIA1" + struct.pack("<ifi", frames, FPS, len(markers)))
    for n, t in markers: out += text(n) + struct.pack("<f", t)
    out += struct.pack("<i", len(HOSES))
    for n, r0, r1, colour, gloss in HOSES:
        out += text(n) + struct.pack("<ff", r0, r1) + bytes(int(colour[i:i + 2], 16) for i in (1, 3, 5)) + struct.pack("<f", gloss)
    out += struct.pack("<i", len(names)) + b"".join(text(n) for n in names)
    last = {}
    for (cam, aim), hoses, tracks in made:
        out += struct.pack("<6f", *to_unity(cam), *to_unity(aim))
        for n, *_ in HOSES: out += struct.pack("<9f", *np.concatenate([to_unity(q) for q in hoses[n]]))
        for n in names:
            at, R, s, on = tracks[n]
            q = quat(R); q = np.array((-q[0], -q[2], -q[1], q[3]))                    # (the axis swap mirrors the turn)
            if n in last and np.dot(q, last[n]) < 0: q = -q
            last[n] = q
            out += struct.pack("<3f4f3fB", *to_unity(at), *q, s[0], s[2], s[1], 1 if on else 0)
    os.makedirs(OUT, exist_ok=True)
    with open(f"{OUT}/Show.bytes", "wb") as f: f.write(out)
    print(f"SHOW: {frames} frames, {len(names)} tracks, {len(out) // 1024} KB", flush=True)

def load():
    r = Reader(f"{OUT}/Show.bytes"); assert r.arr("S4", 1)[0] == b"PIA1"
    frames, fps, nm = r.get("ifi"); markers = {}
    for _ in range(nm): n = r.text(); markers[n] = r.get("f")[0]
    hoses = []
    for _ in range(r.get("i")[0]):
        n = r.text(); r0, r1 = r.get("ff"); colour = r.get("3B"); hoses.append((n, r0, r1, colour, r.get("f")[0]))
    names = [r.text() for _ in range(r.get("i")[0])]
    data = []
    for _ in range(frames):
        cam = np.array(r.get("6f")); h = [np.array(r.get("9f")).reshape(3, 3) for _ in hoses]
        tr = {n: r.get("3f4f3fB") for n in names}
        data.append((cam, h, tr))
    assert r.at == len(r.d)
    return dict(fps=fps, markers=markers, hoses=hoses, frames=data)

if __name__ == "__main__":
    build()
