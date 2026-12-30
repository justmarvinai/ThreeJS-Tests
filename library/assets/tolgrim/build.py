"""Tolgrim, der Sturmläuter: legendary champion, designed here (no reference picture).

He cast the bell that was to warn of the end. It rang, nobody listened. Since then he carries the
belfry on his back and rings the alarm himself: a bell for a helmet, chimes for a beard, a church
window full of molten bronze in his chest, a hammer whose head is a bell.

Unit while modelling: centimetres, `K` turns them into metres. X = his left, -Y = front, Z = up.
The bind pose is an A-pose. Weapon space W(s, e, f): s along the shaft towards the head with 0 in
the right fist, e towards the mouth of the bell, f across.
"""
import math
import os
import random

from kit import *
from kit.armor import *
from kit.fighter import *

K = 0.01

# dark iron, bronze under verdigris, parchment, embers
I, IL, ID, IX = "#474544", "#5a5754", "#343231", "#1c1b1c"
RIM, RIML = "#98928e", "#b5aea6"
B, BL, BD = "#a06f3f", "#c08d4e", "#6d4729"
VG, VGL, VGD = "#4d8578", "#6ba393", "#365f56"
G, GL, GD = "#d3a349", "#e6bf6a", "#94692a"
CLOTH, CLOTHL, CLOTHD, BURNT = "#c0b08c", "#c9ba97", "#8f7f60", "#3a2c24"
SUIT, SUITL, VOID = "#2b272a", "#383338", "#090708"
STRAP, STRAPD = "#4d3728", "#332319"
WOOD, WOODL, WOODD = "#533a29", "#684a34", "#38261b"
WAX, WAXL, WAXD = "#dccba4", "#eee0bf", "#b19d76"
EMBER, HOT, RED = "#ffae14", "#ffd84a", "#ff8e0a"
PALE, WARM = "#efe6d8", "#ffe9b8"
PATINA = (VG, VG, VGL, VGD)

S = Smith(pale=PALE, warm=WARM, wall=IX, gold=(G, GL, GD))
SIDES = (("Left", 1), ("Right", -1))
TOP_Y = 2.0  # the trunk sits a little behind the hips' axis


def glowing(m, seed=0, cols=(EMBER, EMBER, HOT, RED, "#ffba24")):
    rnd = random.Random(seed)
    return m.paint(lambda c, n: rnd.choice(cols), "glow")


def patina(m, seed=0, cols=PATINA):
    rnd = random.Random(seed)
    return m.paint(lambda c, n: rnd.choice(cols))


def rivet(p, n, r=0.9, col=G):
    """Low dome on a plate at p, looking along n."""
    n = V(n).normalized()
    s = n.orthogonal().normalized()
    t = n.cross(s)
    ring_ = lambda rr, h: [V(p) + n * h + (s * math.cos(TAU * i / 5) + t * math.sin(TAU * i / 5)) * rr for i in range(5)]
    return loft([ring_(r, -0.3), ring_(r * 0.55, r * 0.6)], col, "gold", cap=(False, True), cols=[GD if col == G else col], jit=0.05).paint(GL if col == G else col, where=lambda c, nn: nn.dot(n) > 0.9)


def loop(c, a, b, r, w, n=7, col=G, start=0.0, end=math.pi, mat="gold"):
    """Handle: arc in the plane of a and b around c, from start to end."""
    a, b = V(a), V(b)
    path = [V(c) + a * (r[0] * math.cos(start + (end - start) * i / n)) + b * (r[1] * math.sin(start + (end - start) * i / n)) for i in range(n + 1)]
    return S.golden(tube(path, w, 5, col, mat, up=a.cross(b), jit=0.04), 0.1)


def chain_links(p0, p1, size=3.4, thick=0.62, col=(G, GD)):
    """Row of diamond-shaped links, each turned a quarter against the one before."""
    p0, p1 = V(p0), V(p1)
    d = p1 - p0
    n = max(int(d.length / (size * 1.45)), 1)
    out = []
    ax = d.normalized()
    u = ax.orthogonal().normalized()
    w = ax.cross(u)
    for i in range(n):
        c = p0 + d * ((i + 0.5) / n)
        s = u if i % 2 else w
        k = size
        path = [c + ax * k, c + s * k * 0.56, c - ax * k, c - s * k * 0.56]
        o = ax.cross(s)
        rings = []
        for q in path:
            v = (q - c).normalized()
            rings.append([q + v * thick, q + o * thick, q - v * thick, q - o * thick])
        out.append(loft(rings, col[i % 2], "gold", closed=True, jit=0.08))
    return merge(out)


# ------------------------------------------------------------------ skeleton
SH = P(36, 3, 171)
ARM = Arm(SH, 49, 36, 69, 0.300)
AP, HP, W = ARM.at, ARM.hand, ARM.weapon
EA, EH = ARM.along, ARM.out
GRIP_R = V((-ARM.grip.x, ARM.grip.y, ARM.grip.z))
PELVIS_Z = 97.0
HEAD_S, BUTT, MOUTH_E = 82.0, -50.0, 40.0      # hammer: centre of its head, end of the shaft, mouth of the bell
YOKE = P(0, 25, 248)
PULLEY = P(60, 29, 247)
CHIMES = (-50, -25, 0, 25, 50)
SMALL = ((-41, 12.0, 6.6), (-51, 9.5, 5.4))     # little bells on the beam: x, height, radius
GREAT_R, GREAT_H, GREAT_K = 1.22, 2.05, 0.115   # the great bell in metres; it hides in his chest, this small
GREAT_AT = P(0, 6, 126)
PIECES = 9
BANNER = [P(0, 39.5, 206), P(0, 41.5, 172), P(0, 43.5, 138), P(0, 45, 105), P(0, 46.5, 72)]
TAB = [P(0, -24, 98), P(0, -28, 77), P(0, -30, 57), P(0, -31, 38), P(0, -31.5, 18)]


def chime_at(a, z=173.0, k=1.0):
    return P(18.6 * k * math.sin(rad(a)), HELM_Y - 19.4 * k * math.cos(rad(a)), z)


HELM_Y = -9.0
BIG = 1.12  # the head was modelled a little small: everything on it grows from the neck
NECK = P(0, -4, 174)
big = lambda p: NECK + (V(p) - NECK) * BIG


def rig():
    r = humanoid(dict(
        hips=P(0, 2, PELVIS_Z), spine=P(0, 3, 111), chest=P(0, 4, 129), neck=P(0, -2, 173), head=P(0, -8, 183), top=P(0, -11, 216),
        shoulder=P(12, 5, 172), arm=SH, elbow=AP(36, 0, 0), wrist=AP(69, 0, 0), fingers=HP(65, 0, 0),
        leg=P(15.5, 2, 93), knee=P(20.5, 0, 52), ankle=P(23, 3, 12.5), toe=P(26.5, -14, 3.5), toeEnd=P(28.5, -31, 3.5),
    ))
    ARM.bones(r)
    for sd, s in SIDES:
        m = lambda p: V((p.x * s, p.y, p.z))
        r.add(f"{sd}Pauldron", m(P(30, 3, 180)), m(P(56, 3, 172)), f"{sd}Shoulder")
        r.add(f"{sd}PauldronLow", m(P(34, 3, 174)), m(P(60, 3, 158)), f"{sd}Shoulder")
        r.add(f"{sd}Knee", m(P(20.5, -2, 52)), m(P(20.5, -20, 52)), f"{sd}UpLeg")
        for i, (x, y, z, x1, y1, z1) in enumerate(((14, -18, 100, 21, -25, 70), (25, 2, 100, 37, 2, 66))):
            r.add(f"{sd}Tasset{i+1}", m(P(x, y, z)), m(P(x1, y1, z1)), "Hips")
        line = [P(12 + 8 * t, 21 + 5 * t, 99 - 74 * t) for t in (0, 0.34, 0.67, 1)]
        r.chain(f"{sd}SkirtBack", [m(p) for p in line], "Hips")
    r.chain("Tabard", TAB, "Hips")
    r.heel_y = 13.5
    # what the belfry carries
    r.add("Belfry", P(0, 24, 160), P(0, 24, 190), "Chest")
    r.add("Toll", YOKE, YOKE + V((0, 0, -27)), "Belfry")
    r.add("Clapper", YOKE + V((0, 0, -9)), YOKE + V((0, 0, -31)), "Toll")
    for i, (x, h, _) in enumerate(SMALL):
        r.add(f"SmallBell{i+1}", P(x, 25, 244), P(x, 25, 244 - h - 6), "Belfry")
    r.add("Rope1", PULLEY, PULLEY + V((0, 0, -76)), "Belfry")
    r.add("Rope2", PULLEY + V((0, 0, -76)), PULLEY + V((0, 0, -124)), "Rope1")
    for c, s in (("L", 1), ("R", -1)):
        r.chain(f"Banner{c}", [p + V((s * (13.5 + 0.03 * (206 - p.z)), 0, 0)) for p in BANNER], "Belfry")
    for i, a in enumerate(CHIMES):
        r.add(f"Chime{i+1}", big(chime_at(a)), big(chime_at(a, 173.0 - CHIME_L[i])), "Head")
    for i, (x, y, z, k) in enumerate(HIPBELLS):
        r.add(f"HipBell{i+1}", P(x, y, z), P(x, y, z - 13 * k), "Hips")
    # everything that glows can go out: these bones shrink
    r.add("Eyes", big(P(0, -14, 192)), big(P(0, -20, 192)), "Head")
    r.add("Core", P(0, -17, 138), P(0, -24, 138), "Chest")
    r.add("Lantern", P(0, 25, 261), P(0, 15, 261), "Belfry")
    r.add("RightFlames", P(-41, 3, 196), P(-41, 3, 206), "RightPauldron")
    r.add("LeftGlowShoulder", P(48, 3, 174), P(48, -6, 174), "LeftPauldron")
    r.add("LeftGlowArm", AP(52, 0, 0), AP(56, 0, 0), "LeftForeArm")
    r.add("LeftGlowHand", HP(30, 0, 0), HP(40, 0, 0), "LeftHand")
    r.add("Weapon", GRIP_R, GRIP_R + V((0, -10, 0)), "RightHand")
    r.add("WeaponTip", W(HEAD_S + 21, MOUTH_E - 4, 0), W(HEAD_S + 21, MOUTH_E - 4, 0) + V((0, -4, 0)), "Weapon")
    r.add("WeaponBase", W(HEAD_S - 21, MOUTH_E - 4, 0), W(HEAD_S - 21, MOUTH_E - 4, 0) + V((0, -4, 0)), "Weapon")
    r.add("WeaponGlow", W(HEAD_S, 14, 0), W(HEAD_S, 14, 0) + V((0, -4, 0)), "Weapon")
    for i in range(PIECES):
        r.add(f"Great{i+1}", GREAT_AT + V((0, 0, i * 0.5)), GREAT_AT + V((0, 0, i * 0.5 + 4)), "Root")
    r.add("GreatGlow", GREAT_AT, GREAT_AT + V((0, 0, 4)), "Root")
    r.add("Fallen", P(0, 4, 135), P(0, 4, 145), "Root")
    return r


CHIME_L = (13, 17, 20, 17, 13)
HIPBELLS = ((-27.5, -14.5, 95, 1.0), (-30.5, -4.5, 95, 0.8), (29.5, -9.5, 95, 0.75))


# ------------------------------------------------------------------ head: a bell with a face
def head(r):
    out = []
    ang = [5, 27, 50, 78, 110, 146, 180, 214, 250, 282, 310, 333, 355]
    # z, half width, front, back, how much the row climbs towards the temples
    rows = [(172.4, 19.6, 20.6, 17.0, 0), (175.9, 20.0, 21.0, 17.4, 0), (179.0, 16.9, 18.0, 15.0, 0), (180.4, 17.3, 18.4, 15.3, 0), (182.2, 16.3, 17.3, 14.7, 0),
            (188.0, 15.3, 16.5, 14.0, 2.4), (195.2, 14.8, 15.8, 13.6, 5.4), (203.0, 13.6, 14.4, 12.6, 1.0), (207.6, 11.4, 12.0, 10.8, 0), (208.8, 11.9, 12.5, 11.2, 0), (210.6, 10.6, 11.2, 10.2, 0), (214.6, 5.0, 5.2, 4.8, 0)]

    def pt(row, a):
        z, w_, f_, b_, climb = row
        d = abs((a + 180) % 360 - 180)
        c = math.cos(rad(a))
        return P(w_ * math.sin(rad(a)), HELM_Y - (f_ if c > 0 else b_) * c, z + climb * (min(d, 60) / 50 - 0.45 if d < 120 else 0.2))
    pg = [[pt(q, a) for a in ang + ang[:1]] for q in rows]
    rnd = random.Random(3)

    def paint(i, j):
        if i in (0, 1):
            return ((BL if j % 2 else B), "gold")
        if i in (2, 3, 8, 9):
            return ((GL if i in (3, 9) else G), "gold")
        return (rnd.choice(PATINA), "metal")
    eyes = {(5, 0), (5, 1), (5, 10), (5, 11)}
    shell_ = grid(pg, paint, "metal", 0.03, skip=eyes).facing(P(0, HELM_Y, 192))
    whole = grid(pg, paint, "metal", 0.03).facing(P(0, HELM_Y, 192)).bvh()
    out.append(S.finish(shell_, 1.5, 0.18, 0.5, 13, wall=BD, inner=VOID, tight=True))
    # crown of the bell: four loops around a knob
    c0 = P(0, HELM_Y, 213.4)
    out.append(S.golden(loft([oval(213.6, 6.4, 6.4, 6.4, 8, y=HELM_Y), oval(215.4, 6.6, 6.6, 6.6, 8, y=HELM_Y), oval(216.2, 4.6, 4.6, 4.6, 8, y=HELM_Y)], G, "gold", cols=[G, GL], jit=0.03), 0.12))
    for a in (0, 90, 180, 270):
        d = V((math.sin(rad(a)), -math.cos(rad(a)), 0))
        path = [c0 + d * 5.0, c0 + d * 8.0 + V((0, 0, 3.4)), c0 + d * 6.6 + V((0, 0, 7.4)), c0 + d * 2.6 + V((0, 0, 8.6)), c0 + V((0, 0, 7.4))]
        out.append(S.golden(tube(path, [(1.5, 1.3), (1.5, 1.3), (1.35, 1.2), (1.2, 1.1), (1.0, 0.9)], 5, B, "gold", up=(d.y, -d.x, 0), jit=0.05), 0.12))
    out.append(S.golden(ico(2.7, 1, GL, "gold").move(c0 + V((0, 0, 8.6))), 0.1, angle=20))
    # brow: one bar of gold per side, swept back into a horn
    for s in (1, -1):
        path = [P(0, HELM_Y - 17.4, 195.6), P(s * 6.4, HELM_Y - 16.6, 198.0), P(s * 12.6, HELM_Y - 11.4, 203.0), P(s * 17.4, HELM_Y - 4.0, 208.0), P(s * 21.8, HELM_Y + 2.4, 215.0), P(s * 23.6, HELM_Y + 7.5, 225.0)]
        out.append(S.golden(tube(path, [(1.7, 2.2), (1.9, 2.4), (2.2, 2.3), (2.4, 1.9), (1.6, 1.3), (0.14, 0.14)], 6, G, "gold", jit=0.04), 0.16))
    # nose guard down to the lip
    ridge = [(196.0, 17.2, 2.4), (189.0, 18.6, 1.7), (183.0, 19.6, 1.7), (176.0, 22.2, 2.4), (170.4, 21.8, 0.5)]
    m = grid([[P(-w_, HELM_Y - y + 2.2, z), P(0, HELM_Y - y - 0.9, z), P(w_, HELM_Y - y + 2.2, z)] for z, y, w_ in ridge], lambda i, j: GL if j else G, "gold").facing(P(0, HELM_Y, 190))
    out.append(S.finish(m, 1.4, 0.12, 0.5, 14, GD, GD, WARM, tight=True))
    # breathing slots: embers behind iron
    front = V((0, 1, 0))
    o = P(0, -60, 187)
    for s in (1, -1):
        for x, z0, z1 in ((4.6, 186.6, 182.7), (7.5, 187.1, 182.8), (10.4, 187.8, 183.0)):
            out.append(stroke(whole, [(-s * x, z0 - 187), (-s * x, z1 - 187)], 1.9, o, front, lift=0.10, col=VOID, mat="metal", taper=False, step=2, thick=0.4))
            out.append(stroke(whole, [(-s * x, z0 - 187.5), (-s * x, z1 - 186.5)], 1.0, o, front, lift=0.22, col=EMBER, step=2, thick=0.4, taper=False).bind("Eyes"))
    # rivets on the lip
    for a in range(18, 360, 36):
        q = pt((174.2, 19.9, 20.9, 17.3, 0), a)
        out.append(rivet(q, q - P(0, HELM_Y, q.z), 1.0))
    # darkness inside, two coals for eyes
    out.append(loft([oval(z, 12.6 * k, 12.6 * k, 11.5 * k, 8, y=HELM_Y) for z, k in ((172, 0.9), (184, 1.0), (200, 0.98), (209, 0.7))], VOID, "cloth", jit=0))
    for s in (1, -1):
        q = pts(a=(2.4, -23.6, 192.8), b=(10.9, -16.9, 199.0), c=(11.0, -16.4, 194.6), d=(4.4, -22.4, 189.4), m=(7.6, -21.4, 194.0))
        out.append(facets({k: V((v.x * s, v.y, v.z)) for k, v in q.items()}, [("a b m", HOT), ("b c m", "#ffe070"), ("c d m", HOT), ("d a m", "#ffe070")], "glow", 0).facing(P(0, 6, 194)).bind("Eyes"))
    for m in out:
        if not any(m.w):
            m.bind("Head")
    # beard: five chimes that hang from the lip
    for i, a in enumerate(CHIMES):
        l, q, bone = CHIME_L[i], chime_at(a), f"Chime{i+1}"
        n = 6
        rg = lambda z, r_: [q + V((r_ * math.sin(TAU * (k + 0.5) / n), -r_ * math.cos(TAU * (k + 0.5) / n), z)) for k in range(n)]
        end = rg(-l, 1.9)
        end = [p + V((0, 0, 2.6 * (1 if k in (0, 5) else -0.4 if k in (2, 3) else 0.3))) for k, p in enumerate(end)]
        m = loft([rg(-1.6, 1.3), rg(-2.2, 2.2), rg(-4.2, 2.3), rg(-4.8, 1.9), rg(-l * 0.62, 1.9), end], B, "gold", cols=[GD, G, GL, BL, (VG, B)[i % 2]], jit=0.05)
        out.append(S.golden(m, 0.12).bind(bone))
        out.append(loop(q + V((0, 0, -1.4)), (1, 0, 0), (0, 0, 1), (1.3, 2.6), 0.42, 5, GD).bind(bone))
    # neck, hidden under the lip
    nk = loft([oval(163, 15, 12, 13, 10, y=0), oval(170, 14, 13, 12, 10, y=-3), oval(178, 12.6, 12.6, 11.5, 10, y=-7)], SUIT, "leather", cap=(False, True), jit=0.05)
    out.append(nk.bind(blend(lambda q: {"Chest": 1.0}, lambda q: {"Neck": 0.5, "Head": 0.5}, lambda q: (q.z - 165) / 12)))
    return out


