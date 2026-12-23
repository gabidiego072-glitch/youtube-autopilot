"""What stands up on each spread: a forest, the sea, a castle at night. Everything is cut from card."""

from __future__ import annotations

import math
import random

from film3d.lib import kit as K
from film3d.libro import book as B
from film3d.libro import folio as T

V, L, paper = K.V, B.Layer, B.paper
MOVE = []  # functions (Bake, frame, t)


def pop(t, a, b):
    """Loose pieces only unfold once the page is open enough to hide the trick, and fold before it turns."""
    up = K.clamp((t - a) / 0.5)
    return max(1e-3, up * (1 + 0.9 * (1 - up) * up * 1.6) * (1 - K.ss(t, b, b + 0.32)))


def arc(u, v, r, a0=0.0, a1=360.0, n=36, ry=None):
    ry = ry or r
    return [(u + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), v + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + (abs(a1 - a0) < 359))]


def pine(u, h, w, v0=-0.03, tiers=5):
    r, le = [], []
    for i in range(tiers):
        b, t = v0 + 0.10 * h + 0.86 * h * i / tiers, 1 - i / tiers
        r += [(u + w / 2 * t, b), (u + w / 2 * (t - 1 / tiers) * 0.72 + 0.004, b + 0.86 * h / tiers * 0.80)]
        le += [(u - w / 2 * t, b), (u - w / 2 * (t - 1 / tiers) * 0.72 - 0.004, b + 0.86 * h / tiers * 0.80)]
    k = 0.045 * w
    return [(u + k, v0), (u + k, v0 + 0.10 * h), *r, (u, v0 + h), *le[::-1], (u - k, v0 + 0.10 * h), (u - k, v0)]


def hills(w, base, amp, freq, ph, n=60, rough=0.0, seed=0):
    rng = random.Random(seed)
    top = [(-w + 2 * w * i / n, base + amp * math.sin(freq * (-1 + 2 * i / n) + ph) + 0.4 * amp * math.sin(2.3 * freq * (-1 + 2 * i / n) + 2 * ph) + rng.uniform(-rough, rough)) for i in range(n + 1)]
    return [(-w, -0.04), (w, -0.04), *top[::-1]]


def rect(u0, u1, v0, v1):
    return [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]


