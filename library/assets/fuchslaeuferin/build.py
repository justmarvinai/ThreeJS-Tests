"""Fuchslaeuferin: a courier in a fox hood. T-pose humanoid, 3.4 heads tall."""
import math
import random

from kit import *

FOX, FOX_D, FOX_L = "#e2702a", "#b84d1c", "#f59a4a"
CREAM, CREAM_D = "#f7e6c8", "#dcc09a"
TIP = "#3a262b"
TEAL, TEAL_D, TEAL_L = "#1f8a8c", "#15606a", "#4fc0b4"
LINEN, LINEN_D = "#e9dcc3", "#c4b192"
LEATHER, LEATHER_D, LEATHER_L = "#7d4a2d", "#54301f", "#a86a40"
TROUSER = "#4b3f57"
SKIN, SKIN_D, BLUSH = "#f7c5a1", "#e09c78", "#f6b195"
HAIR, HAIR_L = "#5b2d2a", "#8a4a38"
STEEL, STEEL_D = "#c9d3dc", "#8794a4"
GOLD = "#e8b04a"
CYAN = "#5ff2e0"

HEAD = V((0, -0.01, 1.20))


def rig():
    r = humanoid(dict(
        hips=(0, 0.01, 0.55), spine=(0, 0.01, 0.66), chest=(0, 0.01, 0.78), neck=(0, 0.01, 0.945), head=(0, 0.0, 1.00), top=(0, 0.0, 1.42),
        shoulder=(0.05, 0.01, 0.89), arm=(0.155, 0.01, 0.885), elbow=(0.355, 0.015, 0.885), wrist=(0.535, 0.01, 0.885), fingers=(0.60, 0.005, 0.885),
        leg=(0.085, 0.01, 0.52), knee=(0.095, 0.0, 0.30), ankle=(0.10, 0.02, 0.095), toe=(0.105, -0.085, 0.03), toeEnd=(0.105, -0.17, 0.03),
    ))
    for sd, s in (("Left", 1), ("Right", -1)):
        r.add(f"{sd}Fingers1", (0.600 * s, 0.0, 0.888), (0.650 * s, 0.0, 0.886), f"{sd}Hand")
        r.add(f"{sd}Fingers2", (0.650 * s, 0.0, 0.886), (0.700 * s, 0.0, 0.882), f"{sd}Fingers1")
        r.add(f"{sd}Thumb", (0.560 * s, -0.035, 0.876), (0.610 * s, -0.085, 0.868), f"{sd}Hand")
        r.add(f"{sd}Eye", (0.068 * s, -0.165, 1.175), (0.068 * s, -0.165, 1.225), "Head")
        r.add(f"{sd}Ear", (0.125 * s, 0.0, 1.40), (0.185 * s, 0.01, 1.63), "Head")
    r.heel_y = 0.10
    r.add("Weapon", (-0.625, 0.0, 0.857), (-0.625, -0.12, 0.857), "RightHand")
    r.add("WeaponTip", (-0.625, -0.62, 0.857), (-0.625, -0.67, 0.857), "Weapon")
    r.chain("Tail", [(0, 0.10, 0.54), (0, 0.22, 0.49), (0, 0.345, 0.51), (0, 0.445, 0.60), (0, 0.50, 0.73), (0, 0.50, 0.90)], "Hips")
    r.chain("ScarfA", [(0.07, 0.115, 0.945), (0.10, 0.155, 0.84), (0.115, 0.17, 0.73), (0.125, 0.175, 0.61), (0.13, 0.175, 0.50)], "Chest")
    r.chain("ScarfB", [(0.02, 0.125, 0.94), (0.02, 0.165, 0.85), (0.02, 0.18, 0.75), (0.02, 0.185, 0.66)], "Chest")
    r.add("Satchel", (-0.15, 0.04, 0.60), (-0.17, 0.04, 0.46), "Hips")
    return r


# ------------------------------------------------------------------ head
def face():
    out = []
    Z = [(1.012, -0.062, 0.046, 0.036), (1.030, -0.048, 0.088, 0.074), (1.070, -0.028, 0.130, 0.120), (1.115, -0.014, 0.156, 0.146), (1.170, -0.006, 0.168, 0.160),
         (1.235, 0.0, 0.172, 0.166), (1.300, 0.004, 0.160, 0.156), (1.360, 0.006, 0.124, 0.122), (1.398, 0.008, 0.062, 0.062)]

    def shape(th):  # flatten the face plane a little
        f = max(-math.sin(th), 0)
        return 1, 1 - 0.09 * f ** 3

    skull = loft([ring((0, y, z), rx, ry, n=16, phase=0.5, shape=shape) for z, y, rx, ry in Z], SKIN, "skin", smooth=True, jit=0.0)
    skull.paint(SKIN_D, where=lambda c, n: n.z < -0.8)
    tree = skull.bvh()
    F = (0, 1, 0)

    def ell(rx, rz, n=10, cx=0, cz=0, top=1.0):
        return [(cx + rx * math.cos(TAU * i / n), cz + rz * math.sin(TAU * i / n) * (top if math.sin(TAU * i / n) > 0 else 1)) for i in range(n)]

    for s, sd in ((1, "Left"), (-1, "Right")):
        # viewer's x runs along +X here because the ray points to +Y
        o = V((0.068 * s, -1, 1.172))
        b = f"{sd}Eye"
        out.append(decal(tree, ell(0.040, 0.046, 12, top=0.86), o, F, lift=0.003, col="#fffaf2", mat="eye", detail=1).bind(b))
        out.append(decal(tree, ell(0.029, 0.039, 12, cx=-0.004 * s, top=0.94), o, F, lift=0.0055, col="#1c7f79", mat="eye", detail=1).bind(b))
        out.append(decal(tree, ell(0.026, 0.020, 10, cx=-0.004 * s, cz=-0.016), o, F, lift=0.0065, col="#46d3b4", mat="eye").bind(b))
        out.append(decal(tree, ell(0.0175, 0.025, 10, cx=-0.004 * s, cz=0.002), o, F, lift=0.0075, col="#1b1622", mat="eye").bind(b))
        out.append(decal(tree, ell(0.0088, 0.0105, 8, cx=0.008, cz=0.017), o, F, lift=0.0095, col="#ffffff", mat="glow").bind(b))
        out.append(decal(tree, ell(0.004, 0.005, 6, cx=-0.012, cz=-0.016), o, F, lift=0.0095, col="#ffffff", mat="glow").bind(b))
        lash = [(-0.038 * s, 0.016), (-0.024 * s, 0.034), (0.002 * s, 0.041), (0.028 * s, 0.036), (0.046 * s, 0.017), (0.057 * s, 0.022)]
        out.append(stroke(tree, lash, 0.018, o, F, lift=0.0105, col="#2b1a20", mat="hair", step=0.012).bind(b))
        out.append(stroke(tree, [(-0.020 * s, -0.046), (0.014 * s, -0.048)], 0.004, o, F, lift=0.005, col=SKIN_D, mat="skin", step=0.012).bind("Head"))
        brow = [(-0.034 * s, 0.064), (0.006 * s, 0.081), (0.048 * s, 0.070)]
        out.append(stroke(tree, brow, 0.017, o, F, lift=0.012, col=HAIR, mat="hair", step=0.015).bind("Head"))
        out.append(decal(tree, ell(0.027, 0.015, 12, cx=0.036 * s, cz=-0.064), o, F, lift=0.0032, col=BLUSH, mat="skin", detail=3).bind("Head"))
        for k in (-1, 0, 1):
            out.append(decal(tree, ell(0.0032, 0.0032, 5, cx=0.034 * s + k * 0.012, cz=-0.060 - (k % 2) * 0.008), o, F, lift=0.0050, col="#c77552", mat="skin").bind("Head"))
    # nose and mouth
    nose = Mesh()
    p = lambda x, z, l=0.0: snap(tree, (x, -1, z), F, l)
    nose.v = [p(0, 1.150), p(-0.017, 1.108), p(0.017, 1.108), p(0, 1.118, 0.030), p(0, 1.098)]
    for f in ((0, 1, 3), (0, 3, 2), (1, 4, 3), (4, 2, 3)):
        nose.add_face(f, mix(SKIN, BLUSH, 0.25), "skin", jit=0.01)
    out.append(nose.bind("Head"))
    out.append(stroke(tree, [(-0.026, 0.004), (-0.012, -0.004), (0.008, -0.004), (0.030, 0.010)], 0.0085, (0, -1, 1.064), F, lift=0.004, col="#8c3b3a", mat="skin", step=0.01).bind("Head"))
    out.append(stroke(tree, [(-0.010, 0), (0.012, 0)], 0.004, (0, -1, 1.050), F, lift=0.003, col=SKIN_D, mat="skin", step=0.01).bind("Head"))
    out.append(skull.bind("Head"))
    neck = loft([ring((0, 0.01, 0.92), 0.062, n=8), ring((0, 0.0, 1.05), 0.058, n=8)], SKIN_D, "skin")
    out.append(neck.bind("Neck"))

    # hair: fringe and side locks pushed out from under the hood
    r = random.Random(3)

    def lock(a, b, c, w, t, col):
        m = tube(bezier(a, b, c, n=6), [(w * 0.75, t * 0.8), (w, t), (w * 0.95, t), (w * 0.75, t * 0.85), (w * 0.42, t * 0.6), (0.001, 0.001)], n=5, col=col, mat="hair", up=(1, 0, 0), jit=0.05)
        return m.bind("Head")

    # hair cap: fills the space between forehead and hood
    cap = loft([ring((0, y, z), rx, ry, n=14, phase=0.5) for z, y, rx, ry in ((1.275, 0.030, 0.178, 0.168), (1.345, 0.020, 0.170, 0.158), (1.405, 0.010, 0.142, 0.138), (1.440, 0.004, 0.092, 0.094), (1.452, 0.0, 0.012, 0.012))], HAIR, "hair", jit=0.05)
    out.append(cap.bind("Head"))
    fr = [(-0.130, 0.030, -0.148, 1.235), (-0.088, 0.036, -0.112, 1.262), (-0.040, 0.040, -0.060, 1.248), (0.010, 0.040, 0.000, 1.262), (0.058, 0.040, 0.066, 1.240), (0.100, 0.036, 0.118, 1.262), (0.138, 0.030, 0.152, 1.232)]
    for i, (x, w, tx, tz) in enumerate(fr):
        y = -0.135 + abs(x) * 0.55
        out.append(lock((x * 0.75, y + 0.03, 1.395), (x * 1.02, y - 0.055, 1.350), (tx, y - 0.030, tz), w, 0.018, mix(HAIR, HAIR_L, 0.55 if i % 2 else 0.15)))
    for s in (1, -1):
        out.append(lock((0.145 * s, -0.070, 1.33), (0.190 * s, -0.120, 1.20), (0.150 * s, -0.120, 1.045), 0.026, 0.020, mix(HAIR, HAIR_L, 0.2)))
        out.append(lock((0.150 * s, -0.045, 1.30), (0.188 * s, -0.085, 1.16), (0.170 * s, -0.095, 1.015), 0.024, 0.018, mix(HAIR, HAIR_L, 0.5)))
    return out


