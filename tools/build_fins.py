"""白いひれ(骨つきの ydr)と、その動き(ycd の XML)、顔の溝の光(骨なしの ydr)。blender -b -P tools/build_fins.py -- <出力フォルダ>"""
import importlib
import re
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bike_model  # noqa: E402
import fin_motion as motion  # noqa: E402
import fins  # noqa: E402
import shapes  # noqa: E402

OUT = Path(sys.argv[sys.argv.index("--") + 1]).resolve()
NAME, SLASH, DICT, UP = "ryukin_n56_fins", "ryukin_n56_slash", "ryukin_n56@fins4", -.400
SZ = next(k for k in bpy.context.preferences.addons.keys() if k.endswith("sollumz"))
mod = lambda p: importlib.import_module(SZ + "." + p)  # noqa: E731
SollumType, LODLevel = mod("sollumz_properties").SollumType, mod("lods").LODLevel
bh = mod("tools.blenderhelper")
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)

arm = bpy.data.armatures.new(f"{NAME}.skel")
draw = bh.create_blender_object(SollumType.DRAWABLE, NAME, arm)
bpy.context.view_layer.objects.active = draw
bpy.ops.object.mode_set(mode="EDIT")
# 部品の元の形は、たたんだ形にする(動きが始まる前の一瞬に、開いた形が見えないように)
FOLD = [(n, *(a + (b - a) * .02 for a, b in zip(motion.frames("open")[0][i], (x, y, z)))) for i, (n, x, y, z) in enumerate(motion.POINTS)]
for n, x, y, z in [("fin_root", 0, 0, -UP)] + FOLD:
    b = arm.edit_bones.new(n)
    b.head, b.tail, b.roll = (x, y, z + UP), (x, y + .05, z + UP), 0
    if n != "fin_root":
        b.parent = arm.edit_bones["fin_root"]
bpy.ops.object.mode_set(mode="OBJECT")
for b in arm.bones:
    have = {f.name for f in b.bone_properties.flags}
    for f in ("RotX", "RotY", "RotZ", "TransX", "TransY", "TransZ"):
        if f not in have:
            b.bone_properties.flags.add().name = f


def material(tex, shader, power):
    m = mod("ydr.shader_materials").create_shader(shader)
    m.name = f"{NAME}_{tex}"
    img = bpy.data.images.new(tex, 4, 4)
    img.filepath = f"ryukin_n56_{tex}.dds"
    m.node_tree.nodes["DiffuseSampler"].image = img
    for n in m.node_tree.nodes:
        if hasattr(n, "texture_properties"):
            n.texture_properties.embedded = False
    m.node_tree.nodes["emissiveMultiplier"].set("X", power)
    return m


SKIN = {"line": material("line", "emissivestrong.sps", 10), "glow": material("glow", "emissivestrong.sps", 2.2)}
P = {n: Vector((x, y, z + UP)) for n, x, y, z in motion.POINTS}
REST = {n: Vector((x, y, z + UP)) for n, x, y, z in FOLD}
GROUPS = [(f"tail_{s}_", fins.TAIL_F) for s in "rl"] + [(f"side_{s}_", fins.SIDE_F) for s in "rl"]


class Blank(dict):
    def __missing__(self, key):
        self[key] = bpy.data.materials.new("c_" + key)
        return self[key]


def slash():
    """顔の溝で光る筋。車体の筋より 1.5 mm 手前"""
    before = set(bpy.data.objects)
    shapes.DETAIL = .5
    bike_model.lamps(Blank())
    ob = bpy.data.objects["slash"]
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    n = sum((f.normal * f.area for f in me.polygons if f.normal.y > 0), Vector()).normalized()
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.translate(bm, verts=bm.verts[:], vec=n * .0015 + Vector((0, 0, UP)))
    for o in [o for o in bpy.data.objects if o not in before]:
        bpy.data.objects.remove(o)
    return bm


def shape(kind, sides):
    """(メッシュ, 頂点ごとの骨の名前)"""
    bm, who = slash() if kind == "glow" else bmesh.new(), []

    def vert(p, bone):
        who.append(bone)
        return bm.verts.new(p)
    for pre, faces in GROUPS if kind != "glow" else ():
        edges = {}
        for f in faces:
            keys = [pre + k for k in f.split()]
            for e in zip(keys, keys[1:] + keys[:1]):
                edges[frozenset(e)] = edges.get(frozenset(e), 0) + 1
        if kind == "line":
            for e, n in edges.items():
                a, b = sorted(e)
                r, turn = .0036 if n == 1 else .0020, (P[b] - P[a]).to_track_quat("Z", "Y")
                rows = [[vert(REST[k] + turn @ (Matrix.Rotation(6.28319 * i / sides, 3, "Z") @ Vector((r, 0, 0))), k) for i in range(sides)] for k in (a, b)]
                for i in range(sides):
                    j = (i + 1) % sides
                    bm.faces.new([rows[0][i], rows[0][j], rows[1][j], rows[1][i]])
    bm.verts.index_update()
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new(kind)
    bm.to_mesh(me)
    bm.free()
    me.materials.clear()
    me.materials.append(SKIN[kind])
    for d in me.uv_layers.new(name="UVMap 0").data:
        d.uv = (.5, .5)
    for d in me.color_attributes.new(name="Color 1", type="BYTE_COLOR", domain="CORNER").data:
        d.color = (1, 1, 1, 1)
    return me, who


