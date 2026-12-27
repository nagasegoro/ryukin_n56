"""車体の yft を作る。blender -b -P tools/build_bike.py -- <出力フォルダ>
形は bike_model.py(地面 = 0)。ゲーム用に、骨ごとに分けて、LOD・材質・当たり判定を付ける。"""
import importlib
import math
import sys
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bike_model  # noqa: E402
import shapes  # noqa: E402
from make_texture import cell  # noqa: E402

OUT = Path(sys.argv[sys.argv.index("--") + 1]).resolve()
OUT.mkdir(parents=True, exist_ok=True)
NAME, UP, R = "ryukin_n56", Vector((0, 0, -.400)), .302
SZ = next(k for k in bpy.context.preferences.addons.keys() if k.endswith("sollumz"))
mod = lambda p: importlib.import_module(SZ + "." + p)  # noqa: E731
SollumType, LODLevel = mod("sollumz_properties").SollumType, mod("lods").LODLevel
bh, dh, colmats = mod("tools.blenderhelper"), mod("tools.drawablehelper"), mod("ybn.collision_materials")
shader_mod, mat_mod = mod("ydr.shader_materials"), mod("ydr.operators.materials")
try:
    create_disc = mod("tools.boundhelper").create_disc
except (ImportError, AttributeError):
    create_disc = mod("tools.meshhelper").create_disc
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)


def material(key, shader, tex):
    m = shader_mod.create_shader(shader)
    m.name = f"{NAME}_{key}"
    for n in m.node_tree.nodes:
        if hasattr(n, "texture_properties"):
            n.texture_properties.embedded = False
    for sampler, t in tex.items():
        img = bpy.data.images.get(t) or bpy.data.images.new(t, 4, 4)
        img.filepath = f"{t}.dds"
        m.node_tree.nodes[sampler].image = img
    return m


MUD = {"DirtSampler": "vehicle_genericmud_car"}
GAME = {
    "paint": material("paint", "vehicle_paint1.sps", {"DiffuseSampler": "vehicle_generic_smallspecmap", "SpecSampler": "vehicle_generic_alloy_silver_spec", **MUD}),
    "parts": material("parts", "vehicle_interior2.sps", {"DiffuseSampler": f"{NAME}_parts", "SpecSampler": "vehicle_generic_smallspecmap"}),
    "metal": material("metal", "vehicle_mesh.sps", {"DiffuseSampler": f"{NAME}_metal", "BumpSampler": "blank_normal", "SpecSampler": f"{NAME}_metal", **MUD}),
    "glass": material("glass", "vehicle_vehglass.sps", {"DiffuseSampler": f"{NAME}_glass", "DirtSampler": "vehicle_generic_glassdirt", "SpecSampler": f"{NAME}_parts"}),
    "tire": material("tire", "vehicle_tire.sps", {"DiffuseSampler": f"{NAME}_parts", "BumpSampler": "blank_normal", "SpecSampler": f"{NAME}_parts", **MUD}),
    "lights": material("lights", "vehicle_lightsemissive.sps", {"DiffuseSampler": f"{NAME}_lights", "SpecSampler": "vehicle_generic_smallspecmap", **MUD}),
    "plate": material("plate", "vehicle_licenseplate.sps", {"PlateBgSampler": "plate01", "PlateBgBumpSampler": "plate01_n", "FontSampler": "vehicle_generic_plate_font", "FontNormalSampler": "vehicle_generic_plate_font_n", **MUD}),
}
SKIN = {"body": "paint", "glass": "glass", "plate": "plate"}


class Colors(dict):
    def __missing__(self, key):
        self[key] = bpy.data.materials.new("c_" + key)
        return self[key]


COLORS = Colors()

# ---- どの部品がどの骨に付くか
OWNER = {
    "wheel_lf.child": ("tire_f", "tread_f"), "wheel_lr.child": ("tire_r", "tread_r"),
    "bikedisc_f": ("rim_f", "spokes_f", "hub_f", "valve_f", "disc_f"), "bikedisc_r": ("rim_r", "spokes_r", "hub_r", "valve_r", "disc_r", "sprocket"),
    "forks_l": ("fork_low", "fork_chrome", "fork_foot", "axle_f", "foot_screws", "caliper_mount", "caliper_f"),
    "forks_u": ("fork_up", "fork_seal", "clamp_low", "stem", "brake_hose"),
    "handlebars": ("fork_caps", "clamp_top", "stem_nut", "clamp_screws", "bar_clamp", "bars", "grips", "bar_ends", "switch_body", "switches", "kill_switch", "lever_arm", "lever_pivot", "lever_ends", "levers", "reservoir", "cables"),
    "swingarm": ("arm_", "chain", "axle_block", "axle_nut", "axle_adjust", "hugger", "caliper_r"),
    "windscreen": ("screen",), "headlight_l": ("tick",), "taillight": ("tail_x_lens",),
}
EXACT = {"bar", "stem", "bars"}
SKIP = {"beam_cover"}
SMALL = ("screws", "bolts", "pins", "valve", "wires", "sensors", "clamps", "seam", "mark", "cross", "band", "switches", "kill", "feeler", "rod", "hanger", "pads", "stem_nut", "cooling", "radiator_tubes")
BIG = ("mask", "cheek", "shoulder", "side_blade", "chin", "wing", "fairing", "belly", "tank", "tail", "screen", "seat", "pad", "tire", "rim", "disc_f", "disc_r", "spokes", "silencer", "collector", "fork_", "arm_", "plate", "cockpit", "core", "infill", "under_tank", "case_low", "bar", "slash", "tick", "socket", "groove", "bars", "grips", "frame", "head", "cylinder", "cover_l", "cover_r", "hugger", "throat")


