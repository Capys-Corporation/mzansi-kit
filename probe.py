"""Open exported files in a clean Blender and report what arrived, for check.py.

    blender -b --factory-startup -P probe.py -- jobs.json
jobs.json: [{"file": ..., "save": ...npz}, ...]
"""
import json
import sys

import bpy
import numpy as np


def bring(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    kind = path.rsplit(".", 1)[1].lower()
    if kind == "fbx":
        bpy.ops.import_scene.fbx(filepath=path)
    elif kind == "obj":
        bpy.ops.wm.obj_import(filepath=path, forward_axis="NEGATIVE_Z", up_axis="Y")
    else:
        bpy.ops.import_scene.gltf(filepath=path, disable_bone_shape=True)


def report(save):
    pos, uvs, names, scales, clips = [], [], [], [], []
    rigs = [o for o in bpy.context.scene.objects if o.type == "ARMATURE"]
    for action in bpy.data.actions:
        clips.append((action.name.split("|")[-1], (action.frame_range[1] - action.frame_range[0]) / bpy.context.scene.render.fps))
    for rig in rigs:                                      # a person: look at the first moment of standing
        idle = next((a for a in bpy.data.actions if a.name.split("|")[-1] == "idle"), None)
        if idle and rig.animation_data:
            for track in rig.animation_data.nla_tracks:
                track.mute = True
            rig.animation_data.action = idle
            bpy.context.scene.frame_set(int(round(idle.frame_range[0])))
    bpy.context.view_layer.update()
    seen = bpy.context.evaluated_depsgraph_get()
    for obj in bpy.context.scene.objects:
        if obj.type != "MESH":
            continue
        mesh = obj.evaluated_get(seen).data if rigs else obj.data
        mesh.calc_loop_triangles()
        world = np.array(obj.matrix_world)
        verts = np.array([v.co for v in mesh.vertices], float) @ world[:3, :3].T + world[:3, 3]
        verts = verts[:, [0, 2, 1]] * (1, 1, -1)          # Blender z up back to y up, front +z
        layer = mesh.uv_layers.active.data
        for tri in mesh.loop_triangles:
            pos.append(verts[list(tri.vertices)])
            uvs.append([(layer[i].uv[0], 1.0 - layer[i].uv[1]) for i in tri.loops])
            names.append(obj.name)
        scales.append(list(obj.scale) + [np.linalg.det(world[:3, :3])])
    images = [(i.size[0], i.size[1], bool(i.packed_file) or i.has_data)
              for i in bpy.data.images if i.name != "Render Result"]
    for i in bpy.data.images:
        if i.name != "Render Result" and i.size[0]:
            i.pixels[0]                                   # really load it
    np.savez(save, pos=np.array(pos), uv=np.array(uvs), node=np.array(names), scales=np.array(scales),
             clips=np.array([(n, str(s)) for n, s in clips], dtype="U40").reshape(-1, 2), bones=np.array([b.name for r in rigs for b in r.data.bones], dtype="U40"),
             images=np.array(images if images else np.zeros((0, 3))))


for job in json.load(open(sys.argv[sys.argv.index("--") + 1])):
    try:
        bring(job["file"])
        report(job["save"])
        print("PROBED", job["file"], flush=True)
    except Exception as error:  # the checker treats a missing report as a failure
        print("PROBE FAILED", job["file"], error, flush=True)
