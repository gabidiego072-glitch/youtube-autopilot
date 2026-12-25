"""How the long film is staged: faces, hands and poses in few words, and what turns the state of a shot into keys.
A shot is a function f(t, d, say) in act*.py -> dict: the people by name, cam, L (lights) and every prop that is not
at rest. What a shot does not name goes away or stays as it was built."""

from __future__ import annotations

import importlib
import math
import types

import bpy

from film3d.bunker import room as R
from film3d.bunker.shots import SIDES, ax, pose_mouse, rel, shake, sit, squat
from film3d.bunker_largo import rooms as RM
from film3d.escondite.shots import blink, talk, walk
from film3d.lib import build as BD
from film3d.bunker_largo.story import doubt  # noqa: F401 (the acts take it from here)
from film3d.lib import kit as K
from film3d.lib import studio as ST

V, ss, wob, mix, FAR, FPS = K.V, K.ss, K.wob, K.mix, R.FAR, 24
B, E, SNOW, HOME = RM.B, R.E, RM.SNOW, RM.HOME

FACES = {
    "calm": dict(lid=0.22, brow=(0.1, 0.0), mouth={"rest": 0.5, "smile": 0.5}),
    "smile": dict(lid=0.20, brow=(0.3, 0.0), mouth={"smile": 1.0}),
    "grin": dict(lid=0.18, squint=0.25, brow=(0.6, 0.0), mouth={"grin": 1.0}),
    "joy": dict(lid=0.26, squint=0.45, brow=(0.9, 0.0), mouth={"laugh": 1.0}),
    "wow": dict(lid=0.0, wide=1.0, brow=(1.0, -0.1), mouth={"wow": 1.0}),
    "o": dict(lid=0.05, wide=0.4, brow=(0.7, -0.1), mouth={"o": 1.0}),
    "eek": dict(lid=0.0, wide=1.0, brow=(0.9, -0.7), mouth={"eek": 1.0}),
    "worry": dict(lid=0.22, brow=(0.3, -0.8), mouth={"worry": 1.0}),
    "sad": dict(lid=0.42, brow=(0.2, -1.0), mouth={"worry": 1.0}, look=(0, -0.45)),
    "sus": dict(lid=0.50, squint=0.45, brow=(-0.25, 0.55), mouth={"rest": 1.0}),
    "angry": dict(lid=0.25, squint=0.3, brow=(-0.35, 1.0), mouth={"worry": 0.7, "eek": 0.3}),
    "firm": dict(lid=0.28, squint=0.2, brow=(-0.15, 0.7), mouth={"rest": 1.0}),
    "push": dict(lid=0.55, squint=0.7, brow=(-0.3, 0.8), mouth={"eek": 1.0}),
    "sleep": dict(lid=1.0, brow=(0.05, -0.1), mouth={"rest": 0.7, "o": 0.3}),
    "tired": dict(lid=0.55, brow=(0.1, -0.5), mouth={"rest": 1.0}),
    "yum": dict(lid=0.6, squint=0.5, brow=(0.5, -0.2), mouth={"smile": 0.6, "grin": 0.4}),
    "yuck": dict(lid=0.5, squint=0.8, brow=(-0.2, 0.3), mouth={"worry": 1.0}),
    "smirk": dict(lid=0.32, squint=0.2, brow=(0.2, 0.2), mouth={"smirk": 1.0}),
    "think": dict(lid=0.3, brow=(0.35, 0.35), mouth={"smirk": 0.6, "rest": 0.4}, look=(0.3, 0.6)),
}


def face(t, seq, seed=0.0, look=None, speak=()):
    """Expressions in time: seq = "name" or [(second, name), ...]. speak = [(start, length)]: the mouth talks then."""
    if isinstance(seq, str):
        seq = [(0, seq)]
    out = dict(lid=0.0, wide=0.0, squint=0.0, brow=(0.0, 0.0), look=(0.0, 0.0), mouth={})
    ws = []
    for i, (a, n) in enumerate(seq):
        up = 1.0 if i == 0 else ss(t, a - 0.02, a + 0.16)
        dn = 1.0 if i == len(seq) - 1 else 1 - ss(t, seq[i + 1][0] - 0.02, seq[i + 1][0] + 0.16)
        ws.append((min(up, dn), FACES[n]))
    tot = sum(w for w, _ in ws) or 1
    for w, f in ws:
        w /= tot
        for k in ("lid", "wide", "squint"):
            out[k] += w * f.get(k, 0.0)
        for k in ("brow", "look"):
            q = f.get(k, (0.0, 0.0))
            out[k] = (out[k][0] + w * q[0], out[k][1] + w * q[1])
        for k, x in f["mouth"].items():
            out["mouth"][k] = out["mouth"].get(k, 0) + w * x
    p = 2.3 + 0.7 * math.sin(seed * 3.7)
    if out["lid"] < 0.7:
        out["lid"] = min(1.0, out["lid"] + blink(t % p, (0.9 + 0.5 * math.sin(seed * 9.1),)))
    out["lid"] = min(1.0, out["lid"])
    if look is not None:
        out["look"] = look
    for a, n in speak:
        if a <= t < a + n:
            out["mouth"] = talk((t - a) * 1.15)
    return out


