fx_version 'cerulean'
game 'gta5'
lua54 'yes'

name 'ryukin_n56'
author 'N.GORO & Claude'
description 'Ryukin N56 - a faceted goldfish bike that spreads glowing fins when you ride it. / 乗ると光るひれが開く、多角形のスポーツバイク。'
version '0.1.0'
license 'MIT'

files {
    'data/vehicles.meta',
    'data/handling.meta',
    'data/carvariations.meta',
}

data_file 'HANDLING_FILE'          'data/handling.meta'
data_file 'VEHICLE_METADATA_FILE'  'data/vehicles.meta'
data_file 'VEHICLE_VARIATION_FILE' 'data/carvariations.meta'
data_file 'DLC_ITYP_REQUEST'       'stream/ryukin_n56.ytyp'

client_scripts { 'client.lua', 'fins.lua', 'wheelie.lua' }
