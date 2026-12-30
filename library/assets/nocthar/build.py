"""Nocthar, der Mondbrecher: legendary champion, designed here (no reference picture).

He broke the moon and carries what is left of it: nine fragments hang behind his shoulders as an
open crescent, serve him as missiles and close to a full moon for his strongest attack. Night-blue
plate with aged gold rims (the knight's language), stone and a glowing core (the golem's).

Unit while modelling: centimetres, `K` turns them into metres. X = his left, -Y = front, Z = up.
The bind pose is an A-pose. Weapon space W(s, e, f): s along the shaft towards the blade with 0 in
the right fist, e towards the cutting edge, f across the flat.
"""
import math
import os
import random

import numpy as np

from kit import *
from kit.fighter import *

K = 0.01

# night-blue plate, aged gold, moonstone, violet cloth, cold light
N, NL, ND, NX = "#40447a", "#50558f", "#2f3260", "#1b1c38"
RIM, RIML, RIMD = "#8b92b8", "#a6adcc", "#646a92"
G, GL, GD = "#d3a349", "#e6bf6a", "#94692a"
MOON, MOONL, MOOND, CRATER = "#bbb6c9", "#d5d0dd", "#9791ae", "#777290"
CLOTH, CLOTHL, CLOTHD = "#55357f", "#68449a", "#341f54"
CAPE, CAPEL, CAPED = "#2c2b5c", "#36366e", "#211f45"
LINING, LININGD = "#5a3a86", "#3d2560"
SUIT, SUITL, VOID = "#262433", "#322f42", "#07070e"
STRAP, STRAPD = "#43324f", "#2c2036"
ICE, HOT, VIOLET = "#79c4ff", "#cfeeff", "#8c6cff"
PALE, WARM = "#d9def0", "#ffe9b8"

SIDES = (("Left", 1), ("Right", -1))


def P(x, y, z):
    return V((x, y, z))


def pts(**k):
    return {n: P(*p) for n, p in k.items()}


def edges(m, b, light_, angle=16.0, to=PALE):
    """Two kinds of painted edge: faint where facets meet, bright where a plate ends."""
    m.bevel(b * 0.7, 1, angle=angle, max_angle=40, edge_light=light_ * 0.3, edge_to=to, convex=True, recalc=False)
    return m.bevel(b, 1, angle=40, edge_light=light_, edge_to=to, convex=True, recalc=False)


def finish(m, t=0.9, b=0.2, edge=0.55, angle=16, wall=NX, inner=NX, to=PALE, golden=True):
    """Sheet -> plate with thickness and pale worn edges. Walls next to gold stay gold."""
    m.weld(1e-3)
    if t:
        n = len(m.f)
        m.shell(t, "#010203", inner)
        for i in range(n, len(m.f)):
            if m.col[i] == "#010203":
                m.col[i] = GD if golden and m.mat[i] == "gold" else wall
            elif m.mat[i] == "gold":
                m.col[i] = GD
    return edges(m, b, edge, angle, to)


def solid(m, b=0.2, edge=0.5, angle=18, to=PALE):
    m.outward()
    return edges(m, b, edge, angle, to)


def golden(m, b=0.16, edge=0.5, angle=16):
    m.outward()
    return m.bevel(b, 1, angle=angle, edge_light=edge, edge_to=WARM, convex=True, recalc=False)


def mirrored_faces(faces, centre):
    """Faces of the +X half and their mirror images; `centre` names stay as they are."""
    q = lambda k: k if k in centre else k + "'"
    return faces + [(" ".join(q(k) for k in f.split()), *r) for f, *r in faces]


def mirrored_points(p, centre):
    return {**p, **{f"{k}'": V((-v.x, v.y, v.z)) for k, v in p.items() if k not in centre}}


def mirrored_rims(rims, centre):
    q = lambda k: k if k in centre else k + "'"
    return {**rims, **{" ".join(q(k) for k in e.split()): r for e, r in rims.items()}}


def oval(z, rx, front, back, n=12, dip=0.0, phase=0.5, x=0.0, y=0.0, power=1.0):
    """Horizontal ring; the first point lies next to the front. dip > 0 lowers the front."""
    out = []
    for i in range(n):
        t = TAU * (i + phase) / n
        c, s = math.cos(t), math.sin(t)
        c, s = math.copysign(abs(c) ** power, c), math.copysign(abs(s) ** power, s)
        out.append(P(x + rx * s, y - (front if c > 0 else back) * c, z - dip * max(c, 0) ** 1.5))
    return out


def sickle(R, w, A=125.0, t=1.6, n=14, f=0.5, cols=(GL, G, GD), mat="gold", lip=0.0, blunt=0.0):
    """Crescent in the x-z plane, open upwards, centre of its outer circle at the origin.
    w: width at the bottom, A: how far the horns reach (degrees from the bottom), t: half
    thickness of the ridge, f: where the ridge runs between outer (0) and inner edge (1),
    lip: half thickness at the outer edge. cols: outer, inner front face, back faces."""
    a_ = rad(A)
    off = (R * R - (R - w) ** 2) / (2 * (R - w) - 2 * R * math.cos(a_))
    r = R - w + off
    b_ = math.atan2(R * math.sin(a_), off + R * math.cos(a_))
    m = Mesh()
    rows = []
    for i in range(n + 1):
        k = 2 * i / n - 1
        k = math.copysign(abs(k) ** 0.92, k)
        o = V((R * math.sin(a_ * k), 0, -R * math.cos(a_ * k)))
        q = V((r * math.sin(b_ * k), 0, off - r * math.cos(b_ * k)))
        rows.append((o, o.lerp(q, f), q, max(1 - abs(k) ** 2.2, 0.0)))
    for o, c, q, th in rows:
        h = t * (0.16 + 0.84 * th)
        l = lip * th
        m.v += [o + V((0, -l, 0)), c + V((0, -h, 0)), q + V((0, -h * 0.35, 0)), q + V((0, h * 0.35, 0)), c + V((0, h, 0)), o + V((0, l, 0))]
    for i in range(n):
        a, b = i * 6, (i + 1) * 6
        for j, c in ((0, cols[0]), (1, cols[1]), (2, cols[2]), (3, cols[2]), (4, cols[2])):
            m.add_face((a + j, b + j, b + j + 1, a + j + 1), c, mat, jit=0.025)
        if lip:
            m.add_face((a + 5, b + 5, b, a), cols[0], mat, jit=0.025)
    m.w = [{} for _ in m.v]
    m.weld(1e-3)
    return m.outward()


def moon_disc(r, phase, ring_=0.22, t=0.6):
    """Medallion with one phase of the moon, facing -Y. phase 0 = dark .. 1 = full."""
    out = []
    n = 10
    c = lambda rr, y: [P(rr * math.sin(TAU * (i + 0.5) / n), y, -rr * math.cos(TAU * (i + 0.5) / n)) for i in range(n)]
    out.append(loft([c(r * 0.96, t * 0.6), c(r, -t * 0.5), c(r * (1 - ring_ * 0.35), -t), c(r * (1 - ring_), -t * 0.55)], G, "gold", cap=(False, True), cols=[GD, WARM, G], jit=0.03).outward())
    out[0].paint(NX, "metal", where=lambda q, nn: nn.y < -0.9 and V((q.x, q.z)).length < r * 0.5)
    ri = r * (1 - ring_ * 1.15)
    if phase > 0:
        k = 2 * phase - 1  # terminator runs from +1 (dark) to -1 (full)
        m = Mesh()
        h = 7
        for i in range(h + 1):
            a = math.pi * i / h
            z, x = -ri * math.cos(a), ri * math.sin(a)
            m.v += [P(x, -t * 0.62, z), P(-k * x, -t * 0.62 - 0.45 * math.sin(a), z)]
        for i in range(h):
            m.add_face((2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1), MOONL if i % 2 else MOON, "stone", jit=0.03)
        m.w = [{} for _ in m.v]
        out.append(m.weld(1e-3).facing((0, 20, 0)))
    return merge(out)


# ------------------------------------------------------------------ skeleton
A_DOWN = 49.0
SH = P(28.0, 1.0, 169.0)
EA = V((math.cos(rad(A_DOWN)), 0, -math.sin(rad(A_DOWN))))  # along the arm
EH = V((math.sin(rad(A_DOWN)), 0, math.cos(rad(A_DOWN))))  # out of the back of the hand
HAND = 0.244  # the proven hand of the knight, in its own unit, scaled to this body


def AP(a, Y, h):
    """Arm space: a along the arm from the shoulder joint, Y front/back, h towards the back of the hand."""
    return SH + EA * a + EH * h + V((0, Y, 0))


ELBOW, WRIST = 33.5, 62.0


def HP(a, y, h):
    """Hand space in the knight's unit: a from the wrist."""
    return AP(WRIST + a * HAND, y * HAND, h * HAND)


FINGERS = {  # name: (root a from the wrist, root y, spread degrees, half width, three lengths)
    "Index": (65, -26.5, -3.0, 7.6, (29, 24, 27)),
    "Middle": (67, -9.0, -0.5, 7.8, (31, 25, 29)),
    "Ring": (65, 8.6, 2.5, 7.4, (29, 24, 27)),
    "Pinky": (60, 25.5, 6.0, 6.8, (24, 19, 24)),
}
THUMB = [(19, -22, -8), (44, -38, -12), (66, -46, -14), (90, -50, -16)]
GRIP = (53, 0.0, -25.5)


def finger_line(name):
    a, y, spread, _, ls = FINGERS[name]
    d = V((math.cos(rad(spread)), math.sin(rad(spread)), 0))
    p = V((a, y, 0))
    out = [p]
    for l in ls:
        p = p + d * l
        out.append(p)
    return out


GRIP_AT = HP(*GRIP)
GRIP_R = V((-GRIP_AT.x, GRIP_AT.y, GRIP_AT.z))


def W(s, e, f):
    """Weapon space, already in his right fist."""
    v = GRIP_AT + V((0, -1, 0)) * s + EA * e + EH * f
    return V((-v.x, v.y, v.z))


PELVIS_Z = 108.0
CAPE_X = {"L": 1, "M": 0, "R": -1}
CAPE_Z = (166, 128, 92, 56, 16)


def cape_line(k):
    return [P(k * (15 + 21 * t), (13.5, 21, 25, 28.5, 32)[i] - abs(k) * (0, 1.5, 2, 2.5, 3)[i], z) for i, (z, t) in enumerate((z, (166 - z) / 150) for z in CAPE_Z)]


def rig():
    r = humanoid(dict(
        hips=P(0, 0, PELVIS_Z), spine=P(0, 0.5, 121), chest=P(0, 1, 136), neck=P(0, 2, 173), head=P(0, 0, 184), top=P(0, 0, 216),
        shoulder=P(8, 1.5, 170), arm=SH, elbow=AP(ELBOW, 0, 0), wrist=AP(WRIST, 0, 0), fingers=HP(65, 0, 0),
        leg=P(12.5, 0, 104), knee=P(15.5, -0.5, 58), ankle=P(17, 1.5, 12), toe=P(20, -13, 3), toeEnd=P(21.5, -27, 3),
    ))
    for sd, s in SIDES:
        m = lambda p: V((p.x * s, p.y, p.z))
        for n in FINGERS:
            l = finger_line(n)
            par = f"{sd}Hand"
            for i in range(3):
                r.add(f"{sd}Hand{n}{i+1}", m(HP(*l[i])), m(HP(*l[i + 1])), par)
                par = f"{sd}Hand{n}{i+1}"
        par = f"{sd}Hand"
        for i in range(3):
            r.add(f"{sd}HandThumb{i+1}", m(HP(*THUMB[i])), m(HP(*THUMB[i + 1])), par)
            par = f"{sd}HandThumb{i+1}"
        r.add(f"{sd}Pauldron", m(P(24, 1, 179)), m(P(46, 1, 171)), f"{sd}Shoulder")
        r.add(f"{sd}PauldronLow", m(P(28, 1, 173)), m(P(50, 1, 159)), f"{sd}Shoulder")
        r.add(f"{sd}Knee", m(P(15.5, -2, 58)), m(P(15.5, -16, 58)), f"{sd}UpLeg")
        for i, (x, y, z, x1, y1, z1) in enumerate(((10.5, -11, 111, 18, -16, 80), (17, 0, 111, 28, 0, 76))):
            r.add(f"{sd}Tasset{i+1}", m(P(x, y, z)), m(P(x1, y1, z1)), "Hips")
        for n, y0, y1, x0, x1, hem in (("Back", 11, 13, 10, 17, 32),):
            line = [P(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, 112 + (hem - 112) * t) for t in (0, 0.34, 0.67, 1)]
            r.chain(f"{sd}Skirt{n}", [m(p) for p in line], "Hips")
    r.chain("Tabard", [P(0, -13.5, 111), P(0, -16.5, 88), P(0, -18, 66), P(0, -19, 44), P(0, -19.5, 20)], "Hips")
    for c, k in CAPE_X.items():
        r.chain(f"Cape{c}", cape_line(k), "Chest")
    r.heel_y = 9.0
    r.add("Weapon", GRIP_R, GRIP_R + V((0, -10, 0)), "RightHand")
    r.add("WeaponTip", W(*EDGE_TIP), W(*EDGE_TIP) + V((0, -4, 0)), "Weapon")
    r.add("WeaponBase", W(*EDGE_BASE), W(*EDGE_BASE) + V((0, -4, 0)), "Weapon")
    r.add("WeaponMoon", W(BLADE_S, 8, 0), W(BLADE_S, 8, 0) + V((0, -4, 0)), "Weapon")
    r.add("Core", P(0, -15.5, 152), P(0, -20, 152), "Chest")
    r.add("Halo", HALO, HALO + V((0, 0, 10)), "Root")
    for i in range(SHARDS):
        h = halo_slot(i)
        r.add(f"Moon{i+1}", h, h + V((0, 0, 6)), "Root")
    return r


# ------------------------------------------------------------------ head: moonstone mask in a deep hood
def head(r):
    out = []
    c = {"T", "M1", "N0", "N1", "M2", "C"}
    p = pts(T=(0, -14.5, 212), M1=(0, -17.2, 204), N0=(0, -17.0, 199), N1=(0, -19.6, 191.4), M2=(0, -17.2, 188), C=(0, -17.0, 179.5),
            A=(6.2, -12.6, 211), Bi=(1.7, -17.3, 199.2), Bo=(8.6, -11.4, 203.2), S0=(9.3, -4.5, 209), S1=(10.2, -3.5, 200),
            Ei=(2.1, -15.7, 196.3), Eo=(8.4, -10.0, 199.6), K=(8.9, -9.4, 193.2), L=(3.3, -15.8, 189.2), S2=(9.0, -3, 190), J=(6.0, -10.4, 184), C1=(2.2, -16.0, 180), Y=(3.4, -16.0, 193.0))
    f = [("T A Bo M1", MOON), ("M1 Bo Bi N0", MOOND), ("A S0 S1 Bo", MOOND), ("N0 Bi Ei N1", MOOND), ("N1 Ei Y", MOON), ("N1 Y L M2", MOOND),
         ("Ei Eo K Y", MOOND), ("Y K L", MOON), ("Bo S1 S2 K Eo", CRATER), ("L K J C1", MOON), ("M2 L C1 C", MOONL), ("K S2 J", MOOND)]
    face = facets(mirrored_points(p, c), mirrored_faces(f, c), "bone", 0.025).facing(P(0, 6, 195))
    surf = face.copy()
    out.append(finish(face, 0.7, 0.14, 0.45, 12, wall=CRATER, inner=VOID, to="#ffffff", golden=False))
    # the eyes: slits of cold light, deeper than the brow
    for s in (1, -1):
        q = pts(a=(1.2, -15.6, 199.4), b=(8.6, -9.2, 203.4), c=(9.0, -8.4, 199.0), d=(1.8, -14.6, 195.6), m=(4.6, -12.9, 199.3))
        out.append(facets({k: V((v.x * s, v.y, v.z)) for k, v in q.items()}, [("a b m", ICE), ("b c m", HOT), ("c d m", ICE), ("d a m", HOT)], "glow", 0).facing(P(0, 6, 198)))
    # a crack from the brow over the left eye: the light behind the mask shows
    front = V((0, 1, 0))
    o = P(0, -40, 195)
    for line, w_ in (((( -3.6, 17), (-4.8, 13.2), (-3.4, 11.4), (-5.6, 8.4)), 0.62), (((-5.2, 4.6), (-6.4, 1.6), (-4.6, -1.6), (-5.6, -5.2), (-4.0, -8.6)), 0.7), (((-4.6, -1.6), (-2.6, -3.0)), 0.45), (((-4.8, 13.2), (-7.0, 13.8)), 0.42)):
        out.append(stroke(surf, [(-x, y) for x, y in line], w_, o, front, lift=0.18, col=ICE, step=1.4, thick=0.3))
    # gold: spine over the brow, a tear line under the right eye, lips closed by three bars
    ridge = [P(0, -14.7, 213), P(0, -18.1, 204.2), P(0, -17.9, 200)]
    rows = [[q + V((-w_, 0.55, 0)), q + V((0, -0.55, 0)), q + V((w_, 0.55, 0))] for q, w_ in zip(ridge, (2.6, 1.7, 0.5))]
    out.append(finish(grid(rows, lambda i, j: GL if j else G, "gold").facing(P(0, 0, 200)), 0.8, 0.1, 0.5, 14, GD, GD, WARM))
    for x in (-2.0, 0, 2.0):
        out.append(golden(box(0.55, 1.0, 5.0 - abs(x) * 0.5, G, "gold", jit=0.02).rot(x=-4).move(x, -17.2 + abs(x) * 0.55, 185.2), 0.1))
    # skull cap: darkness inside the hood
    dark_ = loft([oval(178, 7, 6, 7, 8), oval(188, 9.5, 9, 10, 8), oval(200, 10.3, 9.5, 11, 8), oval(210, 8, 7, 9, 8)], VOID, "cloth", jit=0)
    out.append(dark_)
    # crescent crest
    cr = sickle(25, 7.0, 128, 1.5, 16, 0.55)
    for m in (cr,):
        m.rot(x=-9).move(0, -19.2, 231.5)
        out.append(m.bevel(0.16, 1, angle=14, edge_light=0.5, edge_to=WARM, convex=True, recalc=False))
    st = gem(1.9, 3.0, 6, HOT, "gem", 0.4).aim((0, -1, 0.15)).move(0, -19.6, 209.8)
    out.append(st)
    soc = loft([[P(rr * math.sin(TAU * i / 6), y, 209.8 + rr * math.cos(TAU * i / 6) + (-19 - y) * -0.1) for i in range(6)] for rr, y in ((3.6, -16.5), (3.4, -19.6), (2.6, -20.4), (2.0, -19.4))], G, "gold", cols=[GD, GL, GD], cap=(True, False), jit=0.02)
    out.append(golden(soc, 0.1))
    for m in out:
        m.bind("Head")

    # hood: rings from the front edge to the back of the head, columns from chin over the top to chin
    rows = [
        [(9.5, -15.5, 176), (13.2, -14.0, 184), (14.8, -13.0, 194), (14.0, -13.8, 204), (9.6, -15.6, 213.5), (0, -18.8, 220)],
        [(12.5, -10.0, 174), (15.6, -8.0, 184), (17.0, -6.5, 195), (16.0, -6.5, 207), (10.4, -7.2, 217.5), (0, -9.4, 223.5)],
        [(15.0, -2.0, 173), (17.0, 1.0, 184), (17.6, 2.5, 196), (15.6, 3.6, 208), (9.8, 3.6, 218), (0, 2.6, 222.5)],
        [(13.0, 8.0, 173), (14.6, 11.0, 184), (14.4, 12.6, 196), (12.0, 13.4, 206), (7.0, 14.0, 213.5), (0, 14.6, 216.5)],
        [(6.5, 13.0, 173), (7.6, 16.0, 184), (7.2, 17.8, 196), (5.8, 18.6, 203), (3.2, 19.4, 207.5), (0, 20.4, 209.5)],
    ]
    rows.append([(0.6, 14.0, 173), (0.6, 17.4, 184), (0.5, 19.4, 196), (0.4, 20.0, 203), (0.2, 20.6, 207.5), (0, 20.8, 209.4)])
    full = [[P(*q) for q in x] + [P(-q[0], q[1], q[2]) for q in reversed(x[:-1])] for x in rows]
    tone = [[CLOTH, CLOTHL, CLOTH, CLOTHL, CLOTHL], [CLOTHD, CLOTH, CLOTH, CLOTH, CLOTHL], [CLOTHD, CLOTHD, CLOTH, CLOTH, CLOTH], [CLOTHD, CLOTHD, CLOTHD, CLOTH, CLOTH], [CLOTHD] * 5]
    hood = grid(full, lambda i, j: tone[i][j if j < 5 else 9 - j], "cloth", 0.03).facing(P(0, 0, 196))
    w = blend(lambda q: {"Neck": 0.6, "Chest": 0.4}, lambda q: {"Head": 1.0}, lambda q: (q.z - 172) / 14)
    out.append(finish(hood, 0.8, 0.22, 0.16, 14, CLOTHD, "#1a1030", "#b79be0", golden=False).bind(w))
    # gold hem with a second, thin line behind it
    a, b = full[0], full[1]
    trim = [[q + V((0, -1.0, 0)) + (q - P(0, q.y, 196)).normalized() * 0.5 for q in a], [q.lerp(z, 0.30) + (q - P(0, q.y, 196)).normalized() * 1.0 for q, z in zip(a, b)]]
    out.append(finish(grid(trim, lambda i, j: GL if j in (4, 5) else G, "gold", 0.03).facing(P(0, 4, 196)), 1.0, 0.16, 0.5, 14, GD, GD, WARM).bind(w))
    trim = [[q.lerp(z, 0.44) + (q - P(0, q.y, 196)).normalized() * 0.5 for q, z in zip(a, b)], [q.lerp(z, 0.52) + (q - P(0, q.y, 196)).normalized() * 0.5 for q, z in zip(a, b)]]
    out.append(grid(trim, G, "gold", 0.03).facing(P(0, 4, 196)).bind(w))
    # neck and cloth folded into the collar
    nk = loft([oval(164, 12, 9, 12, 10), oval(171, 13, 11, 13, 10, y=0.5), oval(178, 11.5, 13.0, 12, 10), oval(183, 9.5, 11.5, 11, 10)], CLOTHD, "cloth", cap=(False, True), jit=0.05)
    out.append(nk.bind(blend(lambda q: {"Chest": 1.0}, lambda q: {"Neck": 0.5, "Head": 0.5}, lambda q: (q.z - 168) / 14)))
    return out


