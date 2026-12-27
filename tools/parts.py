"""機械の部分: エンジン・排気・車輪・足まわり・ハンドル・座席。"""
import math

import bmesh
from mathutils import Matrix, Vector

import shapes
from shapes import circle, curve, finish, lathe, loft, pipe, plate, screws, side_screws, slab, soft, spin

FRONT, REAR = Vector((0, .763, .302)), Vector((0, -.760, .302))
FORK_A, FORK_B = Vector((.112, .763, .290)), Vector((.112, .440, .935))
TAU = 2 * math.pi


def fork(t):
    return FORK_A + (FORK_B - FORK_A) * t


def lobes(cy, cz, r, count, grow=.09, start=0.0, n=60):
    """ボルトの所だけふくらんだ丸い輪郭"""
    out = []
    for k in range(n):
        a = TAU * k / n
        near = min(abs((a - start - TAU * j / count + math.pi) % TAU - math.pi) for j in range(count))
        q = r * (1 + grow * max(0, 1 - (near / .19) ** 2))
        out.append((cy + q * math.cos(a), cz + q * math.sin(a)))
    return out


def cover(tag, side, y, z, r, x, count, M, windows=6):
    E = M["engine"]
    s = lambda a, b: (side * a, side * b)  # noqa: E731
    start = .35
    plate(f"cover_base_{tag}", lobes(y, z, r * 1.13, count, .10, start), *s(x - .03, x + .006), E, bevel=.002)
    dome = [(-.004, r * 1.03), (.010, r * 1.02), (.018, r * .985), (.024, r * .93), (.027, r * .86), (.027, r * .84), (.020, r * .82), (.020, r * .50), (.028, r * .475), (.032, r * .44), (.0325, r * .40), (.030, r * .385), (.030, 0)]
    spin(f"cover_{tag}", [((side * x, y, z), (side, 0, 0), dome)], E, 44, angle=28)
    bm = bmesh.new()
    for k in range(windows):                             # 丸いふたの中の補強の骨
        a = TAU * k / windows + .2
        c, e = Vector((0, math.cos(a), math.sin(a))), Vector((0, -math.sin(a), math.cos(a)))
        o = Vector((side * x, y, z))
        rows = [[bm.verts.new(o + c * r * q + e * w * i + Vector((side * h, 0, 0))) for i, h in ((-1.5, .018), (-1, .0275), (1, .0275), (1.5, .018))] for q, w in ((.47, .0060), (.86, .0085))]
        for i in range(3):
            bm.faces.new([rows[0][i], rows[0][i + 1], rows[1][i + 1], rows[1][i]])
    finish(f"cover_ribs_{tag}", bm, E, .0010, angle=20)
    side_screws(f"cover_screws_{tag}", [(side * (x + .006), y + r * 1.135 * math.cos(start + TAU * k / count), z + r * 1.135 * math.sin(start + TAU * k / count)) for k in range(count)], .0052, M)


