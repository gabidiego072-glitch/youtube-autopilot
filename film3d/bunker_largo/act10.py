"""Day one hundred: three knocks on the door, a girl, a war that ended long ago, and a pipe in a bedroom."""

from film3d.bunker_largo.act9 import flat
from film3d.bunker_largo.stage import *  # noqa: F403

DAY = dict(days=99, beets=15, pile=0, draw=3, plant=(0, 0, 1), tomato=0.9, beard=3, table=None, wall=3)
SWAP = dict(you="blue", nilo="green", sarge="pot")
DUSK = dict(lamp=0.6, lamp2=0.7, keyW=55, coldW=60, key=0.2, cold=0.3, lampB=0.8, keyB=45, stove=1.0)
GOLDEN = dict(lamp=0.35, lamp2=0.5, keyW=26, coldW=40, key=0.1, lampB=0.7, keyB=30, stove=1.0)
YP, SP, NP = V((0.42, 1.05, 0)), V((1.08, 0.80, 0)), V((-0.24, 0.80, 0))  # the three of them in front of the door
SUN = dict(sun=2.9, outF=60, char=4)


def trio(t, moods, looks=((0, 0),) * 3, heads=((0, 0, 0),) * 3, speak=(), **kw):
    """You, the sergeant and Nilo standing side by side, looking at the door."""
    out = {}
    for nm, p, yaw, sd, md, lk, hd in zip(("you", "sarge", "nilo"), (YP, SP, NP), (176, 188, 166), (1, 2, 5), moods, looks, heads, strict=True):
        q = man(p, yaw, t, md, sd, head=hd, look=lk, speak=speak if nm == "sarge" else ())
        rest(q)
        out[nm] = q
    out.update(kw)
    return out


def again(t, d, say):  # nobody was expecting anybody
    KN = (2.45, 2.85, 3.25)
    st = sum((shake(t, q, 0.012) for q in KN), V((0, 0, 0)))
    up = ss(t, 2.50, 2.72)
    T0 = V((0.42, 0.55, 0))
    spots = (("you", V((-0.52, 0.10, 0)), 140, 1), ("sarge", V((1.18, 0.10, 0)), -140, 2), ("nilo", V((0.36, -0.62, 0)), 180, 5))
    ps, qs = {}, []
    for nm, p, yaw, sd in spots:
        q = man(p, yaw, t, [(0, {"you": "smile", "sarge": "firm", "nilo": "smirk"}[nm]), (2.5, "eek"), (3.5, "worry")], sd, base=sit(p, yaw), head=(8 * (1 - up) - 8 * up, {"you": 24, "sarge": -24, "nilo": 0}[nm] * up, 0), look=(0, -0.4 * (1 - up) + 0.3 * up))
        f = rel(p, yaw, 0, 0.38, 0.60 - 0.12 * up)
        for s, k in SIDES:
            hand(q, s, f + rel(FAR * 0, yaw, k * 0.08, -0.03, -0.05), (k * 0.8, 0.2, -0.6), (-k * 0.3, 0.3, 1), grip="relax")
        qs += [(f + rel(FAR * 0, yaw, 0.032 * (j - 1), 0.004 * j, 0.03), flat(0, -14 * (j - 1), yaw + 180)) for j in range(3)]
        ps[nm] = q
    for j, (x, y, a) in enumerate(((-0.10, -0.42, 20), (0.06, -0.50, -35), (0.18, -0.36, 70), (0.0, -0.30, 5))):
        qs.append((T0 + V((x, y, 0.012 + 0.002 * j)), flat(-90, 0, a)))
    c = mix(V((0.55, 2.62, 1.42)), V((0.45, 2.25, 1.24)), ss(t, 0, d)) + st
    return dict(DAY, cam=(c, V((0.30, -0.6, 0.78)) + st * 0.5, 24, 3.4, V((0.3, 0.0, 0.9))), **ps, cards=qs, mouse=dict(at=V((0.95, 0.75, 0)), yaw=150 + 30 * up, hat=True, arms=(-0.4 - 2.2 * up, -0.4 - 2.2 * up)), swing2=2.5 * math.sin(t * 2.2), L=dict(DUSK, char=8, charR=5), free=(V((0.4, 1.3, 1.9)), 10))


