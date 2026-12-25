"""Day thirty-one: out into the snow, under the searchlight, and the colour of a helmet."""

from film3d.bunker_largo.stage import *  # noqa: F403

D31 = dict(days=31, beets=10, pile=6, table=None)
HA, HB, VA, VB = RM.HATCH_A, RM.HATCH_B, RM.HATCH_A + V((2.05, -0.45, 0)), RM.HATCH_B + V((-1.25, -0.45, 0))
F0 = dict(field=True, L=dict(moon=1.15, rim=170, warm=34, char=2.5), search=SNOW + V((8, -15, 0)))


def candle(t, d, say):  # it goes out by itself
    dead = 2.55
    fl = 1.0 if t < 1.6 else mix(1.0, 0.18, ss(t, 1.6, dead - 0.25)) * (1 + 0.25 * math.sin(t * 31)) if t < dead else 0.0
    cp = RM.R.TABLE + V((-0.30, -0.16, 0.775))
    ya, sa = V((0.86, 2.28, 0)), V((1.58, 2.36, 0))
    lk = ss(t, 3.3, 3.6)
    you = man(ya, 8, t, [(0, "tired"), (dead + 0.1, "o"), (3.6, "worry")], 1, head=(10 - 12 * lk, 10 * (1 - lk) + 26 * lk, 0), look=(0.1, -0.5 * (1 - lk)), lean=14 * (1 - lk))
    sg = man(sa, -14, t, [(0, "calm"), (dead + 0.2, "sus"), (3.4, "worry")], 2, head=(10 - 28 * lk, -8, 0), look=(-0.1, -0.5 * (1 - lk) + 0.8 * lk), lean=12 * (1 - lk))
    for p, r0, y0 in ((you, ya, 8), (sg, sa, -14)):
        for s, k in SIDES:
            hand(p, s, rel(r0, y0, k * 0.26, 0.36, 0.83), (k, 0.2, 0.0), (-k * 0.5, 1, 0), (0, 0, -1), grip="relax")
    c = mix(V((0.98, 0.42, 1.02)), V((1.14, -0.30, 1.22)), ss(t, 2.3, 4.2))
    g = mix(cp + V((0.06, 0.4, 0.17)), V((1.24, 1.9, 1.34)), ss(t, 2.3, 4.0))
    return dict(D31, cam=(c, g, 25, 2.2, mix(cp + V((0, 0, 0.12)), V((1.2, 2.1, 1.5)), ss(t, 2.7, 3.2))), you=you, sarge=sg, table=RM.R.TABLE, noradio=True, candle=(cp, 0.0), flame=fl, candlew=1.5, smoke=(cp + V((0, 0, 0.14)), dead),
                L=dict(lamp=0.0, lamp2=0.04, key=0.05 + 0.03 * fl, cold=1.1 + 0.7 * ss(t, dead, dead + 0.3), char=1.6 * fl + 1.3, charR=5))  # fmt: skip


