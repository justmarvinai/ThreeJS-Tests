"""Posing for fighters: a humanoid with a weapon in the right hand, both hands by IK.

A pose is a dictionary of channels (hips, feet, fist, blade, gaze ...), a clip is a `Score` with
keys per channel. The weapon leads: `at` and `blade` say where the right fist is and where the
weapon points, the arms follow. Works for swords (left hand behind the right one, gap < 0) and
for polearms (left hand further up the shaft, gap > 0; `slide` lets the shaft run through the
right fist). A free left hand is placed by `lh`, `lfin`, `lpalm`. With `own` it grips the bone
"Offhand" (if the rig has one) and leads it exactly like the weapon: a shield, a bow, a second sword.

Built from what the Kestrel Guard taught us; see `library/assets/nocthar/build.py` for its use.
All positions in metres, angles in degrees, everything relative to the rest pose.
"""
from __future__ import annotations

import math

import numpy as np
from mathutils import Matrix, Quaternion, Vector

from .anim import FPS, TAU, Clip, Pose, Score, bake, euler, flow, rad, smooth

V = Vector
SIDES = (("Left", 1), ("Right", -1))
mir = lambda v, s: V((v.x * s, v.y, v.z))
clamp = lambda x, a, b: min(max(x, a), b)

# what every fighter can do; a hero starts from these: BASE = {**CHANNELS, **dict(at=..., extra=...)}
CHANNELS = dict(
    root=(0, 0, 0, 0),              # x, y, z, turn of the whole figure
    hips=(0, 0, -0.03), hipr=(0, 0, 0), spine=(0, 0, 0), chest=(0, 0, 0),
    look=(0, 0, 0),                 # gaze: yaw, pitch (> 0 = down), tilt
    lf=(0.05, 0, 0, 0, 12), rf=(0.05, 0, 0, 0, 12),  # feet: outwards, back, up, heel lift, toes out
    at=(-0.4, -0.3, 0.1),           # right fist, from the pelvis
    world=0,                        # 1 = `at` ignores how the hips move (weapon stands on the ground)
    blade=(0, 90),                  # yaw (0 = forward, 90 = his left), pitch (> 0 = up)
    edge=0,                         # weapon turned around its length: 0 = edge down
    slide=0,                        # how far towards the blade the right fist holds the shaft
    both=0, gap=-0.2,               # weight of the left hand on the weapon, distance to the right one
    hold=1,                         # 0 = the right hand lets go; the weapon stays at `wat`, `wblade`
    wat=(0, 0, 0), wblade=(0, 90), wedge=0,
    polr=(-0.8, 0.55, -0.5), poll=(0.8, 0.45, -0.6),  # where the elbows point
    lh=(0.4, -0.2, 0), lfin=(0, -40), lpalm=(-90, 0), lhand=(0, 0),  # free left hand: palm, fingers, palm faces, (claw, fist)
    rh=(-0.4, -0.2, 0), rfin=(0, -40), rpalm=(90, 0), rhand=(0, 0),  # the right one once it let go
    own=0,                          # 1 = the left hand grips a thing of its own (bone "Offhand": shield, bow, second blade)
    lat=(0.4, -0.3, 0.1), lblade=(0, 90), ledge=0, lworld=0,  # like at, blade, edge, world, for that thing
)


def turn(axis, deg):
    return Quaternion(V(axis).normalized(), rad(deg))


def frame_of(a, b):
    a = V(a).normalized()
    b = V(b)
    b = (b - a * b.dot(a)).normalized()
    return Matrix((a, b, a.cross(b))).transposed()


def aim(yaw, pitch):
    """Direction from angles: yaw 0 = forward, 90 = the character's left; pitch > 0 = up."""
    y, e = rad(yaw), rad(pitch)
    return V((math.sin(y) * math.cos(e), -math.cos(y) * math.cos(e), math.sin(e)))


def angles(d):
    d = V(d).normalized()
    return math.degrees(math.atan2(d.x, -d.y)), math.degrees(math.asin(clamp(d.z, -1, 1)))


def edge_dir(yaw, pitch, e):
    down, side = aim(yaw, pitch - 90), aim(yaw + 90, 0)
    return down * math.cos(rad(e)) + side * math.sin(rad(e))


