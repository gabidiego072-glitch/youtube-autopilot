"""Day one: down through the earth to the title, the run to the only door, and fifteen tins."""

from film3d.bunker_largo.stage import *  # noqa: F403

BOOMS = ((0.55, (2.6, -7.2, 0.9)), (1.95, (-2.5, -6.0, 0.9)), (3.60, (2.4, -3.6, 0.9)))


def title(t, d, say):  # the sky of the war, the grass, the letters in the earth, and the light of the bunker under them
    z = seg(t, (0, 9.9), (0.55, 9.6), (1.45, 5.75), (2.75, 5.55), (3.9, 1.55), (d, 1.5))
    y = seg(t, (0, -4.6), (1.4, -3.65), (2.8, -3.65), (4.0, -0.6))
    x = seg(t, (0, 11.6), (2.8, 11.0), (4.0, 8.2))
    fl = max(math.exp(-6 * (t - q)) if t >= q else 0 for q in (0.12, 0.62, 3.55))
    lamp = 0.25 + 0.75 * ss(t, 3.0, 3.6)
    return dict(cam=(V((x, y, z)), V((0, y, z)), 24, 6.0, V((0.3, y, z))), hold=0.0, cut=True, secret=True, title=V((0, -3.65, 0)), tins=15, swing=3 * math.sin(t * 3), L=dict(lamp=lamp, lamp2=lamp, key=0.3 * lamp, front=2300 + 5200 * fl, frontlow=120 * lamp, title=420))


def pair(t, y0, v):
    """Both of them running up the trench: you in front, the sergeant behind, calling."""
    y = y0 + v * t
    you = man(E + V((-0.24, y, 0)), 180, t, [(0, "eek")], 1, head=(-13, 4 * math.sin(t * 5), 3 * math.sin(t * 11)))
    dash(you, you["root"], 180, t, v)
    s0_ = E + V((0.30, y - 0.95, 0))
    sg = man(s0_, 180, t, "angry", 2, head=(-12, -10, 0), speak=((0.2, 1.25),))
    dash(sg, s0_, 180, t + 0.21, v)
    w = 0.5 + 0.5 * math.sin(t * 13)
    hand(sg, "R", rel(s0_, 180, -0.40 - 0.06 * w, 0.30 + 0.24 * w, 1.62 + 0.10 * w), (-0.8, 0.2, -0.6), (-0.2, 0.6, 1), grip="open")
    return you, sg, y


def run_(t, d, say):
    sk = sum((shake(t, a, 0.06) for a, _ in BOOMS), V((0, 0, 0)))
    if t < 1.55:  # low, between the bags: the boots and the sky
        you, sg, y = pair(t, -8.6, 2.7)
        c = E + V((0.46, y + 2.75, 0.62)) + sk
        return dict(cam=(c, E + V((-0.02, y - 0.5, 1.28)) + sk * 0.5, 24, 4.0, E + V((0, y - 0.2, 1.3))), you=you, sarge=sg, out="war", booms=BOOMS, L=dict(sun=0.9, outF=60, char=14, charR=6))
    u = t - 1.55
    you, sg, y = pair(t, -15.16, 2.75)
    c = mix(E + V((-0.30, -5.6 + 1.2 * u, 2.10)), E + V((0.02, 1.25, 1.50)), ss(u, 0, 2.4)) + sk
    return dict(cam=(c, E + V((0.05, y - 0.8, 1.22)) + sk * 0.6, mix(24, 27, ss(u, 0, 3)), 3.6, E + V((0, y, 1.4))), cuts=(1.55,), you=you, sarge=sg, out="war", booms=BOOMS, L=dict(sun=0.9, outF=150, outB=60, char=10))


