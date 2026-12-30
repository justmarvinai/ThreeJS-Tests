"""Procedural animation: write clips as functions of time, get baked keyframes.

All rotations are in CHARACTER space relative to the rest pose (X = character's left,
-Y = forward, Z = up), never in bone-local axes. Positive x-rotation leans upright parts
FORWARD, swings hanging parts BACK and lifts parts that point backwards (tails).
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Callable, Sequence

import numpy as np
from mathutils import Matrix, Quaternion, Vector

from .rig import Rig

V = Vector
FPS = 30
TAU = 2 * math.pi


def rad(d):
    return math.radians(d)


def euler(x=0, y=0, z=0) -> Quaternion:
    """X first, then Y, then Z (degrees)."""
    return (
        Quaternion((0, 0, 1), rad(z)) @ Quaternion((0, 1, 0), rad(y)) @ Quaternion((1, 0, 0), rad(x))
    )


# -- easing ------------------------------------------------------------------
def smooth(t):
    t = min(max(t, 0), 1)
    return t * t * (3 - 2 * t)


def ease_in(t, p=2.5):
    return min(max(t, 0), 1) ** p


def ease_out(t, p=2.5):
    return 1 - (1 - min(max(t, 0), 1)) ** p


def back_out(t, s=1.7):
    t = min(max(t, 0), 1) - 1
    return t * t * ((s + 1) * t + s) + 1


def linear(t):
    return min(max(t, 0), 1)


def track(t, *keys):
    """Piecewise curve. keys: (time, value[, easing into this key]). Values may be tuples."""
    if t <= keys[0][0]:
        return keys[0][1]
    for a, b in zip(keys, keys[1:]):
        if t <= b[0]:
            e = b[2] if len(b) > 2 else smooth
            k = e((t - a[0]) / max(b[0] - a[0], 1e-9))
            if hasattr(a[1], "__len__"):
                return tuple(x + (y - x) * k for x, y in zip(a[1], b[1]))
            return a[1] + (b[1] - a[1]) * k
    return keys[-1][1]


def flow(t, keys, loop=None):
    """Smooth path through keys [(time, value[, "rest"])]. Unlike `track`, the motion keeps its
    speed while it passes a key, so a swing through several poses stays one swing. It never
    overshoots, turns around only at keys, and stands still at the ends and at "rest" keys.
    loop: period of a cycle; the keys then repeat."""
    n = len(keys)
    if n == 1:
        return keys[0][1]
    if loop:
        t %= loop
        i = max((k for k in range(n) if keys[k][0] <= t), default=-1)
        at = lambda k: (keys[k % n][0] + loop * (k // n), keys[k % n][1], keys[k % n][2:])
    else:
        if t <= keys[0][0]:
            return keys[0][1]
        if t >= keys[-1][0]:
            return keys[-1][1]
        i = max(k for k in range(n) if keys[k][0] <= t)
        at = lambda k: (keys[k][0], keys[k][1], keys[k][2:]) if 0 <= k < n else None

    def slope(k, c):
        q, a, b = at(k), at(k - 1), at(k + 1)
        if a is None or b is None or q[2]:
            return 0.0
        h0, h1 = q[0] - a[0], b[0] - q[0]
        d0, d1 = (q[1][c] - a[1][c]) / h0, (b[1][c] - q[1][c]) / h1
        if d0 * d1 <= 0:
            return 0.0
        m = (d0 * h1 + d1 * h0) / (h0 + h1)
        return math.copysign(min(abs(m), 3 * min(abs(d0), abs(d1))), d0)

    (t0, v0, _), (t1, v1, _) = at(i), at(i + 1)
    h = t1 - t0
    x = (t - t0) / h
    x2, x3 = x * x, x * x * x
    return tuple(
        (2 * x3 - 3 * x2 + 1) * v0[c] + (x3 - 2 * x2 + x) * h * slope(i, c) + (3 * x2 - 2 * x3) * v1[c] + (x3 - x2) * h * slope(i + 1, c)
        for c in range(len(v0))
    )


class Score:
    """Keys for any number of channels. Every channel has its own times, so hips can lead and
    hands can follow. `lag` shifts a whole channel (seconds, > 0 = later) without touching the
    ends of the clip. end: the pose `home` returns to, if it is not the one at the start."""

    def __init__(self, base: dict, length: float, loop=False, lag: dict | None = None, end: dict | None = None):
        self.base, self.length, self.loop, self.lag, self.end = base, length, loop, lag or {}, end or base
        self.keys = {c: [] for c in base}

    def key(self, t, rest=False, **channels):
        for c, v in channels.items():
            assert c in self.keys, f"unknown channel {c}"
            v = tuple(v) if hasattr(v, "__len__") else (v,)
            self.keys[c].append((t, v, "rest") if rest else (t, v))
        return self

    def home(self, t=None, *channels):
        """Back to the base pose at t (default: the end)."""
        return self.key(self.length if t is None else t, **{c: self.end[c] for c in channels or self.base})

    def at(self, t):
        out = {}
        L = self.length
        for c, v in self.base.items():
            ks = sorted(self.keys[c], key=lambda k: k[0])
            v = tuple(v) if hasattr(v, "__len__") else (v,)
            if not ks:
                out[c] = v
                continue
            d = self.lag.get(c, 0)
            if self.loop:
                out[c] = flow(t - d, ks, L)
                continue
            if ks[0][0] > 0:
                ks = [(0, v)] + ks
            d *= smooth(t / 0.2) * smooth((L - t) / 0.2)
            out[c] = flow(t - d, ks)
        return {c: v[0] if len(v) == 1 else v for c, v in out.items()}


class Pose:
    def __init__(self, rig: Rig):
        self.rig = rig
        self.q = {b: Quaternion() for b in rig.order}
        self.t = {b: V((0, 0, 0)) for b in rig.order}
        self.s = {b: V((1, 1, 1)) for b in rig.order}

    def copy(self):
        p = Pose(self.rig)
        p.q = {k: v.copy() for k, v in self.q.items()}
        p.t = {k: v.copy() for k, v in self.t.items()}
        p.s = {k: v.copy() for k, v in self.s.items()}
        return p

    # -- authoring ----------------------------------------------------
    def rot(self, bone, x=0, y=0, z=0):
        """Rotate on top of what is already there, around parent-space axes."""
        self.q[bone] = euler(x, y, z) @ self.q[bone]
        return self

    def move(self, bone, x=0, y=0, z=0):
        self.t[bone] = self.t[bone] + V((x, y, z))
        return self

    def scale(self, bone, x=1, y=None, z=None):
        self.s[bone] = V((x, x if y is None else y, x if z is None else z))
        return self

    def arm(self, side, down=78, swing=0, twist=0, bend=15, fore=0, hand=(0, 0, 0), shrug=0, reach=0):
        """Arm in intuitive terms, degrees. down: 0 = T-pose, 90 = hanging.
        swing: forward (+) / back. twist: around the upper arm. bend: elbow.
        fore: forearm roll. shrug: raise the shoulder. reach: shoulder forward."""
        s = 1 if side == "Left" else -1
        r = self.rig
        d = (r.head[f"{side}ForeArm"] - r.head[f"{side}Arm"]).normalized()
        rest_down = math.degrees(math.atan2(-d.z, abs(d.x)))
        self.rot(f"{side}Shoulder", y=-s * shrug, z=-s * reach)
        up = f"{side}Arm"
        self.q[up] = (
            euler(x=-swing) @ euler(y=s * down) @ euler(x=twist) @ euler(y=-s * rest_down)
        )
        # elbow hinge: in the T-frame the forearm folds forward around Z
        undo = euler(y=s * rest_down)
        self.q[f"{side}ForeArm"] = undo @ euler(z=-s * bend) @ euler(x=fore) @ undo.inverted()
        self.q[f"{side}Hand"] = undo @ euler(hand[0], s * hand[1], s * hand[2]) @ undo.inverted()
        return self

    # -- kinematics ---------------------------------------------------
    def world(self, upto=None):
        r = self.rig
        G, P = {}, {}
        for b in r.order:
            p = r.parent[b]
            if p is None:
                G[b] = self.q[b].copy()
                P[b] = r.head[b] + self.t[b]
            else:
                G[b] = G[p] @ self.q[b]
                P[b] = P[p] + G[p] @ (r.head[b] - r.head[p] + self.t[b])
            if b == upto:
                break
        return G, P

    @staticmethod
    def _basis(a, h):
        a = a.normalized()
        h = (h - a * h.dot(a)).normalized()
        return Matrix((a, h, a.cross(h))).transposed()

    def ik(self, upper, lower, end, target, pole, rest_pole=(0, -1, 0)):
        """Two-bone IK. `target` = world position for the head of `end`."""
        r = self.rig
        G, P = self.world(upper)
        Gp = G[r.parent[upper]]
        H, T, pole = P[upper], V(target), V(pole).normalized()
        a0 = r.head[lower] - r.head[upper]
        b0 = r.head[end] - r.head[lower]
        la, lb = a0.length, b0.length
        d = (T - H).length
        d = min(max(d, abs(la - lb) + 1e-3), (la + lb) * 0.9995)
        n = (T - H).normalized()
        x = (la * la - lb * lb + d * d) / (2 * d)
        y = math.sqrt(max(la * la - x * x, 0))
        side = (pole - n * pole.dot(n)).normalized()
        K = H + n * x + side * y
        E = H + n * d
        hinge = n.cross(side)
        rp = V(rest_pole)
        ga = self._basis(K - H, hinge) @ self._basis(a0, a0.cross(rp)).transposed()
        gb = self._basis(E - K, hinge) @ self._basis(b0, b0.cross(rp)).transposed()
        qa, qb = ga.to_quaternion(), gb.to_quaternion()
        self.q[upper] = Gp.inverted() @ qa
        self.q[lower] = qa.inverted() @ qb
        return qb

    def foot(self, side, x=0, y=0, z=0, pitch=0, yaw=0, roll=0, toe=0, knee=0):
        """Plant a foot: offset from its rest position, metres. pitch > 0 lifts the heel
        (rolling over the ball of the foot), pitch < 0 lifts the toes."""
        r = self.rig
        s = 1 if side == "Left" else -1
        ank = r.head[f"{side}Foot"]
        ball = r.head[f"{side}ToeBase"].copy()
        ball.z = 0
        heel = V((ank.x, r.heel_y if r.heel_y is not None else ank.y + (ank.y - ball.y) * 0.35, 0))
        qf = euler(z=s * yaw) @ euler(y=s * roll) @ euler(x=pitch)
        piv = ball if pitch > 0 else heel
        target = piv + qf @ (ank - piv) + V((x * s, y, z))
        pole = euler(z=s * (yaw * 0.5 + knee)) @ V((0, -1, 0))
        # a leg that lies flat points where the knee points: let the knee turn along with the leg, or it flips
        d = target - self.world(f"{side}UpLeg")[1][f"{side}UpLeg"]
        flat = min(max((math.degrees(d.angle(V((0, 0, -1)))) - 50) / 25, 0), 1)
        if flat:
            pole = pole.lerp(V((0, 0, -1)).rotation_difference(d) @ pole, flat * flat * (3 - 2 * flat))
        ql = self.ik(f"{side}UpLeg", f"{side}Leg", f"{side}Foot", target, pole)
        self.q[f"{side}Foot"] = ql.inverted() @ qf
        self.q[f"{side}ToeBase"] = euler(x=-toe if toe else (-pitch * 0.85 if pitch > 0 else 0))
        return self

    def hand(self, side, target, blade=None, pole=(0, 1, -0.4), knuckles=None):
        """Place a hand in world space with IK (T-pose rigs). `blade` is where a gripped
        weapon points; the rest grip axis is forward (-Y), so a sword bone needs no offset."""
        s = 1 if side == "Left" else -1
        qf = self.ik(f"{side}Arm", f"{side}ForeArm", f"{side}Hand", target, V(pole), rest_pole=(0, 1, 0))
        if blade is None:
            self.q[f"{side}Hand"] = Quaternion()
            return self
        g = V(blade).normalized()
        f = V(knuckles) if knuckles else qf @ V((s, 0, 0))
        f = (f - g * f.dot(g)).normalized()
        a = Matrix((g, f, g.cross(f))).transposed()
        g0, f0 = V((0, -1, 0)), V((s, 0, 0))
        b = Matrix((g0, f0, g0.cross(f0))).transposed()
        self.q[f"{side}Hand"] = qf.inverted() @ (a @ b.transposed()).to_quaternion()
        return self

    def mix(self, other: "Pose", k: float):
        """Blend towards another pose."""
        for b in self.q:
            self.q[b] = self.q[b].slerp(other.q[b], k)
            self.t[b] = self.t[b].lerp(other.t[b], k)
            self.s[b] = self.s[b].lerp(other.s[b], k)
        return self

    def aim_world(self, bone, q_world: Quaternion):
        """Force a bone's world rotation (e.g. keep the head level)."""
        G, _ = self.world(bone)
        p = self.rig.parent[bone]
        self.q[bone] = G[p].inverted() @ q_world
        return self