def engine(M):
    E, B, D = M["engine"], M["black"], M["void"]
    plate("case_low", soft([(.175, .300), (.190, .395), (.110, .490), (-.050, .505), (-.150, .470), (-.180, .330), (-.120, .270), (.070, .258)], .03), -.138, .138, B, bevel=.010, segments=3)
    plate("case_split", soft([(.180, .392), (.182, .404), (-.160, .418), (-.162, .406)], .003), -.146, .146, E, bevel=.002)
    plate("cylinder", soft([(.130, .440), (.228, .588), (.080, .650), (-.012, .500)], .015), -.122, .122, B, bevel=.006)
    plate("head", soft([(.215, .575), (.262, .655), (.128, .712), (.082, .640)], .018), -.134, .134, E, bevel=.008, segments=3)
    plate("head_cover", soft([(.252, .650), (.262, .690), (.160, .732), (.135, .702)], .014), -.126, .126, B, bevel=.008, segments=3)
    along, out = Vector((.098, .148)).normalized(), Vector((-.148, .098)).normalized()
    for i in range(8):
        c = Vector((.075, .485)) + along * i * .0145
        p = [c - out * .086, c - out * .086 + along * .0045, c + out * .070 + along * .0045, c + out * .070]
        plate(f"cooling_{i}", [tuple(q) for q in p], -.131, .131, B, bevel=.0012, segments=1)
    cover("l", -1, .068, .362, .075, .142, 7, M)
    cover("r1", 1, -.050, .437, .090, .140, 8, M)
    cover("r2", 1, .080, .358, .064, .140, 6, M)
    spin("oil_cap", [((.146, -.062, .506), (1, 0, 0), [(0, .021), (.014, .021), (.018, .018), (.018, .0)]), ((.160, -.062, .506), (1, 0, 0), [(0, .006), (.010, .006), (.010, 0)])], B, 20)
    # 左: ギアの出口のふた・スターター・始動線
    cap = soft([(-.035, .330), (-.030, .410), (-.062, .452), (-.120, .468), (-.158, .450), (-.158, .345), (-.100, .306), (-.060, .306)], .020)
    plate("gear_cover", cap, -.166, -.132, E, bevel=.008, segments=3)
    plate("gear_cover_step", soft([(-.055, .350), (-.052, .400), (-.080, .430), (-.140, .436), (-.142, .360), (-.095, .328)], .018), -.172, -.160, E, bevel=.005, segments=3)
    side_screws("gear_screws", [(-.166, y, z) for y, z in ((-.045, .402), (-.074, .450), (-.146, .452), (-.150, .352), (-.072, .316))], .0050, M)
    spin("starter", [((-.138, .012, .520), (1, 0, 0), [(0, 0), (0, .022), (.006, .027), (.060, .027), (.066, .024)])], B, 20)
    spin("sensors", [((-.128, -.090, .505), (-1, .1, .4), [(0, .010), (.012, .010), (.012, .007), (.028, .007), (.030, .005), (.030, 0)]), ((.130, .030, .540), (1, .2, .4), [(0, .010), (.012, .010), (.012, .007), (.028, .007), (.028, 0)])], E, 12)
    pipe("coolant", [([(-.128, .175, .350), (-.152, .150, .420), (-.150, .085, .500), (-.128, .045, .560)], .013), ([(-.120, .300, .600), (-.142, .200, .610), (-.140, .120, .600), (-.118, .060, .630)], .014), ([(-.130, -.020, .560), (-.146, -.055, .500), (-.146, -.045, .440)], .009),
                    ([(.120, .300, .600), (.142, .200, .600), (.138, .110, .600), (.118, .050, .620)], .014), ([(.128, .170, .400), (.148, .130, .470), (.142, .070, .530)], .012)], M["hose"], 12, n=7)
    pipe("wires", [([(-.128, -.120, .560), (-.140, -.090, .530), (-.138, -.040, .545), (-.132, .010, .580)], .0045), ([(-.130, -.135, .530), (-.142, -.110, .510), (-.140, -.060, .520), (-.134, -.010, .560)], .0035), ([(-.128, .110, .660), (-.142, .060, .590), (-.140, .020, .560)], .004),
                   ([(.130, -.120, .560), (.142, -.080, .545), (.138, -.010, .560), (.132, .040, .600)], .0045), ([(.130, -.140, .520), (.144, -.150, .480), (.142, -.150, .420), (.144, -.140, .360)], .0045)], M["hose"], 7, n=6)
    clamps = [((-.1505, .100, .482), (0, -.6, .8), .0155), ((-.141, .185, .612), (0, 1, 0), .0165), ((.141, .185, .601), (0, 1, 0), .0165), ((.146, .118, .485), (0, -.6, .8), .0145)]
    spin("hose_clamps", [(p, d, [(-.004, r - .003), (-.004, r), (.004, r), (.004, r - .003)]) for p, d, r in clamps], M["steel"], 16)
    side_screws("case_screws", [(s * .1385, y, z) for s in (1, -1) for y, z in ((.150, .330), (-.158, .400), (-.145, .310), (.012, .480), (-.105, .292))] + [(s * .134, y, z) for s in (1, -1) for y, z in ((.232, .650), (.150, .690), (.112, .655))], .0062, M)
    # 骨組みの窓の奥(吸気の箱)
    plate("airbox", soft([(.250, .690), (.130, .760), (.020, .720), (-.080, .665), (-.080, .600), (.060, .610)], .015), -.128, .128, M["satin"], bevel=.008)
    for s in (1, -1):
        plate(f"airbox_rib_{s}", soft([(.200, .706), (.130, .742), (.040, .708), (.075, .655), (.110, .655)], .010), s * .126, s * .134, B, bevel=.003)
    # ラジエーター: 細かい縦横の羽
    low, high = Vector((0, .402, .330)), Vector((0, .468, .640))
    at = lambda x, t, d=0: low + (high - low) * t + Vector((x * (.142 + .032 * t), d, 0))  # noqa: E731
    shapes.panel("radiator_back", {str(i): tuple(p) for i, p in enumerate((at(-1, 0), at(1, 0), at(1, 1), at(-1, 1)))}, ["0 1 2 3"], D, .012, 0, (1,))
    pipe("radiator_tubes", [([at(-1, t, .006), at(1, t, .006)], .0026) for t in [i / 26 for i in range(27)]], B, 4, n=1)
    pipe("radiator_frame", [([at(s, -.02, .006), at(s, 1.02, .006)], .011) for s in (1, -1)] + [([at(-1, t, .006), at(1, t, .006)], .009) for t in (-.02, 1.02)], M["satin"], 10, n=1)
    exhaust(M)


def ellipse(p, d, w, h, n=28, power=2.6):
    up = Vector((1, 0, 0)).cross(d).normalized()
    up = up if up.z > 0 else -up
    side = d.cross(up).normalized()
    f = lambda v: math.copysign(abs(v) ** (2 / power), v)  # noqa: E731
    return [p + side * w * f(math.cos(TAU * k / n)) + up * h * f(math.sin(TAU * k / n)) for k in range(n)]


