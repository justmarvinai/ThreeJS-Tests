"""Moosgolem: boulders held together by an amber core, with a small tree on its back.
Every rock is rigid to one bone, so the golem can fall apart and reassemble."""
import math
import random

import numpy as np

from kit import *

STONE, STONE_D, STONE_L = "#6b7489", "#4d5468", "#8d96a8"
MOSS, MOSS_L = "#6f9a35", "#a3c94c"
GLOW, GLOW_H = "#ff8a1f", "#ffc861"
BARK, LEAF = "#6b4a3a", "#7fae3c"


def stone(sx, sy, sz, seed, at=(0, 0, 0), rot=(0, 0, 0), moss=0.0, bone=None, cuts=16, bevel=None, tint=None, depth=(0.70, 0.95)):
    r = random.Random(seed)
    base = tint or mix(STONE, STONE_L if r.random() > 0.5 else STONE_D, r.uniform(0, 0.35))
    b = bevel if bevel is not None else min(sx, sy, sz) * 0.035
    m = rock(sx, sy, sz, seed, base, "stone", cuts=cuts, bevel=b, depth=depth).rot(*rot).move(at)

    def shade(c, n):
        if n.z > 0.9 - moss * 0.55 + r.uniform(-0.08, 0.08) and moss > 0:
            return mix(MOSS, MOSS_L, r.uniform(0, 1) * max(n.z, 0))
        if n.z < -0.35:
            return mix(base, STONE_D, 0.6)
        return mix(base, STONE_L, max(n.z, 0) * 0.4) if n.z > 0.2 else None

    m.paint(shade)
    m.paint(mat="foliage", where=lambda c, n: False)
    for i, c in enumerate(m.col):
        if c not in (base,) and _is_moss(c):
            m.mat[i] = "foliage"
    if bone:
        m.bind(bone)
    return m


def _is_moss(h):
    r, g, b = (int(h.lstrip("#")[i : i + 2], 16) for i in (0, 2, 4))
    return g > r * 1.05 and g > b * 1.5


def crack(surf, pts, w, origin, d, bone, col=GLOW, up=(0, 0, 1)):
    return stroke(surf, pts, w, origin, d, up=up, col=col, mat="glow", lift=0.006, step=0.05).bind(bone)


def rig():
    r = humanoid(dict(
        hips=(0, 0.06, 0.98), spine=(0, 0.06, 1.18), chest=(0, 0.04, 1.42), neck=(0, -0.20, 1.98), head=(0, -0.40, 2.04), top=(0, -0.48, 2.46),
        shoulder=(0.30, 0.0, 1.92), arm=(0.90, 0.02, 1.86), elbow=(1.22, 0.02, 1.38), wrist=(1.50, -0.06, 0.86), fingers=(1.62, -0.10, 0.50),
        leg=(0.36, 0.06, 0.92), knee=(0.43, 0.0, 0.54), ankle=(0.47, 0.08, 0.20), toe=(0.49, -0.37, 0.07), toeEnd=(0.49, -0.53, 0.07),
    ))
    for side, s in (("Left", 1), ("Right", -1)):
        r.add(f"{side}Fingers", (1.60 * s, -0.12, 0.60), (1.66 * s, -0.16, 0.34), f"{side}Hand")
        r.add(f"{side}Thumb", (1.38 * s, -0.24, 0.66), (1.36 * s, -0.32, 0.46), f"{side}Hand")
    r.add("Jaw", (0, -0.42, 2.02), (0, -0.74, 1.96), "Head")
    r.heel_y = 0.34
    r.add("Core", (0, -0.42, 1.62), (0, -0.56, 1.62), "Chest")
    r.chain("Tree", [(-0.12, 0.42, 2.18), (-0.14, 0.46, 2.46), (-0.10, 0.44, 2.76)], "Chest")
    for i, p in enumerate([(1.30, 0.18, 2.28), (1.52, -0.12, 2.06), (-1.42, 0.10, 2.22), (-1.60, 0.0, 1.88), (0.62, 0.5, 2.42)]):
        r.add(f"Pebble{i+1}", p, (p[0], p[1], p[2] + 0.1), "Chest")
    return r


