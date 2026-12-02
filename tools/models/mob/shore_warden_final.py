# -*- coding: utf-8 -*-
"""潮の番人（shore_warden）の箱の模型（12/02、手順 1）。
  python -I tools/models/mob/shore_warden_final.py <出力フォルダ>
沈んだ塩の蔵の主（名づき）。珊瑚憑きの変種で、銛を突き（thrust）、満ち潮の輪で床を水に沈める（ring）（doc 08・55）。
前は +Z（root の骨が Y に 180 回っている。右の前腕は休みで前へ 70° 上がり、受け口 socket_main に銛の別メッシュが付く。銛はここで作らない）。
1 単位 = 1 画素。骨は今の geo のまま。
形: 細くかがんだ珊瑚憑きと違い、まっすぐ立つ太い胴の番人。頭は高い巻貝の兜（螺旋の段が後ろへ上がる。覆う兜なので顔は描かず、口の暗い覗きに小さな目）・
兜の両脇から枝分かれする赤い珊瑚の角（左が大きく右が小さい）・左肩に大きな二枚貝の肩当て（右は藤壺の小さな肩）・胸に帆立の板・
だらりと長い左手（珊瑚の指）・右手は銛を握る拳・腰布・背の後ろに浮く潮の輪（貝と真珠が 8 つ、体に付かない）。
色: 鎧は藤壺の灰白と貝の生成り / 肌は水死の灰青 / 腰布は暗い青緑 / 珊瑚は紅 / 巻貝は生成りに橙の帯。光る所は潮の輪の真珠だけ。
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror, build  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/shore_warden_lowpoly.geo.json'

MATS = {
    'ar': {'ramp': ['#4c4a44', '#5e5b53', '#706d63', '#838074', '#969386', '#a9a698', '#bbb8aa', '#cccabd'], 'pat': 'plain', 'noise': 0.3},
    'sk': {'ramp': ['#26353a', '#2f4146', '#384d52', '#425a5f', '#4d676b', '#587478', '#648185', '#708e92'], 'pat': 'plain', 'noise': 0.3},
    'cl': {'ramp': ['#0e1f20', '#13292a', '#183334', '#1e3d3e', '#244848', '#2b5352', '#325e5c', '#3a6966'], 'pat': 'plain', 'noise': 0.3},
    'co': {'ramp': ['#4a0c10', '#5e1015', '#73151a', '#881b20', '#9d2227', '#b12a2e', '#c33536', '#d4423f'], 'pat': 'plain', 'noise': 0.4},
    'cn': {'ramp': ['#7a6a52', '#8c7b61', '#9e8d71', '#b09e82', '#c1af93', '#d0bfa5', '#ddcdb5', '#e9dbc5'], 'pat': 'plain', 'noise': 0.3},
    'bc': {'ramp': ['#55534c', '#67655d', '#79776e', '#8b8980', '#9d9b92', '#aeada4', '#bfbeb6', '#d0cfc8'], 'pat': 'plain', 'noise': 0.3},
    'dk': {'ramp': ['#060a0b', '#0a1011', '#0e1517', '#121b1d', '#162123', '#1a2729', '#1e2d2f', '#223335'], 'pat': 'plain', 'noise': 0.3},
    'gl': {'ramp': ['#7fc9c2', '#94d6cf', '#a8e2db', '#bbebe5', '#cdf2ed', '#ddf7f3', '#ebfbf8', '#f7fffd'], 'pat': 'plain', 'noise': 0.3, 'glow': True},
    'clr': {'ramp': ['#000000'] * 8, 'pat': 'clear'},
}

P = {
    'k': '#060a0b', 'o': '#c8743c', 'O': '#a85a2c', 'w': '#e9dbc5', 'W': '#b09e82', 'b': '#9d9b92', 'B': '#55534c',
    'r': '#b12a2e', 'R': '#5e1015', 'e': '#cdf2ed', 'c': '#244848', 'C': '#13292a', 'g': '#838074', 'G': '#4c4a44',
}


def scallop_art(w, h):
    """帆立の板: 下の真ん中の蝶番から扇に開く肋（W）と、上の縁の波（1 画素おきに欠く）"""
    # 12/02 Blockbench で見て描き直し: 扇の外形（行ごとの半幅）と、上の 4 点から蝶番へ集まる 4 本の肋の線
    # 左右対称に手で描く（10 x 9 だけ）。2 本の肋が蝶番へ集まる
    assert (w, h) == (10, 9)
    return [
        '..wwwwww..',
        '.wWwwwwWw.',
        'wwWwwwwWww',
        'wwwWwwWwww',
        'wwwWwwWwww',
        '.wwwWWwww.',
        '..wwWWww..',
        '...wWWw...',
        '...WWWW...',
    ]


# 胸の鎧（南 14 x 13）: 帯の継ぎ目 2 本（G）と、藤壺の小さな輪 3 つ（置いた位置。帆立の板の外）
CHEST_S = [
    'gggggggggggggg',
    '.b..........b.',
    'bBb........bBb',
    '.b............',
    'GGGGGGGGGGGGGG',
    '..............',
    '..............',
    '..............',
    'GGGGGGGGGGGGGG',
    '..............',
    '............b.',
    '...........bBb',
    '............b.',
]
# 背（北 14 x 13）: 継ぎ目 2 本と、斜めに 2 つの藤壺
CHEST_N = [
    'gggggggggggggg',
    '..............',
    '..b...........',
    '.bBb..........',
    'GGbGGGGGGGGGGG',
    '..............',
    '..........b...',
    '.........bBb..',
    'GGGGGGGGGGbGGG',
    '..............',
    '..............',
    '..............',
    '..............',
]


def held_harpoon():
    """銛（shore_harpoon_final.py の箱）を socket_main に。握りを右の拳の中心へ寄せる（受け口の支点から (-1.0, 2.09, 3.98)。
    受け口の X -150° を解いて求めた。12/02）。材は番人と名前がぶつからないよう h_ を付ける"""
    import shore_harpoon_final as hp
    off = (-1.0, 2.09, 3.98)
    out = []
    for x in hp.harpoon():
        x.frm = [x.frm[i] + off[i] for i in range(3)]
        x.to = [x.to[i] + off[i] for i in range(3)]
        if x.pivot is not None:
            x.pivot = [x.pivot[i] + off[i] for i in range(3)]
        x.mat = 'clr' if x.mat == 'cl' else 'h_' + x.mat
        out.append(x)
    return out


def all_mats():
    import shore_harpoon_final as hp
    m = dict(MATS)
    m.update({'h_' + k: v for k, v in hp.MATS.items() if k != 'cl'})
    return m


def warden():
    b = [
        # 脚（左 +X。右は鏡）: 巻き布の脛と、藤壺の膝当て・重い足
        Box('leg_l', 'leg_l', [1.0, 2.5, -2.6], [6.6, 17.0, 2.6], 'cl',
            art={'south': (['......'] * 8 + ['CCCCCC', '......', '......', 'CCCCCC', '......', '......'], P, '')}),
        Box('knee_l', 'leg_l', [1.4, 8.0, 2.4], [6.2, 12.0, 3.6], 'bc'),
        Box('foot_l', 'leg_l', [0.6, 0.0, -3.0], [7.0, 3.0, 4.6], 'ar'),
        # 腰: 帯と腰布（前後の透ける板の裾）
        Box('hips', 'body', [-6.0, 15.0, -4.0], [6.0, 21.0, 4.0], 'cl'),
        Box('belt', 'body', [-6.4, 19.0, -4.4], [6.4, 21.4, 4.4], 'ar',
            art={'south': (['gggggggggggggg', 'GwGGGGGGGGGGwG'], P, ''), 'north': (['gggggggggggggg', 'GGGGGGGGGGGGGG'], P, '')}),
        Box('cloth_f', 'body', [-5.0, 8.0, 4.6], [5.0, 19.0, 4.6], 'clr', rim=False,
            art={'south': (['cccccccccc'] * 8 + ['ccCccccCcc', 'c.ccc.cc.c', '.c..c.c..c'], P, ''),
                 'north': (['cccccccccc'] * 8 + ['ccCccccCcc', 'c.cc.ccc.c', 'c..c.c..c.'], P, '')}),
        Box('cloth_b', 'body', [-5.0, 9.0, -4.6], [5.0, 19.0, -4.6], 'clr', rim=False,
            art={'south': (['cccccccccc'] * 7 + ['ccCccCcccc', 'c.ccc.c.cc', '.c..c...c.'], P, ''),
                 'north': (['cccccccccc'] * 7 + ['ccCccCcccc', 'cc.c.ccc.c', '.c...c..c.'], P, '')}),
        # 胴: 太い樽の胸（藤壺の鎧）・胸の帆立の板
        Box('chest', 'body', [-7.2, 21.0, -5.4], [7.2, 34.0, 5.4], 'ar',
            art={'south': (CHEST_S, P, ''), 'north': (CHEST_N, P, '')}),
        Box('scallop', 'body', [-5.0, 23.0, 5.2], [5.0, 32.0, 6.6], 'cn',
            art={'south': (scallop_art(10, 9), P, '')}),
        Box('back_plate', 'body', [-6.0, 23.0, -6.6], [6.0, 33.0, -5.2], 'bc'),
        Box('collar', 'body', [-4.6, 33.4, -4.0], [4.6, 35.4, 4.0], 'bc'),
        # 頭: 巻貝の兜（下の口の縁・螺旋の段 3 つが後ろへ上がる・先）。覗きの暗がりに小さな目
        Box('helm', 'head', [-4.6, 34.0, -4.6], [4.6, 43.0, 4.8], 'cn',
            # 前の覗きは巻貝の口の形（角を落とした楕円）。目は光らない（光るのは潮の輪の真珠だけ）
            art={'south': (['wwwwwwwww', 'ooooooooo', 'wwwwwwwww', 'WWkkkkkWW', 'Wkkkkkkkw', 'Wkekkkekw', 'WWkkkkkWW', 'wWWWWWWWw', 'WWWWWWWWW'], P, ''),
                 'east': (['wwwwwwwww', 'ooooooooo', 'wwwwwwwww', 'wwOwwwwww', 'wwwOOwwww', 'wwwwwOOww', 'wwwwwwwOw', 'wwwwwwwww', 'WWWWWWWWW'], P, ''),
                 'west': (['wwwwwwwww', 'ooooooooo', 'wwwwwwwww', 'wwwwwwOww', 'wwwwOOwww', 'wwOOwwwww', 'wOwwwwwww', 'wwwwwwwww', 'WWWWWWWWW'], P, '')}),
        Box('helm_lip', 'head', [-5.2, 33.6, 3.6], [5.2, 35.2, 5.8], 'cn'),
        Box('whorl1', 'head', [-3.8, 42.6, -4.4], [3.8, 47.4, 3.0], 'cn', rot=[-16, 0, 0], pivot=[0, 43.0, -1.0],
            art={f: (['ooooooo', 'wwwwwww', 'wwwwwww', 'wwwwwww', 'OOOOOOO'], P, '') for f in ('east', 'west', 'south', 'north')}),
        Box('whorl2', 'head', [-2.7, 46.4, -6.4], [2.7, 50.4, -0.8], 'cn', rot=[-28, 0, 0], pivot=[0, 47.0, -2.0],
            art={f: (['ooooo', 'wwwww', 'wwwww', 'OOOOO'], P, '') for f in ('east', 'west', 'south', 'north')}),
        Box('whorl3', 'head', [-1.5, 49.4, -8.6], [1.5, 53.2, -5.2], 'cn', rot=[-40, 0, 0], pivot=[0, 50.4, -4.0]),
        # 珊瑚の角（左が大きい。右は小さい別の形）
        Box('coral_l', 'head', [4.0, 38.0, -1.1], [6.2, 49.0, 1.1], 'co', rot=[0, 0, -16], pivot=[4.6, 39.0, 0]),
        Box('coral_l_a', 'head', [5.6, 43.6, -1.0], [10.0, 45.6, 1.0], 'co', rot=[0, 0, 30], pivot=[6.0, 44.6, 0]),
        Box('coral_l_a2', 'head', [8.6, 45.0, -0.8], [9.9, 50.0, 0.4], 'co', rot=[0, 0, -10], pivot=[9.2, 45.4, 0]),
        Box('coral_l_b', 'head', [6.4, 48.0, -0.8], [7.7, 54.0, 0.4], 'co', rot=[0, 0, -30], pivot=[7.0, 48.4, 0]),
        Box('coral_r', 'head', [-6.0, 38.0, -1.0], [-4.0, 46.0, 1.0], 'co', rot=[0, 0, 18], pivot=[-4.6, 39.0, 0]),
        Box('coral_r_a', 'head', [-9.0, 43.0, -0.5], [-5.4, 44.2, 0.7], 'co', rot=[0, 0, -24], pivot=[-5.8, 43.6, 0]),
        Box('coral_r_b', 'head', [-8.4, 43.8, -0.4], [-7.3, 48.0, 0.6], 'co', rot=[0, 0, 12], pivot=[-7.8, 44.0, 0]),
        # 左腕（+X）: 二枚貝の大きな肩当て・腕・長い前腕と珊瑚の指の手
        Box('arm_l', 'arm_l', [6.6, 20.0, -2.0], [10.0, 32.0, 2.0], 'sk'),
        Box('clam_l', 'arm_l', [5.4, 30.0, -5.2], [13.4, 34.6, 5.2], 'cn', rot=[0, 0, -18], pivot=[6.0, 32.0, 0],
            art={'up': (['wwwwwwww'] + ['wWwwWwwW'] * 8 + ['oooooooo'], P, ''), 'east': (['wwwwwwwwww', 'wWwwWwwWww', 'wWwwWwwWww', 'oooooooooo', 'WWWWWWWWWW'], P, '')}),
        Box('clam_l_lo', 'arm_l', [6.0, 27.6, -4.6], [12.6, 30.4, 4.6], 'cn', rot=[0, 0, -18], pivot=[6.0, 32.0, 0]),
        Box('forearm_l', 'forearm_l', [6.4, 9.0, -1.8], [9.6, 20.6, 1.8], 'sk',
            art={'east': (['....', '....', 'bb..', 'bbb.'] + ['....'] * 8, P, '')}),
        Box('hand_l', 'forearm_l', [6.0, 4.6, -2.4], [10.0, 9.4, 2.6], 'sk'),
        Box('finger_l1', 'forearm_l', [6.4, 1.6, 1.2], [7.6, 5.0, 2.4], 'co'),
        Box('finger_l2', 'forearm_l', [8.4, 1.0, 1.0], [9.6, 5.0, 2.2], 'co'),
        Box('finger_l3', 'forearm_l', [7.4, 2.2, -2.2], [8.6, 5.0, -1.0], 'co'),
        # 右腕（-X）: 藤壺の小さな肩・腕・前腕（休みで前へ上がる）と銛を握る拳
        Box('arm_r', 'arm_r', [-10.0, 20.0, -2.0], [-6.6, 32.0, 2.0], 'sk'),
        Box('barn_shoulder', 'arm_r', [-11.0, 29.0, -3.4], [-5.8, 34.6, 3.4], 'bc',
            art={'west': (['bbbbbbb', '.b...b.', 'bBb.bBb', '.b...b.', '...b...', '..bBb..'], P, '')}),
        Box('barn_r1', 'arm_r', [-10.4, 34.4, -1.8], [-8.0, 36.0, 0.6], 'bc', art={'up': (['bbb', 'bBb', 'bbb'], P, '')}),
        Box('barn_r2', 'arm_r', [-8.6, 34.4, 0.8], [-6.6, 35.6, 2.8], 'bc', art={'up': (['bb', 'Bb'], P, '')}),
        Box('forearm_r', 'forearm_r', [-7.2, 11.0, -1.2], [-3.8, 20.4, 2.4], 'sk',
            art={'west': (['....', '....', 'bb..', 'bbb.'] + ['....'] * 6, P, '')}),
        Box('fist_r', 'forearm_r', [-7.6, 8.4, -1.6], [-3.4, 11.6, 2.8], 'sk'),
    ]
    by = {x.name: x for x in b}
    b.append(mirror(by['leg_l'], 'leg_r', 'leg_r'))
    b.append(mirror(by['knee_l'], 'knee_r', 'leg_r'))
    b.append(mirror(by['foot_l'], 'foot_r', 'leg_r'))
    # 背の後ろに浮く潮の輪: 貝と真珠を 4 つずつ交互に（体に付かない）
    cx, cy, cz, rr = 0.0, 30.0, -10.0, 9.5
    for k in range(8):
        a = math.radians(k * 45 + 22.5)
        x, y = cx + rr * math.cos(a), cy + rr * math.sin(a)
        if k % 2 == 0:
            b.append(Box(f'ring_pearl{k}', 'body', [x - 1.3, y - 1.3, cz - 1.3], [x + 1.3, y + 1.3, cz + 1.3], 'gl', rim=False))
        else:
            b.append(Box(f'ring_shell{k}', 'body', [x - 2.0, y - 2.0, cz - 0.6], [x + 2.0, y + 2.0, cz + 0.6], 'cn',
                         rot=[0, 0, k * 45 + 22.5], pivot=[x, y, cz],
                         art={f: (['.ww.', 'wWWw', 'wwww', 'oooo'], P, '') for f in ('north', 'south')}))
    b += held_harpoon()
    return b


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    r = build(warden(), all_mats(), BONES, out / 'shore_warden_F.geo.json', out / 'shore_warden_F.png', 1,
              'geometry.shore_warden_lowpoly', glow_png=out / 'shore_warden_glow.png')
    print(r)
