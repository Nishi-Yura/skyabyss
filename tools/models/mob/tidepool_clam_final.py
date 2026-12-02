# -*- coding: utf-8 -*-
"""潮だまり貝（tidepool_clam）の箱の模型（12/02、全自動の 1 案で清書）。
  python -I tools/models/mob/tidepool_clam_final.py <出力フォルダ>
潮の地上の敵。浜に伏せた大きな二枚貝で、近づくと殻を開けて真珠の光で誘い、挟む（doc 44）。前は -Z、左は -X、1 単位 = 1 画素。
骨は今の geo のまま（lid は後ろ z 5.6 の蝶番で前の縁が上がる。pearl は前の縁の内側）。
形: 低く広い下の殻（2 段の縁）・3 段に盛り上がる上の殻（てっぺんの蝶番の瘤）・両の殻の前の縁に波打つ歯（厚さ 0 の板。閉じると噛み合う）・
殻の内に青緑の身（外套膜の縁は明るい）・前の縁の真ん中に光る真珠・殻の上にフジツボの小さな箱と海藻の板。
色: 殻は灰青（成長の輪の暗い帯と明るい肋）/ 縁と歯は生成り / 身は青緑・紫 / 真珠は淡い桃白で光る / フジツボは白 / 海藻は茶緑。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror, build  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/tidepool_clam_lowpoly.geo.json'

MATS = {
    'sh': {'ramp': ['#3d4651', '#4a5460', '#58636f', '#66727e', '#75818c', '#85909a', '#959fa8', '#a6afb7'], 'pat': 'plain', 'noise': 0.35},
    'ri': {'ramp': ['#6e6754', '#837c67', '#98917b', '#aca68f', '#bfb9a2', '#d0cab4', '#dfd9c4', '#ece7d4'], 'pat': 'plain', 'noise': 0.25},
    'mt': {'ramp': ['#16323a', '#1c3f48', '#234d57', '#2b5c66', '#346c75', '#3e7c84', '#498c93', '#559ca2'], 'pat': 'plain', 'noise': 0.3},
    'pl': {'ramp': ['#c9a9b4', '#d6b9c2', '#e2c9d0', '#ecd8dd', '#f4e5e8', '#faf0f2', '#fff8f9', '#ffffff'], 'pat': 'plain', 'noise': 0.1, 'glow': True},
    'bn': {'ramp': ['#7a7466', '#8f897a', '#a49e8f', '#b8b3a4', '#cbc6b8', '#dcd8cb', '#ebe8dd', '#f6f4ec'], 'pat': 'plain', 'noise': 0.3},
    'cl': {'ramp': ['#000000'] * 8, 'pat': 'clear'},
}

P = {
    'k': '#14181c', 'g': '#4a5460', 'G': '#333b44', 'h': '#959fa8', 'H': '#bcc5cc',
    'c': '#dfd9c4', 'C': '#bfb9a2', 'q': '#98917b',
    'm': '#234d57', 'M': '#3e7c84', 'n': '#6fc2bf', 'v': '#4b3060', 'V': '#7a4f8e',
    'p': '#fff8f9', 'P': '#ecd8dd',
    'w': '#f6f4ec', 'W': '#b8b3a4',
    'o': '#3b4a26', 'O': '#5c6d35', 'Y': '#7f8f45',
}

# 上の殻の上（14 x 13、上が前）: 後ろの蝶番から前へ広がる肋（明るい線）と、成長の輪（暗い帯）
LID_UP = [
    'cCcCcCcCcCcCcC',
    'h.h..h..h..h.h',
    'GGGGGGGGGGGGGG',
    'h.h..h..h..h.h',
    'h..h.h..h.h..h',
    'GGGGGGGGGGGGGG',
    '.h.h.h..h.h.h.',
    '.h..hh..hh..h.',
    'GGGGGGGGGGGGGG',
    '..h.hh..hh.h..',
    '...h.h..h.h...',
    '...hhh..hhh...',
    '....hh..hh....',
]
# 殻の横（13 x 4、西の面）: 成長の輪の段
SIDE = [
    'cCcCcCcCcCcCc',
    'hhhhhhhhhhhhh',
    'GGGGGGGGGGGGG',
    'ggggggggggggg',
]
# 前の縁の波の歯（15 x 2）
TEETH_LID = ['ccCccCccCccCccC', 'c.c.c.c.c.c.c.c']
TEETH_LOW = ['c.c.c.c.c.c.c.c', 'CccCccCccCccCcc']
# 身（外套膜）の上（12 x 11、上が前）: 明るい縁の波と紫の斑
MANTLE = [
    'nMnnMnnMnnMn',
    'MmmmmmmmmmmM',
    'mmVmmmmmmVmm',
    'mmmmmvmmmmmm',
    'mmmmmmmmmmmm',
    'mVmmmmmmmmVm',
    'mmmmmmvmmmmm',
    'mmmmmmmmmmmm',
    'mmmvmmmmVmmm',
    'mmmmmmmmmmmm',
    'mmmmmmmmmmmm',
]
KELP = ['.O.', 'oO.', '.Oo', '.oY', 'oO.', '.O.']


ANG = (-44, -22, 0, 22, 44)


def rib_up(n):
    """肋の上（3 x n、上が前）: 真ん中の明るい肋と成長の輪"""
    rows = []
    for i in range(n):
        rows.append('GGG' if i % 4 == 2 else ('hHh' if i else 'cCc'))
    return rows


def clam():
    b = []
    # 下の殻と上の殻: 後ろの蝶番（z 5.6）から扇に開く 5 本の肋。真ん中ほど高く長い
    for i, a in enumerate(ANG):
        k = abs(a) // 22  # 0 真ん中 / 1 / 2 外
        ln = (13.0, 12.6, 11.4)[k]
        top = (7.2, 6.6, 5.6)[k]
        bot = (0.2, 0.6, 1.4)[k]
        b.append(Box(f'low_rib{i}', 'body', [-1.8, bot, 5.6 - ln], [1.8, 4.0, 5.6], 'sh', rot=[0, a, 0], pivot=[0, 2.0, 5.6],
                     art={'north': (['hhhh', 'gggg', 'gGgG', 'GGGG'], P, ''), 'west': (SIDE[1:], P, ''), 'east': (SIDE[1:], P, '')}))
        b.append(Box(f'lid_rib{i}', 'lid', [-1.8, 3.6, 5.6 - ln - 0.2], [1.8, top, 5.6], 'sh', rot=[0, a, 0], pivot=[0, 3.6, 5.6],
                     art={'up': (rib_up(int(ln)), P, ''), 'north': ((['cCcC'] + ['hhhh', 'gggg', 'gGgG'] * 2)[:int(top - 3.6)], P, ''),
                          'west': (['GGGGGGGGGGGGG'] + ['ggggggggggggg'] * 3, P, ''), 'east': (['GGGGGGGGGGGGG'] + ['ggggggggggggg'] * 3, P, '')}))
    b += [
        Box('low_core', 'body', [-5.0, 0.4, -5.0], [5.0, 3.8, 5.0], 'sh'),
        Box('lid_core', 'lid', [-5.0, 3.8, -5.0], [5.0, 5.4, 5.0], 'sh'),
        # 身（外套膜）: 下の殻の内。開けると見える
        Box('mantle', 'body', [-4.6, 3.8, -5.6], [4.6, 4.4, 3.0], 'mt', art={'up': (MANTLE, P, ''), 'north': (['nMnMnMnMn'], P, '')}),
        Box('lid_inside', 'lid', [-4.6, 3.4, -5.6], [4.6, 3.6, 3.0], 'mt', art={'down': (['VvVvVvVvV'] + ['v' * 9] * 8, P, '')}),
        # 蝶番の瘤
        Box('hinge', 'lid', [-2.4, 4.0, 4.6], [2.4, 7.6, 6.8], 'sh', art={'south': (['hhhhh', 'GGGGG', 'hhhhh', 'GGGGG'], P, ''),
                                                                         'up': (['HHHHH', 'hhhhh'], P, '')}),
        # フジツボと海藻
        Box('barnacle_a', 'body', [-7.4, 1.6, -1.8], [-6.4, 2.8, -0.8], 'bn', art={'west': (['w', 'W'], P, '')}),
        Box('barnacle_b', 'lid', [2.8, 6.4, -2.2], [4.2, 7.6, -0.8], 'bn', art={'up': (['Ww', 'wW'], P, ''), 'north': (['wW'], P, '')}),
        Box('barnacle_c', 'lid', [-1.0, 7.2, 1.4], [0.2, 8.0, 2.6], 'bn'),
        Box('kelp', 'lid', [-1.8, 7.0, -0.6], [-1.8, 12.0, 2.4], 'cl', rim=False, rot=[-14, 0, 0], pivot=[-1.8, 7.0, 0.8],
            art={'east': (KELP, P, ''), 'west': ([ln[::-1] for ln in KELP], P, '')}),
        # 真珠: 前の縁の内（光る）。台の身の盛り
        Box('pearl_bed', 'pearl', [-1.8, 3.6, -7.0], [1.8, 4.2, -4.8], 'mt', art={'up': (['nnn', 'MMM'], P, '')}),
        Box('pearl', 'pearl', [-1.2, 3.8, -6.8], [1.2, 5.2, -5.2], 'pl', rim=False,
            art={'north': (['.Pp.', 'PpPp'], P, 'pP'), 'up': (['pp', 'Pp'], P, 'pP')}),
    ]
    by = {x.name: x for x in b}
    b.append(mirror(by['barnacle_a'], 'barnacle_a2', 'body'))
    return b


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    r = build(clam(), MATS, BONES, out / 'tidepool_clam_F.geo.json', out / 'tidepool_clam_F.png', 1,
              'geometry.tidepool_clam_lowpoly', glow_png=out / 'tidepool_clam_glow.png')
    print(r)