def s_both(t, d, say):  # whoever it is, somebody loses
    k = ss(t, 2.05, 2.75)
    ps = trio(t, ([(0, "worry"), (2.4, "eek"), (4.0, "sad")], [(0, "firm"), (2.6, "worry")], [(0, "worry"), (1.0, "sad"), (3.0, "worry")]), looks=((-0.5 * (1 - k) + 0.1, 0), (-0.3 * (1 - k), 0), (0.45 * ss(t, 1.0, 1.3), 0)), heads=((0, 16 * (1 - k), 0), (0, 10 * (1 - k), 0), (4, -10 * ss(t, 1.0, 1.3), 0)))
    gr = ss(t, 3.4, 3.9)  # a hand on the shoulder
    hand(ps["nilo"], "L" if False else "R", mix(rel(NP, 166, -0.27, 0.08, 0.80), YP + V((-0.24, 0.02, 1.32)), gr), (-0.6, 0.6, -0.4), (0, 0, -1) if gr > 0.5 else None, grip="relax")
    c = mix(mix(V((-0.30, 2.62, 1.55)), V((-0.32, 2.42, 1.55)), ss(t, 0, 2.1)), mix(V((0.86, 2.62, 1.52)), V((0.74, 2.50, 1.52)), ss(t, 2.7, d)), k)
    g = mix(V((-0.30, 0.8, 1.50)), V((0.72, 0.9, 1.44)), k)
    return dict(DAY, cam=(c, g, mix(29, 26, k), 2.6, g + V((0, 0.1, 0.1))), **ps, mouse=dict(on="you", yaw=176, hat=True, arms=(-2.5, -2.5)), L=dict(DUSK, char=8, charR=5))


def swap(t, d, say):  # hats
    C1, C2, C3, C4 = 1.05, 1.95, 2.85, 3.75
    CU = (C1, C2, C3, C4)
    if t < C1:  # three hands go up at the same time
        up = ss(t, 0.35, 0.8)
        ps = trio(t, ("firm", "firm", "firm"), looks=((0.2, 0), (0.4, 0), (-0.4, 0)))
        for nm, p, yaw in (("you", YP, 176), ("sarge", SP, 188), ("nilo", NP, 166)):
            for s, k in SIDES:
                hand(ps[nm], s, mix(rel(p, yaw, k * 0.27, 0.08, 0.80), rel(p, yaw, k * 0.33, 0.06, 1.76), up), (k, 0.1, -0.2), (-k * 0.3, 0, 1) if up > 0.5 else None, grip="relax")
        return dict(DAY, cam=(V((0.42, 3.02, 1.42)), V((0.42, 0.9, 1.34)), 23, 3.2, V((0.42, 1.0, 1.5))), cuts=CU, **ps, L=dict(DUSK, char=7, charR=7), free=(V((0.4, 2.2, 2.2)), 9))
    if t < C4:
        i = 0 if t < C2 else 1 if t < C3 else 2
        nm, p, yaw, sd, md = (("you", YP, 176, 1, "firm"), ("nilo", NP, 166, 5, "grin"), ("sarge", SP, 188, 2, "firm"))[i]
        u = t - CU[i]
        dn = ss(u, 0.0, 0.22)
        q = man(p, yaw, t, [(0, md), (CU[i] + 0.45, ("smile", "joy", "sus")[i])], sd, head=(6 * (1 - dn) + 5 * math.exp(-8 * max(0, u - 0.2)) * (u > 0.2), 0, 0), look=(0, 0.5 * (1 - ss(u, 0.3, 0.5))))
        for s, k in SIDES:
            hand(q, s, rel(p, yaw, k * (0.30 + 0.03 * math.sin(u * 16) * (i == 1)), 0.09, 1.74 + 0.10 * (1 - dn)), (k, 0.1, -0.2), (-k * 0.3, 0, 1), grip="relax")
        if i == 2 and u > 0.42:  # and he taps on the pot
            kn = knocks(u, (0.62,))
            hand(q, "R", rel(p, yaw, -0.36 + 0.10 * kn, 0.12, 1.80 - 0.03 * kn), (-1, 0.1, -0.1), (0.8, 0, 0.3), grip="grip")
            hand(q, "L", rel(p, yaw, 0.27, 0.08, 0.80), grip="relax")
        c = rel(p, yaw, 0.12, 1.42 - 0.14 * u, 1.58)
        return dict(DAY, cam=(c, rel(p, yaw, 0, 0, 1.58), 29, 2.4, rel(p, yaw, 0, 0.15, 1.6)), cuts=CU, hats=SWAP, **{nm: q}, L=dict(DUSK, char=8, charR=4))
    ps = trio(t, ("firm", "firm", "firm"))
    c = mix(V((0.42, 2.80, 1.38)), V((0.42, 2.62, 1.40)), ss(t, C4, d))
    return dict(DAY, cam=(c, V((0.42, 0.9, 1.45)), 20, 3.2, V((0.42, 1.0, 1.5))), cuts=CU, hats=SWAP, **ps, mouse=dict(on="sarge", yaw=180, hat=True, arms=(-0.4, -0.4)), L=dict(DUSK, char=7, charR=7), free=(V((0.4, 2.2, 2.2)), 9))


