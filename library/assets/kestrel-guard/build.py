"""Kestrel Guard: armoured knight with the broadsword "Kestrel Wing".

Everything is measured from the reference sheet `01_A_pose` (865 px tall) and typed in as
(X, Y, y): X = pixels left of the body centre (the character's left), Y = pixels behind the
centre line of the side view, y = pixel row of the sheet. `K` turns pixels into metres.
The bind pose is the A-pose of the sheet.
"""
import math
import os

import numpy as np

from kit import *

SOLE, K = 871, 1.90 / 865

# painted steel: values between the lit and the shaded facets of the sheet
S, SL, SD, SX = "#495365", "#566275", "#3b4350", "#282d35"
RIM, RIML, RIMD = "#7d899a", "#929eaf", "#5c6675"
PALE = "#d6dde6"
G, GL, GD = "#d3a349", "#e6bf6a", "#94692a"
RED, REDL, REDD = "#8f2b30", "#9c3538", "#571a1d"
BLACK, BLACKL, VOID = "#302f33", "#3a3a41", "#08090c"
LEATHER, LEATHERD = "#4a342b", "#33231d"
GLOVE, GLOVEL = "#333237", "#434249"


def P(X, Y, y):
    return V((X, Y, SOLE - y))


def pts(**k):
    return {n: P(*p) for n, p in k.items()}


def edges(m, b, light, angle=16.0, to=PALE):
    """Two kinds of painted edge: faint where facets meet, bright where a plate ends."""
    m.bevel(b * 0.7, 1, angle=angle, max_angle=40, edge_light=light * 0.3, edge_to=to, convex=True, recalc=False)
    return m.bevel(b, 1, angle=40, edge_light=light, edge_to=to, convex=True, recalc=False)


def finish(m, t=4.0, b=0.9, edge=0.55, angle=16, wall=SX, inner=SX, to=PALE):
    """Sheet -> plate with thickness and pale worn edges."""
    m.weld(1e-3)
    if t:
        m.shell(t, wall, inner)
    return edges(m, b, edge, angle, to)


def both(m):
    return m.join(m.mirrored())


def solid(m, b=0.9, edge=0.5, angle=18, to=PALE):
    m.outward()
    return edges(m, b, edge, angle, to)


# ------------------------------------------------------------------ skeleton (pixels)
A_DOWN = 49.0
SH = P(103, 3, 199)  # shoulder joint
EA = V((math.cos(rad(A_DOWN)), 0, -math.sin(rad(A_DOWN))))  # along the arm
EH = V((math.sin(rad(A_DOWN)), 0, math.cos(rad(A_DOWN))))  # out of the back of the hand


def AP(a, Y, h):
    """Arm space: a along the arm from the shoulder joint, Y front/back, h towards the back of the hand."""
    return SH + EA * a + EH * h + V((0, Y, 0))


FINGERS = {  # name: (root a, root Y, spread degrees, half width, three lengths)
    "Index": (321, -26.5, -3.0, 8.2, (28, 23, 18)),
    "Middle": (323, -9.0, -0.5, 8.4, (30, 24, 19)),
    "Ring": (321, 8.6, 2.5, 8.0, (28, 23, 18)),
    "Pinky": (316, 25.5, 6.0, 7.2, (23, 18, 16)),
}
THUMB = [(275, -22, -8), (300, -38, -12), (322, -46, -14), (341, -49, -16)]
GRIP = (309, 0.0, -28.5)  # centre of a held grip, in arm space

SW = 1.05 * 865 / 1746  # sword sheet pixels -> body sheet pixels
PALM_R, PALM_L = 18 + 0.226804 * 1746, 18 + 0.117411 * 1746


def finger_line(name):
    a, y, spread, _, ls = FINGERS[name]
    d = V((math.cos(rad(spread)), math.sin(rad(spread)), 0))
    p = V((a, y, 0))
    out = [p]
    for l in ls:
        p = p + d * l
        out.append(p)
    return out


SIDES = (("Left", 1), ("Right", -1))
mir = lambda v, s: V((v.x * s, v.y, v.z))


def rig():
    r = humanoid(dict(
        hips=P(0, 0, 425), spine=P(0, 2, 362), chest=P(0, 4, 300), neck=P(0, 8, 160), head=P(0, 6, 118), top=P(0, 0, 6),
        shoulder=P(38, 6, 178), arm=SH, elbow=AP(138, 0, 0), wrist=AP(256, 0, 0), fingers=AP(320, 0, 0),
        leg=P(60, 0, 440), knee=P(75, 0, 611), ankle=P(83, 8, 806), toe=P(97, -58, 858), toeEnd=P(103, -113, 858),
    ))
    for sd, s in (("Left", 1), ("Right", -1)):
        m = lambda p: V((p.x * s, p.y, p.z))
        for n in FINGERS:
            l = finger_line(n)
            par = f"{sd}Hand"
            for i in range(3):
                r.add(f"{sd}Hand{n}{i+1}", m(AP(*l[i])), m(AP(*l[i + 1])), par)
                par = f"{sd}Hand{n}{i+1}"
        par = f"{sd}Hand"
        for i in range(3):
            r.add(f"{sd}HandThumb{i+1}", m(AP(*THUMB[i])), m(AP(*THUMB[i + 1])), par)
            par = f"{sd}HandThumb{i+1}"
        r.add(f"{sd}Pauldron", m(P(92, 3, 140)), m(P(170, 3, 170)), f"{sd}Shoulder")
        r.add(f"{sd}PauldronLow", m(P(110, 3, 170)), m(P(200, 3, 225)), f"{sd}Shoulder")
        r.add(f"{sd}Knee", m(P(76, -8, 611)), m(P(76, -68, 611)), f"{sd}UpLeg")
        for i, (x, y, x1, y1) in enumerate(((84, 372, 128, 424), (92, 386, 138, 471), (100, 400, 141, 534))):
            r.add(f"{sd}Tasset{i+1}", m(P(x, 0, y)), m(P(x1, 0, y1)), "Hips")
        for n, y0, x0, x1, hem in (("Front", -72, 52, 76, 546), ("Back", 60, 44, 70, 546)):
            ys = -86 if n == "Front" else 84
            line = [P(x0 + (x1 - x0) * t, y0 + (ys - y0) * t, 380 + (hem - 380) * t) for t in (0, 0.34, 0.67, 1)]
            r.chain(f"{sd}Skirt{n}", [m(p) for p in line], "Hips")
    r.chain("Tabard", [P(0, -80, 384), P(0, -80, 426), P(0, -79, 468), P(0, -77, 509)], "Hips")
    r.heel_y = 60
    g = AP(*GRIP)
    g = V((-g.x, g.y, g.z))
    r.add("Weapon", g, g + V((0, -40, 0)), "RightHand")
    r.add("WeaponTip", g + V((0, -(1764 - PALM_R) * SW, 0)), g + V((0, -(1764 - PALM_R) * SW - 20, 0)), "Weapon")
    r.add("WeaponBase", g + V((0, -(700 - PALM_R) * SW, 0)), g + V((0, -(700 - PALM_R) * SW - 20, 0)), "Weapon")
    for sd, s in SIDES:
        h = mir(WING_ROOT, s)
        r.add(f"{sd}Wing", h, h + mir(V((10, 0, 0)), s), "Chest")
        r.add(f"{sd}WingTip", h, h + mir(V((10, 0, 0)), s), "Chest")
    return r


# ------------------------------------------------------------------ helmet
def helmet():
    out = []
    # dome: left half, facet by facet
    p = pts(c0=(4, -65, 62), c1=(7, -50, 23), c2=(8, -8, 12), c3=(8, 33, 23), c4=(4, 54, 64),
            d1=(33, -31, 35), d2=(37, 0, 27), d3=(33, 27, 34),
            e0=(29, -57, 58), e1=(43, -34, 57), e2=(47, 0, 54), e3=(45, 28, 65), e4=(32, 46, 70), e5=(0, 55, 65),
            w0=(44.5, -20, 71), w1=(45, -16, 98), w2=(46, 10, 90), w3=(33, 38, 83), w4=(0, 44, 78))
    dome = facets(p, [
        ("c0 c1 d1 e0", S), ("c1 c2 d2 d1", SL), ("c2 c3 d3 d2", SL), ("c3 c4 e4 d3", S),
        ("d1 e1 e0", SL), ("d1 d2 e2 e1", SL), ("d2 d3 e3 e2", S), ("d3 e4 e3", SD), ("c4 e5 e4", S),
        ("e1 e2 w2 w1 w0", SD), ("e2 e3 w3 w2", SD), ("e3 e4 w3", SX), ("e4 e5 w4 w3", SX),
    ], "metal").facing(P(0, 0, 70))
    out.append(finish(both(dome), 3, 0.8, 0.35, wall=SD, inner=VOID))
    # comb from brow to nape
    line = [(-66, 66, 4.5, 1.5), (-57, 42, 5.5, 5), (-50, 20, 7.5, 6), (-9, 6, 8.5, 6), (34, 17.5, 8, 6), (57, 63.5, 4.0, 4)]
    rows = []
    for i, (y, h, w, up) in enumerate(line):
        a, b = line[max(i - 1, 0)], line[min(i + 1, len(line) - 1)]
        t = V((0, b[0] - a[0], a[1] - b[1])).normalized()
        n = V((0, -t.z, t.y))
        top = P(0, y, h)
        rows.append([top - n * (up + 3) + V((-w, 0, 0)), top - n * 2.2 + V((-w * 0.86, 0, 0)), top, top - n * 2.2 + V((w * 0.86, 0, 0)), top - n * (up + 3) + V((w, 0, 0))])
    comb = grid(rows, lambda i, j: (S if j in (0, 3) else RIM), "metal").facing(P(0, 0, 75))
    out.append(finish(comb, 0, 0.7, 0.65, 10))
    # nape flare
    p = pts(f0=(0, 43, 76), f1=(28, 38, 80), f2=(44, 10, 89), f3=(45.5, -20, 98),
            g0=(0, 56, 97), g1=(33, 51, 100), g2=(53, 14, 103), g3=(50, -22, 108))
    fl = rimmed(p, [("f0 g0 g1 f1", S), ("f1 g1 g2 f2", S), ("f2 g2 g3 f3", SD)],
                {"g0 g1": (8.5, RIM), "g1 g2": (8.5, RIM), "g2 g3": (7.5, RIMD)}, P(0, 0, 80))
    out.append(finish(both(fl), 4))
    # raised boss at the temple, growing out of the dome
    p = pts(a=(33.4, -31, 35), b=(37.4, 1, 27), c=(52.4, 7, 55), d=(50, -29, 55), e=(45, 13, 67), f=(44.5, -19, 71.5), g=(41, -39, 58), h=(40, 19, 44), i=(38, 0, 60))
    out.append(finish(both(facets(p, [("a b c d", mix(S, SL, 0.5)), ("d c e f", SD), ("a d g", S), ("d f g", SD), ("b h c", S), ("h e c", SD), ("h i e", SX), ("b i h", SX)], "metal").facing(P(0, 0, 50))), 0, 0.8, 0.5))
    # face plates with real slots
    top = lambda x: 86 - 17 * (x - 7) / 35
    bot = lambda x: 131 - 21 * (x - 7) / 35
    xs = [6.5, 10.5, 13.4, 18.2, 23.4, 28.2, 33, 36.8, 41.5, 47]
    pt = lambda x, y, lift=0: P(x + 0.78 * lift, -67 + 45 * (min(x, 41.5) - 7) / 34.5 + 1.7 * max(x - 41.5, 0) - 0.62 * lift, y)
    inset = lambda x: 6.5 if x > 42 else 0  # the outer strip bends back towards the temple
    lip = lambda x: 0 if x > 42 else 1.6
    rows = [[pt(x, top(x) + inset(x), lip(x)) for x in xs], [pt(x, top(x) + 4.8 + inset(x), lip(x)) for x in xs], [pt(x, top(x) + 9.8 + inset(x) * 0.6) for x in xs],
            [pt(x, bot(x) - 8.5 - inset(x) * 0.6) for x in xs], [pt(x, bot(x) - 4 - inset(x)) for x in xs], [pt(x, bot(x) - inset(x), 1.0) for x in xs]]

    def face(i, j):
        if i == 0:
            return RIMD
        return S

    fp = grid(rows, face, "metal", skip={(2, 2), (2, 4), (2, 6)}).facing(P(0, 10, 100))
    out.append(finish(both(fp), 4, 0.6, 0.45, 12, wall=SX))
    # cheek behind the face plate
    p = pts(a=(42, -29, 62), b=(42.5, -27, 84), c=(42.5, -27, 98), d=(41, -26, 107), e=(44, -10, 70), f=(44.6, -8, 90), g=(43, -10, 104))
    ear = facets(p, [("a e f b", SD), ("b f g d c", SD)], "metal").facing(P(0, 0, 90))
    out.append(finish(both(ear), 3, 0.6, 0.2, inner=VOID))
    # gold brow star, its wings lying on the brow
    p = pts(t=(0, -63.5, 38.5), s=(7.6, -68, 60), b=(0, -82, 78.5), u=(27, -62.5, 55), v=(28, -64, 62.5), x=(43.5, -41, 51.3), y=(44, -42, 56.3), w=(53.5, -15, 49))
    star = facets(p, [("t s b", GL), ("s u v b", G), ("u x y v", G), ("x w y", G)], "gold").facing(P(0, 0, 70))
    out.append(finish(both(star), 6, 0.6, 0.55, 14, wall=GD, inner=GD))
    # beak and nose bar
    p = pts(n=(0, -80, 78), l=(7.2, -71, 85), c=(0, -75, 96), q=(4.2, -68, 128), e=(0, -70, 132.5), r=(4, -58, 128), k=(7, -58, 85))
    bar = facets(p, [("n l c", mix(G, GD, 0.55)), ("l q e c", G), ("l k r q", GD)], "gold").facing(P(0, 0, 105))
    out.append(finish(both(bar), 0, 0.6, 0.5, 14))
    # darkness behind the visor, running down into the collar
    sec = lambda y, w, f, b: [P(x, yy, y) for x, yy in ((0, -f), (w * 0.55, -f * 0.70), (w, -f * 0.22), (w, b * 0.5), (w * 0.6, b), (0, b * 1.08), (-w * 0.6, b), (-w, b * 0.5), (-w, -f * 0.22), (-w * 0.55, -f * 0.70))]
    out.append(loft([sec(143, 30, 34, 26), sec(134, 45, 43, 38), sec(121, 45, 52, 39), sec(112, 40.5, 60, 36), sec(92, 40, 61, 36), sec(86, 40, 68, 36), sec(68, 40, 66, 38), sec(60, 39, 60, 38), sec(54, 37, 52, 36), sec(44, 28, 38, 28)], VOID, "leather", jit=0))
    return [m.bind("Head") for m in out]


