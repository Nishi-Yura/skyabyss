# -*- coding: utf-8 -*-
"""鐘負いの大寄居蟹（bell_hermit）の箱の模型のラフ（12/02、手順 1 の組 other01）。
  python -I tools/models/mob/bell_hermit_final.py <出力フォルダ>
潮の洞の中ボス。沈んだ大きな鐘を殻にして背負い、揺すって鳴らす・こもって転がる・殻ごと回る（doc 55 の 4 の 7・BellHermit）。
前は -Z、1 単位 = 2 画素。骨は今の geo のまま（idle の head の骨は geo に無い。足していない）。
形: 背に斜め後ろへ倒した大きな鐘（口が前下を向き、その口から蟹が出る）・鐘の上にイソギンチャクの群れ、左右の肩にヒトデ・
    右だけ大きな鋏（挟むの主役）と小さな左の鋏・目の柄 2 本・左右に開いて地を踏む歩脚 3 本ずつ（節ごとに角度を変える）。
色: 鐘は緑青の青銅（縁の帯は真鍮）/ 蟹は赤（関節と鋏の先は白）/ イソギンチャクは桃 / 光る所はイソギンチャクの先だけ（洞の暗がりの目印）。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror, build, seg  # noqa: E402
from ash_kit import draw as _draw, check, ramp, wh  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/bell_hermit_lowpoly.geo.json'

MATS = {
    'bz': {'ramp': ramp('#1e2a1e', '#a8c494'), 'pat': 'metal', 'noise': 0.5},   # 緑青の青銅
    'bs': {'ramp': ramp('#3a2810', '#f0d88c'), 'pat': 'metal', 'noise': 0.3},   # 真鍮の帯
    'in': {'ramp': ramp('#06080a', '#20262a'), 'pat': 'plain', 'noise': 0.2},   # 鐘の中の闇
    'rd': {'ramp': ramp('#3a1014', '#f09a84'), 'pat': 'plain', 'noise': 0.5},   # 蟹の赤
    'cp': {'ramp': ramp('#6a5650', '#fff4e4'), 'pat': 'plain', 'noise': 0.3},   # 鋏の先・関節の白
    'an': {'ramp': ramp('#4a1438', '#f0a8c8'), 'pat': 'plain', 'noise': 0.3},   # イソギンチャク
    'ag': {'ramp': ramp('#e080b0', '#fff0f8'), 'pat': 'plain', 'noise': 0.2, 'glow': True},  # その先（光る）
    'st': {'ramp': ramp('#5a2410', '#f8b060'), 'pat': 'plain', 'noise': 0.4},   # ヒトデ
    'ey': {'ramp': ramp('#050505', '#2a2a30'), 'pat': 'plain', 'noise': 0.1},
    'cl': {'ramp': ['#000000'] * 8, 'pat': 'clear'},
    'stc': {'ramp': ['#000000'] * 8, 'pat': 'clear'},
}

P = {
    'k': '#0a0c0e', 'v': '#2c4a3a', 'V': '#6aa08a', 'g': '#c4dcb0', 'b': '#c8a050', 'B': '#f4e0a0',
    'r': '#7a2228', 'R': '#d8705c', 'w': '#fff4e4', 'W': '#c8b4a8', 'p': '#b04a80', 'P': '#ffd0e8',
    'o': '#c86a2c', 'O': '#ffc070', 'e': '#ffffff',
}


def draw(b, face, fn, pal=P, glow=''):
    return _draw(b, face, fn, pal, glow)


# ---- 鐘: 口の中心 M に支点を置き、軸（局所の +Y）を後ろ上へ倒す ----
M = [0.0, 12.0, -2.0]
TH = -38


def bb(name, frm, to, mat, **kw):
    return Box(name, 'shell', [M[i] + frm[i] for i in range(3)], [M[i] + to[i] for i in range(3)], mat,
               rot=[TH, 0, 0], pivot=list(M), **kw)


def wave(x, y, w, h):
    # 潮の波の帯（鐘の胴の銘の帯）
    if y in (0, h - 1):
        return 'b'
    k = (x // 2) % 4
    yy = h // 2 + (0, -1, 0, 1)[k]
    return 'V' if y == yy else '.'


def drip(x, y, w, h):
    # 緑青の垂れ（上から下へ。軸の上が y=0）
    if x % 9 == 2 and 1 < y < h * 2 // 3:
        return 'v'
    if x % 9 == 6 and 1 < y < h // 3:
        return 'v'
    return '.'


def bell():
    b = []
    R0, T = 12.5, 2.2
    # 口の縁（輪。中が見える）
    b.append(bb('lip_f', [-R0, 0, -R0], [R0, 2.6, -R0 + T], 'bs'))
    b.append(bb('lip_b', [-R0, 0, R0 - T], [R0, 2.6, R0], 'bs'))
    b.append(bb('lip_l', [R0 - T, 0, -R0 + T], [R0, 2.6, R0 - T], 'bs'))
    b.append(bb('lip_r', [-R0, 0, -R0 + T], [-R0 + T, 2.6, R0 - T], 'bs'))
    for x in b:
        for f in ('north', 'south', 'east', 'west'):
            draw(x, f, lambda x_, y, w, h: 'B' if y == 1 else '.')
    # 鐘の中（口から見える闇）
    inner = bb('inner', [-R0 + T, 0.6, -R0 + T], [R0 - T, 1.0, R0 - T], 'in')
    b.append(inner)
    bow = bb('sound_bow', [-11.2, 2.4, -11.2], [11.2, 5.6, 11.2], 'bz')
    for f in ('north', 'south', 'east', 'west'):
        draw(bow, f, wave)
    waist = bb('waist', [-8.8, 5.2, -8.8], [8.8, 14.6, 8.8], 'bz')
    for f in ('north', 'south', 'east', 'west'):
        draw(waist, f, drip)
    band = bb('band', [-9.4, 13.8, -9.4], [9.4, 15.2, 9.4], 'bs')
    fl = bb('flare', [-10.2, 4.8, -10.2], [10.2, 6.0, 10.2], 'bz')
    shoulder = bb('shoulder', [-7.6, 14.8, -7.6], [7.6, 18.0, 7.6], 'bz')
    crown = bb('crown', [-5.8, 17.6, -5.8], [5.8, 20.0, 5.8], 'bz')
    for f in ('north', 'south', 'east', 'west'):
        draw(shoulder, f, lambda x, y, w, h: 'g' if y == 0 else 'v' if x % 6 == 2 else '.')
    # 吊るす輪（かんぬき）: 二本の柱と上の梁
    cp1 = bb('canon_a', [-3.2, 19.6, -1.0], [-1.6, 23.4, 1.0], 'bs')
    cp2 = bb('canon_b', [1.6, 19.6, -1.0], [3.2, 23.4, 1.0], 'bs')
    cp3 = bb('canon_top', [-3.2, 22.6, -1.0], [3.2, 24.2, 1.0], 'bs')
    b += [bow, fl, waist, band, shoulder, crown, cp1, cp2, cp3]
    # 鐘の上のイソギンチャクの群れ: 肩と冠（局所の +Y）と、胴の上の面（局所の -Z）。太い柄と、光る先の平たい傘
    for nm, (x, y, z, r, hgt, up) in {'a0': (-3.8, 20.0, -2.2, 1.8, 3.6, True), 'a1': (3.6, 20.0, -2.6, 1.5, 2.8, True),
                                      'a2': (0.0, 20.0, -4.2, 1.2, 2.0, True), 'a3': (-5.0, 18.0, 3.6, 1.3, 2.4, True),
                                      'a4': (5.2, 18.0, 3.2, 1.2, 2.2, True), 'a5': (-3.2, 12.0, -8.8, 1.6, 3.0, False),
                                      'a6': (3.4, 11.0, -8.8, 1.4, 2.6, False)}.items():
        if up:
            stem = bb('an_' + nm, [x - r, y - 0.6, z - r], [x + r, y + hgt, z + r], 'an')
            tip = bb('ag_' + nm, [x - r - 0.8, y + hgt - 0.2, z - r - 0.8], [x + r + 0.8, y + hgt + 0.9, z + r + 0.8], 'ag')
            tf = 'up'
        else:
            stem = bb('an_' + nm, [x - r, y - r, z - hgt], [x + r, y + r, z + 0.6], 'an')
            tip = bb('ag_' + nm, [x - r - 0.8, y - r - 0.8, z - hgt - 0.9], [x + r + 0.8, y + r + 0.8, z - hgt + 0.2], 'ag')
            tf = 'north'
        for f in ('north', 'south', 'east', 'west'):
            draw(stem, f, lambda x_, y_, w, h: 'P' if y_ == 0 else 'p' if (x_ + y_) % 4 == 0 else '.')
        draw(tip, tf, lambda x_, y_, w, h: 'p' if 1 <= x_ <= w - 2 and 1 <= y_ <= h - 2 else '.')
        b += [stem, tip]
    # 鐘の左右の脇（局所の ±X）にヒトデ（薄い板。左は描き、右は鏡）
    star = ['...O...', '...o...', 'Oooooo.', '.ooOoo.', '..ooo..', '.oo.oo.', 'oo...oO']
    st = bb('star_l', [8.95, 7.0, -4.0], [8.95, 13.0, 2.0], 'stc', rim=False)
    st.art['east'] = (star, P, '')
    st.art['west'] = (star, P, '')
    b.append(st)
    b.append(mirror(st, 'star_r'))
    return b


def crab():
    b = []
    # 胸（鐘の口から出る）: 赤い甲・白い腹板・口の前の顎脚
    cara = Box('cara', 'body', [-6.4, 5.0, -12.6], [6.4, 13.0, -2.0], 'rd', rot=[8, 0, 0], pivot=[0, 9, -2])
    draw(cara, 'up', lambda x, y, w, h: 'R' if y == 0 or (y % 5 == 2 and 2 < x < w - 3) else '.')
    draw(cara, 'north', lambda x, y, w, h: 'R' if y == 0 else 'w' if y >= h - 3 and x % 3 != 1 else 'r' if y == h - 4 else '.')
    for f in ('east', 'west'):
        draw(cara, f, lambda x, y, w, h: 'R' if y == 0 else 'r' if y % 4 == 3 else '.')
    brow = Box('brow', 'body', [-5.0, 11.6, -13.4], [5.0, 13.4, -10.0], 'rd')
    draw(brow, 'north', lambda x, y, w, h: 'R' if y == 0 else 'r' if x % 3 == 0 else '.')
    mouth = Box('mouth', 'body', [-2.8, 5.4, -14.4], [2.8, 9.0, -12.2], 'cp')
    draw(mouth, 'north', lambda x, y, w, h: 'k' if x == w // 2 or x == w // 2 - 1 else 'W' if y % 2 else '.')
    b += [cara, brow, mouth]
    # 目の柄（左右の対）と黒い目・白い光。触角は薄い板
    stalk = seg('stalk_l', 'body', [2.4, 12.4, -11.4], [3.6, 19.0, -13.6], 1.6, 1.6, 'rd')
    eye = Box('eye_l', 'body', [2.6, 18.6, -15.0], [5.0, 21.0, -12.6], 'ey')
    for f in ('north', 'east', 'west', 'south'):
        draw(eye, f, lambda x, y, w, h: 'e' if (x, y) in ((1, 1), (2, 1), (1, 2)) else '.')
    ant = Box('ant_l', 'body', [1.4, 9.0, -14.0], [1.4, 15.0, -24.0], 'cl', rot=[-28, 0, 0], pivot=[1.4, 9.0, -14.0], rim=False)
    draw(ant, 'east', lambda x, y, w, h: 'R' if y == h - 1 - (x * (h - 1)) // max(1, w - 1) else '.')
    draw(ant, 'west', lambda x, y, w, h: 'R' if y == h - 1 - ((w - 1 - x) * (h - 1)) // max(1, w - 1) else '.')
    for x in (stalk, eye, ant):
        m = mirror(x, x.name[:-2] + '_r')
        if x is ant:  # mirror は east/west の絵の前後を返さないので、ここで返す
            m.art = {f: ([ln[::-1] for ln in lines], pal, gl) for f, (lines, pal, gl) in m.art.items()}
        b += [x, m]
    return b


def claw(tag, bone, piv, big):
    """鋏: 腕の 2 節・掌・上下の指。big なら挟むの主役の大鋏"""
    sx = 1 if piv[0] > 0 else -1
    k = 1.0 if big else 0.55
    px, py, pz = piv
    el = [px + sx * 4 * k, py + 1.0, pz - 4 * k]
    wr = [px + sx * 6 * k, py + 2.5 * k, pz - 8 * k]
    b = [seg(f'{tag}_arm1', bone, [px - sx * 1.0, py, pz + 1.0], el, 4.0 * k + 0.6, 4.0 * k + 0.6, 'rd'),
         seg(f'{tag}_arm2', bone, el, wr, 3.6 * k + 0.6, 3.6 * k + 0.6, 'rd')]
    cx, cy, cz = wr
    hw, hh, d = 4.4 * k, 5.6 * k, 9.0 * k
    palm = Box(f'{tag}_palm', bone, [cx - hw, cy - hh, cz - d], [cx + hw, cy + hh, cz + 1.0], 'rd')

    def palm_side(x, y, w, h):
        if y == 0:
            return 'R'
        if (x * 2 + y) % 7 == 0 and 0 < y < h - 1:
            return 'w'  # 粒々の白い棘
        return '.'
    for f in ('east', 'west', 'up'):
        draw(palm, f, palm_side)
    fz = cz - d
    fl = 6.5 * k
    # 上の指（動く指）と下の指（固い指）。先は白
    top = Box(f'{tag}_dact', bone, [cx - hw * 0.7, cy + hh * 0.15, fz - fl], [cx + hw * 0.7, cy + hh * 0.85, fz + 0.6], 'rd',
              rot=[-8, 0, 0], pivot=[cx, cy + hh * 0.5, fz])
    low = Box(f'{tag}_fix', bone, [cx - hw * 0.6, cy - hh * 0.9, fz - fl * 0.85], [cx + hw * 0.6, cy - hh * 0.2, fz + 0.6], 'rd',
              rot=[10, 0, 0], pivot=[cx, cy - hh * 0.5, fz])
    for x_ in (top, low):
        # west は x=0 が前、east は x=0 が後ろ。指先（前）を白く
        for f in ('east', 'west'):
            draw(x_, f, lambda x, y, w, h, f=f: (lambda u: 'w' if u < max(2, w // 4) else 'W' if (u % 3 == 0 and u < w // 2) else '.')(
                x if f == 'west' else w - 1 - x))
        draw(x_, 'north', lambda x, y, w, h: 'w')
    # 指の内側の歯（下向き・上向きの白い粒）
    teeth = Box(f'{tag}_teeth', bone, [cx - hw * 0.5, cy - hh * 0.25, fz - fl * 0.8], [cx + hw * 0.5, cy + hh * 0.2, fz - 0.4], 'cp')
    draw(teeth, 'east', lambda x, y, w, h: 'k' if y == h // 2 else '.')
    draw(teeth, 'west', lambda x, y, w, h: 'k' if y == h // 2 else '.')
    return b + [palm, top, low, teeth]


def legs():
    out = []
    # 左の歩脚 3 本（右は鏡）。付け根 → 膝（高く） → 先（地面）。節ごとに向きを変える
    for i, (z0, knee, tip) in enumerate((
            (-6.0, (14.0, 15.0, -10.0), (19.5, 0.4, -14.0)),
            (-2.0, (15.5, 15.6, -2.0), (21.5, 0.4, -2.4)),
            (2.0, (13.5, 14.4, 5.0), (18.5, 0.4, 9.0)))):
        a = (6.8, 10.0, z0)
        mid = tuple(knee[j] + (tip[j] - knee[j]) * 0.5 for j in range(3))
        mid = (mid[0] + 1.2, mid[1] + 1.0, mid[2])
        th = 3.6 - i * 0.3
        l1 = seg(f'leg{i}_a', 'legs_l', a, knee, th, th, 'rd')
        l2 = seg(f'leg{i}_b', 'legs_l', knee, mid, th - 0.6, th - 0.6, 'rd')
        l3 = seg(f'leg{i}_c', 'legs_l', mid, tip, th - 1.0, th - 1.0, 'rd')
        tp = Box(f'leg{i}_tip', 'legs_l', [tip[0] - 0.9, 0.0, tip[2] - 0.9], [tip[0] + 0.9, 1.6, tip[2] + 0.9], 'cp')
        kn = Box(f'leg{i}_kn', 'legs_l', [knee[0] - 1.3, knee[1] - 1.3, knee[2] - 1.3], [knee[0] + 1.3, knee[1] + 1.3, knee[2] + 1.3], 'cp')
        for x in (l1, l2):
            for f in ('north', 'south', 'up', 'down'):
                draw(x, f, lambda x_, y, w, h: 'R' if x_ % 6 == 0 else '.')
        for x in (l1, l2, l3, kn, tp):
            out += [x, mirror(x, x.name + '_r', 'legs_r')]
    return out


def model():
    b = bell() + crab() + legs()
    b += claw('cr', 'claw_r', (-7.0, 12.0, -10.0), True)
    b += claw('cl', 'claw_l', (7.0, 12.0, -10.0), False)
    return b


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    m = model()
    check(m, MATS)
    r = build(m, MATS, BONES, out / 'bell_hermit_F.geo.json', out / 'bell_hermit_F.png', 2,
              'geometry.bell_hermit_lowpoly', glow_png=out / 'bell_hermit_glow.png')
    print(r)
