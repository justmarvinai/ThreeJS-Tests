"""Mesh toolkit. Every part is a `Mesh`: plain vertices/faces plus per-face colour,
material and smoothing, and per-vertex bone weights. Parts are merged at export.

Space: Blender coordinates. Z up, the model faces -Y, its LEFT side is +X. Metres.
"""
from __future__ import annotations

import math
import random
from typing import Callable, Iterable, Sequence

import bpy  # noqa: F401  (must come first: it provides bmesh and mathutils)
import bmesh
from mathutils import Matrix, Quaternion, Vector
from mathutils.bvhtree import BVHTree

V = Vector


def hex_rgb(h: str) -> tuple[float, float, float]:
    """'#rrggbb' -> linear RGB."""
    h = h.lstrip("#")
    out = []
    for i in (0, 2, 4):
        c = int(h[i : i + 2], 16) / 255
        out.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
    return tuple(out)


def mix(a: str, b: str, t: float) -> str:
    a, b = a.lstrip("#"), b.lstrip("#")
    return "#" + "".join(
        f"{round(int(a[i:i+2],16)*(1-t)+int(b[i:i+2],16)*t):02x}" for i in (0, 2, 4)
    )


def dark(c: str, t: float = 0.25) -> str:
    return mix(c, "#0c0a18", t)


def light(c: str, t: float = 0.25) -> str:
    return mix(c, "#fff6e0", t)


