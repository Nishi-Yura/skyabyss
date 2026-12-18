# -*- coding: utf-8 -*-
"""塔の主のメッシュの絵（12/04）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/twms_paint.py pal [<出力.png>]     # 配色 3 案の一覧（斜め前・斜め後ろ）
黒い石に「星の傷」の青白いジグザグの割れ目（光る）。左腕の黒い石には紫の筋（光らない）。白い面に縦に裂ける口と金の歯。
右の肩当ての上に金の縫い目。門の内は夜空（濃紺の中心と外の紺）に光る星の点。羽は白く、真ん中に金の軸。核と冠の宝石と合図の印は青白く光る。
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
import meshkit as K  # noqa: E402
from abfl_paint import _lv  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
PICK = 1
ATLAS = (1024, 2048)  # 体が大きく 1024 角に収まらない
RC = np.array((0.0, 112.8, 98.4))
CRACKED = ('hip', 'trunk', 'chest', 'waist', 'trap', 'hood', 'pau_l', 'pau_l2', 'rring', 'hl', 'ra', 'rb', 'plate_r', 'plate_l', 'hand_l')
VEINED = ('ua_l', 'fa_l', 'hand_l', 'elbow_l')

PALETTES = {
    1: dict(name='1 青みの黒い石・生成りの白・金・青白の星の傷',
            bk=[(13, 12, 20), (27, 26, 38), (44, 43, 61), (66, 64, 86)],
            bd=[(7, 6, 11), (16, 15, 24), (27, 26, 39), (42, 41, 56)],
            wh=[(148, 141, 127), (189, 182, 164), (221, 214, 195), (244, 239, 224)],
            cw=[(141, 134, 116), (182, 175, 155), (216, 209, 189), (241, 236, 220)],
            gd=[(102, 67, 18), (160, 115, 35), (211, 169, 69), (248, 224, 138)],
            ir=[(18, 17, 22), (35, 34, 43), (56, 55, 66), (83, 81, 94)],
            mo=[(8, 3, 6), (22, 7, 12), (38, 13, 20), (56, 20, 30)],
            st=(188, 220, 255), st2=(244, 251, 255), vein=(91, 54, 144), vein2=(138, 92, 200),
            sky=(12, 18, 48), sky2=(22, 32, 74), teeth=(232, 196, 96)),
    2: dict(name='2 灰黒の石・白・赤銅・白金の傷',
            bk=[(30, 28, 30), (50, 48, 52), (74, 72, 78), (102, 100, 108)],
            bd=[(16, 15, 17), (30, 29, 32), (46, 45, 50), (64, 63, 70)],
            wh=[(160, 158, 152), (200, 198, 192), (228, 226, 220), (248, 247, 244)],
            cw=[(150, 148, 142), (190, 188, 182), (220, 218, 212), (244, 243, 238)],
            gd=[(96, 44, 26), (140, 70, 40), (184, 104, 62), (222, 146, 96)],
            ir=[(18, 17, 22), (35, 34, 43), (56, 55, 66), (83, 81, 94)],
            mo=[(8, 3, 6), (22, 7, 12), (38, 13, 20), (56, 20, 30)],
            st=(255, 232, 190), st2=(255, 250, 236), vein=(91, 54, 144), vein2=(138, 92, 200),
            sky=(26, 14, 20), sky2=(48, 26, 36), teeth=(222, 146, 96)),
    3: dict(name='3 紫の黒い石・白・金・紫の星の傷',
            bk=[(20, 12, 30), (36, 24, 50), (56, 40, 74), (82, 62, 104)],
            bd=[(10, 6, 16), (20, 14, 30), (32, 24, 46), (48, 38, 64)],
            wh=[(148, 141, 127), (189, 182, 164), (221, 214, 195), (244, 239, 224)],
            cw=[(141, 134, 116), (182, 175, 155), (216, 209, 189), (241, 236, 220)],
            gd=[(102, 67, 18), (160, 115, 35), (211, 169, 69), (248, 224, 138)],
            ir=[(18, 17, 22), (35, 34, 43), (56, 55, 66), (83, 81, 94)],
            mo=[(8, 3, 6), (22, 7, 12), (38, 13, 20), (56, 20, 30)],
            st=(214, 176, 255), st2=(248, 238, 255), vein=(91, 54, 144), vein2=(138, 92, 200),
            sky=(20, 10, 40), sky2=(36, 20, 66), teeth=(232, 196, 96)),
}


def _uv(X, n):
    a = np.argmax(np.abs(n))
    if a == 1:
        return X[:, 0], X[:, 2]
    if a == 0:
        return X[:, 2], X[:, 1]
    return X[:, 0], X[:, 1]


def _tri(x):
    return np.abs((x % 2.0) - 1.0)


def _zig(u, v, step, amp, per, off=0.0):
    f = u + amp * _tri(v / per + off)
    return np.abs(((f + off * 17.0) % step) - step / 2)


def painter_for(pal, stage=None):
    def paint(p, X, n, d, fi):
        k = len(X)
        nm = p.name
        mat = p.mat
        glow = np.zeros(k, bool)
        if mat == 'st':
            col = np.tile(np.array(pal['st']), (k, 1))
            col[d < 0.1] = np.array(pal['st2'])
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), np.ones(k, bool)
        if mat == 'sk':
            r = np.hypot(X[:, 0] - RC[0], X[:, 1] - RC[1])
            col = np.tile(np.array(pal['sky2']), (k, 1))
            col[r < 38] = np.array(pal['sky'])
            # 星: 格子の中で少しずらした点
            gx, gy = (X[:, 0] + 200) / 9.0, (X[:, 1] + 200) / 9.0
            ix, iy = np.floor(gx), np.floor(gy)
            h = ((ix * 73 + iy * 151) % 17)
            sx, sy = gx - ix - (0.2 + (h % 5) * 0.14), gy - iy - (0.2 + (h % 3) * 0.25)
            star = (h < 5) & (np.hypot(sx, sy) < np.where(h < 2, 0.16, 0.09))
            col[star] = np.array(pal['st2'])
            glow |= star
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
        ramp = pal[mat] if mat in pal else pal['bk']
        lv = np.full(k, _lv(n, len(ramp), 0.0))
        col = np.array(ramp)[np.clip(lv, 0, len(ramp) - 1)]
        u, v = _uv(X, n)
        if nm in CRACKED:
            off = (sum(map(ord, nm)) % 7) * 0.31
            z = _zig(u, v, 31.0, 7.0, 9.0, off)
            edge = z < 1.0
            core = z < 0.5
            col[edge] = np.array(ramp[0])
            col[core] = np.array(pal['st'])
            glow |= core
        if nm in VEINED:
            z = _zig(v, u, 17.0, 4.0, 5.0, 0.4)
            col[z < 0.8] = np.array(pal['vein'])
            col[z < 0.35] = np.array(pal['vein2'])
        if mat in ('wh', 'cw', 'gd'):
            col[d < 0.04] = np.array(ramp[3])
        if nm in ('mask', 'chin') and n[2] < -0.3:
            slit = np.abs(X[:, 0]) < 2.6
            col[slit] = np.array(pal['mo'][1])
            tooth = slit & (np.abs(X[:, 0]) > 0.9) & ((X[:, 1] % 3.0) < 1.6)
            col[tooth] = np.array(pal['teeth'])
            if nm == 'mask':
                col[(X[:, 1] > 126) & slit] = np.array(ramp[1])   # 口は面の下半分だけ
        if nm == 'pau_r' and n[1] > 0.5:
            col[(np.abs(((X[:, 0] - 16) % 6.0) - 3.0) < 0.5) & ((X[:, 2] % 4.0) < 2.0)] = np.array(pal['gd'][3])
        if nm.startswith('fth'):
            a = p.V[0] - RC
            ax = np.array((a[0], a[1], 0.0))
            ax = ax / (np.linalg.norm(ax) + 1e-9)
            q = X - RC
            side = np.abs(q[:, 0] * ax[1] - q[:, 1] * ax[0])
            col[side < 0.8] = np.array(pal['gd'][2])
        if nm.startswith('frag'):
            z = _zig(u, v, 7.0, 2.0, 3.0, 0.2)
            col[z < 0.45] = np.array(pal['st'])
            glow |= z < 0.45
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
    return paint


def pal_sheet(out):
    import twms_gen as G
    tiles = []
    F = G.build()
    for key, pal in PALETTES.items():
        atlas, glow, uvs = K.bake(F, painter_for(pal), 2.0, ATLAS)
        row = [K.render(F, yaw, pit, (300, 380), 1.1, G.VIEW_C, atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255)) for yaw, pit in ((-25, 6), (155, 8))]
        tiles.append((pal['name'], row))
    sheet = Image.new('RGBA', (610 * 3, 410), (20, 22, 30, 255))
    dr = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    for i, (nm, row) in enumerate(tiles):
        dr.text((i * 610 + 6, 4), nm, fill=(230, 230, 230), font=font)
        for j, im in enumerate(row):
            sheet.paste(im, (i * 610 + j * 300, 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    if sys.argv[1] == 'pal':
        pal_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/tower_master_mesh_pal_1204.png'))

TEX_STAGES = ('_s1', '_s2')  # 月の段の絵（描き手が段 2・3 で <名前>_s1/_s2.png を読む。今は段で肌を変えない）
