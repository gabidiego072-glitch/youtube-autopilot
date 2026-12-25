"""Day twenty-three: somebody knocks on the other side of the wall."""

from film3d.bunker_largo.stage import *  # noqa: F403

D23 = dict(days=23, beets=13, pile=18, table=None)
NW = dict(lamp=0.0, lamp2=0.22, keyW=26, coldW=130, cold=1.6, key=0.06)
EAR = V((-0.42, -2.62, 0))  # where you listen, by the pipe
MIDY = RM.MID / 2


def cutcam(x, y, z, lens=26, ty=None, tz=None, tx=0.2):
    return (V((x, y, z)), V((tx, y if ty is None else ty, z if tz is None else tz)), lens, 7.0, V((-0.2, y if ty is None else ty, 1.2)))


def nilo_at(p, yaw, t, mood, seed=5.0, **kw):
    """Nilo in the coordinates of your room: he stands where you would, on the other side."""
    return man(B(p), yaw + 180, t, mood, seed, **kw)


def spoonat(p, tip, up=0.55):
    """The spoon in a fist: its head touches tip."""
    d = (V(tip) - V(p)).normalized()
    return (V(tip) - d * 0.20, aim(d))


def tapper(p, s, at, knock_, t, side):
    """A hand with a spoon that hits the pipe at the seconds knock_. at: the point of the pipe; side: where the hand comes from."""
    k = knocks(t, knock_)
    tip = V(at) + V(side) * (0.055 + 0.16 * (1 - k))
    h = tip + (V(side) * 0.8 + V((0, 0, -0.55))).normalized() * 0.20
    hand(p, s, h, grip="grip")
    return spoonat(h, tip)


def night(t, d, say):  # the pipe begins to talk
    B0 = (3.75, 4.15, 4.55)
    ya, sa = V((-0.95, -0.35, 0)), V((-1.25, 0.72, 0))
    o = ss(t, 3.95, 4.1)
    you = man(ya, 24, t, [(0, "sleep"), (3.95, "wow")], 1, base=sit(ya, 24), head=(mix(18, -4, o), mix(0, -20, o), 6 * (1 - o)), look=(-0.4 * o, 0))
    sg = man(sa, 40, t, "sleep", 2, base=sit(sa, 40), head=(16 - 3 * math.sin(t * 1.9), 0, -12))
    sg["mouth"] = {"o": 0.5 + 0.5 * math.sin(t * 1.9)}
    lap(you), lap(sg)
    c = mix(V((1.35, -0.55, 1.35)), V((-0.02, -1.65, 1.20)), ss(t, 0.3, 4.4))
    g = mix(V((-1.0, -0.6, 0.85)), V((-1.02, -3.0, 1.16)), ss(t, 0.6, 3.4))
    return dict(D23, cam=(c, g, 25, 2.8, mix(V((-1.0, -0.1, 0.9)), RM.JOINT, ss(t, 1.0, 3.0))), you=you, sarge=sg, blows=B0, free=(V((-0.1, -0.9, 1.9)), 12), L=dict(NW, char=2, charR=8), grit=None)


def listen(t, mood, j, look=(-0.3, 0.1)):
    """You, with your ear against the pipe that goes up."""
    p0 = V((-0.97, -2.27, 0))
    you = man(p0, 84, t, mood, 1, head=(0, -8, -16 * j), look=look, roll=-5 * j)
    hand(you, "R", V((-0.855, -2.63, 1.42)), (0.8, 0.35, -0.6), (0, -0.6, 0.8), grip="grip")
    return p0, you


def ear(t, d, say):
    B0 = (1.95, 2.25, 2.55)
    p0, you = listen(t, [(0, "think"), (2.0, "wow")], ss(t, 0.1, 0.6))
    hand(you, "L", rel(p0, 84, 0.26, 0.12, 0.86), grip="relax")
    c = mix(V((0.42, -2.18, 1.50)), V((0.18, -2.30, 1.53)), ss(t, 0, d))
    return dict(D23, cam=(c, V((-0.95, -2.42, 1.52)), 27, 2.4, V((-0.75, -2.3, 1.55))), you=you, blows=B0, L=dict(NW, keyW=36, charR=5, char=5))


def riser(t, mood, K0, head=(0, 0, 0), look=None, seed=1):
    """You next to the pipe that goes up, tapping it at the height of your eyes; the camera is by the wall."""
    p0 = V((-0.50, -2.12, 0))
    y = man(p0, -8, t, mood, seed, head=head, look=look)
    sp = tapper(y, "R", V((-0.95, -2.64, 1.50)), K0, t, (0.72, 0.62, 0.15))
    hand(y, "L", rel(p0, -8, 0.26, 0.12, 0.84), grip="relax")
    return y, sp


