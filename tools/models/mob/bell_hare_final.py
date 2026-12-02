# -*- coding: utf-8 -*-
"""鈴尾の野兎（bell_hare）の箱の模型のラフ（12/02、手順 1 の組 other01）。
  python -I tools/models/mob/bell_hare_final.py <出力フォルダ>
都のまわり（草原）の逃げる稀な獣。見つかると跳ねて逃げ、尾の鈴が鳴る（doc 44 の 7 章・RareBeast）。前は -Z、1 単位 = 2 画素。骨は今の geo のまま。
形: 背を丸めた小さな胴（腰が高い）・大きく張った後ろの腿と、地に伏せた長い後ろ足・細い前脚・
    体ほどもある長い耳（先が黒い）・上へ巻き上がる長い尾と、その先に吊るした金の鈴。
色: 体は枯れ草の茶（背に濃い筋）/ 腹・口元・足の裏・尾の巻きの先は生成り / 耳の内は淡い桃 / 鈴は金（差し色）/
    光る所は鈴の舌（中の玉）だけ（草むらの中で見つける目印）。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror, build  # noqa: E402
from ash_kit import draw as _draw, check, rod_x, ramp, wh  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/bell_hare_lowpoly.geo.json'

MATS = {
    'fu': {'ramp': ramp('#3e2a18', '#c89a64'), 'pat': 'plain', 'noise': 0.5},   # 枯れ草の茶の毛
    'cr': {'ramp': ramp('#8c7c60', '#f6eedc'), 'pat': 'plain', 'noise': 0.3},   # 生成り（腹・口元・足の裏）
    'dk': {'ramp': ramp('#140e0a', '#4a3a2c'), 'pat': 'plain', 'noise': 0.2},   # 耳の先・爪
    'gd': {'ramp': ramp('#5a3c12', '#ffeaa0'), 'pat': 'metal', 'noise': 0.3},   # 金の鈴
    'gl': {'ramp': ramp('#c89a30', '#fff6c8'), 'pat': 'plain', 'noise': 0.2, 'glow': True},  # 鈴の舌
}

P = {
    'd': '#5a3c22', 'D': '#3a2614', 's': '#a87c4c', 'S': '#d8b07a', 'c': '#efe4cc', 'C': '#fbf6ea',
    'k': '#120c08', 'p': '#d89a94', 'P': '#f0c0b8', 'a': '#e8a830', 'A': '#ffd860', 'w': '#ffffff',
    'g': '#7a5418', 'G': '#ffe9a0', 'n': '#6a3a34',
}


def draw(b, face, fn, pal=P, glow=''):
    return _draw(b, face, fn, pal, glow)


def side(b, fn, pal=P, glow=''):
    """east・west の両方へ同じ絵。fn(u, y, w, h) の u は前（-Z）からの画素"""
    w, h = wh(b, 'west')
    b.art['west'] = ([''.join(fn(x, y, w, h) for x in range(w)) for y in range(h)], pal, glow)
    b.art['east'] = ([''.join(fn(w - 1 - x, y, w, h) for x in range(w)) for y in range(h)], pal, glow)
    return b


def fur_side(u, y, w, h):
    # 上は濃い背の筋、下 2 行は生成りの腹。真ん中は広い面のまま（まだらにしない）
    if y == 0:
        return 'S'
    if y <= 1:
        return 'd'
    if y >= h - 2:
        return 'c'
    return '.'


def fur_up(x, y, w, h):
    # 背の真ん中に濃い筋（頭から尾へ）
    m = w // 2
    if abs(x - m + 0.5) < 1.2:
        return 'D'
    if abs(x - m + 0.5) < 2.2:
        return 'd'
    return '.'


def hare():
    b = []
    # ---- 胴: 前が低く、腰が高く丸い ----
    torso = Box('torso', 'body', [-2.6, 3.4, -3.4], [2.6, 8.0, 1.8], 'fu')
    side(torso, fur_side)
    draw(torso, 'up', fur_up)
    rump = Box('rump', 'body', [-3.0, 3.8, 0.4], [3.0, 9.8, 5.8], 'fu', rot=[-16, 0, 0], pivot=[0, 6, 3])
    side(rump, fur_side)
    draw(rump, 'up', fur_up)
    draw(rump, 'south', lambda x, y, w, h: 'c' if y >= h - 4 and abs(x - w / 2 + 0.5) < 3 else '.')
    chest = Box('chest', 'body', [-2.2, 3.2, -5.0], [2.2, 7.4, -2.8], 'fu', rot=[12, 0, 0], pivot=[0, 5, -3])
    draw(chest, 'north', lambda x, y, w, h: 'c' if y >= 2 else 'S' if y == 0 else '.')
    side(chest, lambda u, y, w, h: 'c' if y >= h - 3 else '.')
    belly = Box('belly', 'body', [-2.2, 2.9, -3.6], [2.2, 3.6, 4.6], 'cr')
    neck = Box('neck', 'body', [-1.8, 6.4, -5.6], [1.8, 9.4, -2.6], 'fu', rot=[-18, 0, 0], pivot=[0, 7, -3])
    side(neck, lambda u, y, w, h: 'c' if y >= h - 2 else '.')
    b += [torso, rump, chest, belly, neck]

    # ---- 頭: 丸い頭蓋と短い鼻先。目は横に大きく ----
    skull = Box('skull', 'head', [-2.4, 7.6, -8.2], [2.4, 11.8, -3.6], 'fu')

    def skull_side(u, y, w, h):
        # 目: 前から 2〜4 画素、上から 2〜4 行。金茶の瞳・黒い瞳孔・白い光
        if 2 <= u <= 4 and 2 <= y <= 4:
            if (u, y) == (2, 2):
                return 'w'
            if u == 3 and y >= 3:
                return 'k'
            return 'a' if y > 2 else 'A'
        if 1 <= u <= 5 and 1 <= y <= 5:
            return 'C'
        if y >= h - 2:
            return 'c'
        if y == 0:
            return 'S'
        return '.'
    side(skull, skull_side)
    draw(skull, 'up', lambda x, y, w, h: 'd' if abs(x - w / 2 + 0.5) < 1.2 and y > 1 else '.')
    muzzle = Box('muzzle', 'head', [-1.6, 7.6, -9.6], [1.6, 10.2, -8.0], 'cr')
    draw(muzzle, 'north', lambda x, y, w, h: ('n' if y in (0, 1) and x in (2, 3) else
                                              'k' if y == 2 and x in (2, 3) else
                                              'k' if y == 3 and x in (1, 4) else 'S' if y == 0 else '.'))
    draw(muzzle, 'up', lambda x, y, w, h: 'n' if y == 0 and x in (2, 3) else '.')
    side(muzzle, lambda u, y, w, h: 'k' if (u == 1 and y == 2) else 'D' if (u == 2 and y == 1) else '.')
    cheek = Box('cheek_l', 'head', [2.1, 7.4, -7.6], [2.8, 9.6, -4.8], 'cr')
    b += [skull, muzzle, cheek, mirror(cheek, 'cheek_r', 'head')]

    # ---- 耳: 体ほどの長さ。後ろへ倒し、外へ少し開く。先が黒く、内は桃 ----
    def ear_front(x, y, w, h):
        if y < 3:
            return 'k'
        if y < 5:
            return 'D'
        if 1 <= x <= w - 2 and y < h - 1:
            return 'P' if x == w // 2 else 'p'
        return '.'
    for nm, bone, x0, x1 in (('ear_l', 'ear_l', 0.1, 2.3), ('ear_r', 'ear_r', -2.3, -0.1)):
        sgn = 1 if x0 > 0 else -1
        e = Box(nm, bone, [x0, 10.2, -4.8], [x1, 18.8, -3.6], 'fu', rot=[-12, -30 * sgn, 12 * sgn], pivot=[sgn, 10.8, -4.2])
        draw(e, 'north', ear_front)
        draw(e, 'south', lambda x, y, w, h: 'k' if y < 3 else 'D' if y < 5 else '.')
        for f in ('east', 'west'):
            draw(e, f, lambda x, y, w, h: 'k' if y < 3 else '.')
        draw(e, 'up', lambda x, y, w, h: 'k')
        b.append(e)

    # ---- 前脚（左。右は鏡）: 細い腕と小さな足 ----
    fl = [
        Box('fl_up', 'leg_fl', [0.8, 2.6, -3.8], [2.4, 6.2, -1.8], 'fu', rot=[8, 0, 0], pivot=[1.6, 5.4, -2.6]),
        Box('fl_lo', 'leg_fl_lo', [0.95, 0.8, -3.7], [2.45, 3.4, -2.3], 'fu'),
        Box('fl_paw', 'leg_fl_lo', [0.8, 0.0, -4.7], [2.6, 1.1, -2.2], 'cr'),
    ]
    draw(fl[2], 'north', lambda x, y, w, h: 'k' if y == h - 1 and x % 2 == 1 else '.')
    # ---- 後ろ脚（左）: 大きく張った腿と、地に伏せた長い足 ----
    thigh = Box('bl_thigh', 'leg_bl', [1.4, 2.6, 0.8], [3.8, 8.0, 6.2], 'fu', rot=[-8, 0, 0], pivot=[2, 6, 3.4])
    draw(thigh, 'east', lambda x, y, w, h: 'S' if y == 0 else 'd' if (x + y) % 9 == 0 else 'c' if y >= h - 2 else '.')
    draw(thigh, 'west', lambda x, y, w, h: 'S' if y == 0 else '.')
    hock = Box('bl_hock', 'leg_bl_lo', [1.5, 0.6, 4.4], [3.3, 3.6, 6.6], 'fu', rot=[14, 0, 0], pivot=[2.2, 3, 5])
    foot = Box('bl_foot', 'leg_bl_lo', [1.3, 0.0, -0.2], [3.5, 1.3, 6.8], 'fu')
    side(foot, lambda u, y, w, h: 'c' if y == h - 1 else 'S' if y == 0 else '.')
    draw(foot, 'north', lambda x, y, w, h: 'k' if y == h - 1 and x % 2 == 1 else 'c')
    draw(foot, 'down', lambda x, y, w, h: 'c')
    bl = [thigh, hock, foot]
    for x in fl:
        b += [x, mirror(x, x.name.replace('fl_', 'fr_'), x.bone.replace('_fl', '_fr'))]
    for x in bl:
        b += [x, mirror(x, x.name.replace('bl_', 'br_'), x.bone.replace('_bl', '_br'))]

    # ---- 尾: 上へ巻き上がる 2 節 + 先の巻き + 吊るした金の鈴 ----
    def tail_ring(x, y, w, h):
        return 'D' if y % 6 in (0, 1) else '.'
    t1 = rod_x('tail1', 'tail', [0, 6.8, 5.2], [0, 9.2, 8.8], 2.4, 2.4, 'fu')
    for f in ('north', 'south', 'east', 'west'):
        draw(t1, f, tail_ring)
    t2 = rod_x('tail2', 'tail2', [0, 8.4, 8.2], [0, 12.8, 10.4], 2.2, 2.2, 'fu')
    for f in ('north', 'south', 'east', 'west'):
        draw(t2, f, tail_ring)
    t3 = rod_x('tail_curl', 'tail2', [0, 12.0, 9.6], [0, 13.0, 12.6], 2.4, 2.4, 'fu')
    for f in ('north', 'south', 'east', 'west', 'up'):
        draw(t3, f, lambda x, y, w, h: 'c' if y >= h - 3 else '.')
    loop = Box('bell_loop', 'tail2', [-0.4, 11.8, 12.0], [0.4, 13.2, 13.0], 'gd')
    cap = Box('bell_cap', 'tail2', [-1.1, 11.0, 11.4], [1.1, 12.0, 13.6], 'gd')
    body_ = Box('bell_body', 'tail2', [-1.5, 9.4, 11.0], [1.5, 11.2, 14.0], 'gd')
    lip = Box('bell_lip', 'tail2', [-1.9, 8.8, 10.6], [1.9, 9.6, 14.4], 'gd')
    for bb in (body_,):
        for f in ('north', 'south', 'east', 'west'):
            draw(bb, f, lambda x, y, w, h: 'G' if y == 1 and x % 3 == 0 else 'g' if y == h - 1 else '.')
    draw(lip, 'down', lambda x, y, w, h: 'k' if 1 <= x <= w - 2 and 1 <= y <= h - 2 else '.')
    tongue = Box('bell_tongue', 'tail2', [-0.5, 8.2, 11.9], [0.5, 9.2, 12.9], 'gl')
    b += [t1, t2, t3, loop, cap, body_, lip, tongue]
    return b


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    m = hare()
    check(m, MATS)
    r = build(m, MATS, BONES, out / 'bell_hare_F.geo.json', out / 'bell_hare_F.png', 2,
              'geometry.bell_hare_lowpoly', glow_png=out / 'bell_hare_glow.png')
    print(r)
