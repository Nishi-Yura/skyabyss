# -*- coding: utf-8 -*-
"""bbpass.py prep が書いた <id>_mesh.json のメッシュを水密に直す (2026-11-29、mesh_audit の open / wind)。
  python -I fixmesh.py <work>/<id>_mesh.json   → 同じ所へ上書き (元は <id>_mesh_orig.json に残す)
- 面の向きをそろえる: 辺を共有する面どうしで向きが食い違わないように裏返しを伝え、塊ごとに体積が正 (外向き) になるようにする。
- 開いた輪を閉じる: 縁の輪にふたの面を足す (4 頂点までは 1 面、それより多ければ輪の 1 点からの扇の三角)。
直した形は Blockbench の place_mesh に渡し、bbpass.py done <id> <work> --edited で取り込む (足した面の UV は同じ頂点の元の面から写る)。
"""
import collections
import json
import shutil
import sys

import numpy as np

path = sys.argv[1]
orig = path.replace('_mesh.json', '_mesh_orig.json')
try:
    open(orig).close()
except FileNotFoundError:
    shutil.copyfile(path, orig)
meshes = json.load(open(orig, encoding='utf-8'))


def edges(f):
    return [(f[k], f[(k + 1) % len(f)]) for k in range(len(f))]


for m in meshes:
    V = np.array(m['vertices'], float)
    F = [list(f) for f in m['faces']]
    # ねじれた四角 (頂点の並びが周を回らず対角線を辺にしている) を、周の短い並びに直す
    untwist = 0
    for fi, f in enumerate(F):
        if len(f) != 4:
            continue
        a, b, c, d = f
        best = min(([a, b, c, d], [a, b, d, c], [a, c, b, d]),
                   key=lambda q: sum(np.linalg.norm(V[q[k]] - V[q[(k + 1) % 4]]) for k in range(4)))
        if best != f:
            F[fi] = best
            untwist += 1
    # 同じ場所の頂点を一つに数える (辺の照合用)
    key, w = {}, []
    for v in V:
        w.append(key.setdefault(tuple(np.round(v, 3)), len(key)))
    W = lambda i: w[i]  # noqa: E731
    by_edge = collections.defaultdict(list)
    for fi, f in enumerate(F):
        for a, b in edges(f):
            by_edge[frozenset((W(a), W(b)))].append(fi)
    # 向きを伝える (幅優先)
    flip = [None] * len(F)
    for s in range(len(F)):
        if flip[s] is not None:
            continue
        flip[s] = False
        comp, q = [s], [s]
        while q:
            fi = q.pop()
            fe = edges(F[fi][::-1] if flip[fi] else F[fi])
            for a, b in fe:
                for gj in by_edge[frozenset((W(a), W(b)))]:
                    if gj == fi or flip[gj] is not None:
                        continue
                    ge = edges(F[gj])
                    same = any(W(x) == W(a) and W(y) == W(b) for x, y in ge)
                    flip[gj] = same  # 同じ向きに回っていたら裏返す
                    comp.append(gj)
                    q.append(gj)
    nflip = 0
    for fi in range(len(F)):
        if flip[fi]:
            F[fi] = F[fi][::-1]
            nflip += 1
    # 開いた輪
    cnt = collections.Counter()
    dirs = {}
    for f in F:
        for a, b in edges(f):
            cnt[frozenset((W(a), W(b)))] += 1
            dirs[(W(a), W(b))] = (a, b)
    nxt = {}
    for (wa, wb), (a, b) in dirs.items():
        if cnt[frozenset((wa, wb))] == 1:
            nxt[wb] = (wa, b, a)  # ふたは縁の辺と逆向きに回る: wb -> wa
    rep = {}
    for i in range(len(V)):
        rep.setdefault(w[i], i)
    caps = 0
    seen = set()
    for start in list(nxt):
        if start in seen:
            continue
        loop, cur = [], start
        while cur not in seen and cur in nxt:
            seen.add(cur)
            loop.append(rep[cur])
            cur = nxt[cur][0]
        if len(loop) < 3:
            continue
        if len(loop) <= 4:
            F.append(loop)
        else:
            # 輪の真ん中に頂点を足して扇に割る (角からの扇は、辺の途中の頂点で面積 0 の三角ができる)
            ci = len(m['vertices'])
            m['vertices'].append([round(float(x), 4) for x in V[loop].mean(0)])
            V = np.vstack([V, V[loop].mean(0)])
            w.append(len(key) + ci)
            for k in range(len(loop)):
                F.append([ci, loop[k], loop[(k + 1) % len(loop)]])
        caps += 1
    # 塊ごとに外向きに (つながった面の塊ごとに体積を見て、負なら塊を裏返す)
    par = list(range(len(F)))

    def find(x):
        while par[x] != x:
            par[x] = par[par[x]]
            x = par[x]
        return x
    owner = {}
    for fi, f in enumerate(F):
        for a, b in edges(f):
            k = frozenset((W(a), W(b)))
            if k in owner:
                par[find(fi)] = find(owner[k])
            else:
                owner[k] = fi
    vols = collections.Counter()
    for fi, f in enumerate(F):
        for k in range(1, len(f) - 1):
            vols[find(fi)] += np.dot(V[f[0]], np.cross(V[f[k]], V[f[k + 1]])) / 6
    neg = {c for c, v in vols.items() if v < 0}
    F = [f[::-1] if find(fi) in neg else f for fi, f in enumerate(F)]
    m['faces'] = F
    print(m['name'], 'untwisted', untwist, 'flipped', nflip, 'caps', caps, 'parts', len(vols), 'reversed parts', len(neg), 'volume', round(sum(abs(v) for v in vols.values()), 2))
json.dump(meshes, open(path, 'w', encoding='utf-8'), separators=(',', ':'))
