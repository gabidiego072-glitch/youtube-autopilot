"""Day one hundred, before anything is known: three knocks on the door."""

from film3d.bunker_largo.stage import *  # noqa: F403

KN = (0.55, 0.95, 1.35)
OLD = dict(days=99, beets=15, pile=22, draw=3, plant=(0, 0, 1), tomato=0.9, beard=3, table=None)
DIM = dict(lamp=0.55, lamp2=0.25, key=0.45, cold=1.35, char=5)


def knock(t, d, say):  # you, seen from behind the lamp, and the door that shakes
    st = sum((shake(t, q, 0.012) for q in KN), V((0, 0, 0)))
    turn = ss(t, 0.62, 0.95)
    rt = V((-0.55, 1.05, 0))
    you = man(rt, mix(40, 158, turn), t, [(0, "tired"), (0.6, "eek")], 1, head=(4 - 8 * turn, 10 * (1 - turn), 0), shrug=0.04 * turn, lean=4 - 6 * turn)
    both(you, lambda k: (k * mix(0.20, 0.16, turn), mix(0.26, 0.30, turn), mix(0.95, 1.18, turn)), "relax")
    cam = mix(V((-1.15, -2.55, 1.30)), V((-0.55, -1.35, 1.42)), ss(t, 0.2, d)) + st
    return dict(OLD, cam=(cam, V((0.30, 2.6, 1.12)), 22, 3.2, V((0.5, 3.0, 1.2))), you=you, knock=[t - q for q in KN if t >= q], mouse=dict(on="you", yaw=180, hat=True, arms=(-2.4 * turn - 0.3, -2.4 * turn - 0.3)), swing=2.5 * math.sin(t * 2.2), L=DIM, grit=(KN[0], 0.55, 2.9))


def nobody(t, d, say):  # your face
    rt = V((-0.35, 1.30, 0))
    gulp = ss(t, 2.0, 2.12) - ss(t, 2.2, 2.4)
    you = man(rt, 150, t, [(0, "eek"), (1.0, "worry"), (2.0, "eek")], 1, head=(-4 + 5 * gulp, -5 + 10 * ss(t, 1.1, 1.5), 3), look=(-0.25 + 0.6 * ss(t, 1.1, 1.3), 0.05), shrug=0.03 + 0.02 * gulp)
    both(you, lambda k: (k * 0.13, 0.27, 1.12, (-k * 0.3, -0.2, 1)), "open")
    c = rel(rt, 150, 0.32, 1.30 - 0.22 * ss(t, 0, d), 1.66)
    return dict(OLD, cam=(c, rel(rt, 150, 0.12, 0, 1.60), 30, 2.4, rel(rt, 150, 0, 0.15, 1.65)), you=you, mouse=dict(on="you", yaw=150, hat=True, arms=(-2.6, -2.6), bob=0.004 * math.sin(t * 50)), L=dict(DIM, keyW=40, coldW=50, char=7))


def wheel(t, d, say):  # the hand that goes to the wheel, and stops
    g = ss(t, 0.15, 1.2) - 0.35 * ss(t, 1.5, 1.8)
    rt = V((0.10, 2.28, 0))
    you = man(rt, 168, t, "worry", 1, head=(6, 0, 0), look=(0.1, -0.2), lean=8)
    h = V((0.42, 2.92, 1.20))
    tr = 0.006 * math.sin(t * 47)
    hand(you, "L", mix(rel(rt, 168, 0.25, 0.25, 1.05), rel(rt, 168, 0.1, 0.25, 1.05), 0), grip="relax")
    hand(you, "R", mix(rel(rt, 168, -0.30, 0.20, 1.0), h, g) + V((tr, 0, tr)), way=(0, -1, 0.1), grip="open")
    c = mix(V((1.45, 1.75, 1.55)), V((1.20, 1.98, 1.42)), ss(t, 0, d))
    return dict(OLD, cam=(c, V((0.42, 2.95, 1.24)), 27, 2.4, V((0.45, 2.94, 1.22))), you=you, L=dict(DIM, char=6, keyW=0))


def wall(t, d, say):  # he turns round: the wall at the back of the room, covered with a blanket of shadow
    turn = ss(t, 0.1, 1.0)
    rt = V((0.60, 0.70, 0))
    you = man(rt, mix(160, 16, turn), t, [(0, "worry"), (1.0, "tired")], 1, head=(0, -10 * (1 - turn), 0), look=(-0.1, 0))
    rest(you)
    c = mix(V((1.35, 2.35, 1.72)), V((1.12, 1.90, 1.62)), ss(t, 0, d))
    return dict(OLD, cam=(c, mix(V((0.3, 0.2, 1.35)), V((-0.35, -3.0, 1.15)), ss(t, 0.2, 1.5)), 22, 3.0, mix(rt + V((0, 0, 1.6)), V((-0.7, -3.2, 1.2)), ss(t, 0.9, 1.8))), you=you, L=dict(lamp=0.35, lamp2=0.55, keyW=30, coldW=70, key=0.1, cold=0.3, char=4), swing2=5 * math.sin(t * 1.8), curtain=True)
