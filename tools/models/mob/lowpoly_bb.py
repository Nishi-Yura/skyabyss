# -*- coding: utf-8 -*-
"""低ポリの模型の JSON（assets/skyabyss/lowpoly/<名前>.json）の骨を、Blockbench へ出して戻す。

meshkit の部品を持たない模型（巨神など、スクリプトで組んだ古い低ポリ）の頂点を Blockbench (MCP) で直すための往復。

    python -I tools/models/mob/lowpoly_bb.py out  <名前> <直す骨,...> <出力.bbmodel> [見るだけの骨,...]
    python -I tools/models/mob/lowpoly_bb.py open <出力.bbmodel>
    python -I tools/models/mob/lowpoly_bb.py back <名前> <書き出し.bbmodel> <直す骨,...> <out の .map.json>

out : 骨ごとに 1 つのメッシュにして書く。JSON は面ごとに頂点を重ねて持つので、同じ位置の頂点は 1 つに溶接する
      （頂点の鍵 v<番号>。番号と元の頂点の対応は <出力>.map.json）。x は meshkit と同じく反転する。
back: Blockbench の書き出し（codec project）から頂点の位置だけを読み、JSON の頂点へ戻す。面・UV・ほかの骨は触らない。
      頂点の数が変わっていたら止まる（面を足す・消す直しはこの道具では戻せない）。
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import meshkit  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
LOWPOLY = ROOT / 'src/main/resources/assets/skyabyss/lowpoly'


def weld(V, digits=3):
    keys = {}
    index = []
    out = []
    for v in V:
        k = tuple(round(float(x), digits) for x in v)
        if k not in keys:
            keys[k] = len(out)
            out.append(list(k))
        index.append(keys[k])
    return np.array(out, float), index


def cmd_out(name, bones, out, refs):
    d = json.loads((LOWPOLY / (name + '.json')).read_text(encoding='utf-8'))
    skeleton = [{'name': n, 'parent': b.get('parent'), 'pivot': b['pivot']} for n, b in d['bones'].items()]
    parts = []
    mapping = {}
    for n in bones + refs:
        b = d['bones'][n]
        V, index = weld(b['vertices'])
        F = [[index[i] for i in t] for t in b['triangles']]
        F = [f for f in F if len(set(f)) == 3]
        parts.append(meshkit.Part(n, n, 'edit' if n in bones else 'ref', V, F))
        if n in bones:
            mapping[n] = index
    meshkit.to_bb(parts, skeleton, out, name=Path(out).stem)
    Path(str(out) + '.map.json').write_text(json.dumps(mapping), encoding='utf-8')
    for p in parts:
        print('%s: %d verts (welded from %d), %d faces, %s' % (p.name, len(p.V), len(d['bones'][p.name]['vertices']), len(p.F), p.mat))


def read_elements(path):
    m = json.loads(Path(path).read_text(encoding='utf-8'))
    out = {}
    for e in m['elements']:
        if e.get('type') != 'mesh':
            continue
        if any(abs(r) > 1e-6 for r in e.get('rotation', [0, 0, 0])):
            raise SystemExit('%s: element is rotated; apply the rotation to the vertices first' % e['name'])
        o = e.get('origin', [0, 0, 0])
        out[e['name'].split('~')[0]] = {k: [-(v[0] + o[0]), v[1] + o[1], v[2] + o[2]] for k, v in e['vertices'].items()}
    return out


def cmd_back(name, bb, bones, map_path):
    path = LOWPOLY / (name + '.json')
    text = path.read_text(encoding='utf-8')
    d = json.loads(text)
    mapping = json.loads(Path(map_path).read_text(encoding='utf-8'))
    elems = read_elements(bb)
    for n in bones:
        index = mapping[n]
        verts = elems[n]
        if len(verts) != max(index) + 1:
            raise SystemExit('%s: %d vertices in the export, %d expected' % (n, len(verts), max(index) + 1))
        old = np.array(d['bones'][n]['vertices'], float)
        new = np.array([verts['v%d' % i] for i in index], float).round(3)
        moved = np.abs(new - old).max(1) > 0.0015
        new[~moved] = old[~moved]
        d['bones'][n]['vertices'] = [[float(x) for x in v] for v in new]
        print('%s: %d of %d vertices moved (max %.3f)' % (n, int(moved.sum()), len(old), float(np.abs(new - old).max())))
    # 元と同じ書式（1 行・区切りは詰める）
    path.write_text(json.dumps(d, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')


def main():
    a = sys.argv[1:]
    if len(a) >= 4 and a[0] == 'out':
        cmd_out(a[1], a[2].split(','), a[3], a[4].split(',') if len(a) > 4 else [])
    elif len(a) == 2 and a[0] == 'open':
        meshkit.open_in_blockbench(a[1])
    elif len(a) == 5 and a[0] == 'back':
        cmd_back(a[1], a[2], a[3].split(','), a[4])
    else:
        raise SystemExit(__doc__)


if __name__ == '__main__':
    main()
