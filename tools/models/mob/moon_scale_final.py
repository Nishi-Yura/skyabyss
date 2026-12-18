# -*- coding: utf-8 -*-
"""月秤（moon_scale）の箱のラフ（12/02、手順 1 の組 moon03）。
  python -I tools/models/mob/moon_scale_final.py <出力フォルダ>
月の土地・上弦の崖の主（doc 46 の 4.4、選んだ案 A「天秤を担ぐ巨人」）。皿を傾けて人を滑らせ、錘を落とし、跳んで皿を叩き割る。前は -Z。骨は今の geo のまま。
形: 前かがみの石の巨人。胸と肩が高く、頭は肩より低く前へ突き出る。肩に長い棹（骨 beam）を担ぎ、真ん中に天秤の針が立ち、両端から鎖で岩の皿。
腕は長く垂れ、拳は大きい（右の拳がより大きい）。顔は三日月の仮面（左へ張り出す非対称）。肩・腕・膝に淡い月の岩（左肩が大きい）。
色: 体は暗い藤灰の石（板の継ぎ目に明るい縁）/ 月の岩と仮面は骨の白 / 棹と針は古い青銅 / 光る所は背の月の結晶だけ（doc 46 の「背の光る結晶」）。
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror, build  # noqa: E402
from ash_kit import draw, check, rod_x, rod_z  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/moon_scale_lowpoly.geo.json'

MATS = {
    'st': {'ramp': ['#232335', '#2e2e44', '#3a3a54', '#474766', '#555578', '#64648a', '#76769c', '#8a8aae'], 'pat': 'plain', 'noise': 0.25},
    's2': {'ramp': ['#1a1a28', '#222234', '#2c2c40', '#36364e', '#41415c', '#4d4d6a', '#5a5a7a', '#68688a'], 'pat': 'plain', 'noise': 0.3},
    'mr': {'ramp': ['#5a5860', '#6a6870', '#7b7980', '#8c8a90', '#9e9ca0', '#b0aeb0', '#c2c0be', '#d4d2cc'], 'pat': 'plain', 'noise': 0.4},
    'mk': {'ramp': ['#8c887c', '#a09c90', '#b3afa2', '#c5c1b4', '#d5d2c5', '#e3e0d4', '#efece2', '#faf8f0'], 'pat': 'plain', 'noise': 0.2},
    'br': {'ramp': ['#2a1e12', '#3a2a18', '#4e3920', '#634a2a', '#7a5d36', '#927244', '#ab8954', '#c4a066'], 'pat': 'metal', 'noise': 0.3},
    'ch': {'ramp': ['#141418', '#1c1c22', '#25252c', '#2f2f38', '#3a3a44', '#464652', '#545460', '#62626e'], 'pat': 'plain', 'noise': 0.2},
    'pr': {'ramp': ['#2a2622', '#35302b', '#413b35', '#4e4740', '#5b534b', '#686057', '#766d63', '#857b70'], 'pat': 'plain', 'noise': 0.25},
    'cr': {'ramp': ['#3a5a9a', '#4a6eb0', '#5c84c4', '#729ad4', '#8cb2e2', '#a8caee', '#c6def8', '#e8f4ff'], 'pat': 'crystal', 'noise': 0.2, 'glow': True},
}
P = {
    'k': '#121220', 'd': '#2a2a40', 'L': '#9a9abc', 'l': '#76769c',
    'm': '#cfccc4', 'M': '#eeebe0', 'c': '#7c7a7e', 'C': '#5a585c',
    'b': '#c4a066', 'B': '#634a2a', 'i': '#3a3a44', 'I': '#62626e',
    'e': '#0c0c14', 'p': '#2a2622',
}


def plates(step=6, off=0):
    """石の板の継ぎ目: 横の暗い線と、その上の明るい縁（rule 5）。縦の継ぎ目は段ごとにずらす"""
    def fn(x, y, w, h):
        r = (y + off) % step
        if r == 0:
            return 'k'
        if r == 1:
            return 'L'
        row = (y + off) // step
        if (x + row * 5) % 13 == 0:
            return 'd'
        return '.'
    return fn


def crater(x, y, w, h):
    """月の岩のくぼみ（大きい面にだけ 1 つ。上の縁が暗く下の縁が明るい）"""
    if min(w, h) < 8:
        return '.'
    for cx, cy, r in ((w * 0.62, h * 0.55, min(w, h) * 0.3),):
        d = math.hypot(x - cx, y - cy)
        if d < r - 1.0:
            return 'c'
        if d < r:
            return 'C' if y < cy else 'M'
    return '.'


def rock(name, bone, c, s, rot=None):
    b = Box(name, bone, [c[0] - s[0] / 2, c[1] - s[1] / 2, c[2] - s[2] / 2], [c[0] + s[0] / 2, c[1] + s[1] / 2, c[2] + s[2] / 2], 'mr',
            rot=rot, pivot=list(c) if rot else None)
    for f in ('north', 'south', 'east', 'west', 'up'):
        draw(b, f, crater, P)
    # 重ねる小さい岩（少し外へずらして回す）
    c2 = [c[0] + s[0] * 0.28, c[1] + s[1] * 0.32, c[2] - s[2] * 0.22]
    s2 = [s[0] * 0.62, s[1] * 0.6, s[2] * 0.62]
    r2 = [(rot or [0, 0, 0])[0] + 8, (rot or [0, 0, 0])[1] + 28, (rot or [0, 0, 0])[2] - 12]
    b2 = Box(name + 'b', bone, [c2[i] - s2[i] / 2 for i in range(3)], [c2[i] + s2[i] / 2 for i in range(3)], 'mr', rot=r2, pivot=c2)
    return [b, b2]


def body():
    b = []
    pel = Box('pelvis', 'body', [-8.0, 19.0, -5.0], [8.0, 27.0, 6.0], 's2')
    b.append(pel)
    belly = Box('belly', 'body', [-9.5, 25.0, -7.0], [9.5, 36.0, 7.0], 'st')
    for f in ('north', 'south', 'east', 'west'):
        draw(belly, f, plates(9, 4), P)
    b.append(belly)
    chest = Box('chest', 'body', [-11.5, 33.0, -9.5], [11.5, 46.0, 6.5], 'st', rot=[14, 0, 0], pivot=[0, 34.0, 0])
    for f in ('east', 'west', 'south'):
        draw(chest, f, plates(10, 3), P)
    # 胸の前: 三日月の刻み（月の岩の色）。背にも同じ刻み（両面）
    def moon_mark(x, y, w, h):
        cx, cy = w / 2, h * 0.45
        d1 = math.hypot(x - cx, y - cy)
        d2 = math.hypot(x - cx - 3.0, y - cy + 1.5)
        if d1 < 7.5 and d2 > 6.5:
            return 'm' if d1 < 6.6 else 'k'
        r = (y + 3) % 10
        return 'k' if r == 0 else 'L' if r == 1 else '.'
    draw(chest, 'north', moon_mark, P)
    b.append(chest)
    # 肩の瘤（背の上、棹の後ろ）
    hump = Box('hump', 'body', [-8.5, 43.0, 1.5], [8.5, 49.5, 9.0], 'st', rot=[-10, 0, 0], pivot=[0, 43.0, 1.5])
    for f in ('east', 'west', 'south'):
        draw(hump, f, plates(7, 2), P)
    b.append(hump)
    b.append(Box('collar', 'body', [-10.0, 43.0, -3.0], [10.0, 45.2, 3.0], 's2'))
    # 背の月の結晶（光る）: 中心から右へずれた大小 4 本
    for i, (x, z, h, w, rx, rz) in enumerate(((2.5, 5.5, 11.0, 3.2, -18, -8), (-1.5, 6.0, 7.5, 2.6, -24, 14), (5.8, 4.0, 6.0, 2.2, -8, -26),
                                              (0.5, 8.2, 5.0, 2.0, -40, 4))):
        b.append(Box(f'crystal{i}', 'body', [x - w / 2, 48.0, z - w / 2], [x + w / 2, 48.0 + h, z + w / 2], 'cr',
                     rot=[rx, 0, rz], pivot=[x, 48.5, z]))
    b += (rock('back_rock', 'body', (-4.5, 48.8, 4.6), (5.0, 3.4, 5.0), rot=[-10, 0, 8]))
    return b


def head():
    b = []
    h = Box('skull', 'head', [-5.5, 37.0, -19.0], [5.5, 47.0, -7.0], 'st')
    face = []
    for y in range(20):
        row = ''
        for x in range(22):
            if y in (8, 9) and x in (14, 15, 16):
                row += 'e'          # 仮面に隠れない右の目の穴
            elif y >= 16 and x % 3 == 1:
                row += 'k'          # 下あごの歯の溝
            elif y == 15:
                row += 'L'
            else:
                row += '.'
        face.append(row)
    h.art['north'] = (face, P, '')
    b.append(h)
    b.append(Box('brow', 'head', [-6.2, 43.6, -19.8], [6.2, 47.2, -15.0], 'st'))
    b.append(Box('jaw', 'head', [-4.8, 35.4, -18.2], [4.8, 37.6, -9.0], 's2'))
    # 三日月の仮面: 左へ張り出す弧（太い真ん中・細い先）。頭の前に重ねる
    cx, cy, R = 1.6, 41.6, 8.4
    angs = [100, 128, 156, 184, 212, 240, 268]
    thick = [1.4, 2.4, 3.2, 3.6, 3.2, 2.4, 1.4]
    for i in range(len(angs) - 1):
        a0, a1 = math.radians(angs[i]), math.radians(angs[i + 1])
        p0 = [cx + R * math.cos(a0), cy + R * math.sin(a0), -19.7]
        p1 = [cx + R * math.cos(a1), cy + R * math.sin(a1), -19.7]
        t = (thick[i] + thick[i + 1]) / 2
        seg = rod_z(f'mask{i}', 'head', p0, p1, 2.0, t, 'mk')
        b.append(seg)
    return b


def arm(side):
    """左の腕（-X）。右は鏡にして拳を大きくする"""
    b = []
    t = 'l'
    b += (rock(f'sh_rock_{t}', 'arm_l', (-13.5, 46.0, -2.0), (9.0, 7.0, 10.0), rot=[0, 0, 12]))
    b += (rock(f'sh_rock2_{t}', 'arm_l', (-16.5, 49.0, 1.0), (5.0, 4.4, 5.0), rot=[10, 20, 20]))
    b.append(Box(f'shoulder_{t}', 'arm_l', [-15.0, 38.0, -6.5], [-7.5, 46.0, 3.5], 'st'))
    ua = rod_z(f'upper_{t}', 'arm_l', [-12.0, 42.0, -2.0], [-16.0, 29.0, -2.0], 7.0, 6.4, 'st')
    for f in ('north', 'south', 'up', 'down'):
        draw(ua, f, plates(9, 2), P)
    b.append(ua)
    b.append(Box(f'elbow_{t}', 'arm_l', [-19.5, 26.5, -6.0], [-12.5, 32.5, 2.0], 's2'))
    fa = rod_x(f'fore_{t}', 'arm_l', [-16.0, 30.0, -2.0], [-16.5, 17.0, -11.0], 7.6, 7.6, 'st')
    b.append(fa)
    b += (rock(f'fore_rock_{t}', 'arm_l', (-20.0, 24.5, -4.5), (3.0, 5.0, 4.0), rot=[-24, 0, 0]))
    fist = Box(f'fist_{t}', 'arm_l', [-20.5, 10.5, -16.5], [-12.0, 18.5, -8.0], 'st')
    draw(fist, 'north', lambda x, y, w, h: 'k' if (y == 5 or (y < 5 and x % (w // 4) == 0)) else 'm' if y < 5 else '.', P)
    b.append(fist)
    return b


def legs():
    b = []
    b.append(Box('thigh_l', 'leg_l', [-11.0, 11.0, -5.0], [-2.5, 24.0, 4.5], 'st', rot=[10, 0, 0], pivot=[-6.0, 22.0, 0]))
    b += (rock('knee_rock_l', 'leg_l', (-6.8, 12.0, -6.2), (6.0, 5.0, 3.0), rot=[-10, 0, 0]))
    b.append(Box('shin_l', 'leg_l', [-10.5, 2.5, -3.5], [-3.0, 14.0, 4.0], 'st', rot=[-6, 0, 0], pivot=[-6.0, 13.0, 0]))
    b.append(Box('foot_l', 'leg_l', [-11.5, 0.0, -9.5], [-2.0, 4.0, 4.5], 's2'))
    for i, x in enumerate((-10.0, -6.8, -3.6)):
        b.append(Box(f'toe{i}_l', 'leg_l', [x - 1.2, 0.0, -11.6], [x + 1.2, 2.4, -9.0], 'mr'))
    return b


def beam():
    b = []
    pole = Box('pole', 'beam', [-32.0, 44.8, -1.3], [32.0, 47.6, 1.3], 'br')
    for f in ('north', 'south', 'up', 'down'):
        draw(pole, f, lambda x, y, w, h: 'b' if x % 16 in (0, 1) else 'B' if x % 16 == 2 else '.', P)
    b.append(pole)
    b.append(Box('hub', 'beam', [-2.4, 44.0, -2.4], [2.4, 48.6, 2.4], 'br'))
    # 天秤の針（上へ）と先の三日月
    b.append(Box('needle', 'beam', [-0.7, 48.4, -0.7], [0.7, 58.0, 0.7], 'br'))
    for i, (a0, a1) in enumerate(((200, 250), (250, 290), (290, 340))):
        r = 3.2
        p0 = [r * math.cos(math.radians(a0)), 60.6 + r * math.sin(math.radians(a0)), 0]
        p1 = [r * math.cos(math.radians(a1)), 60.6 + r * math.sin(math.radians(a1)), 0]
        b.append(rod_z(f'needle_moon{i}', 'beam', p0, p1, 1.4, 1.4 if i == 1 else 1.0, 'br'))
    # 端（左）: 握り玉・鎖 4 本・岩の皿。右は鏡
    X = -32.0
    b.append(Box('knob_l', 'beam', [X - 2.2, 44.0, -2.2], [X + 1.6, 48.4, 2.2], 'br'))
    for i, (bx, bz) in enumerate(((X - 4.6, 0.0), (X + 4.6, 0.0))):
        b.append(rod_z(f'chain{i}_l', 'beam', [X, 45.0, 0.0], [bx, 37.0, bz], 0.8, 0.8, 'ch'))
    for i, bz in enumerate((-4.6, 4.6)):
        b.append(rod_x(f'chainz{i}_l', 'beam', [X, 45.0, 0.0], [X, 37.0, bz], 0.8, 0.8, 'ch'))
    pan = Box('pan_l', 'beam', [X - 5.8, 35.0, -5.8], [X + 5.8, 37.4, 5.8], 'pr')
    draw(pan, 'up', lambda x, y, w, h: 'M' if x in (0, w - 1) or y in (0, h - 1) else 'p' if x in (1, w - 2) or y in (1, h - 2) else '.', P)
    b.append(pan)
    b.append(Box('pan_base_l', 'beam', [X - 4.2, 33.4, -4.2], [X + 4.2, 35.2, 4.2], 'pr'))
    b.append(Box('pan_rim_l', 'beam', [X - 6.2, 36.6, -6.2], [X + 6.2, 37.6, 6.2], 'mr'))
    return b


def model():
    b = body() + head() + beam() + legs() + arm('l')
    by = {x.name: x for x in b}
    out = list(b)
    for x in b:
        if x.bone in ('arm_l', 'leg_l') or (x.bone == 'beam' and x.name.endswith('_l')):
            nb = {'arm_l': 'arm_r', 'leg_l': 'leg_r'}.get(x.bone, x.bone)
            out.append(mirror(x, x.name[:-2] + '_r' if x.name.endswith('_l') else x.name.replace('_l', '_r'), nb))
    # 右の拳はより大きく、右肩の月の岩は小さく（非対称）
    for x in out:
        if x.name == 'fist_r':
            x.frm = [10.5, 9.0, -18.0]
            x.to = [21.0, 19.0, -7.0]
    out = [x for x in out if not x.name.startswith('sh_rock2_r') and x.name != 'sh_rock_rb']
    for x in out:
        if x.name == 'fist_r':
            draw(x, 'north', lambda xx, y, w, h: 'k' if (y == 6 or (y < 6 and xx % (w // 4) == 0)) else 'm' if y < 6 else '.', P)
        if x.name.startswith('sh_rock') or x.name.startswith('fore_rock') or x.name.startswith('knee_rock'):
            for f in ('north', 'south', 'east', 'west', 'up'):
                draw(x, f, crater, P)
    return out


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    m = model()
    check(m, MATS)
    r = build(m, MATS, BONES, out / 'moon_scale_F.geo.json', out / 'moon_scale_F.png', 2,
              'geometry.moon_scale_lowpoly', glow_png=out / 'moon_scale_glow.png')
    print(r)
