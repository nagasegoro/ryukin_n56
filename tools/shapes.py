"""形を作る道具。多角形のパネル(角だけ丸める)と、丸い機械部品。"""
import math

import bmesh
import bpy
from mathutils import Matrix, Vector


DETAIL = 1.0                       # 1 = 絵を描く細かさ。ゲーム用は build_bike.py が下げる


def _n(n, least=6):
    """丸みの分割数"""
    return n if DETAIL >= 1 or n <= least else max(least, round(n * DETAIL / 2) * 2)


def _object(name, bm, mat):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    me.materials.append(mat)
    return ob


def _round(ob, width, segments, angle):
    m = ob.modifiers.new("b", "BEVEL")
    m.width, m.segments, m.limit_method, m.angle_limit, m.harden_normals = width, segments, "ANGLE", math.radians(angle), True


def finish(name, bm, mat, bevel=0.0, smooth=True, segments=2, weld=True, angle=32):
    if weld:
        bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    for f in bm.faces:
        f.smooth = smooth
    ob = _object(name, bm, mat)
    if bevel and DETAIL >= .4:
        _round(ob, bevel, segments if DETAIL >= 1 else 1, angle)
    elif smooth:
        ob.modifiers.new("e", "EDGE_SPLIT").split_angle = math.radians(angle)
    return ob


def _ease(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def beak(p):
    """顔の下半分を、鼻先へ向かって V 字にとがらせる(正面から見て下向きの二等辺三角形)"""
    x, y, z = p
    a = abs(x)
    low = 1 - _ease((z - .72) / .148)
    w = low * _ease((y - .58) / .20)
    if w <= 0 or z < .60:
        return p
    c = max(0.0, 1 - a / .20)
    return (x * (1 - .10 * w), y + .085 * c * low * _ease((y - .66) / .17), z + w * (.062 * min(a / .17, 1.1) - .050 * c * _ease((y - .79) / .05)))


def panel(name, pts, faces, mat, thick=.005, bevel=.0016, sides=(1, -1), segments=2, only=None):
    """平らな面のパネル。pts = {名前: (x, y, z)}(右がわ)。faces = 点の名前の列。only = {1: 右だけの面, -1: 左だけの面}"""
    pts = {k: beak(q) for k, q in pts.items()}
    bm = bmesh.new()
    for s in sides:
        v = {}
        for f in faces + (only or {}).get(s, []):
            f = f.split() if isinstance(f, str) else f
            for k in f:
                if k not in v:
                    v[k] = bm.verts.new((s * pts[k][0], pts[k][1], pts[k][2]))
            loop = [v[k] for k in f]
            for i in range(1, len(loop) - 1):
                bm.faces.new((loop[0], loop[i], loop[i + 1]))
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    seen = set()
    for start in bm.faces:
        if start in seen:
            continue
        group, todo = [], [start]
        seen.add(start)
        while todo:
            f = todo.pop()
            group.append(f)
            for e in f.edges:
                for g in e.link_faces:
                    if g not in seen:
                        seen.add(g)
                        todo.append(g)
        out = sum(f.normal.dot(Vector((f.calc_center_median().x, 0, (f.calc_center_median().z - .55) * .6))) * f.calc_area() for f in group)
        if out < 0:
            for f in group:
                f.normal_flip()
    bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(1.5), verts=bm.verts[:], edges=bm.edges[:])
    for f in bm.faces:
        f.smooth = bool(bevel)
    ob = _object(name, bm, mat)
    m = ob.modifiers.new("t", "SOLIDIFY")
    m.thickness, m.offset = thick, -1
    if bevel and DETAIL >= .4:
        _round(ob, bevel, segments if DETAIL >= 1 else 1, 5)
    elif bevel:
        ob.modifiers.new("e", "EDGE_SPLIT").split_angle = math.radians(5)
    return ob


def soft(pts, r, n=4):
    """輪郭の角を丸める。r = 数 または 角ごとの列"""
    out, n = [], n if DETAIL >= 1 else 2 if DETAIL >= .4 else 1
    for i, p in enumerate(pts):
        a, p, b = Vector(pts[i - 1][:2]), Vector(p[:2]), Vector(pts[(i + 1) % len(pts)][:2])
        q = r[i % len(r)] if isinstance(r, (list, tuple)) else r
        da, db = a - p, b - p
        c = min(q, da.length * .48, db.length * .48)
        s, e = p + da.normalized() * c, p + db.normalized() * c
        out += [tuple(s * (1 - t) ** 2 + p * 2 * t * (1 - t) + e * t * t) for t in [k / n for k in range(n + 1)]]
    return out


def slab(name, outline, thick, place, mat, holes=(), bevel=.002, segments=2):
    """平らな輪郭に厚みをつけた板。place = 置き場所の行列(板の向き = Z)"""
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions, cu.fill_mode = "2D", "BOTH"
    for loop in (outline, *holes):
        sp = cu.splines.new("POLY")
        sp.points.add(len(loop) - 1)
        for p, q in zip(sp.points, loop):
            p.co = (q[0], q[1], 0, 1)
        sp.use_cyclic_u = True
    cu.extrude = thick / 2
    tmp = bpy.data.objects.new(name, cu)
    bpy.context.scene.collection.objects.link(tmp)
    me = bpy.data.meshes.new_from_object(tmp.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(tmp)
    bm = bmesh.new()
    for m in (place if isinstance(place, list) else [place]):
        n = len(bm.verts)
        bm.from_mesh(me)
        bm.verts.ensure_lookup_table()
        for v in bm.verts[n:]:
            v.co = m @ v.co
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-6)
    bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(.5), verts=bm.verts[:], edges=bm.edges[:])
    return finish(name, bm, mat, bevel, segments=segments, angle=40)