class Mesh:
    def __init__(self):
        self.v: list[Vector] = []
        self.f: list[tuple[int, ...]] = []
        self.col: list[str] = []
        self.mat: list[str] = []
        self.smooth: list[bool] = []
        self.w: list[dict[str, float]] = []
        self.jit: list[float] = []

    # -- construction -------------------------------------------------
    def add_face(self, idx, col, mat="matte", smooth=False, jit=0.035):
        self.f.append(tuple(idx))
        self.col.append(col)
        self.mat.append(mat)
        self.smooth.append(smooth)
        self.jit.append(jit)

    def copy(self) -> "Mesh":
        m = Mesh()
        m.v = [v.copy() for v in self.v]
        m.f = list(self.f)
        m.col, m.mat = list(self.col), list(self.mat)
        m.smooth, m.jit = list(self.smooth), list(self.jit)
        m.w = [dict(w) for w in self.w]
        return m

    def join(self, *others: "Mesh") -> "Mesh":
        for o in others:
            n = len(self.v)
            if len(self.w) < n:
                self.w += [{} for _ in range(n - len(self.w))]
            self.v += [v.copy() for v in o.v]
            self.w += [dict(w) for w in o.w] or [{} for _ in o.v]
            if len(self.w) < len(self.v):
                self.w += [{} for _ in range(len(self.v) - len(self.w))]
            self.f += [tuple(i + n for i in f) for f in o.f]
            self.col += o.col
            self.mat += o.mat
            self.smooth += o.smooth
            self.jit += o.jit
        return self

    # -- transforms ---------------------------------------------------
    def map(self, fn: Callable[[Vector], Vector]) -> "Mesh":
        self.v = [V(fn(v)) for v in self.v]
        return self

    def move(self, x=0.0, y=0.0, z=0.0) -> "Mesh":
        d = V(x) if hasattr(x, "__len__") else V((x, y, z))
        return self.map(lambda v: v + d)

    def scale(self, x=1.0, y=None, z=None) -> "Mesh":
        y = x if y is None else y
        z = x if z is None else z
        self.map(lambda v: V((v.x * x, v.y * y, v.z * z)))
        if x * y * z < 0:
            self.f = [tuple(reversed(f)) for f in self.f]
        return self

    def rot(self, x=0.0, y=0.0, z=0.0, about=(0, 0, 0)) -> "Mesh":
        """Euler degrees, applied X, then Y, then Z."""
        m = (
            Matrix.Rotation(math.radians(z), 3, "Z")
            @ Matrix.Rotation(math.radians(y), 3, "Y")
            @ Matrix.Rotation(math.radians(x), 3, "X")
        )
        o = V(about)
        return self.map(lambda v: m @ (v - o) + o)

    def aim(self, direction, up=(0, 0, 1)) -> "Mesh":
        """Rotate so local +Z points along `direction`."""
        d = V(direction).normalized()
        q = d.to_track_quat("Z", "Y")
        return self.map(lambda v: q @ v)

    def mirrored(self) -> "Mesh":
        m = self.copy()
        m.v = [V((-v.x, v.y, v.z)) for v in m.v]
        m.f = [tuple(reversed(f)) for f in m.f]

        def flip(n: str) -> str:
            if n.startswith("Left"):
                return "Right" + n[4:]
            if n.startswith("Right"):
                return "Left" + n[5:]
            return n

        m.w = [{flip(k): x for k, x in w.items()} for w in m.w]
        return m

    # -- painting -----------------------------------------------------
    def centers(self):
        for i, f in enumerate(self.f):
            pts = [self.v[k] for k in f]
            c = sum(pts, V((0, 0, 0))) / len(pts)
            n = V((0, 0, 0))
            for a, b in zip(pts, pts[1:] + pts[:1]):  # Newell
                n.x += (a.y - b.y) * (a.z + b.z)
                n.y += (a.z - b.z) * (a.x + b.x)
                n.z += (a.x - b.x) * (a.y + b.y)
            yield i, c, (n.normalized() if n.length > 1e-12 else V((0, 0, 1)))

    def paint(self, col=None, mat=None, where=None, smooth=None, jit=None) -> "Mesh":
        """Recolour faces. `col` may be a hex or fn(center, normal)->hex|None.
        `where` is fn(center, normal)->bool."""
        for i, c, n in self.centers():
            if where and not where(c, n):
                continue
            if col is not None:
                k = col(c, n) if callable(col) else col
                if k:
                    self.col[i] = k
            if mat is not None:
                self.mat[i] = mat
            if smooth is not None:
                self.smooth[i] = smooth
            if jit is not None:
                self.jit[i] = jit
        return self

    # -- skinning -----------------------------------------------------
    def bind(self, bone) -> "Mesh":
        """bone: a bone name (rigid) or fn(pos)->{bone: weight}."""
        self.w = [dict(bone(v)) if callable(bone) else {bone: 1.0} for v in self.v]
        return self

    # -- queries ------------------------------------------------------
    def bounds(self):
        xs, ys, zs = zip(*[tuple(v) for v in self.v])
        return V((min(xs), min(ys), min(zs))), V((max(xs), max(ys), max(zs)))

    def bvh(self) -> BVHTree:
        return BVHTree.FromPolygons(self.v, self.f)

    # -- bmesh round trip ---------------------------------------------
    def to_bm(self):
        bm = bmesh.new()
        ci = bm.faces.layers.int.new("cid")
        key = {}
        self._keys = []
        vs = [bm.verts.new(v) for v in self.v]
        for f, *attrs in zip(self.f, self.col, self.mat, self.smooth, self.jit):
            try:
                face = bm.faces.new([vs[i] for i in f])
            except ValueError:
                continue
            k = tuple(attrs)
            if k not in key:
                key[k] = len(self._keys)
                self._keys.append(k)
            face[ci] = key[k]
        bm.normal_update()
        return bm, ci

    def from_bm(self, bm, ci, keys, new_key=None) -> "Mesh":
        self.__init__()
        bm.verts.index_update()
        self.v = [v.co.copy() for v in bm.verts]
        for f in bm.faces:
            k = keys[f[ci]] if f[ci] >= 0 else new_key
            self.f.append(tuple(v.index for v in f.verts))
            for lst, a in zip((self.col, self.mat, self.smooth, self.jit), k):
                lst.append(a)
        bm.free()
        return self

    def bevel(self, width=0.01, segments=1, angle=25.0, edge_light=0.0, profile=0.5, edge_to="#fff6e0", convex=False, max_angle=181.0, recalc=True) -> "Mesh":
        """Bevel every edge sharper than `angle`. `edge_light` > 0 paints the new
        faces lighter (towards `edge_to`): the painted highlight that makes low-poly
        edges read. `convex` leaves inner corners alone, `max_angle` leaves out the sharper
        edges. Open sheets need recalc=False, or their faces may turn around."""
        bm, ci = self.to_bm()
        keys = self._keys
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
        if recalc:
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        edges = [
            e
            for e in bm.edges
            if len(e.link_faces) == 2 and math.radians(angle) < e.calc_face_angle(0) <= math.radians(max_angle) and (not convex or e.is_convex)
        ]
        r = bmesh.ops.bevel(
            bm, geom=edges, offset=width, offset_type="OFFSET", segments=segments,
            profile=profile, affect="EDGES", clamp_overlap=True, material=-1,
        )
        if edge_light:
            mapped = {}
            for f in r["faces"]:
                if not f.is_valid:
                    continue
                k = f[ci]
                if k not in mapped:
                    c, *rest = keys[k]
                    mapped[k] = len(keys)
                    keys.append((mix(c, edge_to, edge_light), *rest))
                f[ci] = mapped[k]
        return self.from_bm(bm, ci, keys)

    def cut(self, point, normal, fill_col=None) -> "Mesh":
        """Slice away everything on the +normal side and cap the hole."""
        bm, ci = self.to_bm()
        keys = self._keys
        geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
        r = bmesh.ops.bisect_plane(bm, geom=geom, plane_co=V(point), plane_no=V(normal), clear_outer=True)
        edges = [e for e in r["geom_cut"] if isinstance(e, bmesh.types.BMEdge)]
        if edges:
            fr = bmesh.ops.contextual_create(bm, geom=edges)
            base = keys[0]
            keys.append(((fill_col or base[0]), *base[1:]))
            for f in fr["faces"]:
                f[ci] = len(keys) - 1
        return self.from_bm(bm, ci, keys)

    def subdivide(self, levels=1, smooth=0.0) -> "Mesh":
        bm, ci = self.to_bm()
        keys = self._keys
        bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=levels, use_grid_fill=True, smooth=smooth)
        return self.from_bm(bm, ci, keys)

    def solidify(self, t: float) -> "Mesh":
        """Give an open sheet thickness, offset along inverse normals."""
        bm, ci = self.to_bm()
        keys = self._keys
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=t)
        return self.from_bm(bm, ci, keys).outward()

    def facing(self, away) -> "Mesh":
        """Turn every face of an open sheet away from the point `away`."""
        o = V(away)
        flip = {i for i, c, n in self.centers() if n.dot(c - o) < 0}
        self.f = [tuple(reversed(f)) if i in flip else f for i, f in enumerate(self.f)]
        return self

    def weld(self, dist=1e-4) -> "Mesh":
        """Merge vertices at the same place (needed before `shell` on joined halves)."""
        seen, remap, keep = {}, [], []
        for i, v in enumerate(self.v):
            k = tuple(round(c / dist) for c in v)
            if k not in seen:
                seen[k] = len(keep)
                keep.append(i)
            remap.append(seen[k])
        faces = [(tuple(dict.fromkeys(remap[i] for i in f)), *a) for f, *a in zip(self.f, self.col, self.mat, self.smooth, self.jit)]
        faces = [f for f in faces if len(f[0]) > 2]
        self.v = [self.v[i] for i in keep]
        self.w = [self.w[i] if i < len(self.w) else {} for i in keep]
        self.f, self.col, self.mat, self.smooth, self.jit = (list(x) for x in zip(*faces))
        return self

    def shell(self, t: float, edge=None, inner=None) -> "Mesh":
        """Give an open sheet thickness `t` inwards. `edge` and `inner` colour the rim walls
        and the back; None keeps the colour of the neighbouring face."""
        n = len(self.v)
        nrm = [V((0, 0, 0)) for _ in self.v]
        fn = {}
        for i, _, k in self.centers():
            fn[i] = k
            f = self.f[i]
            for j, a in enumerate(f):  # weight by corner angle
                p, q, r = self.v[f[j - 1]], self.v[a], self.v[f[(j + 1) % len(f)]]
                nrm[a] += k * (p - q).angle(r - q, 0)
        push = [0.0] * n
        for i, f in enumerate(self.f):  # keep the wall thickness on bent plates
            for a in f:
                push[a] = max(push[a], 1 / max(fn[i].dot(nrm[a].normalized()), 0.5))
        self.v += [v - k.normalized() * t * s for v, k, s in zip(list(self.v), nrm, push)]
        self.w = list(self.w) + [dict(w) for w in self.w]
        edges = {}
        for i, f in enumerate(self.f):
            for a, b in zip(f, f[1:] + f[:1]):
                edges[(a, b)] = i
        for i in range(len(self.f)):
            self.add_face([a + n for a in reversed(self.f[i])], inner or self.col[i], self.mat[i], self.smooth[i], self.jit[i])
        for (a, b), i in edges.items():
            if (b, a) not in edges:
                self.add_face((b, a, a + n, b + n), edge or self.col[i], self.mat[i], False, self.jit[i])
        return self

    def outward(self) -> "Mesh":
        """Turn all faces outwards. Real-time rendering culls back faces, so a part wound
        the wrong way shows its inside. Reverse `f` afterwards for deliberate linings."""
        c = sum(self.v, V((0, 0, 0))) / max(len(self.v), 1)
        vol = 0.0
        for f in self.f:
            a = self.v[f[0]] - c
            for i in range(1, len(f) - 1):
                vol += a.dot((self.v[f[i]] - c).cross(self.v[f[i + 1]] - c))
        if vol < 0:
            self.f = [tuple(reversed(f)) for f in self.f]
        return self

    def noise(self, amp: float, seed=0) -> "Mesh":
        """Displace welded vertices at random; keeps shared vertices together."""
        r = random.Random(seed)
        cache = {}

        def f(v):
            k = tuple(round(c, 4) for c in v)
            if k not in cache:
                cache[k] = V([r.uniform(-amp, amp) for _ in range(3)])
            return v + cache[k]

        return self.map(f)