# ------------------------------------------------------------------ torso
def torso(r):
    out = []
    gold = lambda w, s=0.35, t=0.4: (w, G, s, t, "gold")
    c = {"Tc", "Ct", "Cb", "Bc"}
    p = pts(Tc=(0, -14.5, 165.5), Ct=(0, -19.5, 159.5), Cb=(0, -18.6, 144), Bc=(0, -16.0, 131),
            Ns=(10, -13.2, 170), Sf=(20.5, -11, 167.5), Ap=(24, -10.5, 154), Pk=(13.6, -22.0, 154.5), Cs=(6.8, -20.6, 152), Sl=(20.5, -10.8, 142.5), Lo=(8.5, -16.0, 133.5), Sb=(16, -8.8, 136.5))
    f = [("Tc Ns Pk Ct", NL), ("Ns Sf Ap Pk", N), ("Ct Pk Cs", NL), ("Pk Ap Sl", N), ("Cs Pk Lo Cb", N), ("Pk Sl Sb Lo", ND), ("Cb Lo Bc", N)]
    rims = {"Tc Ns": gold(1.7), "Ns Sf": gold(1.5), "Ct Cs": gold(1.9, 0.4, 0.5), "Cs Cb": gold(1.9, 0.4, 0.5), "Bc Lo": gold(1.7), "Lo Sb": gold(1.7), "Sf Ap": (1.3, RIM, 0.3, 0.4), "Ap Sl": (1.3, RIM, 0.3, 0.4), "Sl Sb": (1.1, RIM, 0.3, 0.4)}
    front = rimmed(mirrored_points(p, c), mirrored_faces(f, c), mirrored_rims(rims, c), P(0, 0, 150))
    w = r.along(["Spine", "Chest"], 6)
    out.append(finish(front, 1.2, 0.22, 0.5, 14).bind(lambda q: w(q) if q.z < 142 else {"Chest": 1.0}))
    # back plate
    c = {"Tb", "Mb", "Bb"}
    p = pts(Tb=(0, 13.2, 168), Mb=(0, 16.0, 152), Bb=(0, 12.2, 131), Nb=(10, 12.5, 170), Sf=(20.5, 10.5, 167.5), Ap=(24, 10, 154), Sh=(13, 18.0, 157), Sl=(20.5, 9.5, 142.5), Lo=(8.5, 12.2, 133), Sb=(16, 7.8, 137))
    f = [("Tb Nb Sh Mb", N), ("Nb Sf Ap Sh", NL), ("Sh Ap Sl", N), ("Mb Sh Lo Bb", ND), ("Sh Sl Sb Lo", N)]
    rims = {"Tb Nb": gold(1.5), "Nb Sf": gold(1.4), "Bb Lo": gold(1.6), "Lo Sb": gold(1.6), "Sf Ap": (1.3, RIM, 0.3, 0.4), "Ap Sl": (1.3, RIM, 0.3, 0.4)}
    back = rimmed(mirrored_points(p, c), mirrored_faces(f, c), mirrored_rims(rims, c), P(0, 0, 150))
    out.append(finish(back, 1.2, 0.22, 0.5, 14).bind(lambda q: w(q) if q.z < 142 else {"Chest": 1.0}))
    # body underneath: suit, sides, shoulders
    body = loft([oval(108, 15.5, 11.5, 11.5), oval(116, 14.5, 10.8, 10.8), oval(126, 13.8, 10.6, 10.4), oval(136, 16.6, 12.5, 11), oval(150, 21.8, 13.5, 13.5), oval(162, 21.5, 11.8, 12.4), oval(169, 15, 10, 11.4)], SUIT, "leather", jit=0.1)
    out.append(body.bevel(0.25, 1, angle=26, edge_light=0.1, edge_to="#7a7790", convex=True, recalc=False).bind(r.along(["Hips", "Spine", "Chest"], [5, 6])))
    # belly: three lames, each a V that slides under the one above
    for i, (z, rx, fr) in enumerate(((130.5, 15.4, 14.2), (124.5, 14.7, 13.3), (118.5, 15.2, 13.2))):
        n = 12
        top = oval(z + 5.2, rx - 0.5, fr - 0.4, 11.4, n, 3.0)
        ridge_ = oval(z + 1.4, rx + 0.5, fr + 0.8, 11.8, n, 5.2)
        low = oval(z - 0.4, rx + 0.4, fr + 0.7, 11.8, n, 5.6)
        inn = oval(z + 0.2, rx - 0.8, fr - 0.6, 10.8, n, 5.2)
        m = loft([inn, low, ridge_, top], N, "metal", cap=(False, False), jit=0.02)
        for k in range(n):
            m.col[k] = GD
            m.mat[k] = m.mat[n + k] = "gold"
            m.col[n + k] = G
            m.col[2 * n + k] = NL if k in (0, n - 1) else N if k in (1, 2, n - 2, n - 3) else ND
        b = ("Chest", "Spine", "Hips")[i]
        out.append(edges(m, 0.18, 0.5, 14).bind(lambda q, i=i: ({"Spine": 0.55, "Chest": 0.45}, {"Spine": 1.0}, {"Spine": 0.5, "Hips": 0.5})[i]))
    # gorget: high collar, open in front, gold lip
    n = 12
    col_ = lambda z, rx, fy, by, dip: oval(z, rx, fy, by, n, dip)
    m = loft([col_(165, 15.5, 13.5, 13.5, -1.0), col_(171, 16.8, 15.4, 15, 1.5), col_(177.5, 19.4, 18.0, 17.0, 3.6), col_(179, 19.5, 18.2, 17.0, 3.6), col_(178, 18.0, 16.6, 15.6, 3.4), col_(168, 14.6, 12.5, 12.6, 0.0)], N, "metal", cap=(False, False), jit=0.02)
    for k in range(n):
        m.col[k] = N if k % 2 else NL
        m.col[n + k] = NL if k % 2 else N
        for b in (2, 3):
            m.col[b * n + k], m.mat[b * n + k] = (G if b == 2 else GL), "gold"
        m.col[4 * n + k] = NX
    out.append(edges(m, 0.2, 0.5, 14).bind(blend(lambda q: {"Chest": 1.0}, lambda q: {"Chest": 0.75, "Neck": 0.25}, lambda q: (q.z - 168) / 8)))
    # the cage of the core: dark cavity, moon crystal, four gold claws
    o = P(0, -14.4, 151.8)
    di = lambda k, y: [P(0, y, 151.8 + 7.7 * k), P(6.4 * k, y, 152), P(0, y, 151.8 - 7.8 * k), P(-6.4 * k, y, 152)]
    hole = loft([di(1.0, -18.4), di(0.86, -14.0)], VOID, "metal", cap=(False, True), jit=0)
    hole.f = [tuple(reversed(f_)) for f_ in hole.f]
    out.append(hole.bind("Chest"))
    core = ico(4.1, 1, ICE, "glow").scale(1, 0.8, 1.12).rot(z=12)
    rnd = random.Random(4)
    core.paint(lambda c_, n_: rnd.choice((ICE, HOT, "#9ed4ff", VIOLET)))
    core.move(0, -16.6, 151.9)
    out.append(core.bind("Core"))
    for a in (45, 135, 225, 315):
        d = V((math.sin(rad(a)) * 0.92, 0, math.cos(rad(a)) * 1.06))
        path = [o + d * 6.6 + V((0, -4.0, 0)), o + d * 5.2 + V((0, -7.4, 0)), o + d * 2.6 + V((0, -7.4, 0)), o + d * 1.0 + V((0, -6.3, 0))]
        out.append(golden(tube(path, [(0.95, 0.8), (0.9, 0.75), (0.6, 0.5), (0.12, 0.12)], 5, G, "gold", up=(0, -1, 0), jit=0.03), 0.1).bind("Chest"))
    # glowing seams running from the core over the chest
    surf = merge([front])
    for s in (1, -1):
        for line in (((7.6, 153.4), (10.4, 155.4), (13.6, 159.6), (15.6, 160.4)), ((6.4, 148.6), (9.4, 146.2), (12.0, 141.8)), ((10.4, 155.4), (14.4, 154.6), (17.4, 151.6))):
            out.append(stroke(surf, [(x * -s, z - 152) for x, z in line], 0.55, P(0, -40, 152), V((0, 1, 0)), lift=0.12, col=ICE, step=1.2, thick=0.25).bind("Chest"))
    return out


def belt(r):
    out = []
    n = 12
    m = loft([oval(108.8, 16.6, 13.0, 13.0, n, 1.8), oval(109.4, 17.6, 14.0, 13.8, n, 1.8), oval(115.4, 17.0, 13.6, 13.4, n, 1.8), oval(116, 16.0, 12.6, 12.6, n, 1.8)], STRAP, "leather", cap=(False, False), cols=[STRAPD, STRAP, STRAPD], jit=0.05)
    out.append(edges(m, 0.2, 0.25, 16).bind("Hips"))
    for z in (109.2, 115.4):
        t = loft([oval(z - 0.8, 17.7, 14.1, 13.9, n, 1.8), oval(z - 0.5, 18.3, 14.7, 14.5, n, 1.8), oval(z + 0.5, 18.2, 14.6, 14.4, n, 1.8), oval(z + 0.8, 17.4, 13.8, 13.6, n, 1.8)], G, "gold", cap=(False, False), jit=0.03)
        out.append(golden(t, 0.12).bind("Hips"))
    # moon phases along the belt, waxing towards the buckle
    for s in (1, -1):
        for t_, ph in ((38, 0.72), (66, 0.5), (94, 0.26)):
            a = rad(t_)
            q = P(s * 17.4 * math.sin(a), -14.0 * math.cos(a) if a < math.pi / 2 else -13.8 * math.cos(a), 112.3 - 1.8 * max(math.cos(a), 0) ** 1.5)
            d = moon_disc(2.9, ph, 0.24, 0.7)
            if s > 0:
                d.scale(-1, 1, 1)
            d.rot(z=math.degrees(math.atan2(math.sin(a) * s / 17.4, math.cos(a) / 14))).move(q + V((math.sin(a) * s, -math.cos(a), 0)) * 0.7)
            out.append(d.bind("Hips"))
    # buckle: a crescent holding the full moon
    out.append(sickle(7.6, 3.0, 132, 1.1, 14, 0.5).bevel(0.12, 1, angle=14, edge_light=0.5, edge_to=WARM, convex=True, recalc=False).move(0, -16.6, 111.4).bind("Hips"))
    ball = ico(3.5, 1, MOONL, "stone").scale(1, 0.55, 1).rot(y=14).move(0, -16.4, 113.4)
    rnd = random.Random(2)
    ball.paint(lambda c_, n_: rnd.choice((MOON, MOONL, MOOND)))
    out.append(ball.bevel(0.12, 1, angle=10, edge_light=0.3, edge_to="#ffffff", convex=True, recalc=False).bind("Hips"))
    return out


# ------------------------------------------------------------------ cloth
def cloth_sheet(cols, rows, tear, paint, w, back, seed, thick=0.55, away=(0, 0, 80), edge=0.16):
    """Hanging panel. cols(u, v) -> point; rows: list of v; tear: per column how far the hem hangs."""
    n = len(tear)
    rows_ = []
    for v_ in rows:
        rows_.append([cols(i / (n - 1), v_ * tear[i]) for i in range(n)])
    m = grid(rows_, paint, "cloth", 0.03).facing(P(*away))
    return finish(m, thick, 0.18, edge, 14, back, back, "#b9a6e6", golden=False).bind(w)


def tabard(r):
    """Front panel with a gold border and the phases of the moon, one below the other."""
    out = []
    w = r.along([f"Tabard{i}" for i in (1, 2, 3, 4)], 5)
    line = [r.head["Tabard1"]] + [r.tail[f"Tabard{i}"] for i in (1, 2, 3, 4)]

    def mid(v_):
        z = 112 + (18 - 112) * v_
        for a, b in zip(line, line[1:]):
            if z >= b.z:
                return a.lerp(b, (a.z - z) / (a.z - b.z)).y
        return line[-1].y

    half = lambda v_: 8.4 + 2.6 * v_
    vs = [0, 0.14, 0.30, 0.46, 0.62, 0.78, 0.9]
    pt = lambda x, v_: P(x * half(v_), mid(v_) - 0.9 + 1.6 * abs(x) ** 1.5, 112 - 94 * v_)
    xs = (-1, -0.72, 0, 0.72, 1)
    rows = [[pt(x, v_) for x in xs] for v_ in vs]
    rows.append([pt(-1, 0.97), pt(-0.72, 1.0), pt(0, 0.90) + V((0, 0, -0.4)), pt(0.72, 1.0), pt(1, 0.97)])
    rows[-2] = [pt(-1, 0.88), pt(-0.72, 0.9), pt(0, 0.84), pt(0.72, 0.9), pt(1, 0.88)]

    def paint(i, j):
        if j in (0, 3):
            return (G if (i + j) % 2 else GL, "gold")
        if i == len(vs) - 1:
            return (G, "gold")
        return CLOTHL if (i + j) % 2 else CLOTH
    out.append(finish(grid(rows, paint, "cloth", 0.03).facing(P(0, 20, 60)), 0.6, 0.16, 0.22, 14, CLOTHD, CLOTHD, "#d9c4ff", golden=False).bind(w))
    for v_, ph, rr in ((0.19, 0.0, 3.6), (0.33, 0.24, 3.9), (0.47, 0.5, 4.2), (0.61, 0.76, 4.5), (0.755, 1.0, 5.0)):
        q = pt(0, v_)
        d = moon_disc(rr, ph if ph else 0.0, 0.2, 0.7).move(q + V((0, -0.8, 0)))
        out.append(d.bind(w))
    return out


def skirts(r):
    """Split cloth over the thighs, torn hems, violet inside."""
    out = []
    for n, y0, y1, xa, xb, xc, xd, seed in (("Back", 11.8, 13.5, 0.5, 19.0, 1.0, 27, 5),):
        rnd = random.Random(seed)
        bones = [f"LeftSkirt{n}{i}" for i in (1, 2, 3)]
        w = r.along(bones, 5)

        def cols(u, v_):
            t = v_
            x = (xa + (xb - xa) * u) * (1 - t) + (xc + (xd - xc) * u) * t
            bulge = math.cos(u * math.pi / 2) ** 0.6 if u < 1 else 0
            y = (y0 + (y1 - y0) * t) * (0.30 + 0.70 * bulge)
            fold = (0.9 if round(u * 6) % 2 else -0.6) * t * (1 if y0 > 0 else -1)
            return P(x, y + fold, 113 - 80 * t)
        tear = [0.92, 1.02, 0.86, 1.06, 0.9, 1.04, 0.84]
        out.append(cloth_sheet(cols, (0, 0.2, 0.42, 0.66, 0.86, 1.0), tear, lambda i, j: (CAPEL if (i + j) % 2 else CAPE) if i < 4 else CAPED, w, CAPED, seed, away=(8, 0, 70)))
    return out