# ------------------------------------------------------------------ scarf
def scarf():
    """One long cloth wound around the neck: two overlapping bands with creases that run
    diagonally, different on both sides."""
    half = [
        [(0, -46, 158), (20, -40, 150), (38, -26, 134), (45, 0, 126), (42, 18, 120), (24, 28, 118), (0, 32, 118)],
        [(0, -59, 142), (28, -51, 131.5), (49, -32, 116.5), (56, 0, 108.5), (52, 22, 105), (31, 38, 104), (0, 42, 104.5)],
        [(0, -73, 144.5), (31, -63, 135), (56, -39, 119), (63, 0, 109.5), (62, 30, 106.5), (37, 55, 106.5), (0, 61, 107.5)],
        [(0, -77, 154.5), (34, -67, 148), (61, -43, 135), (69, 0, 125), (67, 34, 122), (40, 58, 122.5), (0, 63.5, 126.5)],
        [(0, -76, 155), (33.5, -66.3, 148.6), (60, -42.5, 135.6), (68, 0, 125.6), (66, 33.5, 122.6), (39.5, 57.5, 123.1), (0, 63, 127)],
        [(0, -79, 157.5), (36, -69, 151), (65, -46, 138), (76, 0, 129), (73, 38, 126), (42, 65, 127), (0, 70, 131)],
        [(0, -80, 170), (40, -70, 163.5), (67, -48, 151), (80, 0, 139), (77, 40, 137.5), (45, 68, 145), (0, 74, 154)],
        [(0, -68, 172), (34, -58, 166), (56, -38, 153), (68, 0, 143), (64, 32, 141), (36, 56, 149), (0, 61, 157)],
    ]
    full = [[P(*q) for q in r] + [P(-q[0], q[1], q[2]) for q in r[5:0:-1]] for r in half]

    def crease(a, b, ts, out):
        """A row between two rows; its height wanders, so the fold runs diagonally."""
        row = []
        for u, w, t in zip(a, b, ts):
            o = V((u.x, u.y, 0)).normalized() * out
            row.append(u.lerp(w, t) + o)
        return row

    full.insert(6, crease(full[5], full[6], (0.22, 0.52, 0.85, 0.8, 0.5, 0.35, 0.5, 0.7, 0.75, 0.6, 0.34, 0.20), 1.8))
    full.insert(3, crease(full[2], full[3], (0.72, 0.55, 0.30, 0.25, 0.5, 0.6, 0.4, 0.3, 0.5, 0.62, 0.74, 0.80), 1.0))
    c = [REDD, RED, REDL, RED, mix(RED, REDD, 0.3), RED, REDL, RED, RED]
    m = grid([r + r[:1] for r in full], lambda i, j: c[i], "cloth", jit=0.07).weld(1e-3)
    m.f = [tuple(f) for f in m.f]
    side = next(n.x * q.x for i, q, n in m.centers() if abs(q.x) > 72)
    if side < 0:
        m.f = [tuple(reversed(f)) for f in m.f]
    m.bevel(1.0, 1, angle=14, edge_light=0.14, edge_to="#d86a62", convex=True, recalc=False)
    # the inner folds turn with the neck, the outer ones lie on the breastplate
    near = lambda v: min(max((0.95 - math.hypot(v.x / 76, v.y / 79)) / 0.45, 0), 1) * 0.75
    m.bind(lambda v: {"Neck": near(v), "Chest": 1 - near(v)})
    # the lining reaches up into the helmet, so no gap opens when he bends forward
    up = [(0, -47.5, 134), (28, -35, 131), (49.5, -12, 124), (50, 8, 118), (50, 22, 112), (31, 43, 106), (0, 47, 104)]
    low = [tuple(a + (b - a) * 0.7 for a, b in zip(q, w)) for q, w in zip(half[0], half[1])]
    rows, ts = [], (0, 0.22, 0.36, 0.62, 0.78, 1)
    for t, puff in zip(ts, (0, 2.5, -1.5, 3, 0, 0)):
        row = []
        for a, b in zip(up, low):
            q = V([x + (y - x) * t for x, y in zip(a, b)])
            q = q + V((q.x, q.y, 0)).normalized() * puff
            row.append(q)
        rows.append([P(*q) for q in row] + [P(-q[0], q[1], q[2]) for q in row[5:0:-1]])
    w = grid([r + r[:1] for r in rows], lambda i, j: (BLACK, BLACKL, REDD, RED, REDD)[i], "cloth", jit=0.07)

    def hang(v):
        t = min(((v - q).length, t) for t, r in zip(ts, rows) for q in r)[1]
        return {"Head": 1 - t, "Neck": near(v) * t, "Chest": (1 - near(v)) * t}

    w.facing(P(0, 0, 125)).bind(hang)
    return [m, w]


# ------------------------------------------------------------------ torso
def emblem(surface, poly, col, rise, deep=4.0):
    """Lay a convex outline (x, z) onto the front of a faceted plate, cut along its facets."""
    m = Mesh()
    area = lambda q: sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(q, q[1:] + q[:1]))
    if area(poly) < 0:
        poly = poly[::-1]
    for f, (_, _, n) in zip(surface.f, surface.centers()):
        if n.y > -0.2:
            continue
        for k in range(1, len(f) - 1):
            tri = [surface.v[f[0]], surface.v[f[k]], surface.v[f[k + 1]]]
            t2 = [(v.x, v.z) for v in tri]
            if area(t2) < 0:
                t2, tri = t2[::-1], tri[::-1]
            cut = [(p, True) for p in poly]  # second value: the edge to the next point is an outer edge
            for a, b in zip(t2, t2[1:] + t2[:1]):
                side = lambda p: (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])
                new = []
                for (p, e), (q, _) in zip(cut, cut[1:] + cut[:1]):
                    sp, sq = side(p), side(q)
                    x = (p[0] + (q[0] - p[0]) * sp / (sp - sq), p[1] + (q[1] - p[1]) * sp / (sp - sq)) if sp * sq < 0 else None
                    if sp >= 0:
                        new.append((p, e))
                        if x:
                            new[-1] = (p, e)
                            new.append((x, False))
                    elif x:
                        new.append((x, e))
                cut = new
                if len(cut) < 3:
                    break
            if len(cut) < 3 or abs(area([p for p, _ in cut])) < 0.6:
                continue
            nn = (tri[1] - tri[0]).cross(tri[2] - tri[0])
            y = lambda p: tri[0].y - (nn.x * (p[0] - tri[0].x) + nn.z * (p[1] - tri[0].z)) / nn.y
            i0, N = len(m.v), len(cut)
            m.v += [V((p[0], y(p) - rise(p[0]), p[1])) for p, _ in cut] + [V((p[0], y(p) + deep - 2, p[1])) for p, _ in cut]
            up = nn.z / nn.length * (-1 if nn.y > 0 else 1)  # even out the tone across the crease of the chest
            m.add_face(range(i0, i0 + N), mix(col, GD, 0.32) if up > 0.25 else col, "gold", jit=0)
            for a in range(N):
                if cut[a][1]:
                    b = (a + 1) % N
                    m.add_face((i0 + b, i0 + a, i0 + N + a, i0 + N + b), GL, "gold", jit=0)
    m.w = [{} for _ in m.v]
    return m


def torso(r):
    out = []
    cols = [
        [(0, -78, 169), (0, -84, 183), (0, -113, 232), (0, -108, 286), (0, -104, 302)],
        [(47, -66, 158), (51, -72, 171), (60, -101, 224), (60, -89, 255), (60, -87, 268.5)],
        [(80, -32, 135), (83, -40, 149), (99, -58, 221), (97, -54, 268), (89, -48, 288)],
        [(86, 4, 132), (92, 2, 150), (110, 0, 222), (112, 0, 266), (92, 0, 296)],
        [(80, 40, 133), (84, 50, 158), (103, 45, 214), (92, 48, 294), (84, 45, 306)],
        [(45, 60, 137), (50, 79, 173), (81, 75, 212), (47, 72, 270), (43, 69, 283.5)],
        [(0, 66, 140), (0, 86, 188), (0, 91, 220), (0, 77, 280), (0, 73, 295)],
    ]
    rows = [[P(*cols[j][i]) for j in range(7)] for i in range(5)]

    def paint(i, j):
        if i == 0:
            return (RIM if j < 2 else S) if j < 3 else SL
        if i == 3:
            return RIM if j in (0, 1, 5) else RIMD
        if i == 1:
            return mix(S, SD, 0.7) if j < 2 else S if j == 5 else SD
        return SL if j in (0, 1, 5) else S

    shell = both(grid(rows, paint, "metal").facing(P(0, 0, 225))).weld(1e-3)
    shell_front = shell.copy()
    m = shell.shell(6, SX, SX)
    edges(m, 1.0, 0.5, 9)
    out.append(m.bind("Chest"))
    # kestrel on the chest, feather by feather
    bird = [
        ([(0, 204), (9, 222), (12.5, 240), (0, 279)], GL), ([(9, 222), (18, 215.5), (30, 200), (44, 204), (41, 213.5), (31, 222.5), (31, 231.5), (22, 233.5), (12.5, 240)], G),
        ([(30, 200), (74, 180), (84.5, 187), (76, 191), (44, 204)], GL), ([(44, 204), (81, 199.5), (74, 210.5), (41, 213.5)], G),
        ([(41, 213.5), (69.5, 218.5), (55, 226), (31, 222.5)], GL), ([(31, 223.5), (52, 226), (47, 231), (31, 231.5)], G),
        ([(11, 241), (19.5, 258), (12, 267.5), (10.5, 260), (8, 258), (8.5, 249)], G),
    ]
    for s in (1, -1):
        for n, (poly, c) in enumerate(bird):
            rise = (lambda x: 2.0 + 3.2 * max(0, 1 - abs(x) / 12)) if n == 0 else (lambda x: 2.0)
            out.append(emblem(shell_front, [(x * s, SOLE - y) for x, y in poly], c, rise).bind("Chest"))
    # belly plates
    p = pts(a=(0, -98, 276), b=(0, -92, 337), c=(54, -66, 308), d=(64, -70, 262))
    m = rimmed(dict(a=p["a"], b=p["b"], c=p["c"], d=p["d"]), [("a b c d", S)], {"b c": (12, RIM, 1.0, 1.2)}, P(0, 0, 300))
    w = blend("Chest", "Spine", lambda v: (330 - (SOLE - v.z)) / -30 + 1)
    out.append(finish(both(m), 5).bind("Spine"))
    p = pts(a=(0, -87, 325), b=(0, -84, 358), c=(46, -64, 358), d=(50, -62, 302), e=(0, -87, 349), f=(47, -65, 340))
    m = facets(p, [("a e f d", S), ("e b c f", SD)], "metal").facing(P(0, 0, 330))
    out.append(finish(both(m), 5).bind("Spine"))
    # lower back
    rows = [[P(*q) for q in r] for r in ([(0, 66, 285), (34, 62, 288), (62, 48, 296)], [(0, 58, 324), (31, 56, 324), (51, 48, 325)], [(0, 59, 331), (31, 57, 331), (51, 49, 333)], [(0, 57, 350), (30, 55, 350), (48, 47, 350)])]
    out.append(finish(both(grid(rows, lambda i, j: [S, RIM, S][i] if j == 0 or i == 1 else SD, "metal").facing(P(0, 0, 320))), 4).bind("Spine"))
    # undersuit at the waist
    el = lambda y, rx, f, b, n=14: [P(rx * math.sin(a), (-f if math.cos(a) > 0 else b) * abs(math.cos(a)) ** 0.9, y) for a in [TAU * i / n for i in range(n)]]
    waist = loft([el(362, 80, 66, 48), el(341, 80.5, 63, 48), el(323, 79, 60, 49), el(320, 76, 58, 47), el(317, 79, 60, 50), el(296, 90, 64, 54), el(262, 96, 72, 60)], BLACK, "leather", jit=0.09)
    out.append(waist.bind(r.along(["Hips", "Spine", "Chest"], [14, 26])))
    pelvis = loft([el(520, 20, 24, 24), el(486, 58, 44, 44), el(440, 84, 62, 52), el(390, 86, 70, 55), el(352, 80, 72, 48)], BLACK, "leather", jit=0.09)
    out.append(pelvis.bind("Hips"))
    return out


# ------------------------------------------------------------------ belt and skirt
def belt():
    out = []
    top = [(0, -80, 351), (32, -78, 350.5), (62, -58, 346), (88, -8, 342), (86, 32, 342), (54, 58, 342), (0, 62, 342)]
    low = [(0, -86, 381), (32, -84, 380), (66, -63, 375), (93, -8, 370.5), (91, 34, 371), (57, 62, 371.5), (0, 67, 372)]
    m = both(grid([[P(*q) for q in top], [P(*q) for q in low]], LEATHER, "leather", jit=0.05).facing(P(0, 0, 360))).weld(1e-3)
    m.shell(8, LEATHERD, LEATHERD).bevel(1.1, 1, angle=22, edge_light=0.22, edge_to="#c99a7c", convex=True, recalc=False)
    out.append(m)
    hexa = lambda k, y, hx=30.5, top=(343, 353.5), low=(392.5, 379), kx=None: [P(X * (kx or k), y, 367.5 + (v - 367.5) * k) for X, v in ((0, low[0]), (hx, low[1]), (hx, top[1]), (0, top[0]), (-hx, top[1]), (-hx, low[1]))]
    b = loft([hexa(0.96, -78), hexa(1.0, -84), hexa(0.86, -91), hexa(0.60, -90), hexa(0.58, -83)], G, "gold", cap=(True, False), cols=[GD, G, GL, GD])
    out.append(b.bevel(0.7, 1, angle=18, edge_light=0.5, edge_to="#ffe9b8", convex=True, recalc=False))
    p = pts(t=(0, -85.5, 352), b=(0, -85.5, 383), l=(18.5, -83.5, 376), m=(18.5, -83.5, 359), c=(0, -87, 367))
    out.append(both(facets(p, [("t m c", LEATHER), ("m l c", LEATHER), ("l b c", LEATHERD)], "leather").facing(P(0, 0, 367))))
    return [m.bind("Hips") for m in out]


def tassets():
    out = []
    tiers = [
        # front edge and lower outline, front to back; then the hidden upper edge
        dict(b=[(50, -71, 380), (66, -76, 405.5), (82, -72, 417), (129, 0, 424), (81, 71, 411.5), (66, 74, 401), (54, 62, 373)], t=[(62, -60, 364), (84, 0, 361), (72, 48, 364)], c=(S, SD)),
        dict(b=[(50, -67, 388), (65, -79, 440), (90, -74, 457), (138.5, 0, 471.5), (90, 73, 457), (66, 80, 440), (57, 66, 386)], t=[(62, -57, 386), (95, 0, 386), (72, 50, 386)], c=(S, SD)),
        dict(b=[(68, -66, 432), (95, -66, 507.5), (142, 0, 535), (94, 66, 508), (72, 66, 432)], t=[(76, -56, 420), (107, 0, 424), (78, 56, 420)], c=(S, SD)),
    ]
    for i, t in enumerate(tiers):
        b, tp = t["b"], t["t"]
        p = {f"b{k}": P(*q) for k, q in enumerate(b)}
        p.update({f"t{k}": P(*q) for k, q in enumerate(tp)})
        w = 8.5
        if len(b) == 7:
            f = [("b0 b1 b2 t0", RIMD if i == 0 else S), ("t0 b2 b3 t1", t["c"][0]), ("t1 b3 b4 t2", t["c"][0]), ("t2 b4 b5 b6", RIMD if i == 0 else S)]
            rims = {f"b{k} b{k+1}": (w, RIM if k in (0, 1, 4, 5) else RIMD, 0.8, 1.0) for k in range(6)}
        else:
            f = [("b0 b1 b2 t1 t0", S), ("t2 t1 b2 b3 b4", S)]
            rims = {f"b{k} b{k+1}": (w, RIM if k in (0, 3) else RIMD, 0.8, 1.0) for k in range(4)}
        m = finish(rimmed(p, f, rims, P(20, 0, 420)), 4.5, 0.9, 0.5)
        out.append(m.bind(f"LeftTasset{i+1}"))
    return out


def skirts(r):
    out = []

    def panel(top, low, gold, hem, chain, n=6, inner_edge=0):
        """top/low: outline points from the trimmed edge outwards."""
        rows = []
        ts = [k / n for k in range(n)] + [1.0]
        L = low[0][2] - top[0][2]
        cut = 1 - hem / L
        ts = [t * cut for t in [k / n for k in range(n + 1)]] + [1.0]
        for t in ts:
            rows.append([P(*[a + (b - a) * t for a, b in zip(q0, q1)]) for q0, q1 in zip(top, low)])

        def col(i, j):
            if i == len(ts) - 2:
                return (G, "gold")
            if j == 0:
                return (mix("#ad5f3c", G, smooth((i + 0.8) / n * 1.3)), "gold" if i > 1 else "cloth")
            return (RED if j % 2 else mix(RED, REDD, 0.22), "cloth")

        m = grid(rows, col, "cloth", jit=0.03).facing(P(20, 0, 430))
        m.shell(3.2, REDD, REDD).bevel(0.7, 1, angle=24, edge_light=0.22, edge_to="#ffd9a0", convex=True, recalc=False)
        w = r.along(chain, [9, 9])
        return m.bind(w)

    f = [f"LeftSkirtFront{i}" for i in (1, 2, 3)]
    out.append(panel([(29.5, -79, 381), (37, -78, 381), (54, -68, 379), (72, -46, 376), (86, -6, 373)], [(29.5, -94, 549), (42, -93, 548), (68, -81, 546), (98, -55, 543), (124, -12, 539)], G, 14, f))
    b = [f"LeftSkirtBack{i}" for i in (1, 2, 3)]
    lining = grid([[P(x, y0 + (y1 - y0) * t, 378 + (hem - 378) * t) for x, y0, y1, hem in ((0, 58, 82, 546), (13, 58, 81, 547), (30, 56, 79, 545))] for t in (0, 0.25, 0.5, 0.75, 1)], mix(REDD, BLACK, 0.5), "cloth", jit=0).facing(P(0, 0, 440))
    out.append(lining.shell(2, "#2a1215", "#2a1215").bind(r.along(b, [9, 9])))
    out.append(panel([(0.6, 62, 376), (3, 62, 376), (32, 60, 376), (62, 46, 375), (86, 8, 373)], [(12.5, 90, 552), (25, 89, 551), (58, 80, 547), (97, 56, 543), (123.5, 13, 539)], G, 14, b))
    return out


