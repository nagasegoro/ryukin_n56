"""バイクの形。点は手で決めた。前 = +Y・上 = +Z・地面 = 0・右 = +X・左 = −X。"""
import math

from mathutils import Vector

from parts import machine
from shapes import beak, circle, loft, panel, pipe, plate, screws, side_screws, soft, spin

COWL = {
    "n0": (0, .876, .722), "n1": (0, .848, .700), "n2": (.028, .838, .704), "s0": (0, .772, .868), "a1": (.070, .712, .905), "a4": (.120, .455, 1.036), "a5": (.098, .585, .975),
    "g0": (.027, .857, .722), "g1": (.100, .697, .903), "h1": (.100, .790, .800), "h2": (.136, .740, .856), "pk": (.174, .600, .945), "k2": (.198, .632, .905),
    "e1": (.184, .735, .788), "c4": (.244, .638, .838), "c3": (.208, .622, .888), "l1": (.234, .652, .798), "l2": (.200, .712, .778), "c1": (.176, .550, .964), "a3": (.174, .465, .985), "a2": (.166, .441, 1.022)}
_c = {k: Vector(v) for k, v in COWL.items()}
_n = Vector((.52, .60, .61)).normalized()
COWL["st"] = tuple(_c["g0"].lerp(_c["h1"], .20))
COWL["px"] = tuple(_c["h2"].lerp(_c["pk"], .80))
COWL["w1"] = tuple(_c["h1"].lerp(_c["g0"].lerp(_c["g1"], .52), .27) - _n * .004)
COWL["w2"] = tuple(_c["h2"].lerp(_c["g1"], .30) - _n * .004)
SCREEN = {
    "s0": (0, .772, .872), "a1": (.070, .712, .908), "a5": (.098, .585, .978), "a4": (.119, .457, 1.036), "p1": (0, .700, .944), "p2": (0, .610, 1.024), "p3": (0, .517, 1.100),
    "q1": (.030, .700, .940), "q2": (.044, .608, 1.014), "q3": (.056, .510, 1.084), "r3": (.096, .482, 1.062), "r2": (.080, .600, .996)}
SIDE = {
    "rc": (.196, .620, .762), "p1": (.150, .783, .687), "p2": (.200, .697, .782), "c4": (.238, .636, .834), "p4": (.236, .585, .811), "p5": (.275, .440, .775), "q1": (.196, .735, .662), "q2": (.260, .415, .741),
    "r1": (.264, .300, .735), "r2": (.256, .300, .714), "r3": (.252, -.004, .607), "r4": (.246, .012, .575), "r5": (.246, -.016, .590),
    "u1": (.238, .255, .727), "u2": (.200, .135, .780), "u3": (.196, .300, .789), "u4": (.212, .405, .782),
    "k1": (.250, .408, .674), "k2": (.252, .198, .522), "k3": (.236, .185, .473), "w3": (.212, .333, .402), "w4": (.244, .326, .526),
    "g1": (.184, .705, .640), "g2": (.190, .645, .600), "g3": (.186, .500, .475), "g4": (.176, .455, .425), "g5": (.140, .406, .315), "g6": (.064, .432, .128),
    "i1": (.238, .555, .577), "i2": (.216, .495, .495), "i3": (.200, .437, .420), "i4": (.168, .390, .302), "i5": (.082, .420, .135),
    "d1": (.190, .195, .356), "d2": (.150, .252, .298), "d3": (.096, .350, .172)}
BELLY = {
    "d1": (.186, .193, .353), "b2": (.182, .165, .338), "b3": (.176, .105, .277), "b4": (.172, .035, .276), "b5": (.166, -.052, .303), "b6": (.156, -.036, .265), "b7": (.140, -.095, .220), "b8": (.090, -.090, .150),
    "b9": (.088, -.012, .132), "b0": (.086, .250, .136), "d3": (.092, .350, .171), "g6": (.066, .428, .127), "b13": (.136, .206, .248), "b14": (.158, .090, .246), "b15": (.140, .010, .200), "b16": (.146, .205, .221), "d2": (.150, .248, .296),
    "m1": (0, .428, .128), "m2": (0, .250, .128), "m3": (0, -.012, .128), "m4": (0, -.090, .140)}