def owner(name):
    for bone, keys in OWNER.items():
        for k in keys:
            if name == k or (k not in EXACT and name.startswith(k)):
                return bone
    return "chassis"


def keep(name, level):
    if name in SKIP or (level and any(k in name for k in SMALL)):
        return False
    if level < 2:
        return True
    if any(k in name for k in ("bolts", "pins", "carrier")) or not any(name.startswith(k) for k in BIG):
        return False
    return level < 3 or not any(name.startswith(k) for k in ("spokes", "disc", "arm_l_rib", "arm_brace", "tick", "groove", "socket", "tail_x_base", "frame_", "cover"))


def build(level):
    """1 段ぶんの形 → {骨: [(点, 法線, 色の名前), ...]}(三角形の角ごと)"""
    for o in [o for o in bpy.data.objects if o.name in made]:
        bpy.data.objects.remove(o)
    made.clear()
    before = set(bpy.data.objects)
    shapes.DETAIL = (.5, .3, .18, .12)[level]
    bike_model.bike(COLORS)
    dg = bpy.context.evaluated_depsgraph_get()
    out = {}
    for o in [o for o in bpy.data.objects if o not in before]:
        made.add(o.name)
        if o.type != "MESH" or not keep(o.name, level):
            continue
        ev = o.evaluated_get(dg)
        me = ev.to_mesh()
        me.calc_loop_triangles()
        if not me.loop_triangles:
            continue
        co = np.array([v.co[:] for v in me.vertices])
        nor = np.array([n.vector[:] for n in me.corner_normals])
        loops = np.array([t.loops[:] for t in me.loop_triangles]).ravel()
        verts = np.array([t.vertices[:] for t in me.loop_triangles]).ravel()
        color = o.data.materials[0].name[2:]
        bone, p, n = owner(o.name), co[verts], nor[loops]
        ev.to_mesh_clear()
        a = p.reshape(-1, 3, 3)
        ok = np.linalg.norm(np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]), axis=1) > 1e-10
        p, n = a[ok], n.reshape(-1, 3, 3)[ok]
        if bone == "taillight":
            right = p[:, :, 0].mean(1) > 0
            out.setdefault("taillight_r", []).append((p[right], n[right], color))
            out.setdefault("taillight_l", []).append((p[~right], n[~right], color))
        else:
            out.setdefault(bone, []).append((p, n, color))
    return out


PLATE_O, PLATE_U = Vector((0, -.668, .703)), Vector((0, .30, .954)).normalized()
LIGHT = {"headlight_l": 1, "taillight_l": 3, "taillight_r": 4}