def light(t, d, say):  # the wheel, the door, the gold
    CT = 1.42
    if t < CT:
        p = V((0.42, 2.16, 0))
        w = 4.2 * ss(t, 0.15, CT + 0.2)
        you = man(p, 174, t, "firm", 1, lean=8)
        hub = V((0.53, 2.93, 1.18))
        for s, k in SIDES:
            q = 0.8 * math.sin(w) + (0 if k < 0 else math.pi)
            hand(you, s, hub + V((-0.19 * math.cos(q), -0.03, 0.19 * math.sin(q))), (k * 0.8, 0.5, -0.5), grip="grip")
        c = mix(V((1.55, 1.05, 1.62)), V((1.45, 1.20, 1.58)), ss(t, 0, CT))
        return dict(DAY, cam=(c, V((0.42, 2.50, 1.46)), 25, 2.4, hub), cuts=(CT,), hats=SWAP, you=you, wheel=w, L=dict(DUSK, lamp=0.9, key=0.8, char=11, charR=8), free=(V((1.0, 1.2, 2.2)), 16))
    u = t - CT
    op = ss(u, 0.10, 1.9)
    sh = 1 - ss(u, 2.0, 2.6)
    ps = trio(t, ([(0, "worry"), (CT + 1.0, "eek"), (CT + 2.3, "o")],) * 3)
    for nm, p, yaw in (("you", YP, 176), ("sarge", SP, 188), ("nilo", NP, 166)):
        g = ss(u, 0.45, 0.85) * sh
        hand(ps[nm], "R", mix(rel(p, yaw, -0.27, 0.08, 0.80), rel(p, yaw, -0.05, 0.36, 1.68), g), (-1, 0.2, -0.2), (0.6, 0.1, 0.8) if g > 0.4 else None, grip="open")
        ps[nm]["lid"] = max(ps[nm]["lid"], 0.75 * g)
        ps[nm]["squint"] = g
        ps[nm]["head"] = (ps[nm]["head"][0] + 6 * g, ps[nm]["head"][1], ps[nm]["head"][2])
    c = mix(V((0.42, 2.86, 1.36)), V((0.42, 2.62, 1.42)), ss(u, 0, 3))
    return dict(DAY, cam=(c, V((0.42, 0.9, 1.45)), 20, 3.2, V((0.42, 1.0, 1.5))), cuts=(CT,), hats=SWAP, **ps, door=100 * op, noback=False, mouse=dict(on="sarge", yaw=180, hat=True, arms=(-0.4, -0.4)), L=dict(GOLDEN, gold=170 * op, char=2, charR=2), free=(V((0.45, 3.0, 2.0)), 11 * op))


def kid(t, p, yaw, mood, speak=(), head=(0, 0, 0), look=None, hips=True, **kw):
    """The girl: her hands on her hips unless the shot says something else."""
    q = man(p, yaw, t, mood, 7, head=head, look=look, speak=speak, **kw)
    if hips:
        for s, k in SIDES:
            hand(q, s, rel(p, yaw, k * 0.17, 0.02, 0.50), (k, -0.3, 0.05), (-k, 0.2, -0.2), grip="relax")
    return q


GP = E + V((0.02, -1.55, 0.02))


