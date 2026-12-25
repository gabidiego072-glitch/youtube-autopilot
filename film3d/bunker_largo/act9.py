"""Days seventy-six to ninety-nine: one bunker, and four friends."""

from film3d.bunker_largo.act7 import BEAT, dancer
from film3d.bunker_largo.stage import *  # noqa: F403

MIDY, WBY, HO = RM.MID / 2, RM.WB, RM.HOLE
ONE = dict(wall=3, beets=8, pile=4, table=None, beard=2, plant=(0, 0, 1), tomato=0.3)
SD9 = dict(SIDE, breach=0)


def flat(x=0.0, y=0.0, z=0.0):
    """A rotation as a quaternion, from degrees: what cards and drawings use."""
    return K.Euler([math.radians(a) for a in (x, y, z)]).to_quaternion()


def one(t, d, say):  # through the hole in the wall, as if it had always been a door
    w = K.clamp(t / 2.9)
    np_ = V((-0.20, mix(WBY - 1.30, RM.WA + 0.42, w), 0))
    nl = man(np_, 180 - 60 * ss(t, 2.7, 3.2), t, [(0, "smile"), (1.6, "grin")], 5, head=(0, -24 * ss(t, 0.4, 0.9), 0))
    if w < 1:
        stroll(nl, np_, 180, w * 1.9, 0.38, 0.09, 0.2)
        nl["yaw"] = 180
    tn = rel(np_, nl["yaw"], 0.0, 0.34, 1.05)
    for s, k in SIDES:
        hand(nl, s, tn + rel(FAR * 0, nl["yaw"], k * 0.12, 0.0, 0.04), (k * 0.8, 0.2, -0.6), (-k * 0.4, 1, 0.1), grip="relax")
    ya, sa = V((-0.45, RM.WA + 1.45, 0)), V((-0.40, RM.WA + 2.35, 0))
    wv = math.sin(t * 12)
    you = man(ya, 58, t, "joy", 1, base=sit(ya, 58), head=(-4, -18, 0))
    hand(you, "R", rel(ya, 58, -0.42, 0.14, 1.02 + 0.03 * wv), (-0.8, 0.2, -0.6), (-0.3 * wv, 0, 1), grip="open")
    hand(you, "L", rel(ya, 58, 0.2, 0.34, 0.54), grip="relax")
    sg = man(sa, 66, t, "calm", 2, base=sit(sa, 66), head=(0, -14, 0))
    lap(sg)
    c = mix(V((5.2, MIDY - 0.3, 1.25)), V((7.6, MIDY + 0.1, 1.55)), ss(t, 0, d))
    return dict(ONE, days=76, cam=(c, mix(V((0, MIDY - 0.1, 1.15)), V((0, MIDY + 0.1, 1.28)), ss(t, 0, d)), 27, 6.0, V((-0.2, MIDY + 0.4, 1.1))), hold=0.0, cut=True, you=you, sarge=sg, nilo=nl, t2=(tn, 0.3), ribB=(tn, 0.3), mouse=dict(on="nilo", yaw=nl["yaw"] - 60, hat=True, arms=(-2.4, -2.4)), L=SD9)