def mesh(name, parts, bone, offset):
    index, points, normals, uv0, uv1, slots, mats = LIGHT.get(bone, 0), [], [], [], [], [], []
    for p, n, color in parts:
        kind = "lights" if index else "tire" if bone.endswith(".child") else SKIN.get(color)
        if kind in ("paint", "glass"):
            u = np.stack([p[:, :, 1] * .5 + p[:, :, 0] * .5, p[:, :, 2] * .5], -1)
            w = u
        elif kind == "plate":
            s, t = p[:, :, 0] / .149 + .5, (p - np.array(PLATE_O)) @ np.array(PLATE_U) / .071 + .5
            s, t = np.clip(s, 0, 1), np.clip(t, 0, 1)
            u, w = np.stack([s, t], -1), np.stack([.283 + s * .1315, .4161 + t * .0771], -1)
        else:
            sheet, c = cell(color)
            kind = kind or sheet.rsplit("_", 1)[1]
            u = w = np.broadcast_to(np.array(c), (*p.shape[:2], 2))
        if kind not in mats:
            mats.append(kind)
        points.append(p.reshape(-1, 3))
        normals.append(n.reshape(-1, 3))
        uv0.append(u.reshape(-1, 2))
        uv1.append(w.reshape(-1, 2))
        slots.append(np.full(len(p), mats.index(kind)))
    P, slot = np.concatenate(points) + np.array(offset), np.concatenate(slots)
    grid, inverse = np.unique(np.round(P, 5), axis=0, return_inverse=True)
    tri = inverse.reshape(-1, 3)
    good = (tri[:, 0] != tri[:, 1]) & (tri[:, 1] != tri[:, 2]) & (tri[:, 0] != tri[:, 2])
    corner = np.repeat(good, 3)
    tri, slot, N, U, W = tri[good], slot[good], np.concatenate(normals)[corner], np.concatenate(uv0)[corner], np.concatenate(uv1)[corner]
    me = bpy.data.meshes.new(name)
    me.from_pydata(grid.tolist(), [], tri.tolist())
    for k in mats:
        me.materials.append(GAME[k])
    me.polygons.foreach_set("material_index", slot.astype(np.int32))
    me.polygons.foreach_set("use_smooth", np.ones(len(tri), bool))
    for k, uv in enumerate((U, W, U)):
        me.uv_layers.new(name=f"UVMap {k}").data.foreach_set("uv", uv.astype(np.float32).ravel())
    ca = me.color_attributes.new(name="Color 1", type="BYTE_COLOR", domain="CORNER")
    ca.data.foreach_set("color", np.tile(np.array([1, 1, 0 if index else 1, index / 255 if index else 1], np.float32), len(me.loops)))
    me.normals_split_custom_set(N.tolist())
    me.update()
    assert len(me.loops) == len(N)
    return me


# ---- 骨。前の軸は 26.6 度うしろへ傾く
RAKE = math.atan2(.323, .645)
AXIS = Vector((0, .575, .584))
W_F, W_R = Vector((0, .763, R)), Vector((0, -.760, R))
BONES = [(n, parent, Vector(p) + UP, physics, tilt) for n, parent, p, physics, tilt in (
    ("chassis", None, -UP, True, 0), ("bodyshell", "chassis", -UP, False, 0), ("seat_f", "chassis", (0, -.415, .925), False, 0),
    ("engine", "chassis", (0, .05, .42), False, 0), ("exhaust", "chassis", (.176, -.735, .460), False, 0), ("petroltank", "chassis", (0, .08, .92), False, 0),
    ("overheat", "chassis", (.15, .36, .50), False, 0), ("overheat_2", "chassis", (-.15, .36, .50), False, 0),
    ("handlebars", "chassis", AXIS, False, RAKE), ("hbgrip_l", "handlebars", (-.300, .351, .856), False, 0), ("hbgrip_r", "handlebars", (.300, .351, .856), False, 0),
    ("forks_u", "chassis", AXIS, False, RAKE), ("forks_l", "forks_u", AXIS, False, RAKE), ("wheel_lf", "forks_l", W_F, True, 0), ("bikedisc_f", "wheel_lf", W_F, False, 0),
    ("swingarm", "chassis", (0, -.190, .378), False, 0), ("wheel_lr", "swingarm", W_R, True, 0), ("bikedisc_r", "wheel_lr", W_R, False, 0),
    ("windscreen", "chassis", (0, .64, .98), True, 0), ("headlight_l", "chassis", (-.12, .80, .73), False, 0),
    ("taillight_l", "chassis", (-.04, -.76, .82), False, 0), ("taillight_r", "chassis", (.04, -.76, .82), False, 0), ("chassis_dummy", "chassis", -UP, True, 0))]
AT = {b[0]: b[2] for b in BONES}
arm = bpy.data.armatures.new(f"{NAME}.skel")
frag = bh.create_blender_object(SollumType.FRAGMENT, NAME, arm)
bpy.context.view_layer.objects.active = frag
bpy.ops.object.mode_set(mode="EDIT")
for n, parent, p, _, tilt in BONES:
    b = arm.edit_bones.new(n)
    b.head, b.tail, b.roll = p, p + Vector((0, math.cos(tilt), math.sin(tilt))) * .05, 0
    if parent:
        b.parent = arm.edit_bones[parent]
bpy.ops.object.mode_set(mode="OBJECT")
for n, _, _, physics, _ in BONES:
    arm.bones[n].sollumz_use_physics = physics
    dh.set_recommended_bone_properties(arm.bones[n])
for n in ("forks_u", "forks_l"):
    have = {f.name for f in arm.bones[n].bone_properties.flags}
    for f in ("TransX", "TransY", "TransZ", "ScaleX", "ScaleY", "ScaleZ"):
        if f not in have:
            arm.bones[n].bone_properties.flags.add().name = f
