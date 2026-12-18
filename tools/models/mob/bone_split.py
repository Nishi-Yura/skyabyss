# -*- coding: utf-8 -*-
"""今の正本の部品のうちいくつかを新しい子の骨へ移す（12/05、細い怯みを厚くするため。形は変えない）。

  python -I tools/models/mob/bone_split.py <名前> <正本.bbmodel> <新しい骨> <親の骨> <x,y,z 支点> <出力.bbmodel> <部品の頭> ...
骨を tools/sources/<名前>_mesh/skeleton_1204.json に足し、移す部品だけを to_bb で書き出す。
出力を Blockbench で開いて見て書き出し（codec project）、`lordmesh.py <名前> make <正本>,<書き出し> <作業>` で後ろから足す
（make は後のファイルの同じ名前の部品で置き換える）。
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import meshkit as K  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
nm, src, bone, parent, piv, out = sys.argv[1:7]
heads = sys.argv[7:]
sp = ROOT / 'tools/sources' / (nm + '_mesh') / 'skeleton_1204.json'
S = json.loads(sp.read_text(encoding='utf-8'))
bones = S['c0']['bones']
pv = [float(x) for x in piv.split(',')]
if not any(b['name'] == bone for b in bones):
    assert any(b['name'] == parent for b in bones), parent
    bones.append({'name': bone, 'parent': parent, 'pivot': pv})
    sp.write_text(json.dumps(S, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    print('skeleton: +', bone)
parts = K.from_bb(src, bones)
moved = [p for p in parts if any(p.name == h or p.name.startswith(h) for h in heads)]
for p in moved:
    assert p.bone == parent, (p.name, p.bone)
    p.bone = bone
K.to_bb(moved, bones, out)
print('moved', len(moved), [p.name for p in moved])