@dataclass
class Spring:
    """Follow-through for a bone chain: scarf, cape, hair, tail."""
    bones: Sequence[str]
    stiff: float = 0.10          # pull back to the posed direction
    damp: float = 0.86           # velocity kept per step
    gravity: float = 0.35
    wind: Callable[[float], tuple] | None = None
    behind: tuple[str, float] | None = None  # (bone, y): stay behind this plane of that bone
    soften: float = 0.85         # stiffness multiplier per link
    floor: float | None = None   # keep links at least this high above the ground
    # limbs that push the cloth aside: (bone, radius at its head, radius at its tail)
    avoid: Sequence[tuple[str, float, float]] = ()
    side: tuple = (0, -1, 0)     # which way they push it, in the space of the chain's parent
    # plates that lie on top of the cloth: (bone, outward normal at rest). The cloth never comes
    # closer to them than it is at rest. List their springs first.
    under: Sequence[tuple[str, tuple]] = ()
    sail: float = 0.0            # how much of the clip's own wind it catches
    bend: float | None = None    # most degrees a link may leave its parent (not the first one): no folds
    lay: bool = False            # cloth that reaches `floor` spreads out instead of dipping into it


@dataclass
class Clip:
    name: str
    length: float
    fn: Callable[[Pose, float], None]   # t in seconds
    loop: bool = True
    springs: bool = True
    ground: bool = False   # lift the body whenever it would sink (falls, rolls, deaths)
    loose: tuple = ()      # bones (by prefix) that lie around on their own and do not carry the body
    still: tuple = ()      # springs (by prefix of their first bone) that this clip moves by hand
    wind: Callable[[float], tuple] | None = None  # t -> acceleration, for springs with `sail`


