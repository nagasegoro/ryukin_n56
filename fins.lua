-- 乗ると顔の溝が光る。夜にライトをつけると白いひれが開き、走ると泳ぎ、ハイビームで上の先が伸びる。ライトを消すか、降りるか、朝になると閉じて消える。どの画面でも自分の側だけに作る(ネットワークには載せない)
local NIGHT_FROM, NIGHT_TO = 20, 6                     -- ひれが出る時刻(20 時から朝 6 時まで)
local MODEL, FINS, SLASH, DICT = `ryukin_n56`, `ryukin_n56_fins`, `ryukin_n56_slash`, 'ryukin_n56@fins4'
local DISTANCE = 200.0
local OPEN_MS, CLOSE_MS = 1150, 760
local SWIM = {                                         -- 速さ(m/s)がこれを超えたら次の動きへ
    { clip = 'idle', up = 2.0, down = 0.0, rate = function() return 1.0 end },
    { clip = 'swim', up = 24.0, down = 1.0, rate = function(v) return 0.75 + v * 0.03 end },
    { clip = 'fast', up = 1000.0, down = 20.0, rate = function(v) return math.min(1.7, 0.6 + v * 0.02) end },
}
local fins, lights = {}, {}

local function night()
    local h = GetClockHours()
    if NIGHT_FROM > NIGHT_TO then return h >= NIGHT_FROM or h < NIGHT_TO end
    return h >= NIGHT_FROM and h < NIGHT_TO
end

local function beams(veh)
    local _, low, high = GetVehicleLightsState(veh)
    high = high == 1 or high == true
    return high or low == 1 or low == true, high
end

local function attach(model, veh)
    local obj = CreateObjectNoOffset(model, GetEntityCoords(veh), false, false, false)
    if obj == 0 then return end
    SetEntityCollision(obj, false, false)
    AttachEntityToEntity(obj, veh, 0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, false, false, false, false, 2, true)
    return obj
end

local function shine(veh, on)
    if lights[veh] and not DoesEntityExist(lights[veh]) then lights[veh] = nil end
    if on and not lights[veh] then
        lights[veh] = attach(SLASH, veh)
    elseif not on and lights[veh] then
        DeleteEntity(lights[veh])
        lights[veh] = nil
    end
end

local function play(fin, clip, blend, loop)
    PlayEntityAnim(fin.obj, clip, DICT, blend, loop, true, false, 0.0, 0)
    fin.clip = clip
end

local function remove(veh)
    if DoesEntityExist(fins[veh].obj) then DeleteEntity(fins[veh].obj) end
    fins[veh] = nil
end

local function open(veh)
    local obj = attach(FINS, veh)
    if not obj then return end
    fins[veh] = { obj = obj, step = 1, untilTime = GetGameTimer() + OPEN_MS }
    play(fins[veh], 'open', 1000.0, false)
end

local function swim(veh, fin, long)
    local speed = GetEntitySpeed(veh)
    if speed > SWIM[fin.step].up then fin.step = fin.step + 1 elseif speed < SWIM[fin.step].down then fin.step = fin.step - 1 end
    local step = SWIM[fin.step]
    local clip = long and step.clip .. '_long' or step.clip
    if fin.clip ~= clip then
        local phase = fin.swim == step.clip and GetEntityAnimCurrentTime(fin.obj, DICT, fin.clip)
        play(fin, clip, 3.0, true)
        if phase then SetEntityAnimCurrentTime(fin.obj, DICT, clip, phase) end
        fin.swim = step.clip
    end
    SetEntityAnimSpeed(fin.obj, DICT, clip, step.rate(speed))
end

local function update(veh)
    local fin, ridden = fins[veh], not IsVehicleSeatFree(veh, -1) and not IsEntityDead(veh)
    local on, high = beams(veh)
    local spread = ridden and on and night()
    shine(veh, ridden or fin ~= nil)
    if fin and not DoesEntityExist(fin.obj) then fins[veh], fin = nil, nil end
    if not fin then
        if spread then open(veh) end
        return
    end
    local now = GetGameTimer()
    if spread then
        if fin.closing then
            fin.closing, fin.swim, fin.untilTime = nil, nil, now + OPEN_MS
            play(fin, 'open', 8.0, false)
        elseif now >= fin.untilTime then
            swim(veh, fin, high)
        end
    elseif not fin.closing then
        fin.closing, fin.untilTime = true, now + CLOSE_MS
        play(fin, 'close', 8.0, false)
    elseif now >= fin.untilTime then
        remove(veh)
    end
end

local function ready()
    if HasModelLoaded(FINS) and HasModelLoaded(SLASH) and HasAnimDictLoaded(DICT) then return true end
    RequestModel(FINS)
    RequestModel(SLASH)
    RequestAnimDict(DICT)
    return false
end

CreateThread(function()
    while true do
        local eye, seen = GetFinalRenderedCamCoord(), {}
        for _, veh in ipairs(GetGamePool('CVehicle')) do
            if GetEntityModel(veh) == MODEL and #(GetEntityCoords(veh) - eye) < DISTANCE and ready() then
                seen[veh] = true
                update(veh)
            end
        end
        for veh in pairs(fins) do
            if not seen[veh] then remove(veh) end
        end
        for veh in pairs(lights) do
            if not seen[veh] then shine(veh, false) end
        end
        Wait(next(fins) and 30 or next(seen) and 100 or 400)
    end
end)

AddEventHandler('onResourceStop', function(name)
    if name ~= GetCurrentResourceName() then return end
    for veh in pairs(fins) do remove(veh) end
    for veh in pairs(lights) do shine(veh, false) end
end)
