# -*- coding: utf-8 -*-
"""雷石投げ（bolt_slinger）の箱の模型のラフ（12/02、手順 1）。
  python -I tools/models/mob/bolt_slinger_final.py <出力フォルダ>
嵐の高地の昼の敵。巻いた角の山羊の頭の二足で、雷狼の群れの後ろから投石紐で光る雷石を投げる（doc 44 §59）。前は -Z、1 単位 = 2 画素。骨は今の geo のまま。
形: 前へ長く出た山羊の鼻面と顎鬚・左右へ大きく巻く角（4 節）・肩を丸めた前かがみの胴に毛の襟巻きと背の外套・
腰に石の袋（左に大、右に小）・山羊の逆に折れる脚（腿 → 前の膝 → 後ろの踵 → 蹄）・右手から垂れる投石紐（骨 stone）。
色: 頭は灰白の山羊（鼻筋に明るい筋）/ 外套と襟巻きは嵐の青灰の毛 / 胴と脚は焦げ茶の毛 / 帯・袋・紐は革 / 角は象牙に暗い節 /
光る所は紐の雷石と、そのまわりの火花の板だけ（黄と白）。目は光らせない（琥珀に横長の瞳）。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror, build, seg, face_wh  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/bolt_slinger_lowpoly.geo.json'
PPU = 2

MATS = {
    'hd': {'ramp': ['#5e5b55', '#6e6b64', '#7f7b73', '#908c83', '#a29d93', '#b3aea4', '#c4c0b6', '#d4d0c7'], 'pat': 'plain', 'noise': 0.3},
    'gr': {'ramp': ['#262a33', '#2e333d', '#373d48', '#414854', '#4c5461', '#58606e', '#656e7c', '#737c8b'], 'pat': 'plain', 'noise': 0.3},
    'fu': {'ramp': ['#2a221d', '#332a23', '#3d322a', '#473b31', '#524439', '#5e4e41', '#6a584a', '#766354'], 'pat': 'plain', 'noise': 0.3},
    'le': {'ramp': ['#2c1a10', '#382214', '#452a19', '#52331f', '#5f3c25', '#6c462c', '#795033', '#865a3a'], 'pat': 'plain', 'noise': 0.3},
    'hn': {'ramp': ['#7a6e58', '#8c806a', '#9e927b', '#b0a48c', '#c0b59d', '#cfc5ae', '#ddd4bf', '#e9e2cf'], 'pat': 'plain', 'noise': 0.2},
    'dk': {'ramp': ['#121214', '#18181b', '#1f1f23', '#26262b', '#2e2e34', '#36363d', '#3f3f47', '#484851'], 'pat': 'plain', 'noise': 0.2},
    'st': {'ramp': ['#b88a10', '#cf9e18', '#e2b424', '#f0c838', '#fbd950', '#ffe774', '#fff29e', '#fffbd0'], 'pat': 'plain', 'noise': 0.3, 'glow': True},
    'cl': {'ramp': ['#000000'] * 8, 'pat': 'clear'},
}

P = {
    'k': '#0e0e10', 'D': '#26262b', 'h': '#908c83', 'H': '#d4d0c7', 'W': '#ebe8e0', 'a': '#c98a1e', 'A': '#e8b040',
    'g': '#373d48', 'G': '#656e7c', 'q': '#8794a6', 'f': '#3d322a', 'F': '#6a584a',
    'l': '#452a19', 'L': '#795033', 'm': '#a07448', 'n': '#6e6450', 'N': '#e9e2cf',
    'o': '#d39a16', 'y': '#ffd83a', 'Y': '#fff6c0',
}


def px(box, face):
    i = ('north', 'south', 'east', 'west', 'up', 'down').index(face)
    return face_wh(box, PPU)[i]


def paint(box, faces, fn, glow=''):
    for f in faces:
        w, h = px(box, f)
        box.art[f] = ([''.join(fn(x, y, w, h) for x in range(w)) for y in range(h)], P, glow)
    return box


def head():
    skull = Box('skull', 'head', [-2.4, 22.6, -3.2], [2.4, 28.0, 1.6], 'hd')
    # 横: 前の上に琥珀の目（横長の瞳）、後ろへ毛の流れ
    eye = lambda x, y, w, h: ('a' if (y == 3 and x in (1, 3)) else 'k' if (y == 3 and x == 2) else 'A' if (y == 2 and 1 <= x <= 3) else
                              'D' if (y == 4 and 1 <= x <= 3) else '.')
    paint(skull, ('west',), eye)
    paint(skull, ('east',), lambda x, y, w, h: eye(w - 1 - x, y, w, h))
    skull.art['north'] = (['hhhhhhhhhh', 'hhhhhhhhhh', 'AAhhhhhhAA', 'akahhhhaka', 'DDDhhhhDDD', 'hhhhhhhhhh'] + ['hhhhhhhhhh'] * 6, P, '')
    paint(skull, ('up',), lambda x, y, w, h: 'H' if abs(x - (w - 1) / 2) < 1.1 else '.')
    snout = Box('snout', 'head', [-1.6, 22.4, -7.6], [1.6, 25.8, -2.8], 'hd', rot=[-10, 0, 0], pivot=[0, 25.0, -3.0])
    snout.art['north'] = (['hHHHHh', 'hhHHhh', 'hhhhhh', 'hkhhkh', 'hhhhhh', 'hhhhhh', 'WWWWWW'], P, '')
    paint(snout, ('up',), lambda x, y, w, h: 'H' if 2 <= x <= 3 else '.')
    paint(snout, ('east', 'west'), lambda x, y, w, h: 'k' if y == h - 2 and x < w - 2 else 'W' if y == h - 1 else '.')
    beard = Box('beard', 'head', [0, 18.8, -6.2], [0, 22.8, -3.2], 'cl', rim=False)
    BEARD = ['HHHHHH', 'HHHHHh', '.HHHh.', '.HHHh.', '..HH..', '..Hh..', '..H...', '..h...']
    beard.art = {'east': (BEARD, P, ''), 'west': ([ln[::-1] for ln in BEARD], P, '')}
    beard2 = Box('beard_x', 'head', [-1.2, 18.8, -4.8], [1.2, 22.8, -4.8], 'cl', rim=False,
                 art={'north': (['HHHHH', 'HHHHh', '.HHh.', '.HHh.', '..H..', '..H..', '..h..', '.....'], P, ''),
                      'south': (['HHHHH', 'hHHHH', '.hHH.', '.hHH.', '..H..', '..H..', '..h..', '.....'], P, '')})
    ear = Box('ear_l', 'head', [2.2, 25.2, -1.4], [4.6, 26.2, 0.2], 'hd', rot=[0, 0, -20], pivot=[2.2, 26.0, -0.6])
    ear.art['north'] = (['hhhhh', 'FFFFh'], P, '')
    # 巻いた角: 頭の上から後ろへ上がり、外へ回って前へ下りる（4 節。先ほど細く）
    pts = [(1.6, 27.2, -0.4), (2.6, 29.4, 1.4), (4.4, 29.0, 3.4), (5.4, 26.8, 3.0), (5.0, 24.8, 1.0), (4.2, 24.2, -0.6)]
    th = [2.0, 1.8, 1.6, 1.3, 1.0]
    horns = []
    for i in range(len(pts) - 1):
        hb = seg(f'horn{i}_l', 'head', pts[i], pts[i + 1], th[i], th[i], 'hn')
        hb.tiles = [(('north', 'south', 'up', 'down'), ['N...'] * 6, P, '', 0)]
        horns.append(hb)
    out = [skull, snout, beard, beard2, ear, mirror(ear, 'ear_r')]
    for hb in horns:
        out += [hb, mirror(hb, hb.name[:-2] + '_r')]
    return out


def torso():
    lean = dict(rot=[8, 0, 0], pivot=[0, 12.0, 0])
    chest = Box('chest', 'body', [-4.0, 12.4, -2.6], [4.0, 21.2, 2.6], 'fu', **lean)
    # 前: 革の胸当ての帯が斜めに 1 本（左肩から右腰）と、腹の明るい毛
    paint(chest, ('north',), lambda x, y, w, h: 'L' if abs((w - 1 - x) - y * w / h) < 1.2 else 'l' if abs((w - 1 - x) - y * w / h) < 2.0
          else 'F' if 4 <= x <= w - 5 and y > h // 2 else '.')
    paint(chest, ('south',), lambda x, y, w, h: 'L' if abs(x - y * w / h) < 1.2 else 'l' if abs(x - y * w / h) < 2.0 else '.')
    ruff = Box('ruff', 'body', [-4.6, 19.4, -3.4], [4.6, 22.8, 3.4], 'gr', **lean)
    paint(ruff, ('north', 'south', 'east', 'west'), lambda x, y, w, h: 'q' if y == 0 else '.')
    cloak = Box('cloak', 'body', [-4.4, 10.0, 2.6], [4.4, 20.0, 3.6], 'gr', rot=[14, 0, 0], pivot=[0, 20.0, 3.0])
    paint(cloak, ('south',), lambda x, y, w, h: 'q' if y == 0 else 'g' if x in (w // 3, w - 1 - w // 3) and y > 2 else '.')
    hem_c = Box('cloak_hem', 'body', [-4.4, 7.6, 3.6], [4.4, 10.2, 3.6], 'cl', rim=False, rot=[14, 0, 0], pivot=[0, 20.0, 3.0])
    HEM = ['GGGGGGGGGGGGGGGGG', 'gggggggggggggggggg'[:17], 'ggggg.ggggg.ggggg', 'gggg...ggg...gggg', '.gg.....g.....gg.']
    hem_c.art = {'south': (HEM, P, ''), 'north': ([ln[::-1] for ln in HEM], P, '')}
    belt = Box('belt', 'body', [-4.2, 11.6, -2.8], [4.2, 13.0, 2.8], 'le')
    belt.tiles = [(('north', 'south', 'east', 'west'), ['m', 'l', 'l'], P, '', 0)]
    buckle = Box('buckle', 'body', [-0.8, 11.4, -3.2], [0.8, 13.2, -2.8], 'hn')
    skirt = Box('skirt_f', 'body', [-3.8, 8.8, -2.9], [3.8, 11.8, -2.9], 'cl', rim=False)
    SK = ['FFFFFFFFFFFFFFF', 'fffffffffffffff', 'ffff.fffff.ffff', 'fff...fff...fff', '.f.....f.....f.', '...............']
    skirt.art = {'north': (SK, P, ''), 'south': (SK, P, '')}
    # 石の袋: 左の腰に大、右の腰に小（片側だけにしない）
    bag = Box('bag_l', 'body', [4.0, 8.8, -2.4], [6.0, 12.4, 0.6], 'le')
    paint(bag, ('north', 'east', 'south'), lambda x, y, w, h: 'm' if y == 1 else 'l' if y == 2 else '.')
    bag_top = Box('bag_l_stones', 'body', [4.3, 12.4, -2.0], [5.7, 13.0, 0.2], 'hd')
    bag_r = Box('bag_r', 'body', [-5.4, 9.6, 0.0], [-4.0, 12.0, 2.2], 'le')
    paint(bag_r, ('north', 'west', 'south'), lambda x, y, w, h: 'm' if y == 1 else '.')
    return [chest, ruff, cloak, hem_c, belt, buckle, skirt, bag, bag_top, bag_r]


def arm(tag, bone, sx):
    """sx = +1 左 / -1 右。肩から肘を少し後ろ、前腕は前へ"""
    x = 5.3 * sx
    b = [
        seg(f'{tag}_up', bone, (x, 21.2, 0.0), (x * 1.02, 14.6, 0.6), 2.8, 2.8, 'gr'),
        seg(f'{tag}_lo', bone, (x * 1.02, 15.0, 0.6), (x * 1.04, 10.2, -0.8), 2.2, 2.2, 'fu'),
        Box(f'{tag}_wrap', bone, [x * 1.04 - 1.25, 10.8, -1.3], [x * 1.04 + 1.25, 12.6, 0.9], 'le'),
        Box(f'{tag}_hand', bone, [x * 1.04 - 1.0, 9.0, -1.8], [x * 1.04 + 1.0, 10.8, 0.0], 'dk'),
    ]
    b[2].tiles = [(('north', 'south', 'east', 'west'), ['m', 'l', 'l', 'l'], P, '', 0)]
    paint(b[0], ('north', 'south', 'east', 'west'), lambda xx, y, w, h: 'q' if xx == w - 1 else '.')
    return b


def sling():
    """骨 stone（右手の下）: 2 本の紐・革の受け・雷石・火花の十字の板"""
    cx, cz = -5.5, -0.9
    b = [
        Box('cord_a', 'stone', [cx - 0.9, 7.6, cz - 0.2], [cx - 0.5, 9.6, cz + 0.2], 'le', rim=False),
        Box('cord_b', 'stone', [cx + 0.5, 7.6, cz - 0.2], [cx + 0.9, 9.6, cz + 0.2], 'le', rim=False),
        Box('cradle', 'stone', [cx - 1.3, 6.4, cz - 1.1], [cx + 1.3, 7.6, cz + 1.1], 'le'),
        Box('bolt_stone', 'stone', [cx - 0.9, 6.0, cz - 0.9], [cx + 0.9, 7.8, cz + 0.9], 'st'),
    ]
    SP = ['y.....y', '.y...y.', '..YyY..', '..yYy..', '..YyY..', '.y...y.', 'y.....y']
    for i, ry in enumerate((45, -45)):
        b.append(Box(f'spark{i}', 'stone', [cx, 4.4, cz - 2.4], [cx, 9.2, cz + 2.4], 'cl', rim=False, rot=[0, ry, 0], pivot=[cx, 6.9, cz],
                     art={'east': (SP, P, 'oyY'), 'west': (SP, P, 'oyY')}))
    return b


def leg(tag, bone, sx):
    """山羊の脚: 腿は前へ下りて膝、脛は後ろへ下りて踵、そこから前へ蹄"""
    x = 2.3 * sx
    b = [
        seg(f'{tag}_th', bone, (x, 12.0, 0.0), (x, 6.8, -2.0), 3.4, 3.2, 'fu'),
        seg(f'{tag}_sh', bone, (x, 7.2, -2.0), (x, 2.6, 1.2), 2.2, 2.2, 'fu'),
        seg(f'{tag}_pa', bone, (x, 2.8, 1.2), (x, 0.9, -0.6), 1.6, 1.6, 'hd'),
        Box(f'{tag}_hoof', bone, [x - 1.1, 0.0, -2.0], [x + 1.1, 1.3, 0.4], 'dk'),
    ]
    paint(b[3], ('north',), lambda xx, y, w, h: 'k' if xx == w // 2 else 'G' if y == 0 else '.')
    return b


def model():
    return head() + torso() + arm('arm_l', 'arm_l', 1) + arm('arm_r', 'arm_r', -1) + sling() + \
        leg('leg_l', 'leg_l', 1) + leg('leg_r', 'leg_r', -1)


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    r = build(model(), MATS, BONES, out / 'bolt_slinger_F.geo.json', out / 'bolt_slinger_F.png', PPU,
              'geometry.bolt_slinger_lowpoly', glow_png=out / 'bolt_slinger_glow.png')
    print(r)
