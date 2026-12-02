# -*- coding: utf-8 -*-
"""泡吹き（bubble_puffer）の箱の模型（12/02、手順 1 の設計ファイル）。
  python -I tools/models/mob/bubble_puffer_final.py <出力フォルダ>
潮の背の部屋に浮く棘玉の魚。頬をふくらませて泡を吐き、人が寄るとふくらんで棘で刺す（doc 08 §5.1・§11.3）。
骨は今の geo のまま（root が Y に 180° 回るので、geo の座標では口が +Z・尾が -Z）。1 単位 = 1 画素。
形: 7 つの箱を十字に重ねたまんまるの玉・前へすぼめた小さな泡を吹く口（上に白い前歯）・前寄りに出た濁った白目（縦の瞳）と重いまぶた・
玉から四方へ短い棘（上下・前後・左右と斜めの角。骨 spines。ふくらむと 1.12 倍で外へ出るので根を深く沈める）・
斜め後ろへ開く扇の胸びれ・後ろの丸い尾びれ。
色: 背は潮の青緑に砂色の点と濃い鞍の帯 / 腹は生成り / 棘は骨の白 / ひれは透ける青緑の膜。光る所は濁った白目だけ（doc 08 §11.3）。12/02 手順 2: 乱数の点をやめ鞍・斑・腹の帯に、棘は十字の板、口を広げ両端を下げた。
"""
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, build, mirror_lr, rod_up  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/bubble_puffer_lowpoly.geo.json'

MATS = {
    'tl': {'ramp': ['#123f3c', '#174c48', '#1d5a55', '#246862', '#2c7770', '#35867d', '#40958a', '#4ca497'], 'pat': 'plain', 'noise': 0.35},
    'bl': {'ramp': ['#8f8566', '#a09676', '#b0a786', '#bfb796', '#cdc6a6', '#d9d3b5', '#e4dfc3', '#eeead1'], 'pat': 'plain', 'noise': 0.25},
    'sp': {'ramp': ['#7f7a66', '#938e78', '#a7a28b', '#bab59e', '#cbc7b1', '#dad7c3', '#e7e5d4', '#f2f1e4'], 'pat': 'plain', 'noise': 0.2},
    'lp': {'ramp': ['#6a3c36', '#7c4a42', '#8e584e', '#a0675a', '#b27767', '#c18875', '#ce9a86', '#d9ab97'], 'pat': 'plain', 'noise': 0.2},
    'cl': {'ramp': ['#000000'] * 8, 'pat': 'clear'},
}

P = {
    'k': '#0b1514', 'd': '#163c39', 'D': '#0f2b29', 't': '#246862', 'T': '#35867d',
    's': '#a98a57', 'S': '#c8ab74', 'y': '#d9d3b5', 'b': '#e4dfc3',
    'w': '#f2f1e4', 'W': '#bab59e', 'g': '#7d9690', 'G': '#a9bbb5',
    'L': '#e0a48c', 'l': '#a0675a',
    'u': '#5fb3a6', 'U': '#8fd6c8', 'm': '#2a6f68', 'M': '#3f9488',
    'e': '#9feee6', 'E': '#e6fffb', 'o': '#3a1c1a', 'f': '#9feee6',
}

BELLY = 4.6   # これより下は生成りの腹
SADDLES = ((-4.2, -2.6), (-0.6, 0.9), (2.8, 4.2))  # 背の濃い鞍の帯（z の範囲）


FLANK = (-1.5, 2.5)   # 脇腹のしずく形の斑の中心（z）
SPOTS = (-1.6, 1.85)   # 鞍のあいだの砂色の斑（z の中心）。脇腹に 1 列、背に左右 1 つずつ


def skin(x, y, z, face):
    """玉の表の 1 画素（世界の座標で決める。乱数のまだらは使わず、鞍の帯・斑・腹の帯の動物の模様だけ）"""
    if face == 'down' or y < BELLY - 0.6:
        return 'b'
    if y < BELLY + 0.4:
        return 'y'          # 腹の明るい帯
    if y < BELLY + 1.4 and face != 'up':
        return 'T'          # 腹と背の境の明るい縁
    on_saddle = any(a <= z <= b for a, b in SADDLES) and y > 8.6
    if face == 'up':
        if any(a <= z <= b for a, b in SADDLES):
            return 'D' if abs(x) < 2.5 else 'd'
        if any(abs(z - c) < 1.0 for c in SPOTS) and 2.0 < abs(x) < 4.5:
            return 'S'
        return '.'
    if on_saddle:
        return 'd'
    if face in ('east', 'west') and 7.0 < y < 8.0 and any(abs(z - c) < 1.1 for c in FLANK):
        return 'S'          # 斑はしずく形（上 3 画素・下 1 画素。12/02 Blockbench で四角から直した）
    if face in ('east', 'west') and 6.0 < y < 7.0 and any(abs(z - c) < 0.1 for c in FLANK):
        return 'S'
    return '.'


