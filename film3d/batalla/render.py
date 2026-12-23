"""The battle: eleven shots. blender -b --python film3d/batalla/render.py -- OUT [see film3d/lib/studio.py]"""

import math
import random
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import bpy  # noqa: E402

from film3d.batalla import field as F  # noqa: E402
from film3d.batalla import puppet as P  # noqa: E402
from film3d.batalla import score as T  # noqa: E402
from film3d.lib import kit as K  # noqa: E402
from film3d.lib import studio as ST  # noqa: E402

V, ss, pi = K.V, K.ss, math.pi
ST.reset()
cam = ST.camera(exposure=0.55, bloom=0.30, blur=0.45, bounces=5)
sc = bpy.context.scene
sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
sc.view_settings.look = "AgX - Medium High Contrast"
sun = F.light()
FOG = F.fog()
F.ground()
F.straw()
F.trees()
SUN = F.glare()
M = P.load(Path(__file__).parent / "cast", range(6))
C = P.Clip
RUN = [C(n) for n in ("09_01", "09_02", "09_05", "16_35", "35_17")]
TWO, ONE, MIX, REST = C("02_07"), C("02_09"), C("02_08"), C("02_05")


def dye(name, colour, second=None):
    m = bpy.data.materials.get(name)
    return m or K.scan(name, "rough_linen", 0.35, tint=colour, fallback=colour, rough=0.9)


def mats(k):
    return next(o for o in M[k].col.objects if o.name.startswith("coat")).material_slots[0].material


RED, BLUE = [mats(0), mats(2), mats(3)], [mats(1), mats(4), mats(5)]
rng = random.Random(5)
NR = 24
reds = [M[(3, 2, 0)[i % 3]].clone(f"red{i}", RED[(0, 1, 0, 2)[i % 4]]) for i in range(NR)]
blues = [M[(4, 5, 1)[i % 3]].clone(f"blue{i}", BLUE[(0, 1, 2, 0)[i % 4]]) for i in range(NR)]
def repaint(o):
    """The same shield with its red paint in blue."""
    m = o.data.materials[0].copy()
    for n in m.node_tree.nodes:
        if n.type == "TEX_IMAGE" and "diff" in n.image.name:
            im = n.image.copy()
            a = np.empty(im.size[0] * im.size[1] * 4, "f")
            im.pixels.foreach_get(a)
            a = a.reshape(-1, 4)
            red = np.clip((a[:, 0] - 2.0 * a[:, 1]) / (a[:, 0] + 0.02) * 4, 0, 1)[:, None]
            k = a[:, :1] * np.array([[0.25, 0.48, 1.05]])
            a[:, :3] = a[:, :3] * (1 - red) + k * red
            im.pixels.foreach_set(a.reshape(-1))
            im.pack()
            n.image = im
    return m


blue = repaint(next(o for o in M[4].col.objects if o.name.startswith("kite_shield_body")))
for m in (M[4], M[5], *blues):
    m.shield(blue)
ALL = [*M.values(), *reds, *blues]
flags = [F.banner(f"flag{i}", c, 1 - i % 2) for i, c in enumerate((("#8a1a1c", "#c8a050"), ("#1c3560", "#b8b4a4"), ("#8a1a1c", "#c8a050"), ("#1c3560", "#b8b4a4")))]
mudm = K.mat("clod", "#20170f", 0.45, coat=0.3)
mud = F.Bits("mud", 170, mudm, 0.017)
spark = F.Bits("spark", 80, K.glow("sparkm", "#ffc070", 60), 0.0022, streak=True)
puffs = F.smoke("breath", 6)
hot = K.point("flash", (0, 0, -9), 0, "#ffb868", 0.03)
B = K.Bake()
USED: dict[int, set] = {}
now = [0]


def yaw_of(man, clip, t, loop=False):
    """Which way he looks at t (0 = -y)."""
    W, _ = man.solve(clip, t, loop=loop)
    d = W["Hips"] @ man.rest["Hips"].T @ np.array([0, -1, 0])
    d = d + W["Spine1"] @ man.rest["Spine1"].T @ np.array([0, -1, 0])
    return math.atan2(d[0], -d[1])


_yaw = {}