def merge(parts: Iterable[Mesh]) -> Mesh:
    m = Mesh()
    m.join(*parts)
    return m


# ---------------------------------------------------------------------------
# primitives
# ---------------------------------------------------------------------------

def ring(center, rx, ry=None, n=8, axis=(0, 0, 1), side=(1, 0, 0), power=2.0, phase=0.0, shape=None):
    """Cross-section points. `side` is the direction of the first radius.
    power 2 = ellipse, 4 = boxy. shape: optional fn(angle)->(sx, sy) multiplier."""
    ry = rx if ry is None else ry
    a = V(axis).normalized()
    s = V(side)
    s = (s - a * s.dot(a)).normalized()
    t = a.cross(s)
    c = V(center)
    out = []
    for i in range(n):
        th = 2 * math.pi * (i + phase) / n
        x, y = math.cos(th), math.sin(th)
        x = math.copysign(abs(x) ** (2 / power), x)
        y = math.copysign(abs(y) ** (2 / power), y)
        if shape:
            fx, fy = shape(th)
            x, y = x * fx, y * fy
        out.append(c + s * (x * rx) + t * (y * ry))
    return out


def loft(rings: Sequence[Sequence[Vector]], col="#ffffff", mat="matte", cap=(True, True),
         cols: Sequence[str] | None = None, smooth=False, closed=False, open_side=False, jit=0.035) -> Mesh:
    """Skin consecutive rings. `cols` optionally colours each band."""
    m = Mesh()
    n = len(rings[0])
    for r in rings:
        assert len(r) == n, "all rings need the same vertex count"
        m.v += [V(p) for p in r]
    k = len(rings)
    bands = k if closed else k - 1
    for j in range(bands):
        a, b = j * n, ((j + 1) % k) * n
        c = cols[j] if cols else col
        for i in range(n - 1 if open_side else n):
            i2 = (i + 1) % n
            m.add_face((a + i, a + i2, b + i2, b + i), c, mat, smooth, jit)
    if not closed and not open_side:
        if cap[0]:
            m.add_face(tuple(reversed(range(n))), cols[0] if cols else col, mat, smooth, jit)
        if cap[1]:
            o = (k - 1) * n
            m.add_face(tuple(range(o, o + n)), cols[-1] if cols else col, mat, smooth, jit)
    m.w = [{} for _ in m.v]
    return m if open_side else m.outward()


