"""Valmyra, die Schwerterbin: legendary champion, designed here (no reference picture).

For everyone who falls she picks up the sword. A hundred swords became her wings: every long
feather is the blade of someone else, one of them belonged to a Kestrel Guard. Ivory like old
statues, gold, the crimson of the banners, and a sword of morning light in her chest.

Unit while modelling: centimetres, `K` turns them into metres. X = her left, -Y = front, Z = up.
Bind pose: arms in an A-pose, wings spread flat behind her. A wing lives in its own plane: angles
from the horizontal outwards, > 0 = up. Weapon space (s, e, f): s along the blade with 0 in the
right fist, e towards the edge, f across.
"""
import math
import os
import random

from kit import *
from kit.armor import *
from kit.fighter import *
from kit.parts import *

K = 0.01

IV, IVL, IVD, IVX = "#bbb3a2", "#d2cbbb", "#877f70", "#544d42"      # ivory
G, GL, GD = "#d3a349", "#e6bf6a", "#94692a"
R, RL, RD, RX = "#87222d", "#9b2c37", "#641923", "#3b1018"          # crimson
ST, STL, STD, STX = "#76808f", "#97a1af", "#555e6c", "#353b46"      # steel of the fallen
SUIT, SUITL, VOID = "#2c2529", "#3a3135", "#0b0809"
STRAP, STRAPD = "#54302a", "#371d1a"
DAWN, HOT, ROSE = "#ffdf8a", "#fff2c4", "#ffc060"
HAIR, HAIRL, HAIRD = "#3d2a2c", "#574042", "#271a1d"
PALE, WARM = "#fffaf0", "#ffe9b8"

S = Maker(pale=PALE, warm=WARM, wall=IVX, gold=(G, GL, GD), iron=(ST, STL, STD, "#c3cad4"), strap=(STRAP, STRAPD))
SIDES = (("Left", 1), ("Right", -1))
LIGHTS = (DAWN, HOT, DAWN, ROSE)

# ------------------------------------------------------------------ skeleton
PELVIS_Z = 105.0
SH = P(21.0, 1.0, 160.0)
ARM = Arm(SH, 50, 29.5, 56.5, 0.236)
AP, HP, W = ARM.at, ARM.hand, ARM.weapon
EA, EH = ARM.along, ARM.out
GRIP_R = V((-ARM.grip.x, ARM.grip.y, ARM.grip.z))
TIP_S = 116.0

# the wing: three arm bones and seven feathers, all in the plane y = WING_Y
WING_ROOT, WING_Y = P(8.5, 17.5, 151), 17.5
SEG = (44.0, 46.0, 40.0)
#            folded, half, spread
ARM_ANGLE = ((64, 60, 52), (81, 60, 38), (-68, 0, 16))
FAN = ((-93, -93, -86), (-92.5, -87, -72), (-92, -80, -58), (-91, -72, -43), (-90, -63, -28), (-88.5, -53, -12), (-87, -42, 5))
SEAT = ((0, 0.98), (1, 0.42), (1, 0.86), (2, 0.18), (2, 0.46), (2, 0.74), (2, 1.0))   # (segment, how far along it)
BLADE_L = (68, 80, 91, 101, 110, 117, 112)
QUILLS = 7
way = lambda deg: V((math.cos(rad(deg)), 0, math.sin(rad(deg))))
KNOTS = [WING_ROOT]
for l_, a_ in zip(SEG, ARM_ANGLE):
    KNOTS.append(KNOTS[-1] + way(a_[2]) * l_)
HILT = 27.0   # from the pivot of a feather to the guard of its sword


def seat(i):
    k, t = SEAT[i]
    return KNOTS[k].lerp(KNOTS[k + 1], t) + V((0, 3.0 + 1.9 * (QUILLS - 1 - i), 0))


TAB = [P(0, -13.6, 107), P(0, -16.8, 86), P(0, -18.4, 64), P(0, -19.4, 42), P(0, -20, 20)]
PLUME = [P(0, 11.5, 197), P(0, 23, 190), P(0, 28, 172), P(0, 29.5, 151), P(0, 30.5, 130)]
BRAID = [(9.0, -1.5, 174), (12.6, -11.5, 164.5), (14.0, -18.6, 149), (13.2, -18.0, 131), (12.6, -16.8, 113)]
HALO = P(0, 11.5, 191)
GREAT_K, GREAT_AT = 0.06, P(0, 5, 128)   # the sword of all of them, modelled small, hidden in her body
skirt_line = lambda k: [P(k * (9 + 9 * t), 11.5 + 11 * t, 107 - 95 * t) for t in (0, 0.26, 0.52, 0.77, 1)]


def rig():
    r = humanoid(dict(
        hips=P(0, 0, PELVIS_Z), spine=P(0, 0.5, 116), chest=P(0, 1, 131), neck=P(0, 1.5, 164), head=P(0, -0.5, 174), top=P(0, 0, 202),
        shoulder=P(7, 1.5, 161), arm=SH, elbow=AP(29.5, 0, 0), wrist=AP(56.5, 0, 0), fingers=HP(65, 0, 0),
        leg=P(11.5, 0, 99), knee=P(13.8, -0.5, 55.5), ankle=P(15.2, 1.5, 11.5), toe=P(17.8, -12, 3), toeEnd=P(19.2, -25.5, 3),
    ))
    ARM.bones(r)
    for sd, s in SIDES:
        m = lambda p: V((p.x * s, p.y, p.z))
        r.add(f"{sd}Pauldron", m(P(18, 1, 168)), m(P(38, 1, 164)), f"{sd}Shoulder")
        r.add(f"{sd}PauldronLow", m(P(21, 1, 163)), m(P(41, 1, 152)), f"{sd}Shoulder")
        r.add(f"{sd}Knee", m(P(13.8, -2, 55.5)), m(P(13.8, -15, 55.5)), f"{sd}UpLeg")
        for i, (x, y, z, x1, y1, z1) in enumerate(((9.5, -11, 106, 16.5, -15.5, 78), (16.5, 0, 106, 26, 0, 74))):
            r.add(f"{sd}Tasset{i+1}", m(P(x, y, z)), m(P(x1, y1, z1)), "Hips")
        r.chain(f"{sd}Skirt", [m(p) for p in skirt_line(1)], "Hips")
        par = "Chest"
        for i, n in enumerate("ABC"):
            r.add(f"{sd}Wing{n}", m(KNOTS[i]), m(KNOTS[i + 1]), par)
            par = f"{sd}Wing{n}"
        for i in range(QUILLS):
            q, d = seat(i), way(FAN[i][2])
            r.add(f"{sd}Quill{i+1}", m(q), m(q + d * 40), f"{sd}Wing{'ABC'[SEAT[i][0]]}")
            r.add(f"{sd}Blade{i+1}", m(q), m(q + d * (HILT + BLADE_L[i])), f"{sd}Quill{i+1}")
        for n, k in (("Tip", 1.0), ("TipIn", 0.55)):   # the longest feather draws a trail
            e = q + d * (HILT + BLADE_L[-1]) * k
            r.add(f"{sd}{n}", m(e), m(e + d * 4), f"{sd}Blade{QUILLS}")
    r.chain("Tabard", TAB, "Hips")
    r.chain("Plume", PLUME, "Head")
    for sd, s in SIDES:
        r.chain(f"{sd}Braid", [P(x * s, y, z) for x, y, z in BRAID], "Head")
    r.chain("Mantle", [P(-24, 11, 163), P(-34, 13, 141), P(-40, 14, 119), P(-44, 15, 98)], "Chest")
    r.heel_y = 8.5
    r.add("Halo", HALO, HALO + V((0, 0, 20)), "Neck")
    # everything that glows can go out: these bones shrink
    r.add("Eyes", P(0, -10, 187.5), P(0, -14, 187.5), "Head")
    r.add("Core", P(0, -14, 142), P(0, -19, 142), "Chest")
    r.add("Weapon", GRIP_R, GRIP_R + V((0, -10, 0)), "RightHand")
    r.add("WeaponTip", W(TIP_S, 0, 0), W(TIP_S, 0, 0) + V((0, -4, 0)), "Weapon")
    r.add("WeaponBase", W(22, 0, 0), W(22, 0, 0) + V((0, -4, 0)), "Weapon")
    r.add("WeaponGlow", W(60, 0, 0), W(60, 0, 0) + V((0, -4, 0)), "Weapon")
    r.add("Great", GREAT_AT, GREAT_AT + V((0, 0, 5)), "Root")
    r.add("GreatHeart", GREAT_AT, GREAT_AT + V((0, 0, 5)), "Great")
    return r


# ------------------------------------------------------------------ small shapes
def quill(l, w, t=1.5, cols=(IV, IVL), tip=(G, GL), gild=0.80, mat="metal", bend=0.0, base=0.5):
    """Feather of plate along +Z: diamond in section, broad side towards -Y, gilded point."""
    prof = [(0.0, base), (0.16, 0.92), (0.55, 1.0), (gild, 0.80), (1.0, 0.02)]
    rs = [[P(w / 2 * k + bend * z * z, 0, l * z), P(bend * z * z, -t / 2 * (0.4 + 0.6 * k), l * z), P(-w / 2 * k + bend * z * z, 0, l * z), P(bend * z * z, t / 2 * (0.4 + 0.6 * k), l * z)] for z, k in prof]
    m = loft(rs, cols[0], mat, jit=0.03)
    for j in range(4):
        for i in range(4):
            f = j * 4 + i
            m.col[f] = (tip if j == 3 else cols)[1 if i in (0, 3) else 0]
            if j == 3:
                m.mat[f] = "gold"
    return m


def lay(m, o, d, face):
    """Take a part along +Z whose broad side looks to -Y: point it along d, broad side towards `face`."""
    M = frame_of(d, face) @ frame_of((0, 0, 1), (0, -1, 0)).transposed()
    return m.map(lambda v: V(o) + M @ v)


# ------------------------------------------------------------------ the swords of the fallen
def outline(kind, L, w):
    """(position, half width towards the edge, half width towards the back)."""
    if kind == "straight":
        return [(0, 1.0, 1.0), (0.5, 0.92, 0.92), (0.88, 0.78, 0.78), (1, 0.02, 0.02)]
    if kind == "wedge":
        return [(0, 1.15, 1.15), (0.45, 0.80, 0.80), (0.82, 0.48, 0.48), (1, 0.02, 0.02)]
    if kind == "leaf":
        return [(0, 0.72, 0.72), (0.22, 0.60, 0.60), (0.62, 1.12, 1.12), (0.84, 0.82, 0.82), (1, 0.02, 0.02)]
    if kind == "falchion":
        return [(0, 0.70, 0.62), (0.5, 0.95, 0.60), (0.80, 1.45, 0.55), (0.93, 0.95, 0.40), (1, 0.05, -0.02)]
    if kind == "flame":
        return [(k / 9, (1 - 0.35 * k / 9) * (1 + (0.32 if k % 2 else -0.12)), (1 - 0.35 * k / 9) * (1 + (-0.12 if k % 2 else 0.32))) for k in range(8)] + [(1, 0.02, 0.02)]
    if kind == "broken":
        return [(0, 1.0, 1.0), (0.45, 0.94, 0.94), (0.74, 0.90, 0.90), (0.80, 0.75, 0.2)]
    raise KeyError(kind)


def blade(kind, L, w, t, steel, s0=0.0, fuller=None, b=0.22):
    """Blade along +X from s0, edge towards +Y; two bright edges, a flat or a coloured groove."""
    mid, lit, drk = steel
    rs = []
    for k, a, c in outline(kind, L, w):
        a, c = a * w, c * w
        x = s0 + k * L
        m_, h = (a - c) / 2, (a + c) / 2
        th = t * (1 - 0.45 * k)
        rs.append([V((x, a, 0)), V((x, m_ + h * 0.30, th)), V((x, m_ - h * 0.30, th)), V((x, -c, 0)), V((x, m_ - h * 0.30, -th)), V((x, m_ + h * 0.30, -th))])
    m = loft(rs, mid, "metal", jit=0.03)
    for i in range(len(m.f) - 2):
        j = i % 6
        m.col[i] = lit if j in (0, 3) else drk if j in (2, 5) else (fuller or mid)
    return S.edges(m, b, 0.55, 22, "#eef2f8")


def hilt(guard, w, grip, metal=(G, GL, GD), n_wind=4):
    """Guard at x = 0, grip and pommel behind it."""
    g, gl, gd = metal
    out = [loft([[V((x, k * math.cos(TAU * i / 6), k * 0.9 * math.sin(TAU * i / 6))) for i in range(6)] for x, k in ((-13.5, 1.35), (-10, 1.6), (-6.5, 1.55), (-3, 1.65), (0, 1.35))], grip, "leather", cols=[grip, mix(grip, "#000000", 0.25)] * 2, jit=0.05).outward()]
    bar = lambda pts_, r_: S.golden(tube([V((x, y, 0)) for x, y in pts_], r_, 4, g, "gold", up=(0, 0, 1), phase=0.5, jit=0.04), 0.1)
    if guard == "bar":
        out.append(bar([(-0.4, -w * 2.0), (0.2, 0), (-0.4, w * 2.0)], [1.2, 1.5, 1.2]))
    elif guard == "falcon":      # the knights' guard: two wings that rise along the blade
        for s in (1, -1):
            out.append(bar([(0, 0), (0.4, s * w * 1.2), (3.4, s * w * 2.0), (9.0, s * w * 2.25)], [(1.6, 1.6), (1.7, 1.5), (1.4, 1.1), (0.1, 0.1)]))
        out.append(S.golden(gem(2.2, 3.2, 6, R, "gem", 0.4).move(0, 0, -0.6).rot(y=90), 0.08))
    elif guard == "disc":
        out.append(S.golden(loft([[V((x, r_ * math.cos(TAU * i / 8), r_ * 0.8 * math.sin(TAU * i / 8))) for i in range(8)] for x, r_ in ((-0.9, w * 1.3), (0, w * 1.7), (0.8, w * 1.2))], g, "gold", cols=[gd, gl], jit=0.04), 0.1))
    elif guard == "down":        # arms bent towards the blade
        for s in (1, -1):
            out.append(bar([(0, 0), (0.6, s * w * 1.3), (3.6, s * w * 2.1)], [1.4, 1.3, 0.8]))
    elif guard == "ring":
        out.append(bar([(0, -w * 1.9), (0, w * 1.9)], 1.2))
        out.append(S.ring((1.6, 0, 0), (0, 0, 1), w * 0.95, 0.7, 8, g))
    elif guard == "moon":
        out.append(bar([(5.5, -w * 2.0), (1.0, -w * 1.5), (-1.2, 0), (1.0, w * 1.5), (5.5, w * 2.0)], [0.12, 1.2, 1.6, 1.2, 0.12]))
    pom = {"falcon": gem(2.2, 3.2, 6, g, "gold", 0.4), "moon": gem(1.9, 4.0, 5, gl, "gold", 0.5)}.get(guard) or gem(2.3, 2.6, 6, g, "gold", 0.6)
    out.append(S.golden(pom.rot(y=-90).move(-15.0, 0, 0), 0.1, angle=20))
    return merge(out)


STEEL, DARK, MOONST, BRONZE = (ST, STL, STD), ("#4d5058", "#6d717b", "#34363d"), ("#79769a", "#9a97b8", "#565277"), ("#a06f3f", "#c08d4e", "#6d4729")
BRASS, IRONM = (G, GL, GD), ("#6d6a68", "#8c8885", "#4c4947")
# who they were: (blade, half width, steel, guard, colour of the grip, metal of the hilt, groove)
FALLEN = {
    ("Left", 1): ("leaf", 4.6, BRONZE, "disc", "#3b4a44", BRASS, None),            # guild of the bell founders
    ("Left", 2): ("straight", 4.4, STEEL, "bar", "#6b4a2f", IRONM, None),
    ("Left", 3): ("falchion", 4.6, STEEL, "down", "#31241c", IRONM, None),
    ("Left", 4): ("wedge", 5.6, DARK, "bar", "#7a2a2a", BRASS, "#8c2530"),
    ("Left", 5): ("straight", 5.6, ("#6c7a92", "#93a2b8", "#4d586c"), "falcon", "#2d3f66", BRASS, "#4a5a76"),  # Kestrel Guard
    ("Left", 6): ("flame", 5.2, STEEL, "down", "#4a342b", BRASS, None),
    ("Left", 7): ("wedge", 5.0, STEEL, "ring", "#24303a", BRASS, "#4f5866"),
    ("Right", 1): ("straight", 4.4, IRONM, "bar", "#5b4632", IRONM, None),
    ("Right", 2): ("wedge", 5.0, STEEL, "disc", "#4c2a33", BRASS, None),
    ("Right", 3): ("broken", 5.0, STEEL, "bar", "#3a3a40", IRONM, None),
    ("Right", 4): ("leaf", 5.2, MOONST, "moon", "#2e2750", ("#c9c4dc", "#e2deef", "#8f89ab"), "#5c5688"),       # order of the new moons
    ("Right", 5): ("straight", 5.0, STEEL, "ring", "#31493a", BRASS, "#5b6552"),
    ("Right", 6): ("wedge", 6.0, DARK, "falcon", "#6d1f28", BRASS, "#7e2430"),
    ("Right", 7): ("falchion", 4.4, ("#7b8594", "#a3acb9", "#59616e"), "moon", "#4a342b", BRASS, None),
}


def fallen_sword(sd, i):
    kind, w, steel, guard, grip, metal, groove = FALLEN[sd, i + 1]
    return merge([blade(kind, BLADE_L[i], w, 1.25, steel, 0.6, groove), hilt(guard, w, grip, metal)])