def man(root, yaw, t, mood="calm", seed=0.0, head=(0, 0, 0), look=None, speak=(), base=None, **kw):
    """Somebody standing (or in the pose `base`: sit(...), squat(...)), breathing, with a face."""
    p = dict(base or dict(root=V(root), yaw=yaw))
    p.update(face(t, mood, seed, look, speak))
    p["head"] = (head[0] + 1.3 * wob(t, seed + 1, 0.4), head[1] + 1.8 * wob(t, seed + 2, 0.3), head[2] + 1.2 * wob(t, seed + 3, 0.3))
    p["crouch"] = p.get("crouch", 0) + 0.006 * (1 + math.sin(t * 2.1 + seed))
    for k, v in kw.items():
        p[k] = p.get(k, 0) + v if k == "crouch" else v
    return p


def hand(p, s, at, pole=None, way=None, palm=None, grip=None):
    """Puts one hand of p at a world point. way: where the fingers look (in his own axes, y forward is -1)."""
    k = 1 if s == "L" else -1
    p.setdefault("hands", {})[s] = (V(at), pole or (k * 0.8, 0.35, -0.5), way, palm)
    if grip:
        p.setdefault("grip", {})[s] = grip
    return p


def both(p, f, grip=None):
    """The same for the two hands, mirrored: f(k) -> (x, y, z[, way]) in his own axes (left, front, up)."""
    for s, k in SIDES:
        q = f(k)
        hand(p, s, rel(p["root"], p["yaw"], *q[:3]), way=q[3] if len(q) > 3 else None, grip=grip)
    return p


def rest(p, z=0.80, out=0.27, fwd=0.08):
    return both(p, lambda k: (k * out, fwd, z))


def lap(p, z=0.55, fwd=0.36, out=0.2):
    return both(p, lambda k: (k * out, fwd, z))


def seg(t, *ks):
    return K.keys(t, ks)


def loud(say, n, start=True):
    """Start (or end) of the n-th sentence of the shot."""
    a, ln = say[n][0], say[n][1]
    return a if start else a + ln


def aim(d):
    """A quaternion whose local z looks along d."""
    return V(d).to_track_quat("Z", "Y")


def knocks(t, at, amp=1.0):
    """The dive of a hand that knocks at the seconds `at`: 0 away, 1 touching."""
    x = 0.0
    for a in at:
        u = t - a
        if -0.16 < u <= 0:
            x = max(x, (1 + u / 0.16) ** 2)
        elif 0 < u < 0.22:
            x = max(x, 1 - ss(u, 0.0, 0.2))
    return x * amp


def ring(t, at, a=0.006):
    """How the pipe shakes after every blow."""
    return sum(a * math.exp(-9 * (t - q)) * math.sin(88 * (t - q)) for q in at if t >= q)


# ---------------------------------------------------------------- the lights of every place

IN = dict(lamp=1.0, lamp2=1.0, key=1.0, cold=1.0)  # looking at the door
WALL = dict(lamp=0.7, lamp2=1.0, keyW=95, coldW=45, key=0.25)  # looking at the wall between the two bunkers
SIDE = dict(lamp=0.9, lamp2=0.9, lampB=0.9, keyW=45, keyB=45, coldW=20, coldB=25, key=0.35, front=1700, frontlow=160, stove=1.0)
NIGHTW = dict(lamp=0.0, lamp2=0.10, keyW=8, coldW=62, cold=0.7, key=0.04)
FIELD = dict(moon=1.1, rim=150, warm=26)


