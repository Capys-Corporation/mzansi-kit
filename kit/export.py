"""Turn baked triangles into Blender objects and write GLB, FBX and OBJ.

Modelling space is glTF style (y up, front +z). Blender is z up with front -y:
(x, y, z) here becomes (x, -z, y) in Blender, a pure turn (nothing mirrored).
"""
import os

import bpy

from mathutils import Matrix, Vector

from . import glb as glbfile
from . import motion
from .credit import CREDIT
from .mesh import flaps
from .palette import uv

GLASS_ALPHA = 0.22            # a window is a thin solid, so you look through two layers of this


def to_bl(p):
    return (p[0], -p[2], p[1])


def clean_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def materials(texture):
    image = bpy.data.images.load(texture)
    out = []
    for name, alpha, rough in (("main", 1.0, 0.85), ("glass", GLASS_ALPHA, 0.12)):
        mat = bpy.data.materials.new("palette" if name == "main" else "glass")
        mat.use_nodes = True
        mat.use_backface_culling = True
        nodes = mat.node_tree.nodes
        bsdf = nodes["Principled BSDF"]
        tex = nodes.new("ShaderNodeTexImage")
        tex.image = image
        mat.node_tree.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
        bsdf.inputs["Roughness"].default_value = rough
        bsdf.inputs["Metallic"].default_value = 0.0
        bsdf.inputs["Alpha"].default_value = alpha
        if alpha < 1.0:
            mat.surface_render_method = "BLENDED"
        out.append(mat)
    return out


def make_objects(thing, baked, mats):
    """One object per node; loose parts are children of the body."""
    objects = []
    body = None
    for node, tris in baked.items():
        origin = thing.origins[node]
        verts, index, faces, loop_uv, loop_n, face_mat = [], {}, [], [], [], []
        used_glass = any(t["mat"] == "glass" for t in tris)
        whole = []
        for t in tris:
            idx = []
            for p in t["pts"]:
                key = (t["part"], round(p[0] * 20000), round(p[1] * 20000), round(p[2] * 20000))
                if key not in index:
                    index[key] = len(verts)
                    verts.append(to_bl((p[0] - origin[0], p[1] - origin[1], p[2] - origin[2])))
                idx.append(index[key])
            if len(set(idx)) == 3:
                whole.append((idx, t))
        lost = flaps([idx for idx, _ in whole])
        for i, (idx, t) in enumerate(whole):
            if i in lost:
                continue
            faces.append(idx)
            face_mat.append(1 if t["mat"] == "glass" else 0)
            for n, tone in zip(t["normals"], t["tones"]):
                u, v = uv(t["sw"], tone)
                loop_uv.append((u, 1.0 - v))     # Blender counts v from the bottom
                loop_n.append(to_bl(n))
        mesh = bpy.data.meshes.new(node)
        mesh.from_pydata(verts, [], faces)
        mesh.materials.append(mats[0])
        if used_glass:
            mesh.materials.append(mats[1])
        layer = mesh.uv_layers.new(name="UVMap")
        for i, pair in enumerate(loop_uv):
            layer.data[i].uv = pair
        for i, poly in enumerate(mesh.polygons):
            poly.material_index = face_mat[i]
            poly.use_smooth = True
        mesh.normals_split_custom_set(loop_n)
        mesh.update()
        obj = bpy.data.objects.new(node, mesh)
        obj.location = to_bl(origin)
        bpy.context.scene.collection.objects.link(obj)
        if body is None:
            body = obj
        else:
            obj.parent = body
        objects.append(obj)
    return objects