def torso():
    out = []
    chest = stone(1.62, 1.02, 0.98, 7, (0, 0.02, 1.70), (8, 0, 0), moss=0.45, cuts=22, depth=(0.74, 0.96))
    chest.map(lambda v: V((v.x * (0.72 + 0.28 * min(max((v.z - 1.2) / 0.7, 0), 1)), v.y, v.z)))
    chest.bind("Chest")
    out.append(chest)
    out.append(stone(1.22, 0.74, 0.70, 12, (-0.05, 0.34, 1.98), (-22, 0, 6), moss=0.9, bone="Chest", cuts=18))
    out.append(stone(0.52, 0.34, 0.44, 31, (0.40, -0.40, 1.88), (12, 18, -14), moss=0.35, bone="Chest", tint=STONE_L))
    out.append(stone(0.48, 0.34, 0.42, 32, (-0.42, -0.39, 1.86), (10, -14, 12), moss=0.3, bone="Chest"))
    out.append(stone(0.50, 0.28, 0.36, 33, (0.33, -0.40, 1.42), (-14, 10, -8), bone="Chest", tint=STONE_D))
    out.append(stone(0.46, 0.28, 0.38, 34, (-0.34, -0.40, 1.42), (-14, -12, 10), bone="Chest"))
    # belly and pelvis
    out.append(stone(0.84, 0.66, 0.42, 14, (0, 0.05, 1.22), (0, 0, 20), bone="Spine", tint=STONE_D))
    out.append(stone(0.40, 0.26, 0.26, 35, (0.16, -0.26, 1.20), (0, 10, 0), bone="Spine"))
    out.append(stone(0.36, 0.24, 0.24, 36, (-0.18, -0.25, 1.17), (0, -8, 12), bone="Spine", tint=STONE_L))
    out.append(stone(0.94, 0.66, 0.42, 15, (0, 0.06, 0.94), (0, 0, -10), moss=0.35, bone="Hips"))
    out.append(stone(0.34, 0.22, 0.40, 37, (0, -0.27, 0.86), (6, 0, 0), bone="Hips", tint=STONE_L))
    # core: amber crystals packed in a socket of stones
    c = V((0, -0.44, 1.64))
    socket = cyl(0.25, 0.10, 9, "#2a1c18", "stone").rot(90).move(0, -0.41, 1.64).bind("Chest")
    out.append(socket)
    core = gem(0.15, 0.30, 6, GLOW_H, "glow", 0.45).aim((0, -1, 0.05)).move(0, -0.46, 1.64)
    out.append(core.bind("Core"))
    for i in range(6):
        a = TAU * i / 6 + 0.3
        d = V((math.cos(a), -1.25, math.sin(a)))
        g = gem(0.055, 0.20, 5, GLOW, "glow", 0.5).aim(d).move(c + V((math.cos(a) * 0.12, 0.02, math.sin(a) * 0.12)))
        out.append(g.bind("Core"))
    for i in range(9):
        a = TAU * i / 9
        rr = random.Random(50 + i)
        out.append(stone(0.17, 0.17, rr.uniform(0.15, 0.22), 60 + i, (math.cos(a) * 0.27, -0.47, 1.64 + math.sin(a) * 0.27),
                         (rr.uniform(-20, 20), rr.uniform(-30, 30), 0), bone="Chest", cuts=9, tint=mix(STONE_D, STONE, rr.random())))
    return out, chest


def arm():
    """Left arm; mirrored later with different moss."""
    out = []
    out.append(stone(0.84, 0.86, 0.74, 21, (0.94, 0.03, 1.98), (0, 24, 8), moss=1.0, bone="LeftShoulder", cuts=20))
    out.append(stone(0.40, 0.44, 0.34, 22, (1.16, -0.22, 1.84), (0, 38, 0), moss=0.3, bone="LeftShoulder", tint=STONE_L))
    out.append(stone(0.40, 0.42, 0.58, 23, (1.07, 0.02, 1.60), (0, 214, 0), bone="LeftArm", tint=STONE_D))
    out.append(stone(0.34, 0.34, 0.30, 24, (1.22, 0.03, 1.38), (0, 30, 0), bone="LeftForeArm", tint=STONE_D, cuts=10))
    fore = stone(0.66, 0.66, 0.76, 25, (1.38, -0.02, 1.08), (0, 208, 12), moss=0.4, cuts=20)
    fore.bind("LeftForeArm")
    out.append(fore)
    out.append(stone(0.40, 0.30, 0.46, 26, (1.62, -0.06, 1.16), (0, 206, 0), moss=0.5, bone="LeftForeArm", tint=STONE_L))
    hand = stone(0.52, 0.52, 0.36, 27, (1.54, -0.08, 0.72), (0, 200, 0), cuts=14)
    out.append(hand.bind("LeftHand"))
    for i, y in enumerate((-0.25, -0.09, 0.07)):
        out.append(stone(0.18, 0.165, 0.27, 40 + i, (1.62 + 0.01 * i, y, 0.52), (0, 194, 0), bone="LeftFingers", cuts=9))
        out.append(stone(0.165, 0.155, 0.22, 44 + i, (1.62, y - 0.01, 0.34), (0, 178, 0), bone="LeftFingers", cuts=9, tint=STONE_L))
    out.append(stone(0.18, 0.18, 0.28, 48, (1.38, -0.28, 0.58), (18, 172, 0), bone="LeftThumb", cuts=9))
    return out, fore


