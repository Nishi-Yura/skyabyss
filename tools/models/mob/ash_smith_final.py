# -*- coding: utf-8 -*-
"""灰の鍛え手（ash_smith、中ボス）の箱の模型のラフ（12/02、手順 1・組 ember02）。
  python -I tools/models/mob/ash_smith_final.py <出力フォルダ>
余燼の土地 7 章の中ボス。鍛え手の間で大鎚を打ち下ろし、背の鞴で炉の息を吐く（doc 13）。前は +Z（root の 180° で返る）。骨は今の geo のまま。
形: 背を丸めた巨体。前へ突き出た大きな鉄の兜（覗きの溝・顎の格子 5 本・頭頂に前へ伸びる金床の角）、腹は炉（前に焚き口）、膝までの厚い前掛け。
左右で違う: 右は積み板の大きな肩当て（上の 2 枚は浮く）と鉄の籠手で大鎚、左は革巻きの細い腕で火箸。背の鞴は左が大きく右が小さい。
色: 鉄は玄武の青黒 / 青銅の鋲と箍 / 焦げ革 / 鞴の板は煤けた木。
光る所は腹の炉の焚き口だけ（格子の奥が橙〜黄）。鞴の口は暗いまま。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, build  # noqa: E402
from ash_kit import draw, check, ramp  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/ash_smith_lowpoly.geo.json'

MATS = {
    'ir': {'ramp': ramp('#0e1016', '#4c5566'), 'pat': 'metal', 'noise': 0.3},     # 玄武の鉄
    'br': {'ramp': ramp('#3a2510', '#c08a42'), 'pat': 'metal', 'noise': 0.2},
    'lt': {'ramp': ramp('#20140c', '#74502f'), 'pat': 'leather', 'noise': 0.3},
    'wd': {'ramp': ramp('#1e140c', '#6a5034'), 'pat': 'wood', 'noise': 0.3},
    'as': {'ramp': ramp('#2a2725', '#7d7771'), 'pat': 'cloth', 'noise': 0.3},
    'dk': {'ramp': ramp('#080707', '#221d1b'), 'pat': 'plain', 'noise': 0.2},
}

P = {
    'k': '#080707', 'd': '#2a2624', 'a': '#5c5650',
    'j': '#0e1016', 'i': '#2c323e', 'I': '#5d6880', 'J': '#93a0b8',
    'b': '#7a5426', 'B': '#cf9a4a',
    'n': '#170f09', 'm': '#2e1d10', 'l': '#55391f', 'L': '#8f663b',
    'w': '#3a2a1a', 'W': '#7d6040',
    'h': '#a8261a', 'o': '#ee6a1c', 'y': '#ffc24a', 'Y': '#fff0b0',
}


def plate(step=6, inset=2, rivet='B'):
    """鉄の板: 上の縁が明るく下が暗い、左右の縁は中くらい。縁の内側に鋲を等間隔に"""
    def f(x, y, w, h):
        if y == 0:
            return 'J'
        if y == h - 1:
            return 'j'
        if x in (0, w - 1):
            return 'I'
        if y in (inset, h - 1 - inset) and x % step == step // 2 and inset <= x < w - inset:
            return rivet
        return '.'
    return f


def bands(n, rivet_every=0):
    """横に重なる板 n 枚（各板の上の縁を明るく、下を暗く）"""
    def f(x, y, w, h):
        bh = max(2, h // n)
        yy = y % bh
        if yy == 0:
            return 'J'
        if yy == bh - 1:
            return 'j'
        if rivet_every and yy == 2 and x % rivet_every == rivet_every // 2:
            return 'B'
        if x in (0, w - 1):
            return 'I'
        return '.'
    return f


def helm_front(x, y, w, h):
    """兜の前: 太い縁・横の覗きの溝（2 行の黒）・溝の上の眉の張り出しの明るい線・左右の頬の鋲"""
    if y == 0 or x in (0, 1, w - 1, w - 2):
        return 'J' if y == 0 else 'I'
    if y == h - 1:
        return 'j'
    vy = h * 2 // 5
    if vy <= y <= vy + 2 and 4 <= x < w - 4:
        return 'k'
    if y == vy - 1 and 3 <= x < w - 3:
        return 'J'
    if y == vy + 3 and 4 <= x < w - 4:
        return 'i'
    if x in (5, w - 6) and y in (vy + 7, vy + 11, vy + 15):
        return 'B'
    if abs(x - (w - 1) / 2) < 1 and y < vy - 1:
        return 'I'
    return '.'


def grille(x, y, w, h):
    """顎の格子 5 本（暗い隙間・明るい棒の縁）"""
    if y == 0:
        return 'J'
    if y == h - 1:
        return 'j'
    gap = w / 5.0
    k = int(x / gap)
    xx = x - k * gap
    if xx < 1.0:
        return 'I'
    if xx < gap - 2.0:
        return 'k' if 1 < y < h - 2 else 'd'
    return 'i'


def furnace(x, y, w, h):
    """焚き口: 青銅の枠・縦の格子の棒 4 本・奥の火（下が黄、上が赤）"""
    if y in (0, h - 1) or x in (0, w - 1):
        return 'B' if y == 0 else 'b'
    if y in (1, h - 2) or x in (1, w - 2):
        return 'j'
    if (x - 2) % 6 in (0, 1):
        return 'I' if (x - 2) % 6 == 0 else 'i'
    r = (y - 2) / max(1, h - 5)
    if r > 0.7:
        return 'Y' if (x + y) % 3 else 'y'
    if r > 0.4:
        return 'y' if (x + y) % 4 else 'o'
    if r > 0.15:
        return 'o'
    return 'h'


def apron(x, y, w, h):
    """前掛け: 縁の明るい縫い・上の青銅の鋲・焼け焦げの斑・裾の破れ"""
    if x in (0, w - 1) or y == 0:
        return 'L'
    if y == 2 and x % 6 == 3:
        return 'B'
    if x in (2, w - 3) and y % 3 == 0:
        return 'n'
    if y >= h - 3:
        cut = (x * 5 + 1) % 7
        return 'n' if (y == h - 1 and cut < 3) or (y == h - 2 and cut == 0) else '.'
    # 焼け焦げ（火の粉の跡。真ん中から下へ 3 つ）
    for cx, cy, r in ((w // 2, h // 3, 3), (w // 3, h * 3 // 5, 2), (w * 2 // 3 + 2, h // 2, 2)):
        d = abs(x - cx) + abs(y - cy)
        if d < r:
            return 'm'
        if d == r and (x + y) % 2 == 0:
            return 'n'
    return '.'


def pleats(x, y, w, h):
    """鞴の革の襞（横の山と谷）"""
    yy = y % 6
    if yy == 0:
        return 'L'
    if yy in (4, 5):
        return 'n' if yy == 5 else 'm'
    return '.'


def board(x, y, w, h):
    """鞴の板: 木目の縦線と、両端の鉄の帯"""
    if y < 3 or y >= h - 3:
        return 'J' if y in (0, h - 3) else 'i'
    if x in (0, w - 1):
        return 'W'
    if x % 5 == 2 and y % 7 != 0:
        return 'w'
    return '.'


def leather_wrap(x, y, w, h):
    """左腕の革巻き（斜めの帯）"""
    if (x + y) % 6 == 0:
        return 'L'
    if (x + y) % 6 == 5:
        return 'n'
    return '.'


def smith():
    b = []
    allf = ('north', 'south', 'east', 'west')
    # ================= 胴（body）: 肩の大きな塊が前へ、背の盛り上がり
    upper = Box('chest', 'body', [-20.0, 48.0, -6.0], [20.0, 68.0, 22.0], 'ir')
    draw(upper, 'south', bands(3, 8))
    draw(upper, 'north', bands(3, 8))
    draw(upper, 'east', plate(7))
    draw(upper, 'west', plate(7))
    draw(upper, 'up', lambda x, y, w, h: 'J' if x in (0, w - 1) or y in (0, h - 1) else ('B' if x % 8 == 4 and y % 8 == 4 else '.'))
    b.append(upper)
    hump = Box('hump', 'body', [-14.0, 64.0, -9.0], [14.0, 73.0, 10.0], 'ir', rot=[-10, 0, 0], pivot=[0, 64.0, 0])
    draw(hump, 'up', lambda x, y, w, h: 'J' if y in (0, h - 1) or x in (0, w - 1) else ('I' if y % 6 == 0 else '.'))
    for f in allf:
        draw(hump, f, plate(6))
    b.append(hump)
    lower = Box('waist', 'body', [-16.0, 32.0, -5.0], [16.0, 49.0, 16.0], 'as')
    draw(lower, 'south', lambda x, y, w, h: 'd' if x % 8 == 0 else '.')
    b.append(lower)
    belt = Box('belt', 'body', [-17.0, 32.0, -6.0], [17.0, 37.0, 17.0], 'lt')
    for f in allf:
        draw(belt, f, lambda x, y, w, h: 'L' if y == 0 else ('n' if y == h - 1 else ('B' if (y in (3, 6) and x % 10 == 5) else '.')))
    b.append(belt)

    # ================= 腹の炉（belly）: 樽のような炉と、前の焚き口（唯一の光）
    belly = Box('furnace', 'belly', [-13.0, 20.0, -6.0], [13.0, 33.0, 15.0], 'ir')
    for f in allf:
        draw(belly, f, bands(2, 7))
    b.append(belly)
    mouth = Box('furnace_mouth', 'belly', [-8.0, 22.0, 14.0], [8.0, 32.0, 16.0], 'ir')
    draw(mouth, 'south', furnace, P, 'hoyY')
    b.append(mouth)
    lip = Box('furnace_lip', 'belly', [-9.5, 31.0, 13.5], [9.5, 33.5, 18.5], 'br')
    draw(lip, 'south', lambda x, y, w, h: 'B' if y == 0 else '.')
    draw(lip, 'up', lambda x, y, w, h: 'B' if y == h - 1 else '.')
    b.append(lip)

    # ================= 前掛け（apron）: 焚き口の下から膝まで
    ap = Box('apron', 'apron', [-13.0, 6.0, 14.5], [13.0, 22.5, 16.0], 'lt')
    draw(ap, 'south', apron)
    draw(ap, 'north', lambda x, y, w, h: 'n' if y >= h - 2 and (x * 5 + 1) % 7 < 3 else '.')
    b.append(ap)

    # ================= 頭（head）: 前へ突き出た大きな鉄の兜
    helm = Box('helm', 'head', [-14.0, 46.0, 16.0], [14.0, 70.0, 38.0], 'ir')
    draw(helm, 'south', helm_front)
    draw(helm, 'east', plate(8))
    draw(helm, 'west', plate(8))
    draw(helm, 'up', lambda x, y, w, h: 'J' if x in (0, w - 1) or y in (0, h - 1) else ('I' if abs(x - (w - 1) / 2) < 1 else '.'))
    b.append(helm)
    jaw = Box('jaw', 'head', [-11.0, 40.0, 24.0], [11.0, 49.0, 41.0], 'ir')
    draw(jaw, 'south', grille)
    draw(jaw, 'east', plate(8))
    draw(jaw, 'west', plate(8))
    b.append(jaw)
    brow = Box('brow', 'head', [-15.0, 62.0, 34.0], [15.0, 66.0, 40.0], 'ir')
    draw(brow, 'south', lambda x, y, w, h: 'J' if y == 0 else ('j' if y == h - 1 else ('B' if x % 10 == 5 and y == 3 else '.')))
    draw(brow, 'up', lambda x, y, w, h: 'J' if y == h - 1 else '.')
    b.append(brow)
    # 頭頂の金床の角（前へ伸び、先が細る）
    anvil = Box('crest', 'head', [-5.0, 69.0, 18.0], [5.0, 75.0, 36.0], 'ir')
    draw(anvil, 'east', lambda x, y, w, h: 'J' if y == 0 else ('j' if y == h - 1 else '.'))
    draw(anvil, 'west', lambda x, y, w, h: 'J' if y == 0 else ('j' if y == h - 1 else '.'))
    draw(anvil, 'up', lambda x, y, w, h: 'J' if x in (0, w - 1) else '.')
    b.append(anvil)
    horn = Box('crest_horn', 'head', [-3.0, 70.0, 35.0], [3.0, 74.0, 43.0], 'ir', rot=[-8, 0, 0], pivot=[0, 72.0, 35.0])
    draw(horn, 'up', lambda x, y, w, h: 'J' if x in (0, w - 1) else '.')
    b.append(horn)
    horn2 = Box('crest_horn_tip', 'head', [-1.5, 71.0, 42.0], [1.5, 73.5, 48.0], 'ir', rot=[-14, 0, 0], pivot=[0, 72.0, 42.0])
    b.append(horn2)
    heel = Box('crest_heel', 'head', [-6.5, 68.0, 16.0], [6.5, 77.0, 21.0], 'ir')
    draw(heel, 'north', plate(5))
    draw(heel, 'up', lambda x, y, w, h: 'J' if y in (0, h - 1) else '.')
    b.append(heel)

    # ================= 右腕（大鎚。積み板の大きな肩当て・上の 2 枚は浮く・鉄の籠手）
    pad = Box('pauldron_r', 'arm_r', [-42.0, 54.0, -8.0], [-17.0, 70.0, 18.0], 'ir', rot=[0, 0, 12], pivot=[-27.0, 62.0, 5.0])
    for f in ('north', 'south', 'west'):
        draw(pad, f, bands(4, 7))
    draw(pad, 'up', plate(8))
    b.append(pad)
    for i, (y0, sz) in enumerate(((73.0, 11.0), (78.5, 7.5))):
        fp = Box(f'float_plate{i}', 'arm_r', [-29.0 - sz, y0, 5.0 - sz], [-29.0 + sz, y0 + 2.5, 5.0 + sz], 'ir', rot=[0, 0, 12], pivot=[-27.0, 62.0, 5.0])
        for f in allf:
            draw(fp, f, lambda x, y, w, h: 'J' if y == 0 else ('j' if y == h - 1 else ('B' if x % 8 == 4 else '.')))
        draw(fp, 'up', lambda x, y, w, h: 'J' if x in (0, w - 1) or y in (0, h - 1) else '.')
        b.append(fp)
    ua = Box('upper_r', 'arm_r', [-36.0, 42.0, -4.0], [-19.0, 56.0, 14.0], 'as')
    b.append(ua)
    gl = Box('gauntlet_r', 'forearm_r', [-38.0, 24.0, -6.0], [-16.0, 45.0, 16.0], 'ir')
    for f in allf:
        draw(gl, f, bands(4, 6))
    b.append(gl)
    cuff = Box('cuff_r', 'forearm_r', [-39.0, 40.0, -7.0], [-15.0, 44.0, 17.0], 'br')
    for f in allf:
        draw(cuff, f, lambda x, y, w, h: 'B' if y == 0 else ('b' if y == h - 1 else '.'))
    b.append(cuff)
    fist = Box('fist_r', 'forearm_r', [-36.0, 18.0, -4.0], [-18.0, 25.0, 14.0], 'ir')
    for f in allf:
        draw(fist, f, lambda x, y, w, h: 'k' if (x % 5 == 4 and y > 2) else ('J' if y == 0 else '.'))
    b.append(fist)

    # ================= 左腕（火箸。細めの革巻き、革の肩当て）
    padl = Box('pauldron_l', 'arm_l', [18.0, 53.0, -5.0], [35.0, 66.0, 15.0], 'lt', rot=[0, 0, -10], pivot=[27.0, 60.0, 5.0])
    for f in ('north', 'south', 'east'):
        draw(padl, f, lambda x, y, w, h: 'L' if y == 0 else ('n' if y == h - 1 else ('B' if y == 3 and x % 9 == 4 else '.')))
    b.append(padl)
    ual = Box('upper_l', 'arm_l', [20.0, 42.0, -3.0], [33.0, 55.0, 12.0], 'as')
    b.append(ual)
    fal = Box('fore_l', 'forearm_l', [20.0, 25.0, -3.0], [33.0, 44.0, 12.0], 'lt')
    for f in allf:
        draw(fal, f, leather_wrap)
    b.append(fal)
    fistl = Box('fist_l', 'forearm_l', [20.5, 19.0, -2.5], [32.5, 26.0, 11.5], 'lt')
    for f in allf:
        draw(fistl, f, lambda x, y, w, h: 'n' if (x % 4 == 3 and y > 2) else ('L' if y == 0 else '.'))
    b.append(fistl)

    # ================= 脚（短く太い。鉄の脛当てと長靴）
    for side, sx, bone in (('r', -1, 'leg_r'), ('l', 1, 'leg_l')):
        def X(a, c):
            return [min(sx * a, sx * c), max(sx * a, sx * c)]
        xs = X(2.0, 18.0)
        th = Box(f'thigh_{side}', bone, [xs[0], 9.0, -6.0], [xs[1], 24.0, 11.0], 'as')
        b.append(th)
        xs = X(1.5, 18.5)
        grv = Box(f'greave_{side}', bone, [xs[0], 4.0, -5.0], [xs[1], 15.0, 13.0], 'ir')
        for f in allf:
            draw(grv, f, plate(6))
        b.append(grv)
        xs = X(1.0, 19.0)
        boot = Box(f'boot_{side}', bone, [xs[0], 0.0, -7.0], [xs[1], 5.0, 16.0], 'lt')
        draw(boot, 'south', lambda x, y, w, h: 'L' if y == 0 else '.')
        b.append(boot)
        xs = X(2.0, 18.0)
        toe = Box(f'toe_{side}', bone, [xs[0], 0.0, 15.0], [xs[1], 3.5, 19.0], 'ir')
        draw(toe, 'south', lambda x, y, w, h: 'J' if y == 0 else '.')
        draw(toe, 'up', lambda x, y, w, h: 'J' if y == h - 1 else '.')
        b.append(toe)

    # ================= 背の鞴（左が大きく、右が小さい）。板 2 枚と革の襞、上に鉄の口
    # 形は涙形: 下の広い段 → 上の細い段 → 鉄の口。外へ少し傾ける
    for side, bone, x0, x1, y0, y1, lean in (('l', 'bellows_l', 2.0, 22.0, 24.0, 84.0, 9), ('r', 'bellows_r', -18.0, -2.0, 30.0, 72.0, -9)):
        piv = [(x0 + x1) / 2, y0, -14.0]
        ym = y0 + (y1 - y0) * 0.55
        segs = ((x0, x1, y0, ym + 1.0, ''), (x0 + 3.0, x1 - 3.0, ym, y1, 'u'))
        for x_a, x_b, y_a, y_b, t in segs:
            bk = Box(f'board_back_{side}{t}', bone, [x_a, y_a, -23.0], [x_b, y_b, -20.5], 'wd', rot=[0, 0, lean], pivot=piv)
            draw(bk, 'north', board)
            draw(bk, 'south', board)
            b.append(bk)
            bag = Box(f'bag_{side}{t}', bone, [x_a + 1.5, y_a + (2.0 if not t else 0.0), -20.5], [x_b - 1.5, y_b - 2.0, -7.0], 'lt', rot=[0, 0, lean], pivot=piv)
            for f in ('east', 'west'):
                draw(bag, f, pleats)
            b.append(bag)
            fr = Box(f'board_front_{side}{t}', bone, [x_a, y_a, -7.0], [x_b, y_b, -4.5], 'wd', rot=[0, 0, lean], pivot=piv)
            draw(fr, 'north', board)
            b.append(fr)
        cx = (x0 + x1) / 2
        noz = Box(f'nozzle_{side}', bone, [cx - 2.5, y1 - 1.0, -16.0], [cx + 2.5, y1 + 7.0, -11.0], 'ir', rot=[0, 0, lean], pivot=piv)
        for f in allf:
            draw(noz, f, lambda x, y, w, h: 'J' if y == 0 else ('B' if y in (4, 5) else '.'))
        draw(noz, 'up', lambda x, y, w, h: 'k' if 0 < x < w - 1 and 0 < y < h - 1 else 'I')
        b.append(noz)

    # ================= 大鎚（socket_main。受け口の休めの回転 [45,0,0] は骨にある。柄は拳から上へ、頭は下）
    px, py, pz = -27.0, 27.0, 5.0
    hm = [
        Box('hm_grip', 'socket_main', [px - 1.2, py - 4.0, pz - 1.2], [px + 1.2, py + 8.0, pz + 1.2], 'lt'),
        Box('hm_shaft', 'socket_main', [px - 1.0, py - 27.0, pz - 1.0], [px + 1.0, py - 4.0, pz + 1.0], 'wd'),
        Box('hm_head', 'socket_main', [px - 5.0, py - 38.0, pz - 12.0], [px + 5.0, py - 27.0, pz + 12.0], 'ir'),
        Box('hm_band', 'socket_main', [px - 5.5, py - 37.0, pz - 3.0], [px + 5.5, py - 28.0, pz + 3.0], 'br'),
    ]
    for f in ('east', 'west'):
        draw(hm[2], f, plate(6))
    for f in ('north', 'south'):
        draw(hm[2], f, lambda x, y, w, h: 'J' if x in (0, w - 1) or y in (0, h - 1) else ('I' if x in (2, w - 3) or y in (2, h - 3) else '.'))
    for f in allf:
        draw(hm[0], f, lambda x, y, w, h: 'L' if y % 3 == 0 else '.')
        draw(hm[1], f, lambda x, y, w, h: 'b' if y in (2, 3) else '.')
    b += hm

    # ================= 火箸（socket_off。前 +Z へ伸び、先が開く）
    qx, qy, qz = 27.0, 27.0, 5.0
    for i, sx in enumerate((-1, 1)):
        arm = Box(f'tong_{i}', 'socket_off', [qx + sx * 0.6 - 0.6, qy - 1.0, qz - 9.5], [qx + sx * 0.6 + 0.6, qy + 1.0, qz + 18.0], 'ir',
                  rot=[0, sx * 4, 0], pivot=[qx, qy, qz + 2.0])
        b.append(arm)
        jaw2 = Box(f'tong_jaw_{i}', 'socket_off', [qx + sx * 3.0 - 0.7, qy - 1.3, qz + 17.0], [qx + sx * 3.0 + 0.7, qy + 1.3, qz + 26.0], 'ir',
                   rot=[0, -sx * 10, 0], pivot=[qx + sx * 3.0, qy, qz + 17.0])
        b.append(jaw2)
    rivet = Box('tong_rivet', 'socket_off', [qx - 1.5, qy - 1.5, qz + 1.0], [qx + 1.5, qy + 1.5, qz + 3.0], 'br')
    b.append(rivet)
    return b


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    m = smith()
    for x in m:
        x.art = {f: (ln, pal or P, gl) for f, (ln, pal, gl) in x.art.items()}
    check(m, MATS)
    r = build(m, MATS, BONES, out / 'ash_smith_F.geo.json', out / 'ash_smith_F.png', 2,
              'geometry.ash_smith_lowpoly', glow_png=out / 'ash_smith_glow.png')
    print(r)
