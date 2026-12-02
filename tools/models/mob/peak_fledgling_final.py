# -*- coding: utf-8 -*-
"""峰の雛（peak_fledgling）の箱の模型（12/02、手順 1 のラフ）。
  python -I tools/models/mob/peak_fledgling_final.py <出力フォルダ>
三章の雷の峰の小物。岩棚の巣の鷲の子で、羽ばたいて上がり光る線の上を急降下する（羽守の突撃の予習。PeakFledgling・ラフ B 鷲の子）。
前は -Z、左は -X、1 単位 = 2 画素。骨は今の geo のまま。翼は広げた形で作る（待機のアニメが Y 80° でたたむ。前縁を支点の z にそろえ、羽は後ろへ伸ばす）。
形: 胸を張って前の上がった細身の胴・厚い眉の張り出した小さな頭と大きく曲がった嘴・頭の後ろへ流れる銅の冠羽と避雷針のような一本の銅の棒・
広い翼と先の分かれた風切羽（透ける板）・縞の扇の尾・白い綿毛の脛当てと黄土の脚、白く大きな爪。
色: 背と翼は峰の灰青 / 胸と腹は白青に灰青の山形の縞（雷のジグザグ）/ 冠羽は銅 / 嘴と爪は骨の白（嘴の先は暗い）。
光る所は銅の棒の先の小さな玉だけ（冠に溜まる雷。羽守の兜の避雷針に通じる）。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror, build, seg, face_wh, FACES  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/peak_fledgling_lowpoly.geo.json'
PPU = 2

MATS = {
    'bk': {'ramp': ['#1b222c', '#232c38', '#2d3846', '#384555', '#465567', '#566679', '#68798d', '#7c8ea3'], 'pat': 'plain', 'noise': 0.3},
    'wh': {'ramp': ['#7f8ea2', '#93a2b5', '#a7b5c6', '#bac7d6', '#cbd6e2', '#dae3ec', '#e7eef5', '#f3f7fb'], 'pat': 'plain', 'noise': 0.25},
    'cu': {'ramp': ['#3e1d0c', '#5a2b13', '#783c1b', '#954f25', '#b06431', '#c87c40', '#dc9a58', '#ecbb7c'], 'pat': 'plain', 'noise': 0.3},
    'bn': {'ramp': ['#5b5444', '#746c59', '#8e866f', '#a89f86', '#c0b89e', '#d5ceb5', '#e6e0ca', '#f4f0e0'], 'pat': 'plain', 'noise': 0.2},
    'lg': {'ramp': ['#4a3a14', '#5f4b1b', '#766024', '#8d752e', '#a48a3a', '#b99f49', '#ccb35c', '#ddc673'], 'pat': 'plain', 'noise': 0.3},
    'dk': {'ramp': ['#0d1015', '#13171d', '#191e26', '#20262f', '#272e39', '#2f3743', '#38414e', '#424c5a'], 'pat': 'plain', 'noise': 0.2},
    'gl': {'ramp': ['#4d8fc4', '#5ea2d4', '#72b5e2', '#88c7ec', '#9fd7f4', '#b8e5fa', '#d2f0fd', '#ecfaff'], 'pat': 'plain', 'noise': 0.1, 'glow': True},
    'cl': {'ramp': ['#000000'] * 8, 'pat': 'clear'},
}

P = {
    'k': '#0d1015', 'd': '#232c38', 'D': '#384555', 's': '#566679', 'S': '#7c8ea3', 'L': '#9aabbf',
    'w': '#f3f7fb', 'W': '#cbd6e2', 'v': '#93a2b5',
    'c': '#783c1b', 'C': '#b06431', 'o': '#dc9a58', 'O': '#ecbb7c',
    'b': '#f4f0e0', 'B': '#a89f86', 'a': '#e0a83a', 'e': '#2a1a08',
    'g': '#b8e5fa', 'G': '#ecfaff',
}


def wh(b, f):
    return dict(zip(FACES, face_wh(b, PPU)))[f]


def draw(b, f, fn, glow=''):
    """面の大きさに合わせ、fn(x, y, w, h) -> 字 で絵を描く（乱数は使わない）"""
    w, h = wh(b, f)
    b.art[f] = ([''.join(fn(x, y, w, h) for x in range(w)) for y in range(h)], P, glow)


def chest_bars(x, y, w, h):
    # 白青の胸に灰青の山形（ジグザグ）の縞。上の 2 行は白い喉
    if y < 2:
        return 'w'
    k = (y + abs(x - (w - 1) / 2.0) // 1) % 4
    return 'v' if k == 0 else ('W' if k == 1 else 'w')


def side_body(x, y, w, h):
    # 上半は背の灰青（羽の縁の明るい点）、下半は白い腹に縞。前（左の列）ほど白が高い
    edge = int(h * 0.45) + (x * 2) // max(1, w)
    if y < edge:
        if y == 0:
            return 'S'
        return 'D'
    k = (y + x // 2) % 4
    return 'v' if k == 0 else 'w'


def back_up(x, y, w, h):
    # 背の上: 鱗のように重なる羽（段ごとに 2 画素ずらした明るい縁）
    return 's' if y % 4 == 0 else 'D'


def model():
    b = []
    # 胴: 前が上がる（X の - で前 -Z の端が上がる）
    torso = Box('torso', 'body', [-2.4, 3.4, -2.4], [2.4, 7.8, 3.2], 'bk', rot=[-22, 0, 0], pivot=[0, 5.2, 0.4])
    draw(torso, 'east', lambda x, y, w, h: side_body(w - 1 - x, y, w, h))
    draw(torso, 'west', side_body)
    draw(torso, 'up', back_up)
    draw(torso, 'south', lambda x, y, w, h: 'S' if y == 0 else 'D')
    draw(torso, 'down', lambda x, y, w, h: 'w')
    chest = Box('chest', 'body', [-2.2, 4.0, -3.6], [2.2, 7.9, -1.0], 'wh', rot=[-22, 0, 0], pivot=[0, 5.2, 0.4])
    draw(chest, 'north', chest_bars)
    draw(chest, 'east', lambda x, y, w, h: chest_bars(x, y, w + 2, h))
    draw(chest, 'west', lambda x, y, w, h: chest_bars(x, y, w + 2, h))
    mantle = Box('mantle', 'body', [-2.6, 7.2, -1.6], [2.6, 8.4, 2.6], 'bk', rot=[-22, 0, 0], pivot=[0, 5.2, 0.4])
    draw(mantle, 'up', back_up)
    b += [torso, chest, mantle]

    # 頭: 小さな頭・厚い眉・大きく曲がる嘴
    head = Box('head', 'head', [-1.9, 8.2, -5.2], [1.9, 11.6, -1.4], 'bk')

    def head_side(x, y, w, h, flip=False):
        xx = w - 1 - x if flip else x      # xx = 0 が前
        if y == 0:
            return 'S'
        if 2 <= y <= 3 and 1 <= xx <= 2:
            return ('a' if xx == 1 else 'e') if y == 3 else 'k'   # 眉の下の琥珀の目
        if y >= h - 2:
            return 'w'                          # 白い頬と喉
        return 'D'
    draw(head, 'west', head_side)
    draw(head, 'east', lambda x, y, w, h: head_side(x, y, w, h, True))
    draw(head, 'north', lambda x, y, w, h: 'w' if y >= h - 2 else ('S' if y == 0 else 'D'))
    draw(head, 'up', lambda x, y, w, h: 'D')
    brow = Box('brow', 'head', [-2.2, 10.6, -5.6], [2.2, 11.4, -3.4], 'dk', rot=[-10, 0, 0], pivot=[0, 11, -3.4])
    draw(brow, 'north', lambda x, y, w, h: 'S' if y == 0 else 'k')
    cheek = Box('cheek', 'head', [-1.7, 7.4, -4.6], [1.7, 8.6, -1.8], 'wh')
    beak = Box('beak', 'head', [-0.8, 9.0, -6.6], [0.8, 10.6, -5.0], 'bn')
    draw(beak, 'west', lambda x, y, w, h: 'b' if y == 0 else ('B' if y == h - 1 else 'b'))
    draw(beak, 'east', lambda x, y, w, h: 'b' if y == 0 else ('B' if y == h - 1 else 'b'))
    hook = seg('beak_hook', 'head', (0, 10.3, -6.2), (0, 8.4, -7.4), 1.1, 1.2, 'bn')
    hook_tip = Box('beak_tip', 'head', [-0.5, 8.0, -7.6], [0.5, 8.8, -6.8], 'dk')
    cere = Box('cere', 'head', [-0.9, 9.8, -5.6], [0.9, 10.8, -4.8], 'lg')
    b += [head, brow, cheek, beak, hook, hook_tip, cere]

    # 冠羽: 銅の羽を頭の後ろへ流す（両面に同じ絵）と、銅の棒（避雷針）。先の玉が光る
    crest_art = [
        '......oO',
        '....oCC.',
        '..oCCc..',
        '.CCcc...',
        'Cccc....',
        'cc......',
    ]
    for nm, x in (('crest_a', -0.7), ('crest_b', 0.7)):
        cr = Box(nm, 'head', [x, 10.4, -3.8], [x, 13.4, 0.8], 'cl', rim=False, rot=[0, (8 if x < 0 else -8), 0], pivot=[x, 10.4, -3.8])
        flip = [ln[::-1] for ln in crest_art]
        cr.art = {'east': (flip, P, ''), 'west': (crest_art, P, '')}
        b.append(cr)
    rod = seg('crest_rod', 'head', (0, 11.2, -3.0), (0, 15.0, 0.4), 0.8, 0.8, 'cu')
    tipb = Box('crest_tip', 'head', [-0.6, 14.6, -0.1], [0.6, 15.8, 1.1], 'gl')
    b += [rod, tipb]

    # 尾: 根元の箱と縞の扇（透ける板。上下とも同じ絵）
    tail_base = Box('tail_base', 'tail', [-1.4, 5.0, 2.4], [1.4, 6.4, 5.0], 'bk', rot=[-10, 0, 0], pivot=[0, 5.6, 3.0])
    fan = [
        '.dsd.dsd.',
        'dDsDdDsDd',
        'dDDDDDDDd',
        'LLLLLLLLL',
        'dDDDDDDDd',
        'dDDDDDDDd',
        'LLLLLLLLL',
        'dDDDDDDDd',
        'LdL.LdL.L',
    ]
    tail_fan = Box('tail_fan', 'tail', [-2.6, 5.7, 4.4], [2.6, 5.7, 9.4], 'cl', rim=False, rot=[-14, 0, 0], pivot=[0, 5.7, 4.4])
    tail_fan.art = {'up': (fan, P, ''), 'down': (fan, P, '')}
    b += [tail_base, tail_fan]

    # 翼（左。右は鏡）: 前縁の腕・雨覆・風切羽の板。前縁は支点の z（-0.6）のすぐ前
    arm = Box('wing_arm_l', 'wing_l', [-8.6, 6.5, -1.8], [-2.0, 7.5, 0.4], 'bk')
    draw(arm, 'up', lambda x, y, w, h: 'S' if y == 0 else 'D')
    draw(arm, 'north', lambda x, y, w, h: 'S')
    cov = Box('wing_cov_l', 'wing_l', [-7.4, 6.7, 0.2], [-2.2, 7.3, 2.2], 'bk')
    draw(cov, 'up', lambda x, y, w, h: 's' if y == 0 else 'D')
    prim = [
        '..........dDDDDDDDDDDD',
        '......dDDDDDDDDDDDDDDD',
        '...dDDDDDDDDDDDDDDDDDD',
        'dDDDDDDDDDDDDDDDDDDDDD',
        'dDsDDsDDsDDsDDsDDsDDsD',
        'dDsDDsDDsDDsDDsDDsDDsD',
        'dDsDDsDDsDDsDDsDDsDDsD',
        'dDsDDsDDsDDsDDsDDsDDsD',
        'wD.wD.wDsDDsDDsDDsDDsD',
        'wD.wD..wDsDsDDsDDsDDsD',
        '.D..D...wDDsDDsDDsDDsD',
        '.w..w....DDDDDDDDDDDDD',
        '..........wwDwwDwwDwwD',
    ]
    feathers = Box('wing_fth_l', 'wing_l', [-11.0, 7.0, -1.0], [-2.2, 7.0, 4.6], 'cl', rim=False)
    feathers.art = {'up': (prim, P, ''), 'down': ([ln[::-1] for ln in prim], P, '')}
    b += [arm, cov, feathers]

    # 脚（左。右は鏡）: 白い綿毛の脛当て・黄土の脚・白い大きな爪
    thigh = Box('thigh_l', 'leg_l', [-2.1, 2.0, -1.4], [-0.1, 4.4, 1.4], 'wh')
    draw(thigh, 'north', lambda x, y, w, h: 'W' if y == h - 1 else 'w')
    draw(thigh, 'west', lambda x, y, w, h: 'W' if y == h - 1 else 'w')
    shank = Box('shank_l', 'leg_l', [-1.5, 0.5, -0.6], [-0.7, 2.4, 0.2], 'lg')
    foot = Box('foot_l', 'leg_l', [-2.0, 0.0, -1.6], [-0.2, 0.7, 0.4], 'lg')
    b += [thigh, shank, foot]
    for i, x in enumerate((-1.9, -1.1, -0.3)):
        b.append(Box(f'talon{i}_l', 'leg_l', [x - 0.3, 0.0, -2.6], [x + 0.3, 0.8, -1.5], 'bn', rot=[-25, 0, 0], pivot=[x, 0.4, -1.6]))
    b.append(Box('talon_b_l', 'leg_l', [-1.4, 0.0, 0.3], [-0.8, 0.7, 1.2], 'bn', rot=[20, 0, 0], pivot=[-1.1, 0.35, 0.3]))

    out = []
    for x in b:
        out.append(x)
        if x.name.endswith('_l'):
            out.append(mirror(x, x.name[:-2] + '_r', x.bone.replace('_l', '_r')))
    return out


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    r = build(model(), MATS, BONES, out / 'peak_fledgling_F.geo.json', out / 'peak_fledgling_F.png', PPU,
              'geometry.peak_fledgling_lowpoly', glow_png=out / 'peak_fledgling_glow.png')
    print(r)