# ------------------------------------------------------------------ trunk
def torso(r):
    out = []
    gold = lambda w, s=0.4, t=0.5: (w, G, s, t, "gold")
    iron = (1.6, RIM, 0.35, 0.45)
    w = r.along(["Hips", "Spine", "Chest"], [6, 7])
    body = loft([oval(92, 21, 17, 17, 12, y=2), oval(101, 24, 20, 19, 12, y=2), oval(112, 26, 22.5, 20, 12, y=2), oval(124, 29, 24, 22, 12, y=2), oval(138, 34, 25, 25, 12, y=2), oval(152, 37, 24, 27, 12, y=2), oval(164, 34, 19, 26, 12, y=2), oval(173, 24, 14, 21, 12, y=2)], SUIT, "leather", jit=0.1)
    out.append(body.bevel(0.3, 1, angle=26, edge_light=0.1, edge_to="#8a807a", convex=True, recalc=False).bind(w))
    # breastplate around a church window
    c = {"Tc", "Wa", "Wb", "Bc"}
    p = pts(Tc=(0, -19.0, 169), Wa=(0, -28.6, 159.5), Wb=(0, -30.4, 125), Bc=(0, -25.5, 114),
            Ns=(13, -17.5, 173), Sf=(28.5, -13.5, 171.5), Ap=(36, -11.5, 153), P1=(17.5, -27.5, 159.5), W1=(8.8, -29.6, 148), W2=(9.6, -30.0, 125),
            P2=(22, -26.5, 138), Sl=(32.5, -12.5, 133), Sb=(25.5, -13.0, 119), Lo=(14, -24.0, 115.5))
    f = [("Tc Ns P1 Wa", IL), ("Ns Sf Ap P1", I), ("Wa P1 W1", IL), ("P1 P2 W1", I), ("P1 Ap P2", IL), ("Ap Sl P2", ID), ("W1 P2 W2", I), ("P2 Sl Sb Lo", ID), ("W2 P2 Lo", I), ("Wb W2 Lo Bc", ID)]
    rims = {"Tc Ns": gold(2.0), "Ns Sf": gold(1.8), "Sf Ap": iron, "Ap Sl": iron, "Sl Sb": iron, "Sb Lo": gold(2.0), "Lo Bc": gold(2.0), "Wa W1": gold(2.2, 0.0, 0), "W1 W2": gold(2.2, 0.0, 0), "W2 Wb": gold(2.2, 0.0, 0)}
    front = rimmed(mirrored_points(p, c), mirrored_faces(f, c), mirrored_rims(rims, c), P(0, 0, 145))
    out.append(S.finish(front, 1.8, 0.26, 0.5, 14, tight=True).bind(lambda q: w(q) if q.z < 128 else {"Chest": 1.0}))
    # behind it: a dark niche, molten bronze, and tracery in front
    niche = loft([[P(0, y, 160), P(9.6 * k, y, 148), P(10.4 * k, y, 124), P(-10.4 * k, y, 124), P(-9.6 * k, y, 148)] for y, k in ((-27.4, 1.0), (-19.0, 0.95))], VOID, "metal", cap=(False, True), jit=0)
    niche.f = [tuple(reversed(q)) for q in niche.f]
    out.append(niche.bind("Chest"))
    melt = ico(1, 2, EMBER, "glow").scale(9.0, 3.6, 17.5).noise(0.5, 4)
    rnd = random.Random(6)
    melt.map(lambda v: V((v.x * (1 if v.z < 4 else max(1 - (v.z - 4) / 17, 0.1)), v.y, v.z)))
    melt.paint(lambda c_, n_: rnd.choice((HOT, "#ffc030", EMBER)) if c_.z < -2 else rnd.choice((EMBER, "#ff9c10", RED)))
    out.append(melt.move(0, -22.4, 141).bind("Core"))
    bar = lambda path, r_=1.0: S.golden(tube([V(q) for q in path], r_, 5, G, "gold", up=(0, -1, 0), jit=0.04), 0.1).bind("Chest")
    out.append(bar([(0, -29.6, 126), (0, -29.9, 143.5)], 1.05))
    for s in (1, -1):
        out.append(bar([(0, -29.9, 142.5), (s * 2.6, -29.7, 145.6), (s * 6.4, -29.4, 147.0), (s * 8.4, -29.2, 145.4)], 0.9))
        out.append(bar([(s * 9.0, -29.6, 134.5), (0, -29.8, 134.5)], 0.75))
    ringp = [P(3.5 * math.sin(TAU * i / 8), -29.6, 150.4 + 3.5 * math.cos(TAU * i / 8)) for i in range(8)]
    rs = []
    for q in ringp:
        d = (q - P(0, q.y, 150.4)).normalized()
        rs.append([q + d * 0.85, q + V((0, -0.85, 0)), q - d * 0.85, q + V((0, 0.85, 0))])
    out.append(loft(rs, G, "gold", closed=True, jit=0.05).bind("Chest"))
    # heat escapes through seams in the plate
    surf = merge([front])
    for s in (1, -1):
        for line in (((11.6, 150.5), (15.0, 151.8), (18.6, 148.4), (22.0, 149.6), (24.6, 146.8)), ((12.2, 131.0), (15.4, 128.6), (18.0, 124.4)), ((18.6, 148.4), (20.2, 143.8))):
            out.append(stroke(surf, [(-s * x, z - 145) for x, z in line], 0.72, P(0, -60, 145), V((0, 1, 0)), lift=0.14, col=EMBER, step=1.4, thick=0.3).bind("Core"))
    for s in (1, -1):
        for x, y, z in ((29.6, -14.8, 166.4), (32.6, -13.8, 158.4), (31.4, -14.2, 140.0), (26.8, -15.0, 124.8)):
            out.append(rivet(P(s * x, y - 0.6, z), (s * 0.45, -1, 0.05), 1.05, RIML).bind(lambda q: w(q) if q.z < 128 else {"Chest": 1.0}))
    # back plate with a hump: that is where the belfry stands
    c = {"Tb", "Mb", "Bb"}
    p = pts(Tb=(0, 23.5, 174), Mb=(0, 31.0, 155), Bb=(0, 23.6, 114), Nb=(15, 22.5, 175), Sf=(28.5, 17.0, 171.5), Ap=(36, 14.0, 153), Shb=(19, 30.5, 158), Sl=(32.5, 14.5, 133), Lo=(13, 24.0, 116), Sb=(25.5, 14.5, 119))
    f = [("Tb Nb Shb Mb", I), ("Nb Sf Ap Shb", IL), ("Shb Ap Sl", I), ("Mb Shb Lo Bb", ID), ("Shb Sl Sb Lo", I)]
    rims = {"Tb Nb": gold(1.8), "Nb Sf": gold(1.7), "Bb Lo": gold(1.9), "Lo Sb": gold(1.9), "Sf Ap": iron, "Ap Sl": iron}
    out.append(S.finish(rimmed(mirrored_points(p, c), mirrored_faces(f, c), mirrored_rims(rims, c), P(0, 0, 145)), 1.6, 0.26, 0.5, 14, tight=True).bind(lambda q: w(q) if q.z < 128 else {"Chest": 1.0}))
    # belly: three lames like the hoops of a barrel
    for i, (z, rx, fr) in enumerate(((115.0, 27.6, 26.4), (107.8, 27.2, 26.0), (100.8, 27.0, 25.0))):
        n = 12
        ov_ = lambda zz, a, b_, c_, dip: oval(zz, a, b_, c_, n, dip, y=2)
        m = loft([ov_(z + 0.2, rx - 1.0, fr - 0.8, 20.6, 4.2), ov_(z - 0.6, rx + 0.5, fr + 0.8, 21.8, 4.6), ov_(z + 1.6, rx + 0.6, fr + 0.9, 21.9, 4.2), ov_(z + 7.4, rx - 0.6, fr - 0.6, 21.2, 2.4)], I, "metal", cap=(False, False), jit=0.02)
        for k in range(n):
            m.col[k], m.mat[k] = GD, "gold"
            m.col[n + k], m.mat[n + k] = G, "gold"
            m.col[2 * n + k] = IL if k in (0, n - 1) else I if k in (1, 2, n - 2, n - 3) else ID
        out.append(S.edges(m, 0.22, 0.5, 14).bind(lambda q, i=i: ({"Spine": 0.5, "Chest": 0.5}, {"Spine": 1.0}, {"Spine": 0.45, "Hips": 0.55})[i]))
    # collar: low in front, a high wall behind the head
    n = 12
    col_ = lambda z, rx, fy, by, up: [V((q.x, q.y, q.z + up * max((q.y - 2) / by, 0) ** 1.2)) for q in oval(z, rx, fy, by, n, 0, y=1)]
    m = loft([col_(166, 24, 17, 20, 2), col_(171, 26.4, 19.5, 22, 5), col_(176, 28.4, 21.6, 24.4, 9), col_(177.6, 28.6, 21.8, 24.6, 10), col_(176.8, 26.8, 20.0, 22.8, 9.6), col_(167, 22.6, 15.6, 18.6, 2)], I, "metal", cap=(False, False), jit=0.02)
    for k in range(n):
        m.col[k] = I if k % 2 else IL
        m.col[n + k] = IL if k % 2 else I
        for b in (2, 3):
            m.col[b * n + k], m.mat[b * n + k] = (G if b == 2 else GL), "gold"
        m.col[4 * n + k] = IX
    out.append(S.edges(m, 0.24, 0.5, 14).bind("Chest"))
    return out


def belt(r):
    out = []
    n = 12
    ov_ = lambda z, k: oval(z, 27.8 + k, 24.4 + k, 22.2 + k, n, 2.0, y=2)
    m = loft([ov_(91.6, -0.8), ov_(92.4, 0.4), ov_(100.6, 0.2), ov_(101.4, -1.0)], STRAP, "leather", cap=(False, False), cols=[STRAPD, STRAP, STRAPD], jit=0.06)
    out.append(S.edges(m, 0.25, 0.25, 16).bind("Hips"))
    for z in (92.4, 100.4):
        t = loft([ov_(z - 1.0, 0.5), ov_(z - 0.6, 1.3), ov_(z + 0.6, 1.2), ov_(z + 1.0, 0.3)], G, "gold", cap=(False, False), jit=0.03)
        out.append(S.golden(t, 0.14).bind("Hips"))
    # buckle: a gong
    o = P(0, -23.2, 95)
    disc = lambda rr, y: [o + V((rr * math.sin(TAU * (i + 0.5) / 12), -y, rr * math.cos(TAU * (i + 0.5) / 12))) for i in range(12)]
    g_ = loft([disc(10.6, 0), disc(11.6, 1.4), disc(10.6, 3.0), disc(8.6, 2.6), disc(8.2, 1.9), disc(5.6, 2.4), disc(5.2, 3.2), disc(3.0, 3.8), disc(1.0, 4.4)], B, "gold", cols=[GD, G, GL, GD, B, BL, G, GL], cap=(False, True), jit=0.04)
    out.append(S.golden(g_, 0.12).bind("Hips"))
    # buckled pouches and a ring of plates on the sides
    for s in (1, -1):
        for t_ in (56, 100):
            a = rad(t_)
            q = P(s * 28.2 * math.sin(a), 2 - (24.8 if t_ < 90 else 22.4) * math.cos(a), 96.4 - 2.0 * max(math.cos(a), 0) ** 1.5)
            d = V((math.sin(a) * s / 28, -math.cos(a) / 24, 0)).normalized()
            m = plate([(-2.5, -3.4), (2.5, -3.4), (2.9, 0), (2.5, 3.4), (-2.5, 3.4), (-2.9, 0)], 1.6, B, "gold").bevel(0.35, 1, edge_light=0.4, edge_to=WARM)
            m.rot(z=math.degrees(math.atan2(d.x, -d.y))).move(q + d * 0.7)
            out.append(m.bind("Hips"))
            out.append(rivet(q + d * 1.7, d, 1.1).bind("Hips"))
    # small bells on short chains
    for i, (x, y, z, k) in enumerate(HIPBELLS):
        b = S.bell(4.6 * k, 7.2 * k, 8, PATINA if i % 2 else (B, BL, B), BL, rich=False, seed=i)
        b.move(x, y, z - 13.2 * k)
        out.append(b.bind(f"HipBell{i+1}"))
        out.append(chain_links(P(x, y, z + 0.6), P(x, y, z - 6.4 * k), 1.8, 0.4).bind(f"HipBell{i+1}"))
        out.append(ico(1.5 * k, 1, GD, "gold").move(x, y, z - 13.6 * k).bind(f"HipBell{i+1}"))
    return out


# ------------------------------------------------------------------ cloth
BELL_SIGN = [(-4.6, -0.6), (4.6, -0.6), (4.6, 0.8), (3.4, 2.2), (2.7, 5.2), (2.4, 7.6), (1.3, 9.4), (-1.3, 9.4), (-2.4, 7.6), (-2.7, 5.2), (-3.4, 2.2), (-4.6, 0.8)]


