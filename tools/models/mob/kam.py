# -*- coding: utf-8 -*-
"""灰の王のメッシュ: Blockbench の書き出し → ゲームの素材（12/04、docs/STYLE.md 第 3 章）。

  python -I tools/models/mob/kam.py make <書き出し.bbmodel>[,<足し・置き換え.bbmodel>...] <作業フォルダ>
      Blockbench（free）の書き出しを部品に戻し（from_bb）、周ごとに形を作り（c1・c2 は boss_kit.warp と同じ関数で頂点を歪ませ、骨の支点は skeleton_1204.json の周ごとの値。
      名前が c1x_ / c2x_ の部品はその周から足す）、絵を焼き（kbm_paint、配色 1）、作業フォルダに
      king_ash_c{n}_mesh.json・_atlas.png・_glowmask.png・_views.png と、絵つきの確かめ用 .bbmodel を書く。
  python -I tools/models/mob/kam.py install <作業フォルダ>
      install_lowpoly.py で c0〜c2 を入れる（メッシュ・アトラス・発光マスク・骨だけの geo）。元は tools/sources/king_ash_mesh/ へ写す。
  python -I tools/models/mob/kam.py open <.bbmodel>   起動中の Blockbench で開く
"""
from __future__ import annotations

import json
import math
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import foe_skin  # noqa: E402
import meshkit as K  # noqa: E402
import kam_gen as G  # noqa: E402
import kam_paint as KP  # noqa: E402

ROOT = HERE.parents[2]
SRC = ROOT / 'tools/sources/king_ash_mesh'
WARP = {0: 0.0, 1: 0.5, 2: 1.0}  # boss_kit.warp の w（h = 52）。今の骨の支点はこれで作られている


def warp_point(p, w, h=52.0):
    x, y, z = float(p[0]), float(p[1]), float(p[2])
    t = max(0.0, y) / h
    return np.array([x * (1 + 0.10 * w * math.sin(y / 9.0)) + w * 5.0 * t * t, y * (1 + 0.16 * w),
                     z + w * 2.6 * math.sin(y / 11.0 + 0.8) + w * 3.0 * t * t])


def cycle_parts(parts, c):
    out = []
    for p in parts:
        if p.name.startswith('c1x_') and c < 1 or p.name.startswith('c2x_') and c < 2:
            continue
        q = p.copy()
        if WARP[c]:
            q.V = np.array([warp_point(v, WARP[c]) for v in q.V])
        out.append(q)
    return out


def cycle_skeleton(c):
    sk = [dict(b) for b in G.skeleton(c)]  # 今の geo の周ごとの支点（boss_kit.warp で作られた値）
    p0 = {b['name']: b['pivot'] for b in G.skeleton(0)}
    for b in sk:
        if b['name'].startswith('sw_rag') and WARP[c]:
            # 箱の版の c1・c2 は帯の支点を 6〜7 高く置いていた。形と一緒に歪ませた c0 の支点にそろえる（帯が軛から離れない）
            b['pivot'] = [round(float(v), 4) for v in warp_point(p0[b['name']], WARP[c])]
    return sk


def make(bbs, work):
    work = Path(work)
    work.mkdir(parents=True, exist_ok=True)
    byname = {}
    for f in bbs.split(','):
        for p in K.from_bb(f, G.skeleton(0)):
            byname[p.name] = p  # 後の書き出しが同じ名前の部品を置き換える（作り直した部品だけを別の .bbmodel で渡す）
    for n in [n for n in byname if n.startswith('DEL_')]:  # DEL_<名前> の部品はその名前の部品を消す
        byname.pop(n)
        byname.pop(n[4:], None)
    parts = list(byname.values())
    pal = KP.PALETTES[1]
    for c in (0, 1, 2):
        nm = 'king_ash_c%d' % c
        P = cycle_parts(parts, c)
        sk = cycle_skeleton(c)
        atlas, glow, uvs = K.bake(P, foe_skin.wrap(KP.painter_for(pal, KP.soot_for(P)), pal, foe_skin.prepare(P), getattr(KP, 'SKIN', {})), 2.0, (512, 512))
        mask = Image.new('RGBA', atlas.size, (0, 0, 0, 0))
        a = np.asarray(atlas).copy()
        a[~glow] = 0
        mask = Image.fromarray(a, 'RGBA')
        atlas.save(work / (nm + '_atlas.png'))
        mask.save(work / (nm + '_glowmask.png'))
        tri = K.write_mesh(work / (nm + '_mesh.json'), nm, P, uvs, sk, atlas.size, 2.0)
        cols = len(set(map(tuple, np.asarray(atlas).reshape(-1, 4)[np.asarray(atlas).reshape(-1, 4)[:, 3] > 0].tolist())))
        views = [K.render(P, yaw, 6, (300, 380), 5.0, (0, 30, 0), atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255))
                 for yaw in (0, -35, 90, 180)]
        sheet = Image.new('RGBA', (1200, 380))
        for i, im in enumerate(views):
            sheet.paste(im, (i * 300, 0))
        sheet.save(work / (nm + '_views.png'))
        if c == 0:
            K.to_bb(P, sk, work / (nm + '_painted.bbmodel'), atlas=atlas, uvs=uvs, name=nm)
        print(nm, 'tris', tri, 'colours', cols, 'glow px', int(glow.sum()))


def install(work):
    work = Path(work)
    box = ROOT / 'tools/models/mob/box_models.txt'
    lines = box.read_text(encoding='utf-8').splitlines()
    keep = [l for l in lines if not l.strip().startswith('king_ash_c')]
    if len(keep) != len(lines):
        box.write_text('\n'.join(keep) + '\n', encoding='utf-8')
        print('box_models.txt: king_ash_c* removed')
    SRC.mkdir(parents=True, exist_ok=True)
    for c in (0, 1, 2):
        nm = 'king_ash_c%d' % c
        m, a, g = (work / (nm + s) for s in ('_mesh.json', '_atlas.png', '_glowmask.png'))
        r = subprocess.run([sys.executable, '-I', str(ROOT / 'tools/install/install_lowpoly.py'), nm,
                            '--mesh', str(m), '--atlas', str(a), '--glow', str(g)], capture_output=True, text=True)
        print((r.stdout + r.stderr).strip().splitlines()[-1] if (r.stdout + r.stderr).strip() else r.returncode)
        for f in (m, a, g):
            shutil.copy(f, SRC / f.name)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'make':
        make(sys.argv[2], sys.argv[3])
    elif cmd == 'install':
        install(sys.argv[2])
    elif cmd == 'open':
        K.open_in_blockbench(sys.argv[2])
