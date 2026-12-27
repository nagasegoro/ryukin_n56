"""fins.lua の流れの試験(ゲームなし)。lupa の入った Python で: python -X utf8 tools/sim_fins.py"""
import re
from pathlib import Path

import lupa.lua54 as lupa

ROOT = Path(__file__).resolve().parents[1]
lua = lupa.LuaRuntime()
g = lua.globals()
lua.execute(r"""
low, high, phases = 0, 0, 0
now, hour, driver, objs, serial, clips = 0, 12, false, {}, 100, {}
local V = setmetatable({}, { __sub = function() return setmetatable({}, { __len = function() return 5 end }) end })
veh_here = true
function hash(n) return n end
function GetGameTimer() return now end
function GetClockHours() return hour end
function GetFinalRenderedCamCoord() return V end
function GetEntityCoords() return V end
function GetGamePool() return veh_here and { 1 } or {} end
function GetEntityModel() return 'ryukin_n56' end
function GetVehicleLightsState() return true, low, high end
function GetEntityAnimCurrentTime() return .4 end
function SetEntityAnimCurrentTime(_, _, _, t) assert(t == .4); phases = phases + 1 end
function GetEntitySpeed() return 10 end
function IsVehicleSeatFree() return not driver end
function IsEntityDead() return false end
function HasModelLoaded() return true end
function HasAnimDictLoaded() return true end
function CreateObjectNoOffset(m) serial = serial + 1; objs[serial] = m; return serial end
function SetEntityCollision() end
function AttachEntityToEntity() end
function DoesEntityExist(o) return objs[o] ~= nil end
function DeleteEntity(o) objs[o] = nil end
function PlayEntityAnim(o, c) clips[#clips + 1] = c end
function SetEntityAnimSpeed() end
function AddEventHandler(_, f) stop = f end
function GetCurrentResourceName() return 'x' end
function CreateThread(f) co = coroutine.create(f) end
function Wait(ms) coroutine.yield(ms) end
function run(ms) local goal = now + ms; while now < goal do local ok, w = coroutine.resume(co); assert(ok, w); now = now + w end end
function count(m) local n = 0; for _, k in pairs(objs) do if k == m then n = n + 1 end end return n end
""")
lua.execute(re.sub(r"`(\w+)`", r"'\1'", (ROOT / "fins.lua").read_text(encoding="utf-8")))


def check(what, fins, slash):
    got = g.count("ryukin_n56_fins"), g.count("ryukin_n56_slash")
    assert got == (fins, slash), (what, got)
    print("OK", what)


def playing(clip):
    got = g.clips[len(list(g.clips))]
    assert got == clip, (clip, got)
    print("OK 動き =", clip)


def step(ms, **state):
    for k, v in state.items():
        g[k] = v
    g.run(ms)


step(2000); check("昼・降りている: 何も出ない", 0, 0)
step(2000, driver=True); check("昼・乗る: 溝の光だけ", 0, 1)
step(3000, hour=19); check("19 時: まだ出ない", 0, 1)
step(3000, hour=20); check("20 時・ライトなし: まだ出ない", 0, 1)
step(3000, low=1); check("20 時・ライトをつける: ひれが開く", 1, 1); playing("swim")
step(1000, high=1); check("ハイビーム: 出たまま", 1, 1); playing("swim_long")
step(1000, high=0); playing("swim")
assert g.phases == 2, "動きの途中の位置を引き継ぐ"
step(3000, low=0); check("ライトを消す: ひれだけ消える", 0, 1)
step(3000, high=1); check("ハイビームだけの合図でも開く", 1, 1); playing("swim_long")
step(1000, low=1, high=0)
step(3000, hour=0); check("0 時: 出たまま", 1, 1)
step(3000, hour=5); check("5 時: 出たまま", 1, 1)
step(300, hour=6); check("6 時: 閉じている途中", 1, 1)
step(2000); check("6 時: ひれだけ消える", 0, 1)
step(2000, driver=False); check("昼・降りる: 光も消える", 0, 0)
step(3000, hour=22, driver=True); check("夜・乗る: 両方", 1, 1)
step(300, driver=False); check("夜・降りた直後: 閉じている途中", 1, 1)
step(200, driver=True); step(3000); check("途中で乗り直す: 開き直す", 1, 1)
step(3000, driver=False); check("夜・降りる: 両方消える", 0, 0)
step(3000, driver=True); step(1000, veh_here=False); check("車を消す: 残らない", 0, 0)
step(3000, veh_here=True); g.stop("x"); check("リソース停止: 残らない", 0, 0)
