# -*- coding: utf-8 -*-
"""苔石の丸獣（moss_roller）の箱の模型（12/02、手順 1 のラフ）。
  python -I tools/models/mob/moss_roller_final.py <出力フォルダ>
鯨見の珍しい小さな獣（doc 44 の 125〜131）。人が近づくと丸まって転がって逃げる（アニメ roll で shell_f・shell_b が 48° 回る）。
前は -Z、_l は +X、1 単位 = 2 画素。骨は今の geo のまま。
形: 石の帯を 4 枚重ねた高い丸屋根の甲（前の 2 枚は shell_f、後ろの 2 枚は shell_b。z = 0 で分けて少し重ねる）・甲の天辺に
黄緑の苔の座布団と脇へ垂れる苔の房（厚さ 0 の板）・白い小花・先の尖った小さな頭（石の額当て・丸い耳・桃色の鼻）・節の尾・短い脚に白い爪。
色: 甲は温かい灰の石（帯の縁は明るい線、継ぎ目は暗い線）/ 苔は黄緑（苔這いの青緑・骨負いのオリーブと分ける）/ 顔・脚・腹は砂色 / 爪は骨の白。
光る所はない（逃げる獣なので光らせない）。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror_lr, build, rod_fwd  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/moss_roller_lowpoly.geo.json'

MATS = {
    'st': {'ramp': ['#2e2d2c', '#3d3b38', '#4d4a45', '#5e5a53', '#706b62', '#837d72', '#968f82', '#aaa293'], 'pat': 'plain', 'noise': 0.3},
    'ms': {'ramp': ['#2c3d10', '#3a5014', '#4a6419', '#5b781e', '#6d8c25', '#80a02e', '#94b33a', '#a9c64a'], 'pat': 'plain', 'noise': 0.3},
    'sk': {'ramp': ['#4e3e2e', '#604c38', '#735b43', '#866b4f', '#987c5c', '#a98d6a', '#b99e79', '#c8ae89'], 'pat': 'plain', 'noise': 0.3},
    'bl': {'ramp': ['#7f7660', '#90876f', '#a1987f', '#b1a98f', '#c0b9a0', '#cdc7b0', '#d9d4bf', '#e4e0cd'], 'pat': 'plain', 'noise': 0.2},
    'dk': {'ramp': ['#141210', '#1c1916', '#24201c', '#2d2822', '#363029', '#3f3830', '#484037', '#51493e'], 'pat': 'plain', 'noise': 0.2},
    'bn': {'ramp': ['#7a7262', '#8d8574', '#a09886', '#b3ab98', '#c5bea9', '#d5cfbb', '#e3decb', '#efebdb'], 'pat': 'plain', 'noise': 0.2},
    'cl': {'ramp': ['#000000'] * 8, 'pat': 'clear'},
}

P = {
    'k': '#151311', 'D': '#2e2b28', 'd': '#45413b', 's': '#837d72', 'S': '#aaa293', 'L': '#c4bcab',
    'g': '#3a5014', 'G': '#5b781e', 'm': '#80a02e', 'M': '#a9c64a', 'y': '#cfe07a',
    'w': '#f2efe2', 'W': '#d6d0bd', 'o': '#e8c24a', 'p': '#c98a86', 'e': '#0e0c0b', 'E': '#e9e4d6',
    't': '#866b4f', 'T': '#b99e79',
}


def x2(lines):
    """1 字 = 2x2 画素へ（ppu=2 の面に 1 単位の粗さで描く）"""
    out = []
    for ln in lines:
        w = ''.join(c * 2 for c in ln)
        out += [w, w]
    return out


# 甲の帯の脇の鱗板（4 画素ごとの縦の継ぎ目・5 段ごとの横の継ぎ目）
SCUTE = [['Dsss'], ['dsSs'], ['dsss'], ['dsss'], ['DddD']]
# 苔の房（脇へ垂れる。透ける板）
FRINGE = [
    'MMmMMmmMMmMM',
    'mGmmGmmmGmmG',
    'GgG.GmG.GgG.',
    'g.g..G...g..',
    '.....g......',
]


def band(name, bone, x, y0, y1, z0, z1, tilt=0, piv=None):
    """甲の帯 1 枚: 下の太い段・中の段・天辺の段の 3 段で丸屋根に見せる（端の帯は外へ傾ける）"""
    h = y1 - y0
    kw = {'rot': [tilt, 0, 0], 'pivot': piv} if tilt else {}
    lo = Box(name, bone, [-x, y0, z0], [x, y0 + h * 0.62, z1], 'st', **kw)
    mid = Box(name + '_mid', bone, [-x + 0.9, y0 + h * 0.6, z0 + 0.15], [x - 0.9, y0 + h * 0.86, z1 - 0.15], 'st', **kw)
    top = Box(name + '_top', bone, [-x + 2.0, y0 + h * 0.84, z0 + 0.3], [x - 2.0, y1, z1 - 0.3], 'st', **kw)
    for i, bx in enumerate((lo, mid, top)):
        bx.tiles = [(('east', 'west', 'north', 'south'), ['L'], P, '', 0),
                    (('east', 'west', 'north', 'south'), ['D'], P, '', -1)]
    return [lo, mid, top]


def roller():
    b = []
    # 甲: 前 2 枚（shell_f）・後ろ 2 枚（shell_b）。真ん中の 2 枚が高い
    b += band('band1', 'shell_f', 4.2, 3.4, 9.4, -5.4, -2.8, -14, [0, 3.4, -2.8])
    b += band('band2', 'shell_f', 4.8, 3.0, 11.0, -3.1, 0.3)
    b += band('band3', 'shell_b', 4.8, 3.0, 11.0, -0.3, 3.1)
    b += band('band4', 'shell_b', 4.2, 3.4, 9.4, 2.8, 5.4, 14, [0, 3.4, 2.8])
    # 甲の裾の縁（帯の下の暗い裏。中が見えないよう底を閉じる）
    b += [
        Box('skirt_f', 'shell_f', [-4.2, 3.0, -4.8], [4.2, 3.6, 0.2], 'dk'),
        Box('skirt_b', 'shell_b', [-4.2, 3.0, -0.2], [4.2, 3.6, 4.8], 'dk'),
    ]
    # 苔の座布団（天辺。前後の甲にまたがらないよう前後で分ける）と脇へ垂れる房
    mf = Box('moss_f', 'shell_f', [-2.6, 10.8, -2.8], [2.6, 11.8, 0.2], 'ms',
             art={'up': (x2(['mMMmmM', 'MmGGmm', 'mmmGMm']), P, '')})
    mb = Box('moss_b', 'shell_b', [-2.4, 10.8, -0.2], [2.4, 11.6, 2.8], 'ms',
             art={'up': (x2(['MmmMMm', 'mGmmmM', 'mmGGmm']), P, '')})
    mt = Box('moss_tuft', 'shell_f', [-1.4, 11.8, -2.2], [1.0, 12.6, -0.4], 'ms')
    b += [mf, mb, mt]
    b += [
        Box('fringe_fl', 'shell_f', [4.85, 5.8, -3.0], [4.85, 8.9, 0.2], 'cl', rim=False,
            art={'east': (FRINGE, P, ''), 'west': (FRINGE, P, '')}),
        Box('fringe_bl', 'shell_b', [4.85, 6.2, -0.2], [4.85, 8.9, 3.0], 'cl', rim=False,
            art={'east': ([ln[::-1] for ln in FRINGE], P, ''), 'west': ([ln[::-1] for ln in FRINGE], P, '')}),
        # 白い小花（天辺の苔に 3 輪。花びらは十字の透ける板）
        Box('flower_a', 'shell_f', [-0.9, 12.62, -1.9], [0.3, 12.62, -0.7], 'cl', rim=False,
            art={'up': (['.w.', 'wow', '.w.'], P, ''), 'down': (['.w.', 'wow', '.w.'], P, '')}),
        Box('flower_b', 'shell_b', [0.8, 11.62, 0.8], [2.0, 11.62, 2.0], 'cl', rim=False,
            art={'up': (['.w.', 'wow', '.w.'], P, ''), 'down': (['.w.', 'wow', '.w.'], P, '')}),
        Box('flower_c', 'shell_f', [-2.3, 11.82, -2.6], [-1.3, 11.82, -1.6], 'cl', rim=False,
            art={'up': (['.w.', 'wow', '.w.'], P, ''), 'down': (['.w.', 'wow', '.w.'], P, '')}),
    ]
    # 体の芯（腹）: 甲の中を閉じる
    b.append(Box('belly', 'body', [-3.2, 1.6, -4.4], [3.2, 4.2, 4.4], 'bl'))
    # 頭: 石の額当て・先の尖った鼻・丸い耳・小さな目
    face = x2(['TTTTTTTT', 'tTttttTt', 'ttTttTtt', 'tttttttt'])
    b += [
        Box('head_main', 'head', [-2.2, 3.6, -8.4], [2.2, 7.0, -4.4], 'sk',
            art={'north': (face, P, '')}),
        Box('brow_plate', 'head', [-2.5, 6.6, -8.0], [2.5, 7.8, -4.2], 'st', rot=[-8, 0, 0], pivot=[0, 7.0, -6.0]),
        Box('snout', 'head', [-1.2, 3.6, -10.4], [1.2, 5.6, -8.2], 'sk', rot=[6, 0, 0], pivot=[0, 4.6, -8.4],
            art={'north': (['TTTT', 'TppT', 'tppt', 'tttt'], P, ''), 'up': (['TTTT', 'tTTt', 'tttt', 'tttt'], P, '')}),
        Box('chin', 'head', [-1.6, 3.2, -9.0], [1.6, 3.8, -5.0], 'bl'),
        Box('ear_l', 'head', [1.2, 6.6, -5.6], [3.0, 8.8, -4.9], 'sk', rot=[-10, 26, -30], pivot=[1.6, 6.8, -5.2],  # 12/02 Blockbench: 耳を外へ
                  
            art={'north': (['.TT.', 'TppT', 'TppT', 'tppt'], P, ''), 'south': (['.TT.', 'tTTt', 'tttt', 'tttt'], P, '')}),
        Box('eye_l', 'head', [2.2, 5.0, -7.6], [2.3, 6.2, -6.4], 'dk',
            art={'east': (['eE', 'ee'], P, ''), 'west': (['Ee', 'ee'], P, '')}),
    ]
    by = {x.name: x for x in b}
    by['brow_plate'].tiles = [(('north', 'east', 'west', 'south'), ['L'], P, '', 0)]
    by['brow_plate'].art = {'up': (x2(['SSSSS', 'sssss', 'ssDss', 'sssss']), P, ''),  # 額の真ん中の溝
                             'north': (['..........', '...DD.....'], P, '')}  # 12/02 Blockbench: 額当ての前の欠け
    # 尾: 2 節の石の輪（下へ少し垂れる）
    t1 = rod_fwd('tail_a', 'tail', (0, 5.0, 4.4), (0, 4.0, 6.6), 2.2, 2.4, 'st', ext1=0.3)
    t2 = rod_fwd('tail_b', 'tail', (0, 4.2, 6.3), (0, 2.6, 8.0), 1.6, 1.8, 'st', ext1=0.3)
    t3 = rod_fwd('tail_c', 'tail', (0, 2.9, 7.8), (0, 1.4, 8.9), 1.0, 1.0, 'st')
    b.append(t3)
    for t in (t1, t2):
        # 節の輪: 長さ（Z）に沿って明るい縁と暗い継ぎ目（横の面は列、上下の面は行）
        w2, n2 = int(round(t.size()[0] * 2)), int(round(t.size()[2] * 2))
        t.tiles = [(('east', 'west'), ['SsssD'] * 6, P, '', 0)]
        t.art = {f: (['SsssD'[i % 5] * w2 for i in range(n2)], P, '') for f in ('up', 'down')}
    b += [t1, t2]
    # 脚（左前。右と後ろは写し）: 太く短い腿・足と白い爪
    legs = []
    for side, zf in (('f', -1), ('b', 1)):
        up = Box(f'thigh_{side}l', f'leg_{side}l', [1.6, 2.0, 2.8 * zf - 0.8], [3.4, 4.4, 2.8 * zf + 0.8], 'sk')
        foot = Box(f'foot_{side}l', f'leg_{side}l_lo', [1.5, 0.0, 3.0 * zf - 1.0 - 0.6], [3.5, 2.2, 3.0 * zf + 0.9], 'sk',
                   art={'north': (['TTTT', 'tttt', 'tttt', 'tttt'], P, '')})
        claw = Box(f'claw_{side}l', f'leg_{side}l_lo', [1.6, 0.0, 3.0 * zf - 2.2], [3.4, 0.8, 3.0 * zf - 1.5], 'bn',
                   art={'up': (['wwwwww', 'WWWWWW'], P, ''), 'north': (['w.ww.w', 'WWWWWW'], P, '')})
        legs += [up, foot, claw]
    b += legs
    by = {x.name: x for x in b}
    mir = {'ear_l': ('ear_r', 'head'), 'eye_l': ('eye_r', 'head'),
           'fringe_fl': ('fringe_fr', 'shell_f'), 'fringe_bl': ('fringe_br', 'shell_b')}
    for side in ('f', 'b'):
        for part, bone in (('thigh', f'leg_{side}r'), ('foot', f'leg_{side}r_lo'), ('claw', f'leg_{side}r_lo')):
            mir[f'{part}_{side}l'] = (f'{part}_{side}r', bone)
    for src, (nm, bone) in mir.items():
        b.append(mirror_lr(by[src], nm, bone))
    return b


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    r = build(roller(), MATS, BONES, out / 'moss_roller_F.geo.json', out / 'moss_roller_F.png', 2,
              'geometry.moss_roller_lowpoly', glow_png=out / 'moss_roller_glow.png')
    print(r)