def exhaust(M):
    X, B = M["exhaust"], M["satin"]
    rows = []
    for y, zc, w, h in ((-.092, .190, .060, .030), (-.104, .189, .086, .044), (-.130, .190, .100, .052), (-.250, .192, .104, .052), (-.335, .194, .100, .049), (-.366, .196, .086, .040), (-.380, .198, .060, .026)):
        rows.append(ellipse(Vector((.050, y, zc)), Vector((0, -1, 0)), w, h, 32, 3.6))
    loft("collector", rows, X, angle=40)
    pipe("collector_seam", [([p + (p - Vector((.050, -.250, .192))).normalized() * .0006 for p in rows[3]] + [rows[3][0]], .0022)], X, 6, n=1)
    plate("collector_shield", soft([(-.135, .236), (-.140, .246), (-.330, .246), (-.350, .232)], .006), -.030, .130, M["black"], bevel=.003)
    pipe("headers", [([(x0, .205, .400), (x0, .225, .300), (x0 * .6 + .03, .170, .200), (.030 + x0 * .5, .040, .172), (.050 + x0 * .3, -.100, .188)], .018) for x0 in (-.060, .060)], X, 14, n=7)
    pipe("link_pipe", [([(.100, -.270, .205), (.132, -.330, .226), (.150, -.385, .266), (.156, -.430, .302)], .026)], X, 20, n=7)
    a, b = Vector((.156, -.405, .283)), Vector((.176, -.728, .455))
    d = (b - a).normalized()
    p = lambda t: a + (b - a) * t  # noqa: E731
    spin("pipe_band", [(p(.02), d, [(-.007, .0265), (-.007, .0305), (.007, .0305), (.007, .0265)])], M["steel"], 22)
    body = [(.03, .029, .030), (.10, .033, .040), (.22, .038, .052), (.34, .041, .058), (.42, .0425, .060)]
    loft("silencer_front", [ellipse(p(t), d, w, h) for t, w, h in body], B, angle=40)
    loft("silencer", [ellipse(p(t), d, w, h) for t, w, h in ((.42, .0425, .060), (.425, .0445, .062), (.60, .0455, .064), (.80, .0445, .062), (.90, .042, .058), (.905, .040, .056))], X, angle=40)
    for t, w, h in ((.432, .0447, .0622), (.89, .0424, .0586)):
        loft(f"band_{t}", [ellipse(p(t + e), d, w + g, h + g) for e, g in ((-.012, 0), (-.012, .0018), (.012, .0018), (.012, 0))], M["steel"], angle=40)
    tip = [ellipse(p(t), d, w, h) for t, w, h in ((.90, .041, .057), (.97, .038, .052), (1.0, .036, .049))]
    slope = [[q + d * (.022 * (q - p(1)).z / .05) * k for q in row] for row, k in zip(tip, (0, .7, 1))]
    inner = [[p(1) + (q - p(1)) * e - d * g for q in slope[-1]] for e, g in ((.86, 0), (.80, .010), (.62, .012), (.60, .05))]
    loft("silencer_cap", slope + inner[:1], B, cap=False, angle=40)
    loft("silencer_mouth", inner[:3], M["steel"], cap=False, angle=40)
    loft("silencer_deep", inner[2:], M["void"], cap=False)
    up = Vector((1, 0, 0)).cross(d)
    up = up if up.z > 0 else -up
    screws("silencer_screws", [(p(.89) + Vector((.0435, 0, 0)) + up * h, (1, 0, 0)) for h in (-.028, .0, .028)] + [(p(.30) + Vector((.040, 0, 0)), (1, 0, 0))], .0042, M)
    pipe("silencer_hanger", [([p(.36) + Vector((-.035, 0, .030)), (.128, -.480, .420), (.140, -.400, .430)], .007)], M["black"], 8)


def tire(tag, at, r, w, M):
    h, s = w / 2, r - .080
    crown = [(h * math.cos(a), s + .042 + (r - s - .042) * math.sin(a) ** .85) for a in [math.pi / 2 * k / 9 for k in range(1, 10)]]
    half = [(h * .72, s), (h * .90, s + .004), (h * .96, s + .014), (h * .955, s + .018), (h * .99, s + .026), (h, s + .042)] + crown
    lathe(f"tire_{tag}", half + [(-x, q) for x, q in half[-2::-1]], M["rubber"], at, 64, angle=50)
    bm = bmesh.new()
    for k in range(14):
        for sx in (1, -1):
            a = TAU * (k + (.5 if sx < 0 else 0)) / 14
            for t0, t1, a0, bend, wide in ((.08, .62, 0, .24, .012), (.50, .93, -.12, .20, .009)):
                rows = []
                for j in range(9):
                    u = j / 8
                    b = math.pi / 2 * (1 - (t0 + (t1 - t0) * u))
                    q = s + .042 + (r - s - .042) * math.sin(b) ** .85 + .0013
                    aa, e = a + a0 + bend * u ** .8, wide * math.sin(math.pi * (.08 + .84 * u)) ** .6
                    rows.append([bm.verts.new((sx * h * math.cos(b), at.y + q * math.cos(aa + i * e), at.z + q * math.sin(aa + i * e))) for i in (-1, 1)])
                for p, q in zip(rows, rows[1:]):
                    bm.faces.new([p[0], p[1], q[1], q[0]])
    finish(f"tread_{tag}", bm, M["void"])


def wheel(tag, at, r, w, M, spokes, side_x):
    h, s = w / 2, r - .080
    tire(tag, at, r, w, M)
    S = M["wheel"]
    barrel = [(h * .74, s + .001), (h * .86, s + .005), (h * .885, s + .002), (h * .885, s - .006), (h * .84, s - .010), (h * .66, s - .014), (h * .60, s - .024), (h * .25, s - .034), (0, s - .036)]
    lathe(f"rim_{tag}", barrel + [(-x, q) for x, q in barrel[-2::-1]], S, at, 64, angle=35)
    bm = bmesh.new()
    for k in range(spokes):                              # 根元で 1 本、先で 2 本に分かれるスポーク
        base = TAU * k / spokes + .3
        for lean in (1, -1):
            rows = []
            for i in range(9):
                t = i / 8
                q = .038 + (s - .020 - .038) * t
                a = base + lean * (.06 + .235 * t ** 1.1)
                wide = .0165 - .0085 * t + .008 * max(0, t - .80) / .2
                deep = h * (.60 - .18 * math.sin(math.pi * min(1, t * 1.05)) + .06 * t)
                c, e = Vector((0, math.cos(a), math.sin(a))), Vector((0, -math.sin(a), math.cos(a)))
                ring = []
                for j in range(12):
                    g = TAU * j / 12
                    ring.append(bm.verts.new(at + c * q + e * wide * math.copysign(abs(math.cos(g)) ** .75, math.cos(g)) + Vector((deep * math.copysign(abs(math.sin(g)) ** .6, math.sin(g)), 0, 0))))
                rows.append(ring)
            for p, q in zip(rows, rows[1:]):
                for j in range(12):
                    bm.faces.new([p[j], p[(j + 1) % 12], q[(j + 1) % 12], q[j]])
    finish(f"spokes_{tag}", bm, S, angle=50)
    x = side_x - .010
    lathe(f"hub_{tag}", [(-x, .020), (-x, .040), (-x + .008, .044), (-h * .55, .052), (-h * .3, .056), (h * .3, .056), (h * .55, .052), (x - .008, .044), (x, .040), (x, .020)], S, at, 32)
    spin(f"valve_{tag}", [((at.x + .012, at.y + (s - .034) * math.cos(1.2), at.z + (s - .034) * math.sin(1.2)), (.5, -math.cos(1.2), -math.sin(1.2)), [(0, .005), (.012, .004), (.026, .004), (.026, .0055), (.034, .005), (.034, 0)])], M["black"], 8)


