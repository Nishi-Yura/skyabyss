# -*- coding: utf-8 -*-
"""月跳ね（moon_leaper）の箱の模型（12/02、手順 1 のラフ。組 moon02）。
  python -I tools/models/mob/moon_leaper_final.py <出力フォルダ>
上弦の崖の敵。岩の跳び虫（飛蝗）。長い後ろ脚で崖から崖へ跳び、上から落ちる。近くは短い鎌の前腕で斬る（doc 46 の 4.4）。
形: 前が上がった玄武岩の胸の鞍（銀の縁）・後ろへ下がる 3 節の腹・背より高く折れた後ろ脚（太い腿に矢筈の模様、細い脛に白い棘）・
縦長の顔に左右の複眼と白い大あご・胸から下りる短い中脚・前の短い鎌の前腕（白い刃）・頭から後ろへ反る長い触角。
色: 体は青みの玄武岩（暗い縞）/ 腹の下と鎌の刃・棘は月の砂の生成り / 縁と矢筈は銀。
光る所: 触角の先の星（淡い金）だけ。
前は -Z、左は -X、1 単位 = 2 画素。骨は今の geo のまま。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box as L, mirror, build, seg  # noqa: E402
from ash_kit import draw, check, rod_x, rod_z, ramp  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/moon_leaper_lowpoly.geo.json'

MATS = {
    'bs': {'ramp': ramp('#22263a', '#7a86a4'), 'noise': 0.3},
    'bd': {'ramp': ramp('#101219', '#3e4458'), 'noise': 0.25},
    'sv': {'ramp': ramp('#5c6274', '#e4e8f2'), 'pat': 'metal', 'noise': 0.2},
    'bl': {'ramp': ramp('#6e6858', '#e8e0c8'), 'noise': 0.25},
    'st': {'ramp': ramp('#c8a040', '#fff6c8'), 'noise': 0.1, 'glow': True},
    'cl': {'ramp': ['#000000'] * 8, 'pat': 'clear'},
}
P = {'k': '#0b0c12', 'd': '#1c1f2a', 's': '#4c5468', 'v': '#a8afc2', 'V': '#e4e8f2',
     'b': '#cfc7ae', 'B': '#f0ead6', 'n': '#8a8370', 'y': '#ffe89a', 'Y': '#fffbe6'}


def mirror2(b, name, bone):
    """左右の対。脇（east/west）の絵は前後が返らないので行を逆にする"""
    m = mirror(b, name, bone)
    for f in ('east', 'west'):
        if f in m.art:
            ln, pal, gl = m.art[f]
            m.art[f] = ([x[::-1] for x in ln], pal, gl)
    return m


def stripes(dark_every=4):
    # 横の暗い縞（体節の継ぎ目）と上の銀の線
    def fn(x, y, w, h):
        if y == 0:
            return 'v'
        if (x % dark_every) == dark_every - 1:
            return 'd'
        if y >= h - 2:
            return 'b'
        return '.'
    return fn


def body():
    b = []
    # 胸: 前が上がる（X の + で +Z の端が上がる → 前を上げるので -）
    th = L('thorax', 'body', [-3.6, 4.4, -6.0], [3.6, 11.0, 1.0], 'bs', rot=[-10, 0, 0], pivot=[0, 7, 1])
    draw(th, 'down', lambda x, y, w, h: 'b' if 1 < x < w - 2 else '.', P)
    b.append(th)
    # 胸の鞍（前胸背板）: 胸より広く、左右に垂れる銀の縁
    sad = L('saddle', 'body', [-4.4, 9.6, -6.8], [4.4, 12.4, 1.6], 'bd', rot=[-10, 0, 0], pivot=[0, 7, 1])
    draw(sad, 'up', lambda x, y, w, h: 'V' if x in (0, w - 1) or y in (0, h - 1) else ('v' if x in (w // 2 - 1, w // 2) else '.'), P)
    for f in ('east', 'west'):
        draw(sad, f, lambda x, y, w, h: 'V' if y == h - 1 else ('v' if y == 0 else ('d' if x % 5 == 2 else '.')), P)
    draw(sad, 'north', lambda x, y, w, h: 'V' if y == h - 1 or x in (0, w - 1) else '.', P)
    b.append(sad)
    for nm, x0, y0, y1, z0, z1, tilt in (('abd1', 3.4, 4.6, 10.4, 0.4, 5.6, -6),
                                         ('abd2', 2.9, 3.8, 9.2, 5.0, 9.8, -14),
                                         ('abd3', 2.2, 3.6, 7.4, 9.2, 11.8, -22)):
        a = L(nm, 'body', [-x0, y0, z0], [x0, y1, z1], 'bs', rot=[tilt, 0, 0], pivot=[0, (y0 + y1) / 2, z0])
        for f in ('east', 'west'):
            draw(a, f, stripes(), P)
        draw(a, 'up', lambda x, y, w, h: 'v' if y == 0 else ('d' if y == h - 1 else '.'), P)
        draw(a, 'down', lambda x, y, w, h: 'b' if 0 < x < w - 1 else '.', P)
        b.append(a)
    # 腹の先の産卵管（白い 2 本の小さな刃）
    b.append(L('ovi', 'body', [-0.7, 3.4, 11.2], [0.7, 4.4, 13.2], 'bl', rot=[-30, 0, 0], pivot=[0, 4.4, 11.2]))
    # 中脚（胸から外へ下りる 2 節）
    up = rod_z('mid_up_l', 'body', [-3.0, 6.4, -1.6], [-6.6, 4.6, -1.6], 1.4, 1.4, 'bd')
    lo = rod_z('mid_lo_l', 'body', [-6.3, 5.0, -1.6], [-7.6, 0.2, -1.6], 1.2, 1.2, 'bd')
    tip = L('mid_tip_l', 'body', [-8.6, 0.0, -2.4], [-7.0, 0.8, -0.8], 'bd')
    for x in (up, lo, tip):
        b.append(x)
        b.append(mirror2(x, x.name[:-2] + '_r', 'body'))
    return b


def head():
    b = []
    face = L('face', 'head', [-3.2, 6.2, -11.4], [3.2, 13.6, -5.0], 'bs', rot=[14, 0, 0], pivot=[0, 10, -6])
    # 顔の前: 真ん中の暗い溝と下の白い大あご
    draw(face, 'north', lambda x, y, w, h: 'V' if y == 0 else ('d' if x in (w // 2 - 1, w // 2) and y < h - 3 else ('B' if y >= h - 2 and x % 3 != 2 else '.')), P)
    for f in ('east', 'west'):
        draw(face, f, lambda x, y, w, h: 'v' if y == 0 else ('b' if y >= h - 2 else '.'), P)
    b.append(face)
    # 頭頂の兜（鞍の続き）
    cap = L('cap', 'head', [-3.2, 12.4, -9.4], [3.2, 14.2, -4.2], 'bd', rot=[14, 0, 0], pivot=[0, 10, -6])
    draw(cap, 'up', lambda x, y, w, h: 'V' if y == 0 or x in (0, w - 1) else '.', P)
    b.append(cap)
    # 大あご（白、左右）
    mand = L('mand_l', 'head', [-2.4, 5.4, -10.6], [-0.4, 7.2, -8.2], 'bl', rot=[0, 14, 0], pivot=[-1.4, 6.2, -8.4])
    b.append(mand)
    b.append(mirror2(mand, 'mand_r', 'head'))
    # 複眼（左右に張り出す。暗い玉に銀のきらめき）
    eye = L('eye_l', 'head', [-4.4, 9.6, -10.8], [-2.6, 12.8, -7.2], 'bd', rot=[14, 0, 0], pivot=[0, 10, -6])
    ring = lambda x, y, w, h: 'v' if x in (0, w - 1) or y in (0, h - 1) else ('V' if (x, y) == (1, 1) else 'k')
    for f in ('west', 'north', 'up'):
        draw(eye, f, ring, P)
    b.append(eye)
    b.append(mirror2(eye, 'eye_r', 'head'))
    # 触角: 顔の上から前へ出て、後ろへ大きく反る 2 節。先に星
    a1 = seg('ant1_l', 'head', [-1.4, 12.6, -8.6], [-2.4, 16.2, -10.6], 0.8, 0.8, 'bd')
    b.append(a1)
    a2 = rod_x('ant2_l', 'head', [-2.4, 15.8, -10.4], [-2.4, 19.4, -4.0], 0.7, 0.7, 'bd')
    b.append(a2)
    star_v = L('star_v_l', 'head', [-2.9, 18.3, -4.1], [-1.9, 20.9, -3.1], 'st')
    star_h = L('star_h_l', 'head', [-3.7, 19.1, -4.1], [-1.1, 20.1, -3.1], 'st')
    star_z = L('star_z_l', 'head', [-2.9, 19.1, -4.9], [-1.9, 20.1, -2.3], 'st')
    for x in (a2, star_v, star_h, star_z):
        b.append(mirror2(x, x.name[:-2] + '_r', 'head'))
    b += [star_v, star_h, star_z]
    b.append(mirror2(a1, 'ant1_r', 'head'))
    return b


def chevron(x, y, w, h):
    # 腿の外の矢筈（銀の V が長さに沿って並ぶ）
    if x in (0, w - 1):
        return 'd'
    c = (w - 1) / 2
    if (y - int(abs(x - c))) % 7 in (0, 1):
        return 'v'
    return '.'


def hind_leg():
    b = []
    # 腿: 腰から後ろ上の膝へ（太い。膝は背より高い）
    fem = rod_x('femur_l', 'leg_l', [-4.5, 6.8, 1.6], [-4.5, 16.2, 9.4], 2.4, 3.0, 'bs')
    for f in ('west', 'east'):
        draw(fem, f, chevron, P)
    draw(fem, 'south', lambda x, y, w, h: 'b' if 0 < x < w - 1 else '.', P)
    fem2 = rod_x('femur2_l', 'leg_l', [-4.5, 13.2, 6.6], [-4.5, 16.8, 10.0], 2.0, 2.4, 'bs')
    knee = L('knee_l', 'leg_l', [-6.0, 15.0, 8.6], [-3.4, 17.6, 11.0], 'bd')
    draw(knee, 'up', lambda x, y, w, h: 'V' if y == 0 else '.', P)
    # 脛: 膝から前下の足へ（細い、腿の外）
    tib = rod_x('tibia_l', 'leg_l', [-6.4, 16.2, 10.0], [-6.4, 1.0, 4.6], 1.3, 1.3, 'bd')
    draw(tib, 'west', lambda x, y, w, h: 'v' if x == 0 else '.', P)
    spines = rod_x('spines_l', 'leg_l', [-6.4, 15.0, 11.0], [-6.4, 2.0, 5.8], 0, 2.4, 'cl', rim=False)
    sp = lambda x, y, w, h: ('B' if (y % 5) in (0, 1) and x >= w - 1 - (y % 5) else '.')
    draw(spines, 'west', sp, P)
    draw(spines, 'east', lambda x, y, w, h: sp(w - 1 - x, y, w, h), P)
    foot = L('foot_l', 'leg_l', [-7.4, 0.0, 1.0], [-5.4, 1.4, 5.4], 'bd')
    draw(foot, 'up', lambda x, y, w, h: 'v' if y == h - 1 else '.', P)
    claw = L('claw_l', 'leg_l', [-7.2, 0.0, -0.2], [-5.6, 1.0, 1.2], 'bl')
    b += [fem, fem2, knee, tib, spines, foot, claw]
    return b + [mirror2(x, x.name[:-2] + '_r', 'leg_r') for x in b]


def arm():
    b = []
    # 上腕: 肩から前下へ
    ua = rod_x('uarm_l', 'arm_l', [-3.2, 7.4, -4.0], [-3.2, 3.6, -8.2], 1.6, 1.6, 'bd')
    el = L('elbow_l', 'arm_l', [-4.1, 3.0, -9.0], [-2.3, 4.8, -7.4], 'bs')
    # 鎌: 肘から前上へ反る白い刃、先は下へ曲がる
    bl1 = rod_x('blade1_l', 'arm_l', [-3.2, 3.8, -8.4], [-3.2, 8.8, -10.0], 0.8, 1.6, 'bl')
    draw(bl1, 'west', lambda x, y, w, h: 'B' if x == 0 else ('n' if x == w - 1 else '.'), P)
    bl2 = rod_x('blade2_l', 'arm_l', [-3.2, 8.6, -9.8], [-3.2, 7.2, -11.6], 0.7, 1.2, 'bl')
    b += [ua, el, bl1, bl2]
    return b + [mirror2(x, x.name[:-2] + '_r', 'arm_r') for x in b]


def model():
    return body() + head() + hind_leg() + arm()


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    bx = model()
    check(bx, MATS)
    r = build(bx, MATS, BONES, out / 'moon_leaper_F.geo.json', out / 'moon_leaper_F.png', 2,
              'geometry.moon_leaper_lowpoly', glow_png=out / 'moon_leaper_glow.png')
    print(r)
