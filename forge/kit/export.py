"""Kit -> Blender scene -> GLB."""
from __future__ import annotations

import json
import math
import os
import random
import time
from pathlib import Path
from typing import Sequence

import bpy
import numpy as np
from mathutils import Matrix, Quaternion, Vector
from mathutils.bvhtree import BVHTree

from .anim import FPS, Clip, Spring, bake
from .geo import Mesh, hex_rgb, merge
from .rig import Rig

V = Vector

# name -> metallic, roughness, emission strength.
# The engine (src/engine/materials.ts) upgrades these by NAME; the values here are the
# plain glTF fallback, so a GLB also looks right in any other viewer.
MATERIALS = {
    "matte": (0.0, 0.82, 0),
    "skin": (0.0, 0.62, 0),
    "cloth": (0.0, 0.92, 0),
    "leather": (0.0, 0.58, 0),
    "hair": (0.0, 0.55, 0),
    "wood": (0.0, 0.74, 0),
    "stone": (0.0, 0.88, 0),
    "foliage": (0.0, 0.80, 0),
    "bone": (0.0, 0.60, 0),
    "metal": (0.2, 0.54, 0),
    "gold": (0.25, 0.5, 0),
    "gem": (0.0, 0.08, 0.6),
    "glow": (0.0, 0.5, 4.0),
    "eye": (0.0, 0.18, 0),
}


def _reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.fps = FPS


