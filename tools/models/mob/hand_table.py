# -*- coding: utf-8 -*-
"""ペットの設計 (<短い名>_gen.build) と正本 (Blockbench の書き出し) の頂点の差を見る・表にする（12/15）。

  python -I tools/models/mob/hand_table.py cmp  <短い名> <正本.bbmodel>[,<置き換え.bbmodel>...]
  python -I tools/models/mob/hand_table.py make <短い名> <mount の id> <正本.bbmodel>[,...]

cmp は部品ごとに、動いた頂点の数といちばん大きい差を出す（終わりの行が合計。0 なら設計と正本は同じ）。
make は表なしの設計と正本を比べ、違う頂点の位置を tools/sources/mount_<id>_mesh/hand_1223.json に書く。
設計の build() がこの表を読むので、設計から作り直しても Blockbench の手直しが残る。
正本を何枚か渡すと、後ろの書き出しが同じ名前の部品を置き換える（lordmesh.py の make と同じ）。
"""
import importlib
import io
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import meshkit as K  # noqa: E402

ROOT = HERE.parents[2]


def load(short, hands, plain):
    G = importlib.import_module(short + '_gen')
    if plain and hasattr(G, 'HAND'):
        G.HAND = Path('no-table')   # 表なしの設計
    if plain and hasattr(G, 'T'):
        G.T.hand_file = lambda name: Path('no-table')   # petkit の設計（12/23）
    A = {p.name: p for p in G.build()}
    B = {}
    for h in hands.split(','):
        B.update({p.name: p for p in K.from_bb(h, G.skeleton())})
    return A, B


def cmp(short, hands):
    A, B = load(short, hands, False)
    print('gen', len(A), 'hand', len(B), 'only gen', sorted(set(A) - set(B))[:8], 'only hand', sorted(set(B) - set(A))[:8])
    tot = 0
    for n in sorted(set(A) & set(B)):
        a, b = np.asarray(A[n].V, float), np.asarray(B[n].V, float)
        if a.shape != b.shape:
            print(n, 'shape', a.shape, b.shape)
            tot += len(b)
            continue
        d = np.linalg.norm(a - b, axis=1)
        if d.max() > 0.01:
            tot += int((d > 0.01).sum())
            print('%-14s verts %3d moved %3d max %.2f bone %s' % (n, len(a), int((d > 0.01).sum()), d.max(), A[n].bone))
    print('moved verts total', tot)


def make(short, mid, hands):
    A, B = load(short, hands, True)
    assert set(A) == set(B), (sorted(set(A) ^ set(B))[:8])
    tab = {}
    for n in sorted(A):
        a, b = np.asarray(A[n].V, float), np.asarray(B[n].V, float)
        assert a.shape == b.shape, n
        idx = [int(i) for i in np.where(np.linalg.norm(a - b, axis=1) > 1e-4)[0]]
        if idx:
            tab[n] = {'n': int(len(a)), 's': round(float(np.abs(a).sum()), 3), 'v': [[i] + [round(float(x), 4) for x in b[i]] for i in idx]}
    out = ROOT / ('tools/sources/mount_%s_mesh/hand_1223.json' % mid)
    io.open(out, 'w', encoding='utf-8', newline='\n').write(json.dumps(tab, separators=(',', ':')) + '\n')
    print(short, 'parts', len(tab), 'verts', sum(len(t['v']) for t in tab.values()), '->', out.relative_to(ROOT))


if __name__ == '__main__':
    if sys.argv[1] == 'cmp':
        cmp(sys.argv[2], sys.argv[3])
    else:
        make(sys.argv[2], sys.argv[3], sys.argv[4])