def hood():
    out = []
    n = 18

    def arch(y, w, h, z, slant=0.20, pw=2.15, chin=0.0):
        pts = []
        for i in range(n):
            a = TAU * (i + 0.5) / n - math.pi / 2
            c, s_ = math.cos(a), math.sin(a)
            x = math.copysign(abs(c) ** (2 / pw), c) * w
            zz = math.copysign(abs(s_) ** (2 / pw), s_) * h
            if zz < 0:
                zz *= 0.92
            pts.append(V((x, y - slant * zz, z + zz)))
        return pts

    z = 1.205
    shell = loft([
        arch(-0.105, 0.222, 0.240, z), arch(-0.070, 0.238, 0.252, z), arch(0.00, 0.248, 0.258, z), arch(0.075, 0.240, 0.246, z - 0.004),
        arch(0.145, 0.205, 0.208, z - 0.012), arch(0.200, 0.146, 0.150, z - 0.024), arch(0.238, 0.075, 0.080, z - 0.036), arch(0.262, 0.014, 0.016, z - 0.046),
    ], FOX, "cloth", cap=(False, True), jit=0.05)

    def pattern(c, nn):
        side = abs(c.x)
        if c.z < z - 0.02 and c.y < 0.09 and side > 0.10 + (c.z - z + 0.2) * 0.25:
            return CREAM if c.y < 0.03 else mix(CREAM, FOX_L, 0.35)
        if side < 0.045 and c.z > z:
            return FOX_D
        return mix(FOX, FOX_L, max(nn.z, 0) * 0.55) if nn.z > 0.1 else mix(FOX, FOX_D, 0.25)

    lining = shell.copy().move(0, 0, -z).scale(0.965, 1, 0.965).move(0, -0.004, z)
    lining.paint(dark(FOX_D, 0.62), jit=0.02)
    lining.f = [tuple(reversed(f)) for f in lining.f]
    out.append(lining)
    shell.paint(pattern)
    out.append(shell)
    # fur trim: a fat rolled rim with a zigzag edge
    trim = loft([arch(-0.020, 0.176, 0.196, z), arch(-0.105, 0.174, 0.196, z), arch(-0.142, 0.190, 0.212, z), arch(-0.138, 0.222, 0.242, z), arch(-0.092, 0.240, 0.258, z), arch(-0.066, 0.232, 0.250, z)],
                CREAM, "cloth", cap=(False, False), cols=[dark(FOX_D, 0.55), CREAM_D, CREAM, CREAM, CREAM_D], jit=0.05)
    out.append(trim)
    # fox face on top of the hood: sleepy eyes and a nose on the rim
    st = shell.bvh()
    d = V((0, 0.62, -0.78))
    for s in (1, -1):
        o = V((0.088 * s, -0.045, 1.42)) - d * 0.5
        out.append(stroke(st, [(-0.034 * s, 0.006), (-0.014 * s, -0.012), (0.012 * s, -0.012), (0.036 * s, 0.012)], 0.012, o, d, lift=0.005, col=TIP, mat="hair", step=0.012))
    nose = ico(0.027, 1, TIP, "eye").scale(1.25, 0.85, 0.85).move(0, -0.200, 1.448)
    out.append(nose)
    # ears
    for s, sd in ((1, "Left"), (-1, "Right")):
        base, mid, up = V((0.125 * s, 0.01, 1.385)), V((0.165 * s, 0.005, 1.50)), V((0.198 * s, 0.015, 1.640))
        ax = (up - base).normalized()
        # cupped section: outer edge, border, hollow, border, inner edge, back
        def sec(c, w, t):
            return [c + V((x * w * s, y * t, 0)) for x, y in ((1, 0.25), (0.62, -0.55), (-0.02, 0.20), (-0.64, -0.55), (-1, 0.10), (-0.1, 1.15))]
        rows = [sec(base, 0.082, 0.044), sec(base.lerp(mid, 0.5), 0.082, 0.046), sec(mid, 0.066, 0.040), sec(mid.lerp(up, 0.45), 0.042, 0.027), sec(up, 0.002, 0.002)]
        ear = loft(rows, FOX, "cloth", cap=(True, False), cols=[FOX, FOX, FOX, TIP], jit=0.06)
        inner = loft([[r[k] + V((0, -0.0025, 0)) for k in (1, 2, 3)] for r in (rows[0], rows[1], rows[2], [rows[2][k].lerp(rows[3][k], 0.72).lerp(rows[2][2].lerp(rows[3][2], 0.72), 0.75) for k in range(6)])],
                     "#fbd9b8", "cloth", open_side=True, cols=["#f0bf98", "#fbd9b8", "#fbd9b8"], jit=0.04)
        # wound so that it faces the front
        f0 = inner.f[0]
        if (inner.v[f0[1]] - inner.v[f0[0]]).cross(inner.v[f0[2]] - inner.v[f0[0]]).y > 0:
            inner.f = [tuple(reversed(f)) for f in inner.f]
        for m in (ear, inner):
            m.bind(lambda p, sd=sd: {f"{sd}Ear": smooth((p.z - 1.40) / 0.08), "Head": 1 - smooth((p.z - 1.40) / 0.08)})
        out += [ear, inner]
        # cheek tufts
        for k, (dy, dz, ln, w) in enumerate(((-0.060, 1.135, 0.105, 0.036), (-0.020, 1.120, 0.090, 0.034), (0.020, 1.115, 0.070, 0.030))):
            a = V((0.205 * s, dy, dz))
            out.append(tube([a, a + V((0.034 * s, 0.0, -ln * 0.22)), a + V((0.056 * s, 0.004, -ln * 0.52)), a + V((0.080 * s, 0.006, -ln * 0.86))], [(w, 0.026), (w * 0.86, 0.022), (w * 0.5, 0.013), (0.001, 0.001)], n=5, col=mix(CREAM, CREAM_D, 0.25 * k), mat="cloth", up=(0, 1, 0)))
    for m in out:
        if not any(m.w):
            m.bind("Head")
    return out