def youdraw(t, d, say):  # two straws
    ya, sa = V((-0.52, 1.72, 0)), V((0.46, 1.80, 0))
    dr = ss(t, 2.45, 2.95)
    no = ss(t, 3.15, 3.3)
    you = man(ya, 40, t, [(0, "worry"), (2.2, "think"), (3.15, "eek")], 1, head=(6 - 6 * no, 14, 0), look=(0.2 * (1 - no), -0.4 * (1 - no)))
    sg = man(sa, -40, t, [(0, "firm"), (3.4, "smirk")], 2, head=(4, -12, 0), look=(-0.2 * (1 - no), -0.3 * (1 - no)))
    fist = V((0.02, 1.38, 1.16))
    up = ss(t, 0.2, 0.7)
    hand(sg, "R", mix(rel(sa, -40, -0.25, 0.2, 0.9), fist, up), (-0.8, 0.3, -0.6), (0, 0.8, 0.5), grip="grip")
    hand(sg, "L", rel(sa, -40, 0.26, 0.10, 0.84), grip="relax")
    f0 = V(sg["hands"]["R"][0])
    s1 = f0 + V((0.0, -0.045, 0.02))
    s2 = mix(f0 + V((-0.05, -0.035, 0.05)), rel(ya, 40, 0.02, 0.36, 1.22), dr)
    hand(you, "L", mix(rel(ya, 40, 0.26, 0.10, 0.84), s2 + V((-0.02, 0.03, 0.01)), ss(t, 1.7, 2.3)), (0.8, 0.2, -0.6), (0.2, 1, 0.3), grip="grip")
    hand(you, "R", rel(ya, 40, -0.26, 0.10, 0.84), grip="relax")
    c = mix(V((-0.04, -0.30, 1.32)), V((-0.10, 0.12, 1.36)), ss(t, 0, d))
    return dict(D31, cam=(c, V((-0.03, 1.8, 1.36)), 26, 2.6, V((-0.03, 1.55, 1.4))), you=you, sarge=sg, straw1=(s1, (0.1, 0.05, 0)), straw2=(s2, (0.1, -0.1, 0)), lant=(V((0.98, 1.0, 0)), 0), lantw=1.3, L=dict(lamp=0.0, lamp2=0.05, key=0.14, cold=1.5, char=6, charR=6))


def sky_cam(t, d, a, b, ga, gb, lens=26, f=3.0, foc=None):
    k = ss(t, 0, d)
    g = mix(SNOW + V(ga), SNOW + V(gb), k)
    return (mix(SNOW + V(a), SNOW + V(b), k), g, lens, f, foc if foc is not None else g)


def hatch(t, d, say):  # a lid in the snow, a helmet, two eyes
    op = seg(t, (0.25, 0), (0.55, 14), (0.75, 9), (1.15, 26), (1.9, 100))
    z = seg(t, (0.9, -1.95), (1.7, -1.22), (2.5, -0.98))
    turn = ss(t, 2.4, 3.1)
    you = man(HA + V((0, -0.05, z)), mix(-24, 26, turn), t, [(0, "worry"), (2.0, "wow"), (3.2, "smile")], 1, head=(-4 - 16 * ss(t, 1.7, 2.4), 0, 0), look=(0, 0.35 * ss(t, 1.7, 2.3)))
    for s, k in SIDES:
        hand(you, s, HA + V((k * 0.40, -0.34, 0.17)), (k, 0.4, 0.4), (0, 1, 0), (0, 0, -1), grip="relax")
    c = sky_cam(t, d, (-2.15, -2.35, 0.34), (-2.35, -1.75, 0.42), (-2.62, 0.4, 0.78), (-2.68, 0.4, 0.86), 24, 3.0, HA + V((0, -0.1, 0.6)))
    return dict(F0, cam=c, you=you, lidA=op, puff=(HA + V((0, 0.3, 0.25)), 1.0), L=dict(F0["L"], char=2.2 * ss(t, 0.9, 1.7), charR=2), free=(HA + V((0, 0, -0.35)), 24 * ss(t, 0.3, 1.2)))


def swing_beam(t, w=0.75, ph=0.0, y=-3.0, x0=0.5, a=9.0):
    """Where the light lands: it goes from side to side over the field."""
    q = math.sin(t * w + ph)
    return SNOW + V((x0 + a * q, y - 1.5 * math.cos(t * w * 0.7 + ph), 0))


def beam(t, d, say):  # the tower
    hid = ss(t, 2.55, 2.75)
    you = man(HA + V((0, -0.05, mix(-1.02, -1.30, hid))), -14, t, [(0, "wow"), (2.5, "eek")], 1, head=(-4, mix(-24, 16, ss(t, 0.6, 2.4)), 0))
    you["yaw"] = 160
    for s, k in SIDES:
        hand(you, s, HA + V((-k * 0.34, -0.40, 0.17)), (k, 0.4, 0.4), (0, 1, 0), (0, 0, -1), grip="relax")
    q = K.clamp(t / d)
    sl = SNOW + V((mix(-7.5, 3.8, K.ss(q, 0.0, 1.0)), mix(-9.0, -2.0, q), 0))
    c = mix(SNOW + V((-5.0, 1.35, 1.40)), SNOW + V((-4.6, 1.15, 1.15)), ss(t, 0, d))
    return dict(F0, cam=(c, SNOW + V((3.2, -12, 2.7)), 21, 5.0, HA + V((0, 0, 0.5))), you=you, lidA=100, search=sl, beamw=3.5, L=dict(F0["L"], char=0, warm=0, rim=60))