def ball_art(box):
    """箱の 6 面を skin() で塗る絵"""
    x0, y0, z0 = box.frm
    x1, y1, z1 = box.to
    sx, sy, sz = [int(round(v)) for v in box.size()]
    art = {}
    # 側面: 行 0 が上
    def rows(nc, colpos, fixed):
        out = []
        for r in range(sy):
            y = y1 - r - 0.5
            out.append(''.join(skin(*fixed(colpos(c), y)) for c in range(nc)))
        return out
    art['north'] = (rows(sx, lambda c: x1 - c - 0.5, lambda u, y: (u, y, z0, 'north')), P, '')
    art['south'] = (rows(sx, lambda c: x0 + c + 0.5, lambda u, y: (u, y, z1, 'south')), P, '')
    art['east'] = (rows(sz, lambda c: z1 - c - 0.5, lambda u, y: (x1, y, u, 'east')), P, '')
    art['west'] = (rows(sz, lambda c: z0 + c + 0.5, lambda u, y: (x0, y, u, 'west')), P, '')
    art['up'] = ([''.join(skin(x0 + c + 0.5, y1, z0 + r + 0.5, 'up') for c in range(sx)) for r in range(sz)], P, '')
    art['down'] = ([''.join(skin(x0 + c + 0.5, y0, z0 + r + 0.5, 'down') for c in range(sx)) for r in range(sz)], P, '')
    return art


def ball(name, frm, to):
    b = Box(name, 'body', frm, to, 'tl', rim=False)
    b.art = ball_art(b)
    return b


# 目（東の面 3 x 3。+Z が左）: 濁った白・縦の瞳・灰緑の縁
EYE_E = ['GkG', 'Wkw', 'gkg']  # 12/02 Blockbench: 瞳を縦 3 画素に
# 口（南の面 5 x 3）: 明るい唇・上の白い前歯・くわえた泡（光らない）、両端を下げる
MOUTH_S = ['LLLLL', 'lwwwl', 'lofol']  # 12/02 Blockbench で描き直し（目に見えたため）
# 胸びれ（東の面 6 x 7。+Z の根が左）: 根から開く筋と明るい縁
FIN = [
    '...uU',
    '.uMuU',
    'uMuMU',
    'MuuuU',
    'uMuMU',
    '.uMuU',
]
# 尾びれ（東の面 6 x 9。根が左）
TAIL = [
    '.....U',
    '...mMU',
    '..mMuU',
    '.mMumU',
    'mMuuuU',
    '.mMumU',
    '..mMuU',
    '...mMU',
    '.....U',
]
# 棘（3 x 4 の厚さ 0 の板を十字に 2 枚。行 0 が先。根の 1 行は玉に沈む）
SPIKE = ['.w.', '.w.', 'wWw', 'WWW']


def spike(i, base, d):
    """玉の表 base から向き d へ伸びる棘。十字の 2 枚の板（rod_up で X・Y だけ回すので板は転がらない）"""
    n = sum(c * c for c in d) ** 0.5
    tip = [base[k] + d[k] / n * 2.6 for k in range(3)]
    a = rod_up('spike%02d' % i, 'spines', base, tip, 3, 0, 'cl', ext0=1.4, rim=False)
    b = rod_up('spike%02dx' % i, 'spines', base, tip, 0, 3, 'cl', ext0=1.4, rim=False)
    a.art = {'north': (SPIKE, P, ''), 'south': (SPIKE, P, '')}
    b.art = {'east': (SPIKE, P, ''), 'west': (SPIKE, P, '')}
    return [a, b]


BALL = os.environ.get('PUFFER_BALL', 'B')  # 12/02 ユーザーが B を選んだ（A はかくかく）
BALLS = {
    # A: 手順 1 の玉（7 つの箱、端数の座標で階段が細かい）
    'A': [ball('ball_core', [-6.0, 2.0, -5.0], [6.0, 11.0, 6.0]), ball('ball_ud', [-4.5, 1.0, -4.0], [4.5, 12.5, 5.0]),
          ball('ball_lr', [-7.0, 3.5, -3.5], [7.0, 9.5, 4.5]), ball('ball_fb', [-4.5, 3.0, -6.0], [4.5, 10.0, 7.0]),
          ball('ball_r1', [-5.4, 1.5, -4.6], [5.4, 11.9, 5.6]), ball('ball_r2', [-6.6, 2.7, -4.4], [6.6, 10.3, 5.4]),
          ball('ball_r3', [-5.4, 2.4, -5.6], [5.4, 10.6, 6.6])],
    # B: 芯と 3 方向の箱（整数の座標、角を 1 段だけ落とす）
    'B': [ball('ball_core', [-6, 2, -5], [6, 11, 6]), ball('ball_lr', [-7, 3, -4], [7, 10, 5]),
          ball('ball_ud', [-5, 1, -4], [5, 12, 5]), ball('ball_fb', [-5, 3, -6], [5, 10, 7])],
    # C: 1 つの大きな箱（角は落とさない）
    'C': [ball('ball_core', [-7, 1, -6], [7, 12, 7])],
}


