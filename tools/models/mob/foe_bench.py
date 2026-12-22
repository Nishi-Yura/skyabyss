# -*- coding: utf-8 -*-
"""Many foes side by side in one Blockbench project, and back.

    python -X utf8 tools/models/mob/foe_bench.py pack <out.bbmodel> [--fix] <name> ...      # painted; one group per foe
    python -X utf8 tools/models/mob/foe_bench.py unpack <packed> <exported> <dir>   # <dir>/<name>_hand.bbmodel: what differs from the game's parts

Elements are called `<name>.<part>~<material>`; inside a group the coordinates are those of the foe (x mirrored, front is -Z).
A new part needs its bone: `<name>.<part>@<bone>~<material>`. A deleted element becomes a DEL_ part, which `lordmesh make` obeys.
Bones never appear in the project, so pivots cannot be moved by accident."""
import json
import sys
from pathlib import Path

import numpy as np

import foe_fixes
import foe_skin
import foe_src as F
import lordmesh as L
import meshkit as K

GAP = 14


def parts_of(n):
    f = F.ROOT / f'tools/sources/{n[:-3] if n.startswith("king_") else n}_mesh/{n[:-3]}_src.bbmodel'
    if n.startswith('king_'):
        G = __import__({'ash': 'kam', 'salt': 'ksm', 'bone': 'kbm', 'storm': 'kstm', 'shadow': 'kshm'}[n.split('_')[1]] + '_gen')
        return G, __import__(G.__name__[:-4] + '_paint'), K.from_bb(f, G.skeleton(0))
    G, KP = L.mods(n)
    return G, KP, F.parts_of(n)[0]


def pack(out, names):
    first = '--fix' in names  # the replacement shapes of foe_fixes (only once: later the source already has them)
    names = [n for n in names if n != '--fix']
    allp, sk, skins, x = [], [{'name': 'root', 'parent': None, 'pivot': [0, 0, 0]}], {}, 0.0
    where = {}
    for n in names:
        G, KP, P = parts_of(n)
        P = foe_fixes.fix(n, P) if first else P
        V = np.concatenate([p.V for p in P])
        x += -V[:, 0].min()
        off = np.array([x, 0, 0])
        x += V[:, 0].max() + GAP
        where[n] = dict(off=round(float(off[0]), 4), bones={p.name: p.bone for p in P})
        sk.append({'name': n, 'parent': 'root', 'pivot': [round(float(off[0]), 4), 0, 0]})
        pal = KP.PALETTES[getattr(KP, 'PICK', 1)]
        try:
            pf = KP.painter_for(pal)
        except TypeError:
            pf = KP.painter_for(pal, KP.soot_for(P))
        if 'skinkit' not in Path(KP.__file__).read_text(encoding='utf-8'):
            pf = foe_skin.wrap(pf, pal, foe_skin.prepare(P), getattr(KP, 'SKIN', {}))
        prep = KP.prepare if hasattr(KP, 'prepare') else None  # stages share one paint module: prepared again when the foe changes
        for p in P:
            q = p.copy()
            q.name, q.bone, q.V = n + '.' + p.name, n, np.asarray(p.V, float) + off
            skins[q.name] = (pf, p, off, n, prep, P)
            allp.append(q)

    now = {}

    def paint(q, X, nn, d, fi):
        pf, p, off, n, prep, P = skins[q.name]
        if prep and now.get('n') != n:
            prep(P)
            now['n'] = n
        return pf(p, X - off, nn, d, fi)
    for size in (1024, 2048, 4096):
        try:
            atlas, _, uvs = K.bake(allp, paint, 2.0, (size, size))
            break
        except (Exception, SystemExit) as e:
            print('atlas', size, 'too small', str(e)[:60])
    K.to_bb(allp, sk, out, atlas=atlas, uvs=uvs, name=Path(out).stem)
    Path(out).with_suffix('.json').write_text(json.dumps(where), encoding='utf-8')
    print('packed', len(names), 'foes', len(allp), 'parts', atlas.size, {n: w['off'] for n, w in where.items()})


def unpack(packed, exported, out):
    where = json.loads(Path(packed).with_suffix('.json').read_text(encoding='utf-8'))
    B = {p.name: p for p in K.from_bb(exported)}
    Path(out).mkdir(parents=True, exist_ok=True)
    for n, w in where.items():
        off = np.array([w['off'], 0, 0])
        G, _, src = parts_of(n)
        A = {n + '.' + p.name: p for p in src}
        res = []
        for nm, p in B.items():
            if not nm.startswith(n + '.'):
                continue
            a = A.get(nm)
            if a is not None and len(a.V) == len(p.V) and len(a.F) == len(p.F) and np.abs(np.asarray(a.V) + off - p.V).max() < .02:
                continue
            nm = nm[len(n) + 1:]
            nm, _, bone = nm.partition('@')
            res.append(K.Part(nm, bone or w['bones'][nm], p.mat, np.asarray(p.V) - off, p.F))
        gone = [a[len(n) + 1:] for a in A if a.startswith(n + '.') and a not in B]
        for g in gone:
            T = A[n + '.' + g]
            res.append(K.Part('DEL_' + g, T.bone, T.mat, T.V, T.F))
        if res:
            K.to_bb(res, G.skeleton(), Path(out) / (n + '_hand.bbmodel'), name=n)
            print(n, 'changed', [r.name for r in res])


if __name__ == '__main__':
    if sys.argv[1] == 'pack':
        pack(sys.argv[2], sys.argv[3:])
    else:
        unpack(*sys.argv[2:5])
