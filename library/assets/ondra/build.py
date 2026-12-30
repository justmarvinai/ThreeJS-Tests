"""Ondra, die ertrunkene Admiralin: epic champion, designed here (no reference picture).

When the moon broke, the tide took her whole fleet. Only she came back, with the anchor in her
hand. Her face is the figurehead of her ship, her hat its bow, its broken wheel stands behind her
like a halo, and behind a porthole in her chest the sea still rises and falls.

Unit while modelling: centimetres, `K` turns them into metres. X = her left, -Y = front, Z = up.
Weapon space W(s, e, f): s along the shank towards the crown with 0 in the right fist, e towards
one fluke (the other one lies opposite), f along the wooden stock.
"""
import math
import os
import random

from kit import *
from kit.armor import *
from kit.parts import *
from kit.fighter import *

K = 0.01

# petrol cloth, coral, old brass, drowned wood, bone, kelp, wet iron, the light of the deep
C, CL, CD, CX = "#24576b", "#367488", "#183f50", "#0e2632"
R_, RL, RD = "#c94f3a", "#e27356", "#8f3527"
B, BL, BD = "#a07838", "#bd9450", "#664a22"
VERDI, VERDIL = "#5c917e", "#7fb09a"
G, GL, GD = "#cf9a3c", "#e3b75c", "#8c6224"
WOOD, WOODL, WOODD = "#694835", "#865f45", "#432c20"
FACE, FACEL, FACED, FACEX = "#cfc2a8", "#e2d7c0", "#a99b80", "#7f7159"
SHELL, SHELLL, SHELLD = "#cfc6b2", "#e4ddcb", "#a1967f"
KELP, KELPL, KELPD = "#45643c", "#648549", "#2b4430"
I, IL, ID, IX, RIM = "#46555c", "#61747c", "#313d43", "#1a2125", "#93a3a8"
RUST = "#66493d"
LINEN, LINENL, LINEND = "#a9a38f", "#bdb7a4", "#837d6b"
BOOT, BOOTL, BOOTD = "#3b2f2a", "#4f4038", "#261e1b"
SUIT, SUITL, VOID = "#22282e", "#303840", "#060a0d"
AQUA, HOT, DEEP = "#3fe3da", "#8df7ee", "#1698a3"
PALE, WARM = "#dfeef0", "#fbe9c4"

S = Maker(iron=(I, IL, ID, RIM), strap=("#4a382e", "#2b201b"), wood=(WOOD, WOODL, WOODD), pale=PALE, warm=WARM, wall=CX, gold=(B, BL, BD))
SIDES = (("Left", 1), ("Right", -1))

# ------------------------------------------------------------------ skeleton
SH = P(21.5, 1.5, 165)
ARM = Arm(SH, 50, 31.5, 60.5, 0.242)
AP, HP, W = ARM.at, ARM.hand, ARM.weapon
EA, EH = ARM.along, ARM.out
GRIP_R = V((-ARM.grip.x, ARM.grip.y, ARM.grip.z))
PELVIS_Z = 107.0
CROWN, RING_S, STOCK_S = 100.0, -60.0, -45.0      # anchor: crown, eye of the ring, wooden stock
ARC_C, ARC_R = 53.0, 47.0                          # centre and radius of its arms
PORT = P(0, -15.0, 147.5)                          # porthole
HUB = P(0, 31.0, 185.0)                            # the wheel behind her
WHEEL_R = 42.0
HEAD_O = P(0, -2, 190)
LINKS, LINK_L = 10, 33.0                           # pieces of the anchor chain and their length
SKIRT_A = {"Front": 34, "Side": 88, "Back": 152}
SKIRT_T = (0.0, 0.33, 0.66, 1.0)
HAIR = {"A": (-8.8, 12.0), "B": (-3.0, 14.5), "C": (3.2, 14.5), "D": (9.0, 12.0)}
LOCK = [(10.8, -5.0, 196), (10.9, -12.0, 181), (11.8, -15.8, 165), (12.4, -18.6, 148)]


def skirt_hem(a):
    """How far down the coat reaches at an angle (0 = front, 180 = back)."""
    return 66 - 14 * smooth((a - 20) / 60) - 32 * smooth((a - 70) / 85)


def skirt_pt(a, v, fold=0.0):
    z = 115 - (115 - skirt_hem(a)) * v
    d = (115 - z) / 95
    rx, fr, bk = 16.8 + 17.5 * d ** 0.8, 13.6 + 10.0 * d ** 0.8, 14.0 + 17.0 * d ** 0.9
    t = rad(a)
    k = 1 + fold * (0.02 + 0.075 * v)
    return P(rx * math.sin(t) * k, 0.5 - (fr if math.cos(t) > 0 else bk) * math.cos(t) * k, z)


def rig():
    r = humanoid(dict(
        hips=P(0, 0.5, PELVIS_Z), spine=P(0, 1, 121), chest=P(0, 1.5, 136), neck=P(0, 1.5, 168), head=P(0, 0, 178), top=P(0, -1, 206),
        shoulder=P(7, 2, 166), arm=SH, elbow=AP(31.5, 0, 0), wrist=AP(60.5, 0, 0), fingers=HP(65, 0, 0),
        leg=P(10.8, 0, 103), knee=P(13.2, -0.5, 57), ankle=P(14.6, 1.5, 11.5), toe=P(17.0, -12, 3), toeEnd=P(18.6, -26, 3),
    ))
    ARM.bones(r)
    r.heel_y = 9.5
    for sd, s in SIDES:
        m = lambda p: V((p.x * s, p.y, p.z))
        r.add(f"{sd}Pauldron", m(P(16, 1.5, 171)), m(P(36, 1.5, 165)), f"{sd}Shoulder")
        r.add(f"{sd}Knee", m(P(13.2, -2, 57)), m(P(13.2, -14, 57)), f"{sd}UpLeg")
        for n, a in SKIRT_A.items():
            r.chain(f"{sd}Skirt{n}", [m(skirt_pt(a, v)) for v in SKIRT_T], "Hips")
        r.chain(f"{sd}Lock", [m(P(*q)) for q in LOCK], "Head")
    for n, (x, y) in HAIR.items():
        r.chain(f"Hair{n}", [P(x, y, 196), P(x * 1.1, y + 3.0, 180), P(x * 1.25, y + 3.8, 163), P(x * 1.4, y + 4.2, 145), P(x * 1.5, y + 4.4, 127)], "Head")
    r.chain("Sash", [P(-12.5, -12.6, 114), P(-15.5, -17.0, 98), P(-17.5, -19.4, 81), P(-18.5, -20.4, 63)], "Hips")
    # what swims in her chest, and the brass that holds it back
    r.add("Hatch", PORT + V((10.6, -4.2, 0)), PORT + V((-8, -4.2, 0)), "Chest")
    r.add("SeaBack", PORT + V((0, 1.6, 0)), PORT + V((0, 1.6, 6)), "Chest")
    r.add("SeaFront", PORT + V((0, -0.6, 0)), PORT + V((0, -0.6, 6)), "Chest")
    r.add("Fish", PORT + V((0, 0.6, -2)), PORT + V((3, 0.6, -2)), "Chest")
    r.add("Core", PORT + V((0, -1, -1)), PORT + V((0, -7, -1)), "Chest")
    r.add("Eyes", HEAD_O + V((0, -11, 4.6)), HEAD_O + V((0, -17, 4.6)), "Head")
    # the wheel
    r.add("Wheel", HUB, HUB + V((0, 0, 20)), "Chest")
    a = rad(NET_A)
    n0 = HUB + V((math.sin(a) * (WHEEL_R + 10), 0, math.cos(a) * (WHEEL_R + 10)))
    r.chain("Net", [n0, n0 + V((0, 1, -17)), n0 + V((0, 1.5, -34))], "Wheel")
    # anchor
    r.add("Weapon", GRIP_R, GRIP_R + V((0, -10, 0)), "RightHand")
    tip = lambda s, e, f=0: (W(s, e, f), W(s, e, f) + V((0, -4, 0)))
    r.add("WeaponTip", *tip(64, 46), "Weapon")
    r.add("WeaponBase", *tip(CROWN + 4, 0), "Weapon")
    r.add("WeaponRing", *tip(RING_S - 5, 0), "Weapon")
    for i in range(LINKS):
        r.add(f"Link{i+1}", P(0, 0, 4 + i), P(0, 0, 5 + i), "Root")
    return r


NET_A = 118  # angle of the handle that carries the net, clockwise from the top seen from the front


# ------------------------------------------------------------------ what grows on her
def barnacle(p, n, r, seed=0):
    """Small chalk cone with a dark mouth."""
    n = V(n).normalized()
    s = n.orthogonal().normalized()
    t = n.cross(s)
    rnd = random.Random(seed)
    a0 = rnd.uniform(0, TAU)
    rg = lambda rr, h, j=0.0: [V(p) + n * (h + rnd.uniform(-j, j) * r) + (s * math.cos(a0 + TAU * i / 5) + t * math.sin(a0 + TAU * i / 5)) * rr for i in range(5)]
    c = rnd.choice((SHELL, SHELLL, SHELLD))
    m = loft([rg(r, -0.3 * r), rg(r * 0.62, r * 0.85, 0.12), rg(r * 0.34, r * 0.62)], c, "bone", cap=(False, True), cols=[c, SHELLL], jit=0.10)
    m.col[-1] = VOID
    return m


def cluster(tree, o, d, spots, lift=0.0, seed=0):
    """Barnacles where rays from o + (x, y) hit the surface. spots: (x, y, radius)."""
    d = V(d).normalized()
    u = V((0, 0, 1))
    u = (u - d * u.dot(d))
    u = (u if u.length > 1e-3 else V((0, 1, 0))).normalized()
    r = d.cross(u)
    out = []
    for i, (x, y, rr) in enumerate(spots):
        hit, n, *_ = tree.ray_cast(V(o) + r * x + u * y, d)
        if hit is None:
            hit, n, *_ = tree.find_nearest(V(o) + r * x + u * y)
        if n.dot(d) > 0:
            n = -n
        out.append(barnacle(hit + n * lift, n, rr, seed + i))
    return merge(out)


def coral(o, d, length, r, depth, seed=0, spread=34, up=(0, 0, 1), flat=None):
    """Branching coral: thick, blunt branches that fork two or three times, pale at the tips.
    flat: a direction in which it hardly spreads (a fan)."""
    rnd = random.Random(seed)
    out = []

    def grow(p, d, l, r0, k):
        side = Quaternion(d, rnd.uniform(0, TAU)) @ d.orthogonal().normalized()
        q1 = p + d * l * 0.5 + side * l * 0.09
        e = p + d * l + V(up) * l * 0.06
        r1 = r0 * 0.80
        last = k == 0
        n = 5
        m = tube([p - d * r0 * 0.4, q1, e] + ([e + d * r1 * 0.95] if last else []), [r0, r0 * 0.86, r1 * (1.14 if last else 1.0)] + ([r1 * 0.5] if last else []), n, R_, "stone", jit=0.16)
        for i in range(len(m.f)):
            band = i // n
            c = (RD, R_, RL)[min(depth - k, 2)] if band == 0 else (R_, RL, "#ee8a6d")[min(depth - k, 2)]
            m.col[i] = "#f9c2a8" if last and band >= 2 else c
        out.append(m)
        if last:
            return
        m = 3 if rnd.random() < 0.4 else 2
        a0 = rnd.uniform(0, TAU)
        for i in range(m):
            t = Quaternion(d, a0 + TAU * i / m + rnd.uniform(-0.4, 0.4)) @ d.orthogonal().normalized()
            if flat:
                f = V(flat).normalized()
                t = t - f * t.dot(f) * 0.75
                t = t.normalized() if t.length > 1e-3 else d.orthogonal().normalized()
            a = rad(spread * rnd.uniform(0.75, 1.25))
            nd = (d * math.cos(a) + t * math.sin(a) + V(up) * 0.12).normalized()
            grow(e - d * r1 * 0.2, nd, l * rnd.uniform(0.70, 0.95), r1 * 0.88, k - 1)
    grow(V(o), V(d).normalized(), length, r, depth)
    return merge(out)


def aged(m, seed=0, share=0.16, cols=None):
    """Verdigris on brass: some facets have turned."""
    rnd = random.Random(seed)
    for i in range(len(m.f)):
        if m.mat[i] == "gold" and rnd.random() < share:
            m.col[i] = rnd.choice(cols or (VERDI, VERDIL, mix(VERDI, B, 0.5)))
    return m


