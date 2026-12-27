"""Build the release zip (the form you hand to other server owners).
配布用の zip を作る(他のサーバー管理者に渡す形)。

Usage / 使い方: python -I -X utf8 tools/make_release.py
- Output / 出力: work/ryukin_n56-<version>.zip (the folder inside is ryukin_n56/). <version> comes from fxmanifest.lua.
- Included / 入れるもの: fxmanifest.lua, client.lua, fins.lua, wheelie.lua, data/, stream/, install/, README*.md, LICENSE, CHANGELOG.md
- Not included / 入れないもの: tools/, dev/ (debug), work/, .git
- It stops when / 中止する場合: a file listed in fxmanifest.lua is missing / CHANGELOG has no section for this version / the version in README differs /
  a .meta file is not valid XML / a file in stream/ is missing or empty / the dev files are still loaded / a personal-looking string is found.
"""
import re
import sys
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NAME = "ryukin_n56"
manifest = (ROOT / "fxmanifest.lua").read_text(encoding="utf-8")
version = re.search(r"^version\s+'([^']+)'", manifest, re.M).group(1)

TOP_FILES = ["fxmanifest.lua", "client.lua", "fins.lua", "wheelie.lua", "README.md", "README.ja.md", "LICENSE", "CHANGELOG.md"]
DIRS = ["data", "stream", "install"]

include = [f for f in TOP_FILES if (ROOT / f).is_file()]
for d in DIRS:
    include += [str(p.relative_to(ROOT)).replace("\\", "/") for p in sorted((ROOT / d).rglob("*")) if p.is_file()]

problems = []

# files listed in fxmanifest.lua
body = re.sub(r"--[^\n]*", "", manifest)
listed = [s for s in re.findall(r"'([^']+)'", body) if "/" in s or s.endswith((".lua", ".meta", ".html", ".ytyp"))]
for s in listed:
    if s.startswith(("@", "/")) or "://" in s or " " in s:
        continue
    if s not in include:
        problems.append(f"listed in fxmanifest.lua but not in the release: {s}")

# the built model files
MODELS = [f"{NAME}.yft", f"{NAME}.ytd", f"{NAME}.ytyp", f"{NAME}_fins.ydr", f"{NAME}_slash.ydr", f"{NAME}@fins4.ycd"]
for f in (f"stream/{m}" for m in MODELS):
    p = ROOT / f
    if not p.is_file() or p.stat().st_size < 100:
        problems.append(f"missing or empty: {f}")

# .meta files are valid XML
for p in sorted((ROOT / "data").glob("*.meta")):
    try:
        ET.parse(p)
    except ET.ParseError as e:
        problems.append(f"not valid XML: {p.name}: {e}")

# the model name is the same everywhere
for p in sorted((ROOT / "data").glob("*.meta")):
    t = p.read_text(encoding="utf-8")
    if "<modelName>" in t and f"<modelName>{NAME}</modelName>" not in t:
        problems.append(f"{p.name}: modelName is not {NAME}")

# CHANGELOG / README versions
changelog = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8") if (ROOT / "CHANGELOG.md").is_file() else ""
if f"## [{version}]" not in changelog:
    problems.append(f'CHANGELOG.md has no "## [{version}]" section')
for readme in ("README.md", "README.ja.md"):
    m = re.search(r"\(v(\d+\.\d+\.\d+)\)", (ROOT / readme).read_text(encoding="utf-8"))
    if m and m.group(1) != version:
        problems.append(f"{readme}: version v{m.group(1)} differs from fxmanifest.lua ({version})")

# personal-looking strings (e-mail addresses, user folders, passwords, keys)
pat = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+|[A-Za-z]:[\\/]+Users|password\s*=\s*['\"][^'\"]{3,}|cfx[k]_|license_?key", re.I)
for rel in include:
    if rel.endswith((".yft", ".ytd", ".ytyp", ".ydr", ".ycd")):
        continue
    for m in pat.finditer((ROOT / rel).read_text(encoding="utf-8", errors="ignore")):
        problems.append(f"personal-looking string in {rel}: {m.group(0)[:30]}")

if problems:
    sys.exit("Stopped:\n  " + "\n  ".join(problems))

out_dir = ROOT / "work"
out_dir.mkdir(exist_ok=True)
out = out_dir / f"{NAME}-{version}.zip"
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
    for rel in include:
        z.write(ROOT / rel, f"{NAME}/{rel}")

total = sum((ROOT / r).stat().st_size for r in include)
print(f"written: {out}  {out.stat().st_size / 1e3:.0f} KB ({total / 1e3:.0f} KB unpacked, {len(include)} files)")
