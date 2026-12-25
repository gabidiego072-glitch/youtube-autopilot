"""Day fourteen: the pipe bursts, a helmet saves the bunker, and two hundred tins of the same thing."""

from film3d.bunker_largo.stage import *  # noqa: F403

ONE = dict(days=14, tins=1, table=None)
J = RM.JOINT
WL = dict(lamp=0.7, lamp2=1.1, keyW=80, coldW=60, key=0.3, cold=0.6)


def drip(t, d, say):  # the last tin, a drop, another drop
    q = 2.05 if t < 2.62 else 3.12
    fall = t - q
    ya = V((-0.12, -1.72, 0))
    n = ss(t, 2.45, 2.65)
    you = man(ya, mix(-62, -34, n), t, [(0, "sad"), (2.5, "o"), (3.4, "worry")], 1, head=(8 - 8 * n, mix(0, 16, n), 0), look=(0.4 * n, -0.3 * (1 - n)))
    tn = rel(ya, you["yaw"], 0.02, 0.33, 1.06)
    for s, k in SIDES:
        hand(you, s, tn + rel(FAR * 0, you["yaw"], k * 0.09, -0.02, 0.05), (k * 0.8, 0.3, -0.6), (-k * 0.4, 1, 0), grip="relax")
    tremble = 0.004 * math.sin(t * 70) * ss(t, 3.2, d)
    c = mix(V((-1.80, -2.98, 1.36)), V((-1.70, -2.96, 1.33)), ss(t, 0, d)) + V((tremble, 0, tremble))
    return dict(ONE, cam=(c, V((-0.30, -2.42, 1.27)), 22, 2.6, mix(V((0.0, -1.7, 1.5)), J, ss(t, 1.7, 2.0) - ss(t, 2.5, 2.7) + ss(t, 3.0, 3.15))), you=you, can=(tn, 0.2), drip=q if fall < 1 else None, tins=0, blows=(3.45, 3.62, 3.78, 3.9, 4.0, 4.08), L=dict(WL, char=5, charR=9))


def burst(t, d, say):  # right in the face
    b = 0.42
    u = t - b
    on = ss(t, b, b + 0.05)
    hit = ss(t, b + 0.22, b + 0.42)
    ya, sa = V((-1.12, -2.30, 0)), mix(V((-0.86, -1.02, 0)), V((-0.70, 0.10, 0)), K.clamp((t - b - 0.22) / 0.55) ** 0.7)
    sg = man(sa, 0, t, [(0, "sus"), (b + 0.02, "eek")], 2, head=(8 * (1 - on) - 22 * hit, 0, 5 * math.sin(t * 27) * hit), lean=6 - 20 * hit, look=(0, -0.2))
    fl = math.sin(t * 23)
    for s, k in SIDES:
        hand(sg, s, mix(rel(sa, 0, k * 0.27, 0.15, 0.84), rel(sa, 0, k * (0.40 + 0.08 * fl), 0.12, 1.30 + 0.16 * k * fl), hit), (k, 0.2, -0.4), (k * 0.4, 0.2, 1) if hit > 0.4 else None, grip="open")
    you = man(V((0.35, -0.55, 0)), -30, t, [(0, "worry"), (b + 0.05, "wow")], 1, head=(-4 * on, mix(-14, -24, hit), 0), shrug=0.04 * on)
    r0 = you["root"]
    for s, k in SIDES:
        hand(you, s, mix(rel(r0, -30, k * 0.27, 0.12, 0.84), rel(r0, -30, k * 0.30, 0.22, 1.26), on), (k, 0.2, -0.4), (k * 0.3, 0, 1) if on > 0.5 else None, grip="open")
    c = mix(V((1.30, -3.00, 1.40)), V((1.22, -2.92, 1.36)), ss(t, b, d)) + shake(t, b, 0.07) + shake(t, b + 0.25, 0.04)
    return dict(ONE, cam=(c, V((-0.62, -2.05, 1.22)), 20, 3.4, mix(V((-0.6, -1.0, 1.4)), sa + V((0, 0, 1.4)), 0.5)), you=you, sarge=sg, jet=(on, max(0.01, u)) if on else None, blows=(0.0, 0.1, 0.2, 0.3, 0.38), flood=0.015 + 0.05 * ss(t, b + 0.3, d) if t > b + 0.3 else None, L=dict(WL, char=0, key=0.8))


