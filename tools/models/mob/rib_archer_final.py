# -*- coding: utf-8 -*-
"""骨棘の射手（rib_archer）の箱の模型（12/02、全自動の 1 案で清書）。
  python -I tools/models/mob/rib_archer_final.py <出力フォルダ>
岩鯨の地上の敵。肋骨の弓で骨の棘を放ち、当たると動きが鈍る（doc 44）。1 単位 = 1 画素。骨は今の geo のまま。
設計は前 -Z で書き、最後に zflip で前を +Z に返す（この敵のアニメは前が +Z: 「射る」で腕を X +99° に上げる。前のメッシュも頭が +Z）。
骸の兵（人の兵の骸）とは別の生き物に見せる: 頭は獣の長い頭骨（鼻づらが前へ伸び、後ろへ反る骨の棘 2 本）、
胴は開いた肋骨の籠（中は暗い）、背骨から後ろへ骨の棘が並ぶ。肩と腰に苔。
弓は左手の受け口（socket_off）の骨に箱で作る（大きな肋骨を一本そのまま弓にした形。前へ膨らみ、弦は筋）。
前のメッシュの弓（GearLayer の rib_archer_bow）は使わない。
色: 骨は黄ばんだ象牙 / 籠の中と眼窩は黒 / 苔は青緑 / 弦は暗い筋。光るのは眼窩の淡い黄緑（苔這いの提灯と同じ岩鯨の光）。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror, build  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/rib_archer_lowpoly.geo.json'

MATS = {
    'bn': {'ramp': ['#5e5540', '#71674e', '#857a5e', '#988d6f', '#aba081', '#bcb293', '#ccc3a6', '#dad3b8'], 'pat': 'plain', 'noise': 0.5},
    'bd': {'ramp': ['#3a3326', '#463e2f', '#534939', '#605543', '#6e614d', '#7c6e58', '#8a7b63', '#98886e'], 'pat': 'plain', 'noise': 0.5},
    'sk': {'ramp': ['#070606', '#0c0a09', '#110e0c', '#16120f', '#1b1612', '#201a15', '#251e18', '#2a221b'], 'pat': 'plain', 'noise': 0},
    'ms': {'ramp': ['#1d3a32', '#24473c', '#2c5546', '#356351', '#3f725c', '#4a8167', '#569073', '#62a07f'], 'pat': 'hair', 'noise': 0.7},
    'sn': {'ramp': ['#2a1d14', '#33241a', '#3c2b1f', '#453225', '#4e392a', '#574030', '#604836', '#69503c'], 'pat': 'plain', 'noise': 0.2},
    'cl': {'ramp': ['#000000'] * 8, 'pat': 'clear'},
}

P = {
    'k': '#0c0a09', 'g': '#cde27f', 'G': '#f4facb', 'b': '#857a5e', 'B': '#aba081', 'w': '#dad3b8', 'd': '#534939',
    'm': '#2c5546', 'M': '#4a8167', 'n': '#62a07f',
}

# 頭骨の前（4 x 4）: 眼窩の奥に光
CRANIUM_FACE = ['....', 'kk.k', 'gk.g', '....']
# 苔の垂れ（厚さ 0 の板）
MOSS = ['nMnM', 'mMm.', 'm.m.', '..m.']


def archer():
    b = [
        # 腰・背骨・籠の中の暗がり・胸骨・鎖骨・首
        Box('pelvis', 'spine', [-2.4, 10.2, -1.3], [2.4, 12.4, 1.3], 'bn',
            art={'north': (['bBBBb', 'k...k'], P, '')}),
        Box('backbone', 'spine', [-0.7, 12.4, 0.2], [0.7, 23.2, 1.6], 'bn',
            art={f: (['b', 'd'] * 5 + ['b'], P, '') for f in ('east', 'west', 'south')}),
        Box('cage_dark', 'spine', [-2.1, 14.8, -1.4], [2.1, 21.0, 1.0], 'sk'),
        Box('sternum', 'spine', [-0.5, 14.6, -2.3], [0.5, 21.2, -1.6], 'bn', art={'north': (['B', 'b'] * 3 + ['B'], P, '')}),
        Box('clavicle', 'spine', [-3.8, 20.8, -0.9], [3.8, 21.8, 0.9], 'bn'),
        Box('neck', 'spine', [-0.6, 21.6, -0.2], [0.6, 24.4, 1.2], 'bd'),
        # 背の骨の棘（後ろへ反る）
        Box('thorn_a', 'spine', [-0.4, 13.6, 1.4], [0.4, 14.4, 4.2], 'bn', rot=[28, 0, 0], pivot=[0, 14.0, 1.4], art={'south': (['d'], P, '')}),
        Box('thorn_b', 'spine', [-0.45, 16.8, 1.4], [0.45, 17.7, 4.8], 'bn', rot=[24, 0, 0], pivot=[0, 17.2, 1.4], art={'south': (['d'], P, '')}),
        Box('thorn_c', 'spine', [-0.45, 20.0, 1.4], [0.45, 20.9, 4.4], 'bn', rot=[20, 0, 0], pivot=[0, 20.4, 1.4], art={'south': (['d'], P, '')}),
        # 苔（左の肩・腰の右）
        Box('moss_shoulder', 'spine', [1.6, 21.8, -1.0], [3.8, 22.4, 1.0], 'ms'),
        Box('moss_hip', 'spine', [-2.6, 11.4, -1.5], [-0.6, 12.6, 1.5], 'ms', art={'north': (['nM', 'm.'], P, '')}),
        Box('moss_drape', 'spine', [2.7, 15.6, -1.9], [2.7, 19.4, 1.5], 'cl', rim=False, art={f: (MOSS, P, '') for f in ('east', 'west')}),
        # 頭: 獣の長い頭骨・鼻づら・歯・後ろへ反る棘
        Box('cranium', 'skull', [-2.0, 24.2, -2.2], [2.0, 27.8, 1.8], 'bn',
            art={'north': (CRANIUM_FACE, P, 'g'), 'up': (['.bb.', 'bBBb', 'bBBb', '.bb.'], P, '')}),
        Box('snout', 'skull', [-1.3, 24.4, -6.4], [1.3, 26.6, -2.0], 'bn',
            art={'up': (['.k.', 'B.B', 'BBB', 'bBb'], P, ''), 'north': (['bkb', 'w.w'], P, '')}),
        Box('teeth_l', 'skull', [0.9, 23.6, -6.0], [1.4, 24.6, -2.6], 'bn', art={f: (['w.w.', 'w.w.'], P, '') for f in ('east', 'west')}),
        Box('horn_l', 'skull', [1.0, 27.2, 0.6], [1.9, 28.1, 4.6], 'bn', rot=[22, 0, -10], pivot=[1.4, 27.6, 0.8], art={'south': (['d'], P, '')}),
        # 腕: 上腕・肩の瘤・前腕・手
        Box('humerus_l', 'arm_l', [2.45, 16.6, -0.6], [3.55, 21.0, 0.6], 'bn'),
        Box('shoulder_l', 'arm_l', [2.1, 20.0, -1.0], [3.9, 21.8, 1.0], 'bn'),
        Box('radius_l', 'forearm_l', [2.5, 12.0, -0.55], [3.5, 16.8, 0.55], 'bn'),
        Box('elbow_l', 'forearm_l', [2.3, 15.8, -0.8], [3.7, 17.0, 0.8], 'bd'),
        Box('hand_l', 'forearm_l', [2.2, 10.4, -0.9], [3.8, 12.2, 0.9], 'bn', art={'north': (['bb', 'kk'], P, '')}),
        # 脚: 大腿・膝・脛・足
        Box('femur_l', 'leg_l', [0.9, 6.0, -0.6], [2.1, 10.6, 0.6], 'bn'),
        Box('knee_l', 'leg_l', [0.7, 5.2, -0.9], [2.3, 6.4, 0.8], 'bd'),
        Box('tibia_l', 'leg_l', [0.95, 1.0, -0.55], [2.05, 5.4, 0.55], 'bn'),
        Box('foot_l', 'leg_l', [0.6, 0, -2.4], [2.4, 1.1, 0.8], 'bn', art={'up': (['k.k', 'bbb', 'BBB'], P, '')}),
        # 肋骨の弓（受け口の骨。握り・前へ膨らむ上下の腕・先の返し・弦）
        Box('bow_grip', 'socket_off', [2.4, 10.0, -1.6], [4.6, 13.0, -0.2], 'sn'),
        Box('bow_up1', 'socket_off', [3.5, 12.8, -1.5], [4.5, 17.0, -0.5], 'bn', rot=[-14, 0, 0], pivot=[4.0, 12.8, -1.0]),
        Box('bow_up2', 'socket_off', [3.55, 16.4, -0.5], [4.45, 20.4, 0.4], 'bn', rot=[-34, 0, 0], pivot=[4.0, 16.6, -0.1],
            art={f: (['d', '.', '.', 'd'], P, '') for f in ('east', 'west')}),
        Box('bow_lo1', 'socket_off', [3.5, 6.0, -1.5], [4.5, 10.2, -0.5], 'bn', rot=[14, 0, 0], pivot=[4.0, 10.2, -1.0]),
        Box('bow_lo2', 'socket_off', [3.55, 2.6, -0.5], [4.45, 6.6, 0.4], 'bn', rot=[34, 0, 0], pivot=[4.0, 6.4, -0.1],
            art={f: (['d', '.', '.', 'd'], P, '') for f in ('east', 'west')}),
        Box('bow_string', 'socket_off', [3.92, 3.2, 1.9], [4.08, 19.8, 2.08], 'sn', rim=False),
    ]
    by = {x.name: x for x in b}
    by['humerus_l'].tiles = [(('north', 'south', 'east', 'west'), ['B'], P, '', 0)]
    pairs = {'teeth_l': ('teeth_r', 'skull'), 'horn_l': ('horn_r', 'skull'), 'humerus_l': ('humerus_r', 'arm_r'),
             'shoulder_l': ('shoulder_r', 'arm_r'), 'radius_l': ('radius_r', 'forearm_r'), 'elbow_l': ('elbow_r', 'forearm_r'),
             'hand_l': ('hand_r', 'forearm_r'), 'femur_l': ('femur_r', 'leg_r'), 'knee_l': ('knee_r', 'leg_r'),
             'tibia_l': ('tibia_r', 'leg_r'), 'foot_l': ('foot_r', 'leg_r')}
    for src, (nm, bone) in pairs.items():
        b.append(mirror(by[src], nm, bone))
    # 肋骨 4 対: 脇の弧と前の弧（間から籠の暗がりが見える）
    for i, y in enumerate((15.0, 16.6, 18.2, 19.8)):
        w = 2.9 - (0.35 if i in (0, 3) else 0)
        side = Box(f'rib{i}_side_l', 'spine', [w - 0.6, y, -1.8], [w, y + 0.8, 1.4], 'bn')
        front = Box(f'rib{i}_front_l', 'spine', [0.5, y, -2.2], [w - 0.4, y + 0.8, -1.6], 'bn', art={'north': (['B' * 2], P, '')})
        b += [side, front, mirror(side, f'rib{i}_side_r', 'spine'), mirror(front, f'rib{i}_front_r', 'spine')]
    return b


def zflip(boxes):
    """前後を返す（z を反転）。北と南の面を入れ替え、東西の面の絵は左右、上下の面の絵は行の順を返す"""
    sw = {'north': 'south', 'south': 'north'}
    for x in boxes:
        x.frm, x.to = [x.frm[0], x.frm[1], -x.to[2]], [x.to[0], x.to[1], -x.frm[2]]
        if x.pivot is not None:
            x.pivot = [x.pivot[0], x.pivot[1], -x.pivot[2]]
        if x.rot is not None:
            x.rot = [-x.rot[0], -x.rot[1], x.rot[2]]
        art = {}
        for f, (lines, pal, gl) in x.art.items():
            if f in ('east', 'west'):
                lines = [ln[::-1] for ln in lines]
            elif f in ('up', 'down'):
                lines = lines[::-1]
            else:
                lines = [ln[::-1] for ln in lines]
            art[sw.get(f, f)] = (lines, pal, gl)
        x.art = art
        x.tiles = [(tuple(sw.get(f, f) for f in fs), ln, pal, g, y0) for fs, ln, pal, g, y0 in x.tiles]
    return boxes


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    r = build(zflip(archer()), MATS, BONES, out / 'rib_archer_F.geo.json', out / 'rib_archer_F.png', 1, 'geometry.rib_archer_lowpoly',
              glow_png=out / 'rib_archer_F_glow.png')
    print(r)