def dolly(t, d, a, b, ta, tb=None, lens=28, f=3.0, foc=None, t0=0.0, t1=None, sk=None):
    """A camera that goes from a to b while it looks from ta to tb."""
    k = ss(t, t0, d if t1 is None else t1)
    sk = sk or V((0, 0, 0))
    c, g = mix(V(a), V(b), k) + sk, mix(V(ta), V(tb if tb is not None else ta), k) + sk * 0.5
    return (c, g, lens, f, V(foc) if foc is not None else g)


def bench(root, yaw, z=0.46, reach=0.44):
    """Sitting on something z metres high."""
    return dict(root=V(root), yaw=yaw, crouch=0.72 - (z - 0.10), lean=5, knees=0.22, feet={s: (rel(root, yaw, k * 0.15, reach, 0), 0) for s, k in SIDES})


def dash(p, root, yaw, t, v=2.6, lean=16, step=0.55):
    """A run at v m/s: legs, arms and bounce; root is where he is now."""
    walk(p, V(root), yaw, v * t, step, 0.22, 1.0, 0.05, legx=0.1)
    c = math.sin(math.pi * v * t / step)
    p.pop("swing", None)
    p["lean"] = lean
    for s, k in SIDES:
        hand(p, s, rel(root, yaw, k * 0.27, 0.20 + 0.20 * k * c, 1.08 + 0.13 * k * c), (k * 0.5, 1, -0.4), grip="grip")
    return p


def stroll(p, root, yaw, dist, step=0.40, lift=0.09, swing=0.5):
    """A normal walk that has covered dist metres."""
    walk(p, V(root), yaw, dist, step, lift, swing, 0.025, legx=0.09)
    return p


def fold(p, up=0.0):
    """Arms crossed, more or less."""
    r0, y0 = p["root"], p["yaw"]
    z = 1.13 - p.get("crouch", 0) * 0.9 + up
    hand(p, "L", rel(r0, y0, -0.13, 0.30, z + 0.03), (0.9, 0.25, -0.5), (-1, 0, 0.1), grip="relax")
    hand(p, "R", rel(r0, y0, 0.13, 0.33, z - 0.05), (-0.9, 0.25, -0.5), (1, 0, 0.1), grip="relax")
    return p


def away():
    return dict(root=FAR)


