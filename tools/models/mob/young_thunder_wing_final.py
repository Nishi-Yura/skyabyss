# -*- coding: utf-8 -*-
"""雷翼の雛（young_thunder_wing）の箱の模型のラフ（12/02、手順 1）。
  python -I tools/models/mob/young_thunder_wing_final.py <出力フォルダ>
嵐の大鷲・雷翼の子。親の雷羽から生まれた雛で、呼び羽の歌に応えて現れ、人を背に乗せて低く稜線を渡る乗り物（doc 28）。
骨は今の geo のまま（root が Y に 180° 回るので、geo では頭が +Z・左の翼が +X。座席は y36）。
形: 大きな頭と太い鉤の嘴・険しい眉・後ろへ立つ尖った冠羽 3 枚・首の飾り羽・青灰の胸に淡い綿毛の胸当て（肩が高く腰が低い）・背の鞍・
    長い腕の翼に段の雨覆いと次列風切り、指のように開く 6 枚の初列風切り・扇の尾・黄色い脚に白い大きな爪。
色: 羽は嵐の青灰（風切りの先は濃紺、先の手前に雷のジグザグの白い帯）/ 胸当て・腹・腿・頬・脇の房は淡い藤色の綿毛 / 嘴は生成り・先は暗い /
    脚は黄色 / 鞍は茶の革と紺の布（生成りのジグザグの縁）/ 光る所は額の「歌の粒」（骨 mote の菱と星の板、淡い水色）だけ。
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror, build, face_wh, FACES  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/young_thunder_wing_lowpoly.geo.json'
PPU = 2

MATS = {
    'sl': {'ramp': ['#262c3c', '#2f3749', '#394257', '#444e65', '#505b73', '#5d6981', '#6b7890', '#7b889f'], 'pat': 'plain', 'noise': 0.3},
    'dn': {'ramp': ['#8a8ea3', '#9a9eb2', '#aaaec0', '#babdcd', '#c8cbd8', '#d5d7e2', '#e1e3eb', '#eceef3'], 'pat': 'plain', 'noise': 0.35},
    'nv': {'ramp': ['#11141d', '#171b27', '#1d2230', '#232939', '#2a3142', '#31394c', '#384156', '#404a60'], 'pat': 'plain', 'noise': 0.25},
    'bk': {'ramp': ['#8a7344', '#9e8651', '#b19960', '#c3ab70', '#d3bc81', '#e0cb92', '#ebd8a4', '#f4e5b8'], 'pat': 'plain', 'noise': 0.2},
    'lg': {'ramp': ['#7a5a1c', '#8f6c24', '#a47f2e', '#b8922e', '#c9a43c', '#d8b44a', '#e8c45a', '#f2d476'], 'pat': 'plain', 'noise': 0.25},
    'bn': {'ramp': ['#8f8a7a', '#a39e8c', '#b6b19f', '#c7c3b2', '#d6d3c4', '#e2e0d3', '#eceae0', '#f6f5ee'], 'pat': 'plain', 'noise': 0.2},
    'lt': {'ramp': ['#2e1d12', '#3a2517', '#472e1c', '#543722', '#614028', '#6e4a2f', '#7c5537', '#8a6040'], 'pat': 'leather', 'noise': 0.3},
    'cc': {'ramp': ['#121a36', '#172143', '#1c2850', '#22305e', '#28386b', '#2f4179', '#374a87', '#405496'], 'pat': 'cloth', 'noise': 0.2},
    'gl': {'ramp': ['#5fc8ef', '#74d3f4', '#89ddf8', '#9fe6fb', '#b5eefd', '#caf4fe', '#def9ff', '#f2fdff'], 'pat': 'crystal', 'glow': True},
    'cl': {'ramp': ['#000000'] * 8, 'pat': 'clear'},
}

P = {
    'n': '#1d2230', 'N': '#2a3142', 'v': '#444e65', 'V': '#5d6981', 'S': '#7b889f', 'L': '#a7b2c6',
    'w': '#eef0f5', 'W': '#c8cbd8', 'd': '#aaaec0', 'D': '#8a8ea3',
    'k': '#0b0d12', 'e': '#f0b848', 'E': '#ffe2a0',
    'b': '#ebd8a4', 'B': '#c3ab70', 'o': '#6e5a34', 'y': '#e8c45a', 'Y': '#a47f2e',
    'c': '#1c2850', 'C': '#2f4179', 'q': '#e8dcb5', 'l': '#3a2517', 'm': '#7c5537',
    'g': '#c8f6ff', 'G': '#ffffff', 'h': '#7fdcff',
}
GLOW = 'gGh'


def tri(x, period, amp):
    t = x % period
    half = period / 2.0
    return amp * (t / half if t < half else (period - t) / half)


def fsize(box, face):
    return dict(zip(FACES, face_wh(box, PPU)))[face]


def paint(box, face, fn, glow=''):
    """面の大きさ（w, h）を確かめて fn(x, y, w, h) -> 字 で絵を作る（大きさが合わずに切られるのを防ぐ）"""
    w, h = fsize(box, face)
    box.art[face] = ([''.join(fn(x, y, w, h) for x in range(w)) for y in range(h)], P, glow)
    return box


def rod(name, bone, a, b, w, d, mat, over=0.6, **kw):
    """a から b へ伸びる角材を X だけで回して置く（首・脚・指など Y-Z の面で傾く部品）。w = X の幅、d = Z の厚さ"""
    dy, dz = b[1] - a[1], b[2] - a[2]
    ln = math.hypot(dy, dz)
    x = (a[0] + b[0]) / 2
    if dy <= 0:
        th = math.degrees(math.atan2(dz, -dy))
        frm, to = [x - w / 2, a[1] - ln - over, a[2] - d / 2], [x + w / 2, a[1] + over, a[2] + d / 2]
    else:
        th = math.degrees(math.atan2(-dz, dy))
        frm, to = [x - w / 2, a[1] - over, a[2] - d / 2], [x + w / 2, a[1] + ln + over, a[2] + d / 2]
    return Box(name, bone, frm, to, mat, rot=[round(th, 2), 0, 0], pivot=[x, a[1], a[2]], **kw)


def flat(name, bone, a, length, ang, th, wd, mat, **kw):
    """X に沿う平たい板（羽根）を a から +X へ length だけ伸ばし、Y だけで回す。ang の + で先が -Z（後ろ）へ振れる"""
    frm = [a[0], a[1] - th / 2, a[2] - wd / 2]
    to = [a[0] + length, a[1] + th / 2, a[2] + wd / 2]
    return Box(name, bone, frm, to, mat, rot=[0, round(ang, 2), 0], pivot=list(a), **kw)


def back_flat(name, bone, a, length, ang, th, wd, mat, **kw):
    """-Z（後ろ）へ伸びる平たい板（尾羽）。ang の + で先が +X へ振れる"""
    frm = [a[0] - wd / 2, a[1] - th / 2, a[2] - length]
    to = [a[0] + wd / 2, a[1] + th / 2, a[2]]
    return Box(name, bone, frm, to, mat, rot=[0, round(-ang, 2), 0], pivot=list(a), **kw)


# ---- 模様 ----

def scallop(x, y, w, h, cw=12, ch=8):
    """羽の重なり（鱗のような段）: 段ごとに半分ずらした U の縁"""
    r = y // ch
    cx, cy = (x + (r % 2) * (cw // 2)) % cw, y % ch
    if cy == ch - 1 and 0 < cx < cw - 1:
        return 'N'
    if cx in (0, cw - 1) and cy >= ch - 3:
        return 'N'
    if cy == 0 and 3 <= cx <= cw - 4:
        return 'V'
    return '.'


def primary_up(x, y, w, h):
    """初列風切りの上（列 0 が先）: 濃紺の先・白い雷のジグザグの帯・青灰の根元、真ん中に明るい軸"""
    band = 14 + int(tri(y, 6, 3))
    if x < 10:
        return 'n' if (y not in (0, h - 1) or x > 2) else 'N'
    if band <= x <= band + 2:
        return 'w'
    if y == h // 2 and x > 10:
        return 'L'
    if x < band:
        return 'N'
    return '.'


def tail_up(x, y, w, h):
    """尾羽の上（行 0 が先）: 濃紺の先・白いジグザグの帯・青灰"""
    band = 12 + int(tri(x, 6, 3))
    if y < 9:
        return 'n'
    if band <= y <= band + 2:
        return 'w'
    if x == w // 2 and y > 9:
        return 'L'
    if y < band:
        return 'N'
    return '.'


def sec_up(x, y, w, h):
    """次列風切り（行 0 が後ろの縁）: 羽根の区切り・先の濃紺・ジグザグの白"""
    if x % 12 == 0:
        return 'N'
    if y < 5:
        return 'n'
    band = 7 + int(tri(x, 6, 3))
    if band <= y <= band + 1:
        return 'w'
    return '.'


def sec_tips(x, y, w, h):
    """次列風切りの先の切れ込み（透ける板、行 0 が後ろ）"""
    cx = x % 12
    depth = int(h * (1.0 - abs(cx - 5.5) / 6.0))
    if y < h - depth:
        return '.'
    return 'n' if cx not in (0, 11) else 'k'


def cloth_edge(x, y, w, h):
    """鞍の布: 紺の地に生成りのジグザグの縁"""
    zz = int(tri(x, 6, 2))
    if y >= h - 2 - zz and y < h - zz:
        return 'q'
    if y >= h - zz:
        return 'c'
    return '.'


def down_fringe(x, y, w, h):
    """雛の綿毛の房（透ける板、行 0 が上）: 下へ垂れるふわふわの縁"""
    k = int(tri(x * 7 % 13 + x, 5, h * 0.45))
    if y > h - 1 - k:
        return '.'
    return 'W' if (x + y) % 5 else 'd'


def eye(xf, y, h):
    """頭の横の目（xf = 前からの列）: 金の輪・黒い瞳・白い光。眉の影"""
    cx, cy, r = 9, h * 0.44, 5.6
    d = math.hypot(xf - cx, y - cy)
    if d < 1.9:
        return 'w' if (xf, int(y)) == (cx - 1, int(cy) - 1) else 'k'
    if d < r - 1:
        return 'e'
    if d < r:
        return 'E' if y < cy else 'Y'
    if y < cy - r + 1 and abs(xf - cx) < r + 2:
        return 'k'
    return '.'


def plume(x, y, w, h):
    """冠羽の板（行 0 が上の先）: 先の尖った 1 枚の大きな羽。濃紺の先・白いジグザグ・青灰の羽、真ん中に明るい軸"""
    cx = (w - 1) / 2
    half = (w / 2) * min(1.0, (y + 1) / (h * 0.45))
    if abs(x - cx) > half:
        return '.'
    if y < h * 0.22:
        return 'n'
    zz = h * 0.22 + tri(x, 4, 1.5)
    if zz <= y < zz + 2:
        return 'w'
    if abs(x - cx) < 0.6:
        return 'L'
    return 'S' if x < cx else 'V'


def hackle(x, y, w, h):
    """首の飾り羽（列 0 が後ろ）: 後ろへ尖る羽の列"""
    edge = int(tri(y, 10, w * 0.45))
    if x < edge:
        return '.'
    if x < edge + 3:
        return 'n'
    return 'V' if (y % 10) < 5 else 'S'


def star(x, y, w, h):
    """歌の粒の星（光る透ける板）: 4 つの尖り"""
    cx, cy = (w - 1) / 2, (h - 1) / 2
    ax, ay = abs(x - cx) / (w / 2), abs(y - cy) / (h / 2)
    v = ax * ay * 6 + (ax + ay) * 0.35
    if v < 0.35:
        return 'G' if ax + ay < 0.25 else ('g' if v < 0.2 else 'h')
    return '.'


def model():
    b = []
    # ---- 胴: ふくらんだ綿毛の胸（前で高い）・青灰の背・低い腰 ----
    torso = Box('torso', 'body', [-22, 12, -38], [22, 34, 34], 'sl')
    paint(torso, 'up', scallop)
    paint(torso, 'west', lambda x, y, w, h: 'd' if y > h - 6 else scallop(x, y, w, h))
    paint(torso, 'east', lambda x, y, w, h: 'd' if y > h - 6 else scallop(x, y, w, h))
    paint(torso, 'down', lambda x, y, w, h: 'd')
    b.append(torso)
    breast = Box('breast', 'body', [-22, 9, 18], [22, 37, 46], 'sl', rot=[-6, 0, 0], pivot=[0, 22, 18])
    paint(breast, 'south', lambda x, y, w, h: ('d' if (y % 10 == 9 and (x + (y // 10) * 5) % 10 < 6) else 'W')
          if abs(x - (w - 1) / 2) < w * 0.32 + y * 0.12 else '.')
    paint(breast, 'west', lambda x, y, w, h: 'W' if y > h * 0.55 + (x * 0.25) else scallop(x, y, w, h))
    paint(breast, 'east', lambda x, y, w, h: 'W' if y > h * 0.55 + ((w - 1 - x) * 0.25) else scallop(x, y, w, h))
    paint(breast, 'down', lambda x, y, w, h: 'W')
    b.append(breast)
    bib = Box('breast_bib', 'body', [-15, 13, 44], [15, 33, 50], 'dn', rot=[-6, 0, 0], pivot=[0, 22, 18])
    paint(bib, 'south', lambda x, y, w, h: 'd' if (y % 10 == 9 and (x + (y // 10) * 5) % 10 < 6) else '.')
    b.append(bib)

    rump = Box('rump', 'body', [-18, 15, -62], [18, 32, -34], 'sl', rot=[7, 0, 0], pivot=[0, 24, -34])
    paint(rump, 'up', scallop)
    paint(rump, 'west', lambda x, y, w, h: 'd' if y > h - 5 else scallop(x, y, w, h))
    paint(rump, 'east', lambda x, y, w, h: 'd' if y > h - 5 else scallop(x, y, w, h))
    b.append(rump)
    b.append(Box('belly', 'body', [-20, 9, -36], [20, 13, 20], 'dn'))
    # 脇の綿毛の房（左。右は鏡）
    fr = Box('fluff_l', 'body', [22.2, 4, -32], [22.2, 16, 22], 'cl', rim=False)
    paint(fr, 'west', down_fringe)
    paint(fr, 'east', down_fringe)
    b.append(fr)
    b.append(mirror(fr, 'fluff_r'))

    # ---- 鞍（骨 saddle）: 革の座・前の鞍頭・後ろの鞍尾・腹帯・紺の布 ----
    s = [
        Box('seat', 'saddle', [-11, 33.6, -12], [11, 37.0, 14], 'lt'),
        Box('pommel', 'saddle', [-7, 36, 11], [7, 42, 15], 'lt', rot=[-10, 0, 0], pivot=[0, 36, 13]),
        Box('cantle', 'saddle', [-10, 36, -14], [10, 40.5, -10], 'lt', rot=[8, 0, 0], pivot=[0, 36, -12]),
        Box('girth', 'saddle', [-22.6, 11.4, 0], [22.6, 34.4, 4], 'lt'),
    ]
    paint(s[1], 'south', lambda x, y, w, h: 'b' if y == 0 else '.')
    blanket = Box('blanket', 'saddle', [-15, 33.2, -16], [15, 34.6, 18], 'cc')
    paint(blanket, 'up', lambda x, y, w, h: 'q' if (x in (1, w - 2) or y in (1, h - 2)) else '.')
    s.append(blanket)
    drape = Box('drape_l', 'saddle', [22.0, 22, -15], [23.0, 34.6, -0.4], 'cc')
    paint(drape, 'west', cloth_edge)
    s.append(drape)
    s.append(mirror(drape, 'drape_r'))
    b += s

    # ---- 首（骨 neck）: 前へ伸び上がる。前は綿毛、うなじに冠の羽の列 ----
    nk = rod('neck', 'neck', (0, 28, 42), (0, 50, 68), 22, 20, 'sl')
    paint(nk, 'south', lambda x, y, w, h: 'd' if 3 < x < w - 4 else '.')
    paint(nk, 'west', lambda x, y, w, h: 'd' if x > w - 7 else '.')
    paint(nk, 'east', lambda x, y, w, h: 'd' if x < 6 else '.')
    b.append(nk)
    for nm, x0, ry in (('hackle_l', 10.6, 14), ('hackle_r', -10.6, -14)):
        hk = Box(nm, 'neck', [x0, 30, 36], [x0, 50, 62], 'cl', rim=False, rot=[-30, ry, 0], pivot=[x0, 40, 58])
        paint(hk, 'west', lambda x, y, w, h: hackle(x, y, w, h))
        paint(hk, 'east', lambda x, y, w, h: hackle(w - 1 - x, y, w, h))
        b.append(hk)

    # ---- 頭（骨 head）: 大きな頭・太い鉤の嘴・険しい眉・大きな金の目 ----
    sk = Box('skull', 'head', [-14, 40, 60], [14, 65, 92], 'sl')
    paint(sk, 'west', lambda x, y, w, h: eye(w - 1 - x, y, h) if eye(w - 1 - x, y, h) != '.' else ('d' if y > h - 7 and x > w * 0.4 else '.'))
    paint(sk, 'east', lambda x, y, w, h: eye(x, y, h) if eye(x, y, h) != '.' else ('d' if y > h - 7 and x < w * 0.6 else '.'))
    paint(sk, 'up', lambda x, y, w, h: 'N' if abs(x - (w - 1) / 2) < 3 else '.')
    paint(sk, 'south', lambda x, y, w, h: 'd' if y > h - 8 else '.')
    paint(sk, 'down', lambda x, y, w, h: 'd')
    b.append(sk)
    b.append(Box('cheek_down', 'head', [-14.6, 38.5, 62], [14.6, 47, 88], 'dn'))
    brow = Box('brow_l', 'head', [9.5, 58, 74], [15.2, 62.5, 95], 'nv', rot=[-8, 0, -12], pivot=[12, 60, 84])
    paint(brow, 'up', lambda x, y, w, h: 'S' if x in (0, w - 1) else '.')
    b.append(brow)
    b.append(mirror(brow, 'brow_r'))
    cere = Box('cere', 'head', [-8.4, 45, 89], [8.4, 59, 94], 'lg')
    b.append(cere)
    bu = Box('beak_up', 'head', [-7, 44.5, 92], [7, 57.5, 107], 'bk', rot=[6, 0, 0], pivot=[0, 52, 92])
    paint(bu, 'up', lambda x, y, w, h: 'w' if abs(x - (w - 1) / 2) < 1.2 else '.')
    paint(bu, 'west', lambda x, y, w, h: 'o' if y == h - 1 else ('k' if (y == h - 4 and w - 7 < x < w - 4) else '.'))
    paint(bu, 'east', lambda x, y, w, h: 'o' if y == h - 1 else ('k' if (y == h - 4 and 3 < x < 7) else '.'))
    b.append(bu)
    hook = Box('beak_hook', 'head', [-5, 37.5, 102], [5, 51, 110.5], 'bk', rot=[14, 0, 0], pivot=[0, 50, 104])
    paint(hook, 'south', lambda x, y, w, h: 'o' if y > h - 6 else ('w' if y < 2 else '.'))
    paint(hook, 'west', lambda x, y, w, h: 'o' if y > h - 6 else '.')
    paint(hook, 'east', lambda x, y, w, h: 'o' if y > h - 6 else '.')
    b.append(hook)
    bl = Box('beak_lo', 'head', [-6, 40, 89], [6, 45, 103], 'bk')
    paint(bl, 'up', lambda x, y, w, h: 'o')
    paint(bl, 'west', lambda x, y, w, h: 'k' if y == 0 else '.')
    paint(bl, 'east', lambda x, y, w, h: 'k' if y == 0 else '.')
    b.append(bl)
    # 冠羽: 後ろへなびく 3 枚（真ん中と左右）
    for nm, x0, ry, hh in (('crest_c', 0, 0, 30), ('crest_l', 6, 30, 22), ('crest_r', -6, -30, 22)):
        c = Box(nm, 'head', [x0, 60, 59], [x0, 60 + hh, 73], 'cl', rim=False, rot=[52, ry, 0], pivot=[x0, 62, 67])
        paint(c, 'west', lambda x, y, w, h: plume(x, y, w, h))
        paint(c, 'east', lambda x, y, w, h: plume(w - 1 - x, y, w, h))
        b.append(c)

    # ---- 歌の粒（骨 mote）: 額に浮く光る菱と、十字の星の板。唯一の光る所 ----
    b.append(Box('mote_gem', 'mote', [-3.5, 64, 70.5], [3.5, 71, 77.5], 'gl', rot=[45, 0, 45], pivot=[0, 67.5, 74]))
    for nm, frm, to in (('mote_star_a', [-8, 59.5, 74], [8, 75.5, 74]), ('mote_star_b', [0, 59.5, 66], [0, 75.5, 82])):
        st = Box(nm, 'mote', frm, to, 'cl', rim=False)
        for f in (('north', 'south') if frm[2] == to[2] else ('east', 'west')):
            paint(st, f, star, glow=GLOW)
        b.append(st)

    # ---- 翼（左 = +X。右は鏡）: 腕の前縁・段の雨覆い・次列風切り・開いた初列風切り ----
    w = []
    arm = Box('arm_l', 'wing_l', [20, 29, 4], [86, 36, 20], 'sl')
    paint(arm, 'up', lambda x, y, w_, h: 'L' if y > h - 3 else scallop(x, y, w_, h))
    paint(arm, 'south', lambda x, y, w_, h: 'L' if y < 2 else '.')
    w.append(arm)
    cov = Box('cov_l', 'wing_l', [21, 30, -12], [85, 34.5, 5], 'sl')
    paint(cov, 'up', lambda x, y, w_, h: scallop(x, y, w_, h, 14, 9))
    paint(cov, 'down', lambda x, y, w_, h: 'd' if y > 4 else '.')
    w.append(cov)
    sec = Box('sec_l', 'wing_l', [22, 30.6, -30], [84, 33.0, -11], 'sl')
    paint(sec, 'up', sec_up)
    paint(sec, 'down', sec_up)
    w.append(sec)
    tips = Box('sec_tips_l', 'wing_l', [22, 31.8, -38], [84, 31.8, -29.6], 'cl', rim=False)
    paint(tips, 'up', sec_tips)
    paint(tips, 'down', lambda x, y, w_, h: sec_tips(x, h - 1 - y, w_, h))
    w.append(tips)
    # 手先（骨 wing_l_tip）
    hand = Box('hand_l', 'wing_l_tip', [80, 30, 0], [124, 35.5, 15], 'sl', rot=[0, 4, 0], pivot=[80, 33, 6])
    paint(hand, 'up', lambda x, y, w_, h: 'L' if y > h - 3 else scallop(x, y, w_, h, 14, 9))
    paint(hand, 'south', lambda x, y, w_, h: 'L' if y < 2 else '.')
    w.append(hand)
    w.append(Box('hand2_l', 'wing_l_tip', [120, 30.8, 2], [138, 34.6, 11], 'sl', rot=[0, 6, 0], pivot=[120, 33, 6]))
    pc = Box('pcov_l', 'wing_l_tip', [80, 30.6, -12], [122, 34, 1], 'sl', rot=[0, 4, 0], pivot=[80, 33, 6])
    paint(pc, 'up', lambda x, y, w_, h: scallop(x, y, w_, h, 14, 9))
    w.append(pc)
    for i in range(6):
        base = (126 - i * 7.5, 32.2 - i * 0.15, 4 - i * 3.2)
        ln = 50 - i * 4.5
        ang = 4 + i * 11
        p = flat(f'prim{i}_l', 'wing_l_tip', base, ln, ang, 1.6, 7.0, 'sl')
        paint(p, 'up', primary_up)
        paint(p, 'down', primary_up)
        w.append(p)
    # 小翼羽（手首の前の小さな羽）
    al = flat('alula_l', 'wing_l_tip', (84, 34.5, 14), 22, -8, 1.4, 5, 'sl')
    paint(al, 'up', lambda x, y, w_, h: 'n' if x < 6 else '.')
    w.append(al)
    for x in w:
        b.append(x)
        b.append(mirror(x, x.name[:-2] + '_r', x.bone.replace('wing_l', 'wing_r')))

    # ---- 尾（骨 tail）: 腰の付け根と扇の尾羽 5 枚 ----
    tb = Box('tail_base', 'tail', [-12, 23, -66], [12, 31, -52], 'sl', rot=[8, 0, 0], pivot=[0, 28, -52])
    paint(tb, 'up', scallop)
    b.append(tb)
    for i, (dx, ang, ln) in enumerate(((0, 0, 36), (5, 14, 34), (-5, -14, 34), (9, 28, 30), (-9, -28, 30))):
        t = back_flat(f'tailf{i}', 'tail', (dx, 26.5 - abs(dx) * 0.05, -58), ln, ang, 1.6, 9, 'sl')
        t.rot = [10, t.rot[1], 0]
        paint(t, 'up', tail_up)
        paint(t, 'down', tail_up)
        b.append(t)

    # ---- 脚（左。右は鏡）: 綿毛の腿・黄色い鱗の脛・前 3 本と後ろ 1 本の指・白い大きな爪 ----
    lg = []
    th = Box('thigh_l', 'leg_l', [4.5, 12, -17], [16.5, 25, -1], 'dn')
    paint(th, 'down', lambda x, y, w_, h: down_fringe(x, y, w_, h) if down_fringe(x, y, w_, h) != '.' else 'D')
    lg.append(th)
    ts = rod('tars_l', 'leg_l', (10.5, 14, -9), (10.5, 3.6, -7.5), 4.6, 4.6, 'lg')
    paint(ts, 'south', lambda x, y, w_, h: 'Y' if y % 4 == 3 else '.')
    paint(ts, 'north', lambda x, y, w_, h: 'Y' if y % 4 == 3 else '.')
    lg.append(ts)
    lg.append(Box('foot_l', 'leg_l', [7.5, 1.8, -10.5], [13.5, 5.2, -4.5], 'lg'))
    for i, dx in enumerate((-2.4, 0, 2.4)):
        x0 = 10.5 + dx
        tz = 3.5 - abs(dx) * 0.6
        lg.append(rod(f'toe{i}_l', 'leg_l', (x0, 3.6, -5.5), (x0, 2.2, tz), 1.9, 1.9, 'lg'))
        lg.append(rod(f'talon{i}_l', 'leg_l', (x0, 2.6, tz - 0.4), (x0, 0.0, tz + 2.8), 1.4, 1.4, 'bn'))
    lg.append(rod('toeb_l', 'leg_l', (10.5, 3.6, -9.5), (10.5, 2.4, -14.5), 1.9, 1.9, 'lg'))
    lg.append(rod('talonb_l', 'leg_l', (10.5, 2.8, -14.2), (10.5, 0.0, -17.0), 1.4, 1.4, 'bn'))
    for x in lg:
        b.append(x)
        b.append(mirror(x, x.name[:-2] + '_r', 'leg_r'))
    return b


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    r = build(model(), MATS, BONES, out / 'young_thunder_wing_F.geo.json', out / 'young_thunder_wing_F.png', PPU,
              'geometry.young_thunder_wing_lowpoly', glow_png=out / 'young_thunder_wing_glow.png')
    print(r)
