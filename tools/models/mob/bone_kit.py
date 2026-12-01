# -*- coding: utf-8 -*-
"""骸の兵（骸の歩兵・弓兵・旗手）に共通の体（12/02）。箱は geo の座標で 1 つずつ。前は -Z、左は +X。
昔の王国の兵の骸。骨は黄ばんだ象牙、鎧は錆びた鉄、布は色あせた藍に金の印（三体とも同じ軍の色）。
目の穴の奥に青白い小さな火（光る。迷い灯と同じ「死者の火」の色）。
体は人の骨組み: 細い骨の手足・膝と肘の節・骨盤・背骨・あばら。三体は兜・鎧・持ち物で形を分ける。
s は骨の座標の倍率（旗手は 1.15）。
"""
from mobkit import Box, mirror

MATS = {
    'bn': {'ramp': ['#4a4232', '#5f5640', '#756b50', '#8a8061', '#9e9573', '#b1a886', '#c2ba99', '#d1caab'], 'pat': 'plain', 'noise': 0.9},
    'ir': {'ramp': ['#20160f', '#2e1f14', '#3d2a1a', '#4d3621', '#5d4229', '#6d4f33', '#7c5d3e', '#8b6b4a'], 'pat': 'stone', 'noise': 0.8},
    'st': {'ramp': ['#1d1e20', '#26282b', '#303337', '#3b3f44', '#474c52', '#545a61', '#636970', '#737980'], 'pat': 'metal', 'noise': 0.7},
    'ml': {'ramp': ['#22201c', '#2d2a25', '#38342e', '#443f37', '#504a41', '#5c554b', '#686056', '#746b60'], 'pat': 'plain', 'noise': 0.4},
    'tb': {'ramp': ['#16192a', '#1d2136', '#252a43', '#2e3450', '#383f5d', '#434a69', '#4f5675', '#5b6280'], 'pat': 'cloth'},
    'lt': {'ramp': ['#180f0a', '#23160e', '#2f1e13', '#3c2719', '#4a301f', '#593a26', '#69452d', '#7a5136'], 'pat': 'leather'},
    'wd': {'ramp': ['#22160c', '#301f11', '#3f2917', '#4e341e', '#5e4026', '#6f4d2f', '#815b38', '#936a43'], 'pat': 'wood'},
    'gd': {'ramp': ['#4a3a14', '#5e4a1a', '#735b21', '#886c29', '#9c7e33', '#ae8f3f', '#bea04d', '#ccb05c'], 'pat': 'metal', 'noise': 0.4},
    'gl': {'ramp': ['#6fb6e8', '#8ac8f0', '#a6d8f6', '#c4e8fc'] + ['#e6f6ff'] * 4, 'pat': 'plain', 'noise': 0, 'glow': True},
    'cl': {'ramp': ['#000000'] * 8, 'pat': 'clear'},
}

P = {
    'k': '#0a0908', 'K': '#1a1612', 'g': '#c4e8fc', 'G': '#e6f6ff',
    'b': '#756b50', 'B': '#b1a886', 'w': '#d1caab',
    'r': '#3d2a1a', 'R': '#6d4f33', 'o': '#8a4a22', 'O': '#a45c2a',  # 錆と錆の筋
    'm': '#2d2a25', 'M': '#504a41',
    't': '#252a43', 'T': '#434a69', 'y': '#9c7e33', 'Y': '#ccb05c',
    'l': '#2f1e13', 'L': '#593a26', 'd': '#3f2917', 'D': '#6f4d2f',
}

# 頭骨の前（7×7）: 深い目の穴の奥に青白い火・鼻の穴・歯
SKULL_FACE = ['.......', '.......', '.......', '.kk.kk.', '.kg.gk.', '...K...', '.k.k.k.']
SKULL_GLOW = 'g'
# あばら（前の面）: 暗い隙間の横線
RIBS = ['.......', 'kk...kk', '.......', 'kkk.kkk', '.......']


def S(v, s):
    return [round(x * s, 3) for x in v]


def body(s=1.0, ribs=True):
    """骨の体（脚・骨盤・背骨・あばら・腕・手・頭骨・下あご）"""
    b = [
        # 脚: 大腿・膝・脛・足
        Box('femur_l', 'leg_l', S([1.3, 6.2, -0.8], s), S([2.9, 11.4, 0.8], s), 'bn'),
        Box('knee_l', 'leg_l', S([1.0, 5.2, -1.1], s), S([3.2, 6.6, 1.0], s), 'bn'),
        Box('tibia_l', 'leg_l', S([1.35, 1.2, -0.75], s), S([2.85, 5.4, 0.75], s), 'bn'),
        Box('foot_l', 'leg_l', S([0.9, 0, -2.6], s), S([3.3, 1.3, 1.0], s), 'bn', art={'up': (['.k.k', 'bbbb', 'BBBB', 'BBBB'], P, '')}),
        # 骨盤・背骨
        Box('pelvis', 'body', S([-3.2, 10.4, -1.5], s), S([3.2, 12.8, 1.5], s), 'bn',
            art={'north': (['bBBBBb', 'bk..kb', 'Bk..kB'], P, '')}),
        Box('spine', 'body', S([-0.8, 12.8, -0.2], s), S([0.8, 16.0, 1.4], s), 'bn', art={'north': (['k', 'b', 'k'], P, '')}),
        # 腕: 上腕・肘・前腕・手
        Box('humerus_l', 'left_arm', S([4.8, 17.0, -0.8], s), S([6.4, 22.6, 0.8], s), 'bn'),
        Box('elbow_l', 'left_arm', S([4.6, 15.9, -1.0], s), S([6.6, 17.3, 1.0], s), 'bn'),
        Box('radius_l', 'left_forearm', S([4.95, 11.2, -0.75], s), S([6.45, 16.2, 0.75], s), 'bn'),
        Box('hand_l', 'left_forearm', S([4.7, 9.4, -1.2], s), S([6.7, 11.4, 1.2], s), 'bn',
            art={'north': (['bb', 'kk'], P, ''), 'south': (['bb', 'kk'], P, '')}),
        # 頭骨と下あご
        Box('skull', 'head', S([-3.5, 25.0, -3.5], s), S([3.5, 31.6, 3.5], s), 'bn', art={'north': (SKULL_FACE, P, SKULL_GLOW)}),
        Box('jaw', 'head', S([-2.8, 23.6, -3.7], s), S([2.8, 25.2, 1.4], s), 'bn', art={'north': (['wkwkwk'[:6], 'bbbbbb'[:6]], P, '')}),
        Box('neck', 'body', S([-0.9, 22.8, -0.4], s), S([0.9, 25.0, 1.2], s), 'bn'),
    ]
    if ribs:
        b.append(Box('ribs', 'body', S([-3.4, 15.4, -1.9], s), S([3.4, 20.4, 1.9], s), 'bn',
                     art={'north': (RIBS, P, ''), 'east': (['....', 'kk..', '....', 'kk..', '....'], P, ''),
                          'west': (['....', '..kk', '....', '..kk', '....'], P, '')}))
    pairs = {'femur_l': 'leg_r', 'knee_l': 'leg_r', 'tibia_l': 'leg_r', 'foot_l': 'leg_r',
             'humerus_l': 'right_arm', 'elbow_l': 'right_arm', 'radius_l': 'right_forearm', 'hand_l': 'right_forearm'}
    by = {x.name: x for x in b}
    for n, bone in pairs.items():
        b.append(mirror(by[n], n[:-2] + '_r', bone))
    return b


def rename_mirror(box, bone):
    return mirror(box, box.name[:-2] + '_r', bone)