def edge_of(blade, want, near=None):
    """The edge angle that brings the edge into direction `want`. A blade with two edges takes
    the nearer one (-90..90); with `near`, the full turn closest to that angle."""
    a = math.degrees(math.atan2(V(want).dot(aim(blade[0] + 90, 0)), V(want).dot(aim(blade[0], blade[1] - 90))))
    if near is None:
        return (a + 90) % 180 - 90
    return near + (a - near + 180) % 360 - 180


def add(c, **kw):
    """Pose c with small offsets on some channels."""
    out = dict(c)
    for k, v in kw.items():
        out[k] = tuple(a + b for a, b in zip(c[k], v)) if hasattr(v, "__len__") else c[k] + v
    return out


def blend_pose(a, b, k):
    g = lambda x, y: tuple(i + (j - i) * k for i, j in zip(x, y)) if hasattr(x, "__len__") else x + (y - x) * k
    return {c: g(a[c], b[c]) for c in a}


# foot paths over one cycle: (phase, y, z, pitch). Step length and lift belong to the character
WALK = [(0.0, -0.36, 0.0, -16), (0.10, -0.26, 0.0, 0), (0.46, 0.12, 0.0, 6), (0.60, 0.28, 0.0, 34), (0.70, 0.24, 0.09, 46), (0.83, -0.07, 0.13, 14), (0.94, -0.36, 0.07, -15)]
RUN = [(0.0, -0.40, 0.0, -6), (0.08, -0.24, 0.0, 2), (0.22, 0.12, 0.0, 12), (0.36, 0.42, 0.0, 42), (0.44, 0.54, 0.06, 64), (0.56, 0.46, 0.20, 80), (0.69, 0.04, 0.25, 58), (0.82, -0.42, 0.27, 18), (0.92, -0.58, 0.16, -8)]


def gait(ph, keys, stride=1.0, lift=1.0):
    """Foot path over one cycle: keys (phase, y, z, pitch)."""
    return flow(ph % 1, [(k[0], (k[1] * stride, k[2] * lift, k[3])) for k in keys], 1)