def leg():
    out = []
    out.append(stone(0.48, 0.50, 0.46, 51, (0.40, 0.03, 0.76), (0, 6, 0), bone="LeftUpLeg", cuts=14))
    out.append(stone(0.30, 0.20, 0.26, 52, (0.44, -0.24, 0.60), (-8, 0, 0), moss=0.3, bone="LeftLeg", cuts=10, tint=STONE_L))
    out.append(stone(0.56, 0.58, 0.46, 53, (0.46, 0.05, 0.38), (0, 0, 10), moss=0.3, bone="LeftLeg", cuts=16, tint=STONE_D))
    foot = stone(0.60, 0.72, 0.30, 54, (0.48, -0.02, 0.14), (0, 0, -4), moss=0.25, bone="LeftFoot", cuts=12)
    out.append(foot)
    for i, x in enumerate((0.31, 0.49, 0.67)):
        out.append(stone(0.19, 0.26, 0.19, 55 + i, (x, -0.40 + abs(i - 1) * 0.04, 0.09), (0, 0, (1 - i) * -8), bone="LeftToeBase", cuts=9))
    for m in out:  # flat soles
        m.map(lambda v: V((v.x, v.y, max(v.z, 0.0))))
    return out


def head():
    out = []
    skull = stone(0.56, 0.56, 0.44, 71, (0, -0.42, 2.10), (-6, 0, 0), moss=0.8, cuts=18)
    skull.bind("Head")
    out.append(skull)
    out.append(stone(0.60, 0.22, 0.16, 72, (0, -0.67, 2.17), (14, 0, 0), moss=0.5, bone="Head", cuts=10, tint=STONE_L))
    out.append(stone(0.15, 0.17, 0.24, 73, (0, -0.71, 2.03), (-10, 0, 0), bone="Head", cuts=9))
    for s in (1, -1):
        out.append(stone(0.18, 0.20, 0.20, 74, (0.21 * s, -0.63, 1.98), (0, 0, 14 * s), bone="Head", cuts=9, tint=STONE_D))
        eye = gem(0.052, 0.09, 6, GLOW_H, "glow", 0.5).scale(1.35, 1, 1).aim((0, -1, -0.05)).move(0.125 * s, -0.655, 2.065)
        out.append(eye.bind("Head"))
    jaw = stone(0.50, 0.42, 0.19, 75, (0, -0.50, 1.87), (4, 0, 0), bone="Jaw", cuts=12, tint=STONE_D)
    out.append(jaw)
    for i, x in enumerate((-0.16, -0.055, 0.055, 0.16)):
        out.append(box(0.07, 0.07, 0.09, STONE_L, "stone", (0.6, 0.6), 0.008, edge_light=0.2).move(x, -0.655 + abs(x) * 0.3, 1.965).bind("Jaw"))
    for m in out:  # carried forward and up so the face clears the chest
        m.move(0, 0.42, -2.05).scale(1.14).move(0, -0.50, 2.17)
    return out, skull