def _material(name):
    metal, rough, emit = MATERIALS[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = rough
    c = nt.nodes.new("ShaderNodeVertexColor")
    c.layer_name = "Color"
    nt.links.new(c.outputs["Color"], b.inputs["Base Color"])
    if emit:
        # plain white emissive in glTF; the engine tints it with the vertex colour
        b.inputs["Emission Color"].default_value = (1, 1, 1, 1)
        b.inputs["Emission Strength"].default_value = emit * 0.25
    return m


def _fib(n):
    out = []
    for i in range(n):
        z = 1 - (i + 0.5) / n
        r = math.sqrt(1 - z * z)
        a = i * 2.399963
        out.append((r * math.cos(a), r * math.sin(a), z, z))
    return out


def ambient_occlusion(verts, tris, normals, height, rays=40, ghosts=(), inset=0.06):
    """Per-corner AO in 0..1, ray cast in the rest pose. `ghosts` receive but do not cast."""
    solid = [t for i, t in enumerate(tris) if i not in ghosts]
    tree = BVHTree.FromPolygons(verts, solid or tris)
    near = 0.006 * height  # rays start past decals lying on the surface
    dirs = _fib(rays)
    reach = 0.16 * height
    eps = 0.0012 * height
    cache: dict = {}
    out = np.ones((len(tris), 3), np.float32)
    total = sum(d[3] for d in dirs)
    for i, t in enumerate(tris):
        n = normals[i]
        c = (verts[t[0]] + verts[t[1]] + verts[t[2]]) / 3
        a = V((1, 0, 0)) if abs(n.x) < 0.8 else V((0, 1, 0))
        s = n.cross(a).normalized()
        u = n.cross(s)
        ds = None
        for k in range(3):
            p = verts[t[k]]
            key = (round(p.x, 3), round(p.y, 3), round(p.z, 3), round(n.x, 1), round(n.y, 1), round(n.z, 1))
            if key in cache:
                out[i, k] = cache[key]
                continue
            if ds is None:
                ds = [(s * x + u * y + n * z, w) for x, y, z, w in dirs]
            o = p.lerp(c, inset) + n * eps
            occ = 0.0
            for d, w in ds:
                hit = tree.ray_cast(o + d * near, d, reach)
                if hit[0] is not None:
                    f = 1 - hit[3] / reach
                    occ += w * f
            v = max(1 - 1.25 * occ / total, 0.0)
            cache[key] = v
            out[i, k] = v
    return out


def build_scene(meshes: Mesh | Sequence[Mesh], rig: Rig, name: str, seed=1, ao=True, gradient=0.10, whole_facets=False, ao_inset=0.06, apart=(), ao_floor=None):
    """Create the skinned object. Returns (object, armature, stats).
    whole_facets: shade and tint every modelled face as one flat facet, however it is
    triangulated and even if it is slightly bent. ao_inset: how far from the corner towards the
    middle of a facet its occlusion is measured; more keeps hidden corners from staining it. apart: bones
    whose parts travel (a weapon); body and part do not darken each other. ao_floor: darkest
    value per material, for thin cloth that flies up and shows its lining."""
    _reset()
    m = meshes if isinstance(meshes, Mesh) else merge(meshes)
    lo, hi = m.bounds()
    height = max(hi.z - lo.z, (hi - lo).length * 0.4)

    me = bpy.data.meshes.new(name)
    # triangulate through Blender for good diagonals
    me.from_pydata([tuple(v) for v in m.v], [], m.f)
    names = sorted(set(m.mat))
    for n in names:
        me.materials.append(_material(n))
    me.polygons.foreach_set("material_index", [names.index(x) for x in m.mat])
    me.polygons.foreach_set("use_smooth", m.smooth)
    fid = me.attributes.new("fid", "INT", "FACE")
    fid.data.foreach_set("value", list(range(len(m.f))))
    import bmesh

    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.triangulate(bm, faces=bm.faces, quad_method="BEAUTY", ngon_method="BEAUTY")
    bad = [f for f in bm.faces if f.calc_area() < 1e-10]
    bmesh.ops.delete(bm, geom=bad, context="FACES_ONLY")
    bm.to_mesh(me)
    bm.free()
    me.update()

    nt = len(me.polygons)
    verts = [v.co.copy() for v in me.vertices]
    tris = [tuple(p.vertices) for p in me.polygons]
    nrm = [p.normal.copy() for p in me.polygons]
    ids = np.zeros(nt, np.int32)
    me.attributes["fid"].data.foreach_get("value", ids)

    # colours: base * per-facet jitter * vertical gradient, AO in alpha
    rnd = random.Random(seed)
    lin = {c: np.array(hex_rgb(c)) for c in set(m.col)}
    ja = [rnd.uniform(-1, 1) for _ in range(nt)]
    if whole_facets:
        ja = [ja[i % nt] for i in ids]
        whole = {i: n for i, _, n in m.centers()}
        for i, f in enumerate(ids):
            n = whole[int(f)]
            if n.dot(nrm[i]) > 0.5:  # triangulation may have turned a degenerate sliver around
                nrm[i] = n.copy()
    base = np.array([lin[m.col[i]] for i in ids])
    jit = np.array([m.jit[i] for i in ids])
    val = 1 + np.array(ja) * jit * 2.2
    col = np.repeat((base * val[:, None])[:, None, :], 3, axis=1)
    z = np.array([[verts[i].z for i in t] for t in tris])
    g = 1 - gradient * (1 - (z - lo.z) / max(hi.z - lo.z, 1e-6)) ** 1.5
    emissive = np.array([m.mat[i] in ("glow", "gem", "eye") for i in ids])
    g[emissive] = 1
    col *= g[:, :, None]
    t0 = time.time()
    ghosts = {i for i, f in enumerate(ids) if m.mat[f] in ("glow", "eye")}
    a = np.ones((nt, 3), np.float32)
    if ao:
        rides = lambda i: next((b for b in apart if b in (m.w[i] if i < len(m.w) else {})), "")
        side = [rides(m.f[f][0]) for f in ids]
        for g_ in set(side):
            idx = [i for i in range(nt) if side[i] == g_]
            a[idx] = ambient_occlusion(verts, [tris[i] for i in idx], [nrm[i] for i in idx], height, ghosts={k for k, i in enumerate(idx) if i in ghosts}, inset=ao_inset)
    for name_, low_ in (ao_floor or {}).items():
        rows = [i for i in range(nt) if m.mat[ids[i]] == name_]
        a[rows] = low_ + (1 - low_) * a[rows]
    a[emissive] = 1
    rgba = np.concatenate([np.clip(col, 0, 1), a[:, :, None]], axis=2).astype(np.float32)
    ca = me.color_attributes.new("Color", "FLOAT_COLOR", "CORNER")
    ca.data.foreach_set("color", rgba.reshape(-1))
    me.color_attributes.active_color = ca
    me.attributes.remove(me.attributes["fid"])
    if whole_facets:
        me.normals_split_custom_set([nrm[i] for i in range(nt) for _ in range(3)])

    obj = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(obj)

    # armature
    ad = bpy.data.armatures.new(f"{name}Rig")
    arm = bpy.data.objects.new(f"{name}Rig", ad)
    bpy.context.collection.objects.link(arm)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode="EDIT")
    for b in rig.order:
        eb = ad.edit_bones.new(b)
        eb.head, eb.tail = rig.head[b], rig.tail[b]
        if rig.parent[b]:
            eb.parent = ad.edit_bones[rig.parent[b]]
    bpy.ops.object.mode_set(mode="OBJECT")

    groups = {}
    root = rig.order[0]
    w = m.w + [{} for _ in range(len(m.v) - len(m.w))]
    unbound = 0
    for i, ws in enumerate(w):
        if not ws:
            ws = {root: 1.0}
            unbound += 1
        top = sorted(ws.items(), key=lambda x: -x[1])[:4]
        s = sum(x for _, x in top)
        for b, x in top:
            assert b in rig.head, f"weight for unknown bone {b}"
            if b not in groups:
                groups[b] = obj.vertex_groups.new(name=b)
            groups[b].add([i], x / s, "REPLACE")
    obj.parent = arm
    mod = obj.modifiers.new("Armature", "ARMATURE")
    mod.object = arm
    for pb in arm.pose.bones:
        pb.rotation_mode = "QUATERNION"

    stats = {
        "triangles": nt,
        "vertices": len(me.vertices),
        "bones": len(rig.order),
        "materials": names,
        "size": [round(hi.x - lo.x, 3), round(hi.z - lo.z, 3), round(hi.y - lo.y, 3)],
        "unbound": unbound,
        "aoSeconds": round(time.time() - t0, 1),
    }
    return obj, arm, stats


