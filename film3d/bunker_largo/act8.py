"""Day seventy-five: the ceiling comes down, and the wall too."""

from film3d.bunker_largo.stage import *  # noqa: F403

D75 = dict(days=75, beets=4, pile=0, table=None, beard=2)
MIDY, WBY, HO = RM.MID / 2, RM.WB, RM.HOLE
SP = V((0.42, 1.42, 0))  # where the sergeant sits, trapped
BM = V((0.35, 0.80, 0.50))  # the beam across his legs
BR = (0.0, 0.10, 0.05)
RUB = (V((0.55, 2.55, 0)), 0.0)
DK = dict(lamp=0.0, lamp2=0.0, key=0.03, cold=1.6, coldW=80, keyW=8)
FALLEN = dict(D75, beets=2, rubble=RUB, lantw=1.6)
LANT = V((-0.35, 0.35, 0))


def rumble(t, a, b, amp=0.02):
    w = ss(t, a, a + 0.6) * (1 - ss(t, b - 0.3, b))
    return V((math.sin(t * 61) * amp * w, math.sin(t * 47) * amp * 0.5 * w, math.cos(t * 73) * amp * 1.2 * w))


def tremble(t, d, say):  # the best bite of the day
    q = 2.75
    w = ss(t, q, q + 0.8)
    ya, sa = V((-0.50, 1.42, 0)), V((0.52, 1.48, 0))
    up = ss(t, 1.2, 1.9)
    fall = K.clamp((t - q - 0.55) / 0.3)
    you = man(ya, 12, t, [(0, "smile"), (1.3, "yum"), (q + 0.1, "o"), (q + 0.8, "worry")], 1, base=sit(ya, 12), head=(4 - 16 * w, 0, 0), look=(0, -0.4 * (1 - w) + 0.7 * w))
    sg = man(sa, -14, t, [(0, "yum"), (q + 0.2, "sus"), (q + 1.0, "eek")], 2, base=sit(sa, -14), head=(-14 * w, 0, 0), look=(0, 0.7 * w))
    tn = rel(ya, 12, 0.10, 0.35, 0.50)
    hand(you, "L", tn + rel(FAR * 0, 12, 0.09, -0.03, 0.05), (0.8, 0.2, -0.5), (-0.4, 1, 0.1), grip="relax")
    tip = mix(tn + V((-0.03, 0, 0.17)), rel(ya, 12, 0.0, 0.34, 0.80), up) + V((0.006 * math.sin(t * 57) * w, 0, 0.006 * math.sin(t * 66) * w))
    dr = rel(FAR * 0, 12, mix(0.85, 0.62, up), mix(-0.05, -0.30, up), mix(-0.42, 0.55, up)).normalized()
    bs = tip - dr * 0.19
    hand(you, "R", bs - V((0, 0, 0.02)), (-0.8, 0.1, -0.9), (0.5, 0.8, 0.3), grip="grip")
    bt = tip + V((0, 0, 0.012)) if fall <= 0 else V((tip.x + 0.05 * fall, tip.y - 0.05 * fall, mix(tip.z, 0.02, fall**2)))
    ts = rel(sa, -14, 0, 0.36, 0.58)
    for s, k in SIDES:
        hand(sg, s, ts + rel(FAR * 0, -14, k * 0.09, -0.03, 0.05), (k * 0.8, 0.2, -0.5), (-k * 0.4, 1, 0.1), grip="relax")
    sk = rumble(t, q, d + 1, 0.022)
    c = mix(V((-0.38, -0.42, 0.92)), V((-0.10, -0.95, 0.96)), ss(t, q - 0.2, q + 1.2)) + sk
    g = mix(V((-0.46, 1.4, 0.84)), V((0.02, 1.5, 0.98)), ss(t, q - 0.2, q + 1.2)) + sk * 0.4
    fl = 1.0 if t < q + 0.6 else 0.35 + 0.65 * (math.sin(t * 47) * math.sin(t * 31) > -0.2)
    return dict(D75, cam=(c, g, 26, 2.8, mix(rel(ya, 12, 0, 0.2, 0.9), V((0, 1.3, 0.9)), w)), you=you, sarge=sg, t2=(tn, 0.2), t1=(ts, -0.2), spoon=(bs, aim(dr)), bit=(bt, 0.3), food=1, flick=fl, swing=(3 + 17 * w) * math.sin(t * 6), grit=(q + 0.2, 0.0, 1.0), mouse=dict(at=V((0.02, 0.92, 0)), yaw=30 * math.sin(t * 8) * w, hat=True, arms=(-0.4 - 2.2 * w, -0.4 - 2.2 * w)), L=dict(IN, char=6))