# ------------------------------------------------------------------ body
def torso(r):
    out = []
    ch = r.along(["Hips", "Spine", "Chest"], 0.05)

    def skirt(p):
        k = smooth((0.55 - p.z) / 0.16) * 0.55
        side = min(max(p.x / 0.10 * 0.5 + 0.5, 0), 1)
        base = {b: w * (1 - k) for b, w in ch(p).items()}
        base["LeftUpLeg"] = k * side
        base["RightUpLeg"] = k * (1 - side)
        return base

    R = [(0.405, 0.198, 0.160), (0.455, 0.178, 0.142), (0.520, 0.154, 0.122), (0.590, 0.134, 0.106), (0.640, 0.126, 0.100), (0.700, 0.134, 0.106), (0.775, 0.150, 0.114), (0.845, 0.158, 0.114), (0.900, 0.138, 0.100), (0.945, 0.080, 0.074)]
    tunic = loft([ring((0, 0.01, z), rx, ry, n=14, power=2.3, phase=0.5) for z, rx, ry in R], LINEN, "cloth", cap=(False, True), jit=0.03)
    tunic.paint(TEAL, where=lambda c, n: c.z < 0.432)
    tunic.paint(TEAL_L, where=lambda c, n: 0.43 < c.z < 0.458)
    # zigzag hem
    for i in range(14):
        tunic.v[i].z += 0.022 * (1 if i % 2 else -1)
    out.append(tunic.bind(skirt))
    inner = loft([ring((0, 0.01, z), rx, ry, n=14, power=2.3, phase=0.5) for z, rx, ry in ((0.410, 0.185, 0.148), (0.47, 0.150, 0.115), (0.54, 0.10, 0.08))], LINEN_D, "cloth", cap=(False, True))
    inner.f = [tuple(reversed(f)) for f in inner.f]
    out.append(inner.bind(skirt))
    # leather vest with open front
    n = 14
    vest_r = [(0.605, 0.143, 0.114), (0.650, 0.137, 0.110), (0.715, 0.145, 0.116), (0.785, 0.161, 0.124), (0.850, 0.169, 0.124), (0.905, 0.150, 0.112), (0.935, 0.108, 0.094)]
    rows = []
    for z, rx, ry in vest_r:
        gap = 0.20 + 0.16 * (z - 0.60) / 0.3
        rows.append([V((rx * math.cos(a), 0.01 + ry * math.sin(a), z)) for a in [(-math.pi / 2 + gap) + (TAU - 2 * gap) * i / (n - 1) for i in range(n)]])
    vest = loft(rows, LEATHER, "leather", open_side=True, jit=0.05).solidify(-0.014)
    vest.paint(lambda c, nn: LEATHER_L if c.z > 0.90 else (LEATHER_D if c.z < 0.63 else None))
    out.append(vest.bind(ch))
    tb = tunic.bvh()
    for i in range(4):  # lacing
        z = 0.675 + i * 0.05
        for a, b in (((-0.030, 0), (0.030, 0.022)), ((0.030, 0), (-0.030, 0.022))):
            out.append(stroke(tb, [a, b], 0.008, (0, -1, z), (0, 1, 0), lift=0.014, col=LEATHER_D, mat="leather", taper=False, step=0.02).bind(ch))
    # belt, sash and buckle
    belt = loft([ring((0, 0.01, z), rx, ry, n=14, power=2.3, phase=0.5) for z, rx, ry in ((0.572, 0.144, 0.115), (0.576, 0.154, 0.125), (0.618, 0.150, 0.121), (0.622, 0.140, 0.111))], LEATHER_D, "leather", cap=(False, False))
    out.append(belt.bind(ch))
    sash = loft([ring((0, 0.01, z), rx, ry, n=14, power=2.3, phase=0.5) for z, rx, ry in ((0.532, 0.148, 0.118), (0.540, 0.162, 0.132), (0.566, 0.158, 0.128), (0.574, 0.142, 0.112))], TEAL, "cloth", cap=(False, False))
    out.append(sash.bind(ch))
    bk = box(0.062, 0.016, 0.054, GOLD, "gold", bevel=0.006, edge_light=0.2).move(0, -0.120, 0.597)
    bk2 = box(0.036, 0.020, 0.028, LEATHER_D, "leather", bevel=0.003).move(0, -0.121, 0.597)
    out += [bk.bind(ch), bk2.bind(ch)]
    for x in (-0.085, 0.085):
        out.append(cyl(0.007, 0.012, 6, GOLD, "gold").rot(90, 0, math.degrees(x * 4)).move(x, -0.108, 0.597).bind(ch))
    # belt pouch, left hip
    p = box(0.074, 0.052, 0.074, LEATHER, "leather", (0.92, 0.9), 0.010, edge_light=0.15)
    p.join(box(0.080, 0.058, 0.034, LEATHER_L, "leather", bevel=0.008, edge_light=0.15).move(0, -0.002, 0.024), cyl(0.008, 0.012, 6, GOLD, "gold").rot(90).move(0, -0.033, 0.012))
    out.append(p.rot(0, 0, 62).move(0.150, -0.050, 0.555).bind("Hips"))
    # satchel strap across the chest
    path = [(0.105, 0.070, 0.925), (0.112, -0.005, 0.938), (0.085, -0.085, 0.895), (0.020, -0.137, 0.790), (-0.060, -0.140, 0.700), (-0.130, -0.095, 0.625), (-0.172, -0.010, 0.585)]
    out.append(tube(bezier_path(path, 16), [(0.021, 0.007)] * 16, n=4, col=LEATHER_D, mat="leather", up=(0, -1, 0.3), power=4, phase=0.5).bind(ch))
    path = [(0.105, 0.070, 0.925), (0.075, 0.125, 0.860), (0.0, 0.146, 0.760), (-0.090, 0.128, 0.660), (-0.165, 0.050, 0.590)]
    out.append(tube(bezier_path(path, 12), [(0.021, 0.007)] * 12, n=4, col=LEATHER_D, mat="leather", up=(0, 1, 0.3), power=4, phase=0.5).bind(ch))
    out.append(cyl(0.020, 0.012, 8, GOLD, "gold", bevel=0.003).rot(62, 0, 8).move(0.035, -0.150, 0.812).bind("Chest"))
    # satchel with letters
    b = box(0.070, 0.170, 0.130, LEATHER, "leather", (0.86, 0.96), 0.014, edge_light=0.16)
    flap = box(0.026, 0.180, 0.088, LEATHER_L, "leather", (1, 1), 0.009, edge_light=0.16).move(-0.032, 0, 0.026)
    b.join(flap, box(0.012, 0.026, 0.034, GOLD, "gold", bevel=0.004).move(-0.047, 0, -0.012), box(0.074, 0.178, 0.020, LEATHER_D, "leather", bevel=0.006).move(0, 0, 0.064))
    for i, (dy, tilt, c) in enumerate(((-0.040, 9, "#fff7e6"), (0.012, -7, "#f3e2c0"), (0.050, 4, "#fff7e6"))):
        l = box(0.007, 0.068, 0.095, c, "matte", jit=0.0).rot(tilt, 0, 0).move(0.004 - 0.012 * i, dy, 0.088)
        b.join(l)
    b.join(ico(0.012, 1, "#b8313a", "matte").scale(0.4, 1, 1).move(-0.004, -0.044, 0.112))
    out.append(b.rot(0, -5, 0).move(-0.205, 0.035, 0.512).bind("Satchel"))
    # bedroll on the lower back
    roll = cyl(0.046, 0.200, 9, TEAL_D, "cloth", bevel=0.008, edge_light=0.12).rot(0, 90, 0)
    for x in (-0.058, 0.058):
        roll.join(cyl(0.050, 0.018, 9, LEATHER_D, "leather").rot(0, 90, 0).move(x, 0, 0))
    for x in (-0.101, 0.101):
        roll.join(cyl(0.024, 0.006, 7, TEAL_L, "cloth").rot(0, 90, 0).move(x, 0, 0))
    out.append(roll.move(0, 0.158, 0.655).bind("Spine"))
    return out


