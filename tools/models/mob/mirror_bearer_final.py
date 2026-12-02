# -*- coding: utf-8 -*-
"""鏡背負い（mirror_bearer）の箱の模型（12/02、手順 1 のラフ。組 moon02）。
  python -I tools/models/mob/mirror_bearer_final.py <出力フォルダ>
満月の野の敵。背に丸い鏡を負う月の亀。満ちでは鏡で光を集めて線で放ち、引きでは殻にこもる（doc 46 の 4.5）。
形: 低く平たい玄武岩の甲羅（六角の甲板を銀の線で描く・縁は張り出して頭と脚を隠せる）・甲羅の上の銀の台から前上へ傾いた丸い鏡・
鏡の前に細い腕 2 本で支えた星の結晶・頭に立つ銀の三日月の冠と白い嘴・外へ張り出す太い脚に鱗の板と広い足と銀の爪・短い尾。
色: 甲羅は玄武岩の青黒（六角の銀の線）/ 皮膚は月の砂の灰（暗い鱗）/ 鏡と冠と爪は銀（鏡の面は淡い青のきらめき）。
光る所: 鏡の前の星の結晶（淡い金）だけ。
前は -Z、左は -X、1 単位 = 2 画素。骨は今の geo のまま。
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box as L, mirror, build, seg  # noqa: E402
from ash_kit import draw, check, rod_z, ramp  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/mirror_bearer_lowpoly.geo.json'

MATS = {
    'sh': {'ramp': ramp('#161a26', '#5a6480'), 'noise': 0.3},
    'sd': {'ramp': ramp('#0c0e15', '#363c50'), 'noise': 0.25},
    'sk': {'ramp': ramp('#3e3c36', '#b4ae98'), 'noise': 0.3},
    'sv': {'ramp': ramp('#5c6274', '#eef1f8'), 'pat': 'metal', 'noise': 0.15},
    'bl': {'ramp': ramp('#6e6858', '#f0ead6'), 'noise': 0.2},
    'st': {'ramp': ramp('#c8a040', '#fff8d0'), 'noise': 0.1, 'glow': True},
    'cl': {'ramp': ['#000000'] * 8, 'pat': 'clear'},
}
P = {'k': '#0c0e15', 'd': '#22283a', 's': '#5a6480', 'v': '#aab2c8', 'V': '#eef1f8',
     'm': '#9fb4d8', 'M': '#d8e6fa', 'n': '#6a6658', 'q': '#8a8676', 'b': '#d8d0b8', 'B': '#f0ead6'}

TILT = -34          # 鏡の傾き（X。- で上が後ろへ倒れ、面が前上を向く）
HINGE = (14.0, 3.0)  # 鏡の蝶番（骨 mirror の支点の y, z）


def tilt(p):
    """鏡の傾きで点を回す（箱の rot と同じ向き: + で上の端が -Z へ）"""
    t = math.radians(TILT)
    y, z = p[1] - HINGE[0], p[2] - HINGE[1]
    return [p[0], HINGE[0] + y * math.cos(t) + z * math.sin(t), HINGE[1] + z * math.cos(t) - y * math.sin(t)]


def mirror2(b, name, bone):
    m = mirror(b, name, bone)
    for f in ('east', 'west'):
        if f in m.art:
            ln, pal, gl = m.art[f]
            m.art[f] = ([x[::-1] for x in ln], pal, gl)
    return m


def scutes(x, y, w, h):
    # 甲板: 段ごとにずらした六角（煉瓦）の銀の線
    row = y // 10
    off = 7 if row % 2 else 0
    if y % 10 == 0 or (x + off) % 14 == 0:
        return 'v'
    if y % 10 == 1 or (x + off) % 14 == 1:
        return 'd'
    return '.'


def shell():
    b = []
    pl = L('plastron', 'body', [-7.4, 3.0, -8.6], [7.4, 4.8, 8.6], 'bl')
    draw(pl, 'down', lambda x, y, w, h: 'n' if y % 6 == 0 or x == w // 2 else '.', P)
    b.append(pl)
    rim = L('rim', 'body', [-9.6, 4.4, -10.8], [9.6, 6.6, 10.6], 'sd')
    marg = lambda x, y, w, h: 'V' if y == 0 else ('d' if x % 7 == 0 else '.')
    for f in ('north', 'south', 'east', 'west'):
        draw(rim, f, marg, P)
    b.append(rim)
    dome = L('dome', 'body', [-8.4, 6.2, -9.4], [8.4, 10.0, 9.2], 'sh', rot=[5, 0, 0], pivot=[0, 6.4, -9.4])
    for f in ('east', 'west', 'north', 'south'):
        draw(dome, f, lambda x, y, w, h: 'v' if y == 0 else ('d' if x % 9 == 4 and y > 1 else '.'), P)
    draw(dome, 'up', scutes, P)
    b.append(dome)
    top = L('top', 'body', [-6.0, 9.6, -5.6], [6.0, 12.2, 8.0], 'sh', rot=[5, 0, 0], pivot=[0, 6.4, -9.4])
    draw(top, 'up', scutes, P)
    for f in ('east', 'west', 'north', 'south'):
        draw(top, f, lambda x, y, w, h: 'V' if y == 0 else '.', P)
    b.append(top)
    # 鏡の台（銀の輪の座）
    seat = L('seat', 'body', [-3.4, 12.2, -0.4], [3.4, 13.6, 6.4], 'sv')
    b.append(seat)
    tail = L('tail_c', 'tail', [-1.3, 5.2, 8.6], [1.3, 7.6, 13.0], 'sk', rot=[-14, 0, 0], pivot=[0, 7, 9])
    tip = L('tail_tip', 'tail', [-0.7, 5.0, 12.4], [0.7, 6.4, 14.6], 'sk', rot=[-24, 0, 0], pivot=[0, 6.6, 12.6])
    b += [tail, tip]
    return b


def disc():
    """丸い鏡: 3 枚の箱を段に重ねた円（奥行きを少しずつ変えて面の重なりを避ける）"""
    cy, r = 20.0, 5.8
    z0 = 2.4
    parts = [('disc_w', 5.8, 3.0, 0.0), ('disc_m', 4.6, 4.8, 0.12), ('disc_t', 3.0, 5.8, 0.24)]
    b = []
    for nm, hx, hy, dz in parts:
        bx = L(nm, 'mirror', [-hx, cy - hy, z0 - dz], [hx, cy + hy, z0 + 1.4 + dz], 'sv', rot=[TILT, 0, 0], pivot=[0, HINGE[0], HINGE[1]])

        def face(x, y, w, h, hx=hx, hy=hy):
            wx = -hx + (x + 0.5) / 2.0          # north の面の左は +X だが円は左右対称
            wy = hy - (y + 0.5) / 2.0
            d = math.hypot(wx, wy)
            if d > r - 1.0:
                return 'V' if d < r - 0.5 else 'v'
            if abs(wx + wy) < 0.6 or abs(wx + wy - 2.2) < 0.35:
                return 'M'
            return 'm' if d < r - 1.6 else 's'
        draw(bx, 'north', face, P)

        def back(x, y, w, h, hx=hx, hy=hy):
            wx = -hx + (x + 0.5) / 2.0
            wy = hy - (y + 0.5) / 2.0
            d = math.hypot(wx, wy)
            if d > r - 1.0:
                return 'v'
            a = math.degrees(math.atan2(wy, wx)) % 45
            return 'v' if a < 6 and d > 1.2 else ('d' if d > 1.2 else 'V')
        draw(bx, 'south', back, P)
        b.append(bx)
    # 台から鏡の下の縁へ立つ銀の柱（鏡と一緒に傾く）
    b.append(L('post', 'mirror', [-1.2, 11.6, z0 + 0.1], [1.2, cy - r + 1.2, z0 + 1.3], 'sv', rot=[TILT, 0, 0], pivot=[0, HINGE[0], HINGE[1]]))
    # 星の結晶と支える腕（腕は鏡の下の縁の左右から星へ）
    star = tilt([0, cy - 0.6, -3.4])
    sx, sy, sz = star
    b.append(L('star_v', 'mirror', [sx - 0.8, sy - 2.2, sz - 0.8], [sx + 0.8, sy + 2.2, sz + 0.8], 'st'))
    b.append(L('star_h', 'mirror', [sx - 2.2, sy - 0.8, sz - 0.8], [sx + 2.2, sy + 0.8, sz + 0.8], 'st'))
    b.append(L('star_z', 'mirror', [sx - 0.8, sy - 0.8, sz - 2.0], [sx + 0.8, sy + 0.8, sz + 2.0], 'st'))
    a = tilt([-4.2, cy - 3.6, z0])
    arm = seg('arm_l', 'mirror', a, [sx - 0.6, sy - 0.4, sz + 0.4], 0.7, 0.7, 'sv')
    b.append(arm)
    b.append(mirror2(arm, 'arm_r', 'mirror'))
    return b


def head():
    b = []
    neck = L('neck', 'head', [-2.4, 5.0, -11.6], [2.4, 9.2, -5.6], 'sk')
    for f in ('east', 'west', 'up'):
        draw(neck, f, lambda x, y, w, h: 'n' if (x + 2 * (y // 3)) % 4 == 0 and y % 3 == 0 else '.', P)
    sk = L('skull', 'head', [-2.9, 5.6, -15.4], [2.9, 10.6, -10.8], 'sk')
    draw(sk, 'north', lambda x, y, w, h: 'B' if y == h - 1 else ('n' if y == 0 else '.'), P)
    for f in ('east', 'west'):
        draw(sk, f, lambda x, y, w, h: 'B' if y == h - 1 else '.', P)
    draw(sk, 'up', lambda x, y, w, h: 'n' if x in (2, w - 3) and y > 2 else '.', P)
    beak = L('beak', 'head', [-1.9, 5.0, -16.6], [1.9, 7.8, -14.8], 'bl', rot=[18, 0, 0], pivot=[0, 7.6, -15])
    draw(beak, 'north', lambda x, y, w, h: 'n' if y == h - 1 else '.', P)
    eye = L('eye_l', 'head', [-3.2, 8.2, -14.4], [-2.6, 9.6, -12.8], 'sd')
    draw(eye, 'west', lambda x, y, w, h: 'V' if (x, y) == (0, 0) else 'k', P)
    # 三日月の冠（厚さ 0 の板。前後の両面に描く）
    crown = L('crown', 'head', [-4.0, 10.2, -12.6], [4.0, 16.6, -12.6], 'cl', rim=False)

    def cres(x, y, w, h):
        u, v = (x + 0.5 - w / 2) / (w / 2), (y + 0.5) / h
        d1 = math.hypot(u, v)
        d2 = math.hypot(u / 0.72, (v + 0.3) / 0.92)
        if d1 <= 1.0 and d2 > 1.0:
            return 'V' if d1 > 0.8 else 'v'
        return '.'
    for f in ('north', 'south'):
        draw(crown, f, cres, P)
    band = L('band', 'head', [-3.0, 10.4, -13.4], [3.0, 11.2, -11.8], 'sv')
    b += [neck, sk, beak, eye, mirror2(eye, 'eye_r', 'head'), crown, band]
    return b


def leg(bone, fx, fz):
    """fx, fz: 支点。前脚は足を前へ、後ろ脚は後ろへ（fz の符号）"""
    sz = -1 if fz < 0 else 1
    b = []
    up = rod_z(f'{bone}_up', bone, [fx + 0.6, 6.4, fz], [fx - 4.8, 3.6, fz], 4.0, 3.6, 'sk')
    for f in ('north', 'south', 'up'):
        draw(up, f, lambda x, y, w, h: 'n' if (x // 2 + y // 2) % 3 == 0 else '.', P)
    lo = L(f'{bone}_lo', bone, [fx - 6.0, 0.8, fz + sz * 1.2 - 1.6], [fx - 3.2, 4.8, fz + sz * 1.2 + 1.6], 'sk')
    for f in ('north', 'south', 'east', 'west'):
        draw(lo, f, lambda x, y, w, h: 'n' if (x + y) % 4 == 0 else '.', P)
    plate = L(f'{bone}_plate', bone, [fx - 6.6, 2.4, fz + sz * 1.2 - 1.8], [fx - 5.8, 5.2, fz + sz * 1.2 + 1.8], 'sh')
    draw(plate, 'west', lambda x, y, w, h: 'V' if y == 0 else ('v' if x in (0, w - 1) else '.'), P)
    foot = L(f'{bone}_foot', bone, [fx - 7.0, 0.0, fz + sz * 1.2 - 2.6], [fx - 2.6, 1.6, fz + sz * 1.2 + 2.6], 'sk')
    draw(foot, 'up', lambda x, y, w, h: 'n' if y % 3 == 0 else '.', P)
    b += [up, lo, plate, foot]
    ff = fz + sz * 1.2 - 2.6   # 足の前の縁
    for i, dx in enumerate((-6.2, -4.8, -3.4)):
        b.append(L(f'{bone}_cl{i}', bone, [fx + dx - 0.5, 0.0, ff - 1.6], [fx + dx + 0.5, 0.9, ff + 0.4], 'sv'))
    return b


def legs():
    b = []
    for bone, fz in (('leg_fl', -5.0), ('leg_bl', 5.0)):
        src = leg(bone, -6.0, fz)
        b += src
        rb = bone[:-1] + 'r'
        b += [mirror2(x, x.name.replace(bone, rb), rb) for x in src]
    return b


def model():
    return shell() + disc() + head() + legs()


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    bx = model()
    check(bx, MATS)
    r = build(bx, MATS, BONES, out / 'mirror_bearer_F.geo.json', out / 'mirror_bearer_F.png', 2,
              'geometry.mirror_bearer_lowpoly', glow_png=out / 'mirror_bearer_glow.png')
    print(r)