def cards(t, d, say):  # he hates mornings, and he cheats
    CT = 2.02
    if t < CT:  # a pot, a spoon, and somebody who does not wake up
        na, sa = V((-0.42, 1.35, 0)), V((0.52, 1.62, 0))
        K0 = (0.35, 0.70, 1.05, 1.40, 1.75)
        hit = max(math.exp(-(t - q) * 9) if t >= q else 0 for q in K0)
        nl = man(na, 14, t, "sleep", 5, base=bench(na, 14), head=(14 - 2 * hit, 0, 18), roll=9)
        nl["lid"] = 1.0
        nl["mouth"] = {"o": 0.5 + 0.4 * math.sin(t * 3)}
        lap(nl, 0.62, 0.24)
        sg = man(sa, -42, t, "angry", 2, head=(6, 0, 0))
        pt = rel(sa, -42, 0.14, 0.42, 1.18)
        hand(sg, "L", pt + rel(FAR * 0, -42, 0.13, -0.05, 0.02), (0.8, 0.3, -0.5), grip="grip")
        kn = knocks(t, K0)
        h = mix(rel(sa, -42, -0.34, 0.36, 1.34), rel(sa, -42, -0.10, 0.40, 1.24), kn)
        hand(sg, "R", h, (-0.8, 0.2, -0.5), grip="grip")
        c = mix(V((0.02, -0.75, 1.22)), V((0.02, -0.52, 1.24)), ss(t, 0, CT))
        return dict(ONE, days=81, cam=(c, V((0.05, 1.6, 1.16)), 26, 3.0, V((0, 1.4, 1.2))), cuts=(CT,), nilo=nl, sarge=sg, stool=(na + V((0, 0.02, 0)), 0.3), can=(pt - V((0, 0, 0.08)), 0.3), spoon=(h, aim(rel(FAR * 0, -42, 0.9, 0.1, -0.1))), mouse=dict(on="nilo", yaw=30, hat=True, arms=(-2.4 + 0.5 * math.sin(t * 14), -2.4 + 0.5 * math.cos(t * 14))), L=dict(IN, char=7))
    u = t - CT
    T0 = R.TABLE + V((-0.62, 0.20, 0))
    na, ya = T0 + V((-0.10, 0.62, 0)), T0 + V((-1.02, 0.16, 0))
    nl = man(na, -4, t, [(0, "calm"), (CT + 0.55, "smirk"), (CT + 1.9, "grin")], 5, base=bench(na, -4), head=(4, 14 * math.sin(u * 3.2) * (u < 1.0), 0), look=(0.75 * math.sin(u * 3.4) * (u < 1.6), -0.1))
    fan = rel(na, -4, 0.13, 0.36, 1.00)
    hand(nl, "L", fan + V((0.0, 0.03, -0.06)), (0.8, 0.2, -0.6), (-0.4, 0.3, 1), grip="relax")
    pk = ss(u, 0.75, 1.05)
    out = ss(u, 1.25, 1.60)
    hb = mix(rel(na, -4, -0.22, 0.32, 0.86), rel(na, -4, -0.24, 0.02, 1.52), pk)  # under the brim of the helmet
    hb = mix(hb, fan + V((-0.08, 0.02, 0.0)), out)
    hand(nl, "R", hb, (-0.9, 0.1, -0.3), (0.3, 0.1, 1) if pk > 0.4 else None, grip="relax")
    qs = [(fan + V((0.034 * (j - 2), -0.012 - 0.004 * j, 0.03 - 0.006 * abs(j - 2))), flat(0, -14 * (j - 2), 176)) for j in range(5)]
    qs.append((hb + V((0.02, -0.03, 0.06)), flat(0, 12, 176)) if u > 1.0 else (FAR, flat()))
    for j, (x, y, a) in enumerate(((-0.12, -0.10, 20), (0.05, -0.14, -35), (0.18, -0.02, 70), (-0.02, 0.02, 5), (-0.30, 0.02, 50))):
        qs.append((T0 + V((x, y, 0.783 + 0.002 * j)), flat(-90, 0, a)))
    you = man(ya, 66, t, [(0, "think"), (CT + 1.5, "sus")], 1, base=bench(ya, 66), head=(6, 0, 0), look=(0.35, -0.1))
    f2 = rel(ya, 66, 0.0, 0.36, 0.98)
    for s, k in SIDES:
        hand(you, s, f2 + rel(FAR * 0, 66, k * 0.07, -0.03, -0.05), (k * 0.8, 0.2, -0.6), (-k * 0.3, 0.3, 1), grip="relax")
    qs += [(f2 + rel(FAR * 0, 66, 0.03 * (j - 1), 0.004 * j, 0.03), flat(0, -14 * (j - 1), 66)) for j in range(3)]
    c = mix(T0 + V((-0.42, -1.72, 1.26)), T0 + V((-0.34, -1.40, 1.26)), ss(t, CT, d))
    return dict(ONE, days=81, cam=(c, T0 + V((-0.42, 0.5, 1.10)), 26, 3.0, na + V((0, -0.2, 1.2))), cuts=(CT,), table=T0, noradio=True, nilo=nl, you=you, cards=qs, stool=(na + V((0, 0.02, 0)), 0.3), mouse=dict(on="you", yaw=60, hat=True, arms=(-0.3, -2.6 * ss(u, 1.3, 1.6)), head=(0, 0)), L=dict(IN, char=7))


