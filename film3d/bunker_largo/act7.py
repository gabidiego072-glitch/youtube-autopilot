"""Day fifty-two: a harmonica on the other side, and one party in two rooms."""

from film3d.bunker_largo.stage import *  # noqa: F403

D52 = dict(days=52, beets=6, pile=0, table=None, beard=2)
MIDY, WBY = RM.MID / 2, RM.WB
BEAT = 0.46  # seconds of a beat in the dance (130 bpm)


def play(n, r0, yaw, t, sway=1.0):
    """Nilo's hands on the harmonica: it slides along his mouth."""
    x = 0.035 * math.sin(t * 5.2) * sway
    z = 1.44 - n.get("crouch", 0) * 0.92
    c = rel(r0, yaw, x, 0.285, z)
    for s, k in SIDES:
        hand(n, s, c + rel(FAR * 0, yaw, k * 0.125, 0.03, -0.045), (k * 0.8, 0.2, -0.6), (-k * 0.8, -0.2, 0.5), grip="relax")
    a = math.radians(yaw)
    return (c, K.Euler((0, 0, a)).to_quaternion())


def harmonica(t, d, say):  # music through the wall
    na = V((-0.35, WBY - 1.15, 0))
    nl = man(na, 118, t, "sleep", 5, base=bench(na, 118), head=(4, 0, 9 * math.sin(t * 2.6)), roll=3 * math.sin(t * 2.6))
    nl["lid"] = 0.75
    hq = play(nl, na, 118, t)
    ya, sa = V((-0.45, RM.WA + 0.95, 0)), V((-0.35, RM.WA + 1.75, 0))
    you = man(ya, 62, t, [(0, "calm"), (0.9, "o"), (1.6, "smile")], 1, base=sit(ya, 62), head=(-4, -26 * ss(t, 0.8, 1.1), 0), look=(-0.4, 0.1))
    sg = man(sa, 70, t, [(0, "calm"), (1.3, "sus"), (2.6, "angry")], 2, base=sit(sa, 70), head=(0, -24 * ss(t, 1.2, 1.5), 0), look=(-0.3, 0))
    lap(you), fold(sg)
    k = ss(t, 0.7, 3.0)
    c = mix(V((2.9, WBY - 1.15, 1.10)), V((7.0, MIDY, 1.45)), k)
    g = mix(V((-0.35, WBY - 1.15, 1.10)), V((0, MIDY, 1.22)), k)
    crate = B((0.35 - 0.0, 0, 0))
    _ = crate
    return dict(D52, cam=(c, g, 27, 4.0, mix(na + V((0, 0, 1.2)), V((-0.3, MIDY, 1.2)), k)), hold=0.004, cut=True, you=you, sarge=sg, nilo=nl, harm=hq, stool=(na + V((0, 0.02, 0)), 0.3), L=dict(SIDE, front=520 + 380 * k, frontlow=70, char=3 * (1 - k)))


def tap(t, d, say):  # out of tune, says the foot
    bt = t / BEAT
    f = abs(math.sin(math.pi * bt)) ** 0.7
    sa = V((0.05, 1.62, 0))
    w = ss(t, 1.95, 3.6)
    sg = man(sa, 0, t, [(0, "angry"), (2.4, "sus"), (3.3, "smirk")], 2, base=bench(sa, 0), head=(-2 + 7 * w * f, 0, 6 * w * math.sin(math.pi * bt)))
    sg["feet"]["R"] = (rel(sa, 0, -0.15, 0.50, 0.0), -24 * f)
    fold(sg)
    if t < 1.95:
        c = mix(V((-0.95, 0.12, 0.26)), V((-0.78, 0.25, 0.22)), ss(t, 0, 1.95))
        return dict(D52, cam=(c, V((-0.08, 1.15, 0.16)), 27, 2.4, V((-0.12, 1.05, 0.08))), cuts=(1.95,), sarge=sg, stool=(sa + V((0, 0.02, 0)), 0.3), mouse=dict(at=V((0.34, 0.95, 0)), yaw=-30, hat=True, arms=(-0.4, -0.4), bob=0.03 * f), L=dict(IN, char=4), free=(V((-0.6, 0.2, 1.0)), 7))
    c = mix(V((-0.02, -0.40, 1.20)), V((0.02, -0.05, 1.20)), ss(t, 1.95, d))
    return dict(D52, cam=(c, sa + V((0, 0, 1.12)), 27, 2.6, sa + V((0, -0.15, 1.15))), cuts=(1.95,), sarge=sg, stool=(sa + V((0, 0.02, 0)), 0.3), mouse=dict(on="sarge", yaw=0, hat=True, arms=(-2.5 * w, -2.5 * w), bob=0.03 * f * w), L=dict(IN, char=7))