CAPE_ROWS = (0, 0.10, 0.22, 0.36, 0.50, 0.64, 0.78, 0.90, 1.0)


def cape_point(u, v_):
    """u -1..1 from his right to his left, v 0..1 from the shoulders to the hem."""
    z = 169 - 157 * v_
    line = {k: cape_line(k) for k in (-1, 0, 1)}

    def along_(k):
        l = line[k]
        for a, b in zip(l, l[1:]):
            if z >= b.z:
                return a.lerp(b, (a.z - z) / (a.z - b.z))
        return l[-1]
    a, b = along_(0), along_(1 if u > 0 else -1)
    q = a.lerp(b, min(abs(u) / 0.70, 1.45))
    fold = (0.0, 1.0)[round((u + 1) * 6) % 2]
    return P(q.x, q.y + (fold - 0.5) * (0.6 + 3.4 * v_) - 2.6 * abs(u) ** 3 * (1 - v_), z)


def cape_weights(r):
    chains = {k: r.along([f"Cape{c}{i}" for i in (1, 2, 3, 4)], 6) for c, k in CAPE_X.items()}

    def w(q):
        t = min(max((166 - q.z) / 150, 0), 1)
        k = q.x / (15 + 21 * t)
        s = 1 if k > 0 else -1
        k = min(abs(k), 1)
        out = {}
        for ch, x in ((chains[0], 1 - k), (chains[s], k)):
            for b, y in ch(q).items():
                out[b] = out.get(b, 0) + x * y
        top = min(max((q.z - 158) / 10, 0), 1)
        out = {b: y * (1 - top) for b, y in out.items()}
        out["Chest"] = top
        best = sorted(out.items(), key=lambda x: -x[1])[:4]
        return {b: y for b, y in best if y > 0.004}
    return w


def cape(r):
    out = []
    w = cape_weights(r)
    rnd = random.Random(11)
    n = 13
    us = [2 * i / (n - 1) - 1 for i in range(n)]
    us = [us[0], us[0] * 0.945, *us[1:-1], us[-1] * 0.945, us[-1]]
    tear = [0.80, 0.86, 0.98, 0.86, 1.02, 0.90, 1.04, 0.93, 1.05, 0.88, 1.0, 0.84, 0.99, 0.85, 0.78]
    n = len(us)
    rows = [[cape_point(u, v_ * (1 + (tear[i] - 1) * v_ ** 3)) for i, u in enumerate(us)] for v_ in CAPE_ROWS]

    def paint(i, j):
        if i == 0:
            return (G if j % 2 else GL, "gold")
        if j in (0, n - 2) and i < 8:
            return (GD if i % 2 else G, "gold")
        base = (CAPE, CAPEL)[(i + j) % 2] if i < 6 else (CAPED, CAPE)[(i + j) % 2]
        return base
    m = grid(rows, paint, "cloth", 0.035).facing(P(0, -30, 90))
    surf = m.copy()
    out.append(finish(m, 0.6, 0.2, 0.16, 14, LININGD, LINING, "#a99be0", golden=False).bind(w))
    # emblem on the back: a crescent and the pieces that broke off it
    B = V((0, -1, 0))
    o = P(0, 80, 92)
    R0, w0 = 17, 7.2
    a_ = rad(118)
    off = (R0 ** 2 - (R0 - w0) ** 2) / (2 * (R0 - w0) - 2 * R0 * math.cos(a_))
    ri = R0 - w0 + off
    b_ = math.atan2(R0 * math.sin(a_), off + R0 * math.cos(a_))
    tilt = rad(-35)
    spin = lambda x, y: (x * math.cos(tilt) - y * math.sin(tilt), x * math.sin(tilt) + y * math.cos(tilt))
    k = 10
    arc = [(R0 * math.sin(a_ * (2 * i / k - 1)), -R0 * math.cos(a_ * (2 * i / k - 1))) for i in range(k + 1)]
    inn = [(ri * math.sin(b_ * (2 * i / k - 1)), off - ri * math.cos(b_ * (2 * i / k - 1))) for i in range(k + 1)]
    tree = surf.bvh()
    for i in range(k):
        q = [arc[i], arc[i + 1], inn[i + 1], inn[i]]
        cx, cy = sum(x for x, _ in q) / 4, sum(y for _, y in q) / 4
        q = [spin(cx + (x - cx) * 0.9, cy + (y - cy) * 0.94) for x, y in q]
        if i in (0, k - 1):
            q = q[1:] if i == 0 else [q[0], q[1], q[3]]
        out.append(decal(tree, q, o, B, lift=0.45, col=(RIML, RIM)[i % 2], mat="cloth", thick=0.1).bind(w))
    for x, y, s_ in ((1, 9, 3.4), (8, 13, 2.4), (-6, 14, 2.6), (3, 17.5, 1.8), (12, 7, 1.7)):
        q = [spin(x + s_ * math.sin(TAU * (i + x) / 5) * (0.8 + 0.3 * ((i * 7 + int(y)) % 3) / 2), y + s_ * math.cos(TAU * (i + x) / 5)) for i in range(5)]
        out.append(decal(tree, q, o, B, lift=0.45, col=RIML, mat="cloth", thick=0.1).bind(w))
    # clasps: moons that pin the cape to the armour
    for s in (1, -1):
        out.append(moon_disc(4.3, 1.0, 0.22, 1.0).rot(z=180).rot(z=12 * s).move(s * 14.5, 16.2, 166.5).bind("Chest"))
    return out


# ------------------------------------------------------------------ plates on hips, shoulders, arms, legs
def lame(o, axis, up, rows, arc, n=6, col=(N, NL), rim=1.5, sides=0.0, tip=0.0, sag=0.0, t=1.1, rim_mat="gold", rim_col=G, ridge=0.0, power=0.8):
    """Curved plate that wraps around an axis. rows: [(along, radius)] from the body outwards;
    arc: (degrees from, to) around the axis, 0 = `up`; tip: how far the middle of the outer edge
    reaches beyond its corners; ridge lifts the middle."""
    a = V(axis).normalized()
    u = V(up)
    u = (u - a * u.dot(a)).normalized()
    s = a.cross(u)
    p, faces, rims = {}, [], {}
    for i, (al, rad_) in enumerate(rows):
        k = i / (len(rows) - 1)
        for j in range(n + 1):
            v_ = 2 * j / n - 1
            th = rad(arc[0] + (arc[1] - arc[0]) * j / n)
            r_ = rad_ + ridge * (1 - abs(v_)) ** 1.5 * k
            al_ = al + tip * k * (1 - abs(v_)) ** power - sag * abs(v_) ** 2
            p[f"{i}_{j}"] = V(o) + a * al_ + (u * math.cos(th) + s * math.sin(th)) * r_
    last = len(rows) - 1
    for i in range(last):
        for j in range(n):
            faces.append((f"{i}_{j} {i}_{j+1} {i+1}_{j+1} {i+1}_{j}", col[(i + (j >= n / 2)) % 2]))
    for j in range(n):
        rims[f"{last}_{j} {last}_{j+1}"] = (rim, rim_col, 0.3, 0.4, rim_mat)
    if sides:
        for i in range(last):
            rims[f"{i}_0 {i+1}_0"] = rims[f"{i}_{n} {i+1}_{n}"] = (sides, rim_col, 0.3, 0.4, rim_mat)
    return finish(rimmed(p, faces, rims, V(o) + a * (rows[0][0] + rows[-1][0]) / 2), t, 0.2, 0.5, 13)


def hip(th, z, lift=0.0):
    """Point on the bell that the hip plates form around both thighs. th: degrees from the front."""
    t = min(max((110 - z) / 28, 0), 1.4)
    rx, ry = 17.6 + 11.6 * t ** 0.8 + lift, 14.2 + 4.0 * t ** 0.7 + lift
    a = rad(th)
    return P(rx * math.sin(a), -ry * math.cos(a), z)


def tassets(r):
    """Two pointed plates per hip, each with a short plate over its upper end."""
    out = []
    for i, (t0, t1, z1, tip, lift) in enumerate(((21, 66, 80, 11.0, 0.6), (56, 124, 77, 12.0, 2.2))):
        for j, (za, zb, tip_, up, w_) in enumerate(((104, z1, tip, 0, 1.7), (110.5, 98.0, 6.0, 1.5, 1.5))):
            n = 4
            p, f, rims = {}, [], {}
            zs = (za, (za + zb) / 2, zb)
            for a, z in enumerate(zs):
                for b in range(n + 1):
                    v_ = 2 * b / n - 1
                    grow = (0.78, 0.92, 1.0)[a] if j == 0 else (0.92, 0.97, 1.02)[a]
                    th = (t0 + t1) / 2 + (t1 - t0) / 2 * v_ * grow
                    z_ = z - tip_ * (a / 2) * (1 - abs(v_)) ** 0.95
                    p[f"{a}_{b}"] = hip(th, z_, lift + up + (1.5 * (1 - abs(v_)) * a / 2))
            for a in range(2):
                for b in range(n):
                    f.append((f"{a}_{b} {a}_{b+1} {a+1}_{b+1} {a+1}_{b}", (NL if b in (1, 2) else N) if a == 0 else (N if b in (0, 1) else ND)))
                for b in (0, n):
                    rims[f"{a}_{b} {a+1}_{b}"] = (w_ * 0.75, G, 0.3, 0.4, "gold")
            for b in range(n):
                rims[f"2_{b} 2_{b+1}"] = (w_, G, 0.3, 0.4, "gold")
            out.append(finish(rimmed(p, f, rims, P(4, 0, 92)), 1.0, 0.18, 0.5, 13).bind(f"LeftTasset{i+1}"))
        # a moon in the middle of each long plate
        th = (t0 + t1) / 2
        q, q2 = hip(th, z1 + 4.5, lift + 1.3), hip(th, z1 - 4, lift + 1.8)
        d = moon_disc(2.6, (0.5, 1.0)[i], 0.26, 0.7).rot(x=-math.degrees(math.atan2((q2 - q).xy.length, 8.5))).rot(z=math.degrees(math.atan2(math.sin(rad(th)) / 24, math.cos(rad(th)) / 17))).move(q + V((math.sin(rad(th)), -math.cos(rad(th)), 0)) * 0.4)
        out.append(d.bind(f"LeftTasset{i+1}"))
    return out


LOW_AXIS = V((math.cos(rad(38)), 0, -math.sin(rad(38))))
UP_AXIS = V((math.cos(rad(14)), 0, -math.sin(rad(14))))


def crater(tree, o, d, centre, r_, seed=0, bone=None):
    """Pit with a pale rim, laid onto stone."""
    rnd = random.Random(seed)
    n = 7
    ph = rnd.uniform(0, 1)
    ringp = lambda k: [(centre[0] + r_ * k * (0.88 + 0.2 * ((i * 5 + seed) % 3) / 2) * math.cos(TAU * (i + ph) / n), centre[1] + r_ * k * (0.88 + 0.2 * ((i * 5 + seed) % 3) / 2) * math.sin(TAU * (i + ph) / n)) for i in range(n)]
    a = decal(tree, ringp(1.0), o, d, lift=0.22, col=MOONL, mat="stone", thick=0.1)
    b = decal(tree, ringp(0.76), o, d, lift=0.36, col=CRATER, mat="stone", thick=0.1)
    c = decal(tree, [(x + r_ * 0.12, y - r_ * 0.12) for x, y in ringp(0.46)], o, d, lift=0.46, col=MOOND, mat="stone", thick=0.1)
    return merge([a, b, c])


def moon_paint(seed):
    rnd = random.Random(seed)
    return lambda c, n: rnd.choice((MOON, MOON, MOONL, MOOND))


def swell(ms, k=1.2):
    """Shoulders larger than life."""
    c = P(24, 1, 168)
    return [m.map(lambda v: c + V((3.0, 0, 1.0)) + (v - c) * k) for m in ms]


def pauldron_moon():
    """His left shoulder carries a piece of the moon in a claw setting."""
    out = []
    c = P(34, 1, 176.5)
    ball = ico(13.0, 2, MOON, "stone").rot(x=20, y=33, z=10).noise(0.5, 3)
    ball.cut(V((0, 0, -4.6)), V((-0.42, 0, -1)), MOOND)
    ball.scale(1.04, 1.06, 0.94).move(c)
    ball.paint(moon_paint(5))
    tree = ball.bvh()
    out.append(ball.bevel(0.22, 1, angle=8, edge_light=0.3, edge_to="#ffffff", convex=True, recalc=False).bind("LeftPauldron"))
    for d, at, r_, s_ in ((V((-0.35, 1, -0.45)), (0.5, 1.0), 4.0, 1), (V((-0.35, 1, -0.45)), (6.6, -2.4), 2.3, 2), (V((-1, 0.35, -0.5)), (1.0, 0.8), 3.2, 3), (V((-0.4, -0.2, -1)), (1.0, -2.0), 3.0, 4), (V((-0.5, -1, -0.35)), (0.5, 1.0), 3.8, 5)):
        d = d.normalized()
        out.append(crater(tree, c - d * 40, d, at, r_, s_).bind("LeftPauldron"))
    # glowing crack over the stone
    d = V((-0.45, 1, -0.42)).normalized()
    out.append(stroke(tree, [(-8.5, 3.5), (-5.5, 5.6), (-3.8, 4.4), (-1.4, 7.4), (2.4, 6.6), (4.4, 9.0)], 0.7, c - d * 40, d, lift=0.3, col=ICE, step=1.6, thick=0.4).bind("LeftPauldron"))
    # setting: gold ring below, four claws that grip the stone
    e1 = V((1, 0, -0.42)).normalized()
    e2 = V((0, 1, 0))
    nn = e1.cross(e2).normalized()
    nn = nn if nn.z > 0 else -nn
    k = 12
    ring_ = lambda rr, h: [c + V((0, 0, -4.0)) + e1 * (rr * math.cos(TAU * (i + 0.5) / k)) + e2 * (rr * 1.02 * math.sin(TAU * (i + 0.5) / k)) + nn * h for i in range(k)]
    out.append(golden(loft([ring_(11.2, -1.6), ring_(14.0, -1.4), ring_(14.6, 0.4), ring_(13.2, 1.7), ring_(11.4, 1.5)], G, "gold", cap=(False, False), cols=[GD, G, GL, G], jit=0.03), 0.16).bind("LeftPauldron"))
    for a in (-62, -8, 48, 118, 196, 258):
        dd = e1 * math.cos(rad(a)) + e2 * math.sin(rad(a))
        cc = c + V((0, 0, -4.0))
        path = [cc + dd * 13.6 + nn * 0.6, cc + dd * 14.4 + nn * 4.6, cc + dd * 12.6 + nn * 9.0, cc + dd * 9.2 + nn * 12.4]
        out.append(golden(tube(path, [(1.7, 1.1), (1.5, 1.0), (1.0, 0.8), (0.15, 0.15)], 5, G, "gold", up=nn, jit=0.03), 0.12).bind("LeftPauldron"))
    # plates below
    o = P(24, 1, 168)
    out.append(lame(o, LOW_AXIS, (0.62, 0, 0.78), [(5, 13.6), (13, 14.4), (20, 14.4)], (-104, 104), 8, (NL, N), 1.7, 1.2, 3.4, 2.4).bind("LeftPauldronLow"))
    out.append(lame(o + LOW_AXIS * 1.0, V((math.cos(rad(46)), 0, -math.sin(rad(46)))), (0.72, 0, 0.70), [(14, 11.2), (21, 11.8), (27.5, 11.4)], (-96, 96), 8, (N, ND), 1.4, 0, 3.0, 2.0, rim_mat="metal", rim_col=RIM).bind(lambda q: {"LeftPauldronLow": 0.45, "LeftArm": 0.55}))
    return swell(out)


def pauldron_blades():
    """His right shoulder: three swept plates and a standing crescent (built on +X, mirrored)."""
    out = []
    o = P(22, 1, 170)
    out.append(lame(o, V((math.cos(rad(4)), 0, math.sin(rad(8)))), (0, 0, 1), [(-3, 12.0), (8, 14.0), (18, 12.6)], (-100, 100), 8, (NL, N), 2.0, 1.4, 8.5, 1.0, 1.2, ridge=3.4, power=1.0).bind("LeftPauldron"))
    out.append(lame(o, V((math.cos(rad(22)), 0, -math.sin(rad(22)))), (0.35, 0, 0.94), [(4, 12.4), (14, 13.8), (23, 12.6)], (-104, 104), 8, (N, NL), 1.8, 1.2, 7.0, 1.6, 1.1, ridge=2.4, power=1.0).bind("LeftPauldronLow"))
    out.append(lame(o + V((1, 0, -1)), V((math.cos(rad(44)), 0, -math.sin(rad(44)))), (0.7, 0, 0.72), [(12, 11.4), (21, 12.2), (28, 11.4)], (-98, 98), 8, (N, ND), 1.4, 0, 4.6, 2.0, rim_mat="metal", rim_col=RIM).bind(lambda q: {"LeftPauldronLow": 0.45, "LeftArm": 0.55}))
    # standing crescent on the collar side
    s = sickle(12.5, 4.4, 122, 1.2, 12, 0.5)
    s.rot(z=90).rot(y=-10).move(24.5, 1, 197)
    out.append(s.bevel(0.14, 1, angle=14, edge_light=0.5, edge_to=WARM, convex=True, recalc=False).bind("LeftPauldron"))
    b = ico(3.0, 1, ICE, "gem").move(24.2, 1, 191.0)
    out.append(b.bind("LeftPauldron"))
    return swell(out)