def drawing(t, d, say):  # two pockets, and the same house
    na, ya = V((-0.40, 1.30, 0)), V((0.40, 1.30, 0))
    a, b = ss(t, 0.15, 0.7), ss(t, 2.35, 2.95)
    tn = ss(t, 3.2, 3.5)
    nl = man(na, 8, t, [(0, "calm"), (0.8, "smile"), (3.0, "o"), (3.7, "smile")], 5, base=sit(na, 8), head=(6 - 4 * tn, 26 * tn, 0), look=(0.35 * tn, -0.35 * (1 - tn)))
    you = man(ya, -8, t, [(0, "smile"), (1.6, "o"), (2.6, "sad"), (3.6, "smile")], 1, base=sit(ya, -8), head=(4, -26 * mix(ss(t, 0.7, 1.0) * (1 - ss(t, 2.2, 2.5)), 1, tn), 0), look=(-0.4 * ss(t, 0.7, 1.0) * (1 - ss(t, 2.2, 2.5)), -0.3 * (1 - tn)))
    P1 = mix(rel(na, 8, 0.02, 0.22, 0.42), rel(na, 8, -0.02, 0.42, 0.60), a)
    P2 = mix(rel(ya, -8, 0.0, 0.22, 0.42), rel(ya, -8, 0.02, 0.42, 0.60), b)
    for p, pp, yw in ((nl, P1, 8), (you, P2, -8)):
        for s, k in SIDES:
            hand(p, s, pp + rel(FAR * 0, yw, k * 0.125, -0.025, -0.03), (k * 0.8, 0.2, -0.6), (-k * 0.3, 0.5, 0.6), grip="relax")
    if b < 0.02:
        lap(you)
    qs = [(P1, flat(-12, 0, 8)) if a > 0.05 else (FAR, flat()), (P2, flat(-12, 0, -8)) if b > 0.05 else (FAR, flat())]
    c = mix(V((-0.22, -0.52, 0.98)), V((0.0, -0.38, 0.96)), ss(t, 1.8, 3.2))
    g = mix(V((-0.26, 1.3, 0.86)), V((0.0, 1.3, 0.87)), ss(t, 1.8, 3.2))
    return dict(ONE, days=84, cam=(c, g, 27, 2.6, V((0, 0.95, 0.75))), nilo=nl, you=you, papers=qs, lant=(V((0.0, 1.62, 0)), 0.3), lantw=0.6, L=dict(IN, lamp=0.55, key=0.8, cold=0.7, char=6))