def disc(name, at, x, r, M, both=True, n=56):
    y, z = at.y, at.z
    holes = [circle(y, z, r * .735, n)] + [circle(y + r * q * math.cos(a), z + r * q * math.sin(a), .0033, 6) for k in range(36) for q, a in (((.80, .87, .94)[k % 3], TAU * k / 36),)]
    wave = [(y + r * (1 + .010 * math.cos(12 * a)) * math.cos(a), z + r * (1 + .010 * math.cos(12 * a)) * math.sin(a)) for a in [TAU * k / 72 for k in range(72)]]
    plate(name, wave, x - .0023, x + .0023, M["steel"], holes, 0, both)
    star = []
    for k in range(70):
        a = TAU * k / 70
        near = abs((a * 7 / TAU + .5) % 1 - .5) * 2
        q = r * (.44 + .30 * max(0, 1 - (near / .52) ** 3))
        star.append((y + q * math.cos(a), z + q * math.sin(a)))
    plate(f"{name}_carrier", star, x - .0032, x + .0032, M["black"], [circle(y, z, .026, 20)], .0010, both, 1)
    for s in ((1, -1) if both else (1,)):
        spots = [(s * x, y + r * .738 * math.cos(TAU * k / 7), z + r * .738 * math.sin(TAU * k / 7)) for k in range(7)]
        spin(f"{name}_pins_{s}", [(p, (s, 0, 0), [(-.005, .0072), (.005, .0072), (.005, .0040), (.003, .0035), (.003, 0)]) for p in spots], M["steel"], 12)
        side_screws(f"{name}_bolts_{s}", [(s * (x + .003), y + r * .33 * math.cos(TAU * k / 7 + .4), z + r * .33 * math.sin(TAU * k / 7 + .4)) for k in range(7)], .0048, M)


def caliper(name, at, r, a0, a1, x, w, M, sides):
    """円板をはさむブレーキ。a0〜a1 = 円板の上の角度(度)"""
    mid = math.radians((a0 + a1) / 2)
    arc = lambda q, k, n=8: [(at.y + q * math.cos(a), at.z + q * math.sin(a)) for a in [math.radians(a0 + (a1 - a0) * (i / n)) for i in (range(n + 1) if k > 0 else range(n, -1, -1))]]  # noqa: E731
    shape = soft(arc(r * 1.10, 1) + arc(r * .70, -1), .006, 2)
    for s in sides:
        plate(f"{name}_out_{s}", shape, s * (x + .006), s * (x + w), M["caliper"], bevel=.005, segments=3)
        plate(f"{name}_in_{s}", shape, s * (x - .006), s * (x - w * .72), M["caliper"], bevel=.004)
        plate(f"{name}_bridge_{s}", soft(arc(r * 1.12, 1) + arc(r * 1.03, -1), .004, 2), s * (x - .012), s * (x + .014), M["caliper"], bevel=.003)
        plate(f"{name}_pads_{s}", arc(r * 1.00, 1) + arc(r * .76, -1), s * (x - .0055), s * (x + .0055), M["steel"], bevel=0)
        spots = [(s * (x + w), at.y + r * .89 * math.cos(mid + e), at.z + r * .89 * math.sin(mid + e)) for e in (-.30 * (a1 - a0) / 60, .30 * (a1 - a0) / 60)]
        spin(f"{name}_pistons_{s}", [(p, (s, 0, 0), [(-.004, .0195), (.003, .0195), (.0055, .0165), (.0055, .0120), (.0035, .0110), (.0035, 0)]) for p in spots], M["caliper"], 24)
        ends = [(s * (x + w - .001), at.y + r * q * math.cos(math.radians(a)), at.z + r * q * math.sin(math.radians(a))) for q in (1.02, .77) for a in (a0 + (a1 - a0) * .07, a1 - (a1 - a0) * .07)]
        side_screws(f"{name}_screws_{s}", ends, .0050, M)


def wheels(M):
    wheel("f", FRONT, .302, .122, M, 5, .082)
    wheel("r", REAR, .302, .190, M, 5, .105)
    disc("disc_f", FRONT, .078, .156, M)
    disc("disc_r", REAR, .102, .108, M, both=False)
    caliper("caliper_f", FRONT, .156, 143, 205, .078, .038, M, (1, -1))
    caliper("caliper_r", REAR, .108, -70, -12, .102, .024, M, (1,))


