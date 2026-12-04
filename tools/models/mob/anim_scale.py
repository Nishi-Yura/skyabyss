# -*- coding: utf-8 -*-
"""アニメの回転を骨ごとに縮める（12/04。メッシュに作り直した敵で、箱の時代の大きすぎる振りを mesh_audit の detach が出ない幅へ）。

  python -I tools/models/mob/anim_scale.py <型> <骨>[,<骨>...] <倍率> [<アニメ名の一部>]
数値のキーフレームの回転だけを倍率でかける（molang の式は触らない）。例: lord_storm leg0,leg1 0.6 strike_
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
name, bones, k = sys.argv[1], sys.argv[2].split(','), float(sys.argv[3])
filt = sys.argv[4] if len(sys.argv) > 4 else ''
p = ROOT / 'src/main/resources/assets/skyabyss/animations/entity' / (name + '.animation.json')
raw = p.read_bytes()
crlf = b'\r\n' in raw
d = json.loads(raw.decode('utf-8'))
n = 0


def sc(v):
    return [round(x * k, 2) if isinstance(x, (int, float)) else x for x in v]


for an, a in d['animations'].items():
    if filt not in an:
        continue
    for b in bones:
        rot = a.get('bones', {}).get(b, {}).get('rotation')
        if not isinstance(rot, dict):
            continue
        for t, kf in rot.items():
            if isinstance(kf, list):
                rot[t] = sc(kf)
                n += 1
            elif isinstance(kf, dict):
                for key in ('vector', 'pre', 'post'):
                    if isinstance(kf.get(key), list):
                        kf[key] = sc(kf[key])
                        n += 1
txt = json.dumps(d, ensure_ascii=False, indent=1)
if crlf:
    txt = txt.replace('\n', '\r\n')
p.write_bytes(txt.encode('utf-8'))
print(name, 'keys scaled', n)
