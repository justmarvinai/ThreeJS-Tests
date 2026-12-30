"""Jost, der Scheuchenmann: common hero, designed here (no reference picture).

When the war came he took the sack off the scarecrow's head, so that nobody can see how afraid he is.
A farmer with what a farm has: a pitchfork, the lid of a barrel, a sack, a straw hat. The one piece
of armour is the shoulder of a fallen knight, far too big for him and tied on with rope.

Unit while modelling: centimetres, `K` turns them into metres. X = his left, -Y = front, Z = up.
The bind pose is an A-pose. Weapon space (s, e, f): s along the shaft towards the prongs with 0 in the
right fist, e in the plane of the prongs, f across. Shield space: s along its grip (up when he holds
it), e towards the enemy, f across.
"""
import math
import os
import random

from kit import *
from kit.armor import *
from kit.fighter import *
from kit.parts import *

K = 0.01

SACK, SACKL, SACKD = "#a88f63", "#bda679", "#85704b"
JERK, JERKL, JERKD = "#626b72", "#717a80", "#4b535a"
STRAW, STRAWL, STRAWD = "#bb9850", "#ccae6e", "#92753f"
LINEN, LINENL, LINEND = "#b3a78c", "#c6bba2", "#8c8169"
LEA, LEAL, LEAD = "#6b4c37", "#7d5c44", "#483225"
TRO, TROL, TROD = "#6e5e4b", "#7f6e59", "#534636"
SKIN, SKINL, SKIND = "#a27859", "#b08767", "#836049"
IR, IRL, IRD, IRX = "#54575c", "#6f7378", "#3b3d42", "#1d1e21"
RIM = "#9a9da2"
STEEL, STEELL, STEELD, EDGE = "#566275", "#6b788c", "#434d5e", "#929eaf"  # the knight's colours
RUST = "#7a5a45"
ASH, ASHL, ASHD = "#8d6f4b", "#a4845b", "#6d5439"
PLANK = ("#7d6549", "#8c7356", "#6d573f", "#836b50", "#75604a", "#8a7051")
RED, REDL, REDD = "#93483b", "#a85a4a", "#6e352c"
ROPE, ROPED = "#bda87a", "#6f5d3e"
CROW, CHALK = "#29282d", "#c8c2b1"
EARTH, EARTHL, EARTHD = "#5b4432", "#6f553f", "#443225"
VOID = "#15100c"
PALE, WARM = "#e6dfd0", "#efe0c0"

S = Maker(pale=PALE, warm=WARM, wall=IRX, gold=(IR, IRL, IRD), iron=(IR, IRL, IRD, RIM), strap=(LEA, LEAD), wood=(ASH, ASHL, ASHD))
SIDES = (("Left", 1), ("Right", -1))