def flora(chest):
    out = []
    # tree
    trunk = tube([(-0.12, 0.40, 2.12), (-0.18, 0.46, 2.32), (-0.10, 0.47, 2.52), (-0.13, 0.43, 2.72)], [0.10, 0.065, 0.05, 0.035], n=6, col=BARK, mat="wood")
    trunk.bind(lambda p: {"Tree1": 1 - smooth((p.z - 2.35) / 0.25), "Tree2": smooth((p.z - 2.35) / 0.25)})
    out.append(trunk)
    br = tube([(-0.13, 0.46, 2.44), (0.02, 0.42, 2.56), (0.12, 0.40, 2.66)], [0.035, 0.026, 0.015], n=5, col=BARK, mat="wood")
    out.append(br.bind("Tree2"))
    for a in range(5):
        th = TAU * a / 5
        out.append(tube([(-0.12, 0.40, 2.22), (-0.12 + math.cos(th) * 0.12, 0.40 + math.sin(th) * 0.10, 2.16), (-0.12 + math.cos(th) * 0.22, 0.40 + math.sin(th) * 0.16, 2.04)],
                        [0.04, 0.03, 0.008], n=5, col=dark(BARK, 0.15), mat="wood").bind("Chest"))
    for i, (x, y, z, r_) in enumerate([(-0.16, 0.44, 2.86, 0.30), (0.14, 0.38, 2.76, 0.19), (-0.36, 0.44, 2.72, 0.20), (-0.04, 0.60, 2.72, 0.19), (-0.06, 0.40, 3.04, 0.18)]):
        rr = random.Random(90 + i)
        f = ico(r_, 2, LEAF, "foliage").noise(r_ * 0.10, 90 + i).scale(1.1, 1.05, 0.82).move(x, y, z)
        f.paint(lambda c, n: mix(mix("#3f6f34", LEAF, min(max(n.z * 0.6 + 0.55, 0), 1)), MOSS_L, max(n.z, 0) * rr.uniform(0.3, 0.9)))
        out.append(f.bind("Tree2"))
    # grass and mushrooms where the stone is mossy
    everything = merge(ALL_STONES)
    tree = everything.bvh()
    for i, (x, y, b) in enumerate([(0.85, 0.05, "LeftShoulder"), (1.05, 0.22, "LeftShoulder"), (0.74, -0.18, "LeftShoulder"), (-0.92, 0.12, "RightShoulder"),
                                   (-1.08, -0.10, "RightShoulder"), (0.30, 0.30, "Chest"), (0.42, 0.42, "Chest"), (-0.48, 0.36, "Chest"), (-0.30, 0.10, "Chest"),
                                   (0.05, 0.62, "Chest"), (0.12, -0.46, "Head"), (-0.14, -0.36, "Head")]):
        p = snap(tree, (x, y, 3.6), (0, 0, -1))
        out.append(tuft(7, 0.15, 0.055, 0.016, mix(MOSS, MOSS_L, (i % 3) / 3), seed=i).move(p).bind(b))
    for i, (x, y, sz) in enumerate([(-0.78, -0.12, 1.0), (-0.88, -0.24, 0.7), (-0.68, -0.22, 0.55)]):
        p = snap(tree, (x, y, 3.6), (0, 0, -1))
        stem = tube([(0, 0, -0.03), (0.005, 0, 0.06), (0, 0, 0.12)], [0.028, 0.022, 0.026], n=6, col="#efe2c8", mat="matte")
        cap = loft([ring((0, 0, 0.105), 0.05, n=8), ring((0, 0, 0.10), 0.095, n=8), ring((0, 0, 0.135), 0.085, n=8), ring((0, 0, 0.175), 0.045, n=8), ring((0, 0, 0.187), 0.012, n=8)], "#c8412f", "matte")
        cap.paint("#f3dfc2", where=lambda c, n: n.z < -0.2)
        ms = merge([stem, cap])
        for k in range(4):
            a = TAU * k / 4 + 0.5
            ms.join(decal(cap, [(0.014 * math.cos(t * TAU / 6), 0.014 * math.sin(t * TAU / 6)) for t in range(6)],
                          V((math.cos(a) * 0.06, math.sin(a) * 0.06, 0.3)), (0, 0, -1), up=(0, 1, 0), col="#fff3df", mat="matte", lift=0.003))
        out.append(ms.scale(sz).rot(0, (i - 1) * 10, 0).move(p).bind("RightShoulder"))
    return out


ALL_STONES = []


def meshes(r):
    ALL_STONES.clear()
    t, chest = torso()
    al, fore = arm()
    ar = [m.mirrored() for m in al]
    l = leg()
    lr = [m.mirrored() for m in l]
    h, skull = head()
    solid = [*t, *al, *ar, *l, *lr, *h]
    ALL_STONES.extend(solid)
    out = list(solid)
    out += flora(chest)
    body = merge(t).bvh()
    F = (0, 1, 0)
    # glowing cracks running out from the core
    for pts, w in [
        ([(0.25, 0.04), (0.38, 0.10), (0.44, 0.22), (0.60, 0.24)], 0.035),
        ([(-0.25, 0.06), (-0.36, 0.08), (-0.46, 0.22), (-0.58, 0.18)], 0.035),
        ([(0.20, -0.22), (0.30, -0.26), (0.36, -0.36)], 0.028),
        ([(-0.18, -0.24), (-0.30, -0.22), (-0.38, -0.34)], 0.028),
        ([(0.04, -0.28), (0.00, -0.36), (0.07, -0.44)], 0.026),
    ]:
        out.append(crack(body, pts, w, (0, -2, 1.64), F, "Chest"))
    # runes on both forearms (front and outside)
    for s, side in ((1, "Left"), (-1, "Right")):
        fb = merge([m for m in (al if s > 0 else ar) if m.w[0].get(f"{side}ForeArm")]).bvh()
        rune = [[(-0.05, 0.13), (-0.05, -0.13)], [(-0.05, 0.13), (0.06, 0.05), (-0.05, -0.02)], [(-0.05, -0.02), (0.07, -0.13)]] if s > 0 else \
               [[(0, 0.14), (0, -0.14)], [(-0.08, 0.06), (0, 0.13), (0.08, 0.06)], [(-0.07, -0.05), (0.07, -0.01)]]
        for st in rune:
            out.append(stroke(fb, st, 0.032, (1.40 * s, -2, 1.10), F, up=(-0.45 * s, 0, 1), col=GLOW_H, mat="glow", lift=0.007, taper=False).bind(f"{side}ForeArm"))
    # floating pebbles
    for i in range(5):
        p = r.head[f"Pebble{i+1}"]
        out.append(stone(0.15 - i * 0.012, 0.13, 0.14, 120 + i, p, (i * 40, i * 25, 0), moss=0.5, bone=f"Pebble{i+1}", cuts=9))
    return out