drawable = bh.create_empty_object(SollumType.DRAWABLE, f"{NAME}.mesh")
drawable.parent = frag
composite = bh.create_empty_object(SollumType.BOUND_COMPOSITE, f"{NAME}.col")
composite.parent = frag

# ---- 見た目
made = set()
LEVELS = (LODLevel.HIGH, LODLevel.MEDIUM, LODLevel.LOW, LODLevel.VERYLOW)
lods, count = {}, [0] * 4
for i, lv in enumerate(LEVELS):
    for bone, parts in build(i).items():
        wheel = bone.endswith(".child")
        me = mesh(f"{bone}_{lv.name.lower()}", parts, bone, UP - AT[bone[:-6]] if wheel else UP)
        lods.setdefault(bone, {})[lv] = me
        count[i] += len(me.polygons)
for o in [o for o in bpy.data.objects if o.name in made]:
    bpy.data.objects.remove(o)
for bone, table in lods.items():
    wheel = bone.endswith(".child")
    ob = bh.create_blender_object(SollumType.DRAWABLE_MODEL, bone if wheel else f"m_{bone}", table[LODLevel.HIGH])
    ob.parent = drawable
    for lv, me in table.items():
        ob.sz_lods.get_lod(lv).mesh = me
    for m in table[LODLevel.HIGH].materials:
        mat_mod.post_create_shader_update_object(ob, m)
    if wheel:
        ob.sollumz_is_physics_child_mesh = True
        bh.add_child_of_bone_constraint(ob, frag, bone[:-6])
    else:
        for lv in table:
            ob.sz_lods.active_lod_level = lv
            ob.vertex_groups.clear()
            ob.vertex_groups.new(name=bone).add(list(range(len(ob.data.vertices))), 1, "REPLACE")
        bh.add_armature_modifier(ob, frag)
    ob.sz_lods.active_lod_level = LODLevel.HIGH
    print("部品", bone, [len(table[lv].polygons) if lv in table else 0 for lv in LEVELS], [m.name[len(NAME) + 1:] for m in table[LODLevel.HIGH].materials])
print("三角形", count)

# ---- 当たり判定
index = {m.name: i for i, m in enumerate(colmats.collisionmats)}
CM = {n: colmats.create_collision_material_from_index(index[n]) for n in ("CAR_METAL", "CAR_GLASS_WEAK", "DEFAULT")}


def boxes(name, items, mat):
    bm = bmesh.new()
    for x, y0, y1, z0, z1 in items:
        bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Translation(Vector((0, (y0 + y1) / 2, (z0 + z1) / 2)) + UP) @ Matrix.Diagonal((x * 2, y1 - y0, z1 - z0, 1)))
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(CM[mat])
    return me


def bound(kind, me, bone, mass):
    me.transform(Matrix.Translation(-AT[bone]))
    ob = bh.create_blender_object(kind, me.name, me)
    ob.parent = composite
    bh.add_child_of_bone_constraint(ob, frag, bone)
    ob.child_properties.mass = mass
    return ob


bound(SollumType.BOUND_GEOMETRY, boxes("chassis.col", [(.19, -.16, .44, .20, .74), (.19, .42, .72, .62, .94), (.15, -.20, .36, .72, .94), (.13, -.80, -.24, .70, .92)], "CAR_METAL"), "chassis", 170)
bound(SollumType.BOUND_GEOMETRY, boxes("windscreen.col", [(.09, .54, .70, .95, 1.06)], "CAR_GLASS_WEAK"), "windscreen", 1)
for w, width, mass in (("wheel_lf", .122, 22), ("wheel_lr", .190, 30)):
    me = bpy.data.meshes.new(w + ".col")
    me.materials.append(CM["DEFAULT"])
    ob = bh.create_blender_object(SollumType.BOUND_DISC, me.name, me)
    ob.parent = composite
    bh.add_child_of_bone_constraint(ob, frag, w)
    ob.child_properties.mass = mass
    create_disc(ob.data, radius=R, length=width)
bound(SollumType.BOUND_BOX, boxes("chassis_dummy.col", [(.32, -.86, .86, .22, 1.05)], "CAR_METAL"), "chassis_dummy", 380)

bpy.ops.wm.save_as_mainfile(filepath=str(OUT / f"{NAME}.blend"))
es = bpy.context.preferences.addons[SZ].preferences.export_settings
es.target_versions, es.target_formats, es.limit_to_selected, es.exclude_skeleton = {"GEN8"}, {"CWXML"}, True, False
bpy.ops.object.select_all(action="DESELECT")
frag.select_set(True)
bpy.context.view_layer.objects.active = frag
print("EXPORT", bpy.ops.sollumz.export_assets(directory=str(OUT)))
