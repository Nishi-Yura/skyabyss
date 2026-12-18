# -*- coding: utf-8 -*-
"""影の綴じ手（shadow_stitcher）の箱のラフ（12/02、手順 1 の組 moon05）。
  python -I tools/models/mob/shadow_stitcher_final.py <出力フォルダ>
新月の谷の暗がりに住む細い人影（doc 46 の 4.3 案 C 裂けた帯の影）。暗がりから長い腕を伸ばして獲物を引き寄せる。
形: 細い胸から下が 5 本の影の帯に裂けて床まで垂れ（脚はない）、帯の端を銀の綴じ糸が横に縫い留める。
頭は空ろな八角の輪で、中に星の目が一つ浮く。腕は膝まで届くほど長く、指は細く長い 3 本の爪。
色: 体は藍の墨（帯の縁に明るい線）/ 差し色は綴じ糸の銀（肩・帯の端・胸の縫い目）/ 光る所は輪の中の星の目だけ（淡い青白）。
前は -Z、左は -X、1 単位 = 2 画素。骨は今の geo のまま。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror, build  # noqa: E402
from ash_kit import draw, check, rod_z, ramp  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/shadow_stitcher_lowpoly.geo.json'

MATS = {
    'sk': {'ramp': ramp('#07080f', '#3a4060'), 'noise': 0.25},
    'bd': {'ramp': ramp('#05060c', '#2c3352'), 'pat': 'cloth', 'noise': 0.2},
    'th': {'ramp': ramp('#5c6276', '#eef2fa'), 'pat': 'metal', 'noise': 0.15},
    'st': {'ramp': ramp('#a8c4ff', '#ffffff'), 'noise': 0.0, 'glow': True},
    'cl': {'ramp': ['#000000'] * 8, 'pat': 'clear'},
}
P = {
    'k': '#03040a', 'd': '#0c0e1a', 'm': '#1a1f33', 'w': '#46507a', 'W': '#7a86b4',
    's': '#c4cad8', 'S': '#f2f5fc', 'x': '#6a7088',
    'g': '#9ab8ff', 'G': '#ffffff',
}


def band_art(seed):
    """帯の面: 縁の明るい線・中の暗い筋・ところどころ銀の × の縫い目"""
    def fn(x, y, w, h):
        if y == 0:
            return 'w'
        if y == h - 1:
            return 'k'
        k = x - (w - 7 - seed % 3 * 2)
        if k in (0, 1) and 0 < y < h - 1:
            return 's' if (k == 0) == (y % 2 == 0) else 'x'
        if y == h // 2 and (x + seed) % 9 < 5:
            return 'd'
        return '.'
    return fn


def frayed(seed):
    """帯の先のほつれ（透ける板）: 上は帯の続き、下へ裂けて細くなる"""
    cols = [6, 3, 8, 5, 7, 2]

    def fn(x, y, w, h):
        L = cols[(x + seed) % len(cols)]
        if y < L:
            return 'W' if (x == 0 or x == w - 1) and y < 2 else 'm'
        return ' '
    return fn


def model():
    b = []
    # ---- 胸: 細く、肩が角ばって張る。胸の中央に縦の縫い目
    chest = Box('chest', 'body', [-3.6, 21.6, -1.5], [3.6, 30.2, 1.5], 'sk')
    seam = lambda x, y, w, h: ('s' if y % 4 in (1, 2) and x in (w // 2 - 1, w // 2) and (x + y) % 2 == 0 else
                               'x' if y % 4 in (1, 2) and x in (w // 2 - 1, w // 2) else
                               'w' if y == 0 else '.')
    draw(chest, 'north', seam, P)
    draw(chest, 'south', seam, P)
    b.append(chest)
    b.append(Box('shoulders', 'body', [-4.6, 27.6, -1.3], [4.6, 30.0, 1.3], 'sk'))
    b.append(Box('waist', 'body', [-3.0, 19.6, -1.3], [3.0, 22.0, 1.3], 'bd'))
    b.append(Box('neck', 'body', [-0.7, 29.8, -0.7], [0.7, 33.6, 0.7], 'sk'))
    # ---- 帯: 腰から床へ 5 本。前後に互い違い、下ほど外へ開く（脚はない）
    bands = [(-2.5, -4.8, -0.55, 0, 2.6), (-1.25, -2.0, 0.55, 1, 5.2), (0.0, 0.6, -0.55, 2, 1.6), (1.25, 2.8, 0.55, 3, 4.4), (2.5, 5.0, -0.55, 4, 3.2)]
    for i, (x0, x1, z, sd, yb) in enumerate(bands):
        bd = rod_z(f'band{i}', 'body', [x0, 20.6, z], [x1, yb, z], 1.0, 2.0, 'bd')
        for f in ('north', 'south', 'up', 'down'):
            draw(bd, f, band_art(sd), P)
        b.append(bd)
        # 先のほつれ（帯の続きの透ける板。前後とも描く）
        top = yb + 0.4
        fr = Box(f'fray{i}', 'body', [x1 - 0.9, top - 3.4, z], [x1 + 0.9, top, z], 'cl', rim=False)
        draw(fr, 'north', frayed(sd), P)
        draw(fr, 'south', frayed(sd), P)
        b.append(fr)
    # 胸を斜めに巻く帯（前は右肩から、後ろは左肩から。銀の縫い目）
    for nm, a, c, z in (('sash_f', [-4.2, 29.6, -1.75], [3.8, 21.4, -1.75], -1.75), ('sash_b', [4.2, 29.6, 1.75], [-3.8, 21.4, 1.75], 1.75)):
        sa = rod_z(nm, 'body', a, c, 0.5, 1.8, 'bd')
        for f in ('north', 'south', 'up', 'down'):
            draw(sa, f, lambda x, y, w, h: 's' if y == h // 2 and x % 4 == 1 else 'x' if y == h // 2 and x % 4 == 2 else 'w' if y == 0 else '.', P)
        b.append(sa)
    # 帯の端を留める綴じ糸（横の糸を 2 本。前と後ろ）
    for nm, y in (('thread_hi', 13.0), ('thread_lo', 6.6)):
        for side, z in (('f', -1.25), ('b', 1.25)):
            b.append(Box(f'{nm}_{side}', 'body', [-3.6 - (13.0 - y) * 0.12, y, z - 0.15], [3.6 + (13.0 - y) * 0.12, y + 0.4, z + 0.15], 'th', rim=False))
    # ---- 頭: 空ろな八角の輪（中に星の目）
    cx, cy, R = 0.0, 36.2, 3.5
    pts = [(0.0, 3.5), (2.5, 2.5), (3.5, 0.0), (2.5, -2.5), (0.0, -3.5), (-2.5, -2.5), (-3.5, 0.0), (-2.5, 2.5)]
    for i in range(8):
        ax, ay = pts[i]
        bx, by = pts[(i + 1) % 8]
        # 継ぎ目が開かないよう、両端を少し延ばす
        dx, dy = bx - ax, by - ay
        L = (dx * dx + dy * dy) ** 0.5
        ex, ey = dx / L * 0.3, dy / L * 0.3
        r = rod_z(f'ring{i}', 'head', [cx + ax - ex, cy + ay - ey, 0], [cx + bx + ex, cy + by + ey, 0], 1.0, 1.0, 'sk')
        draw(r, 'up', lambda x, y, w, h: 'W' if y in (0, h - 1) else '.', P)
        b.append(r)
    eye = [
        '....G....',
        '....G....',
        '...gGg...',
        'GGgGGGgGG',
        '...gGg...',
        '....G....',
        '....G....',
    ]
    b.append(Box('star_eye', 'head', [-1.9, 34.6, 0.0], [1.9, 37.8, 0.0], 'cl', rim=False,
                 art={'north': (eye, P, 'gG'), 'south': (eye, P, 'gG')}))
    # 輪を首へ留める糸（前後）
    b.append(Box('ring_tie', 'head', [-0.35, 31.8, -0.55], [0.35, 33.4, 0.55], 'th', rim=False))
    # ---- 腕（左 = -X。右は鏡）: 角ばった肩 → 長い上腕 → 長い前腕 → 3 本の長い爪
    sh = Box('shoulder_l', 'arm_l', [-5.6, 27.2, -1.4], [-3.6, 30.4, 1.4], 'sk')
    draw(sh, 'west', lambda x, y, w, h: 's' if y == 2 and x % 2 == 0 else 'x' if y == 2 else '.', P)
    draw(sh, 'east', lambda x, y, w, h: 's' if y == 2 and x % 2 == 0 else 'x' if y == 2 else '.', P)
    up = rod_z('upper_l', 'arm_l', [-4.7, 28.6, 0], [-5.9, 19.0, 0], 1.6, 1.6, 'sk')
    lo = rod_z('fore_l', 'arm_l', [-5.9, 19.8, 0], [-5.5, 10.2, 0], 1.4, 1.4, 'sk')
    for f in ('north', 'south'):
        draw(lo, f, lambda x, y, w, h: 's' if x in (2, 3) and (x + y) % 2 == 0 else 'x' if x in (2, 3) else '.', P)
    hand = Box('hand_l', 'arm_l', [-6.4, 9.0, -0.8], [-4.6, 11.0, 0.8], 'sk')
    claw = [
        'm.m.m',
        'm.m.m',
        'm.m.m',
        'm.m.m',
        'W.m.W',
        'S.W.S',
        '..S..',
    ]
    cw = Box('claw_l', 'arm_l', [-6.6, 4.6, 0.0], [-4.4, 9.4, 0.0], 'cl', rim=False,
             art={'north': (claw, P, ''), 'south': (claw, P, '')})
    cw2 = Box('claw_l2', 'arm_l', [-5.5, 4.6, -0.9], [-5.5, 9.4, 0.9], 'cl', rim=False,
              art={'east': (['m.m', 'm.m', 'm.m', 'W.W', 'S.S', '...', '...'], P, ''),
                   'west': (['m.m', 'm.m', 'm.m', 'W.W', 'S.S', '...', '...'], P, '')})
    b += [sh, up, lo, hand, cw, cw2]
    by = {x.name: x for x in b}
    for src in ('shoulder_l', 'upper_l', 'fore_l', 'hand_l', 'claw_l', 'claw_l2'):
        b.append(mirror(by[src], src.replace('_l', '_r'), 'arm_r'))
    return b


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    m = model()
    check(m, MATS)
    r = build(m, MATS, BONES, out / 'shadow_stitcher_F.geo.json', out / 'shadow_stitcher_F.png', 2,
              'geometry.shadow_stitcher_lowpoly', glow_png=out / 'shadow_stitcher_glow.png')
    print(r)