def fall(t, d, say):  # not like the others
    hit = 2.05
    drop = K.clamp((t - hit + 0.34) / 0.34)
    ya, sa = V((-0.62, 0.72, 0)), mix(V((0.55, 2.02, 0)), SP + V((0, 0.1, 0)), ss(t, 0.5, 1.5))
    push = ss(t, 0.95, 1.25)
    if t < hit:
        yp = mix(V((-0.10, 1.10, 0)), V((-0.95, 0.35, 0)), ss(t, 1.15, 1.75))
        you = man(yp, mix(160, 118, push), t, [(0, "eek"), (1.2, "wow")], 1, head=(-14 * (1 - push), 0, 0), roll=-16 * push, look=(0, 0.6 * (1 - push)))
        for s, k in SIDES:
            hand(you, s, rel(yp, you["yaw"], k * 0.42, 0.10, 1.25 + 0.14 * k * push), (k, 0.2, -0.3), (k * 0.4, 0, 1), grip="open")
        sg = man(sa, mix(10, -14, push), t, [(0, "eek"), (0.9, "push")], 2, head=(-16 * (1 - push), 0, 0), lean=20 * push, look=(0, 0.6 * (1 - push)))
        for s, k in SIDES:
            hand(sg, s, mix(rel(sa, sg["yaw"], k * 0.32, 0.12, 1.40), rel(sa, sg["yaw"], k * 0.18 - 0.1, 0.50, 1.20), push), (k, 0.2, -0.3), (0, 0.6, 0.8), grip="open")
    else:
        you = man(V((-0.95, 0.35, 0)), 118, t, "wow", 1, base=sit(V((-0.95, 0.35, 0)), 118))
        sg = None
    w = 1 - ss(t, hit + 0.8, d)
    sk = rumble(t, -1, d, 0.030) + shake(t, hit, 0.12) + shake(t, 1.1, 0.05)
    c = mix(V((0.62, -2.05, 1.16)), V((0.52, -1.80, 1.16)), ss(t, 0, d)) + sk
    dusty = ss(t, hit - 0.05, hit + 0.55)
    bmz = mix(2.9, BM.z, drop**2)
    fl = (0.35 + 0.65 * (math.sin(t * 47) * math.sin(t * 31) > -0.2)) if t < hit else 0.0
    return dict(D75, cam=(c, V((0.0, 1.4, 1.12)) + sk * 0.5, 23, 3.6, V((0.1, 1.2, 1.2))), you=you, sarge=sg, flick=fl, swing=22 * math.sin(t * 7), beam=(V((BM.x, BM.y, bmz)), (0.0, mix(0.25, BR[1], drop), BR[2])) if t > hit - 0.34 else None, rubble=RUB if t > hit + 0.1 else None, debris=t - 0.55, grit=(0.1, 0.1, 1.4),
                dust=(V((0.3, 1.5, 0.45)), mix(0.3, 1.15, dusty), 0.38 * dusty) if t > hit - 0.05 else None, free=(V((-0.5, -0.7, 1.4)), 16 * (t > hit)), L=dict(IN, char=5 * (t < hit), cold=1.0 + 0.9 * w), beets=3)  # fmt: skip


def trapped(t, mood, seed=2, head=(0, 0, 0), look=None, push=0.0, talkat=()):
    """The sergeant on the floor with the beam over his legs."""
    sg = man(SP, 4, t, mood, seed, base=sit(SP, 4, 0.72, 0.86), head=head, look=look, speak=talkat)
    sg["lean"] = -4 + 12 * push
    for s, k in SIDES:
        hand(sg, s, mix(rel(SP, 4, k * 0.36, -0.20, 0.07), V((SP.x + 0.24 * k, BM.y + 0.14, BM.z + 0.08)), push), (k * 0.8, -0.3, 0.2), (0, 0.6, -0.6), grip="open")
    return sg


