"""ひれの動き。点ごとの骨を動かす。t = 1 周期の中の時間(0〜1)・o = 開きぐあい(0〜1)"""
import math

import fins

FPS, W = 30, 2 * math.pi
# 名前_long = ハイビーム用(上の先が長い)。名前: (長さ・秒, 尾のくねりの幅, 横びれの角度, 尾を後ろへ流す量, 開きの始まり, 開きの終わり, 泳ぐ回数)
CLIPS = {"open": (1.2, .10, .16, 0, 0, 1, 0), "idle": (4.0, .10, .16, 0, 1, 1, 1), "swim": (2.4, .17, .28, .06, 1, 1, 1),
         "fast": (1.6, .13, .14, .16, 1, 1, 1), "close": (.8, .10, .16, 0, 1, 0, 0)}
CLIPS |= {f"{k}_long": CLIPS[k] for k in ("idle", "swim", "fast")}
POINTS = [(f"tail_{'r' if s > 0 else 'l'}_{k}", s * p[0], p[1], p[2]) for s in (1, -1) for k, p in fins.TAIL.items()]
POINTS += [(f"side_{'r' if s > 0 else 'l'}_{k}", s * p[0], p[1], p[2]) for s in (1, -1) for k, p in fins.SIDE.items()]


def reach(name, x, y, z):
    fin, _, key = name.split("_")
    dx, dy, dz = fins.LONG[fin].get(key, (0, 0, 0))
    return name, x + (dx if x > 0 else -dx), y + dy, z + dz


def ease(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def spring(t):
    """少し行きすぎて戻る開き方"""
    t = min(1.0, max(0.0, t))
    return 1 - (1 - t) ** 2 * (1 - 1.9 * t) if t < 1 else 1.0


def move(name, x, y, z, t, o, tail, side, stream):
    if name.startswith("tail"):
        d = max(0.0, -.735 - y)
        e = spring(o * 1.55 - .55 * d / 1.12)
        near = min(1.0, d / .25)
        w = math.sin(W * t - 2.6 * d)
        x2 = x * (1 - stream * near) + tail * (min(d, 1.115) / .8) ** 1.3 * w
        z2 = z + (.828 - z) * stream * .6 * near + .030 * near * math.sin(W * t - 3.2 * d + (1.2 if x > 0 else 0))
        y2 = y - stream * .25 * d
        return .35 * x + (x2 - .35 * x) * e, -.700 + (y2 + .700) * e, .828 + (z2 - .828) * e
    s, out, back = (1 if x > 0 else -1), abs(x) - .235, .570 - y          # 横びれ: 根元を軸に、外へ・後ろへあおぐ
    r = math.hypot(out, back)
    e = spring(o * 1.35 - .35 * r / .92)
    k = .10 + .90 * e
    a = side * math.sin(W * t - 2.2 * r + 2.5 * (z - .6)) * min(1.0, r / .2) - 1.4 * stream - .75 * (1 - e)
    return s * (.235 - .07 * (1 - e) + k * (out * math.cos(a) + back * math.sin(a))), .570 - k * (back * math.cos(a) - out * math.sin(a)), .645 + (z - .645) * k


def frames(clip):
    """コマごとの、点の位置"""
    length, tail, side, stream, o0, o1, turns = CLIPS[clip]
    n, out = round(length * FPS), []
    points = [reach(*p) for p in POINTS] if clip.endswith("_long") else POINTS
    for k in range(n + 1):
        u = k / n
        grow = u if turns else ease(u)
        o = o0 + (o1 - o0) * grow
        out.append([move(name, x, y, z, u * turns, o, tail, side, stream) for name, x, y, z in points])
    return out