RCAM = (V((0.88, -3.18, 1.64)), V((0.66, -3.14, 1.62)), V((-0.66, -2.40, 1.50)))


def answer(t, d, say):  # a spoon, three knocks... and three knocks back
    K0, K1 = (1.72, 2.12, 2.52), (4.75, 5.12, 5.50)
    if t < 2.95:
        you, sp = riser(t, [(0, "smirk"), (1.5, "firm")], K0, look=(-0.35, -0.1))
        p0, yaw = you["root"], you["yaw"]
        if t < 1.3:
            w = ss(t, 0.75, 1.3)
            h = mix(rel(p0, yaw, -0.14, 0.34, 1.30), you["hands"]["R"][0], w)
            sp = (h, aim(mix(V((0.0, 0.0, 1.0)), sp[1] @ V((0, 0, 1)), w)))
            hand(you, "R", h, grip="grip")
        c = mix(RCAM[0], RCAM[1], ss(t, 0, 2.9))
        return dict(D23, cam=(c, RCAM[2], 25, 2.6, V((-0.62, -2.36, 1.55))), cuts=(2.95,), you=you, spoon=sp, blows=K0, L=dict(NW, keyW=46, charR=6, char=7))
    j = ss(t, 4.8, 5.0)
    p0, you = listen(t, [(0, "worry"), (4.78, "wow"), (5.6, "joy")], 1 - 0.7 * j, look=(mix(-0.3, 0.1, j), 0.1))
    h = rel(p0, 84, 0.20, 0.30, mix(1.02, 1.20, j))
    hand(you, "L", h, grip="grip")
    c = mix(V((0.42, -2.18, 1.50)), V((-0.02, -2.32, 1.55)), ss(t, 2.95, 5.0))
    return dict(D23, cam=(c, V((-0.95, -2.38, 1.52)), 27, 2.2, V((-0.75, -2.3, 1.55))), cuts=(2.95,), you=you, spoon=(h, aim(V((0.1, 0.1, 1)))), blows=K1, L=dict(NW, keyW=40, charR=5, char=5))


PIPEX = RM.PIPE.x


WBY = RM.WB


def nilo_pipe(t, mood, K0, seed=5.0, head=(0, 0, 0), look=None, x=-0.42):
    """Nilo by the pipe with his spoon, facing the wall and a little the open side of the doll's house."""
    p0 = V((x, WBY - 0.78, 0))
    n = man(p0, 154, t, mood, seed, head=head, look=look)
    sp = tapper(n, "L", V((PIPEX, WBY - 0.60, 1.25)), K0, t, (0.80, -0.35, 0.35))
    hand(n, "R", rel(p0, 154, -0.26, 0.10, 0.84), grip="relax")
    return n, sp


def you_pipe(t, mood, K0, head=(0, 0, 0), look=None, x=-0.42):
    p0 = V((x, RM.WA + 0.78, 0))
    y = man(p0, 26, t, mood, 1, head=head, look=look)
    sp = tapper(y, "R", V((PIPEX, RM.WA + 0.60, 1.25)), K0, t, (0.80, 0.35, 0.35))
    hand(y, "L", rel(p0, 26, 0.26, 0.10, 0.84), grip="relax")
    return y, sp


def reveal(t, d, say):  # the doll's house: there is another bunker
    on = ss(t, 2.95, 3.05) * (0.4 + 0.6 * ss(t, 3.15, 3.25))
    k = ss(t, 0.9, 3.0)
    you, sp = you_pipe(t, [(0, "o"), (1.2, "smile")], (4.6, 4.95), look=(-0.1, 0))
    nl, sb = nilo_pipe(t, [(0, "o"), (4.0, "smile")], (3.55, 3.85, 5.3), look=(0.1, 0))
    c = mix(V((7.4, -1.9, 1.75)), V((7.8, MIDY, 1.85)), k)
    sg = man(V((-1.05, 1.0, 0)), 60, t, "sleep", 2, base=sit(V((-1.05, 1.0, 0)), 60), head=(16, 0, -10))
    lap(sg)
    return dict(D23, cam=(c, V((0.0, mix(-1.75, MIDY, k), mix(1.45, 1.56, k))), mix(26, 28, k), 7.0, V((-0.4, MIDY, 1.3))), hold=0.0, cut=True, you=you, nilo=nl, sarge=sg, spoon=sp, spoonB=sb, blows=(3.55, 3.85, 4.6, 4.95, 5.3), flickB=on,
                L=dict(lamp=0.35, lamp2=0.95, keyW=30, coldW=25, lampB=1.15, keyB=45 * on, coldB=30 * on, stove=on, front=520 + 420 * on, frontlow=60 + 70 * on, key=0.1))  # fmt: skip