# --------------------------------------------------------------------- clips
def pebbles(p, t, L, k=1.0):
    for i in range(5):
        a = TAU * (t / L + i * 0.21)
        p.move(f"Pebble{i+1}", 0.03 * math.cos(a) * k, 0.03 * math.sin(a) * k, 0.06 * math.sin(a * (1 + i % 2)) * k)
        p.rot(f"Pebble{i+1}", z=(360 * t / L) * (1 if i % 2 else -1))


def stance(p, squat=0.0, lean=0, legs=True, sway=0.0, turn=0):
    p.move("Hips", sway, 0, -0.03 - squat).rot("Hips", x=-lean * -0.35, z=turn)
    p.rot("Spine", x=lean * 0.3).rot("Chest", x=lean * 0.35)
    if legs:
        for sd in ("Left", "Right"):
            p.foot(sd, x=0.03, yaw=10)


def arms(p, down=62, swing=8, bend=22, **k):
    for sd in ("Left", "Right"):
        p.arm(sd, down=down, swing=swing, bend=bend, **k)


def grip(p, amt, side=None):
    for sd in ("Left", "Right"):
        if side in (None, sd):
            s = 1 if sd == "Left" else -1
            p.rot(f"{sd}Fingers", y=s * amt).rot(f"{sd}Thumb", y=-s * amt * 0.5)


def above_ground(p, zmin=0.52, soft=0.30):
    """Fists stop at the ground instead of passing through it."""
    for sd, s in (("Left", 1), ("Right", -1)):
        P = p.world(f"{sd}Hand")[1][f"{sd}Hand"]
        k = smooth((zmin + soft - P.z) / soft)
        if k > 0:
            q = p.copy()
            q.ik(f"{sd}Arm", f"{sd}ForeArm", f"{sd}Hand", (P.x, P.y, max(P.z, zmin)), (s, 0.7, 0.2), rest_pole=(s, 0.7, 0.2))
            for b in (f"{sd}Arm", f"{sd}ForeArm"):
                p.q[b] = p.q[b].slerp(q.q[b], k)


def idle(L=4.0):
    def f(p, t):
        a = TAU * t / L
        br = math.sin(a)
        stance(p, 0.025 + 0.02 * br, 3 + 2.5 * br, sway=0.02 * math.sin(a))
        p.rot("Hips", y=1.2 * math.sin(a))
        for sd, ph in (("Left", 0.0), ("Right", 0.35)):
            b = math.sin(a - 0.7 - ph)
            p.arm(sd, down=60 + 2.5 * b, swing=10 + 3 * b, bend=24 + 4 * b, shrug=2.5 * br)
        grip(p, 14 + 6 * math.sin(a - 1))
        p.rot("Head", x=-3 * math.sin(a - 0.6), z=9 * math.sin(a * 1.0 + 0.4) * 0.6, y=2 * math.cos(a))
        p.rot("Jaw", x=-2 - 2 * br)
        p.scale("Core", 1 + 0.07 * math.sin(2 * a))
        pebbles(p, t, L)
    return Clip("Idle", L, f)


def gait(p, side, ph, stride, lift, duty=0.62, pitch=16, width=0.0, yaw=8):
    """One foot of a walk cycle; ph in 0..1, 0 = heel strike."""
    ph %= 1
    if ph < duty:
        k = ph / duty
        y = -stride / 2 + stride * k
        pit = track(k, (0, -pitch * 0.6), (0.18, 0, linear), (0.62, 0, linear), (1, pitch, smooth))
        z = 0
    else:
        k = (ph - duty) / (1 - duty)
        y = stride / 2 - stride * smooth(k)
        z = lift * math.sin(math.pi * k) ** 1.0
        pit = track(k, (0, pitch), (0.35, pitch * 0.9), (1, -pitch * 0.6))
    p.foot(side, x=width, y=y, z=z, pitch=pit, yaw=yaw)