def rope(path, r=1.0, cols=(ROPE, ROPED), closed=False, turn_=0.8, sides=4, taper=False):
    """Twisted cord: the corners of its section wander around it, light and dark strands take turns."""
    pts_ = [V(p) for p in path]
    n = len(pts_)
    ends = lambda i: (pts_[(i + 1) % n] - pts_[i - 1]).normalized() if closed else (pts_[min(i + 1, n - 1)] - pts_[max(i - 1, 0)]).normalized()
    s = ends(0).orthogonal().normalized()
    last, rings = ends(0), []
    for i, p in enumerate(pts_):
        t = ends(i)
        s = last.rotation_difference(t) @ s
        s = (s - t * s.dot(t)).normalized()
        last = t
        u = t.cross(s)
        k = r * (1.12 if i % 2 else 0.92) * (1 - 0.5 * i / n if taper else 1)
        rings.append([p + (s * math.cos(a) + u * math.sin(a)) * k for a in (TAU * q / sides + turn_ * i for q in range(sides))])
    m = loft(rings, cols[0], "cloth", closed=closed, jit=0.05)
    for i in range(len(m.f)):
        m.col[i] = cols[(i // sides + i % sides) % 2]
    return m


def mend(tree, c, w, h, o, d, col, lift=0.5, turn=0.0, thread="#d9cda9"):
    """A patch that lies on top of whatever it covers: nine points on the surface and its stitches."""
    co, si = math.cos(rad(turn)), math.sin(rad(turn))
    at = lambda x, y: (c[0] + x * w * co - y * h * si, c[1] + x * w * si + y * h * co)
    d = V(d).normalized()
    s = d.cross(V((0, 0, 1))).normalized()
    u = s.cross(d)
    jag = ((-0.50, -0.46), (0.02, -0.52), (0.48, -0.5)), ((-0.47, 0.03), (0, 0), (0.52, -0.02)), ((-0.46, 0.5), (0.0, 0.47), (0.5, 0.48))
    m = grid([[snap(tree, V(o) + s * at(*q)[0] + u * at(*q)[1], d, lift) for q in row] for row in jag], lambda i, j: mix(col, "#000000", 0.10 * ((i + j) % 2)), "cloth").facing(V(o) + d * 1000)
    m.shell(0.4, mix(col, "#000000", 0.35), col)
    q = [at(*k) for k in (jag[0][0], jag[0][1], jag[0][2], jag[1][2], jag[2][2], jag[2][1], jag[2][0], jag[1][0])]
    return m.join(S.stitches(tree, q + q[:1], o, d, gap=2.0, size=1.5, width=0.42, col=thread, lift=lift + 0.12))


def noisy(rings, amp, seed):
    """Hand-made things are uneven: move the points of rings, not their seams."""
    rnd = random.Random(seed)
    return [[p + V([rnd.uniform(-amp, amp) for _ in range(3)]) for p in r] for r in rings]


# ------------------------------------------------------------------ skeleton
SH = P(20.5, 1.0, 146.5)
ARM = Arm(SH, 50, 29, 57, 0.228)
AP, HP, W = ARM.at, ARM.hand, ARM.weapon
EA, EH = ARM.along, ARM.out
GRIP_R = V((-ARM.grip.x, ARM.grip.y, ARM.grip.z))
PELVIS_Z = 95.0
BUTT, NECK_S, TIP_S = -72.0, 70.0, 118.0        # fork: end of the shaft, where the prongs part, their points
LID, LID_E = 34.0, 7.0                          # barrel lid: radius, distance of its back from the fist
HAT = P(0, -1.0, 178.0)
CLOD_K, CLOD_AT = 0.30, P(0, 1, 120)            # the clod of earth hides in his chest, this small
KG_SH, KG_K = (103, 3, 199), 0.2197 * 1.18          # shoulder of the Kestrel Guard in the units of its build.py, and how much too big it is
APRON = [P(0, -14.6, 96), P(0, -17.0, 82), P(0, -18.4, 67), P(0, -19.0, 51)]


def rig():
    r = humanoid(dict(
        hips=P(0, 1, PELVIS_Z), spine=P(0, 1.5, 107), chest=P(0, 2, 121), neck=P(0, 0, 151), head=P(0, -1.5, 159), top=P(0, -2, 183),
        shoulder=P(6, 2, 147), arm=SH, elbow=AP(29, 0, 0), wrist=AP(57, 0, 0), fingers=HP(65, 0, 0),
        leg=P(10, 1, 91), knee=P(12.5, 0, 50.5), ankle=P(14.5, 2.0, 11), toe=P(17, -12.5, 3), toeEnd=P(18.6, -26, 3),
    ))
    ARM.bones(r)
    r.heel_y = 0.0 + 10.6
    r.add("RightPauldron", P(-17, 2, 152), P(-33, 2, 146), "RightShoulder")
    for sd, s in SIDES:
        m = lambda p: V((p.x * s, p.y, p.z))
        r.add(f"{sd}FlapFront", m(P(11, -11, 93)), m(P(14, -14.5, 71)), "Hips")
        r.add(f"{sd}FlapBack", m(P(11, 13.5, 93)), m(P(13.5, 17, 69)), "Hips")
    r.chain("Apron", APRON, "Hips")
    r.chain("RopeEnd", [P(-7.5, -17, 96), P(-8.2, -19.5, 82), P(-8.6, -20.5, 69)], "Hips")
    r.add("Sickle", P(-20.5, 6, 95), P(-21.5, 7, 72), "Hips")
    r.add("Pouch", P(16.5, -11, 95), P(18, -13, 83), "Hips")
    r.add("Hat", HAT, HAT + V((0, 0, 14)), "Head")
    r.add("Eyes", P(0, -9, 171), P(0, -14, 171), "Head")
    r.add("Weapon", GRIP_R, GRIP_R + V((0, -10, 0)), "RightHand")
    r.add("WeaponTip", W(TIP_S - 4, 12, 0), W(TIP_S - 4, 12, 0) + V((0, -4, 0)), "Weapon")
    r.add("WeaponBase", W(TIP_S - 4, -12, 0), W(TIP_S - 4, -12, 0) + V((0, -4, 0)), "Weapon")
    rag = W(NECK_S - 9, 0, 0)
    r.chain("Rag", [rag, rag + V((0, 0, -11)), rag + V((0, 0, -23))], "Weapon")
    r.add("Offhand", ARM.grip, ARM.grip + V((0, -10, 0)), "LeftHand")
    c = ARM.grip + EA * (LID_E + 3)
    r.add("Lid", c, c + EA * 6, "Offhand")
    r.add("Clod", CLOD_AT, CLOD_AT + V((0, 0, 5)), "Root")
    r.add("Divot", P(0, 1, 106), P(0, 1, 110), "Root")
    return r


# ------------------------------------------------------------------ head: the sack of the scarecrow
HY = -1.6


def head(r):
    out = []
    ang = [0, 13, 25, 38, 60, 92, 128, 180, 232, 268, 300, 322, 335, 347]
    # z, half width, front, back
    rows = [(156.8, 7.2, 7.4, 7.4), (160.2, 9.8, 10.8, 9.6), (164.4, 11.4, 12.6, 11.2), (168.4, 11.5, 12.2, 11.6), (173.4, 11.2, 12.1, 11.7), (178.0, 10.7, 11.6, 11.3), (183.0, 8.6, 9.2, 9.2)]
    # the holes for the eyes: their outer corners hang, he is worried
    low = {13: 0.7, 25: -0.2, 38: -0.5, 322: -0.9, 335: -0.6, 347: 0.5}
    top = {13: 0.6, 25: 0.6, 38: -1.6, 322: -1.2, 335: 1.2, 347: 1.0}
    rnd = random.Random(5)

    def pt(i, a):
        z, w_, f_, b_ = rows[i]
        c = math.cos(rad(a))
        k = 1.0
        if i == 0:
            k = 1.05 if (ang.index(a) % 2) else 0.93  # gathered by the rope
        if i == 1:
            k = 1.03 if (ang.index(a) % 2) else 0.97
        if a == 0:  # the nose pushes the cloth out
            f_ += (0, 0.3, 0.8, 2.2, 0.5, 0, 0)[i]
        z += low.get(a, 0) if i == 3 else top.get(a, 0) if i == 4 else 0
        j = 0.28 if i not in (3, 4) else 0.1
        return P(w_ * k * math.sin(rad(a)) + rnd.uniform(-j, j), HY - (f_ if c > 0 else b_) * k * c + rnd.uniform(-j, j), z + rnd.uniform(-j, j))
    pg = [[pt(i, a) for a in ang] for i in range(len(rows))]
    pg = [q + q[:1] for q in pg]
    paint = lambda i, j: SACKD if i == 0 else (SACK, SACKL, SACK, SACKD, SACK)[(i * 3 + j * 2) % 5]
    holes = {(3, 1), (3, 2), (3, 11), (3, 12)}
    o = P(0, HY, 170)
    whole = grid(pg, paint, "cloth", 0.05).facing(o)
    tree = whole.bvh()
    m = S.finish(grid(pg, paint, "cloth", 0.05, skip=holes).facing(o), 0.8, 0.2, 0.30, 11, wall=SACKD, inner=VOID, to="#fff4dc", golden=False, tight=True)
    out.append(m)
    cap = loft([[P(q.x, q.y, q.z) for q in pg[-1][:-1]], [P(0.5 * q.x, HY + 0.5 * (q.y - HY), 185.5) for q in pg[-1][:-1]]], SACK, "cloth", cap=(False, True), jit=0.05)
    out.append(cap)
    out.append(loft([oval(z, 9.9 * k, 10.2 * k, 10.2 * k, 8, y=HY) for z, k in ((157, 0.62), (163, 0.93), (173, 0.98), (182, 0.7))], VOID, "cloth", jit=0))
    # tired, wary eyes in the shadow of the sack: little white, a wide dark iris, a heavy lid that
    # cuts off the top and sinks towards the nose. The eyes wander on their own, the lids stay
    for s, k in ((1, 1.0), (-1, 1.04)):
        c = P(s * 4.7, HY - 9.2, 170.2 + 0.1 * s)
        d = V((s * 0.26, -1, 0.0)).normalized()
        u = V((0, 0, 1))
        sd = d.cross(u).normalized() * s  # towards the nose
        sd = sd if sd.x * s < 0 else -sd
        rg = lambda rr, h, n=8, up=0.70, lo=0.66: [c + d * h + (sd * math.cos(a) + u * math.sin(a) * (up if math.sin(a) > 0 else lo)) * rr * k for a in (TAU * i / n for i in range(n))]
        out.append(loft([rg(1.80, -0.6), rg(1.62, 0.0), rg(1.0, 0.22)], "#7b705a", "eye", cols=["#574d3b", "#938669"], cap=(False, True), jit=0.03).bind("Eyes"))
        out.append(loft([rg(1.02, 0.18, 7, 0.95, 0.95), rg(0.88, 0.34, 7, 0.95, 0.95)], "#3b2a1d", "eye", cap=(False, True), jit=0).bind("Eyes"))
        out.append(loft([rg(0.46, 0.32, 5, 1, 1), rg(0.40, 0.42, 5, 1, 1)], "#0d0906", "eye", cap=(False, True), jit=0).bind("Eyes"))
        q = lambda x, z, h: c + d * h + sd * x + u * z
        lid_ = grid([[q(-2.5, 2.6, 0.2), q(0, 2.6, 0.6), q(2.5, 2.6, 0.2)], [q(-2.5, 0.62, 0.45), q(0, 0.40, 0.95), q(2.5, -0.12, 0.45)], [q(-2.5, 0.45, -0.3), q(0, 0.23, -0.1), q(2.5, -0.29, -0.3)]], lambda i, j: ("#5d4d36", "#2f2619")[i], "cloth", 0.04)
        out.append(lid_.facing(c - d * 6 + u * 1.2).bind("Head"))
    front = V((0, 1, 0))
    fo = P(0, -60, 170)
    thread, dark_ = "#e0d2ae", "#33251a"
    # crooked mouth, sewn shut
    line = [(-5.6, -6.2), (-2.6, -7.0), (0.6, -6.5), (3.6, -7.3), (6.2, -5.4)]
    out.append(stroke(tree, line, 0.95, fo, front, lift=0.22, col=VOID, mat="cloth", step=1.6, thick=0.2))
    out.append(S.stitches(tree, line, fo, front, gap=1.95, size=2.7, width=0.5, col=dark_, lift=0.42))
    # seam over the skull and a mend beside the eye
    seam = [(-1.6, 11.5), (-2.4, 7.4), (-1.5, 4.6)]
    out.append(stroke(tree, seam, 0.4, fo, front, lift=0.2, col=SACKD, mat="cloth", step=1.6, thick=0.2, taper=False))
    out.append(S.stitches(tree, seam, fo, front, gap=1.6, size=1.9, width=0.4, col=thread, lift=0.36))
    so = P(60, -34, 170)
    out.append(mend(tree, (0.4, -4.6), 6.4, 5.4, so, P(0, HY, 170) - so, "#8d7a58", 0.4, 11, thread))
    for m in out:
        if not any(m.w):
            m.bind("Head")
    # below the rope the cloth falls onto the shoulders, its hem is only torn off
    n = 12
    rnd = random.Random(9)
    jag = [rnd.uniform(-1.6, 1.8) for _ in range(n)]
    ringz = []
    for z, rx, f_, b_, wob in ((157.4, 7.4, 7.4, 7.6, 0.06), (154.2, 11.4, 10.2, 10.6, 0.06), (150.2, 16.6, 12.8, 13.6, 0.05), (146.2, 20.6, 14.6, 15.8, 0.05)):
        row = []
        for i in range(n):
            t = TAU * i / n
            k = 1 + wob * (1 if i % 2 else -1)
            c = math.cos(t)
            dz = jag[i] * (z < 147) - (1.8 * abs(math.sin(t)) ** 2 if z < 151 else 0) * -0.4
            row.append(P(rx * k * math.sin(t), HY + 1.2 * (157.4 - z) / 11 - (f_ if c > 0 else b_) * k * c, z + dz))
        ringz.append(row + row[:1])
    skirt = S.finish(grid(ringz, lambda i, j: (SACK, SACKL, SACKD)[(i + 2 * j) % 3] if i < 2 else (SACKD, SACK)[j % 2], "cloth", 0.03).facing(P(0, HY, 146)), 0.6, 0.18, 0.24, 14, SACKD, SACKD, "#fff4dc", golden=False, tight=True)
    out.append(skirt.bind(blend(lambda q: {"Chest": 1.0}, lambda q: {"Neck": 0.7, "Head": 0.3}, lambda q: (q.z - 149) / 8)))
    neck_ = [P(8.5 * math.sin(TAU * i / 12), HY - 8.6 * math.cos(TAU * i / 12), 157.0 + 0.4 * math.sin(i * 2.1)) for i in range(12)]
    w = lambda q: {"Neck": 0.7, "Head": 0.3}
    out.append(rope(neck_, 1.2, closed=True).bind(w))
    out.append(rope([p + V((0, 0, -1.9)) for p in neck_], 1.1, closed=True).bind(w))
    kn = P(3.4, HY - 9.4, 156.2)
    out.append(mottle(ico(1.9, 1, ROPE, "cloth").scale(1.2, 0.8, 1).noise(0.2, 2), (ROPE, ROPED), 3).move(kn).bind(w))
    for dx, l in ((1.4, 9.0), (-0.9, 6.4)):
        out.append(rope([kn, kn + V((dx * 0.6, -1.6, -2.4)), kn + V((dx * 1.2, -2.2, -l * 0.6)), kn + V((dx * 1.5, -2.0, -l))], 0.78, sides=3).bind("Chest"))
    # straw that finds its way out
    rnd = random.Random(4)
    spots = []
    for i in range(15):
        t = TAU * (i + rnd.uniform(-0.4, 0.4)) / 15
        c = math.cos(t)
        p = P(15.5 * math.sin(t), HY + 1 - (12.2 if c > 0 else 13) * c, 149.4)
        spots.append((p, (math.sin(t), -c * 0.9, -0.55 + 0.5 * abs(math.sin(t)))))
    out.append(S.tufts(spots, 7.4, 0.55, (STRAW, STRAWL, STRAWD), "foliage", 6, 0.5, 3, 0.5).bind("Chest"))
    return out


def hat(r):
    """Wide straw hat: sat on, rained on, bitten by a goat. He wears it pushed back a little."""
    out = []
    n = 20
    rnd = random.Random(21)
    wave = [1.4 * math.sin(TAU * i / n * 2 + 0.7) + 0.9 * math.sin(TAU * i / n * 3 + 2) + rnd.uniform(-0.5, 0.5) for i in range(n)]
    frz = [rnd.uniform(-1.3, 1.2) for _ in range(n)]
    rows = []
    for r_, z, wv in ((11.6, 0.2, 0.0), (17.5, -0.7, 0.35), (24.0, -2.3, 0.9), (29.8, -4.6, 1.5)):
        row = []
        for i in range(n):
            t = TAU * i / n
            c, s = math.cos(t), math.sin(t)
            lift = wave[i] * wv + (3.4 * max(c, 0) ** 2 - 0.6 * abs(s)) * (r_ - 11.6) / 14  # the front stands up, one sees his eyes
            k = 1 + (frz[i] / 30 if r_ > 29 else 0)
            row.append(P(r_ * k * s, -r_ * k * 0.97 * c, z + lift))
        rows.append(row + row[:1])
    bite = {(2, 3), (2, 4)}
    weave = lambda i, j: (STRAW, STRAWL, STRAW, STRAWD)[(j + 2 * i) % 4]
    brim = grid(rows, weave, "foliage", 0.07, skip=bite).facing(P(0, 0, -60))
    out.append(S.finish(brim, 0.8, 0.16, 0.26, 16, STRAWD, "#a8853f", "#fff3cf", golden=False))
    # crown: dented on one side
    def ringc(z, r_, k=0.0):
        q = []
        for i in range(12):
            t = TAU * (i + 0.5) / 12
            dent = k * max(math.cos(t - 0.9), 0) ** 2
            q.append(P(r_ * math.sin(t) * (1 - 0.14 * dent / 3), -r_ * 1.02 * math.cos(t) * (1 - 0.14 * dent / 3), z - dent))
        return q
    crown = loft([ringc(-0.4, 12.2), ringc(5, 11.8, 0.3), ringc(9.4, 10.4, 1.6), ringc(12.6, 7.0, 3.0), ringc(12.9, 2.6, 2.6)], STRAW, "foliage", cap=(False, True), jit=0.07)
    for f in range(len(crown.f)):
        crown.col[f] = (STRAWL, STRAW, STRAWD, STRAW)[(f + f // 12 * 2) % 4]
    out.append(crown.outward().bevel(0.2, 1, angle=18, edge_light=0.26, edge_to="#fff3cf", convex=True, recalc=False))
    # its inside: he loses the hat when he dies, then one looks into it
    lining = loft([ringc(-0.5, 11.9), ringc(8.4, 10.1, 1.4), ringc(12.0, 5.4, 2.8)], STRAWD, "foliage", cap=(False, True), jit=0.10)
    lining.facing(P(0, 0, 1))
    lining.f = [tuple(reversed(q)) for q in lining.f]
    out.append(lining)
    # band of an old red shirt
    band = S.soft([ringc(0.2, 12.6), ringc(0.7, 13.1), ringc(3.8, 12.8), ringc(4.4, 11.9)], [REDD, RED, REDL], "cloth", 89, 0.16, 0.2, cap=(False, False))
    out.append(band)
    k = P(-12.6, 4.0, 2.4)
    out.append(mottle(ico(1.7, 1, RED, "cloth").scale(0.8, 1.1, 1.1), (RED, REDL), 2).move(k))
    for a, l in ((0.5, 9), (-0.2, 6.5)):
        q = [k, k + V((-2.2, 2.0 + a, -0.6)), k + V((-4.4, 4.6 + 2 * a, -2.6)), k + V((-5.6, l, -4.6))]
        m = grid([[p + V((0, 0, 1.3 - 0.1 * i)), p + V((-0.4, 0, -1.3))] for i, p in enumerate(q)], lambda i, j: (RED, REDL, RED)[i], "cloth")
        out.append(S.finish(m.facing(k + V((5, 0, 0))), 0.4, 0.1, 0.2, 14, REDD, REDD, golden=False))
    # the feather of a crow that was not afraid of him
    fp = [(0, 0), (1.5, 3), (2.2, 8), (1.9, 13), (0.5, 17.5), (-1.0, 13.5), (-1.5, 8), (-1.1, 3)]
    f = plate(fp, 0.35, CROW, "hair")
    f = f.bevel(0.14, 1, edge_light=0.3, edge_to="#8c93a6").map(lambda v: V((v.x, v.y + 0.012 * v.z ** 2, v.z)))
    out.append(f.rot(x=-14, y=-30, z=62).move(-12.2, -3.2, 2.6))
    # frayed edge
    spots = []
    for i in range(22):
        t = TAU * (i + rnd.uniform(-0.45, 0.45)) / 22
        j = t / TAU * n
        a, b = rows[-1][int(j) % n], rows[-1][(int(j) + 1) % n]
        if 2.9 < j < 5.1:
            a, b = rows[2][int(j)], rows[2][int(j) + 1]
        p = a.lerp(b, j % 1)
        spots.append((p * 0.97, (math.sin(t), -math.cos(t), rnd.uniform(-0.35, 0.15))))
    out.append(S.tufts(spots, 4.8, 0.5, (STRAW, STRAWL, STRAWD), "foliage", 8, 0.2, 3, 0.4))
    out.append(S.tufts([(P(4 + i, -8 + i * 0.7, 9.5), (0.5, -0.5, 0.8)) for i in range(3)], 5.0, 0.45, (STRAWL, STRAWD), "foliage", 5, 0.2, 3, 0.5))
    return [m.rot(x=-9, y=3, z=0).move(HAT).bind("Hat") for m in out]


# ------------------------------------------------------------------ trunk
TUBES = 12


def quilt(z, rx, front, back, y=1.0, deep=1.15, wide=0.15):
    """Section of a quilted coat: flat tubes with a seam between them; each tube is seam, light edge, face, seam."""
    out = []
    for i in range(TUBES):
        for u, d in ((0.0, -deep), (wide, 0.0), (wide + 0.09, 0.12), (1 - wide, 0.0)):
            t = TAU * (i + u) / TUBES
            c, s = math.cos(t), math.sin(t)
            k = 1 + d / rx
            out.append(P(rx * k * s, y - (front if c > 0 else back) * k * c, z))
    return out


def torso(r):
    out = []
    w = r.along(["Hips", "Spine", "Chest"], [6, 7])
    prof = [(92.5, 17.6, 13.2, 13.4), (98.5, 16.4, 12.4, 12.2), (108, 17.6, 13.5, 12.8), (122, 20.0, 14.5, 14.5), (138, 21.6, 13.4, 14.9), (148.0, 16.0, 10.2, 12.2), (151.5, 10.6, 8.2, 9.4)]
    rings = noisy([quilt(*q) for q in prof], 0.14, 3)
    m = loft(rings, JERK, "cloth", jit=0.04)
    n = TUBES * 4
    rnd = random.Random(8)
    tone = [rnd.choice((JERK, JERK, JERKL)) for _ in range(TUBES)]
    for j in range(len(prof) - 1):
        for i in range(n):
            m.col[j * n + i] = (JERKD, mix(JERKL, "#dfe6ea", 0.2), tone[i // 4], JERKD)[i % 4]
    front = loft([quilt(*q, deep=0.0) for q in prof], JERK, "cloth").outward()  # without its seams: what lies on the coat follows this
    tree = front.bvh()
    out.append(m.outward().bind(w))
    d, o = V((0, 1, 0)), P(0, -60, 120)
    # opening: overlapping edge with wooden toggles, one is missing
    edge_ = [(1.6, 30.0), (2.4, 18), (2.2, 6), (1.2, -8), (1.6, -21)]
    out.append(stroke(tree, edge_, 3.4, o, d, lift=0.55, col=JERKD, mat="cloth", taper=False, step=4, thick=0.6).bind(w))
    out.append(stroke(tree, [(x - 1.6, y) for x, y in edge_], 0.7, o, d, lift=0.62, col=JERKL, mat="cloth", taper=False, step=4, thick=0.6).bind(w))
    for y in (20.5, 11.0, -8.4):
        c = snap(tree, P(2.6, -60, 120 + y), d, 1.5)
        t = tube([c + V((x, 0, 0)) for x in (-2.7, -1.9, 1.9, 2.7)], [0.5, 1.05, 1.05, 0.5], 5, ASHL, "wood", up=(0, 1, 0), jit=0.08)
        out.append(t.rot(y=8, about=c).bind(w))
        for s in (1, -1):
            out.append(rope([c + V((0, 0.2, 0)), c + V((s * 2.4, 0.5, 0.5 * s)), c + V((s * 5.0, 1.5, 0.2))], 0.45, (LINEN, LINEND), sides=3).bind(w))
    c = snap(tree, P(2.6, -60, 121.2), d, 0.6)
    out.append(rope([c, c + V((0.6, -0.8, -1.4)), c + V((0.2, -0.9, -3.4))], 0.36, (LINEN, LINEND)).bind(w))  # torn thread
    # mends: one in front, a large one on the back
    out.append(mend(tree, (10.0, 0.6), 8.4, 9.0, P(4, -60, 112), (-0.06, 1, 0), "#7a6a4c", 0.45, -7).bind(w))
    out.append(mend(tree, (3.0, 2.0), 12.5, 10.5, P(0, 60, 126), (0, -1, 0), RED, 0.45, 8).bind(w))
    # straw between two toggles
    out.append(S.tufts([(snap(tree, P(1.2, -60, 116.4 + i), d, 0.2), (-0.5 + 0.4 * i, -1, -0.3)) for i in range(4)], 5.0, 0.42, (STRAW, STRAWL), "foliage", 3, 0.6, 3, 0.5).bind(w))
    # seat of the trousers
    seat = loft([oval(78, 8, 8, 9, 9, y=1), oval(82, 14.5, 11, 12.5, 9, y=1), oval(90, 16.4, 12, 13, 9, y=1), oval(97, 15.6, 11.4, 11.6, 9, y=1)], TRO, "cloth", cols=[TROD, TRO, TROD], jit=0.05).outward()
    out.append(seat.bind("Hips"))
    return out, front


def tie(r, front):
    """The rope that holds the knight's shoulder piece: over the chest, under the other arm, up the back."""
    tree = front.bvh()
    pts_ = [P(-21.5, -15.5, 161.4), P(-17.0, -17.2, 163.0), P(-14.4, -14.6, 156.5), P(-13, -30, 146), P(-5, -30, 139), P(3, -30, 133), P(11, -30, 127), P(19, -24, 122), P(27, -6, 119.5), P(27, 10, 121), P(17, 30, 126), P(8, 30, 132), P(-1, 30, 138), P(-10, 30, 145), P(-14.4, 17.8, 156.5), P(-17.0, 20.4, 163.0), P(-21.5, 18.7, 161.4)]
    path = []
    for i, p in enumerate(pts_):
        q = p if p.z > 150 else snap(tree, p, (P(0, 1, p.z) - p), 1.0)
        path.append(q)
    fine = [a.lerp(b, t) for a, b in zip(path, path[1:]) for t in (0, 0.5)] + path[-1:]
    fine = [q if i in (0, len(fine) - 1) else snap(tree, P(0, 1, q.z) + (q - P(0, 1, q.z)) * 2, (P(0, 1, q.z) - q), 0.9) if q.z < 147 else q for i, q in enumerate(fine)]
    w = r.along(["Hips", "Spine", "Chest"], [6, 7])
    hang = blend(w, lambda q: {"RightPauldron": 1.0}, lambda q: (q.z - 149) / 9)
    out = [rope(fine, 1.05).bind(hang)]
    for q in (path[0], path[-1]):
        out.append(mottle(ico(1.8, 1, ROPE, "cloth").scale(1.1, 1.0, 0.9).noise(0.2, 4), (ROPE, ROPED), 3).move(q).bind("RightPauldron"))
    c = path[5] + V((0, -0.8, 0))
    out.append(mottle(ico(2.0, 1, ROPE, "cloth").scale(1.1, 0.75, 1.0).noise(0.2, 4), (ROPE, ROPED), 3).move(c).bind(w))
    for dx, l in ((0.9, 7.5), (-1.2, 5.0)):
        out.append(rope([c, c + V((dx, -1.0, -2)), c + V((dx * 1.7, -1.0, -l))], 0.65, sides=3).bind(w))
    return out


def flaps(r):
    """Skirts of the coat, split at the sides and in front."""
    out = []
    for name, a0, a1, z1, f0, f1 in (("LeftFlapFront", 32, 90, 70.5, 13.6, 16.2), ("LeftFlapBack", 99, 177, 68.5, 13.8, 17.4)):
        tubes = 3
        us, deep = [], []
        for i in range(tubes):
            us += [(i + 0.0) / tubes, (i + 0.17) / tubes, (i + 0.83) / tubes]
            deep += [1, 0, 0]
        us, deep = us + [1.0], deep + [0]
        dp = dict(zip(us, deep))

        def at(u, v):
            t = rad(a0 + (a1 - a0) * u)
            c, s = math.cos(t), math.sin(t)
            k = 1 - (1.0 * dp[u]) / 18
            rx, ry = 17.6 + 5.0 * v, f0 + (f1 - f0) * v
            return P(rx * k * s, 1 - ry * k * c, 94.0 + (z1 - 94.0) * v)
        rnd = random.Random(len(name))
        tone = [rnd.choice((JERK, JERKL, JERK)) for _ in range(tubes)]
        paint = lambda i, j: (tone[j // 3] if j % 3 == 1 else JERKD) if i < 1 else ("#524a42" if j % 3 == 1 else JERKD)
        tear = [1 + rnd.uniform(-0.05, 0.04) for _ in us]
        m, _ = S.panel(at, us, [0, 0.86, 1.0], paint, JERKD, (6, 1, 84), tear, 0.9, 0.24, "#dfe6ea")
        out.append(m.bind(name))
    return out


def belt(r):
    out = []
    for z, dy, k in ((97.4, 0.0, 1.0), (94.9, 0.2, 1.03)):
        path = [P(18.0 * k * math.sin(TAU * i / 20), 1 - (14.6 if math.cos(TAU * i / 20) > 0 else 14.4) * k * math.cos(TAU * i / 20), z + 0.5 * math.sin(i * 1.7)) for i in range(20)]
        out.append(rope(path, 1.4, closed=True).bind("Hips"))
    kn = P(-7.4, -14.8, 96.0)
    out.append(mottle(ico(2.7, 1, ROPE, "cloth").scale(1.1, 0.8, 1.0).noise(0.3, 6), (ROPE, ROPED), 5).move(kn).bind("Hips"))
    w = r.along(["RopeEnd1", "RopeEnd2"], 4)
    for dx, l in ((0.7, 27.0), (-1.2, 21.0)):
        e = kn + V((dx * 1.4, -4.6, -l))
        out.append(rope([kn.lerp(e, t) + V((0.4 * math.sin(5 * t), -1.6 * math.sin(math.pi * t), 0)) for t in (0, 0.2, 0.4, 0.6, 0.8, 1.0)], 0.85).bind(w))
        out.append(S.tufts([(e + V((0, 0, 0.6)), (0.3 * q, 0.2, -1)) for q in (-1, 0, 1)], 3.6, 0.5, (ROPE, ROPED), "foliage", 2, 0.1, 3, 0.2).bind(w))
    # pouch on his left
    p = S.pouch(8.0, 9.5, 4.6, LEA)
    p.rot(z=52).move(P(17.2, -10.4, 95.4))
    out.append(p.bind("Pouch"))
    # sickle on his right: the tool he is really good with
    c = P(-21.0, 6.5, 0)
    arc = [(0, 87), (-1.5, 82), (-1.0, 76.5), (3.0, 71.5), (8.6, 69.8), (14.0, 72.4), (17.0, 78.0)]
    wd = [1.0, 1.7, 2.5, 2.9, 2.6, 1.7, 0.15]
    m = Mesh()
    ringz = []
    for i, ((y, z), w_) in enumerate(zip(arc, wd)):
        a, b = arc[max(i - 1, 0)], arc[min(i + 1, len(arc) - 1)]
        t = V((0, b[0] - a[0], b[1] - a[1])).normalized()
        nn = V((0, -t.z, t.y))  # towards the inner edge
        q = V((0, y, z))
        ringz.append([q - nn * 0.5 * w_ + V((0.42, 0, 0)), q + nn * 0.5 * w_ + V((0, 0, 0)), q - nn * 0.5 * w_ - V((0.42, 0, 0))])
    blade = loft(ringz, IR, "metal", jit=0.05)
    for f in range(len(blade.f)):
        blade.col[f] = (RIM, IRL, IRD)[f % 3]
    out.append(blade.outward().rot(z=8).move(c).bind("Sickle"))
    h = tube([P(0, 0, 86 + q) for q in (0, 0.8, 8.5, 10.6, 11.4)], [1.0, 1.6, 1.3, 1.8, 1.1], 6, ASH, "wood", up=(1, 0, 0), jit=0.08)
    h.paint(ASHL, where=lambda q, n_: n_.y < -0.5)
    out.append(h.move(c).bind("Sickle"))
    out.append(rope([c + V((0, 0, 94.6)) + V((2.2 * math.cos(TAU * i / 7), 0, 2.4 * math.sin(TAU * i / 7))) for i in range(7)], 0.55, (LEA, LEAD), closed=True, sides=3).bind("Sickle"))
    return out


def apron(r):
    """Leather from the smithy, half of it is left."""
    w = r.along(["Apron1", "Apron2", "Apron3"], 5)

    def y(z):
        for a, b in zip(APRON, APRON[1:]):
            if z >= b.z:
                return a.lerp(b, (a.z - z) / (a.z - b.z)).y
        return APRON[-1].y
    at = lambda u, v: P(u * (12.5 + 2.6 * v) + 0.6, y(97 - 46 * v) - 0.6 + 2.6 * abs(u) ** 1.6, 97 - 46 * v)
    paint = lambda i, j: LEAD if j in (0, 4) or i == 5 else (LEA, LEAL, LEA)[(i * 2 + j) % 3]
    us = (-1, -0.84, -0.3, 0.3, 0.84, 1)
    m, tree = S.panel(at, us, [0, 0.2, 0.42, 0.64, 0.82, 0.95, 1.0], paint, LEAD, (0, 20, 70), (0.97, 1.0, 0.93, 1.02, 0.86, 0.80), 0.8, 0.3, "#f0d9b4")
    m.paint(mat="leather")
    out = [m.bind(w)]
    d, o = V((0, 1, 0)), P(0, -80, 74)
    out.append(S.stitches(tree, [(-11.2, 21), (-12.6, -14), (-12.8, -19)], o, d, gap=3.0, size=1.5, width=0.4, col="#c9b488", lift=0.4).bind(w))
    out.append(mend(tree, (4.6, -3.0), 10.0, 8.6, o, d, "#55402f", 0.45, 6, "#c9b488").bind(w))
    return out


# ------------------------------------------------------------------ arms
def hand(r, glove=True):
    """Big bare fingers in a cut-off leather glove."""
    out = []

    def sec(a, y0, y1, h0, h1, c=0.70):
        ym, yr, hm, hr = (y0 + y1) / 2, (y1 - y0) / 2, (h0 + h1) / 2, (h1 - h0) / 2
        return [HP(a, ym + yr * u, hm + hr * v) for u, v in ((-c, -1), (c, -1), (1, -0.4), (1, 0.45), (c, 1), (-c, 1), (-1, 0.45), (-1, -0.4))]
    palm = loft([sec(-10, -20, 20, -16, 14), sec(12, -24, 24, -18, 17), sec(40, -31, 31, -19, 18), sec(58, -34, 33, -16, 15), sec(69, -33, 31, -11, 12)], LEA, "leather", cols=[LEAD, LEA, LEAL, LEA], jit=0.05)
    out.append(palm.outward().bevel(0.24, 1, angle=22, edge_light=0.26, edge_to=WARM, convex=True, recalc=False).bind("LeftHand"))

    def seg(a, b, w0, w1, h0, h1, bone, col, tip=False, mat="skin"):
        a, b = V(a), V(b)
        d = (b - a).normalized()
        s = V((-d.y, d.x, 0)).normalized()
        n = d.cross(s)
        n = n if n.z > 0 else -n
        ks = ((-0.08, 0.86), (0.06, 1.04), (0.7, 0.98), (1.0, 0.62)) if tip else ((-0.08, 0.86), (0.1, 1.04), (1.04, 0.92))
        rs = []
        for t, k in ks:
            c = a.lerp(b, t)
            u = min(max(t, 0), 1)
            ww, hh = (w0 + (w1 - w0) * u) * k, (h0 + (h1 - h0) * u) * k
            rs.append([HP(*(c + s * x * ww + n * y * hh)) for x, y in ((-0.7, -1), (0.7, -1), (1, 0.1), (0.55, 1), (-0.55, 1), (-1, 0.1))])
        return loft(rs, col, mat, jit=0.07).outward().bind(bone)
    for n in FINGERS:
        l, hw = finger_line(n), FINGERS[n][3] * 1.06
        for i in range(3):
            k0, k1 = 1 - 0.06 * i, 1 - 0.06 * (i + 1)
            out.append(seg(l[i], l[i + 1], hw * k0 * (1.12 if i == 0 else 1), hw * k1 * (1.08 if i == 0 else 1), 9.8 * k0 * (1.1 if i == 0 else 1), 9.2 * k1, f"LeftHand{n}{i+1}", LEAL if i == 0 else (SKIN, SKINL)[i % 2], i == 2, "leather" if i == 0 else "skin"))
    for i, (w0, w1, h0, h1) in enumerate(((13, 10.8, 12, 10.4), (10.2, 9.4, 9.8, 9), (9.2, 8.0, 8.8, 7.4))):
        out.append(seg(THUMB[i], THUMB[i + 1], w0, w1, h0, h1, f"LeftHandThumb{i+1}", LEA if i == 0 else SKIN, i == 2, "leather" if i == 0 else "skin"))
    return out


def arm(r, left):
    out = []
    w = r.along(["LeftShoulder", "LeftArm", "LeftForeArm"], [6, 4.5])
    R = lambda a, h, y, n=10, dh=0.0, sl=0.0: ARM.ring(a, h, y, n, dh, sl)
    # wide linen sleeve, rolled up above the elbow
    sl = noisy([R(-9, 6.0, 7.4, 9), R(-3, 8.6, 9.2, 9), R(6, 9.4, 9.8, 9), R(13, 8.4, 9.0, 9), R(19, 9.2, 9.6, 9), R(24, 6.6, 7.0, 9)], 0.32, 4 + left)
    out.append(S.soft(sl, [JERK, LINEN, LINENL, LINEN, LINEND], "cloth", 22, 0.26, 0.26).bind(w))
    roll = noisy([R(19.4, 8.6, 9.0, 9), R(19.6, 9.8, 10.2, 9), R(24.4, 9.9, 10.3, 9), R(25.0, 5.8, 6.2, 9)], 0.22, 7 + left)
    out.append(S.soft(roll, [LINEND, LINENL, LINEN], "cloth", 40, 0.3, 0.34, cap=(False, False)).bind("LeftArm"))
    # rolled seam of the coat around the arm hole
    seam = [AP(-4.4 - 1.2 * math.cos(t), 9.8 * math.sin(t), -0.4 + 8.6 * math.cos(t)) for t in (TAU * i / 12 for i in range(12))]
    rs = []
    c0 = sum(seam, V((0, 0, 0))) / 12
    for i, q in enumerate(seam):
        o_ = (q - c0).normalized()
        rs.append([q + o_ * 1.2, q + EA * 1.5, q - o_ * 1.5, q - EA * 1.8])
    m = loft(rs, JERK, "cloth", closed=True, jit=0.05)
    out.append(mottle(m, (JERK, JERKL, JERKD), 3).outward().bind(w))
    # bare arm
    skin = [R(20, 5.4, 5.8, 8), R(28.5, 5.0, 5.4, 8), R(35, 5.9, 6.0, 8), R(47, 4.5, 4.8, 8), R(56, 3.6, 4.4, 8), R(58.5, 3.5, 4.6, 8)]
    out.append(S.soft(skin, [SKIND, SKIN, SKINL, SKIN, SKIN], "skin", 20, 0.2, 0.16, cap=(False, True)).bind(w))
    if left:
        # bracer cut from an old boot, laced on the outside
        prof = [(36.5, 5.8, 6.0), (37.0, 6.7, 6.9), (45, 5.9, 6.2), (53.6, 5.0, 5.6), (54.2, 4.2, 4.8)]
        m = S.soft(noisy([R(*q) for q in prof], 0.12, 2), [LEAD, LEA, LEAL, LEAD], "leather", 18, 0.24, 0.32, WARM, cap=(False, False))
        out.append(m.bind("LeftForeArm"))
        t = m.bvh()
        out.append(S.stitches(t, [(0, 6.2), (0, -7.0)], AP(45, 0, 40), -EH, up=-EA, gap=3.4, size=4.4, width=0.6, col=ROPE, lift=0.3, cross=True).bind("LeftForeArm"))
    else:
        # bandage: turns of linen that slip
        for i, (a, h, sl_) in enumerate(((37.5, 6.3, 1.1), (41.2, 6.0, -0.8), (44.8, 5.7, 1.0), (48.2, 5.2, -0.9), (51.6, 4.9, 0.8))):
            q = [R(a - 2.1, h - 0.4, h - 0.1, 8, 0, sl_), R(a - 1.4, h + 0.3, h + 0.55, 8, 0, sl_), R(a + 1.6, h, h + 0.25, 8, 0, sl_), R(a + 2.1, h - 0.9, h - 0.6, 8, 0, sl_)]
            out.append(loft(q, LINEN, "cloth", cols=["#ddd4bf", (LINENL, LINEN)[i % 2], LINEND], cap=(False, False), jit=0.05).outward().bind("LeftForeArm"))
        e = AP(52, 3.5, -5)
        out.append(S.finish(grid([[e, e + V((0, 1.8, 0))], [e + V((0.6, 0.6, -4)), e + V((0.6, 2.6, -3.6))], [e + V((0.2, 1.6, -7.6)), e + V((0.4, 3.0, -6.2))]], LINEN, "cloth").facing(AP(52, 0, 0)), 0.35, 0.08, 0.2, 14, LINEND, LINEND, golden=False).bind("LeftForeArm"))
    return out + hand(r)


def shoulder_piece():
    """The shoulder of a Kestrel Guard on a farmer: the same plate as in `kestrel-guard`, one size too big,
    dented, and the gold band of the lower lame has long been sold."""
    k, at = KG_K, SH + V((2.2, 0.6, 2.4))
    q = lambda x, y, z: V(((x - KG_SH[0]) * k, (y - KG_SH[1]) * k, (KG_SH[2] - z) * k)) + at
    out = []

    def twin(p, mid):
        p.update({f"{n}'": V((v.x, 2 * q(0, 3, 0).y - v.y, v.z)) for n, v in p.items() if n not in mid})
        return lambda n: n if n in mid else n + "'"

    def dent(m, c, r_, d):
        c, d = V(c), V(d)
        return m.map(lambda v: v + d * max(1 - (v - c).length / r_, 0) ** 1.3)
    p = {n: q(*v) for n, v in dict(A=(76, -87, 183), Z=(81, -71, 158), B=(90, -41, 131), C=(101, 3, 110), D=(132, -76, 216), E=(149, -42, 154), T=(176, 3, 140), F=(173, -43, 189), H=(213, 3, 189)).items()}
    m_ = twin(p, "CTH")
    f = [("Z A D F E", STEEL), ("B Z E", STEEL), ("C B E T", mix(STEEL, STEELL, 0.5)), ("E F H T", STEEL)]
    f += [(" ".join(m_(n) for n in a.split()), mix(c, STEELD, 0.35)) for a, c in f]
    rims = {}
    for e, v in {"C B": 2.6, "B Z": 2.7, "Z A": 2.6, "A D": 2.1, "D F": 2.3, "F H": 2.5}.items():
        a, b = e.split()
        rims[e] = rims[f"{m_(a)} {m_(b)}"] = (v, EDGE, 0.7, 0.7)
    p["E"] = p["E"] + V((-2.2, 1.6, -1.6))  # where the lance went in
    cap = S.finish(rimmed(p, f, rims, at + V((0, 0, -12)), mat="metal"), 1.7, 0.24, 0.55, 13, inner="#40362f")
    out.append(cap)
    p = {n: q(*v) for n, v in dict(a=(101, -60, 192), b=(123, -73, 244), c=(173, -43, 235), d=(217, 3, 237), e=(168, -40, 188), f=(200, 3, 190)).items()}
    m_ = twin(p, "df")
    f = [("a b c e", STEELD), ("e c d f", STEELD)]
    f += [(" ".join(m_(n) for n in a.split()), c) for a, c in f]
    rims = {}
    for e, v in {"a b": 2.4, "b c": 3.4, "c d": 3.4}.items():
        a, b = e.split()
        rims[e] = rims[f"{m_(a)} {m_(b)}"] = (v, "#6d5a4d", 0.3, 0.3)
    low = S.finish(rimmed(p, f, rims, at + V((0, 0, -16)), mat="metal"), 1.4, 0.22, 0.45, 13, inner="#40362f")
    out.append(dent(low, p["c"], 9, (-2.0, 1.4, 1.4)))
    # scratches, rust and the rope through two holes
    tree = cap.bvh()
    o = at + V((40, -30, 60))
    d = (at - o).normalized()
    for line in ([(-3, 7), (4, 2.5)], [(-1, 9), (4.4, 5.6)]):
        out.append(stroke(tree, line, 0.7, o, d, lift=0.12, col=EDGE, mat="metal", thick=0.12, step=2))
    return [m.bind("LeftPauldron") for m in out]


# ------------------------------------------------------------------ legs
def leg(r, left):
    out = []
    w = r.along(["Hips", "LeftUpLeg", "LeftLeg"], [6, 5])
    rs = [limb(8.8, 1, 93, 8.6, 11.6, 9), limb(10.4, 1, 82, 9.8, 11.6, 9), limb(11.8, 0.6, 63, 8.8, 9.6, 9), limb(12.4, -0.2, 53, 7.9, 8.6, 9), limb(12.6, 0.0, 48, 8.2, 8.4, 9), limb(13.7, 1.5, 36.0, 9.8, 10.4, 9), limb(14.0, 1.9, 29.5, 6.6, 7.6, 9)]
    m = S.soft(noisy(rs, 0.34, 3 + left), [TROD, TRO, TROL, TRO, TROL, TROD], "cloth", 20, 0.28, 0.2)
    tree = m.bvh()
    out.append(m.bind(w))
    if left:
        out.append(mend(tree, (0, 0.6), 9.6, 12.0, P(12.4, -50, 52.5), (0, 1, 0), SACK, 0.9, -6, LINENL).bind(w))
    else:
        out.append(mend(tree, (0.6, 1), 8.0, 8.4, P(11.4, -50, 66), (0, 1, 0), JERKD, 0.5, 14, LINEN).bind(w))
    foot, up = S.boot(14.5, 2.0, 31.0, LEA if left else "#5d4433", "#2b2019", cuff=LEAL if not left else None, k=1.04, shaft=(7.2, 8.2), seed=2 + left)
    out += [foot.bind(r.along(["LeftFoot", "LeftToeBase"], 3)), up.bind("LeftLeg")]
    o8 = lambda z, k, n=10, dz=0.0: [P(14.5 - 0.02 * (z - 11) + 7.2 * k * math.sin(TAU * i / n), 2.0 - 8.2 * k * math.cos(TAU * i / n), z + dz * math.cos(TAU * i / n)) for i in range(n)]
    if left:
        # cord instead of a strap: three turns, crossed
        for z, k, dz in ((15.5, 0.96, 1.6), (19.0, 1.0, -1.6), (22.4, 1.04, 1.4)):
            out.append(rope(o8(z, k, 10, dz), 0.7, closed=True, sides=3).bind("LeftLeg"))
    else:
        b = loft([o8(17.9, 0.94), o8(18.4, 1.05), o8(20.8, 1.07), o8(21.3, 0.96)], LEAL, "leather", cols=[LEAD, LEAL, mix(LEAL, WARM, 0.35)], cap=(False, False), jit=0.05).outward()
        c = P(14.3, -7.3, 19.6)
        k_ = loft([[c + V((x * w_, -h, z * w_ * 1.1)) for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for w_, h in ((2.2, 0), (2.2, 0.7), (1.2, 0.7), (1.2, 0.2))], IRL, "metal", cols=[IR, RIM, IRD], cap=(False, False), jit=0.03)
        out += [b.bind("LeftLeg"), k_.outward().bind("LeftLeg"), tube([c + V((-1.4, -0.7, 0)), c + V((2.0, -1.0, 0))], 0.35, 3, RIM, "metal").bind("LeftLeg")]
    # straw keeps the feet warm
    rnd = random.Random(12 + left)
    spots = []
    for i in range(10):
        t = TAU * (i + rnd.uniform(-0.4, 0.4)) / 10
        spots.append((P(14.1 + 7.4 * math.sin(t), 2.0 - 8.4 * math.cos(t), 30.5), (0.75 * math.sin(t), -0.75 * math.cos(t), 0.75)))
    out.append(S.tufts(spots, 6.2, 0.5, (STRAW, STRAWL, STRAWD), "foliage", 9 + left, 0.4, 3, 0.4).bind("LeftLeg"))
    return out


# ------------------------------------------------------------------ pitchfork
def crook(s):
    """The shaft grew like this."""
    f = lambda q: (0.9 * math.sin(q / 31 + 0.4), 0.7 * math.sin(q / 23 + 2.0))
    a, b = f(s), f(0)
    k = 1 - smooth((s - 45) / 20)
    return ((a[0] - b[0]) * k, (a[1] - b[1]) * k)


def fork(r):
    out = []
    put = lambda m, bone="Weapon": out.append(onto(ARM, m, bone))
    prof = [(BUTT, 1.2), (BUTT + 1.5, 1.9), (-46, 1.75), (-30, 2.05), (-26, 1.75), (0, 1.75), (28, 1.75), (33, 2.05), (37, 1.75), (NECK_S - 5, 1.7)]
    rs = [[V((q, crook(q)[0] + k * math.cos(a), crook(q)[1] + 0.94 * k * math.sin(a))) for a in (TAU * (i + 0.5) / 6 for i in range(6))] for q, k in prof]
    put(loft(rs, ASH, "wood", cols=[ASHD, ASH, ASHL, ASHD, ASH, ASHL, ASH, ASHD, ASHL], jit=0.04).outward().bevel(0.16, 1, angle=40, max_angle=75, edge_light=0.34, edge_to="#e3c696", convex=True, recalc=False))
    put(S.winding(-8.5, 9.5, 1.8, 4.4, (LINENL, LINEND), bend=crook))
    # iron socket with two straps
    put(S.rod([(NECK_S - 14, 2.0), (NECK_S - 13, 2.6), (NECK_S - 4, 2.4), (NECK_S, 2.9), (NECK_S + 5, 1.6)], 6, "metal", [RIM, IR, IRL, IRD], edge=PALE, e=0.45))
    for s in (1, -1):
        m = plate([(-1.1, -9), (1.1, -9), (1.1, 9), (-1.1, 9)], 0.7, IR, "metal").bevel(0.2, 1, edge_light=0.4, edge_to=PALE)
        m.map(lambda v: V((NECK_S - 21 + v.z, v.x, s * (1.95 + v.y))))
        put(m)
        for q in (-27, -20):
            put(S.rivet((NECK_S + q, 0, s * 2.3), (0, 0, s), 0.75, RIM, "metal"))
    # three prongs, one has met a stone
    N = NECK_S
    pr = [[(N + 1, 0, 0), (N + 14, 0, -1.4), (N + 32, 0, -1.6), (N + 42, 0, 0.2), (TIP_S + 1, 0, 2.6)],
          [(N + 1, 0, 0), (N + 4.5, 5.6, -0.4), (N + 9.5, 10.6, -1.0), (N + 17, 12.8, -1.5), (N + 32, 12.6, -1.6), (N + 41, 12.2, 0.2), (TIP_S - 1, 11.8, 2.4)],
          [(N + 1, 0, 0), (N + 4.5, -5.6, -0.4), (N + 9.5, -10.6, -1.0), (N + 17, -12.8, -1.5), (N + 29, -12.8, -1.7), (N + 37, -14.4, 0.6), (N + 44, -15.4, 4.2)]]
    for p in pr:
        k = len(p)
        rr = [1.75, 1.65, 1.6, 1.5, 1.35, 1.0, 0.12] if k == 7 else [1.7, 1.55, 1.4, 1.0, 0.12]
        m = tube([V(q) for q in p], rr, 5, IR, "metal", up=(0, 0, 1), phase=0.5, jit=0.05)
        for f in range(len(m.f)):
            if f // 5 >= k - 3:
                m.col[f] = IRL if f // 5 == k - 3 else RIM  # ground bright by the earth
        put(m.outward().bevel(0.2, 1, angle=30, edge_light=0.4, edge_to=PALE, convex=True, recalc=False))
    put(S.beam((N + 13.5, -13.6, -1.2), (N + 13.5, 13.6, -1.2), 1.1, 0.9, (IR, IRL), edge=PALE).paint(mat="metal"))
    # a rag so that the others find him in the crowd
    q = W(NECK_S - 9, 0, 0)
    m = S.rod([(NECK_S - 11, 1.8), (NECK_S - 10.6, 2.6), (NECK_S - 7.6, 2.7), (NECK_S - 7.0, 1.8)], 6, "cloth", [REDD, RED, REDD], e=0.2)
    put(m)
    w = r.along(["Rag1", "Rag2"], 3)
    for dx, l, seed in ((1.6, 23, 1), (-1.4, 17, 2)):
        rows = []
        for i in range(4):
            t = i / 3
            c = q + V((dx * (0.6 + 1.6 * t), 0.8 * math.sin(3 * t + seed), -l * t))
            wd = 1.4 + 2.0 * t
            rows.append([c + V((-wd, 0.3, 0)), c + V((0, -0.3, 0.6)), c + V((wd, 0.3, (3.0 if i == 3 else 0) * (1 if seed == 1 else -0.6)))])
        m = grid(rows, lambda i, j: (RED, REDL, REDD)[(i + j) % 3], "cloth", 0.05)
        out.append(S.finish(m.facing(q + V((0, 20, 0))), 0.45, 0.12, 0.2, 14, REDD, REDD, golden=False).bind(w))
    return out


# ------------------------------------------------------------------ the lid of a barrel
BIRD = [(-17.5, 7.6), (-11.0, 7.4), (-9.6, 2.6), (-8.2, -2.4), (-3.4, -6.6), (3.6, -7.8), (9.6, -6.8), (17.6, -10.4), (19.0, -7.2), (11.0, 1.6), (4.0, 7.6), (-2.0, 11.8), (-6.4, 13.6), (-10.4, 12.4), (-12.0, 10.4)]
BIRD_LEGS = [[(-1.8, -6.4), (0.2, -6.9), (-0.6, -13.4), (3.4, -14.6), (3.2, -15.6), (-1.6, -14.8), (-5.0, -15.8), (-5.2, -14.8), (-2.0, -13.4)], [(3.4, -7.2), (5.2, -7.0), (5.4, -12.6), (9.4, -13.4), (9.2, -14.4), (4.6, -13.8), (1.8, -14.2), (1.6, -13.4), (4.0, -12.4)]]


def strip(poly, x0, x1):
    """The part of an outline between two vertical lines."""
    for lim, keep in ((x0, lambda x: x >= x0), (x1, lambda x: x <= x1)):
        out = []
        for a, b in zip(poly, poly[1:] + poly[:1]):
            if keep(a[0]):
                out.append(a)
            if keep(a[0]) != keep(b[0]):
                t = (lim - a[0]) / (b[0] - a[0])
                out.append((lim, a[1] + (b[1] - a[1]) * t))
        poly = out
        if len(poly) < 3:
            return []
    return poly


def lid():
    out = []
    put = lambda m: out.append(onto(ARM, m, "Lid", left=True))
    flat_ = lambda m, e: m.map(lambda v: V((v.z, e - v.y, v.x)))  # drawn as (across, up), looks towards +e
    rnd = random.Random(31)
    cuts = [-34, -22.5, -11.4, 0.4, 11.6, 22.8, 34]
    paint_r = [(21.5 * math.sin(TAU * i / 18) * (1 + rnd.uniform(-0.08, 0.05)), 21.5 * math.cos(TAU * i / 18) * (1 + rnd.uniform(-0.08, 0.05))) for i in range(18)]
    for i, (x0, x1) in enumerate(zip(cuts, cuts[1:])):
        c = lambda x: math.sqrt(max(LID ** 2 - x * x, 0)) * 0.985
        x0, x1 = x0 + 0.28, x1 - 0.28
        xm = (x0 + x1) / 2
        up, lo = [(x1, c(x1)), (xm, c(xm)), (x0, c(x0))], [(x0, -c(x0)), (xm, -c(xm)), (x1, -c(x1))]
        if i == 4:  # an axe came through here
            up = [(x1, c(x1) - 5.4), (x1 - 3.0, c(xm) - 9.2), (xm - 0.6, c(xm) - 5.0), (x0 + 1.8, c(x0) - 7.4), (x0, c(x0) - 3.0)]
        dz = rnd.uniform(-0.25, 0.35)
        m = plate([q for q in up + lo if True], 2.6, PLANK[i], "wood")
        m = m.bevel(0.34, 1, angle=30, edge_light=0.34, edge_to="#e3c696")
        put(flat_(m, LID_E + 2.8 + dz))
        front_ = LID_E + 2.8 + dz + 1.3
        q = strip(paint_r, x0 + 0.45, x1 - 0.45)
        if q:
            q = [(x, y + (rnd.uniform(-2.4, 0.4) if abs(x - xm) > 4 else 0) * (1 if y > 0 else -1)) for x, y in q]
            put(flat_(plate(q, 0.24, mix(CHALK, PLANK[i], 0.12 + 0.12 * (i % 3)), "matte"), front_ + 0.10))
        for shape in (BIRD, *BIRD_LEGS):
            q = strip(shape, x0 + 0.5, x1 - 0.5)
            if q:
                put(flat_(plate(q, 0.24, CROW, "matte"), front_ + 0.28))
        for y in (-13, 13):
            put(S.rivet((y, front_, xm + rnd.uniform(-1.5, 1.5)), (0, 1, 0), 0.75, IRL, "metal"))
    e_ = lambda x, y: (y, LID_E + 4.6, x)
    put(S.rivet(e_(-7.2, 9.6), (0, 1, 0), 0.8, CHALK, "matte"))
    # iron hoop, hammered back into shape
    n = 20
    rs = []
    for i in range(n):
        a = TAU * i / n
        k = 1 + rnd.uniform(-0.008, 0.008) - (0.045 if i in (3,) else 0)
        q = lambda rr, e: V((rr * k * math.cos(a), LID_E + 2.8 + e, rr * k * math.sin(a)))
        rs.append([q(LID + 1.0, -2.3), q(LID + 1.0, 2.3), q(LID - 0.9, 2.5), q(LID - 0.9, -2.5)])
    m = loft(rs, IR, "metal", closed=True, jit=0.04)
    for f in range(len(m.f)):
        m.col[f] = (IR, IRL, IRD, IRD)[f % 4] if rnd.random() > 0.10 else RUST
    put(m.outward().bevel(0.24, 1, angle=30, edge_light=0.45, edge_to=PALE, convex=True, recalc=False))
    for a in (0.4, 2.5, 4.4):
        put(S.rivet((LID * 1.03 * math.cos(a), LID_E + 2.8, LID * 1.03 * math.sin(a)), (math.cos(a), 0, math.sin(a)), 0.95, RIM, "metal"))
    # behind: two battens, a grip, a loop for the arm
    for s in (-11.5, 11.5):
        put(S.beam((s, LID_E + 0.4, -29.5), (s, LID_E + 0.4, 29.5), 2.3, 1.2, (PLANK[2], PLANK[4]), up=(0, 1, 0), rough=0.15, seed=3))
        put(S.beam((s * 0.98, LID_E - 0.4, 0), (s * 0.98, -1.2, 0), 1.5, 1.5, (ASHD, ASH), up=(1, 0, 0)))
    put(tube([V((q, 0, 0)) for q in (-12.6, -7.8, -7.6, 0, 7.6, 7.8, 12.6)], [1.3, 1.3, 1.75, 1.6, 1.75, 1.3, 1.3], 6, ASH, "wood", up=(0, 0, 1), jit=0.06).paint(LEAL, "leather", where=lambda c, n_: abs(c.x) < 7.7))
    return out


# ------------------------------------------------------------------ what he digs up
CLODS = []


def clod():
    """A lump of field with grass on top and roots below; modelled small, its bone blows it up."""
    m = rock(46, 40, 33, 7, EARTH, "stone", 13, (0.70, 0.94), 1.0, 0.12)
    mottle(m, (EARTH, EARTHL, EARTHD, EARTH), 4)
    m.paint("#6f7f3c", "foliage", where=lambda c, n: n.z > 0.72 and c.z > 6)
    out = [m]
    rnd = random.Random(6)
    for i in range(6):
        a = TAU * i / 6 + 0.4
        q = P(13 * math.cos(a), 12 * math.sin(a), 13)
        for _ in range(2):
            out.append(tube([q, q + V((rnd.uniform(-3, 3), rnd.uniform(-3, 3), 6)), q + V((rnd.uniform(-7, 7), rnd.uniform(-7, 7), 12))], [1.5, 1.2, 0.05], 3, rnd.choice(("#7f9142", "#93a24e", "#c2a14c")), "foliage"))
    for i in range(6):
        a = TAU * i / 6
        q = P(9 * math.cos(a), 9 * math.sin(a), -12)
        out.append(tube([q, q + V((2 * math.cos(a), 2 * math.sin(a), -6)), q + V((rnd.uniform(-4, 6) * math.cos(a), rnd.uniform(-4, 6) * math.sin(a), -13))], [1.3, 0.9, 0.05], 3, "#8d7352", "wood"))
    for q in ((14, -8, -4), (-15, 9, 2)):
        out.append(ico(4.4, 1, "#8b8982", "stone").noise(1.0, int(q[0])).move(*q))
    k = CLOD_K
    return [x.scale(k).move(CLOD_AT).bind("Clod") for x in out]


def divot():
    """The hole he leaves: dark earth with a torn rim."""
    out = []
    rnd = random.Random(14)
    n = 10
    hole = [P(17 * math.sin(TAU * i / n) * rnd.uniform(0.85, 1.1), 14 * math.cos(TAU * i / n) * rnd.uniform(0.85, 1.1), 0.5) for i in range(n)]
    m = loft([hole, [p * 0.6 + V((0, 0, 0.1)) for p in hole]], "#2e2118", "stone", cap=(False, True), jit=0.08)
    out.append(m)
    for i in range(9):
        a = TAU * (i + rnd.uniform(-0.3, 0.3)) / 9
        s = rnd.uniform(2.4, 5.4)
        b = ico(1, 1 if s > 4.4 else 0, rnd.choice((EARTH, EARTHL, EARTHD)), "stone").scale(s, s * 0.9, s * 0.7).noise(s * 0.16, i)
        out.append(b.move(18 * math.sin(a) * rnd.uniform(0.95, 1.25), 15 * math.cos(a) * rnd.uniform(0.95, 1.25), s * 0.2))
    k = CLOD_K
    return [x.scale(k).move(P(0, 1, 106)).bind("Divot") for x in out]


def meshes(r):
    t, front = torso(r)
    fl = flaps(r)
    ms = [*head(r), *hat(r), *t, *tie(r, front), *fl, *[m.mirrored() for m in fl], *belt(r), *apron(r), *arm(r, True), *[m.mirrored() for m in arm(r, False)],
          *[m.mirrored() for m in shoulder_piece()], *leg(r, True), *[m.mirrored() for m in leg(r, False)], *fork(r), *lid(), *clod(), *divot()]
    for m in ms:  # he owns no gold
        m.mat = ["metal" if x == "gold" else x for x in m.mat]
    return ms



# ------------------------------------------------------------------ posing
STAND_Z = (-(BUTT) + 30) * K * math.cos(rad(4)) - PELVIS_Z * K
BASE = {**CHANNELS, **dict(
    hips=(0.0, 0.02, -0.045), hipr=(4, 0, 12), spine=(5, 0, -3), chest=(8, 0, -6), look=(2, 1, 0),
    lf=(0.055, -0.09, 0, 0, 14), rf=(0.055, 0.11, 0, 0, 26),
    at=(-0.47, -0.20, STAND_Z), world=1, blade=(-20, 86), edge=80, slide=0.30, both=0, gap=0.34,
    own=1, lat=(0.32, -0.30, 0.02), lblade=(0, 84), ledge=30, lworld=0,
    polr=(-0.8, 0.6, -0.3), poll=(0.7, 0.5, -0.5),
    lh=(0.40, -0.20, 0.0), lhand=(0, 0.3),
    back=0,                     # 1 = the lid hangs on his back, both hands are free
    slung=0,                    # 1 = the lid has slid onto the forearm, the left hand is free
    hat=(0, 0, 0, 0),           # hat: nods forward, tilts, slides down over the eyes, hops
    peek=(0, 0),                # eyes: sideways, up
    eyes=1,
    sit=0,                      # 1 = the knees point up
    hole=(0, 0, 0),             # x, y, size
)}
STAND = BASE["at"]

BONES = rig()
BONES.scaled(K)
PRONGS = V((0, -1, 0)), mir(ARM.along, -1)     # weapon at rest: along the shaft, across the prongs
ON_FORK = Matrix((PRONGS[1], -PRONGS[0], PRONGS[0].cross(PRONGS[1]))).transposed().to_quaternion()  # something that stands upright on level prongs
F = Fighter(BONES, **ARM.fighter(K), one_edge=True, grip_curl=(66, 80, 62, 0.0))


def knees_up(p, sd, foot, k):
    """Sitting and lying on his back the knees point to the sky, not ahead (`Pose.foot` with another pole)."""
    r, s = p.rig, 1 if sd == "Left" else -1
    x, y, z, pitch, yaw = foot
    ank, ball = r.head[f"{sd}Foot"], r.head[f"{sd}ToeBase"].copy()
    ball.z = 0
    qf = euler(z=s * yaw) @ euler(x=pitch)
    piv = ball if pitch > 0 else V((ank.x, r.heel_y, 0))
    ql = p.ik(f"{sd}UpLeg", f"{sd}Leg", f"{sd}Foot", piv + qf @ (ank - piv) + V((x * s, y, z)), V((0, -1, 0)).lerp(V((0.35 * s, -0.1, 1)), k))
    p.q[f"{sd}Foot"] = ql.inverted() @ qf


def dress(p, c, t):
    r = p.rig
    if c["sit"] > 0:
        knees_up(p, "Left", c["lf"], c["sit"])
        knees_up(p, "Right", c["rf"], c["sit"])
    for sd, s in SIDES:
        fwd, out = F.thigh(p, sd)
        p.rot(f"{sd}FlapFront", x=-min(max(fwd, 0) * 0.5, 34), y=-s * (max(out, 0) * 0.6))
        p.rot(f"{sd}FlapBack", x=max(-fwd, 0) * 0.5, y=-s * max(out, 0) * 0.5)
    p.q["RightPauldron"] = Quaternion().slerp(F.swing(p, "Right"), 0.45)
    F.plumb(p, ("RopeEnd1", "Sickle", "Pouch", "Rag1"), 0.8)
    h = c["hat"]
    p.rot("Hat", x=h[0], y=h[1])
    p.move("Hat", 0, -0.012 * smooth(h[2]), h[3] - 0.052 * h[2])
    p.move("Eyes", c["peek"][0] * 0.0075, 0, c["peek"][1] * 0.005)
    p.scale("Eyes", max(c["eyes"], 0.001))
    k = c["slung"]
    if k > 0:
        # the lid lies on the outside of the forearm, its middle near the elbow
        G, H = p.world()
        a, b = H["LeftForeArm"], H["LeftHand"]
        ax = (b - a).normalized()
        want = V((0.90, -0.30, 0.25))
        nn = (want - ax * want.dot(ax)).normalized()
        rest = frame_of((0, -1, 0), EA)  # grip axis, face of the lid
        q = (frame_of(ax, nn) @ rest.transposed()).to_quaternion()
        pos = a.lerp(b, 0.16) + nn * 0.012 + V((0, 0, -0.07))
        g0 = G["LeftHand"]
        off = r.head["Offhand"] - r.head["LeftHand"]
        p.q["Offhand"] = p.q["Offhand"].slerp(g0.inverted() @ q, smooth(k))
        p.t["Offhand"] = p.t["Offhand"].lerp(g0.inverted() @ (pos - H["LeftHand"]) - off, smooth(k))
    if c.get("load"):  # on the prongs
        G, H = p.world("Weapon")
        F.free(p, c, "Clod", H["Weapon"] + G["Weapon"] @ (c["load"] - r.head["Weapon"]), G["Weapon"] @ ON_FORK, c.get("lump", 1) / CLOD_K)
    elif c.get("thrown"):
        F.free(p, c, "Clod", *c["thrown"], c.get("lump", 1) / CLOD_K)
    else:
        p.scale("Clod", 0.001)
    x, y, size = c["hole"]
    F.free(p, c, "Divot", V((x, y, 0.02 * (1 - size) - 0.03 * size * (1 - smooth(size)))), Quaternion(), size / CLOD_K)
    k = smooth(c["back"])
    if k > 0:
        G, H = p.world()
        gh, hh = G["LeftHand"], H["LeftHand"]
        off = r.head["Offhand"] - r.head["LeftHand"]
        q0, p0 = (frame_of(aim(*c["lblade"]), edge_dir(*c["lblade"], c["ledge"])) @ frame_of((0, -1, 0), EA).transposed()).to_quaternion(), hh + gh @ (off + p.t["Offhand"])
        rest = frame_of((0, -1, 0), EA)
        up_, out_ = V((0.34, 0, 0.94)), V((0.05, 1, 0.12))
        q1 = G["Chest"] @ (frame_of(up_, out_ - up_ * out_.dot(up_)) @ rest.transposed()).to_quaternion()
        p1 = H["Chest"] + G["Chest"] @ (V((0.02, 0.175, 1.27)) - r.head["Chest"])
        away = G["Chest"] @ V((0.46, 0.02, 0.05)) * 4 * k * (1 - k)  # around his left side, not through him
        p.q["Offhand"] = gh.inverted() @ q0.slerp(q1, k)
        p.t["Offhand"] = gh.inverted() @ (p0.lerp(p1, k) + away - hh) - off
    if "hatw" in c:  # the hat has left him: its place in the world
        pos, q = c["hatw"]
        G, H = p.world("Hat")
        gh = G["Head"]
        p.q["Hat"] = gh.inverted() @ q
        p.t["Hat"] = gh.inverted() @ (pos - H["Head"]) - (r.head["Hat"] - r.head["Head"])


F.dress = dress


def action(name, L, lag=None, base=None, end=None):
    return Score(base or BASE, L, lag=dict(hips=-0.02, hipr=-0.02) if lag is None else lag, end=end or BASE)


def idle():
    """He stands his ground, but his eyes are everywhere."""
    L = 6.0

    def at(t):
        a = TAU * t / L
        br = math.sin(4 * a)
        # glances: quick to one side, back, a long look to the other
        yaw = track(t, (0, 0), (0.9, 0), (1.12, 26), (1.9, 28), (2.15, 4), (2.9, 0), (3.12, -30), (4.3, -27), (4.6, 0), (L, 0))
        eye = track(t, (0, 0), (0.78, 0), (0.9, 1.0), (1.5, 0.5), (1.84, 0.6), (1.96, -0.6), (2.4, 0), (2.8, 0), (2.92, -1.0), (3.5, -0.6), (4.24, -0.6), (4.36, 0.5), (4.9, 0), (L, 0))
        duck = smooth((t - 3.05) / 0.2) * (1 - smooth((t - 4.4) / 0.5))
        c = add(BASE, hips=(0.010 * math.sin(a), 0.004 * math.sin(2 * a), 0.005 * math.sin(4 * a - 0.5) - 0.030 * duck), hipr=(0.6 * br + 2 * duck, 0.8 * math.sin(a), 1.0 * math.sin(a)),
                spine=(1.0 * br + 3 * duck, 0, 0), chest=(-1.8 * br + 3 * duck, 0, -4 * duck), look=(yaw, 1.0 * math.sin(4 * a - 1) - 4 * duck, 0.10 * yaw),
                lat=(-0.02 * duck, -0.03 * duck, 0.008 * math.sin(4 * a - 0.7) + 0.09 * duck), ledge=-12 * duck, peek=(eye, 0), hat=(0.8 * math.sin(4 * a - 1), 0, 0, 0))
        return c
    return F.clip("Idle", L, at, loop=True)


def staff(c, butt, fist, edge=80):
    """The fork as a walking stick: its end is at `butt`, the fist holds it at `fist` (both in the world)."""
    d = V(fist) - V(butt)
    c.update(world=1, at=tuple(V(fist) - F.pelvis), blade=angles(d), slide=d.length + BUTT * K, edge=edge)
    return c


def walk():
    """A man on a long road: the fork is his stick, the lid pulls his arm down, and he keeps looking around."""
    L = 1.2

    def at(t):
        a = TAU * t / L
        c = add(BASE, hips=(0.028 * math.sin(a), -0.02, 0.022 - 0.022 * math.cos(2 * a + 0.4)), hipr=(3, 2.6 * math.sin(a), -12 + 9 * math.cos(a)),
                spine=(3 + 1.2 * math.cos(2 * a), -2.6 * math.sin(a), 3 - 5 * math.cos(a)), chest=(2 + 1.6 * math.cos(2 * a - 0.4), -2.0 * math.sin(a), 6 - 7 * math.cos(a - 0.3)),
                look=(9 * math.sin(a + 0.6), -2 + 1.6 * math.cos(2 * a - 0.8), 1.6 * math.sin(a)), hat=(2.2 * math.cos(2 * a - 1.6), 0, 0, 0), peek=(0.7 * math.sin(a + 1.3), 0))
        for k, ph in (("lf", t / L), ("rf", t / L + 0.5)):
            y, z, pit = gait(ph, WALK, 0.92, 0.9)
            c[k] = (0.02, y, z, pit, 13)
        # the stick goes with the left foot
        y, z, _ = gait(t / L + 0.02, [(0.0, -0.44, 0.0, 0), (0.56, 0.22, 0.0, 0), (0.66, 0.24, 0.07, 0), (0.84, -0.22, 0.15, 0), (0.95, -0.46, 0.05, 0)])
        fist = V((-0.44 + 0.01 * math.sin(a), -0.27 - 0.10 * math.cos(a - 0.45), 1.05 + 0.035 * math.cos(2 * a - 0.8) + 0.25 * z))
        staff(c, (-0.50, y, z), fist)
        sw = math.cos(a - 0.25)
        c["lat"] = (0.36, -0.13 - 0.14 * -sw, -0.02 + 0.03 * abs(sw))
        c["lblade"], c["ledge"] = (-4 + 5 * sw, 78 - 10 * sw), 48
        c["poll"] = (0.7, 0.6, -0.3)
        return c
    return F.clip("Walk", L, at, loop=True, wind=lambda t: (0, 2.4, 0.2))


def run_pose(u, stride=1.0, lean=1.0):
    a = TAU * u
    c = dict(BASE, hips=(0.02 * math.sin(a), -0.04, -0.13 + 0.045 * math.sin(2 * a - 1.0)), hipr=(15 * lean, -4 * math.sin(a), 9 * math.cos(a) - 4),
             spine=(10 * lean, 3 * math.sin(a), -6 * math.cos(a)), chest=(8 * lean + 2.4 * math.cos(2 * a), 2 * math.sin(a), -7 * math.cos(a - 0.2) - 4), look=(2, 5 - 2.4 * math.cos(2 * a - 0.5), 1.5 * math.sin(a)),
             world=0, slide=-0.02, at=(-0.33 - 0.01 * math.sin(a), 0.03 + 0.05 * math.cos(a - 0.3), 0.17 + 0.03 * math.cos(2 * a - 1.0)), blade=(5 + 2 * math.sin(a), 6 + 3 * math.cos(2 * a - 1.4)), edge=84,
             polr=(-0.7, 0.8, 0.3), lat=(0.15, -0.46 + 0.02 * math.cos(2 * a), 0.36 + 0.025 * math.cos(2 * a - 1.3)), lblade=(-6, 74), ledge=2, poll=(0.9, 0.1, -0.5),
             hat=(-7 - 5 * math.cos(2 * a - 0.9), 0, 0, 0.006 + 0.006 * math.cos(2 * a - 0.9)))
    for k, ph in (("lf", u), ("rf", u + 0.5)):
        y, z, pit = gait(ph, RUN, stride, 0.9)
        c[k] = (0.02, y, z, pit, 6)
    return c


def charge():
    """Head down, lid up, and run before he changes his mind."""
    L = 0.60
    return F.clip("Charge", L, lambda t: run_pose(t / L, 0.92), loop=True, wind=lambda t: (0.6 * math.sin(TAU * t / 0.3), 10.0, 1.0))


def retreat():
    """Back to his place: he scuttles backwards behind his lid and never takes his eyes off the enemy."""
    L = 1.5

    def at(t):
        u = t / 0.40
        k = smooth(t / 0.18) * (1 - smooth((t - 1.02) / 0.36))
        c = run_pose(-u, 0.46, 0.2)
        a = -TAU * u
        c.update(hips=(0.02 * math.sin(a), 0.05, -0.15 + 0.03 * math.sin(2 * a)), look=(6 * math.sin(TAU * t / 0.9), -2, 0), at=(-0.36, -0.10, 0.20), blade=(4, 22 + 4 * math.cos(2 * a)), lat=(0.17, -0.44, 0.33 + 0.02 * math.cos(2 * a)), lblade=(-4, 82), slide=0.04)
        c = blend_pose(BASE, c, k)
        # the last step nearly trips him
        w = math.sin(math.pi * clamp((t - 1.0) / 0.42, 0, 1)) ** 2
        c = add(c, hips=(0, 0.05 * w, -0.03 * w), hipr=(-7 * w, 0, 0), chest=(-5 * w, 0, 0), look=(0, 5 * w, 0), hat=(9 * w, 0, 0.35 * w, 0))
        c["at"] = tuple(V(c["at"]) + V((0, 0, 0.05 * math.sin(math.pi * clamp((t - 1.02) / 0.36, 0, 1)))))
        return c
    return F.clip("Retreat", L, at, wind=lambda t: (0, -7.0 * smooth(t / 0.15) * (1 - smooth((t - 0.95) / 0.2)), 0.6))


COVER = dict(lat=(0.15, -0.46, 0.30), lblade=(-6, 82), ledge=0, poll=(0.9, 0.2, -0.5))


def fork_thrust():
    """I. Forkenstoß: a quick stab past the rim of the lid, then all his weight behind the second one."""
    L = 2.0
    s = action("ForkThrust", L)
    k = s.key
    k(0.06, world=1, slide=0.30).key(0.22, world=0, slide=0.04).key(1.50, world=0, slide=0.02).key(1.78, world=1, slide=0.30)
    k(0.05, edge=80).key(0.24, edge=86).key(1.52, edge=86)
    # behind the lid
    k(0.28, hips=(-0.01, 0.07, -0.17), hipr=(9, 0, -16), spine=(8, 0, -8), chest=(8, 0, -10), look=(3, 3, 0), at=(-0.40, 0.17, 0.10), blade=(8, 8), polr=(-0.5, 0.8, 0.3), hat=(3, 0, 0, 0), peek=(0, 0), **COVER)
    k(0.34, at=(-0.40, 0.20, 0.10), blade=(8, 8))
    # first stab
    k(0.43, hips=(0.01, -0.12, -0.19), hipr=(10, 0, 18), spine=(8, 0, 6), chest=(7, 0, 9), look=(-2, 2, 0), at=(-0.22, -0.55, 0.16), blade=(4, 11), polr=(-0.8, 0.35, 0.25), hat=(-5, 0, 0, 0.004))
    k(0.48, hips=(0.01, -0.13, -0.19), at=(-0.21, -0.57, 0.17))
    k(0.66, hips=(-0.01, 0.0, -0.18), hipr=(8, 0, -14), spine=(6, 0, -8), chest=(6, 0, -12), at=(-0.40, 0.12, 0.12), blade=(6, 8), polr=(-0.5, 0.8, 0.3), hat=(4, 0, 0, 0))
    k(0.60, lat=(0.16, -0.45, 0.28), lblade=(-6, 82), ledge=0)
    k(0.84, hips=(-0.02, 0.05, -0.20), hipr=(6, 0, -28), spine=(4, 0, -12), chest=(3, 0, -16), look=(6, 2, 0), at=(-0.42, 0.23, 0.10), blade=(8, 5), lat=(0.20, -0.44, 0.26), lblade=(-6, 82), ledge=8)
    k(0.90, at=(-0.42, 0.25, 0.10))
    # the second one with a long step
    k(1.01, hips=(0.01, -0.30, -0.27), hipr=(14, 0, 26), spine=(9, 0, 10), chest=(8, 0, 14), look=(-4, -2, 0), at=(-0.17, -0.60, 0.21), blade=(2, 13), polr=(-0.8, 0.35, 0.25), hat=(-9, 0, 0, 0.012), lat=(0.40, -0.18, 0.16), lblade=(10, 74), ledge=46, poll=(0.8, 0.5, -0.4))
    k(1.07, hips=(0.01, -0.34, -0.30), hipr=(15, 0, 29), spine=(9, 0, 11), chest=(8, 0, 16), at=(-0.15, -0.64, 0.22), blade=(2, 14))
    k(1.24, hips=(0.01, -0.33, -0.30), hipr=(15, 0, 28), spine=(9, 0, 11), chest=(8, 0, 15), look=(-4, -1, 0), at=(-0.15, -0.62, 0.21), blade=(2, 13), lat=(0.41, -0.16, 0.15), lblade=(10, 72), ledge=48, hat=(2, 0, 0, 0))
    # and quickly back behind the wood
    k(1.50, hips=(-0.01, -0.06, -0.16), hipr=(7, 0, 4), spine=(7, 0, -4), chest=(8, 0, -8), look=(2, 2, 0), at=(-0.46, -0.14, 0.12), blade=(-4, 40), polr=(-0.8, 0.6, 0.0), hat=(0, 0, 0, 0), lat=(0.22, -0.42, 0.18), lblade=(-4, 83), ledge=12)
    k(1.76, at=tuple(V(STAND) + V((0, 0, 0.04))), blade=(-18, 82))
    k(0.10, lf=(0.055, -0.09, 0, 0, 14)).key(0.22, lf=(0.05, -0.10, 0.03, 8, 12)).key(0.42, lf=(0.04, -0.32, 0.0, 0, 10)).key(0.60, lf=(0.04, -0.32, 0, 0, 10)).key(1.32, lf=(0.04, -0.32, 0, 0, 10)).key(1.50, lf=(0.05, -0.18, 0.05, 6, 12)).home(1.66, "lf")
    k(0.22, rf=(0.06, 0.14, 0, 4, 26)).key(0.44, rf=(0.06, 0.16, 0, 26, 24)).key(0.66, rf=(0.06, 0.14, 0, 8, 26)).key(0.82, rf=(0.06, 0.12, 0.01, 18, 24)).key(0.94, rf=(0.06, -0.36, 0.09, 0, 14)).key(1.03, rf=(0.06, -0.72, 0, -6, 12)).key(1.08, rf=(0.06, -0.72, 0, 0, 12)).key(1.26, rf=(0.06, -0.72, 0, 0, 12)).key(1.42, rf=(0.06, -0.28, 0.08, 10, 18)).home(1.60, "rf")
    s.home()
    return F.scored("ForkThrust", s, follow=False)


RAM, POP, TOSS, SMASH = 0.56, 0.96, 1.27, 1.66
SPOT = V((-0.06, -1.24, 0.0))    # where he digs
TARGET = V((0.0, -3.0, 1.50))   # the face of the enemy


def earth_toss():
    """II. Aufgegabelt: he does what he has done all his life, only that somebody stands in the way."""
    L = 2.5
    s = action("EarthToss", L, lag={})
    k = s.key
    k(0.08, own=1).key(0.22, own=0).key(2.10, own=0).key(2.26, own=1)
    k(0.04, back=0).key(0.32, back=1, rest=True).key(1.96, back=1, rest=True).key(2.24, back=0)
    k(0.24, both=0).key(0.40, both=1).key(1.80, both=1).key(1.94, both=0)
    k(0.05, world=1, slide=0.30, edge=80).key(0.30, world=0, slide=-0.30, edge=88).key(1.90, world=0, slide=-0.24, edge=88).key(2.24, world=1, slide=0.30, edge=80)
    k(0.0, gap=0.34).key(0.44, gap=0.34).key(0.62, gap=0.44).key(0.9, gap=0.44).key(1.06, gap=0.34).key(1.30, gap=0.24).key(1.9, gap=0.24)
    k(0.16, lat=(0.42, -0.18, 0.14), lblade=(6, 82), ledge=50).key(2.14, lat=(0.42, -0.18, 0.12), lblade=(6, 82), ledge=50)  # over the shoulder with it
    k(0.16, lh=(0.42, -0.18, 0.14), lfin=(0, 6), lpalm=(-90, 0), lhand=(0.2, 0.6)).key(0.27, lh=(0.32, -0.36, 0.26), lfin=(-20, 10), lpalm=(-110, 0), lhand=(0.4, 0.2)).key(0.38, lh=(0.02, -0.52, 0.30), lfin=(-60, 0), lpalm=(-150, 0), lhand=(0, 0.8))
    k(1.86, lh=(0.10, -0.50, 0.30), lfin=(-50, 0), lpalm=(-140, 0), lhand=(0, 0.8)).key(2.00, lh=(0.38, -0.30, 0.20), lfin=(0, 0), lpalm=(-96, 0), lhand=(0.3, 0.2)).key(2.14, lh=(0.42, -0.18, 0.12), lfin=(0, 6), lpalm=(-90, 0), lhand=(0.1, 0.6))
    DIG = dict(polr=(-0.9, 0.4, 0.1), poll=(0.9, 0.0, -0.3))
    # up, and with all his weight down into the field
    k(0.24, hips=(0.0, 0.02, -0.06), hipr=(4, 0, 4), spine=(2, 0, -2), chest=(2, 0, -4), look=(0, 16, 0), at=(-0.32, -0.34, 0.42), blade=(2, -10), **DIG)
    k(0.42, hips=(0.0, 0.0, 0.0), hipr=(-2, 0, -4), spine=(-4, 0, -4), chest=(-6, 0, -6), look=(0, 26, 0), at=(-0.33, -0.31, 0.57), blade=(17, -60), hat=(-4, 0, 0, 0.0), **DIG)
    k(RAM - 0.02, hips=(0.0, -0.12, -0.22), hipr=(18, 0, -2), spine=(12, 0, -2), chest=(10, 0, -4), look=(0, 26, 0), at=(-0.25, -0.38, 0.36), blade=(12, -60), hat=(8, 0, 0.2, 0))
    k(RAM + 0.04, hips=(0.0, -0.13, -0.25), hipr=(20, 0, -2), spine=(12, 0, -2), chest=(11, 0, -4), at=(-0.25, -0.38, 0.35), blade=(12, -61))
    # it sits deep: he works it loose
    k(0.68, hips=(-0.01, -0.11, -0.25), at=(-0.27, -0.35, 0.34), blade=(14, -58), look=(0, 24, 3), hipr=(18, 0, -4)).key(0.76, hips=(0.01, -0.12, -0.27), at=(-0.24, -0.35, 0.33), blade=(10, -58), look=(0, 24, -3), hipr=(18, 0, 0))
    k(0.84, hips=(0.0, -0.05, -0.27), hipr=(14, 0, -4), spine=(11, 0, -4), chest=(10, 0, -5), at=(-0.27, -0.12, 0.22), blade=(11, -46))
    k(POP, hips=(0.0, 0.07, -0.34), hipr=(12, 0, -8), spine=(12, 0, -5), chest=(12, 0, -7), look=(0, 20, 0), at=(-0.28, 0.10, 0.03), blade=(10, -20), polr=(-0.7, 0.8, 0.2), poll=(0.9, 0.1, -0.3), hat=(-3, 0, 0.2, 0))
    k(1.06, hips=(0.0, 0.08, -0.33), hipr=(12, 0, -10), spine=(12, 0, -6), chest=(11, 0, -8), look=(0, 12, 0), at=(-0.28, 0.10, 0.05), blade=(10, -16))
    # and over with it
    k(1.17, hips=(0.0, -0.06, -0.17), hipr=(6, 0, -2), spine=(4, 0, -2), chest=(3, 0, -3), look=(0, 2, 0), at=(-0.24, -0.14, 0.26), blade=(7, 2), hat=(-6, 0, 0.1, 0.004))
    k(TOSS, hips=(0.0, -0.17, -0.06), hipr=(0, 0, 8), spine=(-4, 0, 2), chest=(-7, 0, 2), look=(0, -8, 0), at=(-0.13, -0.28, 0.42), blade=(3, 26), polr=(-0.8, 0.5, 0.0), poll=(0.9, 0.0, -0.4), hat=(-10, 0, 0.0, 0.014))
    k(1.38, hips=(0.0, -0.20, -0.05), hipr=(-3, 0, 12), spine=(-6, 0, 3), chest=(-9, 0, 4), look=(0, -8, 0), at=(-0.13, -0.28, 0.45), blade=(2, 50), hat=(4, 0, 0, 0))
    k(1.56, hips=(0.0, -0.18, -0.08), hipr=(0, 0, 11), spine=(-3, 0, 2), chest=(-5, 0, 2), look=(0, -3, 0), at=(-0.16, -0.31, 0.42), blade=(2, 55))
    k(1.78, hips=(0.0, -0.10, -0.10), hipr=(4, 0, 11), spine=(3, 0, 0), chest=(4, 0, -3), look=(3, -2, 5), at=(-0.26, -0.31, 0.34), blade=(-4, 58), hat=(0, 0, 0, 0))
    k(2.14, at=tuple(V(STAND) + V((0.01, -0.02, 0.07))), blade=(-18, 80), polr=BASE["polr"])
    k(0.26, lf=(0.05, -0.10, 0.02, 6, 12)).key(0.46, lf=(0.05, -0.26, 0.05, 0, 12)).key(0.56, lf=(0.06, -0.36, 0, 0, 12)).key(1.76, lf=(0.06, -0.36, 0, 0, 12)).key(1.92, lf=(0.05, -0.20, 0.05, 6, 12)).home(2.08, "lf")
    k(0.40, rf=(0.06, 0.12, 0, 0, 26)).key(0.60, rf=(0.06, 0.13, 0, 30, 24)).key(0.90, rf=(0.08, 0.14, 0, 2, 28)).key(1.10, rf=(0.08, 0.14, 0, 0, 28)).key(1.32, rf=(0.06, 0.13, 0, 38, 24)).key(1.60, rf=(0.06, 0.13, 0, 34, 24)).key(1.84, rf=(0.06, 0.12, 0, 6, 26)).home(2.0, "rf")
    s.home()
    seen = {}
    on_fork = W(NECK_S + 33, 0, 9.5) * K

    def at(c, t):
        c["hole"] = (SPOT.x, SPOT.y, smooth((t - POP + 0.14) / 0.10) * (1 - smooth((t - 2.15) / 0.3)))
        if t < POP - 0.10 or t > SMASH:
            return c
        c["load"] = on_fork
        if t >= TOSS:  # it leaves the prongs and turns over in the air
            if not seen:
                q = F.perform(Pose(BONES), dict(s.at(TOSS), load=on_fork), TOSS)
                seen["p"], seen["q"] = q.t["Clod"] + BONES.head["Clod"], q.q["Clod"].copy()
            u = (t - TOSS) / (SMASH - TOSS)
            p_ = seen["p"].lerp(TARGET, u) + V((0, 0, 0.44 * 4 * u * (1 - u) * 0.5))
            c["load"] = None
            c["thrown"] = (p_, euler(x=250 * u, y=40 * u) @ seen["q"])
        c["lump"] = 0.2 + 0.66 * smooth((t - POP + 0.10) / 0.12)
        return c
    return F.scored("EarthToss", s, follow=False, extra=at)


def hit():
    """The lid takes it, he takes the lid. The hat ends up over his eyes; he throws it back with his head."""
    L = 1.15
    s = action("Hit", L, lag={})
    k = s.key
    st = lambda *d: tuple(V(STAND) + V(d))
    k(0.07, hips=(0.02, 0.13, -0.10), hipr=(-7, 3, 20), spine=(-6, 3, 5), chest=(-8, 4, 6), look=(14, 14, 8), at=st(0.02, 0.07, 0.02), blade=(-10, 84), lat=(0.26, -0.17, 0.26), lblade=(18, 66), ledge=14)
    k(0.13, hat=(16, -5, 0.5, 0.012)).key(0.24, hat=(24, -7, 1.0, 0.0)).key(0.58, hat=(23, -6, 1.0, 0)).key(0.68, hat=(26, -6, 1.0, 0.0)).key(0.80, hat=(-9, 2, 0.0, 0.015)).key(0.94, hat=(3, 0, 0, 0))
    k(0.18, hips=(0.02, 0.18, -0.16), hipr=(-4, 3, 22), spine=(-3, 3, 6), chest=(-3, 4, 7), look=(10, 16, 6), at=st(0.02, 0.10, 0.01), blade=(-8, 83), lat=(0.24, -0.20, 0.24), lblade=(14, 70), ledge=10)
    k(0.42, hips=(0.0, 0.10, -0.17), hipr=(9, 0, 13), spine=(9, 0, -2), chest=(9, 0, -4), look=(-6, 10, -4), at=st(0, 0.03, 0), blade=(-17, 85), lat=(0.20, -0.38, 0.26), lblade=(0, 82), ledge=8)
    k(0.66, hips=(0.0, 0.07, -0.16), hipr=(10, 0, 12), spine=(9, 0, -3), chest=(10, 0, -5), look=(4, 17, 3)).key(0.78, look=(2, -17, -2), hipr=(4, 0, 12), chest=(3, 0, -5), hips=(0, 0.05, -0.10))
    k(0.03, rf=(0.055, 0.11, 0, 0, 26)).key(0.12, rf=(0.06, 0.24, 0.05, 10, 28)).key(0.20, rf=(0.07, 0.36, 0, 2, 30)).key(0.52, rf=(0.07, 0.36, 0, 10, 30)).key(0.66, rf=(0.06, 0.24, 0.05, 14, 28)).home(0.80, "rf")
    k(0.10, lf=(0.055, -0.09, 0, -14, 14)).key(0.24, lf=(0.055, -0.09, 0, 0, 14))
    s.home()
    return F.scored("Hit", s, follow=False)


def victory():
    """He is still standing. He cannot believe it either."""
    L = 3.6
    s = action("Victory", L, lag={})
    k = s.key
    # looks at himself, at the enemy, at himself
    k(0.24, look=(-22, 10, 0), peek=(-0.8, 0), hips=(0, 0.02, -0.06)).key(0.46, look=(20, 14, 0), peek=(0.8, 0), chest=(6, 0, -2)).key(0.66, look=(0, -4, 4), peek=(0, 0.4), hips=(0, 0.02, -0.05), hipr=(2, 0, 10), chest=(2, 0, -4))
    k(0.30, own=1, slung=0).key(0.62, own=0, slung=1).key(3.02, own=0, slung=1).key(3.30, own=1, slung=0)
    k(0.62, lh=(0.40, -0.36, 0.16), lfin=(0, 20), lpalm=(-90, 20), lhand=(0.2, 0.4))
    k(0.60, world=1, slide=0.30).key(0.80, world=0, slide=0.24).key(2.86, world=0, slide=0.24).key(3.10, world=1, slide=0.30)
    # down, and up goes the fork, twice
    k(0.84, hips=(0, 0.02, -0.20), hipr=(12, 0, 10), spine=(8, 0, 0), chest=(8, 0, -2), look=(0, 6, 0), at=(-0.44, -0.30, 0.22), blade=(-14, 78), lh=(0.38, -0.34, 0.10), lfin=(0, 10), lpalm=(-90, 0), lhand=(0, 0.9), hat=(5, 0, 0, 0))
    UP = dict(hipr=(-4, 0, 10), spine=(-5, 0, 0), chest=(-9, 0, -4), polr=(-0.9, 0.3, -0.3), poll=(0.9, 0.3, -0.5), lfin=(20, 74), lpalm=(-70, 10), lhand=(0, 1))
    k(1.04, hips=(0, -0.01, 0.02), look=(-4, -18, 0), at=(-0.43, -0.38, 0.84), blade=(-24, 84), lh=(0.52, -0.22, 0.56), **UP)
    k(1.04, root=(0, 0, 0.05, 0)).key(0.90, root=(0, 0, 0, 0), rest=True).key(1.12, root=(0, 0, 0.08, 0)).key(1.26, root=(0, 0, 0, 0), rest=True)
    k(1.32, hips=(0, 0.01, -0.13), look=(-2, -8, 0), at=(-0.44, -0.34, 0.58), blade=(-18, 82), lh=(0.48, -0.28, 0.36), hipr=(3, 0, 10), spine=(2, 0, 0), chest=(0, 0, -4), polr=(-0.9, 0.35, -0.3))
    k(1.52, hips=(0, -0.01, 0.02), look=(-4, -22, 0), at=(-0.43, -0.38, 0.90), blade=(-24, 86), lh=(0.52, -0.22, 0.60), **UP)
    k(1.38, root=(0, 0, 0, 0), rest=True).key(1.54, root=(0, 0, 0.09, 0)).key(1.70, root=(0, 0, 0, 0), rest=True)
    # the landing puts the hat over his eyes
    k(1.10, hat=(-6, 0, 0, 0.0)).key(1.30, hat=(6, 0, 0.1, 0)).key(1.56, hat=(-8, 0, 0, 0.012)).key(1.72, hat=(10, 3, 0.4, 0.02)).key(1.84, hat=(25, 5, 1, 0))
    k(1.86, hips=(0, 0.01, -0.12), hipr=(6, 0, 10), spine=(4, 0, 0), chest=(4, 0, -4), look=(0, 12, 0), at=(-0.45, -0.32, 0.54), blade=(-16, 83), lh=(0.42, -0.34, 0.30), lfin=(10, 40), lpalm=(-80, 20), lhand=(0.2, 0.3))
    k(2.10, look=(-8, 8, -5), hips=(0, 0.02, -0.08), at=(-0.46, -0.28, 0.40), blade=(-16, 84))
    # one finger under the brim, up again
    TIP = dict(lfin=(-34, 62), lpalm=(-192, 24), poll=(0.95, 0.1, -0.35), lhand=(0.0, 0.45))
    k(2.30, lh=(0.12, -0.44, 0.72), look=(0, 6, 0), **TIP).key(2.42, lh=(0.10, -0.40, 0.76), hat=(26, 5, 1, 0), look=(0, 6, 0), **TIP)
    k(2.60, lh=(0.12, -0.38, 0.90), hat=(-9, 1, 0, 0.006), look=(0, -8, 3), hipr=(1, 0, 11), chest=(0, 0, -4), spine=(0, 0, 0), peek=(0, 0.3), **TIP)
    k(2.78, lh=(0.20, -0.42, 0.82), hat=(-2, 0, 0, 0), look=(4, -7, 5), lfin=(-20, 60), lpalm=(-150, 20), lhand=(0.1, 0.3))
    k(3.04, lh=(0.40, -0.34, 0.24), lfin=(0, 0), lpalm=(-90, 0), lhand=(0.1, 0.5), look=(3, 2, 0), poll=(0.8, 0.4, -0.5))
    k(3.08, at=tuple(V(STAND) + V((0, 0, 0.04))), blade=(-20, 85), polr=BASE["polr"])
    k(0.90, lf=BASE["lf"], rf=BASE["rf"]).key(1.10, lf=(0.055, -0.09, 0, 30, 14), rf=(0.055, 0.11, 0, 34, 26)).key(1.26, lf=BASE["lf"], rf=BASE["rf"]).key(1.40, lf=BASE["lf"], rf=BASE["rf"]).key(1.54, lf=(0.055, -0.09, 0, 32, 14), rf=(0.055, 0.11, 0, 36, 26)).key(1.70, lf=BASE["lf"], rf=BASE["rf"])
    s.home()
    return F.scored("Victory", s, follow=False)


FOOT_OF_FORK = F.pelvis + V(STAND) - aim(*BASE["blade"]) * (BASE["slide"] - BUTT * K)


def death():
    """He goes down like what he pretended to be: a scarecrow somebody has pushed over. The hat rolls on."""
    L = 3.6
    s = action("Death", L, lag={})
    k = s.key
    st = lambda *d: tuple(V(STAND) + V(d))
    k(0.09, hips=(0.02, 0.10, -0.08), hipr=(-10, 3, 20), spine=(-9, 3, 5), chest=(-12, 4, 6), look=(12, -14, 8), at=st(0.02, 0.08, 0.02), blade=(-10, 84), lat=(0.40, -0.16, 0.14), lblade=(24, 70), ledge=40, hat=(-6, 0, 0, 0.01))
    k(0.44, hips=(0.0, 0.06, -0.13), hipr=(8, 0, 10), spine=(10, 0, 0), chest=(12, 0, -2), look=(0, 30, 4), at=st(0, 0.02, 0), blade=(-18, 86), lat=(0.36, -0.22, 0.02), lblade=(14, 66), ledge=50, hat=(4, 0, 0, 0))
    k(0.70, hips=(0.01, 0.06, -0.17), hipr=(4, 2, 10), spine=(8, 2, 0), chest=(9, 2, -2), look=(4, 22, 9), rh=(-0.46, -0.24, 0.16), rfin=(-10, 0), rpalm=(80, 0), rhand=(0.3, 0))
    # the strings are cut
    k(0.66, hold=1).key(0.78, hold=0)
    k(0.98, hips=(0.0, 0.22, -0.50), hipr=(-6, 2, 8), spine=(6, 0, 0), chest=(4, 0, 0), look=(4, 14, 10), rh=(-0.44, -0.30, 0.10), rfin=(-30, -20), rpalm=(60, 0), lat=(0.44, -0.24, 0.02), lblade=(24, 60), ledge=60)
    k(1.20, hips=(0.0, 0.40, -0.70), hipr=(-22, 2, 6), spine=(4, 0, 0), chest=(2, 0, 0), look=(2, -8, 8), rh=(-0.58, -0.16, 0.36), rfin=(-75, 10), rpalm=(0, 60), rhand=(0.4, 0), lat=(0.58, -0.12, 0.34), lblade=(60, 30), ledge=120)
    k(1.44, hips=(0.0, 0.46, -0.80), hipr=(-79, 1, 3), spine=(-1, 0, 0), chest=(0, 0, 0), look=(0, -64, 4), rh=(-0.80, 0.52, -0.03), rfin=(-90, -2), rpalm=(0, 88), rhand=(0.2, 0), lat=(0.76, 0.50, 0.02), lblade=(90, 4), ledge=182)
    k(1.52, hips=(0.0, 0.46, -0.79), hipr=(-83, 1, 3), look=(0, -66, 4), rh=(-0.81, 0.52, 0.02))
    k(1.62, hips=(0.0, 0.46, -0.815), hipr=(-87, 1, 3), spine=(2, 1, 0), chest=(3, 1, 0), look=(4, -72, 8), rh=(-0.80, 0.50, -0.02), rfin=(-90, -3), lat=(0.77, 0.52, -0.02), lblade=(90, 2), ledge=180)
    k(2.10, look=(10, -74, 14), rest=True, hips=(0.0, 0.46, -0.815), hipr=(-87, 1, 3))
    k(0.72, polr=BASE["polr"], poll=BASE["poll"]).key(1.08, polr=(-0.22, -0.1, -0.72), poll=(0.22, -0.1, -0.72)).key(1.48, polr=(-0.2, -0.9, 0.35), poll=(0.2, -0.9, 0.35))
    k(0.10, rf=(0.055, 0.11, 0, 0, 26)).key(0.22, rf=(0.06, 0.22, 0.04, 10, 28)).key(0.34, rf=(0.06, 0.28, 0, 0, 28)).key(0.84, rf=(0.08, 0.26, 0, 14, 26)).key(1.02, rf=(0.10, 0.16, 0.02, 4, 26)).key(1.24, rf=(0.12, -0.24, 0.0, 0, 30)).key(1.44, rf=(0.14, -0.50, 0.02, -46, 36)).key(1.60, rf=(0.14, -0.54, 0.012, -66, 38)).key(1.80, rf=(0.14, -0.54, 0.012, -68, 42))
    k(0.60, lf=(0.055, -0.09, 0, 0, 14)).key(0.98, lf=(0.07, -0.09, 0, 0, 16)).key(1.18, lf=(0.09, -0.26, 0.01, 0, 20)).key(1.40, lf=(0.11, -0.50, 0.03, -46, 26)).key(1.56, lf=(0.12, -0.55, 0.012, -66, 32)).key(1.76, lf=(0.12, -0.55, 0.012, -70, 36))
    k(0.70, sit=0).key(1.06, sit=1)
    k(0.6, eyes=1).key(1.64, eyes=1).key(1.72, eyes=0.001)
    seen = {}
    OFF, DOWN, FLAT = 1.14, 1.52, 2.55     # the hat leaves the head, touches the ground, begins to fall over
    RAD = 0.285
    # it rolls in a bow around his left side
    A, B, C = V((0.62, 0.86, 0)), V((1.30, 0.30, 0)), V((0.92, -0.62, 0))
    bow = lambda u: A * (1 - u) ** 2 + B * 2 * u * (1 - u) + C * u * u
    tang = lambda u: ((B - A) * (1 - u) + (C - B) * u).normalized()

    def rolling(t):
        u = clamp((t - DOWN) / 1.25, 0, 1)
        u = u * (2 - u)
        d = tang(u)
        side = V((0, 0, 1)).cross(d)
        gone = 2.1 * u
        base = frame_of(d, d.cross(side)).to_quaternion()  # x -> d
        m = Matrix((d, side.cross(d), side)).transposed().to_quaternion()
        w = max(t - FLAT, 0)
        tilt = 78 * smooth(w / 0.30) + (9 * math.exp(-6 * (w - 0.30)) * math.sin(22 * (w - 0.30)) if w > 0.30 else 0)
        tilt += 7 * math.sin(5 * u) * (1 - smooth(w / 0.2))
        q = turn(d, tilt) @ m @ turn((0, 0, 1), -math.degrees(gone / RAD))
        c_ = math.sin(rad(clamp(tilt, 0, 90)))
        hop = 0.10 * abs(math.sin(math.pi * clamp((t - DOWN) / 0.26, 0, 1)))
        z = RAD * math.cos(rad(clamp(tilt, 0, 90))) + 0.05 * c_ + hop
        return bow(u) + V((0, 0, z)), q

    def at(c, t):
        # the fork stands for a moment without him, then topples to his right
        u = clamp((t - 0.92) / 0.62, 0, 1) ** 2.2
        w = t - 1.54
        pit = 86 - 85.2 * u + (4.5 * max(math.sin(min(w / 0.2, 1) * math.pi), 0) if w > 0 else 0)
        c["wblade"], c["wedge"] = (-20 - 58 * u, pit), 80 + 10 * smooth(u)
        c["wat"] = tuple(FOOT_OF_FORK + V((-0.24 * u, -0.05 * u, 0.035 * u)) + aim(*c["wblade"]) * -BUTT * K)
        if t > OFF:
            if not seen:
                q = F.perform(Pose(BONES), dict(s.at(OFF)), OFF)
                G_, H = q.world("Hat")
                seen["p"], seen["q"] = H["Hat"].copy(), G_["Hat"].copy()
            if t < DOWN:
                v = (t - OFF) / (DOWN - OFF)
                p1, q1 = rolling(DOWN)
                c["hatw"] = (seen["p"].lerp(p1, v) + V((0, 0, 0.42 * 4 * v * (1 - v))), seen["q"].slerp(q1, smooth(v)))
            else:
                c["hatw"] = rolling(t)
        return c
    return F.scored("Death", s, follow=False, extra=at, ground=True, loose=("Weapon", "Rag", "Hat", "Offhand", "Lid", "Clod", "Divot", "Sickle", "Pouch", "Rope", "Apron", "LeftFlap", "RightFlap", "RightPauldron"))


def springs():
    out = []
    th = lambda sd, a, b: (f"{sd}UpLeg", a, b)
    for sd, s in SIDES:
        out.append(Spring([f"{sd}FlapFront"], stiff=0.30, damp=0.60, gravity=0.2, avoid=[th(sd, 0.135, 0.13)], side=(s, -0.5, 0.1)))
        out.append(Spring([f"{sd}FlapBack"], stiff=0.30, damp=0.60, gravity=0.2, avoid=[th(sd, 0.140, 0.135)], side=(0.2 * s, 1, 0.3), floor=0.02))
    out.append(Spring(["Apron1", "Apron2", "Apron3"], stiff=0.13, damp=0.66, gravity=0.7, soften=0.9, floor=0.04, lay=True, bend=45, sail=0.2, avoid=[th("Left", 0.165, 0.155), th("Right", 0.165, 0.155), ("LeftLeg", 0.14, 0.13), ("RightLeg", 0.14, 0.13)], side=(0, -1, 0.4)))
    out.append(Spring(["RopeEnd1", "RopeEnd2"], stiff=0.05, damp=0.84, gravity=1.0, bend=50, floor=0.02, avoid=[th("Right", 0.185, 0.175)], side=(0, -1, 0.2)))
    out.append(Spring(["Sickle"], stiff=0.06, damp=0.86, gravity=0.8, floor=0.03, avoid=[th("Right", 0.15, 0.15)], side=(-1, 0.2, 0.1)))
    out.append(Spring(["Pouch"], stiff=0.16, damp=0.74, gravity=0.5, avoid=[th("Left", 0.15, 0.15)], side=(1, -0.6, 0.1)))
    out.append(Spring(["Rag1", "Rag2"], stiff=0.03, damp=0.86, gravity=0.8, bend=60, sail=1.0, floor=0.02))
    return out


def build():
    r = rig()
    ms = meshes(r)
    for m in ms:
        m.scale(K)
    r.scaled(K)
    todo = (idle, walk, charge, retreat, fork_thrust, earth_toss, hit, victory, death)
    if "CLIPS" in os.environ:
        names = os.environ["CLIPS"].lower().split(",")
        todo = [f for f in todo if f.__name__.replace("_", "") in names]
    hidden = ("Clod", "Divot")
    clips = [F.apose(((-0.86, -0.05, 0.80), (0, 0, 1), (1, 0, 0)), ((0.90, -0.05, 0.36), (0, 0, 1), (0.25, -1, 0)), hidden), *[f() for f in todo]]
    if "CHECK" in os.environ:
        F.strain(clips, skip=("Weapon", "Clod", "Divot", "Hat", "Rag"))
    if "COUNT" in os.environ:
        tri = {}
        for m in ms:
            b = max(m.w[0], key=m.w[0].get) if m.w and m.w[0] else "?"
            tri[b] = tri.get(b, 0) + sum(len(f) - 2 for f in m.f)
        print(sorted(tri.items(), key=lambda x: -x[1])[:24])
    return dict(meshes=ms, rig=r, clips=clips, springs=springs(), options=dict(gradient=0.06, whole_facets=True, ao_inset=0.22, ao_floor={"cloth": 0.5, "foliage": 0.5}, apart=("Weapon", "Offhand", "Lid", "Rag", *hidden)),
                sheet=[("rest", 0, 0), ("rest", 90, 0), ("rest", 180, 0), ("rest", 32, 8)])
