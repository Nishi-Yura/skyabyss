# -*- coding: utf-8 -*-
"""逆さ歩き（ceiling_walker）のラフ（12/02、手順 1 の箱の設計）。
  python -I tools/models/mob/ceiling_walker_final.py <出力フォルダ>
深淵だけの者（doc 36 の 4.1「逆さの人」）。天井を逆さに歩き、見られている間は止まり、目を離すと落ちてくる。前は -Z、1 単位 = 2 画素。骨は今の geo のまま。
骨の並び（模型の座標）: 頭が下（y 1〜7）、脚が上（y 18〜29）、腕の付け根は上の腰（y 21）。この並びのまま「逆さの人」にする:
形: 上へ伸びる細い脚と長い素足・腰の骨盤から上へ逆に垂れる裂けた布・肋の浮いた細い胴・細い首の下に逆さの頭（顔も逆さ。口が上）・
腰の左右から肘を外へ張って床まで届く長い腕と、床につく大きな白い手（長い爪）。歩く手と、ぶら下がる頭で、遠目に蜘蛛のような影。
色: 体は死んだ青灰の肌（白い肋の線）/ 布は濃い藍 / 手足は骨の白、爪は明るい白 / 口の中は黒。
光る所: 両手の甲の目だけ（見る者を見返す赤い目。左右とも）。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror, build, seg  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/ceiling_walker_lowpoly.geo.json'

MATS = {
    'sl': {'ramp': ['#1a202a', '#232b37', '#2d3644', '#384252', '#445061', '#525f71', '#617082', '#728294'], 'noise': 0.3},
    'bn': {'ramp': ['#6c6a68', '#817f7b', '#97948f', '#aca9a3', '#c0bdb6', '#d1cec7', '#dfddd7', '#ecebe6'], 'noise': 0.2},
    'rg': {'ramp': ['#07090f', '#0c0f18', '#111521', '#171c2b', '#1d2335', '#242b40', '#2c344b', '#353e57'], 'noise': 0.3, 'pat': 'cloth'},
    'dk': {'ramp': ['#030304', '#060608', '#0a0a0d', '#0e0e12', '#121217', '#17171d', '#1c1c23', '#212129'], 'noise': 0.1},
    'cl': {'ramp': ['#000000'] * 8, 'pat': 'clear'},
}

P = {
    'k': '#050507', 'K': '#14161c', 'd': '#232b37', 's': '#525f71', 'S': '#8b9aac',
    'b': '#aca9a3', 'B': '#ecebe6', 'w': '#ffffff',
    'r': '#ff3a2a', 'R': '#ffb0a0', 'n': '#111521', 'N': '#2c344b', 'x': '#3a1010',
}

# 胴の前（14 x 16、上が腰、下が首）: 肋は下（胸）ほど長い白い弧。真ん中に胸骨
RIBS = [
    '..............',
    '..............',
    '.......S......',
    '.......S......',
    '......SSS.....',
    '.....S.S.S....',
    '..............',
    '....SS.S.SS...',
    '...S...S...S..',
    '..............',
    '..SSS..S..SSS.',
    '.S.....S.....S',
    '..............',
    '.SSSS..S..SSSS',
    'S......S......',
    '..............',
]
# 背（14 x 16）: 背骨の節
SPINE = ['......SS......', '......dd......'] * 8

# 逆さの顔（12 x 11、上が顎、下が頭頂）: 上に裂けた口と歯、下に暗いくぼんだ目
FACE = [
    'ssssssssssss',
    'sBkBkBkBkBks',
    'skxxxxxxxxks',
    'sBkBkBkBkBks',
    'ssssssssssss',
    'ssssdSSdssss',
    'ssssssssssss',
    'sdkkdssdkkds',
    'sSkKSssSKkSs',
    'ssddssssddss',
    'ssssssssssss',
]

def hand_up(w, h):
    rows = []
    for y in range(h):
        row = ''
        for x in range(w):
            if y == 0:
                row += 'B' if x % 3 != 2 else 'b'
            elif h // 2 - 1 <= y <= h // 2 + 1 and w // 2 - 2 <= x <= w // 2 + 1:
                if y == h // 2 and w // 2 - 1 <= x <= w // 2:
                    row += 'r' if x == w // 2 else 'R'
                elif y == h // 2:
                    row += 'k'
                else:
                    row += 'K'
            else:
                row += '.'
        rows.append(row)
    return rows


def rags(h, w, seed):
    """上へ逆に垂れる裂けた布（透ける板。下の行が腰の付け根）"""
    rows = []
    tops = [(hash((seed, x // 2)) % (h // 2)) for x in range(w)]
    for y in range(h):
        row = ''
        for x in range(w):
            row += '.' if y < tops[x] else ('N' if y == tops[x] else 'nN'[(x // 2 + y // 3) % 2] if x % 4 else 'n')
        rows.append(row)
    return rows


def model():
    b = []
    B = 'body'
    # 骨盤（上の腰）と胴（肋）・首
    b += [
        Box('pelvis', B, [-3.4, 17.0, -2.2], [3.4, 21.6, 2.0], 'rg'),
        Box('hip_bone', B, [-4.6, 19.4, -1.6], [4.6, 22.2, 1.6], 'sl'),
        Box('waist', B, [-2.4, 14.6, -1.6], [2.4, 17.4, 1.4], 'sl'),
        Box('ribcage', B, [-3.6, 9.0, -2.2], [3.6, 15.0, 1.8], 'sl', art={'north': (RIBS[2:14], P, ''), 'south': (SPINE[:12], P, '')}),
        Box('chest_low', B, [-3.0, 7.6, -1.8], [3.0, 9.4, 1.4], 'sl'),
        Box('spine', B, [-0.6, 8.0, 1.6], [0.6, 21.0, 2.6], 'bn',
            art={'south': (['BB', 'bb', 'dd'] * 9, P, ''), 'east': (['B.', 'b.', 'dd'] * 9, P, ''), 'west': (['.B', '.b', 'dd'] * 9, P, '')}),
    ]
    rf = rags(10, 12, 1)
    rs = rags(8, 6, 2)
    b += [
        Box('rag_f', B, [-3.0, 21.0, -2.3], [3.0, 25.4, -2.3], 'cl', rim=False, art={'north': (rf, P, ''), 'south': (rf, P, '')}),
        Box('rag_b', B, [-3.0, 21.0, 2.1], [3.0, 25.0, 2.1], 'cl', rim=False, art={'north': (rf, P, ''), 'south': (rf, P, '')}),
        Box('rag_l', B, [3.5, 21.6, -1.6], [3.5, 24.6, 1.4], 'cl', rim=False, art={'east': (rs, P, ''), 'west': (rs, P, '')}),
    ]
    b.append(mirror(b[-1], 'rag_r'))
    # 頭（逆さ）: 首と頭。顔は逆さ
    H = 'head'
    b += [
        Box('neck', H, [-1.2, 5.6, -1.0], [1.2, 8.4, 1.2], 'sl'),
        Box('skull', H, [-2.9, 0.8, -2.8], [2.9, 6.2, 2.6], 'sl', rot=[-10, 0, 0], pivot=[0, 5.5, 0],
            art={'north': (FACE, P, '')}),
        Box('jaw', H, [-2.4, 5.6, -3.0], [2.4, 6.8, 1.6], 'sl', rot=[-10, 0, 0], pivot=[0, 5.5, 0]),
    ]
    hair = [''.join('.' if (x * 7 + y * 3) % 5 == 0 and y > 1 else ('K' if (x + y) % 3 else 'd') for x in range(12)) for y in range(5)]
    b.append(Box('hair_f', H, [-2.9, -1.2, -2.9], [2.9, 1.2, -2.9], 'cl', rim=False, rot=[-10, 0, 0], pivot=[0, 5.5, 0],
                 art={'north': (hair[::-1], P, ''), 'south': (hair[::-1], P, '')}))
    b.append(Box('hair_s', H, [2.95, -1.2, -2.6], [2.95, 1.2, 2.6], 'cl', rim=False, rot=[-10, 0, 0], pivot=[0, 5.5, 0],
                 art={'east': (hair[::-1], P, ''), 'west': (hair[::-1], P, '')}))
    b.append(mirror(b[-1], 'hair_s2'))
    # 腕（arm_l は +X）: 腰の横の肩の節 → 肘を外へ張る → 床の手
    hu = hand_up(10, 12)
    arm = [
        Box('shoulder_l', 'arm_l', [2.6, 19.2, -1.6], [5.2, 22.4, 1.6], 'sl'),
        seg('upper_l', 'arm_l', (4.0, 21.0, 0.0), (8.4, 12.6, 1.8), 2.2, 2.2, 'sl'),
        Box('elbow_l', 'arm_l', [7.4, 11.6, 0.8], [9.4, 13.6, 2.8], 'sl'),
        seg('fore_l', 'arm_l', (8.4, 12.6, 1.8), (5.2, 1.4, -1.8), 1.8, 1.8, 'sl'),
        Box('hand_l', 'arm_l', [2.8, 0.0, -5.8], [7.6, 1.4, -0.4], 'bn', art={'up': (hu, P, 'rR')}),
    ]
    for i, dx in enumerate((-1.8, 0.0, 1.8)):
        arm.append(seg(f'claw{i}_l', 'arm_l', (5.2 + dx, 0.7, -5.4), (5.2 + dx * 1.3, 0.3, -8.6), 0.9, 0.9, 'bn',
                       art={'up': (['BBBBBBw'], P, '')}))
    arm.append(seg('thumb_l', 'arm_l', (3.2, 0.7, -2.0), (1.6, 0.4, -4.2), 0.9, 0.9, 'bn'))
    for x in arm:
        b.append(x)
        b.append(mirror(x, x.name[:-2] + '_r', 'arm_r'))
    # 脚（leg_l は +X）: 上へ伸び、膝を前へ少し曲げ、上の端に長い素足（指は前へ）
    leg = [
        seg('thigh_l', 'leg_l', (1.8, 17.6, 0.0), (3.6, 23.4, -1.6), 2.4, 2.4, 'sl'),
        Box('knee_l', 'leg_l', [2.6, 22.5, -2.6], [4.6, 24.3, -0.6], 'sl'),
        seg('shin_l', 'leg_l', (3.6, 23.4, -1.6), (4.4, 28.0, 0.4), 1.8, 1.8, 'sl'),
        Box('foot_l', 'leg_l', [3.2, 27.6, -4.4], [5.6, 29.0, 1.4], 'bn',
            art={'down': (['BbBbB', 'bbbbb'] + ['bbbbb'] * 10, P, '')}),
    ]
    for x in leg:
        b.append(x)
        b.append(mirror(x, x.name[:-2] + '_r', 'leg_r'))
    return b


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    r = build(model(), MATS, BONES, out / 'ceiling_walker_F.geo.json', out / 'ceiling_walker_F.png', 2,
              'geometry.ceiling_walker_lowpoly', glow_png=out / 'ceiling_walker_glow.png')
    print(r)
