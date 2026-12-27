-- 開発用の記録。乗っている間、数値を dev_tools に送る(配布には入れない)
local lines, top, up = {}, 0.0, 0.0
CreateThread(function()
    while true do
        local veh = GetVehiclePedIsIn(PlayerPedId(), false)
        if veh ~= 0 and GetEntityModel(veh) == `ryukin_n56` then
            top, up = math.max(top, GetEntitySpeed(veh) * 3.6), math.max(up, GetEntityPitch(veh))
            Wait(50)
        else
            Wait(500)
        end
    end
end)
CreateThread(function()
    while true do
        Wait(1000)
        local ped = PlayerPedId()
        local veh = GetVehiclePedIsIn(ped, false)
        if veh ~= 0 and GetEntityModel(veh) == `ryukin_n56` then
            local rot, fin = GetEntityRotation(veh, 2), GetClosestObjectOfType(GetEntityCoords(veh), 3.0, `ryukin_n56_fins`, false, false, false)
            local off = function(bone) local p = GetOffsetFromEntityGivenWorldCoords(veh, GetPedBoneCoords(ped, bone, 0.0, 0.0, 0.0)) return ('%.2f,%.2f,%.2f'):format(p.x, p.y, p.z) end
            local _, low, high = GetVehicleLightsState(veh)
            local playing = 'none'
            for _, c in ipairs({ 'open', 'idle', 'swim', 'fast', 'close', 'idle_long', 'swim_long', 'fast_long' }) do if fin ~= 0 and IsEntityPlayingAnim(fin, 'ryukin_n56@fins4', c, 3) then playing = c end end
            lines[#lines + 1] = ('t=%d low=%s high=%s clock=%d top=%.0f up=%.0f eng=%d turbo=%s gear=%d back=%.1f km/h=%.0f pitch=%.1f roll=%.1f h=%.2f fin=%s/%s pelvis=%s handL=%s handR=%s footL=%s footR=%s head=%s seats=%d'):format(GetGameTimer() // 1000, tostring(low), tostring(high), GetClockHours(), top, up, GetVehicleMod(veh, 11), tostring(IsToggleModOn(veh, 18)), GetVehicleCurrentGear(veh), GetControlNormal(0, 60), GetEntitySpeed(veh) * 3.6, rot.x, rot.y, GetEntityHeightAboveGround(veh), fin, playing,
                off(11816), off(18905), off(57005), off(14201), off(52301), off(31086), GetVehicleModelNumberOfSeats(GetEntityModel(veh)))
            if #lines > 120 then table.remove(lines, 1) end
            if #lines % 3 == 0 or #lines == 120 then TriggerServerEvent('dev_tools:report', 'autotest', table.concat(lines, '\n')) end
        end
    end
end)