def tabard(r):
    rows = [[P(x, -80 + 3 * abs(x) / 29 + 3 * t, 380 + (hem - 380) * t) for x, hem in ((-28.5, 501), (0, 509), (28.5, 501))] for t in (0, 0.18, 0.36, 0.54, 0.72, 0.895, 1)]
    m = grid(rows, lambda i, j: REDL if i == 5 else mix(RED, REDD, 0.18), "cloth", jit=0.02).facing(P(0, 0, 440))
    m.shell(3, REDD, REDD).bevel(0.7, 1, angle=24, edge_light=0.15, edge_to="#d86a62", convex=True, recalc=False)
    return [m.bind(r.along(["Tabard1", "Tabard2", "Tabard3"], [9, 9]))]


# ------------------------------------------------------------------ shoulders and arms
def pauldron():
    out = []
    flip = lambda d: {f"{k}'": V((v.x, 6 - v.y, v.z)) for k, v in d.items()}
    p = pts(A=(76, -87, 183), Z=(81, -71, 158), B=(90, -41, 131), C=(101, 3, 110), D=(132, -76, 216), E=(149, -42, 154), T=(176, 3, 140), F=(173, -43, 189), H=(213, 3, 189))
    p.update(flip({k: v for k, v in p.items() if k not in "CTH"}))
    f = [("Z A D F E", S), ("B Z E", S), ("C B E T", mix(S, SL, 0.4)), ("E F H T", S)]
    f += [(" ".join(k if k in "CTH" else k + "'" for k in a.split()), c) for a, c in f]
    q = lambda k: k if k in "CTH" else k + "'"
    rims = {}
    for e, v in {"C B": (12, RIM, 4, 3.5), "B Z": (12.5, RIM, 4, 3.5), "Z A": (12, RIM, 4, 3.5), "A D": (9.5, RIM, 1.0, 1.4), "D F": (10.5, RIM, 1.0, 1.4), "F H": (11.5, RIM, 1.0, 1.4)}.items():
        a, b = e.split()
        rims[e] = v
        rims[f"{q(a)} {q(b)}"] = v
    cap = finish(rimmed(p, f, rims, P(90, 3, 230)), 9, 1.1, 0.55)
    out.append(cap.bind("LeftPauldron"))
    p = pts(a=(101, -60, 192), b=(123, -73, 244), c=(173, -43, 235), d=(217, 3, 237), e=(168, -40, 188), f=(200, 3, 190))
    p.update(flip({k: v for k, v in p.items() if k in "abce"}))
    f = [("a b c e", S), ("e c d f", S), ("a' b' c' e'", S), ("e' c' d f", S)]
    rims = {}
    for e, v in {"a b": (11, G, 1.2, 1.4, "gold"), "b c": (16.5, G, 1.2, 1.4, "gold"), "c d": (16.5, G, 1.2, 1.4, "gold")}.items():
        a, b = e.split()
        rims[e] = v
        rims[f"{a}' {b if b == 'd' else b + chr(39)}"] = v
    low = rimmed(p, f, rims, P(90, 3, 260))
    low.weld(1e-3).shell(7, SX, SX)
    # the walls next to gold belong to the gold band
    low.paint(col=lambda c, n: GD, where=lambda c, n: False)
    for i, k in enumerate(low.mat):
        if k == "gold" and low.col[i] == SX:
            low.col[i] = GD
    low.bevel(1.0, 1, angle=16, edge_light=0.5, edge_to="#e9e2cf", convex=True, recalc=False)
    out.append(low.bind("LeftPauldronLow"))
    return out


def arm(r):
    out = []
    w = r.along(["LeftShoulder", "LeftArm", "LeftForeArm"], [26, 17])

    def ring_(a, h, y, n=12, dh=0.0, phase=0.5, slant=0.0):
        return [AP(a + slant * math.cos(t), y * math.sin(t), dh + h * math.cos(t)) for t in [TAU * (i + phase) / n for i in range(n)]]

    sleeve = loft([ring_(-34, 22, 26), ring_(-16, 36, 40), ring_(14, 43, 48), ring_(50, 41, 48), ring_(88, 38, 47), ring_(107, 36, 45), ring_(111, 31, 39), ring_(116, 35, 41), ring_(136, 38, 40), ring_(158, 34, 37), ring_(178, 28, 32)], BLACK, "leather", jit=0.10,
                  cols=[BLACK, BLACK, BLACK, BLACKL, BLACKL, VOID, VOID, BLACK, BLACK, BLACK])
    out.append(sleeve.bevel(1.0, 1, angle=26, edge_light=0.10, edge_to="#7a7880", convex=True, recalc=False).bind(w))
    # vambrace: tube with a cuff, then the raised outer shield
    tube_ = loft([ring_(148, 38, 38, 10, -6, slant=-12), ring_(144, 45, 44, 10, -5, slant=-12), ring_(166, 44, 43, 10, -5, slant=-11), ring_(170, 39, 38, 10, -5, slant=-11), ring_(206, 32, 33, 10, -3), ring_(246, 27, 30, 10, -1)], S, "metal",
                 cols=[SX, RIMD, SX, SD, SD], jit=0.04)
    out.append(solid(tube_, 1.0, 0.45, 20).bind("LeftForeArm"))
    p = dict(P=AP(141, 3, 44), Q=AP(160, -41, 25), R=AP(171, -50, 5), M=AP(208, -40, 8), W=AP(243, -33, 7),
             K0=AP(186, -17, 44), K1=AP(210, -8.5, 35), K2=AP(245, -7.5, 28), C0=AP(178, 3, 49.5), C1=AP(210, 3, 37), C2=AP(245, 3, 29.5))
    p.update({f"{k}'": V((v.x, 6 - v.y, v.z)) for k, v in list(p.items()) if k not in ("P", "C0", "C1", "C2")})
    base = [("P Q K0 C0", SL), ("C0 K0 K1 C1", SL), ("C1 K1 K2 C2", SL), ("Q R M K1 K0", SD), ("K1 M W K2", SD)]
    f = base + [(" ".join(k if k in ("P", "C0", "C1", "C2") else k + "'" for k in a.split()), c) for a, c in base]
    rims = {}
    for e, v in {"P Q": (10.5, RIML, 1.0, 1.4), "Q R": (9.5, RIML, 1.0, 1.4)}.items():
        a, b = e.split()
        rims[e] = v
        rims[f"{a if a == 'P' else a + chr(39)} {b}'"] = v
    shield = rimmed(p, f, rims, AP(200, 3, -20))
    out.append(finish(shield, 10, 0.9, 0.55, 14, wall=S).bind("LeftForeArm"))
    # gold band
    band_ = lambda a, h, y: [AP(a + 2.0 * math.sin(t) - 4 * math.cos(t), y * math.sin(t) + 1, h * math.cos(t)) for t in [TAU * i / 10 for i in range(10)]]
    band = loft([band_(250, 25, 28), band_(246, 31, 34), band_(263, 31.5, 35), band_(267, 25, 28)], G, "gold", cols=[GD, G, GD], cap=(False, False), jit=0.05)
    out.append(solid(band, 0.9, 0.5, 20).bind("LeftForeArm"))
    out += hand(r)
    return out


def hand(r):
    out = []

    def sec(a, y0, y1, h0, h1, c=0.72):
        """boxy cross-section of the glove, corners cut"""
        ym, yr, hm, hr = (y0 + y1) / 2, (y1 - y0) / 2, (h0 + h1) / 2, (h1 - h0) / 2
        return [AP(a, ym + yr * u, hm + hr * v) for u, v in ((-c, -1), (c, -1), (1, -0.45), (1, 0.45), (c, 1), (-c, 1), (-1, 0.45), (-1, -0.45))]

    palm = loft([sec(246, -24, 24, -17, 12), sec(268, -26, 26, -19, 15), sec(296, -32, 32, -20, 16), sec(312, -35, 34, -17, 14), sec(327, -34, 32, -11, 12)], GLOVE, "leather", jit=0.05)
    out.append(palm.bevel(1.0, 1, angle=24, edge_light=0.14, edge_to="#8d8b95", convex=True, recalc=False).bind("LeftHand"))
    # steel plate on the back of the hand
    p = dict(a=AP(253, 3, 20), b=AP(298, 3, 25), c=AP(253, -16, 18), d=AP(299, -25, 22), e=AP(256, -25, 2), f=AP(297, -39.5, 1))
    p.update({f"{k}'": V((v.x, 6 - v.y, v.z)) for k, v in list(p.items()) if k in "cdef"})
    f = [("a b d c", SL), ("c d f e", S), ("a b d' c'", SL), ("c' d' f' e'", S)]
    rims = {"b d": (9, RIML, 1, 1.2), "d f": (9, RIM, 1, 1.2), "b d'": (9, RIML, 1, 1.2), "d' f'": (9, RIM, 1, 1.2)}
    out.append(finish(rimmed(p, f, rims, AP(280, 3, -15)), 4, 0.8, 0.5, 14).bind("LeftHand"))

    def seg(a, b, w0, w1, h0, h1, bone, col=GLOVE):
        """One phalanx: a tapered block from a to b (arm space)."""
        a, b = V(a), V(b)
        d = (b - a).normalized()
        s = V((-d.y, d.x, 0)).normalized()
        n = d.cross(s)
        n = n if n.z > 0 else -n
        rs = []
        for t, k in ((-0.10, 0.72), (0.0, 1.0), (0.90, 1.0), (1.06, 0.74)):
            c = a.lerp(b, t)
            u = min(max(t, 0), 1)
            ww, hh = (w0 + (w1 - w0) * u) * k, (h0 + (h1 - h0) * u) * k
            rs.append([AP(*(c + s * x * ww + n * y * hh)) for x, y in ((-0.62, -1), (0.62, -1), (1, -0.4), (1, 0.5), (0.6, 1), (-0.6, 1), (-1, 0.5), (-1, -0.4))])
        m = loft(rs, col, "leather", jit=0.05)
        m.paint(GLOVEL, where=lambda c, nn: nn.dot(EH) > 0.6)
        return m.bevel(0.7, 1, angle=30, edge_light=0.12, edge_to="#8d8b95", convex=True, recalc=False).bind(bone)

    for n in FINGERS:
        l = finger_line(n)
        hw = FINGERS[n][3]
        a, y = l[0].x, l[0].y
        out.append(seg((299, y * 0.9, 4), (a - 1.5, y, 2), hw * 0.92, hw, 11.5, 10.5, "LeftHand"))
        for i in range(3):
            k0, k1 = 1 - 0.07 * i, 1 - 0.07 * (i + 1)
            out.append(seg(l[i], l[i + 1], hw * k0, hw * k1 * 0.97, 9.6 * k0, 9.0 * k1, f"LeftHand{n}{i+1}"))
    for i, (w0, w1, h0, h1) in enumerate(((13, 10.5, 12, 10), (10, 9, 9.5, 8.6), (9, 7.6, 8.6, 7))):
        out.append(seg(THUMB[i], THUMB[i + 1], w0, w1, h0, h1, f"LeftHandThumb{i+1}"))
    return out


# ------------------------------------------------------------------ legs
def leg(r):
    out = []
    w = r.along(["Hips", "LeftUpLeg", "LeftLeg"], [22, 17])

    def oval(cx, cy, y, rx, ry, n=12, tilt=0.0):
        return [P(cx + rx * math.sin(t), cy - ry * math.cos(t), y + tilt * math.cos(t)) for t in [TAU * (i + 0.5) / n for i in range(n)]]

    th = loft([oval(56, 0, 432, 40, 50), oval(60, 0, 480, 50, 58), oval(65, -3, 545, 52, 58), oval(66, -3, 560, 51, 56), oval(68, -1, 589, 41, 44), oval(69, 0, 593, 37, 40), oval(70, 1, 597, 40, 41),
               oval(71, 3, 602, 40, 40), oval(72, 5, 605, 38, 38), oval(73, 9, 632, 42, 42), oval(74, 12, 650, 40, 39)], BLACK, "leather", jit=0.10, cols=[BLACK] * 4 + [VOID, VOID, BLACK, VOID, BLACK, BLACK])
    out.append(th.bevel(1.0, 1, angle=26, edge_light=0.10, edge_to="#7a7880", convex=True, recalc=False).bind(w))
    # knee guard: four facets and a centre point
    p = pts(T=(73, -65, 565), O=(122, -17, 608), B=(79, -52, 664), I=(24, -17, 606), C=(77, -75, 612))
    kn = rimmed(p, [("T O C", S), ("O B C", S), ("B I C", S), ("I T C", S)], {"T O": (11.5, RIM, 0.6, 0.9), "O B": (10.5, RIM, 0.6, 0.9), "B I": (10.5, RIM, 0.6, 0.9), "I T": (11.5, RIM, 0.6, 0.9)}, P(75, 20, 611))
    out.append(finish(kn, 8, 1.1, 0.55, 12, wall=SD).bind("LeftKnee"))
    front = [p["T"].lerp(p["C"], 0.16), p["T"].lerp(p["O"], 0.5).lerp(p["C"], 0.14), p["O"].lerp(p["C"], 0.16), p["O"].lerp(p["B"], 0.5).lerp(p["C"], 0.14),
             p["B"].lerp(p["C"], 0.16), p["B"].lerp(p["I"], 0.5).lerp(p["C"], 0.14), p["I"].lerp(p["C"], 0.16), p["I"].lerp(p["T"], 0.5).lerp(p["C"], 0.14)]
    pad = [[q + V((0, 7, 0)) for q in front]]
    for y, rx, rz in ((-22, 43, 40), (4, 42, 38), (22, 34, 30)):
        pad.append([P(74 + rx * math.sin(t), y, 611 - rz * math.cos(t)) for t in (TAU * i / 8 for i in range(8))])
    pad = loft(pad, BLACK, "leather", jit=0.10, cols=[BLACKL, BLACK, BLACK])
    out.append(pad.outward().bevel(1.0, 1, angle=26, edge_light=0.10, edge_to="#7a7880", convex=True, recalc=False).bind("LeftKnee"))
    # greave
    names = ["fo", "o1", "o2", "o3", "bo", "bi", "i3", "i2", "i1", "fi"]
    top = [(90, -20, 637), (110, -6, 635), (119, 18, 634), (104, 48, 633), (86, 55, 632), (68, 55, 632), (48, 48, 635), (29, 18, 638), (38, -6, 638), (72, -20, 637)]
    bnd = [(93, -35, 686), (124, -8, 663), (134.5, 22, 668), (112, 57, 663), (84, 66.5, 660), (66, 66.5, 660), (42, 57, 667), (21, 20, 674), (37, -10, 672), (72, -35, 687)]
    mid = [(91, -30, 742), (107, -18, 744), (117, 9, 745), (107, 34, 747), (88, 41, 747), (77, 41, 747), (58, 34, 747), (47, 9, 747), (57, -18, 746), (80, -30, 742)]
    low = [(94, -30, 790), (110, -17, 790), (118, 12, 792), (109, 37, 792), (90, 43, 790), (77, 43, 790), (58, 37, 792), (50, 12, 792), (59, -17, 790), (79, -30, 790)]
    c1 = [S, S, S, S, SL, S, S, S, S, S]
    c2 = [S, SL, S, S, SL, S, S, S, SL, SL]
    rings = [[P(*q) for q in x] for x in (low, mid, bnd, top)]
    g = Mesh()
    inner = [P(75 + (q[0] - 75) * 0.82, 17 + (q[1] - 17) * 0.82, q[2] + 5) for q in top]
    rings.append(inner)
    g = loft(rings, S, "metal", cap=(True, False), jit=0.02)
    for i in range(10):
        g.col[i], g.col[10 + i], g.col[20 + i], g.col[30 + i] = c2[i], c2[i], c1[i], SX
    out.append(solid(g, 1.0, 0.42, 9).bind("LeftLeg"))
    # gold stripes, front and back
    rows = [[(90, -27, 650), (81, -36, 652), (72.5, -27, 651)], [(92.5, -36, 685), (82, -47, 681), (73, -36, 685)], [(91, -31, 738), (84.5, -38, 737), (80, -31, 738)], [(90.5, -30, 772), (85.5, -37, 772), (81.5, -30, 772)]]
    out.append(finish(grid([[P(*q) for q in x] for x in rows], lambda i, j: (GL if j == 0 else G) if i else GL, "gold").facing(P(82, 0, 700)), 5, 0.7, 0.5, 14, GD, GD).bind("LeftLeg"))
    rows = [[(76, 63.5, 648), (74.5, 65, 646), (73, 63.5, 648)], [(83.5, 66, 662), (75, 70, 660), (66, 66, 662)], [(86.5, 40, 742), (81, 45, 742), (76.5, 40, 742)], [(86, 41.5, 772), (81.5, 46, 772), (77, 41.5, 772)]]
    out.append(finish(grid([[P(*q) for q in x] for x in rows], lambda i, j: (GL if j == 1 else G) if i else GL, "gold").facing(P(82, 0, 700)), 5, 0.7, 0.5, 14, GD, GD).bind("LeftLeg"))
    out += foot(r)
    return out