def dark(t, d, say):  # the door is buried, and so are his legs
    on = ss(t, 0.62, 0.72) * (1 if t > 0.85 or t < 0.75 else 0.2)
    ln = mix(mix(V((-0.78, 0.02, 0.92)), V((-0.42, 0.40, 0.80)), ss(t, 1.6, 2.8)), LANT, ss(t, 3.0, 3.5))
    p = mix(V((-1.18, -0.30, 0)), V((-0.82, 0.12, 0)), ss(t, 1.6, 2.8))
    dn = ss(t, 2.7, 3.4)
    you = squat(p, 146, 0.06 + 0.36 * dn, 6 + 16 * dn)
    you.update(face(t, [(0, "eek"), (3.2, "worry")], 1), head=(4 * dn, 10, 0))
    if t < 3.4:
        hand(you, "R", ln + V((0, 0, 0.29)), (-0.7, -0.2, -0.4), grip="grip")
    else:
        hand(you, "R", rel(p, 146, -0.24, 0.40, 0.62), grip="open")
    hand(you, "L", rel(p, 146, 0.27, 0.24, 0.66 + 0.2 * (1 - dn)), grip="open")
    sg = trapped(t, [(0, "tired"), (3.0, "worry"), (4.6, "smile")], head=(8, -12, 0), look=(-0.4, 0.2), push=ss(t, 3.6, 3.9) * (1 - ss(t, 4.5, 4.7)))
    c = mix(V((-0.20, -2.15, 1.35)), V((0.12, -1.10, 1.08)), ss(t, 0.8, 4.2))
    g = mix(V((0.42, 2.4, 1.15)), V((0.30, 1.5, 0.72)), ss(t, 1.7, 3.6))
    return dict(FALLEN, cam=(c, g, 24, 3.2, mix(V((0.5, 2.2, 1.0)), SP + V((0, 0, 0.9)), ss(t, 1.8, 3.4))), you=you if t < 3.3 or True else None, sarge=sg, beam=(BM, BR), lant=(ln, 0) if on > 0.05 else None, lantw=1.9 * on, dust=(V((0.3, 1.8, 0.5)), 1.15, 0.5 * (1 - ss(t, 0.0, 1.5))) if t < 1.45 else None, free=(V((-0.15, -0.25, 1.15)), 11), L=dict(DK, char=5, charR=7))


def heave(t, at, n=0.75):
    """0..1: the effort that begins at the second at."""
    return ss(t, at, at + 0.18) * (1 - ss(t, at + n, at + n + 0.25))


def push(t, d, say):  # it does not move
    h = max(heave(t, 0.35, 0.8), heave(t, 1.75, 0.75))
    tr = 0.006 * math.sin(t * 60) * h
    p = V((-0.42, 0.42, 0))
    you = squat(p, 150, 0.36 - 0.08 * h, 34)
    you.update(face(t, [(0, "push"), (1.3, "worry"), (1.75, "push"), (2.75, "sad")], 1), head=(-10 + 14 * (1 - h), -30, 0))
    if h > 0.5:
        you["lid"], you["squint"], you["mouth"] = 0.75, 1.0, {"eek": 1}
    for s, k in SIDES:
        hand(you, s, V((-0.26 + 0.17 * -k + tr, BM.y - 0.02, BM.z - 0.12 + tr)), (k, 0.3, -0.4), (0, 1, 0.5), (0, 0, 1), grip="open")
    sg = trapped(t, [(0, "push"), (1.3, "worry"), (1.75, "push"), (2.7, "tired")], head=(-6, 14 * (1 - h), 0), push=h)
    c = mix(V((0.36, -1.72, 1.06)), V((0.28, -1.48, 1.02)), ss(t, 0, d)) + V((tr, 0, tr))
    return dict(FALLEN, cam=(c, V((0.02, 1.0, 0.86)), 25, 3.2, V((0.1, 0.8, 0.85))), you=you, sarge=sg, beam=(BM + V((0, 0, tr)), BR), lant=(V((-0.80, -0.05, 0)), 0.3), lantw=1.8, grit=(0.5, 0.2, 1.0) if t > 0.5 else None, free=(V((0.45, -0.5, 1.15)), 11), L=dict(DK, char=7, charR=8))


