"""The silence, and the most important tin of the war."""

from film3d.bunker_largo.act4 import NW, cutcam, listen, nilo_pipe, sleeper, you_pipe
from film3d.bunker_largo.stage import *  # noqa: F403

D32 = dict(days=32, beets=10, pile=3, table=None)
MIDY, WBY = RM.MID / 2, RM.WB


def order(t, d, say):  # not one more knock
    ya, sa = V((-0.42, 1.40, 0)), V((0.44, 1.58, 0))
    fg = 0.5 + 0.5 * math.sin(t * 12)
    on = ss(t, 1.55, 1.75)
    sg = man(sa, -52, t, [(0, "firm"), (1.6, "angry")], 2, head=(4, 0, 0), speak=((1.8, 1.7),), lean=4 + 8 * on)
    hand(sg, "L", rel(sa, -52, 0.24, -0.02, 0.98), (0.9, -0.5, 0.0), grip="relax")
    hand(sg, "R", mix(rel(sa, -52, -0.24, 0.12, 0.86), rel(sa, -52, -0.12, 0.34, 1.34 + 0.07 * fg), on), (-0.9, 0.2, -0.5), (0, 0.6, 0.8), grip="point")
    you = man(ya, 56, t, "sad", 1, head=(10 + 6 * on, 0, 0))
    rest(you)
    c = mix(V((-0.05, -0.85, 1.38)), V((0.02, -0.45, 1.42)), ss(t, 0, d))
    return dict(D32, cam=(c, V((0.02, 1.6, 1.40)), 26, 3.0, V((0.2, 1.4, 1.5))), you=you, sarge=sg, L=dict(IN, char=7))


def noanswer(t, d, say):  # three knocks and nobody
    K0 = (0.45, 0.85, 1.25)
    nl, sb = nilo_pipe(t, [(0, "smile"), (2.4, "worry"), (4.2, "sad")], K0, look=(0.1, 0))
    rs = ss(t, 1.9, 2.4) * (1 - ss(t, 3.4, 4.1))  # your hand goes to the pipe, and comes back
    p0 = V((-0.42, RM.WA + 0.68, 0))
    you = man(p0, 26, t, [(0, "o"), (1.7, "sad")], 1, head=(4 + 10 * ss(t, 3.6, 4.2), 0, 0))
    hand(you, "R", mix(rel(p0, 26, -0.26, 0.10, 0.84), V((-0.82, RM.WA + 0.42, 1.40)), rs), (-0.6, 0.3, -0.7), grip="open" if rs > 0.4 else "relax")
    hand(you, "L", rel(p0, 26, 0.26, 0.10, 0.84), grip="relax")
    off = ss(t, 4.7, 5.3)
    c = mix(V((4.3, MIDY, 1.50)), V((3.7, MIDY, 1.50)), ss(t, 0, d))
    return dict(D32, days=33, cam=(c, V((-0.42, MIDY, 1.38)), 27, 5.0, V((-0.42, MIDY + 0.6, 1.45))), hold=0.0, cut=True, you=you, nilo=nl, spoonB=sb, blows=K0, flickB=1 - 0.75 * off,
                L=dict(NW, cold=1.0, keyW=26, coldW=60, lampB=0.75, keyB=38 * (1 - 0.6 * off), coldB=30, stove=1.0, front=430, frontlow=55, lamp2=0.4))  # fmt: skip