def _push_out(p, G, P, rig, sp, frame):
    """Move a point out of every limb it touches, towards `side` as seen across the limb:
    in front of a hanging thigh, on top of a raised one."""
    want = frame @ V(sp.side)
    for b, r0, r1 in sp.avoid:
        a = P[b]
        axis = G[b] @ (rig.tail[b] - rig.head[b])
        length = axis.length
        axis = axis / length
        k = min(max((p - a).dot(axis) / length, 0), 1)
        r = r0 + (r1 - r0) * k
        d = p - (a + axis * (k * length))
        u = want - axis * want.dot(axis)
        if u.length < 1e-4 or d.length >= r:
            continue
        u.normalize()
        across = d - u * d.dot(u)
        need = math.sqrt(max(r * r - across.length_squared, 0)) - d.dot(u)
        if need > 0:
            p = p + u * need
    return p


def _simulate(rig: Rig, poses: list[Pose], springs: Sequence[Spring], loop: bool, wind=None) -> list[Pose]:
    n = len(poses)
    order = [0] * 45 + list(range(n)) if not loop else list(range(n - 1)) * 4
    keep_from = len(order) - (n if not loop else n - 1)
    out = [p.copy() for p in poses]
    state = {}
    dt = 1 / FPS
    for step, i in enumerate(order):
        cur = poses[i].copy()
        time = i * dt
        for sp in springs:
            G, P = cur.world()
            k = sp.stiff
            frame = G[rig.parent[sp.bones[0]]]
            for link, b in enumerate(sp.bones):
                par = rig.parent[b]
                head = P[par] + G[par] @ (rig.head[b] - rig.head[par])
                rest = rig.tail[b] - rig.head[b]
                qb = G[par] @ poses[i].q[b]
                target = head + qb @ rest
                x, px = state.get(b, (target.copy(), target.copy()))
                acc = V((0, 0, -9.81 * sp.gravity))
                if sp.wind:
                    acc = acc + V(sp.wind(time))
                if wind and sp.sail:
                    acc = acc + V(wind(time)) * sp.sail
                nx = x + (x - px) * sp.damp + (target - x) * k + acc * dt * dt
                if sp.behind:
                    bb, y = sp.behind
                    loc = G[bb].inverted() @ (nx - P[bb])
                    if loc.y < y:
                        loc.y = y
                        nx = P[bb] + G[bb] @ loc
                if sp.avoid:
                    nx = _push_out(nx, G, P, rig, sp, frame)
                    mid = head.lerp(nx, 0.5)
                    nx = nx + (_push_out(mid, G, P, rig, sp, frame) - mid) * 2
                for plate, out_ in sp.under:
                    o = V(out_).normalized()
                    n_ = G[plate] @ o
                    over = (nx - P[plate]).dot(n_) - (rig.tail[b] - rig.head[plate]).dot(o)
                    if over > 0:
                        nx = nx - n_ * over
                if sp.floor is not None and nx.z < sp.floor:
                    nx.z = sp.floor
                if sp.bend and link:
                    way, want = (nx - head).normalized(), (target - head).normalized()
                    over = way.angle(want, 0.0) - math.radians(sp.bend)
                    if over > 0:
                        nx = head + Quaternion(way.cross(want).normalized(), over) @ way
                nx = head + (nx - head).normalized() * rest.length
                if sp.lay and sp.floor is not None and nx.z < sp.floor and abs(sp.floor - head.z) < rest.length:
                    dz = sp.floor - head.z
                    flat = V((nx.x - head.x, nx.y - head.y, 0))
                    flat = flat.normalized() if flat.length > 1e-5 else V((0, 1, 0))
                    nx = head + flat * math.sqrt(rest.length ** 2 - dz * dz) + V((0, 0, dz))
                state[b] = (nx, x)
                qn = (qb @ rest).rotation_difference(nx - head) @ qb
                cur.q[b] = G[par].inverted() @ qn
                G[b], P[b] = qn, head
                k *= sp.soften
        if step >= keep_from:
            out[step - keep_from] = cur
    if loop:
        out[n - 1] = out[0].copy()
    return out


