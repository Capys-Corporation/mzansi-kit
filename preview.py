"""Preview pictures of the finished GLB files: one per thing plus two small
scenes with all of them together. Cycles on the processor, no graphics card.

    blender -b --factory-startup -P preview.py -- [--out out] [--only eye,above,name]

Add --only name,name to redo a few, and --quick while a model is still being
worked on (half size, few samples).
"""
import math
import os
import sys

import bpy
from mathutils import Vector

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)

from facts import FACTS  # noqa: E402
from kit import palette, share  # noqa: E402

SAMPLES = 40
GLASS_SAMPLES = 384


def bl(p):
    return Vector((p[0], -p[2], p[1]))


def linear(name, t=0.62):
    out = []
    for c in palette.colour(name, t):
        c /= 255.0
        out.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
    return out + [1.0]


def stage(width, height):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = SAMPLES
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 6
    scene.cycles.transparent_max_bounces = 16
    scene.cycles.seed = 7
    scene.render.resolution_x, scene.render.resolution_y = width, height
    if "--quick" in sys.argv:               # half size and grainy: enough to judge a shape
        scene.render.resolution_percentage, scene.cycles.samples = 50, 12
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.look = "None"

    world = bpy.data.worlds.new("sky")
    scene.world = world
    world.use_nodes = True
    back = world.node_tree.nodes["Background"]
    back.inputs["Color"].default_value = (0.66, 0.74, 0.90, 1.0)
    back.inputs["Strength"].default_value = 0.62

    sun = bpy.data.lights.new("sun", "SUN")
    sun.energy = 2.7
    sun.color = (1.0, 0.91, 0.78)
    sun.angle = math.radians(3.0)
    lamp = bpy.data.objects.new("sun", sun)
    scene.collection.objects.link(lamp)
    towards = bl((-0.42, 0.66, 0.62)).normalized()   # warm, from the front left, long shadow
    lamp.rotation_euler = towards.to_track_quat("Z", "Y").to_euler()
    return scene


def material(name, rgba, rough=0.95):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = rgba
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Specular IOR Level"].default_value = 0.15
    return mat


def slab(scene, x0, x1, z0, z1, y, mat=None, catcher=False):
    mesh = bpy.data.meshes.new("slab")
    mesh.from_pydata([bl((x0, y, z1)), bl((x1, y, z1)), bl((x1, y, z0)), bl((x0, y, z0))], [], [(0, 1, 2, 3)])
    if mat:
        mesh.materials.append(mat)
    obj = bpy.data.objects.new("slab", mesh)
    scene.collection.objects.link(obj)
    obj.is_shadow_catcher = catcher
    return obj


def bring(out, name, x=0.0, z=0.0, turn=0.0):
    """Import one finished GLB and place it. turn is about the up axis."""
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(out, "models", "glb", name + ".glb"), disable_bone_shape=True)
    new = [o for o in bpy.data.objects if o not in before]
    holder = bpy.data.objects.new(name + "_at", None)
    bpy.context.scene.collection.objects.link(holder)
    holder.location = bl((x, 0, z))
    holder.rotation_euler = (0, 0, math.radians(turn))
    for o in new:
        if o.parent is None:
            o.parent = holder
    return new


def camera(scene, position, target, lens):
    cam = bpy.data.cameras.new("cam")
    cam.lens = lens
    cam.sensor_width = 36
    obj = bpy.data.objects.new("cam", cam)
    scene.collection.objects.link(obj)
    obj.location = position
    obj.rotation_euler = (target - position).to_track_quat("-Z", "Y").to_euler()
    scene.camera = obj
    return obj


def fitted_camera(scene, points, azimuth, elevation, lens=75, margin=0.88):
    a, e = math.radians(azimuth), math.radians(elevation)
    out = bl((math.sin(a) * math.cos(e), math.sin(e), math.cos(a) * math.cos(e))).normalized()
    forward = -out
    right = forward.cross(Vector((0, 0, 1))).normalized()
    up = right.cross(forward)
    aspect = scene.render.resolution_x / scene.render.resolution_y
    tan_h = 18.0 / lens if aspect >= 1 else 18.0 / lens * aspect
    tan_v = tan_h / aspect
    centre = sum(points, Vector()) / len(points)
    for _ in range(4):
        dist = max(max(abs((p - centre).dot(right)) / (tan_h * margin),
                       abs((p - centre).dot(up)) / (tan_v * margin)) - (p - centre).dot(forward) for p in points)
        xs = [(p - centre).dot(right) / (dist + (p - centre).dot(forward)) for p in points]
        ys = [(p - centre).dot(up) / (dist + (p - centre).dot(forward)) for p in points]
        centre = centre + right * (max(xs) + min(xs)) / 2 * dist + up * (max(ys) + min(ys)) / 2 * dist
    return camera(scene, centre + out * dist, centre, lens)


def behind_glass(scene):
    """Looking through two windows at once is grainy: many more samples (seen to clear at 512)."""
    if "--quick" not in sys.argv:
        scene.cycles.samples = max(scene.cycles.samples, GLASS_SAMPLES)


def one_thing(out, name, raw):
    scene = stage(900, 750)
    if name.startswith("veh_"):
        behind_glass(scene)
    objects = bring(out, name)
    bpy.context.view_layer.update()
    points = [o.matrix_world @ v.co for o in objects if o.type == "MESH" for v in o.data.vertices]
    azimuth, elevation = FACTS[name].get("look", (32, 16))
    if elevation > 0:                      # seen from below (a ceiling) the ground would hide it
        slab(scene, -60, 60, -60, 60, -0.002, material("ground", linear("sand")), catcher=True)
    fitted_camera(scene, points, azimuth, elevation)
    scene.render.film_transparent = True
    scene.render.filepath = os.path.join(raw, name + ".png")
    bpy.ops.render.render(write_still=True)