def foot(r):
    out = []
    # ankle cuff: a V on both sides
    o = [(100, -39, 756.5), (125, 15, 779.5), (92, 50, 765), (75, 50, 765), (43, 15, 779.5), (73, -39, 756.5)]
    u = [(107, -50, 777), (134, 16, 800), (95, 59, 785), (72, 59, 785), (36.5, 16, 800), (72, -50, 777)]
    n = [(101, -40, 787), (124, 15, 808), (92, 47, 796), (75, 47, 796), (46, 15, 808), (76, -40, 787)]
    i = [(99, -30, 765), (117, 13, 786), (91, 40, 772), (76, 40, 772), (51, 13, 786), (74, -30, 765)]
    m = loft([[P(*q) for q in x] for x in (i, n, u, o, i)], S, "metal", cap=(False, False), jit=0.02)
    for k in range(6):
        m.col[k], m.col[6 + k], m.col[12 + k], m.col[18 + k] = SX, SX, (RIML if k in (2, 5) else RIM), RIM
    out.append(solid(m.weld(1e-3), 1.1, 0.5, 14).bind("LeftFoot"))
    cx = lambda y: 85 + (62 - y) * 0.085

    def sec(Y, top, flat, cy, cw, bw, base=856):
        c = cx(Y)
        return [P(c - bw, Y, base), P(c + bw, Y, base), P(c + cw, Y, cy), P(c + flat, Y, top), P(c - flat, Y, top), P(c - cw, Y, cy)]

    fw = r.along(["LeftFoot", "LeftToeBase"], 9)
    # heel and ankle
    ov = lambda y, cx_, w, f, b, c=0.5: [P(cx_ + x, Y, y) for x, Y in ((-w * c, -f), (w * c, -f), (w, -f * 0.3), (w, b * 0.55), (w * c, b), (-w * c, b), (-w, b * 0.55), (-w, -f * 0.3))]
    h = loft([ov(852, 85, 43, 40, 56), ov(822, 85, 42.5, 40, 56), ov(799, 84, 35, 34, 45), ov(778, 84, 31, 28, 38)], S, "metal", cols=[SD, S, SD], jit=0.03)
    out.append(solid(h, 1.0, 0.4, 12).bind("LeftFoot"))
    # toe cap
    t = loft([sec(-107, 832, 17, 836, 45, 49), sec(-64, 812, 17.5, 834, 48, 51), sec(-34, 801, 16, 826, 43, 47), sec(0, 802, 15, 824, 38, 43)], S, "metal", jit=0.02)
    for k, (i0, c) in enumerate([(b * 6 + j, c) for b in range(3) for j, c in enumerate((SX, S, S, SL, S, S))]):
        t.col[i0] = c
    t.col[-2] = S  # front face
    out.append(solid(t, 1.0, 0.45, 10).bind(fw))
    # instep plate, overlapping the toe cap
    rows = []
    for Y, top, flat, cy, cw, ly, lw, dy in ((-63, 807, 17.5, 817, 32, 839, 45, 38), (-38, 785, 15, 795, 27, 806, 41, 20)):
        c = cx(Y)
        rows.append([P(c + s * x, Y + d, y) for s, x, d, y in ((-1, lw, dy + 22, ly), (-1, cw, dy * 0.72, cy), (-1, flat, 0, top), (1, flat, 0, top), (1, cw, dy * 0.72, cy), (1, lw, dy + 22, ly))])
    ins = grid(rows, lambda i, j: (S, SL, RIMD, SL, S)[j], "metal").facing(P(94, 0, 870))
    out.append(finish(ins, 6, 1.0, 0.5, 14).bind("LeftFoot"))
    # sole with a heel step
    def slab(y, hw, topy, low):
        c = cx(y)
        return [P(c - hw, y, low), P(c + hw, y, low), P(c + hw, y, topy), P(c - hw, y, topy)]
    so = loft([slab(-114, 40, 856, 871), slab(-104, 50.5, 855, 871), slab(-60, 53, 855, 871), slab(-22, 51, 855, 871), slab(4, 48, 850, 863), slab(12, 47.5, 848, 862), slab(15, 47.5, 848, 871), slab(48, 47.5, 848, 871), slab(62, 41, 848, 871)], SD, "metal", jit=0.02)
    so.paint(S, where=lambda c, n: n.z > 0.7)
    out.append(solid(so, 1.0, 0.4, 20).bind(fw))
    return out


# ------------------------------------------------------------------ sword (its own sheet: x along the blade, y across, z thick)
def sword():
    q = lambda x, y, z: V((x, y, z))
    out = []

    def turned(prof, n, mat, cols=None, col=S, phase=0.5, ratio=0.70, edge="#d3deec", e=0.45):
        rs = [[q(x, ry * math.cos(a), rz * math.sin(a)) for a in [TAU * (i + phase) / n for i in range(n)]] for x, ry, rz in [(p[0], p[1], p[2] if len(p) > 2 else p[1] * ratio) for p in prof]]
        m = loft(rs, col, mat, cols=cols, jit=0.03)
        return m.outward().bevel(1.6, 1, angle=16, edge_light=e, edge_to=edge, convex=True, recalc=False)

    k = 1 / math.cos(math.pi / 8)
    out.append(turned([(18, 36 * k, 26 * k), (22, 40 * k, 29 * k), (40, 54 * k, 40 * k), (44, 50 * k, 37 * k)], 8, "gold", [G, G, GD], G, edge="#ffe9b8"))
    out.append(turned([(40, 48 * k, 35 * k), (54, 68 * k, 51 * k), (97, 67 * k, 51 * k), (118, 44 * k, 32 * k)], 8, "metal", [S, SL, S], S))
    out.append(turned([(113, 38 * k, 28 * k), (116, 42 * k, 31 * k), (125, 48 * k, 35 * k), (142, 42 * k, 30 * k), (143, 36 * k, 25 * k)], 8, "gold", [GD, G, G, GD], G, edge="#ffe9b8"))
    # grip: leather winding with real grooves
    n, L0, L1, turns = 14, 140, 497, 7.75
    rs = []
    cols = []
    steps = 62
    for i in range(steps + 1):
        x = L0 + (L1 - L0) * i / steps
        ringp = []
        for j in range(n):
            a = TAU * j / n
            f = ((x - L0) / (L1 - L0) * turns - j / n * 1.0) % 1.0
            d = min(f, 1 - f)
            g = 1.0 if d > 0.11 else 0.90 + 0.10 * (d / 0.11)
            ringp.append(q(x, 36 * g * math.cos(a), 25 * g * math.sin(a)))
        rs.append(ringp)
    gr = loft(rs, "#8a2a2d", "leather", jit=0.03)
    out.append(gr)
    out.append(turned([(494, 38 * k, 27 * k), (497, 42 * k, 30 * k), (513, 48 * k, 35 * k), (521, 42 * k, 30 * k), (526, 34 * k, 26 * k)], 8, "gold", [GD, G, G, GD], G, edge="#ffe9b8"))
    # steel guard: two raised wings around a centre block
    up = [(520, -40), (543, -69), (536, -124), (564, -193), (634, -236), (656, -236), (604, -180), (588, -124), (597, -60)]
    core = [(520, -40), (543, -69), (590, -52), (625, -66), (665, -101), (668, -70), (650, 0)]
    for s in (1, -1):
        def slab(poly, z0, z1, bev, col, top_k=0.9):
            c = sum((V((x, y, 0)) for x, y in poly), V((0, 0, 0))) / len(poly)
            z = z0 if hasattr(z0, "__len__") else [z0] * len(poly)
            low = [q(x, y * s, 0) for x, y in poly]
            hi = [q(x, y * s, h) for (x, y), h in zip(poly, z)]
            lo = [q(x, y * s, -h) for (x, y), h in zip(poly, z)]
            m = Mesh()
            m.v = lo + hi
            N = len(poly)
            m.add_face(reversed(range(N)), col, "metal", jit=0.03), m.add_face(range(N, 2 * N), col, "metal", jit=0.03)
            for a in range(N):
                b = (a + 1) % N
                m.add_face((a, b, N + b, N + a), SD, "metal", jit=0.03)
            if s * sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(poly, poly[1:] + poly[:1])) < 0:
                m.f = [tuple(reversed(f)) for f in m.f]
            m.w = [{} for _ in m.v]
            return edges(m, bev, 0.45, 16)
        out.append(slab(up, [30, 32, 27, 22, 14, 12, 18, 24, 30], 0, 3.0, S))
        out.append(slab(core, [30, 32, 34, 30, 14, 16, 30], 0, 3.0, S))
    # gold: spine and feathers on both faces of both wings
    def leaf(poly, z, tip_z, ridge, face, s, col=G):
        """Bevelled gold leaf: outline, raised ridge from root to tip."""
        N = len(poly)
        m = Mesh()
        m.v = [q(x, y * s, (z - 9) * face) for x, y in poly] + [q(x, y * s, (z + (tip_z if k else 0)) * face) for k, (x, y) in enumerate(poly)]
        for a in range(N):
            b = (a + 1) % N
            m.add_face((a, b, N + b, N + a), GD, "gold", jit=0.02)
        c0 = len(m.v)
        m.v += [q(x, y * s, h * face) for x, y, h in ridge]
        for f, cl in face_plan:
            m.add_face([N + i if i < 100 else c0 + i - 100 for i in f], cl, "gold", jit=0.02)
        m.w = [{} for _ in m.v]
        # orient: outwards from a point inside
        ctr = q(sum(x for x, _ in poly) / N, s * sum(y for _, y in poly) / N, (z - 6) * face)
        return m.facing(ctr).bevel(1.1, 1, angle=14, edge_light=0.5, edge_to="#ffe9b8", convex=True, recalc=False)

    for face in (1, -1):
        for s in (1, -1):
            face_plan = [((0, 1, 101, 100), G), ((1, 2, 101), GD), ((2, 3, 101), GD), ((3, 4, 100, 101), G if s > 0 else GD), ((4, 0, 100), GL)]
            for poly, ridge, z in (
                ([(601, -190), (655, -235), (686, -240), (669, -190), (606, -142)], [(607, -168, 37), (676, -226, 24)], 26),
                ([(605, -139), (663, -181), (677, -177), (667, -138), (612, -98)], [(611, -120, 39), (668, -168, 27)], 29),
                ([(611, -94), (660, -127), (674, -124), (664, -97), (616, -58)], [(616, -77, 41), (665, -117, 30)], 32),
            ):
                out.append(leaf(poly, z, -8, ridge, face, s))
            face_plan = [((0, 1, 101, 100), G), ((1, 2, 102, 101), G), ((2, 3, 102), GD), ((3, 4, 101, 102), GL), ((4, 5, 100, 101), GL), ((5, 0, 100), GD)]
            out.append(leaf([(592, -50), (578, -126), (600, -192), (609, -170), (606, -126), (617, -56)], 34, 0, [(603, -58, 42), (591, -126, 42), (601, -178, 38)], face, s))
        # diamond frame, gem and the spike on the blade
        dia = lambda r, z: [q(590 + 57 * r, 0, z * face), q(590, 57 * r, z * face), q(590 - 57 * r, 0, z * face), q(590, -57 * r, z * face)]
        fr = loft([dia(1.0, 28), dia(1.0, 41), dia(0.86, 47), dia(0.68, 45), dia(0.66, 36)], G, "gold", cap=(False, False), cols=[GD, GL, G, GD], jit=0.03)
        out.append(fr.bevel(1.2, 1, angle=16, edge_light=0.5, edge_to="#ffe9b8", convex=True, recalc=False))
        gem_ = Mesh()
        gem_.v = dia(0.70, 40) + [q(590, 0, 62 * face)]
        for a, c in enumerate(("#c62f3c", "#a81f2c", "#8c1722", "#d64552")):
            gem_.add_face((a, (a + 1) % 4, 4), c, "gem", jit=0)
        gem_.w = [{} for _ in gem_.v]
        out.append(gem_.facing(q(590, 0, 0)))
        sp = Mesh()
        sp.v = [q(648, 0, 24 * face), q(681, 23, 22 * face), q(762, 0, 22 * face), q(681, -23, 22 * face), q(681, 0, 38 * face)]
        for a, c in enumerate((G, G, GL, GL)):
            sp.add_face((a, (a + 1) % 4, 4), c, "gold", jit=0)
        sp.w = [{} for _ in sp.v]
        out.append(sp.facing(q(690, 0, 0)).bevel(1.0, 1, angle=14, edge_light=0.5, edge_to="#ffe9b8", convex=True, recalc=False))
    # blade: dark flats, broad pale bevels, long point
    flat, bev, mid = "#454d5b", "#a3b2c6", "#b9c6d6"
    m = Mesh()

    def add(points, col, mat="metal"):
        n0 = len(m.v)
        m.v += [q(*p) for p in points]
        m.add_face(range(n0, n0 + len(points)), col, mat, jit=0.015)

    for f in (1, -1):
        for s in (1, -1):
            cuts = [640, 880, 1120, 1360, 1597]
            for a, b in zip(cuts, cuts[1:]):
                a1, b1 = a, (1610 if b == 1597 else b)
                add([(a, 69 * s, 22 * f), (b, 69 * s, 22 * f), (b1, 106 * s, 2.5 * f), (a1, 106 * s, 2.5 * f)], bev)
                add([(a, 6 * s, 21 * f), (b, 5.5 * s, 21 * f), (b, 69 * s, 22 * f), (a, 69 * s, 22 * f)], flat)
            add([(1597, 69 * s, 22 * f), (1720, 0, 21 * f), (1764, 0, 0), (1610, 106 * s, 2.5 * f)], bev)
            add([(1597, 5.5 * s, 21 * f), (1675, 0, 21 * f), (1720, 0, 21 * f), (1597, 69 * s, 22 * f)], flat)
            add([(640, 0, 25.5 * f), (1597, 0, 25 * f), (1597, 5.5 * s, 21 * f), (640, 6 * s, 21 * f)], mid)
            add([(1597, 0, 25 * f), (1675, 0, 21 * f), (1597, 5.5 * s, 21 * f)], mid)
    for s in (1, -1):
        add([(640, 106 * s, -2.5), (1610, 106 * s, -2.5), (1610, 106 * s, 2.5), (640, 106 * s, 2.5)], bev)
        add([(1610, 106 * s, -2.5), (1764, 0, 0), (1610, 106 * s, 2.5)], bev)
    add([(640, y, z) for y, z in ((106, 2.5), (69, 22), (0, 25), (-69, 22), (-106, 2.5), (-106, -2.5), (-69, -22), (0, -25), (69, -22), (106, -2.5))], SD)
    m.w = [{} for _ in m.v]
    flip = {i for i, c, n in m.centers() if n.dot(V((0 if c.x < 1600 else 0.3 * (c.x > 1720), c.y * 0.3, c.z * 4))) < 0}
    m.f = [tuple(reversed(f)) if i in flip else f for i, f in enumerate(m.f)]
    m.weld(1e-3).bevel(1.6, 1, angle=8, edge_light=0.75, edge_to="#eef4fb", convex=True, recalc=False)
    out.append(m)
    # into the right hand: blade forward (-Y), edge along the arm, flat along the back of the hand
    g = AP(*GRIP)
    out_ = []
    for m in out:
        m.map(lambda v: g + (V((0, -1, 0)) * (v.x - PALM_R) + EA * v.y + EH * v.z) * SW)
        m = m.mirrored()
        out_.append(m.bind("Weapon"))
    return out_


