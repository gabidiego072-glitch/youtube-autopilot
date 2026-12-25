"""Day five: a tin is missing, two suspects, and a thief with whiskers."""

from film3d.bunker_largo.stage import *  # noqa: F403

T14 = dict(days=5, tins=14, gap=8, table=None)
MHA = RM.MHOLE + V((0, 0.10, 0))  # his front door


def count(t, d, say):  # seen from inside the shelf, through the tins
    o = ss(t, 2.35, 2.55)
    ya = V((1.54, 1.88, 0))
    n = K.clamp(t / 2.2) * 6
    bob = abs(math.sin(math.pi * n)) * (1 - o)
    you = man(ya, 182, t, [(0, "calm"), (2.4, "wow")], 1, head=(-2 + 4 * bob, mix(-16 + 5.5 * n, 0, o), 0), look=(mix(-0.5 + 0.17 * n, 0.25, o), 0.1), lean=8 + 5 * o)
    you["mouth"] = {"o": 0.8 * bob, "smile": 1 - 0.8 * bob} if o < 0.3 else you["mouth"]
    hand(you, "R", mix(V((1.22 + 0.10 * n, 2.62, 1.40 + 0.03 * bob)), rel(ya, 182, -0.34, 0.22, 1.18), o), (-0.8, 0.0, -0.8), (0, 1, 0) if o < 0.5 else (-0.3, 0, 1), grip="point" if o < 0.5 else "open")
    hand(you, "L", rel(ya, 182, 0.27, 0.12, 0.84), grip="relax")
    c = mix(V((1.66, 3.98, 1.36)), V((1.56, 3.80, 1.35)), ss(t, 0, d))
    return dict(T14, cam=(c, V((1.55, 2.0, 1.47)), 24, 3.6, V((1.54, 2.1, 1.5))), you=you, tins=15, gap=7, noback=True, free=(c + V((0.22, -0.10, 0.22)), 7), L=dict(lamp=1.2, lamp2=1.2, key=0.5, cold=0.6, char=9, keyW=70, coldW=30), hold=0.004)


def stare(t, d, say):  # a duel
    ya, sa = V((-0.72, 1.72, 0)), V((0.72, 1.72, 0))
    lean = 14 * ss(t, 2.75, d)
    you = man(ya, 88, t, "sus", 1, look=(0.05, 0), lean=lean)
    sg = man(sa, -88, t, "sus", 2, look=(-0.05, 0), lean=lean)
    fold(you), fold(sg)
    base = dict(T14, you=you, sarge=sg, cuts=(1.32, 2.68), swing=4 * math.sin(t * 1.6))
    if t < 1.32:
        c = rel(ya, 88, 0.10, 1.10 - 0.12 * t, 1.60)
        return dict(base, cam=(c, rel(ya, 88, 0.0, 0.0, 1.60), 34, 2.4, rel(ya, 88, 0, 0.16, 1.6)), sarge=None, L=dict(IN, char=6))
    if t < 2.68:
        c = rel(sa, -88, -0.10, 1.10 - 0.12 * (t - 1.32), 1.60)
        return dict(base, cam=(c, rel(sa, -88, 0.0, 0.0, 1.60), 34, 2.4, rel(sa, -88, 0, 0.16, 1.6)), you=None, L=dict(IN, char=6))
    c = mix(V((0.05, -0.75, 1.30)), V((0.05, -0.30, 1.42)), ss(t, 2.68, d))
    return dict(base, cam=(c, V((0.05, 1.7, 1.38)), 27, 3.0, V((0.05, 1.6, 1.5))), L=dict(IN, char=7), swing=8 * math.sin(t * 1.8))


NIGHT = dict(L=dict(lamp=0.0, lamp2=0.05, key=0.03, cold=1.5, coldW=35, char=0), days=5, table=None, tins=14, gap=8)


