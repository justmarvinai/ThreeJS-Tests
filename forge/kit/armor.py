"""Armour for heroes: plates with pale worn edges, gold rims, gauntlets, cloth, bells.

`Smith` finishes parts in the colours of one hero. `Arm` is the space of an arm in the A-pose
with the proven hand of the knight: everything that sits on it is measured along the arm.
Unit while modelling: centimetres, Z up, the figure looks to -Y, its left side is +X.
"""
from __future__ import annotations

import math
import random

from mathutils import Matrix, Vector

from .anim import TAU, rad
from .geo import Mesh, facets, grid, loft, mix, rimmed, tube

V = Vector


def P(x, y, z):
    return V((x, y, z))


def pts(**k):
    return {n: P(*p) for n, p in k.items()}


# -- symmetric plates: write the +X half, `centre` names lie on the middle line -------------
def mirrored_faces(faces, centre):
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


class Smith:
    """pale: worn edge of plates, warm: worn edge of gold, wall: colour of plate thickness."""

    def __init__(self, pale="#d9def0", warm="#ffe9b8", wall="#1b1c38", gold=("#d3a349", "#e6bf6a", "#94692a")):
        self.pale, self.warm, self.wall, self.gold = pale, warm, wall, gold

    def edges(self, m, b, light, angle=16.0, to=None):
        """Two kinds of painted edge: faint where facets meet, bright where a plate ends."""
        to = to or self.pale
        m.bevel(b * 0.7, 1, angle=angle, max_angle=40, edge_light=light * 0.3, edge_to=to, convex=True, recalc=False)
        return m.bevel(b, 1, angle=40, edge_light=light, edge_to=to, convex=True, recalc=False)

    def finish(self, m, t=0.9, b=0.2, edge=0.55, angle=16, wall=None, inner=None, to=None, golden=True, tight=False):
        """Sheet -> plate with thickness and pale worn edges. Walls next to gold stay gold.
        tight: the plate lies on the body, nobody sees its inside: leave it out."""
        wall, inner = wall or self.wall, inner or self.wall
        m.weld(1e-3)
        if t:
            n = len(m.f)
            m.shell(t, "#010203", inner)
            if tight:
                for l in (m.f, m.col, m.mat, m.smooth, m.jit):
                    del l[n : 2 * n]
            for i in range(n, len(m.f)):
                if m.col[i] == "#010203":
                    m.col[i] = self.gold[2] if golden and m.mat[i] == "gold" else wall
                elif m.mat[i] == "gold":
                    m.col[i] = self.gold[2]
        return self.edges(m, b, edge, angle, to)

    def solid(self, m, b=0.2, edge=0.5, angle=18, to=None):
        return self.edges(m.outward(), b, edge, angle, to)

    def golden(self, m, b=0.16, edge=0.5, angle=16):
        return m.outward().bevel(b, 1, angle=angle, edge_light=edge, edge_to=self.warm, convex=True, recalc=False)

    def lame(self, o, axis, up, rows, arc, n, col, rim=1.5, sides=0.0, tip=0.0, sag=0.0, t=1.1, rim_mat="gold", rim_col=None, ridge=0.0, power=0.8, edge=0.5, tight=False):
        """Curved plate that wraps around an axis. rows: [(along, radius)] from the body outwards;
        arc: (degrees from, to) around the axis, 0 = `up`; tip: how far the middle of the outer
        edge reaches beyond its corners; ridge lifts the middle."""
        rim_col = rim_col or self.gold[0]
        a = V(axis).normalized()
        u = V(up)
        u = (u - a * u.dot(a)).normalized()
        s = a.cross(u)
        p, faces, rims = {}, [], {}
        for i, (al, r) in enumerate(rows):
            k = i / (len(rows) - 1)
            for j in range(n + 1):
                v = 2 * j / n - 1
                th = rad(arc[0] + (arc[1] - arc[0]) * j / n)
                p[f"{i}_{j}"] = V(o) + a * (al + tip * k * (1 - abs(v)) ** power - sag * abs(v) ** 2) + (u * math.cos(th) + s * math.sin(th)) * (r + ridge * (1 - abs(v)) ** 1.5 * k)
        last = len(rows) - 1
        for i in range(last):
            for j in range(n):
                faces.append((f"{i}_{j} {i}_{j+1} {i+1}_{j+1} {i+1}_{j}", col[(i + (j >= n / 2)) % 2]))
        for j in range(n):
            rims[f"{last}_{j} {last}_{j+1}"] = (rim, rim_col, 0.3, 0.4, rim_mat)
        if sides:
            for i in range(last):
                rims[f"{i}_0 {i+1}_0"] = rims[f"{i}_{n} {i+1}_{n}"] = (sides, rim_col, 0.3, 0.4, rim_mat)
        return self.finish(rimmed(p, faces, rims, V(o) + a * (rows[0][0] + rows[-1][0]) / 2), t, 0.2, edge, 13, tight=tight)

    def cloth(self, rows, paint, back, away, thick=0.6, edge=0.16, to="#ffffff"):
        """Hanging panel from rows of points, with its own lining colour."""
        return self.finish(grid(rows, paint, "cloth", 0.03).facing(V(away)), thick, 0.18, edge, 14, back, back, to, golden=False)

    def bell(self, R, H, n=12, body=("#4f8f7f", "#6db3a0", "#35685f"), lip="#9a6a3c", inside="#1c1512", rich=True, seed=0, b=None, edge=0.45, gold=True):
        """Bell along +Z with its mouth at z = 0. rich: raised gold bands."""
        g = self.gold
        rnd = random.Random(seed)
        prof = [(0.10, 0.84, None), (0.50, 0.78, None), (0.60, 0.50, None), (0.74, 0.20, None), (0.90, 0.0, lip), (1.0, 0.0, lip), (1.02, 0.055, lip)]
        if rich:
            prof += [(0.915, 0.13, "g1"), (0.945, 0.145, "g0"), (0.905, 0.205, "g2"), (0.86, 0.215, "b"), (0.725, 0.42, "b"), (0.645, 0.655, "g1"), (0.672, 0.668, "g0"), (0.648, 0.72, "g2"), (0.605, 0.73, "b"), (0.525, 0.885, "b"), (0.30, 0.985, "b"), (0.08, 1.0, "b")]
        else:
            prof += [(0.90, 0.15, "b"), (0.72, 0.42, "b"), (0.62, 0.74, "b"), (0.50, 0.90, "b"), (0.12, 1.0, "b")]
        ring = lambda r, z: [P(r * R * math.sin(TAU * (i + 0.5) / n), -r * R * math.cos(TAU * (i + 0.5) / n), z * H) for i in range(n)]
        m = loft([ring(r, z) for r, z, _ in prof], inside, "metal", jit=0.03)
        for j, (_, _, c) in enumerate(prof[:-1]):
            for i in range(n):
                f = j * n + i
                if c in ("g0", "g1", "g2"):
                    m.col[f], m.mat[f] = (g[int(c[1])] if gold else mix(lip, "#ffffff", 0.12)), "gold"
                elif c == "b":
                    m.col[f] = rnd.choice(body)
                elif c:
                    m.col[f], m.mat[f] = (c if i % 2 else mix(c, "#ffe0b0", 0.12)), "gold"
        m.col[-1] = body[0]
        return m.outward().bevel(b or R * 0.013, 1, angle=36, edge_light=edge, edge_to=self.pale, convex=True, recalc=False)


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