def animate(r, who, cam, shots, only=None):
    acts = {}
    KB = K.Bake()
    cuts, base = [], {n: r[n].data.energy for n in ("key", "cold", "lamp", "lamp2", "lampB", "lantL")}
    lamps = {"keyW": "keyW", "coldW": "coldW", "keyB": "keyB", "coldB": "coldB", "gold": "gold", "front": "front", "frontlow": "frontlow", "niche": "nicheL", "breach": "breach", "sun": "sun", "outF": "outF", "outB": "outB", "moon": "moonlight", "rim": "rimN", "warm": "warmN", "face": "faceN", "homeL": "homeL", "homeK": "homeK", "homeW": "homeW"}  # fmt: skip
    seen = {}

    def put(o, path, f, v):
        """Only keys that change something: the film is long and most things stand still."""
        q = tuple(v) if hasattr(v, "__len__") else v
        last = seen.get((o, path))
        if last is not None and last[1] == q:
            seen[(o, path)] = (f, q, True)
            return
        if last is not None and last[2]:
            KB.put(o, path, last[0], last[1])
        KB.put(o, path, f, v)
        seen[(o, path)] = (f, q, False)

    PB = types.SimpleNamespace(put=put)  # what Person.pose, ST.aim and the clouds write with
    vis = lambda o, f, on: put(o, "hide_render", f, 0.0 if on else 1.0)  # noqa: E731
    em = lambda mt, f, v: put(mt.node_tree, 'nodes["Emission"].inputs[1].default_value', f, v)  # noqa: E731

    def pose(o, f, q):
        """q: None, a point, or (point, rotation: (x, y, z), a quaternion or a yaw)."""
        if q is None:
            put(o, "location", f, FAR)
            return
        if isinstance(q, V):
            put(o, "location", f, q)
            return
        put(o, "location", f, V(q[0]))
        a = q[1]
        if isinstance(a, (int, float)):
            a = (0, 0, a)
        put(o, "rotation_quaternion" if len(a) == 4 else "rotation_euler", f, a)

    for i, sh in enumerate(shots):
        cuts.append(sh["a"] + sh["n"])
        if only is not None and i not in only:
            continue
        mod = acts.setdefault(sh["act"], importlib.import_module(f"film3d.bunker_largo.act{sh['act']}"))
        fn = getattr(mod, "s_" + sh["name"], None) or getattr(mod, sh["name"])
        d = sh["n"] / FPS
        for k in range(sh["n"]):
            f, t = sh["a"] + k + 1, k / FPS
            s = fn(t, d, sh["say"])
            for c in s.get("cuts", ()):  # a cut inside the shot
                q = sh["a"] + math.ceil(c * FPS - 1e-6)
                if q not in cuts:
                    cuts.append(q)
            heads, hats, L = {}, s.get("hats", {}), s.get("L", IN)
            for nm, p in who.items():
                q = s.get(nm)
                if q is None and seen.get(("off", nm)):
                    continue
                p.pose(PB, f, q or away())
                seen[("off", nm)] = q is None
                heads[nm] = V(p.headpos)
                if nm != "girl":
                    for kd, obs in p.hat.items():
                        for o in obs:
                            vis(o, f, hats.get(nm, "own") == kd)
            for j, o in enumerate(who["you"].beards):
                vis(o, f, s.get("beard", 0) == j + 1)
            pose_mouse(PB, f, r, s, heads)
            ln = math.radians((s.get("mouse") or {}).get("lean", 0))
            put(bpy.data.objects["mtail"], "rotation_euler", f, (max(0.0, -ln), 0, 0))  # leaning back, the tail stays on the floor
            for o in r["conf"]:
                vis(o, f, bool(s.get("conf")))
            loc, tgt, lens, fst, foc = s["cam"]
            ST.aim(PB, cam, f, loc, tgt, lens, fst * 0.62, foc, s.get("hold", 0.007))
            # ---- the place
            cut, wl = bool(s.get("cut")), s.get("wall", 0)
            for tag in "AB":
                for o in r["hide" + tag]:
                    vis(o, f, not cut)
                for o in r["show" + tag]:
                    vis(o, f, cut)
            for o in r["cut"]:
                vis(o, f, cut and o.name.split(".")[0] not in ("cutw", "rim"))
            for o in r["mholes"]:
                vis(o, f, not cut)
            for o in r["cutB"]:
                vis(o, f, cut and bool(s.get("secret")))
            for j, o in enumerate(r["walls"]):
                vis(o, f, not cut and j == wl)
            for o in r["cutWalls"]:
                vis(o, f, cut and wl == 0)
            for o in r["cutOpen"]:
                vis(o, f, cut and wl == 3)
            vis(r["curtain"], f, bool(s.get("curtain")))
            for o in r["wrap"]:
                vis(o, f, sh["act"] > 3 or sh["act"] == 0)
            put(r["pipe"], "location", f, (0, 0, ring(t, s.get("blows", ()))))
            put(r["title"], "location", f, s.get("title") or FAR)
            put(r["titleL"].data, "energy", f, L.get("title", 0))
            # ---- lights
            fl = s.get("flick", 1.0)
            put(r["lamp"].data, "energy", f, base["lamp"] * L.get("lamp", 0) * fl)
            put(r["lamp2"].data, "energy", f, base["lamp2"] * L.get("lamp2", 0) * fl)
            put(r["lampB"].data, "energy", f, base["lampB"] * L.get("lampB", 0) * s.get("flickB", 1.0))
            em(r["bulbm"], f, 26 * max(L.get("lamp", 0), L.get("lamp2", 0)) * fl + 0.02)
            em(r["bulbBm"], f, 26 * L.get("lampB", 0) * s.get("flickB", 1.0) + 0.02)
            for nm in ("key", "cold"):
                put(r[nm].data, "energy", f, base[nm] * L.get(nm, 0) * (fl if nm == "key" else 1))
            for nm, o in lamps.items():
                if o in r:
                    put(r[o].data, "energy", f, L.get(nm, 0) * (fl if nm in ("keyW",) else 1))
            put(r["stoveL"].data, "energy", f, 14 * L.get("stove", 0) * (1 + 0.15 * wob(t, 5, 3)))
            for nm, o, sx in (("char", "charL", -0.45), ("charR", "charR", 0.55)):
                c = (V(loc) - V(foc)).normalized()
                put(r[o], "location", f, V(foc) + c * 0.75 + V((-c.y, c.x, 0)) * sx + V((0, 0, 0.45)))
                put(r[o].data, "energy", f, L.get(nm, 0))
            fr = s.get("free")  # one more lamp wherever the shot wants it: (point, watts)
            put(r["free"], "location", f, fr[0] if fr else FAR)
            put(r["free"].data, "energy", f, fr[1] if fr else 0)
            for o in r["backR"]:
                vis(o, f, not (cut or s.get("noback")))
            for o in r["radio"].children:
                vis(o, f, not s.get("noradio"))
            pb = s.get("partyb", 0.5)
            for o, w in zip(r["party"], (pb, 1 - pb, 1 - pb, pb), strict=True):
                put(o.data, "energy", f, 120 * s.get("party", 0) * (0.25 + w))
            for nm, o in (("swing", "pend"), ("swing2", "pend2"), ("swingB", "pendB")):
                a = math.radians(s.get(nm, 1.2 * math.sin(t * 1.7)))
                put(r[o], "rotation_euler", f, (a * 0.35, a, 0))
            # ---- door, table, radio, days
            put(r["door"], "rotation_euler", f, (0, 0, math.radians(s.get("door", 0))))
            kn = sum(math.exp(-q * 22) for q in s.get("knock", ()) if q >= 0)
            put(r["door"], "location", f, R.HINGE + V((0, -0.035 * kn, 0)))
            put(r["wheel"], "rotation_euler", f, (0, s.get("wheel", 0), 0))
            vis(r["glowout"], f, s.get("door", 0) > 0.05 and not cut)
            vis(r["tunend"], f, s.get("door", 0) <= 0.05)
            em(r["dial"], f, 0.05)
            put(r["table"], "location", f, s.get("table", R.TABLE) or FAR)
            for j, o in enumerate(r["marks"]):
                vis(o, f, j < s.get("days", 0))
            for j, o in enumerate(r["cans"]):
                on = j < s.get("tins", 0) and j != s.get("gap", -1)
                for x in (o, *o.children):
                    vis(x, f, on)
                vis(r["beets"][j], f, j < s.get("beets", 0))
            for j, o in enumerate(r["pile"]):
                vis(o, f, j < s.get("pile", 0))
            for j, o in enumerate(r["draw"]):
                for x in o.children:
                    vis(x, f, j < s.get("draw", 0))
            pl = s.get("plant", (0, 0, 0))
            for g, x in zip(r["plant"], pl, strict=True):
                q = max(1e-3, x)
                put(g, "scale", f, (q, q, q))
            q = max(1e-3, s.get("tomato", 0) * pl[2])
            put(r["tomato"], "scale", f, (q, q, q))
            # ---- props
            for nm in ("spoon", "spoonB", "harm", "pick", "sock", "basket", "flower", "t1", "t2", "t3", "t4", "ribB", "ribR", "can", "stool", "chalk", "candle", "lant", "plugh", "beam", "rubble", "bait", "bit", "straw1", "straw2"):
                pose(r[nm], f, s.get(nm))
            for j, o in enumerate(r["bits"]):
                vis(o, f, j == s.get("food", 0))
            put(r["lantL"].data, "energy", f, base["lantL"] * s.get("lantw", 0) * (1 + 0.10 * wob(t, 4, 2.4)))
            cf = s.get("flame", 1.0)
            put(r["candleL"].data, "energy", f, 20 * cf * s.get("candlew", 1.0) * (1 + 0.12 * wob(t, 3, 2.7)) if s.get("candle") else 0)
            put(r["cflame"], "scale", f, (max(1e-3, cf ** 0.5), max(1e-3, cf ** 0.5), max(1e-3, cf * (1 + 0.08 * math.sin(t * 17)))))
            put(r["cflame"], "rotation_euler", f, (0.10 * wob(t, 8, 1.4), 0.10 * wob(t, 9, 1.1), 0))
            smoke = s.get("smoke")
            for j, o in enumerate(r["smoke"]):
                u = (t - smoke[1] - 0.16 * j) if smoke else -1
                if u <= 0 or u > 1.5:
                    put(o, "location", f, FAR)
                else:
                    put(o, "location", f, V(smoke[0]) + V((0.035 * math.sin(u * 5 + j) * u, 0.02 * math.cos(u * 4 + j) * u, 0.33 * u)))
                    z = 0.012 + 0.035 * u
                    put(o, "scale", f, (z, z, z * 1.5))
            tr = s.get("trap")
            put(r["trap"], "location", f, tr[0] if tr else FAR)
            if tr:
                put(r["tbox"], "location", f, tr[1])
                put(r["tbox"], "rotation_euler", f, tr[2])
                put(r["stick"], "location", f, tr[3][0])
                put(r["stick"], "rotation_euler", f, tr[3][1])
            for nm, key in (("papers", "paper"), ("cards", "cards")):
                qs = s.get(nm, ())
                for j, o in enumerate(r[key]):
                    pose(o, f, qs[j] if j < len(qs) else None)
            for j, o in enumerate(r["conf"]):
                a, h = j * 2.4, 0.03 + 0.10 * ((j * 0.618) % 1) if j % 5 < 3 else 0.205 + 0.045 * ((j * 0.618) % 1)
                rr = 0.066 if h < 0.18 else 0.075 - 0.9 * (h - 0.205)
                put(o, "location", f, (rr * math.cos(a), rr * math.sin(a) * 0.95, h))
                put(o, "rotation_euler", f, (j, 0.8 * j, a))
            # ---- water
            z = s.get("flood")
            put(r["flood"], "location", f, (0, 0, z) if z is not None else FAR)
            put(r["floodm"].node_tree, 'nodes["offset"].inputs[1].default_value', f, (0.16 * t, 0.10 * t, 0.35 * t))
            j0 = s.get("jet")  # (strength 0..1, seconds since the burst)
            put(r["jet"], "location", f, RM.JOINT + V((0, 0.03, 0)) if j0 and j0[0] > 0.02 else FAR)
            if j0:
                put(r["jet"], "scale", f, (j0[0] * (1 + 0.10 * math.sin(t * 51)), max(1e-3, j0[0] * min(1, j0[1] * 6) * (1 + 0.04 * math.sin(t * 37))), 1 + 0.05 * math.sin(t * 43)))
                put(r["jet"], "rotation_euler", f, (0.04 * math.sin(t * 29), 0, 0.05 * math.sin(t * 23) + s.get("jetyaw", 0)))
            dz = z if z is not None else 0.0
            for j, o in enumerate(r["drops"]):
                pos = FAR
                if j0 and j0[0] > 0.05:
                    life = 0.55
                    u = (t * 1.0 + j * 0.0831) % life
                    if j0[1] > u:
                        a, q = j * 2.4, 0.4 + 0.9 * ((j * 0.414) % 1)
                        v0 = V((q * math.cos(a), 2.6 + 1.3 * ((j * 0.618) % 1), q * math.sin(a) + 1.0)) * j0[0]
                        v0 = K.Matrix.Rotation(s.get("jetyaw", 0), 3, "Z") @ v0
                        pos = RM.JOINT + v0 * u + V((0, 0, -4.9 * u * u))
                        if pos.z < dz:
                            pos = FAR
                elif s.get("drip") is not None and j == 0:
                    u = t - s["drip"]
                    pos = RM.JOINT + V((0, 0, -0.07 - 4.9 * max(0, u) ** 2))
                    pos = pos if 0 <= u and pos.z > 0 else RM.JOINT + V((0, 0, -0.07)) if -0.6 < u < 0 else FAR
                put(o, "location", f, pos)
            put(r["valve"], "rotation_euler", f, (0, s.get("valve", 0), 0))
            u = s.get("planks")
            for j, o in enumerate(r["planks"]):
                w = 0.0 if u is None else K.clamp((u - 0.12 * ((j * 2) % 4)) / 0.55) ** 2
                put(o, "rotation_euler", f, (0.10 * w * (-1) ** j, -1.45 * w, 0))
                put(o, "location", f, (2.06 - 0.35 * w, RM.NICHE[0] + (RM.NICHE[1] - RM.NICHE[0]) / 4 * (j + 0.5), max(0.02, 0.02 + dz * 0.9) * w))
            # ---- what falls
            u = s.get("debris")
            for j, (o, x, y, t0, sp) in enumerate(r["debris"]):
                pos, q = FAR, None
                if u is not None and u > t0:
                    w = u - t0
                    top = R.Z0 + math.sqrt(max(0.1, R.W**2 - x * x)) - 0.05
                    z = top - 4.9 * w * w
                    pos = V((x, y, max(0.03, z)))
                    q = (w * 5 + sp, w * 4, sp) if z > 0.03 else (0, 0, sp)
                put(o, "location", f, pos)
                if q:
                    put(o, "rotation_euler", f, q)
            u = s.get("chunks")
            for o, p0, v, sp in r["chunks"]:
                if u is None:
                    put(o, "location", f, FAR)
                    continue
                w = max(0.0, u)
                hit = (v.z + math.sqrt(v.z**2 + 19.6 * p0.z)) / 9.8
                w2 = min(w, hit)
                y = p0.y + v.y * w2 + (0.12 * v.y * (1 - math.exp(-4 * (w - hit))) if w > hit else 0)
                put(o, "location", f, (p0.x + v.x * w2, y, max(0.04, p0.z + v.z * w2 - 4.9 * w2 * w2)))
                put(o, "rotation_euler", f, (w2 * 7 + sp, w2 * 5, sp))
            BD.cloud(PB, r["dust"], f, t, s.get("dust"), FAR)
            BD.cloud(PB, r["walldust"], f, t + 3, s.get("dust2"), FAR)
            gr = s.get("grit")  # (second it starts, x, y): dust from a joint of the ceiling
            for j, o in enumerate(r["grit"]):
                u = t - gr[0] - (j * 0.37 % 1) * 0.5 if gr else -1
                if u <= 0:
                    put(o, "location", f, FAR)
                    continue
                x, y = gr[1] + 1.3 * ((j * 0.618) % 1 - 0.5), gr[2] + 1.3 * ((j * 0.414) % 1 - 0.5)
                z = 2.95 - 4.9 * u * u
                put(o, "location", f, (x, y, max(0.012, z)))
                put(o, "rotation_euler", f, (u * 6 + j, u * 4, j) if z > 0.02 else (0, 0, j))
            if "lidA" in r:
                night(r, put, vis, em, f, t, s, pose, PB)
            if "war" in r:
                trench(r, put, vis, f, t, s)
    for (o, path), v in seen.items():
        if o != "off" and v[2]:
            KB.put(o, path, v[0], v[1])
    KB.write(cuts)
    return cuts