def bezier_path(pts, n):
    """Catmull-Rom through points."""
    pts = [V(p) for p in pts]
    out = []
    for i in range(n):
        u = i / (n - 1) * (len(pts) - 1)
        k = min(int(u), len(pts) - 2)
        t = u - k
        a, b, c, d = pts[max(k - 1, 0)], pts[k], pts[k + 1], pts[min(k + 2, len(pts) - 1)]
        out.append(0.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - 3 * c + d - a) * t ** 3))
    return out


def arm(r):
    """Left arm along +X."""
    out = []
    w = r.along(["LeftShoulder", "LeftArm", "LeftForeArm", "LeftHand"], [0.045, 0.04, 0.02])
    X = (1, 0, 0)
    Z, Y = 0.885, 0.012
    rg = lambda x, ry, rz, n=10, z=Z: ring((x, Y, z), rz, ry, n, X, (0, 0, 1), phase=0.5)
    sleeve = loft([rg(0.095, 0.066, 0.062), rg(0.140, 0.075, 0.074), rg(0.190, 0.073, 0.071), rg(0.250, 0.063, 0.060), rg(0.310, 0.062, 0.059), rg(0.352, 0.066, 0.064), rg(0.385, 0.058, 0.057), rg(0.398, 0.046, 0.046)], LINEN, "cloth", jit=0.045)
    out.append(sleeve.bind(w))
    band = loft([rg(0.222, 0.071, 0.068), rg(0.226, 0.076, 0.073), rg(0.244, 0.074, 0.071), rg(0.248, 0.068, 0.065)], TEAL, "cloth", cap=(False, False))
    out.append(band.bind(w))
    # shoulder guard: two overlapping leather plates
    for i, (x, s) in enumerate(((0.150, 1.0), (0.190, 0.90))):
        rows = []
        for u in range(4):
            xx = x - 0.045 + 0.09 * u / 3
            rr = (0.080, 0.092, 0.092, 0.084)[u] * s
            rows.append([V((xx + 0.012 * math.cos(a) , Y + rr * math.sin(a) * 1.02, Z + rr * math.cos(a) * (1.0 - 0.0 * u))) for a in [math.radians(-88 + 176 * k / 7) for k in range(8)]])
        g = loft(rows, LEATHER if i == 0 else LEATHER_L, "leather", open_side=True).solidify(-0.012)
        out.append(g.bind(w))
    # bracer
    br = loft([rg(0.388, 0.050, 0.050, 8), rg(0.394, 0.057, 0.057, 8), rg(0.440, 0.053, 0.052, 8), rg(0.500, 0.049, 0.047, 8), rg(0.522, 0.053, 0.051, 8), rg(0.528, 0.044, 0.042, 8)], LEATHER, "leather", cols=[LEATHER_D, LEATHER, LEATHER, LEATHER_L, LEATHER_D], jit=0.05)
    out.append(br.bind(w))
    for x in (0.418, 0.472):
        s = loft([rg(x - 0.010, 0.056, 0.055, 8), rg(x - 0.008, 0.060, 0.059, 8), rg(x + 0.008, 0.059, 0.058, 8), rg(x + 0.010, 0.054, 0.053, 8)], LEATHER_D, "leather", cap=(False, False))
        s.join(box(0.022, 0.008, 0.026, GOLD, "gold", bevel=0.003).move(x, Y - 0.058, Z))
        out.append(s.bind(w))
    # hand: fingerless glove, palm down
    palm = loft([ring((x, y, z), hz, hy, 8, X, (0, 0, 1), power=3, phase=0.5) for x, y, z, hy, hz in
                 ((0.522, 0.010, Z, 0.034, 0.028), (0.545, 0.006, Z + 0.001, 0.042, 0.029), (0.580, 0.002, Z + 0.002, 0.049, 0.027), (0.606, 0.001, Z + 0.001, 0.048, 0.024))], LEATHER_D, "leather")
    out.append(palm.bind("LeftHand"))
    fw = r.along(["LeftHand", "LeftFingers1", "LeftFingers2"], [0.008, 0.008])
    for i, (y, ln) in enumerate(((-0.036, 0.086), (-0.012, 0.096), (0.012, 0.090), (0.035, 0.074))):
        rr = 0.0128 - 0.0008 * (i == 3)
        xs = [0.590, 0.618, 0.640, 0.655, 0.590 + ln * 0.92 + 0.014, 0.590 + ln + 0.020]
        rad_ = [rr, rr * 1.05, rr * 0.98, rr * 1.03, rr * 0.92, rr * 0.45]
        f = loft([ring((x, y, Z - 0.0008 * k * k * 0.5), q, q * 0.95, 6, X, (0, 0, 1), phase=0.5) for k, (x, q) in enumerate(zip(xs, rad_))], SKIN, "skin", cols=[LEATHER_D, LEATHER, SKIN, SKIN, SKIN], jit=0.012)
        out.append(f.bind(fw))
    th = tube([(0.548, -0.022, Z - 0.006), (0.570, -0.052, Z - 0.010), (0.594, -0.074, Z - 0.014), (0.612, -0.088, Z - 0.017)], [0.018, 0.0165, 0.0135, 0.006], n=6, col=SKIN, mat="skin", jit=0.012)
    th.paint(LEATHER_D, mat="leather", where=lambda c, n: c.x < 0.572)
    out.append(th.bind("LeftThumb"))
    return out


