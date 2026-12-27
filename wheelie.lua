-- 体を後ろへ倒す操作とアクセルを続けている間、前輪を上げた角度を保つ
local MODEL = `ryukin_n56`
local ANGLE = 30.0                                     -- 保つ角度(度)
local LEAN, THROTTLE = 60, 71
local ARM = 0.7
local hold

-- 前を押し上げる強さ(m/s^2)。err・rate はラジアン
local function push(state, err, rate, dt)
    state.sum = math.max(-10.0, math.min(8.0, state.sum + err * 40.0 * dt))
    return math.max(-18.0, math.min(14.0, 1.0 + state.sum + err * 45.0 - rate * 13.0))
end

-- 進んでいる向きの坂の角度(度)
local function slope(veh)
    local v = GetEntityVelocity(veh)
    local flat = math.sqrt(v.x * v.x + v.y * v.y)
    return flat > 3.0 and math.deg(math.atan(v.z, flat)) or 0.0
end

local function wanted(veh)
    return GetControlNormal(0, LEAN) > 0.5 and GetControlNormal(0, THROTTLE) > 0.2 and GetEntitySpeed(veh) > 4.0
        and math.abs(GetEntityRoll(veh)) < 40.0 and not IsEntityInAir(veh)
end

local function step(veh)
    if not wanted(veh) then hold = nil return end
    local dt, pitch = math.max(GetFrameTime(), 0.001), GetEntityPitch(veh)
    if not hold or hold.veh ~= veh then hold = { veh = veh, sum = 0.0, goal = pitch, last = pitch, rate = 0.0 } end
    hold.goal = math.min(ANGLE + slope(veh), hold.goal + 60.0 * dt)
    hold.rate = hold.rate + (math.rad(pitch - hold.last) / dt - hold.rate) * math.min(1.0, dt * 25.0)
    hold.last = pitch
    local f = push(hold, math.rad(hold.goal - pitch), hold.rate, dt)
    ApplyForceToEntity(veh, 0, 0.0, 0.0, f, 0.0, ARM, 0.0, 0, true, true, true, false, true)
    ApplyForceToEntity(veh, 0, 0.0, 0.0, -f, 0.0, -ARM, 0.0, 0, true, true, true, false, true)
end

CreateThread(function()
    while true do
        local ped = PlayerPedId()
        local veh = GetVehiclePedIsIn(ped, false)
        if veh ~= 0 and GetEntityModel(veh) == MODEL and GetPedInVehicleSeat(veh, -1) == ped then
            step(veh)
            Wait(0)
        else
            hold = nil
            Wait(500)
        end
    end
end)
