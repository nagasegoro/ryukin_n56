-- Optional (Qbox): add this entry to qbx_core/shared/vehicles.lua, inside the returned table.
-- It removes the harmless server warning "No vehicle type found for model: ryukin_n56" when the bike is
-- spawned with /car, and lets shops / garages know the bike. Change `price` and `category` as you like.
-- 任意(Qbox): qbx_core/shared/vehicles.lua の、返している table の中に足します。
-- /car ryukin_n56 のときの、サーバーの警告(害はない)が出なくなり、ショップ・ガレージが、このバイクを知ることができます。

    ryukin_n56 = {
        name = 'Ryukin N56',
        brand = 'N.GORO',
        model = 'ryukin_n56',
        price = 32000,
        category = 'motorcycles',
        type = 'bike',
        hash = `ryukin_n56`,
    },
