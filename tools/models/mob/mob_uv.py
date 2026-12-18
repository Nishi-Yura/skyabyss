# -*- coding: utf-8 -*-
"""Blockbench で筆を入れる所を探す（12/02）: 設計ファイルの箱の名前 → 絵の上の面の四角（x0 y0 x1 y1）と箱の位置。
  python -I tools/models/mob/mob_uv.py <設計.py> <書き出した geo> <箱の名前> [...]
Blockbench に読み込むと箱の名前は骨の名前になるので、筆の座標と modify_cube の相手（骨ごとの何番目か）はこれで引く。
"""
import importlib.util
import json
import re
import sys
from pathlib import Path

design, geo, names = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3:]
sys.path.insert(0, str(design.parent))
spec = importlib.util.spec_from_file_location('d', design)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
src = design.read_text(encoding='utf-8')
m = re.search(r'build\((?:(\w+)\()?(\w+)\(\)', src)
boxes = getattr(mod, m.group(2))()
if m.group(1):
    boxes = getattr(mod, m.group(1))(boxes)
bones = {b['name']: b.get('cubes', []) for b in json.loads(geo.read_text(encoding='utf-8'))['minecraft:geometry'][0]['bones']}
seen = {}
for b in boxes:
    i = seen.get(b.bone, 0)
    seen[b.bone] = i + 1
    if b.name not in names:
        continue
    c = bones[b.bone][i]
    faces = ' '.join(f'{f}={u["uv"][0]},{u["uv"][1]},{u["uv"][0] + u["uv_size"][0]},{u["uv"][1] + u["uv_size"][1]}'
                     for f, u in c['uv'].items())
    print(f'{b.name} [{b.bone} #{i}] from={b.frm} to={b.to} {faces}')