def front_end(M):
    B, S = M["black"], M["steel"]
    d = (FORK_B - FORK_A).normalized()
    L = (FORK_B - FORK_A).length
    o = tuple(FORK_A)
    spin("fork_low", [(o, d, [(-.030, 0), (-.030, .020), (-.022, .026), (.050, .0265), (.090, .0255), (.110, .0275), (.128, .0275), (.132, .0225)])], B, 28, True)
    spin("fork_chrome", [(o, d, [(.128, .0205), (L * .335, .0205)])], S, 28, True)
    spin("fork_seal", [(o, d, [(L * .315, .0205), (L * .315, .0265), (L * .322, .0290), (L * .340, .0290), (L * .345, .0275)])], M["rubber"], 28, True)
    spin("fork_up", [(o, d, [(L * .340, .0265), (L * .345, .0285), (L * .385, .0285), (L * .395, .0262), (L * .975, .0262)])], M["forkup"], 28, True)
    spin("fork_caps", [(tuple(fork(.965)), d, [(0, .0262), (.016, .0262), (.019, .024), (.019, .017), (.024, .016), (.024, .008), (.020, .007), (.020, 0)])], M["gold"], 28, True)
    spin("fork_foot", [((.090, FRONT.y, FRONT.z), (1, 0, 0), [(0, .024), (0, .034), (.004, .037), (.044, .037), (.050, .033), (.050, .020), (.046, .018), (.046, 0)])], B, 28, True)
    spin("axle_f", [((.134, FRONT.y, FRONT.z), (1, 0, 0), [(0, .0165), (.008, .0165), (.010, .014), (.010, .008), (.004, .007), (.004, 0)])], S, 24, True)
    spin("axle_f_bar", [((-.095, FRONT.y, FRONT.z), (1, 0, 0), [(0, .012), (.19, .012)])], S, 16)
    side_screws("foot_screws", [(s * .134, .740 + i * .010, .276 - i * .012) for s in (1, -1) for i in (0, 1)], .005, M)
    mount = soft([(.728, .318), (.742, .345), (.672, .388), (.630, .398), (.622, .372), (.665, .345), (.690, .300), (.668, .262), (.625, .242), (.632, .222), (.690, .240), (.735, .270)], .010)
    plate("caliper_mount", mount, .098, .112, B, bevel=.003, both=True)
    # 三つまた(上下)
    turn = Matrix((Vector((1, 0, 0)), Vector((0, d.z, -d.y)), Vector((0, d.y, d.z)))).transposed().to_4x4()
    head = Vector((0, fork(.93).y, fork(.93).z))
    half = [(0, -.066), (.030, -.062), (.060, -.036), (.108, -.040), (.142, -.022), (.146, .010), (.122, .034), (.080, .026), (.046, .018), (.020, .026)]
    shape = soft(half + [(-x, y) for x, y in half[:0:-1]], .014)
    slab("clamp_top", shape, .022, Matrix.Translation(head) @ turn, M["frame"], [circle(s * .112, 0, .0258, 24) for s in (1, -1)] + [soft([(s * .040, -.040), (s * .056, -.020), (s * .046, .004), (s * .030, .004)], .006) for s in (1, -1)], .003)
    low = Vector((0, fork(.70).y, fork(.70).z))
    slab("clamp_low", soft([(-.146, -.030), (.146, -.030), (.146, .030), (.05, .040), (-.05, .040), (-.146, .030)], .02), .030, Matrix.Translation(low) @ turn, B, bevel=.004)
    stem = head + turn.to_3x3() @ Vector((0, -.036, 0))
    spin("stem", [(tuple(stem - d * .170), d, [(0, .026), (.182, .026)])], B, 24)
    spin("stem_nut", [(tuple(stem + d * .010), d, [(0, .024), (.008, .024), (.010, .021), (.018, .020), (.018, .010), (.012, .009), (.012, 0)])], S, 24)
    screws("clamp_screws", [((s * .144, head.y + .012, head.z), (s, 0, 0)) for s in (1, -1)], .005, M)
    handlebar(M, d)