def nights(t, d, say):  # and the next, and the next, and the next
    n = d / 3.0
    i = min(2, int(t / n))
    u = t - i * n
    lamp = ss(u, 0.05, 0.12) * (1 - ss(u, n - 0.12, n - 0.04))
    K0 = tuple(q + 0.22 for q in (0.0, 0.26, 0.52))
    p0 = V((-0.62, WBY - 0.52, 0))
    if i == 0:
        nl, sb = nilo_pipe(u, "worry", K0)
    else:
        nl = man(p0, (0, 30, 64)[i], u + i, ("calm", "sad", "sad")[i], 5, base=sit(p0, (0, 30, 64)[i]), head=(8 * i, 0, 0))
        lap(nl)
        h = rel(p0, (0, 30, 64)[i], 0.16, 0.34, 0.70)
        hand(nl, "L", h, grip="grip")
        sb = (h, aim(V((0.3, -0.2, 1))))
    ya = V((-0.72, RM.WA + 0.58, 0))
    yy = (150, 110, 82)[i]
    you = man(ya, yy, u + i * 2, "sad", 1, base=sit(ya, yy), head=(10, 10, 0))
    lap(you)
    c = V((6.6, MIDY, 1.25))
    return dict(D32, days=34 + i * 2, beets=10 - i, cam=(c, V((0, MIDY, 1.02)), 27, 6.0, V((-0.5, MIDY + 0.8, 0.8))), hold=0.0, cuts=(n, 2 * n), cut=True, you=you, nilo=nl, spoonB=sb, blows=K0, flickB=lamp,
                L=dict(lamp=0.0, lamp2=0.28, keyW=16, coldW=70, cold=0.8, lampB=0.95, keyB=45 * lamp, coldB=36, stove=1.0, front=330 + 260 * lamp, frontlow=40 + 30 * lamp))  # fmt: skip


def tug(t, p, yaw, amp=1.0):
    """The mouse walking backwards and pulling."""
    st = abs(math.sin(t * 8))
    return dict(at=V(p) + V((0, 0, 0)), yaw=yaw, lean=-16 - 10 * st * amp, hat=True, bob=0.006 * st, arms=(-1.45, -1.45), head=(8, 0))


def parcel(t, d, say):  # something is coming through the wall
    x = K.clamp((t - 0.35) / 3.5)
    x += 0.018 * math.sin(t * 16)
    m0 = RM.MHOLE + V((-0.02, 0.10, 0))
    mp = m0 + V((-0.30 * x, 0.02 + 0.95 * x, 0))
    f = V((0.30, -0.95, 0)).normalized()
    cp = mp + f * 0.24
    ya = V((-0.35, -1.10, 0))
    see = ss(t, 2.7, 3.0)
    yaw = -math.degrees(math.atan2(-f.x, -f.y)) if False else math.degrees(math.atan2(f.x, -f.y))
    c = mix(V((0.02, -2.10, 0.24)), V((0.18, -1.62, 0.30)), ss(t, 0, d))
    sd = 0.12 * math.sin(t * 16)
    _ = (ya, see)
    return dict(D32, days=40, cam=(c, mix(RM.MHOLE + V((-0.05, 0.1, 0.14)), mp + V((0.05, 0, 0.14)), ss(t, 0.6, 2.6)), 27, 2.6, cp + V((0, 0, 0.12))), mouse=tug(t, mp, yaw), t2=(cp, 0.3 + sd), ribB=(cp, 0.3 + sd), L=dict(lamp=0.4, lamp2=0.9, keyW=70, coldW=60, key=0.15), free=(V((0.2, -2.1, 0.9)), 6))


def peach(t, d, say):  # syrup, and a blue bow
    ya = V((-0.35, -0.95, 0))
    ln = ss(t, 0.1, 1.6)
    you = man(ya, 12, t, [(0, "o"), (0.9, "wow"), (1.9, "smile")], 1, head=(14, 0, 4), look=(0, -0.55), lean=6)
    tn = rel(ya, 12, 0.0, 0.36, 1.10)
    a = 0.25 + 0.5 * ss(t, 0.3, 2.8)
    for s, k in SIDES:
        hand(you, s, tn + rel(FAR * 0, 12, k * 0.105, -0.01, 0.06), (k * 0.8, 0.2, -0.6), (-k * 0.35, 1, 0.1), grip="relax")
    c = mix(rel(ya, 12, 0.12, 1.85, 1.42), rel(ya, 12, 0.05, 1.50, 1.40), ln)
    return dict(D32, days=40, cam=(c, rel(ya, 12, 0, 0.12, 1.40), 28, 2.2, mix(tn + V((0, 0, 0.1)), rel(ya, 12, 0, 0.15, 1.5), ss(t, 1.75, 2.1))), you=you, t2=(tn, 0.2 + a), ribB=(tn, 0.2 + a), mouse=dict(on="you", yaw=12, hat=True, arms=(-1.2, -1.2)), L=dict(IN, char=7, keyW=60, lamp2=1.1))


