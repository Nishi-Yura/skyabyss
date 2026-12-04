# -*- coding: utf-8 -*-
"""前の私の影のメッシュの絵（12/04）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/psha_paint.py pal [<出力.png>]     # 配色 3 案の一覧（斜め前・斜め後ろ）
体は墨の青黒で、上から下へ流れる濡れた筋（明るい縦の線を間をあけて）と、縁の濡れた明るい線。髪は体より暗い。
顔は髪の簾の隙間に白い目が 2 つ（光らない）。襟巻きは色の抜けた赤で、端の千切れに暗い線。水たまりは縁が明るい輪。
光る所は指先の滴だけ（淡い水色）。
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
import meshkit as K  # noqa: E402
import skinkit as S  # noqa: E402
SK = None


def prepare(parts):
    global SK
    SK = S.Skin(parts)


ROOT = Path(__file__).resolve().parents[3]
PICK = 1
TEX_STAGES = ('_s1', '_s2')  # 月の段の絵（描き手が段 2・3 で <名前>_s1/_s2.png を読む。今は段で肌を変えない）

PALETTES = {
    1: dict(name='1 墨の青黒・褪せた赤の襟巻き・水色の滴・残像の帯（12/05 skinkit）',
            sh=[(12, 15, 22), (18, 22, 32), (26, 32, 44), (36, 44, 58), (50, 60, 78)], wet=(80, 100, 124),
            hr=[(6, 8, 12), (10, 12, 18), (16, 18, 26), (22, 26, 36), (32, 36, 48)],
            sc=[(70, 28, 30), (96, 40, 40), (122, 54, 52), (146, 72, 66), (170, 96, 86)],
            pd=[(10, 13, 20), (14, 18, 26), (20, 26, 36), (28, 36, 48), (40, 50, 64)], rim=(90, 116, 140),
            sm=[(26, 32, 44), (44, 54, 70), (66, 80, 100), (92, 110, 134), (124, 142, 166)], scan=(14, 18, 26),
            ey=(220, 226, 232), dp=[(150, 220, 250), (230, 250, 255)]),
}


def _rgba(col):
    return np.concatenate([col, np.full((len(col), 1), 255)], 1).astype(np.uint8)


def painter_for(pal, stage=None):
    def paint(p, X, n, d, fi):
        k = len(X)
        mat = p.mat if p.mat in pal else 'sh'
        nm = p.name
        glow = np.zeros(k, bool)
        if mat == 'dp':
            c = p.V.mean(0)
            col = np.array(pal['dp'])[np.where(X[:, 1] > c[1] + 0.1, 1, 0)]
            return _rgba(col), np.ones(k, bool)
        ramp = pal[mat]
        if mat == 'sm':
            # 残像の帯: 付け根は体の色、背へ行くほど淡い 4 段。横の走査線のような暗い線が入り、先ほど線の間が広い
            z0, z1 = p.V[:, 2].max(), p.V[:, 2].min()
            t = np.clip((z0 - X[:, 2]) / max(z0 - z1, 1e-6), 0, 1)
            col = np.array(ramp)[np.clip((t * 4.6).astype(int), 0, 4)]
            per = 0.55 + t * 0.6
            col[((X[:, 1] % per) < 0.13) & (t > 0.12)] = np.array(pal['scan'])
            col[d < 0.06] = np.array(ramp[0])
            return _rgba(col), glow
        lv = SK.level(p, X, fi, len(ramp), 0.0, 1.0)
        lv = np.where(S.rim(d, 0.3), lv + 0.7, lv)
        col = np.array(ramp)[S.q(lv, len(ramp))]
        if mat == 'sh':
            # 上から下へ流れる濡れた筋: 間をあけた細い縦の線（長さは位置で変える）
            u = X[:, 0] * 1.0 + X[:, 2] * 0.7
            line = np.abs((u % 1.9) - 0.95) < 0.11
            seg = ((X[:, 1] + np.floor(u / 1.9) * 2.3) % 5.0) < 2.6
            col[line & seg] = np.array(pal['wet'])
            if nm == 'torso':
                # 胸の真ん中の空洞（心のない影）: 暗い楕円と縁の濡れた照り
                r = np.hypot((X[:, 0]) / 1.3, (X[:, 1] - 19.2) / 1.6)
                front = X[:, 2] > 0.6
                col[front & (r < 1.0)] = np.array(pal['hr'][0])
                col[front & (np.abs(r - 1.12) < 0.12)] = np.array(pal['wet'])
        if mat == 'hr':
            col[np.abs((X[:, 0] * 2.2 + X[:, 2] * 1.3) % 1.6 - 0.8) < 0.12] = np.array(ramp[4])
        if nm == 'skull' and n[2] > 0.3:
            for s in (-1, 1):
                col[np.hypot(X[:, 0] - s * 0.8, X[:, 1] - 25.9) < 0.28] = np.array(pal['ey'])
        if mat == 'sc':
            col[np.abs(((X[:, 1] * 1.4 + X[:, 0] * 0.5) % 3.2) - 1.6) < 0.14] = np.array(ramp[0])
            col[d < 0.1] = np.array(ramp[0])
        if mat == 'pd':
            if n[1] > 0.4:
                c = p.V.mean(0)
                r = np.hypot(X[:, 0] - c[0], X[:, 2] - c[2])
                rmax = np.hypot(p.V[:, 0] - c[0], p.V[:, 2] - c[2]).max()
                col[r > rmax * 0.78] = np.array(pal['rim'])
                col[np.abs(r - rmax * 0.45) < 0.12] = np.array(ramp[4])
        return _rgba(col), glow
    return paint


def pal_sheet(out):
    import psha_gen as G
    tiles = []
    F = G.build()
    prepare(F)
    for key, pal in PALETTES.items():
        atlas, glow, uvs = K.bake(F, painter_for(pal), 2.0, (512, 512))
        row = [K.render(F, yaw, pit, (300, 320), 8.0, G.VIEW_C, atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255)) for yaw, pit in ((150, 8), (-30, 12))]
        tiles.append((pal['name'], row))
    sheet = Image.new('RGBA', (610 * 3, 350), (20, 22, 30, 255))
    dr = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 18)
    for i, (nm, row) in enumerate(tiles):
        dr.text((i * 610 + 6, 4), nm, fill=(230, 230, 230), font=font)
        for j, im in enumerate(row):
            sheet.paste(im, (i * 610 + j * 300, 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    if sys.argv[1] == 'pal':
        pal_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/past_shadow_mesh_pal_1204.png'))