def handlebar(M, d):
    B, S = M["black"], M["steel"]
    a, b = Vector((.112, .449, .905)), Vector((.352, .324, .832))
    e = (b - Vector((.190, .410, .893))).normalized()
    start = b - e * .200
    at = lambda t: tuple(start + e * t)  # noqa: E731
    spin("bar_clamp", [(tuple(fork(.90) - d * .016), d, [(0, .0262), (0, .034), (.003, .036), (.029, .036), (.032, .034), (.032, .0262)])], M["frame"], 28, True)
    pipe("bars", [([a, at(.0), at(.03)], .0135), ([at(.0), at(.19)], .0110)], B, 16, True)
    ribs = [(0, .012), (0, .0225), (.004, .0235), (.007, .0225), (.008, .0172)]
    for i in range(18):
        q = .012 + i * .0060
        ribs += [(q, .0182), (q + .0036, .0182), (q + .0042, .0170), (q + .0056, .0170)]
    ribs += [(.122, .0182), (.126, .0170), (.126, .010)]
    spin("grips", [(at(.074), e, ribs)], M["rubber"], 20, True, 25)
    spin("bar_ends", [(at(.198), e, [(0, .010), (0, .0165), (.004, .0175), (.018, .0165), (.022, .013), (.022, .006), (.018, .005), (.018, 0)])], S, 20, True)
    spin("switch_body", [(at(.030), e, [(0, .012), (0, .019), (.003, .0225), (.018, .0235), (.019, .0225), (.020, .0235), (.036, .0225), (.040, .018), (.040, .012)])], B, 24, True)
    up = Vector((0, 0, 1)) - e * e.z
    up.normalize()
    back = e.cross(up)
    back = back if back.y < 0 else -back
    keys = lambda n, u, v, h, r: [(tuple(Vector(at(u)) + (back * math.cos(v) + up * math.sin(v)) * .020), tuple(back * math.cos(v) + up * math.sin(v)), [(0, r), (h, r), (h + .0012, r * .8), (h + .0012, 0)])]  # noqa: E731
    spin("switches", keys("", .040, .15, .006, .0060) + keys("", .055, .15, .006, .0050) + keys("", .047, .75, .005, .0045), M["engine"], 12, True)
    spin("kill_switch", keys("", .062, .85, .006, .0062), M["redmetal"], 12)
    # レバーと油の入れもの
    pivot = Vector(at(.028)) + Vector((0, .036, .004))
    spin("lever_pivot", [(tuple(pivot - Vector((0, 0, .012))), (0, 0, 1), [(0, 0), (0, .011), (.002, .0125), (.022, .0125), (.024, .011), (.024, 0)])], B, 18, True)
    pipe("lever_arm", [([at(.018), tuple(pivot)], .0110)], B, 12, True)
    pipe("levers", [([tuple(pivot + Vector((.004, .004, -.001))), (.232, .456, .872), (.285, .458, .850), (.330, .432, .832), (.366, .420, .818)], [.0072, .0066, .0060, .0052, .0046])], S, 10, True, 8)
    spin("lever_ends", [((.362, .4215, .8195), (1, -.30, -.36), [(-.006, 0), (-.003, .0058), (.003, .0080), (.009, .0066), (.012, 0)])], S, 12, True)
    r = Vector((.176, .472, .925))
    spin("reservoir", [(tuple(r), (0, 0, 1), [(0, 0), (0, .019), (.003, .021), (.030, .021)])], M["smoke"], 22, True)
    spin("reservoir_cap", [(tuple(r + Vector((0, 0, .030))), (0, 0, 1), [(0, .0225), (.008, .0225), (.011, .020), (.011, 0)])], B, 22, True)
    pipe("reservoir_hose", [([tuple(r), tuple(r + Vector((.004, -.008, -.018))), tuple(pivot)], .0045)], M["hose"], 8, True)
    c = FRONT + Vector((.112, -.150, .055))
    pipe("brake_hose", [([tuple(pivot + Vector((-.010, .006, 0))), (.160, .500, .860), (.140, .520, .760), (.150, .585, .620), (.146, .605, .470), tuple(c)], .0042)], M["hose"], 8, True, 9)
    pipe("cables", [([at(.034), (.170, .470, .870), (.090, .520, .830), (.040, .520, .760)], .0045), ([at(.050), (.180, .455, .850), (.110, .500, .800), (.060, .505, .740)], .0035)], M["hose"], 7, True, 7)
    # メーター: 液晶の板
    m = Matrix.Translation((0, .582, .910)) @ Matrix.Rotation(math.radians(57), 4, "X")
    slab("dash", soft([(-.092, -.040), (.092, -.040), (.100, .030), (.080, .046), (-.080, .046), (-.100, .030)], .012), .022, m, B, bevel=.004, segments=3)
    slab("dash_glass", soft([(-.082, -.032), (.082, -.032), (.088, .028), (.074, .038), (-.074, .038), (-.088, .028)], .008), .004, m @ Matrix.Translation((0, 0, .010)), M["screen"], bevel=.001)


