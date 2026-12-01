# -*- coding: utf-8 -*-
"""geo の箱ごとの位置と、面の絵の上の場所を出す（Blockbench で筆を入れる場所を探す。12/02）。
  python -I tools/models/mob/geo_faces.py <geo.json> [骨 ...]
行: 骨 #番号 origin size | 面:左上x,y 幅x高さ（上下の面は負の大きさなので正にして出す）
"""
import json
import sys

g = json.load(open(sys.argv[1], encoding='utf-8'))['minecraft:geometry'][0]
want = set(sys.argv[2:])
for b in g['bones']:
    if want and b['name'] not in want:
        continue
    for i, c in enumerate(b.get('cubes', [])):
        fs = []
        for f, d in c['uv'].items():
            (u, v), (w, h) = d['uv'], d['uv_size']
            if w < 0:
                u, w = u + w, -w
            if h < 0:
                v, h = v + h, -h
            fs.append(f'{f[0]}:{u:g},{v:g} {w:g}x{h:g}')
        rot = f" rot{c['rotation']}" if 'rotation' in c else ''
        print(b['name'], f'#{i}', c['origin'], c['size'], rot, '|', ' '.join(fs))