TANK = {
    "z0": (0, .356, .866), "z1": (0, .332, .915), "z2": (0, .200, .955), "z3": (0, .050, .984), "z4": (0, -.040, .972), "z5": (0, -.170, .911), "z6": (0, -.205, .876), "z7": (0, -.243, .812),
    "te": (.060, .352, .868), "tc": (.045, .320, .910), "td": (.128, .270, .884), "ta": (.068, .050, .972), "tb": (.188, .064, .891), "tf": (.124, .292, .852), "tg": (.180, .118, .794), "th": (.182, -.008, .813),
    "tj": (.146, -.100, .902), "tm": (.116, -.160, .886), "tk": (.052, -.172, .904), "tl": (.056, -.240, .813), "tn": (.112, -.196, .764), "to": (.100, -.232, .800), "ts": (.054, -.205, .872), "tq": (.176, -.030, .824)}
TAIL = {
    "z0": (0, -.650, .966), "z1": (0, -.862, .971), "z2": (.055, -.646, .962), "z3": (.108, -.602, .930), "z4": (.152, -.596, .897), "z5": (.172, -.566, .826), "z6": (.142, -.695, .852), "z7": (.100, -.732, .905), "z8": (.014, -.858, .965),
    "z9": (.106, -.635, .757), "z10": (.112, -.570, .705), "z11": (.100, -.450, .640), "z12": (.122, -.420, .695), "z13": (.152, -.510, .776), "z14": (.092, -.300, .578), "z15": (.110, -.355, .690), "z16": (.096, -.405, .608),
    "y1": (.128, -.305, .712), "c9": (0, -.635, .757), "c10": (0, -.570, .705), "c11": (0, -.450, .640), "c16": (0, -.405, .608), "c14": (0, -.300, .578)}


def flush(name, targets, places, r, M):
    """外装の面に沿って留めた、平たいねじ。places = 近くの点(右がわ)"""
    import bpy
    from mathutils.bvhtree import BVHTree
    dg = bpy.context.evaluated_depsgraph_get()
    trees = [BVHTree.FromObject(bpy.data.objects[t], dg) for t in targets]
    items = []
    for x, y, z in places:
        for s in (1, -1):
            q, n, _, _ = min((t.find_nearest(Vector((s * x, y, z))) for t in trees), key=lambda h: h[3])
            n = n if n.x * s > 0 else -n
            items.append((tuple(q), tuple(n), [(-.002, r * 1.35), (.0004, r * 1.35), (.0007, r * 1.2), (.0007, r * .95), (.0022, r * .85), (.0026, r * .6), (.0026, r * .42), (.0008, r * .40), (.0008, 0)]))
    spin(name, items, M["steel"], 14, angle=40)


