"""Skeletons and skin weights.

Bone names follow Mixamo (without the prefix), so Mixamo clips can be retargeted later.
`Left*` / `Right*` prefixes matter: mirroring swaps them.
"""
from __future__ import annotations

from typing import Callable, Sequence

from mathutils import Vector

V = Vector


class Rig:
    def __init__(self):
        self.head: dict[str, Vector] = {}
        self.tail: dict[str, Vector] = {}
        self.parent: dict[str, str | None] = {}
        self.order: list[str] = []
        self.heel_y: float | None = None  # back edge of the sole; the pivot when toes lift

    def add(self, name, head, tail, parent=None):
        assert name not in self.head, name
        assert parent is None or parent in self.head, f"{name}: unknown parent {parent}"
        self.head[name], self.tail[name] = V(head), V(tail)
        self.parent[name] = parent
        self.order.append(name)
        return self

    def chain(self, prefix, points, parent) -> list[str]:
        """Bones prefix1..prefixN along points; for scarves, tails, capes, hair."""
        names = []
        for i in range(len(points) - 1):
            n = f"{prefix}{i+1}"
            self.add(n, points[i], points[i + 1], parent)
            names.append(n)
            parent = n
        return names

    def scaled(self, k: float) -> "Rig":
        """Everything measured in another unit: multiply all positions."""
        for d in (self.head, self.tail):
            for b in d:
                d[b] = d[b] * k
        if self.heel_y is not None:
            self.heel_y *= k
        return self

    # -- weights ------------------------------------------------------
    def along(self, bones: Sequence[str], soft=0.05) -> Callable:
        """Weights for a limb: blend across each joint over +-soft metres."""
        softs = soft if hasattr(soft, "__len__") else [soft] * (len(bones) - 1)

        def w(p):
            out = {}
            rest = 1.0
            for i in range(len(bones) - 1):
                j = self.head[bones[i + 1]]
                a = (j - self.head[bones[i]]).normalized()
                b = (self.tail[bones[i + 1]] - j).normalized()
                n = (a + b).normalized()
                t = min(max(((V(p) - j).dot(n)) / (2 * softs[i]) + 0.5, 0), 1)
                t = t * t * (3 - 2 * t)
                out[bones[i]] = rest * (1 - t)
                rest *= t
            out[bones[-1]] = rest
            return {k: x for k, x in out.items() if x > 0.004}

        return w

    def nearest(self, bones: Sequence[str], power=4.0) -> Callable:
        """Inverse-distance weights to bone segments, for organic blobs."""

        def w(p):
            p = V(p)
            raw = {}
            for b in bones:
                h, t = self.head[b], self.tail[b]
                d = t - h
                k = min(max((p - h).dot(d) / max(d.length_squared, 1e-9), 0), 1)
                raw[b] = 1 / max((p - (h + d * k)).length, 1e-3) ** power
            top = sorted(raw.items(), key=lambda x: -x[1])[:4]
            s = sum(x for _, x in top)
            return {k: x / s for k, x in top if x / s > 0.01}

        return w


def blend(fa, fb, t: Callable[[Vector], float]) -> Callable:
    """Mix two weight functions by t(pos) in 0..1."""

    def w(p):
        k = min(max(t(p), 0), 1)
        out = {}
        for f, x in ((fa, 1 - k), (fb, k)):
            for b, y in (f(p) if callable(f) else {f: 1.0}).items():
                out[b] = out.get(b, 0) + x * y
        return out

    return w


def humanoid(j: dict) -> Rig:
    """Standard biped. `j` holds joint positions for the centre and the LEFT side (+X):
    hips spine chest neck head top | shoulder arm elbow wrist fingers | leg knee ankle toe toeEnd
    Works for T- and A-pose alike; the animation helpers read the rest pose."""
    r = Rig()
    r.add("Root", (0, 0, 0), (0, 0, 0.15))
    r.add("Hips", j["hips"], j["spine"], "Root")
    r.add("Spine", j["spine"], j["chest"], "Hips")
    r.add("Chest", j["chest"], j["neck"], "Spine")
    r.add("Neck", j["neck"], j["head"], "Chest")
    r.add("Head", j["head"], j["top"], "Neck")
    for side, s in (("Left", 1), ("Right", -1)):
        m = lambda p: V((p[0] * s, p[1], p[2]))
        r.add(f"{side}Shoulder", m(j["shoulder"]), m(j["arm"]), "Chest")
        r.add(f"{side}Arm", m(j["arm"]), m(j["elbow"]), f"{side}Shoulder")
        r.add(f"{side}ForeArm", m(j["elbow"]), m(j["wrist"]), f"{side}Arm")
        r.add(f"{side}Hand", m(j["wrist"]), m(j["fingers"]), f"{side}ForeArm")
        r.add(f"{side}UpLeg", m(j["leg"]), m(j["knee"]), "Hips")
        r.add(f"{side}Leg", m(j["knee"]), m(j["ankle"]), f"{side}UpLeg")
        r.add(f"{side}Foot", m(j["ankle"]), m(j["toe"]), f"{side}Leg")
        r.add(f"{side}ToeBase", m(j["toe"]), m(j["toeEnd"]), f"{side}Foot")
    return r