def hulls_of(m: Mesh, rig: Rig):
    """Points carried by each bone, relative to the bone head."""
    out: dict = {}
    for v, w in zip(m.v, m.w):
        if w:
            b = max(w, key=w.get)
            out.setdefault(b, []).append(tuple(v - rig.head[b]))
    return {b: np.array(p) for b, p in out.items()}


def local_scale(rest: Quaternion, s: Vector) -> Vector:
    """Character-space scale -> bone-local scale (exact when the bone is axis aligned)."""
    m = rest.to_matrix().transposed()
    return V([sum(m[i][j] ** 2 * s[j] for j in range(3)) for i in range(3)])


def _key(action, slot, arm, rig, poses):
    layer = action.layers.new("Layer")
    strip = layer.strips.new(type="KEYFRAME")
    bag = strip.channelbag(slot, ensure=True)
    n = len(poses)
    frames = np.arange(n, dtype=np.float32)

    def curve(path, idx, vals, group):
        fc = bag.fcurves.new(path, index=idx, group_name=group)
        fc.keyframe_points.add(n)
        co = np.empty(n * 2, np.float32)
        co[0::2], co[1::2] = frames, vals
        fc.keyframe_points.foreach_set("co", co)
        fc.keyframe_points.foreach_set("interpolation", [1] * n)  # linear
        fc.update()

    for b in rig.order:
        rest = arm.data.bones[b].matrix_local.to_quaternion()
        inv = rest.inverted()
        qs = []
        prev = None
        for p in poses:
            q = (inv @ p.q[b] @ rest).normalized()
            if prev is not None and q.dot(prev) < 0:
                q.negate()
            qs.append(q)
            prev = q
        for k in range(4):
            curve(f'pose.bones["{b}"].rotation_quaternion', k, [q[k] for q in qs], b)
        ts = [inv @ p.t[b] for p in poses]
        for k in range(3):
            curve(f'pose.bones["{b}"].location', k, [t[k] for t in ts], b)
        ss = [local_scale(rest, p.s[b]) for p in poses]
        for k in range(3):
            curve(f'pose.bones["{b}"].scale', k, [s[k] for s in ss], b)


