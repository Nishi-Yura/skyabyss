# -*- coding: utf-8 -*-
"""始祖（founder）の箱の模型のラフ（12/02、手順 1・組 other03）。
  python -I tools/models/mob/founder_final.py <出力フォルダ>
終章の隠れた主（doc 53「やっつめ」。FounderBoss、技のアニメ 18）。前は -Z。骨は今の geo のまま（竿の鐘 sw_clapper・腰の小鐘 sw_hipbell0〜4 は各自の支点から下がる）。
形: 雲の喪章の霧の巡礼。細く背の高い体、後ろ上へ反って長く尖る頭巾（大きな形の崩し）、黒いレースの面に白く描いた目。
裾は大小の雲の塊に崩れて溶ける。黒いレースの肩掛けと背の透けるレースの垂れ、右肩から左腰への黒い襷（非対称）。右手に鉤の竿と鐘、左腰に小鐘 5 つ。
色: 灰白の雲 / 黒いレース / 真鍮の鐘 / 黒い竿。白い羽根は PaperCutLayer が降らせるので箱にしない。
光る所: 竿の鐘の舌と鐘の口の内（「やっつめは鐘の中」）。目は白く描くが光らせない（doc 53 の光る目からの変更）。
段の絵 _s1・_s2 は founder_pilgrim.py と同じ式で暗くした写し（光る画素はそのまま）。
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror, build  # noqa: E402
from ash_kit import draw, check, ramp, rod_x, rod_z  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/founder_lowpoly.geo.json'

MATS = {
    'cw': {'ramp': ramp('#5c5e6a', '#eef0f6'), 'pat': 'plain', 'noise': 0.5},     # 雲の体
    'lc': {'ramp': ramp('#050407', '#3a3642'), 'pat': 'plain', 'noise': 0.3},     # 黒いレース
    'br': {'ramp': ramp('#4a3010', '#ffeaa8'), 'pat': 'metal', 'noise': 0.2},     # 真鍮
    'wd': {'ramp': ramp('#0c0a0c', '#3c3438'), 'pat': 'wood', 'noise': 0.3},      # 黒い竿
    'gl': {'ramp': ramp('#ffd870', '#fffbe8'), 'pat': 'plain', 'noise': 0.2, 'glow': True},
    'lx': {'ramp': ['#000000'] * 8, 'pat': 'clear'},                               # 透けるレース
}
P = {'k': '#050407', 'K': '#1a1820', 'l': '#2a2632', 'W': '#f4f6ff', 'w': '#b8bccb', 's': '#8a8e9e',
     'Y': '#fff6d0', 'y': '#ffd870', 'b': '#5a3c12'}
GLOW = 'Yy'


def cloud(x, y, w, h):
    """雲: 上の縁が明るく、ゆるい丸い影の帯"""
    if y == 0:
        return 'W'
    if (x + 2 * y) % 13 == 0 and y > 1:
        return 's'
    return '.'


def lace(x, y, w, h):
    """レース: 菱の網目（黒地に暗い灰の線）"""
    return 'l' if (x + y) % 4 == 0 or (x - y) % 4 == 0 else '.'


def lace_clear(x, y, w, h):
    """透けるレースの垂れ: 網目だけ残し、下の縁はぎざぎざ"""
    if y > h - 1 - (x * 5) % 4:
        return '.'
    if y < 2:
        return 'k'
    return 'k' if (x + y) % 4 == 0 or (x - y) % 4 == 0 else '.'


def founder():
    b = []
    # ================= 体（雲）
    torso = Box('torso', 'body', [-3.6, 17.0, -2.2], [3.6, 29.0, 2.2], 'cw')
    sk1 = Box('skirt_hi', 'body', [-4.2, 9.0, -2.7], [4.2, 18.0, 2.8], 'cw')
    sk2 = Box('skirt_lo', 'body', [-5.2, 3.6, -3.4], [5.2, 10.0, 3.6], 'cw')
    for x in (torso, sk1, sk2):
        for f in ('north', 'south', 'east', 'west'):
            draw(x, f, cloud)
    # 裾の雲の塊（大小・高さ違い。左右と前後に散らす）
    puffs = [((-6.8, 0.0, -4.2), (-1.4, 4.2, 1.8)), ((-1.8, 0.4, -2.8), (5.6, 3.8, 4.6)),
             ((1.6, 1.8, -4.8), (7.2, 5.6, 0.4)), ((-6.0, 2.6, 1.2), (-0.6, 6.0, 5.0)),
             ((3.4, 3.6, 1.4), (6.4, 6.4, 4.4)), ((-7.6, 3.4, -2.0), (-5.0, 6.0, 1.0))]
    for i, (a, c) in enumerate(puffs):
        p = Box(f'puff{i}', 'body', a, c, 'cw')
        for f in ('north', 'south', 'east', 'west'):
            draw(p, f, cloud)
        b.append(p)
    b += [torso, sk1, sk2]

    # ================= 頭（頭巾は後ろ上へ反って長く尖る）
    hood = Box('hood', 'head', [-3.4, 29.6, -3.2], [3.4, 37.0, 3.6], 'cw')
    for f in ('east', 'west', 'south'):
        draw(hood, f, cloud)
    brim = Box('hood_brim', 'head', [-3.9, 35.6, -4.3], [3.9, 37.6, -1.0], 'cw')
    mask = Box('mask', 'head', [-2.7, 30.2, -3.6], [2.7, 35.8, -3.1], 'lc')

    def mask_face(x, y, w, h):
        # 白く描いた目（下向きの弧）と、目の下に垂れる涙の線
        for ex in (2, w - 3):
            if (y == 5 and abs(x - ex) <= 1) or (y == 4 and abs(x - ex) == 2):
                return 'W'
        return lace(x, y, w, h)
    draw(mask, 'north', mask_face)
    h2 = rod_x('hood_sweep', 'head', [0, 34.6, 0.6], [0, 39.6, 7.6], 6.0, 5.4, 'cw')
    h3 = rod_x('hood_sweep2', 'head', [0, 38.6, 6.6], [0, 41.2, 13.0], 4.2, 3.6, 'cw')
    h4 = rod_x('hood_tip', 'head', [0, 40.4, 12.2], [0, 41.8, 17.4], 2.0, 1.8, 'cw')
    for x in (h2, h3, h4):
        for f in ('east', 'west'):
            draw(x, f, cloud)
    b += [hood, brim, mask, h2, h3, h4]

    # ================= 腕（袖の口が広い。手は黒いレースの手袋）
    sl = Box('sleeve_l', 'arm_l', [-6.4, 18.0, -2.0], [-3.4, 29.2, 1.6], 'cw')
    cuff = Box('cuff_l', 'arm_l', [-6.9, 14.6, -2.6], [-2.9, 18.4, 2.1], 'cw')
    for x in (sl, cuff):
        for f in ('north', 'south', 'east', 'west'):
            draw(x, f, cloud)
    cb = Box('cuffband_l', 'arm_l', [-7.0, 17.8, -2.7], [-2.8, 18.6, 2.2], 'lc')
    b += [cb, mirror(cb, 'cuffband_r', 'arm_r')]
    hand = Box('hand_l', 'arm_l', [-6.0, 13.2, -1.8], [-3.8, 15.0, 1.2], 'lc')
    b += [sl, cuff, hand, mirror(sl, 'sleeve_r', 'arm_r'), mirror(cuff, 'cuff_r', 'arm_r'), mirror(hand, 'hand_r', 'arm_r')]

    # ================= 黒いレースの肩掛け・背の垂れ・襷
    shw = Box('shawl', 'shawl', [-4.6, 26.4, -2.8], [4.6, 29.8, 2.9], 'lc')
    for f in ('north', 'south', 'east', 'west', 'up'):
        draw(shw, f, lace)
    veil = Box('veil_back', 'shawl', [-4.2, 7.0, 3.0], [4.2, 26.6, 3.0], 'lx', rim=False)
    draw(veil, 'north', lambda x, y, w, h: lace_clear(w - 1 - x, y, w, h))
    draw(veil, 'south', lace_clear)
    band = Box('band_fl', 'shawl', [-3.2, 13.0, -2.9], [-2.0, 26.6, -2.6], 'lc')
    sash = rod_z('sash', 'shawl', [3.6, 28.0, -3.0], [-4.0, 17.0, -3.0], 0.5, 1.6, 'lc')
    sash_b = rod_z('sash_b', 'shawl', [3.6, 28.0, 2.8], [-4.0, 17.0, 2.8], 0.5, 1.6, 'lc')
    b += [shw, veil, band, mirror(band, 'band_fr'), sash, sash_b]

    # ================= 腰の小鐘（hipbell の紐 + 各 sw_hipbell の支点から下がる）
    cord = Box('bell_cord', 'hipbell', [-7.0, 18.9, -3.5], [-1.0, 19.7, 0.3], 'br')
    b.append(cord)
    piv = {0: (-6.3973, 19.2, -0.9871), 1: (-5.5422, 18.0, -2.4681), 2: (-3.9353, 19.2, -3.053),
           3: (-2.3283, 18.0, -2.4681), 4: (-1.4733, 19.2, -0.9871)}
    for i, (px, py, pz) in piv.items():
        bn = f'sw_hipbell{i}'
        b.append(Box(f'hb_hook{i}', bn, [px - 0.25, py - 0.9, pz - 0.25], [px + 0.25, py + 0.1, pz + 0.25], 'br'))
        bell = Box(f'hb_bell{i}', bn, [px - 0.85, py - 2.6, pz - 0.85], [px + 0.85, py - 0.8, pz + 0.85], 'br')
        lip = Box(f'hb_lip{i}', bn, [px - 1.1, py - 3.0, pz - 1.1], [px + 1.1, py - 2.4, pz + 1.1], 'br')
        b += [bell, lip]

    # ================= 竿（鉤の頭に鐘を吊る）
    pole = Box('pole', 'pole', [5.4, 0.6, -2.4], [6.6, 45.4, -1.2], 'wd')
    crook = Box('crook', 'pole', [5.4, 45.0, -2.4], [9.0, 46.4, -1.2], 'wd')
    hook = Box('crook_down', 'pole', [7.8, 44.2, -2.4], [9.0, 45.4, -1.2], 'wd')
    ferrule = Box('pole_ferrule', 'pole', [5.2, 0.0, -2.6], [6.8, 2.2, -1.0], 'br')
    b += [pole, crook, hook, ferrule]
    cx, cy, cz = 8.3629, 44.3925, -1.7954
    chain = Box('bell_chain', 'sw_clapper', [cx - 0.25, cy - 3.4, cz - 0.25], [cx + 0.25, cy, cz + 0.25], 'br')
    bell = Box('bell', 'sw_clapper', [cx - 1.8, cy - 8.2, cz - 1.8], [cx + 1.8, cy - 3.2, cz + 1.8], 'br')
    for f in ('north', 'south', 'east', 'west'):
        draw(bell, f, lambda x, y, w, h: 'b' if y == 3 else 'W' if y == 0 else '.')
    mouth = Box('bell_mouth', 'sw_clapper', [cx - 2.3, cy - 9.0, cz - 2.3], [cx + 2.3, cy - 7.8, cz + 2.3], 'br')
    draw(mouth, 'down', lambda x, y, w, h: 'b' if x in (0, w - 1) or y in (0, h - 1) else 'Y' if 2 <= x < w - 2 and 2 <= y < h - 2 else 'y')
    tongue = Box('bell_tongue', 'sw_clapper', [cx - 0.5, cy - 10.6, cz - 0.5], [cx + 0.5, cy - 8.6, cz + 0.5], 'gl')
    b += [chain, bell, mouth, tongue]
    return b


def art_pal(boxes):
    for x in boxes:
        x.art = {f: (ln, P, GLOW) for f, (ln, _, _) in x.art.items()}
    return boxes


def stages(out, name):
    """段の絵: founder_pilgrim.py と同じ式（段 2 = ×0.82 少し青、段 3 = ×0.62）。光る画素はそのまま"""
    base = np.asarray(Image.open(out / f'{name}_F.png').convert('RGBA')).astype(float)
    gm = np.asarray(Image.open(out / f'{name}_glow.png').convert('RGBA'))[..., 3] > 40
    for suf, k, tint in (('_s1', 0.82, (0.94, 0.96, 1.04)), ('_s2', 0.62, (0.9, 0.9, 1.08))):
        a = base.copy()
        a[..., :3] = np.clip(a[..., :3] * k * np.array(tint), 0, 255)
        a[gm, :3] = base[gm, :3]
        Image.fromarray(a.astype(np.uint8), 'RGBA').save(out / f'{name}{suf}_F.png')


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    m = art_pal(founder())
    check(m, MATS)
    print(build(m, MATS, BONES, out / 'founder_F.geo.json', out / 'founder_F.png', 2,
                'geometry.founder_lowpoly', glow_png=out / 'founder_glow.png'))
    stages(out, 'founder')
