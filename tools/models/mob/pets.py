# -*- coding: utf-8 -*-
"""ペット（乗り物）をまとめて作り直して入れ、一覧の絵を描く（12/23）。

  python -X utf8 tools/models/mob/pets.py bb   <作業フォルダ> [短い名 ...]            設計 (<短い名>_gen) → <作業>/<短い名>.bbmodel
  python -X utf8 tools/models/mob/pets.py make <作業フォルダ> [短い名[=書き出し.bbmodel] ...]   絵を焼いて入れる（書き出しを省くと <作業>/<短い名>.bbmodel）
  python -X utf8 tools/models/mob/pets.py sheet <出力.png> [短い名 ...] [--size N] [--views a,b,c] [--anim idle] [--at 秒]
"""
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
NAMES = dict(mhb='horn_beast', mad='ash_deer', mgl='great_lizard', mwc='whale_calf', mst='shell_tortoise', msc='storm_chick',
             mef='ember_fox', mag='abyss_gecko', msl='star_lynx', msr='sky_ray', mca='carriage')


def run(*a):
    r = subprocess.run([sys.executable, '-X', 'utf8', *map(str, a)], capture_output=True, text=True, encoding='utf-8', errors='replace', cwd=ROOT)
    out = (r.stdout + r.stderr).strip().splitlines()
    return r.returncode, out[-1] if out else ''


def bb(work, s):
    return s, run(HERE / (s + '_gen.py'), 'bb', work / (s + '.bbmodel'))


def make(work, s):
    s, _, f = s.partition('=')
    nm = 'mount_' + NAMES[s]
    c, a = run(HERE / 'lordmesh.py', nm, 'make', f or work / (s + '.bbmodel'), work / s)
    if c:
        return s, (c, a)
    c, b = run(HERE / 'lordmesh.py', nm, 'install', work / s)
    return s, (c, a + ' | ' + b)


def main():
    cmd, to, rest = sys.argv[1], Path(sys.argv[2]), sys.argv[3:]
    if cmd == 'sheet':
        k = next((i for i, a in enumerate(rest) if a.startswith('--')), len(rest))
        names = ['mount_' + NAMES[s] for s in (rest[:k] or NAMES)]
        print(run('tools/sheets/foe_sheet.py', to, *names, *rest[k:]))
        return
    to = to.resolve()
    to.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(4) as ex:
        for s, r in ex.map(lambda s: dict(bb=bb, make=make)[cmd](to, s), rest or list(NAMES)):
            print(s, *r)


if __name__ == '__main__':
    main()
