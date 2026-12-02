# -*- coding: utf-8 -*-
"""潮殻の稚貝（young_tide_shell）の箱の模型（12/02、手順 1）。
  python -I tools/models/mob/young_tide_shell_final.py <出力フォルダ>
潮殻の巨神の子。呼び貝で現れ、パーティ 6 人を甲羅の鉢に乗せて海を滑る（doc 28、選ばれた案 A「平背の子亀」）。
root が Y に 180° 回っているので geo では前が +Z。描画 1 倍、1 単位 = 1 画素。座席は足もとから 16 の高さ・x ±16・z -32/0/+32（YoungKind）なので、
甲羅の上は平らな浅い鉢（x ±30・z ±50 の甲板は 16 の高さで空ける）。
形（親と形で分ける）: 親は四段の台地と塔の山・四角い仮面・短い櫂。子は台地も遺跡もない低い楕円の鉢・体に比べて大きな丸い頭と大きな黒い目・
体の幅より長い前ひれ（孵ったばかりの海亀の比率）・小さな尾。甲羅の縁は桃色の真珠の帯、後ろの縁だけ高い背もたれ。
色: 甲羅は艶のある青緑（縁の甲板の線は暗い緑）/ 甲板の 6 枚の鱗板は真珠層 / 腹は生成り / 肌は明るい若草の海緑に白い斑（甲羅の青緑と分ける） /
光る所は額の真珠層の杯に載る歌のかけら（骨 song。出る・消えるときに膨らむ）。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror, build  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/young_tide_shell_lowpoly.geo.json'

MATS = {
    'sh': {'ramp': ['#0c2a30', '#10363c', '#16444a', '#1c5358', '#246467', '#2e7676', '#3a8a86', '#4a9e96'], 'pat': 'plain', 'noise': 0.3},
    'sd': {'ramp': ['#081c20', '#0b252a', '#0f2f34', '#143a3f', '#1a464a', '#215356', '#296163', '#337070'], 'pat': 'plain', 'noise': 0.3},
    'pl': {'ramp': ['#8c5a64', '#a46a76', '#ba7c88', '#cc8e9a', '#dca2ac', '#e8b6be', '#f2cad0', '#fadfe2'], 'pat': 'plain', 'noise': 0.4},
    'nc': {'ramp': ['#6e7c88', '#82919c', '#97a6b0', '#abbac2', '#bfccd2', '#d0dce0', '#e0eaec', '#eef6f6'], 'pat': 'plain', 'noise': 0.2},
    'bl': {'ramp': ['#7c7258', '#90866a', '#a49a7c', '#b6ad90', '#c6bea2', '#d4cdb3', '#e0dac3', '#ebe6d3'], 'pat': 'plain', 'noise': 0.3},
    'sk': {'ramp': ['#34442a', '#405334', '#4c633e', '#5a7448', '#698654', '#7a9862', '#8caa72', '#9fbc84'], 'pat': 'plain', 'noise': 0.3},
    'ey': {'ramp': ['#05080a', '#0a1014', '#10181e', '#162028', '#1c2832', '#24323e', '#2c3c4a', '#364858'], 'pat': 'plain', 'noise': 0.2},
    'so': {'ramp': ['#7ed8e0', '#94e2e8', '#aaeaee', '#bef2f2', '#d0f8f6', '#e0fcfa', '#eefffd', '#ffffff'], 'pat': 'crystal', 'noise': 0.3, 'glow': True},
    'cl': {'ramp': ['#000000'] * 8, 'pat': 'clear'},
}

P = {
    'd': '#0b252a', 'D': '#143a3f', 'L': '#4a9e96', 'l': '#2e7676', 'p': '#dca2ac', 'P': '#f2cad0', 'q': '#ba7c88',
    'w': '#ffffff', 'k': '#05080a', 'e': '#24323e', 'm': '#2a3620', 'n': '#d0dce0', 'N': '#97a6b0', 'c': '#c6bea2',
}
SIDES = ('north', 'south', 'east', 'west')
# 甲羅の外の壁: 縁の鱗板（6 の周期の縦の暗い線と、上の明るい縁）
SCUTE = ['LLLLLL', 'l....d', '.....d', '.....d', 'D....d', 'DDDDDD']
# 真珠の帯（上の面、3 の周期）
PEARLS = ['qPp', 'pPq', 'qpq']


# 腰掛けの鱗板（上 20 x 22）: 明るい縁と、内に一回り暗い線（真珠層の皿）
SEAT_UP = ['n' * 20] + ['nN' + '.' * 16 + 'Nn'] + ['n.' + 'N' * 16 + '.n'] + ['n.N' + '.' * 14 + 'N.n'] * 16 + ['n.' + 'N' * 16 + '.n'] + ['nN' + '.' * 16 + 'Nn'] + ['n' * 20]
# 頭の上（32 x 24、行 0 が後ろ）: 額の大きな鱗 1 枚と左右の小さな鱗（暗い線 m で区切る）
HEAD_UP = (['.' * 32] * 4 + ['.' * 9 + 'm' * 14 + '.' * 9] + ['.' * 8 + 'm' + '.' * 14 + 'm' + '.' * 8] * 8 +
           ['.' * 3 + 'mmmmm' + 'm' + '.' * 14 + 'm' + 'mmmmm' + '.' * 3] + ['.' * 3 + 'm' + '.' * 4 + 'm' + '.' * 14 + 'm' + '.' * 4 + 'm' + '.' * 3] * 3 +
           ['.' * 3 + 'm' * 6 + 'm' * 14 + 'm' * 6 + '.' * 3] + ['.' * 32] * 6)


def youngling():
    b = []
    # ---- 腹と甲羅の下（平面は楕円を 3 枚の十字で）----
    b.append(Box('plastron', 'body', [-34, 0, -56], [34, 5, 56], 'bl',
                 # 腹甲の継ぎ目: 横の線 3 本と真ん中の縦の線（置いた線。点の並びはやめた 12/02）
                 art={'down': ([('c' * 68) if y in (28, 56, 84) else ('.' * 33 + 'cc' + '.' * 33) for y in range(112)], P, '')}))
    for nm, x, z0, z1, y0, y1 in (('shell_a', 46, -58, 58, 4, 14), ('shell_b', 38, -68, 68, 4, 14), ('shell_c', 52, -44, 44, 6, 12), ('shell_d', 26, -76, 76, 5, 14),
                                  ('shell_e', 56, -28, 28, 7, 11)):
        bx = Box(nm, 'body', [-x, y0, z0], [x, y1, z1], 'sh')
        bx.tiles.append((SIDES, SCUTE, P, '', 0))
        b.append(bx)
    # 甲板（16 の高さ。座席の下）
    deck = Box('deck_floor', 'body', [-40, 13, -62], [40, 16, 62], 'sh')
    deck.tiles.append((SIDES, ['LLLLLLLL', 'llllllll', 'dddddddd'], P, '', 0))
    b.append(deck)
    # ---- 鉢の縁（左右と前は低く、後ろは高い背もたれ）と真珠の帯 ----
    rims = [
        ('rim_l', [30, 15.5, -52], [40, 20, 54]),
        ('rim_f', [-36, 15.5, 52], [36, 19, 62]),
        ('rim_back', [-34, 15.5, -64], [34, 25, -52]),
        ('rim_cf_l', [26, 15.5, 50], [42, 19.5, 58], [0, 40, 0], [34, 17, 54]),
        ('rim_cb_l', [26, 15.5, -60], [42, 22, -52], [0, -40, 0], [34, 17, -56]),
    ]
    for nm, f, t, *rr in rims:
        r = Box(nm, 'saddle', f, t, 'sh', rot=rr[0] if rr else None, pivot=rr[1] if rr else None)
        r.tiles.append((('up',), PEARLS, P, '', 0))
        r.tiles.append((SIDES, ['pPpPpP', 'qqqqqq', 'DDDDDD'], P, '', 0))
        b.append(r)
    b.append(Box('rim_back_top', 'saddle', [-28, 24.5, -62], [28, 28, -54], 'pl',
                 art={'up': (['pPpPpPpPpPpPpPpPpPpPpPpPpPpP'] * 8, P, '')}))
    # 甲板の 6 枚の真珠層の鱗板（腰掛け。1 だけ浮かせる）
    for i, (sx, sz) in enumerate(((16, 32), (-16, 32), (16, 0), (-16, 0), (16, -32), (-16, -32))):
        b.append(Box(f'seat{i}', 'saddle', [sx - 10, 15.5, sz - 11], [sx + 10, 16.8, sz + 11], 'nc', art={'up': (SEAT_UP, P, '')}))
    # 真ん中の背骨の稜（鱗板の間の低い畝。座る所の外）
    b.append(Box('keel', 'saddle', [-2.5, 15.5, -52], [2.5, 17.6, 52], 'sd'))
    # ---- 頭: 体に比べて大きな丸い頭・大きな黒い目・短い鼻先・額の真珠層の杯 ----
    b += [
        Box('neck', 'head', [-13, 5, 56], [13, 21, 72], 'sk'),
        # 12/02 清書: 丸い頭は芯と 3 方向の箱（整数）。上に額の鱗の線
        Box('head_main', 'head', [-18, 6, 70], [18, 29, 98], 'sk'),
        Box('head_x', 'head', [-20, 9, 72], [20, 27, 96], 'sk'),
        Box('head_y', 'head', [-16, 4, 72], [16, 31, 96], 'sk', art={'up': (HEAD_UP, P, '')}),
        Box('head_z', 'head', [-16, 9, 68], [16, 27, 100], 'sk'),
        Box('snout', 'head', [-12, 6, 98], [12, 22, 107], 'sk',
            art={'south': (['.' * 24] * 7 + ['m' * 24] + ['.' * 24] * 8, P, '')}),
        Box('chin', 'head', [-16, 2, 72], [16, 7, 104], 'bl'),
        Box('eye_l', 'head', [19, 16, 84], [22, 27, 96], 'ey',
            art={'east': (['eeeeeeeeeeee', 'ekkkkkkkkkke', 'kkwwkkkkkkkk', 'kkwwkkkkkkkk', 'kkkkkkkkkkkk', 'kkkkkkkkkkkk',
                           'kkkkkkkkkkkk', 'kkkkkkkkkwkk', 'kkkkkkkkkkkk', 'ekkkkkkkkkke', 'eeeeeeeeeeee'], P, ''),
                 'south': (['eee', 'kkw', 'kkk', 'kkk', 'kkk', 'kkk', 'kkk', 'kkk', 'kkk', 'kkk', 'eee'], P, '')}),
        Box('lid_l', 'head', [18.5, 26, 83], [22.5, 28.5, 97], 'sk'),
        Box('cup', 'head', [-5, 31, 77], [5, 32.5, 87], 'nc'),
        Box('song_pearl', 'song', [-3.5, 29, 78.5], [3.5, 36, 85.5], 'so'),
    ]
    # ---- 前ひれ（体の幅より長い櫂。先は後ろへ流れる）・後ろひれ・尾 ----
    b += [
        Box('ffin_base_l', 'fin_fl', [34, 5, 26], [58, 12, 50], 'sk'),
        Box('ffin_blade_l', 'fin_fl', [52, 6, 22], [90, 11, 44], 'sk', rot=[0, -28, 0], pivot=[54, 9, 38]),  # 12/02 Blockbench: 前ひれを後ろへ流す
        Box('ffin_tip_l', 'fin_fl', [86, 6.5, 22], [100, 10.5, 36], 'sk', rot=[0, -28, 0], pivot=[54, 9, 38]),
        Box('ffin_edge_l', 'fin_fl', [52, 10.5, 40], [90, 12, 44.5], 'bl', rot=[0, -28, 0], pivot=[54, 9, 38]),
        Box('rfin_l', 'fin_bl', [30, 3.5, -64], [56, 8.5, -42], 'sk', rot=[0, 18, 0], pivot=[40, 6, -46]),
        Box('rfin_tip_l', 'fin_bl', [50, 4.5, -70], [60, 7.5, -58], 'sk', rot=[0, 18, 0], pivot=[40, 6, -46]),
        Box('tail', 'tail', [-4, 4, -82], [4, 10, -60], 'sk'),
        Box('tail_tip', 'tail', [-2.5, 5, -88], [2.5, 8.5, -80], 'sk'),
    ]
    by = {x.name: x for x in b}
    pairs = {'rim_l': ('rim_r', 'saddle'), 'rim_cf_l': ('rim_cf_r', 'saddle'), 'rim_cb_l': ('rim_cb_r', 'saddle'), 'eye_l': ('eye_r', 'head'), 'lid_l': ('lid_r', 'head'),
             'ffin_base_l': ('ffin_base_r', 'fin_fr'), 'ffin_blade_l': ('ffin_blade_r', 'fin_fr'),
             'ffin_tip_l': ('ffin_tip_r', 'fin_fr'), 'ffin_edge_l': ('ffin_edge_r', 'fin_fr'),
             'rfin_l': ('rfin_r', 'fin_br'), 'rfin_tip_l': ('rfin_tip_r', 'fin_br')}
    for src, (nm, bone) in pairs.items():
        b.append(mirror(by[src], nm, bone))
    return b


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    r = build(youngling(), MATS, BONES, out / 'young_tide_shell_F.geo.json', out / 'young_tide_shell_F.png', 1,
              'geometry.young_tide_shell_lowpoly', glow_png=out / 'young_tide_shell_glow.png')
    print(r)