SOS = [2.35, 2.52, 2.69, 3.00, 3.30, 3.60, 3.95, 4.12, 4.29]


def sos(t, d, say):  # three short, three long, three short
    from film3d.bunker_largo.act4 import RCAM, riser

    k = ss(t, 0.1, 1.15)
    you, sp = riser(t, [(0, "worry"), (1.6, "firm")], SOS, look=(-0.35, -0.1))
    if t < 1.35:
        p = mix(V((-0.05, -0.9, 0)), V((-0.50, -2.12, 0)), k)
        q = man(p, -14, t, [(0, "worry"), (1.6, "firm")], 1, lean=10 * (1 - k))
        stroll(q, p, -14, 1.3 * k, 0.36, 0.12, 0.3)
        w = ss(t, 1.0, 1.35)
        h = mix(rel(p, -14, -0.24, 0.26, 1.05), you["hands"]["R"][0], w)
        hand(q, "R", h, grip="grip")
        hand(q, "L", rel(p, -14, 0.26, 0.12, 0.84), grip="relax")
        sp = (h, aim(mix(V((0.1, -0.3, 1)), sp[1] @ V((0, 0, 1)), w)))
        q["yaw"] = -14 + 6 * k
        you = q
    c = mix(RCAM[0] + V((0.35, 0.25, 0.05)), RCAM[1], ss(t, 0.3, 2.2))
    return dict(FALLEN, cam=(c, mix(V((-0.35, -1.9, 1.42)), RCAM[2], ss(t, 0.6, 1.8)), 25, 2.8, mix(V((-0.2, -1.4, 1.5)), V((-0.62, -2.36, 1.55)), ss(t, 0.4, 1.3))), you=you, spoon=sp, blows=SOS, lant=(V((-0.05, -2.85, 0)), 0.3), lantw=1.9, free=(V((0.1, -1.6, 2.0)), 9), L=dict(DK, char=6, charR=7, keyW=34, coldW=130))


def silence(t, d, say):  # nobody
    if t < 2.55:  # your ear on the pipe
        from film3d.bunker_largo.act4 import listen

        p0, you = listen(t, [(0, "worry"), (1.6, "sad")], 1.0, look=(-0.2, 0.1))
        hand(you, "L", rel(p0, 84, 0.26, 0.12, 0.86), grip="relax")
        c = mix(V((0.42, -2.18, 1.50)), V((0.10, -2.30, 1.53)), ss(t, 0, 2.5))
        return dict(FALLEN, cam=(c, V((-0.95, -2.42, 1.52)), 27, 2.2, V((-0.75, -2.3, 1.55))), cuts=(2.55,), you=you, lant=(V((0.0, -2.75, 0)), 0.3), lantw=1.8, L=dict(DK, keyW=22, charR=6, char=4))
    # the wall, seen from the side: you against it, and on the other side nothing but dark
    ya = V((-0.35, RM.WA + 0.45, 0))
    dn = ss(t, 3.0, 4.2)
    you = man(ya, 150, t, "sad", 1, base=sit(ya, 150), head=(6 + 14 * dn, -30 * (1 - dn), 0))
    lap(you, 0.50, 0.32)
    k = ss(t, 2.55, d)
    c = mix(V((4.6, MIDY + 0.55, 1.05)), V((6.6, MIDY, 1.30)), k)
    return dict(FALLEN, rubble=None, cam=(c, mix(V((-0.3, MIDY + 0.55, 0.85)), V((0, MIDY, 1.10)), k), 27, 5.0, ya + V((0, 0, 0.8))), cuts=(2.55,), hold=0.0, cut=True, you=you, lant=(V((-0.15, RM.WA + 1.35, 0)), 0.3), lantw=1.7, L=dict(DK, coldB=26, lampB=0.0, front=300, frontlow=34, stove=0.5), flickB=0.0)


HIT = (0.62, 1.95, 3.05)