def body(M):
    B, S = M["body"], M["satin"]
    # 顔: 左 = 光る溝と前照灯の口、右 = どちらも埋めた一続きの面
    face = {**COWL, "fa": (.030, .843, .697), "fc": (.158, .765, .695)}
    panel("mask", face, ["n0 g0 s0", "g0 g1 s0", "s0 g1 a1", "e1 l2 l1 c4"], B,
          only={-1: ["g0 st w1 g1", "g1 w1 w2", "g1 w2 px pk", "st g0 e1 h1", "px h2 k2 pk", "h1 e1 h2", "h2 e1 k2", "e1 c4 k2", "k2 c4 c3", "pk k2 c3"],
                1: ["g0 e1 g1", "g1 e1 c4", "g1 c4 pk", "pk c4 c3", "g0 fa fc", "g0 fc e1", "e1 l2 fc"]})
    panel("cheek", COWL, ["a1 g1 pk", "a1 pk a5", "pk c3 c1", "pk c1 a5", "a5 c1 a3", "a5 a3 a2 a4"], S)
    panel("nose_under", COWL, ["n0 n1 n2 g0"], M["gloss"], .003, .001)
    screen(M)
    panel("side_recess", SIDE, ["p1 p2 rc", "p2 c4 rc", "c4 p4 rc", "p4 p5 rc", "p5 p1 rc"], S, .005)
    panel("side_blade", {"a": (.143, .786, .690), "b": (.202, .700, .786), "c": (.196, .688, .776), "d": (.139, .772, .686), "e": (.158, .784, .690), "f": (.214, .698, .782)}, ["a b f e", "e f c d"], B, .003, .0008)
    panel("shoulder", SIDE, ["p1 p5 q2", "p1 q2 q1", "p5 r1 r2 q2", "p1 q1 g1",  "p5 u4 u3", "p5 u3 r1", "r1 u3 u1", "u3 u2 u1"], B)
    panel("wing", {**SIDE, "o1": (.262, .400, .676), "o2": (.262, .296, .718), "o3": (.256, .200, .524)}, ["o1 o2 o3", "o2 r4 o3", "r1 r3 r4 o2", "r3 r5 r4", "o3 r4 k3", "w3 o3 k3"], B, .008)
    panel("fairing", SIDE, ["q1 q2 k1", "q2 r2 k1", "q1 k1 i1", "g1 q1 i1", "i1 k1 w4", "i1 w4 i2", "i2 w4 w3", "i2 w3 i3", "i3 w3 i4", "i4 w3 d1", "w3 k3 d1", "k3 r4 d1", "i4 d1 d2", "i4 d2 d3", "i4 d3 i5",
                              "g1 i1 g2", "g2 i1 i2 g3", "g3 i2 i3 g4", "g4 i3 i4 g5", "g5 i4 i5 g6"], B)
    panel("belly", BELLY, ["d1 b2 b13", "d2 d1 b13", "b2 b3 b13", "b3 b14 b13", "b3 b4 b14", "b4 b6 b14", "b4 b5 b6", "b6 b7 b15", "b6 b15 b14", "b7 b8 b15", "b8 b9 b15", "b9 b0 b15", "b15 b0 b14", "b13 b14 b16", "d3 b13 b16", "b14 b0 b16", "d3 b16 b0", "d3 b0 g6",
                           "g6 b0 m2 m1", "b0 b9 m3 m2", "b9 b8 m4 m3"], S)
    A, U1, U2 = (Vector(BELLY[k]) for k in ("b15", "b0", "b14"))
    n = (U1 - A).cross(U2 - A)
    on = lambda y, z: (A.x - (n.y * (y - A.y) + n.z * (z - A.z)) / n.x + .003, y, z)  # noqa: E731
    panel("belly_scoop", {"a": on(.150, .177), "b": on(.040, .213), "c": on(.020, .186)}, ["a b c"], M["void"], .002, 0)
    panel("tank", TANK, ["z0 te tc z1", "z1 tc z2", "tc ta z3 z2", "z3 ta z4", "ta tk z5 z4", "z5 tk ts z6", "z6 ts tl z7", "te td tc", "tc td ta", "td tb ta", "ta tb tj", "ta tj tk", "tj tm tk", "tk tm ts", "ts tm to tl", "td tg tb", "tb tg th", "tb th tj", "th tm tj", "th tn tm", "tn to tm"], B)
    panel("tank_slit", {"a": (.100, .262, .909), "b": (.076, .062, .974), "c": (.062, .150, .957)}, ["a b c"], M["void"], .002, 0)
    panel("infill", {"a": (.112, .362, .860), "b": (.142, .290, .872), "c": (.188, .197, .812), "d": (.192, .200, .796)}, ["a b c d"], S)
    panel("under_tank", {"a": (.186, .098, .785), "b": (.190, -.005, .803), "c": (.160, -.184, .756), "d": (.172, -.096, .706), "e": (.186, .096, .776), "f": (.132, -.302, .716), "g": (.150, -.198, .699), "h": (.146, -.180, .656)},
          ["a b e", "b d e", "b c d", "c f g", "c g d", "d g h", "g f h"], S)
    panel("tail", TAIL, ["z0 z2 z8 z1", "z2 z3 z8", "z3 z4 z8", "z4 z7 z8", "z4 z6 z7", "z4 z5 z6"], B)
    panel("tail_low", TAIL, ["z5 z6 z9", "z5 z9 z10", "z5 z10 z13", "z13 z10 z12", "z12 z10 z11", "z12 z11 z16", "z12 z16 z15", "z15 z16 z14", "z9 c9 c10 z10", "z10 c10 c11 z11", "z11 c11 c16 z16", "z16 c16 c14 z14", "y1 z13 z12", "y1 z12 z15"], S)
    N = {"sa": (0, -.850, .966), "sb": (.100, -.732, .905), "sc": (.142, -.695, .852), "sd": (.106, -.635, .757), "se": (0, -.628, .748),
         "ia": (0, -.800, .944), "ib": (.086, -.722, .892), "ic": (.126, -.688, .848), "id": (.096, -.638, .768),
         "ba": (0, -.700, .930), "bb": (.080, -.676, .890), "bc": (.116, -.650, .850), "bd": (.092, -.625, .772),
         "k0": (0, -.744, .902), "k1": (.030, -.742, .898), "k2": (.106, -.684, .840), "k3": (.093, -.634, .768), "k4": (0, -.636, .742),
         "m": (0, -.757, .826)}
    panel("tail_lip", N, ["sa sb ib ia", "sb sc ic ib", "sc sd id ic"], B, .003, .0012)
    panel("tail_deep", N, ["ia ib bb ba", "ib ic bc bb", "ic id bd bc", "ba bb k1 k0", "bb bc k2 k1", "bc bd k3 k2"], M["void"], .002, 0)
    panel("tail_cone", N, ["k0 k1 m", "k1 k2 m", "k2 k3 m", "k3 k4 m", "sd se k4 k3"], S, .004, .0014)
    tail_light(M)
    number_plate(M)
    panel("pad", {"a": (0, -.560, .868), "b": (.046, -.556, .866), "c": (.060, -.578, .915), "d": (.044, -.596, .952), "e": (0, -.598, .955), "f": (.046, -.646, .964), "g": (0, -.649, .967), "h": (.094, -.604, .928), "i": (.100, -.570, .864)},
          ["a b c", "a c d e", "e d f g", "b i c", "c i h", "c h d", "d h f"], M["seat"], .012, .007, segments=4)
    # あご・鼻の下
    panel("chin", {"a": (.030, .842, .694), "b": (.086, .816, .692), "c": (.156, .766, .692), "d": (.040, .838, .676), "e": (.146, .770, .676), "f": (.040, .775, .672), "g": (.142, .715, .672), "m": (0, .847, .695), "n": (0, .843, .676), "o": (0, .775, .672)}, ["m n d a", "n o f d", "a d b", "d e b", "b e c", "d f g e"], B, .007, .0018)
    panel("throat", {"a": (.140, .782, .684), "b": (.060, .800, .690), "c": (.080, .560, .650), "d": (.160, .640, .605), "e": (0, .800, .690), "f": (0, .560, .650)}, ["a b c d", "b e f c"], M["void"], .004, 0)
    panel("tail_wall", {"a": (0, -.612, .950), "b": (.100, -.606, .922), "c": (.146, -.602, .888), "d": (.160, -.580, .826), "e": (0, -.580, .826)}, ["a b c d e"], M["void"], .003, 0)
    # 後ろの泥よけ: タイヤ(半径 .302・半幅 .095)から離す
    H = {"a": (0, -.345, .512), "b": (.072, -.345, .502), "c": (0, -.450, .538), "d": (.088, -.450, .522), "e": (0, -.640, .632), "f": (.052, -.634, .622), "g": (.109, -.532, .488), "h": (.104, -.430, .486), "i": (0, -.545, .588), "j": (.080, -.545, .572)}
    panel("hugger", H, ["a b d c", "c d j i", "i j f e", "b h d", "h g d", "d g j", "j g f"], B, .004, .0016)
    # 中の暗い芯
    loft("core_top", [[(s * w, y, z) for s, z in ((1, a), (1, b), (-1, b), (-1, a))] for y, w, a, b in ((.62, .10, .70, .82), (.45, .16, .62, .80), (.20, .145, .60, .84), (.0, .145, .60, .84), (-.17, .10, .62, .80), (-.30, .085, .60, .72), (-.55, .075, .71, .80))], M["void"])
    panel("cockpit", {"a": (.226, .634, .826), "b": (.226, .585, .802), "c": (.256, .440, .766), "d": (.200, .300, .782), "e": (.190, .140, .770), "f": (.120, .140, .775), "g": (.140, .300, .775), "h": (.142, .450, .770), "i": (.140, .620, .790)},
          ["a b h i", "b c h", "c d g h", "d e f g"], M["void"], .004, 0)
    # 給油口
    o, up = (0, .050, .974), (0, .02, 1)
    spin("cap_ring", [(o, up, [(-.006, .060), (.004, .060), (.007, .057), (.007, .047), (.004, .045)])], M["satin"], 40)
    spin("cap", [(o, up, [(.004, .045), (.009, .044), (.011, .041), (.011, .026), (.009, .025), (.009, 0)])], M["steel"], 40)
    screws("cap_screws", [((.052 * math.cos(a), .050 + .052 * math.sin(a), .981), up) for a in [2 * math.pi * k / 6 for k in range(6)]], .0038, M)
    plate("cap_key", soft([(.030, .983), (.030, .987), (.070, .987), (.070, .983)], .001), -.006, .006, M["black"], bevel=.001)
    # 風防・外装の留めねじ
    flush("cowl_screws", ("cheek",), ((.134, .474, 1.024), (.122, .560, .978)), .0042, M)
    flush("plate_screws", ("fairing", "shoulder", "wing", "belly"), ((.213, .690, .672), (.247, .520, .722), (.262, .445, .752), (.258, .270, .700), (.190, .480, .455), (.176, .425, .370), (.120, .390, .190), (.151, -.028, .215)), .0046, M)
    # 横の開口の奥の羽
    for i in range(5):
        y = .335 - i * .030
        for s in (1, -1):
            plate(f"vane_{i}_{s}", soft([(y, .640 - i * .024), (y - .010, .634 - i * .024), (y - .052, .430 + i * .020), (y - .040, .428 + i * .020)], .003), s * .165, s * (.212 - .004 * i), M["satin"], bevel=.0015)