def arm(r):
    out = []
    w = r.along(["LeftShoulder", "LeftArm", "LeftForeArm"], [6, 4])

    def ring_(a, h, y, n=10, dh=0.0, slant=0.0):
        return [AP(a + slant * math.cos(t), y * math.sin(t), dh + h * math.cos(t)) for t in [TAU * (i + 0.5) / n for i in range(n)]]
    sl = loft([ring_(-9, 6, 7), ring_(-3, 9.6, 10.6), ring_(5, 10.2, 11.0), ring_(14, 9.0, 10.0), ring_(25, 7.6, 8.8), ring_(29, 6.8, 8.0), ring_(33.5, 7.4, 7.8), ring_(40, 7.4, 8.0), ring_(48, 6.2, 6.8)], SUIT, "leather", jit=0.1, cols=[SUIT, SUIT, SUITL, SUIT, VOID, SUIT, SUIT, SUIT])
    out.append(sl.bevel(0.25, 1, angle=26, edge_light=0.1, edge_to="#7a7790", convex=True, recalc=False).bind(w))
    # upper arm: two bands
    for a, r0, r1 in ((17.5, 9.6, 10.2), (22.5, 9.0, 9.6)):
        m = loft([ring_(a, r0, r0 + 0.7, 10), ring_(a + 0.2, r1, r1 + 0.8, 10), ring_(a + 3.6, r1 - 0.5, r1 + 0.3, 10), ring_(a + 3.8, r0 - 0.9, r0 - 0.2, 10)], N, "metal", cap=(False, False), cols=[RIM, N, NX], jit=0.05)
        out.append(solid(m, 0.18, 0.45, 20).bind("LeftArm"))
    # vambrace: tube with a flared cuff
    tb = loft([ring_(37.5, 8.8, 8.8, 10, 0.2, -4.0), ring_(36.0, 10.6, 10.4, 10, 0.4, -4.4), ring_(38.6, 10.8, 10.6, 10, 0.4, -4.0), ring_(39.6, 9.6, 9.4, 10, 0.2, -3.6), ring_(49, 7.8, 8.0, 10), ring_(60, 6.6, 7.2, 10)], N, "metal", cols=[NX, G, GD, N, ND], jit=0.04)
    tb.paint(mat="gold", where=lambda c, n: False)
    for i in range(10, 30):
        tb.mat[i] = "gold"
    out.append(solid(tb, 0.18, 0.45, 20).bind("LeftForeArm"))
    # outer shield with a glowing rune line
    sp = dict(P=AP(36.5, 0, 11.4), Q=AP(41, -9.6, 7.4), M=AP(51, -8.6, 3.4), Z=AP(60.5, -7.6, 2.6), K0=AP(44, -4.6, 11.0), K1=AP(52, -3.4, 9.4), K2=AP(61, -2.6, 7.6), C0=AP(43, 0, 12.2), C1=AP(52, 0, 10.4), C2=AP(63.5, 0, 7.8))
    ctr = ("P", "C0", "C1", "C2")
    q_ = lambda k: k if k in ctr else k + "'"
    sp.update({f"{k}'": V((v.x, -v.y, v.z)) for k, v in list(sp.items()) if k not in ctr})
    base = [("P Q K0 C0", NL), ("C0 K0 K1 C1", NL), ("C1 K1 K2 C2", N), ("Q M K1 K0", ND), ("K1 M Z K2", ND)]
    rims = {"P Q": (1.7, G, 0.3, 0.4, "gold"), "Q M": (1.3, G, 0.3, 0.4, "gold"), "M Z": (1.3, G, 0.3, 0.4, "gold"), "Z K2": (1.2, GL, 0.3, 0.4, "gold"), "K2 C2": (1.2, GL, 0.3, 0.4, "gold")}
    f = base + [(" ".join(q_(k) for k in a.split()), c) for a, c in base]
    rm = {**rims, **{" ".join(q_(k) for k in e.split()): v for e, v in rims.items()}}
    shield = rimmed(sp, f, rm, AP(50, 0, -5))
    surf = shield.copy()
    out.append(finish(shield, 1.4, 0.18, 0.5, 14).bind("LeftForeArm"))
    o = AP(50, 0, 60)
    out.append(stroke(surf, [(0, 5.0), (0, 1.6), (-1.6, -0.4), (0, -2.6), (1.4, -4.6), (0, -8.4)], 0.62, o, -EH, up=-EA, lift=0.14, col=ICE, step=1.2, thick=0.3).bind("LeftForeArm"))
    # elbow: crescent spike
    s = sickle(8.2, 3.4, 118, 0.95, 10, 0.5, (GL, G, GD))
    fr = Matrix((V((0, 1, 0)), EA.cross(V((0, 1, 0))), EA)).transposed()
    s.map(lambda v: AP(35.4, 0, 10.6) + EA * (-v.z * -1.0) * 0 + V((0, v.x, 0)) + EH * (v.z * 1.0 + 4.6) + EA * v.y)
    out.append(s.outward().bevel(0.12, 1, angle=14, edge_light=0.5, edge_to=WARM, convex=True, recalc=False).bind("LeftForeArm"))
    out += hand(r)
    return out


def hand(r):
    """Gauntlet with claws: leather inside, plates on top."""
    out = []

    def sec(a, y0, y1, h0, h1, c=0.70):
        ym, yr, hm, hr = (y0 + y1) / 2, (y1 - y0) / 2, (h0 + h1) / 2, (h1 - h0) / 2
        return [HP(a, ym + yr * u, hm + hr * v) for u, v in ((-c, -1), (c, -1), (1, -0.4), (1, 0.45), (c, 1), (-c, 1), (-1, 0.45), (-1, -0.4))]
    palm = loft([sec(-12, -23, 23, -17, 12), sec(12, -25, 25, -18, 15), sec(40, -31, 31, -19, 16), sec(56, -34, 33, -16, 14), sec(70, -33, 31, -11, 12)], SUIT, "leather", jit=0.05)
    out.append(palm.bevel(0.2, 1, angle=24, edge_light=0.14, edge_to="#8d8b9f", convex=True, recalc=False).bind("LeftHand"))
    # back of the hand
    p = dict(a=HP(-3, 0, 22), b=HP(46, 0, 27), c=HP(-3, -19, 19), d=HP(44, -26, 23), e=HP(2, -27, 3), f=HP(41, -39, 2), t=HP(62, 0, 23))
    p.update({f"{k}'": V((v.x, -v.y, v.z)) for k, v in list(p.items()) if k in "cdef"})
    f = [("a b d c", NL), ("c d f e", N), ("b t d", NL), ("a b d' c'", NL), ("c' d' f' e'", N), ("b t d'", NL)]
    g_ = (1.5, G, 0.2, 0.3, "gold")
    rims = {"t d": g_, "d f": g_, "t d'": g_, "d' f'": g_, "a c": (1.2, RIM, 0.2, 0.3), "a c'": (1.2, RIM, 0.2, 0.3)}
    out.append(finish(rimmed(p, f, rims, HP(24, 0, -15)), 0.9, 0.14, 0.5, 14).bind("LeftHand"))

    def seg(a, b, w0, w1, h0, h1, bone, claw=False):
        """One phalanx from a to b (hand space): plate above, leather below, or a claw."""
        a, b = V(a), V(b)
        d = (b - a).normalized()
        s = V((-d.y, d.x, 0)).normalized()
        n = d.cross(s)
        n = n if n.z > 0 else -n
        rs = []
        ks = ((-0.06, 0.78, 0), (0.0, 1.0, 0), (0.88, 0.98, 0), (1.05, 0.72, 0)) if not claw else ((-0.06, 0.8, 0), (0.0, 1.06, 0), (0.45, 0.82, 1.6), (1.06, 0.05, -3.2))
        for t, k, up in ks:
            c = a.lerp(b, t) + n * up
            u = min(max(t, 0), 1)
            ww, hh = (w0 + (w1 - w0) * u) * k, (h0 + (h1 - h0) * u) * k
            rs.append([HP(*(c + s * x * ww + n * y * hh)) for x, y in ((-0.7, -1), (0.7, -1), (1, 0.1), (0.55, 1.05), (-0.55, 1.05), (-1, 0.1))])
        m = loft(rs, SUIT, "leather", jit=0.05)
        plate_ = (GL if claw else NL), (G if claw else N)
        m.paint(lambda c, nn: plate_[0] if nn.dot(EH) > 0.75 else plate_[1], "gold" if claw else "metal", where=lambda c, nn: claw or nn.dot(EH) > 0.15)
        return (m.bevel(0.12, 1, angle=34, edge_light=0.35, edge_to=WARM, convex=True, recalc=False) if claw else m).bind(bone)

    for n in FINGERS:
        l = finger_line(n)
        hw = FINGERS[n][3]
        a, y = l[0].x, l[0].y
        out.append(seg((a - 22, y * 0.9, 4), (a - 1.5, y, 2), hw * 0.92, hw, 11.5, 10.5, "LeftHand"))
        for i in range(3):
            k0, k1 = 1 - 0.07 * i, 1 - 0.07 * (i + 1)
            out.append(seg(l[i], l[i + 1], hw * k0, hw * k1 * 0.97, 9.6 * k0, 9.0 * k1, f"LeftHand{n}{i+1}", i == 2))
    for i, (w0, w1, h0, h1) in enumerate(((13, 10.5, 12, 10), (10, 9, 9.5, 8.6), (9, 7.6, 8.6, 7))):
        out.append(seg(THUMB[i], THUMB[i + 1], w0, w1, h0, h1, f"LeftHandThumb{i+1}", i == 2))
    return out


def leg(r):
    out = []
    w = r.along(["Hips", "LeftUpLeg", "LeftLeg"], [5, 4])
    ov = lambda x, y, z, rx, ry, n=10: [P(x + rx * math.sin(t), y - ry * math.cos(t), z) for t in [TAU * (i + 0.5) / n for i in range(n)]]
    th = loft([ov(11, 0, 106, 9.6, 11.8), ov(12.3, 0, 95, 11.4, 12.8), ov(13.6, -0.6, 80, 10.8, 12.4), ov(14.8, -0.4, 67, 8.8, 10.2), ov(15.3, -0.2, 62, 8.0, 9.0), ov(15.5, 0, 58, 8.4, 8.8), ov(15.7, 1.0, 54, 8.2, 8.6), ov(16, 1.6, 46, 8.8, 9.6)], SUIT, "leather", jit=0.1, cols=[SUIT, SUIT, SUITL, SUIT, VOID, SUIT, SUIT])
    out.append(th.bevel(0.25, 1, angle=26, edge_light=0.1, edge_to="#7a7790", convex=True, recalc=False).bind(w))
    # cuisse: plate on the front and outside of the thigh, above it a second one
    z = V((0, 0, -1))
    out.append(lame(P(13.2, -0.5, 0), z, (0.22, -1, 0), [(-88, 13.4), (-78, 13.8), (-68, 12.0)], (-78, 96), 6, (N, NL), 1.4, 0.9, 3.4, 0, 0.9, ridge=1.0).bind("LeftUpLeg"))
    # knee: pointed cup and a crescent
    p = pts(T=(15.4, -13.8, 68.5), O=(24.4, -4.6, 59.0), B=(15.8, -13.0, 47.5), I=(6.6, -4.6, 59.0), C=(15.5, -18.2, 58.4))
    g_ = (2.0, G, 0.25, 0.3, "gold")
    kn = rimmed(p, [("T O C", N), ("O B C", ND), ("B I C", N), ("I T C", NL)], {"T O": g_, "O B": g_, "B I": g_, "I T": g_}, P(15.5, 4, 58))
    out.append(finish(kn, 1.7, 0.2, 0.5, 12).bind("LeftKnee"))
    fr = [p[a].lerp(p[b], 0.5 if a != b else 0).lerp(p["C"], 0.15) for a, b in (("T", "T"), ("T", "O"), ("O", "O"), ("O", "B"), ("B", "B"), ("B", "I"), ("I", "I"), ("I", "T"))]
    pad = [[q + V((0, 1.5, 0)) for q in fr]]
    for y, rx, rz in ((-5.0, 9.2, 8.8), (0.8, 9.0, 8.4), (4.8, 7.2, 6.6)):
        pad.append([P(15.4 + rx * math.sin(t), y, 58.2 + rz * math.cos(t)) for t in (TAU * i / 8 for i in range(8))])
    pad = loft(pad, SUIT, "leather", jit=0.1, cols=[SUITL, SUIT, SUIT])
    out.append(pad.outward().bevel(0.22, 1, angle=26, edge_light=0.1, edge_to="#7a7790", convex=True, recalc=False).bind("LeftKnee"))
    s = sickle(6.0, 2.5, 120, 0.8, 10, 0.5).rot(x=-16).move(15.5, -16.6, 67.2)
    out.append(s.bevel(0.1, 1, angle=14, edge_light=0.5, edge_to=WARM, convex=True, recalc=False).bind("LeftKnee"))
    # greave
    def gr(z, x, w_, f_, b_, c_=0.55):
        return [P(x + a, y, z) for a, y in ((-w_ * 0.22, -f_), (w_ * 0.22, -f_), (w_ * 0.86, -f_ * 0.35), (w_, b_ * 0.3), (w_ * c_, b_), (-w_ * c_, b_), (-w_, b_ * 0.3), (-w_ * 0.86, -f_ * 0.35))]
    rings = [gr(12, 17, 6.6, 7.4, 8.6), gr(27, 16.7, 7.0, 8.0, 9.8), gr(43, 16.1, 9.4, 10.2, 13.0), gr(51, 15.8, 8.6, 9.6, 11.8), gr(51.5, 15.8, 6.8, 7.6, 9.6)]
    g = loft(rings, N, "metal", cap=(True, False), jit=0.02)
    tone = [GL, NL, N, ND, ND, ND, N, NL]
    for b in range(4):
        for i in range(8):
            g.col[b * 8 + i] = (NX if b == 3 else tone[i]) if i else GL
            if i == 0:
                g.mat[b * 8 + i] = "gold"
    out.append(solid(g, 0.2, 0.45, 9).bind("LeftLeg"))
    # its upper rim and a fin at the calf
    top = [q + (q - P(15.8, 1, q.z)).normalized() * k + V((0, 0, h)) for k, h in ((0.3, -3.6),) for q in rings[3]]
    ringg = lambda k, h, dip: [q + V((q.x - 15.8, q.y - 1, 0)).normalized() * k + V((0, 0, h + dip * (1 if q.y < -5 else 0))) for q in rings[3]]
    out.append(golden(loft([ringg(-0.6, 0.6, 2.4), ringg(1.0, 0.8, 2.4), ringg(1.3, -1.2, 1.8), ringg(0.2, -1.8, 1.4)], G, "gold", cap=(False, False), cols=[GD, GL, G], jit=0.03), 0.12).bind("LeftLeg"))
    for h, l in ((44, 1.0), (36, 0.8)):
        c0 = P(25.0 if h == 44 else 24.0, 3.5, h)
        fin = Mesh()
        fin.v = [c0 + V(q) * l for q in ((-1.2, -4.5, 2.0), (0.2, 0, 2.4), (-1.2, 5.0, 1.0), (-1.4, 0, -4.4), (3.4, 9.5, 8.8), (0.6, 1.2, 3.0))]
        for f_, c_ in (((0, 5, 4), GL), ((5, 2, 4), G), ((0, 3, 5), G), ((3, 2, 5), GD), ((0, 4, 3), GD), ((3, 4, 2), GD)):
            fin.add_face(f_, c_, "gold", jit=0.03)
        fin.w = [{} for _ in fin.v]
        out.append(fin.facing(c0 + V((-2.5, 1, 1)) * l).bevel(0.1, 1, angle=14, edge_light=0.4, edge_to=WARM, convex=True, recalc=False).bind("LeftLeg"))
    out += foot(r)
    return out


def foot(r):
    out = []
    fw = r.along(["LeftFoot", "LeftToeBase"], 2.4)
    cx = lambda y: 17.2 + (9 - y) * 0.105

    def sec(y, top, flat, cy, cw, bw, base=1.6):
        c = cx(y)
        return [P(c - bw, y, base), P(c + bw, y, base), P(c + cw, y, cy), P(c + flat, y, top), P(c - flat, y, top), P(c - cw, y, cy)]
    # heel and ankle
    o8 = lambda z, w, f, b, x=17.2, c=0.5: [P(x + a, y, z) for a, y in ((-w * c, -f), (w * c, -f), (w, -f * 0.3), (w, b * 0.55), (w * c, b), (-w * c, b), (-w, b * 0.55), (-w, -f * 0.3))]
    h = loft([o8(1.4, 6.6, 7, 8.8), o8(7, 6.6, 7, 8.8), o8(12, 6.2, 6.6, 8.2), o8(17, 6.6, 7.4, 9.0)], N, "metal", cols=[ND, N, N], jit=0.03)
    out.append(solid(h, 0.18, 0.4, 12).bind("LeftFoot"))
    k = loft([o8(15.6, 6.6, 7.4, 8.8), o8(16.2, 7.8, 8.8, 10.2), o8(18.4, 8.0, 9.2, 10.4), o8(19.2, 6.8, 7.6, 9.0)], G, "gold", cap=(False, False), cols=[GD, GL, G], jit=0.03)
    out.append(golden(k, 0.12).bind("LeftFoot"))
    # four lames running into a claw
    ys = [(-6.0, 13.2, 7.0), (-12.5, 10.2, 7.4), (-19.0, 7.4, 6.8), (-25.5, 5.4, 5.4)]
    for i, (y, top, w_) in enumerate(ys):
        y1 = y - 8.0
        s0, s1 = sec(y + 1.6, top + 0.4, 2.4, top * 0.55, w_ * 0.96, w_ * 1.02), sec(y1, top - 2.4 - 0.1 * i, 2.0, (top - 2.4) * 0.5, w_ * 0.92, w_ * 0.98)
        s2 = sec(y1 - 0.5, top - 3.3, 1.7, (top - 3.0) * 0.5, w_ * 0.8, w_ * 0.86)
        m = loft([s0, s1, s2], N, "metal", jit=0.02)
        for j, c_ in enumerate((NX, ND, N, NL, N, ND)):
            m.col[j] = c_
            m.col[6 + j], m.mat[6 + j] = G, "gold"
        m.col[-1], m.mat[-1] = GD, "gold"
        out.append(solid(m, 0.16, 0.45, 12).bind(fw if i == 1 else "LeftFoot" if i == 0 else "LeftToeBase"))
    c = cx(-36)
    tip = tube([P(cx(-29), -29, 3.2), P(cx(-33), -33.5, 3.7), P(cx(-37), -37.5, 3.0), P(cx(-41), -41.5, 0.9)], [(4.4, 2.6), (3.4, 2.4), (1.9, 1.5), (0.12, 0.12)], 6, G, "gold", jit=0.03)
    out.append(golden(tip, 0.12).bind("LeftToeBase"))
    # sole
    def slab(y, hw, topz, low):
        c = cx(y)
        return [P(c - hw, y, low), P(c + hw, y, low), P(c + hw, y, topz), P(c - hw, y, topz)]
    so = loft([slab(-34, 3.0, 2.0, 0.4), slab(-28, 6.0, 2.6, 0), slab(-15, 7.8, 2.6, 0), slab(-3, 7.2, 2.6, 0), slab(-1, 7.0, 3.0, 1.2), slab(1.5, 7.0, 3.0, 0), slab(8.5, 6.8, 3.0, 0), slab(10.4, 5.2, 2.8, 0.4)], NX, "metal", jit=0.02)
    out.append(solid(so, 0.18, 0.35, 20).bind(fw))
    return out


# ------------------------------------------------------------------ the broken moon
SHARDS = 9
MOON_R = 25.0
HALO = P(0, 40, 176)
HALO_R = 68.0
# seeds of the fragments, roughly on a shell; the cells differ in size on purpose
SEEDS = [V(q) for q in ((0.1, -0.2, 0.62), (0.55, 0.1, 0.28), (-0.52, -0.22, 0.25), (0.30, -0.55, -0.12), (-0.1, 0.58, 0.18), (-0.44, 0.24, -0.38), (0.48, 0.30, -0.40), (-0.18, -0.50, -0.45), (0.16, 0.02, -0.72))]
ORDER = [7, 4, 2, 1, 0, 5, 3, 6, 8]  # which fragment sits where on the arch
SLOT = [-112, -86, -60, -30, 2, 34, 63, 89, 113]
SLOT_K = [0.62, 0.78, 0.94, 1.08, 1.16, 1.08, 0.94, 0.78, 0.62]