def animate(arm, rig: Rig, clips: Sequence[Clip], springs: Sequence[Spring] = (), hulls=None):
    ad = arm.animation_data_create()
    info = []
    for c in clips:
        poses = bake(rig, c, springs, hulls)
        act = bpy.data.actions.new(c.name)
        slot = act.slots.new("OBJECT", arm.name)
        _key(act, slot, arm, rig, poses)
        tr = ad.nla_tracks.new()
        tr.name = c.name
        st = tr.strips.new(c.name, 0, act)
        st.action_slot = slot
        tr.mute = True
        info.append({"name": c.name, "duration": round((len(poses) - 1) / FPS, 3), "loop": c.loop})
    return info


def audit(obj, rig: Rig, clips, springs=(), hulls=None, every=3):
    """Report how far each clip sinks below the ground, and foot slide while planted."""
    me = obj.data
    n = len(me.vertices)
    co = np.empty(n * 3, np.float32)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    names = [g.name for g in obj.vertex_groups]
    W = np.zeros((n, len(names)), np.float32)
    for v in me.vertices:
        for g in v.groups:
            W[v.index, g.group] = g.weight
    lines = []
    for c in clips:
        poses = bake(rig, c, springs, hulls)
        low, at, who = 9.0, 0, ""
        for i in range(0, len(poses), every):
            G, P = poses[i].world()
            z = np.zeros(n, np.float32)
            for k, b in enumerate(names):
                idx = np.nonzero(W[:, k])[0]
                m = np.array(G[b].to_matrix())
                s = np.array(poses[i].s[b])
                local = (co[idx] - np.array(rig.head[b])) * s
                z[idx] += W[idx, k] * (local @ m[2] + P[b].z)
            j = int(z.argmin())
            if z[j] < low:
                low, at, who = float(z[j]), i, names[int(W[j].argmax())]
        lines.append(f"{c.name} {low*100:+.1f}cm@{at/FPS:.2f}s {who}" + (" <-- SINKS" if low < -0.03 else ""))
    print("ground:", " | ".join(lines))


def save_glb(path: Path):
    for tr in [t for o in bpy.data.objects if o.animation_data for t in o.animation_data.nla_tracks]:
        tr.mute = False
    bpy.ops.export_scene.gltf(
        filepath=str(path.resolve()),
        export_format="GLB",
        export_yup=True,
        export_animations=True,
        export_animation_mode="NLA_TRACKS",
        export_force_sampling=True,
        export_optimize_animation_size=False,
        export_skins=True,
        export_all_influences=False,
        export_influence_nb=4,
        export_def_bones=False,
        export_texcoords=False,
        export_normals=True,
        export_vertex_color="ACTIVE",
        export_materials="EXPORT",
        export_cameras=False,
        export_lights=False,
    )


def forge(folder: Path, meshes, rig: Rig, clips: Sequence[Clip], springs=(), *, sheet=None, draft=False, check=False, sheet_poses=(), **kw):
    """Build, export and report one asset. `folder` is library/assets/<id>."""
    from . import preview

    folder = Path(folder)
    aid = folder.name
    work = Path(os.environ.get("FORGE_OUT", ".forge")) / aid
    work.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    meshes = meshes if isinstance(meshes, Mesh) else merge(meshes)
    hulls = hulls_of(meshes, rig)
    obj, arm, stats = build_scene(meshes, rig, aid, ao=not draft, **kw)
    if stats["unbound"]:
        print(f"!! {stats['unbound']} vertices have no bone and stick to the root")
    if sheet:
        preview.sheet(obj, arm, rig, clips, springs, work / f"{sheet}.png", sheet_poses, hulls)
    if sheet or check:
        audit(obj, rig, clips, springs, hulls)
    if not draft:
        stats["clips"] = animate(arm, rig, clips, springs, hulls)
        save_glb(work / "raw.glb")
        (work / "stats.json").write_text(json.dumps(stats, indent=2))
    stats["seconds"] = round(time.time() - t0, 1)
    print(json.dumps({k: v for k, v in stats.items() if k != "clips"}))
    return stats