def make_person(who, baked, mats):
    """The body as built, bound to a skeleton, with every movement as an action. Returns (skeleton, body)."""
    body = make_objects(who, baked, mats)[0]
    body.name = body.data.name = who.name + "_body"
    data = bpy.data.armatures.new(who.name)
    rig = bpy.data.objects.new(who.name, data)
    bpy.context.scene.collection.objects.link(rig)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode="EDIT")
    k = who.k
    for bone in motion.BONES:
        eb = data.edit_bones.new(bone)
        head = who.joints[bone]
        kids = [b for b in motion.BONES if motion.PARENT[b] == bone]
        if bone == "Head":
            tail = (head[0], who.height, head[2])
        elif bone == "Chest":
            tail = who.joints["Neck"]
        elif bone == "Hips":
            tail = who.joints["Spine"]
        elif bone.endswith("Toes"):
            tail = (head[0], head[1], head[2] + 0.07 * k)
        elif bone.endswith("Hand"):
            arm = who.joints[bone.replace("Hand", "LowerArm")]
            tail = tuple(h + (h - a) * 0.6 for h, a in zip(head, arm))
        else:
            tail = who.joints[kids[0]]
        eb.head, eb.tail = to_bl(head), to_bl(tail)
        if motion.PARENT[bone]:
            eb.parent = data.edit_bones[motion.PARENT[bone]]
    bpy.ops.object.mode_set(mode="OBJECT")

    groups = {bone: body.vertex_groups.new(name=bone) for bone in motion.BONES}
    for i, (part, p) in enumerate(_corner_order(baked)):
        for bone, weight in who.follows(part, p).items():
            groups[bone].add([i], weight, "REPLACE")
    body.parent = rig
    bend = body.modifiers.new("skeleton", "ARMATURE")
    bend.object = rig

    rest = {b: data.bones[b].matrix_local.to_3x3() for b in motion.BONES}
    turned = Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0)))            # our axes to Blender's
    for pb in rig.pose.bones:
        pb.rotation_mode = "QUATERNION"

    def take(pose, last):
        for bone in motion.BONES:
            r = turned @ Matrix(pose.get(bone, motion.ONE)) @ turned.inverted()
            q = (rest[bone].inverted() @ r @ rest[bone]).to_quaternion()
            if bone in last and last[bone].dot(q) < 0:
                q.negate()
            last[bone] = q
            rig.pose.bones[bone].rotation_quaternion = q
        rig.pose.bones["Hips"].location = rest["Hips"].inverted() @ Vector(to_bl(pose.get("at", (0, 0, 0))))

    rig.animation_data_create()
    for name, clip in who.clips.items():
        action = bpy.data.actions.new(name)
        action.use_fake_user = True
        rig.animation_data.action = action
        last = {}
        for i, pose in enumerate(clip["frames"]):
            take(pose, last)
            for bone in motion.BONES:
                rig.pose.bones[bone].keyframe_insert("rotation_quaternion", frame=i)
            rig.pose.bones["Hips"].keyframe_insert("location", frame=i)
        action.use_frame_range = True
        action.frame_start, action.frame_end = 0, len(clip["frames"]) - 1
        action.use_cyclic = bool(clip.get("loop"))
    scene = bpy.context.scene
    scene.render.fps = motion.FPS
    scene.frame_start, scene.frame_end = 0, max(len(c["frames"]) for c in who.clips.values()) - 1
    rig.animation_data.action = bpy.data.actions["idle"]
    scene.frame_set(0)
    return rig, body


def _corner_order(baked):
    """The corners in the order make_objects numbers them."""
    out = []
    for tris in baked.values():
        seen = set()
        for t in tris:
            for p in t["pts"]:
                key = (t["part"], round(p[0] * 20000), round(p[1] * 20000), round(p[2] * 20000))
                if key not in seen:
                    seen.add(key)
                    out.append((t["part"], p))
    return out


def _one_texture(path):
    """The exporter lists the one picture twice when glass is used; point every
    material at a single texture."""
    doc, blob = glbfile.read(path)
    textures = doc.get("textures", [])
    if len(textures) < 2 or len({t.get("source") for t in textures}) != 1:
        return
    for mat in doc["materials"]:
        slot = mat.get("pbrMetallicRoughness", {}).get("baseColorTexture")
        if slot:
            slot["index"] = 0
    keep = textures[0]
    if "sampler" in keep:
        doc["samplers"] = [doc["samplers"][keep["sampler"]]]
        keep["sampler"] = 0
    doc["textures"] = [keep]
    glbfile.write(path, doc, blob)


