# -*- coding: utf-8 -*-
"""小舟（skiff）の箱の模型（12/02、手順 1）。
  python -I tools/models/mob/skiff_final.py <出力フォルダ>
潮の土地の渡し舟（乗り物。敵ではない）。前は -Z、1 単位 = 1 画素。骨は今の geo（root/body）のまま。
描き手は GeckoLib ではない（item/outfit/client/SkiffClient が lowpoly/skiff.json を BoatRenderer の中で描く）ので、取り込みには描き手の直しが要る。
形: 平底の渡し舟。厚みのある舷（上に明るい舷縁）・内の肋 3 本ずつ・座り板 2 枚・艫の板・
細くすぼまる舳先と、その先に高く立つ舳の柱（上に潮の渦の彫り、両面）・艫の左右の櫂受け。
色: 板は潮で灰がかった茶（継ぎ目の暗い線）/ 舷縁と座り板は明るい茶 / 縄は生成り / 舳の柱の渦は潮の青緑。光る所はない。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror, build  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/skiff_lowpoly.geo.json'

MATS = {
    'wd': {'ramp': ['#2e2218', '#3b2c1f', '#4a3826', '#59442e', '#685136', '#775e3f', '#866b49', '#957854'], 'pat': 'plain', 'noise': 0.3},
    'wl': {'ramp': ['#4a3824', '#5c472e', '#6e5638', '#806642', '#92764d', '#a38659', '#b39666', '#c2a674'], 'pat': 'plain', 'noise': 0.3},
    'rp': {'ramp': ['#5e5440', '#71664f', '#84795f', '#978c70', '#a99f82', '#bab194', '#cac2a7', '#d9d2b9'], 'pat': 'plain', 'noise': 0.3},
    'ir': {'ramp': ['#1c1f22', '#25292d', '#2f3439', '#3a4046', '#464d54', '#535a62', '#606870', '#6e767e'], 'pat': 'plain', 'noise': 0.3},
}

P = {'Q': '#71664f', 'k': '#24190f', 'd': '#3b2c1f', 'l': '#957854', 't': '#1f5a55', 'T': '#2e7c72', 'u': '#49a394', 'U': '#7fd0bd',
     'r': '#a99f82', 'R': '#d9d2b9'}

# 舷の外: 板の継ぎ目（2 画素ごとの暗い線と、ずらした縦の継ぎ目）
PLANK = ['ll', '..', 'kk']
# 舳の柱の渦（3 x 7、東西の面）
SWIRL = [
    '.u.',
    'uTu',
    'T.T',
    'tTu',
    '..T',
    '.tT',
    '...',
]


def skiff():
    b = [
        # 底: 平らな底板（下に竜骨の帯）
        Box('floor', 'body', [-8.6, 1.0, -12.0], [8.6, 2.6, 12.0], 'wd'),
        Box('keel', 'body', [-1.0, 0.8, -14.0], [1.0, 1.2, 12.6], 'wd', rim=False),
        # 舷（左。右は鏡）: 厚さ 1.4
        Box('side_l', 'body', [-10.0, 1.4, -12.0], [-8.6, 7.4, 12.0], 'wd'),
        Box('rail_l', 'body', [-10.4, 7.4, -12.4], [-8.2, 8.6, 12.6], 'wl'),
        # 内の肋（3 本）
        Box('rib_l1', 'body', [-8.8, 2.6, -7.0], [-8.0, 7.4, -6.0], 'wl'),
        Box('rib_l2', 'body', [-8.8, 2.6, 0.0], [-8.0, 7.4, 1.0], 'wl'),
        Box('rib_l3', 'body', [-8.8, 2.6, 7.0], [-8.0, 7.4, 8.0], 'wl'),
        # 舳先へすぼまる舷（斜めの板）
        Box('bow_l', 'body', [-9.6, 1.4, -21.6], [-8.2, 8.0, -11.6], 'wd', rot=[-9, -40, 0], pivot=[-9.0, 4.0, -12.0]),
        Box('bowrail_l', 'body', [-10.0, 8.0, -21.6], [-7.8, 9.0, -11.6], 'wl', rot=[-9, -40, 0], pivot=[-9.0, 4.0, -12.0]),
        # 艫の櫂受け
        Box('oarlock_l', 'body', [-10.6, 8.6, 3.0], [-9.4, 10.0, 4.2], 'ir'),
    ]
    b[0].tiles = [(('up',), ['...k'] * 24, P, '', 0)]
    b[2].tiles = [(('east', 'west'), PLANK, P, '', 1)]
    b[7].tiles = [(('east', 'west'), PLANK, P, '', 1)]
    b += [
        # 舳先の底（すぼまりの下を埋める）
        Box('bow_floor', 'body', [-5.6, 1.0, -15.4], [5.6, 2.8, -11.8], 'wd'),
        Box('bow_floor2', 'body', [-2.6, 1.2, -19.6], [2.6, 3.0, -15.0], 'wd'),
        # 舳の柱: 高く立つ（上の端に渦の彫り）
        Box('stem', 'body', [-1.4, 1.2, -20.4], [1.4, 12.6, -17.6], 'wl',
            art={'east': (['lll', 'TuT', 'tTt', 'kkk'] + ['...'] * 6 + ['kkk'], P, ''),
                 'west': (['lll', 'TuT', 'tTt', 'kkk'] + ['...'] * 6 + ['kkk'], P, ''),
                 'north': (['ll', 'uu', 'TT', 'kk'] + ['..'] * 6 + ['kk'], P, '')}),
        Box('stem_curl', 'body', [-0.9, 11.4, -22.0], [0.9, 13.0, -19.4], 'wl', rot=[-20, 0, 0], pivot=[0, 12.0, -20.0]),
        # 艫の板
        Box('transom', 'body', [-10.0, 1.4, 11.6], [10.0, 7.6, 13.0], 'wd'),
        Box('transom_rail', 'body', [-10.4, 7.4, 11.4], [10.4, 8.6, 13.4], 'wl'),
        # 座り板 2 枚（舷の内側に掛ける）
        Box('thwart_f', 'body', [-8.6, 5.2, -6.4], [8.6, 6.2, -3.6], 'wl',
            art={'up': (['kllllllllllllllllk', 'llllllllllllllllll', 'kllllllllllllllllk'], P, '')}),
        Box('thwart_b', 'body', [-8.6, 5.2, 4.6], [8.6, 6.2, 7.4], 'wl'),
        # 舳の柱に巻いた縄と、底に置いた縄の輪
        Box('stem_rope', 'body', [-1.7, 6.0, -20.7], [1.7, 7.4, -17.3], 'rp',
            art={'east': (['rRr'], P, ''), 'west': (['rRr'], P, ''), 'north': (['rQr'], P, '')}),  # 12/02 Blockbench: 前の結び目を暗く
        Box('coil', 'body', [-4.0, 2.6, 8.4], [-0.6, 3.6, 11.2], 'rp'),
        Box('coil_in', 'body', [-3.0, 2.8, 9.2], [-1.6, 3.8, 10.4], 'wd', rim=False),
    ]
    by = {x.name: x for x in b}
    for src in ('side_l', 'rail_l', 'rib_l1', 'rib_l2', 'rib_l3', 'bow_l', 'bowrail_l', 'oarlock_l'):
        b.append(mirror(by[src], src[:-1] + 'r' if src.endswith('_l') else src.replace('_l', '_r'), 'body'))
    return b


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    r = build(skiff(), MATS, BONES, out / 'skiff_F.geo.json', out / 'skiff_F.png', 1,
              'geometry.skiff_lowpoly', glow_png=out / 'skiff_glow.png')
    print(r)
