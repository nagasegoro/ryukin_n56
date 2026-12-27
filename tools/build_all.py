"""絵 → 車体 → ひれ → stream/。python -X utf8 tools/build_all.py
要るもの: Blender 4.2 + Sollumz 2.9.x・Pillow・numpy・CodeWalker.Core で作った xml2bin 変換ツール(同梱していない)。
環境変数: RYUKIN_BLENDER / RYUKIN_XML2BIN"""
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WORK, STREAM, NAME = ROOT / "work" / "build", Path(os.environ.get("RYUKIN_STREAM", ROOT / "stream")), "ryukin_n56"
FINS, SLASH, MOTION = f"{NAME}_fins", f"{NAME}_slash", f"{NAME}@fins4"
TEXTURES = [f"{NAME}_{k}" for k in ("parts", "metal", "lights", "glass", "line", "glow")]
BLENDER, EXE = os.environ.get("RYUKIN_BLENDER", "blender"), os.environ.get("RYUKIN_XML2BIN")
if not EXE:
    sys.exit("RYUKIN_XML2BIN を設定してください / set RYUKIN_XML2BIN")


def run(*cmd):
    if subprocess.run([str(c) for c in cmd]).returncode:
        sys.exit(f"失敗 / failed: {cmd[:6]}")


def texture(name):
    dds = (WORK / f"{name}.dds").read_bytes()
    size, mips = int.from_bytes(dds[12:16], "little"), int.from_bytes(dds[28:32], "little")
    shutil.copyfile(WORK / f"{name}.dds", WORK / NAME / f"{name}.dds")
    return (f'<Item><Name>{name}</Name><Unk32 value="128" /><Usage>DIFFUSE</Usage><UsageFlags>X32, X64, X128, UNK24</UsageFlags><ExtraFlags value="0" />'
            f'<Width value="{size}" /><Height value="{size}" /><MipLevels value="{mips}" /><Format>D3DFMT_A8R8G8B8</Format><FileName>{name}.dds</FileName></Item>')


(WORK / NAME).mkdir(parents=True, exist_ok=True)
run(sys.executable, "-X", "utf8", ROOT / "tools/make_texture.py", WORK)
for script in ("build_bike.py", "build_fins.py"):
    run(BLENDER, "-b", "--python-exit-code", "1", "-P", ROOT / "tools" / script, "--", WORK)
(WORK / f"{NAME}.ytd.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<TextureDictionary>\n' + "\n".join(map(texture, TEXTURES)) + "\n</TextureDictionary>\n", encoding="utf-8")


def archetype(name, flags, clips, low, high):
    corner = lambda tag, p: f'<{tag} x="{p[0]:g}" y="{p[1]:g}" z="{p[2]:g}" />'  # noqa: E731
    return (f'<Item type="CBaseArchetypeDef"><lodDist value="200" /><flags value="{flags}" /><specialAttribute value="0" />{corner("bbMin", low)}{corner("bbMax", high)}'
            f'{corner("bsCentre", [(a + b) / 2 for a, b in zip(low, high)])}<bsRadius value="{sum((b - a) ** 2 for a, b in zip(low, high)) ** .5 / 2:.3f}" /><hdTextureDist value="30" />'
            f'<name>{name}</name><textureDictionary>{NAME}</textureDictionary>{f"<clipDictionary>{clips}</clipDictionary>" if clips else "<clipDictionary />"}<drawableDictionary /><physicsDictionary />'
            f'<assetType>ASSET_TYPE_DRAWABLE</assetType><assetName>{name}</assetName><extensions /></Item>')


(WORK / f"{NAME}.ytyp.xml").write_text(f'''<?xml version="1.0" encoding="UTF-8"?>
<CMapTypes><extensions /><archetypes>{archetype(FINS, 512, MOTION, (-1.5, -3, -.6), (1.5, 1, 1.7))}{archetype(SLASH, 32, None, (-.4, .3, 0), (.1, 1.1, .9))}</archetypes><name>{NAME}</name><dependencies /><compositeEntityTypes /></CMapTypes>
''', encoding="utf-8")
STREAM.mkdir(exist_ok=True)
for f in (f"{NAME}.yft", f"{NAME}.ytd", f"{NAME}.ytyp", f"{FINS}.ydr", f"{SLASH}.ydr", f"{MOTION}.ycd"):
    run(EXE, "xml2bin", WORK / f"{f}.xml", STREAM / f)
print("OK", {p.name: p.stat().st_size for p in STREAM.iterdir()})