def s_sarge(t, d, say):  # peach, beetroot, peach
    # "El sargento mira el melocotón" 0.2-1.6 · "Mira la remolacha" 1.8-2.7 · "Vuelve a mirar el melocotón" 2.9-4.5
    sa = V((0.0, 1.55, 0))
    a = ss(t, 1.72, 1.92) - ss(t, 2.78, 2.98)
    sg = man(sa, 0, t, [(0, "firm"), (1.8, "yuck"), (3.0, "firm"), (4.0, "yum")], 2, head=(6, mix(24, -24, a), 0), look=(mix(0.55, -0.55, a), -0.35))
    tp, tb = V((0.30, 1.18, 1.12)), V((-0.30, 1.18, 1.12))
    dn = 0.10 * ss(t, 3.6, 4.4)
    up = V((0, 0, 0.06 * ss(t, 3.1, 4.2)))
    hand(sg, "L", tp + up + V((0.09, 0.05, 0.05)), (0.8, 0.2, -0.6), (-0.5, 1, 0.1), grip="relax")
    hand(sg, "R", tb - V((0, 0, dn)) + V((-0.09, 0.05, 0.05)), (-0.8, 0.2, -0.6), (0.5, 1, 0.1), grip="relax")
    c = mix(V((0.0, -0.62, 1.44)), V((0.03, 0.02, 1.44)), ss(t, 0, d))
    return dict(D32, days=40, cam=(c, V((0.0, 1.5, 1.40)), 27, 2.6, V((0, 1.35, 1.5))), sarge=sg, t2=(tp + up, 0.1), ribB=(tp + up, 0.1), t1=(tb - V((0, 0, dn)), -0.1), mouse=dict(on="sarge", yaw=mix(20, -20, a), hat=True, arms=(-0.4, -0.4)), L=dict(IN, char=7))


def bow(t, d, say):  # a red one
    if t < 2.0:  # the big fingers and the ribbon
        sa = V((0.05, 1.70, 0))
        sg = man(sa, 4, t, [(0, "think")], 2, base=sit(sa, 4), head=(18, 0, 6 * math.sin(t * 3)), look=(0, -0.6))
        tn = rel(sa, 4, 0, 0.42, 0.56)
        w = 0.02 * math.sin(t * 14)
        for s, k in SIDES:
            hand(sg, s, tn + V((k * (0.09 + w), 0.01, 0.17 - w)), (k * 0.9, 0.2, -0.3), (-k * 0.6, 0.8, -0.3), grip="grip")
        c = mix(V((0.42, -0.02, 0.98)), V((0.24, 0.18, 0.96)), ss(t, 0, 2))
        return dict(D32, days=40, cam=(c, V((0.05, 1.5, 0.80)), 27, 2.6, V((0.05, 1.3, 0.8))), cuts=(2.0,), sarge=sg, t1=(tn, 0.0), ribR=(tn, 0.0), mouse=dict(at=V((0.46, 1.12, 0)), yaw=-50, hat=True, arms=(-0.4, -0.4), head=(-12, 0)), L=dict(IN, char=6))
    u = t - 2.0  # and off he goes, pushing
    x = K.clamp(u / 2.9)
    x += 0.012 * math.sin(t * 17)
    a, b = V((0.35, -1.35, 0)), RM.MHOLE + V((0, -0.35, 0))
    cp = mix(a, b, x)
    f = (b - a).normalized()
    mp = cp - f * 0.17
    yaw = math.degrees(math.atan2(f.x, -f.y))
    c = mix(V((-0.32, -1.72, 0.26)), V((0.12, -2.35, 0.22)), ss(u, 0, 3))
    return dict(D32, days=40, cam=(c, mix(cp + V((0.05, -0.1, 0.12)), RM.MHOLE + V((-0.05, 0, 0.12)), ss(u, 0.5, 2.6)), 25, 2.8, cp + V((0, 0, 0.1))), cuts=(2.0,), t1=(cp, 0.3) if x < 0.985 else None, ribR=(cp, 0.3) if x < 0.985 else None,
                mouse=dict(at=mp, yaw=yaw, lean=22, hat=True, bob=0.012 * abs(math.sin(t * 17)), arms=(-1.5, -1.5)), L=dict(lamp=0.4, lamp2=1.0, keyW=80, coldW=60, key=0.15), free=(V((0.2, -2.1, 0.9)), 6))  # fmt: skip


