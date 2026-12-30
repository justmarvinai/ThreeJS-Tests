"""Eskil, der Weißhirschjäger: rare hero, designed here (no reference picture).

He shot the last white stag. Now its antlers grow on him: its skull is his face, its antlers are his
bow, and what he looses from the empty string is the stag itself.

Unit while modelling: centimetres, `K` turns them into metres. X = his left, -Y = front, Z = up.
The bind pose is an A-pose. The bow lives in the left fist (bone "Offhand"): bow space B(s, e, f) has
s along the grip towards the upper limb, e towards the enemy, f across. The arrow is the bone "Weapon";
`dress` puts it into the fingers, on the string or into the air.
"""
import math
import os
import random

from kit import *
from kit.armor import *
from kit.fighter import *
from kit.parts import *

K = 0.01

MOSS, MOSSL, MOSSD, MOSSX = "#4b5633", "#64723f", "#373f29", "#23281c"
COATC, COATL, COATD = "#363a2a", "#434834", "#2a2d21"        # the coat: nearly the colour of bark
CLOAK, CLOAKL, CLOAKD = "#3c4634", "#4b5640", "#2d3528"
BONE, BONEL, BONED, BONEX = "#d6ccb2", "#ebe3cc", "#a8987a", "#6a5a43"
HORN, HORNL, HORND = "#bda886", "#dccfae", "#7d6546"      # antler: darker than the skull, brown at the burr
RED, REDL, REDD = "#6d3f2a", "#8a553a", "#472819"         # red-brown leather
SUIT, SUITL, VOID = "#2e2a23", "#3d372d", "#080906"
FUR = ("#8d8c88", "#a6a49d", "#6b6b6a", "#bcb9af")
ROOT, ROOTL, ROOTD = "#77624a", "#93795a", "#574634"
WISP, WISPL, WISPD = "#b6ff6a", "#dcffa0", "#86e23c"
PALE, WARM = "#e9e0c8", "#e4d3ab"

S = Maker(pale=PALE, warm=WARM, wall="#1d1812", gold=(BONE, BONEL, BONED), iron=("#50504c", "#6a6a64", "#383835", "#8d8c84"), strap=(RED, REDD), wood=("#6b5138", "#84683f", "#4a3727"))
SIDES = (("Left", 1), ("Right", -1))


def tones(m, cols, seed=0, mat=None, where=None):
    return mottle(m, cols, seed, mat, where)


# ------------------------------------------------------------------ skeleton
SH = P(22.5, 1.5, 159)
ARM = Arm(SH, 53, 29, 55.5, 0.225)
AP, HP = ARM.at, ARM.hand
EA, EH = ARM.along, ARM.out
GRIP_L, GRIP_R = ARM.grip, V((-ARM.grip.x, ARM.grip.y, ARM.grip.z))
B = lambda s, e, f=0.0: GRIP_L + V((0, -1, 0)) * s + EA * e + EH * f
PELVIS_Z = 104.0

TIP_S, TIP_E = 74.0, -17.0     # where the string is tied to the limbs, seen from the grip
REST_S = 8.4                   # height of the arrow over the middle of the bow hand
HINGE = (13.0, 40.0)           # the limbs bend here
NOCK_BACK = 4.0                # arrow: from the middle of the fist back to its nock
SHAFT = 86.0                   # and forward to its point
NECK = P(0, 0, 165)
MANTLE = [P(9, 12.5, 160), P(11, 17.5, 137), P(12.5, 20, 113), P(14, 22, 90), P(15.5, 24, 68)]
COAT = [P(10, 12, 103), P(12, 15, 82), P(13.5, 17.5, 61), P(15, 19, 40)]
FLAP = [P(13.5, -10.5, 103), P(16, -13.5, 84), P(18, -15.5, 64)]


def rig():
    r = humanoid(dict(
        hips=P(0, 0, PELVIS_Z), spine=P(0, 0.5, 116), chest=P(0, 1, 131), neck=P(0, 1.5, 162), head=P(0, -0.5, 171), top=P(0, -1, 196),
        shoulder=P(6.5, 1.5, 160), arm=SH, elbow=AP(29, 0, 0), wrist=AP(55.5, 0, 0), fingers=HP(65, 0, 0),
        leg=P(10, 0, 100), knee=P(12.4, -0.5, 56), ankle=P(13.8, 1.5, 11), toe=P(16, -12, 3), toeEnd=P(17.4, -25, 3),
    ))
    ARM.bones(r)
    for sd, s in SIDES:
        m = lambda p: V((p.x * s, p.y, p.z))
        r.add(f"{sd}Pauldron", m(P(18, 1.5, 166)), m(P(36, 1.5, 158)), f"{sd}Shoulder")
        r.add(f"{sd}Knee", m(P(12.4, -2, 56)), m(P(12.4, -14, 56)), f"{sd}UpLeg")
        r.chain(f"{sd}Coat", [m(p) for p in COAT], "Hips")
        r.chain(f"{sd}Flap", [m(p) for p in FLAP], "Hips")
    r.chain("Mantle", MANTLE, "Chest")
    r.heel_y = 9.5
    # bow: two limbs that bend at two places, the string in two halves
    r.add("Offhand", GRIP_L, GRIP_L + V((0, -10, 0)), "LeftHand")
    for n, s in (("Up", 1), ("Low", -1)):
        r.add(f"Bow{n}1", B(s * HINGE[0], 0), B(s * HINGE[1], 2), "Offhand")
        r.add(f"Bow{n}2", B(s * HINGE[1], 2), B(s * TIP_S, TIP_E), f"Bow{n}1")
        r.add(f"String{n}", B(s * TIP_S, TIP_E), B(REST_S, TIP_E), f"Bow{n}2")
    r.chain("Charm", [B(TIP_S + 1, TIP_E + 5), B(TIP_S + 1, TIP_E + 5) + V((0, 0, -9)), B(TIP_S + 1, TIP_E + 5) + V((0, 0, -20))], "BowUp2")
    r.add("Weapon", GRIP_R, GRIP_R + V((0, -10, 0)), "RightHand")
    r.add("ArrowTip", ARM.weapon(SHAFT - 2, 0, 0), ARM.weapon(SHAFT + 2, 0, 0), "Weapon")
    r.add("Arrow2", P(0, 0, 60), P(0, 0, 70), "Root")
    r.add("StringHand", B(REST_S, TIP_E), B(REST_S + 4, TIP_E), "Offhand")   # middle of the string: anchor for light
    r.add("Eyes", skull(0, 15, 0), skull(0, 15, 6), "Head")
    r.add("HipKnife", P(17.5, 4, 101), P(19, 8, 78), "Hips")
    r.add("Horn", P(-17.5, 4, 100), P(-19, 6, 86), "Hips")
    for i, (x, y, z) in enumerate(STRANDS):
        r.add(f"Strand{i+1}", P(x, y, z), P(x, y, z - 13), "Head")
    return r


# ------------------------------------------------------------------ the skull of the stag
SK_O, SK_A, SK_H = P(0, 0.0, 192.5), V((0, -0.70, -0.714)), V((0, -0.714, 0.70))


def skull(x, u, h):
    """x sideways, u from the crown to the muzzle, h out of the forehead."""
    return SK_O + V((x, 0, 0)) + SK_A * u + SK_H * h


ORBIT = V((7.3, 14.8, 1.6))                                         # in (x, u, h)
ORB_N = V((0.70, 0.06, 0.71)).normalized()
ORB_U = (V((0, 1, 0)) - ORB_N * ORB_N.y).normalized()               # towards the muzzle
ORB_V = ORB_N.cross(ORB_U)                                          # which side is up is fixed below


def orbit(a, r=4.0, out=0.0, k=0.86):
    q = ORBIT + ORB_U * (r * math.cos(rad(a))) + ORB_V * (r * k * math.sin(rad(a))) + ORB_N * out
    return q


def skull_mesh():
    """Hand-set points of the right half (+X); the left one is its mirror image."""
    p = dict(
        T0=(0, -5, -5.5), T1=(0, 0, 1.6), T2=(0, 6, 5.6), T3=(0, 13, 7.0), T4=(0, 20, 6.2), T5=(0, 27, 5.4), T6=(0, 32, 5.0),
        N3=(3.1, 13.5, 6.6), N4=(2.7, 20, 5.8), N5=(2.6, 27, 4.8), N6=(1.7, 31.4, 4.3),
        K0=(4.4, -5, -6.2), K1=(5.0, 0, 0.6), K2=(5.2, 6, 5.0), KO=(7.6, 5.0, 3.4), S1=(8.4, 1, -3.6), S2=(8.2, 9, -2.8), S0=(6.4, -5, -9),
        C1=(8.5, 20.2, -2.4), C2=(6.6, 25.5, -1.2), M1=(4.6, 27, 2.0), M2=(3.6, 33.0, 1.5), M3=(2.4, 38.6, 0.4), M4=(0.9, 42.6, 0.0), Mc=(0, 42.2, 0.4),
        L1=(7.4, 10, -6.4), L2=(7.6, 19, -6.2), L3=(5.8, 26, -5.4), L4=(4.4, 32.6, -3.4), L5=(2.9, 38.6, -2.4), L6=(1.0, 43.0, -1.9), Lc=(0, 42.6, -1.9),
    )
    p = {k: V(v) for k, v in p.items()}
    up = 1 if ORB_V.z > 0 or ORB_V.x < 0 else -1
    # orbit corners: 0 = towards the muzzle, then over the brow, back, and below
    for i in range(8):
        p[f"O{i}"] = orbit(up * (22.5 + 45 * i))
    f = [("T0 K0 K1 T1", 0), ("T1 K1 K2 T2", 1), ("K0 S0 S1 K1", 0), ("K1 S1 KO K2", 0), ("S1 S2 KO", 2),
         ("T2 K2 N3 T3", 1), ("T3 N3 N4 T4", 1), ("T4 N4 N5 T5", 0), ("T5 N5 N6 T6", 1),
         ("K2 KO O2", 1), ("K2 O2 O1 N3", 1), ("KO O3 O2", 1), ("KO S2 O4 O3", 2), ("N3 O1 O0 N4", 0), ("O0 M1 N5 N4", 0), ("O0 O7 C2 M1", 2), ("S2 O5 O4", 2), ("O5 S2 L1 O6", 2), ("O6 L1 C1", 2), ("O7 O6 C1", 0), ("O7 C1 C2", 2),
         ("L1 L2 C1", 2), ("C1 L2 L3 C2", 3), ("M1 C2 L3 L4 M2", 2), ("N5 M1 M2 N6", 0), ("M2 L4 L5 M3", 2), ("M3 L5 L6 M4", 0), ("Mc M4 L6 Lc", 1)]
    cols = (BONE, BONEL, mix(BONE, BONED, 0.5), BONED)
    pts_ = {k: skull(*v) for k, v in p.items()}
    c = {"T0", "T1", "T2", "T3", "T4", "T5", "T6", "Mc", "Lc"}
    faces_ = mirrored_faces([(a, cols[k]) for a, k in f], c)
    m = facets(mirrored_points(pts_, c), faces_, "bone", 0.05).facing(skull(0, 14, -4))
    return m, p