class Fighter:
    """rig: finished, in metres. arm, out: unit vectors of the LEFT arm at rest, along it and out
    of the back of the hand. fingers: {name: four points}, thumb: four points, grip: centre of a
    held grip, all of the left hand at rest, in metres. The weapon bone sits in the right grip
    with its blade forwards (-Y) and its edge along the arm. one_edge: an axe, a glaive."""

    SLANT = 34

    def __init__(self, rig, arm, out, fingers, thumb, grip, one_edge=False, dress=None, grip_curl=(64, 78, 62, 0.0), neck=72):
        self.rig, self.arm, self.out = rig, V(arm), V(out)
        self.pelvis = V((0, 0, rig.head["Hips"].z))
        self.palm_at = {s: mir(V(grip) - rig.head["LeftHand"], s) for _, s in SIDES}
        self.one_edge, self.dress, self.neck = one_edge, dress, neck
        self.forearm, self.log = {}, []
        self.curl = {}
        shapes = dict(
            grip=(grip_curl, ((10, -13, -22), (18, -5, -18), (22, 3, -5)), 0),
            fist=((78, 98, 72, 0.0), ((16, -12, -20), (22, 6, -14), (20, 14, -6)), 0),
            rest=((16, 20, 14, 3.0), ((24, -15, -9), (23, -8, -7), (20, -4, -6)), 0),
            open=((3, 5, 4, 0.5), ((25, -18, -5), (23, -10, -3), (20, -6, -2)), 6),
            claw=((-6, 40, 38, 3.0), ((20, -22, -10), (22, -14, -14), (20, -4, -16)), 9),
        )
        for sd, s in SIDES:
            for n, (a, th, fan) in shapes.items():
                self.curl[sd, n] = self._curl(sd, s, a, th, fan, fingers, thumb)

    def _curl(self, sd, s, angles_, thumb, fan, F, T):
        """angles per phalanx, thumb as three directions in arm space, fan: degrees between fingers."""
        q = {}
        EA, EH = self.arm, self.out
        ys = [V(F[n][0]).y for n in F]
        lean = 1 if EH.cross(EA).y * (ys[0] - ys[-1]) > 0 else -1
        for i, n in enumerate(F):
            for k in range(3):
                q[f"{sd}Hand{n}{k+1}"] = euler(y=s * (angles_[k] + (i - 1.5) * angles_[3]))
            q[f"{sd}Hand{n}1"] = turn(mir(EH, s), s * lean * (1.5 - i) * fan) @ q[f"{sd}Hand{n}1"]
        last = Quaternion()
        for k in range(3):
            rest = (V(T[k + 1]) - V(T[k])).normalized()
            a, y, h = thumb[k]
            d = (EA * a + EH * h + V((0, y, 0))).normalized()
            w = mir(rest, s).rotation_difference(mir(d, s))
            q[f"{sd}HandThumb{k+1}"] = last.inverted() @ w
            last = w
        return q

    def fingers(self, p, sd, shape, k=1.0, frm="open"):
        for b, q in self.curl[sd, shape].items():
            p.q[b] = self.curl[sd, frm][b].slerp(q, k)
        return p

    def hand_shape(self, p, sd, claw, fist):
        for b, q in self.curl[sd, "rest"].items():
            p.q[b] = q.slerp(self.curl[sd, "claw"][b], clamp(claw, 0, 1)).slerp(self.curl[sd, "fist"][b], clamp(fist, 0, 1))

    # -- arms -----------------------------------------------------------
    def shoulder(self, p, sd, s, at):
        """Collar bone and shoulder blade help the arm: forward, inward and up towards the target."""
        G, H = p.world(f"{sd}Shoulder")
        d = G[p.rig.parent[f"{sd}Shoulder"]].inverted() @ (V(at) - H[f"{sd}Shoulder"])
        reach = clamp((-d.y - 0.28) * 48, -14, 17) + clamp((0.10 - d.x * s) * 32, 0, 13)
        shrug = clamp((d.z + 0.02) * 40, -4, 24)
        p.q[f"{sd}Shoulder"] = euler(y=-s * shrug, z=-s * reach)

    def grasp(self, p, sd, s, at, blade, pole, knuckles=None):
        """Bring a palm to the grip point `at` with the fist around the axis `blade`. The fist
        turns freely around the grip and lets it lie obliquely across the palm (up to SLANT), so
        the wrist stays as straight as it can. knuckles: across the grip, where the back of the
        fist looks; without it, straight ahead of the forearm."""
        b = V(blade).normalized()
        rest_f = mir(self.arm, s)
        B0 = frame_of((0, -1, 0), rest_f).transposed()
        up, low, end = f"{sd}Arm", f"{sd}ForeArm", f"{sd}Hand"
        f = V(at) - p.world(up)[1][up]
        for _ in range(6):
            flat = knuckles or f
            flat = (flat - b * flat.dot(b)).normalized()
            k = clamp(math.degrees(math.atan2(f.dot(b), abs(f.dot(flat)))), -self.SLANT, self.SLANT)
            R = frame_of(b * math.cos(rad(k)) - flat * math.sin(rad(k)), flat * math.cos(rad(k)) + b * math.sin(rad(k))) @ B0
            qf = p.ik(up, low, end, V(at) - R @ self.palm_at[s], V(pole), rest_pole=(0, 1, 0))
            f = qf @ rest_f
        p.q[end] = qf.inverted() @ R.to_quaternion()
        self.forearm[sd] = b, f.normalized()

    def palm(self, p, sd, s):
        G, H = p.world(f"{sd}Hand")
        return H[f"{sd}Hand"] + G[f"{sd}Hand"] @ self.palm_at[s]

    def place(self, p, sd, s, at, along, away, pole):
        """Free hand: palm centre at `at`, fingers point `along`, the palm faces `away`."""
        self.shoulder(p, sd, s, at)
        R = frame_of(along, away) @ frame_of(mir(self.arm, s), mir(-self.out, s)).transposed()
        want = R.to_quaternion()
        qf = p.ik(f"{sd}Arm", f"{sd}ForeArm", f"{sd}Hand", V(at) - R @ self.palm_at[s], V(pole), rest_pole=(0, 1, 0))
        # a wrist does not bend further than this: the hand gives way
        bend = qf.rotation_difference(want).angle
        if bend > rad(78):
            want = qf.slerp(want, rad(78) / bend)
            qf = p.ik(f"{sd}Arm", f"{sd}ForeArm", f"{sd}Hand", V(at) - want @ self.palm_at[s], V(pole), rest_pole=(0, 1, 0))
        p.q[f"{sd}Hand"] = qf.inverted() @ want

    def wield(self, p, c):
        """The weapon leads, the hands follow."""
        b = aim(*c["blade"]) if "axis" not in c else V(c["axis"][0]).normalized()
        edge = edge_dir(*c["blade"], c["edge"]) if "axis" not in c else V(c["axis"][1])
        base = self.pelvis + V(c["hips"]) * (1 - c["world"])
        at = base + V(c["at"])
        knuckles = c.get("knuckles") or (None, None)
        self.forearm.clear()
        hold, both = clamp(c["hold"], 0, 1), clamp(c["both"], 0, 1)
        off = off_l = 0
        held = at
        if hold > 0:
            self.shoulder(p, "Right", -1, at)
            self.grasp(p, "Right", -1, at, b, c["polr"], knuckles[0])
            self.fingers(p, "Right", "grip")
            held = self.palm(p, "Right", -1)  # where the arm really got to
            off = (held - at).length if hold > 0.99 else 0
        if hold < 1:
            q = p.copy()
            self.place(q, "Right", -1, self.pelvis + V(c["hips"]) + V(c["rh"]), aim(*c["rfin"]), aim(*c["rpalm"]), c["polr"])
            self.hand_shape(q, "Right", *c["rhand"])
            self._mix(p, q, "Right", 1 - hold)
        if both > 0:
            q = p.copy()
            want = held + b * c["gap"]
            self.shoulder(q, "Left", 1, want)
            self.grasp(q, "Left", 1, want, b, c["poll"], knuckles[1])
            self.fingers(q, "Left", "grip")
            off_l = (self.palm(q, "Left", 1) - want).length if both > 0.99 else 0
        own = clamp(c.get("own", 0), 0, 1)
        if both < 1:
            self.place(p, "Left", 1, self.pelvis + V(c["hips"]) + V(c["lh"]), aim(*c["lfin"]), aim(*c["lpalm"]), c["poll"])
            self.hand_shape(p, "Left", *c["lhand"])
        if both > 0:
            self._mix(p, q, "Left", both)
        if own > 0:
            q = p.copy()
            lb = aim(*c["lblade"])
            want = self.pelvis + V(c["hips"]) * (1 - c["lworld"]) + V(c["lat"])
            self.shoulder(q, "Left", 1, want)
            self.grasp(q, "Left", 1, want, lb, c["poll"], knuckles[1])
            self.fingers(q, "Left", "grip")
            off_l = (self.palm(q, "Left", 1) - want).length if own > 0.99 else 0
            self._mix(p, q, "Left", own)
            if "Offhand" in p.rig.head:
                qo = (frame_of(lb, edge_dir(*c["lblade"], c["ledge"])) @ frame_of((0, -1, 0), self.arm).transposed()).to_quaternion()
                p.q["Offhand"] = Quaternion().slerp(p.world("LeftHand")[0]["LeftHand"].inverted() @ qo, own)
        # the grip is round: the weapon turns in the fists until the edge is right
        q = (frame_of(b, edge) @ frame_of((0, -1, 0), mir(self.arm, -1)).transposed()).to_quaternion()
        G, H = p.world("Weapon")
        gh, ph = G["RightHand"], H["RightHand"]
        off_w = p.rig.head["Weapon"] - p.rig.head["RightHand"]
        pos = ph + gh @ off_w - b * c["slide"]
        if hold < 1:
            wb = aim(*c["wblade"])
            q2 = (frame_of(wb, edge_dir(*c["wblade"], c["wedge"])) @ frame_of((0, -1, 0), mir(self.arm, -1)).transposed()).to_quaternion()
            q, pos = q2.slerp(q, hold), V(c["wat"]).lerp(pos, hold)
        p.q["Weapon"] = gh.inverted() @ q
        p.t["Weapon"] = gh.inverted() @ (pos - ph) - off_w
        self.log.append((off, off_l, p))

    @staticmethod
    def _mix(p, q, sd, k):
        for b in q.q:
            if b.startswith((f"{sd}Shoulder", f"{sd}Arm", f"{sd}ForeArm", f"{sd}Hand")):
                p.q[b] = p.q[b].slerp(q.q[b], k)

    # -- the whole figure -------------------------------------------------
    def body(self, p, c):
        """Trunk only: enough to know where the chest is."""
        p.move("Hips", *c["hips"])
        p.rot("Hips", *c["hipr"]).rot("Spine", *c["spine"]).rot("Chest", *c["chest"])
        return p

    def root(self, p, c):
        x, y, z, w = c["root"]
        return p.move("Root", x, y, z).rot("Root", z=w)

    def perform(self, p, c, t=0.0):
        self.body(p, c)
        for sd, k in (("Left", "lf"), ("Right", "rf")):
            x, y, z, pitch, yaw = c[k]
            # toes stay flat on the ground while the heel lifts, relax in the air, and lie flat in a fall
            soft = smooth(z / 0.12)
            toe = (min(pitch, 92) * (1 - soft) + min(pitch, 58) * soft) * (1 - smooth((pitch - 95) / 45))
            p.foot(sd, x=x, y=y, z=z, pitch=pitch, yaw=yaw, toe=toe if pitch > 0 else 0)
        yaw, pitch, tilt = c["look"]
        G, _ = p.world("Chest")
        want = euler(x=pitch, y=tilt, z=yaw)
        a = math.degrees(G["Chest"].rotation_difference(want).angle)
        want = G["Chest"].slerp(want, min(1, self.neck / max(a, 1e-3)))
        neck = G["Chest"].slerp(want, 0.42)
        p.q["Neck"] = G["Chest"].inverted() @ neck
        p.q["Head"] = neck.inverted() @ want
        self.wield(p, c)
        if self.dress:
            self.dress(p, c, t)
        self.root(p, c)
        return p

    # -- clips --------------------------------------------------------------
    def lead_with_edge(self, score, calm=150, fast=420, blade="blade", edge="edge", one_edge=None):
        """While the blade is quick its edge follows the swing; in between it turns over smoothly
        and it ends as it began. For the thing in the left hand: blade="lblade", edge="ledge"."""
        one_edge = self.one_edge if one_edge is None else one_edge
        dt = 1 / 120
        n = int(round(score.length / dt)) + 1
        cs = [score.at(i * dt) for i in range(n)]
        face = [(c[blade][0] + c["root"][3], c[blade][1]) for c in cs]
        speed, want = [], []
        for i in range(n):
            v = (aim(*face[min(i + 1, n - 1)]) - aim(*face[max(i - 1, 0)])) / (2 * dt)
            speed.append(math.degrees(v.length))
            want.append(edge_of(face[i], v, cs[i][edge] if one_edge else None) if v.length > 0.1 else 0)
        # quick stretches: (first index, last index); short lulls inside a swing do not count
        runs = []
        for i, v in enumerate(speed):
            if v > fast:
                if runs and i - runs[-1][1] < 0.05 / dt:
                    runs[-1][1] = i
                else:
                    runs.append([i, i])
        out = [c[edge] for c in cs]
        full = 360 if one_edge else 180
        keys = [(0, out[0])]
        for a, b in runs:
            if b - a < 3:
                continue
            seg = []
            for i in range(a, b + 1):
                w = want[i]
                ref = seg[-1] if seg else keys[-1][1]
                w += full * round((ref - w) / full)
                seg.append(w)
            keys += [(i, w) for i, w in zip(range(a, b + 1), seg)]
        end = out[-1] + full * round((keys[-1][1] - out[-1]) / full)
        keys.append((n - 1, end))
        # in between: smooth steps from key to key
        res, k = [], 0
        for i in range(n):
            while k < len(keys) - 2 and i > keys[k + 1][0]:
                k += 1
            (a, x), (b, y) = keys[k], keys[k + 1]
            res.append(x + (y - x) * smooth((i - a) / max(b - a, 1)))
        r = 5
        soft = [sum(res[clamp(i + q, 0, n - 1)] for q in range(-r, r + 1)) / (2 * r + 1) for i in range(n)]
        soft[0], soft[-1] = res[0], res[-1]
        return lambda t: soft[min(int(round(t / dt)), n - 1)]

    def steady_fists(self, pose_at, length, loop=False):
        """Looks at the whole clip and finds the calmest way for both fists to turn around the
        grip; straight ahead of the forearm alone would flip when arm and shaft come in line.
        A loop is laid out three times and the middle taken, so that its end meets its beginning."""
        n = int(round(length * FPS)) + 1
        seen = []
        for i in range(n):
            self.wield(self.body(Pose(self.rig), pose_at(i / FPS)), pose_at(i / FPS))
            seen.append(dict(self.forearm))
        times = [i / FPS for i in range(n)]
        if loop:
            seen, times = seen[:-1] * 3 + seen[:1], times[:-1] * 3 + times[:1]
        step = 6
        deg = np.arange(0, 360, step)
        turn_ = np.minimum((deg[:, None] - deg[None]) % 360, (deg[None] - deg[:, None]) % 360) / step
        tracks = []
        for sd in ("Right", "Left"):
            u, ref, want, sure = None, [], [], []
            last = None
            for i, o in enumerate(seen):
                c = pose_at(times[i])
                mine = "lblade" if sd == "Left" and c.get("own", 0) > 0.5 else "blade"
                b, f = o.get(sd, (aim(*c[mine]) if "axis" not in c else V(c["axis"][0]).normalized(), None))
                if u is None:
                    u = b.orthogonal().normalized()
                else:
                    u = last.rotation_difference(b) @ u
                    u = (u - b * u.dot(b)).normalized()
                last = b
                ref.append((u.copy(), b.cross(u)))
                across = (f - b * f.dot(b)) if f else V((0, 0, 0))
                want.append(math.degrees(math.atan2(across.dot(ref[-1][1]), across.dot(u))))
                sure.append(across.length_squared)
            cost, back = None, []
            for a, w in zip(want, sure):  # cheapest path through all angles
                here = w * (1 - np.cos(np.radians(deg - a)))
                if cost is None:
                    cost = here * 4
                    continue
                through = cost[:, None] + 0.022 * turn_ ** 2
                back.append(through.argmin(0))
                cost = through.min(0) + here
            path = [int((cost + 4 * here).argmin())]
            for b_ in reversed(back):
                path.append(int(b_[path[-1]]))
            a = np.unwrap(np.radians(deg[path[::-1]]))
            g = np.exp(-0.5 * (np.arange(-4, 5) / 1.7) ** 2)
            a = np.convolve(np.pad(a, 4, mode="edge"), g / g.sum(), "valid")
            track = [r_[0] * math.cos(x) + r_[1] * math.sin(x) for r_, x in zip(ref, a)]
            tracks.append(track[n - 1 : 2 * n - 1] if loop else track)

        def at(t):
            i = min(int(round(t * FPS)), n - 1)
            return tracks[0][i], tracks[1][i]
        return at

    def clip(self, name, length, pose_at, loop=False, **kw):
        """Clip from a function t -> channels."""
        fists = self.steady_fists(pose_at, length, loop)

        def f(p, t):
            self.perform(p, dict(pose_at(t), knuckles=fists(t)), t)
        return Clip(name, length, f, loop=loop, **kw)

    def scored(self, name, score, follow=True, extra=None, follow_left=False, **kw):
        """Clip from a score. follow: the edge leads every swing, follow_left: that of the second
        blade too. extra(c, t) -> channels."""
        edge = self.lead_with_edge(score) if follow else None
        ledge = self.lead_with_edge(score, blade="lblade", edge="ledge", one_edge=False) if follow_left else None

        def pose_at(t):
            c = score.at(t)
            if edge:
                c["edge"] = edge(t)
            if ledge:
                c["ledge"] = ledge(t)
            return extra(c, t) if extra else c
        return self.clip(name, score.length, pose_at, **kw)

    # -- small helpers for `dress` ---------------------------------------------
    @staticmethod
    def thigh(p, sd):
        """How far a thigh is swung: degrees forward, degrees outward."""
        s = 1 if sd == "Left" else -1
        d = p.q[f"{sd}UpLeg"] @ V((0, 0, -1))
        return math.degrees(math.atan2(-d.y, max(-d.z, 0.2))), math.degrees(math.atan2(d.x * s, max(-d.z, 0.35)))

    @staticmethod
    def swing(p, sd):
        """Turn of an upper arm without its roll: shoulder pieces follow a share of it."""
        a0 = (p.rig.head[f"{sd}ForeArm"] - p.rig.head[f"{sd}Arm"]).normalized()
        return a0.rotation_difference(p.q[f"{sd}Arm"] @ a0)

    @staticmethod
    def plumb(p, bones, k=0.85):
        """Things on strings start out hanging straight down, whatever the body does."""
        G, _ = p.world()
        for b in bones:
            want = G[p.rig.parent[b]].inverted() @ V((0, 0, -1))
            rest = (p.rig.tail[b] - p.rig.head[b]).normalized()
            p.q[b] = Quaternion().slerp(rest.rotation_difference(want), k)

    @staticmethod
    def free(p, c, bone, pos, q, size=1.0):
        """Put a bone that hangs on the root anywhere in the world (thrown, planted, falling things)."""
        x, y, z, w = c["root"]
        qr = euler(z=w).inverted()
        p.q[bone] = qr @ q
        p.t[bone] = qr @ (V(pos) - V((x, y, z))) - p.rig.head[bone]
        p.scale(bone, max(size, 0.001))

    def apose(self, weapon=((-0.95, -0.05, 0.9), (0, 0, 1), (0, -1, 0)), offhand=None, hide=(), more=None):
        """The rest pose as a clip: arms hang a little, the weapon stands upright beside the figure.
        weapon, offhand: (where, direction of the blade, direction of the edge) or None = in the hand."""
        def f(p, t):
            for sd, s in SIDES:
                p.q[f"{sd}ForeArm"] = turn((0, 1, 0), s * 5)
                self.fingers(p, sd, "rest", 0.8)
            for bone, hand, s, spot in (("Weapon", "RightHand", -1, weapon), ("Offhand", "LeftHand", 1, offhand)):
                if not spot or bone not in p.rig.head:
                    continue
                G, H = p.world(bone)
                at, b, e = spot
                q = (frame_of(b, e) @ frame_of((0, -1, 0), mir(self.arm, s)).transposed()).to_quaternion()
                p.q[bone] = G[hand].inverted() @ q
                p.t[bone] = G[hand].inverted() @ (V(at) - H[hand]) - (p.rig.head[bone] - p.rig.head[hand])
            if more:
                more(p)
            for b in hide:
                p.scale(b, 0.001)
        return Clip("A-Pose", 1 / 30, f, springs=False)

    # -- checks ---------------------------------------------------------------
    def jumps(self, c, limit=26, skip=("Weapon",)):
        """Joints that change their speed abruptly from one frame to the next (degrees per frame)."""
        ps = bake(self.rig, c)
        bad = {}
        for b in self.rig.order:
            if b.startswith(skip) or "Hand" in b[5:] and b[-1].isdigit():
                continue
            q = [p.q[b] for p in ps]
            step = [q[i].rotation_difference(q[i + 1]) for i in range(len(q) - 1)]
            for i in range(len(step) - 1):
                d = math.degrees(step[i].rotation_difference(step[i + 1]).angle)
                d = min(d, 360 - d)
                if d > max(limit, bad.get(b, (0, 0))[0]):
                    bad[b] = (d, i + 1)
        if bad:
            print(f"jumps  {c.name:14} " + ", ".join(f"{b} {d:.0f}@{i/FPS:.2f}" for b, (d, i) in sorted(bad.items(), key=lambda x: -x[1][0])[:6]))

    def strain(self, clips, skip=("Weapon",)):
        """Report hands that lose the grip and wrists that bend too far."""
        for c in clips:
            self.log.clear()
            bake(self.rig, c)
            if not self.log:
                continue
            bend = lambda q, sd, s: math.degrees((q.q[f"{sd}Hand"] @ mir(self.arm, s)).angle(mir(self.arm, s)))
            fr = [(1000 * a, 1000 * b, bend(q, "Right", -1), bend(q, "Left", 1), i) for i, (a, b, q) in enumerate(self.log)]
            worst = lambda k: "{:.0f}@{:.2f}".format(*(lambda x: (x[k], x[4] / FPS))(max(fr, key=lambda x: x[k])))
            self.jumps(c, skip=skip)
            print(f"strain {c.name:14} off the grip, mm: right {worst(0)}, left {worst(1)}; wrist bend: right {worst(2)}, left {worst(3)}")