def wing(sd, s):
    """One wing, built on +X and mirrored for the right side; its swords are her own on each side."""
    out = []
    back, front = V((0, 1, 0)), V((0, -1, 0))
    rnd = random.Random(5 if s > 0 else 6)
    for k, n in enumerate("ABC"):
        a, b = KNOTS[k], KNOTS[k + 1]
        d = (b - a).normalized()
        u = V((0, -1, 0))
        up = d.cross(u) if d.cross(u).z > 0 else -d.cross(u)
        L_ = SEG[k]
        # arm: an ivory tube with three gold rings
        r0, r1 = (6.0, 5.2, 4.4)[k], (5.2, 4.4, 2.4)[k]
        sec = lambda t, g_=1.0: [a + d * (L_ * t) + (u * math.cos(q) * 0.85 + up * math.sin(q)) * (r0 + (r1 - r0) * t) * g_ for q in (TAU * (i + 0.5) / 6 for i in range(6))]
        ks = [(0.0, 0.8), (0.06, 1.25), (0.13, 1.28), (0.16, 1.0), (0.5, 0.94), (0.53, 1.16), (0.60, 1.16), (0.63, 0.94), (0.94, 0.92), (1.0, 0.7)]
        m = loft([sec(t, g_) for t, g_ in ks], IV, "metal", jit=0.03)
        for j in range(len(ks) - 1):
            for i in range(6):
                f = j * 6 + i
                if j in (1, 5):
                    m.col[f], m.mat[f] = (G if i % 2 else GL), "gold"
                elif j in (0, 2, 4, 6):
                    m.col[f], m.mat[f] = GD, "gold"
                else:
                    m.col[f] = (IVL, IV, IVD)[(i + j) % 3]
        out.append(S.solid(m, 0.2, 0.45, 18).bind(f"LeftWing{n}"))
        # shingles that lie along the arm, in front and behind
        cnt = (3, 4, 4)[k]
        for q in range(cnt):
            t = 0.10 + 0.80 * q / cnt
            for row, (ll, ww, ang, off) in enumerate(((24, 10.5, -44, 4.6), (17, 8.5, -20, 5.6))):
                dd = way(ARM_ANGLE[k][2] + ang)
                for fc, y in ((front, -off), (back, off - 1.2)):
                    if fc is back and row:
                        continue
                    m = quill(ll * (1 - 0.06 * k), ww, 1.6, (IV, IVL) if (q + row) % 2 else (IVD, IV), (G, GL), 0.78)
                    o = a + d * (L_ * t) + up * (1.5 + 2.2 * row) + V((0, y, 0))
                    lay(m, o, (dd + fc * 0.10).normalized(), fc)
                    out.append(m.bind(f"LeftWing{n}"))
    # joints: gold bosses, the wrist carries a talon
    for k, rr in ((0, 7.2), (1, 6.6), (2, 5.6)):
        c = KNOTS[k]
        for sg in (-1, 1):
            m = loft([[c + V((math.cos(q) * r_, sg * y, math.sin(q) * r_)) for q in (TAU * (i + 0.5) / 7 for i in range(7))] for r_, y in ((rr, 3.5), (rr * 0.94, 5.4), (rr * 0.55, 6.6), (rr * 0.45, 6.2), (0.1, 7.2))], G, "gold", cols=[GD, G, GL, R if k == 2 else GL], jit=0.04)
            out.append(S.golden(m, 0.14).bind(("Chest", "LeftWingA", "LeftWingB")[k] if k else "LeftWingA"))
    c = KNOTS[2]
    for dx, l in ((0, 19), (-9, 13), (9, 12)):
        out.append(S.golden(lay(quill(l, 5.0, 2.0, (G, GL), (GL, GL), 0.72, "gold"), c + way(ARM_ANGLE[1][2] + dx * 3.2) * 4, way(ARM_ANGLE[1][2] + dx * 3.2), front), 0.1).bind("LeftWingB"))
    # the long feathers: a quill of ivory that holds the grip, and the sword in it
    for i in range(QUILLS):
        o, d = seat(i), way(FAN[i][2])
        side = V((0, 1, 0)).cross(d)
        m = quill(21, 9.5, 1.8, (IVL, IV) if i % 2 else (IV, IVL), (G, GL), 0.72)
        out.append(lay(m, o - d * 4 + V((0, -2.2, 0)), d, front).bind(f"LeftQuill{i+1}"))
        m = quill(20, 9.5, 1.8, (IVD, IV), (GD, G), 0.72)
        out.append(lay(m, o - d * 4 + V((0, 2.2, 0)), d, back).bind(f"LeftQuill{i+1}"))
        sw = fallen_sword(sd, i)
        sw.map(lambda v: o + d * (HILT + v.x) + side * (v.y if i % 2 else -v.y) + V((0, v.z, 0)))
        out.append(sw.outward().bind(f"LeftBlade{i+1}"))
    return out if s > 0 else [m.mirrored() for m in out]


# ------------------------------------------------------------------ helmet, plume, halo
def head(r):
    out = []
    # skull: ivory behind, darkness where the face would be
    rows = ((174, 11.2, 8.4, 13.6), (179, 10.4, 9.0, 12.0), (187, 10.8, 9.6, 12.0), (195, 10.8, 9.4, 11.8), (201, 9.2, 7.8, 10.0), (205.5, 5.8, 5.0, 6.4), (207.6, 1.6, 1.6, 1.8))
    m = loft([oval(z, rx, f, b, 14) for z, rx, f, b in rows], IV, "metal", jit=0.03)
    m.paint(lambda c, n: VOID if c.y < -4.5 and c.z < 202 else IVL if n.z > 0.45 else IVD if c.z < 181 else (IV, IVL)[int(abs(c.x) * 1.7) % 2])
    out.append(S.edges(m, 0.2, 0.4, 16))
    # face plate with a T of darkness, every rim gold
    c = {"T", "B", "N0", "N", "Cr"}
    p = pts(Cr=(0, -1.5, 208.6), T=(0, -9.4, 205.2), B=(0, -14.8, 198.0), N0=(0, -16.2, 193.8), N=(0, -18.2, 183.4), Nw=(2.0, -15.6, 184.6), Bi=(1.9, -15.0, 193.0),
            Bm=(5.6, -13.4, 195.6), Bo=(10.0, -8.0, 194.6), Eo=(10.4, -7.0, 190.2), El=(6.0, -12.8, 187.8), Ei=(3.7, -14.9, 184.8), Cj=(2.6, -15.2, 175.2), Cb=(4.6, -13.0, 169.6),
            Ck=(10.6, -4.2, 176.0), Cm=(8.4, -11.0, 182.0), S0=(8.2, -8.0, 202.4), S1=(11.4, -1.0, 198.4), S2=(11.7, -0.4, 188.0))
    f = [("T Cr S0", IVL), ("Cr S1 S0", IVL), ("T S0 Bm B", IVL), ("S0 Bo Bm", IV), ("S0 S1 Bo", IV), ("B Bm Bi N0", IVL), ("S1 S2 Eo Bo", IVD), ("N0 Bi Nw N", IVL),
         ("Eo S2 Ck Cm", IVD), ("Eo Cm El", IV), ("El Cm Ei", IVL), ("Ei Cm Cb Cj", IVL), ("Cm Ck Cb", IV)]
    g = lambda w: (w, G, 0.22, 0.3, "gold")
    rims = {"Bi Bm": g(1.3), "Bm Bo": g(1.3), "Bo Eo": g(1.0), "Eo El": g(1.0), "El Ei": g(1.0), "Ei Cj": g(1.0), "Cj Cb": g(1.1), "Cb Ck": g(1.2), "Bi Nw": g(0.7), "Nw N": g(0.8), "Ck S2": g(0.9), "S2 S1": g(0.9)}
    face = rimmed(mirrored_points(p, c), mirrored_faces(f, c), mirrored_rims(rims, c), P(0, 6, 190))
    out.append(S.finish(face, 0.9, 0.14, 0.5, 12, wall=IVX, inner=VOID))
    # eyes: two blades of light
    for s in (1, -1):
        q = pts(a=(2.6, -12.6, 192.4), b=(8.8, -8.6, 193.8), c=(9.2, -8.0, 191.6), d=(4.0, -12.2, 189.0), m=(5.6, -11.6, 191.5))
        e = facets({k: V((v.x * s, v.y - 0.5, v.z)) for k, v in q.items()}, [("a b m", HOT), ("b c m", HOT), ("c d m", DAWN), ("d a m", HOT)], "glow", 0).facing(P(0, 8, 190))
        out.append(e.bind("Eyes"))
    # crest of gold from the nose over the crown to the neck, it holds the plume
    line = [P(0, -16.6, 193.2), P(0, -15.8, 198.6), P(0, -10.6, 206.8), P(0, -1.5, 211.4), P(0, 6.5, 209.6), P(0, 12.2, 202.4), P(0, 14.0, 194.0)]
    wd = (0.7, 1.5, 1.7, 1.8, 1.8, 1.6, 0.8)
    rs = []
    for i, (q, w_) in enumerate(zip(line, wd)):
        n = (q - P(0, 0, 190)).normalized()
        rs.append([q + V((-w_, 0, 0)) - n * 1.6, q + V((-w_ * 0.55, 0, 0)) + n * 0.4, q + n * 1.3, q + V((w_ * 0.55, 0, 0)) + n * 0.4, q + V((w_, 0, 0)) - n * 1.6])
    m = loft(rs, G, "gold", jit=0.03)
    for i in range(len(m.f) - 2):
        m.col[i] = (G, GL, GL, G, GD)[i % 5]
    out.append(S.golden(m, 0.12))
    # a stone over the brow, in a small upright sword of gold
    out.append(gem(1.7, 3.4, 6, R, "gem", 0.4).scale(1, 0.7, 1).move(0, -15.4, 200.6))
    out.append(S.golden(quill(17, 3.4, 1.8, (G, GL), (GL, GL), 0.7, "gold").rot(x=-20).move(0, -14.6, 203.6), 0.1))
    # wings at the temples
    for s in (1, -1):
        for k, (l, w_, dy, dz, z0, y0) in enumerate(((23, 5.4, 0.62, 0.78, 194.5, -3.0), (19, 5.2, 0.80, 0.58, 191.8, -1.6), (14, 4.8, 0.94, 0.30, 189.4, -0.4))):
            f_ = quill(l, w_, 1.3, (IVL, IV), (G, GL), 0.74)
            out.append(lay(f_, P(s * (12.2 - 0.3 * k), y0, z0), V((s * 0.20, dy, dz)).normalized(), V((s, -0.1, -0.15))))
        m = loft([[P(s * x, -2.6 + rr * math.cos(TAU * i / 7), 191.6 + rr * math.sin(TAU * i / 7)) for i in range(7)] for x, rr in ((11.0, 4.2), (12.8, 4.0), (13.8, 2.6), (13.4, 2.0), (14.2, 0.1))], G, "gold", cols=[GD, GL, G, R], jit=0.03)
        out.append(S.golden(m, 0.12))
    for m in out:
        if not any(m.w):
            m.bind("Head")
    # neck: mail and a high collar of crimson cloth
    nk = loft([oval(157, 11.5, 8.6, 10.5, 10), oval(164, 9.6, 8.4, 10.0, 10), oval(171, 8.8, 9.0, 10.2, 10), oval(180, 9.0, 8.6, 10.0, 10)], RD, "cloth", cap=(False, True), jit=0.08)
    out.append(nk.bind(blend(lambda q: {"Chest": 1.0}, lambda q: {"Neck": 0.5, "Head": 0.5}, lambda q: (q.z - 162) / 13)))
    # plume: a long tail of horsehair in five strands
    w = r.along([f"Plume{i}" for i in (1, 2, 3, 4)], 4)
    base = [P(0, 5, 211.5), P(0, 14.5, 207.5), P(0, 22, 198), P(0, 26.5, 182), P(0, 28.5, 164), P(0, 29.5, 146), P(0, 31, 127)]
    for k, (dx, dy, l, cols) in enumerate(((0, 1.8, 1.0, (R, RL)), (2.6, 0, 0.93, (RD, R)), (-2.6, 0, 0.95, (R, RD)), (1.5, -2.4, 0.84, (RX, RD)), (-1.4, -2.2, 0.88, (RD, RX)))):
        path = []
        for i, q in enumerate(base):
            t = i / (len(base) - 1)
            q = base[0].lerp(q, 1) if t < 0.5 else q + (base[-2] - base[-1]) * (1 - l) * (t - 0.5) * 5
            path.append(q + V((dx * (0.5 + 0.9 * math.sin(t * 2.6)), dy * (0.5 + 0.7 * t), 0)))
        rr = (1.6, 2.6, 3.1, 3.3, 3.1, 2.5, 0.12)
        m = tube(path, [(a * 1.05, a * 0.8) for a in rr], 5, cols[0], "hair", phase=k * 0.17, jit=0.06)
        rnd = random.Random(k)
        m.paint(lambda c, n: rnd.choice(cols))
        out.append(m.outward().bevel(0.16, 1, angle=20, edge_light=0.22, edge_to="#f0a09a", convex=True, recalc=False).bind(lambda q: w(q) if q.z < 203 else {"Head": 0.6, "Plume1": 0.4}))
    out.append(S.ring((0, 24.6, 187.5), (0, 0.35, 1), 4.6, 1.2, 9, flat=1.5).bind("Plume2"))
    # two long braids that come out under the helmet and fall over the breastplate
    for sd, s in SIDES:
        wb = r.along([f"{sd}Braid{i}" for i in (1, 2, 3, 4)], 4)
        line = [P(x * s, y, z) for x, y, z in ((7.6, 1.5, 178), *BRAID)]
        lens = [0]
        for a, b in zip(line, line[1:]):
            lens.append(lens[-1] + (b - a).length)

        def on(d):
            for k in range(len(line) - 1):
                if d <= lens[k + 1] or k == len(line) - 2:
                    return line[k].lerp(line[k + 1], (d - lens[k]) / (lens[k + 1] - lens[k]))
        N_ = 19
        for half in (0, 1):
            path = [on(lens[-1] * (i + 0.5 * half) / N_) for i in range(N_ - half)]
            path = [q + V((0.95 * s * (1 if (i + half) % 2 else -1), 0, 0)) for i, q in enumerate(path)]
            rr = [(0.35 if i == 0 else 1.0) * (2.15 - 0.9 * i / N_) * (1.12 if i % 2 else 0.80) for i in range(len(path))]
            m = tube(path, rr, 4, HAIR, "hair", up=(0, -1, 0), phase=0.5, jit=0.08)
            m.paint(lambda c, n: HAIRL if n.y < -0.5 and n.x * s > -0.2 else HAIR if n.y < 0.2 else HAIRD)
            out.append(m.outward().bind(wb))
        for d, rr in ((0.46, 2.7), (0.93, 2.0)):
            q, q2 = on(lens[-1] * d), on(lens[-1] * (d + 0.03))
            out.append(S.ring(q, q2 - q, rr, 0.8, 7, GL, flat=2.0).bind(wb))
        q = on(lens[-1] * 0.97)
        out.append(S.golden(quill(9, 3.4, 1.4, (G, GL), (GL, GL), 0.7, "gold").rot(y=180).move(*q), 0.08).bind(wb))
    return out


HALO_R = 24.0
RAYS = [(-104, 13), (-80, 19), (-54, 15), (-28, 25), (0, 38), (28, 25), (54, 15), (80, 19), (104, 13)]


def halo(r):
    """Her sign: a rising sun whose rays are swords."""
    out = []
    n = 20
    a0, a1 = rad(-122), rad(122)
    di = lambda a, rr, y=0.0: HALO + V((math.sin(a) * rr, y, math.cos(a) * rr))
    for r0, r1, th, mat, cols in ((HALO_R, HALO_R + 3.0, 1.1, "gold", (G, GL)), (HALO_R - 1.9, HALO_R - 0.6, 0.55, "glow", (DAWN, HOT))):
        rs = []
        for i in range(n + 1):
            a = a0 + (a1 - a0) * i / n
            k = 0.25 + 0.75 * min(1, math.sin(math.pi * i / n) * 2.4)
            m_ = (r0 + r1) / 2
            rs.append([di(a, m_ + (r1 - m_) * k), di(a, m_, -th * k), di(a, m_ - (m_ - r0) * k), di(a, m_, th * k)])
        m = loft(rs, cols[0], mat, jit=0.02)
        for i in range(len(m.f) - 2):
            m.col[i] = cols[i % 4 in (0, 3)]
        out.append(m.outward() if mat == "glow" else S.golden(m, 0.12))
    for a, l in RAYS:
        a = rad(a)
        d = V((math.sin(a), 0, math.cos(a)))
        o = di(a, HALO_R + 2.0)
        big = l > 30
        w_ = 3.2 if big else 2.3
        b = quill(l, w_ * 1.5, 1.5, (ST, STL), (HOT, DAWN), 0.62 if big else 0.7)
        for i, mt in enumerate(b.mat):
            if mt == "gold":
                b.mat[i] = "glow"
        out.append(lay(b, o, d, (0, -1, 0)))
        side = V((d.z, 0, -d.x))
        out.append(S.golden(tube([o + side * w_ * 1.7 + d * 1.6, o + d * 0.4, o - side * w_ * 1.7 + d * 1.6], [(0.7, 0.7), (1.2, 1.2), (0.7, 0.7)], 5, G, "gold", jit=0.03), 0.08))
    for a in (-122, 122, -92, -67, -41, -14, 14, 41, 67, 92):
        a = rad(a)
        rr = 2.0 if abs(a) > 2 else 1.25
        out.append(S.golden(gem(rr, rr * 1.2, 6, GL, "gold", 0.6).rot(x=90).move(*di(a, HALO_R + 1.4)), 0.08, angle=20))
    return [m.bind("Halo") for m in out]


