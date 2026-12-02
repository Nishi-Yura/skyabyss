# -*- coding: utf-8 -*-
"""潮殻の巨神（tide_shell）の箱の模型（12/02、手順 1）。
  python -I tools/models/mob/tide_shell_final.py <出力フォルダ>
第二の巨神。海の底を歩く山のような大亀で、甲羅の上に潮の民の遺跡と珊瑚礁を乗せる（doc 08 の 1・3.2）。描画は 8 倍、前は -Z、1 単位 = 1 画素。
形は背の次元の亀（08 の 3.2、ゲームの巨神の 1.7 倍）と同じ配置を箱で組む: 丸みのある低い甲羅の縁（水際に藻の帯）→ 四段の台地
（T1〜T4、geo の X は反転なので段は左右非対称）→ 頂の台地の中央に崩れた塔。三段目に列柱と正面の階段、一段目の縁に胸壁、台地の縁に珊瑚の森。
頭は北の四角い彫りの仮面（重い眉の板・鉤の嘴）、広い前ひれ・小さな後ろひれ・短い尾。潮門は左後ろの角（geo の +X +Z）。
色: 台地の壁は白い砂岩と泥煉瓦の暖かい石（煉瓦の目地・淡い青緑の碑文の帯）/ 遺跡と塔は灰の石組み / 水際は暗い海の石と酸化した銅の藻 /
肌は暗い青緑の鱗 / 珊瑚は桃・橙・紫・黄。光る所は潮門の面だけ（乗り込む印。目・塔の冠・碑文の帯は光らせない）。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror, build  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/tide_shell_lowpoly.geo.json'

MATS = {
    # 台地の壁（白い砂岩・泥煉瓦）
    'st': {'ramp': ['#5e5040', '#76664f', '#8e7d62', '#a49376', '#b8a88a', '#c9ba9d', '#d8cbb0', '#e5dac3'], 'pat': 'stone', 'noise': 0.6},
    # 甲羅の縁（暗い灰の石。水に洗われた）
    'rim': {'ramp': ['#22292a', '#2c3536', '#374243', '#435051', '#505e5e', '#5e6d6c', '#6e7d7b', '#7f8e8a'], 'pat': 'stone', 'noise': 0.8},
    # 藻（暗い海の石・酸化した銅）
    'al': {'ramp': ['#122522', '#18302c', '#1f3d37', '#284b43', '#325a50', '#3e6b5e', '#4b7d6d', '#5b907e'], 'pat': 'plain', 'noise': 1.0},
    # 遺跡と塔（灰の石組み）
    'gr': {'ramp': ['#2f3133', '#3c3f42', '#4a4d50', '#595c5f', '#696c6e', '#7a7d7e', '#8c8f8f', '#a0a2a1'], 'pat': 'stone', 'noise': 0.6},
    # 肌（暗い青緑の鱗）
    'sk': {'ramp': ['#16211f', '#1d2b28', '#253632', '#2e423d', '#384f49', '#445d56', '#516c64', '#607c73'], 'pat': 'scale', 'noise': 0.5},
    # 仮面の石（頭）
    'hd': {'ramp': ['#3a3630', '#4a453d', '#5b554b', '#6d665a', '#80786a', '#938a7b', '#a69d8d', '#b9b0a0'], 'pat': 'stone', 'noise': 0.5},
    'bk': {'ramp': ['#6e6450', '#837861', '#988d74', '#aca288', '#bfb69c', '#d0c8b0', '#dfd8c3', '#ece7d5'], 'pat': 'plain', 'noise': 0.4},
    'dk': {'ramp': ['#0b0f0f', '#101616', '#151d1d', '#1b2424', '#212c2c', '#283434', '#2f3d3d', '#374646'], 'pat': 'plain', 'noise': 0.3},
    'cp': {'ramp': ['#6a2638', '#843047', '#9e3c57', '#b64a68', '#ca5c7a', '#da718c', '#e6879e', '#f09eb0'], 'pat': 'plain', 'noise': 0.8},
    'co': {'ramp': ['#6e3010', '#8a3e16', '#a44e1c', '#bc6024', '#d0742e', '#e08a3c', '#eca050', '#f6b868'], 'pat': 'plain', 'noise': 0.8},
    'cv': {'ramp': ['#3a1e52', '#4a2766', '#5a3179', '#6b3c8c', '#7c499e', '#8e58ae', '#a06abd', '#b37ecb'], 'pat': 'plain', 'noise': 0.8},
    'cy': {'ramp': ['#6a5a18', '#84711e', '#9e8826', '#b69e30', '#c9b23e', '#d8c450', '#e4d466', '#eee280'], 'pat': 'plain', 'noise': 0.8},
    'kp': {'ramp': ['#142010', '#1b2a14', '#233519', '#2c411e', '#364e24', '#415b2b', '#4d6932', '#5a783a'], 'pat': 'hair', 'noise': 0.6},
    'gt': {'ramp': ['#3e8c88', '#55a8a2', '#6cc0b8', '#86d4cb', '#a0e4da', '#bcf0e6', '#d6f8f0', '#effffb'], 'pat': 'plain', 'noise': 0.4, 'glow': True},
    'cl': {'ramp': ['#000000'] * 8, 'pat': 'clear'},
}

P = {
    'j': '#5e5040', 'J': '#76664f', 'i': '#6fb8ae', 'I': '#9cd2c8', 'a': '#1f3d37', 'A': '#325a50',
    'g': '#4a4d50', 'G': '#7a7d7e', 'm': '#2f3133', 'k': '#151d1d', 'b': '#dfd8c3', 'B': '#988d74',
    'h': '#4a453d', 'H': '#a69d8d', 's': '#253632', 'S': '#516c64',
}


def rows(h, fn):
    """面の行を作る（fn(y) -> 1 周期の行の文字列）。tiles に渡す"""
    return [fn(y) for y in range(h)]


def brick(h, w=8, top=0):
    """煉瓦の目地（4 行ごとに横の目地、縦の目地は段ごとに半分ずらす）"""
    def f(y):
        yy = y + top
        if yy % 4 == 3:
            return 'J' * w
        return ('j' + '.' * (w - 1)) if (yy // 4) % 2 == 0 else ('.' * (w // 2) + 'j' + '.' * (w // 2 - 1))
    return rows(h, f)


INSCR = ['IiiIiIIi.iI', 'i..I.i..I.i', 'IiIi.IiiIiI']  # 碑文の帯（3 行、11 の周期）
ALGAE = ['a.A..a.aA.a.', 'aAaa.AaaAaaA', 'aaAaaaaAaaaa', 'AaaaAaaaaAaa']  # 水際の藻（下から上へ薄くなる）
SIDES = ('north', 'south', 'east', 'west')


def wall(box, inscr_at=None, algae=False, bricks=True):
    h = int(round(box.size()[1]))
    if bricks:
        box.tiles.append((SIDES, brick(h), P, '', 0))
    if inscr_at is not None:
        box.tiles.append((SIDES, INSCR, P, '', inscr_at))
    if algae:
        box.tiles.append((SIDES, ALGAE[::-1], P, '', -4))
    return box


def merlons(n, h=4):
    """胸壁の板（透ける）: 3 画素の凸と 2 画素の凹"""
    top = ''.join('g' if i % 5 < 3 else ' ' for i in range(n))
    return [top, top] + ['g' * n] * (h - 2)


def coral(name, x, y, z, s, mat, lean=0):
    """珊瑚の房: 太い幹と左右へ開く 2 本の枝と頭の粒（左右対の形）"""
    w = max(2, s * 0.5)
    out = [
        Box(name + '_t', 'coral', [x - w / 2, y - 1, z - w / 2], [x + w / 2, y + s, z + w / 2], mat),
        Box(name + '_a', 'coral', [x - w * 1.6, y + s * 0.45, z - w / 2], [x - w * 0.2, y + s * 1.25, z + w / 2], mat,
            rot=[0, 0, 18 + lean], pivot=[x, y + s * 0.5, z]),
        Box(name + '_b', 'coral', [x + w * 0.2, y + s * 0.35, z - w / 2], [x + w * 1.6, y + s * 1.1, z + w / 2], mat,
            rot=[0, 0, -18 + lean], pivot=[x, y + s * 0.5, z]),
        Box(name + '_c', 'coral', [x - w * 0.9, y + s * 0.9, z - w * 0.9], [x + w * 0.9, y + s * 1.4, z + w * 0.9], mat),
    ]
    return out


def titan():
    b = []
    # ---- 甲羅の縁（丸みは平面で 3 枚の十字に重ねる）と水際の藻 ----
    for nm, x, z0, z1, y0, y1 in (('hull1', 100, -84, 80, 5, 24), ('hull2', 86, -106, 102, 5, 24), ('hull3', 64, -118, 116, 5, 20),
                                  ('rimup1', 88, -90, 86, 23, 40), ('rimup2', 74, -102, 98, 23, 40)):
        bx = Box(nm, 'body', [-x, y0, z0], [x, y1, z1], 'rim')
        if nm.startswith('hull'):
            wall(bx, algae=False, bricks=False)
            bx.tiles.append((SIDES, ['kkkkkkkk', 'k.....k.', '........'], P, '', 0))  # 縁の段の影
        else:
            bx.tiles.append((SIDES, ['AAAAAAAAAAAA', 'aAaaAaaaAaaA'], P, '', 0))  # 上の縁に藻のふち
        b.append(bx)
    b.append(Box('belly', 'body', [-70, 2, -96], [70, 5.5, 92], 'bk'))
    # ---- 四段の台地（geo の X は背の次元の反転）----
    t1 = wall(Box('t1', 'body', [-68, 39, -75], [68, 52, 71], 'st'), inscr_at=None)
    t2 = wall(Box('t2', 'body', [-52, 51, -71], [53, 67, 61], 'st'), inscr_at=5)
    t3 = wall(Box('t3', 'body', [-33, 66, -52], [42, 81, 42], 'st'), inscr_at=5)
    t4 = wall(Box('t4', 'body', [-21, 80, -33], [23.5, 94, 26], 'st'), inscr_at=4)
    b += [t1, t2, t3, t4]
    # 一段目の縁の胸壁（透ける板。四辺）
    b += [Box('para_n', 'ruins', [-68, 52, -75], [68, 56, -75], 'cl', rim=False,
              art={'north': (merlons(136), P, ''), 'south': (merlons(136), P, '')}),
          Box('para_s', 'ruins', [-68, 52, 71], [68, 56, 71], 'cl', rim=False,
              art={'north': (merlons(136), P, ''), 'south': (merlons(136), P, '')}),
          Box('para_e', 'ruins', [68, 52, -75], [68, 56, 71], 'cl', rim=False,
              art={'east': (merlons(146), P, ''), 'west': (merlons(146), P, '')}),
          Box('para_w', 'ruins', [-68, 52, -75], [-68, 56, 71], 'cl', rim=False,
              art={'east': (merlons(146), P, ''), 'west': (merlons(146), P, '')})]
    # ---- 頂の崩れた塔（中心 z -3.5）----
    tower = Box('tower', 'ruins', [-8, 93, -11.5], [8, 134, 4.5], 'gr')
    tower.tiles.append((SIDES, brick(41, 6), P, '', 0))
    tower.tiles.append((SIDES, ['gGGg', 'mkkm', 'mkkm', 'mkkm', 'gGGg'], P, '', 6))  # 窓の列
    b.append(tower)
    b.append(Box('tower_foot', 'ruins', [-11, 93, -14.5], [11, 99, 7.5], 'gr'))
    b.append(Box('tower_crown', 'ruins', [-11, 133, -14.5], [11, 139, 7.5], 'gr',
                 art={'north': (['G' * 22], P, ''), 'south': (['G' * 22], P, '')}))
    # 冠の上の崩れた歯（左右と前後で高さ違い）
    for i, (x0, z0, hh) in enumerate(((-11, -14.5, 7), (5, -14.5, 4), (-11, 3.5, 3), (6, 3.5, 7))):
        b.append(Box(f'crown_tooth{i}', 'ruins', [x0, 138, z0], [x0 + 5, 138 + hh, z0 + 4], 'gr'))
    # ---- 三段目の列柱（前と左右の縁）と正面の階段 ----
    cols = [(-29 + 9 * i, -48.5) for i in range(8)] + [(-29, -38 + 12 * i) for i in range(6)] + [(38, -38 + 12 * i) for i in range(6)]
    for i, (cx, cz) in enumerate(cols):
        b.append(Box(f'col{i}', 'ruins', [cx - 1.5, 80, cz - 1.5], [cx + 1.5, 92, cz + 1.5], 'gr'))
    b.append(Box('lintel_f', 'ruins', [-31, 92, -50.5], [36.5, 94.5, -46.5], 'gr'))
    b.append(Box('lintel_l', 'ruins', [-31, 92, -40], [-27, 94.5, 24], 'gr'))
    b.append(Box('lintel_r', 'ruins', [36, 92, -40], [40, 94.5, 24], 'gr'))
    for i in range(4):
        b.append(Box(f'stair{i}', 'ruins', [-7, 66, -64 + 3 * i], [9, 70 + 3.5 * i, -51], 'gr'))
    # 一段目・二段目の上の崩れた家（左右に一つずつ・大きさ違い）
    for nm, x0, z0, w, d, h in (('hut_l', 44, 10, 12, 14, 9), ('hut_r', -64, -30, 10, 12, 7), ('hut_b', -20, 52, 14, 10, 8),
                                ('hut2_l', 34, 30, 10, 10, 8), ('hut2_r', -48, -10, 9, 12, 6)):
        y0 = 52 if nm.startswith('hut_') else 67
        hb = Box(nm, 'ruins', [x0, y0 - 1, z0], [x0 + w, y0 + h, z0 + d], 'gr')
        hb.tiles.append((SIDES, ['GGG.', '.km.', '.km.', '....'], P, '', 1))
        b.append(hb)
    # ---- 珊瑚の森（縁の輪の上。左右の両方に）----
    reefs = [
        # 甲羅の縁の上（y 40）
        (78, 40, -60, 7, 'cp'), (80, 40, -20, 9, 'co'), (79, 40, 30, 6, 'cv'), (76, 40, 60, 8, 'cy'),
        (-78, 40, -54, 8, 'co'), (-80, 40, -6, 6, 'cv'), (-79, 40, 36, 9, 'cp'), (-74, 40, 70, 6, 'cy'),
        (-40, 40, 80, 8, 'cv'), (30, 40, 80, 6, 'cp'), (-30, 40, -82, 6, 'cy'), (36, 40, -82, 7, 'co'),
        # 一段目の上（y 52）
        (60, 52, -40, 6, 'cv'), (61, 52, 30, 7, 'cp'), (-60, 52, 20, 6, 'co'), (-61, 52, -50, 7, 'cy'),
        (0, 52, 66, 6, 'co'), (-30, 52, 65, 5, 'cp'),
        # 二段目の上（y 67）
        (47, 67, -20, 6, 'cy'), (-44, 67, 34, 6, 'cp'), (20, 67, 54, 5, 'cv'), (-26, 67, -64, 5, 'co'),
    ]
    for i, (x, y, z, s, m) in enumerate(reefs):
        b += coral(f'reef{i}', x, y, z, s, m, lean=(i % 3 - 1) * 6)
    # ---- 水際の昆布の帯（甲羅の縁を巻く。下へ垂れる房）----
    for nm, x, z0, z1 in (('kelp1', 101, -85, 81), ('kelp2', 87, -107, 103)):
        kb = Box(nm, 'kelp', [-x, 3, z0], [x, 12, z1], 'kp')
        kb.tiles.append((SIDES, ['s.S..s..', 's.S.ss.S', 'ssS.sSsS'], P, '', 0))
        b.append(kb)
    # ---- 潮門（左後ろの角。台地の角に背を沈めて斜め 45° に外を向く）----
    gp = [69, 48, 72]
    rot = [0, 45, 0]
    b += [
        Box('gate_step', 'gate', [57, 38.5, 68], [81, 41, 80], 'gr', rot=rot, pivot=gp),
        Box('gate_pil_a', 'gate', [58, 40, 67], [62, 60, 77], 'gr', rot=rot, pivot=gp),
        Box('gate_pil_b', 'gate', [76, 40, 67], [80, 60, 77], 'gr', rot=rot, pivot=gp),
        Box('gate_lintel', 'gate', [55, 59, 66], [83, 64, 78], 'gr', rot=rot, pivot=gp,
            art={'south': (['G' * 28], P, '')}),
        Box('gate_cap', 'gate', [60, 63.5, 68], [78, 66, 76], 'gr', rot=rot, pivot=gp),
        Box('gate_face', 'gate', [62, 40, 70], [76, 59.5, 75], 'gt', rot=rot, pivot=gp),
    ]
    # ---- 頭: 太い首・四角い彫りの仮面・重い眉の板・鉤の嘴・下あご ----
    neck = Box('neck', 'head', [-16, 8, -124], [16, 32, -88], 'sk')
    skull = Box('skull', 'head', [-24, 6, -164], [24, 40, -120], 'hd')
    skull.tiles.append((SIDES, ['hhhhhhhhhhhh', 'H..........H'] + ['h..........h'] * 2, P, '', 2))
    skull.tiles.append((('north',), ['.' * 6 + 'hh' + '.' * 6], P, '', 10))
    brow = Box('brow', 'head', [-26, 31, -168], [26, 39, -146], 'hd')
    brow.tiles.append((SIDES, ['HHHHHHHH', 'h.hh.hh.'], P, '', 0))
    b += [neck, skull, brow,
          Box('beak', 'head', [-13, 12, -175], [13, 30, -160], 'bk',
              art={'north': (['b' * 26] + ['.' * 26] * 14 + ['B' * 26] * 3, P, '')}),
          Box('beak_hook', 'head', [-6, 7, -177], [6, 15, -168], 'bk'),
          Box('jaw', 'head', [-21, 2, -166], [21, 11, -122], 'sk'),
          Box('jaw_lip', 'head', [-14, 6, -172], [14, 12, -160], 'bk'),
          Box('eye_l', 'head', [22, 24, -154], [25.5, 31, -144], 'dk',
              art={'east': (['kkkkkkkkkk', 'kHHkkkkkkk', 'kHbkkkkkkk', 'kkkkkkkkkk'], P, '')}),
          Box('cheek_l', 'head', [20, 10, -150], [27, 26, -126], 'hd', rot=[0, -8, 0], pivot=[24, 18, -138])]
    # ---- 尾（2 節）----
    b += [Box('tail_a', 'tail', [-6, 11, 88], [6, 22, 108], 'sk'),
          Box('tail_b', 'tail', [-3.5, 12.5, 106], [3.5, 19, 123], 'sk'),
          Box('tail_plate', 'tail', [-4, 21, 90], [4, 23.5, 104], 'bk')]
    # ---- 前ひれ（広い櫂。前の縁に骨の板）・後ろひれ ----
    b += [Box('ffin_base_l', 'fin_front_left', [80, 7, -54], [114, 18, -14], 'sk'),
          Box('ffin_blade_l', 'fin_front_left', [108, 9, -62], [146, 15, -28], 'sk', rot=[0, 12, 0], pivot=[110, 12, -42]),
          Box('ffin_edge_l', 'fin_front_left', [84, 17, -56], [112, 20, -46], 'bk'),
          Box('ffin_edge2_l', 'fin_front_left', [110, 14, -64], [144, 16.5, -56], 'bk', rot=[0, 12, 0], pivot=[110, 12, -42]),
          Box('rfin_base_l', 'fin_rear_left', [78, 7, 36], [104, 16, 68], 'sk'),
          Box('rfin_blade_l', 'fin_rear_left', [94, 8, 54], [116, 14, 104], 'sk', rot=[0, -14, 0], pivot=[98, 11, 62]),
          Box('rfin_edge_l', 'fin_rear_left', [110, 13.5, 54], [114, 15.5, 100], 'bk', rot=[0, -14, 0], pivot=[98, 11, 62])]
    by = {x.name: x for x in b}
    pairs = {'eye_l': ('eye_r', 'head'), 'cheek_l': ('cheek_r', 'head'),
             'ffin_base_l': ('ffin_base_r', 'fin_front_right'), 'ffin_blade_l': ('ffin_blade_r', 'fin_front_right'),
             'ffin_edge_l': ('ffin_edge_r', 'fin_front_right'), 'ffin_edge2_l': ('ffin_edge2_r', 'fin_front_right'),
             'rfin_base_l': ('rfin_base_r', 'fin_rear_right'), 'rfin_blade_l': ('rfin_blade_r', 'fin_rear_right'),
             'rfin_edge_l': ('rfin_edge_r', 'fin_rear_right')}
    for src, (nm, bone) in pairs.items():
        b.append(mirror(by[src], nm, bone))
    return b


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    r = build(titan(), MATS, BONES, out / 'tide_shell_F.geo.json', out / 'tide_shell_F.png', 1,
              'geometry.tide_shell_lowpoly', glow_png=out / 'tide_shell_glow.png', tex_w=1024)
    print(r)
