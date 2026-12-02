# -*- coding: utf-8 -*-
"""真珠背の海獺（pearl_otter）の箱の模型（12/02、手順 1 の設計ファイル）。
  python -I tools/models/mob/pearl_otter_final.py <出力フォルダ>
汐守の土地の逃げる獣（doc 44 の 7 章）。人を見ると近くの水へ走り、水の中は速く泳ぐ。前は -Z、左の足（leg_fl・leg_bl）は +X、1 単位 = 1 画素。骨は今の geo のまま。
形: 寝そべった長い胴（胸が少し高い）・丸く平たい頭と白い口もと・小さな耳・短い前足と大きな水かきの後ろ足・太い根もとから平たく広がる舵の尾。
背に開いた二枚貝の鞍があり、その中に大きな真珠が一つ（前後に小さな真珠の列）。遠目の影 = 背の丸い瘤と平たい尾。
色: 焦げ茶の毛（背に濃い筋）/ 顔と胸は生成り / 貝の鞍は虹の真珠層（淡い桃と青）/ 鼻・目・爪は黒。光る所は背の大きな真珠だけ。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror, build  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/pearl_otter_lowpoly.geo.json'

MATS = {
    'fr': {'ramp': ['#2a1d14', '#35261b', '#422f22', '#4f3a2a', '#5c4532', '#6c513b', '#7c5f45', '#8d6e51'], 'pat': 'hair', 'noise': 0.2},
    'cr': {'ramp': ['#8f7456', '#a28462', '#b4956f', '#c4a57d', '#d1b48b', '#dcc199', '#e6cea9', '#eedab8'], 'pat': 'plain', 'noise': 0.3},
    'dk': {'ramp': ['#120c09', '#19110c', '#20160f', '#281b13', '#302116', '#38271a', '#402d1e', '#493322'], 'pat': 'plain', 'noise': 0.2},
    'nc': {'ramp': ['#7d7480', '#8f8592', '#a197a3', '#b3a9b2', '#c4bcc2', '#d3ccd0', '#e1dcde', '#eeeae9'], 'pat': 'plain', 'noise': 0.3},
    'pl': {'ramp': ['#c9c3c6', '#d4ced0', '#ddd8d9', '#e6e1e1', '#ede9e8', '#f3f0ee', '#f8f6f3', '#fdfcf9'], 'pat': 'plain', 'noise': 0.2, 'glow': True},
    'cl': {'ramp': ['#000000'] * 8, 'pat': 'clear'},
}

P = {
    'k': '#120c09', 'd': '#35261b', 'D': '#2a1d14', 'f': '#5c4532', 'F': '#7c5f45', 'h': '#8d6e51',
    'c': '#d1b48b', 'C': '#eedab8', 'w': '#f8f6f3',
    'n': '#a197a3', 'N': '#d3ccd0', 'p': '#e0a9bb', 'b': '#8fc6dc', 'B': '#c8e4ee', 'q': '#c48aa0',
    'g': '#fdfcf9', 'G': '#e6e1e1',
}

# 胴の横（11 x 5、東の面。左が後ろ）: 背の濃い筋と、下の生成りの腹
BODY_E = [
    'fFfffFfffFf',
    'ffdffffdfff',
    'fffffffffff',
    'ffffffffccc',
    'fffffcccCCC',
]
# 胴の上（6 x 11、上が後ろ）: 背骨の濃い筋
BODY_UP = [
    'ffdDff',
    'ffdDff',
    'fFdDFf',
    'ffdDff',
    'ffdDff',
    'ffdDff',
    'ffdDff',
    'ffdDff',
    'fFdDFf',
    'ffdDff',
    'FFFFFF',
]
# 頭の前（5 x 4）: 黒い目（白い光の点）。下の 2 行は口もとに隠れる
HEAD_N = [
    'cCCCc',
    'ckCkc',
    'cCCCc',
    'cCCCc',
]
HEAD_E = [
    'FFcc',
    'fckc',
    'fcCC',
    'ccCC',
]
# 口もと（3 x 2）: 黒い鼻と白いひげの根
MUZZLE_N = ['ckc', 'CwC']
# ひげ（3 x 2、厚さ 0 の板）
WHISK = ['CCC', '...', 'CCC']
# 二枚貝の鞍（5 x 5 の上の面）: 真珠層の虹の筋
SHELL_UP = [
    'NnbnN',
    'nBpBn',
    'bp.pb',
    'nBpBn',
    'NnbnN',
]
# 貝の殻の脇の縁（6 x 2、立てた二枚の殻）: 外は焦げた縁、内は真珠層
VALVE_OUT = [
    'NNNNN',
    'nNnNn',
    'qnqnq',
]
VALVE_IN = [
    'BpbBp',
    'pbBpb',
    'bBpbB',
]
# 後ろ足の水かき（2 x 4 の上の面。上が後ろ）
WEB_UP = ['kk', 'FF', 'fF', 'Ff']
# 尾の上（4 x 4）
TAIL2_UP = ['FfffF', 'fdDdf', 'fdDdf', 'hFFFh']


def otter():
    b = [
        # 胴: 低く長い。胸の前が少し高い（顔を上げて泳ぐ姿）
        Box('torso', 'body', [-3.0, 2.4, -5.4], [3.0, 7.2, 5.6], 'fr',
            art={'east': (BODY_E, P, ''), 'west': ([ln[::-1] for ln in BODY_E], P, ''), 'up': (BODY_UP, P, '')}),
        Box('chest', 'body', [-2.6, 2.6, -6.0], [2.6, 6.8, -3.6], 'cr'),
        Box('belly', 'body', [-2.4, 2.0, -4.6], [2.4, 2.6, 4.6], 'cr'),
        Box('hips', 'body', [-3.2, 2.6, 1.6], [3.2, 6.6, 5.2], 'fr'),
        # 背の貝の鞍: 二枚の殻（左右へ開いて立つ）と底の真珠層の板、その上の大きな真珠
        Box('saddle', 'body', [-2.5, 7.0, -2.4], [2.5, 7.8, 2.6], 'nc', art={'up': (SHELL_UP, P, '')}),
        Box('valve_l', 'body', [2.0, 7.0, -2.6], [2.6, 10.0, 2.8], 'nc', rot=[0, 0, -52],  # 12/02 Blockbench: 殻を広く開いて真珠を見せる
            pivot=[2.2, 7.2, 0.0],
            art={'east': (VALVE_OUT, P, ''), 'west': (VALVE_IN, P, '')}),
        Box('pearl', 'body', [-1.3, 7.6, -1.1], [1.3, 10.4, 1.5], 'pl',
            art={f: (['GgG', 'ggg', 'GgG'], P, 'gG') for f in ('north', 'south', 'east', 'west')}),
        Box('pearl_band', 'body', [-1.6, 8.2, -1.4], [1.6, 9.8, 1.8], 'pl'),
        Box('pearl_f', 'body', [-0.6, 7.0, -4.0], [0.6, 8.0, -2.8], 'nc'),
        Box('pearl_b', 'body', [-0.6, 7.0, 3.0], [0.6, 8.0, 4.2], 'nc'),
        # 頭: 丸く平たい頭・白い口もと・黒い鼻・小さな耳・ひげ
        Box('skull', 'head', [-2.4, 4.8, -9.0], [2.4, 8.6, -4.6], 'fr',
            art={'north': (HEAD_N, P, ''), 'east': (HEAD_E, P, ''), 'west': ([ln[::-1] for ln in HEAD_E], P, ''),
                 'up': (['CCCCC', 'ccccc', 'cFfFc', 'fffff'], P, '')}),
        Box('brow', 'head', [-2.0, 8.4, -8.4], [2.0, 9.0, -5.2], 'fr'),
        Box('cheek_l', 'head', [2.2, 5.0, -8.6], [2.9, 7.4, -5.6], 'cr'),
        Box('muzzle', 'head', [-1.6, 4.9, -10.4], [1.6, 6.5, -8.6], 'cr', art={'north': (MUZZLE_N, P, ''), 'up': (['ckc', 'CCC'], P, '')}),
        Box('chin', 'head', [-1.2, 4.6, -9.8], [1.2, 5.0, -7.4], 'cr'),
        Box('ear_l', 'head', [1.6, 8.4, -6.4], [2.6, 9.4, -5.4], 'fr', art={'north': (['F'], P, ''), 'east': (['d'], P, '')}),
        Box('whisk_l', 'head', [1.6, 5.6, -10.0], [3.6, 6.4, -10.0], 'cl', rim=False, rot=[0, -25, 0], pivot=[1.6, 6.0, -10.0],
            art={'north': (WHISK, P, ''), 'south': (WHISK[::-1], P, '')}),
        # 尾: 太い根もと → 平たく広い舵
        Box('tail_root', 'tail', [-1.6, 3.0, 4.8], [1.6, 5.8, 9.0], 'fr', rot=[-6, 0, 0], pivot=[0, 4.4, 5.8],
            art={'up': (['fdf', 'fdf', 'fdf', 'fdf'], P, '')}),
        Box('rudder', 'tail2', [-2.6, 3.0, 8.4], [2.6, 4.0, 12.6], 'fr', rot=[-4, 0, 0], pivot=[0, 3.6, 8.4],
            art={'up': (TAIL2_UP, P, '')}),
        Box('rudder_tip', 'tail2', [-1.8, 3.1, 12.4], [1.8, 3.9, 13.6], 'dk', rot=[-4, 0, 0], pivot=[0, 3.6, 8.4]),
        # 前足（左 = +X。右は鏡）: 短い腕と黒い爪の手
        Box('arm_fl', 'leg_fl', [1.3, 1.8, -4.4], [2.7, 4.6, -2.8], 'fr'),
        Box('paw_fl', 'leg_fl_lo', [1.2, 0.0, -5.4], [2.8, 2.2, -3.0], 'fr',
            art={'north': (['ff', 'kk'], P, ''), 'up': (['kk', 'ff'], P, '')}),
        # 後ろ足: 太い腿と、大きな平たい水かき
        Box('thigh_bl', 'leg_bl', [1.6, 1.8, 2.6], [3.2, 4.4, 4.8], 'fr'),
        Box('ankle_bl', 'leg_bl_lo', [1.5, 0.6, 2.8], [2.9, 2.2, 4.4], 'fr'),
        Box('web_bl', 'leg_bl_lo', [1.2, 0.0, 1.6], [3.2, 0.8, 5.8], 'dk', art={'up': (WEB_UP, P, '')}),
    ]
    by = {x.name: x for x in b}
    pairs = {'valve_l': ('valve_r', 'body'), 'cheek_l': ('cheek_r', 'head'), 'ear_l': ('ear_r', 'head'),
             'whisk_l': ('whisk_r', 'head'),
             'arm_fl': ('arm_fr', 'leg_fr'), 'paw_fl': ('paw_fr', 'leg_fr_lo'),
             'thigh_bl': ('thigh_br', 'leg_br'), 'ankle_bl': ('ankle_br', 'leg_br_lo'), 'web_bl': ('web_br', 'leg_br_lo')}
    for src, (nm, bone) in pairs.items():
        b.append(mirror(by[src], nm, bone))
    return b


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    r = build(otter(), MATS, BONES, out / 'pearl_otter_F.geo.json', out / 'pearl_otter_F.png', 1,
              'geometry.pearl_otter_lowpoly', glow_png=out / 'pearl_otter_glow.png')
    print(r)