def act(man, f, clip, t, loc, face, t0=None, loop=False, drift=False, **k):
    """Puts a man at loc, looking towards the angle `face` (0 = -y, 90 = +x), at moment t of the clip."""
    t0 = t if t0 is None else t0
    key = (man, clip, round(t0, 3), loop)
    if key not in _yaw:
        _yaw[key] = (yaw_of(man, clip, t0, loop), man.solve(clip, t0, loop=loop)[1])
    y, o = _yaw[key]
    turn = math.radians(face) - y
    if "aim" in k:  # the blade goes through a point of the world
        C0, w = k.pop("aim")
        if w > 0:
            c, s = math.cos(-turn), math.sin(-turn)
            pt = None
            for _ in range(2):
                Wa, da = man.solve(clip, t, loop=loop, point=pt)
                a, b = man.blade(Wa, da - np.array([o[0], o[1], 0]), (loc[0], loc[1], float(F.high(loc[0], loc[1]))), turn)
                d = np.array(C0) - a
                pt = {"RightHand": (np.array([c * d[0] - s * d[1], s * d[0] + c * d[1], d[2]]), 1.0, None)}
            k["point"] = {"RightHand": (pt["RightHand"][0], w, None)}
    elif k.get("point"):  # given as (to his left, forward, up)
        cy, sy = math.cos(y), math.sin(y)

        def his(d):
            x, q = d[0], -d[1]
            return np.array([cy * x - sy * q, sy * x + cy * q, d[2]])

        k["point"] = {n: (his(d), w, None if up is None else his(up)) for n, (d, w, up) in k["point"].items()}
    z = float(F.high(loc[0], loc[1]))
    W, d = man.key(B, f, clip, t, (loc[0], loc[1], z), turn, origin=o, loop=loop, **k)
    USED.setdefault(f, set()).add(man)
    c, s = math.cos(turn), math.sin(turn)
    P0 = np.array([loc[0], loc[1], z])

    def world(n, off=(0, 0, 0)):
        Q = man.places(W, d)[n] + W[n] @ man.rest[n].T @ np.array(off)
        return V((P0[0] + c * Q[0] - s * Q[1], P0[1] + s * Q[0] + c * Q[1], P0[2] + Q[2]))

    world.W, world.d, world.turn, world.loc = W, d, turn, P0
    return world


def raised(w, wave=0.0):
    """The right arm up with the weapon."""
    return {"RightArm": ((-0.45, 0.30, 0.95), w, None), "RightForeArm": ((-0.12 + wave, 0.10, 1.0), w, None), "RightHand": ((-0.10 + 1.4 * wave, 0.22, 1.0), w, None)}


def guard(w):
    """The shield in front of the chest."""
    return {"LeftArm": ((0.35, 0.55, -0.62), w, None), "LeftForeArm": ((-0.80, 0.55, 0.12), w, (0, 0, 1)), "LeftHand": ((0, 0, 1), w, (-0.80, 0.55, 0.12))}


def mood(man, f, **v):
    for sk in man.shapes():
        for n in ("yell", "anger", "blink", "effort", "smile"):
            if n in sk.key_blocks:
                B.put(sk, f'key_blocks["{n}"].value', f, v.get(n, 0))


def view(f, loc, tgt, lens, fstop, focus=None, shake=0.006):
    ST.aim(B, cam, f, loc, tgt, lens, fstop, focus, shake)


def flag(i, f, t, loc, turn=0.0, lean=0.0):
    e, o, co, _ = flags[i]
    B.put(e, "location", f, loc)
    B.put(e, "rotation_euler", f, (lean, 0.04 * math.sin(1.7 * t + i), turn))
    FL.setdefault(f, []).append((i, t))


FL: dict[int, list] = {}


def breath(f, t, at, fwd, times, size=0.10):
    """Warm air on a cold morning."""
    q = B.d.get((cam, "rotation_quaternion", 0))
    rot = K.Quaternion([B.d[(cam, "rotation_quaternion", i)][-1][1] for i in range(4)]) if q else K.Quaternion()
    for i, o in enumerate(puffs):
        u = (t - times[i]) / 1.5 if i < len(times) else -1
        on = 0 < u < 1
        k = max(0.0, u)
        B.put(o, "location", f, V(at) + V(fwd) * (0.03 + 0.22 * k**0.6) + V((0.03 * k, 0, 0.05 * k * k)) if on else (0, 0, -9))
        B.put(o, "rotation_quaternion", f, rot)
        B.put(o, "scale", f, (size * (0.25 + 1.3 * k**0.6),) * 3)
        B.put(o, "color", f, (1, 1, 1, (0.42 * min(1, k * 8) * (1 - k) ** 1.5) if on else 0))