def rise(t, d, say):  # to the knees, to the waist
    a = t < 1.95
    z = mix(0.18, 0.42, ss(t, 0, 1.95)) if a else mix(0.70, 0.94, ss(t, 1.95, d))
    z += 0.012 * math.sin(t * 5)
    fl = math.sin(t * 9)
    base = dict(ONE, flood=z, jet=(1.0, 9), cuts=(1.95,), tins=0, L=dict(IN, char=6, lamp2=1.1, coldW=40), free=(V((0.0, -2.4, 0.25)), 16))
    if a:  # buckets against the sea
        sc = 0.5 + 0.5 * math.sin(t * 8.5)
        ya, sa = V((-0.52, 0.72, 0)), V((0.56, 0.98, 0))
        you = man(ya, 24, t, "push", 1, lean=20 - 10 * sc, crouch=0.14 * (1 - sc))
        pan = mix(rel(ya, 24, 0.05, 0.42, 0.44), rel(ya, 24, 0.30, 0.42, 1.10), sc)
        for s, k in SIDES:
            hand(you, s, pan + rel(FAR * 0, 24, k * 0.17, -0.08, 0.03), (k, 0.2, -0.3), grip="grip")
        sg = man(sa, -22, t, [(0, "worry"), (1.0, "eek")], 2, head=(14, 0, 0), look=(0, -0.6), lean=8)
        for s, k in SIDES:
            hand(sg, s, rel(sa, -22, k * (0.36 + 0.03 * fl * k), 0.16, 1.16), (k, 0.2, -0.4), (k * 0.4, 0.3, 0.8), grip="open")
        c = mix(V((0.02, -1.85, 0.86)), V((0.02, -1.60, 0.96)), ss(t, 0, 1.95))
        return dict(base, cam=(c, V((0.05, 1.0, 1.16)), 24, 3.6, V((0, 0.8, 1.2))), you=you, sarge=sg, plugh=(pan, (0.4 + 0.5 * sc + math.pi, 0, 0.4)), mouse=dict(on="sarge", yaw=0, hat=True, arms=(-2.6, -2.6)), hats=dict(you="none"))
    ya, sa = V((-0.46, 0.95, 0)), V((0.50, 1.10, 0))
    you = man(ya, 14, t, [(0, "eek")], 1, head=(-10, 6 * math.sin(t * 4), 0), look=(0.6 * math.sin(t * 5), 0.2))
    sg = man(sa, -14, t, [(0, "wow")], 2, head=(-12, -6, 0), look=(0, 0.7))
    for p, r0, y0 in ((you, ya, 14), (sg, sa, -14)):
        for s, k in SIDES:
            hand(p, s, rel(r0, y0, k * 0.42, 0.14, 1.24 + 0.05 * math.sin(t * 7 + k)), (k, 0.2, -0.2), (k * 0.6, 0.3, 0.5), grip="open")
    c = mix(V((0.55, -1.30, 1.14)), V((0.30, -0.95, 1.20)), ss(t, 1.95, d))
    bx = V((0.95 + 0.10 * math.sin(t), 0.30, z - 0.16))
    return dict(base, cam=(c, V((0.02, 1.2, 1.34)), 24, 3.2, V((0, 1.0, 1.45))), you=you, sarge=sg, mouse=dict(on="sarge", yaw=0, hat=True, arms=(-2.7, -2.7), bob=0.004 * math.sin(t * 50)), stool=(bx, (0.5 + 0.1 * math.sin(t * 2), 0.9, t * 0.3)))