def _rest_on_ground(rig: Rig, poses, springs, hulls, tol=0.006, skip=()):
    loose = {b for s in springs for b in s.bones} | {b for b in hulls if skip and b.startswith(tuple(skip))}
    lift = []
    for p in poses:
        G, P = p.world()
        low = min(
            float((pts @ np.array(G[b].to_matrix())[2]).min()) + P[b].z
            for b, pts in hulls.items() if b not in loose
        )
        lift.append(max(-low - tol, 0.0))
    # soften the correction a little without ever dropping below what is needed
    for i, p in enumerate(poses):
        near = lift[max(i - 2, 0) : i + 3]
        p.move(rig.order[0], z=max(lift[i], sum(near) / len(near)))


def bake(rig: Rig, clip: Clip, springs: Sequence[Spring] = (), hulls=None) -> list[Pose]:
    """hulls: {bone: Nx3 array of points relative to the bone head}, needed for `ground`."""
    n = max(int(round(clip.length * FPS)), 1) + 1
    poses = []
    for i in range(n):
        p = Pose(rig)
        t = i / FPS
        if clip.loop and i == n - 1:
            t = 0.0
        clip.fn(p, t)
        poses.append(p)
    if clip.ground and hulls:
        _rest_on_ground(rig, poses, springs, hulls, skip=clip.loose)
    if clip.still:
        springs = [s for s in springs if not s.bones[0].startswith(tuple(clip.still))]
    if springs and clip.springs and n > 2:
        poses = _simulate(rig, poses, springs, clip.loop, clip.wind)
    return poses
