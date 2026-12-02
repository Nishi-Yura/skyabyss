# -*- coding: utf-8 -*-
"""霞鳥（mist_bird）の箱の模型（12/02、手順 1 の設計ファイル）。
  python -I tools/models/mob/mist_bird_final.py <出力フォルダ>
鐘の島の雲から生まれる白い鳥（doc 50 の 4.2.1）。上を回り、獲物の足もとへ急降下する。前は -Z、左は -X、1 単位 = 1 画素。骨は今の geo のまま。
形: 小さな丸い胴と頭・短い鉤の嘴・頭の後ろへ流れる雲の冠羽・胴の 3 倍ある細長い翼（前の縁に雲の房、後ろの縁は霞にほどける指羽）・
燕のように二つに割れた長い吹き流しの尾。遠目は「細い十字に長い二本の尾」。
色: 体は白（影は冷たい青灰）/ 嘴・脚・目の縁は鈍い金 / 雲の房は真っ白。
光る所は尾の吹き流しの先（急降下の軌跡に残る淡い金）だけ。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror, build, darken  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/mist_bird_lowpoly.geo.json'

MATS = {
    'wh': {'ramp': ['#6f7a90', '#8691a6', '#9ea8bb', '#b5bdcc', '#c9d0dc', '#dadfe8', '#e8ebf1', '#f6f7fa'], 'pat': 'plain', 'noise': 0.4},
    'cw': {'ramp': ['#a3adc0', '#b6bfcf', '#c8cfdb', '#d7dce6', '#e3e7ee', '#eef0f5', '#f7f8fb', '#ffffff'], 'pat': 'plain', 'noise': 0.3},
    'gd': {'ramp': ['#7a5a1e', '#8f6c26', '#a5802f', '#b9933a', '#cba646', '#dbb855', '#e8ca6a', '#f3dc88'], 'pat': 'metal', 'noise': 0.2},
    'dk': {'ramp': ['#141620', '#1b1e2a', '#232735', '#2b3040', '#343a4b', '#3e4456', '#484f62', '#535a6e'], 'pat': 'plain', 'noise': 0.2},
    'gl': {'ramp': ['#d9b860', '#e6c874', '#f0d78a', '#f7e3a2', '#fbedbb', '#fef4d0', '#fff9e3', '#fffdf4'], 'pat': 'plain', 'noise': 0.2, 'glow': True},
    'cl': {'ramp': ['#000000'] * 8, 'pat': 'clear'},
}

P = {
    'W': '#ffffff', 'w': '#e8ebf1', 'v': '#c9d0dc', 'u': '#9ea8bb', 'b': '#7d88a0', 'k': '#232735',
    'g': '#c29c48', 'G': '#e4c674', 'y': '#fff3cf', 'Y': '#fffbea',
}

# 翼の後ろの縁（左の翼の上の面、14 x 6。上が前の縁）: 指羽が先ほど長く、霞にほどける
WING_TRAIL = [
    'wwwwwwwwwwwwww',
    'vwvwvwwvwwvwwv',
    'v.vv.vv.vv.vu.',
    'u.u..vu..v..u.',
    '..u...u.....u.',
    '......u.......',
]
HAND = 18
# 光る割れ目（翼の上の面の画素。左の翼。段 2 から）
CRACK1 = [(1, 1), (2, 1), (3, 2), (4, 2), (5, 3)]
CRACK2 = [(1, 0), (2, 1), (2, 2), (3, 2), (4, 1), (5, 1)]


TRAIL_ARM = ['wwwwwww', 'vwvwvwv', 'uvuvuvu']
TRAIL_HAND = ['wwwwwwww', 'vwvwwvwv', 'v.vv.vv.', 'u..u..u.']
# 尾の扇（上の面、5 x 5。上が付け根）
TAIL_FAN = [
    'vwwwv',
    'uvwvu',
    'uvwvu',
    '.uvu.',
    '..u..',
]


def bird(stage=0):
    """stage 0〜2 = 形 1 元の姿・2 歪み・3 崩れ（<id>・_s1・_s2。doc 36 §4.2: 模様は暗く、割れ目と発光が増える）。
    色だけにせず形も変える: 歪みは風切り羽が 1 枚欠け、崩れは翼の先が割れて浮く欠片になる（12/02 手順 2）"""
    b = [
        # 胴: 丸い白い胴と、前の胸のふくらみ
        Box('torso', 'body', [-2.4, 6.2, -3.6], [2.4, 10.4, 3.6], 'wh',
            decals={'down': [(x, y, 'wh', 3) for x in range(5) for y in range(7) if (x + y) % 3 == 0]}),
        Box('chest', 'body', [-2.0, 5.6, -4.6], [2.0, 9.6, -2.6], 'cw'),
        Box('back_puff', 'body', [-1.8, 10.0, -2.4], [1.8, 11.0, 2.6], 'cw'),
        Box('foot_l', 'body', [-1.8, 5.2, -1.0], [-0.8, 6.4, 1.6], 'gd'),
        # 頭: 丸い頭・鉤の嘴・目・後ろへ流れる雲の冠羽
        Box('skull', 'head', [-1.8, 8.2, -7.6], [1.8, 11.8, -3.8], 'wh',
            decals={'west': [(1, 1, 'gd', 6), (1, 2, 'dk', 0), (2, 1, 'gd', 4), (2, 2, 'gd', 4)],
                    'east': [(2, 1, 'gd', 6), (2, 2, 'dk', 0), (1, 1, 'gd', 4), (1, 2, 'gd', 4)]}),
        Box('beak', 'head', [-0.7, 9.0, -9.6], [0.7, 10.4, -7.4], 'gd'),
        Box('beak_hook', 'head', [-0.5, 8.4, -10.2], [0.5, 9.4, -9.2], 'gd'),
        Box('crest', 'head', [0, 10.4, -5.4], [0, 14.4, 0.6], 'cl', rim=False,
            art={'east': (['..W...', '.wWW..', 'vwwWW.', '.vvwwW'], P, ''),
                 'west': (['...W..', '..WWw.', '.WWwwv', 'Wwwvv.'], P, '')}),
        # 尾: 付け根と、二つに割れた吹き流し（先が光る）
        Box('tail_root', 'tail', [-1.5, 7.6, 2.8], [1.5, 9.2, 6.0], 'wh'),
        Box('tail_fan', 'tail', [-2.4, 8.4, 5.6], [2.4, 8.4, 10.6], 'cl', rim=False,
            art={'up': (TAIL_FAN, P, ''), 'down': (TAIL_FAN, P, '')}),
        Box('streamer_l', 'tail', [-1.6, 8.0, 5.0], [-0.9, 8.6, 15.6], 'wh', rot=[0, -9, 0], pivot=[-1.2, 8.3, 5.0]),
        Box('streamer_tip_l', 'tail', [-1.6, 8.0, 15.4], [-0.9, 8.6, 17.6], 'gl', rot=[0, -9, 0], pivot=[-1.2, 8.3, 5.0]),
        # 左の翼（右は鏡）: 腕・手・前の縁の雲の房・後ろの縁の指羽
        Box('wing_arm_l', 'wing_l', [-8.6, 9.0, -1.2], [-1.0, 10.4, 3.2], 'wh', rot=[0, -6, 0], pivot=[-1.6, 9.7, 1.0]),
        Box('trail_arm_l', 'wing_l', [-8.4, 9.6, 3.0], [-2.0, 9.6, 6.0], 'cl', rim=False, rot=[0, -6, 0], pivot=[-1.6, 9.7, 1.0],
            art={'up': (TRAIL_ARM, P, ''), 'down': ([ln[::-1] for ln in TRAIL_ARM], P, '')}),
        Box('puff_a_l', 'wing_l', [-7.4, 9.3, -2.2], [-2.4, 10.9, -0.8], 'cw', rot=[0, -6, 0], pivot=[-1.6, 9.7, 1.0]),
        Box('puff_a2_l', 'wing_l', [-5.6, 10.4, -1.8], [-3.0, 11.4, 0.6], 'cw', rot=[0, -6, 0], pivot=[-1.6, 9.7, 1.0]),
        Box('wing_hand_l', 'wing_l', [-15.6, 9.3, -0.4], [-8.0, 10.1, 2.8], 'wh', rot=[0, HAND, 0], pivot=[-8.4, 9.7, 0.0]),
        Box('puff_b_l', 'wing_l', [-12.8, 9.4, -1.4], [-8.4, 10.6, -0.2], 'cw', rot=[0, HAND, 0], pivot=[-8.4, 9.7, 0.0]),
        Box('trail_hand_l', 'wing_l', [-15.6, 9.6, 2.6], [-8.2, 9.6, 6.6], 'cl', rim=False, rot=[0, HAND, 0], pivot=[-8.4, 9.7, 0.0],
            art={'up': (TRAIL_HAND, P, ''), 'down': ([ln[::-1] for ln in TRAIL_HAND], P, '')}),
        Box('prim_a_l', 'wing_l', [-21.0, 9.5, -0.2], [-15.0, 9.9, 0.8], 'cw', rot=[0, HAND + 6, 0], pivot=[-8.4, 9.7, 0.0]),
        Box('prim_b_l', 'wing_l', [-20.0, 9.5, 0.9], [-15.0, 9.9, 1.8], 'wh', rot=[0, HAND + 14, 0], pivot=[-8.4, 9.7, 0.0]),
        Box('prim_c_l', 'wing_l', [-18.6, 9.5, 1.9], [-15.0, 9.9, 2.7], 'wh', rot=[0, HAND + 22, 0], pivot=[-8.4, 9.7, 0.0]),
    ]
    if stage >= 1:
        b = [x for x in b if x.name != 'prim_c_l']          # 歪み: いちばん後ろの風切り羽が欠ける
    if stage >= 2:
        b = [x for x in b if x.name not in ('prim_b_l',)]   # 崩れ: もう 1 枚欠け、残りは割れて浮く
        b += [Box('shard_a_l', 'wing_l', [-24.0, 9.4, -0.4], [-21.6, 10.0, 0.8], 'wh', rot=[0, HAND + 10, 24], pivot=[-8.4, 9.7, 0.0]),  # 12/02 Blockbench: 欠片をもっと傾けた
              Box('shard_b_l', 'wing_l', [-21.0, 10.4, 1.4], [-19.2, 10.9, 2.4], 'cw', rot=[0, HAND + 18, -10], pivot=[-8.4, 9.7, 0.0])]
    by = {x.name: x for x in b}
    # 羽の段の線（上と下の面。雲の鱗のような波の縁）
    by['wing_arm_l'].tiles = [(('up', 'down'), ['wv', 'vu'], P, '', -2)]
    by['wing_hand_l'].tiles = [(('up', 'down'), ['wwv', 'vvu'], P, '', -2)]
    by['torso'].tiles = [(('up',), ['wWv', 'vvu'], P, '', 2), (('up',), ['Wwv', 'uvv'], P, '', 5)]
    by['tail_root'].tiles = [(('up',), ['wv'], P, '', -1)]
    if stage >= 1:
        by['wing_arm_l'].decals = {'up': [(x, y, 'gl', 2) for x, y in CRACK1]}
        by['torso'].decals.setdefault('up', []).extend([(2, 1, 'gl', 3), (2, 2, 'gl', 3), (3, 3, 'gl', 3)])
    if stage >= 2:
        by['wing_hand_l'].decals = {'up': [(x, y, 'gl', 2) for x, y in CRACK2]}
        by['torso'].decals.setdefault('up', []).extend([(1, 4, 'gl', 3), (1, 5, 'gl', 3)])
    for src, nm, bone in (('shard_a_l', 'shard_a_r', 'wing_r'), ('shard_b_l', 'shard_b_r', 'wing_r'),
                          ('foot_l', 'foot_r', 'body'), ('streamer_l', 'streamer_r', 'tail'), ('streamer_tip_l', 'streamer_tip_r', 'tail'), ('wing_arm_l', 'wing_arm_r', 'wing_r'), ('wing_hand_l', 'wing_hand_r', 'wing_r'),
                          ('puff_a_l', 'puff_a_r', 'wing_r'), ('puff_b_l', 'puff_b_r', 'wing_r'), ('puff_a2_l', 'puff_a2_r', 'wing_r'),
                          ('trail_arm_l', 'trail_arm_r', 'wing_r'), ('trail_hand_l', 'trail_hand_r', 'wing_r'),
                          ('prim_a_l', 'prim_a_r', 'wing_r'), ('prim_b_l', 'prim_b_r', 'wing_r'), ('prim_c_l', 'prim_c_r', 'wing_r')):
        if src in by:
            b.append(mirror(by[src], nm, bone))
    return b


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    for st, sfx in ((0, ''), (1, '_s1'), (2, '_s2')):
        mats, pal = darken(MATS, P, (1.0, 0.82, 0.66)[st])
        P.clear(); P.update(pal)
        r = build(bird(st), mats, BONES, out / f'mist_bird{sfx}_F.geo.json', out / f'mist_bird{sfx}_F.png', 1,
                  f'geometry.mist_bird{sfx}_lowpoly', glow_png=out / f'mist_bird{sfx}_glow.png')
        print(sfx or 'base', r)