def dancer(t, root, yaw, ph, step, mood="joy", seed=1.0, inst=False):
    """One of the three dances: 0 arms up, 1 the twist, 2 kicks."""
    bt = t / BEAT
    hop = abs(math.sin(math.pi * bt))
    sw = math.sin(math.pi * bt) * ph
    r0 = V(root) + V((0, 0.10 * sw, 0.09 * hop if step != 1 else 0.0))
    p = man(r0, yaw + (14 * sw if step == 0 else 26 * math.sin(math.pi * bt) if step == 1 else 0), t, mood, seed, head=(-5 + 8 * hop, 0, -10 * sw), roll=8 * sw, twist=14 * sw, lean=-3)
    p["crouch"] = 0.09 * (1 - hop) if step != 1 else 0.20 + 0.10 * math.sin(math.pi * bt / 2)
    p["knees"] = 0.35
    if step != 1:
        lf = max(0.0, sw)
        rf = max(0.0, -sw)
        fw = 0.42 if step == 2 else 0.12
        p["feet"] = {"L": (rel(r0, yaw, 0.15 + 0.08 * lf, fw * lf, (0.30 if step == 2 else 0.15) * lf), -20 * lf), "R": (rel(r0, yaw, -0.15 - 0.08 * rf, fw * rf, (0.30 if step == 2 else 0.15) * rf), -20 * rf)}
    if inst:
        return p, r0
    al = (int(bt) // 2) % 2
    for s, k in SIDES:
        if step == 0:
            z = 1.72 if (al == 0) == (k * ph > 0) else 1.12
            hand(p, s, rel(r0, yaw, k * (0.42 + 0.05 * hop), 0.20, z + 0.05 * hop), (k, 0.2, -0.6), (k * 0.25, 0, 1) if z > 1.3 else (k * 0.6, 0.6, -0.2), grip="open")
        elif step == 1:
            hand(p, s, rel(r0, yaw, k * 0.30 + 0.16 * math.sin(math.pi * bt), 0.30, 1.00 + 0.08 * k * math.sin(math.pi * bt)), (k, 0.2, -0.4), (0, 1, 0.2), grip="grip")
        else:
            hand(p, s, rel(r0, yaw, k * 0.33, -0.02, 0.98), (k, -0.4, 0.0), (-k, 0.1, 0.1), grip="relax")
    return p


def dance(t, d, say):  # five minutes later
    C1, C2, C3 = 8 * BEAT, 12 * BEAT, 16 * BEAT
    bt = t / BEAT
    hop = abs(math.sin(math.pi * bt))
    step = 0 if t < C1 else 1 if t < C2 else 0 if t < C3 else 2
    ya, sa, na = V((-0.35, RM.WA + 1.05, 0)), V((-0.25, RM.WA + 2.15, 0)), V((-0.35, WBY - 1.25, 0))
    you = dancer(t, ya, 84, 1, step, "joy", 1)
    sg = dancer(t, sa, 92, -1, step, "joy", 2)
    nl, r0 = dancer(t, na, 96, 1, 0 if step == 1 else step, "sleep", 5, inst=True)
    nl["lid"] = 0.7
    hq = play(nl, r0, nl["yaw"], t, 1.6)
    ms = dict(at=V((0.55, RM.WA + 0.42, 0)), yaw=90 + 30 * math.sin(math.pi * bt), hat=True, bob=0.07 * hop, arms=(-2.6 + 0.4 * math.sin(math.pi * bt), -2.6 - 0.4 * math.sin(math.pi * bt)))
    if t < C1:
        c = mix(V((6.0, MIDY, 1.35)), V((7.2, MIDY, 1.42)), ss(t, 0, C1))
        cam = (c, V((0, MIDY, 1.20)), 27, 7.0, V((-0.3, MIDY + 1, 1.2)))
    elif t < C2:
        c = V((2.75, RM.WA + 1.62, 1.18)) + V((0.25 * math.sin(t), 0, 0))
        cam = (c, V((-0.3, RM.WA + 1.60, 1.08)), 27, 4.0, V((-0.3, RM.WA + 1.6, 1.3)))
        ms = dict(ms, at=V((0.35, RM.WA + 1.62, 0)))
    elif t < C3:
        c = V((2.75, WBY - 1.35, 1.36)) + V((0.2 * math.sin(t), 0.2 * math.cos(t), 0))
        cam = (c, V((-0.3, WBY - 1.20, 1.27)), 27, 4.0, V((-0.3, WBY - 1.2, 1.3)))
    else:
        c = mix(V((7.4, MIDY, 1.45)), V((8.6, MIDY, 1.75)), ss(t, C3, d))
        cam = (c, V((0, MIDY, mix(1.22, 1.5, ss(t, C3, d)))), 27, 7.0, V((-0.3, MIDY + 1, 1.2)))
    return dict(D52, cam=cam, cuts=(C1, C2, C3), hold=0.0, cut=True, you=you, sarge=sg, nilo=nl, harm=hq, mouse=ms, party=2.2, partyb=0.5 + 0.5 * math.cos(math.pi * bt), swing=14 * math.sin(math.pi * bt), swing2=14 * math.sin(math.pi * bt + 0.6), swingB=14 * math.sin(math.pi * bt + 1.2), L=dict(SIDE, lamp=0.7, lamp2=0.7, lampB=0.7, front=620, frontlow=130, keyW=30, keyB=30))