# ------------------------------------------------------------------ wings of light
WING = 24.0  # they rest inside the chest at 1/24 of their size, a clip scales them up
WING_ROOT = P(20, 52, 205)


def vert(m, v):
    m.v.append(v)
    return len(m.v) - 1


def wings():
    """Two fans of golden feathers per side: long flight feathers and shorter covers. Every
    feather is a flat roof with a bright spine, like the wings on the guard of the sword."""
    out = []
    lay = [("LeftWingTip", 5, 2, 62, 520, 390, 92, 6, 0), ("LeftWing", 5, -40, 10, 380, 260, 84, 0, 1), ("LeftWing", 5, -26, 46, 235, 165, 66, -8, 2)]
    for bone, n, a0, a1, l0, l1, w, back, row in lay:
        for i in range(n):
            t = i / (n - 1)
            ang = rad(a0 + (a1 - a0) * t)
            l = l1 + (l0 - l1) * math.sin(math.pi * (0.22 + 0.62 * t))
            d, u = V((math.cos(ang), 0, math.sin(ang))), V((-math.sin(ang), 0, math.cos(ang)))
            o = V((0, back + 3.2 * i, 0))
            m = Mesh()
            q = lambda a, b, h: vert(m, WING_ROOT + (o + d * (l * a) + u * (w * b) - V((0, h, 0))) / WING)
            ridge = [q(0.06, 0, 5), q(0.55, 0.04, 9), q(1, 0.10, 0)]
            top = [q(0.30, 0.42, 0), q(0.78, 0.50, 0)]
            low = [q(0.26, -0.40, 0), q(0.70, -0.44, 0)]
            hot, mid, deep = "#ecc968", "#bd9335", "#8a5c18"
            tone = lambda c, k: mix(c, deep, k)
            for f, c in (((ridge[0], ridge[1], top[0]), mid), ((ridge[1], top[1], top[0]), mid), ((ridge[1], ridge[2], top[1]), hot),
                         ((ridge[0], low[0], ridge[1]), tone(mid, 0.55)), ((ridge[1], low[0], low[1]), tone(mid, 0.55)), ((ridge[1], low[1], ridge[2]), tone(mid, 0.25))):
                m.add_face(f, tone(c, 0.10 * row), "glow")
                m.add_face([vert(m, m.v[i].copy()) for i in reversed(f)], tone(c, 0.10 * row), "glow")
            out.append(m.bind(bone))
    return out


def meshes(r):
    left = [*tassets(), *skirts(r), *pauldron(), *arm(r), *leg(r), *wings()]
    return [*helmet(), *scarf(), *torso(r), *belt(), *tabard(r), *left, *[m.mirrored() for m in left], *sword()]


# ------------------------------------------------------------------ posing
HANDLE = (PALM_R - PALM_L) * SW * K  # distance between the two palms on the grip
PELVIS = V((0, 0, (SOLE - 425) * K))
PALM = {s: mir(AP(*GRIP) - AP(256, 0, 0), s) * K for _, s in SIDES}  # wrist -> centre of the fist


def turn(axis, deg):
    return Quaternion(V(axis).normalized(), rad(deg))


def _curl(sd, s, angles, thumb, fan=0):
    """Finger rotations for one hand: angles per phalanx, thumb as three directions in arm space,
    fan: degrees between neighbouring fingers."""
    q = {}
    ys = [AP(*finger_line(n)[0]).y for n in FINGERS]
    lean = 1 if EH.cross(EA).y * (ys[0] - ys[-1]) > 0 else -1  # turns the index finger outwards
    for i, n in enumerate(FINGERS):
        for k in range(3):
            q[f"{sd}Hand{n}{k+1}"] = euler(y=s * (angles[k] + (i - 1.5) * angles[3]))
        q[f"{sd}Hand{n}1"] = turn(mir(EH, s), s * lean * (1.5 - i) * fan) @ q[f"{sd}Hand{n}1"]
    last = Quaternion()
    for k in range(3):
        rest = (AP(*THUMB[k + 1]) - AP(*THUMB[k])).normalized()
        a, y, h = thumb[k]
        d = (EA * a + EH * h + V((0, y, 0))).normalized()
        w = mir(rest, s).rotation_difference(mir(d, s))
        q[f"{sd}HandThumb{k+1}"] = last.inverted() @ w
        last = w
    return q


CURL = {}
for _sd, _s in SIDES:
    CURL[_sd, "grip"] = _curl(_sd, _s, (64, 78, 62, 0.0), ((10, -13, -22), (18, -5, -18), (22, 3, -5)))
    CURL[_sd, "fist"] = _curl(_sd, _s, (78, 98, 72, 0.0), ((16, -12, -20), (22, 6, -14), (20, 14, -6)))
    CURL[_sd, "rest"] = _curl(_sd, _s, (16, 20, 14, 3.0), ((24, -15, -9), (23, -8, -7), (20, -4, -6)))
    CURL[_sd, "sheet"] = _curl(_sd, _s, (12, 14, 10, -1.4), ((24, -14, -10), (24, -7, -10), (20, -3, -8)), 9)
    CURL[_sd, "open"] = _curl(_sd, _s, (3, 5, 4, 0.5), ((25, -18, -5), (23, -10, -3), (20, -6, -2)), 6)


def fingers(p, sd, shape, k=1.0, frm="open"):
    for b, q in CURL[sd, shape].items():
        p.q[b] = CURL[sd, frm][b].slerp(q, k)
    return p


def frame_of(a, b):
    a = V(a).normalized()
    b = V(b)
    b = (b - a * b.dot(a)).normalized()
    return Matrix((a, b, a.cross(b))).transposed()


def aim(yaw, pitch):
    """Direction from angles: yaw 0 = forward, 90 = the character's left; pitch > 0 = up."""
    y, e = rad(yaw), rad(pitch)
    return V((math.sin(y) * math.cos(e), -math.cos(y) * math.cos(e), math.sin(e)))


def shoulder(p, sd, s, at):
    """Collar bone and shoulder blade help the arm: forward, inward and up towards the target."""
    G, H = p.world(f"{sd}Shoulder")
    par = p.rig.parent[f"{sd}Shoulder"]
    d = G[par].inverted() @ (V(at) - H[f"{sd}Shoulder"])
    clamp = lambda x, a, b: min(max(x, a), b)
    reach = clamp((-d.y - 0.28) * 48, -14, 17) + clamp((0.10 - d.x * s) * 32, 0, 13)
    shrug = clamp((d.z + 0.02) * 40, -4, 24)
    p.q[f"{sd}Shoulder"] = euler(y=-s * shrug, z=-s * reach)


SLANT = 34


FOREARM = {}  # what `grasp` saw last: {side: (blade, forearm)}


def grasp(p, sd, s, at, blade, pole, knuckles=None):
    """Bring a palm to the grip point `at` with the fist around the axis `blade`. The fist
    turns freely around the grip and lets it lie obliquely across the palm (up to SLANT), so
    the wrist stays as straight as it can. knuckles: across the grip, where the back of the fist
    looks; without it, straight ahead of the forearm."""
    b = V(blade).normalized()
    rest_f = mir(EA, s)
    B0 = frame_of((0, -1, 0), rest_f).transposed()
    up, low, end = f"{sd}Arm", f"{sd}ForeArm", f"{sd}Hand"
    f = V(at) - p.world(up)[1][up]
    for _ in range(6):
        flat = knuckles or f
        flat = (flat - b * flat.dot(b)).normalized()
        k = min(max(math.degrees(math.atan2(f.dot(b), abs(f.dot(flat)))), -SLANT), SLANT)
        R = frame_of(b * math.cos(rad(k)) - flat * math.sin(rad(k)), flat * math.cos(rad(k)) + b * math.sin(rad(k))) @ B0
        qf = p.ik(up, low, end, V(at) - R @ PALM[s], V(pole), rest_pole=(0, 1, 0))
        f = qf @ rest_f
    p.q[end] = qf.inverted() @ R.to_quaternion()
    FOREARM[sd] = b, f.normalized()


def press(p, sd, s, at, along, away, pole):
    """Lay the open hand against a surface at `at`: fingers point `along`, the palm faces `away`."""
    B = frame_of(mir(EA, s), mir(-EH, s)).transposed()
    R = frame_of(along, away) @ B
    touch = mir(AP(*GRIP) - AP(256, 0, 0) + EH * (15 * SW * 2), s) * K
    qf = p.ik(f"{sd}Arm", f"{sd}ForeArm", f"{sd}Hand", V(at) - R @ touch, V(pole), rest_pole=(0, 1, 0))
    p.q[f"{sd}Hand"] = qf.inverted() @ R.to_quaternion()


def palm(p, sd, s):
    G, H = p.world(f"{sd}Hand")
    return H[f"{sd}Hand"] + G[f"{sd}Hand"] @ PALM[s]


STRAIN = []  # how far the hands are from where they should be; printed by the build


def wield(p, at, blade, edge, both=1.0, polr=(-0.8, 0.55, -0.5), poll=(0.8, 0.45, -0.6), knuckles=()):
    """The sword leads, the hands follow. at: centre of the right fist in world space; blade:
    towards the tip; edge: where its edge points; both: weight of the left hand on the grip."""
    b = V(blade).normalized()
    shoulder(p, "Right", -1, at)
    FOREARM.clear()
    knuckles = knuckles or (None, None)
    grasp(p, "Right", -1, at, b, polr, knuckles[0])
    fingers(p, "Right", "grip")
    held = palm(p, "Right", -1)  # where the arm really got to
    off = (held - V(at)).length
    if both > 0:
        q = p.copy()
        want = held - b * HANDLE
        shoulder(q, "Left", 1, want)
        grasp(q, "Left", 1, want, b, poll, knuckles[1])
        fingers(q, "Left", "grip")
        STRAIN.append((off, (palm(q, "Left", 1) - want).length if both > 0.99 else 0, q))
        for k in q.q:
            if k.startswith(("LeftShoulder", "LeftArm", "LeftForeArm", "LeftHand")):
                p.q[k] = p.q[k].slerp(q.q[k], min(both, 1))
    else:
        STRAIN.append((off, 0, p))
    # the grip is round: the sword turns in the fists until the edge is right
    q = (frame_of(b, edge) @ frame_of((0, -1, 0), mir(EA, -1)).transposed()).to_quaternion()
    p.q["Weapon"] = p.world("RightHand")[0]["RightHand"].inverted() @ q
    return p


def armour(p):
    """Everything that hangs on the body and follows the limbs: call it last."""
    r = p.rig
    down = p.q["Hips"].inverted() @ V((0, 0, -1))
    lean = min(max(math.degrees(math.atan2(-down.y, max(-down.z, 0.2))), 0), 40)  # hanging things swing forward when he bends
    for sd, s in SIDES:
        a0 = (r.head[f"{sd}ForeArm"] - r.head[f"{sd}Arm"]).normalized()
        sw = a0.rotation_difference(p.q[f"{sd}Arm"] @ a0)
        p.q[f"{sd}Pauldron"] = Quaternion().slerp(sw, 0.44)
        p.q[f"{sd}PauldronLow"] = Quaternion().slerp(sw, 0.70)
        p.q[f"{sd}Knee"] = Quaternion().slerp(p.q[f"{sd}Leg"], 0.48)
        bend = min(math.degrees(p.q[f"{sd}Leg"].angle), 100) / 100
        p.t[f"{sd}Knee"] = p.q[f"{sd}Knee"] @ V((0, 16 * K * bend, 0))  # skin tightens, the plate moves in
        # hip plates ride up with the thigh
        d = p.q[f"{sd}UpLeg"] @ V((0, 0, -1))
        fwd, out = math.degrees(math.atan2(-d.y, max(-d.z, 0.2))), math.degrees(math.atan2(d.x * s, max(-d.z, 0.35)))
        side = -s * max(out, 0) * 0.95
        p.rot(f"{sd}SkirtFront1", x=-max(fwd, 0) * 0.30, y=side).rot(f"{sd}SkirtBack1", x=max(-fwd, 0) * 0.45, y=side)
        for i, k in enumerate((0.16, 0.24, 0.32)):
            lift = min(max(fwd, -14), 100)
            p.rot(f"{sd}Tasset{i+1}", x=-max(lift * k, lean * 0.8), y=-s * (max(out, 0) * (0.5 + 0.15 * i) + abs(lift) * 0.09))
    return p


def no_sword(p):
    p.scale("Weapon", 0.001)


# ------------------------------------------------------------------ channels
# One dictionary describes a whole pose. Positions in metres, angles in degrees.
GUARD = dict(
    root=(0, 0, 0, 0),              # x, y, z, turn of the whole figure
    hips=(0.0, 0.02, -0.14), hipr=(2, 0, -11), spine=(3, 0, -5), chest=(4, 0, -4),
    look=(-9, 1, 0),                # where the visor points: yaw, pitch (> 0 = down), tilt
    lf=(0.21, -0.14, 0, 0, 24), rf=(0.21, 0.12, 0, 0, 36),  # outwards, back, up, heel lift, toes out
    at=(-0.31, -0.43, 0.275),       # right fist, from the pelvis
    blade=(-80, 43),                # yaw (0 = forward, 90 = the character's left), pitch (> 0 = up)
    edge=0,                         # blade turned around its length: 0 = edge down, 90 = flat down
    both=1, brace=0,                # weight of the left hand on the grip, on the flat of the blade
    polr=(-0.8, 0.5, -0.55), poll=(0.75, 0.35, -0.75),
    la=(60, 20, 0, 70), fist=1.0,   # free left arm: down, forward, twist, elbow; hand closed
    wing=(0, 0),                    # golden wings of the special attack: size, spread
)


def edge_dir(yaw, pitch, e):
    down, side = aim(yaw, pitch - 90), aim(yaw + 90, 0)
    return down * math.cos(rad(e)) + side * math.sin(rad(e))


def edge_of(blade, want):
    """The edge angle (-90..90) that brings the edge into direction `want`."""
    a = math.degrees(math.atan2(V(want).dot(aim(blade[0] + 90, 0)), V(want).dot(aim(blade[0], blade[1] - 90))))
    return (a + 90) % 180 - 90


GUARD["edge"] = edge_of(GUARD["blade"], aim(*GUARD["blade"]).cross(V((0, -1, 0))))  # flat towards the viewer


def perform(p, c):
    p.move("Hips", *c["hips"])
    p.rot("Hips", *c["hipr"]).rot("Spine", *c["spine"]).rot("Chest", *c["chest"])
    for sd, k in (("Left", "lf"), ("Right", "rf")):
        x, y, z, pitch, yaw = c[k]
        p.foot(sd, x=x, y=y, z=z, pitch=pitch, yaw=yaw)
    yaw, pitch, tilt = c["look"]
    G, _ = p.world("Chest")
    want = euler(x=pitch, y=tilt, z=yaw)
    a = math.degrees(G["Chest"].rotation_difference(want).angle)
    want = G["Chest"].slerp(want, min(1, 72 / max(a, 1e-3)))
    neck = G["Chest"].slerp(want, 0.42)
    p.q["Neck"] = G["Chest"].inverted() @ neck
    p.q["Head"] = neck.inverted() @ want
    if c["both"] < 1:
        d, sw, tw, bend = c["la"]
        p.arm("Left", down=d, swing=sw, twist=tw, bend=bend)
        fingers(p, "Left", "fist", c["fist"])
    wield(p, PELVIS + V(c["hips"]) + V(c["at"]), aim(*c["blade"]), edge_dir(*c["blade"], c["edge"]), c["both"], c["polr"], c["poll"], c.get("knuckles"))
    if c["brace"] > 0:
        q = p.copy()
        b = aim(*c["blade"])
        spot = palm(p, "Right", -1) + b * 0.60 + V((0, 0.022, 0))
        shoulder(q, "Left", 1, spot)
        press(q, "Left", 1, spot, V((-0.35, 0.05, 1)), V((0, -1, 0.05)), (0.75, 0.4, -0.6))
        fingers(q, "Left", "open")
        for k in q.q:
            if k.startswith(("LeftShoulder", "LeftArm", "LeftForeArm", "LeftHand")):
                p.q[k] = p.q[k].slerp(q.q[k], min(c["brace"], 1))
    size, spread = c["wing"]
    if size > 0.01:
        for sd, s in SIDES:
            for b, up in ((f"{sd}Wing", 1.0), (f"{sd}WingTip", 1.55)):
                p.scale(b, 1 + (WING - 1) * size)
                p.q[b] = euler(z=s * (24 - 20 * spread)) @ euler(y=-s * (52 * spread * up - 48))
    armour(p)
    x, y, z, w = c["root"]
    p.move("Root", x, y, z).rot("Root", z=w)


