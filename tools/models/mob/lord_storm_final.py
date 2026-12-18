# -*- coding: utf-8 -*-
"""鼓動まねの主（lord_storm）の箱の模型（12/02、手順 1 のラフ）。
  python -I tools/models/mob/lord_storm_final.py <出力フォルダ>
深淵の雷の層の主（doc 15 の 9.7「心臓むき出しの袋（六本脚）」・doc 36。鼓動の音をまね、本物と三つの写しに散る。描き方は BossRender）。
前は -Z、左は -X、1 単位 = 2 画素。骨は今の geo のまま（leg0/2/4 が -X、leg1/3/5 が +X）。
形: 六本の細く長い脚で吊られた大きな膜の袋（左の肩が盛り上がり、上へ少し傾く）・前の裂け目からむき出しの大きな心臓（右へ傾き、太い大動脈の弓が右へ、
静脈が左へ伸びる）・袋の下の前の横に裂けた口（厚い唇と白い歯。下あごが開く）・背の上に大小の芽の房（写しの種）・
左の肩を斜めに貫く焦げた銅の避雷の杭と、右の脇腹の短い杭（雷の巨神の名残）。大胆な所: むき出しの心臓・傾いた袋・左だけの大きな杭。
色: 袋は暗い赤紫の膜 / 心臓は心筋の赤（冠の血管は暗い赤と脂の黄）/ 唇は肉の桃 / 歯と脚の先は骨の白 / 脚は黒い赤 / 杭は焦げた銅。
光る所は袋の表の三角形の網をたどる紫の脈だけ（doc 15。口のまわりは避ける）。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror, build, seg, face_wh, FACES  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/lord_storm_lowpoly.geo.json'
PPU = 2

MATS = {
    'mb': {'ramp': ['#220c14', '#2d1019', '#38151f', '#441a26', '#52202e', '#602837', '#6f3141', '#7e3b4c'], 'pat': 'plain', 'noise': 0.4},
    'ht': {'ramp': ['#3e080d', '#550c13', '#6d1119', '#851820', '#9c2128', '#b02c30', '#c33d3b', '#d45549'], 'pat': 'plain', 'noise': 0.4},
    'fl': {'ramp': ['#4a1820', '#5f2129', '#752c34', '#8b3a41', '#a04b50', '#b45f62', '#c67676', '#d68e8c'], 'pat': 'plain', 'noise': 0.3},
    'vd': {'ramp': ['#070204', '#0b0306', '#100509', '#15070c', '#1a0910', '#200c14', '#260f18', '#2c121c'], 'pat': 'plain', 'noise': 0.2},
    'bn': {'ramp': ['#5b5040', '#746853', '#8e8268', '#a89c80', '#c0b597', '#d5cbae', '#e6dec5', '#f4eedc'], 'pat': 'plain', 'noise': 0.2},
    'lg': {'ramp': ['#12070b', '#1a0a10', '#230e16', '#2d121c', '#381823', '#441e2b', '#512534', '#5f2d3e'], 'pat': 'plain', 'noise': 0.3},
    'cu': {'ramp': ['#1c120d', '#2a1a12', '#3a2417', '#4d301d', '#623e24', '#7a4f2d', '#946339', '#ae7a48'], 'pat': 'metal', 'noise': 0.4},
    'cl': {'ramp': ['#000000'] * 8, 'pat': 'clear'},
}

P = {
    'v': '#2a0f22', 'V': '#3e1534', 'p': '#a05cf0', 'P': '#e2c4ff',
    'h': '#550c13', 'H': '#9c2128', 'y': '#d8b46a', 'Y': '#efd89a', 'r': '#c33d3b',
    'k': '#0b0306', 'f': '#752c34', 'F': '#c67676', 'b': '#f4eedc', 'B': '#a89c80',
    'm': '#52202e', 'M': '#7e3b4c',
}
GLOW = 'pP'


def wh(b, f):
    return dict(zip(FACES, face_wh(b, PPU)))[f]


def draw(b, f, fn, glow=''):
    w, h = wh(b, f)
    b.art[f] = ([''.join(fn(x, y, w, h) for x in range(w)) for y in range(h)], P, glow)


def veins(ox=0, oy=0, quiet_rows=0):
    """三角形の網: 横の線と 2 本の斜めの線。網の目ごとに一辺を抜いて途切れさせる。quiet_rows: 下の何行は描かない（口のまわり）"""
    def fn(x, y, w, h):
        if y >= h - quiet_rows:
            return '.'
        X, Y = x + ox, y + oy
        cell = (X // 14) + (Y // 12) * 3
        on = None
        if Y % 12 == 0 and cell % 3 == 0:
            on = 'h'
        elif (X * 5 + Y * 6) % 84 < 5 and cell % 4 != 2:
            on = 'a'
        elif (X * 5 - Y * 6) % 84 < 5 and cell % 3 == 1:
            on = 'b'
        if on is None:
            # 脈の脇の暗い縁
            if (Y % 12 in (1, 11)) and cell % 3 == 0 and (X + Y) % 3 == 0:
                return 'V'
            return '.'
        return 'P' if (X + Y) % 7 == 0 else 'p'
    return fn


def sack():
    b = []
    # 袋: 下ほど細く、真ん中が張り、上は丸い（段の箱を重ねる）。左の肩だけ盛り上がる
    layers = (('sack_bot', [-9.6, 9.2, -7.8], [9.6, 13.0, 8.4], 0, (2, 1)),
              ('sack_low', [-12.2, 12.4, -9.8], [12.2, 17.0, 10.4], 0, (6, 3)),
              ('sack_mid', [-13.8, 16.4, -10.8], [13.8, 30.6, 11.0], 0, (1, 7)),
              ('sack_up', [-12.4, 30.2, -9.6], [12.0, 35.2, 10.0], 3, (9, 2)),
              ('sack_dome', [-9.8, 34.8, -7.4], [8.8, 39.4, 8.2], 6, (4, 5)),
              ('sack_cap', [-6.6, 39.0, -4.6], [5.4, 41.2, 5.8], 8, (7, 1)))
    for nm, frm, to, rz, (ox, oy) in layers:
        L = Box(nm, 'body', frm, to, 'mb', rot=[0, 0, rz] if rz else None, pivot=[0, frm[1], 0] if rz else None)
        for k, f in enumerate(('east', 'west', 'south', 'up')):
            draw(L, f, veins(ox + k * 5, oy + k * 3))
        draw(L, 'north', veins(ox, oy, quiet_rows=14 if nm == 'sack_mid' else 0) if nm != 'sack_bot' else (lambda x, y, w, h: '.'))
        b.append(L)
    hump = Box('hump_l', 'body', [-16.4, 26.0, -6.6], [-8.0, 39.6, 6.4], 'mb', rot=[0, 0, 12], pivot=[-12, 26, 0])
    draw(hump, 'west', veins(4, 0))
    draw(hump, 'up', veins(1, 3))
    draw(hump, 'north', veins(3, 6))
    draw(hump, 'south', veins(8, 2))
    b.append(hump)
    # 前の裂け目: 暗い空洞と、左右へめくれた膜の縁（内は肉の桃）
    b.append(Box('cavity', 'body', [-7.4, 18.0, -11.3], [8.0, 34.0, -10.6], 'vd'))
    for nm, x0, x1, ry, px in (('lip_l', -10.4, -6.6, -28, -6.8), ('lip_r', 7.2, 11.0, 30, 7.4)):
        lp = Box(nm, 'body', [x0, 17.4, -12.4], [x1, 37.0, -10.8], 'mb', rot=[0, ry, 0], pivot=[px, 26, -10.8])
        draw(lp, 'north', lambda x, y, w, h: 'F' if (x == w - 1 if x0 < 0 else x == 0) else ('f' if (x >= w - 2 if x0 < 0 else x <= 1) else 'm'))
        b.append(lp)
    # 口: 上唇と歯（下あごは骨 jaw）・口の中
    b.append(Box('mouth_in', 'body', [-7.6, 10.4, -10.6], [7.6, 14.6, -8.6], 'vd'))
    up_lip = Box('lip_up', 'body', [-8.8, 13.6, -12.8], [8.8, 15.8, -9.6], 'fl')
    draw(up_lip, 'north', lambda x, y, w, h: 'F' if y == h - 1 else ('f' if y == 0 else 'M'))
    b.append(up_lip)
    teeth = ['b.Bb.bB.bb.Bb.b.Bb.bB.bb.Bb.b.Bb.b',
             'b.Bb.bB.bb.Bb.b.Bb.bB.bb.Bb.b.Bb.b',
             'b..b..B..b..b..b..b..B..b..b..b..b',
             '...b.....b.....b.....b.....b.....b.']
    tu = Box('teeth_up', 'body', [-8.0, 11.6, -11.4], [8.0, 13.6, -11.4], 'cl', rim=False)
    tu.art = {'north': (teeth, P, ''), 'south': ([ln[::-1] for ln in teeth], P, '')}
    b.append(tu)
    return b


def jaw():
    b = []
    lo = Box('lip_lo', 'jaw', [-8.6, 9.4, -13.4], [8.6, 12.0, -8.2], 'fl')
    draw(lo, 'north', lambda x, y, w, h: 'F' if y == 0 else ('f' if y == h - 1 else 'M'))
    draw(lo, 'up', lambda x, y, w, h: 'F' if y == 0 else 'k')
    teeth = ['.b.....b.....b.....b.....b.....b..',
             'b..b..b..B..b..b..b..b..B..b..b..b',
             'bB.b.Bb.bb.Bb.b.Bb.bB.bb.Bb.b.Bb.b',
             'bB.b.Bb.bb.Bb.b.Bb.bB.bb.Bb.b.Bb.b']
    tl = Box('teeth_lo', 'jaw', [-7.8, 12.0, -12.6], [7.8, 14.0, -12.6], 'cl', rim=False)
    tl.art = {'north': (teeth, P, ''), 'south': ([ln[::-1] for ln in teeth], P, '')}
    b += [lo, tl]
    return b


def heart():
    """むき出しの心臓（右へ傾く）。冠の血管は暗い赤の線と脂の黄の点"""
    b = []
    piv = [0.8, 28.4, -10.3]

    def coronary(x, y, w, h):
        if y < 2:
            return 'y' if (x + y) % 2 else 'Y'            # 上の脂の帯
        d = x - (w * 0.25 + y * 0.45)                   # 左上から右下へ斜めの溝
        if abs(d) < 0.8:
            return 'h'
        if 0 < d < 5 and (x + 2 * y) % 9 == 0:
            return 'h'                                  # 右へ分かれる細い枝
        if -5 < d < 0 and (2 * y - x) % 9 == 0:
            return 'h'
        return '.'
    vent = Box('ventricle', 'heart', [-5.0, 21.4, -15.8], [6.6, 33.0, -6.4], 'ht', rot=[0, 0, -12], pivot=piv)
    for f in ('north', 'east', 'west'):
        draw(vent, f, coronary)
    apex = Box('apex', 'heart', [-2.6, 18.6, -14.4], [3.4, 21.8, -8.0], 'ht', rot=[0, 0, -12], pivot=piv)
    atr_l = Box('atrium_l', 'heart', [-5.8, 31.6, -13.6], [0.0, 36.4, -7.4], 'ht', rot=[0, 0, -6], pivot=piv)
    draw(atr_l, 'north', lambda x, y, w, h: 'y' if y == 0 and x % 2 else '.')
    atr_r = Box('atrium_r', 'heart', [1.0, 32.0, -12.8], [6.0, 35.2, -7.8], 'ht', rot=[0, 0, -14], pivot=piv)
    b += [vent, apex, atr_l, atr_r]
    # 大動脈の弓（右へ）と静脈（左へ）、肺の動脈（前へ短く）
    b.append(seg('aorta_a', 'heart', (2.0, 34.0, -10.0), (3.4, 40.0, -9.2), 2.8, 2.8, 'fl'))
    b.append(seg('aorta_b', 'heart', (3.0, 39.6, -9.2), (8.4, 38.6, -7.6), 2.6, 2.6, 'fl'))
    b.append(seg('aorta_c', 'heart', (8.0, 39.0, -7.6), (10.6, 34.6, -6.2), 2.2, 2.2, 'fl'))
    b.append(seg('vena_a', 'heart', (-3.6, 35.0, -10.6), (-7.4, 39.2, -9.4), 2.2, 2.2, 'ht'))
    b.append(seg('vena_b', 'heart', (-7.0, 39.0, -9.4), (-9.8, 38.2, -6.6), 1.8, 1.8, 'ht'))
    b.append(seg('pulm', 'heart', (0.0, 34.0, -12.0), (-1.2, 37.4, -14.6), 2.0, 2.0, 'fl'))
    return b


def buds():
    """背の上の芽の房（写しの種）。大中小で不揃い。どれも膜の色に心臓の赤の芯がのぞく"""
    b = []
    for nm, (x, y, z, s, t) in (('bud_a', (-1.0, 40.0, 5.0, 7.6, 8.4)), ('bud_b', (5.6, 39.6, 3.6, 4.6, 5.0)),
                                 ('bud_c', (-6.4, 39.4, 8.2, 3.6, 4.2))):
        rz = {'bud_a': -6, 'bud_b': 18, 'bud_c': -22}[nm]
        bx = Box(nm, 'buds', [x - s / 2, y, z - s / 2], [x + s / 2, y + t * 0.75, z + s / 2], 'mb', rot=[0, 0, rz], pivot=[x, y, z])
        for f in ('north', 'south', 'east', 'west'):
            draw(bx, f, lambda X, Y, w, h: 'p' if (X == w // 2 and Y % 3) else '.', GLOW)
        top = Box(nm + '_top', 'buds', [x - s * 0.32, y + t * 0.75, z - s * 0.32], [x + s * 0.32, y + t, z + s * 0.32], 'ht', rot=[0, 0, rz], pivot=[x, y, z])
        draw(top, 'up', lambda X, Y, w, h: 'r' if abs(X - w // 2) <= 1 and abs(Y - h // 2) <= 1 else '.')
        b += [bx, top]
        b.append(Box(nm + '_stalk', 'buds', [x - s / 4, y - 1.6, z - s / 4], [x + s / 4, y + 0.4, z + s / 4], 'fl'))
    return b


def spikes():
    """雷の巨神の名残の避雷の杭。左の肩を斜めに貫く長い杭（両端が出る）と、右の脇腹の短い杭"""
    b = [seg('rod_big', 'body', (-4.0, 24.0, 2.0), (-21.0, 47.0, 6.0), 2.4, 2.4, 'cu'),
         seg('rod_big_tip', 'body', (-20.6, 46.4, 5.9), (-23.0, 51.0, 6.6), 1.2, 1.2, 'cu'),
         Box('rod_ring', 'body', [-17.8, 41.4, 3.6], [-15.0, 43.6, 6.8], 'lg', rot=[0, 0, 36], pivot=[-16.4, 42.5, 5.2]),
         seg('rod_small', 'body', (10.0, 18.0, 2.0), (19.2, 23.4, 9.0), 1.4, 1.4, 'cu')]
    return b


def legs():
    """六本の脚（-X の leg0/2/4 を書き、鏡で +X の leg1/3/5）。高い膝から下へ細く伸び、先は骨の白い爪"""
    b = []
    for i, z0, zs, zf in ((0, -6.9, -12.0, -16.6), (2, 0.0, 0.0, -0.6), (4, 6.9, 12.0, 16.6)):
        leg, shin = f'leg{i}', f'shin{i}'
        hip = (-8.0, 12.2, z0 * 0.9)
        knee = (-13.4, 15.6, (z0 + zs) / 2 + (-1.0 if i == 0 else (1.0 if i == 4 else 0)))
        joint = (-17.2, 11.8, zs)
        foot = (-20.4, 1.6, zf)
        b.append(seg(f'femur_a{i}', leg, hip, knee, 3.4, 3.2, 'lg'))
        b.append(seg(f'femur_b{i}', leg, knee, joint, 3.0, 2.8, 'lg'))
        b.append(seg(f'tibia{i}', shin, joint, foot, 2.4, 2.4, 'lg'))
        b.append(seg(f'claw{i}', shin, (foot[0] + 0.1, foot[1] + 0.8, foot[2]), (foot[0] - 0.8, -0.3, foot[2] + (zf - zs) * 0.12), 1.4, 1.4, 'bn'))
    out = []
    for x in b:
        out.append(x)
        n = int(x.bone[-1])
        out.append(mirror(x, x.name + '_m', x.bone[:-1] + str(n + 1)))
    return out


def model():
    return sack() + jaw() + heart() + buds() + spikes() + legs()


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    r = build(model(), MATS, BONES, out / 'lord_storm_F.geo.json', out / 'lord_storm_F.png', PPU,
              'geometry.lord_storm_lowpoly', glow_png=out / 'lord_storm_glow.png')
    print(r)