def leg(r):
    out = []
    w = r.along(["Hips", "LeftUpLeg", "LeftLeg", "LeftFoot"], [0.06, 0.045, 0.03])

    def wl(p):
        d = w(p)
        return d

    rg = lambda x, y, z, a, b, n=10: ring((x, y, z), a, b, n, phase=0.5)
    t = loft([rg(0.066, 0.010, 0.545, 0.058, 0.070), rg(0.080, 0.008, 0.490, 0.074, 0.084), rg(0.092, 0.004, 0.420, 0.082, 0.088), rg(0.095, 0.000, 0.340, 0.078, 0.082), rg(0.096, -0.002, 0.290, 0.080, 0.086), rg(0.097, 0.002, 0.240, 0.070, 0.074)], TROUSER, "cloth", jit=0.05)
    t.bind(wl)
    out.append(t)
    # knee patch
    k = decal(t, [(-0.032, -0.034), (0.034, -0.030), (0.030, 0.034), (-0.030, 0.030)], (0.096, -1, 0.318), (0, 1, 0), lift=0.007, col=LEATHER, mat="leather", detail=1)
    out.append(k.bind(wl))
    # boot shaft and rolled fur cuff
    wb = r.along(["LeftLeg", "LeftFoot"], 0.03)
    sh = loft([rg(0.100, 0.018, 0.052, 0.062, 0.070), rg(0.100, 0.018, 0.105, 0.060, 0.066), rg(0.099, 0.012, 0.160, 0.066, 0.070), rg(0.098, 0.006, 0.215, 0.078, 0.082), rg(0.098, 0.004, 0.240, 0.082, 0.086)], LEATHER, "leather", cols=[LEATHER_D, LEATHER, LEATHER, LEATHER_L], jit=0.05)
    out.append(sh.bind(wb))
    cu = loft([rg(0.098, 0.004, 0.212, 0.080, 0.084, 12), rg(0.098, 0.004, 0.205, 0.098, 0.102, 12), rg(0.098, 0.004, 0.232, 0.106, 0.110, 12), rg(0.098, 0.004, 0.262, 0.098, 0.102, 12), rg(0.098, 0.004, 0.268, 0.074, 0.078, 12)], CREAM, "cloth", cap=(False, True), cols=[CREAM_D, CREAM, CREAM, CREAM], jit=0.07).noise(0.005, 5)
    out.append(cu.bind("LeftLeg"))
    # foot
    fw = r.along(["LeftFoot", "LeftToeBase"], 0.03)
    X = 0.103
    sec = lambda y, hw, h, z0=0.024: [V((X + hw * sx, y, z0 + h * sz)) for sx, sz in ((-1.0, 0), (1.0, 0), (1.02, 0.42), (0.72, 0.86), (0.25, 1.0), (-0.25, 1.0), (-0.72, 0.86), (-1.02, 0.42))]
    ft = loft([sec(0.094, 0.040, 0.060), sec(0.078, 0.058, 0.090), sec(0.020, 0.064, 0.105), sec(-0.040, 0.066, 0.094), sec(-0.095, 0.074, 0.074), sec(-0.145, 0.072, 0.060), sec(-0.182, 0.052, 0.042), sec(-0.196, 0.030, 0.026)], LEATHER, "leather", jit=0.05)
    ft.paint(LEATHER_L, where=lambda c, n: c.y < -0.105)
    out.append(ft.bind(fw))
    so = loft([[V((p.x + (p.x - X) * 0.09, p.y, z)) for p in outline] for outline in [[V((X + hw * s, y, 0)) for y, hw, s in
        ((0.100, 0.038, 1), (0.060, 0.062, 1), (-0.030, 0.067, 1), (-0.100, 0.078, 1), (-0.160, 0.068, 1), (-0.204, 0.030, 1), (-0.204, 0.030, -1), (-0.160, 0.068, -1), (-0.100, 0.078, -1), (-0.030, 0.067, -1), (0.060, 0.062, -1), (0.100, 0.038, -1))]] for z in (0.0, 0.030)], TIP, "leather")
    out.append(so.bind(fw))
    st = loft([[p + V((0, 0, 0)) for p in sec(y, 0.069, h, 0.024)] for y, h in ((-0.016, 0.108), (-0.040, 0.103))], LEATHER_D, "leather", cap=(True, True))
    out.append(st.bind("LeftFoot"))
    out.append(box(0.026, 0.020, 0.020, GOLD, "gold", bevel=0.004).move(X + 0.070, -0.028, 0.076).bind("LeftFoot"))
    return out


def scarf(r):
    out = []
    rd = random.Random(8)
    for k, (z, rx, ry, t, c, tilt) in enumerate(((0.952, 0.112, 0.104, 0.040, TEAL, 6), (0.992, 0.100, 0.094, 0.036, mix(TEAL, TEAL_L, 0.25), -5))):
        path = [V((rx * math.cos(TAU * i / 14), 0.004 + ry * math.sin(TAU * i / 14), z + 0.012 * math.sin(TAU * i / 14 * 2 + k))) for i in range(14)]
        rings = []
        for i, p in enumerate(path):
            a = path[(i + 1) % 14] - path[i - 1]
            q = t * rd.uniform(0.88, 1.12)
            rings.append(ring(p, q * 0.86, q, 7, a, (0, 0, 1)))
        s = loft(rings, c, "cloth", closed=True, jit=0.06).rot(tilt, 0, 0, about=(0, 0, z))
        out.append(s.bind({0: "Chest", 1: "Neck"}[k]))
    knot = ico(0.036, 1, TEAL, "cloth").scale(1.1, 0.8, 1).noise(0.004, 2).move(0.055, 0.112, 0.955)
    out.append(knot.bind("Chest"))
    for name, cnt, w0, w1 in (("ScarfA", 4, 0.030, 0.056), ("ScarfB", 3, 0.026, 0.044)):
        bones = [f"{name}{i+1}" for i in range(cnt)]
        pts = [r.head[bones[0]]] + [r.tail[b] for b in bones]
        n = cnt * 3 + 1
        path = bezier_path(pts, n)
        rows = []
        for i, p in enumerate(path):
            w = w0 + (w1 - w0) * i / (n - 1)
            wob = 0.008 * math.sin(i * 1.7)
            rows.append([p + V((-w, wob, 0)), p + V((0, 0.010 - wob * 0.4, 0)), p + V((w, -wob, 0)), p + V((w, -wob - 0.010, 0)), p + V((0, -0.002, 0)), p + V((-w, wob - 0.010, 0))])
        cols = [TEAL] * (n - 1)
        cols[-1] = CREAM
        cols[-3] = TEAL_L
        s = loft([list(reversed(q)) for q in rows], TEAL, "cloth", cols=cols, jit=0.05)
        s.bind(r.along(bones, 0.045))
        # fringe
        end = path[-1]
        out.append(s)
        for k in range(5):
            x = (-1 + k / 2) * w1 * 0.86
            a = end + V((x, -0.003, 0.004))
            out.append(tube([a, a + V((0, 0, -0.022)), a + V((0.002, 0, -0.040))], [(0.009, 0.006), (0.008, 0.005), (0.001, 0.001)], n=4, col=CREAM, mat="cloth").bind(bones[-1]))
    return out


def tail(r):
    bones = [f"Tail{i+1}" for i in range(5)]
    pts = [r.head["Tail1"]] + [r.tail[b] for b in bones]
    n = 13
    path = bezier_path(pts, n)
    rad_ = [0.026, 0.044, 0.066, 0.088, 0.106, 0.120, 0.127, 0.126, 0.116, 0.098, 0.072, 0.040, 0.003]
    m = tube(path, rad_, n=9, col=FOX, mat="cloth", up=(1, 0, 0), jit=0.07)
    # zigzag fur
    for j in range(2, n - 1):
        for i in range(9):
            if (i + j) % 2:
                k = j * 9 + i
                d = (m.v[k] - path[j])
                m.v[k] = path[j] + d * 1.13 + (path[min(j + 1, n - 1)] - path[j]) * 0.35
    m.paint(lambda c, nn: None)
    lim = (path[8] + path[9]) / 2
    ax = (path[10] - path[7]).normalized()
    m.paint(lambda c, nn: CREAM if (c - lim).dot(ax) > 0 else (mix(FOX, FOX_L, 0.6) if nn.z > 0.35 else (mix(FOX, FOX_D, 0.6) if nn.z < -0.3 else None)))
    w = r.along(bones, 0.05)
    out = [m.bind(w)]
    rd = random.Random(12)
    fr = frames(path, (1, 0, 0))
    for j in range(3, 11):  # tufts breaking the outline
        p, t, s = fr[j]
        for k in range(3):
            a = rd.uniform(0, TAU)
            d = (s * math.cos(a) + t.cross(s) * math.sin(a)).normalized()
            b = p + d * rad_[j] * 0.92
            col = CREAM if j > 8 else mix(FOX, FOX_L if k else FOX_D, rd.uniform(0.1, 0.7))
            out.append(tube([b - t * 0.01, b + d * 0.026 + t * 0.040, b + d * 0.030 + t * 0.092], [(0.030, 0.017), (0.019, 0.011), (0.001, 0.001)], n=4, col=col, mat="cloth", up=d).bind(w))
    return out


