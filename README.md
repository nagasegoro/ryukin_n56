# ryukin_n56 (Ryukin N56)

A **black, faceted sport bike that grows glowing goldfish fins at night**, for FiveM. *Ryukin* is a Japanese goldfish with a long, flowing tail. Switch on the headlight after dark and white fins made only of light lines open at the sides and the tail, and swim as you go.

> **Status: first version (v0.1.0).** The author tested it in the game on one client. Not tested yet: the fins as seen by other players, engine upgrades, repainting, shops and garages, frameworks other than Qbox.

No dependencies: it does not use any framework.

## Setup
1. Put the folder in `resources/`, **named `ryukin_n56`**, and add `ensure ryukin_n56` to `server.cfg`.
2. Spawn it by its model name `ryukin_n56` (for example `/car ryukin_n56` on Qbox as an admin, or `CreateVehicle` from a script).
3. **Qbox (optional):** to let shops / garages know it, paste the entry from `install/qbx_core_vehicles.lua` into `qbx_core/shared/vehicles.lua`.

## What it does

| | Slit light in the face | Fins |
|---|---|---|
| Riding by day, or at night with the lights off | on | hidden |
| Riding at night with the lights on | on | open and swimming |
| Riding at night on high beam | on | open, with longer upper tips |
| Nobody riding | off | folded away |

The headlight key is the game's own (H by default).

- Night is 20:00 to 6:00 on the game clock. Change `NIGHT_FROM` and `NIGHT_TO` at the top of `fins.lua`; for fins all day, use `0` and `24`.
- **Wheelie:** hold the throttle and lean back (Left Ctrl by default). The front wheel stays up for as long as you hold both. The angle is `ANGLE` at the top of `wheelie.lua`.
- **Speed:** the author measured 294 km/h without upgrades, during a wheelie in fifth gear. It uses the game's default mod kit, so an ordinary customs shop should be able to fit engine and turbo upgrades.
- One seat. It drives and takes damage like an ordinary motorbike. The bodywork uses the game's paint, so it should take new colours.

## Known issues
- **Do not restart this resource while one of these bikes is spawned: players' games can crash.** Delete the bikes first.

## Rebuilding the model (optional)
The built files are already in `stream/`, so this is only for changing them. You need Blender 4.2 + Sollumz 2.9.x, Python with Pillow and numpy, and a command-line `xml2bin` converter built on CodeWalker.Core (not included).
- Set `RYUKIN_BLENDER` and `RYUKIN_XML2BIN`, then `python -X utf8 tools/build_all.py`.
- Bodywork and lights: `tools/bike_model.py`. Engine, wheels and other machinery: `tools/parts.py`. Colours: `tools/make_texture.py`.
- Fins: shape in `tools/fins.py`, movement in `tools/fin_motion.py`. If you change them, also rename the `.ycd` dictionary (in `fins.lua`, `tools/build_fins.py` and `tools/build_all.py`); otherwise connected players keep the old movement.
- `tools/render_game.py` draws the built model; `tools/sim_fins.py` and `tools/sim_wheelie.py` test the scripts without the game (they need the Python package `lupa`); `tools/make_release.py` builds the release zip.
- `dev/` holds a debug logger. It is not loaded.

## License
MIT (see `LICENSE`). Copyright (c) 2026 N.GORO & Claude.

The model, textures, animations and scripts were made for this resource. The handling numbers started from those of a sport bike in the game. The riding pose and engine sound are the game's own and are only referenced, not included.
