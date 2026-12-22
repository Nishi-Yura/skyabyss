# -*- coding: utf-8 -*-
"""All foes in one look, without the game (idle pose, many angles). Uses anim_preview's mesh reader.

    python -X utf8 tools/sheets/foe_sheet.py <out_dir_or_png> [name ...] [--size 230] [--views 0,35,90,145,180] [--per 10] [--anim idle] [--at 0]

No names = every foe (props, mounts, items and far copies of titans are left out). About a minute for all of them."""
import os
import re
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
import anim_preview as P  # noqa: E402

if os.environ.get('FOE_ASSETS'):  # another copy of assets/skyabyss (e.g. from `git archive HEAD ... | tar -x`) for a before/after sheet
    P.A = Path(os.environ['FOE_ASSETS'])

SKIP = re.compile(r'(prop_|mount_).*|.*__.*|.*_(far|mid)|.*_hammer|.*_tongs|coral_spear.*|storyteller|area_.*|captain_pike|elder_rake|scorched_glaive|smith_.*')


def foes():
    return [f.stem for f in sorted((P.A / 'lowpoly').glob('*.json')) if not SKIP.fullmatch(f.stem)]


def glow(m, name):
    """Lay the glow mask over the picture, as the game does at full light."""
    g = P.A / f'textures/lowpoly/{name}_glowmask.png'
    if not g.exists():
        return
    k = np.asarray(Image.open(g).convert('RGBA')).astype(np.float32)
    for i, (bn, v, uv, tri, img) in enumerate(m.parts):
        if img.shape == k.shape:
            a = k[..., 3:] / 255
            c = img.copy()
            c[..., :3] = c[..., :3] * (1 - a) + k[..., :3] * a
            m.parts[i] = (bn, v, uv, tri, c)


def row(job):
    name, size, views, an, at = job
    try:
        m = P.Model(name)
    except FileNotFoundError as e:
        return name, None, str(e)
    if not m.parts:
        return name, None, 'no mesh'
    glow(m, name)
    W = m.world(m.anims.get(an), at)
    al = np.concatenate(W)
    lo, hi = np.percentile(al, .5, axis=0), np.percentile(al, 99.5, axis=0)
    r = max(np.hypot(hi[0] - lo[0], hi[2] - lo[2]), (hi[1] - lo[1]) * 1.05) * 1.04
    im = Image.new('RGB', (size * len(views), size + 14), 'white')
    for i, v in enumerate(views):
        im.paste(P.draw(m, W, size, (lo + hi) / 2, r, v), (i * size, 14))
    n = sum(len(p[3]) for p in m.parts)
    ImageDraw.Draw(im).text((3, 0), f'{name}  tri {n}  h {(hi[1] - lo[1]) / 16:.1f}  low {lo[1]:.0f}', fill=(0, 0, 0),
                            font=ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 10))
    return name, im, ''


def main():
    av, o = sys.argv[1:], {'--size': '230', '--views': '0,35,90,145', '--per': '10', '--anim': 'idle', '--at': '0', '--cols': '2'}
    for k in list(o):
        if k in av:
            i = av.index(k)
            o[k] = av[i + 1]
            del av[i:i + 2]
    out, names = Path(av[0]), av[1:] or foes()
    size, views = int(o['--size']), [int(v) for v in o['--views'].split(',')]
    with Pool(12) as p:
        got = p.map(row, [(n, size, views, o['--anim'], float(o['--at'])) for n in names], chunksize=1)
    for n, im, e in got:
        if im is None:
            print('skip', n, e)
    ims, per, cols = [g[1] for g in got if g[1]], int(o['--per']), int(o['--cols'])
    one = out.suffix == '.png'
    if one:
        per = len(ims)
    else:
        out.mkdir(parents=True, exist_ok=True)
    for s in range(0, len(ims), per):
        c = ims[s:s + per]
        rows = (len(c) + cols - 1) // cols
        sh = Image.new('RGB', (c[0].width * cols + 6 * (cols - 1), c[0].height * rows), 'white')
        for i, im in enumerate(c):
            sh.paste(im, ((i % cols) * (im.width + 6), i // cols * im.height))
        sh.save(out if one else out / f'foes_{s // per + 1:02d}.png')
    print(len(ims), 'foes', out)


if __name__ == '__main__':
    main()