def sword():
    """Leaf blade pointing -Y, in the right hand. Glowing courier's rune in the fuller."""
    x, z = -0.625, 0.857
    out = []
    Yd = (0, -1, 0)
    grip = loft([ring((0, y, 0), a, a, 8, Yd, (0, 0, 1)) for y, a in ((0.072, 0.012), (0.060, 0.0145), (0.030, 0.0135), (0.0, 0.015), (-0.030, 0.0135), (-0.056, 0.0145))], LEATHER_D, "leather", cols=[LEATHER, LEATHER_D, LEATHER, LEATHER_D, LEATHER])
    pom = gem(0.022, 0.042, 6, CYAN, "glow", 0.4).aim((0, 1, 0)).move(0, 0.082, 0)
    ring_ = cyl(0.020, 0.012, 8, GOLD, "gold", bevel=0.003).rot(90).move(0, 0.074, 0)
    guard = loft([[V((-0.014, y, zz)), V((0.014, y, zz)), V((0.014, y - h, zz)), V((-0.014, y - h, zz))] for y, zz, h in ((-0.074, -0.082, 0.014), (-0.062, -0.050, 0.022), (-0.052, 0.0, 0.034), (-0.062, 0.050, 0.022), (-0.074, 0.082, 0.014))], GOLD, "gold").bevel(0.003, edge_light=0.2)
    out += [grip, pom, ring_, guard]
    # blade: diamond section, leaf outline
    prof = [(-0.078, 0.024, 0.0095), (-0.130, 0.021, 0.0090), (-0.230, 0.027, 0.0090), (-0.350, 0.037, 0.0085), (-0.450, 0.035, 0.0075), (-0.550, 0.022, 0.0060), (-0.640, 0.001, 0.0008)]
    rows = []
    for y, w, t in prof:
        rows.append([V((0, y, -w)), V((t, y, -w * 0.30)), V((t, y, w * 0.30)), V((0, y, w)), V((-t, y, w * 0.30)), V((-t, y, -w * 0.30))])
    bl = loft(rows, STEEL, "metal", jit=0.03)
    bl.paint(lambda c, n: "#eef4f8" if abs(n.z) > 0.12 else STEEL_D)
    out.append(bl)
    bt = bl.bvh()
    for d in ((1, 0, 0), (-1, 0, 0)):
        for st in ([(-0.36, 0), (-0.13, 0)], [(-0.30, 0), (-0.275, 0.011)], [(-0.25, 0), (-0.225, -0.011)], [(-0.20, 0), (-0.175, 0.011)]):
            st = [(a if d[0] > 0 else -a, b) for a, b in st]
            out.append(stroke(bt, st, 0.0055, (-d[0], 0, 0), d, lift=0.0015, thick=0.002, col=CYAN, mat="glow", taper=True, step=0.03))
    return [m.move(x, 0, z).bind("Weapon") for m in out]


# ------------------------------------------------------------------ clips
def grip(p, sd, k=1.0):
    s = 1 if sd == "Left" else -1
    p.rot(f"{sd}Fingers1", y=s * 72 * k).rot(f"{sd}Fingers2", y=s * 88 * k)
    p.rot(f"{sd}Thumb", y=s * 24 * k, z=s * 26 * k)
    return p


def relax(p, sd, k=0.32):
    s = 1 if sd == "Left" else -1
    p.rot(f"{sd}Fingers1", y=s * 40 * k * 1.6).rot(f"{sd}Fingers2", y=s * 40 * k * 1.6).rot(f"{sd}Thumb", y=s * 14 * k, z=s * 20 * k)
    return p


def blink(p, t, *times):
    k = 1.0
    for b in times:
        d = abs(t - b)
        if d < 0.10:
            k = min(k, 0.08 + 0.92 * smooth(d / 0.10))
    for sd in ("Left", "Right"):
        p.scale(f"{sd}Eye", 1, 1, k)


def tpose(p, t):
    grip(p, "Right")


def apose(p, t):
    for sd in ("Left", "Right"):
        p.arm(sd, down=42, bend=6)
    grip(p, "Right")
    relax(p, "Left")


def base_arms(p, br=0.0, k=0.0):
    p.arm("Left", down=70 + 2 * br, swing=6, bend=26 + 3 * br, twist=0, hand=(0, 6, 0))
    p.arm("Right", down=66 + 2 * br, swing=10, bend=34 + 3 * br, twist=0, hand=(0, 6, -16))
    grip(p, "Right"), relax(p, "Left")


def idle_pose(p, t, L=3.6):
    a = TAU * t / L
    br = math.sin(a)
    p.move("Hips", 0.010 + 0.006 * math.sin(a), 0, -0.012 - 0.006 * br)
    p.rot("Hips", z=5, y=1.5)
    p.rot("Spine", x=1.5, y=-1.5, z=-2).rot("Chest", x=-1 - 1.6 * br, z=-3)
    p.foot("Left", x=0.030, y=-0.035, yaw=9)
    p.foot("Right", x=0.026, y=0.040, yaw=22)
    base_arms(p, br)
    p.rot("LeftShoulder", y=-2.0 * br).rot("RightShoulder", y=2.0 * br)
    p.rot("Head", x=1.6 * math.sin(a - 0.7), y=3.0 * math.sin(a * 1 + 0.6), z=0.5 + 5 * math.sin(a + 0.3))


def idle():
    L = 3.6

    def f(p, t):
        idle_pose(p, t, L)
        blink(p, t, 0.9, 2.55, 2.78)
        # an ear flick now and then
        e = math.sin(min(max((t - 1.7) / 0.28, 0), 1) * TAU)
        p.rot("LeftEar", y=16 * e, x=8 * e)
        p.rot("Tail1", z=8 * math.sin(TAU * t / L)).rot("Tail3", z=10 * math.sin(TAU * t / L - 1.0))
    return Clip("Idle", L, f)


def step(p, sd, ph, stride, lift, duty, pitch, kick=0.0, width=-0.012, yaw=4, bob=0.0):
    ph %= 1
    if ph < duty:
        k = ph / duty
        y = -stride / 2 + stride * k
        z = 0.0
        pit = track(k, (0, -pitch * 0.55), (0.16, 0, linear), (0.55, 0, linear), (1, pitch * 1.25, lambda x: ease_in(x, 1.6)))
    else:
        k = (ph - duty) / (1 - duty)
        y = stride / 2 + kick * math.sin(math.pi * min(k * 1.6, 1)) - stride * smooth(k)
        z = lift * math.sin(math.pi * k ** 0.8)
        pit = track(k, (0, pitch * 1.25), (0.30, pitch * 1.5), (0.75, 0), (1, -pitch * 0.55))
    p.foot(sd, x=width, y=y, z=z, pitch=pit, yaw=yaw)