def night(r, put, vis, em, f, t, s, pose, PB):
    """The field: lids, searchlight, snow in the air; fireworks and paper; the bedroom window."""
    spring, on = bool(s.get("spring")), bool(s.get("field"))
    vis(r["snowground"], f, on and not spring)
    vis(r["grassground"], f, on and spring)
    for o in r["springs"]:
        vis(o, f, on and spring)
    for o in r["nights"]:
        vis(o, f, on)
    for key in "AB":
        put(r["lid" + key], "rotation_euler", f, (-math.radians(s.get("lid" + key, 0)), 0, 0))
        q = max(1e-3, s.get("mound" + key, 1.0) * (0.0 if spring else 1.0))
        put(r["mound" + key], "scale", f, (q, q, q ** 0.6))
    sl = s.get("search")  # the point on the snow where the light lands
    if sl is not None and on:
        q = (V(sl) - RM.TOWER).to_track_quat("-Z", "Y")
        ln = (V(sl) - RM.TOWER).length
        for o in ("search", "searchb"):
            put(r[o], "rotation_quaternion", f, q)
        put(r["searchb"], "scale", f, (ln, ln, ln))
        put(r["searchb"], "location", f, RM.TOWER)
        put(r["searchb"].data.materials[0].node_tree, 'nodes["power"].inputs[1].default_value', f, 1.6 * s.get("beamw", 1.0))
        put(r["search"].data, "energy", f, 6.5e4 * s.get("searchw", 1.0))
    else:
        put(r["search"].data, "energy", f, 0)
        put(r["searchb"], "location", f, FAR)
    for j, o in enumerate(r["snowfall"]):
        if not on or spring:
            put(o, "location", f, FAR)
            continue
        v = 0.75 + 0.25 * j
        z = -((t * v + 1.7 * j) % 5.0)
        put(o, "location", f, SNOW + V((0.25 * math.sin(t * 0.7 + j), -1.0 + 0.2 * math.cos(t * 0.5 + j), z)))
    pf = s.get("puff")  # (point, second): snow brushed away
    for j, o in enumerate(r["puffs"]):
        u = (t - pf[1] - 0.02 * (j % 9)) if pf else -1
        if u < 0:
            put(o, "location", f, FAR)
            continue
        a = j * 2.4
        q = V(pf[0]) + V((math.cos(a) * 1.1 * u, math.sin(a) * 0.9 * u - 0.4 * u, 0.15 + (1.2 + 1.3 * ((j * 0.618) % 1)) * u - 4.9 * u * u))
        put(o, "location", f, q if q.z > -0.05 else FAR)
    BD.cloud(PB, r["breath"], f, t, s.get("breath"), FAR)
    if "fw" in r:
        bursts = s.get("fw", ())  # (point, second of the burst, size)
        for j, (o, mt, tr, li) in enumerate(r["fw"]):
            if j >= len(bursts):
                put(o, "location", f, FAR)
                put(tr, "location", f, FAR)
                put(li.data, "energy", f, 0)
                continue
            p0, t0, z = bursts[j]
            u = t - t0
            g = 1 - math.exp(-3.4 * max(0, u))
            a = max(0.0, 1 - max(0, u) / 1.9)
            q = max(1e-3, z * g)
            put(o, "location", f, V(p0) + V((0, 0, -0.9 * max(0, u) ** 2)) if 0 <= u < 1.9 else FAR)
            put(o, "scale", f, (q, q, q))
            em(mt, f, 30 * a * a + (6 if u < 0 else 0))
            put(tr, "location", f, V(p0) + V((0, 0, 9 * u)) if -0.75 < u < 0 else FAR)
            put(li, "location", f, V(p0))
            put(li.data, "energy", f, 5200 * math.exp(-2.6 * u) if u >= 0 else 0)
        pr = s.get("rain")
        for o, x, y, z0, v in r["paperrain"]:
            if pr is None:
                put(o, "location", f, FAR)
                continue
            z = 5.5 - ((t * v + z0) % 5.5)
            put(o, "location", f, V(pr) + V((x + 0.25 * math.sin(t * 2 + z0 * 3), y, z)))
            put(o, "rotation_euler", f, (t * 4 * v + z0, t * 3 + z0, z0))
        put(r["winflakes"], "location", f, HOME + V((-1.35, 0.03, 1.45 - (0.16 * t) % 1.0)))