def frames(path: Sequence[Vector], up=(0, 0, 1)):
    """Parallel-transported frames along a path."""
    pts = [V(p) for p in path]
    tang = []
    for i in range(len(pts)):
        a = pts[max(i - 1, 0)]
        b = pts[min(i + 1, len(pts) - 1)]
        tang.append((b - a).normalized())
    s = V(up)
    if abs(s.dot(tang[0])) > 0.95:
        s = V((1, 0, 0)) if abs(tang[0].x) < 0.9 else V((0, 1, 0))
    s = (s - tang[0] * s.dot(tang[0])).normalized()
    out = [(pts[0], tang[0], s)]
    for i in range(1, len(pts)):
        q = tang[i - 1].rotation_difference(tang[i])
        s = (q @ s).normalized()
        out.append((pts[i], tang[i], s))
    return out


def tube(path, radii, n=6, col="#ffffff", mat="matte", up=(0, 0, 1), power=2.0, phase=0.0, **kw) -> Mesh:
    """Sweep a cross-section along a path. radii: float | list of float | list of (rx, ry)."""
    fr = frames(path, up)
    if not hasattr(radii, "__len__"):
        radii = [radii] * len(fr)
    rings = []
    for (p, t, s), r in zip(fr, radii):
        rx, ry = r if hasattr(r, "__len__") else (r, r)
        rings.append(ring(p, max(rx, 1e-4), max(ry, 1e-4), n, t, s, power, phase))
    return loft(rings, col, mat, **kw)