def wires(t, d, say):  # one hand's width from the dark
    z = mix(0.40, 0.505, ss(t, 0, d)) + 0.007 * math.sin(t * 6)
    sp = max((math.exp(-14 * (t - q)) for q in (1.05, 1.32, 2.3, 2.42, 2.9) if t >= q), default=0)
    if t < 1.75:
        c = mix(V((-0.92, -1.72, 0.86)), V((-1.12, -1.92, 0.76)), ss(t, 0, 1.75))
        return dict(ONE, cam=(c, V((-2.0, -2.32, 0.60)), 25, 3.0, V((-1.98, -2.3, 0.55))), cuts=(1.75,), flood=z, tins=0, flick=1 - 0.7 * sp, free=(V((-1.74, -2.35, 0.74)), 1.5 + 16 * sp), L=dict(WL, char=0, coldW=80))
    ya, sa = V((-0.28, -0.72, 0)), V((0.42, -0.32, 0))
    you = man(ya, -64, t, [(0, "eek")], 1, head=(12, -8, 0), look=(-0.1, -0.7))
    sg = man(sa, -72, t, [(0, "worry"), (2.35, "eek")], 2, head=(10, 0, 0), look=(0, -0.6))
    for p, r0, y0 in ((you, ya, -64), (sg, sa, -72)):
        for s, k in SIDES:
            hand(p, s, rel(r0, y0, k * 0.12, 0.27, 1.16), (k, 0.2, -0.5), (-k * 0.3, 0, 1), grip="open")
    c = mix(V((-1.52, -0.98, 1.34)), V((-1.44, -0.92, 1.38)), ss(t, 1.75, d))
    return dict(ONE, cam=(c, V((0.05, -0.46, 1.40)), 24, 2.6, V((-0.25, -0.7, 1.5))), cuts=(1.75,), you=you, sarge=sg, mouse=dict(on="sarge", yaw=-70, hat=True, arms=(-2.6, -2.6)), flood=z, jet=(1.0, 9), tins=0, flick=1 - 0.75 * sp, L=dict(IN, char=6, charR=3 + 14 * sp))


def plug(t, d, say):  # the helmet!
    off, hit = 1.42, 2.30
    tk = ss(t, off, off + 0.22)
    go = ss(t, off + 0.30, hit)
    yaw = mix(146, 0, ss(t, off + 0.12, 2.05))
    rt = mix(V((-0.12, -2.05, 0)), V((-0.93, -2.60, 0)), go)
    you = man(rt, yaw, t, [(0, "think"), (1.12, "wow"), (1.6, "push"), (3.1, "joy")], 1, head=(-4 + 8 * go, 0, 6 * math.sin(t * 24) * (go > 0.5) * (t < 3.0)), lean=mix(0, 24, go) * (1 - 0.4 * ss(t, 2.9, 3.2)))
    head = rel(rt, yaw, 0, 0.02, 1.70)
    on = J + V((0, 0.16, 0.0))
    hp = mix(mix(head, rel(rt, yaw, 0, 0.30, 1.56), tk), on, go)
    rot = mix(0.0, -math.pi / 2, go)
    you["hats"] = None
    for s, k in SIDES:
        h0 = rel(rt, yaw, k * 0.13, 0.30, 1.38) if s == "R" else rel(rt, yaw, 0.24, 0.24, 1.0)
        h1 = hp + rel(FAR * 0, yaw, k * 0.24, 0.02, 0.0)
        hand(you, s, mix(h0, h1, ss(t, 1.15, off)), (k, 0.0, -0.4), (-k * 0.3, 0.7, 0.2), grip="open" if t > 1.2 else "point")
    you.pop("hats")
    wide = t < 2.12
    sa, sy = (V((0.92, -1.72, 0)), -62) if wide else (V((-1.52, -1.86, 0)), 62)
    ch = ss(t, 2.85, 3.05)
    sg = man(sa, sy, t, [(0, "eek"), (2.75, "o"), (2.95, "joy")], 2, head=(-6 * ch, -10, 0))
    for s, k in SIDES:
        hand(sg, s, mix(rel(sa, sy, k * 0.34, 0.2, 1.12), rel(sa, sy, k * 0.36, 0.06, 1.72 + 0.05 * math.sin(t * 15)), ch), (k, 0.1, -0.3), (k * 0.3, 0, 1), grip="open")
    j = 1.0 if t < hit - 0.03 else max(0.0, 0.42 * (1 - ss(t, hit, 2.85)))
    jy = 0 if t < hit - 0.03 else 0.9 * math.sin(t * 19)
    if wide:
        c, g, foc = mix(V((0.62, -0.42, 1.42)), V((0.52, -0.72, 1.44)), ss(t, 0, 1.6)), V((-0.42, -2.3, 1.36)), rt + V((0, 0, 1.5))
    else:
        c, g, foc = mix(V((0.86, -2.98, 1.46)), V((0.62, -2.90, 1.44)), ss(t, 2.12, d)) + shake(t, hit, 0.05), V((-1.05, -2.50, 1.32)), rt + V((0.1, -0.1, 1.45))
    return dict(ONE, cam=(c, g, 25, 3.0, foc), cuts=(2.12,), you=you, sarge=sg, hats=dict(you="none" if t > off + 0.02 else "own"), plugh=(hp, (rot, 0, 0)) if t > off + 0.02 else None, flood=0.62 + 0.012 * math.sin(t * 5), jet=(j, 9) if j > 0.02 else None, jetyaw=jy, tins=0, mouse=dict(on="sarge", yaw=sy, hat=True, arms=(-2.6, -2.6)), L=dict(WL, char=5, lamp=1.0), free=(V((0.9, -2.6, 1.7)), 14))


