# -*- coding: utf-8 -*-
"""二つの geo の箱が同じかを比べる（Blockbench の書き出しと設計の出力）。
  python -I tools/models/mob/geo_same.py <a.geo.json> <b.geo.json>
骨ごとに箱（origin・size・rotation・pivot・面の uv）を丸めて並べ、違う箱だけ書く。最後の行は OK か 違い <数>。
"""
import json
import sys

sys.stdout.reconfigure(encoding='utf-8')


def cubes(path):
    g = json.load(open(path, encoding='utf-8'))['minecraft:geometry'][0]
    out = {}
    for b in g['bones']:
        rows = []
        for c in b.get('cubes', []):
            r = lambda v: tuple(round(float(x), 2) + 0.0 for x in v)  # noqa: E731
            uv = c.get('uv')
            if isinstance(uv, dict):
                uv = tuple(sorted((k, r(v.get('uv', [])), r(v.get('uv_size', [])))
                                  for k, v in uv.items()))
            rows.append((r(c['origin']), r(c['size']), r(c.get('rotation', [0, 0, 0])),
                         r(c.get('pivot', [0, 0, 0])) if any(c.get('rotation', [0, 0, 0])) else (), str(uv)))
        out[b['name']] = sorted(rows)
    return out


a, b = cubes(sys.argv[1]), cubes(sys.argv[2])
bad = 0
for bone in sorted(set(a) | set(b)):
    x, y = a.get(bone, []), b.get(bone, [])
    if x != y:
        only_a = [c for c in x if c not in y]
        only_b = [c for c in y if c not in x]
        for c in only_a[:3]:
            print(bone, 'a だけ', c[:4])
        for c in only_b[:3]:
            print(bone, 'b だけ', c[:4])
        bad += max(len(only_a), len(only_b))
print('OK' if bad == 0 else f'違い {bad}')