def bezier(*ctrl, n=8):
    """Sample a Bezier of any degree."""
    ctrl = [V(c) for c in ctrl]
    out = []
    for i in range(n):
        t = i / (n - 1)
        pts = ctrl
        while len(pts) > 1:
            pts = [a.lerp(b, t) for a, b in zip(pts, pts[1:])]
        out.append(pts[0].copy())
    return out


def box(sx, sy, sz, col="#ffffff", mat="matte", taper=(1.0, 1.0), bevel=0.0, segments=1, edge_light=0.0, jit=0.035) -> Mesh:
    """Box centred on the origin; `taper` scales the top face in x and y."""
    x, y, z = sx / 2, sy / 2, sz / 2
    tx, ty = taper
    lo = [V((-x, -y, -z)), V((x, -y, -z)), V((x, y, -z)), V((-x, y, -z))]
    hi = [V((-x * tx, -y * ty, z)), V((x * tx, -y * ty, z)), V((x * tx, y * ty, z)), V((-x * tx, y * ty, z))]
    m = loft([lo, hi], col, mat, jit=jit)
    return m.bevel(bevel, segments, edge_light=edge_light) if bevel else m


def cyl(r, h, n=8, col="#ffffff", mat="matte", r2=None, bevel=0.0, edge_light=0.0, phase=0.5, smooth=False) -> Mesh:
    m = loft([ring((0, 0, -h / 2), r, n=n, phase=phase), ring((0, 0, h / 2), r if r2 is None else r2, n=n, phase=phase)], col, mat, smooth=smooth)
    return m.bevel(bevel, 1, edge_light=edge_light) if bevel else m


def ico(r=1.0, sub=1, col="#ffffff", mat="matte", smooth=False) -> Mesh:
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=r)
    m = Mesh()
    bm.verts.index_update()
    m.v = [v.co.copy() for v in bm.verts]
    for f in bm.faces:
        m.add_face([v.index for v in f.verts], col, mat, smooth)
    m.w = [{} for _ in m.v]
    bm.free()
    return m


def rock(sx, sy, sz, seed=0, col="#8b8f98", mat="stone", cuts=16, depth=(0.70, 0.95), bevel=0.02, edge_light=0.16) -> Mesh:
    """Chiselled boulder: a block with random planes sliced off, then bevelled.
    Gives the clean planar facets of a hand-made low-poly rock."""
    r = random.Random(seed)
    m = box(1, 1, 1, col, mat)
    for _ in range(cuts):
        d = V([r.gauss(0, 1) for _ in range(3)]).normalized()
        h = max(v.dot(d) for v in m.v) * r.uniform(*depth)
        # never slice deeper than 60% of the half-extent
        h = max(h, 0.33)
        m.cut(d * h, d)
    m.scale(sx, sy, sz)
    if bevel:
        m.bevel(bevel, 1, angle=12, edge_light=edge_light)
    m.w = [{} for _ in m.v]
    return m