PLUG = (J + V((0, 0.16, 0)), (-math.pi / 2, 0, 0))


def drain(t, d, say):  # the water goes away and takes four boards with it
    z = mix(0.62, 0.03, ss(t, 0.0, 2.9))
    u = t - 2.45
    sw = 0.02 * math.sin(t * 9)
    ya, sa = V((0.42, -2.92, 0)), V((0.42, -1.02, 0))
    you = man(ya, 122, t, [(0, "calm"), (2.55, "wow")], 1, look=(0.1, -0.3), head=(6, 4, 0))
    sg = man(sa, 58, t, [(0, "tired"), (2.65, "o")], 2, look=(-0.1, -0.3), head=(6, -6, 0))
    rest(you), rest(sg)
    c = mix(V((-1.72, -2.00, 1.42)), V((-1.02, -1.95, 1.12)), ss(t, 0.4, d))
    return dict(ONE, cam=(c + shake(t, 2.95, 0.03), V((2.1, -1.95, mix(0.80, 0.60, ss(t, 0, d)))), 20, 3.4, V((2.0, -1.95, 0.5))), you=you, sarge=sg, hats=dict(you="none"), plugh=PLUG, flood=z + sw * z, planks=u if u > 0 else None, tins=0, L=dict(IN, lamp2=1.3, keyW=60, coldW=30, niche=1.5 * ss(t, 2.7, 3.4)), free=(V((0.6, -1.9, 1.9)), 18))


def pantry(t, d, say):  # their faces, seen from the tins
    ya, sa = V((1.22, -2.26, 0)), V((1.24, -1.62, 0))
    j = ss(t, 1.35, 1.5)
    you, sg = squat(ya, 88, 0.72, 46), squat(sa, 92, 0.72, 46)
    you.update(face(t, [(0, "wow"), (1.4, "joy")], 1), head=(-30 + 5 * j * math.sin(t * 14), 0, 4))
    sg.update(face(t, [(0, "o"), (0.5, "wow"), (1.6, "joy")], 2), head=(-30 - 5 * j * math.sin(t * 14), 0, -4))
    ln = V((1.98, -1.96, 0.36))
    for p, r0, y0 in ((you, ya, 88), (sg, sa, 92)):
        for s, k in SIDES:
            hand(p, s, mix(rel(r0, y0, k * 0.24, 0.44, 0.22), rel(r0, y0, k * 0.30, 0.46, 0.56 + 0.04 * math.sin(t * 14)), j), (k, 0.2, -0.3), (0, 0.4, 0.9), grip="open")
    c = mix(V((3.40, -1.95, 0.60)), V((3.02, -1.95, 0.60)), ss(t, 0, d))
    return dict(ONE, cam=(c, V((1.0, -1.95, 0.60)), 19, 4.5, V((1.7, -1.95, 0.7))), you=you, sarge=sg, hats=dict(you="none"), plugh=PLUG, planks=9, flood=0.012, tins=0, mouse=dict(at=V((2.22, -1.95, 0.0)), yaw=90, hat=True, arms=(-2.6 * j, -2.6 * j), bob=0.04 * abs(math.sin(t * 9)) * j), lant=(ln + V((0.0, 0.42, -0.36)), 0), lantw=0.9, L=dict(IN, lamp2=1.4, niche=9, char=4, keyW=40))