def two_asleep(t, one=(0, 0), other=(0, 0)):
    """Both sitting on the floor against the bunk, pretending. one/other: how open the left and the right eye are."""
    ya, sa = V((-0.78, 2.32, 0)), V((-0.78, 1.52, 0))
    br = 0.5 + 0.5 * math.sin(t * 1.9)
    you = man(ya, 82, t, "sleep", 1, base=sit(ya, 82), head=(12 - 3 * br, 6, 12))
    sg = man(sa, 98, t, "sleep", 2, base=sit(sa, 98), head=(14 - 3 * br, -6, -10))
    for p, o in ((you, one), (sg, other)):
        p["lid"] = (1 - o[0], 1 - o[1])
        p["mouth"] = {"o": 0.5 * br, "rest": 1 - 0.5 * br} if max(o) < 0.3 else {"smirk": 1}
        lap(p, 0.50, 0.34)
    return you, sg


def sleep(t, d, say):  # one eye each
    a = ss(t, 0.75, 0.9) * (1 - ss(t, 1.75, 1.85))
    b = ss(t, 1.95, 2.1) * (1 - ss(t, 2.75, 2.85))
    e = ss(t, 3.05, 3.15)
    you, sg = two_asleep(t, (max(0.0, e), 0.85 * max(a, e)), (0.85 * max(b, e), e))
    you["look"], sg["look"] = (-0.9 * a - 0.5 * e, 0), (0.9 * b + 0.5 * e, 0)
    c = mix(V((1.62, 1.92, 0.98)), V((1.18, 1.92, 0.92)), ss(t, 0, d))
    return dict(NIGHT, cam=(c, V((-0.78, 1.92, 0.88)), 27, 2.4, V((-0.55, 1.92, 0.95))), you=you, sarge=sg, L=dict(NIGHT["L"], cold=2.2, char=3.2, charR=12))


def cangoes(t, d, say):  # three in the morning
    you, sg = two_asleep(t, (0, 0), (0, 0))
    for p, a in ((you, 2.0), (sg, 2.35)):
        o = ss(t, a, a + 0.12)
        p["lid"], p["wide"], p["look"] = 1 - o, 0.8 * o, (0.5 * o, -0.5 * o)
        if o > 0.4:
            p["mouth"] = {"o": 1}
        p["head"] = (mix(13, 4, o), p["head"][1] + 14 * o, p["head"][2] * (1 - o))
    st = abs(math.sin(t * 9.5))
    x = K.clamp((t - 0.45) / (d - 0.5))
    x += 0.012 * math.sin(t * 19)
    cp = mix(V((1.22, 2.15, 0)), V((0.72, 0.18, 0)), x)
    ms = dict(at=cp + V((0.05, 0.215, 0.0)), yaw=-14, lean=62, bob=0.006 * st, arms=(-1.9, -1.9), head=(-20, 0))
    c = mix(V((0.78, -0.42, 0.13)), V((0.42, -0.72, 0.17)), ss(t, 0, d))
    return dict(NIGHT, cam=(c, cp + V((mix(-0.45, -0.80, ss(t, 0, d)), 1.0, 0.34)), 25, 2.4, mix(cp + V((0, 0, 0.1)), V((-0.6, 1.9, 0.9)), 0.35)), you=you, sarge=sg, can=(cp + V((0, 0, 0.020 * st)), (0.10 * math.sin(t * 9.5), 0.05, 0.3)), mouse=ms, free=(V((1.3, 0.0, 1.3)), 16), L=dict(NIGHT["L"], cold=3.4, charR=9, keyW=14))