# ------------------------------------------------------------------ torso
def torso(r):
    out = []
    g = lambda w_, s_=0.3, t_=0.35: (w_, G, s_, t_, "gold")
    c = {"Tc", "Ct", "Cb", "Bc"}
    p = pts(Tc=(0, -11.8, 161), Ct=(0, -16.6, 154.5), Cb=(0, -16.2, 136), Bc=(0, -13.6, 121),
            Ns=(8.4, -10.6, 164.5), Sf=(17.0, -8.6, 162), Ap=(19.6, -8.6, 150), Pk=(10.4, -18.0, 147.0), Cs=(4.6, -17.4, 148.5), Sl=(16.4, -9.0, 137.5), Lo=(6.8, -13.2, 124.5), Sb=(12.8, -7.0, 128))
    f = [("Tc Ns Pk Ct", IVL), ("Ns Sf Ap Pk", IV), ("Ct Pk Cs", IVL), ("Pk Ap Sl", IV), ("Cs Pk Lo Cb", IV), ("Pk Sl Sb Lo", IVD), ("Cb Lo Bc", IV)]
    rims = {"Tc Ns": g(1.5), "Ns Sf": g(1.3), "Bc Lo": g(1.5), "Lo Sb": g(1.5), "Sf Ap": g(1.1), "Ap Sl": g(1.1), "Sl Sb": g(1.0), "Pk Lo": g(0.9)}
    front = rimmed(mirrored_points(p, c), mirrored_faces(f, c), mirrored_rims(rims, c), P(0, 0, 145))
    w = r.along(["Spine", "Chest"], 6)
    body_w = lambda q: w(q) if q.z < 137 else {"Chest": 1.0}
    out.append(S.finish(front, 1.1, 0.2, 0.5, 14, tight=True).bind(body_w))
    c = {"Tb", "Mb", "Bb"}
    p = pts(Tb=(0, 11.6, 163), Mb=(0, 13.6, 148), Bb=(0, 10.2, 122), Nb=(8.4, 11.2, 165), Sf=(17.0, 9.4, 162), Ap=(19.6, 9.0, 150), Sh=(10.5, 15.0, 152), Sl=(16.4, 8.6, 137.5), Lo=(6.8, 10.6, 124), Sb=(12.8, 7.0, 128))
    f = [("Tb Nb Sh Mb", IV), ("Nb Sf Ap Sh", IVL), ("Sh Ap Sl", IV), ("Mb Sh Lo Bb", IVD), ("Sh Sl Sb Lo", IV)]
    rims = {"Tb Nb": g(1.3), "Nb Sf": g(1.2), "Bb Lo": g(1.4), "Lo Sb": g(1.4), "Sf Ap": g(1.0), "Ap Sl": g(1.0)}
    out.append(S.finish(rimmed(mirrored_points(p, c), mirrored_faces(f, c), mirrored_rims(rims, c), P(0, 0, 145)), 1.1, 0.2, 0.5, 14, tight=True).bind(body_w))
    # undersuit
    body = loft([oval(102, 14.8, 11.0, 11.4), oval(109, 13.8, 10.4, 10.6), oval(118, 12.2, 9.6, 9.0), oval(128, 13.4, 9.6, 9.4), oval(142, 17.4, 11.4, 11.6), oval(154, 18.0, 10.0, 10.6), oval(162, 12.4, 8.6, 10.0)], SUIT, "leather", jit=0.1)
    out.append(body.bevel(0.22, 1, angle=26, edge_light=0.1, edge_to="#9a8a86", convex=True, recalc=False).bind(r.along(["Hips", "Spine", "Chest"], [5, 6])))
    # waist: three crimson lames edged with gold
    n = 12
    for i, (z, rx, fr) in enumerate(((120.5, 13.2, 12.2), (115.0, 13.0, 11.7), (109.5, 13.9, 11.9))):
        m = loft([oval(z + 0.2, rx - 0.8, fr - 0.6, 10.0, n, 4.6), oval(z - 0.4, rx + 0.4, fr + 0.7, 11.0, n, 5.0), oval(z + 1.1, rx + 0.5, fr + 0.8, 11.0, n, 4.7), oval(z + 5.0, rx - 0.5, fr - 0.4, 10.6, n, 2.6)], R, "leather", cap=(False, False), jit=0.03)
        for k in range(n):
            m.col[k], m.mat[k] = GD, "gold"
            m.col[n + k], m.mat[n + k] = (G, GL)[k % 2], "gold"
            m.col[2 * n + k] = (R, RL, RD)[(k * 5 + i) % 3]
        out.append(S.edges(m, 0.18, 0.4, 14, WARM).bind(lambda q, i=i: [{"Spine": 0.55, "Chest": 0.45}, {"Spine": 1.0}, {"Spine": 0.5, "Hips": 0.5}][i]))
    # gorget
    m = loft([oval(159, 13.4, 11.4, 11.6, n, 0), oval(164.5, 13.4, 12.6, 12.6, n, 1.4), oval(170.5, 14.8, 14.6, 13.6, n, 3.2), oval(171.8, 14.9, 14.8, 13.6, n, 3.2), oval(171, 13.6, 13.4, 12.4, n, 3.0), oval(162, 12.0, 10.6, 10.8, n, 0)], IV, "metal", cap=(False, False), jit=0.02)
    for k in range(n):
        m.col[k], m.col[n + k] = (IV, IVL)[k % 2], (IVL, IV)[k % 2]
        for b in (2, 3):
            m.col[b * n + k], m.mat[b * n + k] = (G, GL)[b - 2], "gold"
        m.col[4 * n + k] = IVX
    out.append(S.edges(m, 0.18, 0.5, 14).bind(blend(lambda q: {"Chest": 1.0}, lambda q: {"Chest": 0.75, "Neck": 0.25}, lambda q: (q.z - 161) / 8)))
    # the sword of light in her chest: a dark sheath, a golden setting, the blade floats in it
    tree = front.bvh()
    O, D = P(0, -60, 0), V((0, 1, 0))
    sheath = [(-3.0, 153.5), (-2.4, 157.5), (0, 159.4), (2.4, 157.5), (3.0, 153.5), (2.7, 134), (0, 126.0), (-2.7, 134)]
    out.append(decal(tree, sheath, O, D, lift=0.35, col=VOID, mat="metal", thick=0.1).bind(body_w))
    for a, b in zip(sheath, sheath[1:] + sheath[:1]):
        q = [snap(tree, O + V((x, 0, z)), D, 0.4) for x, z in (a, b)]
        out.append(tube(q, [(0.8, 0.8)] * 2, 5, G if a[0] < 0 else GL, "gold", up=(0, -1, 0), jit=0.03).outward().bind(body_w))
    y = -19.0
    rs = [[P(w_, y + 0.5, z), P(0, y - 0.9 * (w_ > 0.1), z), P(-w_, y + 0.5, z), P(0, y + 1.2, z)] for z, w_ in ((149.4, 1.9), (136, 1.6), (129.5, 0.04))]
    light = loft(rs, HOT, "glow", jit=0)
    light.join(loft([[P(x, y + 0.6, 149.4 + h), P(x, y - 0.8, 150.4 + h), P(x, y + 0.6, 151.4 + h), P(x, y + 1.2, 150.4 + h)] for x, h in ((-4.6, 1.2), (0, 0), (4.6, 1.2))], DAWN, "glow", jit=0))
    light.join(loft([[P(0.7 * a, y + 0.6 + 0.7 * b, z) for a, b in ((1, 0), (0, -1), (-1, 0), (0, 1))] for z in (151.2, 155.0)], HOT, "glow", jit=0), ico(1.5, 1, DAWN, "glow").move(0, y + 0.4, 156.2))
    light.outward().paint(lambda c, n_: HOT if n_.x < 0.1 else DAWN)
    out.append(light.bind("Core"))
    # rays engraved around it, filled with gold
    for s in (1, -1):
        for x0, z0, x1, z1 in ((4.6, 150.2, 13.5, 156.6), (4.4, 145.8, 14.6, 146.6), (4.2, 141.0, 12.0, 136.4), (3.8, 136.6, 8.2, 130.2)):
            out.append(stroke(tree, [(s * x0, z0), (s * x1, z1)], 0.95, O, D, lift=0.34, col=GL, mat="gold", step=2.4, thick=0.3).bind(body_w))
    # roots of the wings: gold seats on the back
    for s in (1, -1):
        m = loft([[P(s * 8.5 + rr * math.cos(TAU * i / 8), y_, 151 + rr * 1.15 * math.sin(TAU * i / 8)) for i in range(8)] for rr, y_ in ((8.6, 10.5), (8.0, 14.8), (6.2, 16.4), (5.2, 15.8))], G, "gold", cols=[GD, G, GL], cap=(True, True), jit=0.03)
        out.append(S.golden(m, 0.16).bind("Chest"))
    # tags of the fallen on a chain across the breast
    return out


def belt(r):
    out = []
    n = 12
    m = loft([oval(102.6, 15.6, 12.0, 12.4, n, 1.8), oval(103.2, 16.7, 13.0, 13.4, n, 1.8), oval(108.8, 16.0, 12.6, 12.8, n, 1.8), oval(109.4, 15.0, 11.6, 12.0, n, 1.8)], STRAP, "leather", cap=(False, False), cols=[STRAPD, STRAP, STRAPD], jit=0.05)
    out.append(S.edges(m, 0.2, 0.25, 16, WARM).bind("Hips"))
    for z in (103.2, 108.8):
        t = loft([oval(z - 0.8, 16.8, 13.1, 13.5, n, 1.8), oval(z - 0.5, 17.4, 13.7, 14.1, n, 1.8), oval(z + 0.5, 17.3, 13.6, 14.0, n, 1.8), oval(z + 0.8, 16.5, 12.8, 13.2, n, 1.8)], G, "gold", cap=(False, False), jit=0.03)
        out.append(S.golden(t, 0.12).bind("Hips"))
    # buckle: a shield with crossed swords
    sh = plate([(-5.0, 4.8), (0, 6.4), (5.0, 4.8), (4.4, -2.2), (0, -7.4), (-4.4, -2.2)], 1.6, G, "gold")
    out.append(S.golden(sh, 0.2).move(0, -15.8, 105.4).bind("Hips"))
    out.append(plate([(-3.8, 3.8), (0, 5.0), (3.8, 3.8), (3.3, -1.8), (0, -5.8), (-3.3, -1.8)], 1.0, R, "gem").move(0, -16.8, 105.4).bind("Hips"))
    for a in (38, -38):
        b = quill(9.6, 1.7, 0.8, (STL, "#c6cdd8"), (STL, "#c6cdd8"), 0.8).move(0, 0, -4.4)
        b.join(plate([(-1.6, -2.6), (1.6, -2.6), (1.6, -1.9), (-1.6, -1.9)], 0.9, GL, "gold"))
        for i, mt in enumerate(b.mat):
            b.mat[i] = "gold" if b.col[i] == GL else "metal"
        out.append(b.rot(y=a).move(0, -17.6 - (a > 0) * 0.5, 105.6).bind("Hips"))
    # name tags of the fallen, one plate per sword she carries
    for i in range(14):
        s = 1 if i < 7 else -1
        a = rad(27 + 21.5 * (i % 7))
        q = P(s * 17.6 * math.sin(a), (-13.8 if a < math.pi / 2 else -14.2) * math.cos(a), 105.6 - 1.8 * max(math.cos(a), 0) ** 1.5)
        t = plate([(-1.9, 1.6), (1.9, 1.6), (1.9, -3.4), (0, -4.8), (-1.9, -3.4)], 0.6, (STL, "#b9a27a", "#8a7a64")[i % 3], "metal")
        t = S.edges(t, 0.12, 0.5, 20, "#ffffff").rot(z=math.degrees(math.atan2(math.sin(a) * s / 17.6, math.cos(a) / 14))).move(q + V((math.sin(a) * s, -math.cos(a), 0)) * 0.6)
        out.append(t.bind("Hips"))
    return out


# ------------------------------------------------------------------ cloth
def tabard(r):
    """Ivory panel with gold borders and one long sword embroidered in gold."""
    out = []
    w = r.along([f"Tabard{i}" for i in (1, 2, 3, 4)], 5)
    line = TAB

    def mid(z):
        for a, b in zip(line, line[1:]):
            if z >= b.z:
                return a.lerp(b, (a.z - z) / (a.z - b.z)).y
        return line[-1].y
    half = lambda v: 7.0 + 3.0 * v
    pt = lambda x, v: P(x * half(v), mid(107 - 87 * v) - 0.9 + 1.8 * abs(x) ** 1.5, 107 - 87 * v)
    xs = (-1, -0.74, 0, 0.74, 1)
    vs = [0, 0.16, 0.34, 0.52, 0.70]
    rows = [[pt(x, v) for x in xs] for v in vs]
    rows += [[pt(-1, 0.80), pt(-0.74, 0.83), pt(0, 0.90), pt(0.74, 0.83), pt(1, 0.80)], [pt(-1, 0.86), pt(-0.74, 0.90), pt(0, 1.0), pt(0.74, 0.90), pt(1, 0.86)]]

    def paint(i, j):
        if j in (0, 3) or i == len(rows) - 2:
            return ((G, GL)[(i + j) % 2], "gold")
        return RL if j == 1 else R
    m = S.cloth(rows, paint, RX, P(0, 20, 60), 0.6, 0.22, WARM)
    tree = grid(rows, R, "cloth").facing(P(0, 20, 60)).bvh()
    out.append(m.bind(w))
    O, D = P(0, -80, 0), V((0, 1, 0))
    dec = lambda q, c_: out.append(decal(tree, q, O, D, lift=0.55, col=c_, mat="gold", thick=0.12).bind(w))
    for z0, z1, a, b in ((88, 70, 1.7, 1.55), (70, 52, 1.55, 1.35)):
        dec([(-a, z0), (0, z0), (0, z1), (-b, z1)], GL)
        dec([(0, z0), (a, z0), (b, z1), (0, z1)], G)
    dec([(-1.35, 52), (0, 52), (0, 42)], GL)
    dec([(0, 52), (1.35, 52), (0, 42)], G)
    dec([(-5.4, 90.6), (0, 89.4), (5.4, 90.6), (5.0, 88.0), (0, 86.8), (-5.0, 88.0)], GL)
    dec([(-0.9, 97), (0.9, 97), (0.9, 89.6), (-0.9, 89.6)], G)
    dec([(0, 100.4), (1.8, 98.4), (0, 96.4), (-1.8, 98.4)], GL)
    return out


def skirts(r):
    """Long crimson cloth behind each leg, torn hems, darker inside."""
    w = r.along([f"LeftSkirt{i}" for i in (1, 2, 3, 4)], 5)
    n = 8
    us = [i / (n - 1) for i in range(n)]
    tear = [0.94, 1.03, 0.90, 1.06, 0.93, 1.04, 0.88, 0.97]

    def at(u, v):
        x = (0.4 + 17.0 * u) * (1 - v) + (0.8 + 27.0 * u) * v
        y = (11.6 + 11.5 * v) * (0.24 + 0.76 * max(math.cos(u * 1.35), 0) ** 0.6)
        return P(x, y + (0.9 if round(u * 7) % 2 else -0.7) * (0.3 + v), 107.5 - 97 * v)
    vs = (0, 0.15, 0.32, 0.5, 0.68, 0.84, 1.0)
    paint = lambda i, j: (G if (i + j) % 2 else GL, "gold") if j == n - 2 and i < 6 else (R, RL)[j % 2] if i < 3 else (RD, R)[j % 2] if i < 5 else (RX, RD)[j % 2]
    m, _ = S.panel(at, us, vs, paint, RX, P(8, -6, 60), tear, 0.6, 0.16, "#f0a09a")
    return [m.bind(w)]


def mantle(r):
    """Half a cloak over her right shoulder: once the banner of an army."""
    out = []
    ch = [f"Mantle{i}" for i in (1, 2, 3)]
    w0 = r.along(ch, 6)

    def w(q):
        top = min(max((q.z - 154) / 9, 0), 1)
        d = {b: x * (1 - top) for b, x in w0(q).items()}
        d["Chest"] = d.get("Chest", 0) + top
        return d
    n = 8
    us = [i / (n - 1) for i in range(n)]

    def at(u, v):
        # from the breast over the shoulder to the back
        a = rad(-58 + 176 * u)
        rx, ry = 15.5 + 7.5 * v ** 0.7, 12.5 + 6.5 * v ** 0.7
        fold = (1.0 if round(u * 7) % 2 else -0.8) * (0.2 + 1.5 * v)
        x = -(20.5 + 3.5 * v + (rx + fold) * math.cos(a) * 0.95)
        y = 2.0 + (ry + fold) * math.sin(a) + 3.0 * v
        z = 169.0 - 8 * abs(math.sin(a)) ** 1.5 * (1 - v) - (74 - 16 * (1 - u)) * v
        return P(x, y, z)
    vs = (0, 0.14, 0.30, 0.48, 0.66, 0.83, 1.0)
    tear = [0.84, 0.98, 0.86, 1.04, 0.90, 1.06, 0.92, 1.02]
    paint = lambda i, j: (G if j % 2 else GL, "gold") if i == 4 else (R, RL)[j % 2] if i < 3 else (RD, R)[j % 2]
    m, tree = S.panel(at, us, vs, paint, RX, P(-20, 2, 130), tear, 0.7, 0.18, "#f0a09a")
    out.append(m.bind(w))
    # brooch that pins it to the breastplate
    b = loft([[P(-13.2 + rr * math.cos(TAU * i / 8), y, 160.5 + rr * math.sin(TAU * i / 8)) for i in range(8)] for rr, y in ((3.6, -10.4), (4.2, -13.4), (3.2, -14.8), (2.4, -14.2), (0.1, -15.6))], G, "gold", cols=[GD, GL, G, R], jit=0.03)
    out.append(S.golden(b, 0.12).bind("Chest"))
    return out