def tail_light(M):
    """X の字の尾灯。後ろの面に沿わせる"""
    import bpy
    from mathutils.bvhtree import BVHTree
    cone = BVHTree.FromObject(bpy.data.objects["tail_cone"], bpy.context.evaluated_depsgraph_get())
    mid = Vector((0, .822))
    for part, grow, lift, mat in (("base", .0035, .001, "gloss"), ("lens", 0, .005, "red")):
        P, F = {}, []

        def put(key, q):
            hit = cone.ray_cast(Vector((q.x, -1.2, q.y)), Vector((0, 1, 0)))[0] or cone.find_nearest(Vector((q.x, -.72, q.y)))[0]
            P[key] = (q.x, hit.y - lift, q.y)
        for a, tip in enumerate((Vector((.076, .850)), Vector((.066, .778)))):
            along = (tip - mid).normalized()
            side = Vector((-along.y, along.x))
            for k in range(7):
                t = k / 6
                q, w = mid.lerp(tip + along * grow, t), .0075 - .0045 * t + grow
                put(f"{a}u{k}", q + side * w + along * (.006 * t))
                put(f"{a}l{k}", q - side * w)
            F += [f"{a}u{k} {a}u{k + 1} {a}l{k + 1} {a}l{k}" for k in range(6)]
        panel(f"tail_x_{part}", P, F, M[mat], .004, .0008)


