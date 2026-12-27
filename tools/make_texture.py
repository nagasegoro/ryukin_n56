"""色のマスを並べた小さい絵(64x64・無圧縮)。python -X utf8 tools/make_texture.py <出力フォルダ>"""
import struct
import sys
from pathlib import Path

NAME, CELL = "ryukin_n56", 16
PARTS = ["void", "rubber", "seat", "satin", "hose", "black", "seam", "gloss", "smoke", "screen", "lens"]
METAL = ["steel", "exhaust", "frame", "wheel", "caliper", "engine", "gold", "redmetal", "arm", "forkup"]
LIGHTS = ["lamp", "red"]
COLORS = {"void": (6, 6, 7), "rubber": (22, 22, 23), "seat": (30, 30, 31), "satin": (32, 33, 36), "hose": (20, 20, 20), "black": (26, 26, 28), "seam": (62, 63, 66), "gloss": (12, 12, 14), "smoke": (70, 62, 50), "screen": (10, 16, 20), "lens": (170, 178, 186),
          "steel": (172, 174, 178), "exhaust": (150, 144, 134), "frame": (62, 64, 68), "wheel": (38, 39, 41), "caliper": (108, 111, 116), "engine": (74, 76, 80), "gold": (150, 122, 70), "redmetal": (150, 28, 22), "arm": (50, 52, 56), "forkup": (36, 36, 38),
          "lamp": (255, 248, 235), "red": (215, 8, 10)}
SHEETS = {f"{NAME}_parts": PARTS, f"{NAME}_metal": METAL, f"{NAME}_lights": LIGHTS}
PLAIN = {f"{NAME}_glass": (40, 48, 56, 110), f"{NAME}_line": (255, 255, 255, 255), f"{NAME}_glow": (255, 248, 235, 255)}


def cell(key):
    """色の名前 → (絵, UV)"""
    for sheet, keys in SHEETS.items():
        if key in keys:
            i = keys.index(key)
            return sheet, ((i % 4 + .5) / 4, 1 - (i // 4 + .5) / 4)
    raise KeyError(key)


def write(path, image):
    from PIL import Image
    levels = [image]
    while levels[-1].width > 4:
        w = levels[-1].width // 2
        levels.append(levels[-1].resize((w, w), Image.BOX))
    body = b""
    for lv in levels:
        r, g, b, a = lv.split()
        body += Image.merge("RGBA", (b, g, r, a)).tobytes()
    w = image.width
    head = b"DDS " + struct.pack("<7I", 124, 0x2100F, w, w, w * 4, 0, len(levels)) + bytes(44)
    head += struct.pack("<II4sIIIII", 32, 0x41, bytes(4), 32, 0xFF0000, 0xFF00, 0xFF, 0xFF000000) + struct.pack("<5I", 0x401008, 0, 0, 0, 0)
    path.write_bytes(head + body)
    image.save(path.with_suffix(".png"))


if __name__ == "__main__":
    from PIL import Image
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    for sheet, keys in SHEETS.items():
        im = Image.new("RGBA", (CELL * 4, CELL * 4), (0, 0, 0, 255))
        for i, k in enumerate(keys):
            im.paste((*COLORS[k], 255), (i % 4 * CELL, i // 4 * CELL, (i % 4 + 1) * CELL, (i // 4 + 1) * CELL))
        write(out / f"{sheet}.dds", im)
    for name, color in PLAIN.items():
        write(out / f"{name}.dds", Image.new("RGBA", (16, 16), color))