def trade(t, d, say):  # one goes, one comes
    n = 1.6
    i, u = int(t / n), (t % n) / n
    go = i % 2 == 0
    x = 1.02
    y0, y1 = RM.WA + 1.55, WBY - 1.55
    y = mix(y0, y1, u) if go else mix(y1, y0, u)
    s = -1 if go else 1
    cp = V((x, y, 0))
    ms = dict(at=cp - V((0, s * 0.17, 0)), yaw=0 if go else 180, lean=22, hat=True, bob=0.012 * abs(math.sin(t * 19)), arms=(-1.5, -1.5))
    ya, sa, na = V((-0.42, -1.72, 0)), V((-0.32, -0.72, 0)), V((-0.42, WBY - 1.45, 0))
    ch = 0.5 + 0.5 * math.sin(t * 11)
    you, sg, nl = (man(p, w, t, "yum", q, base=sit(p, w), head=(-2 - 4 * ch, 0, 5 * math.sin(t * 2 + q))) for p, w, q in ((ya, 78, 1), (sa, 84, 2), (na, 100, 5)))
    tins = {}
    for p, w, key, k0, sp in ((you, 78, "t2", 0.0, "spoon"), (sg, 84, None, 0.5, None), (nl, 100, "t1", 0.8, "spoonB")):
        r0 = p["root"]
        p["mouth"] = {"grin": 0.6 * ch, "smile": 1 - 0.6 * ch}
        tn = rel(r0, w, 0.10, 0.34, 0.58)
        hand(p, "L", tn + rel(FAR * 0, w, 0.09, -0.03, 0.05), (0.8, 0.2, -0.5), (-0.4, 1, 0.1), grip="relax")
        up = ss(math.sin(t * 4.2 + k0 * 6), 0.0, 0.7)
        h = mix(rel(r0, w, -0.10, 0.42, 0.74), rel(r0, w, -0.20, 0.34, 0.66), up)
        hand(p, "R", h, (-1, 0.2, -0.3), grip="grip")
        if key:
            tins[key] = (tn, 1.2)
        if sp:
            tins[sp] = (h, aim(rel(FAR * 0, w, 0.8, -0.1, 0.5)))
    tins["t3" if go else "can"] = None
    c = mix(V((5.4, MIDY, 0.92)), V((7.4, MIDY, 1.20)), ss(t, 0, d))
    load = dict(t3=(cp, 0.4), ribR=(cp, 0.4)) if go else dict(ribB=(cp, 0.4))
    out = dict(D32, days=48, cam=(c, V((0.0, MIDY, mix(0.72, 0.95, ss(t, 0, d)))), 26, 6.0, V((0.2, MIDY, 0.5))), hold=0.0, cut=True, you=you, sarge=sg, nilo=nl, mouse=ms, L=dict(SIDE, front=1100, frontlow=170))
    out.update({k: v for k, v in tins.items() if v})
    out.update(load)
    if not go:
        out["t4"] = (cp, 0.4)
    return out


_ = (NW, cutcam, listen, sleeper, you_pipe)
