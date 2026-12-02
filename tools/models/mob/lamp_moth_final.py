# -*- coding: utf-8 -*-
"""灯蛾（lamp_moth）のラフ（12/02、手順 1 の箱の設計、組 moon01）。
  python -I tools/models/mob/lamp_moth_final.py <出力フォルダ>
終章の島 2「灯の島」の敵。灯台の光から生まれる白金の蛾で、ふわりと寄って触れる 1 秒前に強く光る（doc 50）。前は -Z、1 単位 = 2 画素。骨は今の geo のまま。
形: 白い毛の太い胸・後ろへ細る節の腹の先に金の枠の小さな灯籠（尾の灯）・頭の左右に黒い大きな複眼と金の羽毛の触角・
左右に大きく開いた尖った前翅と丸い後翅（厚さ 0 の板。前の縁に金の翅脈の角材）。
色: 白〜灰青の毛と翅 / 白金（金の翅脈・縁・灯の紋）/ 複眼は暗い灰青。
光る所: 腹の先の灯籠だけ（灯から生まれた蛾。触れる前に光る所）。
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror, build, seg  # noqa: E402
from ash_kit import draw, check, wh  # noqa: E402
from geo_preview import rot_about, bb_rot, bb_piv  # noqa: E402


def tr(p, rot, piv):
    """geo の点を箱と同じ回し方で回す（板の縁に角材を沿わせる）"""
    q = rot_about([-p[0], p[1], p[2]], bb_rot(rot), bb_piv(piv))
    return (-q[0], q[1], q[2])

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/lamp_moth_lowpoly.geo.json'

MATS = {
    'wf': {'ramp': ['#8e93a6', '#a6aabb', '#bec1cf', '#d2d5df', '#e2e4ec', '#eceef4', '#f6f7fa', '#ffffff'], 'noise': 0.3, 'pat': 'hair'},
    'gd': {'ramp': ['#5a4020', '#76562a', '#937035', '#aa8032', '#c49a45', '#dcb250', '#eed07a', '#fade8c'], 'noise': 0.2, 'pat': 'metal'},
    'dk': {'ramp': ['#141620', '#1c1f2c', '#252838', '#2e3244', '#383d52', '#444a60', '#52596f', '#62697f'], 'noise': 0.2},
    'lt': {'ramp': ['#e0a040', '#eab456', '#f2c66c', '#f8d684', '#fce39c', '#ffedb6', '#fff5d0', '#fffaea'], 'noise': 0.1, 'glow': True},
    'cl': {'ramp': ['#000000'] * 8, 'pat': 'clear'},
}

P = {
    'w': '#f6f7fa', 'W': '#ffffff', 'c': '#d2d5df', 'C': '#aeb2c2', 'v': '#8e93a6',
    'o': '#aa8032', 'g': '#dcb250', 'G': '#fade8c', 'F': '#fff5d0', 'f': '#f2c66c',
    'k': '#1c1f2c', 'K': '#383d52', 'h': '#9aa0b8',
}


def fore(x, y, w, h):
    """前翅（上から見た面）: 根（右の列）から先（左の列）へ尖る。前の縁は金、後ろの縁は灰の縁取り、金の翅脈 3 本、先寄りに灯の紋"""
    s = x / (w - 1)              # 0 根 〜 1 先（up の面は列 0 が +X）
    t = y / (h - 1)              # 0 前 〜 1 後ろ
    back = 1.0 - 0.78 * s ** 1.3
    front = 0.06 * s
    if t < front or t > back:
        return '.'
    if t - front < 0.09:
        return 'g'
    if back - t < 0.10:
        return 'C' if (x // 2) % 2 else 'c'
    # 灯の紋（翅の先寄り）
    dx, dy = (s - 0.62) * (w - 1), (t - 0.36) * (h - 1)
    r = math.hypot(dx, dy * 1.2)
    if r < 1.2:
        return 'F'
    if r < 2.2:
        return 'G'
    if r < 3.1:
        return 'o'
    # 翅脈: 根から放つ 3 本
    for k in (0.32, 0.55, 0.78):
        if abs(t - (k * (1 - 0.6 * s) + 0.05 * s)) < 0.045 and s > 0.08:
            return 'g'
    return 'w' if (x + y) % 5 else 'W'


def hind(x, y, w, h):
    """後翅: 丸い扇。外の縁に金の帯、内は白に灰の点の列"""
    s = x / (w - 1)
    t = y / (h - 1)
    e = (s / 1.0) ** 2 + ((t - 0.42) / 0.58) ** 2
    if e > 1.0 or t < 0.0:
        return '.'
    if e > 0.80:
        return 'o' if e > 0.93 else 'g'
    if 0.55 < e < 0.62 and x % 2 == 0:
        return 'h'
    if abs(t - 0.42 - 0.3 * s) < 0.05:
        return 'g'
    return 'c' if e > 0.4 else 'w'


def feather(x, y, w, h):
    """触角の羽毛: 真ん中の軸と斜めの羽枝"""
    c = (w - 1) / 2
    if abs(x - c) < 0.6:
        return 'g'
    taper = 1 - y / (h - 1) * 0.0
    if (y + abs(x - c)) % 2 == 0 and abs(x - c) <= c * (0.4 + 0.6 * y / (h - 1)) * taper:
        return 'G' if abs(x - c) < 2 else 'o'
    return '.'


def lantern(x, y, w, h):
    """尾の灯籠: 金の枠（縁と縦の桟）と光る中"""
    if y == 0 or y == h - 1 or x == 0 or x == w - 1:
        return 'o'
    if x == w // 2:
        return 'g'
    return 'F' if 1 < y < h - 2 else 'f'


def moth():
    b = []
    B = 'body'
    thorax = Box('thorax', B, [-1.8, 7.2, -2.8], [1.8, 10.6, 0.8], 'wf')
    collar = Box('collar', B, [-2.3, 7.4, -2.9], [2.3, 11.2, -1.6], 'wf')
    ab1 = Box('abdomen1', B, [-1.5, 6.9, 0.4], [1.5, 9.9, 3.2], 'wf')
    ab2 = Box('abdomen2', B, [-1.2, 6.6, 3.0], [1.2, 9.0, 5.4], 'wf', rot=[8, 0, 0], pivot=[0, 8.0, 3.2])
    # 腹の節の縞（灰の帯）
    for x in (ab1, ab2):
        for f in ('east', 'west', 'up', 'down'):
            draw(x, f, lambda xx, yy, w, h, f=f: ('C' if (yy if f in ('east', 'west') else 0) == h - 1 or
                                                     (f in ('up', 'down') and yy % 4 == 3) or
                                                     (f in ('east', 'west') and xx % 4 == 3) else '.'), P)
    lamp_cap = Box('lamp_cap', B, [-1.1, 6.6, 5.0], [1.1, 8.6, 5.8], 'gd', rot=[14, 0, 0], pivot=[0, 7.6, 5.0])
    lamp = Box('lamp', B, [-0.9, 6.0, 5.6], [0.9, 8.0, 7.6], 'lt', rot=[14, 0, 0], pivot=[0, 7.6, 5.0])
    for f in ('north', 'south', 'east', 'west'):
        draw(lamp, f, lantern, P, 'fF')
    lamp_foot = Box('lamp_foot', B, [-0.6, 5.4, 6.2], [0.6, 6.2, 7.0], 'gd', rot=[14, 0, 0], pivot=[0, 7.6, 5.0])
    b += [thorax, collar, ab1, ab2, lamp_cap, lamp, lamp_foot]
    # 脚（胸の下にたたむ 3 対。金の細い節）
    legs = []
    for i, z in enumerate((-2.2, -1.0, 0.2)):
        a = (-1.2, 7.4, z)
        k = (-2.4, 6.4, z - 0.4 + i * 0.3)
        e = (-2.0, 5.0, z - 0.9 + i * 0.6)
        legs.append(seg(f'leg{i}a_l', B, a, k, 0.5, 0.5, 'gd'))
        legs.append(seg(f'leg{i}b_l', B, k, e, 0.4, 0.4, 'dk'))
    for x in legs:
        b.append(x)
        b.append(mirror(x, x.name[:-2] + '_r'))
    # 頭: 丸い頭・左右の大きな複眼・羽毛の触角
    H = 'head'
    head = Box('head', H, [-1.7, 8.0, -4.6], [1.7, 11.0, -2.2], 'wf')
    draw(head, 'north', lambda x, y, w, h: 'C' if y == h - 1 else ('K' if (x in (w // 2 - 1, w // 2) and y == h - 2) else '.'), P)
    b.append(head)
    eye = Box('eye_l', H, [-2.5, 8.4, -4.9], [-0.9, 10.2, -2.8], 'dk')
    for f in ('west', 'north', 'up'):
        draw(eye, f, lambda x, y, w, h: 'W' if (x, y) in ((1, 1), (2, 1), (1, 2)) else ('K' if (x + y) % 3 == 0 else '.'), P)
    ant_base = Box('antenna_l', H, [-1.4, 10.6, -4.0], [-0.6, 11.4, -3.2], 'gd')
    plume = Box('plume_l', H, [-2.4, 10.8, -3.6], [0.0, 15.8, -3.6], 'cl', rim=False, rot=[18, 0, -24], pivot=[-1.0, 10.8, -3.6])
    for f in ('north', 'south'):
        draw(plume, f, lambda x, y, w, h: feather(x, h - 1 - y, w, h), P)
    for x in (eye, ant_base, plume):
        b.append(x)
        b.append(mirror(x, x.name[:-2] + '_r'))
    # 翼（左 = -X。右は鏡）: 前翅・後翅の板と、前の縁の金の翅脈の角材
    W = 'wing_l'
    FR, FP = [0, -8, 12], [-1.2, 9.2, -0.8]
    fw = Box('forewing_l', W, [-11.6, 9.2, -4.4], [-1.2, 9.2, 2.2], 'cl', rim=False, rot=FR, pivot=FP)
    draw(fw, 'up', fore, P)
    draw(fw, 'down', fore, P)
    hw = Box('hindwing_l', W, [-8.8, 8.9, 0.6], [-1.6, 8.9, 7.4], 'cl', rim=False, rot=[0, 12, 7], pivot=[-1.6, 8.9, 0.8])
    draw(hw, 'up', hind, P)
    draw(hw, 'down', hind, P)
    a0, a1 = tr((-1.0, 9.45, -4.1), FR, FP), tr((-11.2, 9.45, -3.9), FR, FP)
    spar = seg('spar_l', W, a0, a1, 0.6, 0.6, 'gd')
    root = Box('wing_root_l', W, [-2.2, 8.4, -2.6], [-1.0, 10.0, 1.6], 'wf')
    for x in (fw, hw, spar, root):
        b.append(x)
        b.append(mirror(x, x.name[:-2] + '_r', 'wing_r'))
    return b


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    bx = moth()
    check(bx, MATS)
    r = build(bx, MATS, BONES, out / 'lamp_moth_F.geo.json', out / 'lamp_moth_F.png', 2,
              'geometry.lamp_moth_lowpoly', glow_png=out / 'lamp_moth_glow.png')
    print(r)