def forest():
    k = 0
    sky, sunm, ray = paper("p_haze", "#cfe6d2"), paper("p_sun", "#ffb62a", 0.18), paper("p_ray", "#ff9d3a", 0.15)
    greens = [paper(f"p_g{i}", c) for i, c in enumerate(("#8cc6b0", "#4aa58a", "#2f8a63", "#5fae3e", "#2f7a3a", "#a8cf4a"))]
    trunk, cream, brown, red = paper("p_trunk", "#8a5a3a"), paper("p_cream", "#fff2dc"), paper("p_deer", "#c9783a"), paper("p_red", "#e24a3a")
    a = L(k, 0.60, -1)
    sun = a.rider(0.001, 0.30, 0.0)
    for i in range(16):
        q = i * math.tau / 16
        B.card("ray", [(0.27 * math.cos(q - 0.11), 0.27 * math.sin(q - 0.11)), (0.27 * math.cos(q + 0.11), 0.27 * math.sin(q + 0.11)), ((0.42 if i % 2 else 0.36) * math.cos(q), (0.42 if i % 2 else 0.36) * math.sin(q))], ray, sun, 0.008)
    B.card("disc", arc(0, 0, 0.255), sunm, sun, 0.018)
    B.card("disc2", arc(0, 0, 0.19), paper("p_sun2", "#ffcf4a", 0.22), sun, 0.027)

    def rise(b, f, t):
        u = K.ss(t, 1.25, 2.5)
        b.put(sun, "location", f, (0.001, 0, 0.40 + 0.62 * u + 0.02 * math.sin(6 * t) * u * (1 - K.ss(t, 2.5, 3.2))))
        b.put(sun, "rotation_euler", f, (0, 0.55 * t, 0))
        b.put(sun, "scale", f, (pop(t, 1.0, 4.4),) * 3)

    MOVE.append(rise)
    b1 = L(k, 0.50, -1)
    b1.add([(-0.80, -0.04), (0.80, -0.04), (0.80, 0.40), (0.60, 0.62), (0.44, 0.47), (0.27, 0.72), (0.06, 0.50), (-0.16, 0.80), (-0.40, 0.52), (-0.58, 0.68), (-0.80, 0.42)], greens[0])
    for u, h in ((0.27, 0.72), (-0.16, 0.80), (-0.58, 0.68), (0.60, 0.62)):
        b1.add([(u, h + 0.002), (u + 0.075, h - 0.095), (u + 0.03, h - 0.075), (u, h - 0.12), (u - 0.035, h - 0.08), (u - 0.085, h - 0.10)], cream, 0.008)
    c = L(k, 0.30, -1, lambda t: V((0.006 * math.sin(1.9 * t), 0, 0)))
    c.add(hills(0.80, 0.16, 0.05, 4, 0.5), greens[1])
    for u, h, w in ((-0.66, 0.92, 0.34), (-0.42, 0.70, 0.27), (0.45, 0.78, 0.29), (0.68, 1.02, 0.36)):
        c.add(pine(u, h, w), greens[1], 0.007)
    d = L(k, 0.10, 1, lambda t: V((0.007 * math.sin(1.7 * t + 1), 0, 0)))
    d.add(hills(0.82, 0.13, 0.04, 5, 2), greens[2])
    for u, h, w in ((-0.55, 0.66, 0.28), (0.30, 0.50, 0.22), (0.56, 0.70, 0.28)):
        d.add(pine(u, h, w), greens[2], 0.007)
    for u, v, r in ((-0.26, 0.42, 0.115),):
        d.add(rect(u - 0.012, u + 0.012, 0, v), trunk, 0.006)
        d.add(arc(u, v, r), greens[3], 0.013)
        for q in range(5):
            d.add(arc(u + 0.06 * math.cos(q * 1.26), v + 0.06 * math.sin(q * 1.26), 0.016, n=12), red, 0.021)
    e = L(k, -0.16, 1)
    e.add(hills(0.82, 0.10, 0.035, 4, 4), greens[3])
    # a deer
    x = 0.20
    for u in (x - 0.095, x - 0.065, x + 0.065, x + 0.095):
        e.add([(u - 0.011, 0.06), (u + 0.011, 0.06), (u + 0.016, 0.24), (u - 0.016, 0.24)], brown, 0.010)
    e.add(arc(x, 0.255, 0.125, ry=0.062), brown, 0.017)
    e.add([(x - 0.115, 0.24), (x - 0.055, 0.28), (x - 0.125, 0.43), (x - 0.175, 0.42)], brown, 0.018)
    e.add(arc(x + 0.125, 0.285, 0.022, ry=0.03, n=14), cream, 0.022)
    for q in range(4):
        e.add(arc(x - 0.02 + 0.035 * q, 0.275 - 0.012 * (q % 2), 0.009, n=10), cream, 0.024)
    head = e.rider(x - 0.150, 0.43, 0.026)
    B.card("dh", arc(-0.022, 0.0, 0.055, ry=0.034), brown, head, 0)
    B.card("dn", arc(-0.070, -0.008, 0.012, n=12), paper("p_ink", "#2a1c18"), head, 0.006)
    B.card("dey", arc(-0.022, 0.010, 0.0075, n=12), paper("p_ink", "#2a1c18"), head, 0.006)
    B.card("dea", [(0.012, 0.02), (0.055, 0.045), (0.022, 0.0)], brown, head, 0.004)
    for q in (0.0, 0.028):
        for pts in ([(q, 0.03), (q + 0.010, 0.03), (q + 0.024, 0.11), (q + 0.052, 0.17), (q + 0.014, 0.125)], [(q + 0.012, 0.075), (q + 0.018, 0.085), (q - 0.020, 0.125)]):
            B.card("ant", pts, cream, head, -0.004)

    def nod(b, f, t):
        b.put(head, "rotation_euler", f, (0, 0.30 * K.ss(t, 2.2, 2.6) * (1 - K.ss(t, 3.1, 3.5)), 0))

    MOVE.append(nod)
    g = L(k, -0.42, 1, lambda t: V((0.008 * math.sin(2.1 * t + 2), 0, 0)))
    g.add(hills(0.83, 0.07, 0.03, 6, 1), greens[4])
    rng = random.Random(3)
    for u in (-0.70, -0.52, 0.55, 0.72):
        r = rng.uniform(0.10, 0.14)
        g.add(arc(u, 0.09, r, 0, 180), greens[4], 0.007)
    for i in range(11):
        u = -0.72 + 0.145 * i
        if abs(u) > 0.02:
            h = rng.uniform(0.16, 0.24)
            g.add([(u - 0.004, 0), (u + 0.004, 0), (u + 0.004, h), (u - 0.004, h)], greens[5], 0.012)
            m = (red, cream, sunm)[i % 3]
            g.add([(u + p[0], h + p[1]) for p in B.star(0.036, 6, 0.55)], m, 0.017)
            g.add(arc(u, h, 0.012, n=10), ray, 0.024)
    j = L(k, -0.66, 1)
    j.add([(-0.83, -0.04), (0.83, -0.04)] + [(0.83 - 1.66 * i / 66, 0.05 + 0.045 * (i % 2) + 0.03 * abs(0.83 - 1.66 * i / 66)) for i in range(67)], greens[5])
    birds(a, sky, 3)