def halo_angle(i):
    return rad(SLOT[ORDER.index(i)] + 14)


def halo_slot(i):
    a = halo_angle(i)
    return HALO + V((math.sin(a) * HALO_R, 0, math.cos(a) * HALO_R))


CENTRES = []


def chip(m, mark, seed):
    """Broken faces: every flat cut becomes a shallow crystal of several facets."""
    rnd = random.Random(seed)
    old = list(zip(m.f, m.col, m.mat, m.smooth, m.jit))
    nrm = {i: n for i, _, n in m.centers()}
    m.f, m.col, m.mat, m.smooth, m.jit = [], [], [], [], []
    for i, (f, c, k, s, j) in enumerate(old):
        if c != mark:
            m.add_face(f, c, k, s, j)
            continue
        ps = [m.v[a] for a in f]
        w = [rnd.uniform(0.4, 1.6) for _ in ps]
        at = sum((p * x for p, x in zip(ps, w)), V((0, 0, 0))) / sum(w)
        size = sum((p - at).length for p in ps) / len(ps)
        m.v.append(at + nrm[i] * size * 0.16)
        m.w.append({})
        for a in range(len(f)):
            m.add_face((f[a], f[(a + 1) % len(f)], len(m.v) - 1), rnd.choice(("#4a3aa6", "#5a48c0", "#6d62d8", "#5577d6", "#3b2f86")), "gem", False, 0.06)


def fragments():
    """The moon cut into nine cells. Returns the pieces in place, centre of the moon = origin."""
    base = ico(1, 2, MOON, "stone")
    rnd = random.Random(9)
    base.map(lambda v: v.normalized() * (1 + rnd.uniform(-0.02, 0.02)))
    out = []
    for i, s in enumerate(SEEDS):
        m = base.copy()
        m.paint(moon_paint(20 + i))
        for j, q in enumerate(SEEDS):
            if i != j:
                m.cut((s + q) / 2, (q - s), "#0a0b0c")
        chip(m, "#0a0b0c", i)
        m.scale(MOON_R)
        # edges between crust and inside glow
        m.bevel(0.75, 1, angle=38, edge_light=1.0, edge_to="#010203", convex=True)
        for k in range(len(m.f)):
            if m.col[k] == "#010203":
                m.col[k], m.mat[k] = (ICE, "#a9dcff")[k % 2], "glow"
        out.append(m)
    # craters on the crust
    whole = base.copy().scale(MOON_R)
    tree = whole.bvh()
    pits = [((-0.3, 1, -0.5), 7.5), ((0.9, 0.9, 0.1), 6.0), ((-1, 0.2, 0.3), 7.0), ((0.4, -1, 0.3), 6.5), ((0.2, 0.3, -1), 6.0), ((-0.5, -0.8, -0.5), 5.0), ((1, -0.3, 0.6), 5.5), ((-0.8, 0.8, 0.9), 5.0), ((0.1, 0.4, 1), 5.5), ((0.1, 1, 0.45), 4.0)]
    for k, (d, rr) in enumerate(pits):
        d = V(d).normalized()
        c = crater(tree, -d * 80, d, (0, 0), rr, k)
        hit = -d * MOON_R
        i = min(range(SHARDS), key=lambda n: (SEEDS[n] * MOON_R - hit * 0.8).length)
        # cut the pit along the borders of its fragment
        s = SEEDS[i]
        for j, q in enumerate(SEEDS):
            if i != j:
                bm, ci = c.to_bm()
                keys = c._keys
                import bmesh
                bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=((s + q) / 2 + (s - q).normalized() * 0.035) * MOON_R, plane_no=(q - s), clear_outer=True)
                c.from_bm(bm, ci, keys)
        if c.f:
            out[i].join(c)
    return out


def halo_turn(i):
    """Rotation of fragment i on the arch: crust outwards, glowing side towards him."""
    a = halo_angle(i)
    d = SEEDS[i].normalized()
    return V((math.sin(a), -0.62, math.cos(a))).normalized().rotation_difference(d).inverted() @ Quaternion(d, rad(47 * i))


def shards():
    out = []
    for i, m in enumerate(fragments()):
        c = sum(m.v, V((0, 0, 0))) / len(m.v)
        CENTRES.append(c)
        q, k, h = halo_turn(i), SLOT_K[ORDER.index(i)], halo_slot(i)
        m.w = [{} for _ in m.v]
        out.append(m.map(lambda v: h + q @ ((v - c) * k)).bind(f"Moon{i+1}"))
    rnd = random.Random(31)
    for i in range(16):
        a = rad(-104 + 208 * (i + rnd.uniform(0.1, 0.9)) / 16 + 14)
        rr = HALO_R * rnd.uniform(0.80, 1.16)
        k = rnd.uniform(0.9, 2.3)
        c = rock(2.2 * k, 1.8 * k, 1.6 * k, 60 + i, MOON, "stone", 7, (0.5, 0.8), 0)
        c.paint(moon_paint(i)).rot(rnd.uniform(0, 180), rnd.uniform(0, 180)).move(HALO + V((math.sin(a) * rr, rnd.uniform(-7, 7), math.cos(a) * rr)))
        out.append(c.bind("Halo"))
    return out


# ------------------------------------------------------------------ the glaive
BLADE_S, BLADE_R, BLADE_W = 88.0, 34.0, 14.5
EDGE_TIP, EDGE_BASE = (BLADE_S + 30, 14, 0), (BLADE_S - 30, 14, 0)
BUTT = -104.0


def glaive():
    out = []

    def put(m):
        m.map(lambda v: W(v.x, v.y, v.z))
        return m.outward().bind("Weapon")

    def rod(prof, n, mat, cols, phase=0.5, flat=0.86, edge=WARM, e=0.45, b=0.12):
        rs = [[V((s, rr * math.cos(a), rr * flat * math.sin(a))) for a in (TAU * (i + phase) / n for i in range(n))] for s, rr in prof]
        return loft(rs, cols[0], mat, cols=cols, jit=0.03).outward().bevel(b, 1, angle=16, edge_light=e, edge_to=edge, convex=True, recalc=False)
    shaft = [(BUTT + 14, 2.5)] + [(s, 2.7) for s in (-60, -30)] + [(-29.5, 3.1), (28, 3.1), (28.5, 2.7), (50, 2.7)]
    out.append(put(rod(shaft, 8, "wood", ["#3a2b52", "#33264a", "#3a2b52", STRAPD, "#4d3560", STRAPD, "#3a2b52"], edge="#9a86c8", e=0.25)))
    # leather winding where the hands hold
    for i in range(11):
        s = -26.5 + i * 5.2
        ring_ = lambda ds, rr: [V((s + ds + 1.1 * math.sin(TAU * k / 8), rr * math.cos(TAU * k / 8), rr * 0.86 * math.sin(TAU * k / 8))) for k in range(8)]
        out.append(put(loft([ring_(-1.0, 3.1), ring_(-0.6, 3.45), ring_(0.6, 3.45), ring_(1.0, 3.1)], "#6b4a86", "leather", cap=(False, False), cols=["#4d3560", "#6b4a86", "#4d3560"], jit=0.05)))
    for s, k in ((-31, 1.0), (30, 1.0), (-62, 0.9), (44, 1.15)):
        out.append(put(rod([(s - 2.4 * k, 2.8), (s - 1.9 * k, 3.9 * k), (s, 4.4 * k), (s + 1.9 * k, 3.9 * k), (s + 2.4 * k, 2.8)], 8, "gold", [GD, G, GL, GD])))
    # butt: a gold cup and a spike of moonstone
    out.append(put(rod([(BUTT + 20, 2.6), (BUTT + 18, 4.0), (BUTT + 13, 4.6), (BUTT + 9, 3.4)], 8, "gold", [G, GL, GD])))
    out.append(put(rod([(BUTT + 11, 3.0), (BUTT + 6, 2.7), (BUTT, 0.15)], 6, "stone", [MOON, MOONL], edge="#ffffff")))
    # blade: great crescent; its horns cross the shaft and reach behind it
    a_, R, w_ = rad(124), BLADE_R, BLADE_W
    off = (R * R - (R - w_) ** 2) / (2 * (R - w_) - 2 * R * math.cos(a_))
    ri = R - w_ + off
    b_ = math.atan2(R * math.sin(a_), off + R * math.cos(a_))
    n = 18
    ce = -3.0
    m = Mesh()
    for i in range(n + 1):
        k = 2 * i / n - 1
        th = max(1 - abs(k) ** 2.4, 0.0)
        o = V((R * math.sin(a_ * k), R * math.cos(a_ * k), 0))
        q = V((ri * math.sin(b_ * k), ri * math.cos(b_ * k) - off, 0))
        o, q = o + V((BLADE_S, ce, 0)), q + V((BLADE_S, ce, 0))
        lerp = lambda t, h: V((*(o.lerp(q, t).xy), h))
        for f in (1, -1):
            m.v += [lerp(0.0, 0), lerp(0.30, f * (0.35 + 1.15 * th)), lerp(0.80, f * (0.35 + 1.25 * th)), lerp(1.0, f * (0.12 + 0.8 * th))]
    for i in range(n):
        for f in (0, 1):
            a, b = i * 8 + f * 4, (i + 1) * 8 + f * 4
            for j, c in enumerate((("#b9c3e2", "#a3aed4")[i % 2], ("#4a4f86", "#434879")[i % 2], (GL, G)[i % 2])):
                q = (a + j, b + j, b + j + 1, a + j + 1)
                m.add_face(q if f == 0 else tuple(reversed(q)), c, "gold" if j == 2 else "metal", jit=0.02)
        a, b = i * 8, (i + 1) * 8
        m.add_face((a + 3, b + 3, b + 7, a + 7), GD, "gold", jit=0.02)
    m.w = [{} for _ in m.v]
    m.weld(1e-3)
    ctr = lambda c: V((c.x, c.y, 0))
    flip = {i for i, c, nn in m.centers() if (abs(nn.z) > 0.3 and nn.z * (c.z if abs(c.z) > 0.05 else nn.z) < 0) or (abs(nn.z) <= 0.3 and nn.dot(V((c.x - BLADE_S, c.y - ce, 0))) > 0)}
    m.f = [tuple(reversed(f)) if i in flip else f for i, f in enumerate(m.f)]
    m.bevel(0.2, 1, angle=9, edge_light=0.7, edge_to="#f2f5ff", convex=True, recalc=False)
    m.map(lambda v: W(v.x, v.y, v.z))
    # the map to the fist mirrors space once
    m.f = [tuple(reversed(f)) for f in m.f]
    out.append(m.bind("Weapon"))
    # glowing runes along the flat of the blade
    for f in (1, -1):
        for a0 in (-66, -40, -14, 14, 40, 66):
            for da, l in ((0, 1.0), (5.5, 0.55)):
                a = rad(a0 + da)
                r0, r1 = R - 6.6 - (1 - l) * 1.2, R - 6.6 - 3.8 * l
                k_ = abs(a0) / 124
                shrink = 1 - 0.55 * k_ ** 2
                mid = R - 8.0 * shrink
                p0, p1 = mid + 1.9 * l * shrink, mid - 1.9 * l * shrink
                pr = lambda rr, dd: V((BLADE_S + rr * math.sin(a + dd), ce + rr * math.cos(a + dd), f * (1.62 - 0.5 * k_)))
                q = Mesh()
                q.v = [pr(p0, 0), pr((p0 + p1) / 2, 0.022), pr(p1, 0), pr((p0 + p1) / 2, -0.022)]
                q.add_face((0, 1, 2, 3), HOT if l == 1 else ICE, "glow", jit=0)
                q.w = [{} for _ in q.v]
                q.map(lambda v: W(v.x, v.y, v.z)).facing(W(BLADE_S, 5, 0) + (W(0, 0, -f * 50) - W(0, 0, 0)))
                out.append(q.bind("Weapon"))
    # sockets where the blade meets the shaft, a spear point above
    lo, hi = BLADE_S - R + 1.5, BLADE_S + R - 1.5
    out.append(put(rod([(lo - 8, 2.8), (lo - 6.5, 4.6), (lo - 1, 5.2), (lo + 5, 4.4), (lo + 7, 2.6)], 8, "gold", [GD, G, GL, GD], flat=0.8)))
    out.append(put(rod([(lo + 4, 2.4), (hi - 4, 2.4)], 8, "wood", ["#3a2b52"], edge="#9a86c8", e=0.25)))
    out.append(put(rod([(hi - 6, 2.6), (hi - 4, 4.2), (hi + 1, 4.8), (hi + 5, 3.8), (hi + 6.5, 2.4)], 8, "gold", [GD, G, GL, GD], flat=0.8)))
    out.append(put(rod([(hi + 5, 2.6), (hi + 9, 4.4), (hi + 27, 0.12)], 4, "metal", ["#4a4f86", "#aab4d8"], phase=0, flat=0.5, edge="#f2f5ff", e=0.7)))
    # the moon in the mouth of the blade, held by the shaft
    ball = ico(5.6, 1, MOONL, "stone").rot(x=20, y=31)
    ball.paint(moon_paint(3)).map(lambda v: V((v.x + BLADE_S, v.y + 8.4, v.z)))
    out.append(put(ball.bevel(0.14, 1, angle=10, edge_light=0.35, edge_to="#ffffff", convex=True, recalc=False)))
    halo_ = ico(3.3, 1, HOT, "glow")
    for f in (1, -1):
        gg = ico(2.7, 1, HOT, "glow").scale(1, 1, 0.7).map(lambda v: V((v.x + BLADE_S, v.y + 8.4, v.z + f * 4.4)))
        out.append(put(gg))
    for s in (-1, 1):
        for f in (-1, 1):
            path = [V((BLADE_S + s * 7.0, 1.6, f * 1.0)), V((BLADE_S + s * 6.6, 6.0, f * 2.6)), V((BLADE_S + s * 4.6, 10.4, f * 4.4)), V((BLADE_S + s * 2.2, 13.2, f * 3.8))]
            out.append(put(golden(tube(path, [(1.0, 0.9), (0.9, 0.8), (0.65, 0.55), (0.12, 0.12)], 5, G, "gold", jit=0.03), 0.08)))
    # counter hook behind the shaft
    hk = sickle(11, 4.4, 104, 1.1, 10, 0.5)
    hk.map(lambda v: V((BLADE_S - v.x, -1.6 - (v.z + 11), v.y)))
    out.append(put(hk.bevel(0.12, 1, angle=14, edge_light=0.5, edge_to=WARM, convex=True, recalc=False)))
    return out


def meshes(r):
    left = [*tassets(r), *skirts(r), *arm(r), *leg(r)]
    return [*head(r), *torso(r), *belt(r), *tabard(r), *cape(r), *left, *[m.mirrored() for m in left], *pauldron_moon(), *[m.mirrored() for m in pauldron_blades()], *shards(), *glaive()]


# ------------------------------------------------------------------ posing
STAFF = 1.04 + 0.15             # butt of the glaive to the fist when it stands on the ground
B0 = V((-0.47, -0.25, 0.0))     # where it stands
UPRIGHT = (-72, 84)
FIST0 = B0 + aim(*UPRIGHT) * STAFF
PALM_SHARD = ORDER[-1]          # this fragment floats over his open hand

BASE = {**CHANNELS, **dict(
    hips=(-0.015, 0.0, -0.035), hipr=(0, -1.5, 13), spine=(-1, 1, -4), chest=(-3, 1, -5), look=(0, 7, 0),
    lf=(0.09, -0.13, 0, 0, 14), rf=(0.09, 0.13, 0, 0, 32),
    at=tuple(FIST0 - V((0, 0, PELVIS_Z * K))), world=1, blade=UPRIGHT, edge=0, slide=0.15, both=0, gap=-0.42,
    lh=(0.43, -0.34, 0.13), lfin=(14, 6), lpalm=(-20, 84), lhand=(0.55, 0.0),
    polr=(-0.8, 0.5, -0.5), poll=(0.75, 0.55, -0.6),
    rh=(-0.42, -0.2, 0.0), rfin=(0, -50), rpalm=(90, 0), rhand=(0, 0),
    halo=(0, 1, 1),             # turn of the arch in degrees, radius, size of the pieces
    lift=(0, 0, 0),             # shift of the whole arch
    palm=1,                     # one fragment hovers over the left hand
    dust=1,
    gather=(0, 0, 0, 3.4, 1.0, 0),  # 1 = full moon at x, y, z (world), size, turn
)}


class Champion(Fighter):
    """Adds what follows the chest with a delay: the fragments of the moon."""

    def clip(self, name, length, pose_at, loop=False, **kw):
        cache = {}

        def chest(i):
            t = i / 60
            if loop:
                t %= length
            t = clamp(t, 0, length)
            k = round(t * 60)
            if k not in cache:
                c = pose_at(t)
                p = self.root(self.body(Pose(self.rig), c), c)
                G, H = p.world("Chest")
                cache[k] = H["Chest"], G["Chest"]
            return cache[k]

        def dragged(t):
            c = pose_at(t)
            i = round(t * 60)
            w = [(j, math.exp(-j / 7)) for j in range(0, 22, 3)]
            pos, q, s = V((0, 0, 0)), None, 0
            for j, x in w:
                h, g = chest(i - j)
                pos, s = pos + h * x, s + x
                q = g.copy() if q is None else q.slerp(g, x / s)
            return {**c, "drag": (pos / s, q), "length": length}
        return super().clip(name, length, dragged, loop, **kw)


def fragment_home(c, i, t):
    """Where fragment i hangs right now: position, turn, size."""
    pos, q = c["drag"]
    turn_, spread, size = c["halo"]
    q = q.slerp(Quaternion(), 0.45)
    slot = halo_slot(i) * K - HALO * K
    a = rad(turn_)
    slot = V((slot.x * math.cos(a) + slot.z * math.sin(a), slot.y, -slot.x * math.sin(a) + slot.z * math.cos(a)))
    bob = TAU * max(round(c["length"] / 3), 1) * t / c["length"] + i * 2.4
    off = HALO * K - BONES.head["Chest"] + V(c["lift"]) + slot * (spread + 0.018 * math.sin(bob)) + V((0, 0.012 * math.sin(bob * 1 + 1), 0))
    tilt = euler(x=5 * math.sin(bob), y=turn_ + 4 * math.sin(bob + 2), z=5 * math.sin(bob + 4))
    return pos + q @ off, q @ tilt, size