def plate(name, outline, x0, x1, mat, holes=(), bevel=.002, both=False, segments=2):
    """横から見た (y, z) の輪郭を、x0〜x1 の厚みの板にする"""
    turn = Matrix(((0, 0, 1, (x0 + x1) / 2), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
    return slab(name, outline, abs(x1 - x0), [turn, Matrix.Scale(-1, 4, (1, 0, 0)) @ turn] if both else turn, mat, holes, bevel, segments)


def curve(pts, n=6):
    """点をなめらかに通る道"""
    p = [Vector(q) for q in pts]
    if len(p) < 3:
        return p
    p = [p[0] * 2 - p[1], *p, p[-1] * 2 - p[-2]]
    out = []
    for a, b, c, d in zip(p, p[1:], p[2:], p[3:]):
        out += [.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t**3) for t in [k / n for k in range(n)]]
    return out + [p[-2]]


def pipe(name, runs, mat, sides=10, both=False, n=5):
    """つなぎ目のない管。runs = [(点の列, 半径 または 半径の列)]"""
    bm, sides, n = bmesh.new(), _n(sides, 4), max(1, round(n * min(1, DETAIL * 1.3)))
    for pts, r in runs:
        path = curve(pts, n)
        rad = [r] * len(path) if isinstance(r, (int, float)) else [r[0] + (r[-1] - r[0]) * i / (len(path) - 1) if len(r) == 2 else r[min(len(r) - 1, round(i / (len(path) - 1) * (len(r) - 1)))] for i in range(len(path))]
        for s in ((1, -1) if both else (1,)):
            rows, up = [], None
            for i, p in enumerate(path):
                d = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
                if up is None:
                    up = d.orthogonal().normalized()
                up = (up - d * up.dot(d)).normalized()
                w = d.cross(up)
                row = [p + (up * math.cos(2 * math.pi * k / sides) + w * math.sin(2 * math.pi * k / sides)) * rad[i] for k in range(sides)]
                rows.append([bm.verts.new((s * q.x, q.y, q.z)) for q in row])
            for a, b in zip(rows, rows[1:]):
                for k in range(sides):
                    bm.faces.new([a[k], a[(k + 1) % sides], b[(k + 1) % sides], b[k]])
            bm.faces.new(rows[0])
            bm.faces.new(rows[-1])
    return finish(name, bm, mat, weld=False, angle=50)


def spin(name, items, mat, n=24, both=False, angle=32):
    """回転体。items = [(根元, 向き, [(向きにそった距離, 半径)])]"""
    bm, n = bmesh.new(), _n(n)
    for at, axis, profile in items:
        for s in ((1, -1) if both else (1,)):
            o, d = Vector((s * at[0], at[1], at[2])), Vector((s * axis[0], axis[1], axis[2])).normalized()
            u = d.orthogonal().normalized()
            w = d.cross(u)
            rows = []
            for t, r in profile:
                rows.append([bm.verts.new(o + d * t)] if r < 1e-5 else [bm.verts.new(o + d * t + (u * math.cos(2 * math.pi * k / n) + w * math.sin(2 * math.pi * k / n)) * r) for k in range(n)])
            for a, b in zip(rows, rows[1:]):
                for k in range(n):
                    if len(a) == 1 and len(b) == 1:
                        break
                    f = [a[0], b[(k + 1) % n], b[k]] if len(a) == 1 else [a[k], a[(k + 1) % n], b[0]] if len(b) == 1 else [a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]]
                    bm.faces.new(f)
    return finish(name, bm, mat, weld=False, angle=angle)


def lathe(name, profile, mat, at, n=48, both=False, angle=32):
    """車軸(X)まわりの回転体。profile = [(x, 半径)]"""
    return spin(name, [((at[0], at[1], at[2]), (1, 0, 0), profile)], mat, n, both, angle)


def loft(name, rings, mat, bevel=0.0, cap=True, segments=2, angle=32):
    bm = bmesh.new()
    v = [[bm.verts.new(p) for p in ring] for ring in rings]
    for a, b in zip(v, v[1:]):
        for k in range(len(a)):
            bm.faces.new([a[k], a[(k + 1) % len(a)], b[(k + 1) % len(a)], b[k]])
    if cap:
        bm.faces.new(v[0])
        bm.faces.new(v[-1])
    return finish(name, bm, mat, bevel, segments=segments, angle=angle)


def circle(cy, cz, r, n=32, start=0.0):
    n = _n(n)
    return [(cy + r * math.cos(start + 2 * math.pi * k / n), cz + r * math.sin(start + 2 * math.pi * k / n)) for k in range(n)]


def screws(name, places, r, M, h=None):
    """六角穴つきボルト。places = [((x, y, z), 向き)]"""
    h = h or r * 1.1
    spin(name, [(p, d, [(-r, r), (h * .8, r), (h, r * .82), (h, r * .52), (h * .55, r * .50), (h * .55, 0)]) for p, d in places], M["steel"], 8, angle=40)


def side_screws(name, places, r, M):
    """places = [(x, y, z)]。左右の外向き"""
    screws(name, [(p, (1 if p[0] > 0 else -1, 0, 0)) for p in places], r, M)