def birds(layer, _m, n):
    m = paper("p_bird", "#ffffff")
    for i in range(n):
        o = layer.rider((-0.50, 0.46, -0.30)[i], (0.98, 1.12, 1.24)[i], 0.06)
        ws = []
        for q in (-1, 1):
            w = K.empty("wing", (0, 0, 0), o)
            B.card("wg", [(0, 0.012), (q * 0.075, 0.045), (q * 0.11, 0.018), (q * 0.05, 0.004), (0, -0.016)], m, w, 0, 0.003)
            ws.append((w, q))

        def fly(b, f, t, o=o, ws=ws, i=i):
            x0, z0 = (-0.50, 0.46, -0.30)[i], (0.98, 1.12, 1.24)[i]
            b.put(o, "location", f, (x0 + 0.10 * math.sin(0.9 * t + 2 * i) + 0.0, -0.06, z0 + 0.03 * math.sin(2.3 * t + i)))
            b.put(o, "scale", f, (pop(t, 1.15 + 0.1 * i, 4.4),) * 3)
            for w, q in ws:
                b.put(w, "rotation_euler", f, (0, -q * 0.62 * math.sin(9.5 * t + i), 0))

        MOVE.append(fly)


def waves(n, base, amp, ph, w=0.83, curl=0.030):
    """The edge of a wave: scallops with a small crest."""
    top = []
    for i in range(n):
        u0, u1 = -w + 2 * w * i / n, -w + 2 * w * (i + 1) / n
        for q in range(8):
            x = q / 8
            top.append((u0 + (u1 - u0) * x + curl * x * x * 0.6, base + amp * math.sin(3.1 * u0 + ph) + curl * 1.9 * x**1.7))
    return [(-w, -0.04), (w, -0.04), (w, base), *top[::-1]]