def fragments_at(p, c, t):
    k, mx, my, mz, ms, spin = c["gather"]
    Rx, Ry, Rz, w = c["root"]
    qr = euler(z=w)
    each = c.get("each")
    G = H = None
    for i in range(SHARDS):
        pos, q, s = home = fragment_home(c, i, t)
        if i == PALM_SHARD and c["palm"] > 0:
            if G is None:
                G, H = p.world()
            hand_ = qr @ (H["LeftHand"] + G["LeftHand"] @ F.palm_at[1]) + V((Rx, Ry, Rz))
            bob = TAU * max(round(c["length"] / 2), 1) * t / c["length"]
            y = smooth(c["palm"])
            pos = pos.lerp(hand_ + V((0.01, -0.06, 0.23 + 0.018 * math.sin(bob))), y)
            q = q.slerp(euler(z=360 * t / c["length"]) @ euler(x=20), y) if y < 0.999 else euler(z=360 * t / c["length"]) @ euler(x=20)
            s = s + (1.25 - s) * y
        if k > 0:
            # one after the other they spiral into place
            u = smooth(clamp(k * 1.5 - 0.5 * i / (SHARDS - 1), 0, 1))
            qm = euler(z=spin) @ euler(x=18)
            to = V((mx, my, mz)) + qm @ (CENTRES[i] * K * ms)
            way = pos.lerp(to, u)
            axis = V((mx, my, 0))
            r = way - V((mx, my, mz))
            r = turn((0, 0, 1), 200 * u * (1 - u) * 2) @ r
            pos = V((mx, my, mz)) + r
            q = q.slerp(qm @ halo_turn(i).inverted(), u)
            s = s + (ms / SLOT_K[ORDER.index(i)] - s) * u
        if each:
            pos, q, s = each(i, pos, q, s, home)
        b = f"Moon{i+1}"
        p.q[b] = qr.inverted() @ q
        p.t[b] = qr.inverted() @ (pos - V((Rx, Ry, Rz))) - p.rig.head[b]
        p.scale(b, max(s, 0.001))
    pos, q = c["drag"]
    q = q.slerp(Quaternion(), 0.45)
    p.q["Halo"] = qr.inverted() @ q @ euler(y=c["halo"][0] * 1.5 + 6 * math.sin(TAU * t / c["length"]))
    p.t["Halo"] = qr.inverted() @ (pos + q @ (HALO * K - BONES.head["Chest"] + V(c["lift"])) - V((Rx, Ry, Rz))) - p.rig.head["Halo"]
    p.scale("Halo", max(c["dust"] * c["halo"][1], 0.001))


def dress(p, c, t):
    """Everything that hangs on the body and follows the limbs."""
    r = p.rig
    down = p.q["Hips"].inverted() @ V((0, 0, -1))
    lean = clamp(math.degrees(math.atan2(-down.y, max(-down.z, 0.2))), 0, 40)
    for sd, s in SIDES:
        a0 = (r.head[f"{sd}ForeArm"] - r.head[f"{sd}Arm"]).normalized()
        sw = a0.rotation_difference(p.q[f"{sd}Arm"] @ a0)
        p.q[f"{sd}Pauldron"] = Quaternion().slerp(sw, 0.34)
        p.q[f"{sd}PauldronLow"] = Quaternion().slerp(sw, 0.62)
        p.q[f"{sd}Knee"] = Quaternion().slerp(p.q[f"{sd}Leg"], 0.48)
        bend = min(math.degrees(p.q[f"{sd}Leg"].angle), 100) / 100
        p.t[f"{sd}Knee"] = p.q[f"{sd}Knee"] @ V((0, 0.035 * bend, 0))
        d = p.q[f"{sd}UpLeg"] @ V((0, 0, -1))
        fwd, out = math.degrees(math.atan2(-d.y, max(-d.z, 0.2))), math.degrees(math.atan2(d.x * s, max(-d.z, 0.35)))
        lift = clamp(fwd, -14, 100)
        p.rot(f"{sd}Tasset1", x=-max(lift * 0.42, lean * 0.8), y=-s * (max(out, 0) * 0.45 + abs(lift) * 0.10))
        p.rot(f"{sd}Tasset2", x=-lift * 0.22 - lean * 0.3, y=-s * (max(out, 0) * 0.8 + abs(lift) * 0.14))
        p.rot(f"{sd}SkirtBack1", x=max(-fwd, 0) * 0.4, y=-s * max(out, 0) * 0.6)
    fragments_at(p, c, t)


BONES = rig()
BONES.scaled(K)
F = Champion(BONES, EA, EH, {n: [HP(*q) * K for q in finger_line(n)] for n in FINGERS}, [HP(*q) * K for q in THUMB], GRIP_AT * K, one_edge=True, dress=dress, grip_curl=(70, 84, 64, 0.0))
LAG = dict(hips=-0.03, hipr=-0.03, spine=-0.01, at=0.01, blade=0.02)


def action(name, L, lag=LAG, base=None, end=None):
    return Score(base or BASE, L, lag=lag, end=end or BASE)


# ------------------------------------------------------------------ clips
def apose():
    def f(p, t):
        for sd, s in SIDES:
            p.q[f"{sd}ForeArm"] = turn((0, 1, 0), s * 5)
            F.fingers(p, sd, "rest", 0.8)
        # the glaive stands beside him
        G, H = p.world("Weapon")
        b, at = V((0, 0, 1)), V((-0.98, -0.05, 1.045))
        q = (frame_of(b, V((-1, 0, 0))) @ frame_of((0, -1, 0), mir(EA, -1)).transposed()).to_quaternion()
        p.q["Weapon"] = G["RightHand"].inverted() @ q
        p.t["Weapon"] = G["RightHand"].inverted() @ (at - H["RightHand"]) - (p.rig.head["Weapon"] - p.rig.head["RightHand"])
    return Clip("A-Pose", 1 / 30, f, springs=False)


def idle():
    L = 4.8

    def at(t):
        a = TAU * t / L
        br = math.sin(2 * a)
        return add(BASE, hips=(0.012 * math.sin(a), 0.004 * math.cos(a), 0.006 * math.sin(2 * a - 0.5)), hipr=(0, 0.8 * math.sin(a), 1.2 * math.sin(a - 0.3)),
                   spine=(0.7 * br, -0.6 * math.sin(a), 0), chest=(-1.8 * br, -0.4 * math.sin(a), 0.8 * math.sin(a - 0.5)), look=(7 * math.sin(a - 0.9), 1.4 * math.sin(2 * a - 0.9), 1.5 * math.sin(a)),
                   lh=(0.010 * math.sin(a - 0.4), 0.010 * math.sin(a), 0.020 * math.sin(2 * a - 0.8)), lfin=(4 * math.sin(a), 5 * math.sin(2 * a - 1)), lhand=(0.22 * math.sin(2 * a - 0.6), 0),
                   halo=(5 * math.sin(a - 0.6), 0.015 * br, 0))
    return F.clip("Idle", L, at, loop=True)


WALK = [(0.0, -0.40, 0.0, -20), (0.09, -0.29, 0.0, 0), (0.45, 0.14, 0.0, 6), (0.60, 0.325, 0.0, 38), (0.70, 0.275, 0.09, 52), (0.83, -0.09, 0.11, 16), (0.94, -0.40, 0.065, -18)]
SPRINT = [(0.0, -0.46, 0.0, -6), (0.07, -0.25, 0.0, 2), (0.20, 0.15, 0.0, 14), (0.32, 0.52, 0.0, 44), (0.40, 0.70, 0.05, 72), (0.53, 0.62, 0.22, 96), (0.67, 0.07, 0.26, 72), (0.80, -0.50, 0.33, 22), (0.91, -0.72, 0.22, -8)]


def walk():
    """A procession of one: the glaive strikes the ground with every second step."""
    L = 1.3

    def at(t):
        u = t / L
        a = TAU * u
        c = add(BASE, hips=(0.015 + 0.030 * math.sin(a), -0.04, 0.045 - 0.022 * math.cos(2 * a + 0.3)), hipr=(2, 1.5 - 3 * math.sin(a), -13 + 8 * math.cos(a)),
                spine=(2, -1 + 2.4 * math.sin(a), 4 - 5 * math.cos(a)), chest=(3 + 1.2 * math.cos(2 * a), -1 + 1.3 * math.sin(a), 5 - 6 * math.cos(a - 0.3)),
                look=(0, -1 + 1.0 * math.cos(2 * a - 0.8), 0), halo=(4 * math.sin(a - 0.5), 0, 0))
        for k, ph in (("lf", u), ("rf", u + 0.5)):
            y, z, pit = gait(ph, WALK)
            c[k] = (0.015, y, z, pit, 9)
        # the butt lands with the left foot, stays, and swings forward again
        y, z, _ = flow(u % 1, [(q[0], q[1:]) for q in ((0.0, -0.52, 0, 0), (0.50, -0.02, 0, 0), (0.60, 0.04, 0.05, 0), (0.80, -0.32, 0.12, 0), (0.94, -0.54, 0.05, 0))], 1)
        butt = V((-0.44, y, z))
        aim_at = V((-0.52, -0.33 - 0.05 * math.cos(a), 1.24 + 0.01 * math.cos(2 * a)))
        b = (aim_at - butt).normalized()
        fist = butt + b * STAFF
        c["at"] = tuple(fist - F.pelvis)
        c["world"] = 1
        c["axis"] = (b, V((-0.95, -0.31, 0)))
        sw = math.cos(a - 0.35)
        c["lh"] = (0.36 - 0.05 * sw, -0.12 + 0.26 * sw, 0.03 - 0.02 * abs(sw))
        c["lfin"], c["lpalm"] = (6, -46 + 14 * sw), (-88, -10)
        c["lhand"], c["palm"] = (0.35, 0), 0
        return c
    return F.clip("Walk", L, at, loop=True, wind=lambda t: (0, 2.6, 0.2))


def sprint_pose(u):
    a = TAU * u
    c = dict(BASE, hips=(0.012 * math.sin(a), -0.03, -0.12 + 0.060 * math.sin(2 * a - 1.0)), hipr=(25, -4 * math.sin(a), 15 * math.cos(a)),
             spine=(12, 3 * math.sin(a), -9 * math.cos(a) - 4), chest=(9 + 2 * math.cos(2 * a), 1.5 * math.sin(a), -12 * math.cos(a - 0.2) - 10), look=(0, 6 - 1.5 * math.cos(2 * a - 0.5), 0),
             at=(-0.47, 0.13 + 0.07 * math.cos(a - 0.3), 0.20 + 0.025 * math.cos(2 * a - 1.0)), world=0, blade=(-168 + 3 * math.sin(a - 0.4), -13 + 3.0 * math.cos(2 * a - 1.4)), edge=6, slide=0.05,
             polr=(-0.75, 0.75, 0.25), palm=0, halo=(6 * math.sin(a), 0.92, 1), lift=(0, 0.02, -0.20), poll=(0.7, 0.7, 0.1))
    sw = math.cos(a - 0.2)
    c["lh"] = (0.36 + 0.10 * sw, -0.50 + 0.36 * sw, 0.17 - 0.13 * sw)
    c["lfin"], c["lpalm"], c["lhand"] = (-10 + 6 * sw, -8 - 44 * sw), (-86, -6), (0.75, 0.25)
    for k, ph in (("lf", u), ("rf", u + 0.5)):
        y, z, pit = gait(ph, SPRINT)
        c[k] = (-0.02, y, z, pit, 3)
    return c


GALE = lambda t: (0.6 * math.sin(TAU * t / 0.31), 13.0, 1.8 + 1.6 * math.sin(TAU * t / 0.155))


def charge():
    L = 0.62
    return F.clip("Charge", L, lambda t: sprint_pose(t / L), loop=True, wind=GALE)


def retreat():
    """Back to his place in the line: one long, floating leap."""
    L = 1.35
    s = action("Retreat", L)
    k = s.key
    k(0.20, hips=(0, 0.04, -0.20), hipr=(14, 0, 8), spine=(8, 0, 0), chest=(8, 0, -4), look=(0, 0, 0), world=0, at=(-0.46, -0.26, 0.20), blade=(-80, 64), palm=0, lh=(0.46, -0.30, 0.06), lfin=(20, -20), lpalm=(-70, -40))
    k(0.20, root=(0, 0, 0, 0), rest=True).key(0.38, root=(0, 0, 0.30, 0)).key(0.58, root=(0, 0, 0.42, 0)).key(0.80, root=(0, 0, 0.16, 0)).key(0.90, root=(0, 0, 0, 0), rest=True)
    k(0.42, hips=(0, 0, 0), hipr=(-12, 0, 6), spine=(-6, 0, 0), chest=(-6, 0, 0), look=(0, 12, 0), at=(-0.52, -0.30, 0.28), blade=(-88, 56), lh=(0.58, -0.30, 0.42), lfin=(40, 20), lpalm=(-10, -50), lhand=(0.8, 0))
    k(0.70, hips=(0, 0, 0), hipr=(6, 0, 6), spine=(4, 0, 0), chest=(2, 0, 0), look=(0, 8, 0), lh=(0.60, -0.24, 0.46))
    k(0.95, hips=(0, 0.02, -0.24), hipr=(14, 0, 10), spine=(9, 0, -3), chest=(8, 0, -4), look=(0, 0, 0), at=(-0.50, -0.30, 0.10), blade=(-80, 66), lh=(0.52, -0.26, 0.10), lfin=(30, -10), lpalm=(-50, -40))
    k(0.18, lf=(0.09, -0.13, 0, 10, 14), rf=(0.09, 0.13, 0, 6, 32)).key(0.34, lf=(0.05, -0.16, 0.0, 40, 10), rf=(0.06, 0.12, 0.0, 44, 20))
    k(0.56, lf=(0.05, -0.34, 0.14, 10, 8), rf=(0.06, 0.10, 0.10, 46, 14)).key(0.80, lf=(0.09, -0.22, 0.04, -12, 12), rf=(0.09, 0.16, 0.03, 20, 26)).key(0.90, lf=(0.09, -0.13, 0, 0, 14), rf=(0.09, 0.13, 0, 0, 32))
    s.home()
    return F.scored("Retreat", s, follow=False, wind=lambda t: (0, -9.0 * smooth((t - 0.2) / 0.1) * (1 - smooth((t - 0.7) / 0.25)), 1.0))


HIGH = dict(polr=(-0.75, -0.35, 0.35), poll=(0.7, -0.7, 0.1))
FRONT = dict(polr=(-0.8, 0.1, -0.5), poll=(0.8, 0.1, -0.5))
TWO = dict(both=1, world=0, slide=0.10, gap=-0.44)


def sweep(s, t0, reach=0.0, low=0.0):
    """Flat cut from his right to his left with the whole length of the shaft."""
    k = s.key
    k(t0 - 0.20, hips=(-0.03, 0.10, -0.17), hipr=(2, 0, -40), spine=(3, 0, -14), chest=(3, 0, -18), look=(4, 4, 0), at=(-0.45, -0.02, 0.36), blade=(-146, 14), polr=(-0.8, 0.5, -0.1), poll=(0.4, -0.5, -0.75))
    k(t0 - 0.07, hips=(0.0, 0.02, -0.20), hipr=(4, 0, -14), spine=(5, 0, -6), chest=(6, 0, -10), at=(-0.42, -0.38, 0.34), blade=(-88, 6))
    k(t0 - 0.07, gap=-0.44).key(t0 + 0.02, gap=-0.38).key(t0 + 0.10, gap=-0.26).key(t0 + 0.26, gap=-0.24)
    k(t0, hips=(0.02, -0.06 - reach, -0.21 - low), hipr=(6, 0, 10), spine=(6, 0, 6), chest=(8, 0, 4), at=(-0.12, -0.62, 0.31), blade=(-20, 0))
    k(t0 + 0.07, hips=(0.03, -0.08 - reach, -0.22 - low), hipr=(6, 0, 26), spine=(6, 0, 12), chest=(8, 0, 14), at=(0.20, -0.54, 0.30), blade=(50, -3))
    k(t0 + 0.16, hips=(0.03, -0.08 - reach, -0.21 - low), hipr=(5, 0, 34), spine=(5, 0, 15), chest=(6, 0, 20), look=(-4, 4, 0), at=(0.22, -0.50, 0.33), blade=(86, 3), polr=(-0.6, -0.2, -0.8), poll=(0.75, 0.45, -0.4))


