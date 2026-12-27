"""ひれの線のメッシュ(確認の絵用。点の位置から)"""
import bmesh
import bpy
from mathutils import Matrix

import fins


def fin_mesh(kind, P):
    bm = bmesh.new()
    for pre, faces in [(f"tail_{s}_", fins.TAIL_F) for s in "rl"] + [(f"side_{s}_", fins.SIDE_F) for s in "rl"]:
        edges = set()
        for f in faces:
            keys = [pre + k for k in f.split()]
            edges |= {frozenset(e) for e in zip(keys, keys[1:] + keys[:1])}
        for e in edges if kind == "line" else ():
            a, b = (P[k] for k in e)
            d = b - a
            if d.length > 1e-4:
                bmesh.ops.create_cone(bm, segments=5, radius1=.003, radius2=.003, depth=d.length, matrix=Matrix.Translation((a + b) / 2) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4())
    me = bpy.data.meshes.new(kind)
    bm.to_mesh(me)
    bm.free()
    return me
