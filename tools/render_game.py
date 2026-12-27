"""ゲーム用に書き出した形の確認。面の裏は描かない。blender -b work/build/ryukin_n56.blend -P tools/render_game.py -- <出力> <視点> <動き 時間 または -> [LOD]"""
import sys
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fin_motion as motion  # noqa: E402
import fins  # noqa: E402

out, view, clip, at = sys.argv[sys.argv.index("--") + 1:][:4]
NIGHT = "night" in sys.argv
lod = (sys.argv[sys.argv.index("--") + 1:] + ["HIGH"])[4]
W = Path(bpy.data.filepath).parent
base = {"paint": (.030, .031, .035, 1), "plate": (.02, .02, .02, 1)}


def look(m, key):
    m.use_nodes = True
    t = m.node_tree
    t.nodes.clear()
    o, b, g, x, mix = (t.nodes.new(k) for k in ("ShaderNodeOutputMaterial", "ShaderNodeBsdfPrincipled", "ShaderNodeNewGeometry", "ShaderNodeBsdfTransparent", "ShaderNodeMixShader"))
    b.inputs["Roughness"].default_value, b.inputs["Metallic"].default_value = {"paint": (.35, .6), "metal": (.35, .8)}.get(key, (.5, 0))
    if key in base:
        b.inputs["Base Color"].default_value = base[key]
    else:
        n = t.nodes.new("ShaderNodeTexImage")
        n.image = bpy.data.images.load(str(W / f"ryukin_n56_{key if key != 'tire' else 'parts'}.png"))
        t.links.new(n.outputs[0], b.inputs["Base Color"])
        if key in ("glass",):
            b.inputs["Alpha"].default_value = .4
        if key in ("lights", "line", "glow"):
            t.links.new(n.outputs[0], b.inputs["Emission Color"])
            b.inputs["Emission Strength"].default_value = {"line": 6}.get(key, 2)
    for a, c in ((g.outputs["Backfacing"], mix.inputs[0]), (b.outputs[0], mix.inputs[1]), (x.outputs[0], mix.inputs[2]), (mix.outputs[0], o.inputs[0])):
        t.links.new(a, c)
    return m


for m in list(bpy.data.materials):
    if m.name.startswith("ryukin_n56_"):
        look(m, m.name.rsplit("_", 1)[1])
for o in list(bpy.data.objects):
    if o.name.endswith(".col") or o.type == "MESH" and ".col" in o.name:
        o.hide_render = True
    elif o.type == "MESH" and hasattr(o, "sz_lods"):
        o.sz_lods.active_lod_level = type(o.sz_lods.active_lod_level)(getattr(sys.modules[type(o.sz_lods.active_lod_level).__module__], "LODLevel")[lod]) if not isinstance(o.sz_lods.active_lod_level, str) else {"HIGH": "sollumz_high", "MEDIUM": "sollumz_medium", "LOW": "sollumz_low", "VERYLOW": "sollumz_verylow"}[lod]
if clip != "-":
    poses = motion.frames(clip)
    P = {n[0]: Vector(q) + Vector((0, 0, -.4)) for n, q in zip(motion.POINTS, poses[round(float(at) * (len(poses) - 1))])}
    from build_shape import fin_mesh
    for kind in ("line",):
        me = fin_mesh(kind, P)
        me.materials.append(look(bpy.data.materials.new(kind), kind))
        bpy.context.scene.collection.objects.link(bpy.data.objects.new(kind, me))
    with bpy.data.libraries.load(str(W / "ryukin_n56_fins.blend")) as (src, dst):
        dst.meshes = [n for n in src.meshes if n == "glow"]
    me = dst.meshes[0]
    me.materials.clear()
    me.materials.append(look(bpy.data.materials.new("glow"), "glow"))
    bpy.context.scene.collection.objects.link(bpy.data.objects.new("glow", me))
s = bpy.context.scene
s.render.engine, s.cycles.device, s.cycles.samples, s.cycles.use_denoising = "CYCLES", "CPU", 10, True
s.render.threads_mode, s.render.threads = "FIXED", 4
s.render.resolution_x, s.render.resolution_y, s.view_settings.view_transform, s.view_settings.exposure = 840, 560, "AgX", .6
s.world = bpy.data.worlds.new("w")
s.world.use_nodes = True
next(n for n in s.world.node_tree.nodes if n.type == "BACKGROUND").inputs[0].default_value = ((.35, .42, .50, 1) if not NIGHT else (.012, .015, .022, 1))
sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
sun.data.energy, sun.rotation_euler = .15 if NIGHT else 3.5, (.7, .3, -.6)
s.collection.objects.link(sun)
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
s.collection.objects.link(cam)
s.camera = cam
eye, to, cam.data.lens = {"wide": ((-3.6, 3.4, 1.3), (0, -.35, .35), 45), "wideside": ((-6.5, -.6, .7), (0, -.6, .4), 55), "tail": ((-1.7, -2.3, .95), (0, -.55, .42), 95), "tailside": ((-3.2, -.55, .5), (0, -.50, .42), 100), "eye": ((-.55, 2.6, .5), (-.12, .78, .325), 330), "face": ((-.75, 2.9, .55), (0, .55, .28), 120), "face2": ((.75, 2.9, .55), (0, .55, .28), 120), "front": ((-2.9, 3.2, .9), (0, .1, .12), 60), "rear": ((-2.6, -4.2, 1.3), (0, -.45, .2), 52), "side": ((-5.5, -.3, .4), (0, -.35, .2), 62), "chase": ((.3, -5.0, 1.5), (0, 0, .2), 60), "right": ((3.0, 2.6, .8), (0, 0, .1), 60), "under": ((-2.0, 1.8, -.25), (0, 0, .05), 55), "top": ((-.5, -.8, 4.8), (0, -.3, 0), 60)}[view]
cam.location, cam.rotation_euler = eye, (Vector(to) - Vector(eye)).to_track_quat("-Z", "Y").to_euler()
s.render.filepath = str(Path(out).resolve())
bpy.ops.render.render(write_still=True)