def sea():
    k = 1
    blues = [paper(f"p_b{i}", c) for i, c in enumerate(("#174a78", "#1f6a9c", "#2b8fc0", "#4fb8d6", "#8edbe4"))]
    foam, wood, red, orange, peach = paper("p_foam", "#f6fbfa"), paper("p_hull", "#8a4a2c"), paper("p_red", "#e24a3a"), paper("p_dusk", "#ff8f4a", 0.35), paper("p_peach", "#ffc79a", 0.15)
    a = L(k, 0.60, -1)
    for i, (r, m) in enumerate(((0.56, peach), (0.44, paper("p_dusk2", "#ffab66", 0.25)), (0.32, orange))):
        a.add(arc(0, 0.42, r, 0, 180, 48), m, 0.008 * i)
    a.add(rect(-0.56, 0.56, -0.04, 0.42), peach)
    cl = []
    for u, v, s in ((-0.50, 0.86, 1.0), (0.50, 0.98, 0.85), (0.34, 0.70, 0.7), (-0.32, 1.10, 0.6)):
        o = a.rider(u, v, 0.05)
        for q, (dx, r) in enumerate(((-0.10, 0.052), (-0.02, 0.080), (0.08, 0.060))):
            B.card("cl", arc(dx * s, 0, r * s, 0, 180, 18), foam, o, 0.006 * q)
        cl.append((o, u, v))

    def drift(b, f, t):
        for i, (o, u, v) in enumerate(cl):
            b.put(o, "location", f, (u + 0.05 * math.sin(0.8 * t + i * 1.7), -0.05, v + 0.008 * math.sin(2 * t + i)))
            b.put(o, "scale", f, (pop(t, 5.25 + 0.07 * i, 8.6),) * 3)

    MOVE.append(drift)
    slide = lambda a_, w_, p_, z_=0.012: lambda t: V((a_ * math.sin(w_ * t + p_), 0, z_ * math.sin(1.3 * w_ * t + p_)))  # noqa: E731
    b1 = L(k, 0.44, -1, slide(0.03, 1.5, 0))
    b1.add(waves(7, 0.30, 0.03, 0.2), blues[0])
    # a lighthouse on its rock
    h = L(k, 0.30, -1)
    h.add([(-0.80, -0.04), (-0.34, -0.04), (-0.40, 0.20), (-0.50, 0.33), (-0.66, 0.34), (-0.80, 0.18)], paper("p_rock", "#5a5a72"))
    for i in range(5):
        v0, v1 = 0.33 + 0.105 * i, 0.33 + 0.105 * (i + 1)
        w0, w1 = 0.088 - 0.007 * i, 0.088 - 0.007 * (i + 1)
        h.add([(-0.58 - w0, v0), (-0.58 + w0, v0), (-0.58 + w1, v1), (-0.58 - w1, v1)], red if i % 2 == 0 else foam, 0.008)
    h.add(rect(-0.65, -0.51, 0.855, 0.878), wood, 0.014)
    h.add(rect(-0.622, -0.538, 0.878, 0.965), K.glow("beacon", "#ffd98a", 7), 0.010)
    h.add([(-0.655, 0.965), (-0.505, 0.965), (-0.58, 1.05)], red, 0.012)
    c = L(k, 0.24, -1, slide(0.035, 1.7, 2.0))
    c.add(waves(6, 0.235, 0.025, 1.5), blues[1])
    # the ship rocks on a wave of its own
    s = L(k, 0.06, 1)
    ship = s.rider(0.10, 0.20, 0.0)
    B.card("hull", [(-0.30, 0.13), (-0.25, -0.08), (0.20, -0.08), (0.34, 0.17), (0.20, 0.11), (-0.18, 0.11)], wood, ship, 0.004)
    B.card("hull2", [(-0.285, 0.075), (-0.275, 0.035), (0.265, 0.035), (0.285, 0.075)], paper("p_gold", "#f0b84a"), ship, 0.012)
    B.card("cab", rect(-0.29, -0.16, 0.12, 0.215), wood, ship, 0.0)
    for q in range(5):
        B.card("port", arc(-0.18 + 0.085 * q, 0.0, 0.017, n=14), K.glow("portl", "#ffcf7a", 4), ship, 0.014)
    for u, h0 in ((-0.13, 0.66), (0.09, 0.80)):
        B.card("mast", rect(u - 0.007, u + 0.007, 0.08, h0), wood, ship, 0.0)
        z, n = 0.17, 3 if u > 0 else 2
        for i in range(n):
            hh, ww = 0.185 - 0.022 * i, 0.125 - 0.022 * i
            pts = [(u - ww, z), (u + ww, z)] + [(u + ww * (0.86 + 0.10 * math.sin(math.pi * q / 6)), z + hh * q / 6) for q in range(1, 7)] + [(u - ww * (0.86 - 0.06 * math.sin(math.pi * q / 6)), z + hh * q / 6) for q in range(6, 0, -1)]
            B.card("sail", pts, foam, ship, 0.016)
            B.card("band", [(u - ww * 0.93, z + hh * 0.40), (u + ww * 0.93, z + hh * 0.40), (u + ww * 0.93, z + hh * 0.60), (u - ww * 0.90, z + hh * 0.60)], red, ship, 0.0215, 0.003)
            z += hh + 0.012
    B.card("jib", [(0.13, 0.16), (0.335, 0.175), (0.11, 0.62)], foam, ship, 0.008)
    flag = K.empty("flag", (0.09, 0, 0.80), ship)
    B.card("flagc", [(0, 0), (0.12, -0.028), (0, -0.056)], red, flag, 0.004)

    def sail(b, f, t):
        b.put(ship, "location", f, (0.10 + 0.03 * math.sin(1.1 * t), 0, 0.225 + 0.018 * math.sin(2.3 * t)))
        b.put(ship, "scale", f, (pop(t, 5.1, 8.6),) * 3)
        b.put(ship, "rotation_euler", f, (0, 0.085 * math.sin(2.3 * t + 0.9), 0))
        b.put(flag, "rotation_euler", f, (0, 0.18 * math.sin(8 * t), 0.4 * math.sin(6 * t)))

    MOVE.append(sail)
    d = L(k, -0.10, 1, slide(0.04, 1.9, 4.0))
    d.add(waves(6, 0.185, 0.02, 3), blues[2])
    fish(d)
    e = L(k, -0.32, 1, slide(0.045, 2.1, 1.0))
    e.add(waves(5, 0.135, 0.02, 4.5), blues[3])
    g = L(k, -0.52, 1, slide(0.05, 2.3, 3.0))
    g.add(waves(5, 0.085, 0.015, 0.5), blues[4])
    j = L(k, -0.70, 1, slide(0.05, 2.5, 5.0, 0.006))
    j.add(waves(6, 0.030, 0.010, 2.0), foam)


