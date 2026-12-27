"""白いひれ(上が長く、下が短い)。光る線だけ"""
import bmesh
from mathutils import Matrix, Vector

from shapes import finish

TAIL = {"r0": (.050, -.735, .905), "r1": (.066, -.800, .870), "r2": (.072, -.815, .830), "r3": (.066, -.800, .785), "r4": (.050, -.735, .752),
        "a": (.215, -1.170, 1.230), "tip": (.440, -1.850, 1.460), "b": (.410, -1.660, 1.270), "c": (.385, -1.530, 1.100), "d": (.335, -1.345, .945), "n": (.270, -1.170, .820),
        "e": (.255, -1.130, .715), "f": (.275, -1.170, .635), "g": (.285, -1.185, .575), "low": (.315, -1.230, .500), "h": (.250, -1.130, .510), "i": (.165, -.980, .575), "p": (.240, -1.170, 1.020), "q": (.195, -1.020, .655)}
TAIL_F = ["r0 a p", "r0 p r1", "a tip p", "p tip b", "p b c", "p c d", "r1 p d", "r1 d r2", "r2 d n", "r2 n e", "r2 e r3", "r3 e q", "e f q", "q f g", "q g low", "q low h", "q h i", "r3 q r4", "r4 q i"]
SIDE = {"a": (.225, .590, .705), "b": (.240, .570, .650), "c": (.238, .555, .585), "d1": (.400, .340, .800), "d2": (.410, .320, .685), "d3": (.385, .350, .570), "d4": (.325, .425, .475),
        "e1": (.720, -.120, .945), "e2": (.695, -.050, .720), "e3": (.575, .115, .490), "e4": (.430, .285, .350), "n1": (.690, -.060, .830), "n2": (.620, .055, .600), "n3": (.490, .215, .425)}
SIDE_F = ["a d1 b", "b d1 d2", "b d2 d3", "b d3 c", "c d3 d4", "d1 e1 n1", "d1 n1 d2", "n1 e2 d2", "d2 e2 n2", "d2 n2 d3", "n2 e3 d3", "d3 e3 n3", "d3 n3 d4", "n3 e4 d4"]

# ハイビームのとき、上の先を伸ばす量
LONG = {"tail": {"tip": (.165, -.500, .170), "b": (.040, -.140, .050)}, "side": {"e1": (.210, -.300, .095), "n1": (.030, -.050, .015)}}


def fins(M):
    made = []
    for name, pts, faces, sides in (("tail", TAIL, TAIL_F, (1, -1)), ("side", SIDE, SIDE_F, (1, -1))):
        for s in sides:
            p = {k: Vector((s * v[0], v[1], v[2])) for k, v in pts.items()}
            count = {}
            for f in (f.split() for f in faces):
                for a, b in zip(f, f[1:] + f[:1]):
                    count[frozenset((a, b))] = count.get(frozenset((a, b)), 0) + 1
            bm = bmesh.new()
            for e, n in count.items():
                a, b = (p[k] for k in e)
                r, d = (.0036 if n == 1 else .0020), b - a
                bmesh.ops.create_cone(bm, cap_ends=True, segments=5, radius1=r, radius2=r, depth=d.length, matrix=Matrix.Translation((a + b) / 2) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4())
            made.append(finish(f"fin_{name}_{s}_lines", bm, M["line"], weld=False))
    return made
