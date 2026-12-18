# -*- coding: utf-8 -*-
"""穂かじり鼠（grain_rat）の箱の模型（12/02、全自動の 1 案で清書）。
Blockbench（MCP）での手直し（12/02）: 耳を外へ 10° 開く・尾の先を 25° 上へ巻く・麦の穂を口から 15° 垂らす・頬と鼻先にひげを筆で 8 画素。正本は tools/sources/mob_box/grain_rat.geo.json と grain_rat_hand.bbmodel（絵は bb_texture.py で取り出す）。この設計ファイルから作り直すと手直しが消えるので、作り直すときは Blockbench で同じ直しを入れる。
  python -I tools/models/mob/grain_rat_final.py <出力フォルダ>
草原の群れの小物。麦の穂をかじる大きな野鼠（doc 44）。前は -Z、左は +X、1 単位 = 1 画素。骨は今の geo のまま。
形: 丸い大きな尻・低い前・ふくらんだ頬・尖った鼻先・丸い大きな耳・段で垂れる長い尾。口に麦の穂をくわえる（この敵の印）。
色: 黄土がかった茶の毛 / 腹と頬はクリーム / 耳の内・鼻・足・尾は桃 / 黒い目に白い点 / 穂は麦わらと金。光る所はない。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror, build  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/grain_rat_lowpoly.geo.json'

MATS = {
    'fu': {'ramp': ['#2e2014', '#3d2a1a', '#4e3622', '#60442b', '#725235', '#846140', '#95714c', '#a5815a'], 'pat': 'hair'},
    'fd': {'ramp': ['#1f150d', '#2a1c11', '#352416', '#412c1b', '#4d3521', '#5a3e27', '#67472e', '#745135'], 'pat': 'hair'},
    'fl': {'ramp': ['#6e5d48', '#806d55', '#927e63', '#a38f72', '#b3a082', '#c2b092', '#d0bfa2', '#dccdb2'], 'pat': 'hair', 'noise': 0.8},
    'pk': {'ramp': ['#5e3434', '#74403f', '#8a4e4b', '#9d5c57', '#ae6b64', '#bd7a72', '#ca8a81', '#d69b91'], 'pat': 'plain', 'noise': 0.4},
    'ey': {'ramp': ['#0b0908', '#141110', '#e8e2d0', '#ffffff'] + ['#ffffff'] * 4, 'pat': 'plain', 'noise': 0},
    'th': {'ramp': ['#6a5326', '#80672f', '#957a3a', '#a88d46', '#b99e54', '#c8ae63', '#d5bd74', '#e0cb86'], 'pat': 'plain', 'noise': 0.2},
    'sw': {'ramp': ['#5a4a22', '#6d5a2a', '#806b33', '#937c3d', '#a58e48', '#b69f55', '#c5af63', '#d3be72'], 'pat': 'wood', 'noise': 0.4},
    'gr': {'ramp': ['#6e5414', '#86661a', '#9d7a21', '#b28d2a', '#c4a036', '#d3b245', '#dfc257', '#e9d16b'], 'pat': 'plain', 'noise': 0.5},
    'cl': {'ramp': ['#000000'] * 8, 'pat': 'clear'},
}

P = {
    'k': '#0b0908', 'w': '#f4efe0', 'd': '#3d2a1a', 'D': '#2a1c11', 'c': '#c2b092', 'C': '#dccdb2',
    'p': '#ae6b64', 'P': '#d69b91', 'q': '#74403f', 'g': '#c4a036', 'G': '#e9d16b', 'h': '#86661a',
    's': '#a58e48', 'S': '#6d5a2a', 'x': '#1b1410', 'f': '#725235', 'F': '#95714c',
}


def rat():
    b = [
        # 胴: 丸い大きな尻と低い前。背に暗い筋、腹はクリーム
        Box('rump', 'body', [-3, 2.2, 0], [3, 7.6, 5.4], 'fu',
            art={'south': (['..dddd..'[:6], '.d..d.', '......', '......', '......', 'CC..CC'], P, '')}),
        Box('rump_back', 'body', [-2.4, 3.0, 5.4], [2.4, 7.0, 6.2], 'fu'),
        Box('rump_top', 'body', [-2.4, 7.6, 0.4], [2.4, 8.4, 4.6], 'fd'),
        Box('chest', 'body', [-2.4, 2.6, -4.2], [2.4, 6.8, 0.2], 'fu'),
        Box('back_ridge', 'body', [-1.6, 6.8, -3.6], [1.6, 7.6, 0.6], 'fd'),
        Box('belly', 'body', [-2.2, 1.8, -3.8], [2.2, 2.6, 4.6], 'fl'),
        Box('ruff', 'body', [-2.7, 2.6, -4.9], [2.7, 5.4, -4.0], 'fl'),
        # 頭: 頭骨・ふくらんだ頬・尖った鼻先・桃の鼻・黄ばんだ前歯
        Box('skull', 'head', [-2.2, 4.0, -8.2], [2.2, 7.6, -4.4], 'fu',
            art={'up': (['.dd.', '.dD.', '.dd.', '.d..'], P, '')}),
        Box('cheek', 'head', [-2.9, 3.6, -7.8], [2.9, 5.6, -5.0], 'fu',
            art={'north': (['FffffF', 'cCCCCc'], P, ''), 'east': (['FFf', 'ccc'], P, ''), 'west': (['fFF', 'ccc'], P, '')}),
        Box('snout', 'head', [-1.3, 4.0, -10.4], [1.3, 6.2, -8.2], 'fu',
            art={'north': (['.FF', 'FCC', 'cc.'], P, ''), 'up': (['FFF', 'FF.'], P, '')}),
        Box('nose', 'head', [-0.7, 5.4, -10.9], [0.7, 6.2, -10.4], 'pk', art={'north': (['qq'], P, '')}),
        Box('teeth', 'head', [-0.6, 3.1, -10.3], [0.6, 4.0, -9.8], 'th', art={'north': (['GG'], P, '')}),
        Box('eye_l', 'head', [2.2, 5.0, -8.4], [2.6, 7.0, -6.4], 'ey', art={'east': (['kw', 'kk'], P, ''), 'west': (['wk', 'kk'], P, ''),
                                                                              'north': (['k', 'k'], P, ''), 'up': (['k', 'k'], P, '')}),
        # 麦の穂: 口に横向きにくわえる（右へ茎、左へ穂）
        Box('straw', 'head', [-4.6, 3.4, -9.7], [2.2, 3.9, -9.2], 'sw', art={'north': (['sSsSsSs'], P, '')}),
        Box('ear_grain', 'head', [2.2, 3.0, -9.9], [7.2, 4.6, -9.0], 'gr',
            art={f: (['GhGhG', 'hGhGh'], P, '') for f in ('north', 'south', 'up')}),
        Box('awns', 'head', [6.2, 4.4, -9.45], [9.0, 6.6, -9.45], 'cl', rim=False,
            art={f: (['...g', '..g.', '.g..', 'g...'] if f == 'north' else ['g...', '.g..', '..g.', '...g'], P, '') for f in ('north', 'south')}),
        # 耳: 丸い大きな耳（厚さ 0 の板、内は桃、縁は毛。右の耳は欠け）
        Box('ear_l', 'ear_l', [0.9, 6.8, -5.8], [3.9, 10.0, -5.8], 'cl', rim=False,
            art={'north': (['.ff.', 'fPPf', 'fPpf', '.fp.'], P, ''), 'south': (['.ff.', 'fFFf', 'fFFf', '.ff.'], P, '')}),
        # 前脚・後ろ脚（太い腿と長い桃の足）
        Box('arm_l', 'fore_l', [1.1, 1.0, -4.3], [2.7, 4.2, -2.7], 'fu'),
        Box('hand_l', 'fore_l', [0.9, 0, -5.0], [2.9, 1.0, -2.8], 'pk', art={'up': (['pqpq'[:2], 'pp', 'pp'], P, '')}),
        Box('thigh_l', 'hind_l', [2.2, 1.8, 1.0], [3.8, 6.4, 4.8], 'fu', art={'east': (['....', '.FF.', 'F..F'], P, ''), 'west': (['....', '.FF.', 'F..F'], P, '')}),
        Box('shin_l', 'hind_l', [2.3, 0.8, 2.6], [3.5, 2.2, 4.4], 'fd'),
        Box('foot_l', 'hind_l', [2.0, 0, -0.2], [3.7, 1.0, 4.2], 'pk', art={'up': (['qpq'[:2], 'pp', 'pp', 'pp'], P, '')}),
        # 尾: 段で垂れる長い尾。桃灰の節の輪
        Box('tail0', 'tail', [-0.7, 3.8, 5.0], [0.7, 5.0, 8.8], 'pk'),
        Box('tail1', 'tail', [-0.5, 3.0, 8.6], [0.5, 4.0, 12.2], 'pk'),
        Box('tail2', 'tail', [-0.4, 2.4, 12.0], [0.4, 3.2, 15.4], 'pk'),
        Box('tail3', 'tail', [-0.3, 2.4, 15.2], [0.3, 2.9, 17.0], 'pk'),
    ]
    by = {x.name: x for x in b}
    for n in ('tail0', 'tail1', 'tail2', 'tail3'):
        by[n].tiles = [(('east', 'west', 'up', 'down'), ['pq'], P, '', 0)]
    # 胴と頭の脇の毛並み（暗い筋を斜めに）
    for n in ('rump', 'chest'):
        by[n].tiles = [(('east', 'west'), ['..d...', '.d....'], P, '', 1), (('east', 'west'), ['c'], P, '', -1)]
    by['skull'].tiles = [(('east', 'west'), ['d..'], P, '', 0)]
    pairs = {'ear_l': ('ear_r', 'ear_r'), 'eye_l': ('eye_r', 'head'), 'arm_l': ('arm_r', 'fore_r'), 'hand_l': ('hand_r', 'fore_r'),
             'thigh_l': ('thigh_r', 'hind_r'), 'shin_l': ('shin_r', 'hind_r'), 'foot_l': ('foot_r', 'hind_r')}
    for src, (nm, bone) in pairs.items():
        m = mirror(by[src], nm, bone)
        if src == 'ear_l':  # 右の耳は噛まれて欠けている
            m.art = {'north': (['.f..', 'fP. ', 'fPpf', '.fp.'], P, ''), 'south': (['.f..', 'fF. ', 'fFFf', '.ff.'], P, '')}
            m.art = {k: ([ln.replace(' ', ' ') for ln in v[0]], v[1], v[2]) for k, v in m.art.items()}
        b.append(m)
    return b


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    r = build(rat(), MATS, BONES, out / 'grain_rat_F.geo.json', out / 'grain_rat_F.png', 1, 'geometry.grain_rat_lowpoly')
    print(r)