def fish(layer):
    m, y = paper("p_fish", "#ff7a3c"), paper("p_gold", "#f0b84a")
    for i, (u0, t0) in enumerate(((-0.62, 5.9), (0.25, 6.7), (-0.40, 7.4))):
        o = layer.rider(u0, 0.0, -0.03)
        B.card("fs", arc(0, 0, 0.062, ry=0.032, n=20), m, o, 0)
        B.card("ft", [(-0.050, 0), (-0.105, 0.040), (-0.090, 0), (-0.105, -0.040)], y, o, 0.004)
        B.card("fe", arc(0.034, 0.008, 0.008, n=10), paper("p_ink", "#2a1c18"), o, 0.006)

        def jump(b, f, t, o=o, u0=u0, t0=t0):
            x = K.clamp((t - t0) / 0.85)
            b.put(o, "location", f, (u0 + 0.32 * x, 0.03, 0.02 + 1.35 * x * (1 - x)))
            b.put(o, "rotation_euler", f, (0, -math.atan2(1.35 * (1 - 2 * x), 0.62), 0))

        MOVE.append(jump)


def tower(layer, u, w, h, wall, roof, lamps, rh=0.24, w0=0.0, crown=True):
    layer.add(rect(u - w / 2, u + w / 2, -0.04, h), wall, w0)
    if crown:
        layer.add(rect(u - w / 2 - 0.016, u + w / 2 + 0.016, h - 0.045, h), wall, w0 + 0.008)
    layer.add([(u - w / 2 - 0.035, h), (u + w / 2 + 0.035, h), (u + 0.02, h + rh * 0.55), (u, h + rh), (u - 0.02, h + rh * 0.55)], roof, w0 + 0.012)
    layer.add([(u + 0.001, h + rh - 0.01), (u + 0.008, h + rh - 0.01), (u + 0.008, h + rh + 0.075), (u + 0.001, h + rh + 0.075)], paper("p_gold", "#f0b84a"), w0 + 0.010)
    fl = layer.rider(u + 0.008, h + rh + 0.072, w0 + 0.010)
    B.card("fl", [(0, 0), (0.075, -0.022), (0, -0.044)], paper("p_red", "#e24a3a"), fl, 0)
    MOVE.append(lambda b, f, t: b.put(fl, "rotation_euler", f, (0, 0.16 * math.sin(7 * t + 9 * u), 0.5 * math.sin(5 * t + 5 * u))))
    z = 0.14
    while z < h - 0.10:
        ww = 0.024
        pts = [(u - ww, z), (u + ww, z)] + arc(u, z + 0.05, ww, 0, 180, 10)
        layer.add([(p[0] + 0.0, p[1]) for p in pts], lamps[int(z * 7 + abs(u) * 11) % len(lamps)], w0 + 0.0115, thick=0.004)
        z += 0.17