# ------------------------------------------------------------------ the shots: each gets (frame, seconds in it)


def s_face(f, t):
    """A man before a battle."""
    q = act(M[0], f, ONE, 7.9 + 0.12 * t, (0, 0), 0, t0=7.9)
    mood(M[0], f, anger=0.25 + 0.75 * ss(t, 1.5, 2.4), blink=K.pulse(t, 0.85, 0.09) if hasattr(K, "pulse") else max(0, 1 - abs(t - 0.85) / 0.08), effort=0.25 * ss(t, 2.2, 2.7))
    h = q("Head", (0, -0.09, 0.075))
    fw = V(q.W["Head"] @ M[0].rest["Head"].T @ np.array([0, -1, 0]))
    c, s = math.cos(q.turn), math.sin(q.turn)
    fw = V((c * fw.x - s * fw.y, s * fw.x + c * fw.y, 0.05)).normalized()
    side = V((-fw.y, fw.x, 0))
    view(f, h + fw * (1.04 - 0.20 * t / 3) + side * (0.34 - 0.10 * t / 3) + V((0, 0, 0.0)), h + V((0, 0, -0.022)) - side * 0.07, 62, 2.0, h + V((0, 0, 0.01)), 0.003)
    breath(f, t, h + V((0, 0, -0.065)) + fw * 0.01, fw, (0.25, 1.75), 0.085)
    for i in range(9):
        a = act(reds[i], f, ONE if i % 2 else TWO, 7.7 + 0.1 * t + 0.03 * i if i % 2 else 17.8 + 0.05 * t, (-2.6 + 0.72 * i + 0.2 * (i % 2), 1.7 + 0.75 * (i % 3)), 6 * math.sin(i), t0=7.7 if i % 2 else 17.8)
        _ = a
    flag(0, f, t, (-1.35, 2.8, 0))
    flag(2, f, t, (2.0, 4.4, 0))


def line(men, f, t, x0, y, face, gap=0.86, rows=3, sp=0.10):
    for i, m in enumerate(men):
        r, c = i % rows, i // rows
        k = ONE if i % 2 else TWO
        b = 7.65 if i % 2 else 17.75
        act(m, f, k, b + sp * t * (1 + 0.3 * math.sin(i)) + 0.02 * (i % 5), (x0 + gap * c + 0.36 * (r % 2) + 0.10 * math.sin(5 * i), y + (1 if face > 90 else -1) * -0.95 * r + 0.12 * math.sin(3 * i)), face + 9 * math.sin(7 * i), t0=b)


def s_armies(f, t):
    """Two lines in the mist, and the camera rises behind the first."""
    line(reds, f, t, -3.4, -4.2, 180)
    line(blues, f, t, -3.4, 7.5, 0)
    act(M[0], f, ONE, 7.8 + 0.1 * t, (0.25, -3.0), 180, t0=7.8)
    flag(0, f, t, (-1.9, -5.2, 0))
    flag(2, f, t, (2.7, -6.0, 0))
    flag(1, f, t, (-1.5, 8.6, 0))
    flag(3, f, t, (2.2, 8.9, 0))
    u = ss(t, 0, 3.1)
    view(f, (1.5 - 1.0 * u, -9.2 + 1.2 * u, 1.35 + 1.75 * u), (0.1, 3.0, 1.35 - 0.1 * u), 27, 5.6, (0, -3.0, 1.4), 0.008)


def s_yell(f, t):
    """He lifts the sword."""
    up = ss(t, 0.25, 0.95)
    q = act(M[0], f, ONE, 7.7 + 0.15 * t, (0, 0), 14, t0=7.8, point=raised(up, 0.03 * math.sin(9 * t) * up))
    mood(M[0], f, yell=ss(t, 0.55, 0.85) * (0.9 + 0.1 * math.sin(26 * t)), anger=1)
    for i in range(10):
        act(reds[i], f, ONE, 7.6 + 0.05 * i % 0.4 + 0.1 * t, (-3.0 + 0.66 * i, 1.5 + 0.7 * (i % 3)), 8 * math.sin(3 * i), t0=7.8, point={**raised(ss(t, 1.0 + 0.06 * (i * 7 % 10), 1.6 + 0.06 * (i * 7 % 10)), 0.10 * math.sin(8 * t + i)), **guard(0.8)})
        mood(reds[i], f, yell=ss(t, 0.9 + 0.05 * i, 1.2))
    flag(0, f, t, (-1.6, 3.0, 0))
    flag(2, f, t, (1.9, 3.8, 0))
    h = q("Head")
    view(f, (0.75 - 0.12 * t, -2.35 + 0.16 * t, 0.85), (-0.10, 0.1, 1.66 + 0.16 * up), 30, 3.2, h, 0.012)