def add(c, **kw):
    """Pose c with small offsets on some channels."""
    out = dict(c)
    for k, v in kw.items():
        out[k] = tuple(a + b for a, b in zip(c[k], v)) if hasattr(v, "__len__") else c[k] + v
    return out


def lead_with_edge(score, calm=150, fast=420):
    """While the blade is quick its edge follows the swing; in between it turns over smoothly,
    and it ends with the same edge up as it began."""
    dt = 1 / 120
    n = int(round(score.length / dt)) + 1
    cs = [score.at(i * dt) for i in range(n)]
    face = [(c["blade"][0] + c["root"][3], c["blade"][1]) for c in cs]
    speed, want = [], []
    for i in range(n):
        v = (aim(*face[min(i + 1, n - 1)]) - aim(*face[max(i - 1, 0)])) / (2 * dt)
        speed.append(math.degrees(v.length))
        want.append(edge_of(face[i], v) if v.length > 0.1 else 0)
    # quick stretches: (first index, last index); short lulls inside a swing do not count
    runs = []
    for i in range(n):
        if speed[i] > fast:
            if runs and i - runs[-1][1] < 0.05 / dt:
                runs[-1][1] = i
            else:
                runs.append([i, i])
    runs = [r for r in runs if (r[1] - r[0]) * dt > 0.03]
    marks = [(0, 0, cs[0]["edge"], cs[0]["edge"], None)]
    for a, b in runs:
        e = [want[a]]
        for i in range(a + 1, b + 1):
            e.append(want[i] + 180 * round((e[-1] - want[i]) / 180))
        marks.append((a, b, e[0], e[-1], e))
    marks.append((n - 1, n - 1, cs[-1]["edge"], cs[-1]["edge"], None))
    gaps = []
    for p, q in zip(marks, marks[1:]):
        d = q[2] - p[3]
        gaps.append([d - 180 * round(d / 180), max(q[0] - p[1], 1) * dt])
    inner = sum(m[3] - m[2] for m in marks)
    over = round((sum(g[0] for g in gaps) + inner - (cs[-1]["edge"] - cs[0]["edge"])) / 180)
    while over:  # undo half turns where there is most time for it
        step = -180 if over > 0 else 180
        g = min(gaps, key=lambda g: abs(g[0] + step) / g[1])
        g[0] += step
        over += 1 if step > 0 else -1
    out = [0.0] * n
    e = cs[0]["edge"]
    for k, m in enumerate(marks):
        for i in range(m[0], m[1] + 1):
            out[i] = e + (m[4][i - m[0]] - m[2] if m[4] else 0)
        e = out[m[1]]
        if k < len(gaps):
            a, b = m[1], marks[k + 1][0]
            for i in range(a, b + 1):
                out[i] = e + gaps[k][0] * smooth((i - a) / max(b - a, 1))
            e += gaps[k][0]
    # round off the corners between the stretches
    r = 5
    soft = [sum(out[min(max(i + k, 0), n - 1)] for k in range(-r, r + 1)) / (2 * r + 1) for i in range(n)]
    soft[0], soft[-1] = out[0], out[-1]
    return lambda t: soft[min(int(round(t / dt)), n - 1)]


def steady_fists(pose_at, length):
    """When a forearm comes in line with the blade, "straight ahead of the forearm" says nothing
    about how the fist sits on the grip, and it would flip from one frame to the next. This looks
    at the whole clip and finds the calmest way for both fists to turn around the grip."""
    n = int(round(length * FPS)) + 1
    seen = []
    for i in range(n):
        perform(Pose(BONES), pose_at(i / FPS))
        seen.append(dict(FOREARM))
    step = 6
    deg = np.arange(0, 360, step)
    turn_ = np.minimum((deg[:, None] - deg[None]) % 360, (deg[None] - deg[:, None]) % 360) / step
    tracks = []
    for sd in ("Right", "Left"):
        # frames that travel with the blade without turning around it
        u, ref, want, sure = None, [], [], []
        last = None
        for o in seen:
            b, f = o.get(sd, (o["Right"][0], None))
            if u is None:
                u = b.orthogonal().normalized()
            else:
                u = last.rotation_difference(b) @ u
                u = (u - b * u.dot(b)).normalized()
            last = b
            ref.append((u.copy(), b.cross(u)))
            across = (f - b * f.dot(b)) if f else V((0, 0, 0))
            want.append(math.degrees(math.atan2(across.dot(ref[-1][1]), across.dot(u))))
            sure.append(across.length_squared)
        # cheapest path through all angles: stay close to the forearm, turn slowly
        cost, back = None, []
        for a, w in zip(want, sure):
            here = w * (1 - np.cos(np.radians(deg - a)))
            if cost is None:
                cost = here * 4
                continue
            through = cost[:, None] + 0.022 * turn_ ** 2
            back.append(through.argmin(0))
            cost = through.min(0) + here
        k = int((cost + 4 * here).argmin())
        path = [k]
        for b_ in reversed(back):
            path.append(int(b_[path[-1]]))
        a = np.unwrap(np.radians(deg[path[::-1]]))
        g = np.exp(-0.5 * (np.arange(-4, 5) / 1.7) ** 2)
        a = np.convolve(np.pad(a, 4, mode="edge"), g / g.sum(), "valid")
        tracks.append([r_[0] * math.cos(x) + r_[1] * math.sin(x) for r_, x in zip(ref, a)])

    def at(t):
        i = min(int(round(t * FPS)), n - 1)
        return tracks[0][i], tracks[1][i]
    return at


# ------------------------------------------------------------------ clips
def apose(p, t):
    no_sword(p)
    for sd, s in SIDES:
        p.q[f"{sd}ForeArm"] = turn((0, 1, 0), s * 5)
        p.q[f"{sd}Hand"] = turn((0, 1, 0), -s * 5) @ turn(mir(EA, s), s * 34)
        fingers(p, sd, "sheet")


def tpose(p, t):
    no_sword(p)
    for sd, s in SIDES:
        p.arm(sd, down=0, bend=0)
        fingers(p, sd, "rest", 0.35)
    armour(p)


LAG = dict(hips=-0.03, hipr=-0.03, spine=-0.01, at=0.01, blade=0.02)  # hips lead, the blade trails


def action(name, L, base=None, end=None, lag=LAG):
    return Score(base or GUARD, L, lag=lag, end=end or GUARD)


def scored(name, score, follow=True, extra=None, **kw):
    edge = lead_with_edge(score) if follow else None

    def pose_at(t):
        c = score.at(t)
        if edge:
            c["edge"] = edge(t)
        return extra(c, t) if extra else c
    fists = steady_fists(pose_at, score.length)

    def f(p, t):
        perform(p, dict(pose_at(t), knuckles=fists(t)))
    return Clip(name, score.length, f, loop=False, **kw)


def idle():
    L = 3.6

    def f(p, t):
        a = TAU * t / L
        br = math.sin(2 * a)  # two breaths, one shift of weight
        perform(p, add(GUARD, hips=(0.018 * math.sin(a), 0.006 * math.cos(a), -0.008 + 0.007 * math.sin(2 * a - 0.5)), hipr=(0, 1.2 * math.sin(a), 1.4 * math.sin(a - 0.3)),
                       spine=(0.7 * br, -0.8 * math.sin(a), 0), chest=(-1.6 * br, -0.6 * math.sin(a), 0.8 * math.sin(a - 0.5)), look=(5 * math.sin(a - 0.9), 0.8 * math.sin(2 * a - 0.9), 0),
                       at=(0.006 * math.sin(a - 0.4), 0.004 * br, 0.010 * math.sin(2 * a - 0.7)), blade=(2.0 * math.sin(a - 0.6), 1.8 * math.sin(2 * a - 1.1))))
    return Clip("Idle", L, f)


def gait(ph, keys):
    """Foot path over one cycle: keys (phase, y, z, pitch)."""
    return flow(ph % 1, [(k[0], k[1:]) for k in keys], 1)


WALK = [(0.0, -0.36, 0.0, -20), (0.09, -0.262, 0.0, 0), (0.45, 0.13, 0.0, 6), (0.60, 0.295, 0.0, 38), (0.70, 0.25, 0.085, 52), (0.83, -0.08, 0.105, 16), (0.94, -0.36, 0.065, -18)]
SPRINT = [(0.0, -0.42, 0.0, -6), (0.07, -0.225, 0.0, 2), (0.20, 0.14, 0.0, 14), (0.32, 0.475, 0.0, 44), (0.40, 0.64, 0.05, 72), (0.53, 0.56, 0.20, 96), (0.67, 0.06, 0.24, 72), (0.80, -0.46, 0.30, 22), (0.91, -0.66, 0.20, -8)]


def walk():
    """A wary advance: heavy steps, the sword stays ready."""
    L = 1.1

    def f(p, t):
        u = t / L
        a = TAU * u
        c = add(GUARD, hips=(0.026 * math.sin(a), -0.035, 0.066 - 0.020 * math.cos(2 * a + 0.3)), hipr=(2, -3.2 * math.sin(a), 12 + 8 * math.cos(a)),
                spine=(1, 2.4 * math.sin(a), 4 - 5 * math.cos(a)), chest=(0 + 1.2 * math.cos(2 * a), 1.3 * math.sin(a), 0 - 6 * math.cos(a - 0.3)),
                look=(0, 1.0 * math.cos(2 * a - 0.8), 0),
                at=(0.03 + 0.014 * math.sin(a - 0.3), 0.014 * math.cos(2 * a), 0.02 + 0.016 * math.cos(2 * a - 0.9)), blade=(8 + 3 * math.sin(a - 0.5), 9 + 2.6 * math.cos(2 * a - 1.2)))
        for k, ph in (("lf", u), ("rf", u + 0.5)):
            y, z, pit = gait(ph, WALK)
            c[k] = (0.02, y, z, pit, 9)
        perform(p, c)
    return Clip("Walk", L, f)


def sprint_pose(u):
    a = TAU * u
    c = dict(GUARD, hips=(0.012 * math.sin(a), -0.03, -0.105 + 0.055 * math.sin(2 * a - 1.0)), hipr=(24, -4 * math.sin(a), 15 * math.cos(a)),
             spine=(12, 3 * math.sin(a), -9 * math.cos(a) - 6), chest=(10 + 2 * math.cos(2 * a), 1.5 * math.sin(a), -13 * math.cos(a - 0.2) - 12), look=(0, 9 - 1.5 * math.cos(2 * a - 0.5), 0),
             at=(-0.40, 0.17 + 0.07 * math.cos(a - 0.3), 0.235 + 0.025 * math.cos(2 * a - 1.0)), blade=(-172 + 3 * math.sin(a - 0.4), -11 + 4.0 * math.cos(2 * a - 1.4)), edge=8, both=0,
             polr=(-0.75, 0.75, 0.25), la=(64 - 4 * math.cos(a), 30 - 48 * math.cos(a - 0.2), 0, 108 - 12 * math.cos(a - 0.2)))
    for k, ph in (("lf", u), ("rf", u + 0.5)):
        y, z, pit = gait(ph, SPRINT)
        c[k] = (-0.02, y, z, pit, 3)
    return c


def sprint():
    L = 0.6
    return Clip("Sprint", L, lambda p, t: perform(p, sprint_pose(t / L)))


def sprint_to_guard():
    """Brake on the left leg, swing the sword around the outside of the right leg, catch the grip."""
    s = Score(sprint_pose(0), 1.05, end=GUARD)
    s.key(0.16, lf=(0.05, -0.42, 0, -6, 8), hips=(0, 0.05, -0.17), hipr=(4, 0, 12), spine=(3, 0, -4), chest=(2, 0, -8), look=(0, 3, 0))
    s.key(0.10, rf=(0.02, 0.30, 0.20, 60, 10)).key(0.30, rf=(0.10, 0.02, 0.10, 16, 24)).key(0.40, rf=(0.21, 0.12, 0, 0, 36))
    s.key(0.24, at=(-0.42, 0.04, 0.16), blade=(-158, -22), la=(62, 34, 0, 86), both=0)
    s.key(0.40, at=(-0.45, -0.18, 0.13), blade=(-112, -16), hips=(-0.03, 0.05, -0.19), hipr=(4, 0, -20), spine=(5, 0, -8), chest=(7, 0, -14), both=0.0, la=(56, 48, 0, 70))
    s.key(0.52, both=0.25).key(0.64, both=1, at=(-0.31, -0.42, 0.24), blade=(-86, 34)).key(0.62, lf=(0.05, -0.42, 0, 0, 8))
    s.key(0.74, lf=(0.12, -0.28, 0.05, 8, 18), hips=(0.01, 0.03, -0.14))
    s.home(0.86, "lf", "rf", "hipr", "spine", "chest", "look").home(0.92, "hips")
    s.home()
    return scored("SprintToGuard", s)


# ---- strikes: written as functions of the moment of impact, so they can be chained
HIGH = dict(polr=(-0.75, -0.35, 0.35), poll=(0.7, -0.7, 0.1))     # elbows for a raised sword
FRONT = dict(polr=(-0.8, 0.1, -0.5), poll=(0.8, 0.1, -0.5))       # both arms reach forward


def cut_down(s, t0):
    """The great downward cut of the reference sheet, stepping into a deep lunge."""
    k = s.key
    k(t0 - 0.30, hips=(-0.04, 0.17, -0.13), hipr=(-7, 0, -30), spine=(-6, 0, -10), chest=(-9, 0, -14), look=(0, 2, 0), at=(-0.17, -0.02, 0.80), blade=(-14, 128), **HIGH)
    k(t0 - 0.17, hips=(-0.04, 0.20, -0.15), hipr=(-9, 0, -34), spine=(-7, 0, -12), chest=(-11, 0, -16), at=(-0.17, 0.02, 0.83), blade=(-12, 140), **HIGH)
    k(t0 - 0.06, hips=(-0.01, -0.06, -0.17), hipr=(4, 0, -8), spine=(2, 0, -2), chest=(2, 0, -4), at=(-0.10, -0.30, 0.86), blade=(-6, 96))
    k(t0, hips=(0.0, -0.22, -0.26), hipr=(12, 0, 10), spine=(9, 0, 6), chest=(9, 0, 5), at=(-0.05, -0.62, 0.60), blade=(-2, 40))
    k(t0 + 0.06, hips=(0.0, -0.29, -0.34), hipr=(17, 0, 22), spine=(12, 0, 4), chest=(13, 0, 0), look=(-4, 14, 0), at=(-0.03, -0.82, 0.24), blade=(3, -8))
    k(t0 + 0.13, hips=(0.0, -0.31, -0.37), hipr=(18, 0, 28), spine=(13, 0, 2), chest=(15, 0, -2), look=(-4, 18, 0), at=(-0.02, -0.86, 0.05), blade=(5, -19), **FRONT)
    k(t0 + 0.38, hips=(0.0, -0.30, -0.36), hipr=(17, 0, 27), spine=(12, 0, 2), chest=(14, 0, -2), look=(-2, 12, 0), at=(-0.02, -0.84, 0.06), blade=(5, -17), **FRONT)
    # the right foot steps far forward, the left one turns out and pushes
    k(t0 - 0.26, rf=(0.21, 0.12, 0, 0, 30)).key(t0 - 0.12, rf=(0.08, -0.42, 0.14, -4, 12)).key(t0 + 0.01, rf=(0.04, -0.94, 0.0, 0, 4)).key(t0 + 0.42, rf=(0.04, -0.94, 0, 0, 4))
    k(t0 - 0.06, lf=(0.17, 0.36, 0, 8, 50)).key(t0 + 0.10, lf=(0.17, 0.38, 0, 22, 54)).key(t0 + 0.38, lf=(0.17, 0.38, 0, 20, 54))