# the little street: name, x, z, turn. Traffic keeps left: the taxi heads to the
# viewer's left, so it drives in the near lane (z 7.0 to 10.1), along the road.
STREET = [
    ("home_facebrick_a", -13.6, -5.8, 8),
    ("nature_jacaranda_a", -4.3, -6.2, 0),
    ("shop_spaza_house_a", 2.0, -3.6, -4),
    ("home_state_small_a", 9.7, -4.6, -15),
    ("yard_tank_green_a", 14.0, -1.6, -22),
    ("yard_braai_halfdrum_a", 5.3, 1.0, 16),
    ("yard_chair_white_a", 4.1, 1.45, 58),
    ("yard_chair_white_a", 6.45, 1.25, -46),
    ("street_robot_a", 10.6, 2.7, -10),
    ("street_sign_stop_a", -11.2, 2.7, 14),
    ("veh_taxi_minibus_a", -3.3, 8.6, -90),
]
EYE = (0.6, 1.65, 34.0)          # a grown person across the street


def eye_camera(scene, points, position):
    """Level camera at head height. Lens, lift and the picture's height are all
    taken from the things themselves, so there is little sky or road to spare."""
    lens_holder = camera(scene, position, position + Vector((0, 1, 0)), 35)
    flat = [((p.x - position.x) / (p.y - position.y), (p.z - position.z) / (p.y - position.y))
            for p in points if p.y - position.y > 1.0]
    left, right = min(x for x, _ in flat), max(x for x, _ in flat)
    top, bottom = max(y for _, y in flat), min(y for _, y in flat)
    width = scene.render.resolution_x
    focal = 0.97 * width / (right - left)          # in pixels
    pad = 0.035 * (top - bottom)
    scene.render.resolution_y = int((top - bottom + 2 * pad) * focal)
    lens_holder.data.lens = focal * 36.0 / width
    lens_holder.data.shift_x = (left + right) / 2 * focal / width
    lens_holder.data.shift_y = (top + bottom) / 2 * focal / width
    return lens_holder


def ground(scene):
    soil, paving = material("soil", linear("sand", 0.55)), material("paving", linear("concrete", 0.66))
    road, kerb = material("road", linear("charcoal", 0.5)), material("kerb", linear("concrete", 0.86))
    paint, yellow = material("paint", linear("sign_white")), material("yellow", linear("yellow"))
    grass = material("grass", linear("leaf", 0.66))
    slab(scene, -90, 90, -90, 90, -0.03, soil)
    slab(scene, -90, 90, 1.5, 3.4, -0.012, paving)
    slab(scene, -90, 90, 3.4, 3.62, -0.008, kerb)
    slab(scene, -90, 90, 3.62, 10.4, -0.02, road)
    slab(scene, -90, 90, 10.4, 10.62, -0.008, kerb)
    slab(scene, -90, 90, 10.62, 90, -0.012, paving)
    slab(scene, -90, 90, 3.90, 4.02, -0.014, yellow)           # left edge line
    slab(scene, -90, 90, 10.0, 10.12, -0.014, yellow)
    for i in range(-30, 30):
        slab(scene, i * 3.0, i * 3.0 + 1.6, 6.95, 7.07, -0.014, paint)
    slab(scene, -17.6, -8.9, -2.4, 1.2, -0.022, grass)         # the face-brick lawn
    for i in range(7):
        slab(scene, -16.0 + i * 0.01, -14.0, -2.4 + i * 0.52, -1.95 + i * 0.52, -0.018, paving)


def street(out, raw, which):
    scene = stage(*((1800, 600) if which == "eye" else (1600, 900)))
    behind_glass(scene)          # the taxi is in the street
    ground(scene)
    objects = []
    for name, x, z, turn in STREET:
        objects += bring(out, name, x, z, turn)
    bpy.context.view_layer.update()
    points = [o.matrix_world @ v.co for o in objects if o.type == "MESH" for v in o.data.vertices]
    if which == "eye":
        eye_camera(scene, points, bl(EYE))
    else:
        fitted_camera(scene, points, 16, 44, lens=60, margin=0.95)
    scene.world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.66
    scene.render.film_transparent = which == "eye"
    scene.render.filepath = os.path.join(raw, "scene_%s.png" % which)
    bpy.ops.render.render(write_still=True)


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    out = os.path.join(ROOT, "out")
    if "--out" in argv:
        i = argv.index("--out")
        out = os.path.abspath(argv[i + 1])
        del argv[i:i + 2]
    names = sorted(f[:-4] for f in os.listdir(os.path.join(out, "models", "glb")) if f.endswith(".glb"))
    only = argv[argv.index("--only") + 1].split(",") if "--only" in argv else names + ["eye", "above"]
    only = share.take(argv, only)
    raw = os.path.join(out, "previews", "raw")
    if "--samples" in argv:                 # many samples: tells grain (goes away) from a surface fault (stays)
        globals()["SAMPLES"] = int(argv[argv.index("--samples") + 1])
        raw = os.path.join(out, "previews", "samples")
    os.makedirs(raw, exist_ok=True)
    for item in only:
        if item in ("eye", "above"):
            street(out, raw, item)
        else:
            one_thing(out, item, raw)
        print("PICTURED", item, flush=True)


if __name__ == "__main__":      # crossing.py borrows the stage from here
    main()