def crack(t, d, say):  # the wall shakes
    ya = V((1.02, -2.20, 0))
    up = ss(t, 0.68, 0.95)
    you = man(ya, mix(150, 28, ss(t, 0.7, 1.2)), t, [(0, "sad"), (0.7, "wow"), (2.2, "eek")], 1, base=sit(ya, mix(150, 28, ss(t, 0.7, 1.2))), head=(14 * (1 - up), -20 * up, 0))
    you["lean"] = -8 * up
    r0, yw = you["root"], you["yaw"]
    for s, k in SIDES:
        hand(you, s, mix(rel(r0, yw, k * 0.2, 0.32, 0.50), rel(r0, yw, k * 0.36, -0.24, 0.07), up), (k * 0.8, -0.4, 0.2), (0, -0.3, -1) if up > 0.5 else None, grip="open")
    sk = sum((shake(t, q, 0.05) for q in HIT), V((0, 0, 0)))
    n = sum(t >= q for q in HIT)
    last = max([q for q in HIT if t >= q] or [-9])
    dst = math.exp(-(t - last) * 1.4)
    c = mix(V((0.55, -0.35, 1.08)), V((0.28, -0.85, 1.14)), ss(t, 0.5, d)) + sk
    return dict(FALLEN, cam=(c, mix(V((0.72, -2.4, 0.84)), HO + V((0.24, 0, 0.12)), ss(t, 0.7, 2.0)) + sk * 0.5, 25, 3.2, HO + V((0, 0, 0.2))), you=you, wall=1 if n >= 2 else 0, dust2=(HO + V((0, 0.14, 0.25)), 0.35 + 0.35 * (1 - dst), 0.9 * dst) if n else None, chunks=None, grit=(HIT[n - 1], 0.1, -2.9) if n else None, lant=(V((-0.45, -2.55, 0)), 0.3), lantw=1.9, breachw=0,
                L=dict(DK, keyW=38, coldW=130, char=4, breach=40 if n >= 2 else 0))  # fmt: skip


def s_break(t, d, say):  # one, another, ANOTHER
    H1, H2, H3 = 0.25, 1.05, 1.85
    ya = V((0.95, -1.25, 0))
    you = man(ya, -14, t, [(0, "eek"), (2.4, "wow"), (3.8, "o")], 1, base=sit(ya, -14), head=(-6, 16, 0))
    for s, k in SIDES:
        hand(you, s, rel(ya, -14, k * 0.36, -0.24, 0.07), (k * 0.8, -0.4, 0.2), (0, -0.3, -1), grip="open")
    sk = sum((shake(t, q, a) for q, a in ((H1, 0.05), (H2, 0.06), (H3, 0.12))), V((0, 0, 0)))
    wl = 1 if t < H2 else 2 if t < H3 else 3
    dst = math.exp(-max(0, t - H3) * 1.3) if t > H3 else math.exp(-(t - (H2 if t > H2 else H1)) * 2) * 0.7 * (t > H1)
    px = seg(t, (H1 - 0.3, 0), (H1, 1), (H1 + 0.45, 0), (H2 - 0.12, 0), (H2, 1), (H2 + 0.45, 0), (H3 - 0.12, 0), (H3, 1), (H3 + 0.5, 0))
    pk = (HO + V((0.02, 0.02 - 0.36 * (1 - px) - 0.42, 0.25)), K.Euler((0.25 * (1 - px), 0, 0)).to_quaternion())
    nl = None
    if t > H3 + 0.35:
        o = ss(t, 2.75, 3.6)
        np_ = HO + V((-0.03, mix(-1.05, -0.62, o), -1.0))
        nl = man(np_, 180, t, [(0, "worry"), (3.5, "calm")], 5, head=(0, 0, 0), lean=mix(4, 24, o), look=(0.1, 0))
        nl["crouch"] = 0.18 * o
        hand(nl, "L", HO + V((-0.62, -0.18, 0.30)), (-0.9, 0.2, -0.3), grip="grip")
        hand(nl, "R", HO + V((0.60, -0.18, 0.22)), (0.9, 0.2, -0.3), grip="grip")
    c = mix(V((-0.42, -0.15, 1.18)), V((-0.02, -0.82, 1.24)), ss(t, H3, d)) + sk
    return dict(FALLEN, cam=(c, mix(HO + V((0.18, 0, 0.10)), HO + V((0.06, 0, 0.32)), ss(t, H3, d)) + sk * 0.4, 25, 3.2, mix(HO + V((0, 0, 0.2)), HO + V((0, -0.5, 0.5)), ss(t, 2.7, 3.4))), you=you, nilo=nl, wall=wl, chunks=t - H3 if t >= H3 else None, pick=pk if H1 - 0.05 < t < H3 + 0.3 and wl > 1 else None, dust2=(HO + V((0, 0.10, 0.10)), 0.55 if t < H3 else mix(0.5, 1.3, ss(t, H3, H3 + 0.8)), 1.2 * dst),
                lant=(V((-0.65, -2.35, 0)), 0.3), lantw=1.8, flickB=1.0, L=dict(DK, keyW=32, coldW=110, char=5, breach=(45, 110, 170)[wl - 1], lampB=1.0, keyB=60, coldB=20, stove=1))  # fmt: skip