def cut_down_back(s, t0):
    """Gather from the lunge back into the guard."""
    s.key(t0 + 0.60, hips=(0.0, -0.10, -0.20), at=(-0.12, -0.56, 0.20), blade=(-34, 12), rf=(0.10, -0.35, 0.09, 14, 18)).home(t0 + 0.76, "rf")
    s.key(t0 + 0.52, lf=(0.15, 0.22, 0.04, 20, 40)).home(t0 + 0.68, "lf")
    s.home()


def downward_cut():
    s = action("DownwardCut", 1.6)
    s.key(0.14, lf=(0.15, 0.02, 0.05, 18, 26)).key(0.26, lf=(0.17, 0.35, 0, 0, 44))
    cut_down(s, 0.66)
    cut_down_back(s, 0.66)
    return scored("DownwardCut", s)


def cut_across(s, t0, reach=0.0):
    """Flat cut from his right to his left, driven by the hips."""
    k = s.key
    k(t0 - 0.17, hips=(-0.03, 0.09, -0.15), hipr=(0, 0, -40), spine=(2, 0, -14), chest=(2, 0, -18), look=(4, 2, 0), at=(-0.40, 0.00, 0.36), blade=(-142, 22), polr=(-0.8, 0.5, -0.1), poll=(0.4, -0.5, -0.75))
    k(t0 - 0.06, hips=(0.0, 0.02, -0.17), hipr=(3, 0, -14), spine=(4, 0, -6), chest=(5, 0, -10), at=(-0.36, -0.38, 0.35), blade=(-88, 10))
    k(t0, hips=(0.02, -0.05 - reach, -0.18), hipr=(5, 0, 10), spine=(5, 0, 6), chest=(7, 0, 4), at=(-0.08, -0.62, 0.33), blade=(-18, 2))
    k(t0 + 0.06, hips=(0.03, -0.07 - reach, -0.19), hipr=(5, 0, 26), spine=(5, 0, 12), chest=(7, 0, 14), at=(0.20, -0.52, 0.32), blade=(52, -3))
    k(t0 + 0.14, hips=(0.03, -0.07 - reach, -0.18), hipr=(4, 0, 34), spine=(4, 0, 15), chest=(5, 0, 20), look=(-4, 2, 0), at=(0.25, -0.46, 0.35), blade=(100, 6), polr=(-0.6, -0.2, -0.8), poll=(0.75, 0.55, -0.3))


def slash():
    s = action("Slash", 1.15)
    cut_across(s, 0.42, 0.04)
    s.key(0.24, lf=(0.21, -0.14, 0, 0, 22)).key(0.33, lf=(0.13, -0.28, 0.07, -6, 16)).key(0.43, lf=(0.12, -0.38, 0, 0, 14)).key(0.80, lf=(0.12, -0.38, 0, 0, 14)).key(0.92, lf=(0.15, -0.26, 0.05, 10, 20)).home(1.03, "lf")
    s.key(0.46, rf=(0.21, 0.12, 0, 14, 34)).key(0.70, rf=(0.21, 0.12, 0, 12, 34)).home(0.95, "rf")
    s.key(0.72, hips=(0.03, -0.08, -0.17), hipr=(3, 0, 28), spine=(4, 0, 12), chest=(5, 0, 16), at=(0.25, -0.45, 0.37), blade=(108, 14), look=(-2, 2, 0))
    s.key(0.92, at=(0.02, -0.46, 0.34), blade=(20, 52), hipr=(3, 0, 6))
    s.home()
    return scored("Slash", s)


def cut_rising(s, t0, reach=0.0, low=0.03):
    """Backhand from low left to high right."""
    k = s.key
    k(t0 - 0.16, hips=(0.03, 0.02, -0.23), hipr=(8, 0, 34), spine=(8, 0, 13), chest=(10, 0, 18), look=(-4, 4, 0), at=(0.20, -0.36, 0.12), blade=(128, -24), polr=(-0.6, -0.2, -0.8), poll=(0.8, 0.55, -0.1))
    k(t0 - 0.06, hips=(0.02, -0.04, -0.21), hipr=(6, 0, 18), spine=(6, 0, 8), chest=(8, 0, 10), at=(0.18, -0.46, 0.20), blade=(66, -16))
    k(t0, hips=(0.0, -0.07 - reach, -0.15), hipr=(0, 0, -4), spine=(0, 0, -4), chest=(0, 0, -2), at=(-0.09, -0.53, 0.40), blade=(4, 14))
    k(t0 + 0.06, hips=(-0.02, -0.07 - reach, -0.10 - low), hipr=(-4, 0, -22), spine=(-4, 0, -10), chest=(-6, 0, -12), at=(-0.32, -0.40, 0.62), blade=(-52, 44))
    k(t0 + 0.14, hips=(-0.03, -0.06 - reach, -0.08 - low), hipr=(-5, 0, -32), spine=(-5, 0, -13), chest=(-8, 0, -18), look=(4, -2, 0), at=(-0.42, -0.18, 0.72), blade=(-98, 64), polr=(-0.8, 0.4, -0.2), poll=(0.3, -0.8, -0.3))


def combo():
    """Three cuts in one breath: across, back up, and the great cut down."""
    s = action("Combo", 2.55)
    cut_across(s, 0.40, 0.03)
    s.key(0.22, lf=(0.21, -0.14, 0, 0, 22)).key(0.31, lf=(0.13, -0.26, 0.07, -6, 16)).key(0.41, lf=(0.12, -0.34, 0, 0, 14)).key(0.62, lf=(0.12, -0.34, 0, 0, 14))
    s.key(0.44, rf=(0.21, 0.12, 0, 14, 34)).key(0.62, rf=(0.21, 0.12, 0, 10, 34))
    cut_rising(s, 0.86, 0.05)
    s.key(0.82, rf=(0.21, 0.12, 0, 0, 34)).key(0.90, lf=(0.12, -0.34, 0, 10, 14))
    # the raised sword swings on over the shoulder into the last cut
    s.key(0.98, lf=(0.12, -0.34, 0, 12, 16)).key(1.13, lf=(0.15, -0.05, 0.08, 22, 28)).key(1.28, lf=(0.17, 0.35, 0, 4, 44))
    cut_down(s, 1.50)
    cut_down_back(s, 1.50)
    return scored("Combo", s)


def thrust():
    """Coil at the right hip, then the whole body goes behind the point."""
    s = action("Thrust", 1.3)
    k = s.key
    k(0.26, hips=(-0.03, 0.17, -0.19), hipr=(0, 0, -46), spine=(3, 0, -14), chest=(4, 0, -16), look=(3, 3, 0), at=(-0.28, 0.01, 0.29), blade=(9, 5), polr=(-0.6, 0.8, -0.2), poll=(0.3, -0.45, -0.85))
    k(0.40, hips=(-0.03, 0.20, -0.21), hipr=(0, 0, -50), spine=(3, 0, -16), chest=(4, 0, -18), at=(-0.28, 0.04, 0.29), blade=(8, 5), polr=(-0.6, 0.8, -0.2), poll=(0.3, -0.45, -0.85))
    k(0.48, hips=(0.0, -0.10, -0.22), hipr=(9, 0, -14), spine=(7, 0, -4), chest=(8, 0, -4), at=(-0.16, -0.46, 0.38), blade=(3, 2))
    k(0.545, hips=(0.0, -0.31, -0.27), hipr=(15, 0, 14), spine=(12, 0, 8), chest=(12, 0, 6), look=(-3, 6, 0), at=(-0.03, -0.78, 0.44), blade=(0, 1), **FRONT)
    k(0.70, hips=(0.0, -0.33, -0.28), hipr=(16, 0, 16), spine=(13, 0, 9), chest=(12, 0, 7), look=(-3, 7, 0), at=(-0.03, -0.79, 0.43), blade=(0, 0), **FRONT)
    k(0.90, hips=(0.0, -0.18, -0.21), hipr=(8, 0, -6), spine=(6, 0, 0), chest=(7, 0, 0), at=(-0.16, -0.50, 0.30), blade=(-26, 14))
    k(0.10, lf=(0.15, -0.10, 0.05, 14, 26)).key(0.22, lf=(0.15, 0.14, 0, 0, 40)).key(0.42, lf=(0.15, 0.16, 0, 6, 44)).key(0.56, lf=(0.15, 0.24, 0, 26, 46)).key(0.76, lf=(0.15, 0.24, 0, 22, 46)).key(0.96, lf=(0.15, 0.05, 0.05, 20, 34)).home(1.12, "lf")
    k(0.34, rf=(0.21, 0.12, 0, 0, 30)).key(0.44, rf=(0.08, -0.40, 0.11, -8, 12)).key(0.54, rf=(0.04, -0.76, 0, 0, 4)).key(0.78, rf=(0.04, -0.76, 0, 0, 4)).key(0.93, rf=(0.10, -0.34, 0.08, 12, 18)).home(1.08, "rf")
    k(0.26, edge=0).key(0.90, edge=0)
    s.home()
    return scored("Thrust", s, follow=False)


def whirl():
    """Two full turns with the sword stretched out, stepping around the left foot."""
    L = 1.95
    s = action("Whirl", L)
    k = s.key
    k(0.34, root=(0, 0, 0, -34), hips=(-0.03, 0.05, -0.23), hipr=(4, 0, -22), spine=(5, 0, -12), chest=(5, 0, -16), look=(30, 4, 0), at=(-0.42, -0.10, 0.22), blade=(-128, 2), polr=(-0.8, 0.5, -0.1), poll=(0.4, -0.5, -0.75))
    k(0.46, root=(0, 0, 0, 0)).key(1.16, root=(0, 0, 0, 650)).key(1.42, root=(0, 0, 0, 720), rest=True)
    k(0.50, hips=(0.05, 0.0, -0.10), hipr=(3, 4, 6), spine=(2, 3, 6), chest=(3, 3, 6), look=(26, 3, 0), at=(-0.29, -0.50, 0.30), blade=(-84, 2), polr=(-0.8, 0.3, -0.4), poll=(0.5, -0.2, -0.8))
    k(1.10, hips=(0.05, 0.0, -0.06), hipr=(3, 4, 6), spine=(2, 3, 6), chest=(3, 3, 6), look=(26, 3, 0), at=(-0.29, -0.50, 0.36), blade=(-84, 4), polr=(-0.8, 0.3, -0.4), poll=(0.5, -0.2, -0.8))
    k(1.32, hips=(0.0, -0.02, -0.23), hipr=(5, 0, 14), spine=(4, 0, 8), chest=(6, 0, 10), look=(0, 4, 0), at=(-0.12, -0.57, 0.28), blade=(0, -4))
    k(1.46, hips=(0.02, -0.02, -0.24), hipr=(5, 0, 24), spine=(5, 0, 10), chest=(7, 0, 12), look=(-4, 5, 0), at=(0.10, -0.55, 0.24), blade=(40, -8))
    k(1.72, hips=(0.01, 0.0, -0.17), at=(-0.12, -0.52, 0.26), blade=(-22, 24))
    s.home()

    def steps(c, t):
        # weight on the ball of the left foot, the right one pushes twice per turn
        q = smooth((t - 0.38) / 0.12) * (1 - smooth((t - 1.20) / 0.14))
        hop = lambda ph: max(0.0, math.sin(TAU * ph))
        ph = (c["root"][3] - 20) / 360 * 2
        g = lambda a, b: tuple(x + (y - x) * q for x, y in zip(a, b))
        c["lf"] = g(c["lf"], (0.03, -0.04, 0.05 * hop(ph), 22, 8))
        c["rf"] = g(c["rf"], (0.20, 0.10, 0.10 * hop(ph + 0.5), 26, 26))
        return c
    return scored("Whirl", s, extra=steps)


def wing_cut():
    """Signature: low coil, then a rising cut that sends off a blade of light."""
    s = action("WingCut", 1.75)
    k = s.key
    k(0.30, hips=(0.04, 0.10, -0.24), hipr=(7, 0, 36), spine=(8, 0, 14), chest=(10, 0, 20), look=(-6, 4, 0), at=(0.18, -0.33, 0.12), blade=(136, -20), polr=(-0.6, -0.2, -0.8), poll=(0.8, 0.55, -0.1))
    k(0.60, hips=(0.05, 0.13, -0.29), hipr=(9, 0, 42), spine=(9, 0, 16), chest=(12, 0, 23), look=(-8, 5, 0), at=(0.19, -0.30, 0.10), blade=(144, -22), polr=(-0.6, -0.2, -0.8), poll=(0.8, 0.55, -0.1))
    cut_rising(s, 0.80, 0.10, 0.11)
    s.keys["at"] = [x for x in s.keys["at"] if abs(x[0] - 0.64) > 1e-3]
    for c in ("hips", "hipr", "spine", "chest", "look", "blade", "polr", "poll"):
        s.keys[c] = [x for x in s.keys[c] if abs(x[0] - 0.64) > 1e-3]
    k(0.12, lf=(0.15, -0.02, 0.05, 14, 24)).key(0.24, lf=(0.15, 0.12, 0, 0, 34)).key(0.76, lf=(0.15, 0.12, 0, 8, 36)).key(0.86, lf=(0.15, 0.16, 0, 24, 38)).key(1.16, lf=(0.15, 0.16, 0, 20, 38)).key(1.34, lf=(0.15, 0.0, 0.05, 16, 28)).home(1.48, "lf")
    k(0.58, rf=(0.21, 0.12, 0, 10, 30)).key(0.69, rf=(0.10, -0.28, 0.12, -6, 14)).key(0.80, rf=(0.06, -0.58, 0, 0, 6)).key(1.20, rf=(0.06, -0.58, 0, 0, 6)).key(1.36, rf=(0.12, -0.2, 0.08, 12, 22)).home(1.52, "rf")
    k(1.18, hips=(-0.03, -0.14, -0.19), hipr=(-4, 0, -30), spine=(-4, 0, -12), chest=(-7, 0, -17), look=(4, -1, 0), at=(-0.42, -0.18, 0.71), blade=(-100, 68), polr=(-0.8, 0.4, -0.2), poll=(0.3, -0.8, -0.3))
    s.home()
    return scored("WingCut", s)