def statue(t, d, say):  # one step... freeze! another... freeze!
    F1, F2 = 0.80, 2.72
    x = seg(t, (0.12, 0.0), (F1, 0.62), (2.02, 0.62), (F2, 1.28))
    p = SNOW + V((-1.75 + x, -0.40, 0))
    fz = t > F1 and t < 2.02 or t > F2
    you = man(p, 48 if fz else 84, t if not fz else F1, [(0, "smirk"), (F1, "eek"), (2.02, "smirk"), (F2, "eek")], 1, lean=10 if not fz else 0)
    if not fz:
        stroll(you, p, 90, x + 0.1, 0.34, 0.16, 0.0)
        you["lean"], you["crouch"] = 14, 0.14
        for s, k in SIDES:
            hand(you, s, rel(p, 90, k * 0.24, 0.28 + 0.05 * k * math.sin(x * 9), 1.02), grip="relax")
    elif t < 2.02:  # a tree
        for s, k in SIDES:
            hand(you, s, rel(p, 48, k * 0.62, 0.10, 1.52 + 0.12 * k), (k, 0, -0.6), (k * 0.5, 0, 1), grip="open")
        you["feet"] = {"L": (rel(p, 48, 0.10, 0.02, 0.0), 0), "R": (rel(p, 48, -0.02, 0.10, 0.34), 25)}
    else:  # a snowman
        you["crouch"] = 0.10
        for s, k in SIDES:
            hand(you, s, rel(p, 48, k * 0.40, 0.12, 0.72), (k, 0, 0.4), (k, 0.2, -0.2), grip="open")
        you["feet"] = {s: (rel(p, 48, k * 0.16, 0, 0), 0) for s, k in SIDES}
    lit = [(F1 + 0.10, 1), (F2 + 0.12, -1)]
    sx = 9.0
    for a, w in lit:
        if a - 0.75 < t < a + 1.05:
            sx = w * 6.5 * (t - a - 0.18)
    c = SNOW + V((-0.55, -3.0, 1.10)) + V((0.6 * x, 0.25 * ss(t, 0, d), 0))
    bx = SNOW + V((-1.10 + (0.66 if t > 2.02 else 0) + sx, -0.4, 0))
    on = K.clamp(1.4 - abs(sx) / 1.2)
    return dict(F0, cam=(c, c + V((-0.25, 2.9, 0.0)), 24, 4.0, p + V((0, 0, 1.3))), you=you, lidA=100, search=bx, L=dict(F0["L"], warm=26, rim=90, char=3 + 7 * on))