def slam(t, d, say):  # the door shuts by a hair
    bang = 0.55
    th = 66 * (1 - K.clamp(t / bang) ** 2.2) if t < bang else 0.0
    a = math.radians(th)
    leaf = R.HINGE + V((-math.cos(a), -math.sin(a), 0)) * 0.62
    n = V((math.sin(a), -math.cos(a), 0))
    rt = mix(leaf + n * 0.50, V((0.56, 2.52, 0)), ss(t, bang, bang + 0.3))
    push = 1 - ss(t, bang, bang + 0.35)
    sg = man(rt, 180 + th * push, t, [(0, "push"), (1.75, "tired"), (2.75, "eek")], 2, head=(4, 0, 0), lean=mix(12, 24, push))
    turn = ss(t, 1.75, 2.1)
    sg["yaw"] = mix(180 + th * push, 372, turn)
    w = 7.0 * ss(t, 0.75, 1.65)
    hub = V((0.53, 2.93, 1.18))
    for s, k in SIDES:
        q = 0.9 * math.sin(w * 1.0) + (0 if k > 0 else math.pi)
        h1 = leaf + n * 0.05 + V((0, 0, 1.24)) + V((-math.cos(a), -math.sin(a), 0)) * (0.18 * -k)
        h2 = hub + V((-0.19 * math.cos(q), -0.03, 0.19 * math.sin(q)))
        h3 = rel(V((0.56, 2.52, 0)), 372, k * 0.40, -0.26, 1.08)
        hand(sg, s, mix(mix(h1, h2, ss(t, bang + 0.05, bang + 0.25)), h3, turn), (k * 0.8, 0.5, -0.5), grip="open" if push > 0.5 or turn > 0.5 else "grip")
    yr = V((-0.55, 1.25, 0))
    pant = 0.5 + 0.5 * math.sin(t * 13)
    you = man(yr, 30, t, [(0, "eek"), (1.1, "o"), (2.75, "eek")], 1, base=sit(yr, 30), head=(-6 * pant, -46 * (1 - ss(t, 1.5, 1.9)), 0), look=(-0.4 * (1 - ss(t, 1.5, 1.9)), 0.1))
    you["lean"] = -6 + 7 * pant
    for s, k in SIDES:
        hand(you, s, rel(yr, 30, k * 0.36, -0.24, 0.07), (k * 0.8, -0.8, 0.2), (0, -0.4, -1), grip="open")
    sk = shake(t, bang, 0.045) + shake(t, 2.7, 0.05)
    c = mix(V((-0.95, -1.30, 1.10)), V((-0.55, -0.62, 1.16)), ss(t, 0.1, 2.2)) + sk
    return dict(cam=(c, mix(V((0.45, 2.4, 1.10)), V((0.10, 2.2, 1.02)), ss(t, 1.6, 2.3)) + sk * 0.5, 25, 3.2, mix(V((0.5, 2.5, 1.3)), V((0.0, 1.9, 1.1)), ss(t, 1.6, 2.2))), you=you, sarge=sg, door=th, wheel=-w, grit=(bang, 0.45, 2.8), tins=15, table=None,
                swing=16 * math.sin((t - bang) * 7) * math.exp(-max(0, t - bang) * 0.8) if t > bang else 0, L=dict(IN, gold=170 * (th > 0.5) * th / 66, char=9))  # fmt: skip


def dust(t, d, say):  # a lamp that does not make up its mind
    fl = 1.0 if math.sin(t * 43) * math.sin(t * 27) > -0.35 else 0.18
    fl = fl if t < 3.1 else 1.0
    ya, sa = V((-0.52, 1.30, 0)), V((0.56, 1.46, 0))
    up = 1 - ss(t, 2.9, 3.3)
    you = man(ya, 14, t, [(0, "worry"), (3.0, "calm")], 1, base=sit(ya, 14), head=(mix(4, -26, up), mix(-28, 6, up), 3), look=(-0.4 * (1 - up), 0.8 * up))
    sg = man(sa, -16, t, [(0, "o"), (3.0, "calm")], 2, base=sit(sa, -16), head=(mix(4, -26, up), mix(28, -8, up), -3), look=(0.4 * (1 - up), 0.8 * up))
    lap(you), lap(sg)
    c = mix(V((0.42, -0.55, 0.42)), V((0.16, -0.95, 0.60)), ss(t, 0, d))
    return dict(cam=(c, mix(V((0.06, 1.75, 1.55)), V((0.05, 1.7, 1.12)), ss(t, 1.8, d)), 22, 4.0, V((0, 1.35, 0.95))), you=you, sarge=sg, flick=fl, swing=11 * math.sin(t * 3.4) * math.exp(-t * 0.25), grit=(0.2, 0.1, 1.9), tins=15, table=None, L=dict(IN, char=5, cold=1.2))


