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
        ql = self.ik(f"{side}UpLeg", f"{side}Leg", f"{side}Foot", target, euler(z=s * (yaw * 0.5 + knee)) @ V((0, -1, 0)))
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


@dataclass
class Clip:
    name: str
    length: float
    fn: Callable[[Pose, float], None]   # t in seconds
    loop: bool = True
    springs: bool = True
    ground: bool = False   # lift the body whenever it would sink (falls, rolls, deaths)


def _simulate(rig: Rig, poses: list[Pose], springs: Sequence[Spring], loop: bool) -> list[Pose]:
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
            for b in sp.bones:
                par = rig.parent[b]
                head = P[par] + G[par] @ (rig.head[b] - rig.head[par])
                rest = rig.tail[b] - rig.head[b]
                qb = G[par] @ poses[i].q[b]
                target = head + qb @ rest
                x, px = state.get(b, (target.copy(), target.copy()))
                acc = V((0, 0, -9.81 * sp.gravity))
                if sp.wind:
                    acc = acc + V(sp.wind(time))
                nx = x + (x - px) * sp.damp + (target - x) * k + acc * dt * dt
                if sp.behind:
                    bb, y = sp.behind
                    loc = G[bb].inverted() @ (nx - P[bb])
                    if loc.y < y:
                        loc.y = y
                        nx = P[bb] + G[bb] @ loc
                if sp.floor is not None and nx.z < sp.floor:
                    nx.z = sp.floor
                nx = head + (nx - head).normalized() * rest.length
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


def _rest_on_ground(rig: Rig, poses, springs, hulls, tol=0.006):
    loose = {b for s in springs for b in s.bones}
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
        _rest_on_ground(rig, poses, springs, hulls)
    if springs and clip.springs and n > 2:
        poses = _simulate(rig, poses, springs, clip.loop)
    return poses