def number_plate(M):
    """テールの下面から続く台と、ナンバープレート"""
    o, u, n = Vector((0, -.668, .703)), Vector((0, .30, .954)).normalized(), Vector((0, -.954, .30)).normalized()
    at = lambda x, v, h: tuple(o + Vector((x, 0, 0)) + u * v + n * h)  # noqa: E731
    cut = lambda w, t, c: [(-w + c, t), (w - c, t), (w, t - c), (w, -t + c), (w - c, -t), (-w + c, -t), (-w, -t + c), (-w, t - c)]  # noqa: E731
    front = cut(.079, .0395, .009)
    back = [(x * .74, -.560, .708 + v * .55) for x, v in front]
    loft("plate_mount", [back, [at(x, v, -.004) for x, v in front], [at(x, v, .001) for x, v in front]], M["satin"], .0012, angle=10)
    panel("plate", {str(k): at(x, v, .0022) for k, (x, v) in enumerate(cut(.0745, .0355, .006))}, ["0 1 2 3 4 5 6 7"], M["plate"], .002, .0005, (1,))


def screen(M):
    """なめらかな風防"""
    import bmesh
    from shapes import curve, finish
    P = {k: Vector(v) for k, v in SCREEN.items()}
    take = lambda keys, n: (lambda path: [path[round(i * (len(path) - 1) / n)] for i in range(n + 1)])(curve([P[k] for k in keys], 12))  # noqa: E731
    U, V = 8, 14
    mid, rail, top = take(("s0", "p1", "p2", "p3"), V), take(("a1", "a5", "a4"), V), take(("p3", "q3", "r3", "a4"), U)
    low = [P["s0"].lerp(P["a1"], i / U) for i in range(U + 1)]
    grid = {}
    for i in range(U + 1):
        for j in range(V + 1):
            u, v = i / U, j / V
            q = mid[j].lerp(rail[j], u) + low[i].lerp(top[i], v) - (mid[0].lerp(rail[0], u)).lerp(mid[-1].lerp(rail[-1], u), v)
            bulge = .012 * math.sin(math.pi * u) * math.sin(math.pi * min(1, v * 1.1)) ** .7
            grid[i, j] = q + Vector((.5, .55, .65)) * bulge
    bm = bmesh.new()
    v = {(s * i, j): bm.verts.new((s * q.x, q.y, q.z)) for (i, j), q in grid.items() for s in ((1, -1) if i else (1,))}
    for i in range(-U, U):
        for j in range(V):
            bm.faces.new([v[i, j], v[i + 1, j], v[i + 1, j + 1], v[i, j + 1]])
    ob = finish("screen", bm, M["glass"], angle=60)
    m = ob.modifiers.new("t", "SOLIDIFY")
    m.thickness, m.offset = .003, -1
    edge = [grid[0, 0]] + [grid[i, 0] for i in range(1, U + 1)] + [grid[U, j] for j in range(1, V + 1)]
    pipe("screen_trim", [([(s * q.x, q.y, q.z) for q in edge], .0032) for s in (1, -1)], M["rubber"], 6, n=1)


