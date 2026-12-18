# -*- coding: utf-8 -*-
"""岩鯨の仔（young_stone_whale）の箱の模型のラフ（12/02、手順 1）。
  python -I tools/models/mob/young_stone_whale_final.py <出力フォルダ>
岩鯨の子。呼び笛で現れ、パーティ 6 人を背の鞍に乗せて空を泳ぐ乗り物（doc 28・38）。背の石から落ちた骨と殻が動き出した姿。
座標は geo のまま（骨 root が Y に 180° 回るので、ここでは頭が +Z、尾が -Z）。1 単位 = 2 画素。鞍の上面は y 58（x ±26・z ±52 に 6 席）。
形: 体の半分近い大きな丸い頭（子どもの比率）・下に生成りの喉の畝・口の線と小さな目・長いこぶのある胸びれ・細る尾と横に広い尾びれ・
頭と脇腹に親ゆずりのフジツボの殻・背には親の背の島を写した板の鞍（骨の肋の手すりと綱、前に骨の角の握り）・体の下に乗る雲。
色: 青灰の石の背 / 生成りの腹 / 黄土の殻（差し色）/ 骨の白 / 鞍の焦げ茶の板。光る所は頭の上の「歌のかけら」の水色の結晶（骨 mote）だけ。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror, build, seg  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/young_stone_whale_lowpoly.geo.json'

MATS = {
    'st': {'ramp': ['#2c3039', '#363b46', '#414754', '#4a505e', '#555c6a', '#626a77', '#6e7782', '#7b858e'], 'pat': 'plain', 'noise': 0.5},
    'sd': {'ramp': ['#1f222a', '#262a33', '#2d323d', '#343844', '#3c414e', '#454a58', '#4e5463', '#585e6d'], 'pat': 'plain', 'noise': 0.5},
    'bl': {'ramp': ['#9a988f', '#aeaca3', '#bfbdb4', '#cecdc5', '#dbdad3', '#e4e3dd', '#ebebe6', '#f3f3ef'], 'pat': 'plain', 'noise': 0.3},
    'sh': {'ramp': ['#4a4235', '#5c5242', '#6e6350', '#7f735e', '#8a7c66', '#998c76', '#a59c8d', '#b8b0a2'], 'pat': 'stone', 'noise': 0.4},
    'bn': {'ramp': ['#7a7462', '#8f8875', '#a39c88', '#b6b09b', '#c7c1ad', '#d6d1be', '#e3dfcf', '#efecdf'], 'pat': 'plain', 'noise': 0.3},
    'wd': {'ramp': ['#22180f', '#2c2015', '#37291b', '#433222', '#4f3c29', '#5b4630', '#685138', '#755c40'], 'pat': 'wood', 'noise': 0.3},
    'rp': {'ramp': ['#4a3d2a', '#594a33', '#68573d', '#776447', '#867152', '#957e5d', '#a38b68', '#b19874'], 'pat': 'plain', 'noise': 0.2},
    'dk': {'ramp': ['#08090c', '#0d0f13', '#121419', '#171a20', '#1c2027', '#21252d', '#262b34', '#2b313b'], 'pat': 'plain', 'noise': 0.2},
    'cw': {'ramp': ['#9fa8b4', '#b0b8c3', '#c1c8d1', '#d0d6dd', '#dde2e7', '#e8ebef', '#f1f3f5', '#f9fafb'], 'pat': 'plain', 'noise': 0.15},
    'gl': {'ramp': ['#1f8a90', '#2ea4aa', '#46c8ce', '#5ad8dc', '#86e8ea', '#aef3f3', '#d2fffc', '#ecfffe'], 'pat': 'crystal', 'noise': 0.2, 'glow': True},
}

P = {'k': '#121419', 'K': '#08090c', 'n': '#8f8875', 'b': '#c7c1ad', 'B': '#efecdf', 'w': '#f3f3ef', 'W': '#aeaca3',
     's': '#343844', 'S': '#7b858e', 'r': '#594a33', 'R': '#a38b68', 'd': '#2c2015'}

SIDES = ('north', 'south', 'east', 'west')


def tl(b, *tiles):
    b.tiles = list(tiles)
    return b


def both(b):
    return [b, mirror(b, b.name + '_m')]


def body():
    pleat = ['wW'] * 200
    b = [
        # 頭: 大きく丸い（前と上を段で落とす）
        Box('head', 'body', [-28, 12, 40], [28, 50, 79], 'st'),
        Box('head_top', 'body', [-24, 49.5, 44], [24, 54, 75], 'sd'),
        Box('nape', 'body', [-26, 49.5, 40], [26, 56, 52], 'sd'),
        Box('head_front', 'body', [-24, 16, 78], [24, 46, 85], 'st'),
        Box('snout', 'body', [-19, 20, 84], [19, 40, 89], 'st'),
        # 下あごと喉の畝（生成り）。上の縁が口の線
        tl(Box('jaw', 'body', [-27, 6, 38], [27, 17, 87], 'bl'),
           (('east', 'west', 'north'), ['k', 'K'], P, '', 0), (('down',), pleat, P, '', 0)),
        # 胴（いちばん太い）: 箱と脇の膨らみで断面の角を落とす
        Box('trunk', 'body', [-34, 8, -28], [34, 56, 46], 'st'),
        Box('bulge', 'body', [-38, 14, -20], [38, 48, 38], 'st'),
        tl(Box('belly', 'body', [-33, 6.5, -24], [33, 13, 42], 'bl'), (('down',), pleat, P, '', 0)),
        tl(Box('belly_lo', 'body', [-25, 5, -12], [25, 8, 30], 'bl'), (('down',), pleat, P, '', 0)),
        Box('rump', 'body', [-29, 14, -54], [29, 53, -26], 'st'),
        tl(Box('rump_belly', 'body', [-24, 10, -52], [24, 15, -24], 'bl'), (('down',), pleat, P, '', 0)),
        Box('rump2', 'body', [-23, 19, -63], [23, 50, -52], 'st'),
        # 鞍の帯（綱）: 胴を一周する。首にも一本
        tl(Box('band_f', 'body', [-38.6, 4.5, 22], [38.6, 56.5, 25.5], 'rp'), (SIDES, ['r', '.', 'R', '.'], P, '', 0)),
        tl(Box('band_b', 'body', [-38.6, 4.5, -18], [38.6, 56.5, -14.5], 'rp'), (SIDES, ['r', '.', 'R', '.'], P, '', 0)),
        tl(Box('neck_rope', 'body', [-28.6, 11.4, 47], [28.6, 50.6, 50], 'rp'), (SIDES, ['r', '.', 'R', '.'], P, '', 0)),
        # 歌のかけらの台
        Box('mote_cup', 'body', [-6, 53.5, 62], [6, 56.5, 74], 'bn'),
    ]
    # 目（口の端の上。小さく黒く、白い光の点）
    eye = (['Kkk', 'KBk', 'Kkk', 'kkk'], P, '')
    b += both(Box('eye', 'body', [27.6, 19, 54], [28.8, 23.5, 57.5], 'dk', art={'east': eye}))
    b += both(Box('eye_lid', 'body', [27.4, 23.5, 53], [29.4, 25.2, 58.5], 'bn'))
    # フジツボの殻（左右に同じ数）
    for i, (x0, y0, z0, s) in enumerate(((27.5, 40, 66, 5), (27.5, 30, 60, 4), (20, 54.5, 64, 4), (37.5, 40, 20, 6),
                                         (37.5, 30, 6, 4.5), (37.5, 42, -8, 5), (28.5, 44, -38, 4.5), (28.5, 34, -46, 3.5))):
        b += both(Box(f'shell{i}', 'body', [x0 - s / 2, y0 - s / 2, z0 - s / 2], [x0 + s / 2 + 1.5, y0 + s / 2, z0 + s / 2], 'sh'))
    # 骨の板（背の石から落ちた骨）: 脇腹の上に 2 枚ずつ
    for i, (z0, z1) in enumerate(((-4, 14), (-48, -34))):
        b += both(Box(f'boneplate{i}', 'body', [32.5, 47, z0], [36.5, 55, z1], 'bn', rot=[0, 0, -12], pivot=[34.5, 51, (z0 + z1) / 2]))
    return b


def mote():
    return [
        Box('crystal', 'mote', [-3.5, 52, 64.5], [3.5, 62, 71.5], 'gl', rot=[0, 45, 0], pivot=[0, 56, 68]),
        Box('crystal_s', 'mote', [-1.6, 56, 60], [1.6, 61, 63.2], 'gl', rot=[-20, 45, 0], pivot=[0, 56, 61.6]),
    ]


def saddle():
    plank = (('up',), ['dr'] + ['r'] * 7, P, '', 0)
    b = [
        tl(Box('deck', 'saddle', [-26, 55, -50], [26, 58, 50], 'wd'), (SIDES, ['R'], P, '', 0)),
        Box('deck_rim_f', 'saddle', [-24, 54.5, 49], [24, 59.2, 52], 'bn'),
        Box('deck_rim_b', 'saddle', [-24, 54.5, -52], [24, 59.2, -49], 'bn'),
        # 前の握り: 骨の角
        Box('horn', 'saddle', [-2.5, 58, 46], [2.5, 68, 51], 'bn', rot=[-14, 0, 0], pivot=[0, 58, 48.5]),
        Box('horn_tip', 'saddle', [-1.5, 67, 48], [1.5, 73, 51], 'bn', rot=[-30, 0, 0], pivot=[0, 67, 49.5]),
        Box('horn_bar', 'saddle', [-7, 63, 47], [7, 65, 49.5], 'rp'),
    ]
    b[0].tiles.append(plank)
    # 骨の肋の手すりと綱（左右）
    for i, z in enumerate((-42, -14, 14, 42)):
        b += both(seg(f'rib{i}', 'saddle', (24.5, 57, z), (27.5, 65, z), 2.4, 2.4, 'bn'))
    b += both(Box('rail', 'saddle', [25.6, 63.4, -44], [28.0, 65.2, 44], 'rp'))
    return b


def fins():
    b = [
        seg('fin_a', 'fin_r', (-30, 22, 30), (-46, 14, 23), 4.6, 20, 'st'),
        seg('fin_b', 'fin_r', (-45, 14.6, 23.6), (-63, 6, 13), 3.8, 14, 'st'),
        seg('fin_tip', 'fin_r', (-62, 6.6, 13.6), (-68, 3.5, 9.5), 3.0, 8, 'bl'),
    ]
    for i, (x, y, z) in enumerate(((-36, 19.4, 37.5), (-43, 16, 35), (-50, 12.4, 29.6), (-57, 9.2, 25.2), (-63, 6.4, 20.4))):
        b.append(Box(f'knob{i}', 'fin_r', [x - 2.2, y - 2.0, z - 2.0], [x + 2.2, y + 2.0, z + 2.0], 'bn'))
    return b + [mirror(x, x.name + '_l', 'fin_l') for x in b]


def tail():
    b = [
        Box('stock', 'tail', [-17, 24, -80], [17, 47, -60], 'st'),
        tl(Box('stock_belly', 'tail', [-13, 21, -78], [13, 25, -60], 'bl')),
        Box('stock2', 'tail', [-10, 27, -99], [10, 44, -78], 'st'),
        Box('keel', 'tail', [-2, 44, -96], [2, 49, -60], 'sd'),
        Box('fluke_hub', 'fluke', [-9, 34.5, -104], [9, 41.5, -93], 'st'),
    ]
    b.append(seg('lobe_r', 'fluke', (-6, 38, -97), (-34, 38, -106), 4.6, 13, 'st'))
    b.append(seg('lobe_r_tip', 'fluke', (-32, 38, -105.5), (-38, 38, -110), 3.6, 7, 'bl'))
    b.append(mirror(b[-2], 'lobe_l'))
    b.append(mirror(b[-2], 'lobe_l_tip'))
    return b


def cloud():
    return [
        Box('puff0', 'cloud', [-18, -2, -32], [18, 4.5, 12], 'cw', rim=False),
        Box('puff1', 'cloud', [-12, -1, -40], [13, 4, -20], 'cw', rim=False),
        Box('puff2', 'cloud', [-22, -1.5, 2], [-5, 4, 19], 'cw', rim=False),
        Box('puff3', 'cloud', [6, -1, -16], [22, 4, 9], 'cw', rim=False),
    ]


def model():
    return body() + mote() + saddle() + fins() + tail() + cloud()


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    r = build(model(), MATS, BONES, out / 'young_stone_whale_F.geo.json', out / 'young_stone_whale_F.png', 2,
              'geometry.young_stone_whale_lowpoly', glow_png=out / 'young_stone_whale_glow.png')
    print(r)