def football(t, d, say):  # the final of the world
    KI, GO, CT = 0.75, 1.45, 2.65
    if t < CT:
        ya, na, sa = V((0.10, RM.WA + 1.55, 0)), V((0.12, WBY - 1.62, 0)), V((-1.05, RM.WA + 1.05, 0))
        run = ss(t, 0.05, KI)
        yp = ya + V((0, 0.55 * (1 - run), 0))
        you = man(yp, 0, t, [(0, "firm"), (KI, "eek"), (GO + 0.1, "joy")], 1, lean=8)
        stroll(you, yp, 0, run * 0.9, 0.4, 0.12, 0.7)
        sw = seg(t, (KI - 0.28, 0), (KI - 0.12, -1), (KI + 0.10, 1), (KI + 0.5, 0))
        if t > KI - 0.28:
            you["feet"] = {"L": (rel(yp, 0, 0.13, 0, 0), 0), "R": (rel(yp, 0, -0.08, 0.42 * sw, 0.10 + 0.16 * abs(sw)), 20 * sw)}
        both(you, lambda k: (k * 0.42, 0.10 * k * sw, 1.10), "relax")
        if t > GO:
            hp = abs(math.sin((t - GO) * 8))
            you["root"] = yp + V((0, 0, 0.16 * hp))
            you["feet"] = {s: (rel(you["root"], 0, k * 0.14, 0, 0), 12 * hp) for s, k in SIDES}
            both(you, lambda k: (k * 0.40, 0.12, 1.80, (k * 0.2, 0, 1)), "open")
        u = K.clamp((t - KI) / (GO - KI))
        ball = mix(V((0.10, RM.WA + 1.28, 0.12)), V((0.62, WBY - 1.75, 1.15)), u) + V((0, 0, 1.05 * 4 * u * (1 - u) * 0.62))
        if t < KI:
            ball = V((0.10, RM.WA + 1.28, 0.12))
        if t > GO:
            v = t - GO
            ball = V((0.62, WBY - 1.75 - 0.9 * v, max(0.11, 1.15 - 4.9 * v * v)))
        jp = K.clamp((t - GO + 0.38) / 0.75)
        nr = na + V((-0.42 * K.ss(jp, 0, 0.8), 0, 0.28 * 4 * jp * (1 - jp)))
        nl = man(nr, 176, t, [(0, "firm"), (KI + 0.2, "eek"), (GO + 0.3, "o"), (GO + 0.9, "smile")], 5, roll=26 * math.sin(math.pi * K.clamp(jp)), crouch=0.10 * (1 - jp))
        nl["feet"] = {s: (rel(nr, 176, k * 0.2, 0, 0), 0) for s, k in SIDES}
        both(nl, lambda k: (k * 0.45 + 0.2 * jp, 0.25, 1.15 + 0.55 * jp, (0.3, 0.2, 1)), "open")
        sg = man(sa, 40, t, [(0, "firm"), (GO, "wow"), (GO + 0.5, "joy")], 2, head=(0, -30 * u, 0))
        fold(sg) if t < GO else both(sg, lambda k: (k * 0.40, 0.12, 1.78 + 0.06 * math.sin(t * 14), (k * 0.2, 0, 1)), "open")
        y = mix(RM.WA + 1.1, WBY - 1.2, ss(t, KI - 0.1, GO + 0.1))
        c = V((4.9, mix(RM.WA + 0.4, WBY - 0.7, ss(t, KI - 0.1, GO + 0.15)), 1.35))
        return dict(ONE, days=88, cam=(c, V((0, y, 1.12)), 26, 5.0, V((0.1, y, 1.0))), hold=0.0, cuts=(CT,), cut=True, you=you, nilo=nl, sarge=sg, sock=(ball, (t * 9, t * 6, 0)), t1=(V((-0.45, WBY - 1.95, 0)), 0.2), t3=(V((0.95, WBY - 1.95, 0)), 0.8), L=SD9)
    u = t - CT
    hop = abs(math.sin(math.pi * t / BEAT))
    A = V((0.0, 1.25, 0))
    you, sg = dancer(t, A + V((-0.42, 0, 0)), 18, 1, 0, "joy", 1), dancer(t + 0.1, A + V((0.42, 0.25, 0)), -14, -1, 0, "joy", 2)
    c = mix(V((0.05, -1.62, 1.26)), V((0.02, -1.35, 1.34)), ss(u, 0, 2.2))
    bl = V((0.02, 0.92, 1.84 + 0.26 * hop))
    return dict(ONE, days=88, cam=(c, V((0.0, 1.3, 1.46)), 25, 3.2, V((0, 1.2, 1.4))), hold=0.0, cuts=(CT,), you=you, sarge=sg, sock=(bl, (t * 5, t * 4, 0)), mouse=dict(on="sarge", yaw=0, hat=True, arms=(-2.6, -2.6), bob=0.05 * hop), conf=False, party=0.8, partyb=0.5 + 0.5 * math.cos(math.pi * t / BEAT), L=dict(IN, char=7))


def confetti(t, d, say):  # what is all this?
    CT = 2.75
    if t < CT:
        w = K.clamp((t - 0.15) / 1.9)
        mp = mix(RM.MHOLE + V((-0.02, 0.02, 0)), RM.MHOLE + V((-0.50, 0.78, 0)), w)
        st = abs(math.sin(t * 9)) * (w < 1)
        sk = 14 * math.sin(t * 34) * ss(t, 2.15, 2.25) * (1 - ss(t, 2.6, 2.7))
        c = mix(RM.MHOLE + V((-0.95, 1.55, 0.22)), RM.MHOLE + V((-0.88, 1.42, 0.20)), ss(t, 0, CT))
        return dict(ONE, days=92, wall=3, cam=(c, mix(RM.MHOLE + V((-0.05, 0, 0.12)), mp + V((0, 0, 0.13)), ss(t, 0.2, 1.4)), 28, 2.4, mp + V((0, 0, 0.12))), cuts=(CT,), mouse=dict(at=mp, yaw=146 + sk, hat=True, bob=0.014 * st, arms=(-0.4 + 0.5 * math.sin(t * 9) * (w < 1), -0.4 - 0.5 * math.sin(t * 9) * (w < 1)), head=(-6, 0)), conf=True, L=dict(lamp=0.6, lamp2=1.1, keyW=90, coldW=60, key=0.15), free=(RM.MHOLE + V((-1.3, 1.5, 0.7)), 7))
    # three faces that bend over him
    ps = {}
    for nm, x, y, yaw, md, s_ in (("you", 0.0, 0.62, 0, "wow", 1), ("sarge", 0.62, 0.72, -22, "sus", 2), ("nilo", -0.62, 0.72, 22, "o", 5)):
        a = V((x, y, 0))
        dn = ss(t, CT - 0.1, CT + 0.45)
        p = man(a, yaw, t, [(0, md), (CT + 1.5, "think")], s_, lean=30 * dn, crouch=0.10, head=(8 * dn, 0, 8 * math.sin(t * 1.6 + x * 3)), look=(0, -0.25))
        rest(p, 0.70, 0.26, 0.22)
        ps[nm] = p
    pin = V((0.10, 0.06, mix(0.86, 1.06, ss(t, CT + 0.7, CT + 1.2))))
    hand(ps["you"], "R", pin + V((-0.03, 0.06, -0.02)), (-0.8, 0.2, -0.5), (0.2, 1, 0.3), grip="grip")
    c = V((0.0, -0.95, 0.42))
    return dict(ONE, days=92, cam=(c, V((0.0, 0.55, 1.22)), 24, 2.8, V((0, 0.3, 1.35))), cuts=(CT,), **ps, mouse=dict(at=V((0.0, -0.22, 0.42)), yaw=180, hat=True, arms=(-0.6, -0.6)), conf=True, L=dict(IN, char=7, charR=4))


