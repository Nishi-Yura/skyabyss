# -*- coding: utf-8 -*-
"""白殻の主のメッシュの絵（12/04）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/lsalt_paint.py pal [<出力.png>]     # 配色 3 案の一覧
殻: 成長の筋（管の節）は 1 段暗い線、渦に沿う暗い帯 2 本、渦どうしの継ぎ目（縫合線）だけが光る。口の奥は暗い。
肉: 蝸牛の肌の網目（斜めの格子の溝）。足の裏の縁は暗い縞。光る所は縫合線と眼の筋だけ（発光マスク）。
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
import meshkit as K  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
L = K._unit([-0.45, 0.8, -0.55])
PICK = 1  # 白い塩の殻・珊瑚の光（塩の王の青緑と別系統）

PALETTES = {
    1: {'name': '1 白い塩の殻・灰紫の肉・珊瑚の光',
        'sh': [(92, 84, 98), (146, 138, 144), (196, 190, 186), (226, 222, 214), (246, 244, 236)],
        'bd': [(78, 64, 74), (108, 90, 96), (138, 118, 120)],
        'lp': [(86, 66, 78), (124, 100, 108), (164, 138, 140), (196, 174, 170)],
        'ha': [(176, 174, 194), (218, 216, 230), (240, 240, 246), (255, 255, 255)],
        'fl': [(36, 30, 44), (58, 50, 68), (84, 74, 94), (112, 100, 120)],
        'mn': [(26, 20, 32), (44, 36, 52), (64, 54, 74), (88, 76, 98)],
        'sk': [(10, 8, 12), (22, 16, 24)],
        'gl': [(236, 96, 104), (255, 160, 146), (255, 226, 208)]},
    2: {'name': '2 象牙の殻と錆の帯・黒い肉・琥珀の光',
        'sh': [(96, 82, 64), (152, 134, 104), (200, 184, 150), (226, 214, 182), (242, 234, 208)],
        'bd': [(86, 46, 28), (122, 66, 38), (152, 90, 52)],
        'lp': [(110, 60, 40), (150, 88, 56), (190, 124, 80), (220, 162, 110)],
        'ha': [(150, 146, 140), (200, 196, 188), (230, 228, 220), (250, 250, 244)],
        'fl': [(26, 22, 22), (44, 38, 36), (66, 58, 54), (92, 82, 74)],
        'mn': [(18, 14, 14), (32, 26, 24), (50, 42, 38), (72, 62, 54)],
        'sk': [(8, 6, 6), (18, 14, 12)],
        'gl': [(240, 150, 40), (255, 200, 90), (255, 240, 180)]},
    3: {'name': '3 灰白の殻・藍の肉・淡い紫の光',
        'sh': [(80, 86, 104), (134, 140, 154), (184, 188, 196), (216, 218, 222), (238, 238, 240)],
        'bd': [(60, 66, 92), (88, 96, 124), (118, 126, 150)],
        'lp': [(70, 66, 120), (104, 98, 156), (146, 140, 190), (190, 184, 220)],
        'ha': [(150, 156, 176), (198, 204, 218), (228, 232, 240), (250, 252, 255)],
        'fl': [(22, 28, 48), (36, 46, 72), (54, 66, 98), (76, 90, 124)],
        'mn': [(14, 18, 34), (26, 32, 54), (40, 48, 74), (58, 68, 98)],
        'sk': [(6, 8, 14), (14, 18, 28)],
        'gl': [(170, 120, 255), (206, 170, 255), (236, 222, 255)]},
}


def _lv(n, steps, bias=0.0):
    lum = 0.40 + 0.52 * max(0.0, float(np.dot(n, L))) + 0.10 * float(n[1]) + bias
    return int(np.clip(round(lum * (steps - 1)), 0, steps - 1))


_AX = {}


def _axis():
    if 'pts' not in _AX:
        import lsalt_gen as G
        pts, rad = G.shell_axis(G.PICK_V)
        # 細かくする（4 倍）
        fp, fr, fi = [], [], []
        for i in range(len(pts) - 1):
            for t in np.linspace(0, 1, 4, endpoint=False):
                fp.append(pts[i] * (1 - t) + pts[i + 1] * t)
                fr.append(rad[i] * (1 - t) + rad[i + 1] * t)
                fi.append(i + t)
        fp.append(pts[-1]); fr.append(rad[-1]); fi.append(len(pts) - 1)
        T, N, B = K.frames(np.array(fp), G.SHELLS[G.PICK_V]['w'])
        _AX.update(pts=np.array(fp), rad=np.array(fr), idx=np.array(fi), N=np.array(N), B=np.array(B), n=len(pts))
    return _AX


def _shell_marks(X):
    """殻の画素ごとに: 縫合線か・成長の筋か・帯か・口の奥か。"""
    A = _axis()
    D = np.linalg.norm(X[:, None, :] - A['pts'][None, :, :], axis=2) - A['rad'][None, :]
    near = np.argmin(D, 1)
    # 1 巻きほど離れた芯（ほかの渦）の面までの距離
    per = 18 * 4
    k = np.arange(len(A['pts']))
    far = np.abs(k[None, :] - near[:, None]) > per * 0.55
    Dfar = np.where(far, D, 1e9).min(1)
    suture = Dfar < 0.9
    t = A['idx'][near]
    rib = (np.abs(t - np.round(t / 3) * 3) < 0.16) & (t < A['n'] - 4)
    v = X - A['pts'][near]
    ang = np.arctan2((v * A['B'][near]).sum(1), (v * A['N'][near]).sum(1))
    band = (np.abs(np.sin(ang * 1.0 + 0.9)) < 0.16) | (np.abs(np.sin(ang * 1.0 - 0.6)) < 0.09)
    inner = t > A['n'] - 1.2
    suture &= t > A['n'] * 0.38  # 中心の小さな巻きは光らせない
    return suture, rib, band, inner


def painter_for(pal):
    ext = {}

    def paint(p, X, n, d, fi):
        k = len(X)
        mat = p.mat if (p.mat in pal or p.mat == 'cr') else 'fl'
        ramp = pal['ha'] if mat == 'cr' else pal[mat]
        glow = np.zeros(k, bool)
        if mat == 'gl':
            lv = np.where(d < 0.4, 1, 2)
            col = np.array(ramp)[lv]
            glow[:] = True
            return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
        bias = {'mn': -0.04, 'fl': -0.02, 'ha': 0.06}.get(mat, 0.0)
        lv = np.full(k, _lv(n, len(ramp), bias))
        wide = d.max() > 1.1 if np.isfinite(d).any() else False
        if wide:
            lv = np.where(d < 0.5, lv - 1, lv)
        col = None
        if p.name == 'shell':
            suture, rib, band, inner = _shell_marks(X)
            lv = np.where(rib, lv - 1, lv)
            col = np.array(ramp)[np.clip(lv, 0, len(ramp) - 1)]
            bl = np.clip(lv - 1, 0, 2)
            col[band & ~rib] = np.array(pal['bd'])[bl[band & ~rib]]
            col[inner] = pal['sk'][1]
            col[suture & ~inner] = pal['gl'][0]
            glow = suture & ~inner
        if mat in ('fl', 'mn') and p.name not in ext:
            ext[p.name] = (p.V.min(0), p.V.max(0))
        if mat == 'fl':
            g = ((X[:, 0] + X[:, 2] * 0.8 + X[:, 1] * 0.5) % 2.6 < 0.32) | ((X[:, 0] - X[:, 2] * 0.8 + X[:, 1] * 0.5) % 2.6 < 0.32)
            lv = np.where(g, lv - 1, lv)
            if p.name == 'neckb':
                belly = n[2] < -0.35  # 前（腹）は 1 段明るい
                lv = np.where(belly, lv + 1, lv)
                groove = (~belly) & ((np.abs(X[:, 0]) % 2.4) < 0.4)  # 背の縦の溝
                lv = np.where(groove, lv - 1, lv)
            if p.name in ('foot', 'tailf'):
                lo, hi = ext[p.name]
                edge = X[:, 1] < 1.6
                lv = np.where(edge & ((X[:, 2] % 2.0) < 0.6), lv - 1, lv)
        if col is None:
            col = np.array(ramp)[np.clip(lv, 0, len(ramp) - 1)]
        if mat == 'ha' and len(p.V) == 8:  # 骸晶: 面ごとに縁が明るく、内へ階段にくぼむ四角の筋、芯は珊瑚に光る
            o = p.V[0]
            ax = [p.V[i] - o for i in np.argsort(np.linalg.norm(p.V - o, axis=1))[1:4]]  # 角から最も近い 3 点 = 3 つの辺（立方体なので順序によらない）
            loc = np.stack([((X - o) @ a) / (a @ a) * 2 - 1 for a in ax], 1)
            fa = np.argmax(np.abs(loc), 1)
            uv = np.abs(loc.copy())
            uv[np.arange(k), fa] = 0
            m = uv.max(1)
            step = (np.abs(m - 0.62) < 0.07) | (np.abs(m - 0.36) < 0.07)
            col[m > 0.84] = ramp[-1]
            col[step] = ramp[0]
            core = m < 0.17
            col[core] = pal['gl'][0]
            glow = glow | core
        if mat == 'cr':  # 塩の殻（ひだ・疣）: 白い塩、下は紫の肉が透ける
            col = np.array(pal['ha'])[np.clip(lv, 0, 3)]
            col[n[1] < -0.3] = pal['mn'][2]
        if mat == 'fl' and p.name in ('neckb', 'foot', 'tailf', 'hcap', 'snout'):  # 塩の粒が肌に点々と付く
            gr = (np.abs(((X[:, 0] * 1.7 + X[:, 2] * 0.6) % 3.1) - 1.55) > 1.35) & (np.abs(((X[:, 1] * 1.3 + X[:, 2] * 0.9) % 2.9) - 1.45) > 1.25) & (n[1] > -0.2)
            col[gr] = pal['ha'][1]
        if mat == 'fl' and p.name in ('foot', 'tailf'):
            col[X[:, 1] < 0.9] = pal['sk'][1]  # 足の裏は暗い
        return np.concatenate([col, np.full((k, 1), 255)], 1).astype(np.uint8), glow
    return paint


def pal_sheet(F, out):
    tiles = []
    for key, pal in PALETTES.items():
        atlas, glow, uvs = K.bake(F, painter_for(pal), 2.0, (1024, 1024))
        row = [K.render(F, yaw, pit, (360, 440), 4.6, (-2, 28, 0), atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255))
               for yaw, pit in ((-30, 8), (140, 10))]
        tiles.append((pal['name'], row))
    sheet = Image.new('RGBA', (730 * 3, 470), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 18)
    for i, (nm, row) in enumerate(tiles):
        d.text((i * 730 + 6, 4), nm, fill=(230, 230, 230), font=font)
        for j, im in enumerate(row):
            sheet.paste(im, (i * 730 + j * 360, 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    import lsalt_gen as G
    if sys.argv[1] == 'pal':
        pal_sheet(G.build(), sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/lord_salt_mesh_pal_1204.png'))