def rear_end(M):
    A, B, S = M["arm"], M["black"], M["steel"]
    arm = soft([(-.205, .362), (-.215, .402), (-.262, .428), (-.330, .458), (-.405, .490), (-.460, .494), (-.540, .470), (-.640, .432), (-.712, .368), (-.800, .336), (-.812, .302), (-.800, .268), (-.735, .262), (-.600, .282), (-.450, .298), (-.330, .312), (-.225, .338)], [.012, .012, .03, .03, .03, .03, .03, .03, .03, .015, .015, .015, .03, .03, .03, .03, .012])
    hole = soft([(-.300, .404), (-.355, .438), (-.425, .452), (-.455, .432), (-.462, .400), (-.442, .376), (-.355, .372)], .014)
    plate("arm_l", arm, -.150, -.114, A, [hole], .009, segments=3)
    plate("arm_r", arm, .112, .134, A, [hole], .007, segments=3)
    plate("arm_l_rib", soft([(-.470, .470), (-.545, .452), (-.660, .408), (-.690, .330), (-.640, .306), (-.490, .318), (-.480, .400)], .018), -.1545, -.146, A, bevel=.004, segments=3)
    pipe("arm_brace", [([(-.132, -.330, .420), (-.132, -.400, .448), (-.132, -.428, .452)], .008), ([(-.132, -.345, .378), (-.132, -.400, .402), (-.132, -.436, .446)], .007)], A, 10)
    plate("arm_cross", soft([(-.225, .345), (-.225, .425), (-.330, .450), (-.395, .425), (-.395, .335), (-.335, .318)], .02), -.120, .120, M["satin"], bevel=.010, segments=3)
    plate("chain_guard", soft([(-.548, .434), (-.700, .426), (-.846, .419), (-.842, .409), (-.700, .409), (-.590, .398)], .008), -.166, -.150, A, bevel=.003)
    spin("arm_pivot", [((.178, -.190, .378), (1, 0, 0), [(0, .024), (.006, .024), (.009, .021), (.009, .016), (.014, .015), (.014, .009), (.009, .008), (.009, 0)])], S, 24, True)
    # 車軸と、鎖の張りを直す金具
    for s, x in ((-1, .150), (1, .134)):
        plate(f"axle_block_{s}", soft([(-.725, .284), (-.725, .322), (-.795, .324), (-.795, .280)], .004), s * (x - .002), s * (x + .008), S, bevel=.0015)
        spin(f"axle_nut_{s}", [((s * (x + .008), REAR.y, REAR.z), (s, 0, 0), [(0, .0185), (.002, .0185), (.002, .016), (.014, .016), (.016, .0145), (.016, .009), (.010, .008), (.010, 0)])], S, 24)
        spin(f"axle_adjust_{s}", [((s * (x - .008), -.806, REAR.z), (0, -1, 0), [(0, .0045), (.014, .0045), (.014, 0)])], S, 8)
    # スプロケット
    y, z = REAR.y, REAR.z
    n = 43
    teeth = [(y + q * math.cos(TAU * (k + e) / n), z + q * math.sin(TAU * (k + e) / n)) for k in range(n) for e, q in ((0, .0895), (.28, .0910), (.42, .0975), (.58, .0975), (.72, .0910))]
    slots = [soft([(y + q * math.cos(a + e), z + q * math.sin(a + e)) for q, e in ((.064, -.14), (.078, -.17), (.078, .17), (.064, .14))], .004, 2) for a in [TAU * k / 12 for k in range(12)]]
    plate("sprocket", teeth, -.1655, -.1595, S, slots + [circle(y, z, .040, 32)], 0)
    plate("sprocket_hub", lobes(y, z, .052, 6, .26, 0, 72), -.172, -.150, M["engine"], [circle(y, z, .022, 24)], .003)
    side_screws("sprocket_screws", [(-.172, y + .0585 * math.cos(TAU * k / 6), z + .0585 * math.sin(TAU * k / 6)) for k in range(6)], .0072, M)
    chain(M)
    # サスペンション
    a, b = Vector((-.005, -.225, .600)), Vector((.0, -.262, .372))
    d = (b - a).normalized()
    u = d.orthogonal().normalized()
    w = d.cross(u)
    pipe("spring", [([a + d * (.03 + .165 * i / 84) + (u * math.cos(TAU * i / 12) + w * math.sin(TAU * i / 12)) * .034 for i in range(85)], .0058)], M["redmetal"], 6, n=1)
    spin("shock", [(tuple(a), d, [(0, .012), (0, .022), (.022, .024), (.024, .040), (.030, .040), (.030, .020), (.190, .020), (.192, .040), (.198, .040), (.200, .016), (.232, .014), (.232, 0)])], B, 22)
    c, e = Vector((-.040, -.268, .538)), Vector((0, -1, .19)).normalized()
    spin("shock_tank", [(tuple(c), e, [(0, 0), (0, .026), (.004, .031), (.020, .032), (.022, .030), (.085, .030), (.087, .0325), (.104, .0325), (.108, .029), (.108, .012), (.104, .010), (.104, 0)])], B, 28)
    spin("shock_band", [(tuple(c + e * .040), e, [(-.006, .0305), (-.006, .0325), (.006, .0325), (.006, .0305)])], S, 28)
    pipe("shock_hose", [([tuple(c), (-.030, -.235, .545), tuple(a)], .006)], M["hose"], 8)
    footrest(M)


def chain(M):
    path, r0, r1 = [], .038, .0935
    c0, c1 = Vector((-.215, .345)), Vector((REAR.y, REAR.z))
    d = c1 - c0
    lean = math.asin((r1 - r0) / d.length)
    base = math.atan2(d.y, d.x)
    up, down = base - math.pi / 2 - lean, base + math.pi / 2 + lean
    on = lambda c, r, a: c + Vector((math.cos(a), math.sin(a))) * r  # noqa: E731
    p, q = on(c0, r0, up), on(c1, r1, up)
    path += [p + (q - p) * i / 60 for i in range(60)]
    turn = (down - up) % TAU
    way = turn if math.cos(up + turn / 2 - base) > 0 else turn - TAU
    path += [on(c1, r1, up + way * i / 60) for i in range(60)]
    p, q = on(c1, r1, down), on(c0, r0, down)
    path += [p + (q - p) * i / 60 for i in range(61)]
    total = sum((b - a).length for a, b in zip(path, path[1:]))
    count = round(total / .0159)
    joints, walk, i = [path[0]], 0.0, 0
    for a, b in zip(path, path[1:]):
        size = (b - a).length
        while len(joints) <= count and walk + size >= len(joints) * total / count - 1e-9:
            joints.append(a + (b - a) * ((len(joints) * total / count - walk) / size))
        walk += size
    bm, pins = bmesh.new(), []
    for i, (a, b) in enumerate(zip(joints, joints[1:])):
        t = (b - a).normalized()
        nrm = Vector((-t.y, t.x))
        for x0, x1 in (((-.1700, -.1685), (-.1565, -.1550)) if i % 2 else ((-.1682, -.1667), (-.1583, -.1568))):
            if shapes.DETAIL < 1:
                ring = [a - t * .0060 + nrm * .0050, (a + b) / 2 + nrm * .0052, b + t * .0060 + nrm * .0050, b + t * .0060 - nrm * .0050, (a + b) / 2 - nrm * .0052, a - t * .0060 - nrm * .0050]
            else:
                ring = [a + (-t * .0066 * math.cos(g) + nrm * .0066 * math.sin(g)) for g in (-1.2, -.45, .45, 1.2)] + [(a + b) / 2 + nrm * .0044] + [b + (t * .0066 * math.cos(g) + nrm * .0066 * math.sin(g)) for g in (1.2, .45, -.45, -1.2)] + [(a + b) / 2 - nrm * .0044]
            v0, v1 = ([bm.verts.new((x, q.x, q.y)) for q in ring] for x in (x0, x1))
            bm.faces.new(v0)
            bm.faces.new(v1)
            for k in range(len(ring)):
                bm.faces.new([v0[k], v0[(k + 1) % len(ring)], v1[(k + 1) % len(ring)], v1[k]])
        pins.append(((-.1712, a.x, a.y), (1, 0, 0), [(0, 0), (0, .0026), (.0174, .0026), (.0174, 0)]))
    finish("chain", bm, M["steel"], smooth=False, weld=False)
    if shapes.DETAIL >= 1:
        spin("chain_pins", pins, M["steel"], 6)