def scallop(R, n=8, deep=0.30, cols=(SHELL, SHELLD, SHELLL)):
    """Half shell: hinge at the origin, fan along +Z, bulging to -Y."""
    rows = []
    for k, t in enumerate((0.10, 0.50, 0.90, 1.0)):
        row = []
        for i in range(2 * n + 1):
            a = rad(-78 + 156 * i / (2 * n))
            rib = 1.0 if i % 2 else 0.86
            rr = R * t * (1 + (0.035 if i % 2 else -0.02) * (k > 1))
            row.append(P(rr * math.sin(a), -R * deep * math.sin(math.pi * min(t * 0.86 + 0.06, 1)) * rib, rr * math.cos(a) * 0.96))
        rows.append(row)
    m = grid(rows, lambda i, j: (cols[2] if i == 2 else cols[0]) if (j // 1) % 2 == (0 if j < n else 1) else cols[1], "bone", 0.05).facing(P(0, R, R * 0.4))
    return S.finish(m, R * 0.05, R * 0.012, 0.5, 14, SHELLD, SHELLD, "#ffffff", golden=False)


FOLD = (0.34, 0.06, 0.46, 0.18, 0.0, 0.38, 0.12)


def fold(j, v=0.0, cols=(C, CL, CD, CX), wet=0.42):
    """Tone of cloth: one fold (two columns) keeps its tone from top to hem, the side towards the
    valley is darker, and the lower end (v = 1) is dark with water."""
    c = mix(cols[0], cols[1], FOLD[(j // 2) % len(FOLD)])
    if j % 2:
        c = mix(c, cols[2], 0.42)
    return mix(c, cols[3], wet * v ** 1.5)


def sleeve(rings, cols, wet=0.2, seed=0, rough=0.2, light=0.16, to="#c3e4ec", creases=()):
    """Garment from rings with folds along it. creases: bands that lie in shadow."""
    n = len(rings[0])
    m = loft(rings, cols[0], "cloth", jit=0.008)
    for i in range(n * (len(rings) - 1)):
        c = fold(i % n, (i // n) / (len(rings) - 1), cols, wet)
        m.col[i] = mix(c, cols[3], 0.22) if i // n in creases else c
    m.noise(rough, seed)
    return m.outward().bevel(0.3, 1, angle=20, edge_light=light, edge_to=to, convex=True, recalc=False)


def links(path, size=3.4, thick=0.8, cols=(IL, I), wire=4):
    """Chain links along a polyline, each turned a quarter against the one before."""
    pts_ = [V(p) for p in path]
    out, step, i, left = [], size * 1.45, 0, size * 0.72
    up = None
    for a, b in zip(pts_, pts_[1:]):
        l, ax = (b - a).length, (b - a).normalized()
        up = ax.orthogonal().normalized() if up is None else (up - ax * up.dot(ax)).normalized()
        while left <= l:
            c = a + ax * left
            s = (up if i % 2 else ax.cross(up)).normalized()
            o = ax.cross(s)
            rings = []
            for q in (c + ax * size, c + s * size * 0.58, c - ax * size, c - s * size * 0.58):
                v = (q - c).normalized()
                rings.append([q + v * thick, q + o * thick, q - v * thick, q - o * thick] if wire == 4 else [q + v * thick * 1.1, q + o * thick * 0.95 - v * thick * 0.6, q - o * thick * 0.95 - v * thick * 0.6])
            out.append(loft(rings, cols[i % len(cols)], "metal", closed=True, jit=0.08))
            left += step
            i += 1
        left -= l
    return merge(out)


# ------------------------------------------------------------------ head
def head(r):
    out = []
    c = {"Ft", "Br", "Nb", "Nt", "Nu", "M0", "Mm", "ML", "Lb", "Ch"}
    p = pts(Ft=(0, -13.2, 206), Br=(0, -14.8, 198.2), Nb=(0, -14.9, 195.4), Nt=(0, -18.6, 188.8), Nu=(0, -16.0, 187.0), M0=(0, -16.6, 185.2), Mm=(0, -15.7, 183.6), ML=(0, -16.3, 181.6), Lb=(0, -15.1, 180.2), Ch=(0, -15.8, 176.4),
            Fs=(6.6, -11.8, 206), Fo=(10.4, -5.5, 206), B1=(2.4, -15.3, 198.0), B2=(7.4, -13.4, 201.0), B3=(10.9, -7.0, 198.6),
            E1=(2.5, -13.2, 194.9), E2=(6.0, -12.7, 197.2), E3=(9.4, -8.9, 196.2), E4=(6.2, -12.5, 193.8),
            Nw=(2.3, -15.0, 188.2), Cu=(3.2, -14.6, 192.4), C1=(5.9, -14.4, 190.0), C2=(10.4, -8.4, 191.8), C3=(11.0, -2.5, 194),
            M1=(1.6, -16.3, 185.9), M2=(4.5, -13.7, 183.9), M3=(1.9, -15.7, 181.5), Cj=(3.7, -14.4, 176.8), J1=(7.8, -9.4, 180.6), J2=(10.2, -2.5, 186.0), Ck=(6.6, -11.8, 185.6))
    LIP, LIPD, ROSE = "#93402f", "#672a22", "#b9a588"
    f = [("Ft Fs B2 B1 Br", FACEL), ("Fs Fo B3 B2", FACE), ("Br B1 E1 Nb", FACED), ("B1 B2 E2 E1", FACEX), ("B2 B3 E3 E2", FACEX),
         ("Nb E1 Cu Nt", FACE), ("E1 E4 Cu", FACED), ("Cu E4 C1", FACEL), ("Cu C1 Nw Nt", FACED), ("E4 E3 C2 C1", FACEL), ("E3 B3 C3 C2", FACE), ("Nt Nw Nu", FACEX),
         ("Nw C1 Ck M2 M1", ROSE), ("Nu Nw M1 M0", FACED), ("C1 C2 Ck", ROSE), ("C2 C3 J2", FACED), ("C2 J2 J1 Ck", FACED), ("M0 M1 M2 Mm", LIP), ("Mm M2 M3 ML", LIPD),
         ("ML M3 Lb", FACED), ("M3 M2 Ck J1 Cj", FACE), ("Lb M3 Cj Ch", FACEL)]
    face = facets(mirrored_points(p, c), mirrored_faces(f, c), "wood", 0.025).facing(P(0, 6, 192))
    surf = face.copy().bvh()
    out.append(S.finish(face, 0.9, 0.15, 0.5, 11, wall=FACEX, inner=VOID, to="#fff8ea", golden=False))
    front, o = V((0, 1, 0)), P(0, -60, 190)
    # eyes: almond slits full of the light of the deep, each cut by a carved lid
    for s in (1, -1):
        q = pts(a=(2.2, -12.6, 194.7), b=(6.0, -11.9, 197.2), c=(9.8, -8.2, 196.6), d=(6.2, -11.7, 194.0), m=(6.0, -12.1, 195.6))
        out.append(facets({k: V((v.x * s, v.y, v.z)) for k, v in q.items()}, [("a b m", AQUA), ("b c m", HOT), ("c d m", AQUA), ("d a m", HOT)], "glow", 0).facing(P(0, 6, 195)).bind("Eyes"))
        # painted brows, like on every figurehead
        out.append(stroke(surf, [(-s * 2.6, 9.0), (-s * 6.6, 11.8), (-s * 10.4, 9.4)], 1.5, o, front, lift=0.16, col="#3a4a4c", mat="wood", step=1.6, thick=0.3))
    # the wood has split: from under the hat over the right eye to the jaw
    for line, w_, l in ((((4.6, 15.2), (5.5, 13.2), (4.7, 10.6), (5.7, 7.4)), 0.7, 0.45), (((6.8, 2.6), (7.6, -0.2), (6.0, -2.8), (7.0, -6.0), (5.4, -9.0)), 0.75, 0.2), (((6.0, -2.8), (3.6, -4.2)), 0.42, 0.2)):
        out.append(stroke(surf, line, w_ * 1.9, o, front, lift=l - 0.1, col="#4a3c30", mat="wood", step=1.2, thick=0.3))
        out.append(stroke(surf, line, w_, o, front, lift=l, col=AQUA, step=1.2, thick=0.3).bind("Eyes"))
    # the jaw is a piece of its own, like a puppet's
    for x in (-1, 1):
        out.append(stroke(surf, [(x * 4.7, -7.2), (x * 4.1, -9.8), (x * 3.3, -12.4)], 0.62, o, front, lift=0.32, col="#3c3026", mat="wood", step=1.8, thick=0.2, taper=False))
        out.append(stroke(surf, [(x * 2.4, 3.6), (x * 6.0, 2.9), (x * 9.4, 5.6)], 0.8, o, front, lift=0.12, col="#4f4334", mat="wood", step=1.6, thick=0.2))
    # grain in the paint, chips on chin and brow
    for line in (((-3.0, 14.5), (-2.6, 10.5)), ((-6.4, 14.4), (-6.0, 12.6)), ((-7.6, -3.2), (-6.8, -7.4)), ((1.8, 14), (2.0, 11))):
        out.append(stroke(surf, line, 0.34, o, front, lift=0.12, col=FACEX, mat="wood", step=2, thick=0.2))
    # barnacles crawl over her left temple and jaw
    out.append(cluster(surf, o, front, [(-9.4, 1.6, 1.5), (-8.3, -0.6, 1.05), (-9.6, -2.2, 0.95), (-8.0, 12.8, 1.2), (-9.4, 11.0, 0.9), (-6.6, -9.6, 0.95), (-5.2, -11.4, 0.7)], seed=5))
    # darkness behind, neck
    out.append(loft([oval(177, 6.5, 7.5, 8, 8, y=-2), oval(186, 9.4, 9.6, 11, 8, y=-2), oval(198, 10.4, 9.2, 12, 8, y=-2), oval(208, 10.4, 10.4, 12, 8, y=-2)], VOID, "cloth", jit=0))
    for m in out:
        if not any(m.w):
            m.bind("Head")
    nk = S.soft([oval(163, 9.5, 7.5, 8.6, 10, y=1), oval(170, 7.0, 6.6, 7.4, 10, y=0.5), oval(177, 6.4, 7.0, 7.4, 10, y=-1), oval(181, 6.8, 8.2, 8.0, 10, y=-2)], SUITL, "leather", light=0.12, cap=(False, True))
    out.append(nk.bind(blend(lambda q: {"Chest": 1.0}, lambda q: {"Neck": 0.5, "Head": 0.5}, lambda q: (q.z - 164) / 12)))
    # a band under the hat
    band = loft([oval(199.5, 11.0, 12.6, 13.4, 12, y=-2, dip=-3.4), oval(200.5, 12.0, 13.8, 14.6, 12, y=-2, dip=-3.4), oval(205.5, 12.4, 14.4, 15.0, 12, y=-2)], RD, "cloth", cap=(False, False), cols=[RD, R_], jit=0.05)
    out.append(band.facing(P(0, -2, 203)).bind("Head"))
    # a cravat of torn lace, held by a drop of coral
    for i, (z0, z1, w0, w1, y0) in enumerate(((172.5, 163.0, 2.0, 6.4, -9.4), (173.0, 167.0, 2.0, 5.4, -10.4))):
        rows = []
        for v in (0, 0.5, 1):
            row = []
            for j in range(7):
                u = -1 + j / 3
                z = z0 + (z1 - z0) * v - 1.5 * v * (1 - abs(u)) - (0.9 if j % 2 else 0) * v
                q = body_pt(0, z, 0)
                row.append(P(u * (w0 + (w1 - w0) * v), min(q.y, y0) - 2.4 - i * 0.9 + (0.8 + 0.5 * v) * (1 if j % 2 else -1) + 2.6 * u * u, z))
            rows.append(row)
        m = grid(rows, lambda a, j: (LINENL, LINEN, "#cbc5b0")[(a + j) % 3], "cloth", 0.05).facing(P(0, 10, 168))
        out.append(S.finish(m, 0.4, 0.12, 0.3, 14, LINEND, LINEND, "#ffffff", golden=False).bind(lambda q: {"Chest": 0.8, "Neck": 0.2}))
    out.append(S.golden(loft([[P(2.6 * k * math.sin(TAU * i / 8), y, 172.2 + 2.9 * k * math.cos(TAU * i / 8)) for i in range(8)] for k, y in ((1, -11.6), (1.0, -13.4), (0.7, -14.0))], B, "gold", cols=[BD, BL], jit=0.04), 0.1).bind(lambda q: {"Chest": 0.8, "Neck": 0.2}))
    out.append(gem(1.6, 2.4, 6, RL, "gem", 0.45).aim((0, -1, 0)).move(0, -14.4, 172.2).bind(lambda q: {"Chest": 0.8, "Neck": 0.2}))
    return out + hat() + hair(r)


HULL_U = (0, 0.07, 0.18, 0.34, 0.54, 0.76, 1.0)
HULL_W = (0.0, 0.30, 0.56, 0.80, 0.95, 1.0, 0.74)


def hull(u, t, s=1, out=0.0):
    """Point of the hat, which is the bow of her ship. u: 0 = stem, 1 = stern, t: 0 = on her brow, 1 = rail."""
    k = 0
    while k < len(HULL_U) - 2 and u > HULL_U[k + 1]:
        k += 1
    w = HULL_W[k] + (HULL_W[k + 1] - HULL_W[k]) * (u - HULL_U[k]) / (HULL_U[k + 1] - HULL_U[k])
    q_ = max(t, 0)
    half_ = (11.8 + 17.0 * q_ ** 1.15) * w
    fr, bk = -(16.0 + 16.5 * q_ ** 0.9), 13.0 + 5.5 * t
    y = fr + (bk - fr) * u ** 1.05
    z = 203.4 + 13.5 * t + t * (12.0 * (1 - u) ** 3.0 + 6.5 * u ** 2.4) - 1.4 * math.sin(math.pi * u) * (1 - t)
    n = V((s * (0.35 + w), -(1 - u) * 1.2 + u * 0.7, -0.25)).normalized()
    return V((s * half_, y, z)) + n * out


def hat():
    out = []
    bands = [(0.0, 0.2, (KELPD, "#3a4b46", CX), "wood"), (0.2, 0.4, (CD, C, CD), "wood"), (0.4, 0.60, (C, CL, C), "wood"), (0.60, 0.74, (R_, RL, R_), "wood"), (0.74, 0.92, (C, CD, C), "wood")]
    rnd = random.Random(3)
    us = HULL_U
    for s in (1, -1):
        for t0, t1, cols, mat in bands:
            rows = [[hull(u, t0, s, 0.95) for u in us], [hull(u, t0 + 0.02, s, 1.0) for u in us], [hull(u, t1 + 0.02, s, 0.2) for u in us]]
            m = grid(rows, lambda i, j: mix(cols[0], "#000000", 0.4) if i == 0 else rnd.choice(cols), mat, 0.05).facing(P(0, -4, 214))
            out.append(S.finish(m, 0.8, 0.12, 0.35, 14, CX, CX, "#cfe6ea", golden=False, tight=True))
        # rail of brass
        rail = [hull(u, 0.95, s, 0.6) for u in us]
        out.append(aged(S.golden(tube(rail, [(1.5, 1.2)] * len(rail), 5, B, "gold", jit=0.05), 0.12), 5, 0.12))
        inner = grid([[hull(u, 0.95, s, -0.3) for u in us], [hull(u, 0.55, s, -1.6) for u in us]], WOODD, "wood", 0.06)
        inner.facing(P(0, -4, 214))
        inner.f = [tuple(reversed(q)) for q in inner.f]
        out.append(inner)
        # gun ports along the side
        for u in (0.40, 0.66):
            c0, c1 = hull(u, 0.50, s, 0.9), hull(u + 0.02, 0.50, s, 0.9)
            d = (c1 - c0).normalized()
            n = V((s, 0, 0.1)).normalized()
            up_ = V((0, 0, 1))
            quad = [c0 + d * x * 1.9 + up_ * z * 1.5 for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            port = loft([[q + n * 0.7 for q in quad], [c0 + (q - c0) * 0.7 + n * 0.75 for q in quad], [c0 + (q - c0) * 0.66 + n * 0.1 for q in quad]], B, "gold", cap=(False, True), jit=0.03)
            port.col[-1] = VOID
            port.mat[-1] = "metal"
            out.append(port.facing(c0 - n * 6))
    # deck, and the stern
    rows = []
    for u in us[1:]:
        q = hull(u, 0.62, 1, -0.6)
        rows.append([P(q.x * (1 - j / 3), q.y, 211.8 + 0.10 * (q.z - 212)) for j in range(7)])
    q = hull(us[0], 0.62, 1, -0.6)
    rows.insert(0, [P(0.6 * (1 - j / 3), q.y, 211.8 + 0.10 * (q.z - 212)) for j in range(7)])
    out.append(grid(rows, lambda i, j: (WOODD, "#523727", "#3a261c")[(j * 2 + (i > 3)) % 3], "wood", 0.06).facing(P(0, 0, 200)))
    st = grid([[hull(1, t, 1, o_), hull(1, t, 1, o_).lerp(hull(1, t, -1, o_), 0.5) + V((0, 1.6, 0)), hull(1, t, -1, o_)] for t, o_ in ((0, 0.8), (0.4, 0.8), (0.72, 0.8), (0.98, 1.0))], lambda i, j: (CD, C, R_)[i], "wood", 0.05).facing(P(0, 0, 212))
    out.append(S.finish(st, 1.2, 0.14, 0.35, 14, CX, CX, "#cfe6ea", golden=False))
    # stem post: rises before her brow and curls into a scroll
    stem = [hull(0, t, 1, 0) + V((0, -0.8, 0)) for t in (-0.02, 0.3, 0.62, 0.95)]
    e = stem[-1]
    stem += [e + V((0, -2.6, 4.6)), e + V((0, -1.6, 8.6)), e + V((0, 2.2, 9.4)), e + V((0, 3.0, 6.4)), e + V((0, 0.6, 6.0))]
    out.append(S.golden(tube(stem, [(1.5, 1.9), (1.6, 2.1), (1.7, 2.2), (1.8, 2.1), (1.6, 1.8), (1.4, 1.5), (1.2, 1.2), (1.0, 1.0), (0.7, 0.7)], 5, G, "gold", up=(1, 0, 0), jit=0.04), 0.14))
    # the hat badge: her fleet's star, on the bow planks under the stem
    for s in (1, -1):
        for u, t in ((0.09, 0.67), (0.30, 0.67), (0.54, 0.67), (0.80, 0.67)):
            q = hull(u, t, s, 0.75)
            out.append(S.rivet(q, V((s * 0.8, -1 + 1.6 * u, 0)), 0.85, BL))
    tree = merge([m_ for m_ in out]).bvh()
    out.append(cluster(tree, P(-60, -14, 207), (1, 0.15, 0), [(0, 0, 1.5), (2.4, -1.2, 1.1), (-2.2, -1.5, 1.2), (4.6, 0.4, 0.8), (-4.4, 0.5, 0.85), (1.2, 2.2, 0.8)], seed=31))
    out.append(cluster(tree, P(60, 2, 206), (-1, 0, 0), [(0, 0, 1.6), (2.6, 0.9, 1.0), (-2.4, 0.6, 1.2), (-4.6, -0.4, 0.9), (4.4, -0.8, 1.1), (0.4, 2.6, 0.9)], seed=47))
    # coral has taken the place of the plume
    out.append(coral(P(13.0, 3.0, 210), V((0.42, 0.10, 1)), 9.5, 2.9, 3, 23, 31))
    out.append(coral(P(5.0, 7.0, 210), V((-0.25, 0.25, 1)), 8.5, 2.3, 2, 9, 34))
    out.append(coral(P(17.0, -7.0, 211), V((0.25, -0.45, 1)), 6.0, 1.9, 1, 12, 36))
    return [m.bind("Head") for m in out]


def ribbon(line, widths, side, cols, w, wave=0.0, phase=0, back=KELPD):
    """Strand of kelp: a narrow band with a rib and ragged edges."""
    rows = []
    for i, (q, k) in enumerate(zip(line, widths)):
        q = V(q)
        n = V((0, 1, 0)) if abs(V(side).y) < 0.7 else V((1, 0, 0))
        jag = 1.18 if (i + phase) % 2 else 0.80
        a, b = q + V(side) * k * jag + n * wave * (1 if i % 2 else -1), q - V(side) * k * (2 - jag) + n * wave * (-1 if i % 2 else 1)
        rows.append([a, q - n * 0.9, b] if max(widths) > 2 else [a, b])
    m = grid(rows, lambda i, j: cols[(i + j) % len(cols)], "foliage", 0.06)
    a = V((0, 40, 160)) if V(side).y == 0 and line[0][1] < 0 else V((0, -40, 160))
    m = m.facing(a)
    m.weld(1e-3)
    m.shell(0.55, back, back)
    return m.bevel(0.16, 1, angle=40, edge_light=0.3, edge_to="#d3e6a8", convex=True, recalc=False).bind(w)


def hair(r):
    """Kelp instead of hair: broad strands down her back, one lock on each side of the face."""
    out = []
    rnd = random.Random(12)
    for k, n in enumerate(HAIR):
        bones = [f"Hair{n}{i}" for i in (1, 2, 3, 4)]
        pts_ = [r.head[b] for b in bones] + [r.tail[bones[-1]]]
        w = r.along(bones, 4)
        line = []
        for a, b in zip(pts_, pts_[1:]):
            line += [a, a.lerp(b, 0.5)]
        line.append(pts_[-1])
        line[0] = line[0] + V((0, -2.5, 4))
        cols = ((KELP, KELPD, KELP, KELPL), (KELPD, KELP, KELPL, KELP))[k % 2]
        end = rnd.uniform(-6, 5)
        line[-1] = line[-1] + V((0, 0, end))
        out.append(ribbon(line, (3.4, 3.9, 3.6, 3.7, 3.3, 3.2, 2.7, 2.2, 0.5), (1, 0.12 * (1 if k > 1 else -1), 0), cols, w, 0.45, k))
        # a thinner strand beside it, with air bladders
        off = V((1.8 if k % 2 else -1.8, 1.6, 0))
        thin = [q + off + V((rnd.uniform(-0.8, 0.8), 0, 0)) for q in line]
        out.append(ribbon(thin, (1.5, 1.8, 1.9, 1.7, 1.8, 1.6, 1.5, 1.2, 0.3), (0.9, 0.4 * (1 if k % 2 else -1), 0), (KELPL, KELP), w, 0.7, k + 1))
        for j in (3, 5, 7):
            out.append(ico(1.15, 0, KELPL, "foliage").move(thin[j] + V((1.5 if (j + k) % 4 > 1 else -1.5, 0.6, 1.0))).bind(w))
    for sd, s in SIDES:
        bones = [f"{sd}Lock{i}" for i in (1, 2, 3)]
        pts_ = [r.head[b] for b in bones] + [r.tail[bones[-1]]]
        w = r.along(bones, 4)
        line = []
        for a, b in zip(pts_, pts_[1:]):
            line += [a, a.lerp(b, 0.5)]
        line.append(pts_[-1])
        line[0] = line[0] + V((-s * 0.6, 1.0, 7))
        out.append(ribbon(line, (2.0, 2.6, 2.1, 2.6, 2.1, 1.7, 0.4), (0.86, 0.5 * s, 0), (KELP, KELPL, KELPD), w, 0.9, s))
        thin = [q + V((s * 2.2, 2.0, -2)) for q in line]
        out.append(ribbon(thin, (1.5, 1.8, 1.5, 1.6, 1.4, 1.0, 0.3), (0.7, 0.7 * s, 0), (KELPL, KELP), w, 0.6, 0))
    return out


# ------------------------------------------------------------------ trunk
def body_ring(z, k=0.0, n=16, phase=0.5):
    """Her trunk at height z, k centimetres wider."""
    tab = [(103, 17.6, 12.6, 14.0), (112, 16.4, 11.8, 12.8), (122, 13.4, 10.6, 10.4), (131, 14.0, 11.6, 10.6), (140, 16.8, 14.0, 11.6), (149, 19.2, 15.4, 12.8), (157, 20.0, 14.4, 13.2), (164, 17.4, 10.8, 12.0), (169, 11.0, 8.2, 9.6)]
    for a, b in zip(tab, tab[1:]):
        if z <= b[0]:
            t = clamp((z - a[0]) / (b[0] - a[0]), 0, 1)
            rx, f, bk = (a[i] + (b[i] - a[i]) * t for i in (1, 2, 3))
            break
    else:
        rx, f, bk = tab[-1][1:]
    return rx + k, f + k, bk + k


def body_pt(a, z, k=0.0):
    rx, f, b = body_ring(z, k)
    t = rad(a)
    return P(rx * math.sin(t), 0.5 - (f if math.cos(t) > 0 else b) * math.cos(t), z)


def torso(r):
    out = []
    w = r.along(["Hips", "Spine", "Chest"], [6, 6])
    cw = lambda q: w(q) if q.z < 142 else {"Chest": 1.0}
    zs = (102, 112, 122, 131, 140, 149, 157, 164, 169)
    body = loft([[body_pt(360 * (i + 0.5) / 12, z) for i in range(12)] for z in zs], SUIT, "leather", cols=[SUIT, SUIT, SUITL, SUIT, SUITL, SUIT, SUIT, SUITL], jit=0.06)
    out.append(body.bind(w))
    # bodice: scales of dark brass-edged leather, laced over the belly
    for i, (z0, z1) in enumerate(((139, 131), (132.5, 124.5), (126, 117))):
        n = 6
        rows = [[body_pt(-52 + 104 * j / n, z, k) + V((0, 0, -dz * abs(math.sin(math.pi * 0.5 * (j % 2 == 0))) )) for j in range(n + 1)] for z, k, dz in ((z0, 0.9, 0), ((z0 + z1) / 2, 1.5, 0), (z1, 2.0, 1.7))]
        m = grid(rows, lambda a, j: mix(fold(j), CX, 0.55 if a == 0 else 0.12), "leather", 0.008).facing(P(0, 4, 130))
        out.append(S.finish(m, 0.8, 0.18, 0.4, 12, B, CX, "#bfe0e6", golden=False).bind(w))
    for i in range(4):  # clasps
        z = 137.4 - 5.4 * i
        q = body_pt(0, z, 2.0)
        out.append(S.golden(box(5.4, 1.0, 1.5, B, "gold", taper=(0.8, 1)).move(q), 0.12).bind(w))
        out.append(S.rivet(q + V((0, -0.6, 0)), (0, -1, 0), 0.75).bind(w))
    # coat: from lapel to lapel around her back
    zc = (170, 165, 155, 144, 133, 123, 114)
    opening = (30, 40, 52, 51, 35, 21, 20)
    n = 12
    rows = []
    for z, a0 in zip(zc, opening):
        row = []
        for j in range(n + 1):
            a = a0 + (360 - 2 * a0) * j / n
            q = body_pt(a, min(z, 168.8), 1.6 if z < 165 else 1.2)
            q.z = z + (1.2 if z > 165 and 90 < a < 270 else 0)
            row.append(q)
        rows.append(row)
    tone = lambda i, j: fold(j, 0.12 * i)
    coat = grid(rows, tone, "cloth", 0.035).facing(P(0, 0.5, 145))
    ctree = coat.copy().bvh()
    out.append(S.cloth(rows, tone, CX, (0, 0.5, 145), 1.0, 0.2, "#c3e4ec").paint(jit=0.008).bind(cw))
    # seams down the back, in brass thread
    for a in (150, 180, 210):
        for za, zb in zip(zc[1:-1], zc[2:]):
            out.append(tube([body_pt(a, za, 2.3), body_pt(a, zb, 2.3)], 0.35, 4, BD, "gold", jit=0.05).bind(cw))
    for s in (1, -1):
        # lapels: the coral lining turned out
        inn = [body_pt(s * a0, min(z, 168.8), 2.2) + V((0, 0, z - min(z, 168.8))) for z, a0 in zip(zc[:6], opening)]
        wide = (3.0, 8.0, 9.6, 7.4, 4.4, 1.2)
        outer = [body_pt(s * (a0 + wd * 2.6), min(z, 168.6), 3.1) + V((0, 0, dz)) for z, a0, wd, dz in zip(zc[:6], opening, wide, (1, 1.8, 2.4, 0, 0, 0))]
        m = grid([inn, outer], lambda i, j: (R_, RL)[j % 2] if j < 4 else RD, "cloth", 0.03)
        m.facing(P(0, 4, 146))
        out.append(S.finish(m, 0.9, 0.18, 0.3, 12, B, RD, "#ffd2bd", golden=False).bind(cw))
        out.append(S.golden(tube([q + V((0, -0.3, 0)) for q in outer], [(0.55, 0.55)] * len(outer), 4, B, "gold", jit=0.05), 0.1).bind(cw))
        # a row of buttons
        for z, a in ((158, 74), (150, 78), (142, 74), (134, 60), (126.5, 40)):
            q = body_pt(s * a, z, 2.6)
            d = (q - P(0, 0.5, q.z)).normalized()
            out.append(button(q, d, 1.35).bind(cw))
    # high collar, open in front
    rows = []
    for z, k, fl in ((165.5, 1.6, 0), (172, 3.6, 2.0), (179.5, 6.4, 5.0)):
        row = []
        for j in range(9):
            a = 40 + 280 * j / 8
            rr = 9.2 + k
            back = max(-math.cos(rad(a)), 0)
            row.append(P(rr * 1.02 * math.sin(rad(a)), 1.4 - rr * math.cos(rad(a)), z + back * fl))
        rows.append(row)
    m = grid(rows, lambda i, j: fold(j), "cloth", 0.008).facing(P(0, 1, 172))
    m = S.finish(m, 1.0, 0.2, 0.25, 12, B, R_, "#c3e4ec", golden=False)
    out.append(m.bind(blend(lambda q: {"Chest": 1.0}, lambda q: {"Chest": 0.7, "Neck": 0.3}, lambda q: (q.z - 168) / 8)))
    out.append(S.golden(tube([q + V((0, 0, 0.3)) for q in rows[-1]], [(0.7, 0.7)] * 9, 4, B, "gold", jit=0.05), 0.1).bind(lambda q: {"Chest": 0.7, "Neck": 0.3}))
    return out + porthole() + waist(r)


def button(p, n, rr=1.3):
    n = V(n).normalized()
    s = n.orthogonal().normalized()
    t = n.cross(s)
    rg = lambda q, h: [V(p) + n * h + (s * math.cos(TAU * i / 6) + t * math.sin(TAU * i / 6)) * q for i in range(6)]
    return loft([rg(rr, -0.4), rg(rr, 0.5), rg(rr * 0.6, 0.9)], BD, "gold", cap=(False, True), cols=[BD, BL], jit=0.04)


def disc(c, rr, y, n=16, k=0.0):
    """Ring of points around the porthole, facing the front."""
    return [V(c) + V((rr * math.sin(TAU * (i + k) / n), y, rr * math.cos(TAU * (i + k) / n))) for i in range(n)]


def water(R, level, cols, seed, wave=0.9, n=9):
    """Segment of a disc: the sea seen through the glass. It turns around the centre of the porthole."""
    rnd = random.Random(seed)
    half_ = math.acos(clamp(level / R, -1, 1))
    top = []
    x0 = R * math.sin(half_)
    for i in range(n):
        t = i / (n - 1)
        x = -x0 + 2 * x0 * t
        top.append(P(x, 0, level + (0 if i in (0, n - 1) else wave * (1 if i % 2 else -0.75) * rnd.uniform(0.7, 1.2))))
    arc = [P(R * math.sin(half_ + (TAU - 2 * half_) * (n - 1 - i) / (n - 1)), 0, R * math.cos(half_ + (TAU - 2 * half_) * (n - 1 - i) / (n - 1))) for i in range(n)]
    mid = [a.lerp(b, 0.36 + rnd.uniform(-0.1, 0.1)) + V((0, 0.0, 0)) for a, b in zip(top, arc)]
    m = Mesh()
    m.v = [*top, *mid, *arc]
    for i in range(n - 1):
        for a, lay in ((0, 0), (n, 1)):
            q = (a + i, a + i + 1, a + n + i + 1, a + n + i)
            for f in ((q[0], q[1], q[3]), (q[1], q[2], q[3])):
                m.add_face(f, rnd.choice(cols[lay]), "glow", jit=0.05)
    m.w = [{} for _ in m.v]
    return m.facing(P(0, 20, 0))


def porthole():
    """The energy source: a ship's window, and behind it the sea that drowned her."""
    out = []
    o = PORT
    # seat on the bodice
    seat = loft([disc(o, 14.0, 3.4), disc(o, 13.6, -0.6), disc(o, 11.6, -2.2)], ID, "metal", cap=(False, False), cols=[ID, I], jit=0.04)
    out.append(S.edges(seat.facing(o + V((0, 9, 0))), 0.2, 0.45, 14).bind("Chest"))
    fr = loft([disc(o, 11.8, -1.4), disc(o, 12.0, -3.6), disc(o, 10.9, -5.0), disc(o, 9.6, -5.0), disc(o, 8.7, -3.6), disc(o, 8.6, 3.4)], B, "gold", cap=(False, False), cols=[BD, B, BL, B, BD], jit=0.04)
    out.append(aged(S.golden(fr, 0.18, 0.5, 20), 9, 0.14).bind("Chest"))
    for i in range(8):
        a = TAU * (i + 0.5) / 8
        q = o + V((12.9 * math.sin(a), -1.6, 12.9 * math.cos(a)))
        nut = loft([[q + V((1.15 * k * math.sin(TAU * j / 6), y, 1.15 * k * math.cos(TAU * j / 6))) for j in range(6)] for k, y in ((1, 0.4), (1, -1.4), (0.7, -1.8))], B, "gold", cap=(False, True), cols=[BD, BL], jit=0.05)
        out.append(nut.facing(q + V((0, 3, 0))).bind("Chest"))
    # depth: a dark bowl
    bowl = loft([disc(o, 8.8, -1.0), disc(o, 8.4, 2.4), disc(o, 0.4, 3.0)], "#0b3a44", "matte", cap=(False, False), cols=["#0b3a44", "#0a2c36"], jit=0.05)
    bowl.facing(o + V((0, 20, 0)))
    out.append(bowl.bind("Chest"))
    at = lambda m, y: m.move(o + V((0, y, 0)))
    out.append(at(water(8.5, 3.6, ((DEEP, "#1fb0b6"), ("#0f7f8c", "#0c6a7a", "#12909a")), 3), 1.6).bind("SeaBack"))
    out.append(at(water(8.6, 0.8, ((HOT, AQUA, "#62efe6"), ("#25c3c6", "#1aa6b0", AQUA)), 8, 1.2), -0.6).bind("SeaFront"))
    # one fish that never left
    fish = facets(pts(n=(2.6, 0, 0), t=(0.4, 0, 1.15), b=(0.4, 0, -1.0), e=(-1.6, 0, 0.05), u=(-3.0, 0, 1.3), l=(-3.0, 0, -1.2), m=(0.6, -0.5, 0)), [("n t m", RL), ("t e m", R_), ("e b m", R_), ("b n m", RL), ("e u l", "#f0987c")], "glow", 0.0).facing(P(0, 9, 0))
    out.append(at(fish.move(0, 0, -2), 0.6).bind("Fish"))
    for x, z, rr in ((-3.6, 5.6, 0.5), (3.9, 4.0, 0.42), (-0.6, -4.2, 0.55), (4.6, -3.4, 0.4), (-5.0, -1.8, 0.45)):
        out.append(at(ico(rr, 1, "#c9fffa", "glow").move(x, -0.5, z), -0.6).bind("SeaFront"))
    # hatch: a ring on a hinge with the glint of the glass
    h = V((0, -5.2, 0))
    ringm = loft([disc(o + h, 9.9, 0.3), disc(o + h, 10.0, -0.9), disc(o + h, 8.4, -1.1), disc(o + h, 8.0, 0.1)], B, "gold", cap=(False, False), cols=[BD, BL, B], jit=0.04)
    out.append(S.golden(ringm, 0.12, 0.5, 20).bind("Hatch"))
    for x0, x1, k in ((-5.6, -1.4, 1.0), (-3.4, -0.4, 0.5)):
        g_ = facets(dict(a=o + h + V((x0, 0, 1.0 + k)), b=o + h + V((x0 + 1.4 * k, 0, 0.2)), c=o + h + V((x1 + 1.4 * k, 0, 5.4 * k + 0.6)), d=o + h + V((x1, 0, 6.4 * k + 0.4))), [("a b c d", "#d9fffb")], "glow", 0).facing(o + V((0, 9, 0)))
        if k == 1.0:
            out.append(g_.bind("Hatch"))
    hinge = tube([o + V((11.4, -4.6, -3.4)), o + V((11.4, -4.6, 3.4))], 1.15, 6, BD, "gold", jit=0.05)
    out.append(S.golden(hinge, 0.12).bind("Chest"))
    lug = box(4.6, 1.3, 2.4, B, "gold").move(o + V((-10.9, -5.8, 0)))
    out.append(S.golden(lug, 0.14).bind("Hatch"))
    out.append(S.golden(gem(1.1, 2.6, 6, BL, "gold", 0.3).aim((0, -1, 0)).move(o + V((-12.0, -6.2, 0))), 0.08).bind("Hatch"))
    return out


def waist(r):
    out = []
    n = 12
    ov_ = lambda z, k, dip=0.0: [body_pt(360 * (i + 0.5) / n, z, k) + V((0, 0, -dip * math.sin(rad(360 * (i + 0.5) / n + 20)))) for i in range(n)]
    # sash: three folds wound around the coat
    for z, dip, col in ((123.4, 1.4, R_), (119.6, -0.8, RL), (115.6, 1.8, R_)):
        m = loft([ov_(z - 2.7, 2.0, dip), ov_(z - 1.8, 3.4, dip), ov_(z + 1.0, 3.5, dip), ov_(z + 2.2, 2.0, dip)], col, "cloth", cap=(False, False), cols=[RD, col, mix(col, "#ffd8c8", 0.12)], jit=0.05)
        out.append(S.edges(m, 0.22, 0.2, 16, "#ffd2bd").bind(lambda q: {"Hips": 0.55, "Spine": 0.45} if q.z < 119 else {"Spine": 0.85, "Hips": 0.15}))
    # belt, low on the hips, with a compass for a buckle
    m = loft([ov_(107.2, 1.6, 2.4), ov_(107.6, 3.3, 2.4), ov_(111.4, 3.2, 2.4), ov_(111.8, 1.6, 2.4)], S.strap[0], "leather", cap=(False, False), cols=[S.strap[1], S.strap[0], S.strap[1]], jit=0.06)
    out.append(S.edges(m, 0.2, 0.3, 16, WARM).bind("Hips"))
    o = body_pt(0, 109.2, 3.0)
    out.append(S.golden(loft([disc(o, 5.6, 0.6, 12), disc(o, 5.8, -0.6, 12), disc(o, 4.7, -1.3, 12), disc(o, 4.3, -0.8, 12), disc(o, 0.5, -0.9, 12)], B, "gold", cap=(False, True), cols=[BD, BL, BD, CX], jit=0.04), 0.12).bind("Hips"))
    star = []
    for i in range(16):
        a, rr = TAU * i / 16, (4.1 if i % 4 == 0 else 2.5 if i % 2 == 0 else 1.0)
        star.append(o + V((rr * math.sin(a), -1.1, rr * math.cos(a))))
    m = Mesh()
    m.v = [*star, o + V((0, -2.0, 0))]
    for i in range(16):
        m.add_face((i, (i + 1) % 16, 16), G if i % 2 else GL, "gold")
    m.w = [{} for _ in m.v]
    out.append(m.facing(o + V((0, 5, 0))).bind("Hips"))
    # knot of the sash and its two ends
    k0 = P(-12.5, -11.6, 116)
    for dx, dz, rr in ((0, 0, 3.0), (-2.6, 1.6, 2.3), (2.4, 1.4, 2.2)):
        out.append(ico(rr, 1, R_, "cloth").scale(1, 0.75, 0.85).noise(0.3, int(rr * 10)).move(k0 + V((dx, -0.6, dz))).bind(lambda q: {"Hips": 1.0}))
    bones = ["Sash1", "Sash2", "Sash3"]
    w = r.along(bones, 5)
    pl = [r.head["Sash1"], r.head["Sash2"], r.head["Sash3"], r.tail["Sash3"]]

    def at(u, v):
        x = v * 3
        i = min(int(x), 2)
        q = pl[i].lerp(pl[i + 1], x - i)
        return q + V((u * (2.4 + 2.6 * v), -0.8 * (1 - abs(u)) + 1.2 * u * v, 0))
    for du, tear, k in ((0.0, (0.94, 1.05, 0.90), 1.0), (3.6, (0.76, 0.70, 0.80), 0.8)):
        m, _ = S.panel(lambda u, v: at(u * k, v) + V((du, 1.4 * (du > 0), 0)), (-1, 0, 1), (0, 0.2, 0.4, 0.6, 0.8, 0.94, 1.0), lambda i, j: mix((R_, RL)[j % 2], RD, 0.02 + 0.6 * (i / 5) ** 2), RD, (0, 10, 90), tear, 0.5, 0.2, "#ffd2bd")
        out.append(m.paint(jit=0.008).bind(w))
    return out


# ------------------------------------------------------------------ coat tails
def tails(r):
    """The skirt of the coat, left half: open in front, slit at the back."""
    chains = {n: r.along([f"LeftSkirt{n}{i}" for i in (1, 2, 3)], 7) for n in SKIRT_A}
    angs = list(SKIRT_A.values())
    names = list(SKIRT_A)

    def w(q):
        a = math.degrees(math.atan2(q.x, -(q.y - 0.5) * 1.15))
        i = 0 if a < angs[1] else 1
        k = smooth((a - angs[i]) / (angs[i + 1] - angs[i]))
        out = {}
        for n, x in ((names[i], 1 - k), (names[i + 1], k)):
            for b, y in chains[n](q).items():
                out[b] = out.get(b, 0) + x * y
        top = smooth((q.z - 106) / 8)
        out = {b: y * (1 - top) for b, y in out.items()}
        out["Hips"] = out.get("Hips", 0) + top
        best = sorted(out.items(), key=lambda x: -x[1])[:4]
        t = sum(y for _, y in best)
        return {b: y / t for b, y in best if y > 0.004}
    cols = [16, 21, 38, 56, 74, 92, 110, 128, 146, 162, 173, 178.5]
    tear = [0.94, 0.97, 1.02, 0.93, 1.03, 0.90, 1.0, 0.92, 1.03, 0.90, 1.02, 0.96]
    vs = (0, 0.14, 0.34, 0.54, 0.74, 0.90, 1.0)
    n = len(cols)
    rows = [[skirt_pt(a, v * (1 + (t - 1) * v ** 3), (1 if j % 2 else -1) if 1 < j < n - 1 else 0) for j, (a, t) in enumerate(zip(cols, tear))] for v in vs]

    def paint(i, j):
        if j in (0, n - 2):
            return mix(R_, RD, vs[i]) if j == 0 else fold(1, (vs[i] + vs[i + 1]) / 2, wet=0.85)
        return fold(j, (vs[i] + vs[i + 1]) / 2, wet=0.85)
    out = [S.cloth(rows, paint, RD, (0, 0, 90), 0.7, 0.2, "#c3e4ec").paint(jit=0.008).bind(w)]
    tree = grid(rows, paint, "cloth").facing(P(0, 0, 90)).bvh()
    # brass braid around the edges, ragged where the sea took it
    edge_ = [rows[i][0] for i in range(5)]
    out.append(S.golden(tube([q + V((-0.2, -0.4, 0)) for q in edge_], [(0.55, 0.55)] * 5, 4, B, "gold", jit=0.05), 0.1).bind(w))
    # pocket flap with three buttons
    q0 = skirt_pt(62, 0.22)
    d = V((-math.sin(rad(62)), math.cos(rad(62)), 0))
    o = q0 - d * 60
    out.append(decal(tree, [(-5.4, 1.2), (-5.0, -4.2), (0, -5.8), (5.0, -4.2), (5.4, 1.2)], o, d, lift=0.7, col=CL, mat="cloth", thick=0.5).bind(w))
    out.append(stroke(tree, [(-5.2, -4.0), (0, -5.6), (5.2, -4.0)], 0.7, o, d, lift=1.0, col=B, mat="gold", taper=False, step=3, thick=0.3).bind(w))
    for x, y in ((-3.6, -2.4), (0, -3.6), (3.6, -2.4)):
        h, nn, *_ = tree.ray_cast(o + V((0, 0, y)) + d.cross(V((0, 0, 1))) * x, d)
        if h:
            out.append(button(h - d * 0.8, -d, 0.85).bind(w))
    # barnacles near the back hem
    a = 140
    d2 = V((-math.sin(rad(a)), math.cos(rad(a)), 0))
    out.append(cluster(tree, skirt_pt(a, 0.8) - d2 * 50, d2, [(0, 0, 1.6), (2.6, 1.2, 1.1), (-2.4, 0.8, 1.2), (1.2, -2.4, 1.0), (-3.8, -1.8, 0.9), (4.8, -0.6, 0.8)], seed=61).bind(w))
    return out


# ------------------------------------------------------------------ legs
def leg(r, left):
    out = []
    w = r.along(["Hips", "LeftUpLeg", "LeftLeg"], [6, 5])
    L = lambda z, x, y, a, b: limb(x, y, z, a, b, 10)
    th = sleeve([L(105, 9.4, 0.6, 9.0, 10.6), L(92, 11.0, 0.4, 9.0, 10.2), L(76, 12.4, 0, 8.4, 9.2), L(62, 13.1, -0.6, 7.0, 7.8), L(54, 13.2, -0.4, 6.8, 7.6), L(46, 13.5, 0.4, 7.0, 7.6)], (LINEN, LINENL, LINEND, "#5f5a4c"), 0.35, 3 + left, 0.25, 0.18, "#ffffff")
    out.append(th.bind(w))
    fw = r.along(["LeftFoot", "LeftToeBase"], 3)
    if not left:
        foot, shaft = S.boot(14.6, 1.5, 47, BOOT, "#171210", BOOTL, 0.98, 1.1, 0.15, (6.8, 7.4), (18.5,), seed=4)
        out += [foot.bind(fw), shaft.bind("LeftLeg")]
        # a line of brass nails up the side
        for z in (28, 34, 40):
            out.append(S.rivet(P(21.4 - 0.02 * (z - 11) - 0.6 + 0.02 * (z - 28), 0.8, z), (1, -0.1, 0), 0.8).bind("LeftLeg"))
        return out
    # her left foot stands in a diver's boot: lead sole, brass cap, straps
    foot, _ = S.boot(14.6, 1.5, 34, "#3f4a4c", "#4b5458", None, 1.12, 0.95, 0.15, (7.6, 8.6), (), seed=7)
    shaft = loft([L(8, 14.6, 1.5, 6.6, 7.6), L(16, 14.5, 1.5, 6.6, 7.4), L(30, 14.2, 1.7, 7.6, 8.6), L(44, 13.7, 1.0, 7.6, 8.4), L(52, 13.4, 0, 6.6, 7.4)], SUIT, "leather", cols=["#3f4a4c", "#333d41", "#3f4a4c", "#333d41"], jit=0.05)
    foot.map(lambda v: V((v.x, v.y, v.z * 1.04 + 1.1)))
    out += [foot.bind(fw), shaft.bind("LeftLeg")]
    cx = lambda y: 14.6 + (1.5 - y) * 0.15
    sole = lambda y, hw, z0, z1: [P(cx(y) - hw, y, z0), P(cx(y) + hw, y, z0), P(cx(y) + hw, y, z1), P(cx(y) - hw, y, z1)]
    out.append(S.solid(loft([sole(12.4, 5.8, 0.3, 3.8), sole(9, 8.0, 0, 4.0), sole(-6, 8.0, 0, 3.8), sole(-20, 9.2, 0, 3.6), sole(-28, 7.4, 0, 3.6), sole(-32, 4.4, 0.6, 3.4)], ID, "metal", jit=0.03), 0.3, 0.45, 20).bind(fw))
    cap = lambda y, h, hw, c0=0.6: [P(cx(y) - hw, y, 3.6), P(cx(y) + hw, y, 3.6), P(cx(y) + hw * 1.0, y, 3.6 + (h - 3.6) * 0.5), P(cx(y) + hw * c0, y, h), P(cx(y) - hw * c0, y, h), P(cx(y) - hw, y, 3.6 + (h - 3.6) * 0.5)]
    out.append(aged(S.golden(loft([cap(-15.5, 11.8, 8.4), cap(-16.2, 12.6, 9.3), cap(-18.0, 12.0, 9.4), cap(-18.6, 11.0, 8.9), cap(-25, 9.4, 8.2), cap(-30.5, 7.0, 5.4), cap(-31.8, 5.4, 3.4)], B, "gold", cols=[BD, BL, BD, B, BL, B], jit=0.04), 0.18, 0.5, 14), 33, 0.2).bind("LeftToeBase"))
    # shin guard of brass-rimmed iron, scallop on the knee
    out.append(S.lame(P(13.7, 0.8, 0), (0, 0, -1), (0.12, -1, 0), [(-51, 8.6), (-42, 9.6), (-31, 9.3)], (-88, 88), 6, (CL, C), 1.5, 0, 3.2, 0, 0.9, ridge=1.4, tight=True, rim_col=B).bind("LeftLeg"))
    out.append(S.lame(P(13.9, 0.9, 0), (0, 0, -1), (0.12, -1, 0), [(-32, 8.6), (-23, 8.9), (-16, 8.6)], (-88, 88), 6, (C, CD), 1.4, 0, 3.0, 0, 0.9, ridge=1.2, tight=True, rim_col=B).bind("LeftLeg"))
    for z in (21, 40, 46):
        for s in (1, -1):
            out.append(S.rivet(P(13.9 + s * 6.6, -6.9, z), (s * 0.8, -1, 0), 0.8, RIM, "metal").bind("LeftLeg"))
    sh = scallop(11.5, 5, 0.34).move(0, 0, -5.2).scale(1, 1.15, 1)
    out.append(sh.rot(x=-4).move(13.2, -7.6, 57.5).bind("LeftKnee"))
    out.append(S.golden(gem(1.7, 2.6, 6, BL, "gold", 0.4).aim((0, -1, 0)).move(13.2, -9.6, 53), 0.1).bind("LeftKnee"))
    pad = S.soft([L(63, 13.1, -0.8, 7.6, 8.6), L(57, 13.2, -0.8, 8.0, 9.0), L(51, 13.3, -0.4, 7.8, 8.6)], [BOOTL, BOOT], "leather", light=0.2)
    out.append(pad.bind("LeftKnee"))
    return out


# ------------------------------------------------------------------ arms
def arm(r, left):
    out = []
    w = r.along(["LeftShoulder", "LeftArm", "LeftForeArm"], [6, 4.5])
    R = ARM.ring
    sl = sleeve([R(-8, 4.6, 6.6), R(-2, 7.8, 8.8), R(5, 8.7, 9.6), R(14, 7.8, 8.6), R(24, 7.0, 7.6), R(29, 6.8, 7.2), R(32, 7.4, 7.2), R(38, 7.2, 7.4), R(46, 6.6, 7.0)], (C, CL, CD, CX), 0.25, 11 + left, creases=(4, 5))
    out.append(sl.bind(w))
    # wide turned-back cuff
    prof = [(41.0, 7.6, 0), (39.0, 11.0, -1.4), (40.4, 11.6, -1.4), (50.0, 9.2, -0.4), (52.0, 9.4, -0.2), (52.4, 7.2, 0)]
    m = loft([R(a, h, h * 1.02, 10, 0.2, sl_) for a, h, sl_ in prof], R_, "cloth", cols=[RD, B, R_, BL, BD], jit=0.04)
    for i in range(len(m.f)):
        b = i // 10
        if b in (1, 3, 4):
            m.mat[i] = "gold"
        elif b == 2:
            m.col[i] = (R_, RL)[i % 2]
    out.append(m.outward().bevel(0.2, 1, angle=24, edge_light=0.34, edge_to="#ffd9c4", convex=True, recalc=False).bind("LeftForeArm"))
    for a, y in ((42.6, 5.0), (45.2, 0), (47.8, -5.0)):
        q = AP(45.4, y, 0.2 + math.sqrt(max(10.4 ** 2 - y * y, 1)))
        out.append(button(q, EH + V((0, y / 14, 0)), 1.2).bind("LeftForeArm"))
    # linen that shows under it, then the glove
    out.append(S.soft([R(50.5, 6.8, 7.4), R(54, 7.4, 7.9), R(56.4, 5.6, 6.2)], [LINENL, LINEN], "cloth", light=0.2, rough=0.4, seed=21).bind("LeftForeArm"))
    out.append(S.soft([R(53, 5.6, 6.2), R(60.5, 5.2, 5.8)], [BOOTL], "leather").bind("LeftForeArm"))
    out += ARM.gauntlet(S, (ID, I), "#2a2422", rim=B, tips=None, fat=1.05)
    return out


def coil_arm():
    """The end of the anchor chain, wound around her right forearm (built on +X, mirrored later)."""
    path = []
    for i in range(23):
        a = TAU * i / 11
        t = i / 22
        path.append(AP(54.5 + 7.5 * t, (8.2 - 0.7 * t) * math.sin(a), (7.8 - 0.7 * t) * math.cos(a)))
    return links(path, 3.6, 1.15, (IL, I), 3).bind("LeftForeArm")


def epaulette():
    """Her right shoulder: the rank the sea could not wash off (built on +X)."""
    out = []
    o = P(17, 1.5, 164)
    ax = V((math.cos(rad(16)), 0, -math.sin(rad(16))))
    out.append(aged(S.lame(o, ax, (0.28, 0, 0.96), [(-3.5, 11.6), (7, 13.4), (17, 12.8)], (-98, 98), 6, (BL, B), 1.7, 1.2, 3.0, 1.0, 1.2, ridge=1.6, rim_col=GD, power=1.0).paint(mat="gold"), 21, 0.13).bind("LeftPauldron"))
    out.append(S.lame(o + ax * 2, V((math.cos(rad(32)), 0, -math.sin(rad(32)))), (0.5, 0, 0.86), [(8, 11.8), (17, 13.2), (24, 12.2)], (-100, 100), 6, (C, CL), 1.5, 0, 2.6, 1.6, 1.1, ridge=1.2, power=1.0, rim_col=B).bind(lambda q: {"LeftPauldron": 0.7, "LeftArm": 0.3}))
    # crescent of cast brass along the edge
    path = []
    for i in range(9):
        a = rad(-98 + 196 * i / 8)
        path.append(o + ax * (18.5 + 1.5 * math.cos(a)) + (V((0.28, 0, 0.96)).normalized() * math.cos(a) + V((0, -1, 0)) * math.sin(a)) * 13.4)
    out.append(S.golden(tube(path, [(0.8, 0.8), (1.5, 1.5), (2.0, 1.9), (2.3, 2.2), (2.5, 2.3), (2.3, 2.2), (2.0, 1.9), (1.5, 1.5), (0.8, 0.8)], 6, G, "gold", jit=0.05), 0.16).bind("LeftPauldron"))
    # fringe of bullion
    rnd = random.Random(6)
    for i in range(13):
        a = rad(-84 + 168 * i / 12)
        q = o + ax * 19.4 + (V((0.28, 0, 0.96)).normalized() * math.cos(a) + V((0, -1, 0)) * math.sin(a)) * 13.2
        d = (V((0.75, 0, -0.75)) * (0.45 + 0.55 * math.cos(a)) + V((0, 0, -1)) * (1.0 - 0.5 * math.cos(a)) + V((0, -0.25 * math.sin(a), 0))).normalized()
        l = 9.5 + rnd.uniform(-1.2, 1.2) - 1.5 * math.cos(a)
        out.append(tube([q, q + d * l * 0.55 + V((0, 0, -0.4)), q + d * l + V((0, 0, -1.2))], [0.85, 0.95, 0.55], 4, (B, BL, BD)[i % 3], "gold", jit=0.08).bind("LeftPauldron"))
    # star on top
    c = o + ax * 8 + V((0.28, 0, 0.96)).normalized() * 14.8
    u_, v_ = ax, V((0, 1, 0))
    nn = u_.cross(v_).normalized()
    nn = nn if nn.z > 0 else -nn
    m = Mesh()
    m.v = [c + (u_ * math.cos(TAU * i / 10) + v_ * math.sin(TAU * i / 10)) * (4.2 if i % 2 == 0 else 1.8) for i in range(10)] + [c + nn * 1.4]
    for i in range(10):
        m.add_face((i, (i + 1) % 10, 10), G if i % 2 else GL, "gold")
    m.w = [{} for _ in m.v]
    out.append(m.facing(c - nn * 5).bind("LeftPauldron"))
    return out


def reef():
    """Her left shoulder: a shell the size of a shield, and the coral that has taken it."""
    out = []
    sh = scallop(23, 8, 0.36)
    # hinge at the neck, the fan falls over the shoulder; `bulge` points up and out
    x = V((math.cos(rad(24)), 0, -math.sin(rad(24))))
    n = V((math.sin(rad(24)), 0, math.cos(rad(24))))
    o = P(14.5, 1.5, 171.0)
    sh.map(lambda v: o + x * v.z + V((0, 1, 0)) * v.x + n * (-v.y))
    sh = sh.outward()
    # it wraps around the arm: the sides bend down
    sh.map(lambda v: v - n * (abs(v.y - 1.5) ** 2 * 0.026))
    tree = sh.copy().bvh()
    out.append(sh.bind("LeftPauldron"))
    under = S.lame(P(18, 1.5, 163), V((math.cos(rad(38)), 0, -math.sin(rad(38)))), (0.6, 0, 0.8), [(7, 11.2), (16, 12.4), (24, 11.4)], (-98, 98), 6, (I, ID), 1.5, 0, 2.8, 1.8, 1.1, ridge=1.0, rim_col=B)
    out.append(under.bind(lambda q: {"LeftPauldron": 0.6, "LeftArm": 0.4}))
    for p_, d, l, rr, dep, seed in ((P(27, 2, 172), (0.45, -0.05, 1), 12.0, 3.9, 3, 5), (P(33, -8, 167), (0.8, -0.55, 0.7), 8.0, 2.8, 2, 14), (P(32, 11, 167), (0.75, 0.6, 0.7), 8.0, 2.8, 2, 27), (P(20, -6, 172), (0.0, -0.35, 1), 5.5, 2.0, 1, 40)):
        hit, *_ = tree.find_nearest(p_)
        out.append(coral(hit - V(d).normalized() * 1.0, V(d), l, rr, dep, seed, 31).bind("LeftPauldron"))
    out.append(cluster(tree, P(24, -4, 230), (0, 0, -1), [(0, 0, 2.3), (4.2, 2.2, 1.6), (-3.6, 3.0, 1.7), (2.2, -4.2, 1.5), (-2.4, -3.8, 1.2), (6.4, -1.4, 1.2), (-6.0, -0.8, 1.1), (9.6, 3.0, 1.4), (8.6, -5.2, 1.1), (0.8, 6.0, 1.2)], seed=71).bind("LeftPauldron"))
    # a starfish holds on in front
    c, nn, *_ = tree.find_nearest(P(24, -14, 164))
    nn = nn if nn.dot(c - P(20, 1, 155)) > 0 else -nn
    s_ = nn.orthogonal().normalized()
    t_ = nn.cross(s_)
    m = Mesh()
    m.v = [c + nn * 0.4 + (s_ * math.cos(TAU * i / 10) + t_ * math.sin(TAU * i / 10)) * (5.4 if i % 2 == 0 else 2.1) for i in range(10)] + [c + nn * 1.9]
    for i in range(10):
        m.add_face((i, (i + 1) % 10, 10), ("#e0a05a", "#c9803f")[i % 2], "stone")
    m.w = [{} for _ in m.v]
    out.append(m.facing(c - nn * 5).bind("LeftPauldron"))
    return out


# ------------------------------------------------------------------ the wheel
GONE = (1, 2)     # spokes that broke off, counted clockwise from the top (seen from the front)
SPOKES = 10


def wheel():
    """The helm of her flagship. A piece is missing; nobody has steered it since."""
    out = []
    o = HUB
    dir_ = lambda a: V((math.sin(a), 0, math.cos(a)))
    # rim of timber and a brass band let into it, both open where it broke
    n = 17
    a0, a1 = TAU * (GONE[1] + 0.5) / SPOKES, TAU * (GONE[0] - 0.5) / SPOKES + TAU
    step = lambda i: a0 + (a1 - a0) * i / n
    sec = lambda i, x, y: [o + dir_(step(i)) * (WHEEL_R + u) + V((0, v, 0)) for u, v in ((-x, -y), (x, -y), (x, y), (-x, y))]
    m = loft([sec(i, 4.0, 2.1) for i in range(n + 1)], WOOD, "wood", cols=[(WOOD, WOODL, WOODD, WOOD, WOODL)[i % 5] for i in range(n)], jit=0.10)
    out.append(m.outward().bevel(0.35, 1, angle=50, edge_light=0.32, edge_to="#e0c4a0", convex=True, recalc=False))
    m = loft([sec(i + (0.12 if i == 0 else -0.12 if i == n else 0), 1.5, 2.9) for i in range(n + 1)], B, "gold", cols=[(B, BL, BD)[i % 3] for i in range(n)], jit=0.05)
    out.append(aged(m.outward().bevel(0.14, 1, angle=50, edge_light=0.45, edge_to=WARM, convex=True, recalc=False), 2, 0.12))
    # splintered ends
    rnd = random.Random(2)
    for a, s in ((TAU * (GONE[0] - 0.5) / SPOKES, 1), (TAU * (GONE[1] + 0.5) / SPOKES, -1)):
        d, t = dir_(a), dir_(a + math.pi / 2) * s
        for k in range(4):
            q = o + d * (WHEEL_R - 2.6 + 1.7 * k) + V((0, rnd.uniform(-1, 1), 0))
            out.append(tube([q - t * 1.0, q + t * rnd.uniform(3.0, 7.0) + d * rnd.uniform(-0.6, 0.6)], [1.25, 0.1], 4, (WOODL, "#a97f5c")[k % 2], "wood", jit=0.1))
    # spokes, turned like balusters, with handles beyond the rim
    prof = [(6.5, 2.2), (11, 2.8), (14, 1.7), (24, 2.7), (33, 1.8), (WHEEL_R - 3.5, 2.4), (WHEEL_R + 3.5, 2.3), (WHEEL_R + 5.0, 1.5), (WHEEL_R + 8.5, 2.6), (WHEEL_R + 13.0, 2.2), (WHEEL_R + 14.6, 1.0)]
    for i in range(SPOKES):
        a = TAU * i / SPOKES
        d = dir_(a)
        cut = {1: 25.0, 2: 12.0}.get(i)
        pr = [q for q in prof if not cut or q[0] < cut]
        n = 6
        s_ = dir_(a + math.pi / 2)
        rg = lambda z, rr: [o + d * z + (s_ * math.cos(TAU * (j + 0.5) / n) + V((0, 1, 0)) * math.sin(TAU * (j + 0.5) / n)) * rr for j in range(n)]
        rs = [rg(z, rr) for z, rr in pr]
        cols = [(WOODL, WOOD, WOODL, WOOD, WOODD, WOOD, B, WOODL, WOODL, WOOD)[k] for k in range(len(pr) - 1)]
        m = loft(rs, WOOD, "wood", cols=cols, jit=0.06)
        for f in range(len(m.f)):
            if f // n == 6 and not cut:
                m.mat[f] = "gold"
        out.append(m.outward())
        if cut:
            for k in range(3):
                q = o + d * (pr[-1][0] - 0.6) + (s_ * math.cos(k * 2.1) + V((0, 1, 0)) * math.sin(k * 2.1)) * 1.0
                out.append(tube([q, q + d * rnd.uniform(3, 7) + s_ * rnd.uniform(-1, 1)], [1.1, 0.1], 4, "#a97f5c", "wood", jit=0.1))
    # hub
    hub = lambda rr, y, n=10: [o + dir_(TAU * (i + 0.5) / n) * rr + V((0, y, 0)) for i in range(n)]
    out.append(S.edges(loft([hub(8.6, 3.2), hub(9.4, 1.9), hub(9.4, -1.9), hub(8.6, -3.2)], WOOD, "wood", cols=[WOODD, WOOD, WOODL], jit=0.06), 0.3, 0.3, 20, "#e0c4a0"))
    out.append(S.golden(loft([hub(7.2, 2.6), hub(7.4, 4.4), hub(5.2, 5.2), hub(4.0, 6.6), hub(1.6, 7.4)], G, "gold", cap=(False, True), cols=[GD, GL, G, GL], jit=0.04), 0.14))
    # growth: barnacles and a small coral where the rim is broken
    tree = merge(out).bvh()
    a = TAU * 7.4 / SPOKES
    out.append(cluster(tree, o + dir_(a) * WHEEL_R + V((0, -40, 0)), (0, 1, 0), [(0, 0, 1.7), (2.6, 1.2, 1.2), (-2.2, 1.8, 1.3), (1.0, -2.8, 1.1), (-3.0, -2.2, 1.0)], seed=83))
    out.append(cluster(tree, o + dir_(a) * WHEEL_R + V((0, 60, 0)), (0, -1, 0), [(0, 0, 1.8), (3.0, 1.0, 1.2), (-2.6, 1.8, 1.4), (-0.6, -3.0, 1.1)], seed=90))
    q = o + dir_(TAU * 2.62 / SPOKES) * (WHEEL_R + 2)
    out.append(coral(q, V((0.5, -0.1, 0.9)), 7.5, 2.4, 2, 51, 34))
    out = [m.bind("Wheel") for m in out]
    # bracket on her back that carries it
    y0 = 13.0
    for s in (1, -1):
        out.append(S.beam(P(s * 7.5, y0, 160), P(0, HUB.y - 3.4, HUB.z), 1.5, 1.7, (ID, I), up=(1, 0, 0), edge="#b9ccd2").paint(mat="metal").bind("Chest"))
    out.append(S.beam(P(0, y0 - 1, 142), P(0, HUB.y - 3.4, HUB.z), 1.5, 1.7, (ID, I), up=(1, 0, 0), edge="#b9ccd2").paint(mat="metal").bind("Chest"))
    out.append(S.golden(loft([[P(rr * math.sin(TAU * (i + 0.5) / 8), y, HUB.z + rr * math.cos(TAU * (i + 0.5) / 8)) for i in range(8)] for rr, y in ((5.0, HUB.y - 2.6), (5.0, HUB.y - 4.4), (3.0, HUB.y - 5.4))], B, "gold", cols=[BD, B], jit=0.04), 0.14).bind("Chest"))
    return out


def net(r):
    """A tatter of net that never let go of the wheel."""
    out = []
    w = r.along(["Net1", "Net2"], 5)
    a, b, c = r.head["Net1"], r.head["Net2"], r.tail["Net2"]
    pt = lambda u, v: (a.lerp(b, v * 2) if v < 0.5 else b.lerp(c, v * 2 - 1)) + V((u * (2.0 + 9.5 * v ** 0.7), 1.2 * abs(u), -1.5 * (1 - abs(u))))
    cord = "#77725a"
    nu, nv = 4, 6
    P_ = {}
    for i in range(nv + 1):
        for j in range(nu + 1):
            P_[i, j] = pt(-1 + 2 * (j + (0.5 if i % 2 else 0)) / nu, i / nv)
    gone = {(5, 0), (4, 3), (5, 3), (5, 1)}
    for i in range(nv):
        for j in range(nu):
            if (i, j) in gone:
                continue
            for q in ((i + 1, j), (i + 1, j + (1 if i % 2 else -1))):
                if q in P_:
                    out.append(tube([P_[i, j], P_[q]], 0.5, 3, cord, "cloth", jit=0.08).bind(w))
    out.append(S.golden(ico(1.7, 1, R_, "wood"), 0.08, 0.2, 40).move(P_[4, 1]).bind(w))
    out.append(S.golden(ico(1.5, 1, RL, "wood"), 0.08, 0.2, 40).move(P_[6, 2]).bind(w))
    return out


# ------------------------------------------------------------------ the anchor
def anchor():
    out = []

    def put(m, bone="Weapon"):
        return onto(ARM, m, bone)
    # shank: a square bar that swells towards the crown
    sq = lambda s, a, c_=0.55: [V((s, x * a, y * a * 0.92)) for x, y in ((-c_, -1), (c_, -1), (1, -c_), (1, c_), (c_, 1), (-c_, 1), (-1, c_), (-1, -c_))]
    m = loft([sq(-59, 2.8), sq(-54, 3.8), sq(-37, 3.8), sq(-31, 2.8), sq(39, 3.0), sq(44, 4.6), sq(60, 5.0), sq(75, 5.4), sq(CROWN - 9, 6.0), sq(CROWN - 2, 7.0)], I, "metal", cols=[RIM, I, RIM, ID, RIM, I, IL, I, IL], jit=0.05)
    mottle(m, (I, IL, ID, I, IL, RUST), 3, where=lambda c, n: abs(c.x) > 34)
    out.append(put(S.solid(m, 0.35, 0.45, 20)))
    # grip: tarred rope and leather
    out.append(put(S.winding(-29, -8, 3.5, 3.4, ("#8a7a58", "#5a4d36"), slant=0.9)))
    out.append(put(S.winding(-8, 14, 3.5, 4.0, ("#54382e", "#2f1f1a"))))
    out.append(put(S.winding(14, 38, 3.6, 3.4, ("#8a7a58", "#5a4d36"), slant=0.9)))
    # arms: one bow of iron through the crown
    arc = lambda th, dr=0.0: V((ARC_C + (ARC_R + dr) * math.cos(rad(th)), (ARC_R + dr) * math.sin(rad(th)), 0))
    rs = []
    for th in (-68, -58, -44, -28, -12, 0, 12, 28, 44, 58, 68):
        k = 1 - (abs(th) / 68) ** 1.6
        hr, hf = 3.2 + 5.2 * k, 2.8 + 4.2 * k
        d = V((math.cos(rad(th)), math.sin(rad(th)), 0))
        c0 = arc(th)
        rs.append([c0 + d * x * hr + V((0, 0, y * hf)) for x, y in ((-0.5, -1), (0.55, -1), (1, -0.35), (1, 0.35), (0.55, 1), (-0.5, 1), (-1, 0.35), (-1, -0.35))])
    m = loft(rs, I, "metal", jit=0.05)
    mottle(m, (I, IL, ID, I, I, RUST), 8)
    out.append(put(S.solid(m, 0.35, 0.5, 18)))
    # crown: ends in a point
    tip_ = loft([[V((CROWN + 6.0, x * 9.0, y * 5.4)) for x, y in ((-1, -0.4), (-0.4, -1), (0.4, -1), (1, -0.4), (1, 0.4), (0.4, 1), (-0.4, 1), (-1, 0.4))], [V((CROWN + 15.0, x * 0.5, y * 0.4)) for x, y in ((-1, -0.4), (-0.4, -1), (0.4, -1), (1, -0.4), (1, 0.4), (0.4, 1), (-0.4, 1), (-1, 0.4))]], IL, "metal", jit=0.05)
    out.append(put(S.solid(tip_, 0.3, 0.55, 18)))
    # flukes: spades on the inside of the arms, their bills beyond the ends
    for s in (1, -1):
        def fl(th, dr, f):
            q = arc(th, dr)
            return V((q.x, q.y * s, f))
        q = dict(b=fl(84, 0.5, 0), a1=fl(64, -4.0, 13.5), a2=fl(64, -4.0, -13.5), c1=fl(44, -5.0, 9.0), c2=fl(44, -5.0, -9.0), m=fl(62, -7.4, 0), e=fl(39, -5.8, 0))
        sheet = facets(q, [("b a1 m", IL), ("a1 c1 e m", I), ("e c2 a2 m", ID), ("a2 b m", IL)], "metal", 0.04)
        sheet.facing(fl(62, 30, 0))
        out.append(put(S.finish(sheet, 2.4, 0.3, 0.6, 12, RIM, ID, golden=False)))
        # sharpened bill in old brass
        cl = loft([[arc_ for arc_ in (fl(70, 2.2, 2.4), fl(70, 2.2, -2.4), fl(70, -4.4, -2.4), fl(70, -4.4, 2.4))], [arc_ for arc_ in (fl(76, 2.0, 1.8), fl(76, 2.0, -1.8), fl(76, -2.6, -1.8), fl(76, -2.6, 1.8))], [fl(88, 0.4, 0.15), fl(88, 0.4, -0.15), fl(88, 0.1, -0.15), fl(88, 0.1, 0.15)]], IL, "metal", jit=0.04)
        out.append(put(S.solid(cl, 0.25, 0.6, 18)))
    # stock: a beam of oak through the shank, banded with iron
    st = STOCK_S
    for s in (1, -1):
        bx = lambda f, a: [V((st + x * a, y * a, s * f)) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        m = loft([bx(1.0, 5.2), bx(10, 5.2), bx(31, 3.7), bx(32.4, 2.8)], WOOD, "wood", cols=[WOOD, WOODL, WOODD], jit=0.08)
        out.append(put(S.edges(m.outward(), 0.35, 0.35, 24, "#e0c4a0")))
        for f, a in ((7.5, 5.4), (20, 4.7), (28, 4.1)):
            m = loft([bx(f - 1.4, a - 0.4), bx(f - 1.1, a + 0.5), bx(f + 1.1, a + 0.4), bx(f + 1.4, a - 0.4)], B if f == 7.5 else I, "gold" if f == 7.5 else "metal", cols=[RIM, B if f == 7.5 else I, RIM], cap=(False, False), jit=0.04)
            out.append(put(m))
    # ring
    rs = []
    for i in range(12):
        a = TAU * i / 12
        d = V((math.cos(a), 0, math.sin(a)))
        q = V((RING_S - 6.0, 0, 0)) + d * 7.6
        rs.append([q + d * 1.3, q + V((0, 1.3, 0)), q - d * 1.3, q - V((0, 1.3, 0))])
    out.append(put(S.solid(loft(rs, IL, "metal", closed=True, jit=0.06), 0.2, 0.45, 20)))
    # what the sea left on it
    tree = merge([m_ for m_ in out]).bvh()
    side = (W(0, 0, 1) - W(0, 0, 0)).normalized()
    for s in (1, -1):
        out.append(cluster(tree, W(CROWN - 1, 8 * s, 0) + side * 50 * s, -side * s, [(0, 0, 2.1), (3.4, 1.4, 1.4), (-3.0, 2.0, 1.5), (1.6, -3.4, 1.3), (-2.6, -2.8, 1.1), (6.2, -0.6, 1.1), (-6.4, 0.2, 1.2), (4.4, 4.6, 1.0)], seed=101 + s).bind("Weapon"))
    c0 = arc(-40, 2.0)
    out.append(put(coral(V((c0.x, c0.y, 3.0)), V((0.3, -0.7, 0.7)), 6.5, 2.3, 2, 77, 34)))
    # weed wound around the arm of the anchor
    for th, l in ((24, 15), (33, 11), (-22, 13)):
        q = arc(th, -4)
        line = [q + V((0, 0, 3.6)), q + V((-3, 1.5, 4.8)), q + V((-l * 0.6, 0, 5.4)), q + V((-l, 2, 5.2))]
        rows = [[p_ + V((0, -k, 0)), p_ + V((0, 0, 0.6)), p_ + V((0, k, 0))] for p_, k in zip(line, (1.6, 1.9, 1.5, 0.3))]
        m = grid(rows, lambda i, j: (KELP, KELPL)[(i + j) % 2], "foliage", 0.06).facing(q + V((0, 0, -20)))
        out.append(put(S.finish(m, 0.4, 0.1, 0.3, 12, KELPD, KELPD, "#d3e6a8", golden=False)))
    return out


def chain():
    """Pieces of the anchor chain. They hide in her fist until she throws."""
    out = []
    for i in range(LINKS):
        m = links([(0, 0, -1.6), (0, 0, LINK_L + 1.0)], 5.2, 1.5, (IL, I), 3)
        c = P(0, 0, 4 + i)
        out.append(m.move(c).bind(f"Link{i+1}"))
    return out


def meshes(r):
    left = [*tails(r)]
    return [*head(r), *torso(r), *left, *[m.mirrored() for m in left], *leg(r, True), *[m.mirrored() for m in leg(r, False)],
            *arm(r, True), *[m.mirrored() for m in arm(r, False)], coil_arm().mirrored(), *[m.mirrored() for m in epaulette()], *reef(), *wheel(), *net(r), *anchor(), *chain()]


# ------------------------------------------------------------------ posing
BASE = {**CHANNELS, **dict(
    hips=(0.015, 0.0, -0.035), hipr=(1, -2, 9), spine=(-1, 2, -3), chest=(-3, 1, -4), look=(-2, 3, 0),
    lf=(0.055, -0.13, 0, 0, 16), rf=(0.075, 0.12, 0, 0, 30),
    at=(-0.56, -0.17, 0.13), world=1, blade=(-24, -79), edge=88, slide=-0.10, both=0, gap=-0.30,
    lh=(0.30, -0.10, 0.06), lfin=(-60, -30), lpalm=(-100, -20), lhand=(0.0, 0.35),
    polr=(-0.8, 0.55, -0.3), poll=(0.95, 0.35, -0.1),
    helm=0,                     # the wheel, degrees
    hatch=0,                    # 1 = the porthole stands open
    swell=1.0, roll=0,          # size of the sea in her chest, extra tilt
    core=1, eyes=1,
    chain=0,                    # 1 = the chain runs from her fist to the ring of the anchor
    sag=0.0,                    # how far it hangs through, metres
)}
STAND = BASE["at"]


class Admiral(Fighter):
    def clip(self, name, length, pose_at, loop=False, **kw):
        return super().clip(name, length, lambda t: {**pose_at(t), "length": length}, loop, **kw)


BONES = rig()
BONES.scaled(K)
F = Admiral(BONES, **ARM.fighter(K), one_edge=False, grip_curl=(68, 82, 62, 0.0))


def dress(p, c, t):
    r, L = p.rig, c["length"]
    for sd, s in SIDES:
        sw = F.swing(p, sd)
        p.q[f"{sd}Pauldron"] = Quaternion().slerp(sw, 0.42)
        p.q[f"{sd}Knee"] = Quaternion().slerp(p.q[f"{sd}Leg"], 0.48)
        bend = min(math.degrees(p.q[f"{sd}Leg"].angle), 100) / 100
        p.t[f"{sd}Knee"] = p.q[f"{sd}Knee"] @ V((0, 0.03 * bend, 0))
        fwd, out = F.thigh(p, sd)
        p.rot(f"{sd}SkirtFront1", x=-max(fwd, 0) * 0.55, y=-s * max(out, 0) * 0.5)
        p.rot(f"{sd}SkirtSide1", x=-fwd * 0.15, y=-s * max(out, 0) * 0.7)
        p.rot(f"{sd}SkirtBack1", x=max(-fwd, 0) * 0.45, y=-s * max(out, 0) * 0.3)
    G_, H = p.world()
    # the wheel turns on its hub; the net hangs from it
    p.q["Wheel"] = turn((0, 1, 0), c["helm"])
    F.plumb(p, ["Net1"], 1.0)
    # the sea keeps its level, whatever she does
    d = G_["Chest"].inverted() @ V((0, 0, 1))
    tilt = clamp(math.degrees(math.atan2(d.x, d.z)), -70, 70) + c["roll"]
    a = TAU * max(round(L * 0.45), 1) * t / L
    p.q["SeaBack"] = turn((0, 1, 0), tilt + 5 * math.sin(a))
    p.q["SeaFront"] = turn((0, 1, 0), tilt + 7 * math.sin(a + 2.2))
    for b in ("SeaBack", "SeaFront"):
        p.scale(b, max(c["swell"], 0.001))
    f = TAU * max(round(L * 0.28), 1) * t / L
    p.t["Fish"] = V((0.038 * math.sin(f), 0, 0.006 * math.sin(2 * f)))
    way = clamp(4 * math.cos(f), -1, 1)
    p.scale("Fish", max(abs(way), 0.05) * (1 if way > 0 else -1) * max(c["swell"], 0.001), max(c["swell"], 0.001), max(c["swell"], 0.001))
    p.q["Hatch"] = turn((0, 0, 1), 128 * c["hatch"])
    p.scale("Core", max(c["core"], 0.001))
    p.scale("Eyes", max(c["eyes"], 0.001))
    # chain: from the fist to the ring, paid out piece by piece
    ring_ = H["Weapon"] + G_["Weapon"] @ (r.head["WeaponRing"] - r.head["Weapon"])
    fist = H["RightHand"] + G_["RightHand"] @ F.palm_at[-1]
    k = c["chain"]
    way_ = ring_ - fist
    dist = way_.length
    curve = lambda u: fist.lerp(ring_, u) + V((0, 0, -4 * u * (1 - u) * c["sag"]))
    n = 40
    path = [curve(i / n) for i in range(n + 1)]
    acc = [0.0]
    for a_, b_ in zip(path, path[1:]):
        acc.append(acc[-1] + (b_ - a_).length)
    total = acc[-1]

    def along_(d_):
        d_ = clamp(d_, 0, total)
        i = next((j for j in range(n) if acc[j + 1] >= d_), n - 1)
        return path[i].lerp(path[i + 1], (d_ - acc[i]) / max(acc[i + 1] - acc[i], 1e-6))
    step = LINK_L * K
    last = Quaternion()
    x, y, z, wr = c["root"]
    qr = euler(z=wr)
    for i in range(LINKS):
        # counted from the ring; the last one is just leaving the fist
        far, near = total - i * step, total - (i + 1) * step
        size = clamp(far / step, 0, 1) * k
        a_, b_ = along_(max(near, 0)), along_(far)
        v = b_ - a_
        q = V((0, 0, 1)).rotation_difference(v if v.length > 1e-4 else V((0, 0, 1)))
        b = f"Link{i+1}"
        if size < 0.02 or dist < 0.05:
            p.t[b] = fist - r.head[b]
            p.scale(b, 0.001)
            continue
        p.q[b] = q
        p.t[b] = a_ - r.head[b]
        p.scale(b, min(1, size * 1.6), min(1, size * 1.6), max(v.length / step, 0.001))


F.dress = dress
LAG = dict(hips=-0.03, hipr=-0.03, spine=-0.01, at=0.01, blade=0.02)


def action(name, L, lag=LAG, base=None, end=None):
    return Score(base or BASE, L, lag=lag, end=end or BASE)


def apose():
    return F.apose(((-0.98, -0.02, 1.16), (0, 0, -1), (1, 0, 0)), hide=[f"Link{i+1}" for i in range(LINKS)])


def idle():
    """She stands on a deck that is no longer there."""
    L = 5.0

    def at(t):
        a = TAU * t / L
        return add(BASE, hips=(0.022 * math.sin(a), 0.004 * math.cos(a), 0.006 * math.sin(2 * a - 0.5)), hipr=(0.8 * math.sin(2 * a), 2.0 * math.sin(a), 1.5 * math.sin(a - 0.3)),
                   spine=(0.8 * math.sin(2 * a), -1.6 * math.sin(a), 0), chest=(-1.8 * math.sin(2 * a - 0.3), -1.4 * math.sin(a), 0.8 * math.sin(a - 0.5)), look=(8 * math.sin(a - 1.0), 1.4 * math.sin(2 * a - 0.9), 1.4 * math.sin(a)),
                   lh=(0.010 * math.sin(a), 0, 0.006 * math.sin(2 * a)), helm=9 * math.sin(a - 0.6), roll=4 * math.sin(a - 1.2))
    return F.clip("Idle", L, at, loop=True)


def walk():
    """The deck still rolls under her. The anchor hangs at her side and swings with every sea."""
    L = 1.44

    def at(t):
        a = TAU * t / L
        c = add(BASE, hips=(0.052 * math.sin(a) - 0.015, -0.02, 0.028 - 0.026 * math.cos(2 * a + 0.4)), hipr=(2, 5.0 * math.sin(a) + 2, -9 + 9 * math.cos(a)),
                spine=(2 + 1.0 * math.cos(2 * a), -4.5 * math.sin(a) + 1, 3 - 5 * math.cos(a)), chest=(2 + 1.4 * math.cos(2 * a - 0.4), -4.0 * math.sin(a - 0.2) + 3, 4 - 7 * math.cos(a - 0.3)),
                look=(2, -1 + 1.2 * math.cos(2 * a - 0.8), 2.4 * math.sin(a)), helm=14 * math.sin(a - 0.7), roll=7 * math.sin(a - 0.9))
        for k, ph in (("lf", t / L), ("rf", t / L + 0.5)):
            y, z, pit = gait(ph, WALK, 0.98, 1.0)
            c[k] = (0.045, y, z, pit, 13)
        sw = math.sin(a - 0.5)
        c["world"], c["slide"] = 0, 0.32
        c["at"] = (-0.47 - 0.012 * math.sin(a), 0.0 + 0.03 * math.cos(a - 0.4), -0.018 + 0.012 * math.cos(2 * a - 0.9) + 0.03 * math.sin(a))
        c["blade"], c["edge"] = (2 + 5 * sw, -15 + 5.0 * math.sin(a - 1.1)), 8 + 5 * math.sin(a - 0.9)
        c["polr"] = (-0.9, 0.5, 0.1)
        s2 = math.cos(a - 0.35)
        c["lh"] = (0.47 + 0.02 * s2, -0.05 + 0.22 * s2, -0.10 - 0.02 * abs(s2))
        c["lfin"], c["lpalm"], c["lhand"], c["poll"] = (6, -62 + 16 * s2), (-90, -6), (0.1, 0.35), (0.8, 0.6, -0.1)
        return c
    return F.clip("Walk", L, at, loop=True, wind=lambda t: (0, 2.4, 0.2))


def ram(u):
    a = TAU * u
    c = dict(BASE, hips=(0.022 * math.sin(a), -0.04, -0.12 + 0.055 * math.sin(2 * a - 1.0)), hipr=(14, -4 * math.sin(a), 10 * math.cos(a) - 16),
             spine=(6, 3 * math.sin(a), -6 * math.cos(a) - 4), chest=(4 + 2.4 * math.cos(2 * a), 2 * math.sin(a), -8 * math.cos(a - 0.2) - 6), look=(0, 2 - 1.8 * math.cos(2 * a - 0.5), 0),
             world=0, both=1, slide=-0.14, gap=0.36, at=(-0.36, -0.10 + 0.03 * math.cos(a - 0.3), 0.10 + 0.025 * math.cos(2 * a - 1.0)), blade=(14 + 3 * math.sin(a - 0.4), 2 + 4 * math.cos(2 * a - 1.4)), edge=74 + 5 * math.sin(a),
             polr=(-0.8, 0.6, 0.1), poll=(0.75, -0.1, -0.7), helm=22 * math.sin(a), roll=14 * math.sin(a - 0.6))
    for k, ph in (("lf", u), ("rf", u + 0.5)):
        y, z, pit = gait(ph, RUN)
        c[k] = (0.02, y, z, pit, 6)
    return c


def charge():
    """Boarding: the anchor in front of her like a ram, the coat a sail behind her."""
    L = 0.66
    return F.clip("Charge", L, lambda t: ram(t / L), loop=True, wind=lambda t: (0.6 * math.sin(TAU * t / 0.33), 10.0, 1.4 + 1.2 * math.sin(TAU * t / 0.165)))


def retreat():
    """Back to her place: the wave takes her along."""
    L = 1.35
    s = action("Retreat", L)
    k = s.key
    k(0.22, hips=(0, 0.02, -0.20), hipr=(12, 0, 6), spine=(8, 0, 0), chest=(8, 0, -2), look=(0, 0, 0), world=0, at=(-0.50, -0.26, 0.10), blade=(-40, -44), slide=0.0, lh=(0.50, -0.24, -0.02), lfin=(-20, -40), lhand=(0.2, 0.4))
    k(0.22, root=(0, 0, 0, 0), rest=True).key(0.36, root=(0, 0, 0.18, 0)).key(0.53, root=(0, 0, 0.30, 0)).key(0.70, root=(0, 0, 0.14, 0)).key(0.78, root=(0, 0, 0, 0), rest=True)
    k(0.48, hips=(0, 0, 0.0), hipr=(-9, 0, 4), spine=(-5, 0, 0), chest=(-6, 0, 0), look=(0, 10, 0), at=(-0.60, -0.28, 0.16), blade=(-50, -20), lh=(0.62, -0.10, 0.34), lfin=(60, 0), lpalm=(-20, -60), lhand=(0.7, 0))
    k(0.86, hips=(0, 0.02, -0.28), hipr=(15, 0, 9), spine=(10, 0, -3), chest=(9, 0, -4), look=(0, -2, 0), at=(-0.62, -0.26, 0.14), blade=(-34, -46), lh=(0.56, -0.24, 0.06), lfin=(20, -30), lpalm=(-70, -30), lhand=(0.3, 0.3))
    k(1.08, at=tuple(V(STAND) + V((0, 0, 0.05))), blade=(-26, -74), world=1, slide=-0.08)
    k(0.20, lf=(0.055, -0.13, 0, 8, 16), rf=(0.075, 0.12, 0, 6, 30)).key(0.34, lf=(0.05, -0.16, 0.0, 38, 12), rf=(0.06, 0.10, 0.0, 40, 22))
    k(0.53, lf=(0.05, -0.32, 0.14, 6, 10), rf=(0.05, 0.12, 0.12, 40, 18)).key(0.70, lf=(0.06, -0.22, 0.04, -12, 14), rf=(0.08, 0.16, 0.03, 16, 26)).key(0.78, lf=(0.07, -0.16, 0, 0, 18), rf=(0.09, 0.15, 0, 0, 32))
    s.home()
    return F.scored("Retreat", s, follow=False, wind=lambda t: (0, -8.0 * smooth((t - 0.2) / 0.1) * (1 - smooth((t - 0.62) / 0.2)), 1.0))


TWO = dict(both=1, world=0, slide=0.0, gap=-0.25)
HIGH = dict(polr=(-0.75, -0.35, 0.35), poll=(0.7, -0.7, 0.1))
FRONT = dict(polr=(-0.8, 0.1, -0.5), poll=(0.8, 0.1, -0.5))


def anchor_blow():
    """I. Ankerhieb: one full turn with the anchor at arm's length, as if she would throw it."""
    L = 2.5
    s = action("AnchorBlow", L)
    k = s.key
    k(0.08, both=0, world=1, slide=-0.10, edge=88).key(0.34, **TWO)
    k(0.16, lh=(0.16, -0.40, 0.12), lfin=(-60, 0), lpalm=(-120, 0), lhand=(0.3, 0.3)).key(0.34, lh=(-0.16, -0.36, 0.20), lfin=(-60, 0), lpalm=(-150, 0), lhand=(0, 0.8)).key(1.72, lh=(-0.10, -0.40, 0.16), lfin=(-50, 0), lpalm=(-140, 0), lhand=(0, 0.8))
    # drags it round behind her, low
    k(0.30, hips=(0.0, 0.02, -0.16), hipr=(9, 0, -14), spine=(8, 0, -6), chest=(7, 0, -8), look=(6, 4, 0), at=(-0.46, -0.24, 0.12), blade=(-60, -46))
    k(0.52, hips=(0.03, 0.05, -0.17), hipr=(4, 3, -34), spine=(4, 0, -12), chest=(3, 0, -14), look=(-8, 2, 0), at=(-0.46, -0.16, 0.10), blade=(-128, -26), polr=(-0.8, 0.5, 0.1), poll=(0.4, -0.4, -0.8))
    # and lets herself be carried around by it
    k(0.70, hips=(0.03, 0.06, -0.13), hipr=(-4, 2, -10), spine=(-3, 0, -6), chest=(-4, 0, -10), look=(16, 0, 0), at=(-0.30, -0.37, 0.12), blade=(-76, -10), **FRONT)
    k(0.98, hips=(0.03, 0.07, -0.11), hipr=(-8, 0, -6), spine=(-5, 0, -4), chest=(-6, 0, -8), look=(24, 0, 0), at=(-0.22, -0.43, 0.14), blade=(-48, 2), **FRONT)
    k(1.14, hips=(0.02, -0.02, -0.17), hipr=(4, 0, 4), spine=(4, 0, 2), chest=(5, 0, 0), look=(2, 2, 0), at=(-0.10, -0.64, 0.22), blade=(-12, 4), **FRONT)
    k(1.23, hips=(0.03, -0.08, -0.22), hipr=(9, 0, 14), spine=(7, 0, 7), chest=(8, 0, 6), at=(0.06, -0.62, 0.20), blade=(28, -4), **FRONT)
    k(1.36, hips=(0.04, -0.10, -0.31), hipr=(13, 0, 28), spine=(9, 0, 12), chest=(9, 0, 13), look=(4, 4, 0), at=(0.26, -0.52, 0.08), blade=(66, -31), polr=(-0.6, -0.1, -0.8), poll=(0.8, 0.45, -0.3))
    k(1.44, hips=(0.04, -0.10, -0.33), hipr=(14, 0, 30), spine=(10, 0, 13), chest=(9, 0, 14), at=(0.27, -0.50, 0.03), blade=(72, -37), polr=(-0.6, -0.1, -0.8), poll=(0.8, 0.45, -0.3))
    k(1.66, hips=(0.04, -0.09, -0.30), hipr=(12, 0, 27), spine=(8, 0, 11), chest=(7, 0, 11), look=(0, 0, 0), at=(0.26, -0.50, 0.05), blade=(70, -38), polr=(-0.6, -0.1, -0.8), poll=(0.8, 0.45, -0.3))
    # weighs the anchor
    k(1.60, both=1, world=0, slide=0.0).key(1.88, both=0).key(2.12, slide=-0.10).key(2.16, world=1)
    k(1.92, hips=(0.02, -0.02, -0.18), hipr=(6, 0, 14), spine=(5, 0, 2), chest=(3, 0, 0), look=(-2, 0, 0), at=(-0.16, -0.50, 0.24), blade=(24, -62), lh=(0.40, -0.32, 0.10), lfin=(-30, -20), lpalm=(-100, 0), lhand=(0.2, 0.4), **{"polr": (-0.8, 0.3, -0.3)})
    k(2.20, at=tuple(V(STAND) + V((0.02, -0.02, 0.05))), blade=(-20, -73), hips=(0.01, 0, -0.07))
    # one full turn on her left heel
    k(0.50, root=(0, 0, 0, 0), rest=True).key(0.62, root=(0.02, -0.04, 0, 22)).key(0.78, root=(0.04, -0.14, 0, 112)).key(0.94, root=(0.03, -0.26, 0, 226)).key(1.08, root=(0, -0.36, 0, 322)).key(1.20, root=(0, -0.40, 0, 360), rest=True).key(1.72, root=(0, -0.40, 0, 360), rest=True).key(2.16, root=(0, 0, 0, 360), rest=True).key(L, root=(0, 0, 0, 360))
    k(0.30, lf=(0.07, -0.14, 0, 0, 18), rf=(0.10, 0.14, 0, 0, 34)).key(0.52, lf=(0.05, -0.14, 0, 0, 10), rf=(0.12, 0.16, 0, 6, 34))
    k(0.66, lf=(-0.04, -0.06, 0, 0, 14), rf=(0.12, 0.10, 0.04, 34, 24)).key(0.82, lf=(-0.09, 0.02, 0, -5, 18), rf=(0.10, -0.06, 0.13, 20, 14)).key(0.98, lf=(-0.07, 0.04, 0, 10, 14), rf=(0.09, -0.02, 0.10, 14, 20)).key(1.10, lf=(0.02, -0.16, 0.08, -4, 14), rf=(0.10, 0.14, 0, 0, 30)).key(1.21, lf=(0.07, -0.40, 0, 0, 12), rf=(0.10, 0.22, 0, 14, 30))
    k(1.70, lf=(0.07, -0.40, 0, 0, 12), rf=(0.10, 0.22, 0, 22, 28)).key(1.92, lf=(0.06, -0.24, 0.05, 6, 14), rf=(0.09, 0.04, 0, 20, 28)).key(2.12, lf=(0.055, -0.13, 0, 0, 16), rf=(0.08, 0.02, 0.05, 14, 30)).home(2.28, "rf", "lf")
    k(0.5, helm=0).key(1.05, helm=-150).key(1.5, helm=-190).key(2.3, helm=-180)
    k(0.5, roll=0).key(0.9, roll=30).key(1.24, roll=-42).key(1.55, roll=26).key(1.9, roll=-12).key(2.3, roll=3)
    s.home(L, *[c for c in BASE if c not in ("root", "helm")])
    return F.scored("AnchorBlow", s, wind=lambda t: (0, 0, 0))


BITE = V((-0.34, -3.55, 0))     # where the anchor comes down, behind the enemy
RELEASE, LANDS, HAUL, HOME = 0.92, 1.32, 1.86, 2.42


def keelhaul():
    """II. Kielholen: throws the anchor on its chain over the enemy, it bites, she hauls it back through him."""
    L = 3.4
    s = action("Keelhaul", L, lag={})
    k = s.key
    k(0.08, both=0, world=1, slide=-0.10, edge=88).key(0.36, **TWO)
    k(0.16, lh=(0.16, -0.40, 0.12), lfin=(-60, 0), lpalm=(-120, 0), lhand=(0.3, 0.3)).key(0.36, lh=(-0.16, -0.36, 0.20), lfin=(-60, 0), lpalm=(-150, 0), lhand=(0, 0.8))
    k(0.34, hips=(0.0, 0.03, -0.19), hipr=(10, 0, -12), spine=(8, 0, -6), chest=(7, 0, -8), look=(4, 4, 0), at=(-0.46, -0.24, 0.10), blade=(-50, -44), edge=50)
    # swings it up behind her head
    k(0.62, hips=(-0.03, 0.10, -0.09), hipr=(-8, -2, -30), spine=(-6, 0, -10), chest=(-9, 0, -12), look=(10, -4, 0), at=(-0.40, -0.16, 0.62), blade=(-42, 48), edge=0, polr=(-0.8, 0.2, 0.0), poll=(0.6, -0.5, -0.5))
    k(0.76, hips=(-0.03, 0.12, -0.08), hipr=(-11, -2, -26), spine=(-8, 0, -9), chest=(-11, 0, -12), look=(10, -5, 0), at=(-0.26, 0.02, 0.92), blade=(-22, 122), edge=0, **HIGH)
    k(0.86, hips=(0.0, -0.02, -0.12), hipr=(6, 0, -6), spine=(3, 0, -2), chest=(3, 0, -2), look=(2, -2, 0), at=(-0.22, -0.38, 0.90), blade=(-15, 84), edge=0, **HIGH)
    k(RELEASE, hips=(0.02, -0.08, -0.16), hipr=(12, 0, 8), spine=(7, 0, 4), chest=(8, 0, 4), look=(0, 0, 0), at=(-0.18, -0.60, 0.66), blade=(-10, 34), edge=0, **FRONT)
    k(RELEASE - 0.02, hold=1, both=1).key(RELEASE + 0.09, hold=0, both=0)
    # arms follow the throw, the chain runs out through her hands
    k(RELEASE + 0.07, rh=(-0.16, -0.66, 0.52), rfin=(10, -10), rpalm=(40, -40), rhand=(0.4, 0.3), lh=(0.02, -0.56, 0.40), lfin=(-30, 10), lpalm=(-140, -10), lhand=(0.5, 0.2))
    k(1.08, hips=(0.03, -0.12, -0.24), hipr=(17, 0, 16), spine=(9, 0, 6), chest=(9, 0, 8), look=(-4, -4, 0), rh=(-0.10, -0.74, 0.26), rfin=(10, -10), rpalm=(60, -30), rhand=(0.2, 0.5), lh=(0.16, -0.58, 0.26), lfin=(-40, 10), lpalm=(-150, 0), lhand=(0.3, 0.4))
    k(1.34, hips=(0.02, -0.10, -0.24), hipr=(13, 0, 12), spine=(8, 0, 4), chest=(7, 0, 4), look=(-4, 0, 0), rh=(-0.14, -0.66, 0.20), rhand=(0, 0.9), lh=(0.06, -0.66, 0.16), lfin=(-60, 0), lpalm=(-160, 0), lhand=(0, 0.9))
    # takes up the slack, sets her heels, and pulls
    k(1.52, hips=(0.0, 0.0, -0.26), hipr=(6, 0, -4), spine=(5, 0, -4), chest=(5, 0, -6), look=(-2, 0, 0), rh=(-0.20, -0.52, 0.20), rfin=(30, 0), rpalm=(90, 0), lh=(-0.10, -0.76, 0.16), lfin=(-70, 0), lpalm=(-165, 0))
    k(1.74, hips=(0.0, 0.10, -0.33), hipr=(-6, 0, -14), spine=(-3, 0, -8), chest=(-3, 0, -10), look=(0, 0, 0), rh=(-0.26, -0.38, 0.20), lh=(-0.12, -0.68, 0.16))
    k(HAUL, hips=(-0.01, 0.17, -0.35), hipr=(-15, 0, -24), spine=(-8, 0, -12), chest=(-10, 0, -14), look=(2, -2, 0), rh=(-0.36, -0.22, 0.24), lh=(-0.16, -0.54, 0.20))
    k(2.06, hips=(-0.02, 0.22, -0.32), hipr=(-20, 0, -34), spine=(-10, 0, -16), chest=(-12, 0, -18), look=(8, -4, 0), rh=(-0.50, 0.02, 0.32), lh=(-0.26, -0.40, 0.24), rfin=(30, 0), rpalm=(90, 0), lfin=(-70, 0), lpalm=(-165, 0), rhand=(0, 0.95), lhand=(0, 0.95))
    k(2.24, hips=(-0.01, 0.16, -0.24), hipr=(-10, 0, -24), spine=(-5, 0, -10), chest=(-6, 0, -12), rh=(-0.50, -0.14, 0.24), lh=(-0.10, -0.36, 0.20), lhand=(0.4, 0.4), rhand=(0.4, 0.4))
    # it comes back to her hand
    k(HOME - 0.01, hold=0, at=(-0.46, -0.40, 0.14), blade=(-4, -30), edge=0, slide=0.0, rh=(-0.46, -0.40, 0.14), rfin=(60, -60), rpalm=(100, 0), rhand=(0.2, 0.2), hips=(0.0, 0.06, -0.20), hipr=(4, 0, -2), spine=(4, 0, -4), chest=(4, 0, -6), look=(0, 2, 0), polr=(-0.8, 0.55, -0.3)).key(HOME + 0.06, hold=1)
    k(2.52, lh=(0.34, -0.26, 0.10), lfin=(-30, -20), lpalm=(-100, 0), lhand=(0.2, 0.4))
    k(2.66, at=(-0.48, -0.36, 0.22), blade=(-10, -48), hips=(0.01, 0.03, -0.12), hipr=(5, 0, 4), world=0, slide=0.0, edge=30)
    k(3.02, world=1, slide=-0.10, at=tuple(V(STAND) + V((0.0, 0.0, 0.05))), blade=(-22, -74), edge=88)
    k(0.30, lf=(0.07, -0.14, 0, 0, 18), rf=(0.10, 0.14, 0, 0, 34)).key(0.62, lf=(0.07, -0.18, 0.05, -6, 14), rf=(0.11, 0.18, 0, 0, 36)).key(0.86, lf=(0.07, -0.46, 0, 0, 10), rf=(0.10, 0.20, 0, 20, 30)).key(1.40, lf=(0.07, -0.46, 0, 0, 10), rf=(0.10, 0.20, 0, 24, 28))
    k(1.56, rf=(0.10, 0.22, 0.05, 10, 34)).key(1.70, rf=(0.12, 0.30, 0, 0, 40), lf=(0.08, -0.46, 0, -4, 10)).key(1.90, lf=(0.09, -0.46, 0, -12, 10)).key(2.20, lf=(0.09, -0.46, 0, -8, 12), rf=(0.12, 0.30, 0, 0, 40)).key(2.42, lf=(0.07, -0.30, 0.06, 4, 14), rf=(0.11, 0.24, 0, 4, 36)).key(2.58, lf=(0.055, -0.13, 0, 0, 16)).key(2.74, rf=(0.09, 0.16, 0.05, 10, 32)).home(2.90, "rf", "lf")
    k(0.6, helm=0).key(0.95, helm=-60).key(1.4, helm=-40).key(1.86, helm=10).key(2.2, helm=70).key(2.8, helm=8)
    k(0.6, roll=0).key(0.9, roll=30).key(1.2, roll=-22).key(1.6, roll=14).key(2.05, roll=-36).key(2.4, roll=22).key(2.8, roll=-8)
    k(RELEASE - 0.06, chain=0).key(RELEASE + 0.03, chain=1).key(HOME - 0.12, chain=1).key(HOME, chain=0)
    k(RELEASE, sag=0.0).key(1.16, sag=-0.10).key(1.32, sag=0.20).key(1.46, sag=0.34).key(1.68, sag=0.0).key(2.20, sag=0.02).key(2.36, sag=0.16)
    s.home()
    # the way of the anchor: where the grip is, where the crown points (yaw, pitch), which way the arms lie
    c0 = s.at(RELEASE - 0.02)
    p0 = F.pelvis + V(c0["hips"]) + V(c0["at"])
    crown = lambda y, z, pit, x=BITE.x: V((x, y, z)) - aim(0, pit) * 1.10    # grip when the crown is at (y, z)
    path = [
        (RELEASE - 0.02, (*p0, c0["blade"][0], c0["blade"][1], 0)),
        (1.05, (*(V((-0.26, -1.55, 2.40))), 0, 18, 0)),
        (1.18, (*(V((-0.32, -2.35, 2.05))), 0, -34, 0)),
        (LANDS, (*crown(BITE.y, 0.10, -66), 0, -66, 0)),
        (LANDS + 0.05, (*crown(BITE.y, 0.02, -62), 0, -62, 0)),
        (1.60, (*crown(BITE.y, 0.02, -52), 0, -52, 0)),
        (1.78, (*crown(BITE.y + 0.06, 0.03, -34), 0, -34, 0)),
        (HAUL, (*crown(BITE.y + 0.30, 0.16, -20), 0, -20, 0)),
        (2.02, (*crown(-2.45, 0.40, -8), 0, -8, 0)),
        (2.16, (*crown(-1.95, 0.52, -10, -0.40), 2, -10, 0)),
        (2.30, (*crown(-1.62, 0.56, -20, -0.46), 0, -20, 0)),
    ]

    def at(c, t):
        c1 = s.at(HOME + 0.05)
        q1 = F.pelvis + V(c1["hips"]) + V(c1["at"])
        keys = [*path, (HOME + 0.05, (*q1, c1["blade"][0], c1["blade"][1], 0))]
        if RELEASE - 0.02 <= t <= HOME + 0.05:
            v = flow(t, keys)
            c["wat"], c["wblade"], c["wedge"] = tuple(v[:3]), tuple(v[3:5]), v[5]
        else:
            c["wat"], c["wblade"], c["wedge"] = tuple(F.pelvis + V(c["hips"]) + V(c["at"])), c["blade"], c["edge"]
        # both fists lie on the chain
        if RELEASE + 0.1 < t < HOME - 0.1:
            c["polr"] = (-0.8, 0.5, 0.0)
        return c
    return F.scored("Keelhaul", s, follow=False, extra=at)


def held_breath():
    """III. Luft anhalten: she opens the window in her chest and lets the sea out, and it holds them all."""
    L = 3.9
    s = action("HeldBreath", L, lag={})
    k = s.key
    # the hand finds the latch and swings the window open
    k(0.30, hips=(0.0, 0.01, -0.06), hipr=(3, 0, 6), spine=(4, 0, 0), chest=(4, 0, -2), look=(4, 18, 0), lh=(-0.10, -0.42, 0.42), lfin=(-60, 20), lpalm=(-170, 0), lhand=(0.5, 0.2), poll=(0.9, 0.1, -0.2))
    k(0.42, lh=(-0.12, -0.34, 0.40), lfin=(-60, 20), lpalm=(-178, 0), lhand=(0.1, 0.7), hatch=0, rest=True)
    k(0.60, lh=(0.10, -0.52, 0.42), lfin=(-50, 20), lpalm=(-150, 0), hatch=0.55)
    k(0.76, lh=(0.46, -0.36, 0.40), lfin=(20, 20), lpalm=(-60, 10), lhand=(0.6, 0.1), hatch=1.0, look=(6, 6, 0), chest=(-2, 0, 4))
    k(0.90, hatch=0.92).key(1.02, hatch=1.0)
    # breathes in: everything rises
    k(1.00, hips=(0.0, 0.0, -0.14), hipr=(8, 0, 4), spine=(8, 0, 0), chest=(10, 0, 0), look=(0, 14, 0), lh=(0.34, -0.42, 0.10), lfin=(-10, -20), lpalm=(-60, 50), lhand=(0.5, 0.1), swell=0.92)
    k(1.02, hold=1).key(1.24, hold=0, rh=(-0.42, -0.34, 0.12), rfin=(10, 0), rpalm=(60, 50), rhand=(0.5, 0.1))
    k(1.00, root=(0, 0, 0, 0), rest=True).key(1.60, root=(0, 0, 0.34, 0)).key(2.20, root=(0, 0, 0.44, 0)).key(2.72, root=(0, 0, 0.36, 0)).key(3.02, root=(0, 0, 0, 0), rest=True)
    k(1.56, hips=(0.0, 0.0, 0.0), hipr=(-8, 0, 2), spine=(-8, 0, 0), chest=(-13, 0, 0), look=(0, -20, 0), lh=(0.66, -0.16, 0.52), lfin=(60, 20), lpalm=(-30, 60), lhand=(0.5, 0), rh=(-0.66, -0.16, 0.50), rfin=(-60, 20), rpalm=(30, 60), rhand=(0.5, 0), swell=1.12, poll=(0.8, 0.4, -0.5), polr=(-0.8, 0.4, -0.5))
    k(2.20, hips=(0.0, 0.0, 0.0), hipr=(-10, 0, 0), spine=(-8, 0, 0), chest=(-14, 0, 0), look=(0, -24, 0), lh=(0.70, -0.10, 0.60), lfin=(60, 26), lpalm=(-30, 60), rh=(-0.70, -0.10, 0.60), rfin=(-60, 26), rpalm=(30, 60), swell=1.12)
    k(2.62, hips=(0.0, 0.0, -0.02), hipr=(-4, 0, 2), spine=(-3, 0, 0), chest=(-6, 0, 0), look=(0, -8, 0), lh=(0.62, -0.22, 0.42), rh=(-0.62, -0.22, 0.42), lfin=(40, 0), rfin=(-40, 0), lpalm=(-60, 20), rpalm=(60, 20))
    # comes down, shuts it with the flat of her hand
    k(3.08, hips=(0.0, 0.01, -0.22), hipr=(11, 0, 6), spine=(8, 0, -1), chest=(8, 0, -2), look=(0, 8, 0), lh=(0.40, -0.36, 0.36), lfin=(-30, 30), lpalm=(-110, 0), lhand=(0.1, 0.2), hatch=1.0, swell=1.0, poll=(0.9, 0.2, -0.3), polr=(-0.8, 0.55, -0.3), rh=(-0.52, -0.24, 0.30), rfin=(-20, -10), rpalm=(80, 0), rhand=(0.4, 0.2))
    k(3.12, hold=0).key(3.30, hold=1)
    k(3.28, lh=(0.0, -0.36, 0.42), lfin=(-60, 20), lpalm=(-176, 0), hatch=0.0, hips=(0.0, 0.01, -0.12), chest=(6, 0, -3)).key(3.42, lh=(0.02, -0.38, 0.41), hatch=0.0, rest=True)
    k(0.98, lf=(0.055, -0.13, 0, 0, 16), rf=(0.075, 0.12, 0, 0, 30)).key(1.14, lf=(0.05, -0.12, 0, 24, 14), rf=(0.07, 0.12, 0, 26, 28)).key(1.50, lf=(0.03, -0.04, 0.03, 48, 10), rf=(0.04, 0.10, 0.05, 60, 16)).key(2.20, lf=(0.02, 0.02, 0.05, 54, 8), rf=(0.04, 0.16, 0.08, 66, 14)).key(2.76, lf=(0.04, -0.10, 0.03, 26, 12), rf=(0.06, 0.12, 0.04, 34, 22)).key(3.00, lf=(0.06, -0.14, 0, 0, 16), rf=(0.08, 0.13, 0, 0, 30))
    k(0.9, helm=0).key(2.2, helm=-240).key(3.1, helm=-360, rest=True).key(L, helm=-360)
    k(0.5, roll=0).key(0.8, roll=16).key(1.3, roll=-12).key(1.8, roll=10).key(2.4, roll=-10).key(3.05, roll=8).key(3.4, roll=-14)
    s.home(L, *[c for c in BASE if c != "helm"])
    w0 = tuple(F.pelvis + V(BASE["hips"]) * 0 + V(STAND))

    def at(c, t):
        # the anchor stays where it stands
        c["wblade"], c["wedge"] = BASE["blade"], BASE["edge"]
        c["wat"] = tuple(V(w0) - aim(*BASE["blade"]) * BASE["slide"] - V(c["root"][:3]))
        return c
    # under water: hair and coat rise with her
    up = lambda t: smooth((t - 0.95) / 0.4) * (1 - smooth((t - 2.5) / 0.3))
    return F.scored("HeldBreath", s, follow=False, extra=at, wind=lambda t: (2.2 * math.sin(2.1 * t) * up(t), 3.0 * up(t), 12.0 * up(t)))


def spring_tide():
    """IV. Springflut: she weighs the anchor, the sea draws back, and then it comes."""
    L = 4.5
    s = action("SpringTide", L)
    k = s.key
    k(0.08, both=0, world=1, slide=-0.10, edge=88).key(0.40, **TWO)
    k(0.18, lh=(0.16, -0.40, 0.12), lfin=(-60, 0), lpalm=(-120, 0), lhand=(0.3, 0.3)).key(0.40, lh=(-0.16, -0.36, 0.20), lfin=(-60, 0), lpalm=(-150, 0), lhand=(0, 0.8)).key(3.3, lh=(-0.10, -0.40, 0.16), lfin=(-50, 0), lpalm=(-140, 0), lhand=(0, 0.8))
    # out of the ground with it
    k(0.36, hips=(0.0, 0.03, -0.26), hipr=(14, 0, 0), spine=(10, 0, -2), chest=(9, 0, -4), look=(2, 8, 0), at=(-0.36, -0.36, 0.17), blade=(-30, -54), edge=0)
    k(0.62, hips=(0.0, 0.03, -0.24), hipr=(8, 0, 2), spine=(6, 0, 0), chest=(5, 0, -2), look=(0, 2, 0), at=(-0.24, -0.50, 0.16), blade=(-10, -26), edge=0, **FRONT)
    k(0.98, hips=(0.0, 0.05, -0.12), hipr=(-4, 0, 2), spine=(-5, 0, 0), chest=(-6, 0, -2), look=(0, -8, 0), at=(-0.14, -0.46, 0.60), blade=(-4, 40), edge=0, **FRONT)
    k(1.36, hips=(0.0, 0.05, -0.02), hipr=(-7, 0, 2), spine=(-7, 0, 0), chest=(-10, 0, -2), look=(0, -16, 0), at=(-0.12, -0.24, 0.98), blade=(-4, 80), edge=0, **HIGH)
    k(1.58, hips=(0.0, 0.05, 0.0), hipr=(-8, 0, 2), spine=(-8, 0, 0), chest=(-11, 0, -2), look=(0, -18, 0), at=(-0.12, -0.20, 1.02), blade=(-4, 88), edge=0, **HIGH)
    k(2.02, hips=(0.0, 0.09, -0.02), hipr=(-11, 0, 2), spine=(-10, 0, 0), chest=(-13, 0, -2), look=(0, -8, 0), at=(-0.12, -0.10, 1.03), blade=(-4, 104), edge=0, **HIGH)
    # and down
    k(2.16, hips=(0.0, 0.10, -0.03), hipr=(-12, 0, 2), spine=(-10, 0, 0), chest=(-14, 0, -2), look=(0, -4, 0), at=(-0.12, -0.08, 1.02), blade=(-4, 112), edge=0, **HIGH)
    k(2.29, hips=(0.0, -0.02, -0.12), hipr=(6, 0, 2), spine=(5, 0, 0), chest=(5, 0, 0), look=(0, 4, 0), at=(-0.10, -0.50, 0.88), blade=(-2, 66), edge=0)
    k(2.40, hips=(0.0, -0.11, -0.30), hipr=(19, 0, 2), spine=(11, 0, 0), chest=(11, 0, 0), look=(0, 2, 0), at=(-0.08, -0.74, 0.22), blade=(0, 6), edge=0, **FRONT)
    k(2.46, hips=(0.0, -0.13, -0.40), hipr=(23, 0, 2), spine=(13, 0, 0), chest=(12, 0, 0), look=(0, 0, 0), at=(-0.08, -0.70, 0.02), blade=(0, -17), edge=0, **FRONT)
    k(3.10, hips=(0.0, -0.12, -0.38), hipr=(20, 0, 2), spine=(11, 0, 0), chest=(8, 0, 0), look=(0, -8, 0), at=(-0.08, -0.70, 0.03), blade=(-1, -18), edge=0, **FRONT)
    k(3.10, both=1, world=0, slide=0.0).key(3.40, both=0).key(3.80, slide=-0.10).key(3.86, world=1, edge=88)
    k(3.52, hips=(0.0, -0.03, -0.20), hipr=(9, 0, 6), spine=(7, 0, -1), chest=(5, 0, -3), look=(0, 0, 0), at=(-0.36, -0.48, 0.16), blade=(-14, -46), edge=40, lh=(0.40, -0.34, 0.08), lfin=(-30, -20), lpalm=(-100, 0), lhand=(0.2, 0.4), polr=(-0.8, 0.4, -0.4), poll=(0.95, 0.35, -0.1))
    k(3.92, at=tuple(V(STAND) + V((0, 0, 0.05))), blade=(-22, -73), hips=(0.01, 0, -0.08))
    k(2.18, root=(0, 0, 0, 0), rest=True).key(2.42, root=(0, -0.22, 0, 0), rest=True).key(3.16, root=(0, -0.22, 0, 0), rest=True).key(3.74, root=(0, 0, 0, 0), rest=True)
    k(0.20, lf=(0.055, -0.13, 0, 0, 16)).key(0.40, lf=(0.10, -0.12, 0, 0, 22), rf=(0.11, 0.14, 0, 0, 34)).key(2.12, lf=(0.10, -0.12, 0, 0, 22), rf=(0.11, 0.14, 0, 10, 34)).key(2.26, lf=(0.08, -0.26, 0.10, -6, 14)).key(2.40, lf=(0.08, -0.44, 0, 0, 10), rf=(0.11, 0.30, 0, 28, 30)).key(3.12, lf=(0.08, -0.44, 0, 0, 10), rf=(0.11, 0.30, 0, 26, 30))
    k(3.34, lf=(0.07, -0.30, 0.05, 6, 14), rf=(0.10, 0.20, 0, 14, 30)).key(3.54, lf=(0.055, -0.13, 0, 0, 16), rf=(0.09, 0.14, 0.05, 14, 30)).home(3.74, "lf", "rf")
    # the helm goes hard over
    k(0.5, helm=0).key(1.5, helm=-60).key(2.12, helm=-86).key(2.44, helm=120).key(3.0, helm=176).key(3.8, helm=180)
    k(0.5, roll=0).key(1.4, roll=-24).key(2.1, roll=-34).key(2.42, roll=44).key(2.7, roll=-26).key(3.1, roll=14).key(3.6, roll=-5)
    k(1.0, swell=1).key(2.0, swell=1.12).key(2.44, swell=0.85).key(3.2, swell=1.0)
    s.home(L, *[c for c in BASE if c != "helm"])
    back = lambda t: smooth((t - 0.5) / 0.5) * (1 - smooth((t - 2.15) / 0.15))
    fore = lambda t: smooth((t - 2.30) / 0.1) * (1 - smooth((t - 2.75) / 0.6))
    return F.scored("SpringTide", s, wind=lambda t: (0, 5.0 * back(t) - 5.5 * fore(t), 0.8 * back(t)))


def hit():
    s = action("Hit", 0.95, lag={})
    k = s.key
    st = lambda *d: tuple(V(STAND) + V(d))
    k(0.07, hips=(0.03, 0.13, -0.10), hipr=(-12, 7, 24), spine=(-12, 5, 9), chest=(-16, 6, 12), look=(28, -14, 11), at=st(0.02, 0.06, 0.03), blade=(-22, -78)).key(0.15, lh=(0.52, -0.20, 0.28), lfin=(30, 0), lpalm=(-40, 0), lhand=(0.8, 0.1))
    k(0.18, hips=(0.03, 0.18, -0.16), hipr=(-10, 7, 26), spine=(-9, 5, 11), chest=(-12, 6, 12), look=(22, -4, 9), at=st(0.02, 0.08, 0.02), blade=(-22, -79)).key(0.24, lh=(0.52, -0.14, 0.22), lfin=(36, -10), lpalm=(-50, 0), lhand=(0.8, 0.1))
    k(0.46, hips=(0.01, 0.06, -0.15), hipr=(11, 0, 12), spine=(12, 0, -4), chest=(12, 0, -6), look=(0, 10, 0), at=st(0, 0.02, 0), blade=(-24, -77), lh=(0.38, -0.22, 0.10), lfin=(-20, -30), lpalm=(-90, -10), lhand=(0.2, 0.4))
    k(0.03, rf=(0.075, 0.12, 0, 0, 30)).key(0.12, rf=(0.08, 0.24, 0.05, 10, 32)).key(0.20, rf=(0.09, 0.32, 0, 4, 34)).key(0.50, rf=(0.09, 0.32, 0, 8, 34)).key(0.62, rf=(0.08, 0.22, 0.05, 14, 32)).home(0.76, "rf")
    k(0.10, lf=(0.055, -0.13, 0, -9, 16)).key(0.26, lf=(0.055, -0.13, 0, 0, 16))
    k(0.10, roll=-38).key(0.28, roll=30).key(0.50, roll=-18).key(0.72, roll=8)
    k(0.12, helm=-24).key(0.40, helm=14).key(0.7, helm=-5)
    s.home()
    return F.scored("Hit", s, follow=False)


def death():
    """The window bursts, the sea runs out of her. She goes down as a captain does: at her anchor."""
    L = 4.2
    s = action("Death", L, lag={})
    k = s.key
    st = lambda *d: tuple(V(STAND) + V(d))
    UP = (-24, -79)
    low = lambda d: dict(at=tuple(V(STAND) + aim(*UP) * d), slide=BASE["slide"] + d, blade=UP)    # d metres down the shank
    k(0.10, hips=(0.02, 0.12, -0.07), hipr=(-11, 4, 18), spine=(-11, 3, 6), chest=(-15, 4, 8), look=(16, -18, 9), at=st(0.02, 0.06, 0.03), blade=(-24, -78), lh=(0.50, -0.16, 0.40), lfin=(30, 30), lpalm=(-40, 30), lhand=(0.9, 0), hatch=0.0)
    k(0.22, hatch=1.15).key(0.34, hatch=0.9).key(0.46, hatch=1.05).key(0.6, hatch=1.0)
    # the hand tries to hold it back
    k(0.55, hips=(0.0, 0.06, -0.14), hipr=(8, 0, 8), spine=(12, 0, -2), chest=(13, 0, -4), look=(4, 26, 4), lh=(0.02, -0.40, 0.38), lfin=(-70, 20), lpalm=(-176, 0), lhand=(0.3, 0.1), at=st(0.02, 0.02, 0.0), poll=(0.9, 0.1, -0.3))
    k(1.05, hips=(0.0, 0.05, -0.30), hipr=(10, 0, 6), spine=(14, 0, -2), chest=(15, 0, -4), look=(4, 32, 4), lh=(0.02, -0.40, 0.36), lfin=(-70, 20), lpalm=(-176, 0), lhand=(0.3, 0.1))
    k(1.46, hips=(0.02, 0.03, -0.585), hipr=(4, 0, 2), spine=(12, 0, -2), chest=(14, 0, -6), look=(0, 34, 4), **low(0.13), lh=(0.10, -0.42, 0.24), lfin=(-50, 0), lpalm=(-150, -20), polr=(-0.5, 0.9, -0.1))
    k(1.56, hips=(0.02, 0.03, -0.555), hipr=(5, 0, 2), spine=(13, 0, -2), chest=(17, 0, -6), look=(0, 40, 4))
    # leans on the shank, sinks onto her heels
    k(2.20, hips=(0.0, 0.10, -0.66), hipr=(8, 0, -6), spine=(16, 0, -5), chest=(16, 0, -8), look=(-12, 38, 6), **low(0.20), lh=(0.26, -0.40, -0.14), lfin=(-20, -50), lpalm=(-110, -30), lhand=(0.2, 0.1), poll=(0.85, 0.5, -0.1), polr=(-0.4, 0.95, -0.1))
    k(2.85, hips=(-0.01, 0.17, -0.735), hipr=(9, 2, -8), spine=(20, 2, -6), chest=(20, 3, -9), look=(-14, 40, 10), **low(0.28), lh=(0.30, -0.34, -0.26), lfin=(-6, -20), lpalm=(-60, -70), lhand=(0.25, 0.0))
    k(3.05, hips=(-0.01, 0.17, -0.725), hipr=(9, 2, -8), spine=(19, 2, -6), chest=(19, 3, -9), look=(-14, 38, 10))
    k(3.30, hips=(-0.01, 0.17, -0.735), hipr=(9, 2, -8), spine=(21, 2, -6), chest=(21, 3, -9), look=(-14, 44, 12), **low(0.29), lh=(0.30, -0.34, -0.27), rest=True)
    k(0.06, rf=(0.075, 0.12, 0, 0, 30)).key(0.18, rf=(0.08, 0.22, 0.05, 12, 30)).key(0.30, rf=(0.08, 0.27, 0, 10, 28)).key(0.90, rf=(0.06, 0.30, 0, 44, 16)).key(1.44, rf=(0.03, 0.40, 0.0, 88, 8)).key(2.85, rf=(0.03, 0.40, 0.0, 88, 8))
    k(0.60, lf=(0.055, -0.13, 0, 0, 16)).key(0.96, lf=(0.05, 0.05, 0.03, 34, 14)).key(1.42, lf=(0.04, 0.38, 0, 88, 8)).key(2.85, lf=(0.04, 0.38, 0.0, 88, 8))
    # the light goes out with the water; the helm turns one last time
    k(0.20, swell=1).key(0.60, swell=0.86).key(2.3, swell=0.30).key(2.8, swell=0.0, rest=True)
    k(0.4, core=1, eyes=1).key(2.5, core=0.25, eyes=0.7).key(2.95, core=0, eyes=0, rest=True)
    k(0.1, helm=0).key(0.5, helm=-30).key(1.5, helm=40).key(2.6, helm=150).key(3.7, helm=196, rest=True)
    k(0.12, roll=-36).key(0.4, roll=26).key(0.8, roll=-16).key(1.5, roll=20).key(2.0, roll=0)
    return F.scored("Death", s, follow=False, wind=lambda t: (0, 0, -8 * smooth((t - 1.2) / 0.4)))


def victory():
    """Boot on the anchor, hand to the hat, and the helm spins free."""
    L = 3.6
    s = action("Victory", L, lag={})
    k = s.key
    st = lambda *d: tuple(V(STAND) + V(d))
    k(0.30, hips=(0.02, 0.02, -0.10), hipr=(5, 0, 12), spine=(4, 0, 0), chest=(4, 0, -2), look=(6, 10, 0), at=st(0, 0, 0), lh=(0.40, -0.34, 0.20), lfin=(-30, 30), lpalm=(-100, 0), lhand=(0.3, 0.2))
    k(0.74, hips=(0.03, 0.0, 0.0), hipr=(-3, -2, 14), spine=(-5, -1, 0), chest=(-10, -2, -2), look=(12, -8, -3), lh=(0.34, -0.36, 0.98), lfin=(-86, 42), lpalm=(-160, -50), lhand=(0.05, 0.05), poll=(1.0, 0.1, -0.1))
    k(1.90, hips=(0.03, 0.0, 0.0), hipr=(-3, -2, 14), spine=(-5, -1, 0), chest=(-11, -2, -2), look=(4, -9, -2), lh=(0.34, -0.36, 0.98), lfin=(-86, 42), lpalm=(-160, -50), lhand=(0.05, 0.05), poll=(1.0, 0.1, -0.1), rest=True)
    # sweeps it off in a bow of one inch
    k(2.20, hips=(0.03, 0.0, -0.03), hipr=(3, -1, 12), spine=(3, 0, 0), chest=(4, 0, -2), look=(2, 10, 0), lh=(0.60, -0.46, 0.62), lfin=(-10, 30), lpalm=(-70, 60), lhand=(0.1, 0), poll=(0.9, 0.3, -0.3))
    k(2.52, hips=(0.02, 0.0, -0.05), hipr=(4, -1, 11), spine=(4, 0, -1), chest=(5, 0, -3), look=(0, 10, 0), lh=(0.62, -0.18, 0.20), lfin=(20, -20), lpalm=(-60, 30), lhand=(0.2, 0.1), poll=(0.95, 0.35, -0.1))
    k(0.35, lf=(0.055, -0.13, 0, 0, 16)).key(0.50, lf=(0.06, -0.20, 0.06, 0, 16)).key(0.66, lf=(0.07, -0.24, 0, 0, 18)).key(2.5, lf=(0.07, -0.24, 0, 0, 18)).key(2.66, lf=(0.06, -0.18, 0.05, 6, 16)).home(2.84, "lf")
    k(0.5, helm=0, rest=True).key(1.0, helm=-120).key(1.7, helm=-470).key(2.4, helm=-660).key(3.1, helm=-720, rest=True).key(L, helm=-720)
    k(0.4, roll=0).key(0.8, roll=14).key(1.3, roll=-10).key(1.9, roll=8).key(2.4, roll=-10).key(2.9, roll=5)
    k(0.5, swell=1).key(1.1, swell=1.12).key(2.4, swell=1.1).key(3.0, swell=1)
    s.home(L, *[c for c in BASE if c != "helm"])
    return F.scored("Victory", s, follow=False)


def springs():
    out = []
    th = lambda sd, a, b: (f"{sd}UpLeg", a, b)
    for sd, s in SIDES:
        sh = (f"{sd}Leg", 0.095, 0.09)
        out.append(Spring([f"{sd}SkirtFront{i}" for i in (1, 2, 3)], stiff=0.12, damp=0.70, gravity=0.55, soften=0.9, floor=0.07, lay=True, bend=36, sail=0.55, avoid=[th(sd, 0.142, 0.128), sh], side=(0.45 * s, -1, 0.3)))
        out.append(Spring([f"{sd}SkirtSide{i}" for i in (1, 2, 3)], stiff=0.11, damp=0.72, gravity=0.55, soften=0.9, floor=0.07, lay=True, bend=34, sail=0.8, avoid=[th(sd, 0.128, 0.120), sh], side=(s, 0.1, 0.3)))
        out.append(Spring([f"{sd}SkirtBack{i}" for i in (1, 2, 3)], stiff=0.09, damp=0.74, gravity=0.55, soften=0.9, floor=0.09, lay=True, bend=34, sail=1.0, avoid=[th(sd, 0.130, 0.12), (f"{sd}Leg", 0.175 if sd == "Right" else 0.14, 0.15 if sd == "Right" else 0.12)], side=(0.2 * s, 1, 0.3)))
        out.append(Spring([f"{sd}Lock{i}" for i in (1, 2, 3)], stiff=0.08, damp=0.80, gravity=0.45, soften=0.9, sail=0.7, bend=34))
    for n in HAIR:
        out.append(Spring([f"Hair{n}{i}" for i in (1, 2, 3, 4)], stiff=0.06, damp=0.80, gravity=0.42, soften=0.9, sail=0.9, bend=30, behind=("Chest", 0.125)))
    out.append(Spring(["Sash1", "Sash2", "Sash3"], stiff=0.08, damp=0.74, gravity=0.6, soften=0.9, sail=0.7, bend=38, floor=0.05, lay=True, avoid=[th("Right", 0.185, 0.17), ("RightLeg", 0.15, 0.14)], side=(-0.4, -1, 0.2)))
    out.append(Spring(["Net1", "Net2"], stiff=0.04, damp=0.88, gravity=0.7, sail=0.5, bend=40))
    return out


def build():
    r = rig()
    ms = meshes(r)
    for m in ms:
        m.scale(K)
    r.scaled(K)
    todo = [f for n, f in globals().items() if n in TODO]
    if "CLIPS" in os.environ:
        names = os.environ["CLIPS"].lower().split(",")
        todo = [f for f in todo if f.__name__.replace("_", "") in names]
    clips = [apose(), *[f() for f in todo]]
    if "CHECK" in os.environ:
        F.strain(clips, skip=("Weapon", "Link", "Wheel", "Net", "Sea", "Fish"))
    hidden = tuple(f"Link{i+1}" for i in range(LINKS))
    return dict(meshes=ms, rig=r, clips=clips, springs=springs(), options=dict(gradient=0.06, whole_facets=True, ao_inset=0.2, ao_floor={"cloth": 0.5, "foliage": 0.45}, apart=("Weapon", *hidden)),
                sheet=[("rest", 0, 0), ("rest", 90, 0), ("rest", 180, 0), ("rest", 32, 8)])


TODO = ("idle", "walk", "charge", "retreat", "anchor_blow", "keelhaul", "held_breath", "spring_tide", "hit", "victory", "death")
