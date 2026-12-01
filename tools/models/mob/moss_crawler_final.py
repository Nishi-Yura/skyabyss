# -*- coding: utf-8 -*-
"""苔這い（moss_crawler）の箱の模型（12/02、全自動の 1 案で清書）。
  python -I tools/models/mob/moss_crawler_final.py <出力フォルダ>
岩鯨の地上の敵。骨の輪と苔に覆われた五つ節の長い芋虫。低く這い寄り、前の節を起こして飛びかかる（doc 44）。
前は +Z（頭が +Z）、左は +X、1 単位 = 1 画素。骨は今の geo のまま（節は seg1 = 尾の側 → seg5 → 頭）。
形: 真ん中が太く尾と頭へ細る節・節ごとの前の縁に象牙の骨の輪（上と脇だけ見える）・背に苔の房と脇へ垂れる苔の縁（厚さ 0 の板）・
黒茶の頭に大きな下あごと白い歯の列・額の 4 つの小さな目・2 本の触角の先に光る玉（提灯）・3 対の短い脚・尾の先に骨の棘。
色: 苔の青緑 / 腹は暗い土の茶 / 骨の輪は象牙 / 頭は黒茶 / 歯は白 / 目は琥珀。光るのは触角の玉だけ（淡い黄緑）。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror, build  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/moss_crawler_lowpoly.geo.json'

MATS = {
    'mg': {'ramp': ['#1b2f22', '#223a2a', '#2a4632', '#33523a', '#3d5f43', '#486c4c', '#537955', '#5f865f'], 'pat': 'hair', 'noise': 0.5},
    'ml': {'ramp': ['#2c4a2c', '#365833', '#41663b', '#4d7443', '#5a824b', '#679054', '#759e5d', '#83ac67'], 'pat': 'hair', 'noise': 0.8},
    'ub': {'ramp': ['#1c1611', '#241d16', '#2c241b', '#352b21', '#3e3327', '#473b2d', '#514334', '#5b4b3a'], 'pat': 'leather', 'noise': 0.4},
    'bn': {'ramp': ['#6e6450', '#837861', '#988d74', '#aca288', '#bfb69c', '#d0c8b0', '#dfd8c3', '#ece7d5'], 'pat': 'plain', 'noise': 0.35},
    'hd': {'ramp': ['#120f0c', '#1a1511', '#221c16', '#2a231c', '#332a21', '#3c3227', '#463a2e', '#504235'], 'pat': 'leather', 'noise': 0.4},
    'ey': {'ramp': ['#0c0a08', '#3a2208', '#a8661a', '#d9a23a', '#f0c96a'] + ['#f0c96a'] * 3, 'pat': 'plain', 'noise': 0},
    'lu': {'ramp': ['#7f9e3a', '#93b247', '#a7c457', '#bbd46a', '#cde27f', '#dcec96', '#e9f4b0', '#f4facb'], 'pat': 'plain', 'noise': 0.3,
           'glow': True},
    'cl': {'ramp': ['#000000'] * 8, 'pat': 'clear'},
}

P = {
    'k': '#0c0a08', 'a': '#d9a23a', 'A': '#f0c96a', 'm': '#2a4632', 'M': '#486c4c', 'n': '#759e5d', 'N': '#83ac67',
    'u': '#2c241b', 'w': '#ece7d5', 'W': '#bfb69c', 's': '#988d74', 'h': '#1a1511', 'r': '#7a3a32', 'R': '#a65448',
}

# 節: (骨, 中心の z, 半幅, 下, 上, 長さの半分)
SEGS = [('seg1', -10.5, 2.6, 1.2, 5.6, 1.7), ('seg2', -7.0, 3.2, 0.8, 6.6, 1.9), ('seg3', -3.4, 3.5, 0.6, 7.2, 1.9),
        ('seg4', 0.2, 3.5, 0.6, 7.2, 1.9), ('seg5', 3.8, 3.2, 0.8, 6.8, 1.9)]
# 脇へ垂れる苔の縁（4 x 3）
FRINGE = ['nMnM', 'm.Mm', '...m']


def crawler():
    b = []
    for i, (bone, z, w, y0, y1, hl) in enumerate(SEGS):
        b += [
            Box(f'{bone}_body', bone, [-w, y0, z - hl], [w, y1, z + hl], 'mg',
                art={'up': ([('.n' * 4)[:int(round(2 * w))]] + ['.' * int(round(2 * w))] * (int(round(2 * hl)) - 1), P, '')}),
            Box(f'{bone}_belly', bone, [-w + 0.6, y0 - 0.3, z - hl + 0.3], [w - 0.6, y0 + 0.6, z + hl - 0.3], 'ub'),
            # 骨の輪（節の前の縁。上と脇）
            Box(f'{bone}_ring', bone, [-w - 0.35, y0 + 1.2, z + hl - 1.0], [w + 0.35, y1 + 0.35, z + hl - 0.1], 'bn',
                art={'up': (['s' + 'w' * (int(round(2 * w + 0.7)) - 2) + 's'], P, '')}),
            # 背の苔の房
            Box(f'{bone}_tuft', bone, [-w + 0.8 + (i % 2) * 0.6, y1, z - hl + 0.4], [w - 1.4 + (i % 2) * 0.6, y1 + 0.8, z + hl - 1.2], 'ml'),
            Box(f'{bone}_fringe_l', bone, [w + 0.05, y0 + 1.6, z - hl + 0.2], [w + 0.05, y0 + 4.6, z + hl - 1.2], 'cl', rim=False,
                art={f: (FRINGE, P, '') for f in ('east', 'west')}),
        ]
    b += [
        # 尾: 細い先と骨の棘
        Box('tail_tip', 'tail', [-1.6, 1.6, -14.4], [1.6, 4.6, -12.0], 'mg'),
        Box('tail_spike', 'tail', [-0.6, 2.4, -16.4], [0.6, 3.6, -14.2], 'bn', art={'down': (['s', 's'], P, '')}),
        # 頭: 黒茶の丸い頭・額の苔の帽子
        Box('head_box', 'head', [-3.0, 2.2, 5.6], [3.0, 7.2, 10.4], 'hd',
            art={'south': (['......', '......', '......', 'h....h', '......'], P, '')}),
        Box('head_cap', 'head', [-2.6, 7.2, 5.8], [2.6, 8.0, 9.4], 'ml'),
        Box('head_brow', 'head', [-3.1, 6.4, 9.6], [3.1, 7.4, 10.9], 'ml', art={'south': (['nMnMnM'], P, '')}),
        Box('head_ring', 'head', [-3.35, 2.8, 5.6], [3.35, 7.55, 6.5], 'bn'),
        # 目: 額の 4 つ
        Box('eye_box', 'eyes', [-2.0, 5.0, 10.4], [2.0, 6.4, 10.8], 'hd', art={'south': (['a.Aa'], P, '')}),
        # 下あご・歯の列（厚さ 0 の板）
        Box('jaw_box', 'jaw', [-2.6, 0.4, 7.0], [2.6, 2.4, 11.4], 'hd', art={'up': (['.....', 'rRRRr', 'rRRRr', 'rrrrr'], P, '')}),
        Box('teeth_row', 'teeth', [-2.4, 2.4, 11.2], [2.4, 3.6, 11.2], 'cl', rim=False,
            art={f: (['w.w.w', 'wwWww'], P, '') for f in ('north', 'south')}),
        Box('fang_l', 'teeth', [1.6, 2.0, 10.4], [2.4, 4.0, 11.2], 'bn'),
        # 触角と光る玉
        Box('ant_stalk_l', 'ant_l', [1.3, 7.6, 8.7], [1.9, 12.2, 9.3], 'hd', rot=[-17, 0, -10], pivot=[1.6, 8.0, 9.0]),
        Box('lure_l_ball', 'lure_l', [1.7, 11.5, 9.7], [3.1, 12.9, 11.1], 'lu'),
    ]
    # 脚: 3 対（上は節から外へ、下は床へ。白い爪）
    for n, bone_u, bone_l, z in (('1', 'l1_u', 'l1_l', -5.2), ('2', 'l2_u', 'l2_l', -1.6), ('3', 'l3_u', 'l3_l', 2.0)):
        b += [
            Box(f'leg{n}_u', bone_u, [3.0, 2.0, z - 0.6], [4.9, 3.4, z + 0.6], 'ub'),
            Box(f'leg{n}_l', bone_l, [4.0, 0.3, z - 0.55], [5.0, 2.4, z + 0.55], 'ub'),
            Box(f'leg{n}_claw', bone_l, [4.0, 0, z - 0.6], [5.2, 0.5, z + 1.0], 'bn'),
        ]
    by = {x.name: x for x in b}
    for bone, *_ in SEGS:
        by[f'{bone}_body'].tiles = [(('east', 'west'), ['M'], P, '', 0), (('east', 'west'), ['m'], P, '', -2), (('east', 'west'), ['u'], P, '', -1)]
        by[f'{bone}_ring'].tiles = [(('east', 'west'), ['W', 'w'], P, '', 0)]
    pairs = {'fang_l': ('fang_r', 'teeth'), 'ant_stalk_l': ('ant_stalk_r', 'ant_r'), 'lure_l_ball': ('lure_r_ball', 'lure_r')}
    for bone, *_ in SEGS:
        pairs[f'{bone}_fringe_l'] = (f'{bone}_fringe_r', bone)
    for n, side in (('1', 'r1'), ('2', 'r2'), ('3', 'r3')):
        pairs[f'leg{n}_u'] = (f'leg{n}_u_r', f'{side}_u')
        pairs[f'leg{n}_l'] = (f'leg{n}_l_r', f'{side}_l')
        pairs[f'leg{n}_claw'] = (f'leg{n}_claw_r', f'{side}_l')
    for src, (nm, bone) in pairs.items():
        b.append(mirror(by[src], nm, bone))
    return b


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    r = build(crawler(), MATS, BONES, out / 'moss_crawler_F.geo.json', out / 'moss_crawler_F.png', 1,
              'geometry.moss_crawler_lowpoly', glow_png=out / 'moss_crawler_F_glow.png')
    print(r)