def thief(t, d, say):  # caught in the light
    on = ss(t, 0.32, 0.40)
    mp = V((0.52, 0.62, 0))
    ya, sa = V((0.12, 1.50, 0)), V((0.92, 1.52, 0))
    you, sg = squat(ya, 12, 0.50, 30), squat(sa, -12, 0.50, 30)
    you.update(face(t, [(0, "sus"), (0.55, "wow"), (2.6, "smile")], 1, look=(0.1, -0.6)), head=(4, 8, 3))
    sg.update(face(t, [(0, "angry"), (0.6, "o"), (2.9, "smirk")], 2, look=(-0.1, -0.6)), head=(4, -8, -3))
    ln = V((0.50, 1.02, 0.46 + 0.02 * math.sin(t * 2)))
    hand(you, "L", ln + V((-0.02, 0.05, 0.29)), (0.7, 0.2, 0.3), (0.3, 1, -0.1), grip="grip")
    hand(you, "R", rel(ya, 12, -0.25, 0.32, 0.55), grip="relax")
    for s, k in SIDES:
        hand(sg, s, rel(sa, -12, k * 0.22, 0.34, 0.42), grip="relax")
    fr = ss(t, 0.35, 0.45)
    wh = fr * 0.5 * math.sin(t * 34)
    hop = 0.03 * math.sin(math.pi * K.clamp((t - 0.35) / 0.18))
    ms = dict(at=mp + V((0, 0, hop)), yaw=mix(-60, 0, fr), lean=16 * (1 - fr), head=(-6 * fr, 14 * math.sin(t * 2.2) * ss(t, 1.4, 1.6) + wh), arms=(mix(-1.5, -2.7, fr * (1 - ss(t, 2.3, 2.5))) + 0.0, mix(-1.5, -2.7, fr * (1 - ss(t, 2.3, 2.5)))))
    c = mix(V((0.42, -0.72, 0.13)), V((0.48, -0.42, 0.13)), ss(t, 0.3, d))
    return dict(NIGHT, cam=(c, V((0.52, 1.0, mix(0.40, 0.50, ss(t, 0.5, 1.4)))), 20, 4.0, mp + V((0, 0, 0.12))), you=you, sarge=sg, mouse=ms, can=(mp + V((-0.13, 0.02, 0)), (0, 0, 0.2)), lant=(ln, 0) if on > 0.1 else None, lantw=1.5 * on, L=dict(NIGHT["L"], char=2.2 * on, key=0.03 + 0.10 * on))