def puffer():
    b = [
        # まんまるの玉: 十字に重ねた 4 つの箱（角を落とした球）
        *BALLS[BALL],
        # 口: 前へすぼめた唇（くわえた泡が光る）
        Box('mouth', 'body', [-2.5, 3.4, 6.4], [2.5, 6.4, 8.2], 'lp', rim=False,
            art={'south': (MOUTH_S, P, ''), 'north': (MOUTH_S, P, ''), 'up': (['LLLLL', 'LLLLL'], P, ''), 'down': (['lLLLl', 'LLLLL'], P, ''),
                 'east': (['LL', 'LL', 'lL'], P, ''), 'west': (['LL', 'LL', 'Ll'], P, '')}),
        # 目（左。右は鏡）と重いまぶた
        Box('eye_l', 'body', [5.2, 7.0, 3.2], [8.0, 10.0, 6.2], 'bl', rim=False,
            art={'east': (EYE_E, P, 'wW'), 'west': (EYE_E, P, 'wW'), 'south': (['GwG', 'wWg', 'ggg'], P, 'wW'), 'north': (['GwG', 'gWw', 'ggg'], P, 'wW')}),
        Box('lid_l', 'body', [5.0, 9.8, 2.7], [8.4, 11.0, 6.7], 'tl', rim=False, rot=[-12, 0, 0], pivot=[6.7, 10.4, 2.7],  # 12/02 Blockbench: 前を下げた重いまぶた
            art={'east': (['TttT'], P, ''), 'west': (['TttT'], P, ''), 'south': (['tTt'], P, ''), 'north': (['tTt'], P, ''),
                 'up': (['TTT', 'ttt', 'ttt', 'TTT'], P, ''), 'down': (['DDD'] * 4, P, '')}),
        # 胸びれ（左）: 玉に沈めた根と、斜め後ろへ開く扇の膜
        Box('fin_root_l', 'fin_l', [5.6, 4.4, -0.2], [7.6, 6.4, 1.8], 'tl', rim=False),
        Box('fin_web_l', 'fin_l', [7.3, 2.6, -4.2], [7.3, 8.6, 0.8], 'cl', rim=False, rot=[0, -50, 0], pivot=[7.3, 5.4, 0.8],
            art={'east': (FIN, P, ''), 'west': ([ln[::-1] for ln in FIN], P, '')}),
        # 尾: 玉に沈めた短い柄と丸い尾びれ
        Box('tail_stalk', 'tail', [-1.5, 4.6, -8.2], [1.5, 8.4, -5.0], 'tl', rim=False,
            art={'east': (['tTTt'] + ['tttt'] * 2 + ['yyyy'], P, ''), 'west': (['tTTt'] + ['tttt'] * 2 + ['yyyy'], P, ''),
                 'up': (['TTT'] * 3, P, '')}),
        Box('tail_fin', 'tail', [0, 2.0, -14.0], [0, 11.0, -7.8], 'cl', rim=False,
            art={'west': ([ln[::-1] for ln in TAIL], P, ''), 'east': (TAIL, P, '')}),
    ]
    # 棘: 上・下・前・後ろ、と斜めの角（根は玉の表）
    sp = []
    for x, z in ((-2.5, -2.5), (2.5, -2.5), (0, 0.5), (-2.5, 3.5), (2.5, 3.5)):
        sp.append(((x, 12.5, z), (0, 1, 0)))
    for x, z in ((-2.5, -1.5), (2.5, -1.5), (0, 2.5)):
        sp.append(((x, 1.0, z), (0, -1, 0)))
    for x, y in ((-3.0, 9.0), (3.0, 9.0), (-3.5, 4.0), (3.5, 4.0)):
        sp.append(((x, y, -6.0), (0, 0, -1)))
    for x, y in ((-3.2, 8.8), (3.2, 8.8)):
        sp.append(((x, y, 7.0), (0, 0.4, 1)))
    for x, y, z in ((7.0, 9.3, -2.5), (-7.0, 9.3, -2.5), (7.0, 4.0, 3.0), (-7.0, 4.0, 3.0)):
        sp.append(((x, y, z), (1 if x > 0 else -1, 0, 0)))
    for sx in (-1, 1):
        for z in (-2.0, 2.0):
            sp.append(((5.4 * sx, 10.4, z), (sx, 1, 0)))        # 上の角
            sp.append(((5.4 * sx, 2.6, z - 0.5), (sx, -1, 0)))  # 下の角
    for i, (base, d) in enumerate(sp):
        b += spike(i, base, d)
    by = {x.name: x for x in b}
    for src, (nm, bone) in {'eye_l': ('eye_r', 'body'), 'lid_l': ('lid_r', 'body'),
                            'fin_root_l': ('fin_root_r', 'fin_r'), 'fin_web_l': ('fin_web_r', 'fin_r')}.items():
        b.append(mirror_lr(by[src], nm, bone))
    return b


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    r = build(puffer(), MATS, BONES, out / 'bubble_puffer_F.geo.json', out / 'bubble_puffer_F.png', 1,
              'geometry.bubble_puffer_lowpoly', glow_png=out / 'bubble_puffer_glow.png')
    print(r)