def walk(L=1.7):
    def f(p, t):
        u = t / L
        a = TAU * u
        p.move("Hips", 0.075 * math.sin(a), 0, -0.06 - 0.045 * math.cos(2 * a + 0.5))
        p.rot("Hips", y=-4 * math.sin(a), z=7 * math.cos(a))
        p.rot("Spine", x=5, z=-6 * math.cos(a), y=3 * math.sin(a))
        p.rot("Chest", x=6 + 2 * math.cos(2 * a), z=-9 * math.cos(a - 0.25), y=2 * math.sin(a))
        gait(p, "Left", u, 0.62, 0.13)
        gait(p, "Right", u + 0.5, 0.62, 0.13)
        for sd, s in (("Left", 1), ("Right", -1)):
            c = math.cos(a - 0.3) * s
            p.arm(sd, down=60, swing=6 - 24 * c, bend=26 - 10 * c, shrug=3 * math.cos(2 * a))
        grip(p, 22)
        p.rot("Head", x=-6, z=7 * math.cos(a - 0.2), y=-2 * math.sin(a))
        pebbles(p, t, L, 0.8)
    return Clip("Walk", L, f)


def slam():
    L = 2.6
    def f(p, t):
        rise = track(t, (0, 0), (0.25, -0.12), (0.95, 1, smooth), (1.12, 1.06), (1.28, -0.0, lambda k: ease_in(k, 3)), (L, 0))
        hit = track(t, (1.12, 0), (1.28, 1, lambda k: ease_in(k, 3)), (1.75, 1), (2.45, 0))
        shake = math.exp(-max(t - 1.28, 0) * 7) * math.sin((t - 1.28) * 55) if t > 1.28 else 0
        lean = -16 * max(rise, 0) + 25 * hit
        p.move("Hips", 0, 0.10 * max(rise, 0) - 0.10 * hit, -0.05 + 0.05 * max(rise, 0) - 0.13 * hit + 0.015 * shake)
        p.rot("Hips", x=lean * 0.35).rot("Spine", x=lean * 0.62).rot("Chest", x=lean * 0.84 + 2 * shake)
        p.foot("Left", x=0.05, y=0.04, yaw=16)
        p.foot("Right", x=0.05, y=0.04, yaw=16)
        for sd in ("Left", "Right"):
            sw = 10 + 160 * max(rise, 0) + (42) * hit + 6 * min(rise, 0) * 10
            p.arm(sd, down=60 + 14 * max(rise, 0) + 14 * hit, swing=sw, bend=24 + 26 * max(rise, 0) - 14 * hit, shrug=12 * max(rise, 0), reach=14 * hit)
        grip(p, 14 + 46 * max(max(rise, 0), hit))
        above_ground(p)
        p.rot("Head", x=-lean * 0.6 - 30 * hit)
        p.rot("Jaw", x=-16 * max(rise, 0) - 10 * hit)
        p.scale("Core", 1 + 0.35 * max(rise, 0) + 0.5 * hit * math.exp(-max(t - 1.28, 0) * 3))
        pebbles(p, t, L, 1 + 2.5 * max(rise, 0))
        for i in range(5):
            p.move(f"Pebble{i+1}", z=0.22 * max(rise, 0) - 0.16 * hit)
    return Clip("Slam", L, f, loop=False)


def punch():
    L = 1.7
    def f(p, t):
        w = track(t, (0, 0), (0.5, 1), (0.60, 1), (0.74, -1, lambda k: ease_in(k, 2.2)), (0.98, -1.05), (L, 0))
        back, fwd = max(w, 0), max(-w, 0)
        p.move("Hips", 0, 0.10 * back - 0.18 * fwd, -0.06 - 0.06 * fwd)
        p.rot("Hips", z=-16 * back + 20 * fwd).rot("Spine", z=-12 * back + 16 * fwd, x=8 * fwd).rot("Chest", z=-20 * back + 24 * fwd, x=8 * fwd - 4 * back)
        p.foot("Left", x=0.04, y=-0.10 * smooth(t / 0.4) * (1 - smooth((t - 1.1) / 0.5)), yaw=10)
        p.foot("Right", x=0.04, y=0.10 * smooth(t / 0.4) * (1 - smooth((t - 1.1) / 0.5)), yaw=18, pitch=16 * fwd)
        p.arm("Right", down=60 - 8 * back - 26 * fwd, swing=10 - 46 * back + 78 * fwd, bend=24 + 66 * back - 14 * fwd, reach=22 * fwd - 10 * back)
        p.arm("Left", down=62, swing=10 + 26 * back - 24 * fwd, bend=36 + 16 * back)
        grip(p, 55, "Right"), grip(p, 30, "Left")
        p.rot("Head", z=30 * back * 0.8 - 40 * fwd * 0.8, x=-6 * fwd)
        p.rot("Jaw", x=-12 * fwd)
        pebbles(p, t, L)
    return Clip("Punch", L, f, loop=False)