def stock(t, d, say):  # two beds, a broken radio, fifteen tins
    hit = 1.52
    sa = V((0.72, 1.92, 0))
    sg = man(sa, 62, t, [(0, "sus"), (hit, "angry"), (2.1, "sad")], 2, head=(10, 10, 0), lean=10)
    w = ss(t, hit - 0.4, hit - 0.1)
    top = V((1.37, 1.55, 1.10))
    h = mix(top + V((-0.30, 0.10, 0.10)), top + V((-0.30, 0.10, 0.45)), w) if t < hit - 0.08 else mix(top + V((-0.30, 0.10, 0.45)), top + V((-0.10, 0.02, 0.02)), K.clamp((t - hit + 0.08) / 0.08))
    hand(sg, "L", rel(sa, 62, 0.24, 0.34, 0.92), grip="relax")
    hand(sg, "R", h, (-0.9, 0.2, -0.2), (0, 1, -0.5), grip="grip")
    ya = V((0.86, 2.62, 0))
    pt = ss(t, 1.9, 2.3)
    you = man(ya, 60 - 30 * pt, t, [(0, "calm"), (2.1, "smile")], 1, head=(-3, 24 * pt, 0))
    hand(you, "L", mix(rel(ya, 60, 0.25, 0.1, 0.82), V((1.12, 2.86, 1.40)), pt), (0.7, 0.2, -0.8), grip="point" if pt > 0.4 else "relax")
    hand(you, "R", rel(ya, 60 - 30 * pt, -0.27, 0.08, 0.80), grip="relax")
    k = seg(t, (0, 0), (0.75, 0.14), (1.45, 0.52), (1.95, 0.56), (2.6, 1.0), (d, 1.04))
    c = mix(V((-0.10, -0.75, 1.30)), V((1.05, 0.55, 1.66)), k)
    g = mix(V((-1.62, 2.2, 1.00)), V((1.46, 2.75, 1.36)), k)
    return dict(cam=(c, g, 26, 3.4, g + V((0, -0.2, 0))), you=you, sarge=sg, tins=15, swing=3 * math.sin(t * 2.2), L=dict(IN, char=6, cold=1.2))


def sum_(t, d, say):  # fifteen lines on the wall, fifteen tins, and your face
    if t < 2.62:
        n = 1 + int(K.clamp((t - 0.2) / 2.0) * 14.99)
        x0, z = -1.07 + 0.255 * ((n - 1) // 5 % 4) + 0.042 * ((n - 1) % 5), 2.12
        tip = V((x0 + 0.02, 3.17, z + 0.06 * math.sin(t * 40)))
        ya = V((-0.86, 2.72, 0.22))
        you = man(ya, 152, t, "think", 1, head=(-12, 8, 0), look=(-0.2, 0.5))
        hand(you, "L", rel(ya, 152, 0.26, 0.10, 0.85), grip="relax")
        hand(you, "R", tip + V((0.05, -0.10, -0.04)), (-0.4, -0.2, -0.9), (-0.3, 1, 0.3), grip="grip")
        c = mix(V((0.62, 1.62, 1.66)), V((0.36, 1.92, 1.78)), ss(t, 0, 2.6))
        return dict(cam=(c, V((-0.78, 3.0, 1.82)), 26, 2.8, V((-0.75, 2.95, 1.85))), cuts=(2.62,), you=you, chalk=(tip, (0.7, 0.3, 0)), days=n, tins=15, L=dict(IN, char=6))
    u = t - 2.62
    ya, sa = V((-0.52, 2.10, 0)), V((0.40, 2.16, 0))
    no = ss(u, 1.15, 1.35)
    you = man(ya, 12, t, [(0, "think"), (3.7, "worry")], 1, head=(2 + 2 * no, -14, 0), look=(-0.3, -0.3))
    sg = man(sa, -14, t, [(0, "think"), (3.75, "worry")], 2, head=(2, 14 + 8 * no * math.sin(u * 10) * (1 - ss(u, 1.6, 2.2)), 0), look=(0.2, -0.3))
    tn = V((-0.05, 1.72, 1.08))
    hand(you, "L", tn + V((-0.09, 0.05, 0.05)), (0.7, 0.3, -0.7), (0.4, 1, 0.2), grip="relax")
    hand(sg, "R", tn + V((0.09, 0.05, 0.05)), (-0.7, 0.3, -0.7), (-0.4, 1, 0.2), grip="relax")
    hand(you, "R", rel(ya, 12, -0.27, 0.08, 0.80), grip="relax")
    hand(sg, "L", rel(sa, -14, 0.27, 0.08, 0.80), grip="relax")
    c = mix(V((-0.05, -0.55, 1.36)), V((-0.05, 0.10, 1.34)), ss(u, 0, 2.6))
    return dict(cam=(c, V((-0.05, 2.1, 1.36)), 27, 2.6, V((-0.05, 1.95, 1.5))), cuts=(2.62,), you=you, sarge=sg, can=(tn, (0, 0, 0.1)), days=15, tins=14, gap=7, L=dict(IN, char=7))


s_run, s_sum = run_, sum_