def gem(r, h, n=6, col="#66e0ff", mat="gem", tip=0.35) -> Mesh:
    """Double-pointed crystal along Z."""
    m = Mesh()
    a = ring((0, 0, 0), r * 0.9, n=n)
    b = ring((0, 0, h * (1 - tip)), r, n=n)
    m = loft([a, b], col, mat, cap=(False, False))
    lo, hi = len(m.v), len(m.v) + 1
    m.v += [V((0, 0, -h * tip * 0.6)), V((0, 0, h))]
    for i in range(n):
        m.add_face((lo, (i + 1) % n, i), col, mat)
        m.add_face((hi, n + i, n + (i + 1) % n), col, mat)
    m.w = [{} for _ in m.v]
    return m.outward()


def plate(poly: Sequence[tuple[float, float]], t: float, col="#ffffff", mat="matte", bevel=0.0, edge_light=0.0) -> Mesh:
    """Extrude a 2D polygon (x, z) to thickness t, facing -Y. Counter-clockwise seen from the front."""
    n = len(poly)
    m = Mesh()
    m.v = [V((x, -t / 2, z)) for x, z in poly] + [V((x, t / 2, z)) for x, z in poly]
    m.add_face(range(n), col, mat)
    m.add_face([n + i for i in reversed(range(n))], col, mat)
    for i in range(n):
        j = (i + 1) % n
        m.add_face((i, n + i, n + j, j), col, mat)
    m.w = [{} for _ in m.v]
    m.outward()
    return m.bevel(bevel, 1, edge_light=edge_light) if bevel else m


def decal(surface: Mesh | BVHTree, poly: Sequence[tuple[float, float]], origin, direction, up=(0, 0, 1),
          lift=0.004, col="#ffffff", mat="matte", thick=0.0, detail=0) -> Mesh:
    """Project a 2D outline onto a surface along `direction`. Faces, runes, eyes, seams.
    poly is in the projection plane: x to the viewer's right, y up."""
    tree = surface if isinstance(surface, BVHTree) else surface.bvh()
    d = V(direction).normalized()
    u = V(up)
    u = (u - d * u.dot(d)).normalized()
    r = d.cross(u)
    o = V(origin)
    m = Mesh()
    n = len(poly)
    pts2 = [V((x, y)) for x, y in poly]
    rings2 = [pts2]
    c = sum(pts2, V((0, 0))) / n
    for k in range(detail):
        f = 1 - (k + 1) / (detail + 1)
        rings2.append([c + (p - c) * f for p in pts2])

    def hit(p):
        s = o + r * p.x + u * p.y
        loc, nrm, *_ = tree.ray_cast(s, d)
        if loc is None:
            loc, nrm, *_ = tree.find_nearest(s)
        return loc - d * lift

    for rg in rings2:
        m.v += [hit(p) for p in rg]
    m.v.append(hit(c))
    for k in range(len(rings2) - 1):
        for i in range(n):
            j = (i + 1) % n
            a, b = k * n, (k + 1) * n
            m.add_face((a + i, a + j, b + j, b + i), col, mat, jit=0)
    a = (len(rings2) - 1) * n
    top = len(m.v) - 1
    for i in range(n):
        m.add_face((a + i, a + (i + 1) % n, top), col, mat, jit=0)
    # orient towards the viewer
    s = 0.0
    for _, _, nn in m.centers():
        s += nn.dot(d)
    if s > 0:
        m.f = [tuple(reversed(f)) for f in m.f]
    # skirt so the decal reads as a solid piece and never shows a gap
    k0 = len(m.v)
    m.v += [m.v[i] + d * (lift + max(thick, 0.006)) for i in range(n)]
    flip = s > 0
    for i in range(n):
        j = (i + 1) % n
        q = (i, k0 + i, k0 + j, j)
        m.add_face(q if not flip else tuple(reversed(q)), col, mat, jit=0)
    m.w = [{} for _ in m.v]
    return m