def trap(t, d, say):  # it cannot fail
    P0 = V((0.12, 0.72, 0))
    cut, drop = 2.75, 4.02
    edge = V((0.12, 0.40, 0))
    if t < cut:
        sa = V((0.86, 1.22, 0))
        pr = ss(t, 1.45, 1.7)
        sg = squat(sa, -58, mix(0.42, 0.26, pr), mix(26, 8, pr))
        sg.update(face(t, [(0, "think"), (1.5, "grin")], 2, look=(0, -0.5 * (1 - pr))), head=(6 - 10 * pr, 6 * (1 - pr) - 30 * pr, 0))
        place = mix(P0 + V((0.40, 0.35, 0.40)), edge + V((0.03, 0.10, 0.46)), ss(t, 0.2, 1.1))
        hand(sg, "R", mix(place, rel(sa, -58, -0.18, 0.34, 0.90), pr), (-0.6, 0.4, -0.4), grip="grip")
        hand(sg, "L", mix(P0 + V((0.36, 0.20, 0.46)), rel(sa, -58, 0.18, 0.34, 0.92), pr), (0.7, 0.2, 0.0), grip="grip" if pr < 0.5 else "relax")
        ya = V((-0.72, 1.52, 0))
        you = man(ya, 34, t, [(0, "sus"), (1.6, "smirk")], 1, head=(8, 8 + 10 * pr, 0), look=(0.1, -0.2))
        fold(you)
        tr = (P0, V((0, -0.0, 0)), (-0.72, 0, 0), ((0, -0.30, 0), (0, 0, 0)))
        c = mix(V((-0.40, -2.15, 0.52)), V((-0.16, -1.95, 0.56)), ss(t, 0, cut))
        return dict(cam=(c, V((0.10, 1.1, 0.84)), 25, 3.2, V((0.3, 0.9, 0.7))), cuts=(cut,), you=you, sarge=sg, trap=trapbox(P0, -0.72, 0), bait=(P0 + V((0, -0.16, 0)), 0.3), days=6, tins=13, table=None, L=dict(IN, char=6))
    u = t - cut  # the mouse walks in, takes the cheese and walks out; the sergeant wants to know why
    q = drop - cut
    sa = V((0.70, 1.28, 0))
    inn = ss(u, 0.62, 1.18)
    bend = squat(sa, -52, mix(0.36, 0.44, inn), mix(20, 34, inn))
    sg = dict(bend)
    dz = ss(u, q + 0.55, q + 1.0)
    sg.update(face(t, [(0, "sus"), (cut + 0.6, "o"), (drop + 0.1, "eek")], 2, look=(0, -0.4)), head=(10 * inn, 0, 0))
    sp = V((0.42, 0.98, 0))
    sg = squat(mix(sa, sp, inn), mix(-52, -30, inn), mix(0.36, 0.46, inn), mix(20, 30, inn))
    sg.update(face(t, [(0, "sus"), (cut + 0.6, "o"), (drop + 0.1, "eek")], 2, look=(0, -0.4)), head=(6 + 8 * inn, 0, 0))
    for s, k in SIDES:
        hand(sg, s, rel(sg["root"], sg["yaw"], k * 0.24, 0.30, 0.42) + V((0, 0, 0.0)), grip="relax")
    ya = V((-0.72, 1.52, 0))
    lau = ss(t, drop + 0.3, drop + 0.5)
    you = man(ya, 34, t, [(0, "sus"), (cut + 0.2, "o"), (drop + 0.35, "joy")], 1, head=(6 - 12 * lau + 4 * lau * math.sin(t * 13), 16, 0), look=(0.2, -0.4 * (1 - lau)), lean=8 * lau * math.sin(t * 13) * 0.4)
    hand(you, "L", rel(ya, 34, 0.12, 0.27, 1.02), grip="relax"), hand(you, "R", rel(ya, 34, -0.12, 0.27, 0.98), grip="relax")
    m1 = mix(P0 + V((0.0, -0.10, 0)), V((-0.42, 0.20, 0)), K.clamp(u / 0.75))
    top = ss(u, q + 0.35, q + 0.7)
    fall = K.clamp((u - q) / 0.13) ** 2
    hdp = rel(sg["root"], sg["yaw"], 0, 0.30, 1.02)
    if fall > 0:
        tb = trapbox(mix(P0, V((hdp.x, hdp.y, 0)), fall), 0, 0, z=mix(0.60, 0.80, fall), stick=None, rot=(0.10, 0.12 * math.sin((u - q) * 16) * math.exp(-(u - q) * 3), 0.2))
    else:
        tb = trapbox(P0, -0.72, 0)
    seat = V((hdp.x, hdp.y, 0.80 + 0.53))
    jp = V((-0.42, 0.20, 0))
    on = u > q + 0.4
    ms = dict(at=seat if on else mix(m1, jp, 0), yaw=mix(-60, -20, on), arms=(-1.35, -1.35), head=(8 * abs(math.sin(t * 15)) * on, 0), bob=0.008 * abs(math.sin(t * 16)) * (u < 0.75))
    bt = (ms["at"] + V((0.0, -0.085, 0.085)), 0.2)
    c = mix(V((-0.10, -2.05, 0.50)), V((0.06, -1.65, 0.86)), ss(u, 0.2, 2.6))
    return dict(cam=(c + shake(t, drop, 0.03), mix(V((0.0, 0.9, 0.78)), V((0.05, 1.1, 0.98)), ss(u, 0.5, 1.6)), 25, 3.2, V((0.3, 0.75, 0.8))), cuts=(cut,), you=you, sarge=sg, mouse=ms, trap=tb, bait=bt, days=6, tins=13, table=None, L=dict(IN, char=7))


def trapbox(p, tilt, yaw, z=0.0, stick=True, rot=None):
    """The box leaning on its back edge (tilt) over the point p, and the stick that holds it."""
    if rot is None:
        piv = V((0, 0.35, 0))
        q = K.Euler((tilt, 0, 0)).to_matrix()
        o = piv - q @ piv
        rot = (tilt, 0, yaw)
        st = (V((0.0, -0.34, 0)), (0, 0, 0))
        return (p, o, rot, st)
    return (p, V((0, 0, z)), rot, (V((0.5, -0.5, -2)), (0, 0, 0)))