def footrest(M):
    F, B, S = M["frame"], M["black"], M["steel"]
    shape = soft([(-.238, .410), (-.262, .408), (-.300, .378), (-.352, .358), (-.366, .338), (-.350, .318), (-.300, .326), (-.236, .318), (-.226, .336), (-.300, .350), (-.312, .358), (-.242, .392)], .010)
    knurl = [(0, 0), (0, .013), (.010, .013)]
    for i in range(11):
        q = .012 + i * .0068
        knurl += [(q, .0118), (q + .0034, .0118), (q + .0040, .0100), (q + .0062, .0100)]
    knurl += [(.090, .0118), (.094, .0100), (.094, 0)]
    for s in (1, -1):
        plate(f"peg_plate_{s}", shape, s * .158, s * .170, F, [circle(-.348, .338, .006, 12)], .003)
        plate(f"heel_guard_{s}", soft([(-.290, .372), (-.345, .420), (-.372, .418), (-.368, .372), (-.345, .356)], .012), s * .160, s * .1645, B, bevel=.0012)
        side_screws(f"peg_screws_{s}", [(s * .170, -.250, .400), (s * .170, -.236, .327)], .0075, M)
    spin("pegs", [((.168, -.350, .338), (1, -.03, .02), knurl)], S, 14, True, 25)
    pipe("peg_feeler", [([(.254, -.352, .334), (.254, -.352, .312)], .004)], S, 8, True)
    pipe("shift_rod", [([(-.176, -.120, .262), (-.176, -.200, .285), (-.176, -.232, .300)], .0050), ([(-.170, -.086, .490), (-.172, -.092, .380), (-.174, -.098, .262)], .0045)], S, 10)
    pipe("shift_lever", [([(-.172, -.245, .322), (-.180, -.200, .296), (-.186, -.130, .270), (-.186, -.098, .262)], [.0085, .006])], F, 10)
    spin("shift_toe", [((-.180, -.098, .262), (-1, 0, 0), [(0, 0), (0, .0065), (.004, .0095), (.040, .0095), (.043, .008), (.043, 0)])], M["rubber"], 14)
    spin("rod_ends", [((-.168, -.086, .492), (-1, 0, 0), [(0, 0), (0, .009), (.012, .009), (.014, .007), (.014, 0)]), ((-.168, -.098, .262), (-1, 0, 0), [(0, 0), (0, .008), (.012, .008), (.012, 0)])], S, 12)
    pipe("brake_lever", [([(.172, -.335, .330), (.182, -.260, .296), (.190, -.180, .272), (.190, -.150, .272)], [.0085, .006])], F, 10)
    spin("brake_toe", [((.184, -.150, .272), (1, 0, 0), [(0, 0), (0, .0065), (.004, .0095), (.036, .0095), (.039, .008), (.039, 0)])], M["rubber"], 14)
    spin("rear_master", [((.166, -.262, .345), (0, -.35, 1), [(0, 0), (0, .009), (.030, .009), (.032, .012), (.068, .012), (.070, .009), (.070, 0)])], B, 14)
    pipe("stand", [([(-.120, -.075, .245), (-.142, -.110, .205), (-.150, -.200, .186), (-.150, -.330, .184), (-.156, -.352, .188)], .0105)], B, 12)
    spin("stand_pivot", [((-.105, -.075, .245), (-1, 0, 0), [(0, .016), (.022, .016), (.024, .013), (.024, 0)])], F, 16)


def seat(M):
    """ハンドルがわから後ろまで続く、やわらかい座席"""
    from shapes import curve as smooth
    keys = [(-.204, .772, .060, .757, .088), (-.240, .811, .070, .742, .100), (-.300, .808, .084, .722, .114), (-.360, .811, .094, .736, .127), (-.420, .820, .110, .752, .139), (-.480, .838, .128, .768, .150), (-.530, .854, .134, .796, .154), (-.566, .858, .112, .838, .136)]
    first = smooth([k[:3] for k in keys], 4)
    second = smooth([(k[3], k[4], 0) for k in keys], 4)
    rings, line = [], []
    for i, ((y, top, w), (low, lw, _)) in enumerate(zip(first, second)):
        end = min(1, i / 3, (len(first) - 1 - i) / 3)
        h = top - low
        half = curve([(0, top - .004, 0), (w * .50, top - .001, 0), (w * .92, top - .008 - .004 * (1 - end), 0), (lw * .985, top - .30 * h - .010, 0), (lw, low + h * .22, 0), (lw * .97, low, 0)], 3)
        rings.append([(p.x, y, p.y) for p in half] + [(-p.x, y, p.y) for p in half[::-1][:-1]])
        line.append(half[8])
    loft("seat", rings, M["seat"], angle=60)
    mid = range(3, len(first) - 1)
    pipe("seat_seam", [([(s * (line[i].x + .0004), first[i][0], line[i].y + .0008) for i in mid], .0015) for s in (1, -1)], M["seam"], 6, n=2)
    for i in (13, 20):
        pipe(f"seat_cross_{i}", [([(p[0] * 1.0, p[1], p[2] + .0006) for p in (rings[i][-8:] + rings[i][:9])], .0013)], M["seam"], 5, n=1)


def machine(M):
    engine(M)
    wheels(M)
    front_end(M)
    rear_end(M)
    seat(M)