def facets(points: dict, faces: Sequence[tuple], mat="matte", jit=0.02) -> Mesh:
    """Open sheet from named points. faces: ("a b c d", colour[, material])."""
    m = Mesh()
    names = list(points)
    m.v = [V(points[k]) for k in names]
    at = {k: i for i, k in enumerate(names)}
    for f, col, *rest in faces:
        m.add_face([at[k] for k in f.split()], col, rest[0] if rest else mat, jit=jit)
    used = sorted({i for f in m.f for i in f})
    back = {a: i for i, a in enumerate(used)}
    m.v = [m.v[i] for i in used]
    m.f = [tuple(back[i] for i in f) for f in m.f]
    m.w = [{} for _ in m.v]
    return m


def grid(rows: Sequence[Sequence], paint, mat="matte", jit=0.02, skip=()) -> Mesh:
    """Open sheet from rows of points. paint: colour or fn(row, column) -> colour or
    (colour, material). `skip` holds (row, column) cells to leave open: real holes."""
    m = Mesh()
    n = len(rows[0])
    for r in rows:
        assert len(r) == n
        m.v += [V(p) for p in r]
    for i in range(len(rows) - 1):
        for j in range(n - 1):
            if (i, j) in skip:
                continue
            c = paint(i, j) if callable(paint) else paint
            c, k = c if isinstance(c, tuple) else (c, mat)
            a = i * n + j
            m.add_face((a, a + 1, a + n + 1, a + n), c, k, jit=jit)
    m.w = [{} for _ in m.v]
    return m


def rimmed(points: dict, faces: Sequence[tuple], rims: dict, away, mat="metal", rim_mat=None, step_col=None, jit=0.02) -> Mesh:
    """Armour plate from flat facets with a raised border.

    faces: ("a b c d", colour). rims: {"a b": (width, colour[, sink, step[, material]])} for
    outline edges, in either direction. The panel sits `sink` below the border, reached over a
    slope `step` wide. `away`: a point behind the plate, so that it knows its outside."""
    pts = {k: V(p) for k, p in points.items()}
    away = V(away)

    def newell(ks):
        n = V((0, 0, 0))
        for a, b in zip(ks, ks[1:] + ks[:1]):
            p, q = pts[a], pts[b]
            n += V(((p.y - q.y) * (p.z + q.z), (p.z - q.z) * (p.x + q.x), (p.x - q.x) * (p.y + q.y)))
        return n.normalized()

    turned = []
    for f, *rest in faces:
        ks = f.split()
        c = sum((pts[k] for k in ks), V((0, 0, 0))) / len(ks)
        turned.append((" ".join(ks if newell(ks).dot(c - away) > 0 else ks[::-1]), *rest))
    faces = turned
    rim = {}
    for k, r in rims.items():
        a, b = k.split()
        w, col, *rest = r
        rim[frozenset((a, b))] = (w, col, rest[0] if rest else 0.0, rest[1] if len(rest) > 1 else 0.0, rest[2] if len(rest) > 2 else rim_mat or mat)

    def inset(extra):
        acc = {}
        for f, *_ in faces:
            ks = f.split()
            n = newell(ks)
            for i, k in enumerate(ks):
                a, b = ks[i - 1], ks[(i + 1) % len(ks)]
                r0, r1 = rim.get(frozenset((a, k))), rim.get(frozenset((k, b)))
                if not r0 and not r1:
                    continue
                w0 = (r0[0] + (r0[3] if extra else 0)) if r0 else 0.0
                w1 = (r1[0] + (r1[3] if extra else 0)) if r1 else 0.0
                e0, e1 = (pts[k] - pts[a]).normalized(), (pts[b] - pts[k]).normalized()
                n0, n1 = n.cross(e0), n.cross(e1)  # both point into the facet
                # solve p.n0 = w0, p.n1 = w1 in the plane of the facet
                c = n0.dot(n1)
                d = max(1 - c * c, 0.05)
                p = n0 * ((w0 - w1 * c) / d) + n1 * ((w1 - w0 * c) / d)
                sink = max((r[2] for r in (r0, r1) if r), default=0) if extra else 0
                acc.setdefault(k, []).append((p, n, sink))
        out = {}
        for k, l in acc.items():
            p = sum((x[0] for x in l), V((0, 0, 0))) / len(l)
            n = sum((x[1] for x in l), V((0, 0, 0))).normalized()
            out[k] = pts[k] + p - n * (sum(x[2] for x in l) / len(l))
        return out

    one, two = inset(False), inset(True)
    P = dict(pts)
    P.update({f"{k}|1": v for k, v in one.items()})
    P.update({f"{k}|2": v for k, v in two.items()})
    out = []
    for f, col, *rest in faces:
        ks = f.split()
        out.append((" ".join(f"{k}|2" if k in two else k for k in ks), col, rest[0] if rest else mat))
        for a, b in zip(ks, ks[1:] + ks[:1]):
            r = rim.get(frozenset((a, b)))
            if r:
                out.append((f"{a} {b} {b}|1 {a}|1", r[1], r[4]))
                if r[3] or r[2]:
                    out.append((f"{a}|1 {b}|1 {b}|2 {a}|2", step_col or col, rest[0] if rest else mat))
    return facets(P, out, mat, jit)