def corporal(t, d, say):  # a helmet his size
    give = ss(t, 0.35, 1.05)
    sal = ss(t, 2.35, 2.55)
    T0 = RM.R.TABLE + V((0, 0, 0.775))
    mp = T0 + V((-0.16, -0.12, 0))
    ya, sa = V((0.98, 2.42, 0)), V((1.68, 2.34, 0))
    ha = 0
    you = man(ya, 6, t, [(0, "smirk"), (1.0, "grin")], 1, head=(8 - 8 * sal, 8, 0), look=(0.1, -0.6 * (1 - sal)), lean=16 * (1 - sal))
    sg = man(sa, -12, t, [(0, "sus"), (1.3, "smirk"), (2.6, "firm")], 2, head=(8 - 10 * sal, -8, 0), look=(-0.2, -0.6 * (1 - sal)), lean=14 * (1 - sal))
    head = mp + V((0, 0, 0.190))
    hm = mix(T0 + V((-0.02, 0.35, 0.42)), head, give)
    for p, r0, y0 in ((you, ya, 6), (sg, sa, -12)):
        up = rel(r0, y0, -0.20, 0.12, 1.69)
        hand(p, "L", rel(r0, y0, 0.27, 0.10, 0.80), grip="relax")
        hand(p, "R", mix(rel(r0, y0, -0.22, 0.30, 0.94), up, sal), (-1, 0.1, -0.1) if sal > 0.4 else None, (0.75, -0.25, 0.55) if sal > 0.4 else None, (0.2, -0.9, -0.3) if sal > 0.4 else None, grip="flat" if False else "open" if sal > 0.4 else "relax")
    if t < 1.5:
        hand(you, "R", hm + V((-0.045, 0.02, 0.055)), (-0.8, 0.2, 0.2), (0.4, 1, -0.6), grip="grip")
    on = t > 1.08
    jump = 0.05 * math.sin(math.pi * K.clamp((t - 1.5) / 0.22)) + 0.04 * math.sin(math.pi * K.clamp((t - 1.75) / 0.2))
    ms = dict(at=mp + V((0, 0, jump)), yaw=0, hat=on, helm=None if on else hm, head=(-10 * (1 - sal) * (1 - on), 0), arms=(-0.3, mix(-0.3, -2.55, sal)))
    c = mix(V((1.10, -0.25, 1.14)), V((1.22, 0.05, 1.12)), ss(t, 0.2, 1.6))
    c = mix(c, V((1.18, -0.20, 1.18)), ss(t, 2.0, 2.8))
    return dict(cam=(c, mix(V((1.28, 1.7, 1.24)), V((1.32, 1.9, 1.27)), ss(t, 1.9, 2.8)), 23, 3.4, mp + V((0, 0.1, 0.12))), you=you, sarge=sg, mouse=ms, noradio=True, days=7, tins=12, L=dict(IN, char=5))


def hole(t, d, say):  # watch where he goes
    x = ss(t, 0.0, 2.75)
    p = mix(V((0.70, -0.55, 0)), RM.MHOLE + V((0, 0.34, 0)), x)
    lk = ss(t, 2.75, 2.95) * (1 - ss(t, 3.35, 3.5))
    go = ss(t, 3.45, 3.95)
    p = mix(p, RM.MHOLE + V((0, -0.16, 0)), go)
    st = abs(math.sin(t * 17)) * (1 - ss(t, 2.7, 2.8) + go)
    h = math.degrees(math.atan2(0.45, 2.5))
    ms = dict(at=p, yaw=mix(h, 0, ss(t, 2.4, 2.8)) - 165 * lk, hat=True, lean=16 * (1 - lk), bob=0.012 * st, arms=(-0.4 + 0.5 * math.sin(t * 17), mix(-0.4 - 0.5 * math.sin(t * 17), -2.6, lk)))
    c = mix(V((0.52, 0.42, 0.34)), V((0.70, -2.25, 0.20)), ss(t, 0, 2.9))
    return dict(cam=(c, mix(V((0.80, -1.8, 0.16)), RM.MHOLE + V((-0.05, 0, 0.12)), ss(t, 0.3, 2.6)), 25, 3.0, p + V((0, 0, 0.1))), mouse=ms, wall=0, days=7, tins=12, L=dict(lamp=0.5, lamp2=1.0, keyW=70, coldW=45, key=0.2, char=0))