def girl(t, d, say):  # not an army
    k = ss(t, 0.0, 1.5)
    tp = 14 * max(0, math.sin(t * 11)) * (t > 1.7)
    g = kid(t, GP, 180, [(0, "angry")], head=(-14, 0, 0), look=(0, 0.15))
    g["feet"] = {"L": (rel(GP, 180, 0.075, 0.0, 0), 0), "R": (rel(GP, 180, -0.085, 0.05, 0), -tp)}
    c = mix(E + V((0.05, 1.35, 1.46)), E + V((0.03, 0.42, 1.14)), 1 - (1 - K.clamp(t / 2.6)) ** 2.4)
    return dict(cam=(c, mix(E + V((0.02, -4.0, 1.25)), GP + V((0, 0, 0.94)), k), mix(24, 27, k), 3.4, mix(E + V((0, -4, 1)), GP + V((0, 0.1, 0.9)), ss(t, 0.2, 1.0))), girl=g, out="peace", basket=(GP + V((-0.42, 0.10, 0)), 0.4), L=dict(SUN, char=3))


def mouse(t, d, say):  # I want him back
    a = ss(t, 0.95, 1.15)
    p = GP + V((0, 0.35, 0))
    g = kid(t, p, 180, "angry", speak=((0.2, 2.0),), head=(-16, 5 * math.sin(t * 5), 0), look=(0.05, 0.2), lean=4 * a)
    hand(g, "R", mix(rel(p, 180, -0.17, 0.02, 0.50), rel(p, 180, -0.10, 0.34, 0.72 + 0.03 * math.sin(t * 13)), a), (-0.8, 0.2, -0.6), (0, 0.9, 0.2) if a > 0.5 else (1, 0.2, -0.2), (0, 0, 1) if a > 0.5 else None, grip="open" if a > 0.5 else "relax")
    c = mix(E + V((0.18, 0.72, 1.18)), E + V((0.13, 0.50, 1.16)), ss(t, 0, d))
    return dict(cam=(c, p + V((0, 0, 0.96)), 27, 2.6, p + V((0, 0.15, 0.95))), girl=g, out="peace", basket=(p + V((-0.45, -0.1, 0)), 0.4), L=dict(SUN, char=2.5))


def warwhat(t, d, say):  # and the sergeant asks the only thing he can think of
    lk = ss(t, 0.35, 0.55) * (1 - ss(t, 1.0, 1.25))
    ps = trio(t, ([(0, "o"), (1.6, "worry")], [(0, "o"), (1.2, "worry")], [(0, "o"), (1.6, "worry")]), looks=((-0.5 * lk, -0.2), (0.5 * lk, -0.25), (0.5 * lk, -0.2)), speak=((1.4, 0.75),))
    c = mix(V((0.62, 2.72, 1.34)), V((0.82, 2.34, 1.44)), ss(t, 0.7, d))
    return dict(DAY, cam=(c, mix(V((0.46, 0.9, 1.46)), V((0.84, 0.9, 1.52)), ss(t, 0.7, d)), 23, 3.0, V((0.8, 1.0, 1.5))), hats=SWAP, **ps, door=100, mouse=dict(on="sarge", yaw=180, hat=True, arms=(-0.4, -0.4)), L=dict(GOLDEN, gold=150, char=2, charR=3), free=(V((0.45, 3.0, 2.0)), 9))


def over(t, d, say):  # what war?
    p = GP + V((0, 0.35, 0))
    a, b = ss(t, 0.2, 0.45) * (1 - ss(t, 1.15, 1.4)), ss(t, 1.35, 1.6)
    g = kid(t, p, 180, [(0, "angry"), (0.3, "sus"), (1.3, "wow"), (3.0, "firm")], speak=((0.3, 0.85), (1.45, 1.6)), head=(-14, 10 * math.sin(t * 7) * a, 0), look=(0, 0.3))
    for s, k in SIDES:
        h = mix(rel(p, 180, k * 0.17, 0.02, 0.50), rel(p, 180, k * 0.36, 0.14, 0.72), a)
        h = mix(h, rel(p, 180, k * 0.33, 0.12, 0.90 + 0.05 * math.sin(t * 12)), b)
        hand(g, s, h, (k, 0.1, -0.5), (k * 0.6, 0.5, 0.3) if a > 0.4 or b > 0.4 else (-k, 0.2, -0.2), (0, 0, 1) if a > 0.4 or b > 0.4 else None, grip="open" if a > 0.4 or b > 0.4 else "relax")
    c = mix(E + V((-0.14, 0.72, 1.16)), E + V((-0.06, 0.45, 1.14)), ss(t, 0, d))
    return dict(cam=(c, p + V((0, 0, 0.96)), 27, 2.6, p + V((0, 0.15, 0.95))), girl=g, out="peace", basket=(p + V((-0.45, -0.1, 0)), 0.4), L=dict(SUN, char=2.5))