def air(t, d, say):  # the snow comes off the pipe; and then a lid that is not yours
    p = VA + V((0.10, 0.58, 0))
    dig = 1 - ss(t, 0.7, 1.25)
    a = math.sin(t * 15)
    hear = ss(t, 3.35, 3.6)
    you = squat(p, mix(8, 74, hear), 0.42, 26)
    you.update(face(t, [(0, "push"), (1.3, "joy"), (3.3, "o"), (4.6, "wow")], 1, look=(0.2 * hear, -0.3 * (1 - hear))), head=(4, 6 * hear, 0))
    for s, k in SIDES:
        w = 0.5 + 0.5 * a * k
        hand(you, s, mix(rel(p, you["yaw"], k * 0.25, 0.32, 0.62), VA + V((k * 0.18, 0.10 - 0.12 * w, 0.30 + 0.28 * w)), dig), (k, 0.2, -0.3), (0, 1, -0.4), grip="open")
    m1 = max(0.0, 1 - ss(t, 0.35, 1.15))
    opB = seg(t, (4.35, 0), (4.6, 12), (4.8, 8), (5.7, 95))
    nz = seg(t, (5.0, -2.0), (6.3, -1.08))
    nl = man(HB + V((0, -0.05, nz)), -34, t, "worry", 5, head=(-6, 0, 0)) if t > 4.9 else None
    if nl:
        for s, k in SIDES:
            hand(nl, s, HB + V((k * 0.40, -0.34, 0.17)), (k, 0.4, 0.4), (0, 1, 0), (0, 0, -1), grip="relax")
    k = ss(t, 2.9, 4.4)
    c = mix(SNOW + V((-0.45, -2.35, 0.82)), SNOW + V((-1.55, -2.05, 1.12)), k)
    g = mix(VA + V((0.05, 0.4, 0.66)), SNOW + V((1.25, -0.30, 0.62)), k)
    st = (VA + V((0, 0, 0.62)), 0.16, 0.5 * ss(t, 1.0, 1.4) * (1 - ss(t, 2.6, 3.4)))
    return dict(F0, cam=(c, g, mix(27, 25, k), 3.4, mix(p + V((0, -0.2, 0.9)), HB + V((0, 0, 0.5)), ss(t, 4.3, 4.8))), you=you, nilo=nl, lidA=100, lidB=opB, moundA=m1, puff=(VA + V((0, -0.05, 0.35)), 0.45) if t < 3 else (HB + V((0, 0.3, 0.25)), 4.6), breath=st if t < 3.4 else None,
                search=SNOW + V((9, -16, 0)), free=(HB + V((0, 0, -0.4)), 24 * ss(t, 4.4, 5.2)), L=dict(F0["L"], char=5))  # fmt: skip


def blue(t, d, say):  # the enemy's uniform
    z = seg(t, (0.0, -1.08), (1.5, -0.72))
    nl = man(HB + V((0, -0.05, z)), mix(-28, 6, ss(t, 1.2, 1.8)), t, [(0, "worry"), (2.2, "calm")], 5, head=(-4, mix(-22, 26, ss(t, 0.5, 2.6)), 0))
    for s, k in SIDES:
        hand(nl, s, HB + V((k * 0.42, -0.30, 0.18)), (k, 0.3, 0.6), (0, 1, 0), (0, 0, -1), grip="relax")
    c = mix(HB + V((-0.55, -1.95, 0.70)), HB + V((-0.35, -1.45, 0.86)), ss(t, 0, d))
    return dict(F0, cam=(c, HB + V((0.02, 0.2, mix(0.66, 0.84, ss(t, 0, 1.6)))), 26, 2.6, HB + V((0, -0.15, 0.7))), nilo=nl, lidA=100, lidB=95, moundA=0, search=SNOW + V((-7 + 2 * t, -9, 0)), L=dict(F0["L"], char=6))


def field_two(t):
    return SNOW + V((-0.55, 0.12, 0))


