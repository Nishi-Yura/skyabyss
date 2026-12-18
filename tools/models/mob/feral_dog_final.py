# -*- coding: utf-8 -*-
"""野犬（feral_dog）の箱の模型（12/02、全自動の 1 案で清書）。
Blockbench（MCP）での手直し（12/02）: 立つ左の耳を前へ傾ける・裂けた右の耳の先を 30° 垂らす・尾の先を横へ 15° 曲げる・四つの足の前に爪を筆で 8 画素。正本は tools/sources/mob_box/feral_dog.geo.json と feral_dog_hand.bbmodel（絵は bb_texture.py で取り出す）。この設計ファイルから作り直すと手直しが消えるので、作り直すときは Blockbench で同じ直しを入れる。
  python -I tools/models/mob/feral_dog_final.py <出力フォルダ>
草原の森の群れ。痩せた野良の犬（doc 44）。前は -Z、左は +X、1 単位 = 1 画素。骨は今の geo のまま。
形: 深い胸と細くくびれた胴（あばらが浮く）・逆立った首の毛・長い鼻づら・立つ左の耳と裂けて垂れた右の耳・
長く細い脚（後ろ脚は飛節で後ろへ折れる）・低く垂れた尾。首に千切れた縄の首輪（もとは飼われていた）。
色: 埃っぽい灰茶 / 背の鞍は濃く / 腹と脚の内は薄い黄土 / 黒い鼻 / 琥珀の目 / 古い傷は桃。光る所はない。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror, build  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/feral_dog_lowpoly.geo.json'

MATS = {
    'fu': {'ramp': ['#3a332b', '#4a4137', '#5a5043', '#6a5f50', '#7a6e5d', '#8a7d6a', '#9a8c78', '#a99b86'], 'pat': 'hair'},
    'fd': {'ramp': ['#211c17', '#2b251e', '#352e26', '#40372e', '#4b4136', '#564b3f', '#625548', '#6e6052'], 'pat': 'hair'},
    'fl': {'ramp': ['#5a4a33', '#6b593e', '#7c684a', '#8d7856', '#9d8762', '#ac966f', '#baa47c', '#c8b28a'], 'pat': 'hair', 'noise': 0.8},
    'nz': {'ramp': ['#0a0909', '#121010', '#1a1716', '#221e1c', '#2b2623', '#342e2a', '#3e3732', '#48403a'], 'pat': 'plain', 'noise': 0.3},
    'ey': {'ramp': ['#0c0a08', '#3a2208', '#a8661a', '#d9a23a', '#f0c96a'] + ['#f0c96a'] * 3, 'pat': 'plain', 'noise': 0},
    'th': {'ramp': ['#8a8270', '#9c947f', '#ada58f', '#bdb59f', '#cbc4ae', '#d8d1bc', '#e3ddc9', '#ece7d5'], 'pat': 'plain', 'noise': 0.2},
    'rp': {'ramp': ['#3e3020', '#4f3e2a', '#615035', '#746241', '#86744e', '#98865c', '#a8976b', '#b8a87c'], 'pat': 'wood', 'noise': 0.6},
    'cl': {'ramp': ['#000000'] * 8, 'pat': 'clear'},
}

P = {
    'k': '#0c0a08', 'a': '#d9a23a', 'A': '#f0c96a', 'd': '#29231d', 'D': '#16130f', 'f': '#61564a', 'F': '#7d7262',
    'l': '#9d8762', 'L': '#c8b28a', 'p': '#9a5a52', 'P': '#c07c70', 'w': '#e3ddc9', 'r': '#615035', 'R': '#98865c',
    'n': '#1a1716',
}

# あばら（胴の脇。上から下へ斜めの暗い線）
RIBS = ['......', '.d..d.', '.d..d.', '..d..d']


def dog():
    b = [
        # 胴: 深い胸・くびれ・腰。背の鞍は濃い
        Box('chest', 'body', [-2.6, 8.2, -6.6], [2.6, 14.6, -1.4], 'fu',
            art={'north': (['......', '......', '.llll.', '.llll.', '..ll..', '..ll..'], P, '')}),
        Box('waist', 'body', [-1.8, 9.8, -1.6], [1.8, 12.8, 4.0], 'fu', art={'east': (RIBS[:3], P, ''), 'west': ([r[::-1] for r in RIBS[:3]], P, '')}),
        Box('hips', 'body', [-2.3, 9.4, 3.6], [2.3, 12.6, 7.8], 'fu',
            art={'south': (['.dddd.'[:5], '.....', '.....', 'l...l'], P, '')}),
        Box('saddle', 'body', [-2.0, 14.6, -5.6], [2.0, 15.2, -1.4], 'fd'),
        Box('saddle_w', 'body', [-1.6, 12.8, -1.6], [1.6, 13.4, 4.0], 'fd'),
        Box('saddle_h', 'body', [-2.0, 12.6, 3.6], [2.0, 13.2, 7.4], 'fd'),
        Box('belly', 'body', [-1.4, 9.4, -1.6], [1.4, 9.8, 3.6], 'fl'),
        # 逆立った首の毛（ぎざぎざの縁は厚さ 0 の板）
        Box('ruff', 'body', [-3.0, 10.4, -7.6], [3.0, 15.6, -4.4], 'fd'),
        Box('hackle', 'body', [0, 15.2, -7.4], [0, 17.2, -1.6], 'cl', rim=False,
            art={f: (['.d..d..d', 'dDddDdDd'], P, '') for f in ('east', 'west')}),
        # 千切れた縄の首輪（右に垂れた端）
        Box('collar', 'body', [-3.2, 10.0, -6.6], [3.2, 10.8, -4.8], 'rp'),
        Box('collar_end', 'body', [-3.6, 8.0, -6.0], [-3.0, 10.2, -5.4], 'rp', art={f: (['R', 'r', 'R'], P, '') for f in ('north', 'west', 'east')}),
        # 頭: 頭骨・眉・長い鼻づら・黒い鼻・牙
        Box('skull', 'head', [-2.2, 12.2, -10.2], [2.2, 16.2, -6.2], 'fu',
            art={'up': (['.dd.', 'dddd', '.dd.', '.dd.'], P, '')}),
        Box('brow', 'head', [-2.3, 15.0, -10.5], [2.3, 15.8, -9.6], 'fd'),
        Box('muzzle', 'head', [-1.3, 12.6, -14.0], [1.3, 14.8, -10.0], 'fu',
            art={'up': (['ddd', 'dfd', 'ddd', 'fff'], P, ''),
                 'east': (['ffff', 'llll'], P, ''), 'west': (['ffff', 'llll'], P, '')}),
        Box('nose', 'head', [-0.8, 13.8, -14.4], [0.8, 14.9, -13.9], 'nz'),
        Box('eye_l', 'head', [1.3, 14.0, -10.5], [2.3, 15.0, -10.2], 'ey', art={'north': (['ka'], P, '')}),
        Box('fang_l', 'head', [0.5, 11.5, -13.9], [1.1, 12.6, -13.2], 'th'),
        Box('scar', 'head', [-2.25, 13.2, -9.6], [-2.2, 15.2, -7.4], 'cl', rim=False, art={'west': (['..p', '.p.', 'p..'], P, ''),
                                                                                             'east': (['p..', '.p.', '..p'], P, '')}),
        # 下あご（舌と牙の列）
        Box('jaw', 'jaw', [-1.1, 11.3, -13.6], [1.1, 12.6, -10.2], 'fl',
            art={'up': (['w.', 'pP', 'pP', 'Pp'], P, ''), 'north': (['ww'], P, '')}),
        # 耳: 左は立つ。右は裂けて外へ垂れる
        Box('ear_l', 'ear_l', [0.8, 15.6, -9.4], [2.6, 18.8, -8.6], 'fu',
            art={'north': (['.f', 'fP', 'pP', 'fp'], P, '')}),
        Box('ear_r', 'ear_r', [-2.6, 15.6, -9.4], [-0.8, 17.2, -8.6], 'fu', art={'north': (['Pf', 'pf'], P, '')}),
        Box('ear_r_tip', 'ear_r', [-3.8, 15.0, -9.4], [-2.4, 16.6, -8.6], 'fd', art={'north': (['dd'], P, '')}),
        # 前脚: 細く長い
        Box('upper_fl', 'fore_l', [1.2, 5.4, -6.0], [3.0, 10.2, -3.8], 'fu'),
        Box('lower_fl', 'fore_l', [1.5, 1.0, -5.7], [2.8, 5.8, -4.3], 'fl'),
        Box('paw_fl', 'fore_l', [1.3, 0, -6.5], [3.0, 1.2, -4.1], 'fd', art={'up': (['d.', 'Dd', 'dd'], P, '')}),
        # 後ろ脚: 太腿・後ろへ折れる飛節
        Box('thigh_l', 'hind_l', [1.5, 6.4, 3.6], [3.3, 11.8, 7.2], 'fu'),
        Box('shin_l', 'hind_l', [1.7, 3.0, 6.0], [3.0, 6.8, 7.8], 'fu'),
        Box('hock_l', 'hind_l', [1.7, 0.8, 5.2], [3.0, 3.2, 6.6], 'fl'),
        Box('paw_hl', 'hind_l', [1.5, 0, 4.4], [3.2, 1.0, 6.6], 'fd'),
        # 尾: 低く垂れ、先がぼさぼさ
        Box('tail1', 'tail', [-0.8, 10.4, 7.0], [0.8, 11.8, 12.4], 'fd', rot=[-35, 0, 0], pivot=[0, 11.2, 7.4]),
        Box('tail2', 'tail', [-1.0, 7.4, 11.0], [1.0, 9.2, 14.6], 'fu', rot=[-60, 0, 0], pivot=[0, 8.6, 11.4],
            art={'south': (['ll', 'Ll'], P, '')}),
    ]
    by = {x.name: x for x in b}
    for n in ('chest', 'hips'):
        by[n].tiles = [(('east', 'west'), ['.d..d.', 'd..d..'], P, '', 0), (('east', 'west'), ['l.l'], P, '', -1)]
    by['ruff'].tiles = [(('north', 'east', 'west', 'south'), ['d.D'], P, '', -1)]
    by['collar'].tiles = [(('north', 'east', 'west', 'south', 'up'), ['rR'], P, '', 0)]
    pairs = {'eye_l': ('eye_r', 'head'), 'fang_l': ('fang_r', 'head'), 'upper_fl': ('upper_fr', 'fore_r'), 'lower_fl': ('lower_fr', 'fore_r'),
             'paw_fl': ('paw_fr', 'fore_r'), 'thigh_l': ('thigh_r', 'hind_r'), 'shin_l': ('shin_r', 'hind_r'), 'hock_l': ('hock_r', 'hind_r'),
             'paw_hl': ('paw_hr', 'hind_r')}
    for src, (nm, bone) in pairs.items():
        b.append(mirror(by[src], nm, bone))
    return b


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    r = build(dog(), MATS, BONES, out / 'feral_dog_F.geo.json', out / 'feral_dog_F.png', 1, 'geometry.feral_dog_lowpoly')
    print(r)