def castle():
    k = 2
    lamps = [K.glow(f"lamp{i}", "#ffbe5c", 0.0) for i in range(5)]
    night = [paper(f"p_n{i}", c) for i, c in enumerate(("#2c2f66", "#3f3f86", "#5a4f9e"))]
    rose, cream, lilac, roof, roof2 = paper("p_rose", "#e8a0a8"), paper("p_wall", "#f2dcc4"), paper("p_lilac", "#c3a8dc"), paper("p_roof", "#3a5fb0"), paper("p_roof2", "#b8447a")
    a = L(k, 0.62, -1)
    a.add(arc(0.0, 0.72, 0.60, 0, 180, 60), night[0])
    a.add(rect(-0.60, 0.60, -0.04, 0.72), night[0])
    a.add(arc(-0.30, 0.98, 0.135), paper("p_moon", "#fff0c0", 1.3), 0.010)
    rng = random.Random(12)
    for _ in range(26):
        u, v = rng.uniform(-0.55, 0.55), rng.uniform(0.55, 1.28)
        if math.hypot(u, max(0, v - 0.72)) < 0.55 and abs(u) > 0.02 and math.hypot(u + 0.30, v - 0.98) > 0.17:
            a.add([(u + p[0], v + p[1]) for p in B.star(rng.uniform(0.010, 0.022), 4, 0.35)], paper("p_star", "#ffe9a8", 1.6), 0.009, thick=0.003)
    b1 = L(k, 0.52, -1)
    b1.add([(-0.80, -0.04), (0.80, -0.04), (0.80, 0.36), (0.62, 0.55), (0.45, 0.42), (0.20, 0.60), (-0.12, 0.44), (-0.44, 0.63), (-0.62, 0.45), (-0.80, 0.50)], night[1])
    c = L(k, 0.40, -1)  # the keep
    tower(c, 0.0, 0.30, 0.86, cream, roof, lamps, 0.36)
    tower(c, -0.27, 0.16, 0.70, lilac, roof2, lamps, 0.26, 0.004)
    tower(c, 0.27, 0.16, 0.76, lilac, roof2, lamps, 0.28, 0.004)
    d = L(k, 0.20, -1)
    tower(d, -0.46, 0.18, 0.56, rose, roof, lamps, 0.27)
    tower(d, 0.47, 0.18, 0.60, rose, roof, lamps, 0.27)
    tower(d, -0.68, 0.13, 0.36, cream, roof2, lamps, 0.20)
    tower(d, 0.69, 0.13, 0.40, cream, roof2, lamps, 0.20)
    d.add(rect(-0.40, 0.40, -0.04, 0.34), rose, 0.0)
    e = L(k, 0.04, 1)  # the wall and its gate
    top = []
    for i in range(27):
        u = -0.78 + 0.06 * i
        top += [(u - 0.015, 0.26 if i % 2 else 0.225), (u + 0.015, 0.26 if i % 2 else 0.225)]
    e.add([(-0.80, -0.04), (0.80, -0.04), *top[::-1]], cream)
    e.add([(-0.085, -0.04), (0.085, -0.04), *arc(0, 0.10, 0.085, 0, 180, 16)], K.glow("gate", "#ffb04a", 1.6), 0.008)
    for u in (-0.62, -0.44, -0.27, 0.27, 0.44, 0.62):
        e.add([(u - 0.016, 0.09), (u + 0.016, 0.09), *arc(u, 0.13, 0.016, 0, 180, 8)], lamps[int(abs(u) * 20) % 5], 0.007, thick=0.004)
    g = L(k, -0.30, 1)  # houses on both sides
    for u, w, h, m, q in ((-0.72, 0.17, 0.17, lilac, roof), (-0.53, 0.16, 0.23, cream, roof2), (-0.35, 0.14, 0.15, rose, roof), (0.36, 0.15, 0.18, cream, roof2), (0.54, 0.16, 0.24, rose, roof), (0.73, 0.16, 0.16, lilac, roof2)):
        g.add(rect(u - w / 2, u + w / 2, -0.04, h), m)
        g.add([(u - w / 2 - 0.02, h), (u + w / 2 + 0.02, h), (u, h + 0.11)], q, 0.007)
        for x in (-0.035, 0.035):
            g.add(rect(u + x - 0.016, u + x + 0.016, 0.06, 0.10), lamps[int(abs(u + x) * 30) % 5], 0.007, thick=0.004)
    g.add([(-0.80, -0.04), (-0.26, -0.04), (-0.26, 0.015), (-0.80, 0.03)], night[2], 0.012)
    g.add([(0.27, -0.04), (0.80, -0.04), (0.80, 0.03), (0.27, 0.015)], night[2], 0.012)
    j = L(k, -0.58, 1)
    j.add(hills(0.83, 0.03, 0.02, 5, 1), night[2])
    for u, h in ((-0.72, 0.30), (-0.58, 0.22), (-0.42, 0.16), (0.44, 0.17), (0.60, 0.24), (0.74, 0.31)):
        j.add(pine(u, h, 0.40 * h + 0.03), paper("p_teal", "#2f7a88"), 0.007)

    def light(b, f, t):
        for i, m in enumerate(lamps):
            u = t - T.LIGHTS - 0.13 * i
            on = K.clamp(u * 9) * (1 + 0.6 * math.exp(-6 * max(0, u)))
            b.put(m.node_tree, 'nodes["Emission"].inputs[1].default_value', f, 0.12 + 5.0 * on)

    MOVE.append(light)


def build():
    forest()
    sea()
    castle()