def walk():
    L = 0.96

    def f(p, t):
        u = t / L
        a = TAU * u
        p.move("Hips", 0.016 * math.sin(a), -0.004, -0.020 - 0.014 * math.cos(2 * a + 0.4))
        p.rot("Hips", y=-4.5 * math.sin(a), z=9 * math.cos(a), x=2)
        p.rot("Spine", x=2, y=3 * math.sin(a), z=-7 * math.cos(a)).rot("Chest", x=1 + 1.2 * math.cos(2 * a), y=2 * math.sin(a), z=-10 * math.cos(a - 0.2))
        step(p, "Left", u, 0.36, 0.060, 0.60, 24)
        step(p, "Right", u + 0.5, 0.36, 0.060, 0.60, 24)
        c = math.cos(a - 0.25)
        p.arm("Left", down=74, swing=2 - 30 * c, bend=24 - 14 * c, hand=(0, 6, 0))
        p.arm("Right", down=68, swing=8 + 20 * c, bend=36 + 8 * c, hand=(0, 6, -14))
        grip(p, "Right"), relax(p, "Left")
        p.rot("Head", x=-2 - 1.4 * math.cos(2 * a - 0.6), y=1.6 * math.sin(a), z=7 * math.cos(a - 0.15))
        p.rot("Tail1", z=14 * math.sin(a - 0.6), x=-4).rot("Tail3", z=12 * math.sin(a - 1.8))
        p.rot("Satchel", y=5 * math.sin(a - 0.8), x=6 * math.cos(a - 0.6))
        blink(p, t, 0.5)
    return Clip("Walk", L, f)


def run():
    L = 0.62

    def f(p, t):
        u = t / L
        a = TAU * u
        p.move("Hips", 0.010 * math.sin(a), -0.02, -0.030 + 0.034 * math.sin(2 * a - 1.35))
        p.rot("Hips", x=9, y=-5 * math.sin(a), z=13 * math.cos(a))
        p.rot("Spine", x=9, z=-10 * math.cos(a), y=3 * math.sin(a)).rot("Chest", x=6 + 2 * math.cos(2 * a), z=-14 * math.cos(a - 0.2), y=2 * math.sin(a))
        step(p, "Left", u, 0.62, 0.150, 0.40, 38, kick=0.10, width=-0.030)
        step(p, "Right", u + 0.5, 0.62, 0.150, 0.40, 38, kick=0.10, width=-0.030)
        c = math.cos(a - 0.2)
        p.arm("Left", down=70, swing=0 - 48 * c, bend=78 - 16 * c, hand=(0, 4, 0), shrug=4)
        p.arm("Right", down=64, swing=-4 + 40 * c, bend=74 + 10 * c, hand=(0, 4, -20), shrug=4)
        grip(p, "Right"), grip(p, "Left", 0.75)
        p.rot("Head", x=-18 - 2.5 * math.cos(2 * a - 0.5), z=10 * math.cos(a - 0.1), y=2 * math.sin(a))
        for sd, s in (("Left", 1), ("Right", -1)):
            p.rot(f"{sd}Ear", x=-22)
        p.rot("Tail1", x=14, z=12 * math.sin(a - 0.5)).rot("Tail2", x=-8).rot("Tail3", x=-26, z=14 * math.sin(a - 1.6)).rot("Tail4", x=-24).rot("Tail5", x=-14)
        p.rot("Satchel", y=9 * math.sin(a - 0.8), x=16 * math.cos(2 * a - 0.6))
    return Clip("Run", L, f)


def attack():
    """Two cuts: high right to low left, then a rising backhand."""
    L = 1.5

    def f(p, t):
        ip = Pose(p.rig)
        idle_pose(ip, 0)
        tw = track(t, (0, 0), (0.26, -1, ease_out), (0.36, -1), (0.48, 1, lambda k: ease_in(k, 1.8)), (0.66, 1.12), (0.80, -0.95, lambda k: ease_in(k, 1.7)), (0.98, -1.05), (L, 0))
        low = track(t, (0, 0), (0.30, 0.35), (0.48, 1, ease_in), (0.70, 0.95), (0.84, 0.55), (L, 0))
        lunge = track(t, (0, 0), (0.30, -0.15), (0.48, 1, lambda k: ease_in(k, 2)), (0.95, 0.9), (L, 0))
        p.move("Hips", 0, -0.10 * lunge, -0.020 - 0.075 * low)
        p.rot("Hips", z=24 * tw * 0.8 + 5, x=5 * low).rot("Spine", z=16 * tw, x=7 * low).rot("Chest", z=22 * tw, x=9 * low - 3)
        p.foot("Left", x=0.045, y=-0.035 - 0.05 * lunge, yaw=14)
        lift = math.sin(math.pi * linear((t - 0.32) / 0.18)) * 0.05 + math.sin(math.pi * linear((t - 1.1) / 0.3)) * 0.03
        p.foot("Right", x=0.045, y=0.04 - 0.26 * max(lunge, 0), z=lift, yaw=22)
        # hand path in chest space so the body carries the blade
        hx, hy, hz = track(t, (0, (-0.30, -0.10, 0.62)), (0.28, (-0.33, 0.14, 1.12), ease_out), (0.37, (-0.34, 0.15, 1.13)), (0.43, (-0.22, -0.30, 0.98), linear), (0.49, (0.12, -0.30, 0.66), linear), (0.60, (0.22, -0.16, 0.60), ease_out),
                           (0.70, (0.22, -0.16, 0.60)), (0.77, (0.05, -0.34, 0.76), linear), (0.84, (-0.28, -0.26, 1.00), linear), (0.98, (-0.38, 0.0, 1.06), ease_out), (L, (-0.30, -0.10, 0.62)))
        bx, by, bz = track(t, (0, (-0.15, -1, -0.10)), (0.28, (-0.25, 0.75, 0.75), ease_out), (0.37, (-0.20, 0.80, 0.70)), (0.43, (-0.55, -0.55, 0.65), linear), (0.49, (0.50, -0.85, -0.45), linear), (0.60, (0.85, 0.35, -0.45), ease_out),
                           (0.70, (0.85, 0.35, -0.40)), (0.77, (0.45, -0.95, 0.0), linear), (0.84, (-0.65, -0.55, 0.50), linear), (0.98, (-0.75, 0.50, 0.55), ease_out), (L, (-0.15, -1, -0.10)))
        q = euler(z=16 * tw)
        off = V((0, -0.10 * lunge, -0.07 * low))
        p.hand("Right", q @ V((hx, hy, hz)) + off, blade=q @ V((bx, by, bz)), pole=(-0.7, 0.6, -0.5))
        p.arm("Left", down=58 - 10 * low, swing=14 - 34 * tw, bend=54, hand=(0, 6, 0))
        grip(p, "Right"), relax(p, "Left", 0.6)
        p.rot("Head", z=-40 * tw, x=-8 * low)
        for sd in ("Left", "Right"):
            p.scale(f"{sd}Eye", 1, 1, 1 - 0.32 * smooth(t / 0.2) * (1 - smooth((t - 1.05) / 0.25)))
        edge = smooth(t / 0.14) * (1 - smooth((t - (L - 0.30)) / 0.30))
        ip.mix(p, edge)
        p.q, p.t, p.s = ip.q, ip.t, ip.s
    return Clip("Attack", L, f, loop=False)


def jump():
    L = 1.35

    def f(p, t):
        sq = track(t, (0, 0), (0.24, 1), (0.36, -0.15, lambda k: ease_in(k, 2)), (0.88, 0), (0.98, 0.95, ease_out), (L, 0))
        air = linear((t - 0.36) / 0.54)
        h = 0.52 * 4 * air * (1 - air)
        flying = 1 if 0.36 < t < 0.90 else 0
        k = math.sin(math.pi * air) if flying else 0
        ip = Pose(p.rig)
        idle_pose(ip, 0)
        p.move("Hips", 0, -0.01, -0.012 - 0.15 * max(sq, 0) + h)
        p.rot("Hips", x=16 * max(sq, 0) - 4 * k).rot("Spine", x=10 * max(sq, 0) - 6 * k).rot("Chest", x=8 * max(sq, 0) - 8 * k)
        p.foot("Left", x=0.03, y=-0.035 - 0.05 * k, z=h * 0.98 + 0.10 * k, yaw=9, pitch=26 * k + 14 * (h > 0) * (1 - air))
        p.foot("Right", x=0.026, y=0.04 + 0.10 * k, z=h * 0.98 + 0.03 * k, yaw=16, pitch=44 * k + 14 * (h > 0) * (1 - air))
        for sd in ("Left", "Right"):
            p.arm(sd, down=68 - 52 * k + 4 * max(sq, 0), swing=8 - 44 * max(sq, 0) + 26 * k, bend=28 + 16 * max(sq, 0) + 14 * k, hand=(0, 6, -14 if sd == "Right" else 0), shrug=8 * k)
        grip(p, "Right"), relax(p, "Left", 0.32 - 0.3 * k)
        p.rot("Head", x=-14 * max(sq, 0) + 8 * k - 12 * k * (1 - air))
        ip.mix(p, smooth(t / 0.12) * (1 - smooth((t - (L - 0.22)) / 0.22)))
        p.q, p.t, p.s = ip.q, ip.t, ip.s
    return Clip("Jump", L, f, loop=False)


