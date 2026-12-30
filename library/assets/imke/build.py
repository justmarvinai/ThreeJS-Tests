"""Imke, die Schwarmmutter: uncommon hero, designed here (no reference picture).

Her village burned, her people flew on. Since then she carries the hive on her back. Where others
have a face she has a woven plate with a flight hole in its middle, like the hive itself.

Unit while modelling: centimetres, `K` turns them into metres. X = her left, -Y = front, Z = up.
The bind pose is an A-pose. Weapon space W(s, e, f): s along the staff towards the hook with 0 in
the right fist, e towards the side the hook opens to, f across.
"""
import math
import os
import random

from kit import *
from kit.armor import *
from kit.fighter import *
from kit.parts import *

K = 0.01

LINEN, LINENL, LINEND = "#c3b48e", "#cfc19d", "#94845f"
FOLDS = ("#cdbf9b", "#b3a37b", "#c7b893", "#baaa83", "#d1c4a1", "#ae9e76")  # one tone per fold, from collar to hem
HEM, HEML = "#93611d", "#aa752a"
BROWN, BROWNL, BROWND = "#4b3527", "#604636", "#2f2119"
CLOTHB, CLOTHBL = "#3b2b25", "#483630"
STRAW, STRAWL, STRAWD, BIND = "#b98f45", "#d0aa60", "#936e33", "#6d4a26"
WICK, WICKL, WICKD = "#94693c", "#b88a54", "#5d3f24"
G, GL, GD = "#b48a47", "#cda76a", "#77592c"
WOOD, WOODL, WOODD = "#5f4530", "#775941", "#422e20"
VOID = "#0b0705"
HONEY, HONEYL, HONEYD = "#f5b400", "#ffcb10", "#efa400"
BEE, BEEL, BEED, WING = "#d8921e", "#f0b53c", "#241710", "#e9e4d2"
PALE, WARM = "#f4ead2", "#f3dcae"

S = Maker(pale=PALE, warm=WARM, wall="#241811", gold=(G, GL, GD), iron=("#57524c", "#6f6a62", "#3d3935", "#938c82"), strap=(BROWN, BROWND), wood=(WOOD, WOODL, WOODD))

linen = lambda row, col: FOLDS[col % 6]


def buckle(w, h, t=0.9, col=G):
    """Square frame of brass, looks to -Y."""
    rs = []
    for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        q, o = P(x * w / 2, 0, z * h / 2), P(x, 0, z).normalized()
        rs.append([q + o * t, q + V((0, -t * 0.8, 0)), q - o * t, q + V((0, t * 0.6, 0))])
    m = loft(rs, col, "gold", closed=True, jit=0.08)
    m.join(loft([[P(-w * 0.5, -t * 0.6 + a, b), P(w * 0.5, -t * 0.9 + a, b)] for a, b in ((0, -t * 0.4), (-t * 0.5, 0), (0, t * 0.4))], GL, "gold", open_side=True).facing(P(0, 9, 0)))
    return m


# ------------------------------------------------------------------ skeleton
PELVIS_Z = 94.0
SH = P(18.5, 1.5, 145)
ARM = Arm(SH, 48, 28.5, 54, 0.222)
AP, HP, W = ARM.at, ARM.hand, ARM.weapon
EA, EH = ARM.along, ARM.out
GRIP_R = V((-ARM.grip.x, ARM.grip.y, ARM.grip.z))
BUTT, NECK_S = -110.0, 82.0         # lower end of the staff, where the hook begins
HANG = (99.0, 19.0)                 # s, e of the ring in the hook
CHAIN_L, SMOKER_L = 13.0, 25.0
FACE = P(0, -14.6, 166.5)           # middle of the woven plate
HIVE = P(0, 44, 108)                # middle of the board the hive stands on
HIVE_R, HIVE_H = 27.0, 92.0
COMB_A = 62.0                       # where the straw is broken open: degrees from the front, to her left
APRON = [P(0, -16.5, 97), P(0, -19.5, 80), P(0, -22, 63), P(0, -23.5, 46)]


def hip_ring(th, z, off=0.0):
    """Point around the coat; th: degrees from the front towards her left."""
    v = clamp((101 - z) / 78, 0, 1)
    a = rad(th)
    rx, rf, rb = 18.6 + 13.0 * v ** 0.9, 15.4 + 10.5 * v ** 0.9, 15.6 + 13.0 * v ** 0.9
    return P((rx + off) * math.sin(a), 0.5 - ((rf if math.cos(a) > 0 else rb) + off) * math.cos(a), z)


SKIRTS = {"Front": (22, 102, 25), "Back": (98, 182, 21)}  # degrees from, to, hem


def rig():
    r = humanoid(dict(
        hips=P(0, 0, PELVIS_Z), spine=P(0, 0.5, 107), chest=P(0, 1, 121), neck=P(0, 1.5, 149), head=P(0, -0.5, 157), top=P(0, -1, 184),
        shoulder=P(6, 1.5, 146), arm=SH, elbow=AP(28.5, 0, 0), wrist=AP(54, 0, 0), fingers=HP(65, 0, 0),
        leg=P(9.6, 0, 91), knee=P(11.4, -0.5, 50), ankle=P(12.6, 1.5, 10.5), toe=P(14.4, -11, 3), toeEnd=P(15.6, -23, 3),
    ))
    ARM.bones(r)
    for sd, s in SIDES:
        m = lambda p: V((p.x * s, p.y, p.z))
        for n, (a0, a1, hem) in SKIRTS.items():
            mid = (a0 + min(a1, 180)) / 2
            r.chain(f"{sd}Skirt{n}", [m(hip_ring(mid, 100 + (hem + 2 - 100) * t)) for t in (0, 0.34, 0.67, 1)], "Hips")
    r.chain("Apron", APRON, "Hips")
    r.heel_y = 8.4
    r.add("Hive", P(0, 18, 112), P(0, 30, 190), "Chest")
    r.add("HiveGlow", comb_at(0, 160, -3), comb_at(0, 160, 4), "Hive")
    r.add("HiveHeart", P(HIVE.x, HIVE.y, 158), P(HIVE.x, HIVE.y, 166), "Hive")
    r.add("HiveHole", hole_at(2), hole_at(10), "Hive")
    r.add("HiveTop", HIVE + V((0, 0, HIVE_H + 4)), HIVE + V((0, 0, HIVE_H + 14)), "Hive")
    r.add("FaceHole", FACE + V((0, -2, 0)), FACE + V((0, -10, 0)), "Head")
    r.add("Jar", P(*JAR), P(*JAR) + V((0, 0, -13)), "Hips")
    r.add("Brush", P(*BRUSH), P(*BRUSH) + V((0, 0, -22)), "Hips")
    r.add("Medal", P(0, -20.6, 137.5), P(0, -20.8, 126.5), "Chest")
    r.add("Weapon", GRIP_R, GRIP_R + V((0, -10, 0)), "RightHand")
    s, e = HANG
    r.add("SmokerChain", W(s, e, 0), W(s - CHAIN_L, e, 0), "Weapon")
    r.add("Smoker", W(s - CHAIN_L, e, 0), W(s - CHAIN_L - SMOKER_L, e, 0), "SmokerChain")
    r.add("SmokerGlow", W(s - CHAIN_L - 14, e, 0), W(s - CHAIN_L - 20, e, 0), "Smoker")
    r.add("SmokerTip", W(s - CHAIN_L - SMOKER_L, e, 0), W(s - CHAIN_L - SMOKER_L - 4, e, 0), "Smoker")
    r.add("StaffFoot", W(BUTT, 0, 0), W(BUTT - 4, 0, 0), "Weapon")
    r.add("LeftPerch", HP(58, 0, -34), HP(58, 0, -44), "LeftHand")
    return r


JAR = (16.5, -13.0, 95)
BRUSH = (-19.5, -7.0, 95)


def hive_r(h):
    """Radius of the hive at height h above its board."""
    ks = [(0, 24.4), (9, 26.3), (22, 27.0), (38, 26.4), (52, 24.4), (64, 21.0), (74, 16.4), (82, 11.0), (88, 5.8), (92, 2.4)]
    return track(h, *[(a, (b,), linear) for a, b in ks])[0]


def hive_at(th, z, off=0.0):
    a = rad(th)
    r_ = hive_r(z - HIVE.z) + off
    return P(HIVE.x + r_ * math.sin(a), HIVE.y - r_ * math.cos(a), z)


comb_at = lambda da, z, off=0.0: hive_at(COMB_A + da, z, off)
hole_at = lambda off=0.0: hive_at(202, 124, off)


# ------------------------------------------------------------------ bees that sit on her
def bee(p, n, head, k=1.0, open_=0.0):
    """One bee, about 4.6 cm: striped abdomen, dark thorax, two pale wings. p: where it sits,
    n: out of the surface, head: where it looks."""
    n = V(n).normalized()
    h = V(head)
    h = (h - n * h.dot(n)).normalized()
    s = h.cross(n)
    at = lambda x, y, z: V(p) + (h * x + s * y + n * z) * k
    sec = lambda x, w_, t, c: [at(x, w_ * math.sin(TAU * i / 4), c + t * math.cos(TAU * i / 4)) for i in range(4)]
    body = loft([sec(-2.7, 0.10, 0.10, 0.75), sec(-1.9, 0.84, 0.76, 0.88), sec(-1.15, 1.06, 0.98, 1.0), sec(-0.45, 0.86, 0.82, 1.08), sec(-0.1, 0.46, 0.46, 1.12), sec(0.6, 0.92, 0.88, 1.18), sec(1.3, 0.50, 0.50, 1.12), sec(2.1, 0.30, 0.3, 0.92)],
                BEE, "leather", cols=[BEED, BEE, BEED, BEEL, BEED, "#7a5420", BEED], jit=0.05)
    m = body.outward()
    for q in (1, -1):
        w = Mesh()
        up = 0.35 + 0.9 * open_
        w.v = [at(x, y, z + d) for d in (0.03, -0.03) for x, y, z in ((0.55, q * 0.35, 1.8), (-0.5, q * (1.1 + open_), 1.75 + up), (-2.7, q * (1.7 + 0.8 * open_), 1.55 + up), (-2.5, q * 0.6, 1.62 + up * 0.8))]
        w.add_face((0, 1, 2, 3) if q < 0 else (3, 2, 1, 0), WING, "bone")
        w.add_face((7, 6, 5, 4) if q < 0 else (4, 5, 6, 7), WING, "bone")
        w.w = [{} for _ in w.v]
        m.join(w)
    return m


