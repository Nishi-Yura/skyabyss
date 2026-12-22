# -*- coding: utf-8 -*-
"""Source of a foe whose mesh is `<short>_gen.build()` (or one Blockbench export) plus a few vertices moved later by hand.

    python -X utf8 tools/models/mob/foe_compose.py <name>[=<file.bbmodel>] ...   # writes tools/sources/<n>_mesh/<n>_src.bbmodel

The moved vertices are put where the mesh has them. Nothing is written unless the result is the mesh of tools/sources
(same number of triangles, no vertex off by more than 0.03)."""
import contextlib
import io
import json
import sys
from multiprocessing import Pool

import numpy as np

import foe_src as F
import lordmesh as L
import meshkit as K


def compose(arg):
    from scipy.optimize import linear_sum_assignment
    from scipy.spatial import cKDTree
    from scipy.spatial.distance import cdist
    n, _, f = arg.partition('=')
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            G, _ = L.mods(n)
            inst = F.installed(n)
            P = F.load(G, f) if f else G.build()
        V = np.unique(np.round(inst[0], 3), axis=0)
        Q = np.unique(np.round(np.concatenate([p.V for p in P]), 3), axis=0)
        A, B = Q[cKDTree(V).query(Q)[0] > .03], V[cKDTree(Q).query(V)[0] > .03]
        if len(A) and len(B):
            i, j = linear_sum_assignment(cdist(A, B))
            for a, b in zip(i, j):
                for p in P:
                    p.V = np.array(p.V, float)
                    p.V[np.linalg.norm(p.V - A[a], axis=1) < .002] = B[b]
        if not F.same(G, P, inst):
            return n, None, 'no match (%d / %d vertices apart)' % (len(A), len(B))
        o = F.ROOT / f'tools/sources/{n}_mesh/{n}_src.bbmodel'
        K.to_bb(P, G.skeleton(), o, name=n)
        return n, o.relative_to(F.ROOT).as_posix(), '%d vertices put back' % len(A)
    except Exception as e:
        return n, None, repr(e)[:90]


if __name__ == '__main__':
    with Pool(12) as p:
        r = p.map(compose, sys.argv[1:], chunksize=1)
    c = json.loads(F.CACHE.read_text(encoding='utf-8'))
    c.update({n: s for n, s, _ in r if s})
    F.CACHE.write_text(json.dumps(c, indent=0, sort_keys=True), encoding='utf-8')
    print('composed', sum(bool(s) for _, s, _ in r), 'of', len(r))
    print('\n'.join('%s %s' % (n, m) for n, s, m in r if not s))
