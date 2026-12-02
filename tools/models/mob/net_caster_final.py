# -*- coding: utf-8 -*-
"""網打ち（net_caster）の箱の模型（12/02、手順 1 の設計ファイル）。
  python -I tools/models/mob/net_caster_final.py <出力フォルダ>
灯の島の敵（doc 50 の 4.2.2）。前の浜の漁師の抜け殻。濡れた網を肩に掛け、頭上で振り回して前の扇へ投げる。前は -Z、左は -X、1 単位 = 1 画素。骨は今の geo のまま。
形: まっすぐ立つ痩せた人の殻（ひび割れた流木色の肌・落ちくぼんだ目の穴）・頭に巻いた手拭いと後ろの結び目・袖なしの濡れた半纏・膝までまくった股引と草鞋・
胸の前に掛けた大きな網（肩から肩への太い巻き・下へ垂れる網の目・裾の錘の列・浮きの玉）。霧の漁り火（腰から下が霧・竿と灯）とは、足で立つ太い網の塊で分ける。
色: 肌は白茶けた流木の灰 / 半纏と股引は濡れた深い藍緑 / 手拭いは褪せた生成り / 網は麻の黄土 / 浮きは緑の硝子・錘は黒い鉛。
光る所は網の真ん中の大きな浮き玉（中に灯の島の光が残る淡い金）だけ。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror, build, darken  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/net_caster_lowpoly.geo.json'

MATS = {
    'sk': {'ramp': ['#3e3a33', '#4f4a41', '#615b50', '#746c5f', '#867e6f', '#988f7f', '#aaa190', '#bcb3a2'], 'pat': 'plain', 'noise': 0.25},  # 12/02 手順 2: まだらを弱めた
    'cf': {'ramp': ['#141d1e', '#1a2526', '#202e2f', '#273838', '#2e4242', '#364c4b', '#3f5755', '#49625f'], 'pat': 'cloth', 'noise': 0.3},
    'tw': {'ramp': ['#5e5848', '#716a58', '#847c68', '#968e79', '#a79f89', '#b7af99', '#c6bea8', '#d3ccb7'], 'pat': 'cloth', 'noise': 0.2},
    'rp': {'ramp': ['#4a3d25', '#5a4b2e', '#6b5a37', '#7d6b42', '#8f7c4e', '#a08d5b', '#b09d69', '#bfad78'], 'pat': 'plain', 'noise': 0.1},
    'st': {'ramp': ['#2a2418', '#332c1d', '#3d3523', '#473e29', '#52482f', '#5d5236', '#685c3d', '#736745'], 'pat': 'wood', 'noise': 0.4},
    'gs': {'ramp': ['#1e3320', '#254027', '#2d4d2f', '#355a37', '#3f6840', '#4a774a', '#568655', '#649561'], 'pat': 'plain', 'noise': 0.2},
    'pb': {'ramp': ['#121316', '#17191c', '#1c1e22', '#212429', '#272a30', '#2d3037', '#33373e', '#3a3e46'], 'pat': 'metal', 'noise': 0.2},
    'gl': {'ramp': ['#c99a3c', '#d6aa4c', '#e2ba5e', '#ecc972', '#f4d788', '#f9e3a0', '#fdeeba', '#fff7d6'], 'pat': 'plain', 'noise': 0.2, 'glow': True},
    'dk': {'ramp': ['#060708', '#0b0c0e', '#101215', '#16181c', '#1c1f24', '#22262c', '#292d34', '#30353d'], 'pat': 'plain', 'noise': 0.2},
    'cl': {'ramp': ['#000000'] * 8, 'pat': 'clear'},
}

P = {
    'k': '#08090b', 'K': '#1a1d22', 'c': '#3a352e', 'C': '#5a5447', 'h': '#c6bea8',
    'n': '#8f7c4e', 'N': '#bfad78', 'm': '#5a4b2e',
    'w': '#1a2526', 'W': '#4f6a66', 'q': '#2e4242',
}

# 顔（北の面、6 x 6）: 手拭いの下に落ちくぼんだ目の穴と頬のひび、細い口の裂け目
FACE = [
    'cCCCCc',
    '.k..k.',
    '.K..K.',
    '..cc..',
    '.c..c.',
    '..kk..',
]
# 垂れる網（前、12 x 10）: 上は巻きの下で細く絞られ、下へ広がる。菱の網の目と、裾の太い縄
def mesh(w, rows, x0=0):
    """6 画素ごとの菱の網目（12/02 手順 2: 2 画素ごとの細かい目は遠目に市松のざらつきに見えた）。交わりは結び目 N"""
    out = []
    for y in range(rows):
        ln = ''
        for x in range(x0, x0 + w):
            a, b = (x - y) % 6 == 0, (x + y) % 6 == 0
            ln += 'N' if a and b else ('n' if a or b else '.')
        out.append(ln)
    return out


# 垂れる網（前、12 x 10）: 上は巻きの下で細く絞られ、下へ広がる。菱の網の目と、裾の錘の列
NET = ['...NnnnnN...'] + mesh(12, 8) + ['mNmNmNmNmNmN']
# 網の脇（4 x 10、東西の面。左が前）: 前の網から体へ回り込む
NET_SIDE = mesh(4, 9, 12) + ['mNmN']


def caster(stage=0):
    """stage 0〜2 = 形 1 元・2 歪み・3 崩れ（doc 36 §4.2）。歪み: 暗く、胸と頬に光る割れ目、錘が 2 つ欠ける。崩れ: さらに暗く、割れ目が増え、網の右下が破れて錘と浮きが欠ける（12/02 手順 2）"""
    b = [
        # 脚（左。右は鏡）: 骨ばった脛・まくった股引・草鞋
        Box('shin_l', 'leg_l', [-2.6, 0.6, -1.1], [-0.5, 7.4, 1.0], 'sk',
            decals={'north': [(1, 2, 'sk', 1), (1, 3, 'sk', 1)]}),
        Box('trouser_l', 'leg_l', [-3.0, 7.0, -1.6], [-0.1, 13.4, 1.5], 'cf'),
        Box('cuff_l', 'leg_l', [-3.2, 6.6, -1.8], [0.1, 8.0, 1.7], 'cf', rim=True),
        Box('sandal_l', 'leg_l', [-2.9, 0.0, -2.2], [-0.3, 0.8, 1.3], 'st'),
        # 胴: 腰・袖なしの半纏・縄の帯・襟
        Box('hips', 'body', [-3.3, 11.8, -1.9], [3.3, 15.2, 1.9], 'cf'),
        Box('torso', 'body', [-3.6, 14.6, -2.1], [3.6, 23.6, 2.1], 'cf'),
        Box('chest_skin', 'body', [-1.4, 17.4, -2.3], [1.4, 23.4, -2.0], 'sk',
            decals={'north': [(1, 1, 'sk', 1), (1, 3, 'sk', 1), (0, 2, 'sk', 2), (2, 2, 'sk', 2)]}),
        Box('collar_l', 'body', [-2.6, 17.0, -2.6], [-1.2, 23.8, -1.9], 'tw'),
        Box('sash', 'body', [-3.8, 14.4, -2.3], [3.8, 15.8, 2.3], 'rp'),
        Box('sash_knot', 'body', [1.2, 12.6, -2.8], [2.6, 15.6, -2.2], 'rp'),
        Box('hem_back', 'body', [-3.7, 11.0, 1.4], [3.7, 15.0, 2.4], 'cf'),
        # 頭: 首・頭・手拭い・後ろの結び目・はみ出した髪
        Box('neck', 'head', [-1.0, 23.0, -1.8], [1.0, 25.4, 0.4], 'sk'),
        Box('skull', 'head', [-3.0, 24.6, -4.0], [3.0, 30.6, 2.0], 'sk'),
        Box('wrap', 'head', [-3.3, 28.4, -4.3], [3.3, 30.2, 2.3], 'tw'),
        Box('wrap_knot', 'head', [-1.0, 28.0, 2.1], [1.0, 29.8, 3.1], 'tw'),
        Box('wrap_tail_l', 'head', [-1.4, 25.4, 2.4], [-0.4, 28.4, 2.9], 'tw', rot=[-14, 0, -12], pivot=[-0.6, 28.2, 2.6]),
        Box('hair', 'head', [-2.8, 30.2, -3.6], [2.8, 31.2, 1.6], 'dk'),
        Box('hair_back', 'head', [-3.1, 25.4, 1.95], [3.1, 28.6, 2.35], 'dk'),  # 12/02 手順 2: 後ろの明るい肌に結び目が乗って顔に見えたので後ろ髪で覆う
        # 腕（左。右は鏡）: 半纏の肩・むき出しの腕・手首の布・手
        Box('shoulder_l', 'arm_l', [-6.0, 20.4, -1.7], [-3.2, 23.8, 1.7], 'cf'),
        Box('upper_l', 'arm_l', [-5.6, 15.6, -1.1], [-3.4, 21.0, 1.1], 'sk'),
        Box('wrist_l', 'arm_l', [-5.8, 14.6, -1.3], [-3.2, 16.0, 1.3], 'tw'),
        Box('hand_l', 'arm_l', [-5.5, 12.8, -1.0], [-3.5, 14.8, 1.0], 'sk'),
        # 網（胸の前。骨 net、支点 (0, 22, -2.5)）: 肩から肩への太い巻き・垂れる網二枚・裾の錘・浮き玉
        Box('coil', 'net', [-4.6, 20.8, -4.4], [4.6, 23.0, -2.0], 'rp'),
        Box('coil_over', 'net', [-4.8, 22.6, -2.4], [4.8, 24.4, 2.6], 'rp'),
        Box('coil_back', 'net', [-4.4, 19.6, 2.2], [4.4, 24.0, 3.2], 'rp'),
        Box('net_front', 'net', [-6.0, 11.4, -5.6], [6.0, 21.4, -5.6], 'cl', rim=False, rot=[-8, 0, 0], pivot=[0, 21.4, -4.0],
            art={'north': (NET, P, ''), 'south': (NET, P, '')}),
        Box('net_side_l', 'net', [-5.6, 11.4, -5.8], [-5.6, 21.4, -1.8], 'cl', rim=False, rot=[0, 0, -6], pivot=[-4.4, 21.4, -3.0],
            art={'west': (NET_SIDE, P, ''), 'east': ([ln[::-1] for ln in NET_SIDE], P, '')}),
        Box('float_big', 'net', [-1.4, 13.4, -7.6], [1.4, 16.2, -4.8], 'gl'),
        Box('float_band', 'net', [-1.6, 14.5, -7.8], [1.6, 15.1, -4.6], 'rp'),
        Box('float_l', 'net', [-4.6, 15.4, -7.2], [-3.0, 17.0, -5.6], 'gs'),
    ]
    # 裾の錘（黒い鉛）を網の下の縁に並べる
    for i, x in enumerate((-5.8, -3.2, -0.6, 2.0, 4.6)):
        b.append(Box(f'sinker_{i}', 'net', [x, 10.4, -7.4], [x + 1.2, 11.8, -6.4], 'pb'))
    if stage >= 1:
        b = [x for x in b if x.name not in ('sinker_1', 'sinker_4')]
    if stage >= 2:
        b = [x for x in b if x.name not in ('sinker_3', 'sinker_5', 'float_l')]
    by = {x.name: x for x in b}
    if stage >= 2:
        by['net_front'].art = {f: ([ln if i < 5 else ln[:6] + '.' * 6 for i, ln in enumerate(lines)], pal, gl)
                               for f, (lines, pal, gl) in by['net_front'].art.items()}
    by['skull'].art = {'north': (FACE, P, ''),
                       'east': (['......', '......', '..C...', '...C..', '......', '......'], P, ''),
                       'west': (['......', '......', '...C..', '..C...', '......', '......'], P, '')}
    # 手拭いの縞・半纏の濡れた筋と縫い目・股引のまくった縁
    by['wrap'].tiles = [(('north', 'south', 'east', 'west'), ['h'], P, '', 0), (('north', 'south', 'east', 'west'), ['wh'], P, '', 1)]
    by['torso'].tiles = [(('north', 'south', 'east', 'west'), ['q..w.'], P, '', 3), (('north', 'south', 'east', 'west'), ['..w..q'], P, '', 6),
                         (('north', 'south', 'east', 'west'), ['W'], P, '', -1)]
    by['shoulder_l'].tiles = [(('north', 'south', 'east', 'west'), ['wq'], P, '', -1)]
    by['cuff_l'].tiles = [(('north', 'south', 'east', 'west'), ['W'], P, '', 0)]
    by['coil'].tiles = [(('north', 'south', 'up', 'down'), ['Nnnm', 'mNnn', 'nmNn', 'nnmN'], P, '', 0)]  # 12/02 Blockbench で見て: 市松はざらつくので縄のよりの斜めの筋に
    if stage >= 1:
        by['torso'].decals = {'north': [(x, y, 'gl', 2) for x, y in ((2, 1), (3, 2), (3, 3), (4, 4))]}
        by['skull'].decals = {'east': [(2, 3, 'gl', 3), (3, 4, 'gl', 3)], 'west': [(3, 3, 'gl', 3), (2, 4, 'gl', 3)]}
    if stage >= 2:
        by['torso'].decals['north'] += [(5, 5, 'gl', 2), (5, 6, 'gl', 2), (1, 6, 'gl', 2), (1, 7, 'gl', 2)]
        by['torso'].decals['south'] = [(x, y, 'gl', 2) for x, y in ((4, 2), (3, 3), (3, 4), (2, 5))]
    by['coil_over'].tiles = [(('up', 'down', 'east', 'west'), ['NnNm', 'mNnN'], P, '', 0)]
    by['sash'].tiles = [(('north', 'south', 'east', 'west'), ['nN'], P, '', 0)]
    by['float_big'].decals = {f: [(0, 0, 'gl', 7), (1, 0, 'gl', 7), (0, 1, 'gl', 7)] for f in ('north', 'south', 'east', 'west')}
    # 抜け殻の肌のひび（腕と脛。鏡で両側へ）
    crack = [(1, 1, 'dk', 3), (1, 2, 'dk', 2), (0, 3, 'dk', 3), (1, 4, 'sk', 7)]
    by['upper_l'].decals = {'north': crack, 'west': [(1, 2, 'dk', 3), (2, 3, 'dk', 2), (1, 4, 'sk', 7)], 'south': crack}
    by['shin_l'].decals = {'north': [(1, 2, 'dk', 3), (0, 3, 'dk', 2), (1, 5, 'sk', 7)], 'west': [(1, 1, 'dk', 3), (1, 2, 'dk', 3)]}
    for src, nm, bone in (('shin_l', 'shin_r', 'leg_r'), ('trouser_l', 'trouser_r', 'leg_r'), ('cuff_l', 'cuff_r', 'leg_r'),
                          ('sandal_l', 'sandal_r', 'leg_r'), ('collar_l', 'collar_r', 'body'), ('wrap_tail_l', 'wrap_tail_r', 'head'),
                          ('shoulder_l', 'shoulder_r', 'arm_r'), ('upper_l', 'upper_r', 'arm_r'), ('wrist_l', 'wrist_r', 'arm_r'),
                          ('hand_l', 'hand_r', 'arm_r'), ('net_side_l', 'net_side_r', 'net'), ('float_l', 'float_r', 'net')):
        if src in by:
            b.append(mirror(by[src], nm, bone))
    return b


if __name__ == '__main__':
    P0 = dict(P)
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    for st, sfx in ((0, ''), (1, '_s1'), (2, '_s2')):
        mats, pal = darken(MATS, P0, (1.0, 0.82, 0.66)[st])
        P.clear(); P.update(pal)
        r = build(caster(st), mats, BONES, out / f'net_caster{sfx}_F.geo.json', out / f'net_caster{sfx}_F.png', 1,
                  f'geometry.net_caster{sfx}_lowpoly', glow_png=out / f'net_caster{sfx}_glow.png')
        print(sfx or 'base', r)