def moon_cleave():
    """I. Sichelschnitt: a wide cut, a full turn behind the blade, and a second cut that sends off a crescent."""
    L = 2.3
    s = action("MoonCleave", L)
    k = s.key
    k(0.12, both=0, world=1, slide=0.15).key(0.34, **TWO).key(0.06, palm=1).key(0.24, palm=0)
    k(0.16, lh=(0.22, -0.46, 0.20), lfin=(-40, 10), lpalm=(-100, 0), lhand=(0.2, 0.3)).key(0.34, lh=(-0.10, -0.44, 0.24), lfin=(-60, 0), lpalm=(-150, 0), lhand=(0, 0.8)).key(1.60, lh=(-0.10, -0.44, 0.24), lfin=(-60, 0), lpalm=(-150, 0), lhand=(0, 0.8))
    sweep(s, 0.56, 0.05)
    k(0.14, lf=(0.09, -0.16, 0.04, 12, 16)).key(0.30, lf=(0.16, -0.10, 0, 0, 22)).key(0.44, lf=(0.12, -0.34, 0.08, -6, 16)).key(0.56, lf=(0.10, -0.44, 0, 0, 12)).key(0.74, lf=(0.08, -0.36, 0, 16, 10))
    k(0.20, rf=(0.14, 0.16, 0, 0, 36)).key(0.58, rf=(0.14, 0.16, 0, 16, 34)).key(0.72, rf=(0.14, 0.12, 0.06, 26, 30))
    # the turn: the glaive stays behind the body, which winds up once more
    k(0.66, root=(0, 0, 0, 0)).key(1.10, root=(0, -0.05, 0, 330)).key(1.24, root=(0, -0.05, 0, 360), rest=True).key(L, root=(0, 0, 0, 360))
    k(0.88, hips=(0.03, -0.02, -0.08), hipr=(4, 4, 10), spine=(3, 3, 6), chest=(3, 3, 8), look=(24, 4, 0), at=(-0.02, -0.58, 0.36), blade=(14, 10), polr=(-0.8, 0.2, -0.5), poll=(0.7, 0.2, -0.7))
    k(1.00, gap=-0.30).key(1.10, gap=-0.42).key(1.19, gap=-0.38).key(1.28, gap=-0.26).key(1.66, gap=-0.24).key(1.9, gap=-0.42)
    k(1.07, hips=(0.0, 0.02, -0.14), hipr=(3, 0, -14), spine=(3, 0, -8), chest=(3, 0, -10), look=(10, 4, 0), at=(-0.40, -0.26, 0.34), blade=(-100, 8), polr=(-0.8, 0.4, -0.2), poll=(0.45, -0.4, -0.8))
    k(1.19, hips=(0.01, -0.06, -0.26), hipr=(6, 0, 6), spine=(6, 0, 4), chest=(8, 0, 2), look=(0, 4, 0), at=(-0.14, -0.62, 0.28), blade=(-24, -4))
    k(1.26, hips=(0.03, -0.12, -0.31), hipr=(8, 0, 26), spine=(8, 0, 12), chest=(9, 0, 14), at=(0.19, -0.54, 0.30), blade=(48, 2))
    k(1.36, hips=(0.03, -0.12, -0.31), hipr=(7, 0, 34), spine=(7, 0, 15), chest=(7, 0, 20), look=(-4, 4, 0), at=(0.22, -0.50, 0.38), blade=(86, 14), polr=(-0.6, -0.2, -0.8), poll=(0.75, 0.55, -0.3))
    k(1.62, hips=(0.03, -0.11, -0.29), hipr=(6, 0, 30), spine=(6, 0, 13), chest=(6, 0, 18), at=(0.21, -0.50, 0.38), blade=(89, 18), look=(-2, 4, 0))
    k(1.84, at=(-0.05, -0.50, 0.30), blade=(10, 62), hipr=(3, 0, 16), **{"both": 1})
    k(1.70, both=1, world=0, slide=0.10).key(1.98, both=0).key(2.10, world=1, slide=0.15)
    k(1.16, lf=(0.12, -0.40, 0.05, -4, 14)).key(1.22, lf=(0.12, -0.52, 0, 0, 12)).key(1.70, lf=(0.12, -0.52, 0, 0, 12)).key(1.86, lf=(0.10, -0.32, 0.05, 10, 16)).home(2.02, "lf")
    k(1.22, rf=(0.16, 0.22, 0, 14, 34)).key(1.68, rf=(0.16, 0.22, 0, 16, 34)).home(2.00, "rf")
    s.home(2.0, "palm")
    s.home(L, *[c for c in BASE if c not in ("root", "palm")])

    def steps(c, t):
        q = smooth((t - 0.68) / 0.10) * (1 - smooth((t - 1.10) / 0.08))
        hop = lambda ph: max(0.0, math.sin(TAU * ph))
        ph = (c["root"][3] - 20) / 360 * 2
        g = lambda a, b: tuple(x + (y - x) * q for x, y in zip(a, b))
        c["lf"] = g(c["lf"], (0.03, -0.06, 0.05 * hop(ph), 22, 8))
        c["rf"] = g(c["rf"], (0.12, 0.10, 0.10 * hop(ph + 0.5), 26, 26))
        return c
    return F.scored("MoonCleave", s, extra=steps)


VOLLEY = [ORDER[i] for i in (4, 3, 5, 2, 6, 1, 7, 0, 8)]  # biggest first
FIRE = [0.92 + 0.085 * n for n in range(SHARDS)]
AIM = [V((0.16 * math.sin(n * 2.4), -3.5 - 0.08 * n, 1.15 + 0.22 * math.cos(n * 1.9))) for n in range(SHARDS)]


def shard_volley():
    """II. Mondsplitter: the fragments line up around his hand and fly at the enemy, one by one."""
    L = 2.9
    s = action("ShardVolley", L, lag={})
    k = s.key
    k(0.30, hips=(-0.03, 0.05, -0.06), hipr=(-2, -2, 24), spine=(-3, 0, 6), chest=(-6, 0, 12), look=(-8, 2, 0), lh=(0.50, 0.02, 0.56), lfin=(60, 60), lpalm=(-40, 20), lhand=(0.9, 0), palm=1)
    k(0.40, palm=0.0)
    k(0.52, hips=(-0.02, 0.08, -0.08), hipr=(-3, -2, 30), spine=(-4, 0, 8), chest=(-8, 0, 15), look=(-10, 0, 0), lh=(0.48, 0.10, 0.74), lfin=(30, 78), lpalm=(-10, 10))
    k(0.80, hips=(0.02, -0.08, -0.10), hipr=(5, 0, -16), spine=(4, 0, -10), chest=(5, 0, -16), look=(4, 4, 0), lh=(0.16, -0.68, 0.56), lfin=(0, 84), lpalm=(0, -6), lhand=(0.35, 0))
    k(1.70, hips=(0.02, -0.10, -0.11), hipr=(6, 0, -18), spine=(5, 0, -10), chest=(6, 0, -17), look=(4, 4, 0), lh=(0.16, -0.70, 0.56), lfin=(0, 86), lpalm=(0, -6), lhand=(0.35, 0))
    k(1.95, hips=(0.0, -0.02, -0.07), hipr=(1, 0, 2), spine=(0, 0, -2), chest=(-2, 0, -4), look=(0, 4, 0), lh=(0.34, -0.44, 0.62), lfin=(-10, 70), lpalm=(-60, 10), lhand=(0.2, 1))
    k(2.20, hips=(-0.01, 0.0, -0.05), lh=(0.42, -0.36, 0.46), lfin=(-20, 60), lpalm=(-80, 20), lhand=(0.2, 1))
    k(0.60, lf=(0.09, -0.13, 0, 0, 14)).key(0.70, lf=(0.09, -0.26, 0.05, -4, 10)).key(0.80, lf=(0.09, -0.36, 0, 0, 8)).key(1.95, lf=(0.09, -0.36, 0, 0, 8)).key(2.12, lf=(0.09, -0.22, 0.05, 8, 12)).home(2.28, "lf")
    k(0.80, rf=(0.09, 0.15, 0, 10, 34)).key(1.80, rf=(0.09, 0.15, 0, 12, 34)).home(2.2, "rf")
    k(0.30, halo=(0, 1.0, 1)).key(0.50, halo=(0, 1.15, 1.05)).key(1.9, halo=(0, 1.15, 1.0)).key(2.5, halo=(0, 1.0, 1)).key(0.5, dust=1.0)
    s.home(2.75, "palm", "lh", "lfin", "lpalm", "lhand")
    s.home()

    def at(c, t):
        # every shot pushes the hand back a little
        kick = sum(math.exp(-(t - f) * 16) * smooth((t - f) / 0.02) for f in FIRE if t > f)
        c = add(c, lh=(0, 0.035 * kick, 0.012 * kick), chest=(-1.4 * kick, 0, 1.2 * kick), spine=(-0.8 * kick, 0, 0), lhand=(0.5 * kick, 0))

        def each(i, pos, q, z, home):
            n = VOLLEY.index(i)
            a = TAU * n / SHARDS + 0.9 * t
            ready = V((0.14 + 0.46 * math.sin(a), -0.86, 1.66 + 0.46 * math.cos(a)))
            sharp = SEEDS[i].normalized()
            q1 = turn((0, -1, 0), 260 * t) @ (halo_turn(i) @ (-sharp)).rotation_difference(V((0, -1, 0)))
            u = smooth((t - 0.34 - 0.022 * n) / 0.42)
            size = 0.62 / SLOT_K[ORDER.index(i)]
            if t < FIRE[n] + 0.2:
                pos, q, z = pos.lerp(ready, u), q.slerp(q1, u), z + (size - z) * u
                if t > FIRE[n]:
                    w = clamp((t - FIRE[n]) / 0.17, 0, 1)
                    pos = pos.lerp(AIM[n], w ** 1.6)
                    z *= 1 - smooth((w - 0.9) / 0.1)
                return pos, q, z
            # and grow back from the dust around his shoulders
            g = back_out((t - 1.95 - 0.055 * n) / 0.45) if t > 1.95 + 0.055 * n else 0
            return pos, q, z * g
        c["each"] = each
        return c
    return F.scored("ShardVolley", s, follow=False, extra=at)


def tide_pull():
    """III. Gezeitengriff: he strikes the ground, reaches out, and the tide obeys his hand."""
    L = 3.0
    s = action("TidePull", L, lag={})
    k = s.key
    up = lambda h, lean=0.0: tuple(V(BASE["at"]) + V((0.0, lean, h)))
    k(0.10, palm=1).key(0.34, palm=0)
    k(0.26, at=up(0.24, -0.06), blade=(-72, 82), hips=(-0.01, 0.02, 0.0), hipr=(-3, 0, 18), spine=(-4, 0, 2), chest=(-7, 0, 4), look=(0, 2, 0), lh=(0.40, 0.04, 0.10), lfin=(30, -30), lpalm=(-60, 30), lhand=(0.7, 0))
    k(0.36, at=up(0.25, -0.06), hips=(-0.01, 0.03, 0.0))
    k(0.46, at=up(0.0, -0.10), blade=(-72, 80), hips=(0.0, -0.05, -0.16), hipr=(9, 0, 6), spine=(7, 0, -4), chest=(8, 0, -8), look=(0, 4, 0), lh=(0.42, 0.02, 0.06), lfin=(20, -40), lpalm=(-60, 20), lhand=(0.5, 0.6))
    k(0.58, at=up(0.0, -0.10), hips=(0.0, -0.05, -0.15), hipr=(8, 0, 6), lh=(0.40, 0.0, 0.10))
    # reach out
    k(0.80, hips=(0.0, -0.10, -0.12), hipr=(7, 0, -14), spine=(5, 0, -10), chest=(6, 0, -14), look=(2, 5, 0), lh=(0.20, -0.72, 0.42), lfin=(-4, 22), lpalm=(0, -62), lhand=(0.9, 0))
    k(1.10, hips=(0.0, -0.08, -0.13), hipr=(5, 0, -12), spine=(3, 0, -9), chest=(3, 0, -12), look=(2, 5, 0), lh=(0.22, -0.66, 0.46), lfin=(-4, 30), lpalm=(-4, -40), lhand=(1.0, 0.05))
    k(1.52, hips=(-0.01, 0.0, -0.15), hipr=(1, 0, -4), spine=(-2, 0, -4), chest=(-4, 0, -4), look=(0, 5, 0), lh=(0.28, -0.56, 0.48), lfin=(-8, 40), lpalm=(-20, 0), lhand=(1.0, 0.25))
    # tear it down
    k(1.72, hips=(-0.02, 0.10, -0.22), hipr=(-3, 0, 26), spine=(-2, 0, 10), chest=(-3, 0, 14), look=(-12, 6, 0), lh=(0.44, -0.10, 0.12), lfin=(-6, 10), lpalm=(-80, 30), lhand=(0.4, 1))
    k(1.96, hips=(-0.02, 0.10, -0.21), hipr=(-2, 0, 25), spine=(-2, 0, 9), chest=(-3, 0, 12), look=(-10, 6, 0), lh=(0.45, -0.11, 0.13), lfin=(-6, 12), lpalm=(-80, 30), lhand=(0.4, 1))
    k(0.60, lf=(0.09, -0.13, 0, 0, 14)).key(0.70, lf=(0.09, -0.28, 0.05, -4, 10)).key(0.80, lf=(0.09, -0.38, 0, 0, 8)).key(1.56, lf=(0.09, -0.38, 0, 0, 8)).key(1.66, lf=(0.09, -0.24, 0.06, -6, 12)).key(1.76, lf=(0.09, -0.13, 0, 0, 16))
    k(0.80, rf=(0.09, 0.15, 0, 8, 34)).key(1.56, rf=(0.09, 0.15, 0, 0, 34)).key(1.72, rf=(0.12, 0.20, 0, 0, 38)).key(2.2, rf=(0.12, 0.20, 0, 0, 38)).home(2.5, "rf")
    k(0.5, halo=(0, 1, 1)).key(0.9, halo=(10, 1.18, 1.05)).key(1.5, halo=(40, 1.32, 1.1)).key(1.74, halo=(62, 0.86, 0.95)).key(2.1, halo=(40, 1.05, 1)).key(2.8, halo=(0, 1, 1))
    s.home(2.62, "palm")
    s.home()

    def at(c, t):
        q = smooth((t - 0.9) / 0.2) * (1 - smooth((t - 1.5) / 0.12))
        j = lambda f, a: q * a * (math.sin(t * f) + 0.6 * math.sin(t * f * 1.7 + 1))
        return add(c, lh=(j(61, 0.006), j(53, 0.005), j(47, 0.006)), chest=(j(43, 0.6), j(37, 0.4), 0), lfin=(j(59, 2), j(41, 2)))
    return F.scored("TidePull", s, follow=False, extra=at)


MOON_AT = V((0.0, -0.25, 4.15))
IMPACT = 3.42
CRASH = V((0.0, -2.45, 0.42))


def moonfall():
    """IV. Mondsturz: he rises, the moon becomes whole above him, and he brings it down."""
    L = 5.6
    s = action("Moonfall", L)
    k = s.key
    k(0.10, palm=1).key(0.36, palm=0)
    # gather, rise
    k(0.40, world=0, at=(-0.50, -0.46, 0.30), blade=(-74, 66), slide=-0.02, hips=(0, 0.04, -0.30), hipr=(20, 0, 6), spine=(12, 0, 0), chest=(12, 0, -4), look=(0, 0, 0), lh=(0.34, -0.36, 0.0), lfin=(-30, -30), lpalm=(-60, -40), lhand=(0.4, 0.8))
    k(0.48, hips=(0, 0.04, -0.32), hipr=(21, 0, 6), root=(0, 0, 0, 0), rest=True)
    k(0.78, root=(0, 0, 0.42, 0)).key(1.20, root=(0, 0, 0.86, 0)).key(1.80, root=(0, 0, 0.98, 0)).key(2.70, root=(0, 0, 1.04, 0)).key(3.10, root=(0, 0, 1.12, 0)).key(3.34, root=(0, -0.05, 0.86, 0)).key(3.62, root=(0, -0.06, 0.02, 0)).key(3.66, root=(0, -0.06, 0, 0), rest=True).key(5.0, root=(0, 0, 0, 0))
    k(0.84, hips=(0, 0, 0), hipr=(-4, 0, 4), spine=(-6, 0, 0), chest=(-8, 0, 0), look=(0, -8, 0), at=(-0.62, -0.18, 0.44), blade=(-96, 46), lh=(0.62, -0.16, 0.40), lfin=(80, 10), lpalm=(-20, 50), lhand=(0.7, 0))
    # arms wide, the pieces come together
    k(1.40, hips=(0, 0, 0), hipr=(-8, 0, 2), spine=(-9, 0, 0), chest=(-13, 0, 0), look=(0, -26, 0), at=(-0.66, -0.10, 0.62), blade=(-98, 40), lh=(0.66, -0.10, 0.70), lfin=(80, 36), lpalm=(-20, 60), lhand=(0.9, 0), slide=0.12)
    k(2.00, hips=(0, 0, 0), hipr=(-9, 0, 2), spine=(-10, 0, 0), chest=(-14, 0, 0), look=(0, -34, 0), at=(-0.62, -0.12, 0.78), blade=(-96, 50), lh=(0.52, -0.18, 1.02), lfin=(40, 74), lpalm=(-20, 40), lhand=(0.8, 0))
    # he takes hold of the moon: the glaive points at it
    k(2.66, hips=(0, 0, 0), hipr=(-12, 0, -4), spine=(-10, 0, -4), chest=(-14, 0, -8), look=(0, -30, 0), at=(-0.24, -0.08, 0.98), blade=(-30, 98), lh=(0.30, -0.24, 1.10), lfin=(10, 84), lpalm=(0, 60), lhand=(0.7, 0), both=0, **HIGH)
    k(2.84, both=0).key(2.98, both=1)
    k(3.08, hips=(0, 0.02, 0), hipr=(-15, 0, -8), spine=(-12, 0, -6), chest=(-15, 0, -10), look=(0, 6, 0), at=(-0.18, 0.02, 0.98), blade=(-12, 134), slide=0.12, gap=-0.40, **HIGH)
    k(3.20, hips=(0, -0.02, -0.02), hipr=(4, 0, -2), spine=(2, 0, 0), chest=(2, 0, -4), look=(0, 20, 0), at=(-0.12, -0.34, 0.92), blade=(-6, 84))
    k(3.30, hips=(0, -0.06, -0.08), hipr=(20, 0, 4), spine=(14, 0, 3), chest=(14, 0, 2), look=(0, 22, 0), at=(-0.06, -0.62, 0.50), blade=(-2, 14), **FRONT)
    k(3.42, hips=(0, -0.08, -0.12), hipr=(28, 0, 8), spine=(18, 0, 5), chest=(18, 0, 4), look=(0, 14, 0), at=(-0.02, -0.60, 0.20), blade=(2, -30), **FRONT)
    # lands on one knee
    k(3.66, hips=(0.0, -0.06, -0.42), hipr=(24, 0, 8), spine=(15, 0, 4), chest=(16, 0, 2), look=(0, 8, 0), at=(-0.10, -0.62, 0.22), blade=(-8, -14), **FRONT)
    k(3.78, hips=(0.0, -0.06, -0.50), hipr=(27, 0, 8), spine=(17, 0, 4), chest=(18, 0, 2), look=(0, 10, 0), at=(-0.12, -0.62, 0.16), blade=(-10, -12), **FRONT)
    k(4.24, hips=(0.0, -0.05, -0.47), hipr=(22, 0, 8), spine=(13, 0, 3), chest=(13, 0, 0), look=(0, 2, 0), at=(-0.16, -0.60, 0.18), blade=(-16, -6), **FRONT)
    k(4.40, both=1, slide=0.12, world=0).key(4.68, both=0)
    k(4.66, hips=(0.0, -0.02, -0.26), hipr=(8, 0, 10), spine=(6, 0, 0), chest=(6, 0, -2), look=(0, 4, 0), at=(-0.38, -0.48, 0.24), blade=(-52, 40), lh=(0.40, -0.36, 0.10), lfin=(0, -10), lpalm=(-60, 20), lhand=(0.4, 0.4))
    k(5.10, world=0).key(5.40, world=1)
    # legs
    k(0.44, lf=(0.09, -0.13, 0, 0, 14), rf=(0.09, 0.13, 0, 8, 32)).key(0.60, lf=(0.06, -0.06, 0, 46, 10), rf=(0.07, 0.10, 0, 50, 18))
    k(0.95, lf=(0.02, 0.06, 0.05, 48, 6), rf=(0.03, 0.26, 0.15, 62, 10)).key(2.0, lf=(0.02, 0.10, 0.04, 50, 6), rf=(0.03, 0.32, 0.18, 66, 10)).key(3.08, lf=(0.03, 0.16, 0.10, 56, 8), rf=(0.04, 0.44, 0.28, 78, 12))
    k(3.40, lf=(0.08, -0.26, 0.16, 6, 10), rf=(0.08, 0.36, 0.08, 40, 14)).key(3.64, lf=(0.10, -0.40, 0, 0, 10), rf=(0.07, 0.44, 0, 48, 12)).key(3.80, lf=(0.10, -0.40, 0, 0, 10), rf=(0.07, 0.44, 0, 56, 12)).key(4.34, lf=(0.10, -0.40, 0, 0, 10), rf=(0.07, 0.44, 0, 54, 12))
    k(4.62, rf=(0.10, 0.28, 0.05, 30, 24)).key(4.84, rf=(0.09, 0.13, 0, 0, 32)).key(4.66, lf=(0.10, -0.40, 0, 0, 10)).key(4.86, lf=(0.09, -0.26, 0.05, 6, 12)).key(5.04, lf=(0.09, -0.13, 0, 0, 14))
    # the fragments
    m = tuple(MOON_AT)
    k(0.5, halo=(0, 1, 1), gather=(0, *m, 1.5, 0), rest=True).key(1.1, halo=(90, 1.25, 1.05)).key(1.8, halo=(200, 1.3, 1.1))
    k(1.0, gather=(0.0, *m, 1.5, 0)).key(1.98, gather=(1, *m, 1.8, 200)).key(2.4, gather=(1, *m, 2.8, 245)).key(2.96, gather=(1, m[0], m[1] + 0.15, m[2] + 0.25, 3.25, 300)).key(3.10, gather=(1, m[0], m[1] + 0.2, m[2] + 0.3, 3.3, 312))
    k(3.28, gather=(1, 0, -1.25, 3.0, 3.25, 345)).key(IMPACT, gather=(1, *CRASH, 3.1, 385), rest=True).key(L, gather=(1, *CRASH, 3.1, 385))
    k(1.0, dust=1).key(1.7, dust=0.0).key(4.6, dust=0).key(5.4, dust=1)
    s.keys["halo"] = [x for x in s.keys["halo"] if x[0] < 3]
    k(3.0, halo=(360, 1.2, 1)).key(L, halo=(360, 1, 1))
    s.home(5.35, "palm")
    s.home(L, *[c for c in BASE if c not in ("halo", "gather", "palm")])
    rnd = random.Random(77)
    out = []
    for i in range(SHARDS):
        d = (CENTRES[i] * K).normalized()
        a = math.atan2(d.y - 0.05, d.x) if abs(d.x) + abs(d.y) > 0.2 else rnd.uniform(0, 6)
        out.append((V((math.cos(a), math.sin(a), 0)) * rnd.uniform(1.0, 1.7), rnd.uniform(2.6, 4.4), V((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))).normalized(), rnd.uniform(300, 620)))

    def at(c, t):
        def each(i, pos, q, z, home):
            if t < IMPACT:
                return pos, q, z
            u = t - IMPACT
            v, up, ax, w = out[i]
            z0 = z * 0.50
            # burst apart, roll to a stop
            drag = (1 - math.exp(-2.6 * u)) / 2.6
            r = 0.19 * z0
            h = pos.z + up * u - 4.9 * u * u
            t1 = (up + math.sqrt(up * up + 19.6 * max(pos.z - r, 0))) / 9.8
            if u > t1:
                v2 = 0.30 * (9.8 * t1 - up)
                u2 = u - t1
                h = r + max(v2 * u2 - 4.9 * u2 * u2, 0)
            spin = w * drag
            at_ = V((pos.x, pos.y, 0)) + v * drag * 2.2 + V((0, 0, h))
            qq = turn(ax, spin) @ q
            shrink = z + (z0 - z) * smooth(u / 0.08)
            # home again
            n = ORDER.index(i)
            back = smooth((t - 4.35 - 0.06 * n) / 0.75)
            if back > 0:
                hp, hq, hz = home
                arc = V(((0.9 if hp.x > 0 else -0.9) * math.sin(math.pi * back), 0.2, 0.8 * math.sin(math.pi * back)))
                at_, qq, shrink = at_.lerp(hp, back) + arc * (1 - back), qq.slerp(hq, back), shrink + (hz - shrink) * back
                if i == PALM_SHARD and c["palm"] > 0:
                    return pos if c["gather"][0] < 0.01 else at_, qq, shrink
            return at_, qq, shrink
        c["each"] = each
        return c
    return F.scored("Moonfall", s, extra=at, follow=False, wind=lambda t: (0, 1.5, 3.4 * smooth((t - 0.5) / 0.3) * (1 - smooth((t - 3.1) / 0.2)) + 1.5 * smooth((t - 3.2) / 0.1) * (1 - smooth((t - 3.6) / 0.1))))