def trench(r, put, vis, f, t, s):
    out = s.get("out")
    for nm in ("war", "peace"):
        for o in r[nm]:
            vis(o, f, out == nm)
    booms = s.get("booms", ())
    for q, bm in enumerate(r["boom"]):
        u = t - booms[q][0] if q < len(booms) else -1
        p0 = E + V(booms[q][1]) if q < len(booms) else FAR
        on = u >= 0
        g = 1 - math.exp(-7 * max(0, u))
        fade = 1 - ss(u, 0.75, 1.7)
        if "soft" in bm:
            for j, o in enumerate(bm["soft"]):  # a cauliflower of soft balls that grows, climbs and thins out
                a, e = 2.4 * j + 0.5 * u + q, math.asin(((j * 0.618) % 1) * 1.5 - 0.5)
                sz = (0.35 + 0.80 * g + 0.15 * max(0, u)) * (0.55 + 0.45 * ((j * 0.414) % 1))
                put(o, "location", f, p0 + V((math.cos(a) * math.cos(e), 0.7 * math.sin(a) * math.cos(e), 0.95 * math.sin(e))) * sz + V((0, 0, 0.45 + 0.6 * u)) if on and fade > 0.02 else FAR)
                z = (0.14 + 0.24 * g) * (0.75 + 0.6 * ((j * 0.732) % 1))
                put(o, "scale", f, (z, z, z))
            put(bm["soft"][0].data.materials[0].node_tree, 'nodes["power"].inputs[1].default_value', f, 1.5 * fade)
        for j, (o, v) in enumerate(bm["clods"]):
            pz = p0 + V((v.x * u, v.y * u, v.z * u - 4.9 * u * u)) if on else FAR
            put(o, "location", f, pz if pz.z > -0.5 else FAR)
            put(o, "rotation_euler", f, (u * 9 + j, u * 7, j))
        cz = max(1e-3, 0.75 * math.sin(math.pi * K.clamp(u / 0.26))) if on else 1e-3
        put(bm["core"], "location", f, p0 + V((0, 0, 0.35)) if on and u < 0.26 else FAR)
        put(bm["core"], "scale", f, (cz, cz, cz))
        put(bm["light"], "location", f, p0 + V((0, 0.6, 1.2)) if on else FAR)
        put(bm["light"].data, "energy", f, 3200 * math.exp(-9 * u) if on else 0)


__all__ = [n for n in dir() if not n.startswith("__")]
_ = (bpy, ax, shake, sit, squat, walk, types)