class Arm:
    """LEFT arm in the A-pose. down: degrees below the horizon, elbow and wrist: distance from the
    shoulder, hand: size of the hand (0.244 = a tall man, 0.3 = a giant's fist)."""

    def __init__(self, shoulder, down, elbow, wrist, hand):
        self.sh, self.elbow, self.wrist, self.k = V(shoulder), elbow, wrist, hand
        self.along = V((math.cos(rad(down)), 0, -math.sin(rad(down))))
        self.out = V((math.sin(rad(down)), 0, math.cos(rad(down))))  # out of the back of the hand
        self.grip = self.hand(*GRIP)

    def at(self, a, y, h):
        """a along the arm from the shoulder, y front/back, h towards the back of the hand."""
        return self.sh + self.along * a + self.out * h + V((0, y, 0))

    def hand(self, a, y, h):
        """Hand space in the knight's unit (millimetres of his hand), a from the wrist."""
        return self.at(self.wrist + a * self.k, y * self.k, h * self.k)

    def weapon(self, s, e, f):
        """Weapon space, already in the RIGHT fist: s along the shaft, e towards the edge, f across."""
        v = self.grip + V((0, -1, 0)) * s + self.along * e + self.out * f
        return V((-v.x, v.y, v.z))

    def ring(self, a, h, y, n=10, dh=0.0, slant=0.0):
        """Ring around the arm; slant leans it along the arm on the outside."""
        return [self.at(a + slant * math.cos(t), y * math.sin(t), dh + h * math.cos(t)) for t in (TAU * (i + 0.5) / n for i in range(n))]

    def bones(self, r):
        """Fifteen finger bones per hand."""
        for sd, s in (("Left", 1), ("Right", -1)):
            m = lambda p: V((p.x * s, p.y, p.z))
            lines = [(f"{sd}Hand{n}", finger_line(n)) for n in FINGERS] + [(f"{sd}HandThumb", THUMB)]
            for name, l in lines:
                par = f"{sd}Hand"
                for i in range(3):
                    r.add(f"{name}{i+1}", m(self.hand(*l[i])), m(self.hand(*l[i + 1])), par)
                    par = f"{name}{i+1}"

    def fighter(self, k):
        """What `Fighter` wants to know about the hands, k: unit in metres."""
        return dict(arm=self.along, out=self.out, fingers={n: [self.hand(*q) * k for q in finger_line(n)] for n in FINGERS}, thumb=[self.hand(*q) * k for q in THUMB], grip=self.grip * k)

    def gauntlet(self, smith, plate, soft, rim=None, tips=None, claws=False, fat=1.0):
        """Glove with plates on the back of the hand and on every phalanx. plate: (mid, light);
        tips: colours of the last phalanx (gold), claws: they end in a point."""
        HP, out = self.hand, []
        g = rim or smith.gold[0]

        def sec(a, y0, y1, h0, h1, c=0.70):
            ym, yr, hm, hr = (y0 + y1) / 2, (y1 - y0) / 2, (h0 + h1) / 2, (h1 - h0) / 2
            return [HP(a, ym + yr * u, hm + hr * v) for u, v in ((-c, -1), (c, -1), (1, -0.4), (1, 0.45), (c, 1), (-c, 1), (-1, 0.45), (-1, -0.4))]
        palm = loft([sec(-12, -23, 23, -17, 12), sec(12, -25, 25, -18, 15), sec(40, -31, 31, -19, 16), sec(56, -34, 33, -16, 14), sec(70, -33, 31, -11, 12)], soft, "leather", jit=0.05)
        out.append(palm.bevel(0.2, 1, angle=24, edge_light=0.14, edge_to="#8d8b9f", convex=True, recalc=False).bind("LeftHand"))
        p = dict(a=HP(-3, 0, 24), b=HP(46, 0, 30), c=HP(-3, -19, 21), d=HP(44, -27, 26), e=HP(2, -28, 3), f=HP(41, -40, 2), t=HP(63, 0, 25))
        p.update({f"{k}'": V((v.x, -v.y, v.z)) for k, v in list(p.items()) if k in "cdef"})
        f = [("a b d c", plate[1]), ("c d f e", plate[0]), ("b t d", plate[1]), ("a b d' c'", plate[1]), ("c' d' f' e'", plate[0]), ("b t d'", plate[1])]
        w = (1.5, g, 0.2, 0.3, "gold")
        out.append(smith.finish(rimmed(p, f, {k: w for k in ("t d", "d f", "t d'", "d' f'")}, HP(24, 0, -15)), 0.9, 0.14, 0.5, 14, tight=True).bind("LeftHand"))

        def seg(a, b, w0, w1, h0, h1, bone, tip=False):
            a, b = V(a), V(b)
            d = (b - a).normalized()
            s = V((-d.y, d.x, 0)).normalized()
            n = d.cross(s)
            n = n if n.z > 0 else -n
            ks = ((-0.06, 0.78, 0), (0.0, 1.0, 0), (0.88, 0.98, 0), (1.05, 0.72, 0))
            if tip:
                ks = ((-0.06, 0.8, 0), (0.0, 1.06, 0), (0.45, 0.82, 1.6), (1.06, 0.05, -3.2)) if claws else ((-0.06, 0.8, 0), (0.0, 1.05, 0), (0.7, 1.0, 0), (1.0, 0.66, -0.6))
            rs = []
            for t, k, up in ks:
                c = a.lerp(b, t) + n * up
                u = min(max(t, 0), 1)
                ww, hh = (w0 + (w1 - w0) * u) * k * fat, (h0 + (h1 - h0) * u) * k * fat
                rs.append([HP(*(c + s * x * ww + n * y * hh)) for x, y in ((-0.7, -1), (0.7, -1), (1, 0.1), (0.55, 1.05), (-0.55, 1.05), (-1, 0.1))])
            m = loft(rs, soft, "leather", jit=0.05)
            gold = tip and tips
            hi, lo = (tips[1], tips[0]) if gold else (plate[1], plate[0])
            m.paint(lambda c, nn: hi if nn.dot(self.out) > 0.75 else lo, "gold" if gold else "metal", where=lambda c, nn: (tip and claws) or nn.dot(self.out) > 0.15)
            return (m.bevel(0.12, 1, angle=34, edge_light=0.35, edge_to=smith.warm, convex=True, recalc=False) if tip else m).bind(bone)

        for n in FINGERS:
            l, hw = finger_line(n), FINGERS[n][3]
            a, y = l[0].x, l[0].y
            out.append(seg((a - 22, y * 0.9, 4), (a - 1.5, y, 2), hw * 0.92, hw, 11.5, 10.5, "LeftHand"))
            for i in range(3):
                k0, k1 = 1 - 0.07 * i, 1 - 0.07 * (i + 1)
                out.append(seg(l[i], l[i + 1], hw * k0, hw * k1 * 0.97, 9.6 * k0, 9.0 * k1, f"LeftHand{n}{i+1}", i == 2))
        for i, (w0, w1, h0, h1) in enumerate(((13, 10.5, 12, 10), (10, 9, 9.5, 8.6), (9, 7.6, 8.6, 7))):
            out.append(seg(THUMB[i], THUMB[i + 1], w0, w1, h0, h1, f"LeftHandThumb{i+1}", i == 2))
        return out


def limb(x, y, z, rx, ry, n=10):
    """Ring around a leg."""
    return [P(x + rx * math.sin(t), y - ry * math.cos(t), z) for t in (TAU * (i + 0.5) / n for i in range(n))]