def hit():
    s = action("Hit", 0.9, lag={})
    k = s.key
    k(0.03, palm=1).key(0.12, palm=0.0).key(0.45, palm=0)
    k(0.07, hips=(0.03, 0.12, -0.06), hipr=(-10, 5, 24), spine=(-10, 4, 6), chest=(-13, 5, 8), look=(22, -12, 9), world=1, at=tuple(V(BASE["at"]) + V((0.02, 0.10, 0.04))), blade=(-60, 76), lh=(0.52, -0.16, 0.30), lfin=(40, 20), lpalm=(-30, 40), lhand=(0.9, 0))
    k(0.18, hips=(0.03, 0.16, -0.10), hipr=(-7, 5, 26), spine=(-7, 4, 8), chest=(-9, 5, 9), look=(17, -2, 7), at=tuple(V(BASE["at"]) + V((0.02, 0.13, 0.03))), blade=(-60, 74), lh=(0.51, -0.06, 0.25), lfin=(46, 8), lpalm=(-40, 24))
    k(0.44, hips=(0.0, 0.06, -0.08), hipr=(4, 0, 14), spine=(5, 0, -4), chest=(6, 0, -5), look=(2, 4, 0), at=tuple(V(BASE["at"]) + V((0, 0.02, 0.0))), blade=(-70, 82), lh=(0.42, -0.26, 0.10), lfin=(20, -10), lpalm=(-50, 30), lhand=(0.5, 0.5))
    k(0.03, rf=(0.09, 0.13, 0, 0, 32)).key(0.12, rf=(0.09, 0.26, 0.05, 10, 34)).key(0.20, rf=(0.09, 0.34, 0, 4, 36)).key(0.48, rf=(0.09, 0.34, 0, 8, 36)).key(0.60, rf=(0.09, 0.23, 0.05, 14, 34)).home(0.72, "rf")
    k(0.10, lf=(0.09, -0.13, 0, -10, 14)).key(0.26, lf=(0.09, -0.13, 0, 0, 14))
    k(0.10, halo=(-10, 1.22, 1)).key(0.4, halo=(4, 0.96, 1))
    s.home()
    return F.scored("Hit", s, follow=False)


def death():
    """The core goes out, the moon falls from the sky piece by piece, last of all he falls himself."""
    L = 4.2
    s = action("Death", L, lag={})
    k = s.key
    k(0.05, palm=1).key(0.20, palm=0)
    k(0.10, hips=(0.03, 0.12, -0.08), hipr=(-12, 4, 22), spine=(-12, 4, 6), chest=(-15, 5, 8), look=(20, -16, 9), world=1, lh=(0.50, -0.16, 0.34), lfin=(30, 30), lpalm=(-40, 30), lhand=(0.9, 0), at=tuple(V(BASE["at"]) + V((0.02, 0.10, 0.03))), blade=(-60, 77))
    # hand on the failing core
    k(0.52, hips=(0.0, 0.08, -0.14), hipr=(6, 0, 10), spine=(12, 0, -2), chest=(14, 0, -4), look=(4, 22, 5), lh=(0.10, -0.30, 0.40), lfin=(-78, 20), lpalm=(-180, 0), lhand=(0.5, 0.2), at=tuple(V(BASE["at"]) + V((0.01, 0.02, 0.0))), blade=(-72, 83))
    k(1.10, hips=(0.0, 0.04, -0.52), hipr=(6, 0, 8), spine=(12, 0, -2), chest=(15, 0, -4), look=(2, 26, 5), lh=(0.10, -0.32, 0.38), lfin=(-78, 20), lpalm=(-180, 0), at=tuple(B0 + aim(-74, 82) * 0.98 - F.pelvis), blade=(-74, 82), slide=-0.06)
    k(1.22, hips=(0.0, 0.03, -0.49), hipr=(8, 0, 8), spine=(15, 0, -2), chest=(19, 0, -4), look=(2, 34, 5))
    k(1.90, hips=(0.0, 0.03, -0.505), hipr=(7, 2, 8), spine=(13, 2, -2), chest=(16, 2, -3), look=(4, 30, 8), lh=(0.12, -0.30, 0.34), at=tuple(B0 + aim(-76, 81) * 0.92 - F.pelvis), blade=(-76, 81), slide=-0.12)
    # the hand slips off the shaft
    k(1.98, hold=1).key(2.26, hold=0)
    k(2.00, rh=(-0.44, -0.36, 0.26), rfin=(-20, 0), rpalm=(70, -10)).key(2.34, rh=(-0.44, -0.34, -0.12), rfin=(-10, -40), rpalm=(60, -40)).key(2.66, rh=(-0.48, -0.74, -0.21), rfin=(-16, -4), rpalm=(0, -88))
    k(2.20, hips=(0.0, 0.0, -0.53), hipr=(16, 3, 8), spine=(14, 2, 2), chest=(16, 2, 0), look=(6, 40, 8), lh=(0.24, -0.40, 0.10), lfin=(-30, -30), lpalm=(-110, -40), lhand=(0.3, 0.2))
    k(2.62, hips=(0.02, -0.20, -0.82), hipr=(84, 4, 8), spine=(8, 0, 2), chest=(6, 0, 2), look=(24, 62, 8), lh=(0.44, -0.72, -0.20), lfin=(14, -4), lpalm=(0, -88), lhand=(0.3, 0.2))
    k(2.72, hips=(0.02, -0.22, -0.785), hipr=(88, 4, 8), spine=(4, 0, 2), chest=(3, 0, 2))
    k(2.86, hips=(0.02, -0.22, -0.80), hipr=(92, 4, 8), spine=(5, 0, 2), chest=(5, 0, 2), look=(30, 68, 8), lh=(0.44, -0.76, -0.27), rh=(-0.48, -0.78, -0.27), rest=True)
    k(0.10, rf=(0.09, 0.13, 0, 0, 32)).key(0.24, rf=(0.09, 0.26, 0.05, 14, 28)).key(0.38, rf=(0.08, 0.32, 0, 14, 24)).key(0.80, rf=(0.06, 0.37, 0, 54, 14)).key(1.10, rf=(0.05, 0.44, 0.0, 86, 10)).key(2.24, rf=(0.05, 0.44, 0, 88, 10)).key(2.68, rf=(0.07, 0.98, 0.14, 166, 16))
    k(0.44, lf=(0.09, -0.13, 0, 0, 14)).key(0.76, lf=(0.07, 0.08, 0.02, 42, 14)).key(1.10, lf=(0.05, 0.40, 0, 86, 10)).key(2.24, lf=(0.05, 0.40, 0, 88, 10)).key(2.68, lf=(0.07, 0.90, 0.15, 164, 20))
    k(0.12, halo=(-8, 1.2, 1)).key(0.6, halo=(0, 1.02, 1), dust=1).key(1.6, dust=0)
    rnd = random.Random(5)
    drop = {f: (0.72 + 0.17 * n + rnd.uniform(-0.03, 0.03), V((rnd.uniform(-0.25, 0.25), rnd.uniform(-0.05, 0.35), 0)), V((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))).normalized(), rnd.uniform(120, 260)) for n, f in enumerate((8, 7, 6, 4, 3, 2, 5, 1, 0))}
    homes = {}
    TOPPLE = 2.10

    def at(c, t):
        # the glaive stands for a moment without him, then topples to his right
        u = clamp((t - TOPPLE) / 0.62, 0, 1) ** 2.2
        pit = 81 - 80.2 * u
        if u >= 1:
            w = (t - TOPPLE - 0.62)
            pit = 0.8 + 5.5 * max(math.sin(min(w / 0.22, 1) * math.pi), 0)
        c["wblade"], c["wedge"] = (-76 - 22 * u, pit), 88 * smooth(u)
        c["wat"] = tuple(B0 + V((0, 0, 0.055 * u)) + aim(*c["wblade"]) * 1.04)

        def each(i, pos, q, z, home):
            t0, v, ax, w = drop[i]
            if i not in homes and t >= t0:
                homes[i] = (pos.copy(), q.copy())
            if t < t0:
                shake = 0.012 * smooth((t - t0 + 0.5) / 0.5)
                return pos + V((shake * math.sin(t * 60 + i), 0, shake * math.sin(t * 71 + i * 2))), q, z
            p0, q0 = homes[i]
            u_, r = t - t0, 0.075 * SLOT_K[ORDER.index(i)] + 0.02
            t1 = math.sqrt(2 * (p0.z - r) / 9.8)
            h, spin, go = p0.z - 4.9 * u_ * u_, u_, u_
            if u_ > t1:
                v2, u2 = 0.24 * 9.8 * t1, u_ - t1
                h = r + max(v2 * u2 - 4.9 * u2 * u2, 0)
                spin = t1 + (1 - math.exp(-3.2 * u2)) / 3.2
                go = spin
            return V((p0.x, p0.y, 0)) + v * go * 1.2 + V((0, 0, h)), turn(ax, w * spin) @ q0, z
        c["each"] = each
        return c
    return F.scored("Death", s, follow=False, extra=at, ground=True, loose=("Moon", "Halo", "Weapon"), wind=lambda t: (0, 0, -55 * smooth((t - 2.35) / 0.35)))  # the cape sinks onto him


def victory():
    """The glaive goes up, the moon turns once around him."""
    L = 3.6
    s = action("Victory", L, lag={})
    k = s.key
    k(0.10, palm=1).key(0.34, palm=0)
    k(0.34, hips=(-0.01, 0.03, -0.12), hipr=(10, 0, 16), spine=(6, 0, 0), chest=(6, 0, 0), look=(0, 14, 0), world=0, at=(-0.46, -0.32, 0.12), blade=(-74, 70), lh=(0.40, -0.32, 0.06), lfin=(0, -20), lpalm=(-80, 0), lhand=(0.3, 0.8))
    k(0.86, hips=(-0.01, -0.01, -0.01), hipr=(-4, 0, 14), spine=(-6, 0, 0), chest=(-11, 0, -4), look=(-10, -20, 0), at=(-0.40, -0.16, 0.98), blade=(-84, 78), slide=0.10, lh=(0.56, -0.12, 0.20), lfin=(40, -20), lpalm=(-30, 40), lhand=(0.9, 0), polr=(-0.9, 0.1, -0.2))
    k(1.02, at=(-0.40, -0.16, 1.00), blade=(-84, 80))
    k(2.10, hips=(-0.01, 0.0, -0.01), hipr=(-5, 0, 14), spine=(-6, 0, 0), chest=(-12, 0, -4), look=(4, -22, 0), at=(-0.40, -0.14, 1.01), blade=(-84, 82), lh=(0.58, -0.10, 0.24), lfin=(40, -14), lpalm=(-30, 44), lhand=(0.9, 0), polr=(-0.9, 0.1, -0.2), slide=0.10)
    k(2.62, at=(-0.48, -0.30, 0.34), blade=(-76, 82), hips=(-0.01, 0.0, -0.02), chest=(-6, 0, -5), look=(0, 0, 0), world=0)
    k(2.94, at=tuple(V(BASE["at"]) + V((0, 0, 0.03))), world=1, slide=0.15, blade=UPRIGHT)
    k(3.02, at=BASE["at"], hips=(-0.015, 0, -0.06), look=(0, 8, 0))
    k(0.40, halo=(0, 1, 1)).key(1.10, halo=(110, 1.16, 1.08)).key(2.0, halo=(300, 1.16, 1.08)).key(2.7, halo=(360, 1, 1), rest=True).key(L, halo=(360, 1, 1))
    s.home(3.2, "palm")
    s.home(L, *[c for c in BASE if c not in ("halo", "palm")])
    return F.scored("Victory", s, follow=False)


def springs():
    """Cape, tabard and skirts follow through and stay clear of the legs."""
    out = []
    th = lambda sd, a, b: (f"{sd}UpLeg", a, b)
    for sd, s in SIDES:
        out.append(Spring([f"{sd}Tasset1"], stiff=0.42, damp=0.52, gravity=0.0, avoid=[th(sd, 0.140, 0.150)], side=(0.3 * s, -1, 0.4), floor=0.015))
        out.append(Spring([f"{sd}Tasset2"], stiff=0.42, damp=0.52, gravity=0.0, avoid=[th(sd, 0.140, 0.150)], side=(s, -0.2, 0.4), floor=0.015))
        out.append(Spring([f"{sd}SkirtBack{i}" for i in (1, 2, 3)], stiff=0.13, damp=0.70, gravity=0.45, soften=0.88, floor=0.02, lay=True, bend=40, sail=0.35, avoid=[th(sd, 0.145, 0.125), (f"{sd}Leg", 0.12, 0.10)], side=(0, 1, 0.45)))
    out.append(Spring([f"Tabard{i}" for i in (1, 2, 3, 4)], stiff=0.13, damp=0.66, gravity=0.62, soften=0.92, floor=0.03, lay=True, bend=42, sail=0.10, avoid=[th("Left", 0.16, 0.16), th("Right", 0.16, 0.16), ("LeftLeg", 0.15, 0.11), ("RightLeg", 0.15, 0.11)], side=(0, -1, 0.45)))
    for c, k in CAPE_X.items():
        legs = [(f"{sd}{b}", a, z) for sd, s in SIDES if k in (0, s) for b, a, z in (("UpLeg", 0.22, 0.21), ("Leg", 0.21, 0.19))]
        out.append(Spring([f"Cape{c}{i}" for i in (1, 2, 3, 4)], stiff=0.07, damp=0.76, gravity=0.42, soften=0.90, floor=0.06, lay=True, bend=30, sail=1.0, behind=("Chest", 0.10), avoid=legs, side=(0.15 * k, 1, 0.35)))
    return out


def build():
    r = rig()
    ms = meshes(r)
    for m in ms:
        m.scale(K)
    r.scaled(K)
    todo = (idle, walk, charge, retreat, moon_cleave, shard_volley, tide_pull, moonfall, hit, victory, death)
    if "CLIPS" in os.environ:
        names = os.environ["CLIPS"].lower().split(",")
        todo = [f for f in todo if f.__name__.replace("_", "") in names]
    clips = [apose(), *[f() for f in todo]]
    if "CHECK" in os.environ:
        F.strain(clips, skip=("Weapon", "Moon", "Halo"))
    return dict(meshes=ms, rig=r, clips=clips, springs=springs(), options=dict(gradient=0.06, whole_facets=True, ao_inset=0.22, ao_floor={"cloth": 0.5}, apart=("Weapon", "Halo", *[f"Moon{i+1}" for i in range(SHARDS)])),
                sheet=[("rest", 0, 0), ("rest", 90, 0), ("rest", 180, 0), ("rest", 32, 8)])