def roar():
    L = 2.8
    def f(p, t):
        k = track(t, (0, 0), (0.35, -0.35), (0.75, 1, back_out), (2.05, 1), (L, 0))
        up, dn = max(k, 0), max(-k, 0)
        tr = math.sin(t * 46) * up * 0.9
        lean = 22 * dn - 20 * up
        p.move("Hips", 0, 0, -0.05 - 0.14 * dn - 0.05 * up)
        p.rot("Hips", x=lean * 0.2).rot("Spine", x=lean * 0.5).rot("Chest", x=lean * 0.8 + tr * 0.5)
        for sd in ("Left", "Right"):
            p.foot(sd, x=0.05 + 0.06 * up, yaw=16)
            p.arm(sd, down=60 - 26 * up + 6 * dn, swing=10 - 26 * up + 34 * dn, bend=24 + 34 * up + 20 * dn, shrug=10 * up)
        grip(p, 20 - 34 * up + 40 * dn)
        p.rot("Head", x=-lean * 0.55 + 6 * dn + tr, z=5 * math.sin(t * 5) * up)
        p.rot("Jaw", x=-30 * up + tr)
        p.scale("Core", 1 + 0.45 * up + 0.05 * tr)
        pebbles(p, t, L, 1 + 3 * up)
    return Clip("Roar", L, f, loop=False)


def hit():
    L = 0.95
    def f(p, t):
        k = track(t, (0, 0), (0.12, 1, lambda x: ease_out(x, 3)), (0.34, 0.75), (L, 0))
        p.move("Hips", 0, 0.12 * k, -0.04 - 0.05 * k).rot("Hips", x=-6 * k, z=10 * k).rot("Spine", x=-9 * k, z=6 * k).rot("Chest", x=-12 * k, z=12 * k)
        for sd in ("Left", "Right"):
            p.foot(sd, x=0.03, yaw=10)
            p.arm(sd, down=60 - 14 * k, swing=10 + 22 * k, bend=24 + 30 * k)
        p.rot("Head", x=-14 * k, z=16 * k, y=8 * k)
        p.rot("Jaw", x=-14 * k)
        pebbles(p, t, L)
    return Clip("Hit", L, f, loop=False)


REST_ROCKS = None


def rubble(r):
    """World-space landing spots for every rock-carrying bone."""
    rr = random.Random(4)
    spots = {}
    layout = {
        "Hips": (0.05, 0.10, 0.26, 24), "Spine": (0.42, -0.30, 0.24, 70), "Chest": (-0.05, 0.05, 0.10, -14),
        "Head": (0.10, -0.92, 0.30, 24), "Jaw": (0.46, -1.06, 0.10, 60),
        "LeftShoulder": (1.02, 0.18, 0.42, 26), "LeftArm": (0.98, -0.42, 0.22, 88), "LeftForeArm": (1.50, -0.12, 0.38, 74), "LeftHand": (1.62, -0.72, 0.22, 60),
        "LeftFingers": (1.38, -1.02, 0.12, 100), "LeftThumb": (1.05, -0.95, 0.10, 80),
        "RightShoulder": (-1.06, 0.22, 0.42, -32), "RightArm": (-0.86, -0.46, 0.22, -80), "RightForeArm": (-1.44, -0.24, 0.38, -96), "RightHand": (-1.30, -0.86, 0.22, -50),
        "RightFingers": (-1.02, -1.10, 0.12, -110), "RightThumb": (-0.66, -0.98, 0.10, -70),
        "LeftUpLeg": (0.62, 0.62, 0.24, 40), "LeftLeg": (0.95, 0.86, 0.24, 20), "LeftFoot": (0.44, 0.98, 0.16, 90), "LeftToeBase": (0.10, 1.12, 0.10, 10),
        "RightUpLeg": (-0.58, 0.66, 0.24, -44), "RightLeg": (-1.00, 0.80, 0.24, -20), "RightFoot": (-0.36, 1.04, 0.16, -84), "RightToeBase": (-0.72, 1.16, 0.10, 0),
        "Pebble1": (1.90, -0.30, 0.07, 0), "Pebble2": (1.72, 0.52, 0.06, 0), "Pebble3": (-1.84, 0.10, 0.06, 0), "Pebble4": (-1.76, -0.70, 0.06, 0), "Pebble5": (0.52, -1.30, 0.06, 0),
    }
    for b, s in layout.items():
        if s:
            spots[b] = (V(s[:3]), euler(rr.uniform(-22, 22), s[3], rr.uniform(-50, 50)))
    return spots


def lowest_of(ms, r, spots, centers):
    """Set every landing height so the rock rests on the ground (Chest: on the pile)."""
    pts = {}
    for m in ms:
        for v, w in zip(m.v, m.w):
            for b in w:
                pts.setdefault(b, []).append(v)
    out = {}
    for b, (c, q) in spots.items():
        low = min((q @ (v - centers[b])).z for v in pts[b])
        out[b] = (V((c.x, c.y, -low + (0.16 if b == "Chest" else -0.01))), q)
    return out