NIGHT = dict(moon=0.8, rim=0, warm=0)
FW = [((-7, -24, 9.5), 0, 3.4), ((6, -27, 12), 0, 4.2), ((0, -22, 8), 0, 3.0), ((-11, -29, 13), 0, 4.0), ((11, -25, 9), 0, 3.2), ((-3, -28, 13.5), 0, 4.6), ((4, -21, 7), 0, 2.6), ((-14, -23, 7.5), 0, 2.8)]


def fireworks(t, d, say):  # they were not bombs
    CT = 4.22
    if t < CT:  # that night, near the ground: flashes, and the earth that jumps
        at = [(0.35, (3.5, -3.0, 4.0)), (1.05, (-4.5, -6.0, 5.0)), (1.75, (1.0, -2.5, 5.0)), (2.35, (-2.0, -5.0, 4.0)), (2.95, (4.5, -5.0, 4.5)), (3.45, (-3.0, -3.0, 4.0))]
        sk = sum((shake(t, q, 0.045) for q, _ in at), V((0, 0, 0)))
        rise = ss(t, 3.0, CT)
        c = mix(SNOW + V((-1.2, 2.6, 0.55)), SNOW + V((-0.9, 2.0, 0.62)), ss(t, 0, CT)) + sk
        g = mix(SNOW + V((-1.6, -4.0, 0.42)), SNOW + V((-0.8, -8.0, 2.2)), rise) + sk * 0.5
        lit = max((math.exp(-(t - q) * 4) if t >= q else 0) for q, _ in at)
        return dict(cam=(c, g, 23, 4.0, SNOW + V((-2.4, 0.2, 0.3))), cuts=(CT,), field=True, spring=True, lidA=3 * lit, lidB=2 * lit, fw=[(SNOW + V(p), q, 0.02) for q, p in at], puff=None, L=dict(NIGHT, warm=320 * lit, rim=60 * lit))
    u = t - CT
    T = (-0.05, 0.10, 0.30, 0.62, 0.95, 1.30, 1.75, 2.15)
    bursts = [(SNOW + V(p), CT + q, 1.35 * z) for (p, _, z), q in zip(FW, T, strict=True)]
    pulse = max((math.exp(-(u - q) * 2.6) if u >= q else 0) for q in T)
    c = mix(SNOW + V((-0.4, 4.0, 1.05)), SNOW + V((0.3, 3.2, 1.5)), ss(u, 0, 3.8))
    g = mix(SNOW + V((-0.5, -18, 6.2)), SNOW + V((0, -18, 7.2)), ss(u, 0, 3.8))
    return dict(cam=(c, g, 20, 8.0, SNOW + V((0, -18, 6))), cuts=(CT,), field=True, spring=True, fw=bursts, rain=SNOW + V((0, 0, 0)), L=dict(NIGHT, warm=70 + 130 * pulse, rim=90 * pulse))


def clues(t, d, say):  # the only one who knew
    CT = 2.55
    if t < CT:
        p = GP + V((0, 0.35, 0))
        st = p + V((-0.30, 0.42, 0.62))  # her open hand
        g = kid(t, p, 172, [(0, "smile")], head=(6, 14, 0), look=(-0.4, -0.35))
        hand(g, "R", st + V((0.02, -0.02, -0.05)), (-0.8, 0.2, -0.6), (0, 1, 0), (0, 0, 1), grip="open")
        hop = abs(math.sin(t * 8))
        c = mix(E + V((-0.46, 0.92, 0.92)), E + V((-0.40, 0.72, 0.90)), ss(t, 0, CT))
        return dict(cam=(c, p + V((-0.18, 0.2, 0.80)), 30, 2.2, st + V((0, 0, 0.12))), cuts=(CT,), girl=g, out="peace", mouse=dict(at=st, yaw=176 + 16 * math.sin(t * 4), hat=True, bob=0.02 * hop, arms=(-0.4, -2.6)), conf=True, flower=(st + V((-0.055, 0.03, 0.05)), (0.1, -0.15, 3.1)), L=dict(SUN, char=2.5))
    dn = ss(t, CT + 0.7, CT + 1.2)
    ps = trio(t, ([(0, "o"), (CT + 0.8, "sad")], [(0, "wow"), (CT + 0.8, "yuck")], [(0, "o"), (CT + 0.8, "worry")]), looks=((0, -0.2), (-0.4 * dn, -0.2), (0.4 * dn, -0.2)), heads=((10 * dn, 0, 0), (12 * dn, 0, 0), (12 * dn, 0, 0)))
    hand(ps["sarge"], "R", mix(rel(SP, 188, -0.27, 0.08, 0.80), rel(SP, 188, -0.04, 0.30, 1.62), dn), (-1, 0.2, -0.2), (0.6, 0.0, 0.8) if dn > 0.4 else None, grip="open")
    c = mix(V((0.42, 2.80, 1.40)), V((0.42, 2.58, 1.42)), ss(t, CT, d))
    return dict(DAY, cam=(c, V((0.42, 0.9, 1.45)), 20, 3.2, V((0.42, 1.0, 1.5))), cuts=(CT,), hats=SWAP, **ps, door=100, L=dict(GOLDEN, gold=150, char=2, charR=3), free=(V((0.45, 3.0, 2.0)), 9))