def snap(surface: Mesh | BVHTree, p, direction, lift=0.0) -> Vector:
    tree = surface if isinstance(surface, BVHTree) else surface.bvh()
    loc, *_ = tree.ray_cast(V(p), V(direction).normalized())
    if loc is None:
        loc, *_ = tree.find_nearest(V(p))
    return loc - V(direction).normalized() * lift


def stroke(surface: Mesh | BVHTree, pts: Sequence[tuple[float, float]], width, origin, direction, up=(0, 0, 1),
           lift=0.004, col="#ffffff", mat="glow", taper=True, step=0.03, thick=0.01) -> Mesh:
    """Draw a 2D polyline onto a surface: cracks, rune strokes, stitches, brows."""
    tree = surface if isinstance(surface, BVHTree) else surface.bvh()
    d = V(direction).normalized()
    u = V(up)
    u = (u - d * u.dot(d)).normalized()
    r = d.cross(u)
    o = V(origin)
    # resample so the strip follows facets
    p = [V((x, y)) for x, y in pts]
    line = [p[0]]
    for a, b in zip(p, p[1:]):
        k = max(1, int((b - a).length / step))
        line += [a.lerp(b, (i + 1) / k) for i in range(k)]
    n = len(line)
    m = Mesh()

    def hit(q):
        s = o + r * q.x + u * q.y
        loc, *_ = tree.ray_cast(s, d)
        if loc is None:
            loc, *_ = tree.find_nearest(s)
        return loc

    for i, q in enumerate(line):
        t = (line[min(i + 1, n - 1)] - line[max(i - 1, 0)]).normalized()
        nn = V((-t.y, t.x))
        w = width * ((0.25 + 0.75 * math.sin(math.pi * (i + 0.5) / n)) if taper else 1) / 2
        a, b = hit(q + nn * w), hit(q - nn * w)
        m.v += [a - d * lift, b - d * lift, a + d * thick, b + d * thick]
    for i in range(n - 1):
        a, b = i * 4, (i + 1) * 4
        m.add_face((a, a + 1, b + 1, b), col, mat, jit=0)
        m.add_face((a + 2, a, b, b + 2), col, mat, jit=0)
        m.add_face((a + 1, a + 3, b + 3, b + 1), col, mat, jit=0)
    s = sum(nn.dot(d) for (_, _, nn), k in zip(m.centers(), range(len(m.f))) if k % 3 == 0)
    if s > 0:
        m.f = [tuple(reversed(f)) for f in m.f]
    m.w = [{} for _ in m.v]
    return m


def tuft(n=6, h=0.12, spread=0.05, w=0.018, col="#8fbf3f", mat="foliage", seed=0) -> Mesh:
    """Clump of grass blades (closed three-sided spikes)."""
    r = random.Random(seed)
    out = Mesh()
    for i in range(n):
        a = 2 * math.pi * i / n + r.uniform(-0.4, 0.4)
        d = V((math.cos(a), math.sin(a), 0))
        hh = h * r.uniform(0.6, 1.15)
        base = d * spread * r.uniform(0.1, 0.6)
        path = [base - V((0, 0, h * 0.15)), base + d * spread * 0.4 + V((0, 0, hh * 0.55)), base + d * spread * 1.5 + V((0, 0, hh))]
        out.join(tube(path, [w, w * 0.8, 0.0008], n=3, col=mix(col, "#ffffff", r.uniform(0, 0.15)), mat=mat))
    return out