def lamps(M):
    """顔の灯火(左だけ)。溝の底の筋(光は、ひれの部品のほうにある)と、くぼみの奥の前照灯"""
    C = {k: Vector(v) for k, v in COWL.items()}
    inner, outer = [C["st"], C["w1"], C["w2"], C["px"]], [C["st"], C["h1"], C["h2"], C["px"]]
    P = {}
    for i, (a, b) in enumerate(zip(inner, outer)):
        d = .010 if i in (1, 2) else .001
        P[f"i{i}"], P[f"o{i}"] = a, b
        P[f"f{i}"], P[f"g{i}"] = a.lerp(b, .12) - _n * d, a.lerp(b, .96) - _n * d
    low, high = (lambda i, t: inner[i].lerp(outer[i], t)), .0
    ends = [inner[0].lerp(inner[1], .16).lerp(outer[0].lerp(outer[1], .16), .7), inner[2].lerp(inner[3], .55).lerp(outer[2].lerp(outer[3], .55), .7)]
    P |= {"u0": ends[0] - _n * .004, "u1": low(1, .26) - _n * .0035, "u2": low(2, .26) - _n * .0035, "u3": ends[1] - _n * .004, "w1": low(1, .92) - _n * .002, "w2": low(2, .92) - _n * .002}
    P = {k: tuple(v) for k, v in P.items()}
    strip = lambda a, b: [f"{a}{i} {b}{i} {b}{i + 1} {a}{i + 1}" for i in range(3)]  # noqa: E731
    panel("groove", P, strip("i", "f") + strip("f", "g") + strip("g", "o"), M["gloss"], .001, 0, (-1,))
    panel("slash", P, ["u0 u1 w1", "u1 u2 w2 w1", "u2 u3 w2"], M["screen"], .004, .0010, (-1,))
    # ひたいの下のくぼみ
    a, b, c = Vector((.034, .846, .704)), Vector((.186, .726, .776)), Vector((.160, .752, .686))
    face = (b - a).cross(c - a).normalized()
    face = face if face.y > 0 else -face
    rim = [a, b, c, Vector((.066, .824, .688))]
    mid = sum(rim, Vector()) / 4
    back = [mid + (q - mid) * .80 - face * .045 for q in rim]
    B = {f"r{i}": tuple(q) for i, q in enumerate(rim)} | {f"b{i}": tuple(q) for i, q in enumerate(back)}
    panel("socket", B, [f"r{i} r{(i + 1) % 4} b{(i + 1) % 4} b{i}" for i in range(4)] + ["b0 b1 b2 b3"], M["void"], .002, 0, (-1,))
    panel("brow", {"a": (.027, .858, .720), "b": (.184, .736, .786), "c": (.184, .728, .774), "d": (.030, .848, .708)}, ["a b c d"], M["gloss"], .010, .0014, (-1,))
    put = lambda x, z, h: (lambda q: tuple(q + face * h))(Vector((x, a.y - (face.x * (x - a.x) + face.z * (z - a.z)) / face.y, z)))  # noqa: E731
    # 左だけの前照灯: 段々の枠・六角のレンズ・「く」の字の光
    shape = [(.076, .7015), (.146, .7440), (.173, .7560), (.166, .7180), (.153, .6915), (.088, .6915)]
    ox, oz = .128, .7170
    at = lambda e, h: [(-q[0], q[1], q[2]) for q in (beak(put(ox + (x - ox) * e, oz + (z - oz) * e, h)) for x, z in shape)]  # noqa: E731
    loft("beam_steps", [at(e, h) for e, h in ((1.03, -.006), (.97, -.006), (.95, -.014), (.89, -.014), (.87, -.024))], M["black"], cap=False, angle=10)
    loft("beam_floor", [at(e, -.024) for e in (.88, .01)], M["void"], angle=10)
    hexagon = [(.0165 * math.cos(math.pi / 3 * k + .2), .0150 * math.sin(math.pi / 3 * k + .2)) for k in range(6)]
    ring = lambda e, h: [(-q[0], q[1], q[2]) for q in (beak(put(.1385 + x * e, .7195 + z * e, h)) for x, z in hexagon)]  # noqa: E731
    loft("beam_ring", [ring(e, h) for e, h in ((1.0, -.024), (1.0, -.012), (.84, -.010), (.80, -.014))], M["steel"], cap=False, angle=10)
    loft("beam_lens", [ring(e, h) for e, h in ((.82, -.015), (.60, -.011), (.02, -.009))], M["lens"], angle=10)

    def tick(name, line, wide):
        pts = {}
        for i, (x, z) in enumerate(line):
            p, q = Vector(line[max(i - 1, 0)]), Vector(line[min(i + 1, len(line) - 1)])
            side = Vector((-(q - p).y, (q - p).x)).normalized() * wide
            pts[f"u{i}"], pts[f"l{i}"] = put(x + side.x, z + side.y, -.010), put(x - side.x, z - side.y, -.010)
        panel(name, pts, [f"u{i} u{i + 1} l{i + 1} l{i}" for i in range(len(line) - 1)], M["lamp"], .012, .0008, (-1,))
    tick("tick_out", [(.1150, .6985), (.1500, .6985), (.1605, .7200), (.1565, .7290)], .0019)
    panel("beam_cover", {str(k): put(ox + (x - ox) * 1.02, oz + (z - oz) * 1.02, -.004) for k, (x, z) in enumerate(shape)}, ["0 1 2 3 4 5"], M["cover"], .001, 0, (-1,))