def runner(m, f, t, i, x, y, face, sp=1.0, v=1.0, point=None):
    k = RUN[i % 5]
    ph = 0.37 * i % 1.0
    return act(m, f, k, ph + t * sp * v, (x, y), face, t0=ph, loop=True, point=point)


def stamp(q, t, f):
    """Mud where a boot leaves the ground."""
    _ = q, t, f


def s_charge(f, t):
    """They come at us."""
    w = 0
    for i, m in enumerate([M[0], M[3], M[2], *reds[:17]]):
        r, c = divmod(i, 5)
        x = (-0.15, 1.15, -1.45, 2.35, -2.7)[c] + 0.45 * math.sin(4 * r) + 0.1 * i % 0.3
        q = runner(m, f, t, i, x, 9.8 + 1.7 * r + 0.5 * math.sin(3 * i), 4 * math.sin(i), 1.12, point=guard(0.55) if m is not M[0] else None)
        if i < 3:
            mood(m, f, yell=0.55 + 0.4 * math.sin(5 * t + 2 * i), anger=1)
        if i == 0:
            w = q
    flag(0, f, t, (1.9, 15.5 - 3.3 * t, 0), 0, -0.15)
    flag(2, f, t, (-2.2, 17.5 - 3.3 * t, 0), 0, -0.15)
    h = w("Head")
    yc = h.y - 3.1 + 0.25 * t
    view(f, (0.55 - 0.2 * t, yc, 0.60 + 0.05 * math.sin(9 * t)), (0.05, h.y, 1.16), 24, 3.5, h, 0.030)