light = bh.create_empty_object(SollumType.DRAWABLE, SLASH)
for kind, root in (("line", draw), ("glow", light)):
    table = {lv: shape(kind, n) for lv, n in ((LODLevel.HIGH, 5), (LODLevel.MEDIUM, 4), (LODLevel.LOW, 3), (LODLevel.VERYLOW, 3))}
    ob = bh.create_blender_object(SollumType.DRAWABLE_MODEL, f"fin_{kind}", table[LODLevel.HIGH][0])
    ob.parent = root
    for lv, (me, _) in table.items():
        ob.sz_lods.get_lod(lv).mesh = me
    mod("ydr.operators.materials").post_create_shader_update_object(ob, table[LODLevel.HIGH][0].materials[0])
    for lv, (me, who) in table.items() if root == draw else ():
        ob.sz_lods.active_lod_level = lv
        ob.vertex_groups.clear()
        for n in P:
            ob.vertex_groups.new(name=n)
        for i, n in enumerate(who):
            ob.vertex_groups[n].add([i], 1, "REPLACE")
    ob.sz_lods.active_lod_level = LODLevel.HIGH
    if root == draw:
        bh.add_armature_modifier(ob, draw)
bpy.ops.wm.save_as_mainfile(filepath=str(OUT / f"{NAME}.blend"))
es = bpy.context.preferences.addons[SZ].preferences.export_settings
es.target_versions, es.target_formats, es.limit_to_selected, es.exclude_skeleton = {"GEN8"}, {"CWXML"}, True, False
for root in (draw, light):
    bpy.ops.object.select_all(action="DESELECT")
    root.select_set(True)
    bpy.context.view_layer.objects.active = root
    print("EXPORT", bpy.ops.sollumz.export_assets(directory=str(OUT)))

xml = (OUT / f"{NAME}.ydr.xml").read_text(encoding="utf-8")
LOW, HIGH = Vector((-1.5, -3, -.6)), Vector((1.5, 1, 1.7))
for tag, v in (("BoundingSphereCenter", (LOW + HIGH) / 2), ("BoundingBoxMin", LOW), ("BoundingBoxMax", HIGH)):
    xml = re.sub(rf"<{tag} [^>]*/>", f'<{tag} x="{v.x:g}" y="{v.y:g}" z="{v.z:g}" />', xml)
xml = re.sub(r"<BoundingSphereRadius [^>]*/>", f'<BoundingSphereRadius value="{(HIGH - LOW).length / 2:.3f}" />', xml)
(OUT / f"{NAME}.ydr.xml").write_text(xml, encoding="utf-8")
TAGS = {m[1]: int(m[2]) for m in re.finditer(r'<Name>(\w+)</Name>\s*<Tag value="(\d+)" />', xml)}
assert len(set(TAGS.values())) == len(TAGS) == len(P) + 1
NAMES = [p[0] for p in motion.POINTS]
ORDER = sorted(range(len(NAMES)), key=lambda i: TAGS[NAMES[i]])
raw = lambda columns: "<Item><Channels>" + "".join(f'<Item><Type value="RawFloat" /><Values>{" ".join(f"{v:.5g}" for v in c)}</Values></Item>' for c in columns) + "</Channels></Item>"  # noqa: E731
clips = anims = ""
for number, name in enumerate(motion.CLIPS, 1):
    poses = motion.frames(name)
    n, length = len(poses), f"{(len(poses) - 1) / motion.FPS:.6g}"
    ids = "".join(f'<Item><BoneId value="{TAGS[NAMES[i]]}" /><Track value="{t}" /><Unk0 value="{t}" /></Item>' for t in (0, 1) for i in ORDER)
    data = "".join(raw([[f[i][0] for f in poses], [f[i][1] for f in poses], [f[i][2] + UP for f in poses]]) for i in ORDER)
    data += raw([[0] * n, [0] * n, [0] * n, [1] * n]) * len(ORDER)
    clips += (f'<Item><Hash>{name}</Hash><Name>pack:/{name}.clip</Name><Type value="Animation" /><Unknown30 value="0" /><Tags /><Properties />'
              f'<AnimationHash>{name}</AnimationHash><StartTime value="0" /><EndTime value="{length}" /><Rate value="1" /></Item>')
    anims += (f'<Item><Hash>{name}</Hash><Unknown10 value="1" /><FrameCount value="{n}" /><SequenceFrameLimit value="{n + 30}" /><Duration value="{length}" />'
              f'<Unknown1C>hash_{0x4E353900 + number:08X}</Unknown1C><BoneIds>{ids}</BoneIds><Sequences><Item><Hash>hash_00000000</Hash>'
              f'<FrameCount value="{n}" /><SequenceData>{data}</SequenceData></Item></Sequences></Item>')
(OUT / f"{DICT}.ycd.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<ClipDictionary><Clips>{clips}</Clips><Animations>{anims}</Animations></ClipDictionary>\n', encoding="utf-8")
print("BONES", len(TAGS))
