# -*- coding: utf-8 -*-
"""苔の亡者（moss_dead）の箱の模型（12/02、全自動の 1 案で清書）。
  python -I tools/models/mob/moss_dead_final.py <出力フォルダ>
岩鯨の丘陵の夜の強い敵（★）。遅いが硬い。太い右腕を振りかぶって叩きつけ、背の胞子の袋を膨らませて撒く（doc 44）。
前は -Z、左は +X、1 単位 = 1 画素（骨は人の 1.12 倍の座標）。骨は今の geo のまま。
形: 前かがみの人の骸に苔が厚く生えた姿。左右の差をはっきり: 左腕は細い灰色の骸の腕、右腕は苔と岩が育って膨れた太い腕
（肩に岩の塊、地面近くまで垂れる岩の拳）。頭は苔の頭巾に半分隠れ、こけた灰緑の顔に光る目。肩に苔の外套（縁は厚さ 0 の板）。
胴は破れた衣から片側のあばらが覗く。背に胞子の袋 3 つと小さな茸（袋の斑点が光る）。足もとは根が広がる。
色: 苔は深い緑 / 肌は灰緑 / 衣は焦げ茶 / 岩は灰 / 骨は象牙 / 胞子の袋は病んだ黄土。光るのは目と袋の斑点（淡い黄緑、岩鯨の光）。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror, build  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/moss_dead_lowpoly.geo.json'

MATS = {
    'ms': {'ramp': ['#16291f', '#1c3326', '#223d2d', '#294834', '#30533c', '#385e44', '#40694c', '#497455'], 'pat': 'hair', 'noise': 0.5},
    'sk': {'ramp': ['#3a4038', '#454b42', '#50574c', '#5c6357', '#686f62', '#747b6d', '#808779', '#8c9385'], 'pat': 'plain', 'noise': 0.4},
    'rg': {'ramp': ['#1a130e', '#221912', '#2a1f16', '#33261b', '#3c2d20', '#453425', '#4f3c2b', '#594431'], 'pat': 'cloth'},
    'st': {'ramp': ['#2a2b2c', '#343537', '#3e4042', '#494b4d', '#545759', '#606365', '#6c6f71', '#787b7d'], 'pat': 'stone', 'noise': 0.5},
    'bn': {'ramp': ['#6e6450', '#837861', '#988d74', '#aca288', '#bfb69c', '#d0c8b0', '#dfd8c3', '#ece7d5'], 'pat': 'plain', 'noise': 0.35},
    'sp': {'ramp': ['#5a4a26', '#6a582e', '#7a6637', '#8a7541', '#9a844c', '#a99358', '#b7a265', '#c4b073'], 'pat': 'plain', 'noise': 0.5},
    'dk': {'ramp': ['#070606', '#0c0a09', '#110e0c', '#16120f', '#1b1612', '#201a15', '#251e18', '#2a221b'], 'pat': 'plain', 'noise': 0},
    'cl': {'ramp': ['#000000'] * 8, 'pat': 'clear'},
}

P = {
    'k': '#0c0a09', 'g': '#cde27f', 'G': '#f4facb', 'm': '#223d2d', 'M': '#385e44', 'n': '#497455', 'N': '#5f8a63',
    's': '#50574c', 'S': '#747b6d', 'r': '#2a1f16', 'R': '#4f3c2b', 'b': '#bfb69c', 'B': '#ece7d5', 'o': '#3e4042', 'O': '#6c6f71',
    'y': '#8a7541', 'Y': '#b7a265', 'w': '#5a4a26',
}

# 顔（7 x 7。上 2 段は頭巾の陰）: こけた頬・光る目・開いた口
FACE = ['.......', '.......', '.kk.kk.', '.gk.kg.', '...s...', '.k.k.k.', '..kkk..']
# 外套の縁・根の板
DRAPE = ['nMnMmMnMnMn', 'mM.mMm.Mm.m', 'm..m.m..m..', '...m....m..']
ROOTS = ['..m.....m..', '.mM..M..Mm.', 'mm.mMm.mm.m']


def dead():
    b = [
        # 脚: 破れた衣の脚・膝に苔・足もとの根
        Box('leg_l_box', 'leg_l', [0.3, 1.0, -1.9], [4.3, 12.4, 1.9], 'rg', art={'north': (['....', '....', '.R..', 'R.R.'] + ['....'] * 7 + ['.r.r'], P, '')}),
        Box('knee_moss_l', 'leg_l', [0.1, 5.6, -2.2], [4.5, 7.6, 2.0], 'ms'),
        Box('foot_l', 'leg_l', [0.1, 0, -2.6], [4.5, 1.2, 2.0], 'sk', art={'up': (['ssss', 'SsSs', 'ssss', 'ssss'], P, '')}),
        Box('roots_l', 'leg_l', [-0.6, 0.1, -3.4], [5.2, 0.1, 2.6], 'cl', rim=False, art={f: (ROOTS[:3] + ['m.m..m.m..m', '..m...m....', 'm....m...m.'], P, '') for f in ('up', 'down')}),
        # 胴: 破れた衣・片側のあばら・苔の外套
        Box('torso', 'body', [-4.5, 12.3, -2.4], [4.5, 25.4, 2.4], 'rg',
            art={'north': (['.........', '.........', '.....kbk.', '.....bkb.', '.....kbk.', '.....bkb.', '......k..',
                            '.R.......', 'R.R......', '.........', '.r.......', '.........', 'RRRRRRRRR'], P, '')}),
        Box('mantle', 'body', [-5.6, 23.2, -3.0], [5.6, 26.6, 3.0], 'ms', art={'up': (['nNnMnNnMnNn'] + ['MnMnMnMnMnM'] * 5, P, '')}),
        Box('drape_front', 'body', [-5.5, 19.2, -3.05], [5.5, 23.2, -3.05], 'cl', rim=False, art={f: (DRAPE, P, '') for f in ('north', 'south')}),
        Box('drape_back', 'body', [-5.5, 19.2, 3.05], [5.5, 23.2, 3.05], 'cl', rim=False, art={f: (DRAPE, P, '') for f in ('north', 'south')}),
        Box('moss_belt', 'body', [-4.7, 13.6, -2.6], [4.7, 15.0, 2.6], 'ms'),
        # 頭: こけた顔と苔の頭巾
        Box('head_box', 'head', [-3.6, 27.0, -3.6], [3.6, 34.2, 3.6], 'sk', art={'north': (FACE, P, 'g')}),
        Box('hood_top', 'head', [-4.2, 32.4, -4.2], [4.2, 35.6, 4.2], 'ms', art={'up': (['nNnMnNnM', 'MnMnMnMn'] * 4, P, '')}),
        Box('hood_peak', 'head', [-3.0, 35.4, -1.6], [3.0, 36.8, 4.0], 'ms', rot=[-12, 0, 0], pivot=[0, 35.6, 1.0]),
        Box('hood_side_l', 'head', [3.2, 26.6, -3.9], [4.3, 32.6, 4.2], 'ms'),
        Box('hood_back', 'head', [-4.2, 26.6, 3.2], [4.2, 32.6, 4.3], 'ms'),
        Box('hood_fringe', 'head', [-4.0, 30.6, -4.25], [4.0, 32.6, -4.25], 'cl', rim=False,
            art={f: (['nMnMnMnM', 'm.M.m..M'], P, '')for f in ('north', 'south')}),
        Box('strand_l', 'head', [2.2, 27.4, -4.25], [3.4, 30.6, -4.25], 'cl', rim=False, art={f: (['M', 'm', 'm'], P, '') for f in ('north', 'south')}),
        # 左腕: 細い骸の腕
        Box('arm_l_up', 'left_arm', [4.7, 18.2, -1.5], [7.3, 25.4, 1.5], 'sk'),
        Box('arm_l_rag', 'left_arm', [4.5, 21.6, -1.7], [7.5, 25.8, 1.7], 'rg'),
        Box('arm_l_low', 'left_forearm', [4.9, 11.4, -1.3], [7.1, 18.6, 1.3], 'sk', art={'north': (['..', 'k.', '..', '.k', '..', '..', '..'], P, '')}),
        Box('hand_l', 'left_forearm', [4.7, 9.4, -1.6], [7.4, 11.6, 1.6], 'sk', art={'north': (['ss', 'kk'], P, '')}),
        # 右腕: 苔と岩で膨れた太い腕・肩の岩・岩の拳
        Box('arm_r_up', 'right_arm', [-8.8, 17.4, -2.7], [-3.8, 26.0, 2.7], 'ms'),
        Box('shoulder_rock', 'right_arm', [-9.8, 22.6, -3.4], [-3.4, 28.2, 3.4], 'st',
            art={'up': (['.OOOO.', 'OoooO.', 'Oo.oOO', '.OoooO', '..OOO.', '......'], P, '')}),
        Box('shoulder_moss', 'right_arm', [-9.4, 27.8, -2.6], [-4.2, 28.8, 2.2], 'ms'),
        Box('arm_r_low', 'right_forearm', [-9.0, 10.6, -3.0], [-3.6, 18.8, 3.0], 'ms',
            art={'north': (['......', '.oo...', '.oO...', '......', '...oo.', '...Oo.', '......', '......'], P, '')}),
        Box('fist_rock', 'right_forearm', [-10.0, 4.6, -3.8], [-2.8, 11.2, 3.8], 'st',
            art={'north': (['.O.O.O.', 'OoOoOoO', 'ooooooo', 'o.oOo.o', 'ooooooo', '.o.o.o.'], P, ''),
                 'down': (['ooooooo'] * 7, P, '')}),
        Box('fist_moss', 'right_forearm', [-9.6, 10.8, -3.4], [-3.2, 12.0, 3.4], 'ms'),
        # 背の胞子の袋と茸
        Box('sac_big', 'pack', [-3.4, 16.4, 2.4], [2.6, 24.0, 7.4], 'sp',
            art={'south': (['.YY...', 'Y..g..', '...Gg.', '.g....', '....Y.', 'Y.....', '..g...', '.....Y'], P, 'gG'),
                 'up': (['.Yy...', 'y..g..', '....Y.', '.g....', '..y...'], P, 'g')}),
        Box('sac_small', 'pack', [1.4, 21.2, 2.4], [4.8, 25.8, 5.8], 'sp', art={'south': (['.Y.', 'g..', '..G', '.y.', 'Y..'], P, 'gG')}),
        Box('sac_low', 'pack', [-4.6, 14.4, 2.4], [-1.6, 17.8, 5.2], 'sp', art={'south': (['.g.', 'Y..', '..y'], P, 'g')}),
        Box('cap_a', 'pack', [-2.2, 24.4, 3.8], [1.4, 25.2, 7.0], 'sp', art={'up': (['YyYy', 'yggy', 'yYYy'], P, 'g')}),
        Box('stem_a', 'pack', [-0.8, 23.8, 5.0], [0.0, 24.4, 5.8], 'bn'),
    ]
    by = {x.name: x for x in b}
    by['torso'].tiles = [(('east', 'west', 'south'), ['R.r.'], P, '', -1)]
    by['arm_r_up'].tiles = [(('north', 'south', 'east', 'west'), ['nM', 'Mm'], P, '', 0)]
    pairs = {'leg_l_box': ('leg_r_box', 'leg_r'), 'knee_moss_l': ('knee_moss_r', 'leg_r'), 'foot_l': ('foot_r', 'leg_r'),
             'roots_l': ('roots_r', 'leg_r'), 'hood_side_l': ('hood_side_r', 'head'), 'strand_l': ('strand_r', 'head')}
    for src, (nm, bone) in pairs.items():
        b.append(mirror(by[src], nm, bone))
    return b


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    r = build(dead(), MATS, BONES, out / 'moss_dead_F.geo.json', out / 'moss_dead_F.png', 1, 'geometry.moss_dead_lowpoly',
              glow_png=out / 'moss_dead_F_glow.png')
    print(r)