def code(t, d, say):  # one is yes, two is no, three is good night
    # "Un golpe es sí" 1.3 · "Dos golpes, no" 2.3 · "Y tres… buenas noches" 3.3
    K0, K1, K2 = (1.72,), (2.55, 2.82), (3.75, 4.0, 4.25)
    yes = ss(t, 1.8, 1.9) * (1 - ss(t, 2.4, 2.5))
    no = ss(t, 2.85, 2.95) * (1 - ss(t, 3.4, 3.5))
    slp = ss(t, 4.35, 4.7)
    nod = 10 * yes * abs(math.sin((t - 1.8) * 9))
    sh = 22 * no * math.sin((t - 2.85) * 15)
    you, sp = you_pipe(t, [(0, "smile"), (3.6, "smile"), (4.45, "sleep")], (*K0, *K2), head=(nod + 12 * slp, sh * 0.8, 0), look=(-0.1, 0))
    nl, sb = nilo_pipe(t, [(0, "smile"), (2.5, "firm"), (3.4, "smile"), (4.55, "sleep")], K1, head=(nod + 12 * slp, -sh, 0), look=(0.1, 0))
    for p in (you, nl):
        if slp > 0.5:
            p["mouth"] = {"smile": 1}
    fl = 1 - 0.75 * slp
    c = mix(V((3.9, MIDY, 1.55)), V((3.4, MIDY, 1.52)), ss(t, 0, d))
    return dict(D23, days=26, cam=(c, V((-0.42, MIDY, 1.40)), 27, 5.0, V((-0.42, MIDY + 0.6, 1.45))), hold=0.0, cut=True, you=you, nilo=nl, spoon=sp, spoonB=sb, blows=(*K0, *K1, *K2), flickB=fl, flick=fl, L=dict(SIDE, lamp=0.5, front=850, frontlow=90, keyW=50, keyB=50))


def friends(t, d, say):  # back to back, with a wall in between
    ya, na = V((-0.35, RM.WA + 0.42, 0)), V((-0.35, WBY - 0.42, 0))
    lau = 0.5 + 0.5 * math.sin(t * 11)
    a = ss(t, 0.9, 1.05) * (1 - ss(t, 2.2, 2.4))  # you laugh, then he laughs
    b = ss(t, 1.5, 1.7) * (1 - ss(t, 3.0, 3.2))
    e = ss(t, 3.7, 4.1)
    you = man(ya, 150, t, [(0, "smile"), (0.95, "joy"), (2.3, "smile")], 1, base=sit(ya, 150), head=(-6 - 6 * a * lau, -34, 10 * e), look=(-0.3 * (1 - e), 0.1))
    nl = man(na, 30, t, [(0, "smile"), (1.55, "joy"), (3.1, "smile")], 5, base=sit(na, 30), head=(-6 - 6 * b * lau, 34, -10 * e), look=(0.3 * (1 - e), 0.1))
    ty, tn = rel(ya, 150, -0.12, 0.36, 0.62), rel(na, 30, 0.12, 0.36, 0.62)
    for p, r0, y0, tt in ((you, ya, 150, ty), (nl, na, 30, tn)):
        for s, k in SIDES:
            hand(p, s, tt + rel(FAR * 0, y0, k * 0.085, -0.03, 0.05), (k * 0.8, 0.2, -0.5), (-k * 0.4, 1, 0.1), grip="relax")
    c = mix(V((4.6, MIDY, 1.05)), V((7.6, MIDY, 1.50)), ss(t, 0.2, d))
    return dict(D23, days=30, cam=(c, V((0.0, MIDY, mix(0.86, 1.30, ss(t, 0.2, d)))), 26, 5.0, V((-0.1, MIDY + 0.9, 0.9))), hold=0.0, cut=True, you=you, nilo=nl, t1=(ty, 2.4), t2=(tn, 0.4), blows=(), sarge=sleeper(t), L=dict(SIDE, front=1000, frontlow=130))


def sleeper(t, p=(-1.05, 1.0, 0)):
    sg = man(V(p), 60, t, "sleep", 2, base=sit(V(p), 60), head=(16 - 3 * math.sin(t * 1.9), 0, -10))
    sg["mouth"] = {"o": 0.5 + 0.5 * math.sin(t * 1.9)}
    lap(sg)
    return sg