# ------------------------------------------------------------------ plates on hips, shoulders, arms, legs
def tassets(r):
    out = []

    def hip(th, z, lift=0.0):
        t = min(max((104 - z) / 28, 0), 1.4)
        rx, ry = 16.4 + 6.6 * t ** 0.8 + lift, 13.2 + 3.6 * t ** 0.7 + lift
        return P(rx * math.sin(rad(th)), -ry * math.cos(rad(th)), z)
    for i, (t0, t1, z1, tip, lift) in enumerate(((22, 70, 79, 9.5, 0.6), (60, 124, 77, 12.0, 1.8))):
        for j, (za, zb, tip_, up, w_) in enumerate(((98, z1, tip, 0, 1.6), (104.5, 92.5, 6.0, 1.4, 1.4))):
            n = 4
            p, f, rims = {}, [], {}
            for a, z in enumerate((za, (za + zb) / 2, zb)):
                for b in range(n + 1):
                    v = 2 * b / n - 1
                    grow = (0.78, 0.92, 0.94)[a] if j == 0 else (0.92, 0.97, 1.02)[a]
                    p[f"{a}_{b}"] = hip((t0 + t1) / 2 + (t1 - t0) / 2 * v * grow, z - tip_ * (a / 2) * (1 - abs(v)) ** 0.95, lift + up + 1.5 * (1 - abs(v)) * a / 2)
            for a in range(2):
                for b in range(n):
                    f.append((f"{a}_{b} {a}_{b+1} {a+1}_{b+1} {a+1}_{b}", (IVL if b in (1, 2) else IV) if a == 0 else (IV if b in (0, 1) else IVD)))
                for b in (0, n):
                    rims[f"{a}_{b} {a+1}_{b}"] = (w_ * 0.75, G, 0.3, 0.35, "gold")
            for b in range(n):
                rims[f"2_{b} 2_{b+1}"] = (w_, G, 0.3, 0.35, "gold")
            out.append(S.finish(rimmed(p, f, rims, P(4, 0, 88)), 1.0, 0.18, 0.5, 13).bind(f"LeftTasset{i+1}"))
        th = (t0 + t1) / 2
        q, q2 = hip(th, z1 + 11, lift + 1.4), hip(th, z1 - 8, lift + 2.2)
        nrm = V((math.sin(rad(th)), -math.cos(rad(th)), 0.2))
        b = quill(17, 3.0, 1.2, (G, GL), (GL, GL), 0.75, "gold")
        out.append(S.golden(lay(b, q + nrm * 0.3, (q2 - q).normalized(), nrm), 0.08).bind(f"LeftTasset{i+1}"))
    return out


def pauldrons():
    """Left: three broad lames and a standing crest of feathers. Right: two lames under the cloak."""
    left, right = [], []
    o = P(19, 1, 160.5)
    ax = lambda d: V((math.cos(rad(d)), 0, -math.sin(rad(d))))
    left.append(S.lame(o, ax(2), (0, 0, 1), [(-3, 12.6), (8, 15.0), (18, 14.0)], (-104, 104), 8, (IVL, IV), 2.0, 1.4, 6.0, 1.0, 1.2, ridge=3.0, power=1.0).bind("LeftPauldron"))
    left.append(S.lame(o, ax(20), (0.35, 0, 0.94), [(5, 13.2), (14, 14.6), (22.5, 13.4)], (-104, 104), 8, (IV, IVL), 1.8, 1.2, 5.0, 1.4, 1.1, ridge=2.2, power=1.0).bind("LeftPauldronLow"))
    left.append(S.lame(o + V((1, 0, -1)), ax(42), (0.7, 0, 0.72), [(12, 11.0), (20, 11.8), (26.5, 10.8)], (-98, 98), 8, (IV, IVD), 1.5, 0, 3.6, 1.8).bind(lambda q: {"LeftPauldronLow": 0.45, "LeftArm": 0.55}))
    # crest: four feathers rise from the collar side
    for k, (x, y, l, dx, dy) in enumerate(((22.0, -7.0, 16, 0.34, -0.20), (23.0, -1.5, 21, 0.42, 0.02), (23.0, 4.5, 19, 0.44, 0.22), (22.0, 10.0, 15, 0.40, 0.42))):
        f = quill(l, 7.2, 1.6, (IVL, IV), (G, GL), 0.74)
        left.append(lay(f, P(x, y, 172.5 - 0.10 * (y - 1.5) ** 2), V((dx, dy, 1)).normalized(), V((-1, -0.35, 0.4))).bind("LeftPauldron"))
    m = loft([[P(22.0 + dx, y, 173.6 - 0.10 * (y - 1.5) ** 2 + dz) for dx, dz in ((-1.9, -1.6), (1.9, -1.6), (1.6, 1.8), (-1.6, 1.8))] for y in (-10.5, -6, -1.5, 3, 7.5, 12.5)], G, "gold", cols=[GL, G, GL, G, GL], jit=0.03)
    left.append(S.golden(m, 0.16).bind("LeftPauldron"))
    left.append(gem(2.6, 4.4, 6, R, "gem", 0.4).rot(y=80).move(33.5, 1, 177.2).bind("LeftPauldron"))
    right.append(S.lame(o, ax(8), (0, 0, 1), [(-3, 11.6), (7, 13.4), (15, 12.4)], (-104, 104), 8, (IVL, IV), 1.8, 1.2, 5.0, 1.0, 1.1, ridge=2.0, power=1.0).bind("LeftPauldron"))
    right.append(S.lame(o, ax(26), (0.35, 0, 0.94), [(5, 12.0), (14, 13.2), (22, 12.0)], (-104, 104), 8, (IV, IVL), 1.7, 1.1, 4.6, 1.4, 1.1, ridge=1.6, power=1.0).bind("LeftPauldronLow"))
    right.append(S.lame(o + V((1, 0, -1)), ax(44), (0.7, 0, 0.72), [(12, 10.4), (20, 11.2), (26.5, 10.2)], (-98, 98), 8, (IV, IVD), 1.4, 0, 3.4, 1.8).bind(lambda q: {"LeftPauldronLow": 0.45, "LeftArm": 0.55}))
    return left + [m.mirrored() for m in right]


def arm(r):
    w = r.along(["LeftShoulder", "LeftArm", "LeftForeArm"], [6, 4])
    R_ = ARM.ring
    sl = loft([R_(-8, 5.4, 6), R_(-2, 8.4, 9.2), R_(5, 8.6, 9.4), R_(14, 7.4, 8.2), R_(24, 6.2, 7.2), R_(29, 5.8, 6.8), R_(33.5, 6.4, 6.8), R_(40, 6.2, 6.8), R_(50, 5.4, 6.0)], SUIT, "leather", jit=0.1, cols=[SUIT, SUIT, SUITL, SUIT, VOID, SUIT, SUIT, SUIT])
    out = [sl.bevel(0.22, 1, angle=26, edge_light=0.1, edge_to="#9a8a86", convex=True, recalc=False).bind(w)]
    # crimson cloth tied around the upper arm, with a gold band
    m = loft([R_(15.5, 7.6, 8.4), R_(16, 8.4, 9.2), R_(21, 7.9, 8.7), R_(21.5, 7.0, 7.8)], R, "cloth", cap=(False, False), cols=[RD, R, RD], jit=0.12)
    out.append(S.edges(m, 0.16, 0.2, 20, "#f0a09a").bind("LeftArm"))
    m = loft([R_(17.6, 8.0, 8.8), R_(17.8, 8.8, 9.6), R_(19.4, 8.7, 9.5), R_(19.6, 7.8, 8.6)], G, "gold", cap=(False, False), cols=[GD, GL, GD], jit=0.04)
    out.append(S.golden(m, 0.12).bind("LeftArm"))
    # vambrace
    tb = loft([R_(35.6, 7.4, 7.6, 10, 0.2, -3.6), R_(34.4, 9.2, 9.2, 10, 0.4, -4.0), R_(36.8, 9.4, 9.4, 10, 0.4, -3.6), R_(37.8, 8.4, 8.4, 10, 0.2, -3.2), R_(47, 6.8, 7.2, 10), R_(56, 5.8, 6.6, 10)], IV, "metal", cols=[IVX, G, GD, IV, IVD], jit=0.04)
    for i in range(10, 30):
        tb.mat[i] = "gold"
    out.append(S.solid(tb, 0.18, 0.45, 20).bind("LeftForeArm"))
    sp = dict(P=AP(33.5, 0, 10.6), Q=AP(38, -8.8, 6.6), M=AP(48, -7.8, 3.0), Z=AP(56.5, -7.0, 2.2), K0=AP(41, -4.2, 10.0), K1=AP(49, -3.2, 8.4), K2=AP(57, -2.4, 6.8), C0=AP(40, 0, 11.4), C1=AP(49, 0, 9.6), C2=AP(59, 0, 7.0))
    ctr = ("P", "C0", "C1", "C2")
    q_ = lambda k: k if k in ctr else k + "'"
    sp.update({f"{k}'": V((v.x, -v.y, v.z)) for k, v in list(sp.items()) if k not in ctr})
    base = [("P Q K0 C0", IVL), ("C0 K0 K1 C1", IVL), ("C1 K1 K2 C2", IV), ("Q M K1 K0", IVD), ("K1 M Z K2", IVD)]
    gg = lambda w_, c=G: (w_, c, 0.3, 0.35, "gold")
    rims = {"P Q": gg(1.6), "Q M": gg(1.2), "M Z": gg(1.2), "Z K2": gg(1.1, GL), "K2 C2": gg(1.1, GL)}
    f = base + [(" ".join(q_(k) for k in a.split()), c) for a, c in base]
    shield = rimmed(sp, f, {**rims, **{" ".join(q_(k) for k in e.split()): v for e, v in rims.items()}}, AP(48, 0, -5))
    out.append(S.finish(shield, 1.3, 0.18, 0.5, 14, tight=True).bind("LeftForeArm"))
    # a short sword of gold lies along the forearm; three feathers at the elbow
    b = quill(19, 3.0, 1.2, (G, GL), (GL, GL), 0.75, "gold")
    out.append(S.golden(lay(b, AP(39.5, 0, 12.0), (AP(58, 0, 7.6) - AP(39.5, 0, 12.0)).normalized(), EH), 0.08).bind("LeftForeArm"))
    for k, (l, y, up) in enumerate(((17, 0, 0.55), (13.5, 4.6, 0.42), (13.5, -4.6, 0.42))):
        fth = quill(l, 5.6, 1.3, (IVL, IV), (G, GL), 0.72)
        out.append(lay(fth, AP(37.6, y, 8.6), (-EA + EH * up + V((0, y * 0.06, 0))).normalized(), EH).bind("LeftForeArm"))
    out += ARM.gauntlet(S, (IV, IVL), SUIT, tips=(G, GL), fat=1.0)
    return out


def leg(r):
    out = []
    w = r.along(["Hips", "LeftUpLeg", "LeftLeg"], [5, 4])
    th = loft([limb(9.6, 0, 100, 8.8, 10.8), limb(11.0, 0, 90, 10.6, 11.6), limb(12.2, -0.6, 76, 9.8, 11.2), limb(13.2, -0.4, 64, 7.8, 9.2), limb(13.7, -0.2, 59.5, 7.2, 8.2), limb(13.8, 0, 55.5, 7.6, 8.0), limb(14.0, 1.0, 51.5, 7.4, 7.8), limb(14.3, 1.6, 44, 7.8, 8.8)], SUIT, "leather", jit=0.1, cols=[SUIT, SUIT, SUITL, SUIT, VOID, SUIT, SUIT])
    out.append(th.bevel(0.22, 1, angle=26, edge_light=0.1, edge_to="#9a8a86", convex=True, recalc=False).bind(w))
    z = V((0, 0, -1))
    out.append(S.lame(P(11.8, -0.5, 0), z, (0.22, -1, 0), [(-84, 12.2), (-74, 12.6), (-64.5, 11.0)], (-78, 96), 6, (IV, IVL), 1.4, 0.9, 3.2, 0, 0.9, ridge=1.0, tight=True).bind("LeftUpLeg"))
    # knee: pointed cup, a ruby, a feather that stands up from it
    p = pts(T=(13.7, -12.8, 65.5), O=(21.8, -4.4, 56.5), B=(14.1, -12.2, 45.5), I=(5.8, -4.4, 56.5), C=(13.8, -16.6, 56.0))
    g_ = (1.8, G, 0.25, 0.3, "gold")
    kn = rimmed(p, [("T O C", IV), ("O B C", IVD), ("B I C", IV), ("I T C", IVL)], {"T O": g_, "O B": g_, "B I": g_, "I T": g_}, P(13.8, 4, 55.5))
    out.append(S.finish(kn, 1.5, 0.18, 0.5, 12).bind("LeftKnee"))
    fr = [p[a].lerp(p[b], 0.5 if a != b else 0).lerp(p["C"], 0.15) for a, b in (("T", "T"), ("T", "O"), ("O", "O"), ("O", "B"), ("B", "B"), ("B", "I"), ("I", "I"), ("I", "T"))]
    pad = [[q + V((0, 1.5, 0)) for q in fr]] + [[P(13.8 + rx * math.sin(t), y, 55.8 + rz * math.cos(t)) for t in (TAU * i / 8 for i in range(8))] for y, rx, rz in ((-4.6, 8.2, 8.0), (0.8, 8.0, 7.6), (4.6, 6.4, 6.0))]
    pad = loft(pad, SUIT, "leather", jit=0.1, cols=[SUITL, SUIT, SUIT])
    out.append(pad.outward().bevel(0.22, 1, angle=26, edge_light=0.1, edge_to="#9a8a86", convex=True, recalc=False).bind("LeftKnee"))
    out.append(gem(2.3, 3.4, 6, R, "gem", 0.4).rot(x=90).move(13.8, -14.6, 56.2).bind("LeftKnee"))
    for dx, l, tl in ((0, 14, 0), (3.4, 11, 26), (-3.4, 11, -26)):
        out.append(lay(quill(l, 5.4, 1.2, (IVL, IV), (G, GL), 0.56), P(13.8 + dx, -13.4 + abs(dx) * 0.5, 60.0 - abs(dx) * 0.4), V((math.sin(rad(tl)), -0.16, math.cos(rad(tl)))).normalized(), (0, -1, 0.1)).bind("LeftKnee"))

    # greave with a gold ridge, ankle wings
    def gr(z_, x, w_, f_, b_, c_=0.55):
        return [P(x + a, y, z_) for a, y in ((-w_ * 0.22, -f_), (w_ * 0.22, -f_), (w_ * 0.86, -f_ * 0.35), (w_, b_ * 0.3), (w_ * c_, b_), (-w_ * c_, b_), (-w_, b_ * 0.3), (-w_ * 0.86, -f_ * 0.35))]
    rings = [gr(11.5, 15.2, 5.8, 6.6, 7.8), gr(25, 15.0, 6.2, 7.2, 8.8), gr(40, 14.4, 8.4, 9.2, 11.8), gr(48.5, 14.1, 7.8, 8.8, 10.8), gr(49, 14.1, 6.0, 6.8, 8.6)]
    g = loft(rings, IV, "metal", cap=(True, False), jit=0.02)
    tone = [GL, IVL, IV, IVD, IVD, IVD, IV, IVL]
    for b in range(4):
        for i in range(8):
            g.col[b * 8 + i] = (IVX if b == 3 else tone[i]) if i else GL
            if i == 0:
                g.mat[b * 8 + i] = "gold"
    out.append(S.solid(g, 0.2, 0.45, 9).bind("LeftLeg"))
    ringg = lambda k, h, dip: [q + V((q.x - 14.1, q.y - 1, 0)).normalized() * k + V((0, 0, h + dip * (1 if q.y < -5 else 0))) for q in rings[3]]
    out.append(S.golden(loft([ringg(-0.6, 0.6, 2.2), ringg(1.0, 0.8, 2.2), ringg(1.3, -1.2, 1.7), ringg(0.2, -1.8, 1.3)], G, "gold", cap=(False, False), cols=[GD, GL, G], jit=0.03), 0.12).bind("LeftLeg"))
    for k, (l, z0, dy, dz) in enumerate(((22, 22, 0.55, 0.80), (18, 19, 0.74, 0.62), (13, 16.4, 0.92, 0.36))):
        out.append(lay(quill(l, 5.8, 1.3, (IVL, IV), (G, GL), 0.72), P(21.0 - 0.2 * k, 1.0, z0), V((0.26, dy, dz)).normalized(), (1, -0.2, -0.1)).bind("LeftLeg"))
    # boot of plates
    fw = r.along(["LeftFoot", "LeftToeBase"], 2.4)
    cx = lambda y: 15.4 + (9 - y) * 0.105

    def sec(y, top, flat, cy, cw, bw, base_=1.6):
        c = cx(y)
        return [P(c - bw, y, base_), P(c + bw, y, base_), P(c + cw, y, cy), P(c + flat, y, top), P(c - flat, y, top), P(c - cw, y, cy)]
    o8 = lambda z_, w_, f_, b_, x=15.4, c=0.5: [P(x + a, y, z_) for a, y in ((-w_ * c, -f_), (w_ * c, -f_), (w_, -f_ * 0.3), (w_, b_ * 0.55), (w_ * c, b_), (-w_ * c, b_), (-w_, b_ * 0.55), (-w_, -f_ * 0.3))]
    h = loft([o8(1.4, 5.8, 6.4, 8.2), o8(7, 5.8, 6.4, 8.2), o8(12, 5.6, 6.2, 7.8), o8(16, 6.0, 6.8, 8.4)], IV, "metal", cols=[IVD, IV, IV], jit=0.03)
    out.append(S.solid(h, 0.18, 0.4, 12).bind("LeftFoot"))
    k = loft([o8(14.4, 6.0, 6.8, 8.2), o8(15.0, 7.2, 8.2, 9.6), o8(17.0, 7.4, 8.6, 9.8), o8(17.8, 6.2, 7.0, 8.4)], G, "gold", cap=(False, False), cols=[GD, GL, G], jit=0.03)
    out.append(S.golden(k, 0.12).bind("LeftFoot"))
    for i, (y, top, w_) in enumerate(((-5.5, 12.2, 6.2), (-11.5, 9.4, 6.5), (-17.5, 7.0, 6.0), (-23.5, 5.2, 4.8))):
        y1 = y - 7.5
        s0, s1 = sec(y + 1.6, top + 0.4, 2.2, top * 0.55, w_ * 0.96, w_ * 1.02), sec(y1, top - 2.3 - 0.1 * i, 1.8, (top - 2.4) * 0.5, w_ * 0.92, w_ * 0.98)
        m = loft([s0, s1, sec(y1 - 0.5, top - 3.2, 1.5, (top - 3.0) * 0.5, w_ * 0.8, w_ * 0.86)], IV, "metal", jit=0.02)
        for j, c_ in enumerate((IVX, IVD, IV, IVL, IV, IVD)):
            m.col[j] = c_
            m.col[6 + j], m.mat[6 + j] = G, "gold"
        m.col[-1], m.mat[-1] = GD, "gold"
        out.append(S.solid(m, 0.16, 0.45, 12).bind(fw if i == 1 else "LeftFoot" if i == 0 else "LeftToeBase"))
    tip = tube([P(cx(-27), -27, 3.0), P(cx(-31), -31, 3.4), P(cx(-34), -34.5, 2.6), P(cx(-37), -37.5, 1.0)], [(3.8, 2.4), (2.9, 2.1), (1.6, 1.3), (0.12, 0.12)], 6, G, "gold", jit=0.03)
    out.append(S.golden(tip, 0.12).bind("LeftToeBase"))
    slab = lambda y, hw, topz, low: [P(cx(y) - hw, y, low), P(cx(y) + hw, y, low), P(cx(y) + hw, y, topz), P(cx(y) - hw, y, topz)]
    so = loft([slab(-31.5, 2.6, 2.0, 0.4), slab(-26, 5.2, 2.6, 0), slab(-14, 6.8, 2.6, 0), slab(-3, 6.4, 2.6, 0), slab(-1, 6.2, 3.0, 1.2), slab(1.5, 6.2, 3.0, 0), slab(7.8, 6.0, 3.0, 0), slab(9.6, 4.6, 2.8, 0.4)], IVX, "metal", jit=0.02)
    out.append(S.solid(so, 0.18, 0.35, 20).bind(fw))
    return out


