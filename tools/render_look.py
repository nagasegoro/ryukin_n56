"""確認の絵。blender -b -P tools/render_look.py -- <出力フォルダ> [絵の番号 ...]"""
import sys
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bike_model  # noqa: E402
import fins as fin_model  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:]
OUT = Path(ARGS[0]).resolve()
OUT.mkdir(parents=True, exist_ok=True)
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)


def mat(name, color, rough, metal=0.0, glow=0.0, alpha=1.0, coat=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    for k, v in (("Base Color", (*color, 1)), ("Roughness", rough), ("Metallic", metal), ("Alpha", alpha), ("Coat Weight", coat), ("Coat Roughness", .08)):
        b.inputs[k].default_value = v
    if glow:
        b.inputs["Emission Color"].default_value, b.inputs["Emission Strength"].default_value = (*color, 1), glow
    return m




def carbon(m):
    """外装の、うっすら見える多角形のまだら"""
    t = m.node_tree
    v, r, g, b = t.nodes.new("ShaderNodeTexVoronoi"), t.nodes.new("ShaderNodeMapRange"), t.nodes.new("ShaderNodeTexCoord"), next(n for n in t.nodes if n.type == "BSDF_PRINCIPLED")
    v.inputs["Scale"].default_value = 42
    r.inputs["To Min"].default_value, r.inputs["To Max"].default_value = .36, .43
    t.links.new(g.outputs["Object"], v.inputs["Vector"])
    t.links.new(v.outputs["Color"], r.inputs["Value"])
    t.links.new(r.outputs["Result"], b.inputs["Roughness"])
    return m


ON = "on" in ARGS
if ON:
    ARGS.remove("on")
M = dict(body=carbon(mat("body", (.026, .027, .030), .36, .60, coat=.08)), satin=mat("satin", (.016, .017, .019), .50, .40), black=mat("black", (.012, .012, .013), .42, .5), void=mat("void", (.003, .003, .004), .8), gloss=mat("gloss", (.005, .005, .006), .12, 0, coat=1),
         frame=mat("frame", (.055, .057, .062), .40, .85), arm=mat("arm", (.036, .038, .042), .42, .8), wheel=mat("wheel", (.022, .023, .025), .34, .8), forkup=mat("forkup", (.020, .020, .022), .24, .8), gold=mat("gold", (.30, .20, .07), .30, 1),
         rubber=mat("rubber", (.012, .012, .012), .72), hose=mat("hose", (.010, .010, .010), .55), seat=mat("seat", (.015, .015, .016), .78), seam=mat("seam", (.045, .046, .050), .7), engine=mat("engine", (.075, .077, .083), .42, .85), steel=mat("steel", (.42, .43, .45), .26, 1), caliper=mat("caliper", (.16, .165, .175), .36, .9),
         exhaust=mat("exhaust", (.34, .31, .27), .27, 1), redmetal=mat("redmetal", (.34, .035, .025), .36, .6), glass=mat("glass", (.05, .06, .07), .04, alpha=.38, coat=1), smoke=mat("smoke", (.10, .09, .07), .15, alpha=.75, coat=1), screen=mat("screen", (.004, .006, .008), .08, coat=1),
         lens=mat("lens", (.42, .46, .50), .10, alpha=.75, coat=1), lamp=mat("lamp", (1, .95, .85), .2, glow=7) if ON else mat("lamp", (.42, .46, .50), .10, alpha=.75, coat=1), plate=mat("plate", (.045, .046, .050), .35), cover=mat("cover", (.6, .65, .7), .05, alpha=.05), red=mat("red", (1, .002, .003), .2, glow=2.2) if ON else mat("red", (.35, .01, .012), .15, coat=1), line=mat("line", (1, 1, 1), .3, glow=3))
bike_model.bike(M)
fins = fin_model.fins(M)
bpy.ops.mesh.primitive_uv_sphere_add(segments=96, ring_count=48, radius=14, location=(0, 0, 13.4))
room = bpy.context.object
for v in room.data.vertices:
    v.co.z = max(v.co.z, -13.4)
for p in room.data.polygons:
    p.use_smooth = True
room.data.materials.append(mat("floor", (.050, .054, .060), .55))
s = bpy.context.scene
dg = bpy.context.evaluated_depsgraph_get()
tri = lambda obs: sum(len(p.vertices) - 2 for o in obs if o.type == "MESH" for p in o.evaluated_get(dg).data.polygons)  # noqa: E731
big = sorted(((tri([o]), o.name) for o in bpy.data.objects if o.type == "MESH" and o.name != "Sphere"), reverse=True)[:22]
print("重い部品", big)
print("三角形 本体", tri([o for o in bpy.data.objects if o not in fins and o.name != "Sphere"]), "ひれ", tri(fins))
s.render.engine, s.cycles.device, s.cycles.samples, s.cycles.use_denoising = "CYCLES", "CPU", 20, True
s.render.threads_mode, s.render.threads = "FIXED", 5
s.render.resolution_x, s.render.resolution_y, s.view_settings.view_transform = 1080, 720, "AgX"
s.view_settings.look, s.view_settings.exposure = "AgX - Medium High Contrast", .7
s.world = bpy.data.worlds.new("w")
s.world.use_nodes = True
bg = next(n for n in s.world.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs[0].default_value, bg.inputs[1].default_value = (.020, .025, .030, 1), 1


def area(at, to, size, power, color=(1, 1, 1)):
    d = bpy.data.lights.new("a", "AREA")
    d.shape, d.size, d.size_y, d.energy, d.color = "RECTANGLE", *size, power, color
    o = bpy.data.objects.new("a", d)
    s.collection.objects.link(o)
    o.location, o.rotation_euler = at, (Vector(to) - Vector(at)).to_track_quat("-Z", "Y").to_euler()


area((0, .2, 3.6), (0, 0, .5), (2.2, 4.2), 150)
area((-3.8, 2.4, 1.7), (0, .2, .6), (1.6, 2.6), 170, (.92, .96, 1))
area((-3.4, -2.6, 1.5), (0, -.3, .6), (1.4, 2.4), 120, (.90, .95, 1))
area((3.8, 2.0, 1.7), (0, 0, .6), (1.6, 2.8), 170, (.95, .97, 1))
area((2.6, -3.2, 1.6), (0, -.2, .6), (1.2, 2.2), 110)
area((0, 5.4, 2.2), (0, .4, .7), (2.4, 1.6), 90)
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
s.collection.objects.link(cam)
s.camera = cam
VIEWS = {"1": ("1_ななめ前", (-3.3, 3.0, 1.35), (0, .0, .55), 62, False), "2": ("2_ひれ展開", (-4.1, 2.2, 1.45), (0, -.45, .70), 54, True), "3": ("3_正面", (-.9, 5.2, 1.0), (0, 0, .56), 88, False),
         "4": ("4_後ろ", (-2.6, -3.6, 1.3), (0, -.2, .55), 62, False), "5": ("5_横", (-5.2, 0, .75), (0, 0, .58), 76, False), "6": ("6_右ななめ前", (3.3, 3.0, 1.35), (0, .0, .55), 62, False), "7": ("7_右後ろ", (3.0, -3.6, 1.3), (0, -.2, .55), 60, False),
         "a": ("a_前輪", (-1.7, 1.75, .62), (-.05, .60, .42), 70, False), "b": ("b_エンジン", (-2.0, .15, .62), (0, -.02, .46), 72, False), "c": ("c_後輪", (-1.75, -1.7, .62), (-.05, -.55, .42), 66, False), "d": ("d_運転席", (-.75, -.85, 1.65), (0, .32, .86), 50, False),
         "e": ("e_顔", (-1.05, 2.25, 1.02), (-.02, .60, .80), 78, False), "f": ("f_右後ろ寄り", (1.8, -1.35, .75), (.05, -.42, .45), 62, False), "g": ("g_正面", (0, 3.9, .80), (0, 0, .80), 120, False), "h": ("h_後ろ正面", (0, -3.9, .84), (0, 0, .80), 120, False), "k": ("k_テール", (-.75, -2.3, 1.12), (0, -.70, .84), 90, False), "m": ("m_N56", (-1.5, .25, .55), (-.2, .24, .42), 110, False), "n": ("n_N56右", (1.5, .25, .55), (.2, .24, .42), 110, False), "l": ("l_後ろ上から", (.5, -3.6, 1.95), (0, -.55, .78), 100, False), "j": ("j_顔の右", (1.05, 2.25, 1.02), (.02, .60, .80), 78, False), "i": ("i_フェンダー", (-1.1, 2.0, 1.0), (0, .72, .50), 72, False), "8": ("8_上", (-.8, .3, 4.6), (0, -.05, .5), 66, False)}
for k in ARGS[1:] or VIEWS:
    name, eye, to, lens, show = VIEWS[k]
    for o in fins:
        o.hide_render = not show
    cam.location, cam.data.lens = eye, lens
    cam.rotation_euler = (Vector(to) - Vector(eye)).to_track_quat("-Z", "Y").to_euler()
    s.render.filepath = str(OUT / f"{name}.png")
    bpy.ops.render.render(write_still=True)