# ------------------------------------------------------------------ head: hood and woven face
def face():
    """A plate of wicker: ribs like the hours of a clock, five rows woven over and under them,
    a dark flight hole in the middle."""
    out = []
    n = 14
    R0 = 11.6
    bulge = lambda r_: 3.4 * (1 - (r_ / R0) ** 2)      # it curves out towards the viewer

    def at(a, r_, d=0.0):
        return FACE + V((r_ * math.sin(a), -bulge(r_) - d, r_ * math.cos(a)))
    # darkness behind the weave
    back = loft([[at(TAU * (i + 0.5) / n, r_, -1.5) for i in range(n)] for r_ in (11.4, 6.0, 2.6)], "#1c110a", "cloth", cap=(False, False), jit=0.05).facing(FACE + V((0, 14, 0)))
    out.append(back)
    hole = loft([[at(TAU * (i + 0.5) / 8, r_, d) for i in range(8)] for r_, d in ((2.6, -0.4), (2.2, -4.0))], VOID, "cloth", cap=(False, True), jit=0)
    hole.f = [tuple(reversed(f)) for f in hole.outward().f]
    out.append(hole)
    for i in range(n):
        a = TAU * i / n
        out.append(tube([at(a, 2.4, 0.0), at(a, 7.0, 0.05), at(a, 11.7, 0.0)], [0.46, 0.6, 0.66], 3, WICKD if i % 2 else "#6f4c2b", "wood", up=(0, -1, 0), jit=0.1))
    rows = (3.95, 5.5, 7.0, 8.45, 9.85)
    rnd = random.Random(5)
    for j, r_ in enumerate(rows):
        rs = []
        for i in range(n):
            a = TAU * i / n
            d = 0.72 if (i + j) % 2 else -0.52
            w = 0.62 + 0.03 * j
            q = at(a, r_, d)
            o = V((math.sin(a), 0, math.cos(a)))
            f_ = V((0, -1, 0))
            rs.append([q + o * w, q + f_ * 0.55, q - o * w, q - f_ * 0.45])
        m = loft(rs, WICK, "wood", closed=True, jit=0.12)
        for q in range(len(m.f)):
            up_ = (q // 4 + j) % 2
            m.col[q] = rnd.choice((WICKL, WICK, WICKL) if q % 4 in (0, 1) else (WICKD, WICK))
        out.append(m.outward())
    # rim of the flight hole and rim of the plate: twisted withies
    for r_, w, k, d in ((2.55, 0.72, 10, 0.5), (11.6, 1.15, 20, 0.35)):
        rs = []
        for i in range(k):
            a = TAU * i / k
            q = at(a, r_, d)
            o, f_ = V((math.sin(a), 0, math.cos(a))), V((0, -1, 0))
            t = i * TAU / 8
            rs.append([q + (o * math.cos(t + TAU * c / 4) + f_ * math.sin(t + TAU * c / 4)) * w * (1.12 if c % 2 else 0.9) for c in range(4)])
        m = loft(rs, WICK, "wood", closed=True, jit=0.1)
        for q in range(len(m.f)):
            m.col[q] = (WICKL, WICK, STRAWD, WICKD)[q % 4]
        out.append(m.outward())
    # they live here too
    out.append(bee(at(rad(58), 7.6, 1.2), (0.25, -1, 0.1), (-0.8, 0, 0.7), 0.92))
    out.append(bee(at(rad(205), 9.6, 1.2), (-0.1, -1, -0.1), (0.5, 0, -1), 0.8))
    return [m.bind("Head") for m in out]


def hood(r):
    out = []
    n = 12
    # rings from the back of the head to the opening: y, half width, half height, middle z, sag of the crown
    prof = [(14.6, 4.2, 5.0, 169.5), (12.0, 9.8, 10.6, 169.0), (5.0, 13.8, 14.8, 168.8), (-3.0, 14.6, 15.4, 168.0), (-10.0, 14.2, 14.9, 167.2), (-15.0, 13.6, 14.0, 166.6), (-16.4, 13.0, 13.2, 166.5), (-15.4, 11.9, 12.0, 166.5), (-11.0, 11.6, 11.8, 166.5)]
    rnd = random.Random(2)
    rings = []
    for j, (y, w, h, z) in enumerate(prof):
        rg = []
        for i in range(n):
            a = TAU * (i + 0.5) / n
            f = (1 + (0.045 if i % 2 else -0.03)) if 1 <= j <= 4 else 1
            c, s_ = math.cos(a), math.sin(a)
            low = 1 - 0.06 * max(-c, 0)
            rg.append(P(w * s_ * f * low, y + (0.6 * rnd.uniform(-1, 1) if j < 5 else 0) + (1.6 * max(c, 0) if j in (5, 6) else 0) * -1, z + h * c * f))
        rings.append(rg)
    m = loft(rings, LINEN, "cloth", cap=(True, False), jit=0.008)
    for q in range(len(m.f) - 1):
        j, i = q // n, q % n
        m.col[q] = linen(j, i) if j < 4 else (HEML if i % 2 else HEM) if j in (4, 5) else LINEND if j == 6 else BROWND
    out.append(S.edges(m.outward(), 0.3, 0.25, 20, "#fffaf0").bind("Head"))
    # leather cord that ties the plate in
    out.append(S.ring(P(0, -15.2, 166.5), (0, 1, 0), 13.9, 0.62, 14, BROWN, "leather").bind("Head"))
    # knot at the temple
    for s in (1, -1):
        q = P(s * 14.0, -14.6, 165.5)
        out.append(S.solid(ico(1.5, 1, BROWNL, "leather").move(q), 0.1, 0.3).bind("Head"))
        for dz, dx in ((-6.5, 1.6), (-8.2, 3.0)):
            out.append(tube([q, q + V((s * dx * 0.7, -0.6, dz * 0.5)), q + V((s * dx * 0.6, -0.2, dz))], [0.42, 0.42, 0.3], 4, BROWN, "leather", jit=0.1).bind("Head"))
    # neck of the hood: cloth that gathers under the chin
    nk = lambda z, w, f_, b_, y: [V((q.x, q.y, q.z)) for q in oval(z, w, f_, b_, n, 0, y=y)]
    neck = loft([nk(150, 13.4, 14.4, 12.0, 0), nk(154.5, 11.2, 12.6, 10.6, -0.5), nk(158, 11.8, 12.0, 11.4, -1), nk(163, 12.2, 10.0, 12.4, -1)], LINEND, "cloth", cap=(False, False), cols=[LINEN, LINEND, LINEND], jit=0.07).noise(0.4, 3).outward()
    out.append(neck.bind(blend(lambda q: {"Chest": 1.0}, lambda q: {"Neck": 0.35, "Head": 0.65}, lambda q: (q.z - 150) / 8)))
    out.append(bee(P(6.2, -4.5, 182.2), (0.35, -0.2, 1), (0.6, -1, 0), 0.95, 0.5).bind("Head"))
    return out


def cowl(r):
    """Short cape of the hood over chest and shoulders."""
    n = 16
    prof = [(152.5, 12.6, 13.4, 11.6, 0), (150.0, 16.0, 14.8, 13.4, 0), (145.0, 23.0, 16.4, 15.0, 0.4), (137.5, 27.4, 18.8, 16.6, 0.9), (130.5, 29.6, 20.4, 17.4, 1.4), (127.2, 30.4, 21.0, 17.8, 1.7)]

    def rg(z, w, f_, b_, fold, j):
        out_ = []
        for i, q in enumerate(oval(z, w, f_, b_, n, 0, y=0.5)):
            d = V((q.x, q.y - 0.5, 0)).normalized()
            k = fold * (1 if i % 2 else -0.6)
            side = abs(q.x) / w
            out_.append(q + d * k + V((0, 0, (-4.5 * max(-(q.y) / f_, 0) + 3.0 * side ** 3) * (j / 5) + (0.9 if i % 2 else -0.9) * (j / 5))))
        return out_
    rings = [rg(*q, j) for j, q in enumerate(prof)]
    m = grid([x + x[:1] for x in rings], lambda i, j: (HEML if j % 2 else HEM) if i == 4 else linen(i, j), "cloth", 0.008).facing(P(0, 0, 135))

    def w(p):
        side = smooth((abs(p.x) - 12) / 17) * smooth((156 - p.z) / 14)
        sd = "Left" if p.x > 0 else "Right"
        return {"Chest": 1 - 0.80 * side, f"{sd}Shoulder": 0.34 * side, f"{sd}Arm": 0.46 * side}
    tree = m.copy().bvh()
    return S.finish(m, 0.7, 0.2, 0.2, 19, LINEND, LINEND, "#fffaf0", golden=False).bind(w), tree, w


# ------------------------------------------------------------------ trunk
def trunk(r):
    out = []
    w = r.along(["Hips", "Spine", "Chest"], [6, 7])
    rows = [(86, 18.4, 14.6, 15.2), (95, 18.0, 14.2, 14.6), (103, 16.8, 13.4, 13.4), (111, 17.6, 14.2, 13.6), (121, 20.0, 16.2, 14.6), (131, 21.4, 16.6, 15.0), (141, 20.0, 13.8, 14.4), (149, 12.0, 9.6, 11.0)]
    n = 14
    m = loft([oval(z, a, b, c, n, y=0.5) for z, a, b, c in rows], LINEN, "cloth", jit=0.008)
    for q in range(len(m.f) - 2):
        j, i = q // n, q % n
        m.col[q] = linen(j, i)
    out.append(m.outward().bind(w))
    body = m.bvh()
    # leather apron, upper part
    front = lambda x, z, off=1.2: snap(body, P(x, -40, z), (0, 1, 0), off)
    xs = (-1, -0.72, -0.25, 0.25, 0.72, 1)
    zs = ((133, 8.6), (125, 9.4), (116, 10.6), (107, 11.6), (98, 12.4))
    rows = [[front(x * hw, z) for x in xs] for z, hw in zs]
    m = grid(rows, lambda i, j: BROWNL if i == 0 else (BROWN if (i + j) % 2 else "#523b2b"), "leather", 0.06).facing(P(0, 10, 115))
    ap = m.copy().bvh()
    out.append(S.finish(m, 0.8, 0.18, 0.35, 14, BROWND, BROWND, "#c9a37c", golden=False).bind(w))
    out.append(S.stitches(ap, [(-7.6, 16.5), (-8.4, 9), (-9.8, 0), (-10.8, -9), (-11.4, -16)], P(0, -60, 115), V((0, 1, 0)), gap=2.6, size=1.5, width=0.4, col="#cda66a", lift=0.25).bind(w))
    out.append(S.stitches(ap, [(7.6, 16.5), (8.4, 9), (9.8, 0), (10.8, -9), (11.4, -16)], P(0, -60, 115), V((0, 1, 0)), gap=2.6, size=1.5, width=0.4, col="#cda66a", lift=0.25).bind(w))
    # comb of nine cells, burned into the leather and set in brass
    for i, (x, y) in enumerate(((0, 0), (0, 5.4), (0, -5.4), (4.7, 2.7), (4.7, -2.7), (-4.7, 2.7), (-4.7, -2.7))):
        hx = lambda k: [(x + k * math.cos(TAU * q / 6), y - 3.4 + k * math.sin(TAU * q / 6)) for q in range(6)]
        o = P(0, -60, 115)
        out.append(decal(ap, hx(2.75), o, V((0, 1, 0)), lift=0.32, col=G if i else GL, mat="gold", thick=0.2).bind(w))
        out.append(decal(ap, hx(2.05), o, V((0, 1, 0)), lift=0.46, col=(HEML, "#8f5c18", HEM, "#a8701e", HEM, "#8f5c18", "#a8701e")[i], mat="leather", thick=0.2).bind(w))
    return out, body, w


def belt(r):
    out = []
    n = 14
    ov = lambda z, k: oval(z, 18.6 + k, 15.4 + k, 15.4 + k, n, 1.2, y=0.4)
    m = loft([ov(96.4, -0.6), ov(97.0, 0.5), ov(103.0, 0.1), ov(103.6, -1.2)], BROWN, "leather", cap=(False, False), cols=[BROWND, BROWNL, BROWND], jit=0.06)
    out.append(S.edges(m.outward(), 0.22, 0.3, 16, WARM).bind("Hips"))
    # hexagonal buckle
    c = P(0, -16.6, 98.8)
    hx = lambda k, y: [c + V((k * math.cos(TAU * i / 6), -y, k * math.sin(TAU * i / 6))) for i in range(6)]
    out.append(S.golden(loft([hx(5.4, 0), hx(6.0, 1.0), hx(5.4, 2.0), hx(3.9, 1.8), hx(3.6, 0.9), hx(0.3, 1.5)], G, "gold", cols=[GD, G, GL, GD, HEM], cap=(False, True), jit=0.05), 0.14).bind("Hips"))
    for th in (-128, -72, 74, 118, 160):
        q = hip_ring(th, 99.6, 0.9)
        out.append(S.rivet(q, V((q.x, q.y, 0)), 1.2).bind("Hips"))
    # honey jar in a leather sling
    j = P(*JAR)
    rg = lambda z, k, m_=8: [j + V((k * math.sin(TAU * (i + 0.5) / m_), -k * math.cos(TAU * (i + 0.5) / m_), z)) for i in range(m_)]
    jar = loft([rg(-13.0, 3.3), rg(-12.2, 4.3), rg(-5.0, 4.5), rg(-3.6, 3.2)], "#e09a1e", "gem", jit=0.08, cols=["#b86e10", "#e8a126", "#f3bd52"])
    out.append(jar.bind("Jar"))
    out.append(S.golden(loft([rg(-3.8, 3.5), rg(-3.4, 3.8), rg(-2.6, 3.6)], G, "gold", cols=[GD, GL], jit=0.05), 0.1).bind("Jar"))
    out.append(S.solid(loft([rg(-2.8, 2.9), rg(-0.6, 3.1)], "#a98a5c", "wood", jit=0.08), 0.16, 0.3).bind("Jar"))
    out.append(S.solid(loft([rg(-9.4, 4.55), rg(-9.2, 4.9), rg(-7.4, 4.9), rg(-7.2, 4.55)], BROWN, "leather", cap=(False, False), jit=0.06), 0.1, 0.3).bind("Jar"))
    for s in (1, -1):
        out.append(tube([j + V((s * 4.4, 0, -8.2)), j + V((s * 3.9, 0, -2.0)), j + V((s * 1.0, 1.0, 3.6))], 0.5, 4, BROWN, "leather", jit=0.08).bind("Jar"))
    # a drop that ran down the glass
    out.append(loft([[j + V((1.2 + a * k, -4.75 - 0.3 * k + b * k * 0.5, z)) for a, b in ((-0.6, 0), (0, -0.6), (0.6, 0), (0, 0.6))] for z, k in ((-4.4, 0.7), (-6.6, 0.8), (-7.6, 1.2), (-8.4, 0.3))], "#f3bd52", "gem", jit=0.05).bind("Jar"))
    # bee brush
    b = P(*BRUSH)
    out.append(S.solid(tube([b + V((0, 0, 2.5)), b + V((0, 0, -6)), b + V((0.2, 0, -11))], [1.0, 1.25, 1.0], 6, WOODL, "wood", jit=0.08), 0.12, 0.3, to="#e0c296").bind("Brush"))
    out.append(S.golden(tube([b + V((0, 0, -10.6)), b + V((0, 0, -13.0))], [(1.6, 2.6), (1.7, 3.2)], 6, G, "gold", up=(1, 0, 0), jit=0.05), 0.1).bind("Brush"))
    bri = tube([b + V((0, 0, -12.6)), b + V((0, 0, -18)), b + V((0, 0, -22.5))], [(1.5, 3.0), (1.9, 4.2), (1.5, 4.8)], 8, "#8a6a42", "hair", up=(1, 0, 0), jit=0.18)
    out.append(bri.bind("Brush"))
    # tool bag behind her right hip
    pb = S.pouch(9.5, 10.5, 5.0, BROWNL)
    q = hip_ring(-126, 97.5, 1.0)
    out.append(pb.rot(z=-126).move(q).bind("Hips"))
    return out


def medal(tree):
    """Brass hexagon on a cord, laid over the hood's cape."""
    out = []
    line = [P(s * x, -40, z) for s, x, z in ((-1, 11.0, 150), (-1, 9.0, 146), (-1, 5.4, 141.5), (0, 0, 138.2), (1, 5.4, 141.5), (1, 9.0, 146), (1, 11.0, 150))]
    out.append(tube([snap(tree, p, (0, 1, 0), 0.5) for p in line], 0.55, 4, BROWN, "leather", jit=0.08).bind("Chest"))
    c = snap(tree, P(0, -40, 132.0), (0, 1, 0), 1.6)
    hx = lambda k, y: [c + V((k * math.sin(TAU * i / 6), -y, k * math.cos(TAU * i / 6))) for i in range(6)]
    m = loft([hx(4.6, -0.6), hx(5.2, 0.4), hx(4.7, 1.3), hx(3.5, 1.1), hx(3.2, 0.5)], G, "gold", cols=[GD, G, GL, GD], cap=(True, True), jit=0.05)
    out.append(S.golden(m, 0.12).bind("Medal"))
    b = bee(c + V((0, -0.9, -0.2)), (0, -1, 0), (0, 0, 1), 1.0, 0.9)
    b.mat = ["gold"] * len(b.mat)
    b.col = [GL if x == WING else {BEED: GD}.get(x, G) for x in b.col]
    out.append(b.bind("Medal"))
    return out


# ------------------------------------------------------------------ coat and apron
def coat(r):
    out = []
    for name, (a0, a1, hem) in SKIRTS.items():
        w = r.along([f"LeftSkirt{name}{i}" for i in (1, 2, 3)], 6)
        us = [i / 5 for i in range(6)]
        vs = (0, 0.18, 0.38, 0.58, 0.76, 0.90, 1.0)

        def at(u, v, a0=a0, a1=a1, hem=hem, name=name):
            th = a0 + (a1 - a0) * u
            i = round(u * 5)
            p = hip_ring(th, 101 + (hem - 101) * v, (2.1 if i % 2 else -1.3) * v ** 0.7 + (0.9 if name == "Front" else 0.0))
            if name == "Front":  # the front edges stand open a little
                p += V((1.4, -1.2, 0)) * (1 - u) ** 2 * v
            return p

        def paint(i, j):
            if i == 5:
                return HEML if j % 2 else HEM
            return linen(i, j + (0 if name == "Front" else 3))
        tear = (1.0, 1.02, 0.98, 1.02, 0.99, 1.0)
        rows = [[at(u, v * (1 + (t - 1) * v ** 3)) for u, t in zip(us, tear)] for v in vs]
        tree = grid(rows, CLOTHB, "cloth").facing(P(2, 0, 62)).bvh()
        m = S.finish(grid(rows, paint, "cloth", 0.008).facing(P(2, 0, 62)), 0.8, 0.18, 0.2, 14, CLOTHB, CLOTHB, "#fffaf0", golden=False)
        out.append(m.bind(w))
        # a row of cells above the hem
        for q in range(4):
            u = (q + 0.5 + 0.06) / 4
            c = at(u, 0.80)
            d = V((c.x, c.y, 0)).normalized()
            hx = [(2.5 * math.cos(TAU * k / 6), 2.5 * math.sin(TAU * k / 6)) for k in range(6)]
            out.append(decal(tree, hx, c + d * 30, -d, lift=0.35, col=HEM if q % 2 else HEML, mat="cloth", thick=0.15).bind(w))
        # patch: this coat has been worn for years
        if name == "Back":
            c = at(0.42, 0.45)
            d = V((c.x, c.y, 0)).normalized()
            out.append(S.patch(tree, (0, 0), 9, 8, c + d * 30, -d, col="#a98f62", thread=BROWN, turn=8).bind(w))
        else:
            for k in range(3):   # brass studs along the opening
                c = at(0.05, 0.10 + 0.19 * k)
                out.append(S.rivet(c + V((0, -0.5, 0)), (0.3, -1, 0), 1.15).bind(w))
    return out


def apron(r):
    w = r.along([f"Apron{i}" for i in (1, 2, 3)], 6)

    def mid(z):
        for a, b in zip(APRON, APRON[1:]):
            if z >= b.z:
                return a.lerp(b, (a.z - z) / (a.z - b.z)).y
        return APRON[-1].y
    xs = (-1, -0.72, -0.25, 0.25, 0.72, 1)
    at = lambda x, v: P(x * (12.6 + 2.2 * v), mid(98 - 54 * v) - 1.0 + 3.0 * abs(x) ** 2, 98 - 54 * v)
    m, tree = S.panel(at, xs, (0, 0.22, 0.45, 0.68, 0.88, 1.0), lambda i, j: (BROWNL if i == 4 else BROWN if (i + j) % 2 else "#523b2b", "leather"), BROWND, (0, 20, 70), (0.96, 1.0, 1.03, 1.04, 0.99, 0.95), 0.8, 0.32, "#c9a37c")
    out = [m.bind(w)]
    o = P(0, -80, 70)
    d = V((0, 1, 0))
    for s in (1, -1):
        out.append(S.stitches(tree, [(s * 11.6, 25), (s * 12.0, 12), (s * 12.8, 0), (s * 13.2, -20)], o, d, gap=3.0, size=1.5, width=0.4, col="#cda66a", lift=0.25).bind(w))
    # pocket with a hive tool in it
    out.append(decal(tree, [(-8.5, 12), (8.5, 12), (9.0, -2), (6.0, -5), (-6.0, -5), (-9.0, -2)], o, d, lift=0.45, col=BROWNL, mat="leather", thick=0.3).bind(w))
    out.append(S.stitches(tree, [(-7.4, 10.5), (-7.8, -1.6), (-5.4, -3.8), (5.4, -3.8), (7.8, -1.6), (7.4, 10.5)], o, d, gap=2.6, size=1.3, width=0.38, col="#cda66a", lift=0.62).bind(w))
    for x in (-7.8, 7.8):
        q = snap(tree, P(x, -60, 81), (0, 1, 0), 0.5)
        out.append(S.rivet(q, (0, -1, 0), 0.9).bind(w))
    t = plate([(-1.2, 0), (1.2, 0), (1.2, 7), (2.3, 9.4), (1.6, 10.6), (-1.6, 10.6), (-2.3, 9.4), (-1.2, 7)], 0.9, S.iron[1], "metal").bevel(0.16, 1, edge_light=0.4)
    out.append(t.rot(y=8).move(snap(tree, P(3.0, -60, 79.0), (0, 1, 0), 0.75)).bind(w))
    return out


def leg(r):
    w = r.along(["Hips", "LeftUpLeg", "LeftLeg"], [6, 5])
    rows = [limb(9.0, 0, 93, 9.6, 11.6, 8), limb(10.0, 0, 80, 9.8, 11.4, 8), limb(10.8, -0.3, 66, 8.6, 9.8, 8), limb(11.3, -0.5, 55, 7.6, 8.4, 8), limb(11.4, -0.6, 50, 7.4, 8.2, 8), limb(11.6, -0.2, 45, 7.2, 8.0, 8), limb(12.0, 0.6, 36, 7.0, 8.0, 8)]
    out = [loft(rows, CLOTHB, "cloth", cols=[CLOTHB, CLOTHBL, CLOTHB, CLOTHBL, CLOTHB, CLOTHBL], jit=0.08).outward().bind(w)]
    foot, shaft = S.boot(12.6, 1.5, 38, BROWN, "#1e1511", cuff=BROWNL, k=0.92, shaft=(6.5, 7.5))
    o8 = lambda z, k: [P(12.4 + 5.7 * k * math.sin(t), 1.5 - 6.5 * k * math.cos(t), z) for t in (TAU * (i + 0.5) / 8 for i in range(8))]
    for z in (17.5, 23.0):
        shaft.join(loft([o8(z - 1.4, 1.0), o8(z - 1.0, 1.10), o8(z + 1.0, 1.12), o8(z + 1.4, 1.02)], BROWND, "leather", cap=(False, False), cols=[BROWND, BROWNL, BROWND], jit=0.06))
        shaft.join(buckle(2.6, 3.0, 0.6).move(12.4, 1.5 - 7.2, z))
    fw = r.along(["LeftFoot", "LeftToeBase"], 3)
    return out + [foot.bind(fw), shaft.bind("LeftLeg")]


# ------------------------------------------------------------------ arms
def arm(r):
    out = []
    R = ARM.ring
    w = r.along(["LeftShoulder", "LeftArm", "LeftForeArm"], [6, 4.5])
    m = loft([R(-6, 6.0, 7.0, 8), R(2, 8.6, 9.4, 8), R(11, 8.2, 9.0, 8), R(19, 7.4, 8.4, 8), R(24, 7.9, 9.0, 8), R(28, 7.4, 8.4, 8), R(33, 6.8, 7.4, 8)], LINEN, "cloth", jit=0.008).noise(0.35, 6)
    for q in range(len(m.f) - 2):
        m.col[q] = linen(q // 8, q % 8)
    out.append(S.edges(m.outward(), 0.3, 0.22, 24, "#fffaf0").bind(w))
    # gauntlet: a wide leather funnel up to the elbow
    prof = [(31.8, 6.0, 0.4), (29.2, 8.9, 1.5), (30.4, 9.5, 1.5), (32.6, 8.9, 1.3), (42, 6.7, 0), (50.5, 5.4, 0), (51.4, 5.9, 0), (54.0, 5.6, 0)]
    m = loft([R(a, h, h * 1.04, 8, 0.2, sl) for a, h, sl in prof], BROWN, "leather", cap=(True, True), jit=0.06)
    for j in range(len(prof) - 1):
        for i in range(8):
            q = j * 8 + i
            m.col[q] = (BROWND, HEM, HEML, BROWN, BROWN, BROWND, BROWNL)[j] if j not in (3, 4) else (BROWNL if (i + j) % 2 else BROWN)
    out.append(S.edges(m.outward(), 0.2, 0.35, 24, WARM).bind("LeftForeArm"))
    tree = m.bvh()
    # laced on the outside
    o, d, u = AP(42, 0, 40), -EH, -EA
    for a in (35.5, 38.8, 42.1, 45.4):
        k = 1 - (a - 35) * 0.022
        for s in (1, -1):
            out.append(stroke(tree, [(-2.6 * k * s, 42 - a + 1.2), (2.6 * k * s, 42 - a - 1.2)], 0.6, o, d, up=u, lift=0.25, col="#d3b27a", mat="leather", taper=False, step=1.5, thick=0.3).bind("LeftForeArm"))
    # glove
    gs = ARM.gauntlet(S, (BROWN, BROWNL), BROWND, rim=BROWNL, fat=1.08)
    for g in gs:
        g.mat = ["leather"] * len(g.mat)
        out.append(g)
    return out


# ------------------------------------------------------------------ the hive
def hive(r):
    out = []
    on = lambda m, bone="Hive": m.bind(bone)
    n = 18
    rows, step = [], 6.2
    z, k = 0.4, 0
    prof = []
    while z < HIVE_H - 2:
        prof += [(z, -1.5), (z + step * 0.5, 1.25)]
        z += step
    prof += [(z, -1.0), (HIVE_H, 0.2)]
    zed = lambda h: HIVE.z + h
    pt = lambda i, h, o: hive_at(360 * (i + 0.5) / n, zed(h), o)
    pts_ = [[pt(i, h, o) for i in range(n + 1)] for h, o in prof]
    # broken open on her left: rows and columns that are missing
    col = lambda th: int(((th / 360) * n - 0.5) // 1) % n
    c0 = col(COMB_A)
    gap = set()
    for i, (h, _) in enumerate(prof[:-1]):
        t = (h + step / 4 - 52) / 19.5       # -1 .. 1 over the height of the hole
        if abs(t) < 1:
            a, b = (0, 0) if abs(t) > 0.86 else (-1, 0) if t < -0.5 else (-1, 1) if t < 0.62 else (0, 1)
            gap |= {(i, (c0 + j) % n) for j in range(a, b + 1)}
    rnd = random.Random(9)

    def paint(i, j):
        row = i // 2
        if (j * 2 + row) % 5 == 0:
            return BIND if i % 2 else "#7d5730"
        return rnd.choice((STRAWL, STRAWL, STRAW)) if i % 2 else rnd.choice((STRAW, STRAWD))
    m = grid(pts_, paint, "cloth", 0.09, skip=gap).facing(HIVE + V((0, 0, 40)))
    whole = grid(pts_, STRAW, "cloth").facing(HIVE + V((0, 0, 40)))
    # thickness only around the hole: walls towards the middle
    edge = {}
    for f in m.f:
        for a, b in zip(f, f[1:] + f[:1]):
            edge[(a, b)] = f
    mid = lambda p: P(HIVE.x, HIVE.y, p.z)
    for (a, b) in list(edge):
        if (b, a) in edge:
            continue
        p, q = m.v[a], m.v[b]
        h0, h1 = p.z - HIVE.z, q.z - HIVE.z
        if min(h0, h1) < 6 or max(h0, h1) > HIVE_H - 3 or (abs((p - q).z) > 0.1 and abs(p.x) + abs(p.y - HIVE.y) < 0.1):
            continue
        k_ = len(m.v)
        if (p - pts_[0][0]).length < 0.01:
            continue
        m.v += [p + (mid(p) - p).normalized() * 4.2, q + (mid(q) - q).normalized() * 4.2]
        m.w += [{}, {}]
        m.add_face((b, a, k_, k_ + 1), STRAWD, "cloth", jit=0.12)
    out.append(on(m))
    # topknot of straw, tied with cord
    top = HIVE + V((0, 0, HIVE_H - 2))
    rg = lambda z_, k_, q=10: [top + V((k_ * math.sin(TAU * i / q), -k_ * math.cos(TAU * i / q), z_)) for i in range(q)]
    knot = loft([rg(-1.4, 4.0), rg(2.0, 3.6), rg(4.4, 2.6)], STRAW, "cloth", cap=(False, True), jit=0.12)
    out.append(on(mottle(knot, (STRAW, STRAWL, STRAWD), 3)))
    out.append(on(S.ring(top + V((0, 0, 4.4)), (0, 0, 1), 2.7, 0.8, 8, BROWN, "leather")))
    spots = [(top + V((1.5 * math.sin(TAU * i / 7), -1.5 * math.cos(TAU * i / 7), 5.0)), (math.sin(TAU * i / 7) * 0.55, -math.cos(TAU * i / 7) * 0.55, 1)) for i in range(7)] + [(top + V((0, 0, 5)), (0.1, 0, 1))]
    out.append(on(S.tufts(spots, 10.5, 1.0, (STRAW, STRAWL, STRAWD), "cloth", 4, droop=0.3, spread=0.12)))
    # what is inside: darkness, four combs, honey
    dark_ = loft([[hive_at(360 * i / 10, zed(h), -5.0) for i in range(10)] for h in (22, 38, 56, 70)], "#2a1709", "cloth", jit=0.05)
    out.append(on(dark_))
    out += combs()
    # brass band with rivets, below the hole
    for h, w_ in ((14.2, 1.7),):
        bn = 20
        b_ = loft([[hive_at(360 * (i + 0.5) / bn, zed(h + dz), o) for i in range(bn)] for dz, o in ((-w_, 0.9), (-w_ * 0.9, 2.1), (w_ * 0.9, 2.1), (w_, 0.9))], G, "gold", cap=(False, False), cols=[GD, G, GL], jit=0.05)
        out.append(on(S.golden(b_.outward(), 0.12)))
        for th in range(27, 360, 54):
            q = hive_at(th, zed(h), 2.1)
            out.append(on(S.rivet(q, q - mid(q), 0.95)))
    # frayed straw where it broke
    rim = []
    for da, z_ in ((-28, 150), (-29, 160), (-24, 170), (-10, 176), (8, 177), (24, 172), (35, 163), (33, 153), (20, 146), (2, 143), (-16, 144)):
        q = comb_at(da, z_, 0.4)
        c = comb_at(3, 160, -2)
        rim.append((q, (c - q).normalized() * 0.8 + (q - mid(q)).normalized() * 0.8))
    out.append(on(S.tufts(rim, 6.0, 0.7, (STRAWL, STRAW, STRAWD), "cloth", 7, droop=0.5, spread=0.4)))
    # flight hole at the back with a board and a little roof of shingles
    hc = hole_at(0.4)
    d = (hc - mid(hc)).normalized()
    sd = V((0, 0, 1)).cross(d).normalized()
    disc = lambda k_, o: [hc + d * o + sd * (k_ * 1.25 * math.sin(TAU * i / 8)) + V((0, 0, k_ * math.cos(TAU * i / 8))) for i in range(8)]
    out.append(on(S.golden(loft([disc(4.2, 0), disc(4.6, 2.0), disc(3.5, 2.2), disc(3.3, 0.6)], G, "gold", cap=(False, False), cols=[GD, GL, GD], jit=0.05).outward(), 0.1)))
    out.append(on(loft([disc(3.4, 1.0), disc(0.2, 0.4)], VOID, "cloth", cap=(False, True), jit=0).facing(mid(hc))))
    bd = lambda a, b, w_, h_, cols=None: S.beam(a, b, w_, h_, cols, up=(0, 0, 1), rough=0.25, seed=int(a[0] * 7) % 13)
    out.append(on(S.edges(loft([[hc + d * o + sd * x + V((0, 0, z_)) for x, z_ in ((-w_, -5.8), (w_, -5.8), (w_, -4.6), (-w_, -4.6))] for o, w_ in ((-1.0, 6.4), (6.0, 5.4))], WOODL, "wood", jit=0.08).outward(), 0.2, 0.3, 24, "#e0c296")))
    for i, x in enumerate((-5.2, 0, 5.2)):
        a0 = hc + d * 0.2 + sd * x + V((0, 0, 11.0))
        a1 = hc + d * 7.6 + sd * x * 1.15 + V((0, 0, 5.6 + (0.7 if i == 1 else 0)))
        u_ = (a1 - a0).normalized().cross(sd).normalized()
        m = loft([[q + sd * w_ * k_ + u_ * t for k_, t in ((-1, -0.5), (1, -0.5), (1, 0.5), (-1, 0.5))] for q, w_ in ((a0, 2.5), (a1, 2.8))], (WOOD, WOODL, WOODD)[i], "wood", jit=0.1)
        out.append(on(S.edges(m.outward(), 0.2, 0.35, 24, "#e0c296")))
    # bees on the straw
    up_ = V((0, 0, 1))
    spots = [(comb_at(-36, 157, 1.6), (0.7, 0.3, 0.8), 0.0), (comb_at(40, 170, 1.4), (-0.6, 0, -1), 0.6), (comb_at(12, 181, 1.4), (-0.3, 0.2, -1), 0.0), (comb_at(-8, 139, 1.6), (0.2, 0, 1), 0.0), (hc + d * 4.0 + up_ * -4.6, d, 0.9), (hc + sd * 9 + up_ * 7 + d * 0.8, -sd + up_, 0.0), (hive_at(168, 150, 1.6), (0.4, 0, -1), 0.4), (hive_at(-40, 178, 1.4), (0.2, 0, 1), 0.0), (hive_at(-64, 160, 1.6), (0.6, 0.2, 0.8), 0.5), (hive_at(230, 172, 1.4), (1, 0, 0.4), 0.0)]
    for p, h, o in spots:
        nn = up_ if (p - hc).length < 7 and o == 0.9 else (p - mid(p)).normalized() + V((0, 0, 0.25))
        out.append(on(bee(p, nn, h, 1.05, o)))
    return out


def combs():
    """Three combs behind the hole: hexagonal cells, some of them full of light."""
    out = []
    c = comb_at(3, 158, -5.0)
    d = (c - P(HIVE.x, HIVE.y, c.z)).normalized()
    sd = V((0, 0, 1)).cross(d).normalized()
    rnd = random.Random(14)
    R_ = 3.05
    for j in range(-5, 5):
        for i in range(-5, 6):
            x, z = (i + (0.5 if j % 2 else 0)) * R_ * 1.76, j * R_ * 1.52
            if (x / 13.2) ** 2 + (z / 21) ** 2 > 1:
                continue
            bow = -0.030 * x * x - 0.008 * z * z
            hx = lambda k, o: [c + sd * (x + k * math.sin(TAU * q / 6)) + V((0, 0, z + k * math.cos(TAU * q / 6))) + d * (bow + o) for q in range(6)]
            full = rnd.random() < 0.62
            wall = loft([hx(R_ * 1.02, -0.1), hx(R_ * 0.78, 0.5)], "#cf9636", "cloth", cap=(False, False), jit=0.1).facing(c - d * 14)
            out.append(wall.bind("Hive"))
            q = loft([hx(R_ * 0.79, 0.45), hx(0.05, 0.1 if full else -1.8)], HONEY if full else "#7a430c", "glow" if full else "cloth", cap=(False, False), jit=0.05).facing(c - d * 14)
            if full:
                glowing(q, (HONEY, HONEYL, HONEYD, HONEY), i * 7 + j)
            out.append(q.bind("HiveGlow" if full else "Hive"))
    # honey runs over the lower edge
    for x, l, k in ((-4.6, 12, 1.0), (1.2, 18, 1.25), (6.0, 8, 0.85)):
        pth = []
        p0 = c + sd * x + V((0, 0, -14.5))
        for t in (0, 0.25, 0.6, 0.9, 1.0):
            z = p0.z - l * t
            a = math.degrees(math.atan2((p0 + d * 4).x - HIVE.x, -((p0 + d * 4).y - HIVE.y)))
            pth.append(hive_at(a, z, 1.0 if t else -2.5))
        out.append(tube(pth, [(1.5 * k, 0.8), (1.3 * k, 0.8), (0.9 * k, 0.7), (1.5 * k, 1.1), (0.4, 0.3)], 5, "#dc9414", "gem", up=(d.y, -d.x, 0), jit=0.06).bind("Hive"))
    return out


def frame(r, tree, body, cw, bw):
    """Carrying frame of ash with a board for the hive, and the straps that hold it."""
    out = []
    on = lambda m, bone="Hive": m.bind(bone)
    for s in (1, -1):
        out.append(on(S.beam(P(s * 13.5, 18.4, 96), P(s * 12.5, 18.4, 168), 1.5, 1.4, up=(0, 1, 0), rough=0.2, seed=3 + s)))
        out.append(on(S.beam(P(s * 13.2, 18.4, 98), P(s * 13.2, 58, 106.6), 1.2, 1.2, up=(0, 0, 1), seed=6 + s)))
    for z in (112, 150):
        out.append(on(S.beam(P(-16.5, 17.6, z), P(16.5, 17.6, z), 1.3, 1.2, up=(0, 1, 0), rough=0.2, seed=int(z))))
        for s in (1, -1):
            out.append(on(S.band(P(s * 13.1, 18.0, z), (0.35 * s, 0, 1), 1.9, 2.2, 1.5, STRAWL, STRAWD, mat="cloth")))
    hx = lambda k, z: [HIVE + V((k * math.sin(TAU * (i + 0.5) / 8), -k * math.cos(TAU * (i + 0.5) / 8), z)) for i in range(8)]
    out.append(on(S.edges(loft([hx(28.4, -2.6), hx(29.6, -1.8), hx(29.6, 0.0), hx(27, 0.4)], WOOD, "wood", cols=[WOODD, WOODL, WOOD], jit=0.08), 0.24, 0.35, 24, "#e0c296")))
    # straps: over the shoulders, on top of the cape, and back under the arms
    for s in (1, -1):
        up_ = [(12.6, 17.4, 152), (12.8, 9, 156), (13.2, 0, 157), (13.8, -9, 155), (14.4, -30, 144), (14.8, -34, 134), (15.0, -34, 128.5)]
        path = [P(s * up_[0][0], up_[0][1], up_[0][2])]
        for x, y, z in up_[1:]:
            q = P(s * x, y, z)
            to = V((0, 0, -1)) if y > -10 and y < 10 else V((0, 1, 0)) if y < -10 else V((0, 0.6, -0.8))
            path.append(snap(tree, q + (V((0, 0, 14)) if to.z < 0 else V((0, -10, 0))), to, 0.7))
        low = [P(s * x, y, z) for x, y, z in ((15.4, -40, 122), (16.0, -40, 113))]
        path += [snap(body, q, (0, 1, 0), 0.9) for q in low]
        path += [snap(body, P(s * 40, -4, 107), (-s, 0, 0), 0.9), snap(body, P(s * 40, 6, 106), (-s, 0, 0), 0.9), P(s * 14.5, 16.6, 107)]
        rs = []
        fr = frames(path, (s, 0, 0))
        for i, (p, t, _) in enumerate(fr):
            c = P(0, 1, min(p.z, 148))
            n_ = (p - c)
            n_ = (n_ - t * n_.dot(t)).normalized()
            sdw = t.cross(n_)
            rs.append([p - sdw * 2.3 - n_ * 0.5, p + sdw * 2.3 - n_ * 0.5, p + sdw * 2.1 + n_ * 0.5, p - sdw * 2.1 + n_ * 0.5])
        m = loft(rs, BROWNL, "leather", jit=0.05)
        for q in range(len(m.f)):
            m.col[q] = BROWNL if q % 4 == 2 else BROWND
        out.append(m.outward().bind(lambda q: cw(q) if q.z > 127 and q.y < 14 else {"Hive": 1.0} if q.y > 14 else bw(q)))
        # brass buckle on the chest
        b = path[5]
        out.append(buckle(5.4, 4.6, 1.1).move(b + V((0, -0.9, 0))).bind(cw))
    return out


# ------------------------------------------------------------------ staff and smoker
def staff():
    out = []
    put = lambda m, bone="Weapon": onto(ARM, m, bone)
    wave = lambda s: (0.9 * math.sin(s * 0.045), 0.7 * math.sin(s * 0.031 + 1))  # grown, not turned
    prof = [(BUTT + 7, 1.9), (-84, 2.0), (-60, 1.85), (-36, 2.0), (-12, 1.9), (12, 1.85), (36, 1.95), (60, 1.8), (NECK_S, 2.0)]
    out.append(put(S.rod(prof, 7, "wood", [WOOD, WOODL, WOOD, WOODL, WOODD, WOOD, WOODL, WOOD], edge="#e0c296", e=0.3, bend=wave)))
    for s, a in ((-70, 1), (-44, 3), (44, 2), (66, 5)):  # knots where branches were
        y, z = wave(s)
        t = a * 1.1
        out.append(put(S.solid(ico(1.5, 1, WOODD, "wood").scale(1.3, 1, 1).move(s, y + 1.4 * math.cos(t), z + 1.4 * math.sin(t)), 0.1, 0.3)))
    zig = [(-14 + 2.2 * i, 2.62 if i % 2 else 2.30) for i in range(14)]
    wd = loft([[V((s + 1.5 * math.sin(TAU * k / 7), wave(s)[0] + r_ * math.cos(TAU * k / 7), wave(s)[1] + r_ * math.sin(TAU * k / 7))) for k in range(7)] for s, r_ in zig], BROWN, "leather", cols=[(BROWN, BROWND)[i % 2] for i in range(13)], jit=0.06)
    out.append(put(wd))
    # brass shoe and ferrule
    out.append(put(S.rod([(BUTT, 1.5), (BUTT + 1.2, 2.7), (BUTT + 6.6, 2.5), (BUTT + 7.4, 3.0), (BUTT + 9.0, 2.9), (BUTT + 9.6, 1.9)], 7, "gold", [GD, G, GL, GL, GD], bend=lambda s: wave(max(s, BUTT + 7)))))
    # hook: the staff was bent while it was green
    hs, he = HANG
    y0, z0 = wave(NECK_S)
    path = [(NECK_S - 2, y0, z0), (NECK_S + 8, y0 - 1.6, z0 * 0.6), (hs - 1, 1.8, 0), (hs + 5.6, 8.0, 0), (hs + 7.6, 15.6, 0), (hs + 5.0, 23.4, 0), (hs - 2.4, 28.6, 0), (hs - 9.4, 28.4, 0), (hs - 12.6, 24.4, 0)]
    rad_ = [2.0, 2.1, 2.2, 2.1, 1.95, 1.8, 1.6, 1.4, 0.9]
    hk = tube([V(p) for p in path], rad_, 7, WOOD, "wood", up=(0, 0, 1), jit=0.06)
    out.append(put(S.solid(mottle(hk, (WOOD, WOODL, WOOD), 2), 0.16, 0.32, 18, "#e0c296")))
    out.append(put(S.rod([(NECK_S - 4, 2.1), (NECK_S - 3.4, 2.9), (NECK_S + 2.4, 2.9), (NECK_S + 3.0, 2.2)], 7, "gold", [GD, G, GD], bend=lambda s: (y0, z0))))
    out.append(put(S.golden(loft([[V((hs - 12.4 + a, 24.2 + b, c)) for b, c in ((k * math.cos(TAU * i / 6), k * math.sin(TAU * i / 6)) for i in range(6))] for a, k in ((-1.4, 0.6), (-0.2, 1.7), (1.4, 1.5))], G, "gold", cols=[GL, G], jit=0.05), 0.1)))
    # a wooden charm and a feather-light bundle of herbs under the binding
    for i, (dz, l) in enumerate(((1.0, 13), (-0.6, 10), (0.4, 11.5))):
        p0 = V((NECK_S - 5, y0 - 2.4, z0 + dz * 2))
        out.append(put(tube([p0, p0 + V((-l * 0.5, -1.6 - i * 0.6, dz)), p0 + V((-l, -1.4 - i, dz * 2))], [0.5, 1.5, 0.12], 4, ("#6d6a34", "#7f7a3e", "#59562b")[i], "foliage", jit=0.1)))
    # chain and smoker hang down towards the fist
    top = V((hs, he, 0))
    out.append(put(S.ring(V((hs + 3.4, he - 1.4, 0)), (0, 1, 0), 3.4, 0.55, 8), "SmokerChain"))
    out.append(put(S.chain(top, top + V((-CHAIN_L, 0, 0)), 2.5, 0.5, (GL, G), "gold"), "SmokerChain"))
    out += [put(m, b) for m, b in smoker(hs - CHAIN_L, he)]
    return out


def smoker(s0, e0):
    """Six-sided censer of pierced brass, the fire shows through its windows. Local: x falls."""
    out = []
    n = 6
    rg = lambda x, k, ph=0.5: [V((s0 - x, e0 + k * math.cos(TAU * (i + ph) / n), k * math.sin(TAU * (i + ph) / n))) for i in range(n)]
    ax = lambda x: V((s0 - x, e0, 0))
    # carrying ring and three thin struts
    out.append((S.ring(ax(0.6), (0, 1, 0), 1.8, 0.45, 7), "Smoker"))
    # lid: steep little roof with a chimney
    out.append((S.golden(loft([rg(2.0, 1.2), rg(3.2, 2.0), rg(4.4, 1.6), rg(5.4, 2.2), rg(9.0, 6.6), rg(9.4, 7.4), rg(10.4, 7.4), rg(10.8, 6.6)], G, "gold", cols=[GL, GD, G, G, GL, GL, GD], jit=0.06), 0.14), "Smoker"))
    # body: six posts between lid and bowl, the fire shows through six windows
    for i in range(n):
        ps = []
        for x, k in ((10.4, 6.1), (12.6, 6.9), (16.4, 7.0), (18.2, 6.5)):
            c0, a0, b0 = rg(x, k)[i], rg(x, k)[i - 1], rg(x, k)[(i + 1) % n]
            o = (c0 - ax(x)).normalized()
            ps.append([c0.lerp(a0, 0.17), c0 + o * 0.5, c0.lerp(b0, 0.17), c0 - o * 1.2])
        out.append((loft(ps, G, "gold", cap=(False, False), jit=0.08, cols=[GL, G, GL]).outward(), "Smoker"))
    fire = loft([rg(11.0, 4.6), rg(14.4, 5.6), rg(17.6, 4.6)], HONEY, "glow", jit=0.05)
    out.append((glowing(fire, ("#f5ac00", "#ffbe08", "#f09c00", "#ffcc18"), 5), "SmokerGlow"))
    # bowl
    out.append((S.golden(loft([rg(17.4, 6.6), rg(17.8, 7.5), rg(18.8, 7.5), rg(19.2, 6.4), rg(22.2, 3.6), rg(22.8, 2.2), rg(23.6, 2.6), rg(25.4, 0.3)], G, "gold", cols=[GL, GL, GD, G, GD, GL, G], jit=0.06), 0.14), "Smoker"))
    return out


def meshes(r):
    left = [*coat(r), *leg(r), *arm(r)]
    cape, tree, cw = cowl(r)
    tr, body, bw = trunk(r)
    return [*face(), *hood(r), cape, *tr, *belt(r), *medal(tree), *apron(r), *left, *[m.mirrored() for m in left], *hive(r), *frame(r, tree, body, cw, bw), *staff()]


# ------------------------------------------------------------------ motion
STAFF = -BUTT * K                       # from the grip down to the brass shoe
HOLD = 0.06                             # a little above the middle


def planted(x, y, yaw=-62, pitch=87, slide=HOLD, lift=0.0):
    """Channels for the staff standing at (x, y): where the fist is, which way it leans."""
    return dict(at=tuple(V((x, y, lift - PELVIS_Z * K)) + aim(yaw, pitch) * (STAFF + slide)), blade=(yaw, pitch), slide=slide, world=1)


SPOT = (-0.44, -0.27)
BASE = {**CHANNELS, **dict(
    hips=(0.012, 0.0, -0.030), hipr=(3, 0, 7), spine=(4, 0, -2), chest=(3, 0, -4), look=(4, 2, 0),
    lf=(0.055, -0.07, 0, 0, 15), rf=(0.055, 0.08, 0, 0, 24),
    edge=0, both=0, gap=-0.30, **planted(*SPOT),
    lh=(0.56, -0.13, 0.36), lfin=(62, 14), lpalm=(0, 84), lhand=(0.12, 0.04),
    polr=(-0.8, 0.55, -0.5), poll=(0.75, 0.55, -0.5),
    honey=1, ember=1,           # light of the combs, fire in the smoker: 0 = out
    hum=0,                      # how hard the hive shakes
)}
BONES = rig()
BONES.scaled(K)
F = Fighter(BONES, **ARM.fighter(K), one_edge=True, grip_curl=(72, 88, 66, 0.0))
LAG = dict(hips=-0.03, hipr=-0.03, spine=-0.01, at=0.01, blade=0.02)


def dress(p, c, t):
    """What hangs on her and what glows."""
    down = p.q["Hips"].inverted() @ V((0, 0, -1))
    lean = clamp(math.degrees(math.atan2(-down.y, max(-down.z, 0.2))), 0, 40)
    most = 0
    low = smooth((-c["hips"][2] - 0.34) / 0.26)      # she sits: the coat spreads out behind her
    for sd, s in SIDES:
        fwd, out = F.thigh(p, sd)
        lift = clamp(fwd, -14, 95)
        most = max(most, lift)
        p.rot(f"{sd}SkirtFront1", x=-max(lift * 0.62, lean * 0.6), y=-s * (max(out, 0) * 0.5 + max(lift, 0) * 0.06))
        sit = smooth((lift - 52) / 34)      # over a raised thigh the cloth falls down again behind the knee
        p.rot(f"{sd}SkirtFront2", x=26 * sit)
        p.rot(f"{sd}SkirtFront3", x=30 * sit)
        p.rot(f"{sd}SkirtBack1", x=max(-fwd, 0) * 0.5 - lean * 0.3 + 58 * low, y=-s * (max(out, 0) * 0.4 + 24 * low))
    over = max(most - 18, 0) * (1 - low)       # over the thigh, then down again
    p.rot("Apron1", x=-max(most * 0.92, lean * 0.7) * (1 - low) - 86 * low)
    p.rot("Apron2", x=12 * low + 0.45 * over)
    p.rot("Apron3", x=34 * low + 0.45 * over)
    a = TAU * t
    h = c["hum"]
    p.rot("Hive", x=h * (0.7 * math.sin(a * 9.1) + 0.5 * math.sin(a * 13.3)), y=h * (0.9 * math.sin(a * 10.7 + 1) + 0.4 * math.sin(a * 15.1)))
    F.plumb(p, ("Jar", "Brush"), 0.85)
    F.plumb(p, ("SmokerChain",), 1.0)
    p.scale("HiveGlow", max(c["honey"], 0.001))
    p.scale("SmokerGlow", max(c["ember"], 0.001))


F.dress = dress


def action(name, L, lag=LAG, base=None, end=None):
    return Score(base or BASE, L, lag=lag, end=end or BASE)


def idle():
    """Calm as a tree in summer. A bee has landed on her hand and she looks at it now and then."""
    L = 5.0

    def at(t):
        a = TAU * t / L
        br = math.sin(2 * a)
        see = smooth((math.sin(a - 0.9) + 0.35) / 1.1)
        return add(BASE, hips=(0.012 * math.sin(a), 0.004 * math.cos(a), 0.006 * math.sin(2 * a - 0.5)), hipr=(0.4 * br, 1.2 * math.sin(a), 1.2 * math.sin(a - 0.3)),
                   spine=(0.8 * br, -0.8 * math.sin(a), 0), chest=(-2.0 * br, -0.7 * math.sin(a), 1.0 * math.sin(a - 0.5)), look=(20 * see - 6, 12 * see - 1, 7 * see - 2),
                   lh=(0.010 * math.sin(a - 0.4), 0.012 * math.sin(a), 0.026 * math.sin(2 * a - 0.8)), lfin=(4 * math.sin(a), 7 * math.sin(2 * a - 1.1)), lhand=(0.05 * br, 0.06 * math.sin(2 * a - 1.2)))
    return F.clip("Idle", L, at, loop=True)


STEP = [(0.0, -0.33, 0.0, -15), (0.10, -0.23, 0.0, 0), (0.46, 0.13, 0.0, 6), (0.60, 0.27, 0.0, 33), (0.70, 0.24, 0.07, 44), (0.83, -0.05, 0.10, 14), (0.94, -0.33, 0.055, -14)]
POLE = [(0.02, -0.52, 0.0, 0), (0.27, -0.27, 0.0, 0), (0.52, -0.02, 0.0, 0), (0.64, -0.03, 0.10, 0), (0.82, -0.36, 0.17, 0), (0.95, -0.56, 0.06, 0)]


def walk():
    """The gait of someone who carries a house: rolling, unhurried. The staff takes every other
    step, her left hand holds the strap."""
    L = 1.32

    def at(t):
        a = TAU * t / L
        c = add(BASE, hips=(0.036 * math.sin(a), -0.02, 0.018 - 0.020 * math.cos(2 * a + 0.4)), hipr=(3.5, 4.0 * math.sin(a), -7 + 7 * math.cos(a)),
                spine=(3 + 1.0 * math.cos(2 * a), -3.4 * math.sin(a), 2 - 4 * math.cos(a)), chest=(2.5 + 1.6 * math.cos(2 * a - 0.5), -2.4 * math.sin(a), 4 - 5 * math.cos(a - 0.3)),
                look=(-4, 1.0 + 1.4 * math.cos(2 * a - 0.8), 2.4 * math.sin(a)))
        for k, ph in (("lf", t / L), ("rf", t / L + 0.5)):
            y, z, pit = gait(ph, STEP)
            c[k] = (0.012, y, z, pit, 9)
        by, bz, _ = gait(t / L, POLE)
        foot = V((-0.42 - 0.04 * smooth(bz / 0.1), by, bz))
        fist = V((-0.40, -0.27 + 0.085 * math.sin(a - 1.7), 1.16))
        d = (fist - foot).normalized()
        c["at"] = tuple(foot + d * (STAFF + HOLD) - V((0, 0, PELVIS_Z * K)))
        c["axis"] = (d, aim(-62 + 6 * math.sin(a), 0))
        # the hand on the strap moves with the chest
        c["lh"] = (0.205 + 0.008 * math.sin(a), -0.245, 0.315 + 0.008 * math.cos(2 * a - 0.6))
        c["lfin"], c["lpalm"], c["lhand"] = (-62 + 4 * math.cos(a), 34), (-160, -10), (0.0, 0.92)
        c["poll"] = (0.85, 0.25, -0.75)
        return c
    return F.clip("Walk", L, at, loop=True, wind=lambda t: (0, 2.2, 0.2))


def run_pose(u):
    a = TAU * u
    c = dict(BASE, hips=(0.024 * math.sin(a), -0.03, -0.085 + 0.046 * math.sin(2 * a - 1.0)), hipr=(13, -5 * math.sin(a), 10 * math.cos(a) - 4),
             spine=(7, 4 * math.sin(a), -7 * math.cos(a) - 2), chest=(5 + 2.4 * math.cos(2 * a), 2 * math.sin(a), -8 * math.cos(a - 0.2) - 2), look=(0, 3 - 1.8 * math.cos(2 * a - 0.5), 1.5 * math.sin(a)),
             world=0, slide=0.10, at=(-0.40, -0.10 + 0.05 * math.cos(a - 0.3), 0.115 + 0.022 * math.cos(2 * a - 1.0)), blade=(7 + 3 * math.sin(a), 33 + 5 * math.cos(2 * a - 1.4)), edge=0,
             lh=(0.33 + 0.03 * math.cos(a), -0.15 + 0.24 * math.cos(a), 0.15 - 0.10 * math.cos(a)), lfin=(-8, -10 - 42 * math.cos(a)), lpalm=(-86, -8), lhand=(0.1, 0.62), poll=(0.7, 0.8, -0.3), polr=(-0.8, 0.6, -0.2))
    for k, ph in (("lf", u), ("rf", u + 0.5)):
        y, z, pit = gait(ph, RUN, 0.88, 0.9)
        c[k] = (0.012, y, z, pit, 5)
    return c


def charge():
    """She runs because she must: bent forward under the hive, the smoker ahead of her."""
    L = 0.70
    return F.clip("Charge", L, lambda t: run_pose(t / L), loop=True, still=("Apron",), wind=lambda t: (0.6 * math.sin(TAU * t / 0.35), 10.0, 1.4 + 1.2 * math.sin(TAU * t / 0.175)))


def retreat():
    """Back to her place behind a veil of smoke: a swing with the smoker, a hop backwards."""
    L = 1.35
    s = action("Retreat", L)
    k = s.key
    k(0.08, at=planted(*SPOT, lift=0.05)["at"])
    k(0.22, hips=(0, 0.02, -0.15), hipr=(10, 0, 2), spine=(7, 0, 0), chest=(7, 0, -6), look=(0, 0, 0), world=0, slide=0.0, at=(-0.42, -0.30, 0.14), blade=(-40, 50), lh=(0.36, -0.30, 0.10), lfin=(0, 0), lpalm=(-60, -20), lhand=(0.1, 0.4))
    k(0.22, root=(0, 0, 0, 0), rest=True).key(0.36, root=(0, 0, 0.12, 0)).key(0.50, root=(0, 0, 0.18, 0)).key(0.64, root=(0, 0, 0.09, 0)).key(0.72, root=(0, 0, 0, 0), rest=True)
    k(0.44, hips=(0, 0, -0.02), hipr=(-5, 0, 6), spine=(-3, 0, 0), chest=(-3, 0, 6), look=(0, 5, 0), at=(-0.24, -0.46, 0.22), blade=(12, 34), lh=(0.46, -0.16, 0.26), lfin=(50, 10), lpalm=(-40, -40), lhand=(0.3, 0.1))
    k(0.78, hips=(0, 0.02, -0.19), hipr=(12, 0, 8), spine=(8, 0, -2), chest=(7, 0, 0), look=(0, -2, 0), at=(-0.36, -0.38, 0.20), blade=(-10, 58), lh=(0.40, -0.26, 0.08), lfin=(24, -6), lpalm=(-60, 0), lhand=(0.1, 0.2))
    up = planted(*SPOT, lift=0.05)
    k(1.04, at=up["at"], blade=up["blade"], slide=HOLD, world=1)
    k(0.20, lf=(0.055, -0.07, 0, 8, 15), rf=(0.055, 0.08, 0, 6, 24)).key(0.34, lf=(0.05, -0.10, 0.0, 36, 12), rf=(0.05, 0.08, 0.0, 38, 20))
    k(0.50, lf=(0.05, -0.22, 0.09, 6, 10), rf=(0.05, 0.06, 0.08, 32, 16)).key(0.64, lf=(0.06, -0.14, 0.03, -10, 14), rf=(0.06, 0.10, 0.02, 14, 22)).key(0.72, lf=(0.06, -0.09, 0, 0, 16), rf=(0.06, 0.10, 0, 0, 25))
    s.home()
    return F.scored("Retreat", s, follow=False, wind=lambda t: (0, -7.0 * smooth((t - 0.2) / 0.1) * (1 - smooth((t - 0.6) / 0.2)), 1.0))


HIGH = dict(polr=(-0.85, -0.1, 0.1))
LASH = 0.93     # the smoker strikes


def smoke_swing():
    """I. Raeucherhieb: her hand runs down to the end of the staff, the smoker draws a ring of
    smoke above her head and lashes out at the enemy."""
    L = 2.1
    s = action("SmokeSwing", L, end=dict(BASE, blade=(298, 87)))
    k = s.key
    k(0.06, world=1, slide=HOLD).key(0.30, world=0, slide=-0.52).key(0.42, slide=-0.62)
    k(0.24, hips=(-0.02, 0.05, -0.10), hipr=(2, 2, -10), spine=(2, 0, -6), chest=(0, 0, -10), look=(6, -2, 0), at=(-0.44, -0.20, 0.42), blade=(-72, 72), lh=(0.34, -0.38, 0.24), lfin=(-10, 10), lpalm=(-60, -30), lhand=(0.3, 0.1))
    k(0.40, hips=(-0.01, 0.05, -0.07), hipr=(-2, 1, -8), spine=(-3, 0, -4), chest=(-5, 0, -4), look=(4, -6, 0), at=(-0.27, -0.20, 0.76), blade=(-30, 52), lh=(0.42, -0.36, 0.30), lfin=(10, 16), lpalm=(-60, -30), lhand=(0.4, 0.0), **HIGH)
    k(0.53, hips=(0.02, 0.04, -0.07), hipr=(-3, 0, 2), spine=(-4, 0, 2), chest=(-6, 0, 4), at=(-0.18, -0.18, 0.84), blade=(78, 50), **HIGH)
    k(0.66, hips=(0.0, 0.05, -0.08), hipr=(-4, 0, -4), spine=(-5, 0, -2), chest=(-7, 0, -6), look=(2, -2, 0), at=(-0.24, -0.10, 0.84), blade=(186, 52), lh=(0.40, -0.40, 0.26), lfin=(-4, 10), lpalm=(-70, -20), lhand=(0.3, 0.1), **HIGH)
    k(0.79, hips=(-0.03, 0.03, -0.12), hipr=(0, 1, -20), spine=(1, 0, -9), chest=(0, 0, -14), at=(-0.46, -0.12, 0.66), blade=(276, 36), polr=(-0.8, 0.4, -0.1))
    k(LASH, hips=(0.03, -0.10, -0.17), hipr=(8, 0, 12), spine=(8, 0, 6), chest=(8, 0, 6), look=(0, 4, 0), at=(-0.06, -0.56, 0.36), blade=(356, 4), polr=(-0.8, 0.2, -0.5))
    k(LASH + 0.10, hips=(0.04, -0.12, -0.18), hipr=(8, 0, 26), spine=(8, 0, 12), chest=(8, 0, 14), at=(0.10, -0.52, 0.28), blade=(402, -4), polr=(-0.7, 0.0, -0.7))
    k(LASH + 0.24, hips=(0.04, -0.12, -0.17), hipr=(7, 0, 30), spine=(7, 0, 14), chest=(7, 0, 16), look=(-6, 2, 0), at=(0.10, -0.47, 0.30), blade=(420, 4), polr=(-0.7, 0.0, -0.7))
    k(0.79, lh=(0.28, -0.50, 0.30), lfin=(-8, 6), lpalm=(-60, -40), lhand=(0.2, 0.1)).key(LASH + 0.02, lh=(0.50, -0.24, 0.24), lfin=(30, -12), lpalm=(-60, -20), lhand=(0.5, 0.0)).key(LASH + 0.24, lh=(0.52, -0.02, 0.22), lfin=(58, -24), lpalm=(-40, -10), lhand=(0.6, 0.0))
    k(1.50, hips=(0.02, -0.05, -0.10), hipr=(5, 0, 14), spine=(5, 0, 2), chest=(4, 0, 0), look=(2, 2, 0), at=(-0.28, -0.42, 0.34), blade=(352, 50), polr=(-0.8, 0.5, -0.4))
    k(1.18, slide=-0.62).key(1.62, slide=-0.10).key(1.80, slide=HOLD)
    k(1.52, world=0).key(1.80, world=1)
    up = planted(*SPOT, yaw=298, lift=0.05)
    k(1.82, at=up["at"], blade=up["blade"])
    k(0.10, lf=(0.055, -0.07, 0, 0, 15)).key(0.22, lf=(0.07, -0.12, 0.05, 6, 16)).key(0.38, lf=(0.09, -0.12, 0, 0, 18)).key(0.70, lf=(0.09, -0.12, 0, 2, 18)).key(0.80, lf=(0.08, -0.28, 0.07, -8, 14)).key(0.91, lf=(0.08, -0.40, 0, 0, 12)).key(1.40, lf=(0.08, -0.40, 0, 0, 12)).key(1.56, lf=(0.06, -0.24, 0.05, 8, 14)).home(1.74, "lf")
    k(0.22, rf=(0.07, 0.14, 0, 0, 30)).key(0.74, rf=(0.07, 0.14, 0, 2, 30)).key(0.94, rf=(0.07, 0.16, 0, 24, 26)).key(1.40, rf=(0.07, 0.16, 0, 22, 26)).home(1.80, "rf")
    k(0.30, ember=1).key(0.5, ember=1.16).key(LASH, ember=1.2).key(1.4, ember=1)
    s.home()
    return F.scored("SmokeSwing", s, follow=False)


KNOCKS = (0.36, 0.68, 1.02)
SEND = 1.72     # her hand sends them


def swarm_call():
    """II. Schwarmruf: three knocks. The hive answers, the swarm rises above her, and her hand
    shows it the way. What comes back brings honey."""
    L = 3.1
    s = action("SwarmCall", L, lag=dict(hips=-0.02))
    k = s.key
    st = lambda up, dx=0.0: planted(SPOT[0], SPOT[1], lift=up)["at"]
    for i, t in enumerate(KNOCKS):
        hi, dip = (0.15, 0.17, 0.27)[i], (0.045, 0.055, 0.12)[i]
        k(t - 0.13, at=st(hi), hips=(0.0, 0.015, -0.005), chest=(-5 - 3 * i, 0, -8), spine=(-1 - 2 * i, 0, -4))
        k(t, at=st(0.0), hips=(0.0, -0.01, -0.03 - dip), chest=(10 + 3 * i, 0, 0), spine=(7 + 2 * i, 0, 0), rest=True)
        k(t + 0.05, at=st(0.0), rest=True)
    k(0.20, look=(2, 6, 0), lh=(0.55, -0.17, 0.40), lfin=(54, 22), lpalm=(-10, 70), lhand=(0.3, 0.0))
    k(0.70, look=(0, 10, 4), lh=(0.55, -0.16, 0.50), lfin=(50, 36), lpalm=(-10, 58), lhand=(0.4, 0.0))
    k(1.02, look=(0, 12, 0), lh=(0.53, -0.22, 0.40), lfin=(46, 20), lpalm=(-10, 60), lhand=(0.2, 0.2))
    # they rise: she leans back and lifts them up
    k(1.38, hips=(-0.01, 0.05, -0.02), hipr=(-4, 0, 14), spine=(-6, 0, 4), chest=(-8, 0, 8), look=(16, -20, -6), lh=(0.44, -0.16, 0.84), lfin=(40, 66), lpalm=(-20, 24), lhand=(0.35, 0.0), poll=(0.9, 0.2, -0.3))
    k(1.52, hips=(-0.02, 0.06, -0.04), hipr=(-5, 0, 18), spine=(-7, 0, 5), chest=(-9, 0, 10), look=(8, -18, -5), lh=(0.44, -0.10, 0.90), lfin=(40, 80), lpalm=(-10, 10), lhand=(0.3, 0.0))
    # and throws them forward
    k(SEND, hips=(0.03, -0.10, -0.13), hipr=(9, 0, -10), spine=(8, 0, -7), chest=(8, 0, -13), look=(0, 2, 0), lh=(0.17, -0.66, 0.46), lfin=(-6, 8), lpalm=(-20, -80), lhand=(0.1, 0.0), poll=(0.8, 0.3, -0.6))
    k(SEND + 0.10, hips=(0.03, -0.12, -0.14), hipr=(10, 0, -12), spine=(8, 0, -8), chest=(8, 0, -15), lh=(0.16, -0.70, 0.44), lfin=(-6, 0), lpalm=(-20, -88))
    k(2.28, hips=(0.03, -0.11, -0.13), hipr=(9, 0, -11), spine=(7, 0, -8), chest=(6, 0, -14), look=(0, 2, 3), lh=(0.17, -0.68, 0.45), lfin=(-4, 4), lpalm=(-20, -84), lhand=(0.2, 0.0))
    # the hand turns over: come home
    k(2.46, lh=(0.24, -0.60, 0.40), lfin=(0, 8), lpalm=(-70, -6))
    k(2.62, hips=(0.02, -0.04, -0.06), hipr=(5, 0, 0), spine=(4, 0, -4), chest=(3, 0, -6), look=(12, 8, 8), lh=(0.32, -0.46, 0.30), lfin=(6, 14), lpalm=(-10, 78), lhand=(0.2, 0.0), poll=(0.75, 0.5, -0.5))
    k(1.40, polr=(-0.8, 0.5, -0.4), at=st(0.0)).key(2.4, at=st(0.0))
    k(1.44, lf=(0.055, -0.07, 0, 0, 15)).key(1.56, lf=(0.05, -0.20, 0.07, -8, 12)).key(1.70, lf=(0.05, -0.32, 0, 0, 10)).key(2.34, lf=(0.05, -0.32, 0, 0, 10)).key(2.50, lf=(0.055, -0.18, 0.05, 8, 13)).home(2.66, "lf")
    k(1.40, rf=(0.055, 0.08, 0, 0, 24)).key(1.74, rf=(0.055, 0.08, 0, 22, 24)).key(2.30, rf=(0.055, 0.08, 0, 20, 24)).home(2.62, "rf")
    k(0.30, honey=1, hum=0).key(0.40, honey=1.05, hum=0.8).key(0.60, hum=0.3).key(0.72, honey=1.08, hum=1.3).key(0.94, hum=0.6).key(1.06, honey=1.12, hum=2.4).key(1.40, hum=1.4).key(1.9, hum=0.3, honey=1.0).key(2.7, hum=0.0)
    s.home()
    return F.scored("SwarmCall", s, follow=False)


def hit():
    s = action("Hit", 0.90, lag={})
    k = s.key
    k(0.07, hips=(0.03, 0.09, -0.06), hipr=(-8, 4, 20), spine=(-8, 4, 6), chest=(-9, 5, 8), look=(18, -10, 10), lh=(0.54, -0.16, 0.40), lfin=(52, 34), lpalm=(-20, 40), lhand=(0.8, 0.0))
    k(0.18, hips=(0.03, 0.13, -0.10), hipr=(-5, 4, 22), spine=(-4, 4, 8), chest=(-6, 5, 9), look=(14, 0, 8), lh=(0.54, -0.10, 0.32), lfin=(50, 24), lpalm=(-20, 30), lhand=(0.5, 0.1))
    k(0.44, hips=(0.01, 0.05, -0.09), hipr=(7, 0, 12), spine=(7, 0, -3), chest=(8, 0, -5), look=(4, 6, 0), lh=(0.46, -0.24, 0.20), lfin=(34, 6), lpalm=(-20, 60), lhand=(0.1, 0.2))
    k(0.03, rf=(0.055, 0.08, 0, 0, 24)).key(0.12, rf=(0.055, 0.19, 0.04, 10, 26)).key(0.20, rf=(0.06, 0.26, 0, 4, 28)).key(0.46, rf=(0.06, 0.26, 0, 8, 28)).key(0.58, rf=(0.055, 0.17, 0.04, 14, 26)).home(0.72, "rf")
    k(0.10, lf=(0.055, -0.07, 0, -9, 15)).key(0.26, lf=(0.055, -0.07, 0, 0, 15))
    st = planted(SPOT[0], SPOT[1] + 0.05, pitch=93)
    k(0.10, at=st["at"], blade=st["blade"]).key(0.30, at=st["at"], blade=(-62, 92))
    k(0.02, hum=0).key(0.10, hum=2.2, honey=0.8).key(0.5, hum=0.4, honey=1).key(0.8, hum=0)
    s.home()
    return F.scored("Hit", s, follow=False)


def death():
    """Her knees give way and she sits down hard. The hive holds her up. The light in the combs
    goes out and the swarm flies on."""
    L = 4.4
    s = action("Death", L, lag={})
    k = s.key
    k(0.10, hips=(0.03, 0.10, -0.07), hipr=(-9, 4, 18), spine=(-9, 4, 6), chest=(-10, 5, 8), look=(18, -14, 10), lh=(0.54, -0.16, 0.40), lfin=(52, 34), lpalm=(-20, 40), lhand=(0.8, 0))
    k(0.52, hips=(0.0, 0.03, -0.14), hipr=(9, 0, 8), spine=(9, 0, -2), chest=(10, 0, -4), look=(0, 20, 6), lh=(0.12, -0.36, 0.32), lfin=(-70, 14), lpalm=(-170, 0), lhand=(0.4, 0.2), poll=(0.9, 0.1, -0.5))
    # she holds on to the staff and slides down
    k(1.00, hips=(0.01, 0.05, -0.34), hipr=(12, 2, 6), spine=(10, 0, -3), chest=(9, 2, -5), look=(-6, 24, 4), lh=(0.12, -0.38, 0.28), lfin=(-70, 14), lpalm=(-170, 0))
    k(1.34, hips=(0.03, 0.16, -0.58), hipr=(-2, 2, 6), spine=(5, 0, -3), chest=(6, 0, -4), look=(0, 14, 2), lh=(0.34, -0.20, 0.16), lfin=(10, -20), lpalm=(-60, -40), lhand=(0.5, 0.0))
    k(1.56, hips=(0.03, 0.24, -0.752), hipr=(-14, 1, 5), spine=(-1, 0, -2), chest=(3, 0, -3), look=(4, -6, -4), lh=(0.42, -0.10, -0.02), lfin=(20, -50), lpalm=(-40, -40), lhand=(0.3, 0.0), rest=True)
    k(1.72, hips=(0.03, 0.24, -0.730), hipr=(-12, 1, 5), spine=(1, 0, -2), chest=(5, 0, -3), look=(6, 10, 0))
    k(1.95, hips=(0.03, 0.24, -0.752), hipr=(-14, 1, 5), spine=(1, 0, -2), chest=(4, 0, -3), look=(8, 8, 2), rest=True)
    # one last look up at them
    k(2.70, look=(20, -22, -4), chest=(-1, 0, -1), lh=(0.40, -0.26, 0.10), lfin=(16, 10), lpalm=(0, 76), lhand=(0.2, 0.1), poll=(0.8, 0.4, -0.5))
    k(3.10, look=(22, -20, -4), chest=(-1, 0, -1), lh=(0.40, -0.28, 0.12), lfin=(16, 14), lpalm=(0, 76), lhand=(0.1, 0.1))
    k(3.72, look=(14, 34, 14), chest=(6, 2, -2), spine=(4, 1, -2), lh=(0.36, -0.22, -0.085), lfin=(10, -8), lpalm=(0, 78), lhand=(0.1, 0.2), rest=True)
    k(L, hips=(0.03, 0.24, -0.752), hipr=(-14, 1, 5), spine=(4, 1, -2), chest=(7, 2, -2), look=(14, 38, 15), lh=(0.36, -0.22, -0.09), lfin=(10, -10), lpalm=(0, 78), lhand=(0.1, 0.2), rest=True)
    k(0.30, lf=(0.055, -0.07, 0, 0, 15)).key(0.60, lf=(0.07, -0.10, 0, 4, 15)).key(1.00, lf=(0.08, -0.14, 0, 0, 16)).key(1.30, lf=(0.09, -0.36, 0.03, -12, 16)).key(1.56, lf=(0.11, -0.55, 0.0, -24, 18)).key(1.72, lf=(0.11, -0.56, 0.0, -32, 20)).key(L, lf=(0.11, -0.57, 0.0, -34, 26))
    k(0.10, rf=(0.055, 0.08, 0, 0, 24)).key(0.24, rf=(0.055, 0.17, 0.04, 14, 26)).key(0.38, rf=(0.06, 0.20, 0, 8, 26)).key(0.90, rf=(0.06, 0.20, 0, 34, 20)).key(1.16, rf=(0.07, 0.04, 0.05, 20, 18)).key(1.40, rf=(0.08, -0.16, 0.03, 0, 16)).key(1.60, rf=(0.10, -0.42, 0.0, -8, 18)).key(1.80, rf=(0.10, -0.46, 0.0, -20, 22)).key(L, rf=(0.10, -0.47, 0.0, -22, 28))
    # the staff: she lets go of it as she sits
    a0 = planted(SPOT[0], SPOT[1] + 0.05, pitch=93)
    k(0.12, at=a0["at"], blade=a0["blade"]).key(0.60, blade=(-62, 87))
    k(0.70, slide=HOLD, at=planted(*SPOT)["at"]).key(1.34, slide=-0.30, at=planted(*SPOT, slide=-0.30, pitch=85)["at"], blade=(-62, 85))
    k(0.6, polr=(-0.8, 0.5, -0.4)).key(1.0, polr=(-0.5, 0.9, -0.2)).key(1.4, polr=(-0.7, 0.7, -0.2))
    k(1.36, hold=1).key(1.50, hold=0)
    k(1.40, rh=(-0.42, -0.24, 0.10), rfin=(-14, -10), rpalm=(40, -60), rhand=(0.4, 0.0)).key(1.60, rh=(-0.42, -0.14, -0.02), rfin=(-24, -40), rpalm=(40, -40), rhand=(0.2, 0.1)).key(1.95, rh=(-0.40, -0.20, -0.07), rfin=(-22, -14), rpalm=(30, -76), rhand=(0.1, 0.2)).key(L, rh=(-0.40, -0.20, -0.075), rfin=(-22, -14), rpalm=(30, -76), rhand=(0.1, 0.25))
    base = V((SPOT[0], SPOT[1], 0.0))
    lie = lambda pitch, yaw=-50, z=0.0: dict(wat=tuple(base + V((0, 0, z)) + aim(yaw, pitch) * STAFF), wblade=(yaw, pitch))
    k(0.0, **lie(87, -62)).key(1.40, **lie(85, -62)).key(1.62, **lie(74, -44)).key(1.80, **lie(48, -32)).key(1.96, **lie(6, -24, 0.03), rest=True).key(2.05, **lie(9, -23, 0.03)).key(2.16, **lie(4, -22, 0.03), rest=True).key(L, **lie(4, -22, 0.03), rest=True)
    k(1.9, wedge=0).key(2.2, wedge=62).key(L, wedge=62)
    k(1.96, ember=1).key(2.10, ember=0.5).key(2.3, ember=0.85).key(3.0, ember=0.6).key(3.5, ember=0)
    k(0.05, hum=0).key(0.14, hum=2.0).key(0.5, hum=0.4).key(1.50, hum=0.4).key(1.60, hum=2.6).key(2.2, hum=0.6).key(3.0, hum=0)
    k(2.4, honey=1).key(3.0, honey=0.7).key(3.3, honey=0.85).key(3.9, honey=0)
    return F.scored("Death", s, follow=False, ground=True, still=("Apron",), loose=("Weapon", "Smoker", "Hive", "LeftHand", "RightHand", "LeftSkirt", "RightSkirt", "Apron", "Jar", "Brush"))


def victory():
    """She lifts the smoker high and swings it slowly, a blessing; the swarm dances round her."""
    L = 3.6
    s = action("Victory", L, lag={})
    k = s.key
    k(0.12, at=planted(*SPOT, lift=0.07)["at"]).key(0.22, at=planted(*SPOT, lift=0.10)["at"])
    k(0.30, hips=(0, 0.01, -0.10), hipr=(8, 0, 8), spine=(6, 0, 0), chest=(6, 0, -4), look=(2, 12, 0), world=0, slide=-0.08, at=(-0.40, -0.34, 0.24), blade=(-56, 78), lh=(0.32, -0.34, 0.06), lfin=(4, -10), lpalm=(-20, 50), lhand=(0.1, 0.3))
    k(0.82, hips=(0, 0.0, 0.0), hipr=(-3, 0, 8), spine=(-5, 0, 0), chest=(-8, 0, 0), look=(-8, -18, -4), slide=-0.28, at=(-0.40, -0.22, 0.74), blade=(-62, 74), lh=(0.52, -0.22, 0.44), lfin=(36, 24), lpalm=(-10, 62), lhand=(0.15, 0.0), polr=(-0.9, 0.2, -0.2), poll=(0.8, 0.5, -0.5))
    k(1.40, hips=(0.02, 0.0, 0.0), hipr=(-3, 2, 8), spine=(-5, 2, 0), chest=(-8, 2, 0), look=(-4, -20, 4), at=(-0.36, -0.22, 0.76), blade=(-62, 88))
    k(2.00, hips=(-0.02, 0.0, 0.0), hipr=(-3, -2, 8), spine=(-5, -2, 0), chest=(-8, -2, 0), look=(6, -20, 6), at=(-0.40, -0.22, 0.75), blade=(-62, 72), lh=(0.53, -0.22, 0.50), lfin=(36, 30), lpalm=(-10, 62), lhand=(0.1, 0.0))
    k(2.46, hips=(0.0, 0.0, 0.0), hipr=(-2, 0, 8), spine=(-3, 0, 0), chest=(-5, 0, 0), look=(14, -8, 6), slide=-0.28, at=(-0.38, -0.23, 0.74), blade=(-62, 86), polr=(-0.9, 0.2, -0.2), poll=(0.8, 0.5, -0.5))
    k(2.86, hips=(0.0, 0.0, -0.04), look=(12, 8, 4), slide=-0.02, at=(-0.42, -0.28, 0.24), blade=(-62, 84))
    up = planted(*SPOT, lift=0.05)
    k(2.72, world=0).key(3.06, world=1, at=up["at"], blade=up["blade"], slide=HOLD)
    k(3.18, at=BASE["at"], hips=(0.012, 0, -0.055), chest=(6, 0, -4))
    k(0.5, hum=0).key(0.9, hum=0.9).key(2.2, hum=0.6).key(3.0, hum=0)
    s.home()
    return F.scored("Victory", s, follow=False)


def springs():
    out = []
    th = lambda sd, a, b: (f"{sd}UpLeg", a, b)
    for sd, s in SIDES:
        out.append(Spring([f"{sd}SkirtFront{i}" for i in (1, 2, 3)], stiff=0.15, damp=0.68, gravity=0.60, soften=0.9, floor=0.05, lay=True, bend=40, sail=0.35, avoid=[th(sd, 0.165, 0.130), (f"{sd}Leg", 0.125, 0.11)], side=(0.55 * s, -1, 0.35)))
        out.append(Spring([f"{sd}SkirtBack{i}" for i in (1, 2, 3)], stiff=0.11, damp=0.70, gravity=0.70, soften=0.9, floor=0.07, lay=True, bend=85, sail=0.65, avoid=[th(sd, 0.175, 0.140), (f"{sd}Leg", 0.13, 0.115)], side=(0.25 * s, 1, 0.35)))
    out.append(Spring(["Apron1", "Apron2", "Apron3"], stiff=0.20, damp=0.60, gravity=0.85, soften=0.92, floor=0.06, lay=True, bend=36, sail=0.04, avoid=[th("Left", 0.155, 0.14), th("Right", 0.155, 0.14), ("LeftLeg", 0.13, 0.11), ("RightLeg", 0.13, 0.11)], side=(0, -1, 0.15)))
    out.append(Spring(["Jar"], stiff=0.06, damp=0.90, gravity=0.7, avoid=[th("Left", 0.19, 0.18)], side=(0.7, -0.8, 0.1), floor=0.03))
    out.append(Spring(["Brush"], stiff=0.06, damp=0.90, gravity=0.7, avoid=[th("Right", 0.165, 0.15)], side=(-1, -0.4, 0.1), floor=0.03))
    out.append(Spring(["Hive"], stiff=0.55, damp=0.55, gravity=0.0, bend=4))
    out.append(Spring(["SmokerChain", "Smoker"], stiff=0.065, damp=0.905, gravity=1.3, soften=0.9, floor=0.08))
    return out


def build():
    r = rig()
    ms = meshes(r)
    for m in ms:
        m.scale(K)
    r.scaled(K)
    todo = (idle, walk, charge, retreat, smoke_swing, swarm_call, hit, victory, death)
    if "CLIPS" in os.environ:
        names = os.environ["CLIPS"].lower().split(",")
        todo = [f for f in todo if f.__name__.replace("_", "") in names]
    clips = [F.apose(((-0.92, -0.05, STAFF), (0, 0, 1), (-1, -0.3, 0))), *[f() for f in todo]]
    if "CHECK" in os.environ:
        F.strain(clips, skip=("Weapon", "Smoker"))
    return dict(meshes=ms, rig=r, clips=clips, springs=springs(), options=dict(gradient=0.06, whole_facets=True, ao_inset=0.22, ao_floor={"cloth": 0.45}, apart=("Weapon", "Smoker")),
                sheet=[("rest", 0, 0), ("rest", 90, 0), ("rest", 180, 0), ("rest", 32, 8)])
