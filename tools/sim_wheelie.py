"""wheelie.lua の試験(ゲームなし)。後輪で立つ簡単な 2 次元のバイクで、角度が保てるかを見る。lupa の入った Python で"""
import math
import re
from pathlib import Path

import lupa.lua54 as lupa

SOURCE = re.sub(r"`(\w+)`", r"'\1'", (Path(__file__).resolve().parents[1] / "wheelie.lua").read_text(encoding="utf-8"))
G, L, H = 9.81, .71, .58                               # 後輪の接地点から重心まで(前へ・上へ)


def ride(fps, accel, incline=0, seconds=8, inertia=.36, release=None, lift=0):
    lua = lupa.LuaRuntime()
    g = lua.globals()
    lua.execute("""
    pitch, vel, dt, lean, moment = 0, 30, 0, 1, 0
    function GetEntityVelocity() return { x = 0, y = vel * math.cos(hill), z = vel * math.sin(hill) } end
    function GetControlNormal(_, c) return c == 60 and lean or 1 end
    function GetEntitySpeed() return vel end
    function GetEntityRoll() return 0 end
    function IsEntityInAir() return false end
    function GetFrameTime() return dt end
    function GetEntityPitch() return pitch end
    function ApplyForceToEntity(_, _, _, _, f, _, y) moment = moment + f * y end
    function PlayerPedId() return 1 end
    function GetVehiclePedIsIn() return 2 end
    function GetEntityModel() return 'ryukin_n56' end
    function GetPedInVehicleSeat() return 1 end
    function CreateThread(f) co = coroutine.create(f) end
    function Wait() coroutine.yield() end
    function tick() moment = 0 assert(coroutine.resume(co)) return moment end
    """)
    g.dt, g.hill = 1 / fps, math.radians(incline)
    lua.execute(SOURCE)
    a, w, out = 0.0, 0.0, []                            # 地面からの角度・角速度
    total = inertia + L * L + H * H
    for k in range(int(seconds * fps)):
        g.pitch = math.degrees(a) + incline
        if release and k / fps > release:
            g.lean = 0
        m = g.tick()
        for _ in range(8):
            front, top = L * math.cos(a) - H * math.sin(a), H * math.cos(a) + L * math.sin(a)
            w += (m + lift + accel(k / fps) * top - G * front) / total / fps / 8
            a += w / fps / 8
            if a < 0:
                a, w = 0.0, max(0.0, w)
        out.append(math.degrees(a))
    return out


if __name__ == "__main__":
    fine = True
    cases = {"1 速の強い加速 9": lambda t: 9, "3 速 4": lambda t: 4, "最高速で加速なし 0": lambda t: 0, "変速で 9 → 0 → 5": lambda t: 9 if t < 3 else 0 if t < 3.3 else 5}
    for name, accel in cases.items():
        for fps in (30, 60, 144):
            for incline in (0, 8):
                for inertia, lift in ((.25, 0), (.36, 0), (.6, 0), (.36, 4), (.36, 8)):
                    r = ride(fps, accel, incline, inertia=inertia, lift=lift)
                    tail = r[-2 * fps:]
                    ok = max(r) < 48 and 24 < min(tail) and max(tail) < 36
                    fine &= ok
                    if (fps == 60 and incline == 0 and inertia == .36) or not ok:
                        print("OK" if ok else "NG", name, f"{fps} fps 坂 {incline} 慣性 {inertia} ゲームの力 {lift}: 最大 {max(r):.0f}・最後の 2 秒 {min(tail):.0f}〜{max(tail):.0f} 度")
    r = ride(60, lambda t: 2, release=4)
    print("操作をやめる → 前輪が下りる:", f"{r[-1]:.0f} 度")
    assert fine and r[-1] < 1