def sign(tree, o, d, k, w, col=VGD, lift=0.4, at=(0, 0), waves=True):
    """The mark of the bell ringers: a bell and the sound that leaves it."""
    # two halves: the cloth has a fold down its middle
    n_ = len(BELL_SIGN)
    half_ = [(0, -0.6), *BELL_SIGN[1:n_ // 2 + 1], (0, 9.4)]
    out = [decal(tree, [(at[0] + m_ * x * k, at[1] + y * k) for x, y in half_[::m_]], o, d, lift=lift, col=col, mat="cloth", thick=0.1).bind(w) for m_ in (1, -1)]
    out.append(decal(tree, [(at[0] + x * k, at[1] + y * k) for x, y in ((-1.1, -2.2), (0, -3.6), (1.1, -2.2), (0, -1.1))], o, d, lift=lift, col=col, mat="cloth", thick=0.1).bind(w))
    if waves:
        for s in (1, -1):
            for r0 in (6.6, 9.0):
                line = [(at[0] + s * r0 * k * math.cos(rad(q)), at[1] + (3.4 + r0 * math.sin(rad(q))) * k) for q in (-34, -12, 12, 34)]
                out.append(stroke(tree, line, 1.0 * k, o, d, lift=lift, col=col, mat="cloth", taper=False, step=2.5, thick=0.1).bind(w))
    return out


def tabard(r):
    """Front panel: parchment with a gold border, its hem singed by embers."""
    out = []
    w = r.along([f"Tabard{i}" for i in (1, 2, 3, 4)], 5)

    def mid(z):
        for a, b in zip(TAB, TAB[1:]):
            if z >= b.z:
                return a.lerp(b, (a.z - z) / (a.z - b.z)).y
        return TAB[-1].y
    pt = lambda x, v: P(x * (10.6 + 3.0 * v), mid(98 - 78 * v) - 0.8 + 1.8 * abs(x) ** 1.5 + (0.5 if abs(x) in (0.36,) else 0), 98 - 78 * v)
    xs = (-1, -0.80, -0.36, 0.36, 0.80, 1)
    vs = [0, 0.16, 0.33, 0.50, 0.67, 0.82]
    rows = [[pt(x, v) for x in xs] for v in vs]
    rows.append([pt(x, v) for x, v in zip(xs, (0.88, 0.94, 0.90, 0.92, 0.95, 0.86))])
    rows.append([pt(x, v) for x, v in zip(xs, (0.94, 1.03, 0.94, 1.02, 1.06, 0.92))])

    def paint(i, j):
        if j in (0, 4) and i < 6:
            return (G if (i + j) % 2 else GL, "gold")
        if i >= 6:
            return BURNT
        return CLOTHD if i == 5 else CLOTHL if (i + j) % 2 else CLOTH
    sheet_ = grid(rows, paint, "cloth", 0.03).facing(P(0, 20, 60))
    tree = sheet_.copy().bvh()
    out.append(S.cloth(rows, paint, CLOTHD, (0, 20, 60), to="#fff8e8").bind(w))
    out += sign(tree, P(0, -80, 60), V((0, 1, 0)), 1.12, w, at=(0, -2))
    # embers in the hem
    out.append(stroke(tree, [(-9.6, -27.6), (-6, -31.0), (-2, -28.8), (2.5, -30.6), (6.5, -32.0), (10.4, -27.4)], 0.8, P(0, -80, 60), V((0, 1, 0)), lift=0.3, col=RED, step=2.4, thick=0.1).bind(w))
    return out


def skirts(r):
    """Heavy cloth over the back of the legs."""
    bones = [f"LeftSkirtBack{i}" for i in (1, 2, 3)]
    w = r.along(bones, 5)
    tear = [0.95, 1.05, 0.88, 1.08, 0.92, 1.04, 0.86]

    def pt(u, v):
        x = (0.6 + 25.0 * u) * (1 - v) + (0.8 + 32 * u) * v
        y = (21.5 + 4.6 * v) * (0.25 + 0.75 * math.cos(u * math.pi / 2) ** 0.6)
        return P(x, y + (1.0 if round(u * 6) % 2 else -0.7) * v, 100 - 74 * v)
    rows = [[pt(i / 6, v * tear[i]) for i in range(7)] for v in (0, 0.22, 0.45, 0.68, 0.86, 1.0)]
    return [S.cloth(rows, lambda i, j: BURNT if i == 4 else CLOTHD if i == 3 else (CLOTH if (i + j) % 2 else CLOTHD), CLOTHD, (8, 0, 60), to="#fff8e8").bind(w)]


def banners(r):
    """Two long pennants on the back of the belfry."""
    out = []
    for c, s, tear in (("L", 1, (0.92, 1.0, 0.90, 1.06, 0.98)), ("R", -1, (1.0, 0.86, 0.97, 0.84, 0.90))):
        w_ = r.along([f"Banner{c}{i}" for i in (1, 2, 3, 4)], 6)
        w = lambda q, w_=w_: w_(q) if q.z < 200 else {"Belfry": 1.0}
        half = lambda v: 11.6 + 2.6 * v

        def pt(x, v):
            z = 208 - 134 * v
            y = next((a.lerp(b, (a.z - z) / (a.z - b.z)).y for a, b in zip(BANNER, BANNER[1:]) if z >= b.z), BANNER[-1].y)
            return P(s * (13.5 + 4 * v) + x * half(v), y + (0.8 if abs(x) < 0.3 else -0.4) * (0.5 + 2 * v) - 1.4 * abs(x) ** 2, z)
        xs = (-1, -0.82, 0, 0.82, 1)
        vs = [0, 0.05, 0.2, 0.36, 0.52, 0.68, 0.82]
        rows = [[pt(x, v * (1 + (t - 1) * v ** 3)) for x, t in zip(xs, tear)] for v in vs]
        rows.append([pt(x, 0.93 * t) for x, t in zip(xs, tear)])
        rows.append([pt(x, 1.02 * t + 0.02 * (k % 2)) for k, (x, t) in enumerate(zip(xs, tear))])

        def paint(i, j):
            if i == 0:
                return (G, "gold")
            if i >= 7:
                return BURNT
            if j in (0, 3):
                return VGD if i % 2 else VG
            return CLOTHD if i == 6 else CLOTHL if (i + j) % 2 else CLOTH
        tree = grid(rows, paint, "cloth", 0.03).facing(P(0, -10, 140)).bvh()
        out.append(S.cloth(rows, paint, CLOTHD, (0, -10, 140), to="#fff8e8").bind(w))
        out += sign(tree, P(s * 14.8, 90, 158), V((0, -1, 0)), 1.25, w)
        for k, z in enumerate((-26, -33, -40)):  # three chevrons below the sign
            out.append(stroke(tree, [(-7 + 1.6 * k, z + 4 - 0.9 * k), (0, z), (7 - 1.6 * k, z + 4 - 0.9 * k)], 1.5, P(s * 15.4, 90, 158), V((0, -1, 0)), lift=0.4, col=VGD, mat="cloth", taper=False, step=4, thick=0.1).bind(w))
        out.append(stroke(tree, [(-9.5, -63), (-4, -66), (0, -62.5), (5, -67.5), (9, -64)] if s > 0 else [(-9.5, -61), (-4, -54), (0, -60), (5, -53), (9, -57)], 0.9, P(s * 16.5, 90, 158), V((0, -1, 0)), lift=0.35, col=RED, step=2.6, thick=0.1).bind(w))
    return out


# ------------------------------------------------------------------ hips and legs
def hip(th, z, lift=0.0):
    t = min(max((99 - z) / 28, 0), 1.4)
    rx, ry = 27.6 + 11.0 * t ** 0.8 + lift, 24.6 + 4.6 * t ** 0.7 + lift
    a = rad(th)
    return P(rx * math.sin(a), 2 - ry * math.cos(a), z)


def tassets(r):
    out = []
    for i, (t0, t1, z1, tip, lift) in enumerate(((26, 68, 72, 9.0, 0.6), (58, 122, 69, 10.0, 2.4))):
        for j, (za, zb, tip_, up, w_) in enumerate(((94, z1, tip, 0, 2.0), (99.5, 86.5, 5.4, 1.7, 1.7))):
            n = 4
            p, f, rims = {}, [], {}
            for a, z in enumerate((za, (za + zb) / 2, zb)):
                for b in range(n + 1):
                    v = 2 * b / n - 1
                    grow = (0.80, 0.93, 1.0)[a] if j == 0 else (0.94, 0.98, 1.02)[a]
                    th = (t0 + t1) / 2 + (t1 - t0) / 2 * v * grow
                    p[f"{a}_{b}"] = hip(th, z - tip_ * (a / 2) * (1 - abs(v)) ** 0.95, lift + up + 1.6 * (1 - abs(v)) * a / 2)
            for a in range(2):
                for b in range(n):
                    col = (IL if b in (1, 2) else I) if a == 0 else (I if b in (0, 1) else ID)
                    if j:
                        col = (VGL, VG, VG, VGD)[(a + b) % 4]
                    f.append((f"{a}_{b} {a}_{b+1} {a+1}_{b+1} {a+1}_{b}", col))
                for b in (0, n):
                    rims[f"{a}_{b} {a+1}_{b}"] = (w_ * 0.75, G, 0.3, 0.4, "gold")
            for b in range(n):
                rims[f"2_{b} 2_{b+1}"] = (w_, G, 0.3, 0.4, "gold")
            out.append(S.finish(rimmed(p, f, rims, P(4, 0, 82)), 1.2, 0.2, 0.5, 13).bind(f"LeftTasset{i+1}"))
        for k in (0.24, 0.76):
            th = t0 + (t1 - t0) * k
            q = hip(th, z1 + 6.5, lift + 1.2)
            out.append(rivet(q, q - P(6, 0, q.z + 4), 1.1, RIML).bind(f"LeftTasset{i+1}"))
    return out


def leg(r):
    out = []
    w = r.along(["Hips", "LeftUpLeg", "LeftLeg"], [6, 5])
    th = loft([limb(14, 2, 96, 13.4, 15.6), limb(16.4, 2, 84, 14.6, 16.4), limb(18.2, 1, 70, 13.6, 15.4), limb(19.8, 0.4, 59, 11.4, 12.8), limb(20.3, 0, 55, 10.6, 11.6), limb(20.5, 0, 52, 11.0, 11.4), limb(20.7, 1.2, 48, 10.8, 11.2), limb(21.2, 2, 40, 11.4, 12.4)], SUIT, "leather", jit=0.1, cols=[SUIT, SUIT, SUITL, SUIT, VOID, SUIT, SUIT])
    out.append(th.bevel(0.3, 1, angle=26, edge_light=0.1, edge_to="#8a807a", convex=True, recalc=False).bind(w))
    z = V((0, 0, -1))
    out.append(S.lame(P(17.6, 1.2, 0), z, (0.22, -1, 0), [(-80, 17.0), (-71, 17.6), (-61, 15.6)], (-80, 98), 6, (I, IL), 1.8, 1.1, 3.6, 0, 1.1, ridge=1.2, tight=True).bind("LeftUpLeg"))
    # knee: a four-sided boss with a stud
    p = pts(T=(20.3, -17.0, 64.5), O=(32.0, -5.4, 53.0), Bk=(20.8, -16.2, 39.8), Ik=(9.0, -5.4, 53.0), C=(20.5, -23.0, 52.6))
    g_ = (2.5, G, 0.3, 0.4, "gold")
    kn = rimmed(p, [("T O C", VG), ("O Bk C", VGD), ("Bk Ik C", VG), ("Ik T C", VGL)], {"T O": g_, "O Bk": g_, "Bk Ik": g_, "Ik T": g_}, P(20.5, 6, 52))
    out.append(S.finish(kn, 2.0, 0.24, 0.5, 12, tight=True).bind("LeftKnee"))
    out.append(S.golden(gem(2.4, 4.4, 6, GL, "gold", 0.4).aim((0, -1, 0.05)).move(20.5, -22.4, 52.6), 0.12).bind("LeftKnee"))
    fr = [p[a].lerp(p[b], 0.5 if a != b else 0).lerp(p["C"], 0.15) for a, b in (("T", "T"), ("T", "O"), ("O", "O"), ("O", "Bk"), ("Bk", "Bk"), ("Bk", "Ik"), ("Ik", "Ik"), ("Ik", "T"))]
    pad = [[q + V((0, 1.8, 0)) for q in fr]]
    for y, rx, rz in ((-6.0, 11.8, 11.2), (1.0, 11.6, 10.8), (6.4, 9.4, 8.6)):
        pad.append([P(20.4 + rx * math.sin(t), y, 52.4 + rz * math.cos(t)) for t in (TAU * i / 8 for i in range(8))])
    out.append(loft(pad, SUIT, "leather", jit=0.1, cols=[SUITL, SUIT, SUIT]).outward().bevel(0.26, 1, angle=26, edge_light=0.1, edge_to="#8a807a", convex=True, recalc=False).bind("LeftKnee"))
    # greave: widens over the foot like the mouth of a bell

    def gr(z, x, w_, f_, b_, c_=0.55):
        return [P(x + a, 1.5 + y, z) for a, y in ((-w_ * 0.24, -f_), (w_ * 0.24, -f_), (w_ * 0.86, -f_ * 0.38), (w_, b_ * 0.3), (w_ * c_, b_), (-w_ * c_, b_), (-w_, b_ * 0.3), (-w_ * 0.86, -f_ * 0.38))]
    rings = [gr(10.4, 23, 11.4, 12.2, 11.6), gr(9.4, 23, 13.0, 14.0, 13.2), gr(11.4, 23, 13.2, 14.2, 13.4), gr(13.0, 23, 11.8, 12.6, 12.4), gr(22, 22.6, 9.8, 10.8, 11.8), gr(36, 21.8, 12.0, 13.0, 15.4), gr(44.6, 21.2, 11.4, 12.6, 14.4), gr(45.4, 21.2, 12.2, 13.4, 15.2), gr(47.4, 21.2, 12.2, 13.4, 15.2), gr(47.8, 21.2, 9.4, 10.4, 12)]
    g = loft(rings, I, "metal", cap=(True, False), jit=0.02)
    tone = [IL, IL, I, ID, ID, ID, I, IL]
    for b in range(9):
        for i in range(8):
            q = b * 8 + i
            if b in (0, 1, 2):
                g.col[q], g.mat[q] = (GD, G, GL)[b], "gold"
            elif b in (6, 7):
                g.col[q], g.mat[q] = (G, GL)[b - 6], "gold"
            else:
                g.col[q] = IX if b == 8 else (VGL, VG, VG, VGD, VGD, VGD, VG, VG)[i] if b == 3 else tone[i]
    out.append(S.solid(g, 0.24, 0.45, 17).bind("LeftLeg"))
    for zz in (26.0, 34.0):
        for s in (1, -1):
            out.append(rivet(P(22.3 + s * 6.6, -7.4 - (zz - 26) * 0.12, zz), (s * 0.7, -1, 0), 1.0, RIML).bind("LeftLeg"))
    # calf plate in patina with a glowing vent
    cp = pts(a=(21.6 - 2.2, -10.2, 42), b=(21.6 + 2.2, -10.2, 42), c=(22.4 + 2.6, -8.2, 24), d=(22.4 - 2.6, -8.2, 24), t=(21.7, -13.6, 43.6), m=(21.9, -13.8, 33), l=(22.5, -11.0, 21))
    ridge = facets(cp, [("a t m", GL), ("t b m", G), ("b c m", G), ("c l m", GD), ("l d m", G), ("d a m", GL)], "gold", 0.03).facing(P(22, 6, 32))
    out.append(S.finish(ridge, 1.0, 0.16, 0.5, 12, GD, GD, WARM, tight=True).bind("LeftLeg"))
    return out + foot(r)


def foot(r):
    """Broad iron boots with a blunt cap."""
    out = []
    fw = r.along(["LeftFoot", "LeftToeBase"], 3)
    cx = lambda y: 23.2 + (3 - y) * 0.15

    def sec(y, top, flat, cy, cw, bw, base=1.8):
        c = cx(y)
        return [P(c - bw, y, base), P(c + bw, y, base), P(c + cw, y, cy), P(c + flat, y, top), P(c - flat, y, top), P(c - cw, y, cy)]
    o8 = lambda z, w_, f_, b_, x=23.0, c=0.5: [P(x + a, 3 + y, z) for a, y in ((-w_ * c, -f_), (w_ * c, -f_), (w_, -f_ * 0.3), (w_, b_ * 0.55), (w_ * c, b_), (-w_ * c, b_), (-w_, b_ * 0.55), (-w_, -f_ * 0.3))]
    h = loft([o8(1.6, 9.0, 9.5, 11.2), o8(8, 9.0, 9.5, 11.0), o8(13, 8.6, 9.0, 10.0), o8(18, 8.4, 8.8, 9.6)], ID, "metal", cols=[ID, I, I], jit=0.03)
    out.append(S.solid(h, 0.22, 0.4, 12).bind("LeftFoot"))
    for i, (y, top, w_) in enumerate(((-5.0, 17.0, 9.8), (-13.0, 13.8, 10.8), (-21.0, 10.8, 10.8))):
        y1 = y - 9.6
        s0 = sec(y + 2, top + 0.5, 3.4, top * 0.55, w_ * 0.95, w_ * 1.0)
        s1 = sec(y1, top - 2.9, 3.0, (top - 2.9) * 0.5, w_ * 0.95, w_ * 1.0)
        s2 = sec(y1 - 0.6, top - 4.0, 2.6, (top - 3.8) * 0.5, w_ * 0.82, w_ * 0.88)
        m = loft([s0, s1, s2], I, "metal", jit=0.02)
        for j, c_ in enumerate((IX, ID, I, IL, I, ID)):
            m.col[j] = c_
            m.col[6 + j], m.mat[6 + j] = G, "gold"
        m.col[-1], m.mat[-1] = GD, "gold"
        out.append(S.solid(m, 0.2, 0.45, 12).bind(fw if i == 1 else "LeftFoot" if i == 0 else "LeftToeBase"))
    cap = loft([sec(-27.0, 8.8, 4.0, 5.2, 10.6, 11.0), sec(-33.0, 8.2, 3.8, 5.0, 10.2, 10.6), sec(-38.0, 5.6, 3.0, 3.8, 7.4, 7.6), sec(-39.6, 3.4, 2.2, 2.8, 4.6, 4.6, 2.0)], VG, "metal", jit=0.03)
    patina(cap, 5)
    out.append(S.solid(cap, 0.22, 0.45, 24).bind("LeftToeBase"))
    out.append(S.golden(gem(2.0, 2.8, 5, G, "gold", 0.4).aim((0.1, -0.5, 1)).move(cx(-33), -33, 7.6), 0.1).bind("LeftToeBase"))

    def slab(y, hw, topz, low):
        c = cx(y)
        return [P(c - hw, y, low), P(c + hw, y, low), P(c + hw, y, topz), P(c - hw, y, topz)]
    so = loft([slab(-39.8, 4.6, 2.4, 0.5), slab(-35, 9.4, 2.8, 0), slab(-18, 11.6, 2.8, 0), slab(-4, 10.6, 2.8, 0), slab(-1.5, 10.2, 3.2, 1.4), slab(1.5, 10.0, 3.2, 0), slab(12, 9.6, 3.2, 0), slab(14.6, 7.0, 3.0, 0.5)], IX, "metal", jit=0.02)
    out.append(S.solid(so, 0.2, 0.35, 20).bind(fw))
    return out


# ------------------------------------------------------------------ arms and shoulders
def arm(r, left):
    """Both arms are built on +X. His left one is cast bronze and still hot inside."""
    out = []
    w = r.along(["LeftShoulder", "LeftArm", "LeftForeArm"], [7, 5])
    R = ARM.ring
    sl = loft([R(-11, 8, 9), R(-4, 12.4, 13.6), R(5, 13.2, 14.2), R(15, 11.8, 12.8), R(27, 9.8, 10.8), R(32, 8.8, 9.8), R(36, 9.6, 9.8), R(43, 9.6, 10.0), R(52, 8.2, 8.8)], SUIT, "leather", jit=0.1, cols=[SUIT, SUIT, SUITL, SUIT, VOID, SUIT, SUIT, SUIT])
    out.append(sl.bevel(0.3, 1, angle=26, edge_light=0.1, edge_to="#8a807a", convex=True, recalc=False).bind(w))
    for a, r0, r1 in ((18.5, 12.2, 13.0), (24.6, 11.4, 12.2)):
        m = loft([R(a, r0, r0 + 0.8), R(a + 0.3, r1, r1 + 0.9), R(a + 4.6, r1 - 0.7, r1 + 0.2), R(a + 4.9, r0 - 1.2, r0 - 0.4)], I, "metal", cap=(False, False), cols=[RIM, I, IX], jit=0.05)
        out.append(S.solid(m, 0.22, 0.45, 20).bind("LeftArm"))
    # vambrace: a bell around the forearm, its mouth at the elbow
    prof = [(40.5, 10.6, -2.0), (38.0, 14.2, -4.0), (40.0, 15.0, -4.0), (42.4, 13.6, -3.4), (43.2, 14.0, -3.2), (45.4, 13.2, -2.6), (46.2, 12.4, -2.4), (56, 10.4, 0), (57.2, 10.9, 0), (59.4, 10.7, 0), (60.2, 10.0, 0), (67.0, 9.4, 0), (68.2, 8.0, 0)]
    m = loft([R(a, h, h * 0.99, 10, 0.4, sl_) for a, h, sl_ in prof], I, "metal", jit=0.03)
    skin = (VG, VGL, VG, VGD) if left else (I, IL, I, ID)
    rnd = random.Random(2 + left)
    for j in range(len(prof) - 1):
        for i in range(10):
            q = j * 10 + i
            if j in (0,):
                m.col[q] = IX
            elif j in (1, 2):
                m.col[q], m.mat[q] = (B if j == 1 else BL), "gold"
            elif j in (3, 4, 5, 7, 8, 9):
                m.col[q], m.mat[q] = (G, GL, GD)[(j - 1) % 3], "gold"
            else:
                m.col[q] = rnd.choice(skin)
    out.append(S.solid(m, 0.22, 0.45, 16).bind("LeftForeArm"))
    tree = m.bvh()
    if left:
        o = AP(52, 0, 60)
        for line in (((0.5, 4.6), (-1.2, 1.8), (1.6, -0.6), (0.2, -3.6), (2.2, -6.2)), ((1.6, -0.6), (5.0, -1.8), (6.4, -4.2)), ((-1.2, 1.8), (-4.6, 0.6), (-6.2, -2.6))):
            out.append(stroke(tree, line, 0.95, o, -EH, up=-EA, lift=0.2, col=EMBER, step=1.4, thick=0.3).bind("LeftGlowArm"))
    else:  # three spikes on the iron one
        for a, h, k in ((45.6, 13.0, 1.0), (52.0, 11.4, 0.85), (58.2, 10.8, 0.7)):
            out.append(S.golden(tube([AP(a, 0, h - 1), AP(a - 0.6, 0, h + 3.4 * k), AP(a - 3.4, 0, h + 8.4 * k)], [2.6 * k, 2.0 * k, 0.12], 5, G, "gold", jit=0.04), 0.12).bind("LeftForeArm"))
    # elbow
    out.append(S.golden(gem(4.6, 7.0, 6, G, "gold", 0.45).aim(EH * 0.9 - EA * 0.4).move(AP(35.6, 0, 9.4)), 0.16).bind("LeftForeArm"))
    tone = (VG, VGL) if left else (I, IL)
    out += ARM.gauntlet(S, tone, SUIT, tips=(BL, GL) if left else (G, GL), fat=1.12)
    if left:
        # knuckles that glow through, and a crack over the back of the hand
        for n in FINGERS:
            a, y = finger_line(n)[0].xy
            k = ico(1, 1, HOT, "glow").scale(2.0, 1.7, 1.3)
            k.map(lambda v: HP(a - 2, y, 14) + EA * v.x + V((0, v.y, 0)) + EH * v.z)
            out.append(glowing(k.outward(), 3).bind("LeftGlowHand"))
        back = merge([m_ for m_ in out if m_.w and m_.w[0] == {"LeftHand": 1.0}]).bvh()
        out.append(stroke(back, [(0.4, 4.5), (-1.0, 2.0), (0.8, -0.6), (-0.4, -3.2), (1.0, -5.8)], 0.85, HP(26, 0, 200), -EH, up=-EA, lift=0.16, col=EMBER, step=1.2, thick=0.25).bind("LeftGlowHand"))
    return out


LOW_AXIS = V((math.cos(rad(38)), 0, -math.sin(rad(38))))


def low_plates():
    """Two lames under each shoulder piece."""
    o = P(31, 3, 170)
    return [
        S.lame(o, LOW_AXIS, (0.62, 0, 0.78), [(9, 18.2), (18, 19.4), (27, 19.0)], (-104, 104), 8, (IL, I), 2.0, 1.4, 4.0, 2.6, 1.3).bind("LeftPauldronLow"),
        S.lame(o + LOW_AXIS, V((math.cos(rad(46)), 0, -math.sin(rad(46)))), (0.72, 0, 0.70), [(18, 15.6), (27, 16.4), (35, 15.6)], (-98, 98), 8, (I, ID), 1.7, 0, 3.4, 2.2, 1.2, rim_mat="metal", rim_col=RIM).bind(lambda q: {"LeftPauldronLow": 0.45, "LeftArm": 0.55}),
    ]


def pauldron_bell():
    """His left shoulder: a cracked bell, bronze still liquid inside."""
    out = []
    R0, H0 = 27.0, 35.0
    b = S.bell(R0, H0, 12, PATINA, B, inside=VOID, seed=8)
    axis = V((0.42, 0, 0.91)).normalized()
    c = P(42, 3, 163)
    place_ = lambda m: m.aim(axis).move(c)
    place_(b)
    tree = b.copy().bvh()
    out.append(b.bind("LeftPauldron"))
    top = c + axis * H0
    out.append(place_(S.golden(loft([[P(rr * math.sin(TAU * i / 8), rr * math.cos(TAU * i / 8), z) for i in range(8)] for rr, z in ((8.4, H0 - 1.2), (8.8, H0 + 1.0), (6.4, H0 + 2.2))], G, "gold", cols=[G, GL], jit=0.03), 0.14)).bind("LeftPauldron"))
    for d in (V((0, 1, 0)), axis.cross(V((0, 1, 0)))):
        out.append(loop(top + axis * 1.0, d, axis, (5.6, 8.4), [(1.6, 1.4)] * 8, 7, B).bind("LeftPauldron"))
    # the crack: forks from the mouth almost to the crown, in front and on the outside
    for d, lines in ((V((-0.25, 1, -0.10)), (((-3.0, -17.5), (-0.5, -12.5), (-4.0, -8.0), (-0.8, -3.0), (-3.4, 2.4), (-0.6, 7.6), (-2.0, 11.0)), ((-4.0, -8.0), (-8.2, -5.4), (-10.4, -0.8)), ((-0.8, -3.0), (4.4, -0.8), (6.0, 4.0), (9.4, 6.2)))),
                     (V((-1, 0.1, -0.25)), (((2.0, -15.5), (-0.6, -10.0), (2.6, -5.4), (0.4, 0.4), (3.0, 5.6)), ((2.6, -5.4), (7.0, -3.2))))):
        d = d.normalized()
        o = c + axis * H0 * 0.42 - d * 80
        for k, l in enumerate(lines):
            out.append(stroke(tree, l, (2.0, 1.2, 1.3)[k], o, d, lift=0.10, col=VOID, mat="metal", step=1.8, thick=0.4).bind("LeftPauldron"))
            out.append(stroke(tree, l, (1.25, 0.7, 0.75)[k], o, d, lift=0.26, col=(HOT, EMBER, EMBER)[k], step=1.8, thick=0.4).bind("LeftGlowShoulder"))
    return out + low_plates()


CANDLES = ((-7.0, -5.5, 13, 3.5), (3.4, -7.4, 8.5, 3.2), (8.4, 1.6, 15, 3.6), (-0.8, 4.4, 20, 4.0), (-9.0, 6.0, 9, 3.1))


def pauldron_candles():
    """His right shoulder: three iron plates that carry an altar of candles (built on +X)."""
    out = []
    o = P(29, 3, 171)
    out.append(S.lame(o, V((1, 0, 0.06)), (0, 0, 1), [(-4, 16.6), (10, 19.6), (25, 18.0)], (-104, 104), 8, (IL, I), 2.4, 1.6, 5.4, 1.4, 1.5, ridge=2.2, power=1.0).bind("LeftPauldron"))
    out.append(S.lame(o, V((math.cos(rad(22)), 0, -math.sin(rad(22)))), (0.35, 0, 0.94), [(6, 17.2), (19, 19.2), (32, 17.8)], (-106, 106), 8, (I, IL), 2.2, 1.4, 4.6, 1.8, 1.4, ridge=1.8, power=1.0).bind("LeftPauldronLow"))
    out.append(S.lame(o + V((1, 0, -1)), V((math.cos(rad(42)), 0, -math.sin(rad(42)))), (0.7, 0, 0.72), [(17, 15.8), (28, 17.0), (37, 15.8)], (-98, 98), 8, (I, ID), 1.7, 0, 3.6, 2.2, 1.2, rim_mat="metal", rim_col=RIM).bind(lambda q: {"LeftPauldronLow": 0.45, "LeftArm": 0.55}))
    for a in (-66, -33, 33, 66):
        q = o + V((21.0, 18.4 * math.sin(rad(a)), 18.6 * math.cos(rad(a))))
        out.append(rivet(q, (0.05, math.sin(rad(a)), math.cos(rad(a))), 1.3, RIML).bind("LeftPauldron"))
    # tray
    c = P(41, 3, 190.4)
    tray = lambda rr, z: [c + V((rr * math.sin(TAU * (i + 0.5) / 10), rr * 0.96 * math.cos(TAU * (i + 0.5) / 10), z)) for i in range(10)]
    out.append(S.golden(loft([tray(9, -3.0), tray(13.4, -0.6), tray(15.0, 0.4), tray(15.2, 2.4), tray(13.6, 2.6), tray(12.8, 1.2)], G, "gold", cols=[GD, G, G, GL, GD], jit=0.03), 0.16).bind("LeftPauldron"))
    rnd = random.Random(12)
    for k, (x, y, h, rr) in enumerate(CANDLES):
        n = 6
        b = c + V((x, y, 1.0))
        rg = lambda z, q, j=0.0: [b + V((rr * q * math.sin(TAU * i / n), rr * q * math.cos(TAU * i / n), z + j * rnd.uniform(-1, 1))) for i in range(n)]
        m = loft([rg(-1.4, 1.35, 0.3), rg(1.2, 1.22, 0.7), rg(2.4, 1.0, 0.3), rg(h * 0.72, 0.95), rg(h - 0.6, 1.10, 0.5), rg(h + 0.3, 0.98, 0.3), rg(h - 0.9, 0.58)], WAX, "bone", cols=[WAXD, WAXD, WAX, WAX, WAXL, WAXL], jit=0.05)
        m.col[-1] = HOT  # the melted hollow is lit
        out.append(m.outward().bind("LeftPauldron"))
        for _ in range(2):  # wax that ran down
            a = rnd.uniform(0, TAU)
            d = V((math.sin(a), math.cos(a), 0))
            l = h * rnd.uniform(0.3, 0.62)
            out.append(tube([b + d * rr * 1.0 + V((0, 0, h - 0.4)), b + d * rr * 1.12 + V((0, 0, h - l * 0.6)), b + d * rr * 1.10 + V((0, 0, h - l))], [0.7, 0.85, 0.35], 4, WAXL, "bone", jit=0.05).bind("LeftPauldron"))
        out.append(tube([b + V((0, 0, h - 1)), b + V((0.2, 0, h + 1.2))], 0.3, 4, VOID, "matte").bind("LeftPauldron"))
        f = 0.8 + 0.25 * (h / 20)
        fl = lambda q, col, dz: loft([[b + V((sx * q * f * math.sin(TAU * i / 5 + k) + lean, sx * q * f * math.cos(TAU * i / 5 + k), h + dz + z * f)) for i in range(5)] for z, sx, lean in ((0.4, 0.5, 0), (2.4, 1.0, 0.1), (4.8, 0.7, 0.5), (8.6, 0.04, 0.3))], col, "glow", jit=0.05)
        out.append(glowing(fl(1.9, EMBER, 0), k, (EMBER, "#ffb81e", "#ffc834")).bind("LeftFlames"))
    return out


# ------------------------------------------------------------------ the belfry
def belfry(r):
    out = []
    on = lambda m, bone="Belfry": m.bind(bone)
    beam = lambda a, b, w_, h_, cols=(WOOD, WOODL), up=(0, 0, 1): S.edges(loft([[V(p) + s_ * x * w_ + u_ * y * h_ for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for p, s_, u_ in _pair(a, b, up)], cols[0], "wood", jit=0.08), 0.28, 0.28, 30, "#d8b48a")

    def _pair(a, b, up):
        a, b = V(a), V(b)
        t = (b - a).normalized()
        u_ = V(up)
        u_ = (u_ - t * u_.dot(t)).normalized()
        s_ = t.cross(u_)
        return [(a, s_, u_), (b, s_, u_)]

    def band(p, d, w_, h_, t=2.0, col=I):
        """Iron strap around a timber."""
        d = V(d).normalized()
        u_ = V((0, 1, 0))
        s_ = d.cross(u_).normalized()
        u_ = s_.cross(d)
        rg = lambda z, k: [V(p) + d * z + s_ * x * (w_ + k) + u_ * y * (h_ + k) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        return loft([rg(-t, -0.4), rg(-t * 0.8, 0.8), rg(t * 0.8, 0.8), rg(t, -0.4)], col, "metal", cols=[RIM, col, RIM], jit=0.03, cap=(False, False)).outward()
    # saddle on the hump
    sad = S.lame(P(0, 8, 0), (0, 0, 1), (0, 1, 0), [(150, 26.5), (163, 27.6), (177, 24.4)], (-74, 74), 8, (I, IL), 2.0, 1.5, 0, 0, 2.0, tight=True)
    out.append(on(sad))
    for s in (1, -1):
        a, b = P(s * 25, 25, 156), P(s * 31, 25, 249)
        d = (b - a).normalized()
        out.append(on(beam(a, b, 3.3, 3.3, up=(0, 1, 0))))
        for t in (0.07, 0.30, 0.62):
            q = a.lerp(b, t)
            out.append(on(band(q, d, 3.3, 3.3)))
            out.append(on(rivet(q + V((0, 4.2, 0)), (0, 1, 0), 1.2, RIML)))
            out.append(on(rivet(q + V((0, -4.2, 0)), (0, -1, 0), 1.2, RIML)))
        # braces to the beam and to the back
        out.append(on(beam(a.lerp(b, 0.74), P(s * 17.5, 25, 247), 2.0, 2.0, up=(0, 1, 0))))
        out.append(on(beam(P(s * 22, 19, 170), a.lerp(b, 0.34) + V((0, -2, 0)), 1.9, 1.9, up=(0, 1, 0))))
        # rear strut that keeps the banners clear
        out.append(on(beam(a.lerp(b, 0.52), P(s * 27.4, 39.5, 208), 1.6, 1.6, up=(0, 0, 1))))
    # beam: longer on his left, where the pulley hangs
    out.append(on(beam(P(-57, 25, 250.4), P(66, 25, 250.4), 3.4, 3.2)))
    for x in (-55, -31, 31, 53.5, 64):
        out.append(on(band(P(x, 25, 250.4), (1, 0, 0), 3.2, 3.4, 1.8 if abs(x) < 60 else 2.2, I if abs(x) != 31 else G)))
    out.append(on(beam(P(-30, 40, 208), P(30, 40, 208), 1.5, 1.5)))
    for x in (-31, 31):
        out.append(on(S.golden(ico(2.4, 1, G, "gold").move(x, 40, 208), 0.1, angle=20)))
    # gothic arch between the posts, gold like the window in his chest
    for s in (1, -1):
        path = [P(s * 27.6, 20.4, 221), P(s * 26.4, 20.4, 231), P(s * 20.5, 20.4, 239.4), P(s * 11, 20.4, 244.8), P(0, 20.4, 248.6)]
        out.append(on(S.golden(tube(path, [(1.5, 1.3)] * 5, 5, G, "gold", up=(0, -1, 0), jit=0.04), 0.12)))
    # pulley with its hook
    q = PULLEY
    out.append(on(S.golden(loft([[q + V((x, rr * math.sin(TAU * i / 10), rr * math.cos(TAU * i / 10))) for i in range(10)] for x, rr in ((-2.2, 4.0), (-2.0, 6.0), (-0.8, 6.0), (-0.4, 4.6), (0.4, 4.6), (0.8, 6.0), (2.0, 6.0), (2.2, 4.0))], G, "gold", cols=[GD, GL, GD, BD, GD, GL, GD], jit=0.04), 0.12)))
    out.append(on(rivet(q + V((2.4, 0, 0)), (1, 0, 0), 1.8, RIML)))
    # roof: a steep gothic spire in verdigris shingles
    prof = [(0, 34.0, 24.5), (5.5, 27.2, 19.6), (16.5, 20.0, 14.6), (28.5, 11.8, 9.0), (43, 1.9, 1.7)]
    base = 255.0
    ctr = P(0, 25, 0)
    k4 = 4
    rnd = random.Random(21)

    def square(hx, hy, z, dz=None):
        q_ = []
        cs = ((-1, -1), (1, -1), (1, 1), (-1, 1))
        for a in range(4):
            for i in range(k4):
                t = i / k4
                x, y = cs[a][0] + (cs[(a + 1) % 4][0] - cs[a][0]) * t, cs[a][1] + (cs[(a + 1) % 4][1] - cs[a][1]) * t
                q_.append(ctr + V((x * hx, y * hy, z + (dz[a * k4 + i] if dz else 0))))
        return q_
    for i in range(4):
        (z0, x0, y0), (z1, x1, y1) = prof[i], prof[i + 1]
        dz = [rnd.uniform(-0.9, 0.5) for _ in range(4 * k4)]
        m = loft([square(x0 - 1.4, y0 - 1.4, base + z0 - 0.4), square(x0 + 1.9, y0 + 1.9, base + z0 - 2.2, dz), square(x0 + 1.7, y0 + 1.7, base + z0 + 0.4, dz), square(x1 + 0.2, y1 + 0.2, base + z1 + 0.6)], VG, "metal", cap=(False, False), jit=0.05)
        for f_ in range(len(m.f)):
            m.col[f_] = VGD if f_ < 4 * k4 else VGL if f_ < 8 * k4 else rnd.choice(PATINA)
        out.append(on(m.outward()))
    for sx in (1, -1):
        for sy in (1, -1):
            path = [ctr + V((sx * (x + 1.2), sy * (y + 1.2), base + z + 0.6)) for z, x, y in prof]
            out.append(on(S.golden(tube([path[0] + V((sx * 1.6, sy * 1.0, -1.2)), *path[1:]], [1.7, 1.4, 1.25, 1.1, 0.9], 4, G, "gold", jit=0.05), 0.12)))
    frame_ = loft([square(30.5, 21.0, base - 3.0), square(32.5, 22.5, base - 2.6), square(32.5, 22.5, base - 0.2)], WOOD, "wood", cap=(True, False), jit=0.08)
    out.append(on(frame_.outward()))
    # a gable to the front and one to the back, each with a lit rose window
    for sy in (-1, 1):
        fy = 25 + sy * 24.4
        gp = pts(L=(-15.5, fy, 253.5), R=(15.5, fy, 253.5), T=(0, fy, 278.0), Lb=(-15.5, 25 + sy * 10, 253.5), Rb=(15.5, 25 + sy * 10, 253.5), Tb=(0, 25 + sy * 6, 278.0))
        rims = {"L T": (2.4, G, 0.5, 0.4, "gold"), "T R": (2.4, G, 0.5, 0.4, "gold"), "L R": (1.8, G, 0.5, 0.4, "gold")}
        out.append(on(S.finish(rimmed({k: gp[k] for k in "LRT"}, [("L R T", I)], rims, P(0, 25, 259)), 1.4, 0.2, 0.5, 14, tight=True)))
        out.append(on(facets(gp, [("L T Tb Lb", VG), ("T R Rb Tb", VGL)], "metal", 0.04).facing(P(0, 25, 259))))
        oc = P(0, fy + sy * 0.2, 262.4)
        disc = lambda rr, d, n=8: [oc + V((rr * math.sin(TAU * (i + 0.5) / n), sy * d, rr * math.cos(TAU * (i + 0.5) / n))) for i in range(n)]
        out.append(loft([disc(4.6, 0.1), disc(0.6, 0.9)], EMBER, "glow", cap=(False, True), jit=0.05).facing(P(0, 25, 263)).bind("Lantern"))
        glowing(out[-1], 5, (EMBER, HOT, "#ffba24", RED))
        out.append(on(loft([disc(4.4, 0.0), disc(4.7, 1.4), disc(5.9, 1.2), disc(6.3, -0.4)], G, "gold", cap=(False, False), cols=[GD, GL, G], jit=0.04)))
        for i in range(4):
            d = V((math.sin(TAU * i / 8), 0, math.cos(TAU * i / 8)))
            out.append(on(tube([oc - d * 4.8 + V((0, sy * 1.1, 0)), oc + d * 4.8 + V((0, sy * 1.1, 0))], 0.42, 4, G, "gold", jit=0.04)))
    tip = ctr + V((0, 0, base + 42))
    rg = lambda z, rr, n=6: [tip + V((rr * math.sin(TAU * i / n), rr * math.cos(TAU * i / n), z)) for i in range(n)]
    out.append(on(S.golden(loft([rg(-1, 2.6), rg(1.4, 3.4), rg(3.0, 1.6), rg(5.0, 3.0), rg(7.6, 3.0), rg(9.4, 1.1), rg(19, 0.1)], G, "gold", cols=[G, GL, GD, G, GL, G], jit=0.04), 0.12)))
    # the bell itself, its yoke of wood turns with it
    b = S.bell(18.0, 27.0, 14, (B, BL, B, VG), BL, inside="#3a2016", seed=4).move(YOKE + V((0, 0, -29.0)))
    out.append(on(b, "Toll"))
    out.append(on(beam(YOKE + V((-14.5, 0, 0.4)), YOKE + V((14.5, 0, 0.4)), 2.7, 3.0, (WOODD, WOOD)), "Toll"))
    for x in (-8, 8):
        out.append(on(band(YOKE + V((x, 0, 0.4)), (1, 0, 0), 3.0, 2.7, 1.3), "Toll"))
    sgn = b.copy().bvh()
    for d in (V((0, 1, 0)), V((0, -1, 0))):
        o = YOKE + V((0, 0, -17.6)) - d * 60
        out.append(decal(sgn, [(x * 0.62, (y - 4) * 0.62) for x, y in BELL_SIGN], o, d, lift=0.3, col=GL, mat="gold", thick=0.2).bind("Toll"))
    out.append(on(tube([YOKE + V((0, 0, -9)), YOKE + V((0, 0, -25))], 1.0, 5, BD, "metal"), "Clapper"))
    out.append(on(glowing(ico(4.0, 1, HOT, "glow"), 7, (HOT, EMBER, "#ffc834")).move(YOKE + V((0, 0, -27.6))), "Clapper"))
    # two little ones at the right end of the beam
    for i, (x, h, rr) in enumerate(SMALL):
        t = P(x, 25, 244)
        m = S.bell(rr, h * 0.92, 8, (PATINA, (B, BL, B))[i], BL, rich=False, seed=i + 3).move(t + V((0, 0, -h - 3)))
        out.append(on(m, f"SmallBell{i+1}"))
        out.append(on(loop(t + V((0, 0, -4)), (1, 0, 0), (0, 0, 1), (1.6, 5.4), 0.55, 5, GD), f"SmallBell{i+1}"))
        out.append(on(ico(1.7, 1, GD, "gold").move(t + V((0, 0, -h - 3.4))), f"SmallBell{i+1}"))
    # the chain he rings with
    out.append(on(chain_links(PULLEY + V((0, 0, -4)), PULLEY + V((0, 0, -76)), 3.4, 0.72, (IL, I)).paint(mat="metal"), "Rope1"))
    end = PULLEY + V((0, 0, -112))
    out.append(on(chain_links(PULLEY + V((0, 0, -76)), end, 3.4, 0.72, (IL, I)).paint(mat="metal"), "Rope2"))
    rs = []
    for i in range(8):
        d = V((math.sin(TAU * i / 8), 0, math.cos(TAU * i / 8)))
        q = end + V((0, 0, -5.4)) + d * 5.4
        rs.append([q + d * 1.1, q + V((0, 1.1, 0)), q - d * 1.1, q - V((0, 1.1, 0))])
    out.append(on(S.golden(loft(rs, G, "gold", closed=True, jit=0.05), 0.1), "Rope2"))
    return out


# ------------------------------------------------------------------ the hammer
def hammer():
    out = []

    def put(m, bone="Weapon"):
        m.map(lambda v: W(v.x, v.y, v.z))
        return m.outward().bind(bone)

    def rod(prof, n, mat, cols, phase=0.5, flat=0.9, edge=WARM, e=0.45, b=0.14):
        rs = [[V((s, rr * math.cos(a), rr * flat * math.sin(a))) for a in (TAU * (i + phase) / n for i in range(n))] for s, rr in prof]
        return loft(rs, cols[0], mat, cols=cols, jit=0.04).outward().bevel(b, 1, angle=16, edge_light=e, edge_to=edge, convex=True, recalc=False)
    out.append(put(rod([(BUTT + 8, 3.0), (-24, 3.2), (-23.5, 3.6), (24, 3.6), (24.5, 3.2), (HEAD_S - 10, 3.3)], 8, "wood", [WOOD, WOODD, STRAPD, WOODD, WOODL], edge="#d8b48a", e=0.25)))
    for i in range(11):  # leather winding
        s = -21 + i * 4.2
        ring_ = lambda ds, rr: [V((s + ds + 1.2 * math.sin(TAU * k / 8), rr * math.cos(TAU * k / 8), rr * 0.9 * math.sin(TAU * k / 8))) for k in range(8)]
        out.append(put(loft([ring_(-1.1, 3.6), ring_(-0.7, 4.05), ring_(0.7, 4.05), ring_(1.1, 3.6)], STRAP, "leather", cap=(False, False), cols=[STRAPD, "#64483a", STRAPD], jit=0.06)))
    for s, k in ((-26, 1.0), (27, 1.0), (46, 1.1)):
        out.append(put(rod([(s - 2.8 * k, 3.2), (s - 2.2 * k, 4.6 * k), (s, 5.2 * k), (s + 2.2 * k, 4.6 * k), (s + 2.8 * k, 3.2)], 8, "gold", [GD, G, GL, GD])))
    # pommel: a small bell, mouth down the shaft
    out.append(put(S.bell(7.0, 11, 10, PATINA, BL, inside=VOID, rich=False, seed=2).map(lambda v: V((BUTT - 2 + v.z, v.x, v.y)))))
    out.append(put(rod([(BUTT - 1, 2.6), (BUTT - 5, 3.0), (BUTT - 9, 1.0)], 6, "gold", [GD, G])))
    # head: iron block that clasps the shaft
    hs = HEAD_S
    bx = lambda e, a, f: [V((hs - a, e, -f)), V((hs + a, e, -f)), V((hs + a, e, f)), V((hs - a, e, f))]

    def oct_(e, a, f, c=0.62):
        return [V((hs + x * a, e, y * f)) for x, y in ((-c, -1), (c, -1), (1, -c), (1, c), (c, 1), (-c, 1), (-1, c), (-1, -c))]
    out.append(put(S.solid(loft([oct_(-7.5, 10.5, 9.0), oct_(-6.6, 12, 10.4), oct_(5.6, 12, 10.4), oct_(6.6, 10.6, 9.4)], I, "metal", cols=[RIM, I, RIM], jit=0.03), 0.3, 0.5, 20)))
    out.append(put(S.golden(loft([oct_(-2.4, 12.2, 10.6), oct_(-2.0, 13.2, 11.6), oct_(1.2, 13.2, 11.6), oct_(1.6, 12.2, 10.6)], G, "gold", cap=(False, False), cols=[GD, G, GD], jit=0.03), 0.16)))
    # the bell: its crown sits on the block, its mouth is the face of the hammer
    BR, BH = 23.0, MOUTH_E - 6.0
    bell_ = S.bell(BR, BH, 14, PATINA, BL, inside="#4a2414", seed=15)
    onto = lambda m: m.map(lambda v: V((hs + v.x, MOUTH_E - v.z, v.y)))
    bell_ = onto(bell_)
    out.append(put(bell_))
    deep = [(0.70, 0.20), (0.56, 0.50), (0.40, 0.66), (0.05, 0.70)]
    gl = loft([[P(r_ * BR * math.sin(TAU * i / 10), r_ * BR * math.cos(TAU * i / 10), z * BH) for i in range(10)] for r_, z in deep], EMBER, "glow", cap=(False, True), jit=0.05)
    gl = glowing(gl, 9, (EMBER, RED, "#ff9c10"))
    gl.f = [tuple(q) for q in gl.f]
    gl = put(onto(gl), "WeaponGlow")
    gl.f = [tuple(reversed(q)) for q in gl.f]  # seen from inside
    out.append(gl)
    out.append(put(onto(glowing(ico(6.0, 1, HOT, "glow"), 4, (HOT, "#ffe070", "#ffc834")).move(0, 0, BH * 0.26)), "WeaponGlow"))
    out.append(put(onto(tube([P(0, 0, BH * 0.8), P(0, 0, BH * 0.3)], 1.6, 6, BD, "metal"))))
    # letters of cast gold around its waist
    tree = bell_.bvh()
    rnd = random.Random(8)
    for k in range(7):
        a = TAU * k / 7 + 0.2
        d = -(EA * 0 + (W(math.sin(a), 0, math.cos(a)) - W(0, 0, 0))).normalized()
        o = W(hs, MOUTH_E - BH * 0.44, 0) - d * 60
        for l in ([(-1.6, -3.0), (-1.6, 3.0)], [(-1.6, rnd.choice((3.0, 0.4))), (1.8, rnd.choice((0.4, 2.0, -1.4)))], [(1.8, 2.4), (1.8, rnd.choice((-3.0, -0.6)))]):
            out.append(stroke(tree, l, 1.05, o, d, up=EA, lift=0.30, col=GL, mat="gold", taper=False, step=3, thick=0.3).bind("Weapon"))
    # counterweight: iron steps with a crown of spikes
    st = [(-7, 11.0, 9.6), (-8.4, 14.0, 12.4), (-15, 14.0, 12.4), (-16.4, 12.4, 11.0), (-17.4, 12.4, 11.0), (-19, 15.4, 13.8), (-25, 15.4, 13.8), (-26.6, 13.2, 11.8)]
    m = loft([oct_(e, a, f, 0.58) for e, a, f in st], I, "metal", cols=[RIM, I, RIM, G, RIM, IL, RIM], jit=0.03)
    for q in range(3 * 8, 4 * 8):
        m.mat[q] = "gold"
    out.append(put(S.solid(m, 0.32, 0.5, 20)))
    for x, y in ((-7.6, -6.6), (7.6, -6.6), (7.6, 6.6), (-7.6, 6.6), (0, 0)):
        k = 1.35 if x == 0 else 1.0
        out.append(put(S.golden(loft([[V((hs + x + rr * math.cos(TAU * (i + 0.5) / 4), e, y + rr * math.sin(TAU * (i + 0.5) / 4))) for i in range(4)] for e, rr in ((-26, 5.2 * k), (-27.4, 5.0 * k), (-26.6 - 8.5 * k, 0.12))], G, "gold", cols=[GD, GL], jit=0.05), 0.16)))
    # a low cap on top: he sets the hammer down on it
    out.append(put(rod([(hs + 9, 5.0), (hs + 13, 7.0), (hs + 16, 6.4), (hs + 18.4, 3.6)], 8, "gold", [GD, GL, G])))
    return out


# ------------------------------------------------------------------ the great bell of his last ability
CENTRES = []
HULLS = []


def great_bell():
    """A bell twice as tall as a man, cast in nine pieces along its cracks. It is modelled tiny
    inside his chest; its bones blow it up when he calls it. Origin: centre of its mouth."""
    out = []
    R0, H0 = GREAT_R / K * GREAT_K, GREAT_H / K * GREAT_K
    prof = [(1.0, 0.0, BL), (1.02, 0.055, BL), (0.93, 0.125, "g"), (0.955, 0.14, "g"), (0.91, 0.20, "b"), (0.84, 0.27, "b"), (0.765, 0.37, "b"), (0.715, 0.47, "b"), (0.68, 0.57, "b"), (0.65, 0.655, "g"), (0.675, 0.668, "g"), (0.65, 0.72, "b"), (0.60, 0.80, "b"), (0.525, 0.885, "b"), (0.30, 0.985, "b"), (0.10, 1.0, "b")]
    n = 18
    rnd = random.Random(17)
    jag = {}

    def q(i, j):
        i %= n
        if (i, j) not in jag:
            loose = prof[j][2] == "b" and 4 < j < 13 and j != 11
            jag[i, j] = (rnd.uniform(-0.22, 0.22) if loose else 0, rnd.uniform(-0.022, 0.022) if loose else 0)
        da, dz = jag[i, j]
        a = TAU * (i + 0.5 + da) / n
        r_, z = prof[j][0], prof[j][1] + dz
        return P(r_ * R0 * math.sin(a), -r_ * R0 * math.cos(a), z * H0)
    seeds = [(0.0, 0.16), (0.21, 0.30), (0.42, 0.14), (0.62, 0.32), (0.82, 0.18), (0.10, 0.62), (0.36, 0.66), (0.72, 0.64), (0.5, 1.02)]
    ms = [Mesh() for _ in seeds]
    for j in range(len(prof) - 1):
        for i in range(n):
            a, b, c, d = q(i, j), q(i + 1, j), q(i + 1, j + 1), q(i, j + 1)
            tris = ((a, b, c), (a, c, d)) if (i + j) % 2 else ((a, b, d), (b, c, d))
            k = prof[j][2]
            col = {"b": None, "g": (G, GL)[j % 2]}.get(k, k)
            for t in tris:
                m_ = sum(t, V((0, 0, 0))) / 3
                u_, z_ = math.atan2(m_.x, -m_.y) / TAU % 1, m_.z / H0
                near = lambda s: (min(abs(u_ - s[0]), 1 - abs(u_ - s[0])) * 4.2 * (1 - 0.75 * min(z_, s[1]))) ** 2 + (z_ - s[1]) ** 2 * 3.2
                p = min(range(len(seeds)), key=lambda x: near(seeds[x]))
                m = ms[p]
                o = len(m.v)
                m.v += [v.copy() for v in t]
                m.w += [{}, {}, {}]
                m.add_face((o, o + 1, o + 2), col or rnd.choice((VG, VG, VGL, VGD, B)), "metal" if k == "b" else "gold", jit=0.04)
    # the sign of the ringers in relief, one on every other side
    for k in range(5):
        a = TAU * (k / 5) + 0.02
        d = V((math.sin(a), -math.cos(a), 0))
        s_ = V((math.cos(a), math.sin(a), 0))
        quad = lambda x0, z0, x1, z1, w_: [(x0 - w_, z0), (x0 + w_, z0), (x1 + w_, z1), (x1 - w_, z1)]
        for x0, z0, x1, z1, w_ in ((0, 0.40, 0, 0.55, 0.030), (-0.07, 0.475, 0.07, 0.475, 0.0), (0, 0.33, 0, 0.36, 0.045)):
            poly = quad(x0, z0, x1, z1, w_) if w_ else [(-0.11, 0.455), (0.11, 0.455), (0.11, 0.49), (-0.11, 0.49)]
            m_ = min(range(len(seeds)), key=lambda x: (min(abs(a / TAU - seeds[x][0]), 1 - abs(a / TAU - seeds[x][0])) * 4.2 * (1 - 0.75 * min(0.45, seeds[x][1]))) ** 2 + (0.45 - seeds[x][1]) ** 2 * 3.2)
            r_ = lambda z: 0.725 + (0.52 - z) * 0.55 + 0.02
            m = Mesh()
            m.v = [d * (r_(z) * R0) + s_ * x * R0 + V((0, 0, z * H0)) for x, z in poly] + [d * (r_(z) * R0 * 0.93) + s_ * x * R0 + V((0, 0, z * H0)) for x, z in poly]
            m.add_face((0, 1, 2, 3), GL, "gold")
            for i in range(4):
                m.add_face((i, i + 4, (i + 1) % 4 + 4, (i + 1) % 4), G, "gold")
            m.w = [{} for _ in m.v]
            ms[m_].extra = getattr(ms[m_], "extra", []) + [m.outward()]
    for i, m in enumerate(ms):
        m.facing(P(0, 0, H0 * 0.35))
        m.weld(1e-3)
        k = len(m.f)
        m.shell(R0 * 0.095, "#010203", "#2c1a12")
        for f_, c, _ in list(m.centers()):
            if f_ < k:
                continue
            if m.col[f_] == "#010203":
                lip = c.z < H0 * 0.004
                m.col[f_], m.mat[f_] = (B, "gold") if lip else ((RED, EMBER)[f_ % 2], "glow")
            else:
                m.mat[f_] = "metal"
        S.edges(m, R0 * 0.010, 0.45, 30)
        for x in getattr(m, "extra", []):
            m.join(x)
        if i == 8:  # crown loops
            for a in range(4):
                d = V((math.sin(TAU * a / 4), math.cos(TAU * a / 4), 0))
                t = V((0, 0, H0 * 0.985))
                m.join(S.golden(tube([t + d * R0 * 0.22, t + d * R0 * 0.36 + V((0, 0, R0 * 0.20)), t + d * R0 * 0.24 + V((0, 0, R0 * 0.40)), t + V((0, 0, R0 * 0.42))], [(R0 * 0.075, R0 * 0.065)] * 4, 6, B, "gold", up=(d.y, -d.x, 0), jit=0.05), 0.05))
        c = sum(m.v, V((0, 0, 0))) / len(m.v)
        CENTRES.append(c * K / GREAT_K)  # metres at full size, from the mouth
        HULLS.append([(v - c) * K / GREAT_K for v in m.v[::2]])
        h = GREAT_AT + V((0, 0, i * 0.5))
        m.w = [{} for _ in m.v]
        out.append(m.move(h - c).bind(f"Great{i+1}"))
    inner = [(0.80, 0.02), (0.76, 0.14), (0.62, 0.36), (0.55, 0.62), (0.44, 0.84), (0.10, 0.92)]
    m = loft([[P(r_ * R0 * math.sin(TAU * i / 12), r_ * R0 * math.cos(TAU * i / 12), z * H0) for i in range(12)] for r_, z in inner], EMBER, "glow", jit=0.05)
    out.append(glowing(m, 11).move(GREAT_AT - P(0, 0, 0)).bind("GreatGlow"))
    return out


def fallen_bell():
    """The bell of the belfry once more: it comes loose when he dies."""
    b = S.bell(18.0, 27.0, 12, (B, BL, B, VG), BL, inside="#1c120e", rich=False, seed=4)
    y = S.edges(box(29, 5.4, 6.0, WOODD, "wood", jit=0.08), 0.28, 0.28, 30, "#d8b48a").move(0, 0, 29.4)
    return [m.move(P(0, 4, 135)).bind("Fallen") for m in (b, y)]


def meshes(r):
    left = [*tassets(r), *skirts(r), *leg(r)]
    return [*[m.move(-NECK).scale(BIG).move(NECK) for m in head(r)], *torso(r), *belt(r), *tabard(r), *banners(r), *left, *[m.mirrored() for m in left], *arm(r, True), *[m.mirrored() for m in arm(r, False)],
            *pauldron_bell(), *[m.mirrored() for m in pauldron_candles()], *belfry(r), *hammer(), *great_bell(), *fallen_bell()]


# ------------------------------------------------------------------ posing
BASE = {**CHANNELS, **dict(
    hips=(0.0, 0.0, -0.06), hipr=(5, 0, 10), spine=(5, 0, -3), chest=(5, 0, -5), look=(0, 3, 0),
    lf=(0.11, -0.14, 0, 0, 16), rf=(0.11, 0.14, 0, 0, 30),
    at=(-0.70, -0.16, 0.034), world=1, blade=(-14, -75), edge=-150, slide=0.0, both=0, gap=-0.38,
    lh=(0.62, -0.24, 0.02), lfin=(4, -46), lpalm=(-84, 0), lhand=(0.0, 0.85),
    polr=(-0.8, 0.5, -0.4), poll=(0.8, 0.5, -0.4),
    ring=0,                     # how far the bell on his back swings, degrees
    pull=0,                     # 1 = the left hand holds the chain
    flame=1, lamp=1, wglow=1, core=1, eyes=1,  # candles, rose window, hammer, chest, eyes: 0 = out
    call=(0, -2.9, 0, 0),       # the great bell: x, y, z of its mouth, size (0 = not there)
    tilt=(0, 0),                # how it leans: over x, over y
    crack=0,                    # 1 = its pieces stand apart and the fire inside shows
)}
STAND = BASE["at"]


class Ringer(Fighter):
    def clip(self, name, length, pose_at, loop=False, **kw):
        return super().clip(name, length, lambda t: {**pose_at(t), "length": length}, loop, **kw)


BONES = rig()
BONES.scaled(K)
F = Ringer(BONES, **ARM.fighter(K), one_edge=True, grip_curl=(70, 84, 64, 0.0))


def free(p, c, bone, pos, q, size):
    """Put a bone that hangs on the root somewhere in the world."""
    x, y, z, w = c["root"]
    qr = euler(z=w).inverted()
    p.q[bone] = qr @ q
    p.t[bone] = qr @ (V(pos) - V((x, y, z))) - p.rig.head[bone]
    p.scale(bone, max(size, 0.001))


def dress(p, c, t):
    """What hangs on him, what glows, and the great bell."""
    r = p.rig
    L = c["length"]
    down = p.q["Hips"].inverted() @ V((0, 0, -1))
    lean = clamp(math.degrees(math.atan2(-down.y, max(-down.z, 0.2))), 0, 40)
    for sd, s in SIDES:
        a0 = (r.head[f"{sd}ForeArm"] - r.head[f"{sd}Arm"]).normalized()
        sw = a0.rotation_difference(p.q[f"{sd}Arm"] @ a0)
        p.q[f"{sd}Pauldron"] = Quaternion().slerp(sw, 0.20)
        p.q[f"{sd}PauldronLow"] = Quaternion().slerp(sw, 0.55)
        p.q[f"{sd}Knee"] = Quaternion().slerp(p.q[f"{sd}Leg"], 0.48)
        bend = min(math.degrees(p.q[f"{sd}Leg"].angle), 100) / 100
        p.t[f"{sd}Knee"] = p.q[f"{sd}Knee"] @ V((0, 0.045 * bend, 0))
        d = p.q[f"{sd}UpLeg"] @ V((0, 0, -1))
        fwd, out = math.degrees(math.atan2(-d.y, max(-d.z, 0.2))), math.degrees(math.atan2(d.x * s, max(-d.z, 0.35)))
        lift = clamp(fwd, -14, 100)
        p.rot(f"{sd}Tasset1", x=-max(lift * 0.42, lean * 0.8), y=-s * (max(out, 0) * 0.45 + abs(lift) * 0.10))
        p.rot(f"{sd}Tasset2", x=-lift * 0.22 - lean * 0.3, y=-s * (max(out, 0) * 0.8 + abs(lift) * 0.14))
        p.rot(f"{sd}SkirtBack1", x=max(-fwd, 0) * 0.4, y=-s * max(out, 0) * 0.6)
    G_, H = p.world()
    # the bell turns around its beam and wants to hang straight
    d = G_["Belfry"].inverted() @ V((0, 0, -1))
    plumb = clamp(math.degrees(math.atan2(d.y, -d.z)), -24, 24)
    p.rot("Toll", x=plumb + c["ring"])
    p.rot("Clapper", x=clamp(-0.5 * c["ring"], -26, 26))
    for b in ("SmallBell1", "SmallBell2", "Rope1", *(f"Chime{i+1}" for i in range(5)), *(f"HipBell{i+1}" for i in range(3))):
        want = G_[r.parent[b]].inverted() @ V((0, 0, -1))
        p.q[b] = Quaternion().slerp(V((0, 0, -1)).rotation_difference(want), 0.8)
    if c["pull"] > 0:
        # the chain runs from the pulley to the fist
        top = H["Belfry"] + G_["Belfry"] @ (r.head["Rope1"] - r.head["Belfry"])
        fist = H["LeftHand"] + G_["LeftHand"] @ F.palm_at[1]
        way = fist - top
        rest = V((0, 0, -1))
        qb = G_["Belfry"].inverted()
        k = smooth(c["pull"])
        p.q["Rope1"] = p.q["Rope1"].slerp(rest.rotation_difference(qb @ way), k)
        p.scale("Rope1", 1, 1, 1 + (way.length / (r.tail["Rope1"] - r.head["Rope1"]).length - 1) * k)
        # below the fist it hangs free
        hang = V((0, 0.12, -1)).normalized()
        p.q["Rope2"] = (G_["Belfry"] @ p.q["Rope1"]).inverted() @ rest.rotation_difference(hang)
        p.t["Rope2"] = V((0, 0, 0))
    f = c["flame"]
    a, b = TAU * max(round(L * 3.1), 1) * t / L, TAU * max(round(L * 5.3), 1) * t / L
    p.scale("RightFlames", max(f * (1 + 0.04 * math.sin(b)), 0.001), max(f * (1 + 0.04 * math.cos(a)), 0.001), max(f * (1 + 0.05 * math.sin(a) + 0.04 * math.sin(b + 1)), 0.001))
    for b, k in (("Lantern", c["lamp"]), ("WeaponGlow", c["wglow"]), ("Core", c["core"]), ("Eyes", c["eyes"]), ("LeftGlowShoulder", c["core"]), ("LeftGlowArm", c["core"]), ("LeftGlowHand", c["core"])):
        p.scale(b, max(k, 0.001))
    # the great bell
    x, y, z, size = c["call"]
    q = euler(x=c["tilt"][0], y=c["tilt"][1])
    z += GREAT_R * 0.95 * size * (abs(math.sin(rad(c["tilt"][0]))) + abs(math.sin(rad(c["tilt"][1])))) * smooth(1 - z)  # it rocks on its rim
    each = c.get("each")
    for i in range(PIECES):
        o = CENTRES[i] if CENTRES else V((0, 0, 0))
        apart = V((o.x, o.y, (o.z - 0.9) * 0.6)) * 0.055 * c["crack"]
        pos, qq, k = V((x, y, z)) + q @ ((o + apart) * size), q, size
        if each:
            pos, qq, k = each(i, pos, qq, k)
        free(p, c, f"Great{i+1}", pos, qq, k / GREAT_K)
    free(p, c, "GreatGlow", V((x, y, z)), q, size * smooth(c["crack"] * 2) / GREAT_K * (0.97 if not each else c.get("fire", 1)))
    fb = c.get("fallen")
    free(p, c, "Fallen", fb[0] if fb else V((0, 0, 1)), fb[1] if fb else Quaternion(), 1 if fb else 0)
    if fb:
        p.scale("Toll", 0.001)


F.dress = dress
LAG = dict(hips=-0.03, hipr=-0.03, spine=-0.01, at=0.01, blade=0.02)


def action(name, L, lag=LAG, base=None, end=None):
    return Score(base or BASE, L, lag=lag, end=end or BASE)


# ------------------------------------------------------------------ clips
def apose():
    def f(p, t):
        for sd, s in SIDES:
            p.q[f"{sd}ForeArm"] = turn((0, 1, 0), s * 5)
            F.fingers(p, sd, "rest", 0.8)
        G_, H = p.world("Weapon")
        b, at = V((0, 0, 1)), V((-1.30, -0.05, 0.62))
        q = (frame_of(b, V((0, -1, 0))) @ frame_of((0, -1, 0), mir(EA, -1)).transposed()).to_quaternion()
        p.q["Weapon"] = G_["RightHand"].inverted() @ q
        p.t["Weapon"] = G_["RightHand"].inverted() @ (at - H["RightHand"]) - (p.rig.head["Weapon"] - p.rig.head["RightHand"])
        for b in (*(f"Great{i+1}" for i in range(PIECES)), "GreatGlow", "Fallen"):
            p.scale(b, 0.001)
    return Clip("A-Pose", 1 / 30, f, springs=False)


def idle():
    """He breathes like a bellows; everything on him sways and answers late."""
    L = 5.0

    def at(t):
        a = TAU * t / L
        br = math.sin(2 * a)
        return add(BASE, hips=(0.016 * math.sin(a), 0.004 * math.cos(a), 0.009 * math.sin(2 * a - 0.5)), hipr=(0.5 * br, 1.0 * math.sin(a), 1.4 * math.sin(a - 0.3)),
                   spine=(1.0 * br, -0.8 * math.sin(a), 0), chest=(-2.4 * br, -0.6 * math.sin(a), 1.0 * math.sin(a - 0.5)), look=(9 * math.sin(a - 0.9), 1.6 * math.sin(2 * a - 0.9), 2.0 * math.sin(a)),
                   lh=(0.014 * math.sin(a - 0.4), 0.012 * math.sin(a), 0.020 * math.sin(2 * a - 0.8)), lhand=(0, 0.12 * math.sin(2 * a - 1.2)), ring=5 * math.sin(2 * a - 1.0))
    return F.clip("Idle", L, at, loop=True)


WALK = [(0.0, -0.36, 0.0, -16), (0.10, -0.26, 0.0, 0), (0.46, 0.12, 0.0, 6), (0.60, 0.28, 0.0, 34), (0.70, 0.24, 0.09, 46), (0.83, -0.07, 0.13, 14), (0.94, -0.36, 0.07, -15)]
RUN = [(0.0, -0.40, 0.0, -6), (0.08, -0.24, 0.0, 2), (0.22, 0.12, 0.0, 12), (0.36, 0.42, 0.0, 42), (0.44, 0.54, 0.06, 64), (0.56, 0.46, 0.20, 80), (0.69, 0.04, 0.25, 58), (0.82, -0.42, 0.27, 18), (0.92, -0.58, 0.16, -8)]


def walk():
    """Each step falls like a stroke; the bell of the hammer drags behind him over the ground."""
    L = 1.5

    def at(t):
        a = TAU * t / L
        c = add(BASE, hips=(0.045 * math.sin(a), -0.03, 0.045 - 0.032 * math.cos(2 * a + 0.4)), hipr=(3, 3.5 * math.sin(a), -10 + 9 * math.cos(a)),
                spine=(2 + 1.0 * math.cos(2 * a), -3 * math.sin(a), 3 - 5 * math.cos(a)), chest=(3 + 1.6 * math.cos(2 * a - 0.4), -2.4 * math.sin(a), 5 - 7 * math.cos(a - 0.3)),
                look=(0, 0.5 + 1.2 * math.cos(2 * a - 0.8), 2.0 * math.sin(a)), ring=9 * math.sin(2 * a - 0.6))
        for k, ph in (("lf", t / L), ("rf", t / L + 0.5)):
            y, z, pit = gait(ph, WALK)
            c[k] = (0.05, y, z, pit, 11)
        sw = math.cos(a - 0.35)
        c["world"] = 0
        fist = V((-0.62, 0.10 + 0.06 * sw, 0.06 + 0.012 * math.cos(2 * a)))
        # the head stays on the ground while the fist rocks above it
        z = 0.300 - (PELVIS_Z * K + c["hips"][2] + fist.z)
        yaw = -166 + 3 * math.sin(a - 0.6)
        c["at"], c["blade"], c["edge"] = tuple(fist), (yaw, math.degrees(math.asin(clamp(z / (HEAD_S * K), -1, 1)))), 62 + 4 * math.sin(a)
        c["polr"] = (-0.8, 0.6, 0.1)
        c["lh"] = (0.60 - 0.04 * sw, -0.10 + 0.24 * sw, 0.04 - 0.03 * abs(sw))
        c["lfin"], c["lpalm"], c["lhand"] = (6, -52 + 14 * sw), (-88, -8), (0.1, 0.7)
        return c
    return F.clip("Walk", L, at, loop=True, wind=lambda t: (0, 2.4, 0.2))


def run_pose(u):
    a = TAU * u
    c = dict(BASE, hips=(0.03 * math.sin(a), -0.04, -0.13 + 0.060 * math.sin(2 * a - 1.0)), hipr=(13, -5 * math.sin(a), 12 * math.cos(a) - 10),
             spine=(6, 4 * math.sin(a), -8 * math.cos(a) - 6), chest=(4 + 2.4 * math.cos(2 * a), 2 * math.sin(a), -10 * math.cos(a - 0.2) - 12), look=(0, 4 - 1.8 * math.cos(2 * a - 0.5), 0),
             world=0, both=1, slide=0.14, gap=-0.40, at=(-0.46, -0.14 + 0.03 * math.cos(a - 0.3), 0.20 + 0.03 * math.cos(2 * a - 1.0)), blade=(-146 + 4 * math.sin(a - 0.4), 6 + 4 * math.cos(2 * a - 1.4)), edge=70,
             polr=(-0.8, 0.5, 0.1), poll=(0.7, 0.1, -0.7), ring=16 * math.sin(2 * a - 0.8))
    for k, ph in (("lf", u), ("rf", u + 0.5)):
        y, z, pit = gait(ph, RUN)
        c[k] = (0.03, y, z, pit, 6)
    return c


def charge():
    """An avalanche in armour: low, hammer drawn back, everything on him rings."""
    L = 0.70
    return F.clip("Charge", L, lambda t: run_pose(t / L), loop=True, wind=lambda t: (0.6 * math.sin(TAU * t / 0.35), 11.0, 1.6 + 1.4 * math.sin(TAU * t / 0.175)))


def retreat():
    """Back to his place: one heavy leap, the ground answers."""
    L = 1.4
    s = action("Retreat", L)
    k = s.key
    k(0.24, hips=(0, 0.04, -0.24), hipr=(12, 0, 6), spine=(9, 0, 0), chest=(8, 0, -2), look=(0, 0, 0), world=0, at=(-0.62, -0.20, 0.20), blade=(-60, -40), lh=(0.64, -0.24, 0.0))
    k(0.24, root=(0, 0, 0, 0), rest=True).key(0.38, root=(0, 0, 0.20, 0)).key(0.55, root=(0, 0, 0.30, 0)).key(0.72, root=(0, 0, 0.14, 0)).key(0.80, root=(0, 0, 0, 0), rest=True)
    k(0.46, hips=(0, 0, -0.02), hipr=(-8, 0, 4), spine=(-4, 0, 0), chest=(-4, 0, 0), look=(0, 10, 0), at=(-0.68, -0.26, 0.22), blade=(-74, -20), lh=(0.74, -0.14, 0.40), lfin=(60, 0), lpalm=(-20, -60), lhand=(0.6, 0.2))
    k(0.88, hips=(0, 0.02, -0.32), hipr=(15, 0, 9), spine=(11, 0, -3), chest=(9, 0, -4), look=(0, -2, 0), at=(-0.68, -0.26, 0.16), blade=(-40, -44), lh=(0.70, -0.26, 0.10), lfin=(30, -30), lpalm=(-60, -30), lhand=(0.2, 0.6))
    k(1.12, at=tuple(V(STAND) + V((0, 0, 0.05))), blade=(-16, -74), world=1)
    k(0.22, lf=(0.11, -0.14, 0, 8, 16), rf=(0.11, 0.14, 0, 6, 30)).key(0.36, lf=(0.09, -0.16, 0.0, 38, 12), rf=(0.09, 0.12, 0.0, 40, 22))
    k(0.55, lf=(0.10, -0.32, 0.12, 6, 10), rf=(0.10, 0.10, 0.10, 36, 18)).key(0.72, lf=(0.12, -0.22, 0.04, -12, 14), rf=(0.12, 0.16, 0.03, 16, 26)).key(0.80, lf=(0.13, -0.16, 0, 0, 18), rf=(0.13, 0.16, 0, 0, 32))
    s.home()
    return F.scored("Retreat", s, follow=False, wind=lambda t: (0, -8.0 * smooth((t - 0.2) / 0.1) * (1 - smooth((t - 0.65) / 0.2)), 1.0))


TWO = dict(both=1, world=0, slide=0.12, gap=-0.40)
HIGH = dict(polr=(-0.75, -0.35, 0.35), poll=(0.7, -0.7, 0.1))
FRONT = dict(polr=(-0.8, 0.1, -0.5), poll=(0.8, 0.1, -0.5))


def sweep(s, t0, reach=0.0, low=0.0):
    """Flat blow from his right to his left; slow to start, unstoppable once it moves."""
    k = s.key
    k(t0 - 0.26, hips=(-0.05, 0.10, -0.18), hipr=(3, 2, -40), spine=(4, 0, -13), chest=(4, 0, -16), look=(0, 2, 0), at=(-0.50, 0.00, 0.30), blade=(-150, 8), polr=(-0.8, 0.5, -0.1), poll=(0.4, -0.5, -0.75))
    k(t0 - 0.09, hips=(-0.01, 0.02, -0.21), hipr=(5, 0, -16), spine=(6, 0, -7), chest=(6, 0, -10), at=(-0.50, -0.38, 0.30), blade=(-94, 2))
    k(t0 - 0.09, gap=-0.40).key(t0 + 0.02, gap=-0.34).key(t0 + 0.10, gap=-0.24).key(t0 + 0.28, gap=-0.22)
    k(t0, hips=(0.03, -0.07 - reach, -0.22 - low), hipr=(7, 0, 10), spine=(7, 0, 5), chest=(8, 0, 4), at=(-0.16, -0.66, 0.27), blade=(-22, -2))
    k(t0 + 0.08, hips=(0.05, -0.10 - reach, -0.23 - low), hipr=(7, 0, 26), spine=(7, 0, 11), chest=(8, 0, 13), at=(0.22, -0.60, 0.27), blade=(50, -4))
    k(t0 + 0.19, hips=(0.05, -0.10 - reach, -0.22 - low), hipr=(6, 0, 33), spine=(6, 0, 14), chest=(7, 0, 18), look=(-4, 2, 0), at=(0.28, -0.54, 0.31), blade=(88, 4), polr=(-0.6, -0.2, -0.8), poll=(0.75, 0.45, -0.4))


def bell_blow():
    """I. Glockenschlag: a blow from the side, then the hammer comes down from above and the bell tolls."""
    L = 2.7
    s = action("BellBlow", L)
    k = s.key
    k(0.10, both=0, world=1, slide=0.0, edge=-150).key(0.36, **TWO)
    k(0.18, lh=(0.24, -0.46, 0.14), lfin=(-50, 0), lpalm=(-110, 0), lhand=(0.3, 0.3)).key(0.36, lh=(-0.10, -0.40, 0.22), lfin=(-60, 0), lpalm=(-150, 0), lhand=(0, 0.8)).key(1.95, lh=(-0.05, -0.44, 0.20), lfin=(-50, 0), lpalm=(-140, 0), lhand=(0, 0.8))
    sweep(s, 0.68, 0.04)
    # the swing carries the head up and over
    k(1.06, hips=(0.02, -0.02, -0.08), hipr=(0, 0, 14), spine=(-3, 0, 4), chest=(-4, 0, 2), look=(4, 2, 0), at=(0.06, -0.42, 0.72), blade=(60, 66), gap=-0.34, **HIGH)
    k(1.26, hips=(-0.01, 0.05, -0.04), hipr=(-8, 0, 0), spine=(-9, 0, 0), chest=(-9, 0, -4), look=(4, 2, 0), at=(-0.10, -0.12, 0.98), blade=(8, 118), gap=-0.36, **HIGH)
    k(1.34, hips=(-0.01, 0.05, -0.03), hipr=(-10, 0, 0), spine=(-10, 0, 0), chest=(-11, 0, -4), at=(-0.10, -0.08, 1.00), blade=(4, 128), **HIGH)
    k(1.45, hips=(0, -0.02, -0.12), hipr=(6, 0, 2), spine=(5, 0, 0), chest=(5, 0, -2), look=(0, 8, 0), at=(-0.09, -0.48, 0.86), blade=(2, 74))
    k(1.54, hips=(0.0, -0.10, -0.32), hipr=(19, 0, 4), spine=(12, 0, 0), chest=(11, 0, 0), look=(0, 6, 0), at=(-0.06, -0.72, 0.16), blade=(0, 6), **FRONT)
    k(1.59, hips=(0.0, -0.11, -0.38), hipr=(22, 0, 4), spine=(13, 0, 0), chest=(12, 0, 0), at=(-0.05, -0.70, -0.03), blade=(0, -13), **FRONT)
    k(1.68, hips=(0.0, -0.11, -0.36), hipr=(21, 0, 4), spine=(12, 0, 0), chest=(11, 0, 0), at=(-0.05, -0.70, 0.00), blade=(0, -10), **FRONT)  # it bounces once
    k(1.92, hips=(0.0, -0.10, -0.36), hipr=(19, 0, 4), spine=(11, 0, 0), chest=(9, 0, 0), look=(0, 0, 0), at=(-0.06, -0.70, -0.02), blade=(-2, -12), **FRONT)
    k(1.80, both=1, world=0, slide=0.12).key(2.12, both=0).key(2.30, slide=0.0).key(2.36, world=1)
    k(2.16, hips=(0, -0.04, -0.20), hipr=(10, 0, 8), spine=(8, 0, -1), chest=(6, 0, -3), at=(-0.46, -0.48, 0.12), blade=(-24, -46), lh=(0.52, -0.34, 0.06), lfin=(-10, -30), lpalm=(-90, 0), lhand=(0.1, 0.7))
    k(2.44, at=tuple(V(STAND) + V((0, 0, 0.03))), blade=(-15, -74))
    k(0.16, lf=(0.11, -0.16, 0.04, 10, 18)).key(0.34, lf=(0.20, -0.10, 0, 0, 24)).key(0.54, lf=(0.16, -0.32, 0.09, -6, 18)).key(0.67, lf=(0.13, -0.42, 0, 0, 14)).key(1.16, lf=(0.13, -0.42, 0, 0, 14)).key(1.36, lf=(0.12, -0.44, 0.12, -4, 12)).key(1.54, lf=(0.13, -0.56, 0, 0, 12)).key(2.06, lf=(0.13, -0.56, 0, 0, 12)).key(2.24, lf=(0.12, -0.34, 0.06, 8, 14)).home(2.42, "lf")
    k(0.22, rf=(0.16, 0.18, 0, 0, 36)).key(0.70, rf=(0.16, 0.18, 0, 16, 34)).key(1.30, rf=(0.14, 0.16, 0, 4, 32)).key(1.58, rf=(0.14, 0.20, 0, 26, 28)).key(2.06, rf=(0.14, 0.20, 0, 24, 28)).home(2.44, "rf")
    k(0.4, ring=0).key(0.72, ring=22).key(1.02, ring=-20).key(1.34, ring=18).key(1.62, ring=-34).key(1.90, ring=26).key(2.2, ring=-14).key(2.5, ring=6)
    s.home()
    return F.scored("BellBlow", s)


RIFT = V((0.20, -1.02, 0.0))    # where his fist breaks the ground


def molten_fist():
    """II. Schmelzfaust: he drives the glowing fist into the ground, molten bronze races to the enemy."""
    L = 2.9
    s = action("MoltenFist", L, lag={})
    k = s.key
    k(0.30, hips=(0.0, 0.03, -0.12), hipr=(7, 0, 4), spine=(7, 0, -4), chest=(7, 0, -6), look=(16, 12, 0), lh=(0.42, -0.42, 0.24), lfin=(-30, 40), lpalm=(-100, 60), lhand=(0.9, 0.1))
    k(0.46, lh=(0.42, -0.42, 0.28), lhand=(0.2, 0.95))
    k(0.30, polr=(-0.8, 0.5, -0.4)).key(0.80, polr=(-0.3, 0.95, -0.1)).key(1.90, polr=(-0.3, 0.95, -0.1)).key(2.40, polr=(-0.8, 0.5, -0.4))
    # up and back
    k(0.86, hips=(0.03, 0.10, -0.06), hipr=(-6, 5, 26), spine=(-6, 3, 9), chest=(-9, 4, 14), look=(-18, 6, 0), lh=(0.66, 0.16, 0.98), lfin=(20, 64), lpalm=(-60, 20), lhand=(0, 1), poll=(0.9, 0.3, 0.1))
    k(0.98, hips=(0.03, 0.11, -0.05), hipr=(-7, 5, 28), spine=(-7, 3, 10), chest=(-10, 4, 16), lh=(0.64, 0.18, 1.02))
    fist = lambda hz, dz=0.0: (RIFT.x, RIFT.y + 0.12, 0.09 + dz - PELVIS_Z * K - hz)
    k(1.10, hips=(0.03, -0.06, -0.26), hipr=(16, 6, 6), spine=(10, 4, 0), chest=(10, 4, -4), look=(-4, 4, 0), lh=(0.42, -0.62, 0.50), lfin=(-10, 10), lpalm=(-110, -20), poll=(0.9, 0.2, 0.1))
    k(1.18, hips=(0.02, -0.14, -0.50), hipr=(25, 9, -4), spine=(13, 5, -5), chest=(12, 5, -9), look=(0, -6, 0), lh=fist(-0.50), lfin=(-4, -62), lpalm=(-150, -30), poll=(0.8, 0.5, 0.2))
    k(1.26, hips=(0.02, -0.14, -0.53), hipr=(27, 9, -4), spine=(14, 5, -5), chest=(13, 5, -9), lh=fist(-0.53, -0.02))
    k(1.72, hips=(0.02, -0.13, -0.51), hipr=(25, 9, -3), spine=(13, 5, -5), chest=(11, 5, -8), look=(0, -10, 0), lh=fist(-0.51, -0.02), lfin=(-4, -62), lpalm=(-150, -30), lhand=(0, 1), poll=(0.8, 0.5, 0.2))
    # tears it out again
    k(1.98, hips=(0.02, -0.04, -0.30), hipr=(6, 3, 8), spine=(4, 0, 0), chest=(0, 0, 0), look=(0, -2, 0), lh=(0.52, -0.44, 0.24), lfin=(20, 20), lpalm=(-60, -40), lhand=(0.7, 0.3), poll=(0.9, 0.3, -0.1))
    k(2.24, hips=(0.0, 0.0, -0.10), hipr=(4, 0, 10), spine=(4, 0, -2), chest=(3, 0, -4), look=(0, 1, 0), lh=(0.60, -0.30, 0.14), lfin=(10, -20), lpalm=(-80, 0), lhand=(0.2, 0.7))
    k(0.70, lf=(0.11, -0.14, 0, 0, 16)).key(0.92, lf=(0.14, -0.24, 0.16, -6, 14)).key(1.12, lf=(0.16, -0.58, 0, 0, 12)).key(1.86, lf=(0.16, -0.58, 0, 0, 12)).key(2.06, lf=(0.13, -0.34, 0.07, 8, 14)).home(2.26, "lf")
    k(0.90, rf=(0.11, 0.14, 0, 0, 30)).key(1.20, rf=(0.10, 0.30, 0, 52, 16)).key(1.80, rf=(0.10, 0.30, 0, 52, 16)).key(2.10, rf=(0.11, 0.22, 0.03, 20, 24)).home(2.30, "rf")
    k(0.9, ring=0).key(1.24, ring=-26).key(1.52, ring=20).key(1.82, ring=-12).key(2.2, ring=5)
    s.home()
    return F.scored("MoltenFist", s, follow=False)


PULLS = (0.78, 1.52, 2.26)      # the fist reaches the lowest point a little after each of these
BEAT = 0.74


def storm_bells():
    """III. Sturmgeläut: he takes the chain and rings his own belfry, three times, louder each time."""
    L = 3.9
    s = action("StormBells", L, lag={})
    k = s.key
    up = dict(lh=(0.64, -0.06, 1.20), hips=(0.03, 0.0, -0.02), hipr=(0, -4, 5), spine=(-2, -5, 0), chest=(-4, -6, -4))
    k(0.26, hips=(0.0, 0.0, -0.06), lh=(0.74, -0.20, 0.50), lfin=(40, 40), lpalm=(-50, 20), lhand=(0.8, 0), look=(20, -14, 0), poll=(0.9, 0.4, -0.3))
    k(0.50, look=(16, -16, 0), lfin=(-60, 30), lpalm=(-160, 10), lhand=(0.4, 0.3), **up)
    k(0.62, lhand=(0, 0.95), pull=1, look=(10, -10, 0), **up).key(0.46, pull=0)
    for n, t in enumerate(PULLS):
        g = 0.75 + 0.18 * n
        k(t + 0.18, hips=(0.05 * g, -0.03, -0.06 - 0.22 * g), hipr=(4 + 6 * g, 6 * g, 8 - 8 * g), spine=(7 * g, 6 * g, -4 * g), chest=(9 * g, 7 * g, -8 * g), look=(-4, 2 + 2 * g, 0), lh=(0.56, -0.30, 0.42 - 0.14 * g), lfin=(-60, 34), lpalm=(-160, 10))
        if n < 2:
            k(t + 0.52, look=(8, -8, 0), lfin=(-60, 30), lpalm=(-160, 10), **up)
    k(2.86, hips=(0.03, 0.0, -0.12), hipr=(4, 1, 6), spine=(3, 0, 0), chest=(2, 0, -2), look=(0, -4, 0), lh=(0.66, -0.12, 0.62), lfin=(-60, 30), lpalm=(-160, 10), lhand=(0, 0.95), pull=1)
    k(3.00, pull=1).key(3.22, pull=0, lhand=(0.7, 0.1), lh=(0.72, -0.18, 0.44), lfin=(10, 10), lpalm=(-80, 0))
    k(0.60, lf=(0.11, -0.14, 0, 0, 16)).key(0.74, lf=(0.13, -0.18, 0.05, 6, 18)).key(0.90, lf=(0.16, -0.20, 0, 0, 20)).key(3.0, lf=(0.16, -0.20, 0, 0, 20)).key(3.2, lf=(0.13, -0.17, 0.04, 6, 18)).home(3.36, "lf")
    s.home(L, *[c for c in BASE if c not in ("pull", "ring")])

    def swing(c, t):
        u = t - 0.62
        amp = 0 if u < 0 else (26 + 17 * min(u / BEAT, 2.2)) * smooth(u / 0.3) * (1 if t < 2.7 else math.exp(-2.2 * (t - 2.7)) * smooth((L - t) / 0.4))
        c["ring"] = -amp * math.sin(TAU * u / BEAT)
        return c
    return F.scored("StormBells", s, follow=False, extra=swing, still=("Toll", "Rope"))


ENEMY = V((-0.4, -2.95, 0))  # a little to his right, so that the bell does not hide him from the viewer
DROP, BLOW, BREAK = 2.10, 3.02, 4.02


def shatter(at, span, seed):
    """The pieces of the great bell fly, tumble, land on their own edges and come to rest flat.
    Returns for every piece a list of (position, rotation), 120 per second."""
    rnd = random.Random(seed)
    dt, out = 1 / 120, []
    for i in range(PIECES):
        o = CENTRES[i] if CENTRES else V((1, 0, 1))
        hull = HULLS[i] if HULLS else [V((0, 0, 0))]
        a = math.atan2(o.y, o.x) if abs(o.x) + abs(o.y) > 0.25 else rnd.uniform(-2.6, -0.5)
        d = V((math.cos(a), min(math.sin(a), 0.05), 0))  # never back at him
        v = d.normalized() * rnd.uniform(2.0, 3.6) + V((0, -0.5, rnd.uniform(1.6, 3.4) + 1.1 * o.z))
        n = V((o.x, o.y, 0)) if i < PIECES - 1 and (abs(o.x) + abs(o.y)) > 0.05 else V((0, 0, 1))
        w = V((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-0.5, 0.5))).normalized() * rnd.uniform(4.0, 8.5)
        p, q, path = at + o, Quaternion(), []
        for _ in range(int(span / dt) + 2):
            path.append((p.copy(), q.copy()))
            v.z -= 9.8 * dt
            p = p + v * dt
            if w.length > 1e-4:
                q = Quaternion(w.normalized(), w.length * dt) @ q
            low = min((q @ h).z for h in hull) * 0.90
            if p.z + low < 0:
                p.z = -low
                hard = -v.z
                v = V((v.x * 0.72, v.y * 0.72, 0.24 * hard if hard > 0.9 else 0))
                w = w * (0.55 if hard > 0.9 else 0.90)
            if p.z + low < 0.03:  # on the ground it tips over onto its broad side
                up = q @ n
                flat = up.rotation_difference(V((0, 0, 1 if up.z > 0 else -1))) @ q
                q = q.slerp(flat, 0.07)
        out.append(path)
    return out


def last_toll():
    """IV. Das letzte Geläut: he calls the bell nobody listened to. It falls over the enemies, one
    blow makes it toll, the second one breaks it."""
    L = 6.6
    s = action("LastToll", L)
    k = s.key
    k(0.10, both=0, world=1, slide=0.0, edge=-150).key(0.42, world=0, slide=0.16)
    # the hammer goes up, and far above the clouds something answers
    k(0.42, hips=(0, 0.04, -0.26), hipr=(14, 0, 4), spine=(10, 0, 0), chest=(9, 0, -4), look=(0, 6, 0), at=(-0.60, -0.36, 0.14), blade=(-30, -20), edge=-90, lh=(0.56, -0.34, 0.02), lhand=(0, 1))
    k(0.86, hips=(0, 0.02, 0.0), hipr=(-5, 0, 6), spine=(-7, 0, 0), chest=(-10, 0, -4), look=(0, -24, 0), at=(-0.46, -0.14, 1.20), blade=(-40, 80), edge=0, lh=(0.72, -0.10, 0.30), lfin=(60, -10), lpalm=(-20, 40), lhand=(0.7, 0.1), polr=(-0.9, 0.0, -0.1))
    k(0.98, at=(-0.46, -0.13, 1.23), blade=(-40, 84), hips=(0, 0.02, 0.01))
    k(1.70, hips=(0, 0.03, 0.01), hipr=(-7, 0, 6), spine=(-7, 0, 0), chest=(-12, 0, -4), look=(0, -30, 0), at=(-0.46, -0.10, 1.24), blade=(-40, 87), edge=0, lh=(0.74, -0.12, 0.44), lfin=(60, 10), lpalm=(-20, 50), lhand=(0.8, 0), polr=(-0.9, 0.0, -0.1), poll=(0.8, 0.5, -0.4))
    k(2.12, poll=(0.8, 0.5, -0.4))
    # he pulls it down with the hammer
    k(1.94, at=(-0.46, -0.52, 0.86), blade=(-30, 30), look=(0, -6, 0), hips=(0, -0.02, -0.10), hipr=(6, 0, 4), spine=(5, 0, 0), chest=(6, 0, -4), both=0)
    k(DROP + 0.02, hips=(0, -0.02, -0.30), hipr=(14, 0, 0), spine=(9, 0, 0), chest=(9, 0, -6), look=(0, 0, 0), at=(-0.52, -0.50, 0.16), blade=(-40, -24), lh=(0.62, -0.30, 0.06), lfin=(0, -30), lpalm=(-80, 0), lhand=(0.1, 0.8))
    # forward
    k(2.28, both=0).key(2.50, both=1, gap=-0.40, slide=0.12)
    k(2.42, lh=(0.02, -0.42, 0.18), lfin=(-60, 0), lpalm=(-150, 0), lhand=(0, 0.8))
    k(2.26, root=(0, 0, 0, 0), rest=True).key(2.60, root=(0, -0.30, 0, 0)).key(2.96, root=(0, -0.62, 0, 0), rest=True).key(3.36, root=(0, -0.56, 0, 0), rest=True)
    sweep(s, BLOW, 0.02)
    s.keys["blade"] = [q for q in s.keys["blade"] if q[0] <= BLOW + 0.001]
    s.keys["at"] = [q for q in s.keys["at"] if q[0] <= BLOW + 0.001]
    for ch in ("hipr", "spine", "chest", "hips", "look", "polr", "poll", "gap"):
        s.keys[ch] = [q for q in s.keys[ch] if q[0] <= BLOW + 0.001]
    # the bell throws the hammer back
    k(BLOW + 0.05, at=(-0.18, -0.64, 0.29), blade=(-26, 0), hips=(0.03, -0.09, -0.22), hipr=(7, 0, 10), spine=(7, 0, 5), chest=(8, 0, 4))
    k(BLOW + 0.24, at=(-0.40, -0.42, 0.46), blade=(-78, 20), hips=(0.0, 0.02, -0.16), hipr=(0, 0, -6), spine=(0, 0, -4), chest=(-2, 0, -8), look=(4, -6, 0), gap=-0.38, polr=(-0.8, 0.3, -0.3), poll=(0.5, -0.4, -0.7))
    # gathers everything for the second one
    k(3.52, at=(-0.36, -0.10, 0.60), blade=(-120, 34), hips=(-0.01, 0.06, -0.32), hipr=(10, 0, -16), spine=(8, 0, -8), chest=(6, 0, -10), look=(6, -14, 0), polr=(-0.8, 0.4, -0.2), poll=(0.4, -0.5, -0.6))
    k(3.78, at=(-0.14, -0.06, 1.00), blade=(-14, 124), hips=(0, 0.04, 0.0), hipr=(-12, 0, -2), spine=(-10, 0, 0), chest=(-12, 0, -4), look=(2, -2, 0), gap=-0.36, **HIGH)
    k(3.88, at=(-0.12, -0.06, 1.02), blade=(-4, 132), hips=(0, 0.04, 0.0), hipr=(-14, 0, 0), spine=(-11, 0, 0), chest=(-13, 0, -3), **HIGH)
    k(3.97, at=(-0.10, -0.46, 0.94), blade=(-6, 84), hips=(0, -0.02, -0.04), hipr=(6, 0, 2), spine=(4, 0, 0), chest=(4, 0, 0), look=(0, 6, 0))
    k(BREAK + 0.01, at=(-0.10, -0.76, 0.62), blade=(-9, 34), hips=(0, -0.08, -0.08), hipr=(17, 0, 3), spine=(10, 0, 0), chest=(10, 0, 0), look=(0, 6, 0), **FRONT)
    k(4.12, at=(-0.10, -0.74, 0.14), blade=(-9, -6), hips=(0, -0.10, -0.20), hipr=(22, 0, 4), spine=(12, 0, 0), chest=(12, 0, 0), **FRONT)
    k(4.20, at=(-0.10, -0.68, 0.04), blade=(-9, -12), hips=(0, -0.10, -0.42), hipr=(23, 0, 4), spine=(13, 0, 0), chest=(12, 0, 0), look=(0, 2, 0), **FRONT)
    k(4.70, at=(-0.10, -0.68, 0.05), blade=(-10, -11), hips=(0, -0.09, -0.39), hipr=(20, 0, 4), spine=(11, 0, 0), chest=(9, 0, 0), look=(0, -4, 0), **FRONT)
    k(3.56, root=(0, -0.56, 0, 0), rest=True).key(3.72, root=(0, -0.58, 0.24, 0)).key(3.88, root=(0, -0.62, 0.40, 0)).key(BREAK, root=(0, -0.70, 0.30, 0)).key(4.16, root=(0, -0.72, 0, 0), rest=True).key(4.86, root=(0, -0.72, 0, 0), rest=True)
    k(4.60, both=1, slide=0.12, world=0).key(4.90, both=0).key(5.4, slide=0.0)
    k(4.98, hips=(0, -0.02, -0.20), hipr=(8, 0, 8), spine=(7, 0, -1), chest=(5, 0, -3), at=(-0.52, -0.40, 0.14), blade=(-34, -44), lh=(0.58, -0.32, 0.06), lfin=(0, -34), lpalm=(-86, 0), lhand=(0.1, 0.7), look=(0, 0, 0), **{"both": 0})
    # back to his place
    k(5.10, root=(0, -0.68, 0, 0)).key(5.40, root=(0, -0.34, 0.06, 0)).key(5.66, root=(0, 0, 0, 0), rest=True)
    k(5.40, at=(-0.62, -0.26, 0.14), blade=(-30, -48), hips=(0, 0.02, -0.10)).key(5.74, world=0, hips=(0, 0.02, -0.16)).key(6.06, world=1, at=tuple(V(STAND) + V((0, 0, 0.04))), blade=(-15, -74))
    # legs
    k(0.40, lf=(0.13, -0.16, 0, 0, 18), rf=(0.13, 0.16, 0, 0, 32)).key(2.20, lf=(0.13, -0.16, 0, 0, 18), rf=(0.13, 0.16, 0, 0, 32))
    k(2.40, lf=(0.12, -0.36, 0.12, -8, 14)).key(2.56, lf=(0.12, -0.38, 0, 0, 12)).key(2.96, lf=(0.13, -0.10, 0, 6, 14), rf=(0.14, 0.42, 0, 26, 28))
    k(2.56, rf=(0.13, 0.40, 0.0, 30, 26)).key(2.76, rf=(0.14, 0.24, 0.12, 20, 24)).key(2.98, rf=(0.16, 0.20, 0, 10, 32)).key(3.5, rf=(0.16, 0.14, 0, 0, 32))
    s.keys["rf"] = [q for q in s.keys["rf"] if q[0] != 2.96]
    k(2.72, lf=(0.13, -0.26, 0, 0, 14)).key(2.86, lf=(0.13, -0.40, 0.07, -4, 13)).key(3.00, lf=(0.13, -0.44, 0, 0, 12)).key(3.30, lf=(0.13, -0.46, 0, 0, 12)).key(3.42, lf=(0.13, -0.32, 0.05, 6, 14)).key(3.54, lf=(0.13, -0.22, 0, 6, 14))
    s.keys["lf"] = sorted(q for q in s.keys["lf"] if q[0] != 2.96)
    k(3.66, lf=(0.11, -0.16, 0, 44, 10), rf=(0.12, 0.16, 0, 46, 20)).key(3.88, lf=(0.10, 0.02, 0.16, 50, 8), rf=(0.11, 0.26, 0.14, 62, 14)).key(4.04, lf=(0.12, -0.34, 0.10, 0, 10), rf=(0.12, 0.26, 0.06, 40, 18)).key(4.16, lf=(0.14, -0.50, 0, 0, 12), rf=(0.14, 0.26, 0, 28, 24)).key(4.84, lf=(0.14, -0.50, 0, 0, 12), rf=(0.14, 0.26, 0, 26, 24))
    k(5.04, lf=(0.13, -0.26, 0.06, 6, 14), rf=(0.13, 0.20, 0, 6, 28)).key(5.18, lf=(0.12, -0.14, 0, 10, 14), rf=(0.12, 0.10, 0, 20, 28)).key(5.40, lf=(0.12, -0.30, 0.08, 10, 14), rf=(0.12, 0.06, 0.07, 16, 28)).key(5.66, lf=(0.12, -0.16, 0, 0, 16), rf=(0.12, 0.15, 0, 0, 30))
    # the great bell: it swells out of the light, hangs, falls, tolls, breaks
    E_ = ENEMY
    k(1.00, call=(E_.x, E_.y, 3.9, 0.0), rest=True).key(1.40, call=(E_.x, E_.y, 3.75, 1.05)).key(1.54, call=(E_.x, E_.y, 3.72, 0.98)).key(1.74, call=(E_.x, E_.y, 3.84, 1.0), rest=True).key(1.90, call=(E_.x, E_.y, 3.0, 1.0)).key(2.02, call=(E_.x, E_.y, 1.5, 1.0)).key(DROP, call=(E_.x, E_.y, 0, 1.0), rest=True).key(5.6, call=(E_.x, E_.y, 0, 1.0))
    k(1.00, tilt=(0, 0)).key(1.24, tilt=(7, 6)).key(1.50, tilt=(-6, -5)).key(1.74, tilt=(3, 3)).key(DROP, tilt=(0, 0), rest=True).key(2.20, tilt=(-3, 2)).key(2.32, tilt=(1, -1)).key(2.44, tilt=(0, 0), rest=True)
    k(BLOW, tilt=(0, 0), rest=True).key(BLOW + 0.07, tilt=(7, 6)).key(BLOW + 0.19, tilt=(-6, -5)).key(BLOW + 0.31, tilt=(5, 4)).key(BLOW + 0.43, tilt=(-3.5, -3)).key(BLOW + 0.55, tilt=(2.5, 2)).key(BLOW + 0.70, tilt=(-1.2, -1)).key(BLOW + 0.86, tilt=(0, 0), rest=True).key(L, tilt=(0, 0))
    k(BLOW, crack=0, rest=True).key(BLOW + 0.05, crack=0.75).key(BLOW + 0.4, crack=0.6).key(BREAK - 0.02, crack=1.0).key(L - 0.4, crack=1.0)
    s.keys["call"] = sorted(s.keys["call"])
    s.home(L, *[c for c in BASE if c not in ("ring", "call", "tilt", "crack")])
    fly = shatter(V((ENEMY.x, ENEMY.y, 0)), L - BREAK + 0.1, 41)

    def at(c, t):
        def each(i, pos, q, z):
            if t < BREAK:
                return pos, q, z
            pos, q = fly[i][min(int((t - BREAK) * 120), len(fly[i]) - 1)]
            gone = smooth((t - 5.25 - 0.05 * i) / 0.45)
            return pos - V((0, 0, 0.12 * gone)), q, z * 0.90 * (1 - gone)
        c["each"] = each
        c["fire"] = 0.97 * (1 - smooth((t - BREAK) / 0.10))
        if t < 1.0 or t > 5.95:
            c["call"] = (*c["call"][:3], 0)
        # his own bell rings along
        env = 30 * smooth((t - 0.8) / 0.3) * (1 - smooth((t - 1.7) / 0.5)) + 26 * smooth((t - BLOW) / 0.1) * math.exp(-1.6 * max(t - BLOW, 0)) + 40 * smooth((t - BREAK) / 0.1) * math.exp(-1.4 * max(t - BREAK, 0)) * smooth((L - t) / 0.5)
        c["ring"] = env * math.sin(TAU * t / 0.74)
        return c
    return F.scored("LastToll", s, extra=at, still=("Toll",), wind=lambda t: (0, -10 * smooth((t - BREAK) / 0.05) * (1 - smooth((t - BREAK - 0.1) / 0.35)) + 5 * smooth((t - DROP) / 0.05) * (1 - smooth((t - DROP - 0.1) / 0.3)), 0))


def hit():
    s = action("Hit", 0.95, lag={})
    k = s.key
    st = lambda *d: tuple(V(STAND) + V(d))
    k(0.07, hips=(0.03, 0.11, -0.09), hipr=(-8, 5, 22), spine=(-8, 4, 6), chest=(-10, 5, 8), look=(20, -10, 9), at=st(0.02, 0.08, 0.03), blade=(-10, -78), lh=(0.70, -0.14, 0.26), lfin=(40, 0), lpalm=(-40, 0), lhand=(0.8, 0.1))
    k(0.18, hips=(0.03, 0.15, -0.13), hipr=(-5, 5, 24), spine=(-5, 4, 8), chest=(-7, 5, 9), look=(15, -2, 7), at=st(0.02, 0.10, 0.02), blade=(-10, -79), lh=(0.70, -0.06, 0.20), lfin=(46, -10), lpalm=(-50, 0))
    k(0.46, hips=(0.0, 0.05, -0.12), hipr=(8, 0, 13), spine=(8, 0, -4), chest=(8, 0, -5), look=(2, 2, 0), at=st(0, 0.02, 0), blade=(-13, -76), lh=(0.62, -0.26, 0.06), lfin=(16, -40), lpalm=(-70, 0), lhand=(0.2, 0.7))
    k(0.03, rf=(0.11, 0.14, 0, 0, 30)).key(0.12, rf=(0.11, 0.26, 0.05, 10, 32)).key(0.20, rf=(0.12, 0.34, 0, 4, 34)).key(0.50, rf=(0.12, 0.34, 0, 8, 34)).key(0.62, rf=(0.11, 0.24, 0.05, 14, 32)).home(0.76, "rf")
    k(0.10, lf=(0.11, -0.14, 0, -9, 16)).key(0.26, lf=(0.11, -0.14, 0, 0, 16))
    k(0.10, ring=-26).key(0.36, ring=22).key(0.62, ring=-12)
    k(0.05, flame=1).key(0.12, flame=0.55).key(0.5, flame=1)
    s.home()
    return F.scored("Hit", s, follow=False)


def death():
    """The fire goes out piece by piece. The bell breaks from its beam and tolls one last time; he
    stays on his knees, leaning on his hammer: a monument."""
    L = 4.6
    s = action("Death", L, lag={})
    k = s.key
    st = lambda *d: tuple(V(STAND) + V(d))
    k(0.10, hips=(0.03, 0.12, -0.10), hipr=(-10, 4, 20), spine=(-10, 4, 6), chest=(-12, 5, 8), look=(18, -16, 9), at=st(0.02, 0.08, 0.03), blade=(-10, -78), lh=(0.72, -0.12, 0.30), lfin=(30, 10), lpalm=(-40, 0), lhand=(0.8, 0))
    # he reaches for the window in his chest
    k(0.58, hips=(0.0, 0.06, -0.16), hipr=(10, 0, 8), spine=(10, 0, -2), chest=(10, 0, -4), look=(2, 18, 4), lh=(0.16, -0.46, 0.36), lfin=(-80, 10), lpalm=(-180, 0), lhand=(0.5, 0.2), at=st(0, 0.02, 0), blade=(-13, -76), poll=(0.9, 0.0, -0.4))
    k(1.18, hips=(0.0, 0.05, -0.50), hipr=(8, 0, 6), spine=(12, 0, -2), chest=(12, 0, -4), look=(0, 22, 4), lh=(0.16, -0.46, 0.34), lfin=(-80, 10), lpalm=(-180, 0))
    k(1.30, hips=(0.0, 0.04, -0.47), hipr=(10, 0, 6), spine=(14, 0, -2), chest=(15, 0, -4), look=(0, 28, 4))
    k(1.95, hips=(0.0, 0.05, -0.485), hipr=(8, 0, 6), spine=(11, 0, -2), chest=(12, 0, -4), look=(0, 14, 2), at=st(0.02, 0.0, 0.0), blade=(-14, -75))
    # both hands on the hammer, for the last time
    k(2.35, lh=(-0.10, -0.52, 0.30), lfin=(-70, 0), lpalm=(-170, -30), lhand=(0.2, 0.6))
    k(1.70, world=1, at=st(0, 0, 0)).key(2.45, at=(-0.34, -0.50, 0.04), blade=(-8, -81), edge=-176)
    k(2.75, hips=(0.0, 0.02, -0.50), hipr=(12, 0, 2), spine=(13, 0, -2), chest=(14, 0, -2), look=(0, 22, 0), at=(-0.18, -0.56, 0.04), blade=(-4, -84), edge=-180, lh=(-0.02, -0.56, 0.47), lfin=(-74, -10), lpalm=(-150, -50), lhand=(0.1, 0.7))
    k(3.50, hips=(0.0, 0.02, -0.525), hipr=(14, 0, 1), spine=(14, 0, 0), chest=(16, 0, 0), look=(0, 40, 0), at=(-0.16, -0.56, 0.04), blade=(-3, -84), lh=(0.0, -0.54, 0.45))
    k(3.72, hips=(0.0, 0.02, -0.535), hipr=(15, 0, 1), spine=(15, 0, 0), chest=(17, 0, 0), look=(0, 50, 2), rest=True)
    k(L, hips=(0.0, 0.02, -0.535), hipr=(15, 0, 1), spine=(15, 0, 0), chest=(17, 0, 0), look=(0, 50, 2), at=(-0.16, -0.56, 0.04), blade=(-3, -84), lh=(0.0, -0.54, 0.45), rest=True)
    k(0.10, rf=(0.11, 0.14, 0, 0, 30)).key(0.26, rf=(0.11, 0.26, 0.05, 14, 28)).key(0.42, rf=(0.10, 0.30, 0, 14, 24)).key(0.86, rf=(0.08, 0.34, 0, 52, 14)).key(1.18, rf=(0.08, 0.40, 0.0, 84, 10)).key(L, rf=(0.08, 0.40, 0, 86, 10))
    k(0.30, polr=(-0.8, 0.5, -0.4)).key(0.80, polr=(-0.3, 0.95, -0.1)).key(L, polr=(-0.5, 0.85, 0.0))
    k(0.50, lf=(0.11, -0.14, 0, 0, 16)).key(0.84, lf=(0.09, 0.06, 0.02, 40, 14)).key(1.18, lf=(0.08, 0.36, 0, 84, 10)).key(L, lf=(0.08, 0.36, 0, 86, 10))
    k(0.06, flame=1).key(0.14, flame=0.4).key(0.4, flame=0.8).key(1.16, flame=0.7).key(1.30, flame=0.0)
    k(1.5, lamp=1).key(1.66, lamp=0.4).key(1.76, lamp=0.9).key(1.9, lamp=0)
    k(2.5, wglow=1).key(2.8, wglow=0.6).key(2.95, wglow=0.85).key(3.2, wglow=0)
    k(0.5, core=1).key(2.9, core=1.0).key(3.1, core=0.8).key(3.3, core=0.95).key(3.7, core=0)
    k(3.6, eyes=1).key(3.75, eyes=0.35).key(3.86, eyes=0.8).key(4.1, eyes=0)
    FALL = 1.86
    seen = {}
    LEN = 0.29
    RIM_ = [V((0.186 * math.cos(TAU * i / 12), 0.186 * math.sin(TAU * i / 12), 0.0)) for i in range(12)] + [V((x, y, 0.324)) for x in (-0.145, 0.145) for y in (-0.03, 0.03)]

    def at(c, t):
        amp = 40 * smooth(t / 0.1) * math.exp(-0.5 * t) + 34 * smooth((t - 1.1) / 0.1)
        c["ring"] = amp * math.sin(TAU * t / 0.78 + 0.5)
        if t < FALL:
            return c
        if not seen:
            q = F.perform(Pose(BONES), dict(k_=0, **{**c, "length": L}), t)
            G_, H = q.world("Toll")
            seen["p"], seen["q"] = H["Toll"] + G_["Toll"] @ V((0, 0, -LEN)), G_["Toll"].copy()
        # it drops past his shoulder, hits the ground beside him, rings, rolls over and lies still
        p0, q0 = seen["p"], seen["q"]
        land = V((0.98, -0.62, 0))
        u = t - FALL
        t1 = math.sqrt(2 * p0.z / 9.8) + 0.10
        w = clamp(u / t1, 0, 1)
        at_ = p0.lerp(V((land.x, land.y, 0)), w)
        at_.z = p0.z * (1 - w * w) + 0.34 * 4 * w * (1 - w) * 0.6
        qq = q0.slerp(euler(z=20) @ euler(y=14), smooth(w))
        if u > t1:
            v = u - t1
            hop = max(0.9 * v - 4.9 * v * v, 0)
            fall = smooth((v - 0.12) / 0.42)
            rock = 9 * math.exp(-3.4 * max(v - 0.54, 0)) * math.sin(9 * max(v - 0.54, 0)) if v > 0.54 else 0
            roll = 34 * smooth((v - 0.4) / 0.9)
            tip_ = 72.5 * fall + rock * 0.4
            qq = euler(z=20) @ euler(y=14 * (1 - fall)) @ turn((0, 1, 0), tip_)
            qq = turn((0, 0, 1), -roll) @ qq
            slide_ = smooth((v - 0.4) / 0.9)
            low = min((qq @ h_).z for h_ in RIM_)
            at_ = V((land.x + 0.10 * fall + 0.10 * slide_, land.y - 0.06 * slide_, hop - low))
        c["fallen"] = (at_, qq)
        return c
    return F.scored("Death", s, follow=False, extra=at, still=("Toll",), ground=True, loose=("Weapon", "Fallen", "Great", "Toll", "Clapper"))


def victory():
    """The hammer goes up, the belfry rings by itself."""
    L = 3.6
    s = action("Victory", L, lag={})
    k = s.key
    k(0.36, hips=(0, 0.03, -0.18), hipr=(12, 0, 12), spine=(8, 0, 0), chest=(8, 0, 0), look=(0, 12, 0), world=0, at=(-0.60, -0.38, 0.12), blade=(-40, -20), edge=-100, slide=0.10, lh=(0.56, -0.36, 0.02), lfin=(0, -30), lpalm=(-80, 0), lhand=(0, 1))
    k(0.86, hips=(0, 0.0, 0.0), hipr=(-4, 0, 10), spine=(-6, 0, 0), chest=(-11, 0, -4), look=(-6, -22, 0), at=(-0.52, -0.18, 1.18), blade=(-60, 76), edge=-10, lh=(0.74, -0.20, 0.52), lfin=(30, 70), lpalm=(-60, 20), lhand=(0, 1), polr=(-0.9, 0.0, -0.1), poll=(0.9, 0.3, -0.5))
    k(0.98, at=(-0.52, -0.18, 1.22), blade=(-60, 80))
    k(2.16, hips=(0, 0.0, 0.0), hipr=(-5, 0, 10), spine=(-6, 0, 0), chest=(-12, 0, -4), look=(6, -26, 0), at=(-0.52, -0.16, 1.22), blade=(-60, 83), edge=-10, slide=0.10, lh=(0.74, -0.20, 0.62), lfin=(30, 74), lpalm=(-60, 20), lhand=(0, 1), polr=(-0.9, 0.0, -0.1), poll=(0.9, 0.3, -0.5))
    k(2.66, world=0, at=(-0.66, -0.44, 0.36), blade=(-40, -30), edge=-110, hips=(0, 0, -0.08), look=(0, 0, 0), chest=(0, 0, -4), slide=0.02, lh=(0.66, -0.28, 0.16), lfin=(10, 0), lpalm=(-80, 0))
    k(2.96, world=1, at=tuple(V(STAND) + V((0, 0, 0.05))), blade=(-15, -74), edge=-148, slide=0)
    k(3.06, at=STAND, hips=(0, 0, -0.12), look=(0, 5, 0), blade=(-14, -75))
    s.home(L, *[c for c in BASE if c != "ring"])

    def swing(c, t):
        c["ring"] = 48 * smooth((t - 0.6) / 0.5) * math.exp(-0.9 * max(t - 2.0, 0)) * smooth((L - t) / 0.5) * math.sin(TAU * (t - 0.6) / 0.74)
        return c
    return F.scored("Victory", s, follow=False, extra=swing, still=("Toll",))


def springs():
    """Cloth, plates, chains and nine bells."""
    out = []
    th = lambda sd, a, b: (f"{sd}UpLeg", a, b)
    for sd, s in SIDES:
        out.append(Spring([f"{sd}Tasset1"], stiff=0.42, damp=0.52, gravity=0.0, avoid=[th(sd, 0.180, 0.185)], side=(0.3 * s, -1, 0.4), floor=0.015))
        out.append(Spring([f"{sd}Tasset2"], stiff=0.42, damp=0.52, gravity=0.0, avoid=[th(sd, 0.180, 0.185)], side=(s, -0.2, 0.4), floor=0.015))
        out.append(Spring([f"{sd}SkirtBack{i}" for i in (1, 2, 3)], stiff=0.13, damp=0.70, gravity=0.55, soften=0.88, floor=0.12, lay=True, bend=40, sail=0.35, avoid=[th(sd, 0.185, 0.165), (f"{sd}Leg", 0.16, 0.15)], side=(0, 1, 0.45)))
    out.append(Spring([f"Tabard{i}" for i in (1, 2, 3, 4)], stiff=0.13, damp=0.66, gravity=0.70, soften=0.92, floor=0.10, lay=True, bend=42, sail=0.10, avoid=[th("Left", 0.21, 0.215), th("Right", 0.21, 0.215), ("LeftLeg", 0.20, 0.17), ("RightLeg", 0.20, 0.17)], side=(0, -1, 0.45)))
    for c, sd in (("L", "Left"), ("R", "Right")):
        legs = [(f"{sd}UpLeg", 0.26, 0.24), (f"{sd}Leg", 0.23, 0.20)]
        out.append(Spring([f"Banner{c}{i}" for i in (1, 2, 3, 4)], stiff=0.06, damp=0.70, gravity=0.85, soften=0.92, floor=0.14, lay=True, bend=26, sail=1.0, behind=("Chest", 0.36), avoid=legs, side=(0, 1, 0.35)))
    out.append(Spring(["Toll", "Clapper"], stiff=0.05, damp=0.945, gravity=0.6, bend=26))
    for i in (1, 2):
        out.append(Spring([f"SmallBell{i}"], stiff=0.04, damp=0.945, gravity=0.8))
    out.append(Spring(["Rope1", "Rope2"], stiff=0.03, damp=0.84, gravity=1.15, bend=38, avoid=[("LeftArm", 0.20, 0.15), ("LeftForeArm", 0.16, 0.12)], side=(0.3, 1, 0), floor=0.02))
    for i in range(5):
        out.append(Spring([f"Chime{i+1}"], stiff=0.07, damp=0.90, gravity=0.6, avoid=[("Chest", 0.315, 0.20)], side=(0, -1, 0)))
    for i, (x, *_) in enumerate(HIPBELLS):
        sd, s = ("Left", 1) if x > 0 else ("Right", -1)
        out.append(Spring([f"HipBell{i+1}"], stiff=0.05, damp=0.92, gravity=0.7, avoid=[th(sd, 0.21, 0.21)], side=(s, -0.3, 0.2)))
    return out


def build():
    r = rig()
    ms = meshes(r)
    for m in ms:
        m.scale(K)
    r.scaled(K)
    todo = (idle, walk, charge, retreat, bell_blow, molten_fist, storm_bells, last_toll, hit, victory, death)
    if "CLIPS" in os.environ:
        names = os.environ["CLIPS"].lower().split(",")
        todo = [f for f in todo if f.__name__.replace("_", "") in names]
    clips = [apose(), *[f() for f in todo]]
    if "CHECK" in os.environ:
        F.strain(clips, skip=("Weapon", "Great", "Fallen", "Toll", "Clapper", "Rope"))
    hidden = ("Fallen", "GreatGlow", *[f"Great{i+1}" for i in range(PIECES)])
    return dict(meshes=ms, rig=r, clips=clips, springs=springs(), options=dict(gradient=0.06, whole_facets=True, ao_inset=0.22, ao_floor={"cloth": 0.5}, apart=("Weapon", *hidden)),
                sheet=[("rest", 0, 0), ("rest", 90, 0), ("rest", 180, 0), ("rest", 32, 8)])