def antler(path, radii, seed, n=6, tip=True, cols=(HORN, HORNL, HORND), sharp=0.4):
    """Beam or tine: grooved, brown at the root, pale and polished at the point."""
    rnd = random.Random(seed)
    pts_ = [V(q) for q in path]
    k = len(pts_)
    m = tube([q + (V([rnd.uniform(-sharp, sharp) for _ in range(3)]) if 0 < i < k - 1 else V((0, 0, 0))) for i, q in enumerate(pts_)], radii, n, cols[0], "bone", jit=0.07)
    for i in range(len(m.f)):
        b = min(i // n, k - 2) / max(k - 2, 1)
        c = mix(cols[2], cols[0], min(b * 2.4 + rnd.uniform(-0.15, 0.25), 1) if tip else 1)
        m.col[i] = mix(c, cols[1], max(b - 0.35, 0) * 1.3 * rnd.uniform(0.7, 1.1)) if tip else rnd.choice((cols[0], cols[2]))
    return S.edges(m, 0.14, 0.34, 24, BONEL)


def curve(*c, n=6):
    return bezier(*[V(q) for q in c], n=n)


# the living antler of his left side, and the broken one of his right (written on +X, then mirrored)
BEAM_L = [(4.8, -2.6, 194.6), (10.5, -0.4, 200.0), (22.0, 5.5, 204.5), (35.5, 8.5, 209.5), (46.0, 6.0, 218.5), (49.5, -1.5, 229.0)]
BEAM_R = [(4.8, -2.6, 194.6), (10.0, 0.0, 200.5), (20.0, 6.0, 206.0), (31.0, 10.0, 211.0), (39.5, 9.5, 219.0)]
STRANDS = ((28.0, 7.0, 205.0), (41.0, 7.4, 212.5), (-26.0, 8.4, 207.0))


def antlers():
    out = []
    rl = [3.5, 3.2, 2.9, 2.7, 2.45, 2.0]
    L = lambda *a, **k: out.append(antler(*a, **k))
    L(BEAM_L, rl, 1)
    # brow tine, bez, long tray, two at the back and the crown of three
    L(curve((8.0, -2.0, 198.0), (12.0, -13, 195.5), (15.5, -21, 200.0), (13.5, -25, 209.5), n=5), [2.2, 2.0, 1.65, 1.15, 0.08], 2)
    L(curve((14.0, 0.8, 201.5), (20.5, -8.0, 202.5), (23.0, -14, 208.0), (21.5, -15.5, 216), n=5), [1.9, 1.75, 1.4, 0.95, 0.08], 3)
    L(curve((32.5, 8.0, 208.5), (38.5, -4.5, 210), (41.0, -12.0, 216), (38.5, -15.5, 227.5), n=5), [2.15, 1.95, 1.55, 1.1, 0.08], 4)
    L(curve((43.5, 7.0, 215.8), (52, 10.5, 217.5), (59, 10.5, 224), (60.5, 6.5, 234), n=5), [1.95, 1.7, 1.35, 0.95, 0.08], 5)
    L(curve((49.3, -1.0, 228.0), (52.5, -6, 234.5), (50.0, -12.0, 240), (44.0, -15.0, 243.5), n=5), [1.95, 1.65, 1.3, 0.9, 0.08], 6)
    L(curve((49.4, -0.8, 228.2), (49.0, 2.6, 236), (44.0, 3.4, 243), (36.0, 0.0, 247.5), n=5), [1.8, 1.6, 1.3, 0.85, 0.08], 7)
    # the other side: snapped off where the crown began
    r = []
    R = lambda *a, **k: r.append(antler(*a, **k))
    R(BEAM_R, [3.5, 3.2, 2.9, 2.7, 2.7], 11)
    R(curve((7.8, -2.0, 198.4), (11.0, -11.5, 197.5), (13.8, -17.5, 202), (12.5, -21, 210), n=5), [2.2, 2.0, 1.6, 1.1, 0.08], 12)
    R(curve((26.5, 8.6, 209.2), (32.5, -1.5, 212.5), (35.0, -9.5, 218.5), (31.5, -14.0, 230), n=5), [2.1, 1.9, 1.55, 1.1, 0.08], 14)
    R([(14.4, 2.4, 203.0), (19.0, -4.2, 205), (21.0, -7.4, 207.0)], [1.85, 1.7, 1.55], 13, tip=False)
    c, d = V((39.5, 9.5, 219.0)), V((0.62, -0.04, 0.78)).normalized()
    s, t = d.orthogonal().normalized(), None
    t = d.cross(s)
    rnd = random.Random(5)
    for i in range(5):  # splinters of the break
        a = TAU * i / 5
        q = c + (s * math.cos(a) + t * math.sin(a)) * 1.7
        l = rnd.uniform(2.4, 7.4)
        r.append(tube([q - d * 1.0, q + d * l * 0.4, q + d * l + (q - c) * 0.25], [1.15, 0.9, 0.05], 3, rnd.choice((BONEL, BONE, HORNL)), "bone", jit=0.06))
    q, d2 = V((21.0, -7.4, 207.0)), V((0.5, -0.75, 0.45)).normalized()
    for i in range(4):
        o = q + V((rnd.uniform(-0.7, 0.7), rnd.uniform(-0.3, 0.3), rnd.uniform(-0.7, 0.7)))
        r.append(tube([o - d2 * 0.8, o + d2 * rnd.uniform(1.0, 2.6)], [0.75, 0.06], 3, BONEL, "bone", jit=0.06))
    out += [m.mirrored() for m in r]
    # burrs: the pearled collar where an antler meets the skull
    for s_ in (1, -1):
        c = V((5.3 * s_, -2.4, 195.2))
        ax = V((0.62 * s_, 0.12, 0.72)).normalized()
        a, b_ = ax.orthogonal().normalized(), None
        b_ = ax.cross(a)
        rg = lambda rr, h, j: [c + ax * h + (a * math.cos(TAU * i / 9) + b_ * math.sin(TAU * i / 9)) * rr * (1.0 + (0.13 if i % 2 else -0.05) * j) for i in range(9)]
        m = loft([rg(3.3, -2.8, 0), rg(3.9, -1.4, 0.4), rg(5.0, -0.3, 1), rg(4.9, 0.9, 1), rg(3.3, 1.8, 0.4)], HORND, "bone", cols=[BONED, HORND, HORN, HORND], jit=0.1)
        out.append(S.solid(m, 0.16, 0.4, 22, BONEL))
    # moss and lichen that settled on the beams
    spots = []
    rnd = random.Random(9)
    for path, s_, ks in ((BEAM_L, 1, (1.2, 2.1, 2.6, 3.3, 3.9)), (BEAM_R, -1, (1.4, 2.2, 2.9, 3.5))):
        for k in ks:
            i = int(k)
            q = V(path[i]).lerp(V(path[i + 1]), k - i)
            q.x *= s_
            for _ in range(3):
                spots.append((q + V((rnd.uniform(-1.8, 1.8), rnd.uniform(-1.8, 1.8), 1.2)), (rnd.uniform(-0.6, 0.6), rnd.uniform(-0.6, 0.6), 1)))
    out.append(S.tufts(spots, 4.0, 1.7, ("#6f8a3c", "#587032", "#88a04a"), "foliage", 3, 0.3, 4, 0.5))
    out = [m.bind("Head") for m in out]
    # moss that hangs down in strands
    for i, (x, y, z) in enumerate(STRANDS):
        rnd = random.Random(20 + i)
        sp = [((x + rnd.uniform(-1.6, 1.6), y + rnd.uniform(-1, 1), z - 1.0), (rnd.uniform(-0.1, 0.1), rnd.uniform(-0.1, 0.1), -1)) for _ in range(6)]
        out.append(S.tufts(sp, 12.5, 0.85, ("#6f8a3c", "#4f662e", "#7f9850"), "foliage", i, 0.0, 3, 0.14).bind(f"Strand{i+1}"))
    return out


def head(r):
    out = []
    m, p = skull_mesh()
    whole = m.copy()
    out.append(S.finish(m, 0.9, 0.17, 0.55, 13, BONED, BONEX, BONEL, golden=False))
    # thick rim around the orbit, darkness behind it, the wisp in it
    for s in (1, -1):
        fl = lambda v: V((v.x * s, v.y, v.z))
        rings = []
        for i in range(8):
            a = 45 * i + 22.5
            top = 1.0
            rings.append([skull(*fl(orbit(a, 4.5, 0.2))), skull(*fl(orbit(a, 4.35, 1.15 * top))), skull(*fl(orbit(a, 3.45, 1.0 * top))), skull(*fl(orbit(a, 3.25, -0.9)))])
        rim_ = loft(rings, BONEL, "bone", closed=True, jit=0.05)
        for i in range(len(rim_.f)):
            rim_.col[i] = (BONE, BONEL, BONED, BONED)[i % 4]
        out.append(rim_.outward())
        cup = loft([[skull(*fl(orbit(45 * i + 22.5, 3.9 * k, o))) for i in range(8)] for k, o in ((1.0, 0.0), (0.92, -2.2), (0.5, -3.6))], VOID, "matte", cap=(False, True), jit=0)
        cup.outward()
        cup.f = [tuple(reversed(q)) for q in cup.f]
        out.append(cup)
        # a small flame that burns inwards: hot heart, tongue swept back over the brow
        c = skull(*fl(ORBIT + ORB_N * -0.9))
        n = (skull(*fl(ORBIT + ORB_N)) - skull(*fl(ORBIT))).normalized()
        out.append(glowing(ico(1.0, 1, WISPL, "glow").scale(1.75, 1.75, 1.75).move(c), (WISPL, "#ecffc4", WISP), 3).bind("Eyes"))
        back = (skull(*fl(V((2.4, -7, 2.6)))) - skull(0, 0, 0))
        for k, (l, w, tw, sp) in enumerate(((1.0, 1.0, 0.0, 0.0), (0.62, 0.62, 1.1, 1.6), (0.72, 0.62, -1.0, -1.2))):
            q0 = c + n * 0.4 + V((0, 0, tw))
            q1 = c + n * 2.8 + back * 0.34 * l + V((0, 0, tw * 0.8))
            q2 = c + n * 3.6 + back * 0.92 * l + V((s * sp * 0.6, 0, 0.8 + tw * 1.2))
            out.append(glowing(tube([q0, q1, q2], [1.25 * w, 0.9 * w, 0.05], 4, WISP, "glow", jit=0.05), (WISP, WISPD, WISPL if k else WISP), 5 + k).bind("Eyes"))
    # hole of the nose: dark, with the thin wall between
    sk = lambda *a: skull(*a)
    hole = facets({k: sk(*v) for k, v in dict(a=(0, 31, 1.2), b=(2.2, 30.6, 1.8), c=(3.0, 34, -0.4), d=(1.6, 40, -1.0), e=(0, 41, -1.0), d_=(-1.6, 40, -1.0), c_=(-3.0, 34, -0.4), b_=(-2.2, 30.6, 1.8)).items()},
                  [("a b c", VOID), ("a c d e", VOID), ("a e d_ c_", VOID), ("a c_ b_", VOID)], "matte", 0).facing(sk(0, 34, -8))
    out.append(hole)
    out.append(S.solid(loft([[sk(-0.35, 32, 0.4), sk(0.35, 32, 0.4), sk(0.35, 32.4, 3.6), sk(-0.35, 32.4, 3.6)], [sk(-0.3, 40, -0.8), sk(0.3, 40, -0.8), sk(0.3, 39, 0.4), sk(-0.3, 39, 0.4)]], BONED, "bone"), 0.08, 0.3, 20))
    # teeth
    for s in (1, -1):
        for i in range(5):
            u = 19.6 + i * 2.45
            k = i / 4
            x, h = 6.4 - 2.0 * k, -6.4 + 1.9 * k
            t = loft([[sk(s * (x + a * 0.75), u + b_ * 0.95, h + 0.8) for a, b_ in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [sk(s * (x + a * 0.55), u + b_ * 0.9, h - 1.0) for a, b_ in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [sk(s * (x + a * 0.2), u + b_ * 0.5, h - 1.7) for a, b_ in ((-1, -1), (1, -1), (1, 1), (-1, 1))]], BONEL if i % 2 else BONE, "bone", jit=0.06)
            out.append(t.outward())
        # slit before the eye, seams between the bones, cracks
    tree = whole.bvh()
    d = -SK_H
    for s in (1, -1):
        o = sk(0, 0, 60)
        L = lambda pts_, w, c_=BONEX, lift=0.1: out.append(stroke(tree, [(s * -x if False else -s * x, -u) for x, u in pts_], w, o, d, up=-SK_A, lift=lift, col=c_, mat="bone", step=1.6, thick=0.2))
        L([(0.0, 7.0), (0.9, 9.2), (0.1, 11.5), (0.8, 14.0)] if s > 0 else [(0.0, 14.0), (0.5, 16.5), (0.0, 19)], 0.42)
        L([(3.0, 14.0), (3.6, 17.5), (3.0, 21.5), (3.3, 26.0)], 0.36)
    L = lambda pts_, w: out.append(stroke(tree, [(-x, -u) for x, u in pts_], w, sk(0, 0, 60), d, up=-SK_A, lift=0.12, col=BONEX, mat="bone", step=1.4, thick=0.2))
    L([(-1.2, 1.0), (-3.0, 3.4), (-2.2, 6.2), (-4.0, 8.6), (-3.4, 11.4)], 0.62)   # an old crack over the brow: here the arrow went in
    L([(-2.2, 6.2), (0.2, 7.4), (1.4, 9.6)], 0.42)
    # three carved strokes on the nose: his mark
    for i in range(3):
        L([(-1.7, 17.6 + i * 2.3), (0, 18.6 + i * 2.3), (1.7, 17.6 + i * 2.3)], 0.5)
    for m in out:
        if not any(m.w):
            m.bind("Head")
    # hood behind it
    rows, n = [], 10
    prof = [  # y shift, z, half width, front, back
        (1.0, 160.0, 13.0, 10.5, 12.5), (1.4, 166.0, 11.4, 9.4, 11.8), (2.0, 173.0, 11.4, 8.0, 12.6), (2.6, 181.0, 12.0, 6.0, 12.8), (3.0, 188.0, 11.0, 4.8, 11.4), (3.6, 193.0, 8.0, 3.8, 8.0), (4.4, 195.4, 3.4, 1.8, 3.6)]
    hood = S.soft([oval(z, w, f_, b_, n, y=y) for y, z, w, f_, b_ in prof], [CLOAKD, CLOAKD, CLOAK, CLOAK, CLOAKL, CLOAKL], "cloth", 16, 0.3, 0.2, "#c9d3a4", rough=0.35, seed=4)
    hood.bind(blend(lambda q: {"Chest": 1.0}, lambda q: {"Neck": 0.5, "Head": 0.5} if q.z < 172 else {"Head": 1.0}, lambda q: (q.z - 160) / 8))
    out.append(hood)
    # the tail of the hood falls on his back
    tail = S.soft([[P(x * w_, y, z + abs(x) * -1.5) for x, y in ((-1, y0), (-0.4, y0 - 2.4), (0.4, y0 - 2.4), (1, y0), (0.4, y0 + 2.0), (-0.4, y0 + 2.0))] for z, w_, y0 in ((187, 6.0, 12.6), (177, 6.0, 16.6), (167, 4.4, 18.4), (159, 1.5, 19.4))], [CLOAKL, CLOAK, CLOAKD], "cloth", 16, 0.26, 0.2, "#c9d3a4", rough=0.3, seed=7)
    out.append(tail.bind(blend(lambda q: {"Neck": 0.5, "Chest": 0.5}, lambda q: {"Head": 1.0}, lambda q: (q.z - 164) / 18)))
    # strap under the chin
    out.append(S.soft([oval(z, w, f_, 9, 10, y=0) for z, w, f_ in ((163.4, 10.6, 9.4), (165.0, 11.2, 10.2), (167.0, 11.0, 10.0), (168.6, 10.4, 9.2))], [REDD, RED, REDD], "leather", 20, 0.2, 0.3, WARM, cap=(False, False)).bind("Neck"))
    return out + antlers()


# ------------------------------------------------------------------ leaves of leather
def leaf(p, down, out, length, width, col, colL=None, rim=None, lift=0.8, flare=0.12, mat="leather"):
    """One scale: a pointed leaf with a pale edge, a ridge down its middle and a folded body."""
    d, n = V(down).normalized(), V(out).normalized()
    d = (d - n * d.dot(n) + n * flare).normalized()
    s = d.cross(n).normalized()
    n = s.cross(d).normalized()
    n = n if n.dot(V(out)) > 0 else -n
    colL = colL or mix(col, "#ffffff", 0.10)
    rim = rim or mix(col, "#e4dcae", 0.42)
    W, L = width / 2, length
    outl = [(-0.62, 0), (0.62, 0), (1.0, 0.36), (0.86, 0.64), (0, 1.0), (-0.86, 0.64), (-1.0, 0.36)]
    at = lambda x, y, h: V(p) + s * (x * W) + d * (y * L) + n * h
    m = Mesh()
    k = 1 - 0.95 / max(W, 1)
    m.v = [at(x, y, 0) for x, y in outl] + [at(x * k, 0.02 + y * (1 - 0.95 / L) if y else 0.0, lift * 0.55) for x, y in outl] + [at(x, y, -0.9) for x, y in outl] + [at(0, 0, lift * 1.5), at(0, 0.5, lift * 1.7)]
    N = 7
    for i in range(N):
        j = (i + 1) % N
        m.add_face((i, j, j + N, i + N), rim, mat)
        m.add_face((j, i, i + 2 * N, j + 2 * N), mix(col, "#000000", 0.45), mat)
    A, B_ = 3 * N, 3 * N + 1
    for f, c in (((N, A, B_, N + 6), col), ((N + 6, B_, N + 5), mix(col, "#000000", 0.10)), ((N + 5, B_, N + 4), col), ((A, N + 1, N + 2, B_), colL), ((B_, N + 2, N + 3), colL), ((B_, N + 3, N + 4), mix(colL, "#ffffff", 0.06)), ((N, N + 1, A), colL)):
        m.add_face(f, c, mat)
    m.w = [{} for _ in m.v]
    # faces look out
    m.f = [tuple(reversed(f)) if (nn.dot(n) < 0 and i >= 2 * N) or (i < 2 * N and i % 2 == 0 and nn.dot(n) < 0) or (i < 2 * N and i % 2 and nn.dot(c - at(0, 0.45, -0.4)) < 0) else f for (i, c, nn), f in zip(list(m.centers()), m.f)]
    return m


def rigid(m, w):
    """The whole part moves with the weights of its middle."""
    c = sum(m.v, V((0, 0, 0))) / len(m.v)
    k = w(c) if callable(w) else {w: 1.0}
    m.w = [dict(k) for _ in m.v]
    return m


GREENS = (MOSS, MOSS, MOSSL, MOSSD)


def body_at(z, a, off=0.0):
    """Surface of his trunk at height z, angle a from the front towards his left."""
    row = [(92, 16.4, 11.6, 12.0), (104, 15.0, 10.6, 11.0), (113, 13.4, 9.6, 10.0), (126, 15.8, 11.2, 11.8), (140, 19.6, 13.2, 14.2), (151, 20.6, 12.6, 14.4), (159, 17.2, 9.6, 12.4), (165, 9.6, 8.0, 9.0)]
    for (z0, *p0), (z1, *p1) in zip(row, row[1:]):
        if z <= z1:
            t = clamp((z - z0) / (z1 - z0), 0, 1)
            w_, f_, b_ = (x + (y - x) * t for x, y in zip(p0, p1))
            break
    else:
        w_, f_, b_ = row[-1][1:]
    c = math.cos(rad(a))
    n = V((math.sin(rad(a)) / w_, -c / (f_ if c > 0 else b_), 0)).normalized()
    return P(w_ * math.sin(rad(a)), 0.8 - (f_ if c > 0 else b_) * c, z) + n * off, n


def torso(r):
    out = []
    w = r.along(["Hips", "Spine", "Chest"], [6, 7])
    ring12 = lambda z, off=0.0: [body_at(z, 30 * i + 15, off)[0] for i in range(12)]
    out.append(loft([ring12(z) for z in (91, 100, 108, 117, 126, 140, 151, 158.5, 163.5)], SUIT, "leather", jit=0.08).outward().bind(w))
    # scales from the waist upwards, every row over the one below
    rnd = random.Random(4)
    rows = [(118.0, 15.0, 11.5, 9, 0.0), (127.5, 15.5, 11.8, 9, 0.5), (137.0, 15.5, 12.6, 10, 0.0), (146.5, 15.5, 12.8, 10, 0.5), (155.0, 14.5, 11.8, 10, 0.0)]
    for j, (z, l, wd, n, ph) in enumerate(rows):
        for i in range(n):
            a = 360 * (i + ph) / n
            q, nn = body_at(z, a, 1.0 + 0.16 * j)
            q2, _ = body_at(z - l * 0.85, a, 1.6 + 0.16 * j)
            c = rnd.choice(GREENS)
            out.append(rigid(leaf(q, q2 - q, nn, l, wd, c, mix(c, "#b8c47a", 0.16)), w))
    # yoke that closes the neck
    out.append(S.soft([ring12(152, 2.2), ring12(156, 2.6), ring12(160.5, 2.2), ring12(165, 1.0)], [REDD, RED, REDL], "leather", 18, 0.24, 0.3, WARM, cap=(False, False)).bind("Chest"))
    return out


def belt(r):
    out = []
    ring12 = lambda z, off=0.0: [body_at(z, 30 * i + 15, off)[0] for i in range(12)]
    m = S.soft([ring12(99.6, 1.4), ring12(100.2, 2.8), ring12(106.6, 2.7), ring12(107.4, 1.2)], [REDD, RED, REDD], "leather", 18, 0.24, 0.3, WARM, cap=(False, False))
    out.append(m.bind("Hips"))
    # buckle: the frontlet of a young buck, two short spikes
    o = P(0, -14.6, 103.4)
    b_ = pts(T=(0, -1.0, 4.4), A=(3.4, 0, 3.4), B=(3.9, 0.2, -0.6), C=(1.7, -0.5, -5.4), D=(0, -0.6, -6.6), M=(0, -2.5, 0.4))
    c = {"T", "D", "M"}
    out.append(S.finish(facets(mirrored_points(b_, c), mirrored_faces([("T A M", BONEL), ("A B M", BONE), ("B C M", BONED), ("C D M", BONE)], c), "bone", 0.04).facing(P(0, 8, 0)), 1.0, 0.16, 0.5, 12, BONED, BONED, BONEL, golden=False).move(o).bind("Hips"))
    for s in (1, -1):
        out.append(antler([o + V((s * 2.4, -0.6, 3.2)), o + V((s * 5.4, -1.6, 5.4)), o + V((s * 6.4, -2.6, 9.4))], [1.05, 0.85, 0.06], 31 + s, 5, sharp=0.0).bind("Hips"))
        out.append(stroke(m.bvh(), [(-0.9, 0), (0.9, 0)], 1.5, P(s * 2.0, -40, 103.6), V((0, 1, 0)), lift=2.6, col=VOID, mat="matte", taper=False, step=2, thick=0.2).bind("Hips"))
    # knots of bone along the belt
    for a in (48, 82, 278, 326):
        q, n = body_at(103.4, a, 3.4)
        k = S.solid(loft([[q + V((-n.y, n.x, 0)) * x * 0.95 + V((0, 0, z * 1.0)) + n * h for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for h, _ in ((-0.6, 0), (0.7, 0))], BONE, "bone").scale(1), 0.3, 0.5, 20, BONEL)
        out.append(k.bind("Hips"))
    # hunting knife: grip of antler, sheath of red leather
    kn, a = [], None
    q, n = body_at(102, 98, 4.6)
    sh = S.soft([[P(q.x + x * w_, q.y + y * w_ * 1.9 + dy, z) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for z, w_, dy in ((99, 1.5, 0), (90, 1.5, 1.8), (80, 1.2, 4.2), (75, 0.4, 6.0))], [REDL, RED, RED], "leather", 20, 0.22, 0.4, WARM)
    kn.append(sh)
    kn.append(S.solid(loft([[P(q.x + x * 1.9, q.y + y * 3.4, z) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for z in (98.2, 100.2)], BONE, "bone"), 0.2, 0.5, 20, BONEL))
    kn.append(antler([P(q.x, q.y, 100), P(q.x + 0.3, q.y - 1.0, 105), P(q.x + 0.2, q.y - 1.4, 110), P(q.x, q.y - 0.4, 114)], [1.35, 1.25, 1.35, 1.7], 40, 6, tip=False, sharp=0.15))
    out += [k.bind("HipKnife") for k in kn]
    # little horn on his right
    q, n = body_at(101, 262, 4.8)
    hp = curve((q.x, q.y - 6, 88), (q.x - 0.6, q.y - 5, 95), (q.x - 1.0, q.y + 2, 98.4), (q.x - 0.6, q.y + 8, 96), n=6)
    hn = tube(hp, [2.9, 2.5, 2.1, 1.6, 1.1, 0.7], 7, HORN, "bone", cols=[HORND, HORN, HORNL, HORN, BONED], jit=0.06)
    out.append(S.edges(hn, 0.14, 0.4, 24, BONEL).bind("Horn"))
    for p_, r_ in ((hp[0], 3.3),):
        out.append(S.ring(p_, hp[1] - hp[0] if r_ > 3 else hp[4] - hp[3], r_, 0.5, 8, RED, "leather", 1.6).bind("Horn"))
    # pouch in front of it
    q, n = body_at(101, 306, 6.6)
    pc = S.pouch(7.6, 8.6, 4.2, RED).rot(z=math.degrees(math.atan2(n.x, -n.y))).move(q)
    out.append(tones(pc, (BONEL,), 0, "bone", lambda c, nn: False).bind("Hips"))
    for i in range(len(pc.f)):
        if pc.mat[i] == "gold":
            pc.mat[i] = "bone"
    # strap of the quiver: from the right shoulder to his left hip, front and back
    tree = S.soft([ring12(z, 4.0) for z in (98, 108, 118, 126, 140, 151, 159, 165)], SUIT).bvh()
    w = r.along(["Hips", "Spine", "Chest"], [6, 7])
    out.append(S.strap_line(tree, [(-12.5, 34), (-7.5, 22), (0, 6), (7.5, -10), (14.5, -22)], 4.2, P(0, -60, 126), V((0, 1, 0)), lift=0.5, step=3.5, thick=0.8).bind(w))
    bk = P(1.6, -18.2, 129)
    out.append(S.solid(loft([[bk + V((x * 2.9, -h, z * 2.6)) for x, z in ((-1, -0.55), (-0.5, -1), (0.5, -1), (1, -0.55), (1, 0.55), (0.5, 1), (-0.5, 1), (-1, 0.55))] for h in (-0.6, 0.9)], BONE, "bone").rot(y=28, about=bk), 0.34, 0.5, 20, BONEL).bind(w))
    return out


# ------------------------------------------------------------------ cloth
def coat(r):
    """Split hunting coat: two long tails behind, a short flap over each thigh. Hems cut like leaves."""
    out = []
    w = r.along([f"LeftCoat{i}" for i in (1, 2, 3)], 6)

    def pt(u, v):
        a = 178 - 98 * u
        q, n = body_at(101, a, 1.9 + 8.5 * v)
        return P(q.x * (1 + 0.10 * v) + 0.4, q.y + (1.6 if round(u * 6) % 2 else -0.8) * v, 105 - 74 * v)
    tear = [0.92, 1.06, 0.90, 1.08, 0.88, 1.0, 0.84]
    rnd = random.Random(2)
    pick = {}

    def paint(i, j):
        if i == 5:
            return mix(MOSSX, REDD, 0.4)
        return pick.setdefault((i, j), rnd.choice((COATC, COATC, COATL, COATD)))
    m, _ = S.panel(pt, [i / 6 for i in range(7)], [0, 0.2, 0.42, 0.64, 0.84, 0.93, 1.0], paint, REDD, (4, -2, 60), tear, to="#cdd6a0")
    out.append(m.bind(w))
    w2 = r.along(["LeftFlap1", "LeftFlap2"], 6)

    def pf(u, v):
        q, n = body_at(101, 74 - 56 * u, 2.4 + 6.5 * v)
        return P(q.x * (1 + 0.12 * v), q.y + (0.9 if round(u * 4) % 2 else -0.5) * v, 105 - 42 * v)
    m, _ = S.panel(pf, [i / 4 for i in range(5)], [0, 0.3, 0.6, 0.85, 1.0], lambda i, j: MOSSX if i == 3 else (COATC, COATL, mix(COATC, COATL, 0.5))[(i * 2 + j) % 3], REDD, (4, 4, 80), [0.86, 1.04, 0.92, 1.08, 0.82], to="#cdd6a0")
    out.append(m.bind(w2))
    # hip leaves lie over both
    rnd = random.Random(12)
    for i in range(6):
        a = 14 + 29 * i
        q, n = body_at(99.5, a, 4.0)
        c = rnd.choice(GREENS)
        bone = {"LeftFlap1": 1.0} if a < 76 else {"LeftCoat1": 1.0}
        out.append(rigid(leaf(q, V((n.x * 0.30, n.y * 0.30, -1)), n, 19.5, 12.8, c, mix(c, "#b8c47a", 0.16), flare=0.06), lambda c_, b=bone: b))
    return out


def mantle(r):
    """Half cloak over the left shoulder, held by a clasp of bone, with a collar of wolf."""
    out = []
    w_ = r.along([f"Mantle{i}" for i in (1, 2, 3, 4)], 7)
    top = blend(lambda q: {"Chest": 1.0}, lambda q: {"LeftShoulder": 0.55, "LeftPauldron": 0.45}, lambda q: (q.x - 11) / 12)
    w = blend(w_, top, lambda q: (q.z - 146) / 14)

    def pt(u, v):
        # u: 0 = spine, 1 = over the front of the shoulder
        a = 184 - 122 * u
        z = 163 - 103 * v
        # around the shoulder joint above, then hanging free
        rx, ry = 17.5 + 13.5 * min(v * 3.4, 1), 12.5 + 4.5 * min(v * 3, 1) + 6 * v
        x = rx * math.sin(rad(a)) * (0.72 + 0.28 * min(v * 4, 1)) + (3.0 if u < 0.02 else 1.5) * (1 - v)
        y = 1.5 - ry * math.cos(rad(a)) * (1 if a > 90 else 0.86)
        drop = 3.0 * min(v * 5, 1) * max(math.sin(rad(a)), 0) ** 3
        hem = 1 - 0.55 * max(u - 0.42, 0) / 0.58 * v   # shorter towards the front, the arm stays free
        return P(x, y + (1.7 if round(u * 8) % 2 else -0.9) * v ** 0.7, 163 - (163 - z) * hem - drop + 2.0 * (1 - min(v * 5, 1)))
    rnd = random.Random(8)
    tear = [0.96, 1.04, 0.90, 1.06, 0.94, 1.05, 0.90, 1.0, 0.92]
    m, tree = S.panel(pt, [i / 8 for i in range(9)], [0, 0.10, 0.22, 0.38, 0.56, 0.74, 0.88, 1.0],
                      lambda i, j: mix(MOSSX, REDD, 0.35) if i == 6 else mix(CLOAKL, CLOAKD, clamp(0.10 + 0.15 * i + rnd.uniform(-0.16, 0.16), 0, 1)), REDD, (4, -8, 110), tear, thick=0.7, to="#cdd6a0")
    out.append(m.bind(w))
    o, d = P(12, 80, 0), V((0, -1, 0))
    sign = lambda pts_, wd: out.append(stroke(tree, [(-x, z) for x, z in pts_], wd, o, d, lift=0.35, col=mix(BONED, CLOAKL, 0.25), mat="cloth", taper=True, step=4.0, thick=0.35).bind(w))
    for sg in (1, -1):
        sign([(0.8 * sg, 100), (2.6 * sg, 109), (7.4 * sg, 114), (9.6 * sg, 122), (7.6 * sg, 131)], 1.9)
        sign([(3.4 * sg, 110.5), (3.2 * sg, 117), (4.6 * sg, 122)], 1.3)
        sign([(8.2 * sg, 116.5), (12.0 * sg, 118.5), (13.4 * sg, 124)], 1.3)
    sign([(0, 101), (0, 92), (0, 84)], 2.6)
    # collar: three rows of locks from the right collarbone round the neck and down over the shoulder
    spots, rnd = [], random.Random(6)
    n = 19
    for row, (h, rr, dz) in enumerate(((0.0, 0.0, 0.0), (-3.4, 3.8, -2.6), (-7.2, 7.6, -7.0))):
        for i in range(n + row * 2):
            t = i / (n + row * 2 - 1)
            a = -34 + 232 * t                                # 0 = front, 90 = his left
            left = max(math.sin(rad(a)), 0) ** 1.4
            R = 10.4 + rr * (0.7 + 0.9 * left) + 6.5 * left
            q = P(R * math.sin(rad(a)) * 1.06, 1.0 - R * math.cos(rad(a)) * (0.82 if abs(a) < 90 else 1.0), 164.5 + h * (0.5 + 0.7 * left) - 2.0 * left)
            d = V((math.sin(rad(a)) * 1.0, -math.cos(rad(a)) * 0.9, -0.62 - 0.12 * row))
            spots.append((q, d))
    fur = S.tufts(spots, 8.6, 2.8, FUR, "hair", 2, 0.5, 3, 0.22)
    out.append(fur.bind(top))
    under = []
    for i in range(11):
        a = -34 + 232 * i / 10
        left = max(math.sin(rad(a)), 0) ** 1.4
        d = V((math.sin(rad(a)), -math.cos(rad(a)) * (0.82 if abs(a) < 90 else 1.0), 0))
        o = P(0, 1, 162.6 - 3.4 * left) + d * (12.0 + 8.2 * left)
        under.append((o, d, 3.4 + 1.8 * left))
    rs = [[o + d * r_, o + V((0, 0, r_ * 0.9)), o - d * r_, o - V((0, 0, r_))] for o, d, r_ in under]
    out.append(loft(rs, FUR[2], "hair", jit=0.12).bind(top))
    # clasp: jaw of a small deer across the chest
    a, b_ = P(9.0, -14.4, 156.0), P(-8.0, -13.8, 159.6)
    jaw = curve(a, a.lerp(b_, 0.3) + V((0, -2.4, -4.0)), a.lerp(b_, 0.7) + V((0, -2.4, -4.6)), b_, n=6)
    out.append(S.edges(tube(jaw, [(1.5, 1.7), (1.35, 1.9), (1.1, 1.7), (0.95, 1.4), (0.8, 1.1), (0.4, 0.5)], 5, BONE, "bone", cols=[BONEL, BONE, BONEL, BONE, BONEL], jit=0.04), 0.14, 0.5, 20, "#fff8e4").bind("Chest"))
    for i in range(5):
        q = jaw[1].lerp(jaw[4], i / 4) + V((0, -0.6, 1.3))
        out.append(loft([[q + V((x * 0.75, y * 0.7, 0)) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [q + V((x * 0.35, y * 0.3, 1.7)) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]], BONEL, "bone").outward().bind("Chest"))
    for q in (jaw[-1],):
        out.append(S.ring(q, (0.3, 1, 0), 2.0, 0.55, 8, RED, "leather", 1.3).bind("Chest"))
    return out


# ------------------------------------------------------------------ quiver
FLETCH = ((-2.6, -1.4, 0.0), (0.4, -2.6, 3.6), (2.8, -0.6, 1.2), (1.4, 2.2, 4.6), (-1.6, 1.8, 2.4))
Q0, Q1 = P(2.5, 19.0, 118), P(-15.5, 17.0, 163)


def quiver():
    out = []
    ax = (Q1 - Q0).normalized()
    s = V((0, 1, 0))
    s = (s - ax * s.dot(ax)).normalized()
    t = ax.cross(s)
    L = (Q1 - Q0).length
    rg = lambda d, k, n=8: [Q0 + ax * d + (s * math.sin(TAU * (i + 0.5) / n) * 0.86 + t * math.cos(TAU * (i + 0.5) / n)) * k for i in range(n)]
    out.append(S.soft([rg(-2, 3.0), rg(0, 4.6), rg(14, 5.0), rg(30, 5.4), rg(L - 5, 5.8), rg(L, 6.2), rg(L + 0.4, 5.0), rg(L - 6, 4.6)], [REDD, RED, REDL, RED, REDL, BONE, VOID], "leather", 18, 0.26, 0.3, WARM))
    for d in (3.0, 21.0, L - 9.5):
        out.append(S.soft([rg(d - 1.7, 5.0 + d * 0.02), rg(d - 1.3, 5.9 + d * 0.02), rg(d + 1.3, 5.9 + d * 0.02), rg(d + 1.7, 5.0 + d * 0.02)], [BONED, BONE, BONED], "bone", 18, 0.2, 0.4, BONEL, cap=(False, False)))
    # carved leaves on its back
    for i, (d, sg) in enumerate(((13, 1), (16.5, -1), (29, 1), (32.5, -1))):
        q = Q0 + ax * d + s * 5.0 + t * sg * 1.6
        out.append(leaf(q, ax * 1.0 + t * sg * 0.75, s, 7.4, 3.9, MOSS, MOSSL, flare=0.0, lift=0.4))
    # fur around its mouth keeps the arrows quiet
    out.append(S.tufts([(rg(L - 1.0, 6.4, 13)[i], rg(1, 1, 13)[i] - rg(1, 0, 13)[i] - ax * 0.9) for i in range(13)], 5.0, 1.8, FUR, "hair", 5, 0.3, 3, 0.2))
    for i, (a, b_, up_) in enumerate(FLETCH):
        q = Q0 + ax * (L - 16) + s * b_ * 1.1 + t * a * 1.1
        out.append(arrow_mesh(False).map(lambda v, q=q, u=up_: q + ax * (30 + u - v.x) + (s * math.cos(i * 1.3) + t * math.sin(i * 1.3)) * v.y + (t * math.cos(i * 1.3) - s * math.sin(i * 1.3)) * v.z).outward())
    return [m.bind("Chest") for m in out]


def arrow_mesh(whole=True, light=True):
    """Along +X: nock at -NOCK_BACK, bone point at +60. whole=False: only what looks out of the quiver."""
    out = []
    n0 = -NOCK_BACK
    end = SHAFT - 8 if whole else 23.0
    out.append(loft([[V((x, 0.62 * r_ * math.cos(TAU * i / 5), 0.62 * r_ * math.sin(TAU * i / 5))) for i in range(5)] for x, r_ in ((n0, 1.25), (n0 + 1.6, 1.25), (n0 + 2.0, 1.0), (end, 1.0))], "#7b5c3c", "wood", cols=[BONE, "#8b6a46", "#7b5c3c"], jit=0.05).outward())
    for i in range(3):  # pale feathers
        a = TAU * i / 3
        u, v = V((0, math.cos(a), math.sin(a))), V((0, -math.sin(a), math.cos(a)))
        q = [V((n0 + 2.2, 0, 0)) + u * 0.5, V((n0 + 1.6, 0, 0)) + u * 3.0, V((n0 + 9.4, 0, 0)) + u * 2.6, V((n0 + 14.2, 0, 0)) + u * 0.5]
        m = Mesh()
        m.v = [p + v * 0.16 for p in q] + [p - v * 0.16 for p in q]
        for f in ((0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3)):
            m.add_face(f, (BONEL, "#d3d6cc", BONE)[i], "bone")
        m.w = [{} for _ in m.v]
        out.append(m.outward())
    if whole:
        out.append(loft([[V((x, r_ * math.cos(TAU * i / 5), r_ * math.sin(TAU * i / 5))) for i in range(5)] for x, r_ in ((SHAFT - 13.5, 0.8), (SHAFT - 13, 1.05), (SHAFT - 9, 1.05), (SHAFT - 8.5, 0.8))], RED, "leather", jit=0.06).outward())
        h = Mesh()  # head: a splinter of antler with two barbs
        h.v = [V((p[0] + SHAFT - 60.5, p[1], p[2])) for p in ((60.5, 0, 0), (52.5, 2.5, 0), (54.6, 0.8, 0.8), (51.0, 0.7, 0.8), (52.5, -2.5, 0), (54.6, -0.8, 0.8), (51.0, -0.7, 0.8), (54.6, 0.8, -0.8), (51.0, 0.7, -0.8), (54.6, -0.8, -0.8), (51.0, -0.7, -0.8))]
        for f, c in (((0, 1, 2), BONEL), ((1, 3, 2), BONE), ((0, 2, 5), BONEL), ((2, 3, 6, 5), BONE), ((0, 5, 4), BONE), ((4, 5, 6), BONED), ((0, 7, 1), BONE), ((1, 7, 8), BONED), ((0, 9, 7), BONEL), ((7, 9, 10, 8), BONE), ((0, 4, 9), BONED), ((4, 10, 9), BONE), ((3, 8, 10, 6), BONED), ((1, 8, 3), BONED), ((4, 6, 10), BONED)):
            h.add_face(f, c, "bone")
        h.w = [{} for _ in h.v]
        out.append(h.outward())
        if light:
            out.append(glowing(loft([[V((x, r_ * math.cos(TAU * i / 4), r_ * math.sin(TAU * i / 4))) for i in range(4)] for x, r_ in ((SHAFT - 16, 0.9), (SHAFT - 15, 1.2), (SHAFT - 13.6, 0.9))], WISP, "glow"), (WISP, WISPL), 2).outward())
    return merge(out)


# ------------------------------------------------------------------ arms
def arm(r, left):
    """Both arms are built on +X. The left one carries the big guard against the string."""
    out = []
    w = r.along(["LeftShoulder", "LeftArm", "LeftForeArm"], [6, 4.5])
    R = ARM.ring
    out.append(S.soft([R(-9, 6, 7, 8), R(-3, 8.4, 9.0, 8), R(4, 8.2, 8.8, 8), R(12, 7.4, 7.6, 8), R(21, 6.6, 6.8, 8), R(26, 6.0, 6.4, 8), R(29, 6.2, 6.4, 8), R(35, 6.2, 6.6, 8), R(41, 5.4, 5.8, 8)], [MOSSD, MOSS, MOSSD, MOSS, MOSSX, MOSSD, MOSS, MOSSD], "cloth", 18, 0.28, 0.2, "#c9d3a4", rough=0.42, seed=3 + left).bind(w))
    for a in (16.5,):
        out.append(S.soft([R(a - 1.5, 6.8, 7.0, 8), R(a - 1.1, 7.9, 8.1, 8), R(a + 1.1, 7.7, 7.9, 8), R(a + 1.5, 6.6, 6.8, 8)], [REDD, RED, REDD], "leather", 18, 0.18, 0.3, WARM, cap=(False, False)).bind("LeftArm"))
    # leather under the bone
    out.append(S.soft([R(33.0, 5.6, 6.0, 8), R(34.0, 6.7, 7.0, 8), R(44, 5.8, 6.2, 8), R(52.5, 4.9, 5.6, 8), R(53.2, 4.2, 5.0, 8)], [REDL, RED, RED, REDL], "leather", 18, 0.24, 0.3, WARM).bind("LeftForeArm"))
    k = 1.14 if left else 1.0
    plate_ = S.lame(AP(0, 0, 0), EA, EH, [(53.0, 5.4 * k), (44, 6.6 * k), (33.5 - 3.5 * left, 7.6 * k)], (-86 * k, 86 * k), 6, (BONE, BONEL), 1.5, 1.2, -5.4, 0, 1.0, rim_mat="bone", rim_col=BONEL, ridge=0.9, tight=True)
    out.append(plate_.bind("LeftForeArm"))
    tree = plate_.bvh()
    o = AP(44, 0, 60)
    for s in (1, -1):  # carved: a branch with its leaves
        out.append(stroke(tree, [(s * 0.2, -7.0), (s * 1.6, -3.4), (s * 1.0, 0.6), (s * 2.6, 4.4), (s * 1.8, 8.0)], 0.6, o, -EH, up=-EA, lift=0.12, col=BONEX, mat="bone", step=1.6, thick=0.2).bind("LeftForeArm"))
        out.append(stroke(tree, [(s * 1.3, -1.4), (s * 3.6, 0.4), (s * 4.6, 2.8)], 0.5, o, -EH, up=-EA, lift=0.12, col=BONEX, mat="bone", step=1.6, thick=0.2).bind("LeftForeArm"))
    for a in (37.5, 48.5):
        kk = 7.0 if a < 40 else 5.9
        out.append(S.soft([R(a - 1.0, kk - 0.6, kk - 0.2, 8), R(a - 0.7, kk * k + 1.0, kk * k + 0.9, 8), R(a + 0.7, kk * k + 0.9, kk * k + 0.8, 8), R(a + 1.0, kk - 0.7, kk - 0.3, 8)], [REDD, REDD, REDD], "leather", 18, 0.14, 0.4, WARM, cap=(False, False)).bind("LeftForeArm"))
    # elbow: a knuckle of bone
    out.append(S.solid(gem(2.7, 4.2, 6, BONE, "bone", 0.45).aim(EH * 0.95 - EA * 0.3).move(AP(29, 0, 4.8)), 0.14, 0.4, 20, BONEL).bind("LeftForeArm"))
    for m in ARM.gauntlet(S, (RED, REDL), SUIT, rim=BONE, fat=1.02):
        for i in range(len(m.f)):
            m.mat[i] = {"metal": "leather", "gold": "bone"}.get(m.mat[i], m.mat[i])
        out.append(m)
    return out


def shoulder_leaves():
    """His free right shoulder: a fan of large leaves in three rows (built on +X)."""
    out = []
    o = P(17, 1.5, 158.5)
    rnd = random.Random(3)
    ax = V((math.cos(rad(24)), 0, -math.sin(rad(24))))
    u, v = V((math.sin(rad(24)), 0, math.cos(rad(24)))), V((0, 1, 0))
    for j, (al, rr, l, wd, angs) in enumerate(((13.5, 11.8, 17.5, 11.5, (-88, -46, 0, 46, 88)), (6.5, 12.4, 17.0, 11.5, (-68, -23, 23, 68)), (-1.5, 11.6, 15.5, 11.0, (-46, 0, 46)))):
        for a in angs:
            n = u * math.cos(rad(a)) + v * math.sin(rad(a))
            q = o + ax * al + n * rr
            c = rnd.choice((MOSS, MOSSL, MOSS, MOSSD))
            bone = "LeftPauldron" if j else None
            m = leaf(q, ax * 1.0 - n * (0.22 if j < 2 else 0.10), n, l, wd, c, mix(c, "#b8c47a", 0.18), lift=1.0, flare=0.0)
            out.append(m.bind(bone) if bone else rigid(m, lambda c_: {"LeftPauldron": 0.55, "LeftArm": 0.45}))
    pad = loft([[o + ax * a + (u * math.cos(TAU * i / 8) + v * math.sin(TAU * i / 8)) * r_ for i in range(8)] for a, r_ in ((-6, 9.0), (2, 11.0), (12, 10.8), (18, 9.2))], MOSSX, "leather", jit=0.05)
    out.append(pad.outward().bind("LeftPauldron"))
    # three claws hold it at the collar
    for a in (-42, 0, 42):
        n = u * math.cos(rad(a)) + v * math.sin(rad(a))
        q = o - ax * 2.6 + n * 12.6
        out.append(antler([q - ax * 2.2 - n * 0.4, q + ax * 1.4 + n * 1.2, q + ax * 5.2 + n * 0.8], [1.25, 1.05, 0.06], 50 + a, 5, sharp=0.0).bind("LeftPauldron"))
    return out


# ------------------------------------------------------------------ legs
def leg(r):
    out = []
    w = r.along(["Hips", "LeftUpLeg", "LeftLeg"], [5, 4.5])
    out.append(S.soft([limb(9.4, 0.4, 101, 9.6, 11.6, 8), limb(10.8, 0.4, 90, 10.0, 11.4, 8), limb(11.6, 0, 75, 9.0, 10.2, 8), limb(12.2, -0.4, 63, 7.6, 8.6, 8), limb(12.4, -0.4, 56, 7.2, 8.0, 8), limb(12.7, 0.4, 47, 7.2, 8.2, 8), limb(13, 0.8, 40, 6.6, 7.6, 8)], ["#3b3026", "#46382b", "#3b3026", "#46382b", "#2c241d", "#3b3026"], "leather", 18, 0.28, 0.16, "#b59c74", rough=0.35, seed=6).bind(w))
    # leather on the front of the thigh, laced
    th = S.lame(P(11.2, 0.2, 0), (0, 0, -1), (0.3, -1, 0), [(-92, 11.6), (-79, 11.2), (-66, 9.8)], (-62, 72), 5, (RED, REDL), 1.2, 1.0, 3.4, 0, 0.8, rim_mat="leather", rim_col=mix(REDL, WARM, 0.35), ridge=0.7, tight=True)
    out.append(tones(th, (RED, REDL, RED), 4, "leather", lambda c, n: False).bind("LeftUpLeg"))
    for i in range(len(th.f)):
        th.mat[i] = "leather"
    foot, shaft = S.boot(13.8, 1.5, 45.0, "#543322", "#1f1711", None, 0.90, 1.12, 0.15, (6.5, 7.6), (), 3)
    out.append(foot.bind(r.along(["LeftFoot", "LeftToeBase"], 3)))
    out.append(shaft.bind(r.along(["LeftLeg", "LeftFoot"], 3)))
    # wrappings crossed over the shin
    tree = shaft.bvh()
    for z0, z1 in ((17, 25), (25, 33), (33, 41)):
        for s in (1, -1):
            for d, o in ((V((0, 1, 0)), P(13.4, -60, 0)), (V((0, -1, 0)), P(13.4, 60, 0)))[:2 if z0 < 20 else 1]:
                out.append(stroke(tree, [(-7.0 * s, z0), (0, (z0 + z1) / 2), (7.0 * s, z1)], 1.5, o, d, lift=0.35, col=mix("#8c7250", "#5e4a34", 0.5 if s > 0 else 0.1), mat="cloth", taper=False, step=2.4, thick=0.5).bind("LeftLeg"))
    # fur at the top of the boot
    rg = limb(13.2, 0.7, 45.5, 7.4, 8.4, 11)
    out.append(S.tufts([(q, (q - P(13.2, 0.7, 45.5)) * 0.07 + V((0, 0, -0.62))) for q in rg] + [(q + V((0, 0, 1.6)), (q - P(13.2, 0.7, 45.5)) * 0.08 + V((0, 0, 0.2))) for q in rg[::2]], 6.4, 2.6, FUR, "hair", 8, 0.3, 3, 0.16).bind("LeftLeg"))
    # knee: shoulder blade of a deer
    p = pts(T=(12.4, -10.8, 66.5), To=(16.4, -9.8, 64.0), Ti=(8.4, -9.8, 64.0), O=(19.0, -7.6, 57.5), Ob=(16.6, -8.8, 50.5), Bk=(12.6, -10.4, 45.0), Ib=(8.4, -8.8, 50.5), I=(6.0, -7.6, 57.5), C=(12.5, -13.0, 57.5))
    kn = facets(p, [("T To C", BONEL), ("To O C", BONE), ("O Ob C", BONE), ("Ob Bk C", BONED), ("Bk Ib C", BONE), ("Ib I C", BONE), ("I Ti C", BONEL), ("Ti T C", BONEL)], "bone", 0.04).facing(P(12.4, 4, 56))
    out.append(S.finish(kn, 1.1, 0.2, 0.5, 12, BONED, BONED, "#fff8e4", golden=False).bind("LeftKnee"))
    out.append(S.soft([[P(12.4 + a * math.sin(t), y, 56 + b_ * math.cos(t)) for t in (TAU * (i + 0.5) / 8 for i in range(8))] for y, a, b_ in ((-8.6, 5.4, 7.6), (-2, 7.8, 7.4), (4, 7.4, 6.4))], ["#2c241d", "#3b3026"], "leather", 20, 0.2, 0.14, "#b59c74").bind("LeftKnee"))
    return out


def roots(r):
    """The forest takes him back: roots climb his right leg and arm (built on +X, mirrored)."""
    out = []
    wl = r.along(["Hips", "LeftUpLeg", "LeftLeg", "LeftFoot"], [4, 4, 3])
    wa = r.along(["LeftArm", "LeftForeArm"], [4])
    rnd = random.Random(14)

    def around(path, r0, r1, bind, seed, n=5, wild=0.0):
        if wild:  # a root never runs straight: bend it between its points
            q = [V(v) for v in path]
            path = [q[0]]
            for i in range(len(q) - 1):
                a, b, c, d = q[max(i - 1, 0)], q[i], q[i + 1], q[min(i + 2, len(q) - 1)]
                m = (b + c) * 0.5625 - (a + d) * 0.0625
                path += [m + V([rnd.uniform(-wild, wild) for _ in range(3)]), c] if (c - b).length > 9 else [c]
        m = tube(path, [r0 + (r1 - r0) * (i / (len(path) - 1)) * (0.9 + 0.2 * rnd.random()) for i in range(len(path))], n, ROOT, "wood", jit=0.12)
        tones(m, (ROOT, ROOT, ROOTL, ROOTD), seed)
        out.append(S.edges(m, 0.12, 0.25, 26, "#b89a6c").bind(bind))
    # leg: axis from the ankle to the thigh
    ax = [(9, 14.2, 1.5, 8.6, 9.6), (22, 13.8, 1.5, 7.2, 8.0), (36, 13.2, 1.2, 8.4, 9.2), (47, 12.8, 0.6, 9.0, 9.8), (57, 12.4, -0.4, 9.4, 10.4), (70, 12.0, 0, 9.8, 11.2), (86, 11.2, 0.4, 11.2, 12.6)]

    def leg_at(z, a, off=0.0):
        for q0, q1 in zip(ax, ax[1:]):
            if z <= q1[0]:
                t = clamp((z - q0[0]) / (q1[0] - q0[0]), 0, 1)
                x, y, rx, ry = (i + (j - i) * t for i, j in zip(q0[1:], q1[1:]))
                break
        return P(x + (rx + off) * math.sin(rad(a)), y - (ry + off) * math.cos(rad(a)), z)
    around([P(23, -9, 0.8), P(19, -6, 2.8), leg_at(9, 60, 0.4), leg_at(20, 105, 0.2), leg_at(32, 160), leg_at(43, 215), leg_at(54, 262, 0.2), leg_at(66, 310), leg_at(78, 352, 0.4), leg_at(85, 372, 1.2)], 2.3, 0.6, wl, 1, 4, 0.9)
    around([P(5, -17, 0.8), P(7.5, -12, 3.4), leg_at(11, -28, 1.0), leg_at(20, 12, 0.9), leg_at(30, 54, 0.8), leg_at(40, 94, 1.0), leg_at(50, 130, 1.6), leg_at(63, 150, 1.0)], 2.0, 0.5, wl, 2, 4, 0.9)
    around([leg_at(25, 34, 0.8), leg_at(33, 26, 1.6), leg_at(41, 40, 2.0)], 1.0, 0.12, wl, 3, 4)
    around([leg_at(66, 310, 0.2), leg_at(73, 282, 1.0), leg_at(81, 276, 1.4)], 0.8, 0.12, wl, 4, 4)
    # arm
    aa = lambda a, th, h=0.0: AP(a, (7.4 - 0.05 * a + h) * math.sin(rad(th)), (7.0 - 0.05 * a + h) * math.cos(rad(th)))
    around([aa(48, 40, 2.6), aa(41, 86, 2.9), aa(33, 136, 2.8), aa(25, 196, 1.6), aa(20, 252, 1.6), aa(13, 312, 2.4), aa(6, 372, 2.4)], 0.8, 1.5, wa, 5)
    # a few leaves and buds
    for q, d, b_ in ((leg_at(43, 215, 1), (-0.5, 0.5, 0.6), wl), (leg_at(66, 310, 1), (-0.7, -0.5, 0.6), wl), (leg_at(80, 356, 1), (0, -1, 0.7), wl), (leg_at(41, 40, 2.4), (0.6, -0.8, 0.5), wl), (leg_at(30, 54, 2), (1, -0.4, 0.4), wl), (aa(41, 86, 4), (0.3, 0.8, 0.6), wa), (aa(13, 312, 3.6), (-0.2, -1, 0.5), wa)):
        for k in range(2 if q.z > 30 else 1):
            dd = (V(d) + V([rnd.uniform(-0.5, 0.5) for _ in range(3)])).normalized()
            n = dd.orthogonal().normalized()
            m = leaf(q, dd, n + V((0, -0.3, 0.3)), rnd.uniform(4.2, 6.0), 2.8, "#6f8f35", "#8fae48", "#a9c25c", 0.3, 0.0, "foliage")
            out.append(rigid(m, b_))
    return out


# ------------------------------------------------------------------ the bow
def bow_mesh(r):
    out = []
    put = lambda m, bone: m.map(lambda v: B(v.x, v.y, v.z)).outward().bind(bone)
    lim = {}
    for n, s in (("Up", 1), ("Low", -1)):
        lim[n] = blend(lambda q: {"Offhand": 1.0}, blend(lambda q, n=n: {f"Bow{n}1": 1.0}, lambda q, n=n: {f"Bow{n}2": 1.0}, lambda q, s=s: (abs(-(q.y - GRIP_L.y)) - HINGE[1] + 5) / 10), lambda q, s=s: (abs(-(q.y - GRIP_L.y)) - HINGE[0] + 3) / 6)

    def branch(path, radii, seed, n, **kw):
        m = antler([V(p) for p in path], radii, seed, 6, sharp=0.25, **kw)
        return put(m, lim[n] if isinstance(n, str) else n)
    beam = [(5, 0.4, 0), (14, 2.2, 0.4), (27, 4.2, 0.8), (40, 3.0, 0.2), (53, -2.2, -0.6), (64, -9.5, -0.6), (TIP_S, TIP_E + 1.6, 0), (80, TIP_E + 5.0, 0.4)]
    radii = [2.3, 2.6, 2.4, 2.1, 1.75, 1.45, 1.2, 0.5]
    out.append(branch(beam, radii, 61, "Up"))
    out.append(branch([(-s, e, -f) for s, e, f in beam[:-1]] + [(-79.5, TIP_E + 4.6, -0.4)], radii, 62, "Low"))
    # tines: they look at the enemy
    up = [(((17, 3.4, 0.4), (21, 10, 0.8), (27, 14.5, 1.2), (33, 16, 0.6)), 1.5), (((35, 4.4, 0.4), (40, 11, -0.6), (47, 15.5, -1.4), (54, 16.5, -1.0)), 1.45), (((56, -3.4, -0.6), (62, 2.0, 0.4), (69, 5.0, 1.4), (76, 4.6, 1.8)), 1.25), (((66, -10.5, -0.6), (71, -5.4, -1.4), (77, -3.0, -1.8), (84, -4.2, -1.4)), 1.0)]
    for i, (c, r0) in enumerate(up):
        out.append(branch(curve(*c, n=5), [r0, r0 * 0.9, r0 * 0.72, r0 * 0.5, 0.07], 70 + i, "Up"))
    low = [(((-19, 3.6, -0.4), (-24, 10, -0.8), (-30, 13.5, -1.2), (-37, 14.0, -0.8)), 1.5), (((-52, -1.8, 0.6), (-58, 4.0, -0.4), (-65, 7.0, -1.2), (-72, 6.6, -1.4)), 1.3)]
    for i, (c, r0) in enumerate(low):
        out.append(branch(curve(*c, n=5), [r0, r0 * 0.9, r0 * 0.72, r0 * 0.5, 0.07], 80 + i, "Low"))
    out.append(branch([(-37, 3.6, 0), (-40.4, 7.6, 0.4), (-41.6, 9.4, 0.6)], [1.4, 1.3, 1.15], 84, "Low", tip=False))   # one is broken off
    # grip: leather around both roots, a plate of bone to the front, bindings
    out.append(put(S.rod([(-9, 2.3), (-8, 2.7), (0, 2.5), (6.4, 2.7), (7.4, 2.3)], 8, "leather", [REDD, RED, RED, REDD], flat=0.8), "Offhand"))
    out.append(put(S.winding(-7.6, 7.0, 2.45, 3.5, (REDL, REDD), 0.8, 0.7), "Offhand"))
    pl = [[V((s, 2.6 + 1.1 * (1 - abs(s) / 14), -w_)), V((s, 4.4 + 1.6 * (1 - abs(s) / 14), 0)), V((s, 2.6 + 1.1 * (1 - abs(s) / 14), w_))] for s, w_ in ((-13, 0.6), (-8, 1.7), (-3, 1.3), (3, 1.3), (8, 1.7), (13, 0.6))]
    out.append(put(S.finish(grid(pl, lambda i, j: BONEL if j else BONE, "bone").facing(V((0, -20, 0))), 0.8, 0.14, 0.5, 12, BONED, BONED, "#fff8e4", golden=False), "Offhand"))
    for s0, s1, k in ((9.0, 13.5, "Offhand"), (-14.0, -9.8, "Offhand"), (28, 33, "Up"), (-46.5, -42.5, "Low")):
        rr = 2.75 if abs(s0) < 20 else 2.35
        off = 1.6 if abs(s0) < 20 else (4.0 if s0 > 0 else 1.4)
        out.append(put(S.winding(s0, s1, rr, 2.6, (REDL, REDD), 1.0, 0.3, bend=lambda s, off=off: (off, 0.3 if s > 0 else -0.3)), lim.get(k, k)))
    # knots at the tips, and the string itself: a line of light in two halves
    for n, s in (("Up", 1), ("Low", -1)):
        out.append(put(S.winding(s * TIP_S - 2.2, s * TIP_S + 2.2, 1.35, 2.0, (REDL, REDD), 1.0, 0.2, bend=lambda q: (TIP_E + 1.7, 0)), f"Bow{n}2"))
        a, b_ = s * TIP_S, REST_S
        st = loft([[V((x, TIP_E + 0.42 * math.cos(TAU * i / 4), 0.42 * math.sin(TAU * i / 4))) for i in range(4)] for x in (a, (a + b_) / 2, b_)], WISP, "glow", jit=0)
        out.append(put(glowing(st, (WISP, WISPL), 1), f"String{n}"))
    # charm on the upper limb: feather, bead, tooth
    c0 = B(TIP_S + 1, TIP_E + 5)
    out.append(tube([c0, c0 + V((0, 0, -9))], 0.28, 3, REDD, "leather").bind("Charm1"))
    out.append(S.solid(gem(1.0, 1.6, 6, BONE, "bone", 0.4).move(c0 + V((0, 0, -6))), 0.1, 0.4, 20, BONEL).bind("Charm1"))
    for x, l, c_ in ((-1.0, 14, "#d3d6cc"), (1.2, 11, "#8d8c88")):
        q = c0 + V((0, x, -8.4))
        m = facets(dict(a=q, b=q + V((0.3, -1.6, -l * 0.45)), c=q + V((-0.3, 1.6, -l * 0.5)), d=q + V((0, 0, -l)), e=q + V((0.5, 0, -l * 0.4))), [("a b e", c_), ("a e c", mix(c_, "#000000", 0.12)), ("b d e", c_), ("e d c", mix(c_, "#000000", 0.2))], "hair")
        back = m.copy()
        back.f = [tuple(reversed(f)) for f in back.f]
        out.append(m.join(back.move(-0.12, 0, 0)).bind("Charm2"))
    return out


def meshes(r):
    left = [*coat(r), *leg(r)]
    a1 = arrow_mesh()
    a2 = arrow_mesh()
    return [*head(r), *torso(r), *belt(r), *mantle(r), *quiver(), *left, *[m.mirrored() for m in left], *arm(r, True), *[m.mirrored() for m in arm(r, False)], *[m.mirrored() for m in shoulder_leaves()], *[m.mirrored() for m in roots(r)],
            *bow_mesh(r), onto(ARM, a1, "Weapon"), a2.map(lambda v: P(0, 0, 60) + V((v.y, v.z, v.x))).outward().bind("Arrow2")]


# ------------------------------------------------------------------ poses
BASE = {**CHANNELS, **dict(
    hips=(-0.025, 0.0, -0.055), hipr=(4, 0, 16), spine=(5, 0, -4), chest=(5, 0, -4), look=(4, 5, -3),
    lf=(0.04, -0.17, 0, 0, 8), rf=(0.07, 0.16, 0, 0, 34),
    own=1, lat=(0.50, -0.22, 0.00), lblade=(24, 76), ledge=112, lworld=0,
    hold=0, rh=(-0.40, -0.17, -0.02), rfin=(-14, -62), rpalm=(82, 0), rhand=(0.35, 0.1),
    polr=(-0.8, 0.6, -0.2), poll=(0.7, 0.75, -0.1),
    at=(-0.40, -0.17, -0.02), blade=(0, 90),
    str=0,          # 1 = the right hand holds the string ...
    pull=0.0,       # ... and has drawn it this far, metres
    side=0.0,       # ... with the anchor this far to the left of the bow's plane
    nock=0,         # 1 = the arrow lies on the bow, 0 = it is in the fist
    arrow=0,        # 1 = there is an arrow
    quiv=0,         # 1 = the right hand is at the quiver ...
    out=0.0,        # ... and has pulled the arrow this far out of it, metres
    buzz=0,         # the string sings: metres
    lit=1,          # thickness of the light on the string
    eyes=1,
    shot=(0, 0, 0.8, 0, 0, 0),   # the flying arrow: x, y, z, yaw, pitch, size
)}


def bow_frame(c):
    """Grip of the bow and its axes s (upper limb), e (enemy), f, from the channels."""
    s = aim(*c["lblade"])
    e = edge_dir(*c["lblade"], c["ledge"])
    return F.pelvis + V(c["hips"]) * (1 - c["lworld"]) + V(c["lat"]), s, e, s.cross(e)


class Archer(Fighter):
    """The right hand can hold the string: then the bow says where it is."""

    def clip(self, name, length, pose_at, loop=False, **kw):
        def on_string(t):
            c = dict(pose_at(t), length=length)
            hips = self.pelvis + V(c["hips"])
            at, b, d = V(c["at"]) + hips, aim(*c["blade"]), edge_dir(*c["blade"], c["edge"])
            q = frame_of(b, d).to_quaternion()
            # the arrow always points where the knuckles point; its nock sits in the fingers
            u, k = clamp(c["quiv"], 0, 1), clamp(c["str"], 0, 1)
            if u > 0:
                G, H = self.body(Pose(self.rig), c).world("Chest")
                ax = (Q1 - Q0).normalized()
                at = at.lerp(H["Chest"] + G["Chest"] @ ((Q1 + ax * 16) * K - self.rig.head["Chest"] + ax * c["out"]), u)
                b = V((-0.35, -0.93, 0.0))
                q = q.slerp(frame_of(G["Chest"] @ (b - ax * b.dot(ax)), G["Chest"] @ -ax).to_quaternion(), u)
            if k > 0:
                o, s, e, f = bow_frame(c)
                to = o + s * (REST_S * K - 0.02) + e * (TIP_E * K - c["pull"] - 0.026) + f * c["side"]
                # from the quiver the hand comes round the shoulder, not through it
                at = at.lerp(to, k) + V((-0.17, -0.10, 0.10)) * (4 * k * (1 - k) * u)
                q = q.slerp(frame_of(s, e).to_quaternion(), k)
            c["at"] = tuple(at - hips)
            c["axis"] = (q @ V((1, 0, 0)), q @ V((0, 1, 0)))
            c["world"] = 0
            return c
        return super().clip(name, length, on_string, loop, **kw)


BONES = rig()
BONES.scaled(K)
F = Archer(BONES, **ARM.fighter(K), grip_curl=(66, 84, 66, 0.0))
KW = ARM.fighter(K)
F.curl["Right", "hook"] = F._curl("Right", -1, (30, 88, 62, 0.0), ((14, -10, -22), (20, 0, -16), (24, 6, -8)), 0, KW["fingers"], KW["thumb"])   # three fingers on the string


def bend_limb(n, s, nock):
    """How far one limb bends so that its half of the string keeps its length. `nock` in bow space (s, e, f), metres."""
    h1, h2, tip = V((s * HINGE[0], 0, 0)) * K, V((s * HINGE[1], 2, 0)) * K, V((s * TIP_S, TIP_E, 0)) * K
    want = (tip - V((REST_S, TIP_E, 0)) * K).length

    def at(a):
        qa, qb = turn((0, 0, 1), -s * a * 0.5), turn((0, 0, 1), -s * a * 0.5)
        k2 = h1 + qa @ (h2 - h1)
        return k2 + qa @ (qb @ (tip - h2))
    lo, hi = -12.0, 62.0
    for _ in range(26):
        mid = (lo + hi) / 2
        if (at(mid) - nock).length > want:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2, at((lo + hi) / 2)


# from bow space (s, e, f) into the rest pose: columns are the images of s, e, f
BOW = Matrix((V((0, -1, 0)), EA, EH)).transposed()


def dress(p, c, t):
    """The bow bends, the string follows the fingers, the arrow knows where it belongs."""
    r = p.rig
    for sd, s in SIDES:
        p.q[f"{sd}Pauldron"] = Quaternion().slerp(F.swing(p, sd), 0.42)
        p.q[f"{sd}Knee"] = Quaternion().slerp(p.q[f"{sd}Leg"], 0.48)
        bend = min(math.degrees(p.q[f"{sd}Leg"].angle), 100) / 100
        p.t[f"{sd}Knee"] = p.q[f"{sd}Knee"] @ V((0, 0.040 * bend, 0))
        fwd, out = F.thigh(p, sd)
        lift = clamp(fwd, -14, 100)
        p.rot(f"{sd}Flap1", x=-max(lift * 0.36, 0), y=-s * (max(out, 0) * 0.30 + abs(lift) * 0.04))
        p.rot(f"{sd}Flap2", x=-max(lift * 0.12, 0))
        p.rot(f"{sd}Coat1", x=max(-fwd, 0) * 0.55, y=-s * max(out, 0) * 0.6)
    F.plumb(p, ("HipKnife", "Horn"), 0.5)
    F.plumb(p, [f"Strand{i+1}" for i in range(len(STRANDS))], 0.85)
    if c.get("fallen"):
        # let go: from here on the bow belongs to the world
        G, H = p.world("LeftHand")
        pos, q = c["fallen"]
        p.q["Offhand"] = G["LeftHand"].inverted() @ (q @ BOW.to_quaternion().inverted())
        p.t["Offhand"] = G["LeftHand"].inverted() @ (V(pos) - H["LeftHand"]) - (r.head["Offhand"] - r.head["LeftHand"])
    # the string
    if c["str"] > 0.02:
        for b, q in F.curl["Right", "hook"].items():
            p.q[b] = p.q[b].slerp(q, clamp(c["str"], 0, 1))
    G, H = p.world()
    go, ho = G["Offhand"], H["Offhand"]
    to_bow = lambda w: BOW.transposed() @ (go.inverted() @ (w - ho))
    rest = V((REST_S, TIP_E, 0)) * K
    k = clamp(c["str"], 0, 1)
    nock = rest + V((0, c["buzz"], 0))
    if k > 0:
        fist = F.palm(p, "Right", -1)
        nock = nock.lerp(to_bow(fist) + V((0.02, 0.026, 0)), k)
    for n, s in (("Up", 1), ("Low", -1)):
        a, tip = bend_limb(n, s, nock)
        q = turn(EH, -s * a * 0.5)
        p.q[f"Bow{n}1"], p.q[f"Bow{n}2"] = q, q
        way = BOW @ (nock - tip)
        d0 = V((0, s, 0))
        p.q[f"String{n}"] = (q @ q).inverted() @ d0.rotation_difference(way.normalized())
        full = abs(s * TIP_S - REST_S) * K
        w = max(c["lit"], 0.001)
        p.scale(f"String{n}", w, way.length / full * (1 if w > 0.08 else 0.001), w)
    p.t["StringHand"] = BOW @ (nock - rest)
    F.plumb(p, ("Charm1",), 0.9)
    # the arrow: its nock is in the fingers, on the string it lies over the bow hand
    size, kn = c["arrow"], clamp(c["nock"], 0, 1)
    p.scale("Weapon", max(size, 0.001), max(size * clamp(0.62 + c["out"] * 1.4, 0.62, 1), 0.001), max(size, 0.001))
    w = lambda v: ho + go @ (BOW @ v)
    d = V(c["axis"][1])
    a = F.palm(p, "Right", -1) + d * 0.026
    if kn > 0:
        a = a.lerp(w(nock), kn)
        d = d.slerp((w(V((REST_S - 0.4, 0.5, 2.9)) * K) - a).normalized(), kn, d)
    B0 = frame_of((0, -1, 0), mir(EA, -1)).transposed()
    gi = G["RightHand"].inverted()
    p.q["Weapon"] = gi @ (frame_of(d, V(c["axis"][0])) @ B0).to_quaternion()
    p.t["Weapon"] = gi @ (a + d * NOCK_BACK * K - H["RightHand"]) - (r.head["Weapon"] - r.head["RightHand"])
    x, y, z, yaw, pitch, big = c["shot"]
    F.free(p, c, "Arrow2", V((x, y, z)), V((0, 0, 1)).rotation_difference(aim(yaw, pitch)), big)
    p.scale("Eyes", max(c["eyes"], 0.001))


F.dress = dress
LAG = dict(hips=-0.03, hipr=-0.03, spine=-0.01)


def action(name, L, lag=LAG, base=None, end=None):
    return Score(base or BASE, L, lag=lag, end=end or BASE)


# ------------------------------------------------------------------ clips
def apose():
    def more(p):
        p.scale("Weapon", 0.001)
        p.scale("Arrow2", 0.001)
    return F.apose(weapon=None, offhand=((1.02, -0.10, 0.92), (0, 0, 1), (1, 0, 0)), more=more)


def idle():
    """A hunter who listens: hardly a movement, then the skull turns, sharp as an animal."""
    L = 5.0

    def at(t):
        a = TAU * t / L
        br = math.sin(2 * a)
        turn_ = track(t, (0, 0), (0.9, 0), (1.12, 17, smooth), (2.35, 17), (2.6, -11, smooth), (3.7, -11), (4.05, 0, smooth), (L, 0))
        tilt = track(t, (0, 0), (0.95, 0), (1.2, 6, smooth), (2.35, 6), (2.6, -5, smooth), (3.7, -5), (4.1, 0, smooth), (L, 0))
        return add(BASE, hips=(0.012 * math.sin(a), 0.004 * math.cos(a), 0.006 * math.sin(2 * a - 0.5)), hipr=(0.4 * br, 0.8 * math.sin(a), 1.4 * math.sin(a - 0.3)),
                   spine=(0.8 * br, -0.6 * math.sin(a), 0), chest=(-1.8 * br, -0.5 * math.sin(a), 0.16 * turn_), look=(turn_, 1.2 * math.sin(2 * a - 0.9) - 0.10 * abs(turn_), tilt),
                   lat=(0.008 * math.sin(a - 0.4), 0.006 * math.sin(a), 0.010 * math.sin(2 * a - 0.8)), lblade=(1.5 * math.sin(a), 1.2 * math.sin(a - 0.8)),
                   rh=(0.008 * math.sin(a - 0.6), 0.010 * math.sin(a), 0.012 * math.sin(2 * a - 0.8)), rhand=(0.18 * math.sin(2 * a - 1.4), 0))
    return F.clip("Idle", L, at, loop=True)


def bow(yaw=0, pitch=0, cant=12, near=90):
    """Channels that aim the bow: where the arrow goes, and how far its upper limb leans to his right."""
    e, up, left = aim(yaw, pitch), aim(yaw, pitch + 90), aim(yaw + 90, 0)
    s = up * math.cos(rad(cant)) - left * math.sin(rad(cant))
    lb = angles(s)
    return dict(lblade=lb, ledge=edge_of(lb, e, near))


def anchored(nock, pull, yaw=0, pitch=0, cant=12):
    """Bow placed so that a string drawn by `pull` meets the point `nock` (from the pelvis)."""
    c = bow(yaw, pitch, cant)
    s, e = aim(*c["lblade"]), aim(yaw, pitch)
    return dict(c, lat=tuple(V(nock) - s * REST_S * K - e * (TIP_E * K - pull)), pull=pull)


def jaw(c):
    """Where the string rests at full draw: beside the jaw of the skull, on his right (from the pelvis)."""
    c = {**BASE, **c}
    p = F.body(Pose(BONES), c)
    G, _ = p.world("Chest")
    want = euler(x=c["look"][1], y=c["look"][2], z=c["look"][0])
    a = math.degrees(G["Chest"].rotation_difference(want).angle)
    want = G["Chest"].slerp(want, min(1, F.neck / max(a, 1e-3)))
    p.q["Neck"] = G["Chest"].inverted() @ G["Chest"].slerp(want, 0.42)
    p.q["Head"] = G["Chest"].slerp(want, 0.42).inverted() @ want
    G, H = p.world("Head")
    return H["Head"] + G["Head"] @ (skull(-8.4, 15, -9.5) * K - BONES.head["Head"]) + V((-0.022, -0.006, 0)) - F.pelvis - V(c["hips"])


def drawn(c, pull, yaw=0, pitch=0, cant=6):
    """Pose c at full draw: string at the jaw, bow arm out, elbow high behind."""
    return dict(DRAWN, **c, **anchored(jaw(c), pull, yaw, pitch, cant))


DRAWN = dict(polr=(-0.45, 1.0, 0.42), poll=(0.5, 0.35, -0.8))
FULL = 0.55


def fetch(k, t0, t1, t2):
    """Hand to the quiver at t0, arrow free at t1, arrow on the string at t2."""
    k(0.0, quiv=1, hold=0, rest=True).key(t0 - 0.08, hold=0).key(t0, hold=1)
    k(t0, out=0.0).key(t1, out=0.36).key(t2, out=0.36)
    k(t0 - 0.045, arrow=0).key(t0 - 0.01, arrow=1)
    k(t1 - 0.02, str=0).key(t2, str=1)
    k(t1 + 0.04, nock=0).key(t2, nock=1)
    k(t0 * 0.42, polr=(-0.7, -0.25, -0.65)).key(t0 - 0.05, polr=(-0.75, -0.65, 0.15)).key(t1, polr=(-0.85, -0.3, 0.45)).key((t1 + t2) / 2, polr=(-0.95, 0.1, 0.25)).key(t2, polr=(-0.8, 0.55, 0.0))
    k(t0 * 0.4, rh=(-0.44, -0.34, 0.46), rfin=(0, 100), rpalm=(100, 0), rhand=(0.5, 0)).key(t0 - 0.0, rh=(-0.42, 0.04, 0.80), rfin=(0, 190), rpalm=(96, 0), rhand=(0.5, 0))


def loose(k, t, at, back=(-0.26, 0.26, 0.70)):
    """The fingers open: the string leaves them, the hand flies back past the ear. at: the jaw."""
    k(t, str=1, hold=1, arrow=1, nock=1, rest=True).key(t + 0.012, str=0, hold=0, arrow=0, rest=True).key(t + 0.2, nock=0)
    k(t + 0.02, quiv=1, rest=True).key(t + 0.2, quiv=0)
    k(t, rh=tuple(at), rfin=(10, 10), rpalm=(80, 0), rhand=(0.3, 0.2)).key(t + 0.09, rh=back, rfin=(20, 58), rpalm=(62, 8), rhand=(0.75, 0))


def sings(c, t, t0, amp=0.030):
    """The string swings to and fro after the release."""
    u = t - t0
    if u > 0.012:
        c["buzz"] = amp * math.exp(-7.5 * u) * math.cos(TAU * u * 11)
    return c


def flight(c, t, t0, a, b, speed=26, stay=0.0):
    """Arrow in the air from a to b; with `stay` it sticks there that long and sinks away."""
    a, b = V(a), V(b)
    d = b - a
    n = d.length / speed
    u = t - t0
    if 0.012 < u < n + (stay or 0.02):
        w = clamp(u / n, 0, 1)
        q = a + d * w
        yaw, pitch = angles(d)
        size = 1.0
        if stay and u > n:
            pitch += 5 * math.exp(-9 * (u - n)) * math.sin(48 * (u - n))
            size = 1 - smooth((u - n - stay + 0.25) / 0.22)
        c["shot"] = (q.x, q.y, q.z, yaw, pitch, size)
    else:
        q = a if u <= 0.012 else b
        c["shot"] = (q.x, q.y, q.z, *angles(d), 0)
    return c


def walk():
    """The hunter's walk: low, on soft soles, the head level while everything below it moves."""
    L = 1.30

    def at(t):
        a = TAU * t / L
        c = add(BASE, hips=(0.026 * math.sin(a), -0.02, -0.070 - 0.016 * math.cos(2 * a + 0.4)), hipr=(9, 2.4 * math.sin(a), -9 + 8 * math.cos(a)),
                spine=(5 + 1.2 * math.cos(2 * a), -2 * math.sin(a), -2 - 4 * math.cos(a)), chest=(3 + 1.0 * math.cos(2 * a - 0.4), -1.5 * math.sin(a), 2 - 5 * math.cos(a - 0.3)),
                look=(-4 + 7 * math.sin(a - 0.5), 1 + 0.8 * math.cos(2 * a - 0.8), 3 + 1.5 * math.sin(a)))
        for k, ph in (("lf", t / L), ("rf", t / L + 0.5)):
            y, z, pit = gait(ph, WALK, 0.98, 0.95)
            c[k] = (-0.005, y, z, pit, 7)
        sw = math.cos(a - 0.35)
        c["lat"] = (0.47, -0.17 - 0.035 * sw, 0.02 + 0.010 * math.cos(2 * a))
        c["lblade"], c["ledge"] = (12 + 2 * math.sin(a), 24 + 4 * math.cos(2 * a - 0.6)), 70
        c["poll"] = (0.75, 0.6, 0.0)
        c["rh"] = (-0.40 + 0.03 * sw, -0.16 - 0.15 * sw, 0.02 + 0.02 * abs(sw))
        c["rfin"], c["rpalm"], c["rhand"] = (6, -48 - 14 * sw), (86, -4), (0.45, 0)
        return c
    return F.clip("Walk", L, at, loop=True, wind=lambda t: (0, 2.0, 0.2))


def run_pose(u):
    a = TAU * u
    c = dict(BASE, hips=(0.020 * math.sin(a), -0.06, -0.12 + 0.055 * math.sin(2 * a - 1.0)), hipr=(23, -5 * math.sin(a), 14 * math.cos(a) - 2),
             spine=(9, 3 * math.sin(a), -9 * math.cos(a) - 2), chest=(3 + 2.4 * math.cos(2 * a), 2 * math.sin(a), -12 * math.cos(a - 0.2) - 4), look=(0, 2 - 1.8 * math.cos(2 * a - 0.5), 0))
    for k, ph in (("lf", u), ("rf", u + 0.5)):
        y, z, pit = gait(ph, RUN, 1.10, 1.05)
        c[k] = (-0.02, y, z, pit, 4)
    sw = math.cos(a - 0.3)
    # the bow lies along his flank, drawn back; the right arm drives
    c["lat"], c["lblade"], c["ledge"] = (0.42, 0.13 - 0.07 * sw, 0.10 + 0.02 * math.cos(2 * a - 1)), (14 + 3 * sw, 6 + 5 * math.cos(2 * a - 1.4)), 66
    c["poll"] = (0.7, 0.8, 0.3)
    c["rh"] = (-0.34 + 0.06 * max(sw, 0), -0.10 - 0.34 * sw, 0.16 + 0.16 * sw * (1 if sw > 0 else 0.4))
    c["rfin"], c["rpalm"], c["rhand"] = (18, 6 + 42 * sw), (92, 0), (0.2, 0.45)
    c["polr"] = (-0.55, 0.8, -0.25)
    return c


def charge():
    """Head down, antlers first: he runs like the animal he killed."""
    L = 0.62
    return F.clip("Charge", L, lambda t: run_pose(t / L), loop=True, wind=lambda t: (0.6 * math.sin(TAU * t / 0.31), 11.0, 1.6 + 1.2 * math.sin(TAU * t / 0.155)))


def retreat():
    """Back to his place: one long leap backwards, he lands low, one hand on the ground."""
    L = 1.25
    s = action("Retreat", L)
    k = s.key
    k(0.17, hips=(0, 0.02, -0.26), hipr=(20, 0, 8), spine=(10, 0, 0), chest=(6, 0, 0), look=(0, 0, 0), lat=(0.48, -0.20, 0.10), lblade=(20, 40), ledge=80, rh=(-0.42, -0.24, 0.0), rfin=(0, -30), rpalm=(90, 0))
    k(0.18, root=(0, 0, 0, 0), rest=True).key(0.32, root=(0, 0, 0.27, 0)).key(0.44, root=(0, 0, 0.34, 0)).key(0.56, root=(0, 0, 0.18, 0)).key(0.64, root=(0, 0, 0, 0), rest=True)
    k(0.40, hips=(0, 0, 0.0), hipr=(-2, 0, 4), spine=(2, 0, 0), chest=(2, 0, 0), look=(0, 8, 0), lat=(0.62, -0.14, 0.34), lblade=(30, 60), ledge=100, rh=(-0.62, -0.10, 0.36), rfin=(-60, 10), rpalm=(40, -60), rhand=(0.8, 0))
    k(0.72, hips=(0, 0.06, -0.46), hipr=(30, 0, 10), spine=(16, 0, -4), chest=(10, 0, -6), look=(0, -6, 0), lat=(0.62, -0.10, 0.22), lblade=(34, 34), ledge=90, rh=(-0.26, -0.50, -0.46), rfin=(-10, -34), rpalm=(0, -90), rhand=(0.35, 0))
    k(0.82, hips=(0, 0.05, -0.44), rh=(-0.26, -0.50, -0.47))
    k(0.17, lf=(0.04, -0.17, 0, 14, 8), rf=(0.07, 0.16, 0, 20, 34)).key(0.28, lf=(0.02, -0.26, 0.03, 40, 6), rf=(0.05, 0.02, 0.03, 44, 26))
    k(0.44, lf=(0.05, -0.42, 0.14, 10, 8), rf=(0.07, -0.02, 0.10, 34, 22)).key(0.57, lf=(0.07, -0.36, 0.05, -8, 12), rf=(0.10, 0.22, 0.02, 20, 32)).key(0.64, lf=(0.08, -0.30, 0, 0, 16), rf=(0.12, 0.30, 0, 24, 40))
    k(0.90, lf=(0.08, -0.30, 0, 0, 16), rf=(0.12, 0.30, 0, 20, 40)).key(1.04, lf=(0.05, -0.22, 0.03, 8, 10), rf=(0.09, 0.22, 0, 8, 36))
    s.home()
    return F.scored("Retreat", s, follow=False, wind=lambda t: (0, -5.5 * smooth((t - 0.16) / 0.1) * (1 - smooth((t - 0.44) / 0.14)), 1.0 - 9.0 * smooth((t - 0.44) / 0.10) * (1 - smooth((t - 0.86) / 0.16))))


SHOT1 = 1.10


def bone_arrow():
    """One arrow, one breath: over the shoulder, onto the string, to the jaw, gone."""
    L = 2.0
    s = action("BoneArrow", L)
    k = s.key
    fetch(k, 0.32, 0.45, 0.63)
    k(0.24, hips=(-0.02, 0.0, -0.09), hipr=(5, 0, -16), spine=(3, 2, -8), chest=(2, 3, -10), look=(2, 3, 4), lat=(0.40, -0.42, 0.18), **bow(20, -20, 34))
    k(0.44, hips=(0.0, -0.02, -0.10), hipr=(6, 0, -30), spine=(4, 0, -10), chest=(3, 0, -12), look=(1, 5, 2), lat=(0.20, -0.54, 0.30), **bow(8, -22, 34))
    k(0.62, hips=(0.03, -0.02, -0.10), hipr=(8, 0, -42), spine=(5, 0, -12), chest=(3, 0, -13), look=(0, 5, 2), **anchored((-0.07, -0.38, 0.42), 0.02, 2, -16, 26))
    full = dict(hips=(0.05, 0.02, -0.085), hipr=(9, 0, -53), spine=(5, 0, -12), chest=(0, 0, -14), look=(0, 5, -4))
    k(0.94, **drawn(full, FULL - 0.02, 1, -7, 7))
    k(SHOT1, rest=True, **drawn(dict(full, chest=(0, 0, -16)), FULL, 1, -7, 7))
    loose(k, SHOT1, jaw(full), (-0.34, 0.28, 0.70))
    away = V(drawn(full, FULL, 1, -7, 7)["lat"])
    k(SHOT1 + 0.05, lat=tuple(away + V((0.015, -0.02, -0.01))), **bow(3, -13, 10))
    k(SHOT1 + 0.16, hips=(0.05, 0.0, -0.09), hipr=(9, 0, -57), spine=(5, 0, -13), chest=(1, 0, -18), look=(0, 4, -3), lat=tuple(away + V((0.02, 0.0, -0.03))), **bow(4, -24, 14))
    k(SHOT1 + 0.32, hips=(0.04, 0.0, -0.09), hipr=(8, 0, -53), spine=(5, 0, -12), chest=(1, 0, -16), look=(0, 3, -2), lat=tuple(away + V((0.05, 0.06, -0.10))), rh=(-0.38, 0.25, 0.60), rfin=(10, 40), **bow(8, -20, 12))
    k(SHOT1 + 0.45, polr=(-0.7, 0.8, 0.1))
    k(0.04, lf=(0.04, -0.17, 0, 0, 8)).key(0.16, lf=(-0.01, -0.26, 0.05, 6, -10)).key(0.28, lf=(-0.06, -0.32, 0, 0, -34)).key(1.50, lf=(-0.06, -0.32, 0, 0, -34)).key(1.66, lf=(-0.01, -0.24, 0.04, 8, -10)).key(1.80, lf=(0.04, -0.17, 0, 0, 8))
    k(0.20, rf=(0.07, 0.16, 0, 0, 34)).key(0.36, rf=(0.02, 0.22, 0.03, 12, 58)).key(0.50, rf=(-0.04, 0.27, 0, 0, 78)).key(1.60, rf=(-0.04, 0.27, 0, 0, 78)).key(1.77, rf=(0.02, 0.21, 0.03, 10, 54)).key(1.92, rf=(0.07, 0.16, 0, 0, 34))
    s.home()
    return F.scored("BoneArrow", s, follow=False, extra=lambda c, t: flight(sings(c, t, SHOT1), t, SHOT1, (-0.10, -0.55, 1.58), (0.0, -6.0, 0.95)))


SHOT2, SNARE = 1.22, V((-0.25, -2.45, 0.0))
ARC0 = V((-0.12, -0.50, 1.16))
STUCK = SNARE - (SNARE - ARC0).normalized() * 0.76   # the point is a hand deep in the ground


def thorn_snare():
    """On one knee he shoots into the ground before the enemy; then he closes his fist, and the wood obeys."""
    L = 3.0
    s = action("ThornSnare", L)
    k = s.key
    fetch(k, 0.33, 0.46, 0.68)
    k(0.24, hips=(-0.02, 0.02, -0.14), hipr=(8, 0, -14), spine=(4, 2, -8), chest=(3, 3, -10), look=(2, 8, 4), lat=(0.42, -0.40, 0.16), **bow(20, -30, 34))
    k(0.46, hips=(-0.01, 0.0, -0.32), hipr=(8, 0, -28), spine=(4, 0, -10), chest=(4, 0, -12), look=(1, 12, 2), lat=(0.24, -0.52, 0.28), **bow(8, -32, 38))
    k(0.68, hips=(0.02, 0.04, -0.52), hipr=(9, 0, -40), spine=(5, 0, -12), chest=(4, 0, -14), look=(0, 14, 2), **anchored((-0.07, -0.38, 0.40), 0.02, 2, -34, 26))
    k(0.74, hips=(0.02, 0.05, -0.545))
    full = dict(hips=(0.04, 0.06, -0.53), hipr=(12, 0, -50), spine=(8, 0, -13), chest=(4, 0, -16), look=(0, 20, -4))
    k(1.04, **drawn(full, FULL - 0.03, 1, -27, 10))
    k(SHOT2, rest=True, **drawn(full, FULL - 0.01, 1, -27, 10))
    loose(k, SHOT2, jaw(full), (-0.38, 0.24, 0.66))
    away = V(drawn(full, FULL - 0.01, 1, -27, 10)["lat"])
    k(SHOT2 + 0.05, lat=tuple(away + V((0.015, -0.02, -0.01))), **bow(3, -32, 12))
    k(SHOT2 + 0.18, hips=(0.04, 0.05, -0.53), hipr=(12, 0, -50), spine=(8, 0, -13), chest=(4, 0, -17), look=(0, 20, -3), lat=tuple(away + V((0.03, 0.02, -0.03))), **bow(6, -38, 16))
    # the hand that let go comes forward, opens, and closes to a fist: the ring of thorns closes with it
    k(SHOT2 + 0.40, hips=(0.0, 0.02, -0.52), hipr=(8, 0, -26), spine=(6, 0, -6), chest=(5, 0, -6), look=(0, 14, 0), lat=(0.44, -0.38, 0.26), rh=(-0.30, -0.42, 0.52), rfin=(6, 34), rpalm=(10, -30), rhand=(0.9, 0), polr=(-0.8, 0.2, -0.5), **bow(40, -30, 10))
    k(SHOT2 + 0.52, rh=(-0.28, -0.50, 0.50), rfin=(6, 30), rpalm=(4, -34), rhand=(1.0, 0))
    k(SHOT2 + 0.70, hips=(0.0, 0.05, -0.53), hipr=(4, 0, -28), spine=(2, 0, -8), chest=(0, 0, -10), look=(0, 12, 4), lat=(0.46, -0.32, 0.22), rh=(-0.30, -0.28, 0.52), rfin=(4, 64), rpalm=(150, 0), rhand=(0, 1), **bow(46, -28, 8))
    k(SHOT2 + 1.02, hips=(0.0, 0.04, -0.52), hipr=(5, 0, -24), spine=(3, 0, -7), chest=(1, 0, -8), look=(0, 12, 5), lat=(0.47, -0.31, 0.21), rh=(-0.31, -0.26, 0.53), rfin=(4, 66), rpalm=(150, 0), rhand=(0, 1), polr=(-0.8, 0.3, -0.5), **bow(48, -26, 8))
    k(2.56, hips=(-0.01, 0.0, -0.20), hipr=(12, 0, -4), spine=(8, 0, -4), chest=(5, 0, -4), look=(2, 6, 0), rh=(-0.40, -0.24, 0.10), rfin=(0, -30), rpalm=(90, 0), rhand=(0.3, 0.4))
    k(0.08, lf=(0.04, -0.17, 0, 0, 8)).key(0.24, lf=(0.0, -0.32, 0.06, 0, -4)).key(0.40, lf=(-0.03, -0.44, 0, 0, -14)).key(2.34, lf=(-0.03, -0.44, 0, 0, -14)).key(2.58, lf=(0.0, -0.30, 0.05, 8, -4)).key(2.76, lf=(0.04, -0.17, 0, 0, 8))
    k(0.20, rf=(0.07, 0.16, 0, 4, 34)).key(0.44, rf=(0.03, 0.27, 0.02, 40, 24)).key(0.68, rf=(0.02, 0.36, 0, 72, 22)).key(2.20, rf=(0.02, 0.36, 0, 72, 22)).key(2.50, rf=(0.04, 0.28, 0.02, 38, 28)).key(2.72, rf=(0.07, 0.16, 0, 6, 34))
    s.home()
    # his eyes flare when the thorns close
    k(SHOT2 + 0.42, eyes=1).key(SHOT2 + 0.70, eyes=1.7).key(SHOT2 + 1.1, eyes=1.2).key(2.7, eyes=1)
    return F.scored("ThornSnare", s, follow=False, extra=lambda c, t: flight(sings(c, t, SHOT2), t, SHOT2, ARC0, STUCK, 26, 1.2))


SHOT3 = 1.72


def ghost_hunt():
    """He lifts the empty bow over his head, draws nothing but light, and lets the stag run."""
    L = 3.5
    s = action("GhostHunt", L)
    k = s.key
    # both hands meet low in front of him, the skull bows
    k(0.0, str=0, hold=0).key(0.22, hold=0).key(0.34, hold=1, str=1).key(0.36, polr=(-0.8, 0.5, -0.3))
    k(0.18, rh=(-0.20, -0.34, 0.14), rfin=(10, -30), rpalm=(90, 0), rhand=(0.6, 0))
    k(0.36, hips=(0.0, 0.02, -0.17), hipr=(10, 0, -14), spine=(8, 0, -6), chest=(6, 0, -6), look=(4, 24, 6), **anchored((0.02, -0.36, 0.20), 0.0, 6, -34, 34))
    # up over the head
    k(0.66, hips=(0.0, 0.01, -0.10), hipr=(2, 0, -32), spine=(0, 0, -8), chest=(-4, 0, -9), look=(0, 0, 0), **anchored((-0.06, -0.40, 0.66), 0.04, 3, 4, 18))
    k(0.94, hips=(0.0, 0.03, -0.05), hipr=(-3, 0, -44), spine=(-4, 0, -10), chest=(-9, 0, -12), look=(0, -22, -4), polr=(-0.8, 0.5, 0.35), poll=(0.7, 0.3, -0.5), **anchored((-0.12, -0.27, 1.00), 0.10, 1, 20, 9))
    # and down into the full draw
    full = dict(hips=(0.05, 0.06, -0.16), hipr=(7, 0, -55), spine=(4, 0, -13), chest=(-2, 0, -16), look=(0, 4, -5))
    k(1.42, **drawn(full, FULL - 0.01, 1, -4, 6))
    k(SHOT3 - 0.06, **drawn(full, FULL + 0.015, 1, -3, 6))
    k(SHOT3, rest=True, **drawn(full, FULL + 0.015, 1, -3, 6))
    k(SHOT3, str=1, hold=1, rest=True).key(SHOT3 + 0.012, str=0, hold=0, rest=True)
    k(SHOT3, rh=tuple(jaw(full)), rfin=(10, 10), rpalm=(80, 0), rhand=(0.3, 0.2)).key(SHOT3 + 0.09, rh=(-0.40, 0.34, 0.72), rfin=(30, 58), rpalm=(56, 8), rhand=(0.9, 0))
    away = V(drawn(full, FULL + 0.015, 1, -3, 6)["lat"])
    # the recoil goes through the whole man
    k(SHOT3 + 0.06, hips=(0.05, 0.10, -0.16), hipr=(4, 0, -59), chest=(-5, 0, -20), look=(0, 0, -4), lat=tuple(V(away) + V((0.02, 0.03, 0.03))), **bow(5, 8, 15))
    k(SHOT3 + 0.26, hips=(0.05, 0.05, -0.15), hipr=(7, 0, -59), spine=(4, 0, -14), chest=(-2, 0, -20), look=(0, 2, -3), rh=(-0.38, 0.33, 0.66), rfin=(24, 44), lat=tuple(V(away) + V((0.02, 0.0, -0.02))), **bow(5, -14, 17))
    k(SHOT3 + 0.62, hips=(0.03, 0.03, -0.13), hipr=(6, 0, -50), spine=(4, 0, -11), chest=(0, 0, -14), look=(0, 1, -2), rh=(-0.40, 0.22, 0.46), rfin=(10, 10), rpalm=(80, 0), rhand=(0.5, 0), lat=tuple(V(away) + V((0.06, 0.10, -0.14))), polr=(-0.8, 0.7, 0.0), **bow(10, -16, 12))
    # a hunter's bow to what he killed
    k(SHOT3 + 1.02, hips=(-0.02, 0.02, -0.12), hipr=(9, 0, -6), spine=(9, 0, -4), chest=(8, 0, -5), look=(0, 34, 0), lat=(0.48, -0.30, 0.10), rh=(-0.09, -0.27, 0.37), rfin=(66, 16), rpalm=(180, 0), rhand=(0.1, 0.8), polr=(-0.9, 0.0, -0.4), **bow(70, -10, 6))
    k(SHOT3 + 1.20, look=(0, 36, 0), rh=(-0.09, -0.265, 0.37))
    k(0.06, lf=(0.04, -0.17, 0, 0, 8)).key(0.22, lf=(-0.02, -0.28, 0.06, 6, -10)).key(0.38, lf=(-0.10, -0.40, 0, 0, -32)).key(2.60, lf=(-0.10, -0.40, 0, 0, -32)).key(2.86, lf=(-0.02, -0.28, 0.05, 8, -10)).key(3.06, lf=(0.04, -0.17, 0, 0, 8))
    k(0.34, rf=(0.07, 0.16, 0, 0, 34)).key(0.52, rf=(0.02, 0.26, 0.03, 12, 58)).key(0.68, rf=(-0.04, 0.34, 0, 0, 76)).key(2.72, rf=(-0.04, 0.34, 0, 0, 76)).key(3.00, rf=(0.03, 0.24, 0.03, 10, 54)).key(3.20, rf=(0.07, 0.16, 0, 0, 34))
    k(0.30, lit=1).key(0.60, lit=1.5).key(1.0, lit=2.0).key(SHOT3, lit=3.6, rest=True).key(SHOT3 + 0.03, lit=0.5).key(SHOT3 + 0.7, lit=0.6).key(3.2, lit=1)
    k(0.40, eyes=1).key(1.0, eyes=1.5).key(SHOT3, eyes=2.0).key(SHOT3 + 0.3, eyes=1.0).key(SHOT3 + 1.0, eyes=0.6).key(3.2, eyes=1)
    s.home()

    def more(c, t):
        # the bow trembles at full draw
        w = smooth((t - 1.36) / 0.2) * (1 if t < SHOT3 else 0)
        c["lat"] = tuple(V(c["lat"]) + V((0.0022 * math.sin(t * 83), 0, 0.0028 * math.sin(t * 71))) * w)
        return sings(c, t, SHOT3, 0.045)
    return F.scored("GhostHunt", s, follow=False, extra=more)


def hit():
    s = action("Hit", 0.9, lag={})
    k = s.key
    k(0.06, hips=(0.0, 0.10, -0.08), hipr=(-10, 4, 30), spine=(-10, 3, 8), chest=(-12, 5, 10), look=(28, -14, 14), lat=(0.53, -0.12, 0.14), lblade=(40, 58), ledge=112, rh=(-0.52, -0.16, 0.28), rfin=(-40, 20), rpalm=(40, -30), rhand=(0.9, 0))
    k(0.17, hips=(0.0, 0.14, -0.14), hipr=(-4, 4, 30), spine=(-4, 3, 9), chest=(-6, 4, 10), look=(20, -2, 10), lat=(0.54, -0.08, 0.11), lblade=(44, 56), rh=(-0.54, -0.06, 0.22), rfin=(-44, 0), rpalm=(50, -20))
    k(0.44, hips=(-0.01, 0.05, -0.14), hipr=(12, 0, 18), spine=(9, 0, -2), chest=(8, 0, -3), look=(4, 6, 0), lat=(0.52, -0.24, 0.04), lblade=(28, 70), rh=(-0.42, -0.24, 0.02), rfin=(-10, -50), rpalm=(80, 0), rhand=(0.5, 0.1))
    k(0.03, rf=(0.07, 0.16, 0, 0, 34)).key(0.12, rf=(0.08, 0.27, 0.05, 10, 36)).key(0.20, rf=(0.09, 0.34, 0, 4, 38)).key(0.46, rf=(0.09, 0.34, 0, 8, 38)).key(0.58, rf=(0.08, 0.24, 0.04, 14, 36)).home(0.72, "rf")
    k(0.09, lf=(0.04, -0.17, 0, -10, 8)).key(0.24, lf=(0.04, -0.17, 0, 0, 8))
    k(0.03, eyes=1).key(0.08, eyes=0.35).key(0.2, eyes=1.3).key(0.5, eyes=1)
    s.home()
    return F.scored("Hit", s, follow=False)


def victory():
    """He plants the bow, bows his head for the dead, then the stag in him roars."""
    L = 3.4
    s = action("Victory", L, lag={})
    k = s.key
    stand = dict(lat=(0.50, -0.26, 0.02), lblade=(60, 86), ledge=60)
    k(0.42, hips=(-0.02, 0.0, -0.06), hipr=(8, 0, 10), spine=(9, 0, -3), chest=(9, 0, -3), look=(0, 34, 0), rh=(-0.09, -0.27, 0.36), rfin=(66, 16), rpalm=(180, 0), rhand=(0.1, 0.8), polr=(-0.9, 0.1, -0.4), **stand)
    k(0.86, hips=(-0.02, 0.0, -0.07), hipr=(9, 0, 10), spine=(10, 0, -3), chest=(10, 0, -3), look=(0, 38, 0), rh=(-0.09, -0.27, 0.36), rfin=(66, 16), rpalm=(180, 0), rhand=(0.1, 0.8), **stand)
    k(1.14, hips=(-0.02, 0.02, -0.12), hipr=(12, 0, 10), spine=(11, 0, 0), chest=(8, 0, 0), look=(0, 26, 0), lat=(0.54, -0.34, 0.12), lblade=(50, 74), ledge=70, rh=(-0.36, -0.36, 0.10), rfin=(20, -10), rpalm=(120, 0), rhand=(0.4, 0.6), polr=(-0.8, 0.5, -0.2))
    roar = dict(hips=(0.0, 0.03, -0.02), hipr=(-6, 0, 14), spine=(-9, 0, 0), chest=(-15, 0, -2), look=(6, -48, 0), lat=(0.62, -0.16, 0.66), lblade=(70, 58), ledge=96, rh=(-0.60, -0.12, 0.10), rfin=(-40, -20), rpalm=(10, 30), rhand=(1.0, 0), poll=(0.9, 0.2, -0.4), polr=(-0.8, 0.6, 0.1))
    k(1.44, **roar)
    k(2.36, **dict(roar, look=(-10, -50, 4), chest=(-17, 0, 2), lat=(0.62, -0.14, 0.70), rh=(-0.62, -0.10, 0.12)))
    k(2.90, hips=(-0.02, 0.0, -0.06), hipr=(3, 0, 15), spine=(4, 0, -3), chest=(3, 0, -4), look=(4, 0, -2), lat=(0.52, -0.26, 0.10), lblade=(30, 72), ledge=108, rh=(-0.44, -0.18, 0.0), rfin=(-14, -50), rpalm=(76, 0), rhand=(0.5, 0.1))
    k(1.1, eyes=1).key(1.45, eyes=2.0).key(2.3, eyes=1.9).key(2.8, eyes=1)
    k(1.1, lit=1).key(1.45, lit=2.4).key(2.3, lit=2.0).key(2.8, lit=1)
    s.home()

    def more(c, t):
        w = smooth((t - 1.4) / 0.12) * (1 - smooth((t - 2.3) / 0.2))
        c["look"] = tuple(V(c["look"]) + V((1.2 * math.sin(t * 47), 1.0 * math.sin(t * 39), 0)) * w)
        return c
    return F.scored("Victory", s, follow=False, extra=more)


def death():
    """The bow slips from his hand, he falls back into the moss, the antlers lie around his head like a crown.
    The light leaves his eyes, and what he hunted is free."""
    L = 3.6
    s = action("Death", L, lag={})
    k = s.key
    k(0.09, hips=(0.0, 0.10, -0.08), hipr=(-10, 4, 28), spine=(-10, 3, 8), chest=(-12, 5, 10), look=(24, -16, 14), lat=(0.53, -0.12, 0.18), lblade=(40, 58), rh=(-0.50, -0.20, 0.30), rfin=(-40, 20), rpalm=(40, -30), rhand=(0.9, 0))
    k(0.42, hips=(0.0, 0.10, -0.16), hipr=(10, 0, 20), spine=(12, 0, 2), chest=(12, 0, 2), look=(6, 18, 6), lat=(0.54, -0.22, 0.06), lblade=(34, 66), rh=(-0.08, -0.36, 0.36), rfin=(60, 10), rpalm=(180, 0), rhand=(0.5, 0.3), polr=(-0.9, 0.0, -0.4))
    k(0.74, hips=(0.0, 0.16, -0.20), hipr=(2, 0, 16), spine=(6, 0, 2), chest=(4, 0, 2), look=(0, -4, 0), rh=(-0.08, -0.34, 0.36), rfin=(60, 10), rpalm=(180, 0))
    k(1.02, hips=(0.0, 0.30, -0.44), hipr=(-20, 0, 12), spine=(4, 0, 2), chest=(2, 0, 2), look=(0, -20, 4), lh=(0.66, -0.12, 0.34), lfin=(40, 20), lpalm=(-30, -40), lhand=(0.7, 0), rh=(-0.40, -0.30, 0.40), rfin=(-20, 30), rpalm=(60, -20), rhand=(0.7, 0), polr=(-0.8, 0.5, -0.1))
    k(1.34, hips=(0.0, 0.52, -0.82), hipr=(-66, 2, 10), spine=(-2, 0, 0), chest=(4, 0, 0), look=(4, -62, 6), lh=(0.72, 0.34, 0.34), lfin=(70, 40), lpalm=(-20, 60), rh=(-0.66, 0.30, 0.36), rfin=(-60, 40), rpalm=(30, 60))
    k(1.48, hips=(0.0, 0.55, -0.88), hipr=(-82, 3, 9), spine=(-4, 0, 0), chest=(-4, 0, 0), look=(6, -86, 8), lh=(0.70, 0.42, 0.02), lfin=(90, 10), lpalm=(-10, 80), lhand=(0.4, 0), rh=(-0.62, 0.50, 0.02), rfin=(-80, 10), rpalm=(10, 80), rhand=(0.4, 0))
    k(1.60, hips=(0.0, 0.55, -0.86), hipr=(-79, 3, 9), chest=(1, 0, 0), look=(6, -78, 8))
    end = dict(hips=(0.0, 0.55, -0.88), hipr=(-82, 3, 9), spine=(-4, 0, 0), chest=(-3, 0, 0), look=(10, -84, 12), lh=(0.68, 0.40, -0.02), lfin=(84, -4), lpalm=(-10, 80), lhand=(0.2, 0), rh=(-0.56, 0.44, -0.02), rfin=(-70, -4), rpalm=(10, 80), rhand=(0.3, 0))
    k(1.86, **end)
    k(L, **dict(end, rest=True))
    k(0.80, own=1).key(0.98, own=0)
    k(0.86, poll=(0.7, 0.75, -0.1)).key(1.2, poll=(0.8, 0.5, -0.3)).key(1.5, poll=(0.6, 0.3, -0.7)).key(1.2, polr=(-0.8, 0.5, -0.3)).key(1.5, polr=(-0.6, 0.3, -0.7))
    k(0.06, rf=(0.07, 0.16, 0, 0, 34)).key(0.20, rf=(0.08, 0.32, 0.05, 10, 36)).key(0.32, rf=(0.09, 0.40, 0, 0, 38)).key(0.84, rf=(0.09, 0.40, 0, 14, 38)).key(1.06, rf=(0.10, 0.16, 0.06, 20, 30)).key(1.30, rf=(0.10, -0.06, 0.03, 0, 26)).key(1.55, rf=(0.11, -0.10, 0.0, 0, 24)).key(L, rf=(0.12, -0.09, 0.0, 0, 26))
    k(0.34, lf=(0.04, -0.17, 0, -4, 8)).key(0.52, lf=(0.05, 0.02, 0.05, 6, 10)).key(0.66, lf=(0.05, 0.10, 0, 0, 12)).key(0.92, lf=(0.05, 0.08, 0, 0, 12)).key(1.24, lf=(0.05, -0.16, 0.06, -8, 12)).key(1.50, lf=(0.06, -0.30, 0.02, -26, 14)).key(1.72, lf=(0.08, -0.33, 0.0, -30, 18)).key(L, lf=(0.09, -0.33, 0.0, -32, 20))
    k(0.05, eyes=1).key(0.10, eyes=0.4).key(0.3, eyes=1).key(1.9, eyes=0.9).key(2.2, eyes=0.45).key(2.34, eyes=0.8).key(2.75, eyes=0)
    k(0.9, lit=1).key(1.0, lit=0.6).key(2.2, lit=0.6).key(2.7, lit=0.02)
    seen = {}

    def more(c, t):
        c["fallen"] = None
        if t <= 0.80:
            return c
        if not seen:
            q = F.perform(Pose(BONES), dict(s.at(0.80), length=L, axis=(V((0, 0, 1)), V((0, -1, 0)))), 0.80)
            G, H = q.world("Offhand")
            seen["p"], seen["q"] = H["Offhand"], G["Offhand"] @ BOW.to_quaternion()
        # it tips over its lower tip and comes to rest on tines and string
        u = t - 0.80
        lie = (Matrix((V((0.55, -0.83, 0.0)), V((0.80, 0.53, 0.26)), V((0, 0, 1)))).transposed())
        s_ = V((0.50, -0.86, 0.02)).normalized()
        e_ = V((0.84, 0.49, 0.22))
        e_ = (e_ - s_ * e_.dot(s_)).normalized()
        q1 = Matrix((s_, e_, s_.cross(e_))).transposed().to_quaternion()
        w = clamp(u / 0.46, 0, 1)
        hop = 0.07 * max(math.sin(math.pi * clamp((u - 0.46) / 0.22, 0, 1)), 0)
        p1 = V((0.92, -0.30, 0.055))
        pos = seen["p"].lerp(p1, w)
        pos.z = seen["p"].z + (p1.z - seen["p"].z) * w * w + hop
        c["fallen"] = (pos, seen["q"].slerp(q1, smooth(w * 0.9 + 0.1 * smooth((u - 0.46) / 0.2))))
        return c
    return F.scored("Death", s, follow=False, extra=more, ground=True, wind=lambda t: (0, 0, -7 * smooth((t - 1.2) / 0.4)), loose=("Weapon", "Arrow", "Offhand", "Bow", "String", "Charm", "Mantle", "Coat", "Strand"))


def springs():
    out = []
    for sd, s in SIDES:
        up, low = f"{sd}UpLeg", f"{sd}Leg"
        out.append(Spring([f"{sd}Coat{i}" for i in (1, 2, 3)], stiff=0.15, damp=0.50, gravity=0.75, soften=0.90, floor=0.09, lay=True, bend=24, sail=0.4, avoid=[(up, 0.160, 0.140), (low, 0.120, 0.095)], side=(0.12 * s, 1, 0.1)))
        out.append(Spring([f"{sd}Flap{i}" for i in (1, 2)], stiff=0.18, damp=0.52, gravity=0.78, floor=0.04, lay=True, bend=36, sail=0.25, avoid=[(up, 0.135, 0.105)], side=(0.12 * s, -1, 0.05)))
    out.append(Spring([f"Mantle{i}" for i in (1, 2, 3, 4)], stiff=0.08, damp=0.68, gravity=0.85, soften=0.92, floor=0.08, lay=True, bend=26, sail=0.8, behind=("Chest", 0.20), avoid=[("LeftUpLeg", 0.23, 0.22), ("LeftLeg", 0.20, 0.18), ("LeftArm", 0.13, 0.10)], side=(0.1, 1, 0.35)))
    for i in range(len(STRANDS)):
        out.append(Spring([f"Strand{i+1}"], stiff=0.05, damp=0.86, gravity=0.6))
    out.append(Spring(["Charm1", "Charm2"], stiff=0.03, damp=0.86, gravity=0.7, bend=50, floor=0.03))
    out.append(Spring(["HipKnife"], stiff=0.3, damp=0.6, gravity=0.2, avoid=[("LeftUpLeg", 0.18, 0.18)], side=(1, 0, 0.3)))
    out.append(Spring(["Horn"], stiff=0.2, damp=0.7, gravity=0.4, avoid=[("RightUpLeg", 0.18, 0.18)], side=(-1, 0, 0.3)))
    return out


def build():
    r = rig()
    ms = meshes(r)
    for m in ms:
        m.scale(K)
    r.scaled(K)
    todo = (idle, walk, charge, retreat, bone_arrow, thorn_snare, ghost_hunt, hit, victory, death)
    if "CLIPS" in os.environ:
        names = os.environ["CLIPS"].lower().split(",")
        todo = [f for f in todo if f.__name__.replace("_", "") in names]
    clips = [apose(), *[f() for f in todo]]
    if "CHECK" in os.environ:
        F.strain(clips, skip=("Weapon", "Arrow", "String", "Bow", "Strand", "Charm"))
    return dict(meshes=ms, rig=r, clips=clips, springs=springs(), options=dict(gradient=0.06, whole_facets=True, ao_inset=0.22, ao_floor={"cloth": 0.5, "hair": 0.45}, apart=("Weapon", "Arrow2", "Offhand", "Bow", "String", "Charm")),
                sheet=[("rest", 0, 0), ("rest", 90, 0), ("rest", 180, 0), ("rest", 32, 8)])
