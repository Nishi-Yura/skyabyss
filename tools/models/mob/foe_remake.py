# -*- coding: utf-8 -*-
"""Rebuild foes from their true source (foe_src) and put them in the game: bake, install, sink the joints again if they were sunk.

    python -X utf8 tools/models/mob/foe_remake.py <work dir> <name>[=a.bbmodel,b.bbmodel] ...

With =..., those Blockbench exports are used (later files replace parts of the same name; 'src' stands for the present source).
Many names run side by side."""
import json
import subprocess
import sys
from multiprocessing import Pool
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1] / 'sheets')]


def one(job):
    import foe_src as F
    import lordmesh as L
    import meshkit as K
    work, arg = Path(job[0]), job[1]
    n, _, bbs = arg.partition('=')
    w = work / n
    w.mkdir(parents=True, exist_ok=True)
    now = F.LOW / (n + '.json')
    sunk = now.exists() and 'skyabyss_sunk' in now.read_text(encoding='utf-8')
    if not bbs or 'src' in bbs.split(','):
        P, src = F.parts_of(n)
        if P is None:
            return n + ': NO SOURCE, left alone', None
        f = w / 'src.bbmodel'
        K.to_bb(P, L.mods(n)[0].skeleton(), f, name=n)
        bbs = ','.join(str(f) if b == 'src' else b for b in (bbs or 'src').split(','))
    L.make(n, bbs, w)
    L.install(n, w)
    if sunk:
        subprocess.run([sys.executable, '-I', str(F.ROOT / 'tools/audit/sink_joints.py'), n], capture_output=True)
    keep = F.ROOT / f'tools/sources/{n}_mesh/{n}_painted.bbmodel'
    keep.write_bytes((w / f'{n}_painted.bbmodel').read_bytes())
    return n + ': ok' + (' (joints sunk again)' if sunk else ''), (n, keep.relative_to(F.ROOT).as_posix())


if __name__ == '__main__':
    with Pool(min(10, len(sys.argv) - 2)) as p:
        r = p.map(one, [(sys.argv[1], a) for a in sys.argv[2:]], chunksize=1)
    import foe_src as F
    c = json.loads(F.CACHE.read_text(encoding='utf-8'))
    c.update(dict(x for _, x in r if x))
    F.CACHE.write_text(json.dumps(c, indent=0, sort_keys=True), encoding='utf-8')
    print('\n'.join(m for m, _ in r))
