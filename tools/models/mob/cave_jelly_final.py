# -*- coding: utf-8 -*-
"""洞の水母（cave_jelly）の箱の模型（12/02、手順 1 の設計ファイル）。
  python -I tools/models/mob/cave_jelly_final.py <出力フォルダ>
潮の洞（ダンジョン）の道中の小さな軟体。床から少し浮いて漂い、寄ると光る糸を広げて痺れさせる（doc 55 §5）。
骨は今の geo のまま（body の下に threads）。前は -Z、1 単位 = 1 画素。傘の上は 28（当たり 27.2 に近づけた。12/02 手順 2）。
形: 縁の少し上がいちばん太く、上へすぼまる 4 段＋頂の高い兜形の傘（各段は十字に重ねた 2 箱で八角。雷雲くらげの横に広いこぶの傘と影で分ける）・
段をまたいで続く縦の筋・傘の縁から下がる 8 枚の舌の房・中央の口の柄・十字に交わる 2 枚のひらひらの口腕・
縁の内から垂れる 8 本の細い糸（四方の 4 本は床まで長く、斜めの 4 本は短い。根は揺れ 40° でも抜けないよう傘へ深く）。
色: 傘は洞の淡い青に縦の濃紺の筋 / 縁の房と口腕は藍紫 / 傘の内は暗い紺 / 糸は淡い水色。光る所は糸の玉（水色）だけ。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror, build  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/cave_jelly_lowpoly.geo.json'

MATS = {
    'cb': {'ramp': ['#3a5f86', '#45709a', '#5282ab', '#6194bb', '#73a5c8', '#87b6d3', '#9cc6dd', '#b3d5e6'], 'pat': 'plain', 'noise': 0.3},
    'vi': {'ramp': ['#2c2350', '#3a2f66', '#4a3d7c', '#5b4b92', '#6d5ba6', '#7f6cb8', '#9280c8', '#a695d6'], 'pat': 'plain', 'noise': 0.25},
    'th': {'ramp': ['#6e93ad', '#7ea3bc', '#8fb3ca', '#a0c2d6', '#b1d0e1', '#c1dcea', '#d0e7f2', '#def0f8'], 'pat': 'plain', 'noise': 0.1},
    'cl': {'ramp': ['#000000'] * 8, 'pat': 'clear'},
}

P = {
    'h': '#c4e0ee', 'H': '#b3d5e6', 'c': '#87b6d3', 'C': '#6194bb', 'r': '#2f5582', 'R': '#223f66',
    'k': '#141d33', 'K': '#1d2a48',
    'v': '#5b4b92', 'V': '#7f6cb8', 'w': '#a695d6',
    'p': '#bcd9ea', 'P': '#8fb3ca', 'e': '#8ff4ff', 'E': '#e8ffff',
}

# 傘の段: (y0, y1, 広い半幅, 狭い半幅)。各段は x に広い箱と z に広い箱の十字（八角）
TIERS = [  # 12/02 手順 2: 整数の座標・段は重ねず突き合わせ（端数の重ねはかくかくに見えた。泡吹きと同じ直し）
    (16, 18, 5, 3),
    (18, 22, 6, 4),
    (22, 25, 5, 3),
    (25, 27, 3, 2),
]
RIBS = (-4.5, -1.5, 1.5, 4.5)  # 傘の縦の筋（世界の座標。段が細るほど内の筋だけ残り、上ですぼまって見える）


def side_art(w, h, tier, half):
    """傘の脇の面: 決まった座標の濃紺の筋が段をまたいで続く。いちばん下の段の下 2 行は藍紫の帯"""
    rows = []
    for r in range(h):
        ln = ''
        for c in range(w):
            u = -half + c + 0.5
            ch = '.'
            if any(abs(u - x) < 0.5 for x in RIBS):
                ch = 'r'
            if tier == 0 and r >= h - 2:
                ch = 'V' if ch == 'r' else 'v'
            if tier == 1 and r == h - 1:
                ch = 'H'  # いちばん太い段の下の明るい縁取り（12/02 Blockbench で入れた）
            ln += ch
        rows.append(ln)
    return rows


def up_art(w, d):
    """段の上の面: 明るい縁と、中心へ向かう筋"""
    rows = []
    for r in range(d):
        ln = ''
        for c in range(w):
            ch = 'c'
            if c in (0, w - 1) or r in (0, d - 1):
                ch = 'c'
            elif (c - w // 2) % 3 == 0 or (r - d // 2) % 3 == 0:
                ch = 'C'
            else:
                ch = '.'
            ln += ch
        rows.append(ln)
    return rows


def down_art(w, d):
    """傘の内（下の面）: 暗い紺に、中心から放つ 8 本の筋"""
    rows = []
    for r in range(d):
        ln = ''
        for c in range(w):
            x, z = c - (w - 1) / 2, r - (d - 1) / 2
            ch = 'k'
            if abs(x) < 0.6 or abs(z) < 0.6 or abs(abs(x) - abs(z)) < 0.6:
                ch = 'K'
            if c in (0, w - 1) or r in (0, d - 1):
                ch = 'v'
            ln += ch
        rows.append(ln)
    return rows


def tier_boxes(i, y0, y1, wide, narrow):
    out = []
    for k, (hx, hz, dy) in enumerate(((wide, narrow, 0.0), (narrow, wide, 0.05))):
        b = Box('bell%d%s' % (i, 'ab'[k]), 'body', [-hx, y0 + dy, -hz], [hx, y1 - dy, hz], 'cb', rim=False)
        sx, sy, sz = [max(1, int(round(v))) for v in b.size()]
        art = {'north': (side_art(sx, sy, i, hx), P, ''), 'south': (side_art(sx, sy, i, hx), P, ''),
               'east': (side_art(sz, sy, i, hz), P, ''), 'west': (side_art(sz, sy, i, hz), P, ''),
               'up': (up_art(sx, sz), P, '')}
        if i <= 1:
            art['down'] = (down_art(sx, sz), P, '')
        b.art = art
        out.append(b)
    return out


# 舌の房（脇 2 x 2、下が先）
LAPPET = ['vV', 'VV', 'Vw']
# 口腕（厚さ 0 の板 4 x 10）: ひらひらの縁と中の筋
ARM = [
    '.VV.',
    'vVVv',
    'VwwV',
    '.vV.',
    'vVVv',
    'VwvV',
    '.VV.',
    'vVwv',
    '.Vv.',
    '..v.',
]


def thread(i, x, z, y_end):
    """傘の縁の内から垂れる細い糸（1 x 1）。3 画素おきに光る玉"""
    top = 21.0  # 糸の根は傘の中へ深く（揺れ 40° でも抜けない）
    h = int(round(top - y_end))
    rows = []
    for r in range(h):
        from_end = h - 1 - r
        rows.append('E' if from_end == 0 else ('e' if from_end % 3 == 0 and r > 2 else ('P' if r % 2 else 'p')))
    b = Box('thread%d' % i, 'threads', [x - 0.5, y_end, z - 0.5], [x + 0.5, top, z + 0.5], 'th', rim=False)
    b.art = {f: (rows, P, 'eE') for f in ('north', 'south', 'east', 'west')}
    b.art['down'] = (['E'], P, 'eE')
    return b


def jelly():
    b = []
    for i, t in enumerate(TIERS):
        b += tier_boxes(i, *t)
    b.append(Box('bell_tip', 'body', [-1, 27, -1], [1, 28, 1], 'cb', rim=False,
                 art={f: (['hh'], P, '') for f in ('north', 'south', 'east', 'west')} | {'up': (['hc', 'ch'], P, '')}))
    # 口の柄
    b.append(Box('stalk', 'body', [-1, 13, -1], [1, 17, 1], 'vi', rim=False,
                 art={f: (['vv', 'VV', 'vv', 'wV'], P, '') for f in ('north', 'south', 'east', 'west')}))
    # 舌の房: 四つの脇に 2 枚ずつ（縁の下に根を沈める）
    for sx in (-1, 1):
        for zc in (-2, 2):
            b.append(Box('lap_x%s%s' % ('pn'[sx < 0], 'ab'[zc > 0]), 'body', [4 * sx, 14, zc - 1], [5 * sx, 17, zc + 1], 'vi', rim=False,
                         art={f: (LAPPET, P, '') for f in ('north', 'south', 'east', 'west')}))
    for sz in (-1, 1):
        for xc in (-3, 3):
            b.append(Box('lap_z%s%s' % ('pn'[sz < 0], 'ab'[xc > 0]), 'body', [xc - 1, 14, 2 * sz], [xc + 1, 17, 3 * sz], 'vi', rim=False,
                         art={f: (LAPPET, P, '') for f in ('north', 'south', 'east', 'west')}))
    # 口腕: 十字に交わる 2 枚の板（糸と一緒に揺れる）
    b.append(Box('arm_x', 'threads', [-2, 6, 0], [2, 18, 0], 'cl', rim=False,
                 art={'north': (ARM, P, ''), 'south': (ARM, P, '')}))
    b.append(Box('arm_z', 'threads', [0, 7, -2], [0, 18, 2], 'cl', rim=False,
                 art={'east': (ARM, P, ''), 'west': (ARM, P, '')}))
    # 糸: 四方の 4 本は床まで長く、斜めの 4 本は短い
    pts = [(4.5, 0.5, 3), (-4.5, 0.5, 3), (0.5, 3.5, 3), (0.5, -3.5, 3),
           (3.5, 2.5, 11), (-3.5, 2.5, 9), (3.5, -2.5, 9), (-3.5, -2.5, 11)]
    for i, (x, z, ye) in enumerate(pts):
        b.append(thread(i, x, z, ye))
    return b


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    r = build(jelly(), MATS, BONES, out / 'cave_jelly_F.geo.json', out / 'cave_jelly_F.png', 1,
              'geometry.cave_jelly_lowpoly', glow_png=out / 'cave_jelly_glow.png')
    print(r)
