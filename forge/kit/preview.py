"""Fast Cycles contact sheet of the rest pose and chosen animation frames.
Orthographic, so it can be laid next to a concept sheet."""
from __future__ import annotations

import math
from pathlib import Path

import bpy
from mathutils import Vector

from .anim import FPS, bake

V = Vector


def _setup(size, samples):
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    s.cycles.device = "CPU"
    s.cycles.samples = samples
    s.cycles.use_denoising = True
    s.cycles.max_bounces = 3
    s.render.resolution_x, s.render.resolution_y = size
    s.render.film_transparent = False
    s.view_settings.view_transform = "Standard"
    s.render.image_settings.file_format = "PNG"
    w = bpy.data.worlds.new("w")
    s.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.42, 0.46, 0.55, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = 0.75
    for rot, e, c in (((50, 0, -38), 3.2, (1, 0.94, 0.85)), ((60, 0, 140), 1.6, (0.7, 0.82, 1))):
        l = bpy.data.lights.new("sun", "SUN")
        l.energy, l.color, l.angle = e, c, 0.15
        o = bpy.data.objects.new("sun", l)
        o.rotation_euler = [math.radians(a) for a in rot]
        bpy.context.collection.objects.link(o)
    cam = bpy.data.cameras.new("cam")
    cam.type = "ORTHO"
    co = bpy.data.objects.new("cam", cam)
    bpy.context.collection.objects.link(co)
    s.camera = co
    return s, co


def _look(cam, target, az, el, dist, scale):
    a, e = math.radians(az), math.radians(el)
    d = V((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
    cam.location = target + d * dist
    cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    cam.data.ortho_scale = scale


def _tint_glow():
    for m in bpy.data.materials:
        nt = m.node_tree
        b = nt.nodes.get("Principled BSDF")
        c = nt.nodes.get("Color Attribute") or next((n for n in nt.nodes if n.type == "VERTEX_COLOR"), None)
        if b and c and b.inputs["Emission Strength"].default_value > 0:
            nt.links.new(c.outputs["Color"], b.inputs["Emission Color"])


def _untint():
    for m in bpy.data.materials:
        nt = m.node_tree
        for l in [l for l in nt.links if l.to_socket.name == "Emission Color"]:
            nt.links.remove(l)


def apply_pose(arm, rig, pose):
    from .export import local_scale

    for b in rig.order:
        pb = arm.pose.bones[b]
        rest = arm.data.bones[b].matrix_local.to_quaternion()
        inv = rest.inverted()
        pb.rotation_quaternion = inv @ pose.q[b] @ rest
        pb.location = inv @ pose.t[b]
        pb.scale = local_scale(rest, pose.s[b])
    bpy.context.view_layer.update()


def sheet(obj, arm, rig, clips, springs, out: Path, poses=(), hulls=None, px=460, samples=12):
    """poses: list of (clip name, time, azimuth, elevation) or ('rest', az, el[, zoom, z])."""
    s, cam = _setup((px, px), samples)
    _tint_glow()
    lo = V([min(c[i] for c in obj.bound_box) for i in range(3)])
    hi = V([max(c[i] for c in obj.bound_box) for i in range(3)])
    mid = (lo + hi) / 2
    size = max(hi.x - lo.x, hi.z - lo.z) * 1.08
    poses = poses or [("rest", 0, 4), ("rest", 90, 4), ("rest", 180, 4), ("rest", 35, 15)]
    byname = {c.name: c for c in clips}
    cache = {}
    files = []
    for i, p in enumerate(poses):
        if p[0] == "rest":
            for pb in arm.pose.bones:
                pb.matrix_basis.identity()
            bpy.context.view_layer.update()
            zoom = p[3] if len(p) > 3 else 1
            t = mid.copy()
            if len(p) > 4:
                t.z = p[4]
            _look(cam, t, p[1], p[2], 12, size / zoom)
        else:
            c = byname[p[0]]
            if c.name not in cache:
                cache[c.name] = bake(rig, c, springs, hulls)
            fr = cache[c.name]
            apply_pose(arm, rig, fr[min(int(round(p[1] * FPS)), len(fr) - 1)])
            _look(cam, mid, p[2], p[3], 12, size * 1.05)
        f = out.parent / f"s_{out.stem}_{i:02d}.png"
        s.render.filepath = str(f)
        bpy.ops.render.render(write_still=True)
        files.append(f)
    for pb in arm.pose.bones:
        pb.matrix_basis.identity()
    _untint()
    # montage
    import numpy as np

    cols = min(4, len(files))
    rows = math.ceil(len(files) / cols)
    big = np.zeros((rows * px, cols * px, 4), np.float32)
    big[..., 3] = 1
    for i, f in enumerate(files):
        im = bpy.data.images.load(str(f))
        a = np.empty(px * px * 4, np.float32)
        im.pixels.foreach_get(a)
        a = a.reshape(px, px, 4)
        r, c = divmod(i, cols)
        r = rows - 1 - r
        big[r * px : (r + 1) * px, c * px : (c + 1) * px] = a
        f.unlink()
    im = bpy.data.images.new("sheet", cols * px, rows * px)
    im.pixels.foreach_set(big.reshape(-1))
    im.filepath_raw = str(out)
    im.file_format = "PNG"
    im.save()
    print("sheet:", out)
