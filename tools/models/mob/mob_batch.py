# -*- coding: utf-8 -*-
"""箱の模型の作り直しを何体か続けて回すための道具（12/02）。
  下見: python -I tools/models/mob/mob_batch.py pv <作業フォルダ> <出力.png> <倍率> <名前> ...
        各 <名前>_final.py を <作業フォルダ>/<名前> へ組み立て、geo_preview の 5 方向を縦に並べて 1 枚にする。
  取り込み: python -I tools/models/mob/mob_batch.py inst <作業フォルダ> <名前> [mob_install の引数 ...]
        Blockbench で書き出した tools/sources/mob_box/<名前>.geo.json・.bbmodel を、geo_same（箱の一致）と
        bb_texture（絵の取り出し）→ 設計の絵と画素の差 0 で確かめてから mob_install.py に渡す（発光マスクは設計のもの）。
"""
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageChops

ROOT = Path(__file__).resolve().parents[3]
M = ROOT / 'tools/models/mob'
SRC = ROOT / 'tools/sources/mob_box'


def run(*a):
    r = subprocess.run([sys.executable, '-I', *map(str, a)], capture_output=True, text=True)
    return r.returncode, (r.stdout + r.stderr).strip().splitlines()


def pv(work, out, scale, ids):
    ims = []
    for i in ids:
        d = work / i
        rc, lines = run(M / f'{i}_final.py', d)
        if rc:
            print(i, 'BUILD FAIL', '\n'.join(lines[-6:]))
            continue
        print(i, (lines or [''])[-1][:120])
        rc, lines = run(M / 'geo_preview.py', d / f'{i}_F.geo.json', d / f'{i}_F.png', d / 'pv.png', '--title', i, '--scale', scale)
        if rc:
            print(i, 'PV FAIL', '\n'.join(lines[-4:]))
            continue
        ims.append(Image.open(d / 'pv.png').convert('RGB'))
    if ims:
        sheet = Image.new('RGB', (max(im.width for im in ims), sum(im.height for im in ims)), (40, 40, 44))
        y = 0
        for im in ims:
            sheet.paste(im, (0, y))
            y += im.height
        sheet.save(out)


def inst(work, i, extra):
    d = work / i
    rc, lines = run(M / 'geo_same.py', SRC / f'{i}.geo.json', d / f'{i}_F.geo.json')
    print('geo_same:', lines[-1] if lines else rc)
    if not lines or 'OK' not in lines[-1]:
        print('\n'.join(lines[-8:]))
        return 1
    run(M / 'bb_texture.py', SRC / f'{i}.bbmodel', SRC / f'{i}.png')
    a = Image.open(SRC / f'{i}.png').convert('RGBA')
    b = Image.open(d / f'{i}_F.png').convert('RGBA')
    diff = sum(1 for p in ImageChops.difference(a, b).getdata() if any(p)) if a.size == b.size else -1
    print('pixel diff:', diff)
    if diff != 0:
        return 1
    glow = d / f'{i}_glow.png'
    if glow.exists():
        (SRC / f'{i}_glow.png').write_bytes(glow.read_bytes())
        extra = ['--glow', str(SRC / f'{i}_glow.png')] + extra
    rc, lines = run(M / 'mob_install.py', SRC / f'{i}.geo.json', SRC / f'{i}.png', i, *extra)
    print('install:', rc, ' | '.join(lines[-3:]))
    return rc


if __name__ == '__main__':
    cmd, work = sys.argv[1], Path(sys.argv[2])
    if cmd == 'pv':
        pv(work, sys.argv[3], sys.argv[4], sys.argv[5:])
    elif cmd == 'inst':
        sys.exit(inst(work, sys.argv[3], sys.argv[4:]))
    else:
        sys.exit(__doc__)