# ------------------------------------------------------------------ her own sword and the sword of all of them
def dawn_sword():
    """A long blade split down the middle, light between the halves; guard like two raised wings."""
    out = []
    put = lambda m: out.append(onto(ARM, m))
    put(S.rod([(-13, 1.9), (-6, 2.15), (6, 2.0), (12, 1.8)], 8, "leather", [STRAPD, STRAP, STRAPD], edge=WARM, e=0.2))
    put(S.winding(-12, 11, 2.0, 3.8, ("#8a5a4c", STRAPD)))
    put(S.rod([(-22, 0.6), (-20.5, 2.6), (-17.5, 3.4), (-14.5, 2.6), (-12.6, 1.8)], 8, "gold", [G, GL, G, GD]))
    put(gem(2.0, 5.0, 6, R, "gem", 0.4).rot(y=90).move(-24, 0, 0))
    # guard
    put(S.rod([(11, 2.2), (12.5, 3.8), (16.5, 4.6), (20, 3.6), (21.5, 2.4)], 8, "gold", [GD, G, GL, G], flat=0.8))
    for s in (1, -1):
        for k, (a, b, l) in enumerate((((14.5, 3), (13, 13), 1.0), ((16.5, 3), (18.5, 11), 0.8), ((18, 2.4), (23.5, 8.6), 0.62))):
            d = V((b[0] - a[0], (b[1] - a[1]) * s, 0)).normalized()
            m = quill(19 * l, 4.6 * (0.7 + 0.3 * l), 1.7, (IVL, IV) if k == 1 else (G, GL), (G, GL), 0.68, "metal" if k == 1 else "gold")
            put(lay(m, (a[0], a[1] * s, 0), d, (0, 0, 1)))
    for f in (1, -1):
        put(gem(2.2, 2.4, 6, DAWN, "glow", 0.4).move(0, 0, 0).map(lambda v, f=f: V((16.5 + v.y, v.x, f * (3.4 + v.z * 0.6)))))
    # two halves of steel, joined at the tip
    L0, L1, L2 = 21.0, 98.0, TIP_S
    for s in (1, -1):
        rs = []
        for x, a, b in ((L0, 1.3, 4.7), (L0 + 5, 1.5, 5.6), (L0 + 40, 1.35, 4.9), (L1 - 6, 1.1, 4.4), (L1, 0.3, 4.1)):
            rs.append([V((x, s * a, 0.95)), V((x, s * (a + (b - a) * 0.45), 0.75)), V((x, s * b, 0)), V((x, s * (a + (b - a) * 0.45), -0.75)), V((x, s * a, -0.95))])
        m = loft(rs, ST, "metal", jit=0.03)
        for i in range(len(m.f) - 2):
            m.col[i] = (G, "#c9cfd9", "#aab2c0", GD, GL)[i % 5]
            m.mat[i] = "metal" if i % 5 in (1, 2) else "gold"
        m.col[-1] = m.col[-2] = ST
        put(S.edges(m.outward(), 0.16, 0.6, 20, "#ffffff"))
    m = loft([[V((L1 - 0.5, y, z)) for y, z in ((4.1, 0), (0, 0.95), (-4.1, 0), (0, -0.95))], [V((L1 + 7, y, z)) for y, z in ((3.0, 0), (0, 0.7), (-3.0, 0), (0, -0.7))], [V((L2, y, z)) for y, z in ((0.05, 0), (0, 0.05), (-0.05, 0), (0, -0.05))]], "#b9c0cc", "metal", jit=0.03)
    for i in range(8):
        m.col[i] = ("#c9cfd9", "#a4adbb")[i % 2]
    put(S.edges(m.outward(), 0.16, 0.6, 20, "#ffffff"))
    ks = [L0 + 1 + (L1 - L0 - 2) * i / 6 for i in range(7)]
    m = loft([[V((x, y * (1.25 - 0.13 * i), z * 0.5)) for y, z in ((1, 0), (0, 1), (-1, 0), (0, -1))] for i, x in enumerate(ks)], HOT, "glow", jit=0)
    for i in range(24):
        m.col[i] = (HOT, DAWN)[(i // 4) % 2]
    out.append(onto(ARM, m, "WeaponGlow"))
    return out


def great_sword():
    """What a hundred swords become: 5.6 m of steel and dawn, modelled at `GREAT_K` with its point down.
    Space: tip at -300, guard at 0, pommel at 130; origin = middle of the blade root."""
    out = []
    put = lambda m, b="Great": out.append(m.map(lambda v: GREAT_AT + V(v) * GREAT_K).bind(b))
    for s in (1, -1):
        rs = []
        for z, a, b, t in ((0, 8, 27, 7), (-24, 9, 34, 7), (-52, 9, 28, 7), (-150, 8, 30, 6.5), (-235, 6, 25, 5.5), (-262, 1, 21, 5)):
            rs.append([P(s * a, -t, z), P(s * (a + (b - a) * 0.5), -t * 0.8, z), P(s * b, 0, z), P(s * (a + (b - a) * 0.5), t * 0.8, z), P(s * a, t, z)])
        m = loft(rs, ST, "metal", jit=0.03)
        for i in range(len(m.f) - 2):
            m.col[i] = (GL, "#b4bccb", "#8d97a8", G, GD)[i % 5]
            m.mat[i] = "metal" if i % 5 in (1, 2) else "gold"
        put(m.outward().bevel(0.9, 1, angle=16, edge_light=0.6, edge_to="#ffffff", convex=True, recalc=False))
    m = loft([[P(21, 0, -260), P(0, -5, -260), P(-21, 0, -260), P(0, 5, -260)], [P(14, 0, -282), P(0, -3.5, -282), P(-14, 0, -282), P(0, 3.5, -282)], [P(0.2, 0, -306), P(0, -0.2, -306), P(-0.2, 0, -306), P(0, 0.2, -306)]], "#b4bccb", "metal", jit=0.03)
    put(m.outward().bevel(0.9, 1, angle=16, edge_light=0.6, edge_to="#ffffff", convex=True, recalc=False))
    m = loft([[P(k * 8.2, 0, z), P(0, -4.4, z), P(-k * 8.2, 0, z), P(0, 4.4, z)] for z, k in ((-1, 1), (-60, 1.05), (-120, 1), (-180, 0.92), (-232, 0.76), (-258, 0.1))], HOT, "glow", jit=0)
    for i in range(20):
        m.col[i] = (HOT, DAWN)[(i // 4 + i) % 2]
    put(m.outward(), "GreatHeart")
    # guard: a pair of wings of gold and ivory
    for s in (1, -1):
        for k, (x0, z0, l, d) in enumerate(((10, 8, 92, (1, 0, -0.10)), (10, 16, 78, (0.95, 0, 0.18)), (9, 24, 60, (0.84, 0, 0.46)))):
            q = quill(l, 21 - 2 * k, 8, (G, GL) if k == 0 else (IVL, IV), (G, GL), 0.68, "gold" if k == 0 else "metal")
            lay(q, (s * x0, 0, z0), V((s * d[0], 0, d[2])).normalized(), (0, -1, 0))
            put(q)
    m = loft([[P(rr * math.cos(TAU * (i + 0.5) / 8), rr * 0.6 * math.sin(TAU * (i + 0.5) / 8), z) for i in range(8)] for z, rr in ((-14, 12), (-6, 24), (10, 28), (26, 20), (34, 10))], G, "gold", cols=[GD, G, GL, G], jit=0.03)
    put(m.outward().bevel(0.9, 1, angle=16, edge_light=0.5, edge_to=WARM, convex=True, recalc=False))
    for y in (-1, 1):
        put(gem(9, 12, 6, DAWN, "glow", 0.4).rot(x=90).move(0, y * 17, 9), "GreatHeart")
    m = loft([[P(rr * math.cos(TAU * (i + 0.5) / 8), rr * 0.8 * math.sin(TAU * (i + 0.5) / 8), z) for i in range(8)] for z, rr in ((30, 9), (60, 10.5), (62, 12), (68, 12), (70, 10), (104, 8.6))], R, "leather", cols=[R, G, GL, G, R], jit=0.05)
    for i in range(8, 32):
        m.mat[i] = "gold"
    put(m.outward().bevel(0.7, 1, angle=20, edge_light=0.3, edge_to=WARM, convex=True, recalc=False))
    put(ico(17, 1, GL, "gold").scale(1, 0.8, 1).move(0, 0, 117).bevel(0.6, 1, angle=20, edge_light=0.5, edge_to=WARM, convex=True, recalc=False))
    return out


def meshes(r):
    left = [*tassets(r), *skirts(r), *arm(r), *leg(r)]
    return [*head(r), *halo(r), *torso(r), *belt(r), *tabard(r), *mantle(r), *left, *[m.mirrored() for m in left], *pauldrons(),
            *wing("Left", 1), *wing("Right", -1), *dawn_sword(), *great_sword()]


# ------------------------------------------------------------------ posing
SWORDS = [(sd, i) for i in range(QUILLS) for sd, _ in SIDES]      # both wings from the inside out
BASE = {**CHANNELS, **dict(
    hips=(-0.02, 0.0, -0.025), hipr=(0, -2.0, 10), spine=(-1, 1.5, -3), chest=(-4, 1.5, -5), look=(0, 5, 0),
    lf=(0.05, -0.12, 0, 0, 14), rf=(0.07, 0.10, 0, 0, 26),
    at=(-0.43, -0.20, 0.03), blade=(-34, -57), edge=0, polr=(-0.8, 0.6, -0.3), poll=(0.75, 0.6, -0.5), gap=-0.13,
    lh=(0.40, -0.20, 0.0), lfin=(8, -46), lpalm=(-34, 34), lhand=(0.12, 0.0),
    rh=(-0.42, -0.2, 0.0), rfin=(0, -50), rpalm=(90, 0), rhand=(0, 0),
    wl=(0.0, 14, 0, 0), wr=(0.0, 14, 0, 0),   # each wing: open 0..1, swept back, raised (degrees), feathers fanned out
    halo=(0, 1), core=1, eyes=1, wglow=1, glow=1,
    great=(0, -2.4, 4.0, 0, 0, 0), gheart=1,  # the sword of all: where its guard is, size, tilt x, turn z
)}


def between(row, u):
    """Values for folded, half open, spread -> value at u."""
    u = clamp(u, 0, 1) * 2
    a, b = (row[0], row[1]) if u < 1 else (row[1], row[2])
    return a + (b - a) * (u % 1 if u < 2 else 1)


def feathers(p, sd, s, c, late):
    """Turn the bones of one wing. late(i): the same channel a moment ago, feathers follow the arm."""
    ch = "wl" if sd == "Left" else "wr"
    o, sweep, up, fan = c[ch]
    d = [between(ARM_ANGLE[k], o) + up * (1, 0.9, 0.8)[k] - ARM_ANGLE[k][2] for k in range(3)]
    p.q[f"{sd}WingA"] = euler(z=s * sweep) @ euler(y=-s * d[0])
    p.q[f"{sd}WingB"] = euler(y=-s * (d[1] - d[0]))
    p.q[f"{sd}WingC"] = euler(y=-s * (d[2] - d[1]))
    for i in range(QUILLS):
        o_, sw_, up_, fan_ = late(i)[ch]
        k = SEAT[i][0]
        a = between(FAN[i], o_) + (i - 3) * fan_ + up_ * (0.45 + 0.07 * i) - FAN[i][2]
        p.q[f"{sd}Quill{i+1}"] = euler(z=s * (sw_ - sweep) * 0.6) @ euler(y=-s * (a - d[k]))


def sword_turn(sd, i, point, flat):
    """World rotation that points sword i along `point`, its flat side towards `flat`."""
    s = 1 if sd == "Left" else -1
    return (frame_of(point, flat) @ frame_of(mir(way(FAN[i][2]), s), (0, -1, 0)).transposed()).to_quaternion()


class Keeper(Fighter):
    """Feathers trail behind the arm of the wing: they look a moment back."""

    def clip(self, name, length, pose_at, loop=False, **kw):
        def late(t):
            def f(i):
                x = t - 0.016 * (i + 1)
                return pose_at(x % length if loop else max(x, 0))
            return f
        return super().clip(name, length, lambda t: {**pose_at(t), "length": length, "late": late(t)}, loop, **kw)


BONES = rig()
BONES.scaled(K)
F = Keeper(BONES, **ARM.fighter(K), grip_curl=(68, 84, 64, 0.0))


def dress(p, c, t):
    r = p.rig
    L = c["length"]
    down = p.q["Hips"].inverted() @ V((0, 0, -1))
    lean = clamp(math.degrees(math.atan2(-down.y, max(-down.z, 0.2))), 0, 40)
    for sd, s in SIDES:
        sw = F.swing(p, sd)
        p.q[f"{sd}Pauldron"] = Quaternion().slerp(sw, 0.26)
        p.q[f"{sd}PauldronLow"] = Quaternion().slerp(sw, 0.58)
        p.q[f"{sd}Knee"] = Quaternion().slerp(p.q[f"{sd}Leg"], 0.48)
        bend = min(math.degrees(p.q[f"{sd}Leg"].angle), 100) / 100
        p.t[f"{sd}Knee"] = p.q[f"{sd}Knee"] @ V((0, 0.035 * bend, 0))
        fwd, out = F.thigh(p, sd)
        lift = clamp(fwd, -14, 100)
        p.rot(f"{sd}Tasset1", x=-max(lift * 0.42, lean * 0.8), y=-s * (max(out, 0) * 0.45 + abs(lift) * 0.10))
        p.rot(f"{sd}Tasset2", x=-lift * 0.22 - lean * 0.3, y=-s * (max(out, 0) * 0.8 + abs(lift) * 0.14))
        p.rot(f"{sd}Skirt1", x=max(-fwd, 0) * 0.4, y=-s * max(out, 0) * 0.6)
        feathers(p, sd, s, c, c["late"])
    G, H = p.world()
    # the halo keeps upright and breathes
    turn_, size = c["halo"]
    p.q["Halo"] = G["Neck"].inverted() @ Quaternion().slerp(G["Neck"], 0.45) @ euler(y=turn_ + 1.5 * math.sin(TAU * max(round(L / 4), 1) * t / L))
    p.scale("Halo", max(size, 0.001))
    each = c.get("each")
    if each:
        x, y, z, w = c["root"]
        R0, qr = V((x, y, z)), euler(z=w)
        for sd, i in SWORDS:
            b, q_ = f"{sd}Blade{i+1}", f"{sd}Quill{i+1}"
            home = (R0 + qr @ H[b], qr @ G[b])
            got = each(sd, i, *home)
            if got is None:
                continue
            pos, q, k = got
            p.q[b] = G[q_].inverted() @ qr.inverted() @ q
            p.t[b] = G[q_].inverted() @ (qr.inverted() @ (pos - R0) - H[q_])
            p.scale(b, max(k, 0.001))
    for b, k in (("Core", c["core"]), ("Eyes", c["eyes"]), ("WeaponGlow", c["wglow"])):
        p.scale(b, max(k * c["glow"], 0.001))
    gx, gy, gz, size, tilt, spin = c["great"]
    F.free(p, c, "Great", V((gx, gy, gz)), euler(z=spin) @ euler(x=tilt), size / GREAT_K)
    p.scale("GreatHeart", max(c["gheart"], 0.001))


F.dress = dress
LAG = dict(hips=-0.03, hipr=-0.03, spine=-0.01, at=0.01, blade=0.02)


def action(name, L, lag=LAG, base=None, end=None):
    return Score(base or BASE, L, lag=lag, end=end or BASE)


# ------------------------------------------------------------------ clips
def apose():
    def more(p):
        for sd, s in SIDES:
            c = dict(BASE, wl=(0.62, 6, 0, 0), wr=(0.62, 6, 0, 0))
            feathers(p, sd, s, c, lambda i: c)
    return F.apose(weapon=((-0.96, -0.30, 1.17), (0, 0, -1), (-1, 0, 0)), hide=("Great",), more=more)


def idle():
    L = 5.2

    def at(t):
        a = TAU * t / L
        br = math.sin(2 * a)
        w = (0.030 * math.sin(2 * a - 0.7) + 0.02 * math.sin(a), 2.0 * math.sin(a - 0.4), 1.6 * math.sin(2 * a - 0.5), 0.35 * math.sin(2 * a - 0.9))
        w = (max(BASE["wl"][0] + 0.035 + w[0], 0), BASE["wl"][1] + w[1], w[2], w[3])
        return dict(add(BASE, hips=(0.010 * math.sin(a), 0.004 * math.cos(a), 0.005 * math.sin(2 * a - 0.5)), hipr=(0, 0.7 * math.sin(a), 1.2 * math.sin(a - 0.3)),
                        spine=(0.6 * br, -0.5 * math.sin(a), 0), chest=(-1.6 * br, -0.4 * math.sin(a), 0.8 * math.sin(a - 0.5)), look=(9 * math.sin(a - 0.9), 1.2 * math.sin(2 * a - 0.9), 1.5 * math.sin(a)),
                        at=(0, 0.004 * br, 0.008 * math.sin(2 * a - 0.6)), blade=(1.5 * math.sin(a), 1.2 * math.sin(2 * a - 0.9)),
                        lh=(0.010 * math.sin(a - 0.4), 0.010 * math.sin(a), 0.014 * math.sin(2 * a - 0.8)), lfin=(4 * math.sin(a), 4 * math.sin(2 * a - 1)), lhand=(0.12 * math.sin(2 * a - 0.6), 0)), wl=w, wr=w)
    return F.clip("Idle", L, at, loop=True)


def wings(o, sweep=10, up=0, fan=0):
    """Both wings the same way."""
    return dict(wl=(o, sweep, up, fan), wr=(o, sweep, up, fan))


def walk():
    """A guard of honour: sword at the shoulder, wings folded like a cloak of blades."""
    L = 1.22

    def at(t):
        u = t / L
        a = TAU * u
        c = add(BASE, hips=(0.02 + 0.024 * math.sin(a), -0.02, 0.028 - 0.022 * math.cos(2 * a + 0.3)), hipr=(3, 2 - 2.6 * math.sin(a), -10 + 8 * math.cos(a)),
                spine=(2, -1.5 + 2.2 * math.sin(a), 3 - 5 * math.cos(a)), chest=(3 + 1.2 * math.cos(2 * a), -1.5 + 1.2 * math.sin(a), 5 - 6 * math.cos(a - 0.3)), look=(0, 1 + 1.0 * math.cos(2 * a - 0.8), 0), halo=(0, 0))
        for k, ph in (("lf", u), ("rf", u + 0.5)):
            y, z, pit = gait(ph, WALK, 1.04, 0.95)
            c[k] = (0.0, y, z, pit, 8)
        c["at"] = (-0.37 + 0.01 * math.sin(a), -0.24 + 0.035 * math.cos(a - 0.4), 0.06 + 0.012 * math.cos(2 * a - 0.6))
        c["blade"] = (-14 + 1.5 * math.sin(a), 100 + 2.0 * math.cos(a - 0.5))
        c["edge"], c["polr"] = 0, (-0.7, 0.75, -0.35)
        sw = math.cos(a - 0.35)
        c["lh"] = (0.37 - 0.03 * sw, -0.10 + 0.24 * sw, -0.01 - 0.02 * abs(sw))
        c["lfin"], c["lpalm"], c["lhand"] = (4, -58 + 16 * sw), (-86, -8), (0.2, 0.15)
        o = 0.035 + 0.02 * math.cos(2 * a - 0.9)
        c["wl"] = (o, 15 + 2.2 * math.sin(a - 0.4), 1.2 * math.cos(2 * a - 0.8), 0.25 * math.cos(2 * a - 1.4))
        c["wr"] = (o, 15 - 2.2 * math.sin(a - 0.4), 1.2 * math.cos(2 * a - 0.8), 0.25 * math.cos(2 * a - 1.4))
        return c
    return F.clip("Walk", L, at, loop=True, wind=lambda t: (0, 3.0, 0.3))


def flight(u):
    """Low over the ground, one beat of the wings per round. u: 0..1"""
    a = TAU * u
    beat = math.sin(a) + 0.22 * math.sin(2 * a)      # > 0: wings are up
    c = dict(BASE, root=(0.02 * math.sin(a), 0, 0.30 - 0.085 * math.cos(a + 0.7), 0), hips=(0, 0.10, -0.10), hipr=(66 + 4 * math.cos(a), 0, 4), spine=(3 - 3 * math.cos(a), 0, -2), chest=(-4 - 4 * math.cos(a), 0, -6),
             look=(0, 4 + 2 * math.cos(a), 0), at=(-0.25, -0.86, 0.14 + 0.02 * math.sin(a - 0.8)), blade=(6, 3 + 2.5 * math.sin(a - 0.9)), edge=0, polr=(-0.8, 0.1, -0.5), world=0,
             lh=(0.42, 0.06 + 0.03 * math.sin(a), 0.02 + 0.03 * math.sin(a - 0.6)), lfin=(168, 12), lpalm=(90, 10), lhand=(0.15, 0.25), poll=(0.6, 0.2, 0.7),
             lf=(-0.03, 1.02, 0.66 + 0.05 * math.sin(a - 1.6), 146, 4), rf=(-0.03, 0.78, 0.40 + 0.06 * math.sin(a - 2.0), 128, 6))
    o = 0.90 + 0.10 * math.cos(a + 0.4)
    c["wl"] = c["wr"] = (o, 4 + 36 * beat, 4 - 4 * math.cos(a), 0.8 * math.cos(a + 0.5))
    return c


def charge():
    L = 0.84
    return F.clip("Charge", L, lambda t: flight(t / L), loop=True, wind=lambda t: (0, 15.0, 1.5 + 1.2 * math.sin(TAU * t / 0.21)))


def retreat():
    """One beat of the wings carries her back to her place."""
    L = 1.5
    s = action("Retreat", L)
    k = s.key
    k(0.22, hips=(0, 0.02, -0.22), hipr=(18, 0, 6), spine=(9, 0, 0), chest=(8, 0, -4), look=(0, -2, 0), at=(-0.40, -0.40, 0.02), blade=(-40, -20), lh=(0.44, -0.28, 0.0), lfin=(24, -30), lpalm=(-60, -30), **wings(0.75, 6, 34))
    k(0.22, root=(0, 0, 0, 0), rest=True).key(0.42, root=(0, 0, 0.36, 0)).key(0.66, root=(0, 0, 0.56, 0)).key(0.92, root=(0, 0, 0.17, 0)).key(1.02, root=(0, 0, 0, 0), rest=True)
    k(0.40, hips=(0, 0, 0), hipr=(-10, 0, 6), spine=(-6, 0, 0), chest=(-8, 0, 0), look=(0, 10, 0), at=(-0.47, -0.34, 0.12), blade=(-46, -14), lh=(0.56, -0.26, 0.22), lfin=(44, 0), lpalm=(-10, -50), lhand=(0.4, 0), **wings(1.0, -14, -34))
    k(0.72, hips=(0, 0, 0), hipr=(6, 0, 6), spine=(3, 0, 0), chest=(0, 0, 0), look=(0, 8, 0), at=(-0.54, -0.26, 0.20), blade=(-52, -10), **wings(1.0, 10, 30))
    k(1.08, hips=(0, 0.02, -0.20), hipr=(13, 0, 9), spine=(8, 0, -2), chest=(7, 0, -4), look=(0, 0, 0), at=(-0.47, -0.26, 0.05), blade=(-40, -36), lh=(0.46, -0.24, 0.06), lfin=(24, -20), lpalm=(-50, -20), **wings(0.72, 2, -12))
    k(0.18, lf=(0.05, -0.12, 0, 8, 14), rf=(0.07, 0.10, 0, 6, 26)).key(0.36, lf=(0.03, -0.12, 0.0, 44, 10), rf=(0.04, 0.10, 0.0, 48, 18))
    k(0.62, lf=(0.03, -0.24, 0.12, 24, 8), rf=(0.04, 0.12, 0.10, 52, 14)).key(0.92, lf=(0.05, -0.20, 0.04, -12, 12), rf=(0.07, 0.14, 0.03, 18, 22)).key(1.02, lf=(0.05, -0.12, 0, 0, 14), rf=(0.07, 0.10, 0, 0, 26))
    s.home()
    return F.scored("Retreat", s, follow=False, wind=lambda t: (0, -9.0 * smooth((t - 0.22) / 0.1) * (1 - smooth((t - 0.8) / 0.25)), 1.0))


def feather_cut():
    """I. Federschnitt: a cut with the sword, then she turns on her heel and both wings cut as well."""
    L = 2.3
    s = action("FeatherCut", L)
    k = s.key
    hi = dict(polr=(-0.8, 0.3, 0.2))
    # wind up and step in
    k(0.30, hips=(-0.03, 0.06, -0.10), hipr=(-2, -2, -26), spine=(-3, 0, -9), chest=(-6, 0, -13), look=(4, 4, 0), at=(-0.42, 0.02, 0.66), blade=(-150, 48), lh=(0.24, -0.50, 0.22), lfin=(-6, 30), lpalm=(-40, -30), lhand=(0.3, 0), wl=(0.42, -6, 6, 0), wr=(0.55, 26, 10, 0), **hi)
    k(0.42, hips=(-0.02, 0.02, -0.12), hipr=(2, 0, -18), at=(-0.40, -0.16, 0.70), blade=(-116, 62))
    k(0.52, hips=(0.02, -0.12, -0.20), hipr=(10, 0, 12), spine=(8, 0, 4), chest=(9, 0, 4), look=(0, 6, 0), at=(-0.12, -0.70, 0.36), blade=(-8, 8), lh=(0.36, -0.10, 0.10), lfin=(30, -30), lpalm=(-70, 0), polr=(-0.8, 0.1, -0.5))
    k(0.60, hips=(0.03, -0.14, -0.23), hipr=(13, 0, 26), spine=(9, 0, 9), chest=(10, 0, 10), at=(0.18, -0.56, 0.04), blade=(48, -28), wl=(0.7, 20, 10, 0), wr=(0.75, 4, 6, 0), polr=(-0.8, -0.2, -0.5))
    k(0.72, hips=(0.03, -0.12, -0.21), hipr=(9, 0, 32), spine=(6, 0, 11), chest=(6, 0, 13), look=(10, 6, 0), at=(0.26, -0.42, 0.04), blade=(84, -26), lh=(0.46, 0.04, 0.14), lfin=(60, -20), lpalm=(-60, 0))
    # the turn: arms tight, wings wide, two sweeps through the enemy
    k(0.74, root=(0, 0, 0, 0)).key(0.98, root=(0, -0.10, 0.02, 84)).key(1.22, root=(0, -0.16, 0.05, 262)).key(1.42, root=(0, -0.16, 0, 352)).key(1.54, root=(0, -0.14, 0, 360), rest=True).key(1.85, root=(0, -0.10, 0, 360)).key(L, root=(0, 0, 0, 360))
    k(0.94, hips=(0.0, -0.02, -0.12), hipr=(4, 0, 12), spine=(4, 0, 4), chest=(5, 0, 4), look=(24, 5, 0), at=(0.10, -0.46, 0.18), blade=(70, 10), lh=(0.30, -0.34, 0.20), lfin=(-30, 10), lpalm=(-100, 0), wl=(0.96, 4, -22, 0.6), wr=(1.0, -16, -30, 0.6))
    k(1.20, hips=(0.0, 0.0, -0.10), hipr=(3, 0, 4), spine=(3, 0, 0), chest=(4, 0, 0), look=(18, 5, 0), at=(-0.08, -0.48, 0.20), blade=(30, 14), wl=(1.0, -16, -30, 0.6), wr=(1.0, 2, -24, 0.6))
    k(1.46, hips=(0.0, -0.06, -0.22), hipr=(8, 0, -2), spine=(6, 0, -4), chest=(7, 0, -8), look=(0, 4, 0), at=(-0.44, -0.34, 0.10), blade=(-52, 6), lh=(0.42, -0.36, 0.10), lfin=(16, -6), lpalm=(-50, -30), wl=(0.86, 16, -6, 0), wr=(0.92, 24, 0, 0), polr=(-0.8, 0.5, -0.3))
    k(1.72, hips=(0.0, -0.05, -0.19), hipr=(6, 0, 0), spine=(4, 0, -4), chest=(4, 0, -7), at=(-0.46, -0.32, 0.08), blade=(-50, -12), wl=(0.62, 14, 0, 0), wr=(0.66, 18, 2, 0))
    k(0.16, lf=(0.05, -0.16, 0.05, 8, 12)).key(0.34, lf=(0.07, -0.40, 0.05, -10, 8)).key(0.46, lf=(0.07, -0.48, 0, 0, 6)).key(0.78, lf=(0.07, -0.42, 0, 4, 10))
    k(0.42, rf=(0.07, 0.12, 0, 6, 28)).key(0.60, rf=(0.07, 0.14, 0, 34, 24)).key(0.76, rf=(0.07, 0.12, 0.04, 40, 22))
    k(1.44, lf=(0.09, -0.32, 0, 0, 10), rf=(0.09, 0.20, 0, 10, 28)).key(1.74, lf=(0.09, -0.32, 0, 0, 10), rf=(0.09, 0.20, 0, 8, 28)).key(1.92, lf=(0.07, -0.22, 0.04, 6, 12)).home(2.06, "lf").home(2.12, "rf")
    s.home(L, *[c for c in BASE if c != "root"])

    def steps(c, t):
        q = smooth((t - 0.76) / 0.10) * (1 - smooth((t - 1.32) / 0.10))
        ph = c["root"][3] / 180
        hop = lambda x: max(0.0, math.sin(TAU * x))
        g = lambda a, b: tuple(x + (y - x) * q for x, y in zip(a, b))
        c["lf"] = g(c["lf"], (0.0, -0.06, 0.05 * hop(ph), 26, 8))
        c["rf"] = g(c["rf"], (0.06, 0.10, 0.09 * hop(ph + 0.5), 34, 22))
        return c
    return F.scored("FeatherCut", s, extra=steps)


ORDER = [(sd, i) for i in reversed(range(QUILLS)) for sd in ("Left", "Right")]   # the long ones first
SPOT = V((-0.25, -2.65, 0.0))        # where the enemy stands
reach_of = lambda i: (HILT + BLADE_L[i]) * K


def planted(sd, i, at, lean, deep=0.16):
    """Sword i stuck in the ground at `at`; lean = where its hilt leans to."""
    d = V((-lean[0], -lean[1], -1)).normalized()
    return V((at[0], at[1], 0)) - d * (reach_of(i) - deep), sword_turn(sd, i, d, (0.5 * lean[1] + 0.2, -1, 0))


def homeward(pos, q, home, u, side=0.5, high=0.8):
    """Back into the wing on an arc."""
    hp, hq = home
    e = smooth(u)
    b = math.sin(math.pi * e)
    return pos.lerp(hp, e) + V((side * b, 0.15 * b, high * b)), q.slerp(hq, smooth(clamp(u * 1.25, 0, 1)))


FIRE0, FIRE_GAP = 1.16, 0.066
RAIN = []
_r = random.Random(12)
for _n in range(14):
    _a, _d = 2.4 * _n + 0.4, 0.22 + 0.62 * math.sqrt((_n + 0.5) / 14)
    RAIN.append(V((SPOT.x + _d * math.cos(_a), SPOT.y + 0.75 * _d * math.sin(_a), 0)))


def sword_rain():
    """II. Schwertregen: the wings empty themselves, one blade after the other."""
    L = 3.6
    s = action("SwordRain", L, lag={})
    k = s.key
    k(0.26, hips=(-0.01, 0.03, -0.10), hipr=(8, 0, 12), spine=(5, 0, 0), chest=(4, 0, -4), look=(0, 8, 0), at=(-0.44, -0.30, -0.02), blade=(-40, -44), lh=(0.40, -0.26, 0.02), lfin=(10, -30), lpalm=(-60, -10), **wings(0.30, -4, 0))
    k(0.62, hips=(-0.01, 0.0, 0.0), hipr=(-4, 0, 8), spine=(-5, 0, 0), chest=(-9, 0, -4), look=(-4, -12, 0), at=(-0.36, -0.22, 0.92), blade=(-60, 84), polr=(-0.9, 0.1, -0.1), lh=(0.54, -0.18, 0.18), lfin=(50, -4), lpalm=(-20, 40), lhand=(0.3, 0), **wings(1.0, 8, 12, 0.4))
    k(0.96, hips=(-0.02, 0.05, -0.02), hipr=(-6, 0, 2), spine=(-6, 0, -4), chest=(-10, 0, -9), look=(0, -4, 0), at=(-0.38, -0.08, 0.98), blade=(-120, 76), lh=(0.40, -0.46, 0.30), lfin=(10, 30), lpalm=(-10, -40), **wings(1.0, 12, 16, 0.6))
    # the command
    k(1.12, hips=(0.0, -0.10, -0.12), hipr=(7, 0, 4), spine=(6, 0, 2), chest=(7, 0, 0), look=(0, 4, 0), at=(-0.20, -0.74, 0.50), blade=(2, 8), polr=(-0.8, 0.2, -0.5), lh=(0.46, -0.02, 0.14), lfin=(70, -10), lpalm=(-50, 0), **wings(0.96, -8, 6, 0.2))
    k(1.22, at=(-0.20, -0.76, 0.44), blade=(4, -4))
    k(2.05, hips=(0.0, -0.10, -0.12), hipr=(8, 0, 2), spine=(6, 0, 0), chest=(6, 0, -2), look=(0, 5, 0), at=(-0.21, -0.75, 0.44), blade=(4, -2), lh=(0.48, 0.0, 0.16), **wings(0.96, -4, 8, 0.2))
    # calls them back
    k(2.46, hips=(-0.01, 0.02, -0.08), hipr=(1, 0, 10), spine=(-1, 0, 0), chest=(-4, 0, -2), look=(0, 4, 0), at=(-0.44, -0.28, 0.42), blade=(-54, 46), lh=(0.52, -0.22, 0.22), lfin=(40, 0), lpalm=(-20, 40), **wings(1.0, 10, 12, 0.3))
    k(3.02, hips=(-0.02, 0.02, -0.05), hipr=(0, 0, 10), spine=(-1, 0, -2), chest=(-4, 0, -4), at=(-0.45, -0.22, 0.20), blade=(-44, -10), **wings(0.86, 12, 6))
    k(0.92, lf=(0.05, -0.12, 0, 0, 14)).key(1.02, lf=(0.06, -0.26, 0.05, -8, 10)).key(1.12, lf=(0.06, -0.36, 0, 0, 8)).key(2.18, lf=(0.06, -0.36, 0, 0, 8)).key(2.34, lf=(0.05, -0.22, 0.05, 6, 12)).home(2.5, "lf")
    k(1.12, rf=(0.07, 0.13, 0, 16, 28)).key(2.1, rf=(0.07, 0.13, 0, 16, 28)).home(2.4, "rf")
    s.home()

    def at(c, t):
        kick = sum(math.exp(-(t - f) * 15) * smooth((t - f) / 0.02) for f in (FIRE0 + FIRE_GAP * n for n in range(14)) if t > f)
        c = add(c, chest=(-1.0 * kick, 0, 0), wl=(0, 2.0 * kick, 1.2 * kick, 0), wr=(0, 2.0 * kick, 1.2 * kick, 0))

        def each(sd, i, hp, hq):
            n = ORDER.index((sd, i))
            fire = FIRE0 + FIRE_GAP * n
            out0 = 0.50 + 0.022 * n
            if t < out0:
                return None
            aim_at = RAIN[n]
            a = rad(-80 + 160 * (0.5 + (n // 2 + 0.5) / 14 * (1 if sd == "Left" else -1)))
            ready = V((2.05 * math.sin(a), 0.30, 1.62 + 1.75 * math.cos(a)))
            d = (aim_at - ready).normalized()
            end = aim_at - d * (reach_of(i) - 0.20)
            q1 = turn(d, 540 * smooth((t - fire) / 0.2) if t > fire else 0) @ sword_turn(sd, i, d, (0, 0.2, 1))
            u = smooth((t - out0) / 0.44)
            back = 2.42 + 0.026 * n
            if t < fire:
                pos = hp.lerp(ready, u) + V((0, 0.0, 0.25 * math.sin(math.pi * u)))
                pull = smooth((t - fire + 0.14) / 0.14) * 0.22
                return pos - d * pull, hq.slerp(q1, u), 1
            if t < back:
                w = clamp((t - fire) / 0.13, 0, 1)
                pos = ready.lerp(end, w)
                q = q1
                if w >= 1:   # it quivers
                    z_ = t - fire - 0.13
                    q = turn((1, 0.3, 0), 5 * math.exp(-z_ * 9) * math.sin(z_ * 75)) @ q
                return pos, q, 1
            w = clamp((t - back) / 0.52, 0, 1)
            if w >= 1:
                return None
            pos, q = homeward(end, q1, (hp, hq), w, 0.55 if sd == "Left" else -0.55, 0.9)
            return pos, q, 1
        c["each"] = each
        return c
    return F.scored("SwordRain", s, follow=False, extra=at)


RING_R = 1.42
FALL0, FALL_GAP = 0.98, 0.05
STAND = V((0.0, -0.44, 0.93))       # her right fist when the sword is planted before her
on_pommel = dict(rh=(-0.035, -0.44, 0.165), rfin=(48, -14), rpalm=(0, -86), rhand=(0.15, 0.35), lh=(0.03, -0.455, 0.215), lfin=(-46, -16), lpalm=(0, -84), lhand=(0.15, 0.35))


def plant(s, t0, t1):
    """Her sword stands in the ground from t0 to t1, both hands rest on its pommel."""
    k = s.key
    at = tuple(STAND - F.pelvis)
    for t in (0.0, t1 + 0.1):
        k(t, wat=tuple(STAND), wblade=(0, -90), wedge=90)
    k(t0 - 0.04, world=0).key(t0, world=1, at=at, blade=(0, -90), edge=90, polr=(-0.9, 0.1, 0.3))
    k(t0 + 0.06, at=at, blade=(0, -90), edge=90, hold=1, world=1).key(t0 + 0.26, hold=0, at=at, blade=(0, -90), edge=90)
    k(t1 - 0.22, hold=0, at=at, blade=(0, -90), edge=90).key(t1, hold=1, world=1, at=at, blade=(0, -90), edge=90, polr=(-0.9, 0.1, 0.3))
    k(t0 + 0.02, rh=(-0.10, -0.42, 0.10), rfin=(40, -20), rpalm=(20, -70), rhand=(0, 0.6)).key(t0 + 0.30, **on_pommel).key(t1 - 0.26, **on_pommel).key(t1, rh=(-0.10, -0.42, 0.06), rfin=(40, -20), rpalm=(20, -70), rhand=(0, 0.6))


def honor_guard():
    """III. Ehrenwache: her sword before her, the swords of the fallen in a ring around her."""
    L = 3.9
    s = action("HonorGuard", L, lag={})
    k = s.key
    k(0.30, hips=(0.0, 0.02, 0.0), hipr=(-3, 0, 4), spine=(-3, 0, 0), chest=(-7, 0, -2), look=(0, -6, 0), at=(-0.18, -0.36, 0.66), blade=(-30, 60), edge=20, polr=(-0.9, 0.2, 0.1), lh=(0.40, -0.34, 0.16), lfin=(0, 10), lpalm=(-60, 0), **wings(0.7, 6, 10))
    k(0.46, at=(-0.06, -0.44, 0.50), blade=(-10, -50), edge=80)
    plant(s, 0.62, 3.06)
    k(0.62, hips=(0.0, -0.05, -0.17), hipr=(10, 0, 0), spine=(7, 0, 0), chest=(8, 0, 0), look=(0, 14, 0), **wings(1.0, 4, -10))
    k(0.92, hips=(0.0, 0.0, -0.05), hipr=(1, 0, 0), spine=(0, 0, 0), chest=(-3, 0, 0), look=(0, 2, 0), **wings(1.0, 8, 24, 0.5))
    k(1.70, hips=(0.0, 0.0, -0.04), hipr=(0, 0, 0), spine=(-1, 0, 0), chest=(-4, 0, 0), look=(0, 3, 0), **wings(0.85, -26, 8, 0.2))
    k(2.55, hips=(0.0, 0.0, -0.04), hipr=(0, 0, 0), spine=(-1, 0, 0), chest=(-4.5, 0, 0), look=(0, 3, 0), **wings(0.88, -28, 10, 0.2))
    k(3.02, hips=(0.0, -0.02, -0.07), hipr=(3, 0, 2), spine=(2, 0, 0), chest=(0, 0, 0), look=(0, 5, 0), **wings(1.0, 8, 12, 0.3))
    k(3.34, at=(-0.24, -0.42, 0.24), blade=(-20, -30), edge=40, world=0, hips=(-0.01, 0.0, -0.05), lh=(0.38, -0.30, 0.10), lfin=(0, -20), lpalm=(-60, 0), **wings(0.6, 12, 4))
    k(0.36, lf=(0.05, -0.12, 0, 0, 14)).key(0.48, lf=(0.09, -0.06, 0.05, 6, 18)).key(0.60, lf=(0.11, 0.0, 0, 0, 20)).key(3.10, lf=(0.11, 0.0, 0, 0, 20)).key(3.26, lf=(0.08, -0.07, 0.04, 6, 16)).home(3.42, "lf")
    k(0.30, rf=(0.07, 0.10, 0, 0, 26)).key(0.44, rf=(0.10, 0.05, 0.05, 10, 24)).key(0.56, rf=(0.11, 0.02, 0, 0, 22)).key(3.24, rf=(0.11, 0.02, 0, 0, 22)).key(3.38, rf=(0.09, 0.07, 0.04, 8, 24)).home(3.52, "rf")
    s.home()

    def at(c, t):
        def each(sd, i, hp, hq):
            n = ORDER.index((sd, i))
            m = n // 2 if sd == "Left" else 13 - n // 2       # around the circle, both halves at once
            a = TAU * (m + 0.5) / 14
            g = V((RING_R * math.sin(a), -RING_R * math.cos(a), 0))
            pos1, q1 = planted(sd, i, g, (0.10 * math.sin(a), -0.10 * math.cos(a)), 0.18)
            q1 = euler(z=math.degrees(a)) @ sword_turn(sd, i, (0, 0.10, -1), (0, -1, 0))
            pos1 = g - (q1 @ mir(way(FAN[i][2]), 1 if sd == "Left" else -1)) * (reach_of(i) - 0.18)
            hit_ = FALL0 + FALL_GAP * (n // 2 * 2)
            t0 = hit_ - 0.50
            back = 2.78 + 0.03 * n
            if t < t0:
                return None
            over = pos1 + V((0, 0, 1.15))
            if t < hit_:
                u = clamp((t - t0) / 0.36, 0, 1)
                pos = hp.lerp(over, smooth(u)) + V((0.5 * g.x * math.sin(math.pi * u) * 0.4, 0, 0.35 * math.sin(math.pi * u)))
                w = clamp((t - hit_ + 0.13) / 0.13, 0, 1) ** 2
                return pos.lerp(pos1, w), hq.slerp(q1, smooth(clamp(u * 1.2, 0, 1))), 1
            if t < back:
                z_ = t - hit_
                return pos1, turn((math.cos(a), math.sin(a), 0), 4 * math.exp(-z_ * 9) * math.sin(z_ * 70)) @ q1, 1
            w = clamp((t - back) / 0.55, 0, 1)
            if w >= 1:
                return None
            pos, q = homeward(pos1, q1, (hp, hq), w, 0.0, 0.7)
            return pos, q, 1
        c["each"] = each
        return c
    return F.scored("HonorGuard", s, follow=False, extra=at)


ABOVE = V((-0.55, -2.75, 0.0))
GREAT_SIZE = 1.12
MERGE, IMPACT, BREAK = 2.86, 4.10, 4.96


def thousand_swords():
    """IV. Das Schwert der Tausend: all of them become one, and it falls."""
    L = 6.4
    s = action("ThousandSwords", L, lag={})
    k = s.key
    high = dict(polr=(-0.8, -0.2, 0.2), poll=(0.8, -0.3, 0.1))
    k(0.40, hips=(0, 0.02, -0.27), hipr=(20, 0, 4), spine=(10, 0, 0), chest=(8, 0, -3), look=(0, 4, 0), at=(-0.42, -0.32, -0.04), blade=(-44, -30), lh=(0.42, -0.30, -0.02), lfin=(10, -40), lpalm=(-60, -20), lhand=(0.1, 0.5), **wings(0.86, 8, 40, 0.4))
    k(0.44, root=(0, 0, 0, 0), rest=True).key(0.74, root=(0, 0, 0.50, 0)).key(1.10, root=(0, 0, 0.66, 0)).key(1.50, root=(0, 0, 1.02, 0)).key(2.00, root=(0, 0, 1.10, 0)).key(2.70, root=(0, 0, 1.18, 0)).key(3.40, root=(0, 0, 1.24, 0)).key(3.84, root=(0, 0, 1.28, 0)).key(4.10, root=(0, -0.05, 0.62, 0)).key(4.30, root=(0, -0.06, 0.02, 0)).key(4.34, root=(0, -0.06, 0, 0), rest=True).key(5.7, root=(0, 0, 0, 0))
    k(0.70, hips=(0, 0, 0), hipr=(-6, 0, 3), spine=(-6, 0, 0), chest=(-9, 0, 0), look=(0, -6, 0), at=(-0.56, -0.20, 0.10), blade=(-60, -24), lh=(0.56, -0.20, 0.10), lfin=(50, -20), lpalm=(-20, 40), lhand=(0.3, 0), **wings(1.0, -10, -38, 0.4))
    k(1.12, **wings(0.94, 10, 34, 0.4)).key(1.42, **wings(1.0, -8, -30, 0.4))
    # arms open: the swords leave
    k(1.40, hips=(0, 0, 0), hipr=(-8, 0, 2), spine=(-8, 0, 0), chest=(-13, 0, 0), look=(0, -18, 0), at=(-0.62, -0.14, 0.40), blade=(-84, 6), lh=(0.62, -0.14, 0.42), lfin=(76, 20), lpalm=(-10, 60), lhand=(0.6, 0))
    k(1.95, **wings(1.0, 10, 22, 0.4)).key(2.40, **wings(1.0, 0, -8, 0.4))
    k(2.20, hips=(0, 0, 0), hipr=(-8, 0, 0), spine=(-8, 0, 0), chest=(-13, 0, -2), look=(-6, -24, 0), at=(-0.54, -0.20, 0.70), blade=(-70, 40), lh=(0.46, -0.44, 0.74), lfin=(10, 56), lpalm=(0, -10), lhand=(0.7, 0))
    # she takes hold of it
    k(2.86, hips=(0, 0, 0), hipr=(-10, 0, -4), spine=(-9, 0, -3), chest=(-13, 0, -6), look=(-6, -26, 0), at=(-0.28, -0.20, 1.00), blade=(-30, 82), lh=(0.34, -0.40, 0.90), lfin=(0, 76), lpalm=(0, 0), lhand=(0.5, 0), both=0, **wings(1.0, 14, 26, 0.6), **high)
    k(3.02, both=0).key(3.26, both=1)
    k(3.40, hips=(0, 0.02, 0), hipr=(-13, 0, -6), spine=(-11, 0, -5), chest=(-15, 0, -8), look=(-4, -14, 0), at=(-0.13, -0.08, 1.02), blade=(-10, 112), gap=-0.12, **wings(1.0, 20, 20, 0.6), **high)
    k(3.80, hips=(0, 0.03, 0), hipr=(-15, 0, -7), spine=(-12, 0, -5), chest=(-16, 0, -8), look=(-4, 0, 0), at=(-0.13, 0.0, 1.01), blade=(-8, 128), **wings(1.0, 24, 30, 0.6), **high)
    k(3.94, hips=(0, -0.02, -0.02), hipr=(4, 0, 0), spine=(3, 0, 0), chest=(3, 0, -2), look=(-2, 16, 0), at=(-0.08, -0.52, 0.86), blade=(-4, 62), **wings(1.0, -6, -20, 0.2), polr=(-0.8, 0.0, -0.3), poll=(0.8, 0.0, -0.3))
    k(4.06, hips=(0, -0.06, -0.10), hipr=(24, 0, 4), spine=(15, 0, 3), chest=(15, 0, 2), look=(0, 14, 0), at=(-0.02, -0.66, 0.26), blade=(2, -14), **wings(0.95, -14, -30, 0), polr=(-0.8, 0.1, -0.5), poll=(0.8, 0.1, -0.5))
    k(4.34, hips=(0, -0.05, -0.40), hipr=(24, 0, 6), spine=(14, 0, 3), chest=(14, 0, 2), look=(0, 6, 0), at=(-0.08, -0.62, 0.20), blade=(-6, -10), **wings(0.80, -10, -6, 0))
    k(4.48, hips=(0, -0.05, -0.48), hipr=(27, 0, 6), spine=(16, 0, 3), chest=(16, 0, 2), look=(0, 8, 0), at=(-0.10, -0.62, 0.15), blade=(-8, -8), **wings(0.68, -20, -14, 0))
    k(4.96, hips=(0, -0.04, -0.45), hipr=(20, 0, 6), spine=(12, 0, 2), chest=(11, 0, 0), look=(0, 0, 0), at=(-0.14, -0.60, 0.17), blade=(-12, -6), **wings(0.80, -6, 2, 0.2))
    k(4.90, both=1, gap=-0.12).key(5.20, both=0)
    k(5.40, hips=(-0.01, -0.02, -0.20), hipr=(8, 0, 9), spine=(5, 0, 0), chest=(4, 0, -2), look=(0, 3, 0), at=(-0.40, -0.40, 0.14), blade=(-44, -16), lh=(0.42, -0.30, 0.08), lfin=(10, -20), lpalm=(-50, 10), **wings(0.96, 8, 14, 0.3))
    k(5.86, **wings(0.55, 14, 6))
    # legs
    k(0.40, lf=(0.05, -0.12, 0, 0, 14), rf=(0.07, 0.10, 0, 6, 26)).key(0.58, lf=(0.02, -0.06, 0, 50, 8), rf=(0.04, 0.10, 0, 54, 14))
    k(0.92, lf=(0.0, 0.06, 0.05, 54, 5), rf=(0.0, 0.24, 0.15, 66, 8)).key(2.2, lf=(0.0, 0.08, 0.03, 56, 5), rf=(0.0, 0.30, 0.20, 72, 8)).key(3.80, lf=(0.01, 0.16, 0.10, 62, 6), rf=(0.01, 0.42, 0.30, 82, 10))
    k(4.08, lf=(0.05, -0.24, 0.14, 4, 8), rf=(0.05, 0.34, 0.08, 40, 12)).key(4.30, lf=(0.07, -0.38, 0, 0, 8), rf=(0.05, 0.42, 0, 50, 10)).key(4.48, lf=(0.07, -0.38, 0, 0, 8), rf=(0.05, 0.42, 0, 58, 10)).key(5.06, lf=(0.07, -0.38, 0, 0, 8), rf=(0.05, 0.42, 0, 56, 10))
    k(5.36, rf=(0.08, 0.24, 0.05, 28, 20)).key(5.58, rf=(0.07, 0.10, 0, 0, 26)).key(5.42, lf=(0.07, -0.38, 0, 0, 8)).key(5.60, lf=(0.06, -0.24, 0.05, 6, 11)).key(5.78, lf=(0.05, -0.12, 0, 0, 14))
    k(2.2, halo=(0, 1)).key(3.0, halo=(0, 1.35)).key(4.2, halo=(0, 1.35)).key(5.4, halo=(0, 1))
    s.home()
    tip = 3.06 * GREAT_SIZE

    def great(t):
        x, y = ABOVE.x, ABOVE.y
        if t < MERGE - 0.16 or t > BREAK + 0.12:
            return (0, 0, 1.2, 0, 0, 0)
        grow = back_out(clamp((t - MERGE + 0.16) / 0.34, 0, 1), 1.2) * (1 - smooth((t - BREAK) / 0.12))
        hang = tip + 0.95 + 0.18 * smooth((t - MERGE) / 0.4) + 0.55 * smooth((t - 3.45) / 0.40)
        down = clamp((t - 3.90) / (IMPACT - 3.90), 0, 1) ** 2.4
        rest_ = tip - 0.95
        z = hang + (rest_ - hang) * down
        if t > IMPACT:
            z_ = t - IMPACT
            z = rest_ - 0.05 * (1 - math.exp(-z_ * 14))
        tilt = 0 if t < IMPACT else 1.6 * math.exp(-(t - IMPACT) * 6) * math.sin((t - IMPACT) * 46)
        spin = 22 + 200 * (1 - smooth((t - MERGE + 0.16) / 0.55))
        return (x, y, z, GREAT_SIZE * grow, tilt, spin)

    def at(c, t):
        # she trembles while it hangs over them
        q = smooth((t - 3.3) / 0.2) * (1 - smooth((t - 3.84) / 0.06))
        c = add(c, at=(0.004 * q * math.sin(t * 61), 0, 0.005 * q * math.sin(t * 53)))
        c["great"] = great(t)

        def each(sd, i, hp, hq):
            n = ORDER.index((sd, i))
            t0 = 1.12 + 0.042 * n
            if t < t0:
                return None
            back = BREAK + 0.02 + 0.026 * n
            zc = tip + 0.95
            if t < MERGE + 0.02:
                u = clamp((t - t0) / (MERGE - 0.10 - t0), 0, 1)
                # around the place where they will meet, ever closer, points down
                a = TAU * n / 14 + rad(520) * u ** 1.6
                r = 1.75 * (1 - smooth((u - 0.45) / 0.55)) + 0.10 + 0.12 * (n % 3)
                lay_ = (n % 5) / 4
                g = V((ABOVE.x + r * math.sin(a), ABOVE.y - r * math.cos(a), zc - 0.6 - 2.0 * lay_ * smooth((u - 0.3) / 0.6) + reach_of(i) * 0.5))
                e = smooth(clamp(u / 0.42, 0, 1))
                d = V((-0.45 * math.sin(a) * (1 - u), 0.45 * math.cos(a) * (1 - u), -1))
                q1 = sword_turn(sd, i, d, (math.sin(a), -math.cos(a), 0))
                pos = hp.lerp(g, e) + V((0, 0, 0.9 * math.sin(math.pi * e)))
                return pos, hq.slerp(q1, e), 1 - smooth((t - MERGE + 0.10) / 0.12)
            if t < back:
                return V((ABOVE.x, ABOVE.y, 1.6)), hq, 0.001
            w = clamp((t - back) / 0.62, 0, 1)
            if w >= 1:
                return None
            a = TAU * n / 14 + 0.6
            p0 = V((ABOVE.x + 0.12 * math.sin(a), ABOVE.y, 0.5 + 0.22 * n))
            q0 = sword_turn(sd, i, (math.sin(a), 0.1, 0.5 + 0.5 * math.cos(a)), (0, -1, 0))
            burst = V((1.3 * math.sin(a), -0.35 * math.cos(a), 0.7)) * math.sin(math.pi * min(w * 1.25, 1)) * 0.8
            e = smooth(clamp((w - 0.12) / 0.88, 0, 1))
            return p0.lerp(hp, e) + burst, q0.slerp(hq, e), smooth(w / 0.12)
        c["each"] = each
        return c
    lift_wind = lambda t: 5.0 * smooth((t - 3.95) / 0.1) * (1 - smooth((t - 4.35) / 0.1)) + 1.6 * smooth((t - 0.6) / 0.3) * (1 - smooth((t - 3.8) / 0.2))
    return F.scored("ThousandSwords", s, extra=at, follow=False, wind=lambda t: (0, 2.0, lift_wind(t)))


def hit():
    s = action("Hit", 0.95, lag={})
    k = s.key
    k(0.07, hips=(0.03, 0.11, -0.05), hipr=(-10, 5, 20), spine=(-10, 4, 6), chest=(-13, 5, 8), look=(22, -12, 9), at=(-0.46, -0.10, 0.12), blade=(-52, -34), lh=(0.48, -0.22, 0.24), lfin=(30, 14), lpalm=(-20, 10), lhand=(0.7, 0), wl=(0.34, 26, 14, 0.6), wr=(0.28, 20, 10, 0.6))
    k(0.18, hips=(0.03, 0.15, -0.09), hipr=(-7, 5, 23), spine=(-7, 4, 8), chest=(-9, 5, 9), look=(17, -2, 7), at=(-0.47, -0.06, 0.10), blade=(-52, -38), lh=(0.50, -0.12, 0.22), wl=(0.50, 14, 6, 0.4), wr=(0.46, 8, 4, 0.4))
    k(0.46, hips=(0.0, 0.05, -0.08), hipr=(4, 0, 12), spine=(5, 0, -4), chest=(5, 0, -5), look=(2, 5, 0), at=(-0.44, -0.24, 0.04), blade=(-36, -46), lh=(0.42, -0.26, 0.08), lfin=(16, -20), lpalm=(-50, 10), lhand=(0.3, 0.3), wl=(0.22, 8, -2, 0), wr=(0.22, 8, -2, 0))
    k(0.03, rf=(0.07, 0.10, 0, 0, 26)).key(0.12, rf=(0.07, 0.24, 0.05, 10, 28)).key(0.20, rf=(0.07, 0.32, 0, 4, 30)).key(0.50, rf=(0.07, 0.32, 0, 8, 30)).key(0.62, rf=(0.07, 0.20, 0.05, 14, 28)).home(0.76, "rf")
    k(0.10, lf=(0.05, -0.12, 0, -10, 14)).key(0.26, lf=(0.05, -0.12, 0, 0, 14))
    s.home()
    return F.scored("Hit", s, follow=False)


def victory():
    """Sword to the sky, wings wide open, and all the blades ring."""
    L = 3.8
    s = action("Victory", L, lag={})
    k = s.key
    k(0.34, hips=(-0.01, 0.02, -0.13), hipr=(12, 0, 12), spine=(7, 0, 0), chest=(6, 0, 0), look=(0, 14, 0), at=(-0.36, -0.36, -0.02), blade=(-30, -40), lh=(0.32, -0.34, 0.0), lfin=(-10, -30), lpalm=(-80, 0), lhand=(0.2, 0.7), **wings(0.10, -18, -6))
    k(0.84, hips=(-0.01, 0.0, 0.0), hipr=(-4, 0, 8), spine=(-6, 0, 0), chest=(-11, 0, -4), look=(-8, -20, 0), at=(-0.36, -0.18, 1.00), blade=(-80, 80), polr=(-0.9, 0.1, -0.1), lh=(0.54, -0.16, 0.16), lfin=(50, -10), lpalm=(-20, 40), lhand=(0.4, 0), **wings(1.0, 10, 16, 1.0))
    k(1.04, at=(-0.36, -0.18, 1.02), blade=(-80, 84), **wings(0.98, 8, 10, 0.6))
    k(2.40, hips=(-0.01, 0.0, 0.0), hipr=(-5, 0, 8), spine=(-6, 0, 0), chest=(-12, 0, -4), look=(4, -22, 0), at=(-0.36, -0.16, 1.02), blade=(-80, 86), polr=(-0.9, 0.1, -0.1), lh=(0.56, -0.14, 0.20), lfin=(50, -4), lpalm=(-20, 44), lhand=(0.4, 0), **wings(1.0, 10, 14, 0.8))
    k(2.95, at=(-0.45, -0.30, 0.34), blade=(-50, 30), hips=(-0.015, 0.0, -0.02), chest=(-6, 0, -5), look=(0, 2, 0), polr=(-0.8, 0.6, -0.3), **wings(0.6, 14, 8, 0.2))
    k(0.8, halo=(0, 1)).key(1.15, halo=(0, 1.3)).key(2.4, halo=(0, 1.3)).key(3.0, halo=(0, 1))
    s.home()

    def ring_(c, t):
        q = smooth((t - 0.9) / 0.1) * math.exp(-max(t - 1.0, 0) * 1.3)
        c["wl"], c["wr"] = (add(c, wl=(0, 0, 0, 1.1 * q * math.sin(t * 58)))["wl"], add(c, wr=(0, 0, 0, 1.1 * q * math.sin(t * 58 + 1.5)))["wr"])
        return c
    return F.scored("Victory", s, follow=False, extra=ring_)


def death():
    """She kneels down behind her sword. The wings lose their blades one by one; they stand around
    her like graves, and the light in her breast goes out."""
    L = 5.0
    s = action("Death", L, lag={})
    k = s.key
    fist = V((-0.12, -0.52, 0.94))
    fa = tuple(fist - F.pelvis)
    k(0.10, hips=(0.03, 0.12, -0.07), hipr=(-12, 4, 18), spine=(-12, 4, 6), chest=(-15, 5, 8), look=(20, -16, 9), at=(-0.44, -0.14, 0.20), blade=(-50, -30), lh=(0.48, -0.16, 0.30), lfin=(30, 30), lpalm=(-40, 30), lhand=(0.8, 0), wl=(0.42, 24, 16, 0.6), wr=(0.36, 20, 12, 0.6))
    k(0.42, hips=(0.0, 0.08, -0.12), hipr=(2, 0, 8), spine=(4, 0, -2), chest=(4, 0, -4), look=(4, 16, 4), at=(-0.22, -0.46, 0.14), blade=(-10, -50), edge=60, lh=(0.12, -0.30, 0.38), lfin=(-78, 20), lpalm=(-180, 0), lhand=(0.4, 0.2), **wings(0.58, 6, 2))
    k(0.62, world=0).key(0.66, world=1, at=fa, blade=(0, -90), edge=90, polr=(-0.9, 0.3, 0.0))
    k(0.76, hips=(0.0, 0.02, -0.30), hipr=(9, 0, 6), spine=(12, 0, -2), chest=(13, 0, -3), look=(2, 24, 5), **wings(0.66, 4, -4))
    k(1.20, hips=(0.0, 0.04, -0.52), hipr=(5, 0, 5), spine=(11, 0, -2), chest=(13, 0, -4), look=(2, 22, 5), lh=(0.11, -0.32, 0.37), lfin=(-78, 20), lpalm=(-180, 0))
    k(1.34, hips=(0.0, 0.03, -0.49), hipr=(7, 0, 5), spine=(14, 0, -2), chest=(17, 0, -4), look=(2, 30, 5), **wings(0.60, 2, -10))
    # one last look up to the blades
    k(1.95, hips=(0.0, 0.03, -0.50), hipr=(3, 0, 5), spine=(4, 0, -2), chest=(2, 0, -3), look=(10, -8, 4), lh=(0.12, -0.32, 0.36), **wings(0.62, 4, -4))
    k(2.45, hips=(0.0, 0.03, -0.50), hipr=(3, 0, 5), spine=(5, 0, -2), chest=(3, 0, -3), look=(8, -2, 4), lh=(0.13, -0.33, 0.33))
    k(3.10, hips=(0.0, 0.03, -0.515), hipr=(8, 0, 5), spine=(17, 0, 0), chest=(20, 0, -1), look=(2, 48, 8), lh=(0.24, -0.36, 0.06), lfin=(-26, -30), lpalm=(-70, -60), lhand=(0.1, 0.2), **wings(0.30, 14, -26))
    k(3.60, hips=(0.0, 0.02, -0.53), hipr=(10, 0, 5), spine=(21, 0, 1), chest=(24, 0, 0), look=(-2, 62, 10), lh=(0.25, -0.40, -0.10), lfin=(-20, -34), lpalm=(-60, -60), **wings(0.20, 26, -34, -0.3))
    k(3.85, hips=(0.0, 0.02, -0.525), spine=(20, 0, 1), chest=(23, 0, 0), look=(-2, 60, 10), lh=(0.25, -0.40, -0.09), rest=True, **wings(0.21, 25, -32, -0.3))
    k(0.10, rf=(0.07, 0.10, 0, 0, 26)).key(0.24, rf=(0.07, 0.24, 0.05, 14, 24)).key(0.38, rf=(0.06, 0.30, 0, 14, 22)).key(0.84, rf=(0.05, 0.36, 0, 54, 14)).key(1.20, rf=(0.04, 0.44, 0.0, 86, 10), rest=True)
    k(0.46, lf=(0.05, -0.12, 0, 0, 14)).key(0.80, lf=(0.05, 0.10, 0.02, 42, 14)).key(1.20, lf=(0.04, 0.42, 0, 86, 10), rest=True)
    k(2.5, glow=1).key(3.1, glow=0.35).key(3.3, glow=0.6).key(3.7, glow=0.0)
    k(1.4, halo=(0, 1)).key(3.6, halo=(0, 0.96))
    rnd = random.Random(8)
    # who falls when, and where it comes to stand
    seq = {}
    for n, key in enumerate(sorted(SWORDS, key=lambda x: rnd.random())):
        seq[key] = (1.30 + 0.115 * n + rnd.uniform(-0.02, 0.02), V((rnd.uniform(-0.12, 0.12), rnd.uniform(-0.42, 0.10), 0)), (rnd.uniform(-0.30, 0.30), rnd.uniform(-0.22, 0.30)))
    from_ = {}

    def at(c, t):
        def each(sd, i, hp, hq):
            t0, v, lean = seq[sd, i]
            if t < t0:
                shake = smooth((t - t0 + 0.35) / 0.35)
                return hp, turn((0, 1, 0), 1.6 * shake * math.sin(t * 70 + i)) @ hq, 1
            if (sd, i) not in from_:
                from_[sd, i] = (hp.copy(), hq.copy())
            p0, q0 = from_[sd, i]
            x = p0.x * 1.12 + v.x
            y = p0.y + v.y + (0.55 if i % 3 == 0 else -0.25 if i % 3 == 1 else 0.1)
            pos1, q1 = planted(sd, i, (x + (q0 @ mir(way(FAN[i][2]), 1 if sd == "Left" else -1)).x * 0.55, y), lean, 0.14)
            u_ = t - t0
            T_ = 0.46
            w = clamp(u_ / T_, 0, 1)
            pos = p0.lerp(pos1, w)
            pos.z = p0.z + 0.35 * u_ + (pos1.z - p0.z - 0.35 * T_) * w * w
            q = q0.slerp(q1, smooth(w))
            if w >= 1:
                z_ = u_ - T_
                pos, q = pos1, turn((1, 0.4, 0), 5 * math.exp(-z_ * 8) * math.sin(z_ * 64)) @ q1
            return pos, q, 1
        c["each"] = each
        return c
    return F.scored("Death", s, follow=False, extra=at, ground=True, loose=("LeftBlade", "RightBlade", "Halo", "Weapon", "Great", "LeftWing", "RightWing", "LeftQuill", "RightQuill"))


def springs():
    out = []
    th = lambda sd, a, b: (f"{sd}UpLeg", a, b)
    for sd, s in SIDES:
        out.append(Spring([f"{sd}Tasset1"], stiff=0.42, damp=0.52, gravity=0.0, avoid=[th(sd, 0.125, 0.135)], side=(0.3 * s, -1, 0.4), floor=0.015))
        out.append(Spring([f"{sd}Tasset2"], stiff=0.42, damp=0.52, gravity=0.0, avoid=[th(sd, 0.125, 0.135)], side=(s, -0.2, 0.4), floor=0.015))
        out.append(Spring([f"{sd}Skirt{i}" for i in (1, 2, 3, 4)], stiff=0.10, damp=0.72, gravity=0.5, soften=0.9, floor=0.13, lay=True, bend=36, sail=0.6, avoid=[th(sd, 0.135, 0.115), (f"{sd}Leg", 0.11, 0.10)], side=(0, 1, 0.45)))
    out.append(Spring([f"Tabard{i}" for i in (1, 2, 3, 4)], stiff=0.13, damp=0.66, gravity=0.62, soften=0.92, floor=0.08, lay=True, bend=42, sail=0.10, avoid=[th("Left", 0.145, 0.145), th("Right", 0.145, 0.145), ("LeftLeg", 0.14, 0.11), ("RightLeg", 0.14, 0.11)], side=(0, -1, 0.45)))
    out.append(Spring([f"Plume{i}" for i in (1, 2, 3, 4)], stiff=0.08, damp=0.78, gravity=0.35, soften=0.9, floor=0.05, lay=True, bend=38, sail=0.9, behind=("Chest", 0.20)))
    for sd, s in SIDES:
        out.append(Spring([f"{sd}Braid{i}" for i in (1, 2, 3, 4)], stiff=0.16, damp=0.70, gravity=0.45, soften=0.9, bend=40, sail=0.25, avoid=[("Chest", 0.195, 0.185), ("Spine", 0.18, 0.195), (f"{sd}Arm", 0.12, 0.09)], side=(0.1 * s, -1, 0.1)))
    out.append(Spring([f"Mantle{i}" for i in (1, 2, 3)], stiff=0.10, damp=0.72, gravity=0.5, soften=0.9, floor=0.04, lay=True, bend=34, sail=0.7, avoid=[("RightArm", 0.12, 0.11), ("RightUpLeg", 0.16, 0.15)], side=(-0.4, 1, 0.1)))
    return out


def build():
    r = rig()
    ms = meshes(r)
    for m in ms:
        m.scale(K)
    r.scaled(K)
    todo = [idle, walk, charge, retreat, feather_cut, sword_rain, honor_guard, thousand_swords, hit, victory, death]
    if "CLIPS" in os.environ:
        names = os.environ["CLIPS"].lower().split(",")
        todo = [f for f in todo if f.__name__.replace("_", "") in names]
    clips = [apose(), *[f() for f in todo]]
    if "CHECK" in os.environ:
        F.strain(clips, skip=("Weapon", "Great", "LeftBlade", "RightBlade", "LeftQuill", "RightQuill", "LeftWing", "RightWing"))
    return dict(meshes=ms, rig=r, clips=clips, springs=springs(), options=dict(gradient=0.06, whole_facets=True, ao_inset=0.22, ao_floor={"cloth": 0.5, "hair": 0.5}, apart=("Weapon", "Great", "Halo")),
                sheet=[("rest", 0, 0), ("rest", 90, 0), ("rest", 180, 0), ("rest", 32, 8)])
