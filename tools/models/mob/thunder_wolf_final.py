# -*- coding: utf-8 -*-
"""雷狼（thunder_wolf）の箱の模型のラフ（12/02、手順 1）。
  python -I tools/models/mob/thunder_wolf_final.py <出力フォルダ>
嵐の高地の夜に群れで走る、帯電した毛の狼。群れの一頭が吠えると雷が落ちる（doc 44）。前は -Z、左は +X。骨は今の geo のまま。
形: 肩が高く腰が低い前のめりの構え・深い胸・長い鼻づらと大きな立ち耳・首から肩へ逆立つギザギザの鬣（透ける板 3 枚）・
    頬の毛の房・節ごとに角度を変えた脚と白い大きな爪・後ろ下へ流れる太い尾（先は稲妻の形に折れる透ける板 2 枚）。
色: 体は青みの灰（背は黒に近い鞍の模様、境はジグザグ）/ 胸・腹・頬は明るい灰白 / 胴と腰の脇腹に雷のジグザグの淡い帯 / 爪・牙・唇の線は骨の白 /
    光る所は逆立った鬣の毛先（雷の黄）だけ。目は黄色（光らない）。
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror, build, face_wh, FACES  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/thunder_wolf_lowpoly.geo.json'
PPU = 2

MATS = {
    'fu': {'ramp': ['#1e2430', '#283040', '#323c4e', '#3e4a5e', '#4b586d', '#59677d', '#68778d', '#7a899e'], 'pat': 'plain', 'noise': 0.35},
    'dk': {'ramp': ['#0f1218', '#151a22', '#1b212b', '#212834', '#28303d', '#2f3846', '#36404f', '#3e4958'], 'pat': 'plain', 'noise': 0.3},
    'wh': {'ramp': ['#7d8794', '#8e98a4', '#9fa8b3', '#afb7c1', '#bec5cd', '#cbd1d8', '#d8dde2', '#e6eaee'], 'pat': 'plain', 'noise': 0.3},
    'bn': {'ramp': ['#8f8a7a', '#a39e8c', '#b6b19f', '#c7c3b2', '#d6d3c4', '#e2e0d3', '#eceae0', '#f6f5ee'], 'pat': 'plain', 'noise': 0.2},
    'nz': {'ramp': ['#07080b', '#0b0d12', '#101319', '#151920', '#1a1f28', '#202631', '#262d3a', '#2d3544'], 'pat': 'plain', 'noise': 0.2},
    'cl': {'ramp': ['#000000'] * 8, 'pat': 'clear'},
}

P = {
    'k': '#0b0d12', 'D': '#151a22', 'd': '#212834', 'g': '#3e4a5e', 's': '#59677d', 'S': '#7a899e', 'L': '#9fb0c6',
    'b': '#cbd1d8', 'B': '#afb7c1', 'w': '#f2f3f0', 'W': '#c7c3b2', 'r': '#5a1a1c', 'R': '#7a2a28',
    'e': '#f2c84a', 'y': '#ffe066', 'Y': '#fff8d0', 'o': '#d9a52a',
}
GLOW = 'yY'


def tri(x, period, amp):
    """三角波（0..amp）。ジグザグの模様に使う"""
    t = x % period
    half = period / 2.0
    return amp * (t / half if t < half else (period - t) / half)


def fsize(box, face):
    return dict(zip(FACES, face_wh(box, PPU)))[face]


def paint(box, face, fn, glow=GLOW):
    """面の大きさ（w, h）を確かめて、fn(x, y, w, h) -> 字 で絵を作る（大きさが合わず切られるのを防ぐ）"""
    w, h = fsize(box, face)
    lines = [''.join(fn(x, y, w, h) for x in range(w)) for y in range(h)]
    box.art[face] = (lines, P, glow)
    return box


def rod(name, bone, a, b, w, d, mat, over=0.6, **kw):
    """a から b へ伸びる角材を X だけで回して置く（脚・尾など Y-Z の面で傾く部品。seg だと断面が転がるため）。
    w = X の幅、d = Z の厚さ。両端を over だけ伸ばして親・次の節に沈める。x は a と b の平均。"""
    dy, dz = b[1] - a[1], b[2] - a[2]
    ln = math.hypot(dy, dz)
    x = (a[0] + b[0]) / 2
    if dy <= 0:   # 下へ伸びる: 下向きの箱を、下の端が +Z へ行く向きを + として回す
        th = math.degrees(math.atan2(dz, -dy))
        frm, to = [x - w / 2, a[1] - ln - over, a[2] - d / 2], [x + w / 2, a[1] + over, a[2] + d / 2]
    else:         # 上へ伸びる: 上の端が -Z へ行く向きが +
        th = math.degrees(math.atan2(-dz, dy))
        frm, to = [x - w / 2, a[1] - over, a[2] - d / 2], [x + w / 2, a[1] + ln + over, a[2] + d / 2]
    return Box(name, bone, frm, to, mat, rot=[round(th, 2), 0, 0], pivot=[x, a[1], a[2]], **kw)


# ---- 模様 ----

def flank(x, y, w, h, front_left=True, belly_rows=3, bolt_on=True):
    """脇腹: 上は黒い鞍（境はジグザグ）、中ほどに淡い雷の帯、下は明るい腹"""
    xx = x if front_left else w - 1 - x
    edge = 4 + int(tri(xx, 8, 3))
    if y < edge - 1:
        return 'D'
    if y == edge - 1:
        return 'd'
    bolt = edge + 5 + int(tri(xx + 4, 8, 3))
    if bolt_on and bolt <= y <= bolt + 1:
        return 'L'
    if y >= h - belly_rows:
        return 'b' if y > h - belly_rows else 'B'
    return '.'


def back_top(x, y, w, h):
    """背の上（上が前）: 黒い鞍の中に、背骨に沿う細い淡い線"""
    if x in (w // 2 - 1, w // 2):
        return 'g'
    if x == 0 or x == w - 1:
        return 'd'
    return 'D'


def mane_plate(x, y, w, h):
    """逆立つ鬣の板（東・西の面）: 大きな不揃いの歯のようなギザギザの毛束。毛先の 2 画素だけが雷の黄に光る"""
    per = 13
    k = x // per
    hk = (1.0, 0.72, 0.92, 0.6, 0.84, 0.66, 0.78)[k % 7]
    # 前と後ろの端は低く（肩の上で盛り上がる山）
    hump = 1.0 - abs((x + 0.5) / w - 0.4) * 1.1
    hk *= max(0.35, hump)
    t = (x % per) / (per - 1)
    peak = 1.0 - abs(t - 0.62) / 0.62    # 毛束は後ろへ流れる（頂きが後ろ寄り）
    top = int(h - h * hk * max(0.0, peak))
    if y < top or peak <= 0.05:
        return '.'
    if y <= top + 1 and peak > 0.6:
        return 'Y' if y == top else 'y'
    if y <= top + 2:
        return 'L'
    if y < h * 0.7:
        return 'S' if (x % per) < 2 else 's'
    return 'g'


def ruff(x, y, w, h):
    """頬の毛の房（東の面、左が後ろ）: 後ろと下へ尖る房"""
    # 3 つの房の尖り
    k = (y * 3) // max(1, h)
    tip = int(w * (0.45 + 0.18 * k))
    if x > tip - int(tri(y, 4, 2)):
        return '.'
    return 'b' if x > 1 else 'B'


def tail_plate(x, y, w, h):
    """尾の先の稲妻（東の面、左が前・上が付け根）: 太い房が下で二度折れる。縁は明るい灰"""
    # 中心線: 下へ行くほどジグザグに折れる
    seg = y * 3 // h
    cx = w * (0.35 + 0.3 * (seg % 2)) + (y % (h // 3 + 1)) * (0.5 if seg % 2 == 0 else -0.5)
    half = w * 0.34 * (1.0 - y / (h * 1.4))
    if abs(x - cx) > half:
        return '.'
    if abs(x - cx) > half - 1.2:
        return 'L'
    return 'd' if y < h * 0.4 else ('g' if y < h * 0.75 else 's')


def face_n(x, y, w, h):
    """頭の前（鼻づらの後ろに見える額と目）: 眉の下の黄色い目、額の淡い菱"""
    cx = (w - 1) / 2
    if y in (h // 2 - 1, h // 2) and abs(abs(x - cx) - w * 0.32) < 1.1:
        return 'e' if y == h // 2 - 1 else 'k'
    if y == h // 2 - 2 and abs(abs(x - cx) - w * 0.32) < 1.6:
        return 'k'
    if y < 3 and abs(x - cx) < 2 - y * 0.6:
        return 'L'
    return '.'


def side_head(x, y, w, h):
    """頭の横（左が前）: 眉の下の細い黄色い目、頬の下の白"""
    if y in (4, 5) and 0 <= x <= 2:
        return 'e' if y == 4 and x < 2 else 'k'
    if y == 3 and x <= 3:
        return 'k'
    if y > h - 4:
        return 'b'
    if y < 2:
        return 'D'
    return '.'


def muzzle_side(x, y, w, h, front_left=True):
    xx = x if front_left else w - 1 - x
    if y == h - 1:
        return 'w'   # 唇の白い線
    if y == h - 2:
        return 'k'
    if y == 0:
        return 'S'
    if y >= h - 4:
        return 'b'
    return '.'


def model():
    b = []
    # ---- 胴（肩が高く、腰が低い）----
    chest = Box('chest', 'body', [-4.6, 9.0, -8.4], [4.6, 20.2, -1.4], 'fu')
    paint(chest, 'west', lambda x, y, w, h: flank(x, y, w, h, True, 6, False))
    paint(chest, 'east', lambda x, y, w, h: flank(x, y, w, h, False, 6, False))
    paint(chest, 'up', back_top)
    paint(chest, 'north', lambda x, y, w, h: 'b' if y > 5 and abs(x - (w - 1) / 2) < 3 + (y - 5) * 0.4 else ('S' if y == 0 else '.'))
    paint(chest, 'down', lambda x, y, w, h: 'b')
    b.append(chest)
    withers = Box('withers', 'body', [-3.8, 19.6, -7.6], [3.8, 21.4, -2.2], 'dk')
    paint(withers, 'up', back_top)
    b.append(withers)
    waist = Box('waist', 'body', [-3.6, 10.8, -2.4], [3.6, 18.6, 4.4], 'fu', rot=[-9, 0, 0], pivot=[0, 15, -2.4])
    paint(waist, 'west', lambda x, y, w, h: flank(x + 3, y, w, h, True, 2))
    paint(waist, 'east', lambda x, y, w, h: flank(x + 3, y, w, h, False, 2))
    paint(waist, 'up', back_top)
    paint(waist, 'down', lambda x, y, w, h: 'B')
    b.append(waist)
    hips = Box('hips', 'body', [-3.9, 10.2, 3.2], [3.9, 17.0, 8.6], 'fu', rot=[-6, 0, 0], pivot=[0, 14, 3.2])
    paint(hips, 'west', lambda x, y, w, h: flank(x + 1, y + 1, w, h, True, 2))
    paint(hips, 'east', lambda x, y, w, h: flank(x + 1, y + 1, w, h, False, 2))
    paint(hips, 'up', back_top)
    paint(hips, 'south', lambda x, y, w, h: 'D' if y < 4 else ('d' if y == 4 else '.'))
    b.append(hips)
    # 逆立つ鬣（首の付け根から背の中ほどへ）: 左右に開いた 2 枚と、真ん中の高い 1 枚
    for nm, ry, x0, hh in (('mane_a', 24, 1.6, 8.0), ('mane_b', -24, -1.6, 8.0)):
        m = Box(nm, 'body', [x0, 19.6, -11.0], [x0, 19.6 + hh, 2.0], 'cl', rim=False, rot=[-6, ry, 0], pivot=[x0, 19.6, -4.4])
        paint(m, 'east', mane_plate)
        paint(m, 'west', lambda x, y, w, h: mane_plate(w - 1 - x, y, w, h))
        b.append(m)
    # 鬣の根の塊（首の上の背の高い毛の盛り上がり。板の毛束がここから生える）
    mb = Box('mane_base', 'body', [-2.6, 18.6, -10.6], [2.6, 22.8, 0.6], 'fu', rot=[-6, 0, 0], pivot=[0, 19.6, -4.4])
    paint(mb, 'up', lambda x, y, w, h: 'S' if x in (w // 2 - 1, w // 2) else 's')
    for f in ('east', 'west'):
        paint(mb, f, lambda x, y, w, h: 'S' if y == 0 else ('s' if y < 3 else '.'))
    b.append(mb)
    mc = Box('mane_c', 'body', [0, 20.6, -10.0], [0, 29.6, -0.4], 'cl', rim=False, rot=[-8, 0, 0], pivot=[0, 20.0, -5.0])
    paint(mc, 'east', mane_plate)
    paint(mc, 'west', lambda x, y, w, h: mane_plate(w - 1 - x, y, w, h))
    b.append(mc)
    # 背の小さな逆毛の列（腰へ）
    bk = Box('back_bristle', 'body', [0, 16.6, 0.0], [0, 19.6, 8.4], 'cl', rim=False, rot=[-9, 0, 0], pivot=[0, 15, -2.4])
    paint(bk, 'east', lambda x, y, w, h: '.' if y < h - 1 - int(tri(x, 4, h - 2)) else ('S' if y == h - 1 - int(tri(x, 4, h - 2)) else 'd'), glow='')
    paint(bk, 'west', lambda x, y, w, h: '.' if y < h - 1 - int(tri(w - 1 - x, 4, h - 2)) else ('S' if y == h - 1 - int(tri(w - 1 - x, 4, h - 2)) else 'd'), glow='')
    b.append(bk)

    # ---- 頭（長い鼻づら、眉の下の目、大きな立ち耳）----
    neck = Box('neck', 'head', [-2.9, 11.2, -10.6], [2.9, 17.4, -5.0], 'fu', rot=[14, 0, 0], pivot=[0, 14.6, -8.2])
    paint(neck, 'down', lambda x, y, w, h: 'b')
    paint(neck, 'north', lambda x, y, w, h: 'b' if y > h // 2 else '.')
    paint(neck, 'up', lambda x, y, w, h: 'D')
    b.append(neck)
    skull = Box('skull', 'head', [-3.0, 12.4, -13.0], [3.0, 17.8, -8.6], 'fu')
    paint(skull, 'north', face_n, glow='')
    paint(skull, 'up', lambda x, y, w, h: 'D' if abs(x - (w - 1) / 2) < 2 + y * 0.3 else '.')
    paint(skull, 'west', lambda x, y, w, h: side_head(x, y, w, h), glow='')
    paint(skull, 'east', lambda x, y, w, h: side_head(w - 1 - x, y, w, h), glow='')
    b.append(skull)
    brow = Box('brow', 'head', [-3.2, 16.4, -13.6], [3.2, 17.6, -11.6], 'dk')
    paint(brow, 'north', lambda x, y, w, h: 'S' if y == 0 else 'd')
    b.append(brow)
    muzzle = Box('muzzle', 'head', [-1.7, 13.2, -17.4], [1.7, 15.8, -12.6], 'fu', rot=[4, 0, 0], pivot=[0, 14.5, -12.6])
    paint(muzzle, 'west', lambda x, y, w, h: muzzle_side(x, y, w, h, True), glow='')
    paint(muzzle, 'east', lambda x, y, w, h: muzzle_side(x, y, w, h, False), glow='')
    paint(muzzle, 'up', lambda x, y, w, h: 'g' if abs(x - (w - 1) / 2) < 0.6 else '.')
    paint(muzzle, 'north', lambda x, y, w, h: 'w' if y == h - 1 else ('k' if y == h - 2 else '.'))
    b.append(muzzle)
    nose = Box('nose', 'head', [-1.1, 15.0, -18.0], [1.1, 16.4, -16.6], 'nz', rot=[4, 0, 0], pivot=[0, 14.5, -12.6])
    b.append(nose)
    fangs = Box('fangs_up', 'head', [-1.5, 12.0, -16.9], [1.5, 13.4, -16.9], 'cl', rim=False, rot=[4, 0, 0], pivot=[0, 14.5, -12.6])
    paint(fangs, 'north', lambda x, y, w, h: 'w' if (x in (0, w - 1) or (y == 0 and x % 2 == 0)) else '.', glow='')
    paint(fangs, 'south', lambda x, y, w, h: 'w' if (x in (0, w - 1) or (y == 0 and x % 2 == 0)) else '.', glow='')
    b.append(fangs)
    for nm, x0 in (('fang_side_l', 1.7), ('fang_side_r', -1.7)):
        fs = Box(nm, 'head', [x0, 12.2, -16.4], [x0, 13.4, -13.0], 'cl', rim=False, rot=[4, 0, 0], pivot=[0, 14.5, -12.6])
        for f in ('east', 'west'):
            paint(fs, f, lambda x, y, w, h: 'w' if (y == 0 or (x % 3 == 0 and y < h - 1)) else '.', glow='')
        b.append(fs)
    # 頬の毛の房（左。右は鏡）
    rf = Box('ruff_l', 'head', [3.0, 10.4, -12.0], [3.0, 16.4, -6.4], 'cl', rim=False, rot=[0, -18, 0], pivot=[3.0, 13, -12.0])
    paint(rf, 'east', lambda x, y, w, h: ruff(x, y, w, h), glow='')
    paint(rf, 'west', lambda x, y, w, h: ruff(x, y, w, h), glow='')
    b.append(rf)
    b.append(mirror(rf, 'ruff_r'))
    # 下あご（骨 jaw）: 白い唇の線と下の牙
    jaw = Box('jaw_lo', 'jaw', [-1.5, 12.0, -16.6], [1.5, 13.4, -11.4], 'fu')
    paint(jaw, 'up', lambda x, y, w, h: 'w' if (x in (0, w - 1) or y == 0) else 'r')
    paint(jaw, 'west', lambda x, y, w, h: 'w' if y == 0 else ('b' if y == h - 1 else '.'), glow='')
    paint(jaw, 'east', lambda x, y, w, h: 'w' if y == 0 else ('b' if y == h - 1 else '.'), glow='')
    paint(jaw, 'north', lambda x, y, w, h: 'w' if y == 0 else 'b')
    paint(jaw, 'down', lambda x, y, w, h: 'b')
    b.append(jaw)
    fl = Box('fangs_lo', 'jaw', [-1.3, 13.4, -16.2], [1.3, 14.4, -16.2], 'cl', rim=False)
    paint(fl, 'north', lambda x, y, w, h: 'w' if (x in (0, w - 1) or (y == h - 1)) else '.', glow='')
    paint(fl, 'south', lambda x, y, w, h: 'w' if (x in (0, w - 1) or (y == h - 1)) else '.', glow='')
    b.append(fl)
    # 耳（左。右は鏡）: 大きく尖り、少し後ろへ倒す
    ear = Box('ear_l_base', 'ear_l', [0.4, 15.8, -11.3], [3.2, 20.2, -9.7], 'fu', rot=[-14, 0, 10], pivot=[1.8, 16.4, -10.4])
    paint(ear, 'north', lambda x, y, w, h: 'b' if 0 < x < w - 1 and y > 1 else ('k' if y > 0 else 'S'))
    paint(ear, 'south', lambda x, y, w, h: 'D')
    b.append(ear)
    tip = Box('ear_l_tip', 'ear_l', [1.0, 19.8, -11.0], [2.6, 22.6, -10.0], 'dk', rot=[-14, 0, 10], pivot=[1.8, 16.4, -10.4])
    b.append(tip)
    b.append(mirror(ear, 'ear_r_base', 'ear_r'))
    b.append(mirror(tip, 'ear_r_tip', 'ear_r'))

    # ---- 脚（節ごとに角度を変える）----
    def paw(tag, bone, x, z, wide):
        out = [Box(f'{tag}_paw', bone, [x - wide / 2, 0.0, z - 2.4], [x + wide / 2, 1.8, z + 1.2], 'fu')]
        paint(out[0], 'up', lambda xx, yy, w, h: 'g' if xx % 3 == 2 else '.')
        for i, dx in enumerate((-0.9, 0.0, 0.9)):
            c = Box(f'{tag}_claw{i}', bone, [x + dx - 0.35, 0.0, z - 3.8], [x + dx + 0.35, 0.9, z - 2.2], 'bn',
                    rot=[-12, 0, 0], pivot=[x + dx, 0.8, z - 2.2])
            out.append(c)
        return out

    fore = [
        rod('fore_l_up', 'fore_l', (3.4, 14.0, -5.4), (3.6, 7.2, -4.0), 3.2, 3.8, 'fu'),
        rod('fore_l_lo', 'fore_l', (3.2, 7.6, -4.2), (3.2, 1.4, -5.6), 2.0, 2.2, 'fu'),
    ]
    paint(fore[0], 'north', lambda x, y, w, h: 'b' if y > h * 0.4 and 0 < x < w - 1 else '.')
    paint(fore[1], 'north', lambda x, y, w, h: 'b' if 0 < x < w - 1 else '.')
    fore += paw('fore_l', 'fore_l', 3.2, -5.6, 2.6)
    hind = [
        rod('hind_l_th', 'hind_l', (2.7, 14.0, 5.6), (2.9, 7.6, 3.4), 2.8, 4.0, 'fu'),
        rod('hind_l_sh', 'hind_l', (2.9, 8.0, 3.2), (2.9, 3.8, 8.2), 1.9, 2.1, 'fu'),
        rod('hind_l_mt', 'hind_l', (2.9, 4.2, 8.2), (2.9, 1.2, 6.8), 1.7, 1.9, 'fu'),
    ]
    paint(hind[0], 'east', lambda x, y, w, h: 'D' if y < 3 else '.')
    paint(hind[0], 'west', lambda x, y, w, h: 'D' if y < 3 else '.')
    hind += paw('hind_l', 'hind_l', 2.9, 6.8, 2.4)
    for x in fore + hind:
        b.append(x)
        b.append(mirror(x, x.name.replace('_l', '_r', 1), x.bone.replace('_l', '_r')))

    # ---- 尾（下へ垂れる太い房。先は稲妻の形の板）----
    t1 = rod('tail_base', 'tail', (0, 14.4, 7.6), (0, 12.6, 11.8), 2.6, 2.6, 'fu')
    paint(t1, 'up', lambda x, y, w, h: 'D')
    t2 = rod('tail_brush', 'tail', (0, 13.0, 11.2), (0, 10.0, 15.4), 3.8, 3.6, 'dk')
    paint(t2, 'south', lambda x, y, w, h: 'S' if x in (0, w - 1) else '.')
    paint(t2, 'north', lambda x, y, w, h: 'g' if y > h - 3 else '.')
    b += [t1, t2]
    for nm, ry in (('tail_bolt_a', 10), ('tail_bolt_b', -10)):
        tp = Box(nm, 'tail', [0, 1.6, 13.0], [0, 11.6, 22.0], 'cl', rim=False, rot=[-26, ry, 0], pivot=[0, 11.0, 15.0])
        paint(tp, 'east', lambda x, y, w, h: tail_plate(x, y, w, h), glow='')
        paint(tp, 'west', lambda x, y, w, h: tail_plate(w - 1 - x, y, w, h), glow='')
        b.append(tp)
    return b


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    r = build(model(), MATS, BONES, out / 'thunder_wolf_F.geo.json', out / 'thunder_wolf_F.png', PPU,
              'geometry.thunder_wolf_lowpoly', glow_png=out / 'thunder_wolf_glow.png')
    print(r)