def lift(t, d, say):  # one... two... and three!
    U1, U2, U3 = 2.35, 2.95, 3.55
    e = [heave(t, U1, 0.25), heave(t, U2, 0.25)]
    up = ss(t, U3, U3 + 0.55)
    h = max(*e, up)
    z = 0.03 * max(e) + 0.42 * up
    tr = 0.005 * math.sin(t * 60) * h
    bm = BM + V((0, -0.10 * up, z + tr))
    rl = ss(t, 0.35, 1.1)  # he rolls up his sleeves
    yp, np_ = V((-0.55, 0.32, 0)), V((1.18, 0.30, 0))
    you, nl = squat(yp, 158, 0.38 - 0.26 * up - 0.04 * h, 30 - 16 * up), squat(np_, -158, 0.38 * ss(t, 1.2, 1.6) - 0.26 * up - 0.04 * h, 4 + 26 * ss(t, 1.2, 1.6) - 16 * up)
    you.update(face(t, [(0, "o"), (1.6, "firm"), (U1, "push"), (4.25, "joy")], 1), head=(-6, -34, 0))
    nl.update(face(t, [(0, "calm"), (0.5, "firm"), (U1, "push"), (4.35, "grin")], 5), head=(-6, 34, 0))
    for p, x0, s0 in ((you, -0.42, 1), (nl, 1.05, 1)):
        for s, k in SIDES:
            hand(p, s, V((x0 - k * 0.16 + tr, bm.y - 0.02, bm.z - 0.12)), (k, 0.3, -0.4), (0, 1, 0.5), (0, 0, 1), grip="open")
        _ = s0
    if t < 1.5:
        w = ss(t, 1.15, 1.5)
        a = 0.03 * math.sin(t * 11) * rl
        for s, k in SIDES:
            h0 = rel(np_, -158, k * 0.10 + 0.16 * (s == "R"), 0.30, 1.05 + (0.06 if s == "R" else 0) + a * k)
            hand(nl, s, mix(h0, nl["hands"][s][0], w), (k, 0.2, -0.5), grip="relax")
    out = ss(t, 4.0, 4.6)
    sg = trapped(t, [(0, "worry"), (U1, "push"), (4.0, "o"), (4.5, "smile")], head=(-6, 0, 0), push=h * (1 - out))
    r0 = SP + V((0, 0.42 * out, 0))
    sg["root"], sg["feet"] = r0, {s: (rel(r0, 4, k * 0.15, mix(0.86, 0.60, out), 0), -8) for s, k in SIDES}
    if out > 0:
        for s, k in SIDES:
            hand(sg, s, rel(r0, 4, k * 0.36, -0.20, 0.07), (k * 0.8, -0.3, 0.2), grip="open")
    c = mix(V((0.34, -2.35, 1.22)), V((0.34, -2.02, 1.18)), ss(t, 0, d)) + V((tr, 0, tr)) + shake(t, U3, 0.02)
    return dict(FALLEN, wall=3, cam=(c, V((0.34, 1.0, 1.02)), 25, 3.6, V((0.3, 0.6, 1.0))), you=you, nilo=nl, sarge=sg, beam=(bm, BR), lant=(V((-0.95, -0.35, 0)), 0.3), lantw=2.0, grit=(U3, 0.3, 1.2), mouse=dict(on="nilo", yaw=-170, hat=True, arms=(-2.5 * up, -2.5 * up)), flickB=1.0, free=(V((0.33, 0.0, 2.2)), 20), L=dict(DK, key=0.35, char=9, charR=8, lampB=1.0))


