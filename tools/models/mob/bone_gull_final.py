# -*- coding: utf-8 -*-
"""骨鳥（bone_gull）の箱の模型（12/02、全自動の 1 案で清書）。
  python -I tools/models/mob/bone_gull_final.py <出力フォルダ>
岩鯨の弱い飛ぶ敵（案 A「骨の翼」）。鳴いて急降下する（doc 44）。描画は 1.6 倍。前は -Z、左は -X、1 単位 = 1 画素（描くと 1.6 画素）。骨は今の geo のまま。
形: 鴎の骨。あばらの籠の胴と背骨の稜・頭骨と長い嘴（先が鉤、下の嘴は顎の骨）・翼は骨の腕に、ぼろぼろに残った白い羽（厚さ 0 の板）。
鴎らしさは翼の先の黒い羽と、嘴の赤い点で出す。尾は短い扇の羽。
色: 骨の象牙 / 羽は白と薄い灰、先は黒 / 嘴は黄ばんだ骨に赤い点 / 眼窩は黒。光るのは眼窩の奥の小さな青白い点だけ。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror, build  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/bone_gull_lowpoly.geo.json'

MATS = {
    'bn': {'ramp': ['#6e6450', '#837861', '#988d74', '#aca288', '#bfb69c', '#d0c8b0', '#dfd8c3', '#ece7d5'], 'pat': 'plain', 'noise': 0.35},
    'bd': {'ramp': ['#3e372b', '#4c4435', '#5a5140', '#69604c', '#786e58', '#877d65', '#968b72', '#a59a80'], 'pat': 'plain', 'noise': 0.35},
    'bk': {'ramp': ['#6a5a2e', '#7d6b38', '#907d44', '#a28f52', '#b3a061', '#c2b072', '#d0bf84', '#ddcd97'], 'pat': 'plain', 'noise': 0.3},
    'sk': {'ramp': ['#070606', '#0d0b0a', '#13100e', '#191512', '#1f1a16', '#251f1a', '#2b241e', '#312922'], 'pat': 'plain', 'noise': 0},
    'cl': {'ramp': ['#000000'] * 8, 'pat': 'clear'},
}

P = {
    'k': '#0d0b0a', 'K': '#1a1a1c', 'c': '#bfe8f2', 'w': '#ecebe6', 'W': '#c9cbcc', 'g': '#9a9ea2', 'b': '#ece7d5', 'B': '#bfb69c',
    's': '#988d74', 'd': '#4c4435', 'r': '#b0402e',
}

# 翼の羽（左。10 x 5。左が翼の先、行 0 = 前の縁 -Z。面の絵は左右が逆なので反転して貼る）: 先は黒、後ろの縁はぼろぼろ
WING = [
    'KKKWwwwwww',
    'KKkWwWwwWw',
    'KK.gWwW.Ww',
    'K..g.W..w.',
    '...K..g...',
]
TAIL = ['wWw', 'WwW', 'w.w']


def gull():
    b = [
        # 胴: あばらの籠・背骨の稜・腰の骨・畳んだ脚
        Box('ribcage', 'body', [-1.4, 1.0, -2.4], [1.4, 3.6, 1.6], 'bn',
            art={'north': (['bbb', 'kdk', 'kkk'], P, ''), 'down': (['.k.', 'kkk', 'k.k', '.k.'], P, '')}),
        Box('spine_ridge', 'body', [-0.4, 3.6, -2.6], [0.4, 4.2, 2.8], 'bn', art={'up': (['B', 'b', 'B', 'b', 'B', 'b'], P, '')}),
        Box('pelvis', 'body', [-1.0, 1.4, 1.4], [1.0, 2.8, 3.2], 'bd'),
        Box('foot_l', 'body', [-0.9, 0.4, 0.4], [-0.3, 1.0, 1.8], 'bk'),
        # 頭: 頭骨・眼窩・長い嘴（先が鉤）・赤い点
        Box('skull', 'head', [-1.2, 2.6, -4.6], [1.2, 4.8, -2.2], 'bn', art={'up': (['.bb.', 'bBBb'], P, '')}),
        Box('socket_l', 'head', [-1.3, 3.4, -4.4], [-1.2, 4.4, -2.6], 'sk', art={'west': (['ck'], P, 'c')}),
        Box('beak', 'head', [-0.55, 3.2, -6.9], [0.55, 4.0, -4.6], 'bk', art={'east': (['..r'], P, ''), 'west': (['r..'], P, '')}),
        Box('beak_hook', 'head', [-0.45, 2.7, -7.4], [0.45, 3.8, -6.8], 'bk'),
        Box('jaw_bone', 'jaw', [-0.5, 2.4, -6.7], [0.5, 3.0, -4.6], 'bk', art={'east': (['r.'], P, ''), 'west': (['.r'], P, '')}),
        # 翼: 骨の腕と手、残った羽
        Box('humerus_l', 'wing_l', [-6.4, 2.7, -1.0], [-1.2, 3.4, -0.3], 'bn'),
        Box('hand_l', 'wing_l', [-11.4, 2.8, -0.9], [-6.2, 3.3, -0.3], 'bn', rot=[0, -8, 0], pivot=[-6.3, 3.0, -0.6]),
        Box('elbow_l', 'wing_l', [-6.9, 2.6, -1.1], [-5.9, 3.5, -0.2], 'bd'),
        Box('feathers_l', 'wing_l', [-11.4, 3.0, -0.4], [-1.4, 3.0, 4.6], 'cl', rim=False,
            art={f: ([r[::-1] for r in WING], P, '') for f in ('up', 'down')}),
        # 尾: 骨と短い扇の羽
        Box('tail_bone', 'tail', [-0.3, 2.0, 2.8], [0.3, 2.6, 4.6], 'bn'),
        Box('tail_fan', 'tail', [-1.5, 2.4, 3.4], [1.5, 2.4, 6.4], 'cl', rim=False, art={f: (TAIL, P, '') for f in ('up', 'down')}),
    ]
    by = {x.name: x for x in b}
    by['ribcage'].tiles = [(('east', 'west'), ['bk', 'bk'], P, '', 0)]
    pairs = {'foot_l': ('foot_r', 'body'), 'socket_l': ('socket_r', 'head'), 'humerus_l': ('humerus_r', 'wing_r'),
             'hand_l': ('hand_r', 'wing_r'), 'elbow_l': ('elbow_r', 'wing_r'), 'feathers_l': ('feathers_r', 'wing_r')}
    for src, (nm, bone) in pairs.items():
        b.append(mirror(by[src], nm, bone))
    return b


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    r = build(gull(), MATS, BONES, out / 'bone_gull_F.geo.json', out / 'bone_gull_F.png', 1, 'geometry.bone_gull_lowpoly',
              glow_png=out / 'bone_gull_F_glow.png')
    print(r)