def s_side(f, t):
    """Both armies, from the side: the gap closes."""
    for i, m in enumerate(reds[:14]):
        runner(m, f, t, i, -5.8 - 1.15 * (i // 2) + 0.3 * math.sin(i), -0.6 + 1.5 * (i % 2) + 0.35 * math.sin(5 * i), 90, 1.1, point=guard(0.6))
    for i, m in enumerate(blues[:14]):
        runner(m, f, t, i + 2, 5.8 + 1.15 * (i // 2) + 0.3 * math.sin(2 * i), -0.4 + 1.5 * (i % 2) + 0.35 * math.sin(4 * i), -90, 1.1, point=guard(0.6))
    flag(0, f, t, (-8.6 + 4.2 * t, 2.6, 0), 0)
    flag(1, f, t, (8.6 - 4.2 * t, 2.8, 0), 0)
    view(f, (0.3, -8.2 + 0.7 * t, 0.70), (0, 1.0, 1.25), 24, 4.0, (0, 0, 1.2), 0.016)


def s_clash(f, t):
    """Shield against shield."""
    u = T.slow(t)
    hit = T.HIT
    lean = 0.0
    for m, o, x, face, i in ((M[3], 0, -1, 90, 1), (M[4], 1, 1, -90, 3)):
        k = RUN[i % 5]
        ph = 0.30 + 0.2 * o
        s = u if u < hit else hit + 0.05 * (1 - math.exp(-(u - hit) / 0.05))
        if (m, "go") not in _yaw:
            _yaw[(m, "go")] = float(np.linalg.norm((m.solve(k, ph + hit * 1.15, loop=True)[1] - m.solve(k, ph, loop=True)[1])[:2]))
        x0 = _yaw[(m, "go")] + 0.62 + 0.10 * (1 - math.exp(-max(0, u - hit) / 0.12)) * (u > hit)
        # shield up and forward: the left arm bends in front of the chest
        ex = {"LeftArm": P.axis((0, 0, 1), math.radians(-38)) @ P.axis((1, 0, 0), math.radians(-46)), } if False else None
        q = act(m, f, k, ph + s * 1.15, (x * x0, 0.10 * x), face, t0=ph, loop=True, extra=ex, point={**guard(1.0), **raised(0.75)})
        mood(m, f, yell=0.8, anger=1)
        lean = q
    for i, m in enumerate(reds[:8]):
        runner(m, f, u, i, -4.2 - 0.9 * (i // 3), 1.2 + 0.95 * (i % 3), 90, 1.1, point=guard(0.7))
    for i, m in enumerate(blues[:8]):
        runner(m, f, u, i + 1, 4.2 + 0.9 * (i // 3), 1.3 + 0.95 * (i % 3), -90, 1.1, point=guard(0.7))
    _ = lean
    j = math.exp(-9 * max(0, u - hit)) * (u > hit)
    view(f, (0.42 - 0.25 * t, -3.3 + 0.12 * t, 1.15), (0, 0.1, 1.28 + 0.03 * j * math.sin(70 * t)), 32, 2.8, (0, 0, 1.2), 0.010 + 0.03 * j)


def fight(f, t, a, b, ta, tb, sep, ang=0.0, c=(0, 0), aim=None):
    """Two men with their swords, sep metres apart along the angle."""
    d = V((math.cos(ang), math.sin(ang), 0)) * sep / 2
    fa = math.degrees(math.atan2(d.x, -d.y))
    ka, kb = ({"hold": 1.0} if m.tool("antique_estoc") and not m.tool("kite_shield") and c_ in (TWO, MIX) else {} for m, c_ in ((a, ta[0]), (b, tb[0])))
    qa = act(a, f, ta[0], ta[1], (c[0] - d.x, c[1] - d.y), fa, t0=ta[2], **ka, **({"aim": aim} if aim else {}))
    qb = act(b, f, tb[0], tb[1], (c[0] + d.x, c[1] + d.y), fa + 180, t0=tb[2], **kb, **({"aim": aim} if aim else {}))
    return qa, qb


def duel(f, t, k):
    """t in the clock of the duel: he strikes from above, the other holds; then the other way round."""
    ta, tb = T.duel(t)
    qa, qb = fight(f, t, M[0], M[1], (TWO, ta, 0.8), (TWO, tb, 0.8), T.SEP, 0.0, (T.sway(t), 0), T.cross(t))
    mood(M[0], f, anger=1, effort=0.9 * K.pulse2(t) if hasattr(K, "pulse2") else 0.8 * abs(math.sin(2.1 * t)), yell=0.0)
    return qa, qb


def pairs(f, t, who, cx=0.0, cy=0.0, r0=3.0, seed=1, arc=(0, 360)):
    """Others fight around (or only on one side, to leave the camera free)."""
    q = random.Random(seed)
    n = len(who) // 2
    for i in range(n):
        a = math.radians(arc[0] + (arc[1] - arc[0]) * (i + 0.5 + q.uniform(-0.25, 0.25)) / n)
        r = r0 + q.uniform(0, 1.0) + 2.0 * (i % 2)
        k1, k2 = q.choice((TWO, MIX, ONE)), q.choice((TWO, MIX, ONE))
        o1, o2 = q.uniform(0.3, 4.5), q.uniform(0.3, 4.5)
        fight(f, t, who[2 * i], who[2 * i + 1], (k1, o1 + 1.3 * t, o1 + 0.5), (k2, o2 + 1.3 * t, o2 + 0.5), q.uniform(1.35, 1.7), q.uniform(0, 6.3), (cx + r * math.cos(a), cy + r * math.sin(a)))


def mixt(n, skip=0):
    return [m for i in range(skip, skip + n) for m in (reds[i], blues[i])]


def s_duel1(f, t):
    qa, qb = duel(f, t, 0)
    pairs(f, t, mixt(10), 0, 0, 3.6, 3, (15, 175))
    a = math.radians(-100 + 13 * t)
    view(f, (3.0 * math.cos(a), 3.0 * math.sin(a), 1.25), (0, 0, 1.32), 27, 2.8, (0, 0, 1.4), 0.018)


def s_duel2(f, t):
    """Over his shoulder."""
    qa, qb = duel(f, t + T.D2, 1)
    pairs(f, t + 3, mixt(9), 0, 0, 3.7, 5, (-55, 55))
    h = qb("Head")
    view(f, (-1.95 + 0.1 * t, -0.62, 1.72), h + V((0, 0, -0.08)), 34, 2.4, h, 0.020)


def s_duel3(f, t):
    """His face behind the blades."""
    qa, qb = duel(f, t + T.D3, 2)
    pairs(f, t + 6, mixt(9), 0, 0, 3.7, 8, (118, 235))
    h = qa("Head", (0, -0.05, 0.05))
    view(f, (0.75, -0.66 + 0.06 * t, 1.60), h, 46, 2.2, h, 0.014)


def s_melee(f, t):
    """In the middle of everything."""
    pairs(f, t + 1, mixt(12), 0, 0.6, 2.4, 11, (-15, 195))
    fight(f, t, M[3], M[5], (ONE, 1.9 + 1.25 * t, 2.4), (ONE, 4.2 + 1.25 * t, 4.9), 1.45, 0.5, (0.2, 0.3))
    fight(f, t, M[2], M[4], (ONE, 3.6 + 1.25 * t, 4.0), (MIX, 6.4 + 1.25 * t, 7.0), 1.5, 2.2, (-2.2, 1.6))
    for i in (2, 3, 4, 5):
        mood(M[i], f, anger=1, yell=0.5 + 0.5 * math.sin(5 * t + i))
    flag(0, f, t, (-3.6, 5.4, 0), 0, 0.1)
    flag(1, f, t, (3.9, 6.2, 0), 0, -0.12)
    u = t / 2.6
    view(f, (3.0 - 2.7 * u, -2.7 + 0.35 * u, 1.62 - 0.30 * u), (0.2 - 0.5 * u, 0.8, 1.28), 25, 3.2, (0, 0.3, 1.3), 0.040)


def s_end(f, t):
    """It is over: the sword up against the light, and everybody answers."""
    q = act(M[0], f, ONE, 7.7 + 0.12 * t, (0, 0), 172, t0=7.8, point=raised(ss(t, 0.6, 1.5), 0.02 * math.sin(3 * t)))
    mood(M[0], f, yell=0.7 * ss(t, 1.4, 1.8))
    for i, m in enumerate([M[3], M[2], *reds]):
        a = pi * (0.10 + 0.80 * ((i * 0.618) % 1))
        r = 2.6 + 0.30 * i
        w = ss(t, 1.7 + 0.09 * (i * 7 % 10), 2.3 + 0.09 * (i * 7 % 10))
        act(m, f, ONE, 7.6 + 0.05 * i % 0.4 + 0.1 * t, (r * math.cos(a) * 1.05, r * math.sin(a)), 180 + 25 * math.sin(i), t0=7.8, point=raised(w, 0.12 * math.sin(7 * t + i)))
    flag(0, f, t, (-2.0, 3.4, 0))
    flag(2, f, t, (2.4, 4.6, 0))
    h = q("Head")
    u = ss(t, 0, 4.4)
    view(f, (-0.9 + 0.5 * u, -2.9 - 1.3 * u, 0.55 + 0.35 * u), (0, 0.4, 1.72 + 0.25 * u), 27, 4.0, h, 0.008)


SHOT = dict(face=s_face, armies=s_armies, yell=s_yell, charge=s_charge, side=s_side, clash=s_clash, duel1=s_duel1, duel2=s_duel2, duel3=s_duel3, melee=s_melee, end=s_end)
# light of every shot: sun direction, sun, fog colour
LOOK = {"face": ((-0.9, 0.55, 0.42), 4.2, "#9aa0a6"), "armies": ((0.35, 1.0, 0.16), 4.0, "#b9b3aa"), "yell": ((0.6, 1.0, 0.30), 4.6, "#aeaaa6"), "charge": ((-0.5, 1.0, 0.20), 4.8, "#b8b0a4"), "side": ((0.25, 1.0, 0.16), 4.4, "#b9b1a6"), "clash": ((0.4, 1.0, 0.25), 5.0, "#b3aba0"), "duel1": ((-0.3, 1.0, 0.24), 4.8, "#b2aaa0"), "duel2": ((0.9, 0.55, 0.26), 4.8, "#b2aaa0"), "duel3": ((-1.0, 0.45, 0.28), 4.8, "#aaa49c"), "melee": ((0.3, 1.0, 0.22), 4.8, "#b5ada2"), "end": ((0.10, 1.0, 0.13), 6.5, "#cdbfa8")}


frames = ST.wanted(T.FRAMES, T.SHOTS, T.FPS)
need = sorted({x for f in frames for x in (f, f + 1)})
which = {}
for i, (a, n) in enumerate(T.SHOTS):
    for f in range(a + 1, a + n + 1):
        which[f] = i


def events(name, i):
    """Mud and sparks of a shot (the same whatever frames are asked for)."""
    mud.clear()
    spark.clear()
    mud.rng.seed(i)
    spark.rng.seed(i)
    if name == "charge":
        for q in range(46):
            tt = 0.07 * q
            mud.throw(tt, (mud.rng.uniform(-1.9, 1.9), 9.2 - 3.35 * tt + mud.rng.uniform(-0.8, 1.6), 0.02), 7, 3.3, 0.72, (0, 0.6, 0))
    if name == "side":
        for q in range(30):
            tt = 0.06 * q
            for s in (-1, 1):
                mud.throw(tt, (s * (6.6 + mud.rng.uniform(0, 2) - 3.3 * tt), mud.rng.uniform(-0.6, 0.6), 0.02), 3, 2.6, 0.75, (s * 0.6, 0, 0))
    if name == "clash":
        mud.throw(T.HIT, (0, -0.1, 1.15), 22, 3.2, 0.42)
        mud.throw(T.HIT, (0, -0.2, 0.03), 60, 3.4, 0.7)
        spark.throw(T.HIT, (0, -0.12, 1.3), 26, 2.6, 0.4, life=0.35)
    if name.startswith("duel"):
        off = {"duel1": 0, "duel2": T.D2, "duel3": T.D3}[name]
        for tt, p in T.contacts():
            spark.throw(tt - off, p, 24, 3.0, 0.45, life=0.30)
    if name in ("duel1", "melee"):
        for q in range(9):
            mud.throw(0.25 * q, (mud.rng.uniform(-0.8, 0.8), mud.rng.uniform(-0.5, 0.5), 0.02), 9, 2.2, 0.7)


last = None
for f in need:
    if f > T.FRAMES:
        continue
    i = which[f]
    t = (f - 1 - T.SHOTS[i][0]) / T.FPS
    name = T.NAMES[i]
    if i != last:
        events(name, i)
        last = i
        for m in ALL:
            m.last = {}
    SHOT[name](f, t)
    u = T.slow(t) if name == "clash" else t
    mud.pose(B, f, u)
    spark.pose(B, f, u)
    if name != "face":
        for o in puffs:
            B.put(o, "location", f, (0, 0, -9))
    e, p = 0, (0, 0, -9)
    if name.startswith("duel"):
        off = {"duel1": 0, "duel2": T.D2, "duel3": T.D3}[name]
        for tt, q in T.contacts():
            if 0 <= t + off - tt < 0.12:
                e, p = 26 * (1 - (t + off - tt) / 0.12), V(q) + V((0, -0.05, 0))
    B.put(hot, "location", f, p)
    B.put(hot.data, "energy", f, e)
B.write([a + n for a, n in T.SHOTS])


def before(f):
    i = which[f]
    name = T.NAMES[i]
    for m in ALL:
        m.show(m in USED.get(f, ()))
    on = {k for k, _ in FL.get(f, [])}
    for k, b in enumerate(flags):
        for o in (b[0], *b[0].children_recursive):
            o.hide_render = k not in on
    for k, t in FL.get(f, []):
        o, co = F.flap(flags[k], t, 1.7 * k)
        o.data.shape_keys.key_blocks["Basis"].data.foreach_set("co", co.reshape(-1))
        o.data.vertices.foreach_set("co", co.astype("f").reshape(-1))
        o.data.update()
    d, e, c = LOOK[name]
    sun.rotation_quaternion = V(d).to_track_quat("Z", "Y")
    sun.data.energy = e
    d = V((d[0], d[1], 0)).normalized()
    cl = cam.matrix_world.translation
    SUN.location = V((cl.x, cl.y, 0)) + d * 66 + V((0, 0, 9 if name != "end" else 7))
    SUN.rotation_quaternion = d.to_track_quat("Z", "Y")
    FOG.default_value = (*[x * 1.05 for x in K.lin(c)], 1)
    bpy.context.view_layer.update()


print("ready frames", T.FRAMES, flush=True)
ST.render(T.FRAMES, firsts={a + 1 for a, _ in T.SHOTS}, shots=T.SHOTS, fps=T.FPS, before=before)