def onfoot(p):
    """The same point standing on the meadow."""
    q = p - E
    return V((p.x, p.y, max(0.0, R.ground(q.x, q.y) + 0.02)))


def out(t, d, say):  # nobody knows who is on which side
    CT = 4.55
    v = 0.72
    if t < CT:  # from behind: three wrong hats going up into the light
        ps, y = {}, -0.9 - v * t
        for nm, x, dy, sd in (("you", 0.02, 0.0, 1), ("sarge", 0.62, 0.55, 2), ("nilo", -0.60, 0.50, 5)):
            p = E + V((x, y + dy, 0.02))
            q = man(p, 0, t, "o", sd, head=(-10 * ss(t, 1.0, 2.0), 22 * math.sin(t * 1.1 + sd), 0))
            stroll(q, p, 0, v * t + sd * 0.3, 0.42, 0.10, 0.5)
            ps[nm] = q
        w = ss(t, 1.0, 1.5) * (1 - ss(t, 3.0, 3.6))  # arms open to the sun
        for s, k in SIDES:
            hand(ps["you"], s, mix(rel(ps["you"]["root"], 0, k * 0.27, 0.06, 0.82), rel(ps["you"]["root"], 0, k * 0.62, 0.0, 1.46), w), (k * 0.5, -0.4, -0.7), (k, 0, 0.2) if w > 0.5 else None, grip="open")
        gp = E + V((0.05, y - 2.1, 0.02))
        g = kid(t, gp, 0, "smile", hips=False)
        stroll(g, gp, 0, v * t, 0.30, 0.08, 0.5)
        hand(g, "R", rel(gp, 0, -0.24, 0.04, 0.44), grip="grip")
        c = mix(E + V((0.12, 1.30, 1.42)), E + V((0.10, -0.4, 2.05)), ss(t, 0, CT))
        return dict(cam=(c, mix(E + V((0.02, -4.0, 1.30)), E + V((0.0, -8.0, 1.45)), ss(t, 0, CT)), 23, 4.0, ps["you"]["root"] + V((0, 0, 1.4))), cuts=(CT,), hats=SWAP, beard=3, **ps, girl=g, basket=(rel(gp, 0, -0.24, 0.04, 0.08), 0.0), mouse=dict(on="girl", yaw=180, hat=True, arms=(-2.5, -2.5), bob=-0.085), out="peace", L=dict(SUN, outF=60, char=4))
    u = t - CT  # and from the side, among the flowers
    ps, xs = {}, {}
    for nm, dy, sd, md in (("nilo", 0.0, 5, [(0, "joy")]), ("you", 0.80, 1, [(0, "smile"), (CT + 1.6, "joy")]), ("sarge", 1.62, 2, [(0, "calm"), (CT + 1.9, "grin")])):
        p = onfoot(E + V((0.0, -15.2 - v * u + dy, 0)))
        q = man(p, 0, t, md, sd, head=(-6, {"nilo": -34, "you": 30 * math.sin(u * 1.3), "sarge": 26}[nm], 0))
        stroll(q, p, 0, v * u + sd * 0.3, 0.42, 0.10, 0.5)
        ps[nm], xs[nm] = q, p
    a = ss(u, 1.2, 1.7)  # you put your arms over their shoulders
    hand(ps["you"], "L" if False else "R", mix(rel(xs["you"], 0, -0.27, 0.06, 0.82), rel(xs["you"], 0, -0.44, 0.14, 1.30), a), grip="open")
    gp = onfoot(E + V((0.35, -13.15 - v * u - 0.0, 0)) + V((0, -3.0, 0)))
    g = kid(t, gp, 0, "joy", hips=False, head=(-4, 40, 0))
    stroll(g, gp, 0, v * u, 0.30, 0.08, 0.6)
    hand(g, "R", rel(gp, 0, -0.24, 0.04, 0.44), grip="grip")
    base = E + V((0, -15.0 - v * u, 0))
    z = onfoot(base).z
    c = base + V((mix(2.9, 3.9, ss(u, 0, 5)), mix(-2.3, -2.7, ss(u, 0, 5)), z + mix(1.15, 1.75, ss(u, 0, 5))))
    return dict(cam=(c, base + V((0, 0.35, z + mix(1.10, 1.25, ss(u, 0, 5)))), 25, 3.4, base + V((0.1, 0.4, z + 1.3))), cuts=(CT,), hats=SWAP, beard=3, **ps, girl=g, basket=(rel(gp, 0, -0.24, 0.04, 0.08), 0.0), mouse=dict(on="girl", yaw=60, hat=True, arms=(-2.5, -2.5), bob=-0.085 + 0.01 * abs(math.sin(t * 9))), out="peace", L=dict(SUN, outF=0, char=6, charR=5))