def mark(M):
    """カウルの下のほうの、小さな N56"""
    import bpy
    from mathutils.bvhtree import BVHTree
    skin = BVHTree.FromObject(bpy.data.objects["fairing"], bpy.context.evaluated_depsgraph_get())
    glyphs = ([(0, 0), (0, 1), (.62, 0), (.62, 1)],
              [(.62, 1), (0, 1), (0, .56), (.46, .56), (.62, .42), (.62, .14), (.46, 0), (0, 0)],
              [(.62, 1), (.14, 1), (0, .86), (0, .14), (.14, 0), (.48, 0), (.62, .14), (.62, .42), (.48, .56), (0, .56)])
    size, runs = .0165, []
    for s in (1, -1):
        for k, line in enumerate(glyphs):
            pts = []
            for u, v in line:
                y, z = .243 + s * (k * .92 + u - 1.23) * size, .412 + v * size
                pts.append(skin.ray_cast(Vector((s, y, z)), Vector((-s, 0, 0)))[0] + Vector((s * .0002, 0, 0)))
            runs.append((pts, .0010))
    pipe("mark_n56", runs, M["seam"], 4, n=1)


def frame(M):
    """横の骨組み(トラス)と、後ろへ下りる主フレーム"""
    F = M["frame"]
    out = [(.250, .722), (.135, .776), (.090, .756), (.000, .716), (-.085, .676), (-.150, .648), (-.182, .612), (-.215, .560), (-.246, .496), (-.250, .420), (-.246, .350), (-.226, .298), (-.166, .282), (-.162, .330), (-.158, .375), (-.170, .440), (-.166, .490), (-.140, .525), (-.090, .556), (-.040, .578), (.000, .590)]
    hole1 = [(.225, .716), (.134, .756), (.118, .748), (.078, .650), (.092, .650)]
    hole2 = [(.098, .744), (-.052, .668), (.054, .636)]
    plate("frame", soft(out, .02, 3), .146, .182, F, [soft(hole1, .007), soft(hole2, .009), circle(-.176, .500, .013, 20)], .006, True, 3)
    plate("frame_step", soft([(.030, .620), (-.086, .650), (-.112, .575), (-.050, .592)], .008), .178, .188, F, bevel=.004, both=True, segments=3)
    plate("frame_rear", soft([(-.100, .648), (-.146, .632), (-.196, .560), (-.226, .500), (-.206, .470), (-.196, .540), (-.128, .566)], .012), .178, .187, F, bevel=.004, both=True, segments=3)
    spin("frame_plug", [((.170, -.176, .500), (1, 0, 0), [(0, .013), (.006, .012), (.006, 0)])], M["void"], 16, True)
    pipe("subframe", [([(.128, -.182, .642), (.118, -.330, .702)], .0125), ([(.128, -.243, .556), (.120, -.320, .628), (.112, -.385, .688), (.110, -.440, .696)], .0125)], F, 14, True)
    spin("subframe_ends", [((.112, y, z), (1, 0, 0), [(0, 0), (0, .017), (.003, .019), (.030, .019), (.033, .016), (.033, 0)]) for y, z in ((-.182, .642), (-.243, .556))], F, 20, True)
    side_screws("frame_screws", [(s * .145, y, z) for s in (1, -1) for y, z in ((-.182, .642), (-.243, .556))] + [(s * .182, y, z) for s in (1, -1) for y, z in ((-.200, .312), (.010, .604))], .0085, M)


def bike(M):
    body(M)
    mark(M)
    lamps(M)
    frame(M)
    machine(M)
