# -*- coding: utf-8 -*-
"""Where does the mesh now in the game come from? Finds, for each foe, the parts that rebuild it exactly.

    python -X utf8 tools/models/mob/foe_src.py list            # every foe: source kind, skin kind
    from foe_src import parts_of; P, src = parts_of('bandit')  # the parts (hand edits in Blockbench included)

Looks at <short>_gen.build() first, then every .bbmodel under docs/review/*/<...>_work. Never guess: if nothing
matches the installed mesh, src is None and the foe must not be rebuilt from the script (hand edits would be lost)."""
import contextlib
import io
import json
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(HERE), str(ROOT / 'tools/sheets')]
import lordmesh as L  # noqa: E402
import meshkit as K  # noqa: E402

LOW = ROOT / 'src/main/resources/assets/skyabyss/lowpoly'
CACHE = HERE / 'foe_src.json'


def installed(n):
    """Vertices of the mesh as `lordmesh make` wrote it (tools/sources; the install step then sinks joints and closes rims),
    or of the installed mesh (split weapons put back to model space) when there is no such copy."""
    out = []
    t = 0
    src = ROOT / f'tools/sources/{n}_mesh/{n}_mesh.json'
    for f in [src] if src.exists() else [LOW / (n + '.json')] + sorted(LOW.glob(n + '__*.json')):
        d = json.loads(f.read_text(encoding='utf-8'))
        for b in d['bones'].values():
            if b.get('triangles'):
                out.append(np.array(b['vertices'], float) + (np.array(b['pivot'], float) if d.get('socket') else 0))
                t += len(b['triangles'])
    return np.concatenate(out), t


def far(A, B):
    from scipy.spatial import cKDTree
    return max(cKDTree(B).query(A)[0].max(), cKDTree(A).query(B)[0].max())


def _rest(G, P):
    return G.to_rest(P) if hasattr(G, 'to_rest') else P


def same(G, P, inst):
    V, t = inst
    if abs(sum(len(p.tris()) for p in P) - t) > 0:
        return False
    return far(V, np.concatenate([p.V for p in _rest(G, [q.copy() for q in P])])) < .03


def load(G, path):
    by = {}
    for f in str(path).split(','):
        for p in K.from_bb(ROOT / f, G.skeleton()):
            by[p.name] = p
    return list(by.values())


def find(n):
    try:
        G, KP = L.mods(n)
    except Exception:
        return n, None, None
    skin = 'skinkit' in Path(KP.__file__).read_text(encoding='utf-8')
    inst = installed(n)
    with contextlib.redirect_stdout(io.StringIO()):
        try:
            if same(G, G.build(), inst):
                return n, 'gen', skin
        except Exception:
            pass
        base = n[:-3] if n not in L.SHORT else n
        fs = [f for f in list((ROOT / 'docs/review').glob(f'*/**/{n}_painted.bbmodel')) + list((ROOT / 'docs/review').glob(f'*/{L.SHORT[base]}_work/**/*.bbmodel')) + list((ROOT / 'tools/sources').glob(f'{n}_mesh/*.bbmodel'))]
        for f in sorted(set(fs), key=lambda f: (not f.name.endswith('_painted.bbmodel'), -f.stat().st_mtime)):
            try:
                if same(G, load(G, f.relative_to(ROOT)), inst):
                    return n, f.relative_to(ROOT).as_posix(), skin
            except (Exception, SystemExit):
                pass
    return n, None, skin


def parts_of(n):
    c = json.loads(CACHE.read_text(encoding='utf-8')) if CACHE.exists() else {}
    src = c.get(n) or find(n)[1]
    G, _ = L.mods(n)
    if src is None:
        return None, None
    return (G.build() if src == 'gen' else load(G, src)), src


if __name__ == '__main__':
    import foe_sheet
    names = [a for a in sys.argv[1:] if a != 'list'] or foe_sheet.foes()
    with Pool(12) as p:
        r = p.map(find, names, chunksize=1)
    c = json.loads(CACHE.read_text(encoding='utf-8')) if CACHE.exists() else {}
    c.update({n: s for n, s, _ in r if s})
    CACHE.write_text(json.dumps(c, indent=0, sort_keys=True), encoding='utf-8')
    print('gen', sum(s == 'gen' for _, s, _ in r), 'bbmodel', sum(bool(s) and s != 'gen' for _, s, _ in r))
    print('NO SOURCE', [n for n, s, k in r if s is None])
    print('old skin', sum(k is False for *_, k in r), ' '.join(n for n, s, k in r if k is False))