def choice(t, d, say):  # he goes straight to the light
    x = 0.75 + ss(t, 0.0, d) * 1.6
    q = HB + V((-0.35 - 0.10 * x, -0.65 - x * 0.75, 0))
    nl = man(q, -8, t, "worry", 5, head=(4, 20 * math.sin(t * 1.4), 0))
    stroll(nl, q, -8, x * 0.78, 0.34, 0.14, 0.4)
    nl["lean"] = 8
    p = VA + V((0.05, 0.62, 0))
    you = squat(p, 62, 0.40, 22)
    you.update(face(t, [(0, "eek"), (2.4, "sad"), (4.0, "worry")], 1, look=(0.35, 0.1)), head=(0, 6, 0))
    for s, k in SIDES:
        hand(you, s, rel(p, 62, k * 0.14, 0.32, 0.78), (k, 0.2, -0.5), grip="grip")
    sl = SNOW + V((mix(10.5, 4.4, K.clamp(t / d) ** 1.2), -3.4, 0))
    if t < 2.85:
        c = mix(SNOW + V((-1.95, 0.62, 1.34)), SNOW + V((-1.72, 0.52, 1.28)), ss(t, 0, 2.8))
        return dict(F0, cam=(c, SNOW + V((1.9, -1.45, 1.0)), 23, 3.4, q + V((0, 0, 1.2))), cuts=(2.85,), you=you, nilo=nl, lidA=100, lidB=95, moundA=0, search=sl, L=dict(F0["L"], char=0))
    c = mix(p + V((0.95, -1.20, 1.06)), p + V((0.78, -1.02, 1.04)), ss(t, 2.85, d))
    return dict(F0, cam=(c, p + V((0.0, 0.1, 1.04)), 28, 2.2, p + V((0.1, -0.1, 1.05))), cuts=(2.85,), you=you, nilo=None, lidA=100, lidB=95, moundA=0, search=SNOW + V((7.0, -5.0, 0)), L=dict(F0["L"], char=5, charR=4 + 5 * ss(t, 3.4, d)))


def duck(t, d, say):  # but you lift your hand
    p = VA + V((0.05, 0.62, 0))
    up = ss(t, 0.45, 0.65)
    w = 0.5 + 0.5 * math.sin(t * 17)
    dn = ss(t, 1.62, 1.86)
    you = squat(p, 62, mix(0.40, 0.10, up) + 0.46 * ss(t, 1.9, 2.1), 14)
    you.update(face(t, [(0, "worry"), (0.4, "eek"), (3.3, "calm")], 1, look=(0.3, 0)), head=(-4, 4, 0))
    if t < 1.5:
        you["mouth"] = {"wow": 1}
    for s, k in SIDES:
        a = rel(p, 62, k * (0.40 + 0.05 * w), 0.30, 1.42 - 0.34 * w)
        b = rel(p, 62, k * 0.22, 0.34, 0.50)
        hand(you, s, mix(mix(rel(p, 62, k * 0.14, 0.32, 0.78), a, up), b, ss(t, 1.9, 2.1)), (k, 0.2, -0.3), (0, 0.9, -0.2), (0, 0, -1), grip="open")
    q = HB + V((-0.58, -2.38, 0))
    nl = squat(q, mix(-20, -62, ss(t, 0.7, 1.0)), 0.74 * dn, 6 + 44 * dn)
    nl.update(face(t, [(0, "worry"), (0.9, "wow"), (1.6, "eek")], 5, look=(-0.2, 0)), head=(-10 * dn, 0, 0))
    for s, k in SIDES:
        hand(nl, s, mix(rel(q, nl["yaw"], k * 0.26, 0.12, 0.86), rel(q, nl["yaw"], k * 0.17, 0.34, 0.66), dn), (k, 0.4, 0.2), (0, 0.4, 1) if dn > 0.5 else None, grip="relax")
    sw = mix(5.2, -7.0, K.clamp((t - 1.5) / 1.5))
    sl = SNOW + V((sw, -3.1, 0))
    if t < 1.55:
        c = mix(p + V((1.42, -1.85, 1.30)), p + V((1.25, -1.62, 1.32)), ss(t, 0, 1.5))
        return dict(F0, cam=(c, p + V((0.0, 0.1, 1.32)), 24, 2.6, p + V((0.1, -0.1, 1.2))), cuts=(1.55,), you=you, lidA=100, lidB=95, moundA=0, search=sl, L=dict(F0["L"], char=6, charR=5))
    c = mix(SNOW + V((0.62, -5.9, 1.02)), SNOW + V((0.52, -5.4, 0.98)), ss(t, 1.55, d))
    near = K.clamp(1.3 - abs(sw - 2.0) / 2.2)
    return dict(F0, cam=(c, SNOW + V((1.62, -1.2, 0.74)), 24, 5.0, q + V((0, 0, 0.8))), cuts=(1.55,), you=you, nilo=nl, lidA=100, lidB=95, moundA=0, search=sl, L=dict(F0["L"], char=2 + 5 * near, warm=40))