BED = HOME + V((-1.30, 0.95, 0))
KH = (7.55, 7.98, 8.41)
COSY = dict(homeL=30, homeK=130, homeW=70)


def home(t, d, say):  # a bedroom, an old pipe, and somebody on the other side
    KA = (9.45, 9.80, 10.15)
    ear = ss(t, 7.6, 7.8)
    go = ss(t, 8.7, 9.3)
    ya = HOME + V((0.02, 0.85, 0))
    yaw = mix(-168, -150, ear)
    you = man(ya, yaw, t, [(0, "calm"), (3.0, "smile"), (7.6, "o"), (8.3, "smile"), (9.4, "grin")], 1, base=dict(root=ya + V((-0.62, 0.0, 0)), yaw=yaw, crouch=0.40, lean=4, knees=0.22, feet={s: (rel(ya + V((-0.62, 0.0, 0)), yaw, k * 0.15, 0.40, 0), 0) for s, k in SIDES}), head=(4 * (1 - ear), 14 * (1 - ear) - 26 * ear, 0), look=(0.5 * ear, 0))
    r0 = you["root"]
    lap(you, 0.74, 0.30)
    at = HOME + V((1.05, 0.21, 1.28))
    _ = (go, at)
    c = mix(HOME + V((1.95, 2.05, 1.72)), HOME + V((0.30, 3.35, 1.42)), ss(t, 0.6, 5.6))
    g = mix(HOME + V((1.98, 0.0, 1.70)), HOME + V((-0.12, 0.4, 1.12)), ss(t, 0.4, 4.6))
    c = mix(c, HOME + V((0.25, 2.95, 1.36)), ss(t, 6.4, 9.2))
    g = mix(g, HOME + V((0.02, 0.35, 1.18)), ss(t, 6.4, 9.0))
    return dict(cam=(c, g, mix(28, 26, ss(t, 0.6, 5)), 3.0, mix(HOME + V((2.0, 0.05, 1.72)), r0 + V((0, 0.1, 1.2)), ss(t, 1.8, 4.0))), hats=dict(you="none"), beard=0, you=you, mouse=dict(at=HOME + V((0.56, 0.36, 0.645)), yaw=170, hat=True, arms=(-0.3 - 2.2 * ear, -0.3 - 2.2 * ear)), blows=(*KH, *KA), L=COSY)


def end(t, d, say):  # the pipe and the four friends, and room for what comes next
    c = mix(HOME + V((1.10, 3.55, 1.50)), HOME + V((1.05, 3.25, 1.50)), ss(t, 0, d))
    return dict(cam=(c, HOME + V((1.02, 0, 1.38)), 25, 4.0, HOME + V((1.6, 0.1, 1.6))), hold=0.004, mouse=dict(at=HOME + V((0.56, 0.36, 0.645)), yaw=172, hat=True, arms=(-0.3, -0.3), head=(4, 0)), L=COSY)