def centers_of(ms, r):
    """Centre of the geometry each bone carries, in rest space."""
    acc = {}
    for m in ms:
        for v, w in zip(m.v, m.w):
            for b, x in w.items():
                if b.startswith("Tree"):
                    continue
                a = acc.setdefault(b, [V((0, 0, 0)), 0])
                a[0] += v
                a[1] += 1
    return {b: a / n for b, (a, n) in acc.items()}


def collapse(r, centers, ms, reverse=False):
    L = 2.6 if not reverse else 3.2
    spots = lowest_of(ms, r, rubble(r), centers)
    order = sorted(spots, key=lambda b: r.head[b].z)
    delay = {b: 0.12 + 0.42 * i / len(order) for i, b in enumerate(order)}
    idlef = idle().fn
    hull = {}
    for m in ms:
        for v, w in zip(m.v, m.w):
            for b in w:
                hull.setdefault(b, []).append(v - centers.get(b, r.head[b]))
    hull = {b: np.array([tuple(v) for v in vs]) for b, vs in hull.items()}

    def f(p, t):
        if reverse:
            t = (L - t) * (2.6 / L)
        idlef(p, 0.0)
        buckle = smooth(t / 0.35)
        G0, P0 = p.world()
        G, P = {}, {}
        for b in r.order:
            par = r.parent[b]
            if b in spots:
                k0 = (t - delay[b]) / (0.55 if not reverse else 0.9)
                k = min(max(k0, 0), 1)
                c = centers.get(b, r.head[b]) - r.head[b]
                goal_c, goal_q = spots[b]
                start_c = P0[b] + G0[b] @ c
                e = smooth(k) if reverse else k
                xy = start_c.lerp(goal_c, ease_out(k, 1.6) if not reverse else e)
                fall = k * k if not reverse else e
                z = start_c.z + (goal_c.z - start_c.z) * fall
                if not reverse and k0 > 1:  # one small bounce
                    kb = (k0 - 1) / 0.45
                    if kb < 1:
                        z += 0.10 * 4 * kb * (1 - kb)
                if reverse and 0 < k < 1:
                    xy = xy + V((0.18 * math.sin(k * math.pi) * (1 if goal_c.x > 0 else -1), 0, 0))
                    z += 0.22 * math.sin(k * math.pi)
                wc = V((xy.x, xy.y, z - 0.04 * buckle * (1 - k)))
                q = G0[b].slerp(goal_q, e if reverse else ease_out(k, 1.8))
                low = float((hull[b] @ np.array(q.to_matrix())[2]).min())
                wc.z = max(wc.z, -low - 0.015)  # tumble on the ground, not through it
                G[b], P[b] = q, wc - q @ c
            else:
                G[b] = G[par] @ p.q[b] if par else p.q[b].copy()
                P[b] = (P[par] + G[par] @ (r.head[b] - r.head[par] + p.t[b])) if par else r.head[b] + p.t[b]
            if par:
                p.q[b] = G[par].inverted() @ G[b]
                p.t[b] = G[par].inverted() @ (P[b] - P[par]) - (r.head[b] - r.head[par])
        g = track(t, (0, 1), (0.3, 1.35), (1.4, 0.45), (2.6, 0.35))
        p.scale("Core", g)
    return Clip("Awaken" if reverse else "Collapse", L, f, loop=False)


def build():
    r = rig()
    ms = meshes(r)
    cs = centers_of(ms, r)
    clips = [
        Clip("A-Pose", 1 / 30, lambda p, t: None, springs=False),
        idle(), walk(), slam(), punch(), roar(), hit(), collapse(r, cs, ms), collapse(r, cs, ms, True),
    ]
    return dict(
        meshes=ms, rig=r, clips=clips,
        springs=[Spring(["Tree1", "Tree2"], stiff=0.22, damp=0.82, gravity=0.05)],
        sheet=[("rest", 0, 4), ("rest", 90, 4), ("rest", 180, 6), ("rest", 32, 12), ("rest", 0, 0, 2.6, 2.0), ("rest", 35, 8, 2.4, 2.0)],
        clip_sheet=[("Idle", 1.0, 25, 8), ("Walk", 0.0, 90, 4), ("Walk", 0.43, 60, 6), ("Slam", 1.0, 35, 8), ("Slam", 1.35, 70, 6), ("Punch", 0.55, -35, 8), ("Punch", 0.8, -35, 8), ("Roar", 1.2, 20, 4),
                    ("Hit", 0.15, 40, 6), ("Collapse", 0.5, 25, 10), ("Collapse", 2.5, 25, 16), ("Awaken", 1.6, 25, 10)],
    )