def helmet(t, d, say):  # two taps
    T1, T2 = 3.35, 3.78
    go = ss(t, 4.35, 5.5)
    q = HB + V((-0.42, -0.98, 0))
    if t > 4.3:
        q = mix(q, HB + V((0, -0.10, 0)), ss(t, 4.3, 4.8))
    z = -1.75 * ss(t, 4.75, 5.6)
    nl = man(q + V((0, 0, z)), -58, t, [(0, "worry"), (1.6, "calm"), (3.2, "smile")], 5, head=(0, 4, 0), look=(-0.05, 0))
    if t > 4.3 and t < 4.85:
        stroll(nl, q + V((0, 0, z)), -58, (t - 4.3) * 1.6, 0.3, 0.1, 0.2)
    lift = ss(t, 2.7, 3.15) * (1 - ss(t, 4.1, 4.4))
    kn = knocks(t, (T1, T2))
    hp = V(q) + V((0, 0, z)) + rel(FAR * 0, -58, -0.27 + 0.05 * kn, 0.17, 1.76 - 0.04 * kn)
    hand(nl, "R", mix(rel(q + V((0, 0, z)), -58, -0.27, 0.10, 0.84), hp, lift), (-1, 0.1, -0.1), (0.8, -0.1, 0.3) if lift > 0.5 else None, grip="grip")
    hand(nl, "L", rel(q + V((0, 0, z)), -58, 0.27, 0.10, 0.84), grip="relax")
    _ = go
    if t < 1.55:  # one looks at the other
        p = VA + V((0.05, 0.62, 0))
        you = man(p, 62, t, "worry", 1, look=(0.2, 0))
        rest(you)
        c = mix(SNOW + V((1.1, -5.2, 1.25)), SNOW + V((1.1, -4.4, 1.22)), ss(t, 0, 1.55))
        return dict(F0, cam=(c, SNOW + V((1.30, -0.4, 1.02)), 21, 5.0, SNOW + V((1.0, -0.6, 1.2))), cuts=(1.55,), you=you, nilo=nl, lidA=100, lidB=95, moundA=0, search=SNOW + V((-9, -13, 0)), L=dict(F0["L"], char=4))
    c = mix(q * 0 + HB + V((-1.45, -2.45, 1.42)), HB + V((-1.18, -2.10, 1.46)), ss(t, 1.55, 3.4))
    return dict(F0, cam=(c, HB + V((-0.36, -0.7, 1.52)), 25, 2.6, HB + V((-0.4, -0.95, 1.5))), cuts=(1.55,), nilo=nl, lidA=100, lidB=mix(95, 0, ss(t, 5.35, 5.6)), moundA=0, search=SNOW + V((-9 + t, -13, 0)), L=dict(F0["L"], char=6))


def itshim(t, d, say):  # and you understand
    p = VA + V((0.05, 0.62, 0))
    lift = ss(t, 1.5, 2.2)
    you = man(p, 40, t, [(0, "o"), (0.5, "wow"), (1.8, "sad")], 1, look=(0.25 * (1 - lift), 0), head=(4 * lift, 0, 4 * lift))
    hand(you, "R", mix(rel(p, 40, -0.27, 0.10, 0.84), rel(p, 40, -0.20, 0.08, 1.74), lift), (-1, 0.1, -0.1), (0.8, -0.1, 0.3) if lift > 0.5 else None, grip="relax")
    hand(you, "L", rel(p, 40, 0.27, 0.10, 0.84), grip="relax")
    c = mix(p + V((0.92, -1.22, 1.50)), p + V((0.66, -0.86, 1.56)), ss(t, 0, d))
    return dict(F0, cam=(c, p + V((0, 0, 1.55)), 27, 2.0, p + V((0.08, -0.1, 1.55))), you=you, lidA=100, lidB=0, moundA=0, search=SNOW + V((-10, -15, 0)), L=dict(F0["L"], char=6, charR=4))
