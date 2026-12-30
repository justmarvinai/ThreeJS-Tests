"""Things heroes wear and carry: straps, chains, shafts, boots, fur, cloth, stitches.

`Maker` is the `Smith` of the armour kit with a bigger workshop. Everything returns a `Mesh`
without weights; bind it to a bone afterwards. Unit while modelling: centimetres, Z up, the
figure looks to -Y, its left side is +X. Left parts are written, right ones are `mirrored()`.
"""
from __future__ import annotations

import math
import random

from mathutils import Matrix, Vector

from .anim import TAU, rad
from .armor import P, Smith
from .geo import Mesh, decal, grid, ico, loft, merge, mix, plate, stroke, tube

V = Vector


def mottle(m, cols, seed=0, mat=None, where=None):
    """Every face takes one of a few related colours."""
    rnd = random.Random(seed)
    return m.paint(lambda c, n: rnd.choice(cols), mat, where)


def _pair(a, b, up):
    a, b = V(a), V(b)
    t = (b - a).normalized()
    u = V(up)
    u = u - t * u.dot(t)
    u = (u if u.length > 1e-4 else t.orthogonal()).normalized()
    return t, t.cross(u), u


class Maker(Smith):
    """iron: (mid, light, dark, rim) of the plain metal, strap: (mid, dark) of the leather,
    wood: (mid, light, dark). gold: the noble metal of this hero, brass or silver as well."""

    def __init__(self, iron=("#5b5e63", "#74777c", "#404247", "#9b9ea3"), strap=("#5a4030", "#3a2820"), wood=("#6b4d34", "#85633f", "#49331f"), **kw):
        super().__init__(**kw)
        self.iron, self.strap, self.wood = iron, strap, wood

    # -- metal ------------------------------------------------------------------
    def rivet(self, p, n, r=0.9, col=None, mat="gold"):
        """Low dome on a plate at p, looking along n."""
        col = col or self.gold[1]
        n = V(n).normalized()
        s = n.orthogonal().normalized()
        t = n.cross(s)
        rg = lambda rr, h: [V(p) + n * h + (s * math.cos(TAU * i / 5) + t * math.sin(TAU * i / 5)) * rr for i in range(5)]
        return loft([rg(r, -0.3), rg(r * 0.55, r * 0.6)], mix(col, "#000000", 0.28), mat, cap=(False, True), jit=0.05).paint(col, where=lambda c, nn: nn.dot(n) > 0.9)

    def loop(self, c, a, b, r, w, n=7, col=None, start=0.0, end=math.pi, mat="gold"):
        """Handle: arc in the plane of a and b around c, from start to end."""
        a, b = V(a), V(b)
        path = [V(c) + a * (r[0] * math.cos(start + (end - start) * i / n)) + b * (r[1] * math.sin(start + (end - start) * i / n)) for i in range(n + 1)]
        return self.golden(tube(path, w, 5, col or self.gold[0], mat, up=a.cross(b), jit=0.04), 0.1)

    def ring(self, c, axis, R, r=0.8, n=10, col=None, mat="gold", flat=1.0):
        """Closed ring around `axis`; flat > 1 makes it a band."""
        a = V(axis).normalized()
        s = a.orthogonal().normalized()
        t = a.cross(s)
        rs = []
        for i in range(n):
            d = s * math.cos(TAU * i / n) + t * math.sin(TAU * i / n)
            q = V(c) + d * R
            rs.append([q + d * r, q + a * r * flat, q - d * r, q - a * r * flat])
        return self.golden(loft(rs, col or self.gold[0], mat, closed=True, jit=0.05), min(0.12, r * 0.2))

    def chain(self, p0, p1, size=3.4, thick=0.62, cols=None, mat="metal"):
        """Row of diamond-shaped links, each turned a quarter against the one before."""
        cols = cols or (self.iron[1], self.iron[0])
        p0, p1 = V(p0), V(p1)
        d = p1 - p0
        n = max(int(d.length / (size * 1.45)), 1)
        ax = d.normalized()
        u = ax.orthogonal().normalized()
        w = ax.cross(u)
        out = []
        for i in range(n):
            c = p0 + d * ((i + 0.5) / n)
            s = u if i % 2 else w
            o = ax.cross(s)
            rings = []
            for q in (c + ax * size, c + s * size * 0.56, c - ax * size, c - s * size * 0.56):
                v = (q - c).normalized()
                rings.append([q + v * thick, q + o * thick, q - v * thick, q - o * thick])
            out.append(loft(rings, cols[i % 2], mat, closed=True, jit=0.08))
        return merge(out)

    def band(self, p, d, w, h, t=2.0, col=None, rim=None, up=(0, 1, 0), mat="metal"):
        """Strap of metal around a square timber or belt with half sizes w, h that runs along d."""
        ax, s, u = _pair(p, V(p) + V(d), up)
        rg = lambda z, k: [V(p) + ax * z + s * x * (w + k) + u * y * (h + k) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        col, rim = col or self.iron[0], rim or self.iron[3]
        return loft([rg(-t, -0.3), rg(-t * 0.8, 0.7), rg(t * 0.8, 0.7), rg(t, -0.3)], col, mat, cols=[rim, col, rim], jit=0.03, cap=(False, False)).outward()

    # -- wood ---------------------------------------------------------------------
    def beam(self, a, b, w, h, cols=None, up=(0, 0, 1), rough=0.0, seed=0, edge="#d8b48a"):
        """Timber from a to b with half sizes w, h. rough: how uneven an axe left it."""
        cols = cols or self.wood
        ax, s, u = _pair(a, b, up)
        rnd = random.Random(seed)
        j = lambda: rnd.uniform(-rough, rough)
        n = 4 if rough else 2
        rs = [[V(a).lerp(V(b), i / (n - 1)) + s * (x * w + j()) + u * (y * h + j()) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for i in range(n)]
        m = loft(rs, cols[0], "wood", jit=0.08)
        return self.edges(mottle(m, cols[:2], seed), 0.24, 0.28, 24, edge)

    # -- shafts: along +X, x = s, y = towards the edge, z = across; `Arm.weapon` puts them into the fist
    def rod(self, prof, n=8, mat="wood", cols=None, phase=0.5, flat=0.9, edge=None, e=0.4, b=0.14, bend=None):
        """Turned piece: prof = [(s, radius)], cols per section. bend(s) -> (y, z) offset."""
        cols = cols or [self.wood[i % 2] for i in range(len(prof) - 1)]
        off = bend or (lambda s: (0, 0))
        rs = [[V((s, off(s)[0] + r * math.cos(a), off(s)[1] + r * flat * math.sin(a))) for a in (TAU * (i + phase) / n for i in range(n))] for s, r in prof]
        return loft(rs, cols[0], mat, cols=cols, jit=0.04).outward().bevel(b, 1, angle=16, edge_light=e, edge_to=edge or self.warm, convex=True, recalc=False)

    def winding(self, s0, s1, r, step=4.2, cols=None, flat=0.9, slant=1.2, bend=None):
        """Leather or cord wound around a shaft from s0 to s1."""
        lit, dark = cols or (mix(self.strap[0], "#ffffff", 0.12), self.strap[1])
        off = bend or (lambda s: (0, 0))
        out, s = [], s0 + step / 2
        while s < s1:
            rg = lambda ds, rr: [V((s + ds + slant * math.sin(TAU * k / 8), off(s)[0] + rr * math.cos(TAU * k / 8), off(s)[1] + rr * flat * math.sin(TAU * k / 8))) for k in range(8)]
            h = step * 0.27
            out.append(loft([rg(-h, r), rg(-h * 0.6, r + 0.45), rg(h * 0.6, r + 0.45), rg(h, r)], lit, "leather", cap=(False, False), cols=[dark, lit, dark], jit=0.06).outward())
            s += step
        return merge(out)

    # -- cloth and leather ------------------------------------------------------------
    def soft(self, rings, cols, mat="cloth", angle=20, b=0.3, light=0.14, to="#ffffff", cap=(True, True), rough=0.0, seed=0, jit=0.05):
        """Garment from rings: faint edges, a little uneven if `rough`. cols: one colour or one per band."""
        cols = [cols] * (len(rings) - 1) if isinstance(cols, str) else cols
        m = loft(rings, cols[0], mat, cols=cols, cap=cap, jit=jit)
        if rough:
            m.noise(rough, seed)
        return m.outward().bevel(b, 1, angle=angle, edge_light=light, edge_to=to, convex=True, recalc=False)

    def panel(self, at, us, vs, paint, back, away, tear=None, thick=0.6, edge=0.16, to="#ffffff"):
        """Hanging cloth: at(u, v) -> point, columns us, rows vs (0 = top, 1 = hem).
        tear: per column how far the hem reaches (1 = whole). Returns (mesh, bvh for signs)."""
        tear = tear or [1.0] * len(us)
        rows = [[at(u, v * (1 + (t - 1) * v ** 3)) for u, t in zip(us, tear)] for v in vs]
        return self.cloth(rows, paint, back, away, thick, edge, to), grid(rows, back, "cloth").facing(V(away)).bvh()

    def strap_line(self, tree, line, width, o, d, up=(0, 0, 1), col=None, lift=0.35, step=3.0, thick=0.5, mat="leather"):
        """Belt that follows a surface: a stroke of even width with pale edges."""
        col = col or self.strap[0]
        m = stroke(tree, line, width, o, d, up, lift, mix(col, "#000000", 0.3), mat, False, step, thick)
        return m.join(stroke(tree, line, width * 0.72, o, d, up, lift + 0.12, col, mat, False, step, thick))

    def stitches(self, tree, line, o, d, up=(0, 0, 1), gap=2.0, size=1.6, width=0.45, col="#d8c9a4", lift=0.3, mat="cloth", cross=False):
        """Short threads across a seam."""
        pts = [V((x, y)) for x, y in line]
        out, left = [], gap / 2
        for a, b in zip(pts, pts[1:]):
            l = (b - a).length
            t = (b - a) / l
            n = V((-t.y, t.x))
            while left < l:
                c = a + t * left
                for q in ((n + t * 0.35, n - t * 0.35) if cross else (n + t * 0.2,)):
                    out.append(stroke(tree, [tuple(c - q * size / 2), tuple(c + q * size / 2)], width, o, d, up, lift, col, mat, False, 2, 0.2))
                left += gap
            left -= l
        return merge(out)

    def patch(self, tree, c, w, h, o, d, up=(0, 0, 1), col="#7a6a4c", lift=0.28, thread="#d8c9a4", turn=0.0, mat="cloth"):
        """Square of other cloth sewn on, with its stitches."""
        co, si = math.cos(rad(turn)), math.sin(rad(turn))
        q = [(c[0] + x * w * co - y * h * si, c[1] + x * w * si + y * h * co) for x, y in ((-0.5, -0.46), (0.48, -0.5), (0.5, 0.47), (-0.46, 0.5))]
        m = decal(tree, q, o, d, up, lift, col, mat, 0.15)
        return m.join(self.stitches(tree, q + q[:1], o, d, up, gap=1.7, size=1.3, width=0.38, col=thread, lift=lift + 0.15))

    def pouch(self, w=7.0, h=8.0, d=4.0, col=None, seed=0):
        """Belt bag: hangs below the origin, its lid looks to -Y."""
        col = col or self.strap[0]
        hi, lo = mix(col, "#ffffff", 0.14), mix(col, "#000000", 0.3)
        sec = lambda z, k, dy: [P(x * w / 2 * k, y * d / 2 * k + dy, z) for x, y in ((-1, -0.6), (-0.6, -1), (0.6, -1), (1, -0.6), (1, 1), (-1, 1))]
        m = self.soft([sec(-h, 0.74, 0), sec(-h * 0.8, 1.0, 0), sec(-h * 0.3, 1.02, 0), sec(0, 0.82, 0.2)], [lo, col, col], "leather", light=0.3, to=self.warm)
        lid = [P(-w * 0.52, -d * 0.1, 0.5), P(w * 0.52, -d * 0.1, 0.5), P(w * 0.54, -d * 0.62, -0.6), P(-w * 0.54, -d * 0.62, -0.6), P(w * 0.46, -d * 0.66, -h * 0.42), P(-w * 0.46, -d * 0.66, -h * 0.42), P(0, -d * 0.72, -h * 0.60)]
        l = Mesh()
        l.v = lid
        for f, c in (((0, 1, 2, 3), hi), ((3, 2, 4, 5), hi), ((5, 4, 6), hi)):
            l.add_face(f, c, "leather")
        l.w = [{} for _ in lid]
        m.join(self.finish(l.facing(P(0, d, -h * 0.4)), 0.6, 0.14, 0.4, 14, lo, lo, golden=False))
        return m.join(self.rivet(P(0, -d * 0.76, -h * 0.46), (0, -1, 0.1), 0.75))

    def buckle(self, w=5.0, h=5.6, t=1.2, col=None, mat="gold"):
        """Square frame with a tongue, looks to -Y, centred."""
        col = col or self.gold[0]
        bars = [plate([(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, -h / 2 + t), (-w / 2, -h / 2 + t)], t, col, mat), plate([(-w / 2, h / 2 - t), (w / 2, h / 2 - t), (w / 2, h / 2), (-w / 2, h / 2)], t, col, mat),
                plate([(-w / 2, -h / 2 + t), (-w / 2 + t, -h / 2 + t), (-w / 2 + t, h / 2 - t), (-w / 2, h / 2 - t)], t, col, mat), plate([(w / 2 - t, -h / 2 + t), (w / 2, -h / 2 + t), (w / 2, h / 2 - t), (w / 2 - t, h / 2 - t)], t, col, mat),
                plate([(-w / 2 + t, -t * 0.35), (w / 2, -t * 0.35), (w / 2, t * 0.35), (-w / 2 + t, t * 0.35)], t * 0.7, mix(col, "#ffffff", 0.2), mat).move(0, -t * 0.4, 0)]
        return merge([self.golden(b, 0.12) for b in bars])

    def boot(self, x=16.0, y=1.5, top=34.0, col="#4a3527", sole="#241a14", cuff=None, k=1.0, toe=1.0, out=0.15, shaft=(7.4, 8.6), straps=(), seed=0):
        """Leather boot of the left leg: two meshes, foot (bind along Foot and ToeBase) and shaft
        (bind to Leg). x, y: ankle; k: size of the foot; top: height of the shaft; cuff: colour of a
        turned-down top; straps: heights with a strap; toe < 1 blunter, > 1 pointed."""
        hi, lo = mix(col, "#ffffff", 0.10), mix(col, "#000000", 0.22)
        cx = lambda yy: x + (y - yy) * out

        def sec(yy, h, w, base=2.2, c=0.62):
            c0 = cx(yy)
            return [P(c0 - w, yy, base), P(c0 + w, yy, base), P(c0 + w * 1.04, yy, base + (h - base) * 0.45), P(c0 + w * c, yy, h), P(c0 - w * c, yy, h), P(c0 - w * 1.04, yy, base + (h - base) * 0.45)]
        L = lambda d: y - d * k
        foot = self.soft([sec(L(-8.6), 10.5, 4.6 * k, 2.6), sec(L(-7.0), 13.0, 6.2 * k), sec(L(0), 14.5, 6.6 * k), sec(L(7), 12.6, 6.6 * k), sec(L(14), 9.4, 7.2 * k), sec(L(20), 7.8, 7.4 * k), sec(L(25.5), 6.4, 6.2 * k / toe ** 0.5), sec(L(28.5 + 2.5 * (toe - 1)), 4.6, 3.6 * k / toe, 2.6)],
                         [lo, lo, col, col, hi, col, hi], "leather", 22, 0.24, 0.3, self.warm, seed=seed)
        slab = lambda yy, w, z0, z1: [P(cx(yy) - w, yy, z0), P(cx(yy) + w, yy, z0), P(cx(yy) + w, yy, z1), P(cx(yy) - w, yy, z1)]
        foot.join(self.solid(loft([slab(L(-9.4), 4.8 * k, 0.4, 2.8), slab(L(-7), 6.6 * k, 0, 2.8), slab(L(3), 6.6 * k, 0, 2.8), slab(L(4), 6.6 * k, 1.0, 2.6), slab(L(11), 7.2 * k, 0, 2.4), slab(L(20), 7.8 * k, 0, 2.4), slab(L(26), 6.4 * k / toe ** 0.5, 0, 2.6), slab(L(29.4 + 2.5 * (toe - 1)), 3.6 * k / toe, 0.8, 3.0)], sole, "leather", jit=0.03), 0.18, 0.2, 20))
        o8 = lambda z, a, b: [P(x - 0.02 * (z - 11) + a * math.sin(t), y - b * math.cos(t), z) for t in (TAU * (i + 0.5) / 8 for i in range(8))]
        a, b = shaft
        rings = [o8(9, a * 0.84, b * 0.86), o8(15, a * 0.84, b * 0.84), o8(top * 0.6, a * 0.98, b * 1.02), o8(top, a * 1.06, b * 1.10)]
        up = self.soft(rings, [lo, col, hi], "leather", 24, 0.26, 0.28, self.warm, cap=(False, True), rough=0.25, seed=seed + 1)
        if cuff:
            up.join(self.soft([o8(top - 7.5, a * 1.16, b * 1.20), o8(top - 7.0, a * 1.24, b * 1.28), o8(top + 0.8, a * 1.20, b * 1.24), o8(top + 1.0, a * 1.02, b * 1.06)], [mix(cuff, "#000000", 0.3), cuff, mix(cuff, "#ffffff", 0.14)], "leather", 24, 0.24, 0.3, self.warm, cap=(False, False), rough=0.3, seed=seed + 2))
        for z in straps:
            w = 0.9 + 0.1 * (z - 11) / max(top - 11, 1)
            up.join(self.soft([o8(z - 1.3, a * w, b * w), o8(z - 1.0, a * w * 1.12, b * w * 1.12), o8(z + 1.0, a * w * 1.12, b * w * 1.12), o8(z + 1.3, a * w, b * w)], [self.strap[1], self.strap[0], self.strap[1]], "leather", 24, 0.12, 0.3, self.warm, cap=(False, False)))
            up.join(self.buckle(3.0, 3.4, 0.8).move(cx(y), y - b * w * 1.16, z))
        return foot, up

    # -- hair, fur, straw -----------------------------------------------------------------
    def tufts(self, spots, length, width, cols, mat="hair", seed=0, droop=0.35, sides=3, spread=0.35):
        """Pointed locks: spots = [(root, direction)]. Fur collars, thatch, manes."""
        rnd = random.Random(seed)
        out = []
        for p, d in spots:
            p, d = V(p), V(d).normalized()
            d = (d + V([rnd.uniform(-spread, spread) for _ in range(3)])).normalized()
            l = length * rnd.uniform(0.7, 1.2)
            w = width * rnd.uniform(0.8, 1.2)
            c = rnd.choice(cols)
            q = p + d * l * 0.55 + V((0, 0, -droop * l * 0.12))
            e = p + d * l + V((0, 0, -droop * l * 0.5))
            out.append(tube([p - d * l * 0.12, q, e], [w, w * 0.72, 0.05], sides, c, mat, jit=0.08))
        return merge(out)

    def coil(self, rings, r, cols, mat="cloth", n=12, seed=0):
        """Stack of ropes: rings = [(centre, axis, radius)]. Straw hives, coiled line."""
        rnd = random.Random(seed)
        out = []
        for c, a, R in rings:
            m = self.ring(c, a, R, r, n, cols[0], mat)
            out.append(mottle(m, cols, rnd.random()))
        return merge(out)


def glowing(m, cols, seed=0):
    """Facets of light in a few neighbouring colours."""
    return mottle(m, cols, seed, "glow")


def onto(arm, m, bone="Weapon", left=False):
    """A part built along a shaft (x = along, y = towards the edge, z = across) into the right fist,
    or into the left one (bone "Offhand")."""
    if left:
        f = lambda v: arm.grip + V((0, -1, 0)) * v.x + arm.along * v.y + arm.out * v.z
    else:
        f = lambda v: arm.weapon(v.x, v.y, v.z)
    return m.map(f).outward().bind(bone)
