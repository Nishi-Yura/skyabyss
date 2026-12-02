# -*- coding: utf-8 -*-
"""骨の坑夫（pit_digger）の箱の模型（12/02、手順 1 のラフ）。
  python -I tools/models/mob/pit_digger_final.py <出力フォルダ>
鯨骨の坑の道中の敵（doc 55 の 4 の 7）。担いだ鶴嘴を振り下ろす（アニメ swing で arm_r が X 115°）。
前は -Z、_l は +X（arm_r・leg_r は -X）、1 単位 = 2 画素。骨は今の geo のまま（肘・膝の骨は無いので腕・脚は 1 本の骨に 2 節）。
形: 背を丸めて頭を前へ突き出した骸の坑夫・縁のある革の坑夫帽と額の蝋燭立て・むき出しのあばら（革の吊り帯が斜めに 1 本）・
背に鯨骨の欠片を詰めた麻袋・腰の革の前掛けと道具袋・巻いた脚絆と大きな長靴・右手で肩に担いだ鯨骨の鶴嘴（頭は後ろの上）・左手は前へ垂れる。
色: 骨は桃がかった生成り / 革は焦げ茶 / 麻と脚絆はくすんだオリーブ / 柄は木の茶 / 鶴嘴の頭は鯨骨の白に鉄の帯。
光る所は帽子の蝋燭の火だけ（坑の灯り。骸の歩兵の目の火とは分ける）。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror_lr, build, rod_up, rod_fwd  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/pit_digger_lowpoly.geo.json'

MATS = {
    'bn': {'ramp': ['#6e5858', '#826a6a', '#977d7c', '#ab918f', '#bea5a2', '#cfb8b4', '#dfcac6', '#eedad6'], 'pat': 'plain', 'noise': 0.3},
    'lt': {'ramp': ['#1e130c', '#2a1a10', '#362215', '#432b1a', '#50341f', '#5e3e25', '#6c482b', '#7a5332'], 'pat': 'plain', 'noise': 0.3},
    'cv': {'ramp': ['#2a2a1a', '#353520', '#414127', '#4d4d2e', '#5a5a36', '#68683f', '#767649', '#848454'], 'pat': 'plain', 'noise': 0.3},
    'wd': {'ramp': ['#3a2214', '#472a18', '#55331d', '#633c22', '#714628', '#80502e', '#8e5b35', '#9c663c'], 'pat': 'plain', 'noise': 0.3},
    'ir': {'ramp': ['#141416', '#1c1c1f', '#252529', '#2f2f34', '#3a3a40', '#46464d', '#53535b', '#61616a'], 'pat': 'plain', 'noise': 0.3},
    'wb': {'ramp': ['#857d6c', '#988f7d', '#aba290', '#bdb5a3', '#cdc6b5', '#dbd5c5', '#e7e2d4', '#f2eee3'], 'pat': 'plain', 'noise': 0.3},
    'wx': {'ramp': ['#a89a70', '#b6a87c', '#c3b689', '#cfc296', '#dacda3', '#e3d8b0', '#ebe1bd', '#f2eaca'], 'pat': 'plain', 'noise': 0.2},
    'gl': {'ramp': ['#e07a20', '#e88a28', '#f09a32', '#f6ac3e', '#fabd4e', '#fdcd62', '#ffdc7a', '#ffe9a0'], 'pat': 'plain', 'noise': 0.3, 'glow': True},
    'cl': {'ramp': ['#000000'] * 8, 'pat': 'clear'},
}

P = {
    'k': '#120b0b', 'K': '#2a1c1c', 'b': '#bea5a2', 'B': '#eedad6', 'm': '#826a6a',
    'l': '#6c482b', 'L': '#8e6a44', 'c': '#5a5a36', 'C': '#848454', 'q': '#2f2f1e',
    'i': '#46464d', 'I': '#7a7a84', 'w': '#f2eee3', 'W': '#bdb5a3', 'o': '#ffdc7a', 'O': '#fff3c8', 'r': '#e07a20',
}


def x2(lines):
    out = []
    for ln in lines:
        w = ''.join(c * 2 for c in ln)
        out += [w, w]
    return out


# 頭骨の前（10 x 10 画素）: 帽子の影・深い眼窩・鼻の穴・歯の列
SKULL_N = [
    'mmmmmmmmmm',
    'bbbbbbbbbb',
    'bkkkbbkkkb',
    'bkkKbbKkkb',
    'bkkkbbkkkb',
    'bbbbkkbbbb',
    'bbbbkkbbbb',
    'bbbbbbbbbb',
    'BwBwBwBwBb',
    'kmkmkmkmkm',
]
# あばら（前の面 14 x 12）: 骨の帯と暗い隙間、真ん中に胸骨
RIBS_N = []
for r in range(12):
    if r % 3 == 2:
        RIBS_N.append('kkkkkkBBkkkkkk')
    elif r % 3 == 0:
        RIBS_N.append('BBBBBBbbBBBBBB')
    else:
        RIBS_N.append('bbbbbbmmbbbbbb')
RIBS_S = ['k' * 6 + 'BB' + 'k' * 6 if r % 3 == 2 else 'b' * 6 + 'BB' + 'b' * 6 for r in range(12)]
RIBS_E = ['kkkkkkkkkk' if r % 3 == 2 else ('BBBBBBBBBB' if r % 3 == 0 else 'bbbbbbbbbb') for r in range(12)]


def digger():
    b = []
    # ---- 腰（body）: 骨盤・革の帯と前掛け・道具袋
    b += [
        Box('pelvis', 'body', [-3.0, 12.4, -1.6], [3.0, 15.0, 2.8], 'bn'),
        Box('belt', 'body', [-3.4, 14.2, -2.0], [3.4, 15.6, 3.2], 'lt'),
        Box('apron', 'body', [-2.6, 8.6, -2.4], [2.6, 14.6, -1.8], 'lt', rot=[8, 0, 0], pivot=[0, 14.6, -2.0],
            art={'north': (x2(['LLLLL', 'lllll', 'llqll', 'lllll', 'lllll', 'lqlql']), P, '')}),
        Box('pouch_l', 'body', [3.2, 11.6, -1.0], [4.6, 14.6, 1.8], 'lt',
            art={'east': (x2(['LLL', 'lil', 'lll']), P, '')}),
    ]
    # ---- 胴（torso）: 背骨を前へ傾け、あばら籠を前のめりに。吊り帯・背の麻袋
    lean = {'rot': [22, 0, 0], 'pivot': [0, 15.0, 1.0]}
    b += [
        Box('spine', 'torso', [-0.8, 14.6, 0.6], [0.8, 18.2, 2.2], 'bn'),
        Box('ribcage', 'torso', [-3.5, 17.6, -2.6], [3.5, 23.6, 2.4], 'bn', **lean,
            art={'north': (RIBS_N, P, ''), 'south': (RIBS_S, P, ''), 'east': (RIBS_E, P, ''), 'west': (RIBS_E, P, '')}),
        Box('collar', 'torso', [-4.2, 22.6, -1.8], [4.2, 24.2, 1.8], 'bn', **lean),
        Box('strap', 'torso', [-0.6, 16.6, -2.9], [0.6, 25.0, -2.5], 'lt', rot=[22, 0, 32], pivot=[0, 20.6, -2.7]),
        Box('strap_b', 'torso', [-0.6, 16.6, 2.5], [0.6, 25.0, 2.9], 'lt', rot=[22, 0, -32], pivot=[0, 20.6, 2.7]),
        Box('sack', 'torso', [-3.0, 16.0, 2.0], [3.0, 22.2, 6.2], 'cv', **lean,
            art={'south': (x2(['CCCCCC', 'cccqcc', 'cccqcc', 'ccCqcc', 'cccqcc', 'qqqqqq']), P, '')}),  # 12/02 Blockbench: 縫い目と継ぎ当て（点の組をやめた）
        Box('sack_neck', 'torso', [-1.6, 21.8, 2.8], [1.6, 23.4, 5.2], 'cv', **lean),
        Box('sack_bone', 'torso', [-0.8, 22.6, 3.2], [0.4, 26.2, 4.2], 'wb', rot=[30, 0, 14], pivot=[0, 15.0, 1.0]),
        Box('sack_bone2', 'torso', [0.4, 22.4, 3.4], [1.4, 24.8, 4.4], 'wb', rot=[14, 0, -20], pivot=[0, 15.0, 1.0]),
    ]
    # ---- 頭（head）: 前へ突き出た頭骨・下あご・坑夫帽・蝋燭
    b += [
        Box('skull', 'head', [-2.5, 23.4, -6.8], [2.5, 28.4, -1.6], 'bn', art={'north': (SKULL_N, P, '')}),
        Box('jaw', 'head', [-2.1, 22.0, -6.6], [2.1, 23.6, -2.8], 'bn', rot=[10, 0, 0], pivot=[0, 23.4, -2.8],
            art={'north': (['BwBwBwBw', 'mbbbbbbm', 'mmmmmmmm'], P, '')}),
        Box('neck', 'head', [-0.9, 21.4, -2.4], [0.9, 24.0, -0.6], 'bn'),
        Box('brim', 'head', [-3.6, 27.8, -8.0], [3.6, 28.6, -0.4], 'lt', rot=[-6, 0, 0], pivot=[0, 28.2, -4.2]),
        Box('cap', 'head', [-2.8, 28.4, -6.8], [2.8, 30.6, -1.2], 'lt', rot=[-6, 0, 0], pivot=[0, 28.2, -4.2]),
        Box('cap_top', 'head', [-1.8, 30.4, -5.8], [1.8, 31.2, -2.2], 'lt', rot=[-6, 0, 0], pivot=[0, 28.2, -4.2]),
        Box('holder', 'head', [-0.9, 28.6, -7.4], [0.9, 29.6, -6.6], 'ir', rot=[-6, 0, 0], pivot=[0, 28.2, -4.2]),
        Box('candle', 'head', [-0.5, 29.4, -7.3], [0.5, 31.4, -6.7], 'wx', rot=[-6, 0, 0], pivot=[0, 28.2, -4.2]),
        Box('flame', 'head', [-0.5, 31.4, -7.3], [0.5, 32.8, -6.7], 'gl', rot=[-6, 0, 0], pivot=[0, 28.2, -4.2]),
        Box('flame_tip', 'head', [-0.25, 32.8, -7.15], [0.25, 33.4, -6.85], 'gl', rot=[-6, 0, 0], pivot=[0, 28.2, -4.2]),
    ]
    by = {x.name: x for x in b}
    by['brim'].tiles = [(('north', 'east', 'west', 'south'), ['L'], P, '', 0)]
    by['cap'].tiles = [(('north', 'east', 'west', 'south'), ['L'], P, '', 1)]  # 帽子の帯
    # ---- 左腕（+X、前へ垂れる）: 肩当て・上腕・前腕・手
    arm_l = [
        Box('pad_l', 'arm_l', [3.4, 21.6, -2.0], [6.0, 23.8, 1.0], 'lt', rot=[0, 0, -14], pivot=[4.4, 22.6, -0.5]),
        rod_up('upper_l', 'arm_l', (4.8, 22.4, -0.5), (5.6, 16.8, -2.2), 1.6, 1.6, 'bn'),
        rod_up('fore_l', 'arm_l', (5.6, 17.0, -2.2), (5.8, 12.6, -5.2), 1.4, 1.4, 'bn'),
        rod_up('wrap_l', 'arm_l', (5.6, 16.4, -2.6), (5.7, 14.6, -3.8), 1.9, 1.9, 'cv'),
        Box('hand_l', 'arm_l', [5.0, 10.8, -6.6], [6.6, 12.8, -4.8], 'bn', rot=[45, 0, 0], pivot=[5.8, 12.6, -5.2]),
    ]
    b += arm_l
    # ---- 右腕（-X、上げて鶴嘴を肩に担ぐ）
    b += [
        Box('pad_r', 'arm_r', [-6.0, 21.6, -2.0], [-3.4, 23.8, 1.0], 'lt', rot=[0, 0, 14], pivot=[-4.4, 22.6, -0.5]),
        rod_up('upper_r', 'arm_r', (-4.8, 22.4, -0.5), (-5.4, 26.6, -3.6), 1.6, 1.6, 'bn'),
        rod_up('fore_r', 'arm_r', (-5.4, 26.6, -3.6), (-5.2, 30.2, -1.6), 1.4, 1.4, 'bn'),
        rod_up('wrap_r', 'arm_r', (-5.4, 27.2, -3.2), (-5.3, 28.8, -2.4), 1.9, 1.9, 'cv'),
        Box('hand_r', 'arm_r', [-6.2, 29.4, -2.6], [-4.2, 31.2, -0.6], 'bn'),
    ]
    # 鶴嘴: 柄は手を通って後ろ上へ。頭は柄に直角の鯨骨（上は長い嘴、下は短い鑿）
    h0, h1 = (-5.2, 28.4, -4.4), (-5.2, 33.8, 11.6)
    b.append(rod_fwd('haft', 'arm_r', h0, h1, 1.1, 1.1, 'wd'))
    b.append(rod_fwd('haft_wrap', 'arm_r', (-5.2, 29.6, -0.8), (-5.2, 30.8, 2.8), 1.4, 1.4, 'lt'))
    cx, cy, cz = -5.2, 33.6, 11.0
    b.append(Box('pick_socket', 'arm_r', [cx - 1.0, cy - 1.2, cz - 1.2], [cx + 1.0, cy + 1.2, cz + 1.2], 'ir', rot=[-18, 0, 0], pivot=[cx, cy, cz]))
    b.append(rod_up('pick_up0', 'arm_r', (cx, cy, cz), (cx, cy + 3.4, cz - 1.6), 1.4, 1.8, 'wb'))
    b.append(rod_fwd('pick_up1', 'arm_r', (cx, cy + 3.2, cz - 1.5), (cx, cy + 5.2, cz - 4.0), 1.2, 1.0, 'wb'))
    b.append(rod_fwd('pick_up2', 'arm_r', (cx, cy + 5.0, cz - 3.8), (cx, cy + 5.4, cz - 5.6), 0.8, 0.7, 'wb'))
    b.append(rod_up('pick_lo0', 'arm_r', (cx, cy, cz), (cx, cy - 3.0, cz + 1.6), 1.4, 1.6, 'wb'))
    b.append(rod_fwd('pick_lo1', 'arm_r', (cx, cy - 2.8, cz + 1.5), (cx, cy - 4.4, cz + 3.2), 1.0, 1.4, 'wb'))
    # ---- 脚（左 = +X）: 曲げた膝・巻いた脚絆・大きな長靴
    b += [
        rod_up('thigh_l', 'leg_l', (3.0, 13.4, 0.2), (3.2, 7.4, -1.6), 1.6, 1.6, 'bn'),
        rod_up('shin_l', 'leg_l', (3.2, 7.6, -1.6), (3.3, 2.4, 0.0), 1.5, 1.5, 'bn'),
        rod_up('puttee_l', 'leg_l', (3.2, 6.8, -1.3), (3.3, 2.6, 0.0), 2.2, 2.2, 'cv'),
        Box('knee_l', 'leg_l', [2.2, 6.8, -2.6], [4.2, 8.4, -0.8], 'bn'),
        Box('boot_l', 'leg_l', [1.9, 0.0, -3.4], [4.7, 2.8, 1.4], 'lt',
            art={'north': (['LLLLLL', 'llllll', 'llllll', 'llllll', 'qqqqqq'], P, '')}),
        Box('boot_top_l', 'leg_l', [2.0, 2.6, -1.0], [4.6, 3.6, 1.2], 'lt'),
    ]
    by = {x.name: x for x in b}
    # 脚絆: 巻いた布の段（明るい縁・布・暗い重なり）
    pu = by['puttee_l']
    pw, ph = int(round(pu.size()[0] * 2)), int(round(pu.size()[1] * 2))
    pu.art = {f: (['CcqC'[i % 4] * pw for i in range(ph)], P, '') for f in ('north', 'south', 'east', 'west')}
    pairs = {'pouch_l': ('pouch_r', 'body'), 'thigh_l': ('thigh_r', 'leg_r'), 'shin_l': ('shin_r', 'leg_r'),
             'puttee_l': ('puttee_r', 'leg_r'), 'knee_l': ('knee_r', 'leg_r'), 'boot_l': ('boot_r', 'leg_r'),
             'boot_top_l': ('boot_top_r', 'leg_r')}
    for src, (nm, bone) in pairs.items():
        m = mirror_lr(by[src], nm, bone)
        b.append(m)
    return b


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    r = build(digger(), MATS, BONES, out / 'pit_digger_F.geo.json', out / 'pit_digger_F.png', 2,
              'geometry.pit_digger_lowpoly', glow_png=out / 'pit_digger_glow.png')
    print(r)