def table_two(t, moody, moods, s1, s2):
    """Side by side on the floor with a tin each and a spoon."""
    ya, sa = V((-0.56, 1.42, 0)), V((0.44, 1.46, 0))
    you = man(ya, 12, t, moody, 1, base=sit(ya, 12))
    sg = man(sa, -12, t, moods, 2, base=sit(sa, -12))
    ty, ts = rel(ya, 12, 0.10, 0.35, 0.50), rel(sa, -12, -0.10, 0.35, 0.50)
    hand(you, "L", ty + rel(FAR * 0, 12, 0.08, -0.03, 0.05), (0.8, 0.2, -0.5), (-0.4, 1, 0.1), grip="relax")
    hand(sg, "R", ts + rel(FAR * 0, -12, -0.08, -0.03, 0.05), (-0.8, 0.2, -0.5), (0.4, 1, 0.1), grip="relax")
    out = {}
    for p, r0, y0, s, k, up, key, tin_ in ((you, ya, 12, "R", -1, s1, "spoon", ty), (sg, sa, -12, "L", 1, s2, "spoonB", ts)):
        mouth_ = rel(r0, y0, k * 0.01, 0.275, 0.785)
        low = tin_ + rel(FAR * 0, y0, k * 0.03, 0.0, 0.17)
        tip = mix(low, mouth_, up)
        dr = (rel(FAR * 0, y0, -k * 0.85, mix(-0.05, 0.25, up), mix(-0.42, 0.10, up))).normalized()
        base_ = tip - dr * 0.19
        hand(p, s, base_ + V((0, 0, -0.02)), (k * 0.8, 0.1, -0.9), (-k * 0.5, 0.8, 0.3), grip="grip")
        out[key] = (base_, aim(dr))
        out["tip" + key] = tip
    return you, sg, ty, ts, out


def open_(t, d, say):  # the first... the second...
    ya = V((-0.05, 1.40, 0))
    a = t < 2.05
    q = 0.55 if a else 2.55  # second the spoon reaches the mouth
    up = ss(t, q, q + 0.42) * (1 - ss(t, q + 0.95, q + 1.2))
    if a:
        you, _, ty, _, o = table_two(t, [(0, "joy"), (0.62, "o"), (1.22, "yuck")], "calm", up, 0)
        c, g = V((-0.30, -0.18, 0.92)), V((-0.52, 1.4, 0.86))
        return dict(ONE, cam=(mix(c, V((-0.32, 0.02, 0.92)), ss(t, 0, 2)), g, 28, 2.6, V((-0.5, 1.15, 0.9))), cuts=(2.05,), you=you, t1=(ty, 0.2), spoon=o["spoon"], bit=(o["tipspoon"] + V((0, 0, 0.012)), 0.3) if t < q + 0.75 else None, beets=15, beard=0, tins=0, plugh=PLUG, hats=dict(you="none"), L=dict(IN, char=6))
    _, sg, _, ts, o = table_two(t, "calm", [(0, "grin"), (2.6, "o"), (3.2, "yuck")], 0, up)
    return dict(ONE, cam=(mix(V((0.20, -0.18, 0.92)), V((0.22, 0.02, 0.92)), ss(t, 2, 4)), V((0.42, 1.4, 0.86)), 28, 2.6, V((0.4, 1.15, 0.9))), cuts=(2.05,), sarge=sg, t1=(ts, -0.2), spoonB=o["spoonB"], bit=(o["tipspoonB"] + V((0, 0, 0.012)), 0.3) if t < q + 0.75 else None, beets=15, tins=0, plugh=PLUG, L=dict(IN, char=6))


def beets(t, d, say):  # one hundred and ninety-eight to go
    ch = 0.5 + 0.5 * math.sin(t * 7)
    up = ss(math.sin(t * 2.6 - 0.8), 0.2, 0.8)
    you, sg, ty, ts, o = table_two(t, "tired", "tired", up, 1 - up)
    for p in (you, sg):
        p["mouth"] = {"smirk": ch, "rest": 1 - ch}
        p["look"] = (0, 0.02)
    c = mix(V((-0.05, -0.65, 0.88)), V((-0.05, -1.75, 1.10)), ss(t, 0.1, 2.6))
    no = 16 * math.sin(t * 9) * (t < 2.4)
    return dict(ONE, cam=(c, V((-0.02, 1.5, 0.76)), 25, 3.6, V((0, 1.2, 0.9))), you=you, sarge=sg, t1=(ty, 0.2), t2=None, t3=(ts, -0.2), spoon=o["spoon"], spoonB=o["spoonB"], bit=(o["tipspoon"] + V((0, 0, 0.012)), 0.3) if up > 0.02 and math.cos(t * 2.6 - 0.8) > 0 else None, beets=15, pile=36, tins=0, beard=0, plugh=PLUG, hats=dict(you="none"), mouse=dict(at=V((-0.06, 0.86, 0)), yaw=6, hat=True, head=(0, no), arms=(-1.1, -1.1)), L=dict(IN, char=6))


s_open = open_