def kestrel_dive():
    """Leap on golden wings, hang for a moment, then come down blade first."""
    L = 2.75
    s = action("KestrelDive", L)
    k = s.key
    # crouch
    k(0.34, hips=(0.0, 0.05, -0.36), hipr=(20, 0, -24), spine=(12, 0, -10), chest=(12, 0, -12), look=(0, 2, 0), at=(-0.40, 0.02, 0.20), blade=(-140, -8), polr=(-0.8, 0.5, 0.0), poll=(0.5, -0.4, -0.75))
    k(0.42, hips=(0.0, 0.05, -0.38), hipr=(21, 0, -26), spine=(13, 0, -10), chest=(13, 0, -12))
    # leap: body long, sword sweeps up over the head
    k(0.42, root=(0, 0, 0, 0), rest=True).key(0.56, root=(0, 0.02, 0.36, 0)).key(0.72, root=(0, 0.03, 0.88, 0)).key(0.92, root=(0, 0.02, 1.17, 0)).key(1.10, root=(0, 0.0, 1.20, 0)).key(1.22, root=(0, -0.05, 1.06, 0)).key(1.34, root=(0, -0.10, 0.12, 0)).key(1.36, root=(0, -0.10, 0, 0), rest=True)
    k(0.56, hips=(0, 0, -0.04), hipr=(2, 0, -10), spine=(-2, 0, -6), chest=(-4, 0, -8), at=(-0.36, -0.38, 0.38), blade=(-92, 20), look=(0, -8, 0))
    k(0.84, hips=(0, 0, 0.0), hipr=(-8, 0, -5), spine=(-8, 0, -3), chest=(-10, 0, -4), at=(-0.18, -0.12, 0.86), blade=(-20, 104), look=(0, 14, 0), **HIGH)
    k(1.12, hips=(0, 0, 0.0), hipr=(-12, 0, -6), spine=(-10, 0, -5), chest=(-12, 0, -5), at=(-0.14, 0.03, 0.86), blade=(-10, 146), look=(0, 26, 0), **HIGH)
    k(1.24, hips=(0, -0.02, -0.04), hipr=(12, 0, -4), spine=(6, 0, 0), chest=(6, 0, -2), at=(-0.10, -0.32, 0.86), blade=(-6, 92), look=(0, 24, 0))
    k(1.30, hips=(0, -0.08, -0.18), hipr=(20, 0, 4), spine=(14, 0, 4), chest=(14, 0, 2), at=(-0.05, -0.62, 0.52), blade=(-2, 24))
    k(1.36, hips=(0, -0.14, -0.42), hipr=(27, 0, 10), spine=(18, 0, 6), chest=(20, 0, 5), at=(0.0, -0.60, 0.16), blade=(2, -34), look=(0, 26, 0), **FRONT)
    k(1.43, hips=(0, -0.15, -0.46), hipr=(29, 0, 11), spine=(19, 0, 6), chest=(22, 0, 6), at=(0.0, -0.60, 0.13), blade=(2, -38), look=(0, 28, 0), **FRONT)
    k(1.86, hips=(0, -0.14, -0.44), hipr=(27, 0, 10), spine=(18, 0, 6), chest=(20, 0, 5), at=(0.0, -0.60, 0.14), blade=(2, -37), look=(0, 14, 0), **FRONT)
    k(2.12, hips=(0, -0.08, -0.28), hipr=(12, 0, 0), spine=(8, 0, 2), chest=(8, 0, 2), at=(-0.10, -0.56, 0.22), blade=(-22, 0), look=(0, 5, 0))
    # legs: push off, tuck, reach for the ground, land in a deep stance
    k(0.42, lf=(0.21, -0.14, 0, 0, 22), rf=(0.21, 0.12, 0, 0, 36)).key(0.58, lf=(0.10, 0.04, 0.0, 50, 14), rf=(0.10, 0.20, 0.0, 58, 20))
    k(0.84, lf=(0.04, -0.10, 0.26, 24, 8), rf=(0.06, 0.34, 0.12, 66, 14)).key(1.14, lf=(0.05, -0.16, 0.34, 18, 8), rf=(0.07, 0.44, 0.26, 78, 14))
    k(1.27, lf=(0.12, 0.14, 0.12, 24, 24), rf=(0.10, -0.30, 0.16, 4, 12)).key(1.355, lf=(0.16, 0.34, 0.0, 28, 44), rf=(0.10, -0.50, 0.0, 0, 8)).key(1.92, lf=(0.16, 0.34, 0, 30, 44), rf=(0.10, -0.50, 0, 0, 8))
    k(2.12, lf=(0.15, 0.10, 0.05, 20, 32)).home(2.28, "lf").key(2.22, rf=(0.12, -0.50, 0, 4, 10)).key(2.36, rf=(0.14, -0.18, 0.07, 12, 22)).home(2.52, "rf")
    # wings: burst open while rising, beat once, fold back for the dive
    k(0.40, wing=(0, -0.3)).key(0.60, wing=(0.75, 0.25)).key(0.78, wing=(1, 1.0)).key(0.98, wing=(1, 0.45)).key(1.12, wing=(1, 1.12)).key(1.30, wing=(0.95, -0.25)).key(1.44, wing=(0.80, 0.75)).key(1.66, wing=(0.5, 0.95)).key(1.84, wing=(0, 1.05))
    s.home(2.45, "hipr", "spine", "chest", "look")
    s.home(L, "root", "hips", "at", "blade", "polr", "poll", "lf", "rf", "both", "wing", "edge", "la", "fist", "hipr", "spine", "chest", "look")
    return scored("KestrelDive", s)


def block():
    """Catch a blow on the flat of the blade, the left hand braced behind it, and shove it away."""
    s = action("Block", 1.3)
    k = s.key
    k(0.03, both=1, brace=0).key(0.20, both=0, brace=1).key(0.92, both=0, brace=1).key(1.14, both=1, brace=0)
    way = dict(polr=(-0.8, 0.35, -0.5))
    k(0.20, hips=(0.0, 0.03, -0.20), hipr=(3, 0, -10), spine=(4, 0, -2), chest=(5, 0, 0), look=(0, 4, 0), at=(-0.30, -0.40, 0.38), blade=(82, 25), edge=94, la=(50, 40, 0, 80), **way)
    k(0.33, hips=(0.0, 0.03, -0.20), hipr=(3, 0, -10), spine=(4, 0, -2), chest=(5, 0, 0), at=(-0.30, -0.41, 0.39), blade=(82, 25), edge=94, **way)
    k(0.40, hips=(0.01, 0.13, -0.26), hipr=(-6, 0, -4), spine=(-3, 0, 0), chest=(-3, 0, 2), look=(0, 9, 3), at=(-0.29, -0.31, 0.37), blade=(84, 29), edge=94, **way)
    k(0.56, hips=(0.01, 0.11, -0.25), hipr=(-2, 0, -6), spine=(1, 0, 0), chest=(2, 0, 2), look=(0, 5, 0), at=(-0.29, -0.34, 0.38), blade=(83, 27), edge=94, **way)
    k(0.74, hips=(0.0, -0.08, -0.17), hipr=(9, 0, -8), spine=(7, 0, 0), chest=(8, 0, 0), at=(-0.29, -0.55, 0.42), blade=(82, 22), edge=94, **way)
    k(0.86, hips=(0.0, -0.07, -0.17), at=(-0.29, -0.53, 0.40), blade=(76, 24), edge=90, **way)
    k(0.36, rf=(0.21, 0.12, 0, 0, 36)).key(0.45, rf=(0.16, 0.25, 0.0, 6, 38)).key(0.88, rf=(0.16, 0.25, 0.0, 12, 38)).key(1.02, rf=(0.16, 0.18, 0.04, 14, 36)).home(1.14, "rf")
    s.home()
    return scored("Block", s, follow=False)


def salute():
    """Sword before the visor, a bow of the head, and back to work."""
    s = action("Salute", 2.6)
    k = s.key
    k(0.12, both=1).key(0.34, both=0, la=(70, 20, 0, 60)).key(0.62, la=(66, 26, 42, 122), fist=1)
    k(0.60, hips=(0.0, 0.03, -0.085), hipr=(0, 0, -3), spine=(-1, 0, -1), chest=(-3, 0, 0), look=(0, -2, 0), at=(-0.15, -0.36, 0.40), blade=(-80, 86), polr=(-0.8, 0.1, -0.6))
    k(1.02, hips=(0.0, 0.03, -0.085), hipr=(1, 0, -3), spine=(2, 0, -1), chest=(2, 0, 0), look=(0, 17, 0), at=(-0.15, -0.35, 0.39), blade=(-80, 86), la=(66, 26, 42, 122))
    k(1.34, hipr=(0, 0, -3), spine=(-1, 0, -1), chest=(-2, 0, 0), look=(0, 0, 0), hips=(0.0, 0.03, -0.085), at=(-0.15, -0.36, 0.42), blade=(-80, 84), la=(66, 26, 42, 122))
    k(1.60, at=(-0.40, -0.40, 0.30), blade=(-78, 14), hips=(-0.01, 0.03, -0.06), la=(62, 16, -20, 80)).key(1.80, at=(-0.43, -0.22, 0.12), blade=(-92, -34), la=(66, 14, 0, 50), look=(-6, 0, 0), both=0)
    k(2.02, at=(-0.40, -0.34, 0.16), blade=(-92, -8), both=0).key(2.24, both=1, at=(-0.31, -0.42, 0.22), blade=(-84, 30))
    s.home()
    return scored("Salute", s, follow=False)


def hit():
    s = action("Hit", 0.8, lag={})
    k = s.key
    k(0.07, hips=(0.03, 0.12, -0.16), hipr=(-10, 5, 10), spine=(-10, 4, 8), chest=(-12, 5, 12), look=(24, -10, 9), at=(-0.27, -0.24, 0.24), blade=(-60, 60))
    k(0.18, hips=(0.03, 0.15, -0.19), hipr=(-7, 5, 13), spine=(-7, 4, 10), chest=(-8, 5, 14), look=(18, 0, 7), at=(-0.27, -0.24, 0.21), blade=(-62, 58))
    k(0.42, hips=(0.01, 0.06, -0.17), hipr=(4, 0, -6), spine=(5, 0, -2), chest=(6, 0, -2), look=(2, 4, 0), at=(-0.29, -0.40, 0.22), blade=(-82, 38))
    k(0.03, rf=(0.21, 0.12, 0, 0, 36)).key(0.12, rf=(0.17, 0.26, 0.05, 10, 38)).key(0.20, rf=(0.17, 0.33, 0, 4, 40)).key(0.46, rf=(0.17, 0.33, 0, 8, 40)).key(0.58, rf=(0.16, 0.22, 0.05, 14, 38)).home(0.68, "rf")
    k(0.10, lf=(0.21, -0.14, 0, -12, 22)).key(0.26, lf=(0.21, -0.14, 0, 0, 22))
    s.home()
    return scored("Hit", s, follow=False)


def death():
    """He is hit, sinks to his knees, the sword slips down, then he falls."""
    L = 2.9
    s = action("Death", L, lag={})
    k = s.key
    k(0.08, hips=(0.03, 0.12, -0.16), hipr=(-12, 4, 10), spine=(-12, 4, 8), chest=(-14, 5, 12), look=(22, -14, 9), at=(-0.29, -0.25, 0.26), blade=(-62, 58), both=1)
    k(0.26, both=0, la=(48, 6, 0, 40), fist=0.4)
    k(0.40, hips=(0.0, 0.10, -0.22), hipr=(2, 0, -8), spine=(8, 0, -4), chest=(12, 0, -6), look=(4, 18, 6), at=(-0.40, -0.24, 0.16), blade=(-70, -10), la=(58, 22, 0, 62))
    # knees hit the ground, the point of the sword with them
    k(0.82, hips=(0.0, 0.06, -0.50), hipr=(4, 0, -6), spine=(10, 0, -3), chest=(14, 0, -4), look=(0, 26, 5), at=(-0.40, -0.20, 0.05), blade=(-60, -26), la=(66, 20, 0, 48), fist=0.3)
    k(0.94, hips=(0.0, 0.05, -0.47), hipr=(6, 0, -6), spine=(14, 0, -3), chest=(18, 0, -4), look=(0, 34, 6))
    k(1.42, hips=(0.0, 0.05, -0.485), hipr=(4, 2, -6), spine=(9, 2, -2), chest=(12, 2, -2), look=(2, 20, 8), at=(-0.41, -0.20, 0.04), blade=(-58, -24), la=(70, 14, 0, 36))
    # one last breath, then forward
    k(1.62, hips=(0.0, 0.02, -0.50), hipr=(14, 2, -4), spine=(12, 2, 0), chest=(14, 2, 0), look=(4, 30, 8), la=(60, 34, 0, 40))
    k(1.98, hips=(0.02, -0.18, -0.80), hipr=(76, 4, 4), spine=(8, 0, 2), chest=(6, 0, 2), look=(24, 62, 8), at=(-0.40, -0.58, -0.02), blade=(-34, -4), la=(20, 62, 0, 58))
    k(2.06, hips=(0.02, -0.20, -0.775), hipr=(80, 4, 4), spine=(4, 0, 2), chest=(3, 0, 2))
    k(2.18, hips=(0.02, -0.20, -0.80), hipr=(82, 5, 4), spine=(4, 0, 2), chest=(4, 0, 2), look=(30, 68, 8), at=(-0.41, -0.60, -0.04), blade=(-32, -3), la=(18, 60, 0, 62), rest=True)
    k(0.10, rf=(0.21, 0.12, 0, 0, 36)).key(0.22, rf=(0.16, 0.24, 0.05, 14, 30)).key(0.34, rf=(0.14, 0.30, 0, 14, 26)).key(0.60, rf=(0.10, 0.34, 0, 50, 16)).key(0.82, rf=(0.08, 0.40, 0.0, 86, 10)).key(1.62, rf=(0.08, 0.40, 0, 88, 10)).key(2.02, rf=(0.10, 0.62, 0.03, 128, 14))
    k(0.30, lf=(0.21, -0.14, 0, 0, 22)).key(0.56, lf=(0.13, 0.06, 0.02, 40, 18)).key(0.82, lf=(0.08, 0.36, 0, 86, 10)).key(1.62, lf=(0.08, 0.36, 0, 88, 10)).key(2.02, lf=(0.10, 0.56, 0.03, 128, 18))
    k(0.40, edge=GUARD["edge"]).key(0.90, edge=60).key(1.98, edge=88)
    return scored("Death", s, follow=False, ground=True)


BONES = rig()
BONES.scaled(K)


def build():
    r = rig()
    ms = meshes(r)
    for m in ms:
        m.scale(K)
    r.scaled(K)
    clips = [Clip("A-Pose", 1 / 30, apose, springs=False), Clip("T-Pose", 1 / 30, tpose, springs=False),
             idle(), walk(), sprint(), sprint_to_guard(), slash(), combo(), downward_cut(), thrust(), whirl(), wing_cut(), kestrel_dive(), block(), hit(), salute(), death()]
    if "CLIPS" in os.environ:
        clips = [c for c in clips if c.name in os.environ["CLIPS"].split(",")]
    if "CHECK" in os.environ:
        strain(r, clips)
    return dict(meshes=ms, rig=r, clips=clips, springs=springs(), options=dict(gradient=0.06, whole_facets=True, ao_inset=0.22, ao_floor={"cloth": 0.5}, apart=("Weapon",)), sheet=SHEET, clip_sheet=CLIPS)


def springs():
    """Cloth follows through and lies on the thighs, hip plates swing a little."""
    out = []
    th = lambda sd, a, b: (f"{sd}UpLeg", a, b)
    for sd, s in SIDES:
        for i in (1, 2, 3):
            out.append(Spring([f"{sd}Tasset{i}"], stiff=0.42, damp=0.52, gravity=0.0, avoid=[th(sd, 0.120, 0.128)], side=(s, -0.2, 0.4)))
        plates = []
        for i in (1, 2, 3):
            d = BONES.tail[f"{sd}Tasset{i}"] - BONES.head[f"{sd}Tasset{i}"]
            plates.append((f"{sd}Tasset{i}", (-d.z * s, 0, d.x * s)))
        cloth = dict(stiff=0.10, damp=0.80, gravity=0.35, soften=0.85, floor=0.012, under=plates)
        out.append(Spring([f"{sd}SkirtFront{i}" for i in (1, 2, 3)], avoid=[th(sd, 0.140, 0.155)], side=(0, -1, 0.45), **cloth))
        out.append(Spring([f"{sd}SkirtBack{i}" for i in (1, 2, 3)], avoid=[th(sd, 0.135, 0.130)], side=(0, 1, 0.45), **cloth))
    out.append(Spring(["Tabard1", "Tabard2", "Tabard3"], stiff=0.10, damp=0.80, gravity=0.35, soften=0.85, floor=0.012, avoid=[th("Left", 0.15, 0.15), th("Right", 0.15, 0.15)], side=(0, -1, 0.45)))
    return out


def jumps(r, c, limit=26):
    """Joints that change their speed abruptly from one frame to the next (degrees per frame)."""
    ps = bake(r, c)
    bad = {}
    for b in r.order:
        if b.startswith(("Weapon", "LeftWing", "RightWing")) or "Hand" in b[5:] and b[-1].isdigit():
            continue
        q = [p.q[b] for p in ps]
        step = [q[i].rotation_difference(q[i + 1]) for i in range(len(q) - 1)]
        for i in range(len(step) - 1):
            d = math.degrees(step[i].rotation_difference(step[i + 1]).angle)
            d = min(d, 360 - d)
            if d > max(limit, bad.get(b, (0, 0))[0]):
                bad[b] = (d, i + 1)
    if bad:
        print(f"jumps  {c.name:14} " + ", ".join(f"{b} {d:.0f}@{i/FPS:.2f}" for b, (d, i) in sorted(bad.items(), key=lambda x: -x[1][0])[:6]))


def strain(r, clips):
    """Report hands that lose the grip and wrists that bend too far."""
    for c in clips:
        STRAIN.clear()
        bake(r, c)
        if not STRAIN:
            continue
        bend = lambda q, sd, s: math.degrees((q.q[f"{sd}Hand"] @ mir(EA, s)).angle(mir(EA, s)))
        fr = [(1000 * a, 1000 * b, bend(q, "Right", -1), bend(q, "Left", 1), i) for i, (a, b, q) in enumerate(STRAIN)]
        worst = lambda k: "{:.0f}@{:.2f}".format(*(lambda x: (x[k], x[4] / FPS))(max(fr, key=lambda x: x[k])))
        jumps(r, c)
        print(f"strain {c.name:14} off the grip, mm: right {worst(0)}, left {worst(1)}; wrist bend: right {worst(2)}, left {worst(3)}")


SHEET = [("rest", 0, 0), ("rest", 90, 0), ("rest", 180, 0), ("rest", 32, 8)]
CLIPS = []