def eyes(t, d, say):  # the sergeant and the enemy
    # "El sargento se levanta" 0.3-1.6 · "Mira al enemigo a los ojos" 1.7-3.2 · silence · "Y le da una lata de remolacha" 4.5-6.3
    sa, na = V((0.62, 0.35, 0)), V((-0.42, 0.35, 0))
    st = ss(t, 0.2, 1.3)
    sg = man(sa, -86, t, [(0, "tired"), (1.6, "firm"), (5.2, "smirk"), (6.6, "smile")], 2, look=(0.02, 0), crouch=0.34 * (1 - st), lean=16 * (1 - st))
    give = ss(t, 4.15, 4.8)
    got = ss(t, 5.0, 5.3)
    nl = man(na, 86, t, [(0, "calm"), (1.7, "worry"), (4.6, "o"), (5.5, "grin")], 5, look=(-0.02, -0.3 * give * (1 - ss(t, 5.4, 5.7))), head=(6 * give * (1 - ss(t, 5.4, 5.7)), 0, 0))
    ct = V((0.10, 0.28, 1.10))
    tn = mix(rel(sa, -86, -0.10, 0.18, 0.92), ct, give)
    hand(sg, "R", tn + V((0.10, 0.02, 0.05)), (-0.8, 0.2, -0.6), (0.3, 1, 0.1), grip="relax")
    hand(sg, "L", rel(sa, -86, 0.27, 0.05, 0.82), grip="relax")
    rest(nl)
    hand(nl, "L", mix(rel(na, 86, 0.27, 0.05, 0.82), ct + V((-0.10, 0.02, 0.05)), got), (0.8, 0.2, -0.6), (-0.3, 1, 0.1), grip="relax")
    you = man(V((0.10, 1.45, 0)), 0, t, [(0, "worry"), (5.0, "o"), (5.7, "joy")], 1, head=(0, 12 * math.sin(t * 1.3) * (t < 4.4), 0), look=(0.4 * math.sin(t * 1.3), 0))
    lap(you, 1.05, 0.26, 0.08)
    base = dict(FALLEN, you=you, nilo=nl, sarge=sg, beam=(V((1.25, 2.2, 0.35)), (0.2, 0.35, 1.2)), lant=(V((0.0, -0.45, 0)), 0.3), lantw=2.1, t1=(tn, -0.3) if t > 3.9 else None, cuts=(1.75, 3.05, 4.05), wall=3, flickB=1.0)
    LL = dict(DK, key=0.35, char=7, charR=5)
    if t < 1.75:
        c = mix(V((0.08, -2.05, 1.12)), V((0.08, -1.85, 1.30)), ss(t, 0, 1.75))
        return dict(base, cam=(c, V((0.08, 0.4, mix(1.05, 1.24, st))), 25, 3.6, V((0.1, 0.3, 1.3))), L=LL)
    if t < 3.05:
        c = rel(na, 86, 0.18, 1.18 - 0.10 * (t - 1.75), 1.60)
        return dict(base, sarge=None, t1=None, you=None, cam=(c, rel(na, 86, 0, 0, 1.58), 33, 2.2, rel(na, 86, 0, 0.16, 1.6)), L=LL)
    if t < 4.05:
        c = rel(sa, -86, -0.18, 1.18 - 0.10 * (t - 3.05), 1.60)
        return dict(base, nilo=None, you=None, cam=(c, rel(sa, -86, 0, 0, 1.58), 33, 2.2, rel(sa, -86, 0, 0.16, 1.6)), L=LL)
    c = mix(V((0.10, -2.05, 1.38)), V((0.10, -1.72, 1.40)), ss(t, 4.05, d))
    return dict(base, cam=(c, V((0.10, 0.5, 1.36)), 26, 3.4, V((0.1, 0.3, 1.3))), L=LL)
