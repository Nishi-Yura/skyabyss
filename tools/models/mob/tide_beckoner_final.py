# -*- coding: utf-8 -*-
"""潮招き（tide_beckoner）の箱の模型（12/02、手順 1）。
  python -I tools/models/mob/tide_beckoner_final.py <出力フォルダ>
潮殻の中ボス。片方のはさみだけが大きな山のような蟹（体の幅 4 ブロック）。大鋏を振ると潮が呼ばれる（doc 08 の 5.2・11.4「A 瓦の大蟹」）。
前は +Z（root の骨が Y に 180 回っている。目の骨 z +20、大鋏は z +107 まで）。大鋏は -X の claw_big、動く指は claw_big_pincer。1 単位 = 1 画素。骨は今の geo のまま。
形: 三段に重なる瓦屋根の甲（寺の屋根のような段。軒は明るい縁、棟の両端に鬼瓦）・屋根の上に藤壺の群れ（左右に対）・
後ろに折れた帆柱と破れた帆（骨 sw_sail が揺れる）・体の 3/4 の長さの大鋏（掌は甲と同じ高さ、指は前へ長い）・細い小鋏・左右 3 本ずつの太い脚・
前の口の石の板と、高い柄の目 2 本。磯走り（低い 1 枚屋根の小蟹）・潮招きの大蟹（青緑・マッチ棒の目）と違い、影は「段の屋根と帆」。
色: 屋根瓦は暗い灰青（瓦の筋）/ 体と脚は赤茶 / 大鋏は錆びた赤、指は骨の白 / 藤壺は灰白 / 帆は日焼けた生成り。
光る所は大鋏の指先だけ（潮を呼ぶ所。淡い青緑、両面）。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror, mirror_lr, rod_fwd, rod_up, build  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/tide_beckoner_lowpoly.geo.json'

MATS = {
    'rf': {'ramp': ['#1e2230', '#262b3b', '#2f3547', '#394053', '#444c60', '#50596e', '#5d667c', '#6a748a'], 'pat': 'plain', 'noise': 0.4},
    'sh': {'ramp': ['#2c1410', '#3a1b14', '#482318', '#572c1d', '#663623', '#75412a', '#844d32', '#93593b'], 'pat': 'plain', 'noise': 0.3},
    'cl': {'ramp': ['#3a120c', '#4c1810', '#5f1f14', '#732719', '#87301e', '#9a3a24', '#ac462b', '#bd5334'], 'pat': 'plain', 'noise': 0.3},
    'bn': {'ramp': ['#6e6450', '#837861', '#988d74', '#aca288', '#bfb69c', '#d0c8b0', '#dfd8c3', '#ece7d5'], 'pat': 'plain', 'noise': 0.3},
    'bl': {'ramp': ['#7a6a52', '#8a7a60', '#9a8a6e', '#aa9a7d', '#b9a98c', '#c6b79b', '#d2c4aa', '#ddd0b8'], 'pat': 'plain', 'noise': 0.3},
    'bc': {'ramp': ['#55534c', '#67655d', '#79776e', '#8b8980', '#9d9b92', '#aeada4', '#bfbeb6', '#d0cfc8'], 'pat': 'plain', 'noise': 0.3},
    'st': {'ramp': ['#26292c', '#303437', '#3b3f42', '#464a4d', '#525659', '#5e6265', '#6a6e71', '#777b7e'], 'pat': 'plain', 'noise': 0.3},
    'cv': {'ramp': ['#6e6048', '#807157', '#928266', '#a49376', '#b4a486', '#c3b496', '#d0c2a6', '#dccfb5'], 'pat': 'plain', 'noise': 0.2},
    'wd': {'ramp': ['#2a1d14', '#35261a', '#402f21', '#4c3928', '#58432f', '#644d37', '#70583f', '#7c6348'], 'pat': 'plain', 'noise': 0.3},
    'dk': {'ramp': ['#0d0a09', '#14100e', '#1b1613', '#221c18', '#29221d', '#302822', '#372e27', '#3e342c'], 'pat': 'plain', 'noise': 0.3},
    'gl': {'ramp': ['#3fa79a', '#57bfb0', '#70d2c2', '#8ae2d2', '#a3eee0', '#bbf6ea', '#d2fbf2', '#e8fffa'], 'pat': 'plain', 'noise': 0.3, 'glow': True},
}

P = {
    'k': '#0d0a09', 'L': '#8a93a8', 'l': '#6a748a', 's': '#444c60', 'D': '#262b3b', 'd': '#2f3547',
    'w': '#ece7d5', 'W': '#bfb69c', 'b': '#d0cfc8', 'B': '#79776e',
    'r': '#9a3a24', 'R': '#5f1f14', 'o': '#c7643c', 'y': '#c6b79b', 'Y': '#d2c4aa',
    'e': '#bbf6ea', 'E': '#e8fffa', 'a': '#57bfb0',
    'c': '#a49376', 'C': '#6e6048', 'h': '#844d32', 'H': '#482318',
}

# 屋根の脇の瓦: 上に明るい軒、丸瓦の列（縦の明るい筋と暗い谷）
ROOF_SIDE = ['LLLL', 'lsDs', 'lsDs', 'lsDs', 'kkkk']
# 屋根の上の瓦の筋（前後に流れる縦の筋）
ROOF_UP = ['lsDs']


def roof(name, frm, to, mat='rf'):
    b = Box(name, 'body', frm, to, mat)
    h = int(round(to[1] - frm[1]))
    rows = (ROOF_SIDE[:1] + ROOF_SIDE[1:2] * max(1, h - 2) + ROOF_SIDE[-1:]) if h >= 3 else ROOF_SIDE[:h]
    b.tiles = [(('north', 'south', 'east', 'west'), rows, P, '', 0),
               (('up',), ROOF_UP * int(round(to[2] - frm[2])), P, '', 0)]
    return b


def barnacle(name, x, y, z, s=3.0):
    return Box(name, 'body', [x - s / 2, y - 0.6, z - s / 2], [x + s / 2, y + s * 0.7, z + s / 2], 'bc',
               art={'up': (['B' * int(round(s))] + ['Bk' + 'B' * max(0, int(round(s)) - 2)] + ['B' * int(round(s))] * 3, P, '')})


def beckoner():
    b = [
        # 体: 厚い赤茶の胴と生成りの腹
        # 12/02 清書: 胴は芯と 3 方向の箱（整数）で角を落とす（建物の四角い壁に見えないように）
        Box('torso', 'body', [-30, 14, -22], [30, 38, 24], 'sh'),
        Box('torso_x', 'body', [-34, 17, -18], [34, 35, 20], 'sh'),
        Box('torso_y', 'body', [-26, 11, -18], [26, 40, 20], 'sh'),
        Box('torso_z', 'body', [-26, 17, -25], [26, 35, 26], 'sh'),
        Box('side_plate_l', 'body', [33.0, 18.0, -18.0], [36.0, 34.0, 20.0], 'sh',
            art={'east': (['o' * 38] + ['.' * 38] * 3 + ['H' * 38, 'k' * 38] + ['.' * 38] * 4 + ['H' * 38, 'k' * 38] + ['.' * 38] * 3 + ['R' * 38], P, '')}),
        Box('belly', 'body', [-28.0, 11.0, -20.0], [28.0, 14.5, 22.0], 'bl'),
        # 屋根 一段目（いちばん広い軒）・二段目・三段目と棟
        roof('roof1', [-42.0, 37.0, -30.0], [42.0, 45.0, 32.0]),
        Box('wall2', 'body', [-30.0, 44.0, -19.0], [30.0, 52.0, 21.0], 'sh'),
        roof('roof2', [-35.0, 52.0, -23.0], [35.0, 57.0, 25.0]),
        Box('wall3', 'body', [-18.0, 56.0, -4.0], [18.0, 61.0, 14.0], 'sh'),
        roof('roof3', [-22.0, 61.0, -6.0], [22.0, 66.0, 16.0]),
        Box('ridge', 'body', [-24.0, 66.0, 3.0], [24.0, 69.0, 7.0], 'rf',
            art={'north': (['L' * 48, 's' * 48, 'k' * 48], P, ''), 'south': (['L' * 48, 's' * 48, 'k' * 48], P, '')}),
        # 鬼瓦（棟の両端。左。右は鏡）
        Box('onigawara_l', 'body', [23.0, 64.0, 1.5], [27.0, 72.0, 8.5], 'rf',
            art={'east': (['.LLLLL.', 'LsDDDsL', 'LDsLsDL', 'LDLkLDL', 'LDsLsDL', 'LsDDDsL', 'LsssssL', 'kkkkkkk'], P, '')}),
        # 前: 口の暗い窪みと、V に合わさる骨の口の板（左。右は鏡）・甲の前の縁（下に鋸の歯）・角の棘
        Box('mouth', 'body', [-12.0, 15.0, 24.0], [12.0, 31.0, 26.5], 'dk'),
        Box('mandible_l', 'body', [0.5, 16.0, 25.0], [10.5, 29.0, 28.0], 'sh', rot=[0, 16, 0], pivot=[0.5, 22.0, 27.0],
            art={'south': (['wwwwwwwwww', 'h........h'] + ['h..H..H..h'] * 9 + ['HHHHHHHHHH', 'kkkkkkkkkk'], P, '')}),
        Box('brow', 'body', [-30.0, 31.0, 25.0], [30.0, 40.0, 30.0], 'sh',
            art={'south': (['o' * 60] + ['.' * 60] * 5 + ['H' * 60, 'hk' * 30, 'k.' * 30], P, '')}),
        Box('horn_l', 'body', [28.0, 33.0, 26.0], [32.0, 37.0, 36.0], 'sh', rot=[0, 24, 0], pivot=[30.0, 35.0, 27.0]),
        # 帆柱（後ろ。折れた先）と、帆を吊る桁は帆の骨
        Box('mast', 'body', [-8.5, 54.0, -9.2], [-5.5, 80.0, -6.2], 'wd'),
        Box('mast_top', 'body', [-8.0, 79.0, -9.0], [-6.0, 84.0, -6.6], 'wd', rot=[0, 0, -38], pivot=[-7.0, 80.0, -7.8]),
        Box('yard', 'sw_sail', [-15.0, 71.0, -8.6], [19.0, 72.8, -6.6], 'wd'),
        Box('sail', 'sw_sail', [-13.0, 58.0, -7.6], [17.0, 71.0, -7.6], 'cv', rim=False,
            art={'north': (['cccccccccccccccccccccccccccccc', 'cCccccccccccccccccccccccccccCc', 'cccccccccccaaaaccccccccccccccc', 'ccccccccccaccccacccccccccccccc', 'cccccccccaccaacccacccccccccccc', 'ccccccccccccaccccaaccccccccccc', 'cccccccaaaacccccccaaaccccccccc', 'cccccccccccccccccccccccccccccc', 'cCccccccccccCcccccccccccCccccc', 'cccccccccccccccccccccccccccccc', 'c.ccCccc.cccc.cccCcc.ccc.ccc.', '..c..c....c..c....c..c..c..c.', '..c.......c.......c.....c....'], P, ''), 'south': (['cccccccccccccccccccccccccccccc', 'cCccccccccccccccccccccccccccCc', 'cccccccccccccccaaaaccccccccccc', 'ccccccccccccccaccccacccccccccc', 'ccccccccccccacccaaccaccccccccc', 'cccccccccccaaccccacccccccccccc', 'cccccccccaaacccccccaaaaccccccc', 'cccccccccccccccccccccccccccccc', 'cccccCcccccccccccCccccccccccCc', 'cccccccccccccccccccccccccccccc', '.ccc.ccc.ccCccc.cccc.cccCcc.c', '.c..c..c..c....c..c....c..c..', '....c.....c.......c.......c..'], P, '')}),
        # 目: 高い柄と玉（左。右は鏡）
        Box('stalk_l', 'eyes', [7.0, 28.0, 28.0], [11.0, 55.0, 32.0], 'sh'),
        Box('eyeball_l', 'eyes', [6.0, 54.0, 27.0], [12.0, 60.0, 33.0], 'dk',
            art={'south': (['kkkkkk', 'kkwwkk', 'kkwkkk', 'kkkkkk', 'kkkkkk', 'RRRRRR'], P, ''),
                 'east': (['kkkkkk', 'kkkwwk', 'kkkkwk', 'kkkkkk', 'kkkkkk', 'RRRRRR'], P, ''),
                 'west': (['kkkkkk', 'kwwkkk', 'kwkkkk', 'kkkkkk', 'kkkkkk', 'RRRRRR'], P, '')}),
        # 小鋏（+X）
        Box('sc_arm', 'claw_small', [20.0, 15.0, 4.0], [32.0, 25.0, 30.0], 'sh'),
        Box('sc_palm', 'claw_small', [25.0, 9.0, 28.0], [41.0, 27.0, 44.0], 'cl'),
        Box('sc_finger', 'claw_small', [26.0, 18.0, 43.0], [38.0, 25.0, 53.0], 'bn'),
        Box('sc_thumb', 'claw_small', [27.0, 9.0, 43.0], [37.0, 15.0, 51.0], 'bn'),
        # 大鋏（-X）: 腕・手首・甲の高さの掌・下の固い指。動く指は claw_big_pincer（蝶番 z 56・y 26）
        Box('cb_arm', 'claw_big', [-46.0, 16.0, -2.0], [-28.0, 34.0, 30.0], 'cl'),
        Box('cb_wrist', 'claw_big', [-56.0, 14.0, 26.0], [-34.0, 38.0, 50.0], 'cl'),
        Box('cb_palm', 'claw_big', [-63.0, 6.0, 48.0], [-33.0, 48.0, 80.0], 'cl'),
        Box('cb_crest', 'claw_big', [-58.0, 48.0, 52.0], [-38.0, 53.0, 76.0], 'cl'),
        Box('cb_bulge', 'claw_big', [-66.0, 12.0, 52.0], [-62.0, 40.0, 76.0], 'cl'),
        Box('cb_bulge_in', 'claw_big', [-34.0, 12.0, 52.0], [-30.0, 40.0, 76.0], 'cl'),
        Box('cb_finger', 'claw_big', [-58.0, 6.0, 78.0], [-38.0, 20.0, 102.0], 'bn'),
        Box('cb_finger_tip', 'claw_big', [-55.0, 7.0, 100.0], [-41.0, 16.0, 108.0], 'gl', rot=[-12, 0, 0], pivot=[-48.0, 12.0, 101.0]),
        Box('pc_finger', 'claw_big_pincer', [-56.0, 28.0, 76.0], [-40.0, 42.0, 102.0], 'bn'),
        Box('pc_tip', 'claw_big_pincer', [-54.0, 24.0, 100.0], [-42.0, 34.0, 109.0], 'gl', rot=[14, 0, 0], pivot=[-48.0, 32.0, 101.0]),
    ]
    by = {x.name: x for x in b}
    # 大鋏の模様: 上の縁の明るい線・粒・付け根の暗い帯（両脇とも）
    palm = ['o' * 32, 'r' * 32] + ['.' * 32] * 36 + ['R' * 32, 'k' * 32]
    by['cb_palm'].art = {'east': (palm, P, ''), 'west': ([ln[::-1] for ln in palm], P, '')}
    teeth = ['wWwWwWwWwWwWwWwWwWwWwWwW'] * 1 + ['.' * 24] * 12 + ['W' * 24]
    by['cb_finger'].art = {'east': (teeth, P, ''), 'west': ([ln[::-1] for ln in teeth], P, '')}
    pteeth = ['W' * 26] + ['.' * 26] * 12 + ['wWwWwWwWwWwWwWwWwWwWwWwWwW']
    by['pc_finger'].art = {'east': (pteeth, P, ''), 'west': ([ln[::-1] for ln in pteeth], P, '')}
    # 脚: 左 3 本（+X）。太い腿が外へ上がり、脛が地へ下りる
    legs = []
    # 12/02 清書: 膝を軒より高く上げ、前後へ扇に開く（腿は rod_fwd、脛は rod_up で端から端へ）
    for bone, z, sp in (('leg_l1', 14.0, 12.0), ('leg_l2', 0.0, 0.0), ('leg_l3', -14.0, -12.0)):
        root, knee, foot = [30.0, 22.0, z], [54.0, 46.0, z + sp], [62.0, 0.0, z + sp * 1.5]
        shin = rod_up(bone + '_shin', bone, foot, knee, 6.0, 6.0, 'sh', ext1=2.0)
        n = int(round(shin.size()[1]))
        band = ['hhhhhh', 'kkkkkk'] + ['......'] * (n // 2 - 3) + ['kkkkkk'] + ['......'] * (n - n // 2 - 3) + ['RRRRRR', 'kkkkkk']
        shin.art = {f: (band, P, '') for f in ('east', 'west', 'north', 'south')}
        legs += [
            rod_fwd(bone + '_thigh', bone, root, knee, 8.0, 7.0, 'sh', ext0=3.0, ext1=2.0),
            shin,
            Box(bone + '_foot', bone, [foot[0] - 2.0, 0.0, foot[2] - 2.0], [foot[0] + 2.0, 4.0, foot[2] + 2.0], 'bn'),
        ]
    b += legs
    # 藤壺（屋根の上。左右の対）
    barn = [barnacle('barn_l1', 30.0, 45.0, 18.0, 4.0), barnacle('barn_l2', 34.0, 45.0, -12.0, 3.0),
            barnacle('barn_l3', 24.0, 57.0, 6.0, 3.0), barnacle('barn_l4', 37.0, 45.0, 6.0, 2.0),
            barnacle('barn_l5', 12.0, 66.0, 12.0, 2.5)]
    barn_c = [barnacle('barn_c1', -48.0, 53.0, 60.0, 4.0), barnacle('barn_c2', -44.0, 53.0, 70.0, 3.0), barnacle('barn_c3', -64.0, 30.0, 64.0, 3.0)]
    for x in barn_c:
        x.bone = 'claw_big'
    b += barn_c
    b += barn
    by = {x.name: x for x in b}
    for src in ('onigawara_l', 'stalk_l', 'eyeball_l', 'mandible_l', 'horn_l', 'side_plate_l') + tuple(x.name for x in barn if '_l' in x.name):
        b.append(mirror(by[src], src.replace('_l', '_r'), 'body' if by[src].bone == 'body' else by[src].bone))
    for lg in legs:
        b.append(mirror_lr(lg, lg.name.replace('leg_l', 'leg_r'), lg.bone.replace('leg_l', 'leg_r')))
    return b


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    r = build(beckoner(), MATS, BONES, out / 'tide_beckoner_F.geo.json', out / 'tide_beckoner_F.png', 1,
              'geometry.tide_beckoner_lowpoly', glow_png=out / 'tide_beckoner_glow.png')
    print(r)
