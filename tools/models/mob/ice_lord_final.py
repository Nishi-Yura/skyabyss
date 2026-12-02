# -*- coding: utf-8 -*-
"""氷鎧の大熊・氷の主（ice_lord）の箱の模型のラフ（12/02、手順 1 の組 other04）。
  python -I tools/models/mob/ice_lord_final.py <出力フォルダ>
奥のダンジョン「吹雪の氷穴」の主（IceLord.java）。前脚の薙ぎ・立ち上がっての叩きつけ・滑る突進・咆哮。前は -Z。arm_l / leg_l は +X 側。骨は今の geo のまま。
形: 肩のこぶが高く腰と頭が低い前のめりの白い大熊。背の真ん中に尾まで小さくなる氷の板の列、+X の肩だけに大きな氷の肩鎧の塊（左右非対称）、
頭に後ろへ流れる氷の角（-X 側は折れて短い）、前腕の前に氷の籠手。大きな前足に氷の爪。
色: 毛は青みの白（脇に灰青の霜の縞、腹は少し暗い）/ 鼻・足の裏は黒 / 口の中は暗い赤 / 氷は深い青から白の結晶（縁が明るい）/
光る所は +X の肩鎧の塊の奥の氷の芯（淡い水色）だけ。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror, build, seg  # noqa: E402
from ash_kit import check, ramp, rod_x  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/ice_lord_lowpoly.geo.json'

MATS = {
    'fu': {'ramp': ramp('#4c5a72', '#eef3fa'), 'pat': 'plain', 'noise': 0.5},
    'fd': {'ramp': ramp('#3a465c', '#a9b6ca'), 'pat': 'plain', 'noise': 0.4},
    'dk': {'ramp': ramp('#0b0d12', '#3a404c'), 'pat': 'plain', 'noise': 0.2},
    'mo': {'ramp': ramp('#2a0b10', '#8a3038'), 'pat': 'plain', 'noise': 0.2},
    'ic': {'ramp': ramp('#0b2a55', '#8fe0ff'), 'pat': 'crystal', 'noise': 0.2},
    'cw': {'ramp': ramp('#7fa6c8', '#f4fdff'), 'pat': 'plain', 'noise': 0.2},
    'co': {'ramp': ramp('#4fc8f2', '#f0ffff'), 'pat': 'plain', 'noise': 0.2, 'glow': True},
    'cl': {'ramp': ['#000000'] * 8, 'pat': 'clear'},
}

P = {
    'f': '#6a7a94', 'F': '#93a2ba', 'w': '#f4fdff', 'W': '#bcd4e6', 'k': '#0b0d12', 'r': '#5a1820', 'e': '#1a2a40', 'E': '#9fe4ff',
}

# 脇の霜の縞（毛の下地に灰青のジグザグ。面の幅いっぱいに繰り返す）
FROST = [
    'f.....f.....',
    'Ff...fF.....',
    '.Ff.fF..f...',
    '..FfF..fF...',
]


def frost(b, y0):
    b.tiles.append((('east', 'west'), FROST, P, '', y0))
    return b


def body():
    b = [
        # 胸と肩のこぶ: 高い
        frost(Box('chest', 'body', [-12.0, 15.0, -22.0], [12.0, 42.0, -4.0], 'fu'), 22),
        # 首の鬣（頭と胸をつなぐ厚い毛）
        Box('ruff', 'body', [-10.4, 20.0, -25.4], [10.4, 40.4, -20.0], 'fu', rot=[10, 0, 0], pivot=[0, 30, -22]),
        Box('hump', 'body', [-9.0, 41.0, -19.0], [9.0, 46.4, -5.0], 'fu'),
        # 胴: 後ろへ下がる
        frost(Box('waist', 'body', [-10.0, 16.6, -6.0], [10.0, 38.6, 12.0], 'fu', rot=[-8, 0, 0], pivot=[0, 27, 12]), 20),
        # 腰: 低い
        frost(Box('hips', 'body', [-11.2, 16.0, 10.0], [11.2, 35.0, 27.0], 'fu', rot=[-5, 0, 0], pivot=[0, 26, 27]), 16),
        Box('rump', 'body', [-8.6, 33.0, 12.0], [8.6, 37.6, 25.0], 'fu', rot=[-5, 0, 0], pivot=[0, 26, 27]),
        # 腹（立ち上がる技で見える下面）
        Box('belly', 'body', [-9.0, 13.6, -20.0], [9.0, 16.2, 24.0], 'fd'),
        Box('tail_s', 'tail', [-2.6, 27.0, 25.6], [2.6, 32.6, 30.6], 'fu'),
    ]
    return b


def head():
    up_snout = ['WwwwwwwwwwwwwwwwwW']  # 上の牙の白い縁
    b = [
        Box('skull', 'head', [-7.2, 27.4, -30.0], [7.2, 40.4, -16.0], 'fu'),
        Box('brow', 'head', [-7.6, 37.0, -31.2], [7.6, 39.6, -28.0], 'fu'),
        Box('cheek', 'head', [-8.0, 28.0, -28.0], [8.0, 34.0, -19.0], 'fu'),
        Box('snout', 'head', [-4.6, 30.6, -38.0], [4.6, 36.0, -29.0], 'fu',
            art={'down': ([('r' * 18)] * 18, P, '')}),
        Box('nose', 'head', [-2.4, 33.2, -38.8], [2.4, 36.4, -37.0], 'dk'),
        Box('fangs_up', 'head', [-4.2, 28.6, -37.4], [4.2, 30.8, -37.4], 'cl', rim=False,
            art={'north': (['wWwwWwwWw', 'w.w..w.w.'], P, ''), 'south': (['wWwwWwwWw', 'w.w..w.w.'], P, '')}),
        # 目: 眉の下の小さな暗い目（両脇）
        Box('eye_l', 'head', [5.8, 33.6, -30.6], [7.4, 35.4, -29.2], 'dk'),
        Box('ear_l', 'head', [4.6, 39.6, -21.6], [7.6, 43.4, -18.4], 'fu'),
        # 氷の角: +X は長く後ろへ流れる、-X は折れて短い
        seg('horn_l1', 'head', [5.0, 38.0, -25.0], [10.0, 47.0, -15.0], 3.6, 3.6, 'ic'),
        seg('horn_l2', 'head', [9.4, 46.0, -16.0], [12.0, 52.0, -5.0], 2.4, 2.4, 'ic'),
        seg('horn_r1', 'head', [-5.0, 38.0, -25.0], [-9.0, 45.0, -17.0], 3.6, 3.6, 'ic'),
        # 鼻筋の小さな氷の板（真ん中）
        Box('crest', 'head', [-1.0, 39.6, -30.0], [1.0, 42.4, -20.0], 'ic'),
    ]
    by = {x.name: x for x in b}
    for nm in ('eye_l', 'ear_l'):
        b.append(mirror(by[nm], nm[:-2] + '_r'))
    # 下あご（口を開く）
    b += [
        Box('jaw_lo', 'jaw', [-4.0, 26.4, -36.6], [4.0, 30.0, -27.0], 'fu',
            art={'up': (['w' * 16] + ['r' * 16] * 18, P, '')}),
        Box('fangs_lo', 'jaw', [-3.6, 30.0, -36.2], [3.6, 31.6, -36.2], 'cl', rim=False,
            art={'north': (['.w..w.w..w.', 'wWwwWwWwwWw'], P, ''), 'south': (['.w..w.w..w.', 'wWwwWwWwwWw'], P, '')}),
    ]
    return b


def spines():
    """背の氷の板の列: 肩から尾へ小さくなる。2 枚ずつ左右へ開いて稜線を作る"""
    b = []
    rows = ((-14, 14, 44.6, -10), (-6, 11, 43.0, -4), (2, 9, 40.6, 4), (10, 7, 37.6, 10), (18, 5, 34.6, 16), (24, 3.4, 32.0, 22))
    for i, (z, h, y, tilt) in enumerate(rows):
        for sd, rz in (('a', 18), ('b', -18)):
            b.append(Box(f'ice{i}{sd}', 'spines', [-1.0, y - 1.5, z - h * 0.35], [1.0, y + h, z + h * 0.35], 'ic',
                         rot=[tilt, 0, rz], pivot=[0, y - 1.5, z]))
    return b


def arm(side):
    """side: +1 = arm_l（+X）"""
    s = side
    tag = 'l' if s > 0 else 'r'
    ub, lb = f'arm_{tag}', f'arm_{tag}_lo'
    X = lambda a, c: (min(s * a, s * c), max(s * a, s * c))
    x0, x1 = X(5.0, 14.6)
    b = [
        Box(f'sh_{tag}', ub, [x0, 18.0, -18.0], [x1, 37.0, -6.0], 'fu'),
        Box(f'el_{tag}', lb, [X(6.2, 14.2)[0], 13.0, -18.4], [X(6.2, 14.2)[1], 20.0, -9.6], 'fu'),
        Box(f'fa_{tag}', lb, [X(6.6, 13.8)[0], 3.0, -17.6], [X(6.6, 13.8)[1], 17.6, -10.0], 'fu', rot=[-12, 0, 0], pivot=[s * 10.4, 17.0, -13.6]),
        Box(f'paw_{tag}', lb, [X(5.8, 14.6)[0], 0.0, -23.0], [X(5.8, 14.6)[1], 4.4, -10.6], 'fu'),
        Box(f'pad_{tag}', lb, [X(6.4, 14.0)[0], -0.01, -22.4], [X(6.4, 14.0)[1], 0.4, -11.2], 'dk'),
        # 氷の籠手（前腕の前）
        Box(f'gaunt_{tag}', lb, [X(6.0, 14.4)[0], 6.0, -21.0], [X(6.0, 14.4)[1], 15.0, -18.2], 'ic', rot=[-12, 0, 0], pivot=[s * 10.4, 17.0, -13.6]),
    ]
    for i, dx in enumerate((7.0, 9.2, 11.4, 13.6)):
        cx = s * dx
        b.append(Box(f'claw_{tag}{i}', lb, [cx - 0.8, 0.2, -26.4], [cx + 0.8, 2.6, -22.4], 'cw', rot=[-10, 0, 0], pivot=[cx, 1.0, -22.6]))
    if s > 0:
        # +X の肩だけの大きな氷の肩鎧の塊と、奥の光る芯
        b += [
            Box('core', ub, [7.0, 35.0, -16.6], [13.6, 40.4, -8.0], 'co'),
            Box('pa0', ub, [8.6, 33.0, -15.6], [12.6, 54.0, -11.0], 'ic', rot=[8, 0, -24], pivot=[10.5, 34, -13]),
            Box('pa1', ub, [10.0, 33.0, -12.0], [13.4, 48.0, -8.0], 'ic', rot=[22, 0, -40], pivot=[11.5, 34, -10]),
            Box('pa2', ub, [7.0, 33.0, -18.0], [9.6, 44.0, -15.0], 'ic', rot=[-24, 0, -14], pivot=[8.3, 34, -16.5]),
            Box('pa3', ub, [11.0, 26.0, -16.6], [14.0, 40.0, -11.4], 'ic', rot=[0, 0, -62], pivot=[12, 28, -14]),
            Box('pa4', ub, [6.0, 33.0, -10.0], [8.4, 41.0, -7.4], 'ic', rot=[30, 0, -10], pivot=[7.2, 34, -8.7]),
        ]
    else:
        # -X の肩は小さな氷の板 2 枚
        b += [
            Box('pb0', ub, [-11.4, 34.0, -14.0], [-9.0, 41.0, -10.6], 'ic', rot=[10, 0, 20], pivot=[-10.2, 35, -12]),
            Box('pb1', ub, [-13.0, 30.0, -12.0], [-11.0, 36.0, -9.0], 'ic', rot=[0, 0, 48], pivot=[-12, 31, -10.5]),
        ]
    return b


def leg(side):
    s = side
    tag = 'l' if s > 0 else 'r'
    ub, lb = f'leg_{tag}', f'leg_{tag}_lo'
    X = lambda a, c: (min(s * a, s * c), max(s * a, s * c))
    b = [
        Box(f'th_{tag}', ub, [X(4.6, 14.4)[0], 15.0, 10.0], [X(4.6, 14.4)[1], 33.0, 26.0], 'fu'),
        Box(f'kn_{tag}', lb, [X(6.0, 13.8)[0], 11.0, 12.0], [X(6.0, 13.8)[1], 18.0, 21.0], 'fu'),
        Box(f'sn_{tag}', lb, [X(6.6, 13.2)[0], 3.0, 13.0], [X(6.6, 13.2)[1], 15.0, 19.6], 'fu', rot=[14, 0, 0], pivot=[s * 9.8, 15.0, 16.0]),
        Box(f'ft_{tag}', lb, [X(5.8, 14.0)[0], 0.0, 9.0], [X(5.8, 14.0)[1], 4.0, 21.6], 'fu'),
        Box(f'fpad_{tag}', lb, [X(6.4, 13.4)[0], -0.01, 9.6], [X(6.4, 13.4)[1], 0.4, 21.0], 'dk'),
    ]
    for i, dx in enumerate((7.0, 9.2, 11.4, 13.4)):
        cx = s * dx
        b.append(Box(f'tclaw_{tag}{i}', lb, [cx - 0.7, 0.2, 6.4], [cx + 0.7, 2.2, 9.4], 'cw', rot=[-10, 0, 0], pivot=[cx, 1.0, 9.2]))
    return b


def model():
    return body() + head() + spines() + arm(1) + arm(-1) + leg(1) + leg(-1)


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    m = model()
    check(m, MATS)
    r = build(m, MATS, BONES, out / 'ice_lord_F.geo.json', out / 'ice_lord_F.png', 2,
              'geometry.ice_lord_lowpoly', glow_png=out / 'ice_lord_glow.png')
    print(r)