def _body_beside_skeleton(path):
    """A skinned mesh does not listen to its parent; the glTF rules want it at the top, not under the skeleton."""
    doc, blob = glbfile.read(path)
    for i, node in enumerate(doc["nodes"]):
        if "skin" in node:
            for other in doc["nodes"]:
                if i in other.get("children", []):
                    other["children"].remove(i)
            scene = doc["scenes"][doc.get("scene", 0)]
            if i not in scene["nodes"]:
                scene["nodes"].append(i)
    glbfile.write(path, doc, blob)


def _local_picture(mtl):
    """The OBJ material must name the picture lying beside it."""
    with open(mtl) as handle:
        lines = handle.read().splitlines()
    with open(mtl, "w", newline="\n") as handle:
        handle.write("# %s\n" % CREDIT)
        for line in lines:
            handle.write(("map_Kd colormap.png" if line.startswith("map_Kd ") else line) + "\n")


def _fbx_without_folders():
    """Blender writes the full folder of the picture into an FBX file. It lies next to the model: its name is enough."""
    from io_scene_fbx import export_fbx_bin
    export_fbx_bin._gen_vid_path = lambda image, scene_data: ("colormap.png", "colormap.png")


def _select(objects):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objects:
        o.select_set(True)


def _write_obj(obj):
    bpy.ops.wm.obj_export(
        filepath=obj, export_selected_objects=True, forward_axis="NEGATIVE_Z", up_axis="Y",
        export_uv=True, export_normals=True, export_materials=True, export_triangulated_mesh=True,
        path_mode="RELATIVE")
    _local_picture(os.path.splitext(obj)[0] + ".mtl")
    with open(obj) as handle:
        text = handle.read()
    with open(obj, "w", newline="\n") as handle:
        handle.write("# %s\n" % CREDIT + text)


def write_all(thing, baked, mats, out):
    glb = os.path.join(out, "models", "glb", thing.name + ".glb")
    fbx = os.path.join(out, "models", "fbx", thing.name + ".fbx")
    obj = os.path.join(out, "models", "obj", thing.name + ".obj")
    moves = hasattr(thing, "clips")
    objects = make_person(thing, baked, mats) if moves else make_objects(thing, baked, mats)
    _select(objects)
    more = dict(export_animations=False)
    if moves:            # the file stands in the relaxed pose; the skeleton remembers how the body was built
        more = dict(export_animations=True, export_animation_mode="ACTIONS", export_skins=True, export_influence_nb=4,
                    export_rest_position_armature=False, export_def_bones=False, export_force_sampling=True,
                    export_optimize_animation_size=False, export_anim_slide_to_zero=True, export_reset_pose_bones=True)
    bpy.ops.export_scene.gltf(
        filepath=glb, export_format="GLB", use_selection=True, export_yup=True, export_texcoords=True,
        export_normals=True, export_materials="EXPORT", export_apply=False,
        export_cameras=False, export_lights=False, export_copyright=CREDIT, **more)
    _one_texture(glb)
    if moves:
        _body_beside_skeleton(glb)
    _fbx_without_folders()
    for o in objects:
        o["copyright"] = CREDIT
    more = dict(object_types={"MESH"}, bake_anim=False, bake_space_transform=True)
    if moves:
        bpy.context.scene.frame_set(0)
        more = dict(object_types={"ARMATURE", "MESH"}, bake_anim=True, bake_anim_use_all_actions=True,
                    bake_anim_use_nla_strips=False, bake_anim_use_all_bones=True, bake_anim_force_startend_keying=True,
                    bake_anim_simplify_factor=0.0, bake_space_transform=False, primary_bone_axis="Y",
                    secondary_bone_axis="X", use_armature_deform_only=False)
    bpy.ops.export_scene.fbx(
        filepath=fbx, use_selection=True, apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS",
        axis_forward="-Z", axis_up="Y", mesh_smooth_type="FACE", path_mode="RELATIVE", add_leaf_bones=False, use_custom_props=True, **more)
    if moves:            # an OBJ file cannot move: it gets the relaxed pose
        for o in objects:
            bpy.data.objects.remove(o)
        objects = make_objects(thing, thing.posed(baked, thing.stand), mats)
        _select(objects)
    _write_obj(obj)