def s_flower(t, d, say):  # cut this very morning
    CT = 2.30
    if t < CT:
        w = K.clamp((t - 0.05) / 1.5)
        mp = mix(RM.MHOLE + V((-0.10, 0.12, 0)), RM.MHOLE + V((-0.52, 0.80, 0)), w)
        st = abs(math.sin(t * 9)) * (w < 1)
        up = ss(t, 1.55, 1.85)
        f = V((math.sin(math.radians(146)), -math.cos(math.radians(146)), 0))
        c = mix(RM.MHOLE + V((-0.98, 1.60, 0.26)), RM.MHOLE + V((-0.92, 1.46, 0.24)), ss(t, 0, CT))
        return dict(ONE, days=95, cam=(c, mix(RM.MHOLE + V((-0.05, 0, 0.16)), mp + V((0, 0, 0.17)), ss(t, 0.1, 1.2)), 28, 2.4, mp + V((0, 0, 0.14))), cuts=(CT,), mouse=dict(at=mp, yaw=146, hat=True, bob=0.014 * st, arms=(-1.3 - 0.6 * up, -1.3 - 0.6 * up), head=(-10 * up, 0)), flower=(mp + f * 0.075 + V((0, 0, 0.055 + 0.05 * up + 0.014 * st)), (0.12, 0.05 * math.sin(t * 9), math.radians(146))), L=dict(lamp=0.6, lamp2=1.1, keyW=90, coldW=60, key=0.15), free=(RM.MHOLE + V((-1.3, 1.5, 0.7)), 7))
    ya, sa, na = V((0.0, 1.25, 0)), V((0.66, 1.62, 0)), V((-0.66, 1.62, 0))
    sn = ss(t, CT + 0.25, CT + 0.75) * (1 - ss(t, CT + 1.35, CT + 1.7))
    fl = mix(rel(ya, 0, 0.05, 0.42, 1.02), rel(ya, 0, 0.02, 0.34, 1.20), sn)
    you = man(ya, 0, t, [(0, "calm"), (CT + 0.5, "yum"), (CT + 1.6, "o"), (CT + 2.3, "think")], 1, head=(10 * sn, 0, 0), look=(0.05, -0.35 + 0.25 * sn))
    you["look"] = (0.05, -0.35) if t < CT + 2.2 else (0.4, 0.5)
    hand(you, "R", fl + V((-0.02, 0.03, 0.0)), (-0.8, 0.2, -0.6), (0.2, 1, 0.2), grip="grip")
    hand(you, "L", rel(ya, 0, 0.26, 0.10, 0.84), grip="relax")
    sg = man(sa, -24, t, [(0, "sus"), (CT + 1.7, "o")], 2, head=(6, 0, 0), look=(-0.4, -0.3))
    nl = man(na, 24, t, [(0, "o"), (CT + 1.7, "smile")], 5, head=(6, 0, 0), look=(0.4, -0.3))
    rest(sg), rest(nl)
    c = mix(V((0.06, -1.05, 1.40)), V((0.03, -0.62, 1.40)), ss(t, CT, d))
    return dict(ONE, days=95, cam=(c, V((0.0, 1.2, 1.40)), 27, 2.6, V((0.0, 0.92, 1.42))), cuts=(CT,), you=you, sarge=sg, nilo=nl, flower=(fl, (0.10, 0, 0.1)), mouse=dict(on="you", yaw=0, hat=True, arms=(-0.4, -0.4)), L=dict(IN, char=7))