def wave():
    L = 2.2

    def f(p, t):
        idle_pose(p, 0)
        k = smooth(t / 0.35) * (1 - smooth((t - 1.75) / 0.45))
        w = math.sin((t - 0.35) * TAU * 1.9) * smooth((t - 0.3) / 0.2) * (1 - smooth((t - 1.6) / 0.2))
        q = Pose(p.rig)
        idle_pose(q, 0)
        for b in ("LeftShoulder", "LeftArm", "LeftForeArm", "LeftHand", "LeftFingers1", "LeftFingers2", "LeftThumb"):
            q.q[b] = Quaternion()
        c = q.world()[1]["LeftArm"]
        q.hand("Left", c + V((0.20 + 0.075 * w, -0.09, 0.285)), pole=(0.9, 0.25, -0.6))
        q.aim_world("LeftHand", euler(y=-84 + 22 * w) @ euler(x=-88))
        q.rot("LeftFingers1", y=-4).rot("LeftThumb", z=14)
        q.rot("Chest", y=-5).rot("Head", y=9 + 2 * w, z=8)
        q.move("Hips", 0, 0, 0.006 * math.sin(t * 9))
        p.mix(q, k)
        blink(p, t, 0.75, 1.9)
        p.rot("Tail1", z=20 * math.sin(t * 7) * k)
    return Clip("Wave", L, f, loop=False)


def hit():
    L = 0.7

    def f(p, t):
        k = track(t, (0, 0), (0.09, 1, lambda x: ease_out(x, 3)), (0.24, 0.8), (L, 0))
        q = Pose(p.rig)
        idle_pose(p, 0)
        q.move("Hips", 0, 0.085, -0.045).rot("Hips", x=-8, z=-12).rot("Spine", x=-10).rot("Chest", x=-12, z=-14)
        q.foot("Left", x=0.03, y=-0.035, yaw=9, pitch=-10).foot("Right", x=0.03, y=0.12, yaw=24)
        q.arm("Left", down=40, swing=34, bend=64), q.arm("Right", down=44, swing=18, bend=50, hand=(0, 6, -16))
        grip(q, "Right"), relax(q, "Left", 0.7)
        q.rot("Head", x=22, z=20, y=-8)
        p.mix(q, k)
        for sd in ("Left", "Right"):
            p.scale(f"{sd}Eye", 1, 1, 1 - 0.9 * k)
    return Clip("Hit", L, f, loop=False)


def death():
    L = 2.0

    def f(p, t):
        idle_pose(p, 0)
        q = Pose(p.rig)
        # knees give in, then she tips backwards onto her side
        a = smooth(t / 0.55)
        b = track(t, (0.45, 0), (1.10, 1, lambda k: ease_in(k, 2)), (1.24, 0.97), (1.36, 1))
        q.move("Hips", 0.03 * a + 0.05 * b, 0.05 * a + 0.20 * b, -0.20 * a - 0.200 * b)
        q.rot("Hips", x=8 * a - 88 * b, z=-16 * a - 6 * b)
        q.rot("Spine", x=12 * a - 8 * b, z=4 * b).rot("Chest", x=10 * a - 10 * b)
        q.rot("LeftUpLeg", x=-58 * a + 40 * b, y=-8 * b, z=8).rot("LeftLeg", x=84 * a - 62 * b)
        q.rot("RightUpLeg", x=-40 * a + 6 * b, y=10 * b, z=-8).rot("RightLeg", x=78 * a - 10 * b)
        q.rot("LeftFoot", x=-20 * a + 26 * b).rot("RightFoot", x=-28 * a + 10 * b)
        q.arm("Left", down=62 - 34 * b, swing=24 * a - 30 * b, bend=30 - 6 * b), q.arm("Right", down=58 - 22 * b, swing=20 * a - 26 * b, bend=30 - 12 * b, hand=(0, 6, -16 + 10 * b))
        grip(q, "Right", 1 - 0.35 * b), relax(q, "Left", 0.7)
        q.rot("Head", x=-14 * a + 22 * b, z=24 * b, y=8 * b)
        p.mix(q, smooth(t / 0.3))
        k = smooth((t - 0.45) / 0.6)
        p.rot("Tail1", z=78 * k, x=6 * k).rot("Tail3", x=-20 * k).rot("Tail4", x=-20 * k)
        if k:  # the sword drops flat beside her
            cur = p.world("Weapon")[0]["Weapon"]
            p.aim_world("Weapon", cur.slerp(euler(z=-64) @ euler(y=90), k))
        for sd in ("Left", "Right"):
            p.scale(f"{sd}Eye", 1, 1, 1 - 0.93 * smooth((t - 0.5) / 0.4))
    return Clip("Death", L, f, loop=False, ground=True)


def build():
    r = rig()
    a, l = arm(r), leg(r)
    ms = [*face(), *hood(), *torso(r), *a, *[m.mirrored() for m in a], *l, *[m.mirrored() for m in l], *scarf(r), *tail(r), *sword()]
    clips = [Clip("T-Pose", 1 / 30, tpose, springs=False), Clip("A-Pose", 1 / 30, apose, springs=False),
             idle(), walk(), run(), attack(), jump(), wave(), hit(), death()]
    springs = [
        Spring([f"Tail{i+1}" for i in range(5)], stiff=0.16, damp=0.80, gravity=0.05, soften=0.86, floor=0.12),
        Spring([f"ScarfA{i+1}" for i in range(4)], stiff=0.030, damp=0.88, gravity=0.55, floor=0.06, behind=("Chest", 0.135), wind=lambda t: (0.5 * math.sin(t * 5.2), 0.5, 0)),
        Spring([f"ScarfB{i+1}" for i in range(3)], stiff=0.035, damp=0.88, gravity=0.50, floor=0.06, behind=("Chest", 0.140), wind=lambda t: (0.4 * math.sin(t * 6.1 + 1), 0.4, 0)),
        Spring(["LeftEar"], stiff=0.42, damp=0.70, gravity=0.0), Spring(["RightEar"], stiff=0.42, damp=0.70, gravity=0.0),
    ]
    return dict(meshes=ms, rig=r, clips=clips, springs=springs, options=dict(gradient=0.08), sheet=SHEET, clip_sheet=CLIPS)


SHEET = [("rest", 0, 2), ("rest", 90, 2), ("rest", 180, 6), ("rest", 32, 10), ("rest", 0, 2, 3.0, 1.22), ("rest", 28, 6, 2.2, 1.15), ("rest", 40, 8, 2.6, 0.62), ("rest", 195, 10, 2.2, 0.85)]
CLIPS = [("Idle", 0.9, 28, 8), ("Walk", 0.0, 90, 4), ("Walk", 0.24, 90, 4), ("Run", 0.0, 90, 4), ("Run", 0.15, 90, 4), ("Run", 0.31, 35, 8),
         ("Attack", 0.32, 30, 8), ("Attack", 0.46, 30, 8), ("Attack", 0.60, 30, 8), ("Attack", 0.86, 30, 8), ("Jump", 0.24, 35, 6), ("Jump", 0.62, 35, 6),
         ("Wave", 0.9, 10, 5), ("Hit", 0.12, 40, 6), ("Death", 0.6, 60, 8), ("Death", 2.0, 60, 25)]
