# -*- coding: utf-8 -*-
"""炉負いの巨人（forge_giant）の箱の模型のラフ（12/02、手順 1）。
  python -I tools/models/mob/forge_giant_final.py <出力フォルダ>
灰の荒野の地下「熔けた坑道」の主（doc 55、描画 1.9 倍）。前は -Z、1 単位 = 2 画素。骨は今の geo のまま。右手の棘の鎚は fore_r と一体なのでここで作る。
形: 前かがみの柱状玄武岩の巨人。重い眉・岩の角・外れて開く鉄の下あご・胸の鉄格子の奥の炉の心臓。背に煉瓦の炉（上に蝶番の扉）と高さ違いの煙突 2 本。
  左右非対称: 右手は棘の鎚・左手は鉄の爪の拳、右肩は棘の鉄の肩当て・左肩は玄武岩の柱の群れ。
色: 体は青みの暗い玄武岩（縦の柱の継ぎ目の線）/ 鉄は暖かい暗灰 / 炉は赤い煉瓦 / 目・歯・爪は骨の生成り / 口の中は暗い熾の赤。
光る所: 炉の火だけ（胸の格子の奥の心臓と、背の炉の口・扉の隙間。同じ火）。
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box as L, mirror, build, dbl  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/forge_giant_lowpoly.geo.json'

MATS = {
    'bs': {'ramp': ['#141417', '#1b1b1f', '#232328', '#2c2c32', '#36363d', '#424249', '#4f4f57', '#5e5e66'], 'noise': 0.3},
    'ir': {'ramp': ['#1c1816', '#26201d', '#312a26', '#3c3430', '#483f3a', '#554b45', '#635851', '#72665e'], 'noise': 0.25, 'pat': 'metal'},
    'br': {'ramp': ['#3a1610', '#4c1d14', '#5e2519', '#702e1f', '#823826', '#94432e', '#a54f37', '#b45c41'], 'noise': 0.3},
    'mg': {'ramp': ['#a0320f', '#c2440f', '#dc5a14', '#ee7420', '#f8902e', '#ffad45', '#ffc866', '#ffe09a'], 'noise': 0.2, 'glow': True},
    'mo': {'ramp': ['#240909', '#2f0c0b', '#3b100e', '#481512', '#561b16', '#64221a', '#72291e', '#803123'], 'noise': 0.2},
    'bn': {'ramp': ['#7a6a4e', '#8e7c5d', '#a28f6d', '#b5a27e', '#c7b590', '#d7c7a3', '#e5d7b5', '#f0e4c4'], 'noise': 0.2},
    'cl': {'ramp': ['#000000'] * 8, 'pat': 'clear'},
}

P = {
    'k': '#0b0b0d', 'd': '#1b1b1f', 'D': '#232328', 's': '#4f4f57', 'S': '#6e6e78',
    'i': '#312a26', 'I': '#72665e', 'm': '#22100c', 'b': '#823826', 'B': '#a54f37',
    'w': '#f0e4c4', 'W': '#b5a27e', 'e': '#ffe09a', 'E': '#e5c070',
    'o': '#f8902e', 'O': '#ffe09a', 'q': '#dc5a14', 'r': '#481512',
}


def tl(box, *tiles):
    box.tiles = list(tiles)
    return box


def post(name, bone, a, b, w, d, mat, **kw):
    """a から b へ伸びる角材。箱は Y に沿って立て、X と Y だけで回す（断面が転がらない）。断面は幅 w（X）・奥行き d（Z）"""
    dx, dy, dz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
    ln = math.sqrt(dx * dx + dy * dy + dz * dz)
    bx, by, bz = -dx / ln, dy / ln, dz / ln
    s = math.sqrt(bx * bx + bz * bz)
    rx = math.degrees(math.atan2(s, by))
    ry = math.degrees(math.atan2(bx, bz)) if s > 1e-9 else 0.0
    frm = [a[0] - w / 2, a[1], a[2] - d / 2]
    to = [a[0] + w / 2, a[1] + ln, a[2] + d / 2]
    return L(name, bone, frm, to, mat, rot=[-rx, -ry, 0], pivot=list(a), **kw)


# 柱状の玄武岩の継ぎ目（縦の暗い線。段ごとに少しずれる）。面の高さまで繰り返す
COLS = (['...d.......d......d.....d...', '...d.......d......d.....d...', '...d.......d......d.....d...',
         'dddd........dddddd..........', '......d.......d........d....', '......d.......d........d....',
         '......d.......d........d....', '.......ddddddd.......dddd...'] * 8)
# 煉瓦（目地は暗い）
BRICK = (['mmmmmmmmmmmmmmmm', '...m.......m....', '...m.......m....', '...m.......m....',
          'mmmmmmmmmmmmmmmm', '.......m.......m', '.......m.......m', '.......m.......m'] * 8)


HUNCH = 9


def hex_top(n):
    """柱の頭（n x n 画素）: 縁が明るい"""
    return ['S' * n] + ['S' + 's' * (n - 2) + 'S' for _ in range(n - 2)] + ['S' * n]


def torso():
    hunch = dict(rot=[HUNCH, 0, 0], pivot=[0, 38, 2])
    b = [
        tl(L('chest', 'torso', [-14.5, 38, -11], [14.5, 58, 9], 'bs', **hunch), (('east', 'west', 'south'), COLS, P, '', 0)),
        tl(L('trap', 'torso', [-12, 57, -8], [12, 62, 6], 'bs', **hunch), (('east', 'west', 'south', 'north'), COLS, P, '', 0)),
        tl(L('abdomen', 'torso', [-11.5, 37, -9.5], [11.5, 45, 7], 'bs'), (('east', 'west', 'north'), COLS, P, '', 0)),
        # 胸の炉の心臓（光る）と鉄格子
        L('heart', 'torso', [-6, 38.5, -11.6], [6, 49.5, -10.5], 'mg', **hunch,
          art={'north': (dbl(['qoooooooooq', 'oooOOOOOooo', 'ooOOOOOOOoo', 'ooOOOOOOOoo', 'oooOOOOOooo', 'qooooooooq.'][:6]), P, 'oOq')}),
        L('grille_frame_t', 'torso', [-7.5, 49, -12.6], [7.5, 51, -10.5], 'ir', **hunch),
        L('grille_frame_b', 'torso', [-7.5, 37, -12.6], [7.5, 39, -10.5], 'ir', **hunch),
        L('grille_h', 'torso', [-6.5, 43.5, -12.4], [6.5, 44.5, -11.2], 'ir', **hunch),
    ]
    for i, x in enumerate((-6.5, -2.5, 1.5, 5.5)):
        b.append(L(f'grille{i}', 'torso', [x - 0.5 + 0.5, 39, -12.4], [x + 0.5 + 0.5, 49, -11.2], 'ir', **hunch))
    # 鉄の肋の帯（胸の脇。左右）
    for k in range(3):
        rib = L(f'rib{k}_l', 'torso', [8.5, 51 - k * 4.5, -12], [14.5, 52.5 - k * 4.5, -9], 'ir', rot=[HUNCH, 0, 0], pivot=[0, 38, 2])
        b.append(rib)
        b.append(mirror(rib, f'rib{k}_r'))
    return b


def hips():
    return [
        tl(L('hips', 'body', [-12, 28, -6], [12, 37, 10], 'bs'), (('east', 'west', 'north', 'south'), COLS, P, '', 0)),
        L('belt', 'body', [-12.5, 34, -6.5], [12.5, 37.5, 10.5], 'ir',
          art={'north': (dbl(['IIIIIIIIIIIIIIIIIIIIIIIII', 'i.i.i.i.i.iIIIi.i.i.i.i.i', 'iiiiiiiiiiiIIIiiiiiiiiiii', 'iiiiiiiiiiiiiiiiiiiiiiiii']), P, '')}),
        L('loin', 'body', [-6, 26, -7], [6, 34, -5.5], 'ir', rot=[-6, 0, 0], pivot=[0, 34, -6]),
    ]


def head():
    b = [
        # 首のつなぎ（胸に沈める）
        L('neck', 'head', [-5.5, 50, -14], [5.5, 58, -6], 'bs'),
        tl(L('skull', 'head', [-7, 50.5, -24], [7, 60, -11], 'bs'), (('east', 'west', 'south'), COLS, P, '', 0)),
        # 重い眉（張り出しの下に影）と目
        L('brow', 'head', [-8.5, 57, -25.5], [8.5, 61, -18], 'bs', rot=[-8, 0, 0], pivot=[0, 58, -22],
          art={'north': (dbl(['SSSSSSSSSSSSSSSSS', 'sssssssssssssssss', 'sssssssDDDsssssss', 'ddddddddddddddddd']), P, '')}),
        L('face', 'head', [-6.5, 51, -24.6], [6.5, 57, -23.5], 'bs',
          art={'north': (dbl(['DDDDDDDDDDDDD', 'DeeEDDDDDEeeD', 'DEEdDDsDDdEED', 'ddddsssssdddd', 'dsSSsssssSSsd', 'rrrrrrrrrrrrr']), P, '')}),
        # 上の歯（骨の生成り）と、口の天井
        L('teeth_up', 'head', [-5.5, 49.6, -24.4], [5.5, 51.2, -23.4], 'bn',
          art={'north': (['wwwwwwwwwwwwwwwwwwwwww', 'w.Ww.wW.ww.Ww.wW.ww.Ww', 'w..w..w..w..w..w..w..w'], P, '')}),
        L('mouth_roof', 'head', [-5.5, 50, -23.5], [5.5, 51, -15], 'mo'),
        L('cheek_l', 'head', [6, 50.5, -22], [8.5, 56, -14], 'bs', rot=[0, -10, 0], pivot=[7, 53, -18]),
        # 冠の岩の棘（頭の上、後ろへ流れる）
        post('crown0', 'head', (0, 59.5, -18), (0, 65.5, -13), 2.6, 2.6, 'bs'),
    ]
    horn = [post('horn_l', 'head', (5, 58, -18), (10.5, 63, -20), 3.8, 3.8, 'bs'),
            post('horn_l2', 'head', (10, 62.5, -19.8), (12.5, 68.5, -23), 2.6, 2.6, 'bs'),
            post('horn_l3', 'head', (12.2, 68, -22.6), (12.4, 71.5, -26), 1.4, 1.4, 'bn'),
            post('crown1_l', 'head', (3.5, 59.5, -15), (5.5, 64, -11), 2, 2, 'bs')]
    by = {x.name: x for x in b}
    b.append(mirror(by['cheek_l'], 'cheek_r'))
    for x in horn:
        b.append(x)
        b.append(mirror(x, x.name.replace('_l', '_r')))
    return b


def jaw():
    return [
        # 外れるように開く鉄の下あご。上の面は口の中（暗い熾の赤）
        L('jaw_main', 'jaw', [-6.5, 45.5, -25], [6.5, 50, -14], 'ir',
          art={'up': (dbl(['WwWwWwWwWwWwW'] + ['W' + 'r' * 11 + 'W'] * 9 + ['r' * 13]), P, ''),
               'north': (dbl(['IIIIIIIIIIIII', 'iiiiiiiiiiiii', 'iIiiiIiiiIiii', 'iiiiiiiiiiiii']), P, '')}),
        L('teeth_lo', 'jaw', [-5.5, 50, -24.6], [5.5, 51.4, -23.6], 'bn',
          art={'north': (['.w..w..w..w..w..w..w..', 'ww.ww.ww.ww.ww.ww.ww.w', 'WwWWwWWwWWwWWwWWwWWwWW'], P, '')}),
        L('chin', 'jaw', [-4, 44, -24], [4, 45.6, -16], 'ir'),
    ]


def forge():
    b = [
        tl(L('furnace', 'forge', [-10, 34, 8], [10, 60, 27], 'br'), (('east', 'west', 'south', 'north'), BRICK, P, '', 0)),
        tl(L('furnace_top', 'forge', [-8.5, 60, 10], [8.5, 63.5, 25], 'br'), (('east', 'west', 'south', 'north'), BRICK, P, '', 0)),
        L('band_lo', 'forge', [-10.6, 36, 7.8], [10.6, 38, 27.6], 'ir'),
        L('band_hi', 'forge', [-10.6, 54, 7.8], [10.6, 56, 27.6], 'ir'),
        # 炉の口（扉の奥。開くと見える火）と下の火格子
        L('mouth', 'forge', [-6, 38.5, 26.6], [6, 48.5, 27.6], 'mg',
          art={'south': (dbl(['qqqqqqqqqqqq', 'qooooooooooq', 'qoOOOOOOOOoq', 'qoOOOOOOOOoq', 'qoOOOOOOOOoq',
                              'qoOOOOOOOOoq', 'qoOOOOOOOOoq', 'qoooooooooo.', 'qqoooooooooq', 'qqqqqqqqqqqq']), P, 'oOq')}),
        L('grate', 'forge', [-6.5, 36.5, 27.2], [6.5, 38.5, 28.8], 'ir',
          art={'south': (dbl(['IIIIIIIIIIIII', 'i.i.i.i.i.i.i'])[:4], P, '')}),
        # 背負いの革紐（肩から炉へ）
        L('strap_l', 'forge', [5.5, 44, 6], [8.5, 60, 9], 'ir'),
    ]
    b.append(mirror(b[-1], 'strap_r'))
    # 煙突: 右（+X）が高く、左は低い。少し後ろへ傾ける
    b += [
        tl(post('chim_a', 'forge', (4.5, 60, 18), (5.5, 80, 22), 5.5, 5.5, 'br'), (('east', 'west', 'north', 'south'), BRICK, P, '', 0)),
        L('chim_a_cap', 'forge', [2.0, 79.0, 19.0], [9.0, 81.0, 26.0], 'ir', art={'up': (dbl(['IIIIIII', 'Irrrrri', 'Irrrrri', 'Irrrrri', 'Irrrrri', 'Irrrrri', 'iiiiiii']), P, '')}),
        tl(post('chim_b', 'forge', (-5.5, 60, 17), (-6.2, 70, 19.5), 4.2, 4.2, 'br'), (('east', 'west', 'north', 'south'), BRICK, P, '', 0)),
        L('chim_b_cap', 'forge', [-8.8, 69.0, 16.8], [-3.6, 70.6, 22.0], 'ir', art={'up': (dbl(['IIIII', 'Irrri', 'Irrri', 'Irrri', 'iiiii'])[:10], P, '')}),
    ]
    return b


def door():
    SLIT = dbl(['IIIIIIIIIIIII', 'i...........i', 'i.o..o..o...i', 'i.O..O..O...i', 'i.O..O..O...i', 'i.O..O..O...i',
                'i.o..o..o...i', 'i...........i', 'i.....I.....i', 'i....III....i', 'iiiiiiiiiiiii'])
    return [
        L('door', 'forge_door', [-6.5, 38, 27.6], [6.5, 49, 29.2], 'ir', art={'south': (SLIT, P, 'oO')}),
        L('hinge', 'forge_door', [-7.2, 48.2, 27.4], [7.2, 50, 29.6], 'ir'),
    ]


def leg():
    b = [
        post('thigh_l', 'leg_l', (7.5, 36, 2), (8.5, 19, -0.5), 9.5, 9.5, 'bs'),
        post('shin_l', 'leg_l_lo', (8.5, 21, -0.5), (8.5, 3.5, 2.5), 8.4, 8.4, 'bs'),
        L('knee_l', 'leg_l_lo', [4.5, 16.5, -6], [12.5, 24, -2], 'ir', rot=[-10, 0, 0], pivot=[8.5, 20, -4]),
        post('kneespike_l', 'leg_l_lo', (8.5, 20.5, -5), (8.5, 23, -9.5), 2.2, 2.2, 'ir'),
        L('foot_l', 'leg_l_lo', [3.5, 0, -8], [13.5, 4.5, 6], 'bs', art={'up': (dbl(['SSSSSSSSSS'] + ['ssssssssss'] * 13), P, '')}),
    ]
    for i, dx in enumerate((-3.2, 0, 3.2)):
        b.append(L(f'toe{i}_l', 'leg_l_lo', [8.5 + dx - 1.2, 0, -11], [8.5 + dx + 1.2, 2.4, -7.5], 'bn',
                   art={'up': (dbl(['ww', 'WW', 'WW'])[:6], P, '')}))
    out = []
    for x in b:
        out.append(x)
        out.append(mirror(x, x.name.replace('_l', '_r'), x.bone.replace('_l', '_r', 1)))
    return out


def arms():
    b = []
    for side, s in (('l', 1), ('r', -1)):
        b += [
            post(f'upper_{side}', f'arm_{side}', (s * 15, 58, -2), (s * 21, 41, -6), 9, 9, 'bs'),
            post(f'fore_{side}', f'fore_{side}', (s * 21, 43.5, -6), (s * 22, 28, -8), 8, 8, 'bs'),
            post(f'bracer_{side}', f'fore_{side}', (s * 21.3, 33, -6.8), (s * 21.7, 40, -7.4), 9.6, 9.6, 'ir'),
        ]
    # 右肩: 棘の鉄の肩当て
    b += [
        L('pauldron_r', 'arm_r', [-23, 55.5, -8.5], [-11, 63, 4.5], 'ir', rot=[0, 0, 12], pivot=[-15, 58, -2],
          art={'up': (dbl(['IIIIIIIIIIII'] + ['iiiiiiiiiiii'] * 12), P, '')}),
        L('pauldron_r2', 'arm_r', [-24, 51, -7.5], [-21, 58, 3.5], 'ir', rot=[0, 0, 12], pivot=[-15, 58, -2]),
    ]
    for k, (dx, dz, h) in enumerate(((-3, -4, 7), (-6.5, 0, 5.5), (-3.5, 3.5, 4.5))):
        base = (-15 + dx, 62, -2 + dz)
        b.append(post(f'pspike{k}', 'arm_r', base, (base[0] - 3.2, base[1] + h, base[2] + dz * 0.2), 2.4, 2.4, 'ir'))
    # 左肩: 玄武岩の柱の群れ（高さ違い。頭は明るい縁）
    for k, (x, z, w, h) in enumerate(((15, -4, 4.5, 11), (19.5, -1.5, 4.0, 8), (14.5, 1.5, 4.0, 7), (18.5, -6.5, 3.5, 6), (11.5, -3, 3.5, 5))):
        n = int(round(w * 2))
        b.append(tl(L(f'column{k}', 'arm_l', [x - w / 2, 55, z - w / 2], [x + w / 2, 55 + h, z + w / 2], 'bs',
                      rot=[0, 0, -10], pivot=[15, 56, -2], art={'up': (hex_top(n), P, '')}),
                    (('east', 'west', 'north', 'south'), ['SSSSSSSS'], P, '', 0)))
    # 左手: 岩の拳と鉄の爪 4 本
    b.append(L('fist_l', 'fore_l', [17, 21, -13], [27, 29.5, -3], 'bs'))
    for k in range(4):
        x = 18.6 + k * 2.4
        b.append(post(f'talon{k}', 'fore_l', (x, 22, -11.5), (x, 16, -16.5), 1.4, 1.4, 'bn'))
    # 右手: 拳・柄・棘の鎚
    b += [
        L('fist_r', 'fore_r', [-26.5, 22, -12.5], [-17.5, 30, -3.5], 'bs'),
        L('haft', 'fore_r', [-23.2, 24.2, -26], [-20.8, 26.6, -11], 'ir'),
        L('ham_head', 'fore_r', [-30.5, 18.5, -36.5], [-13.5, 32.5, -23.5], 'ir',
          art={'up': (dbl(['IIIIIIIIIIIIIIIII'] + ['iiiiiiiiiiiiiiiii'] * 11 + ['iiiiiiiiiiiiiiiii']), P, '')}),
        L('ham_band', 'fore_r', [-25, 18, -37], [-19, 33, -23], 'bs'),
        L('ham_face_a', 'fore_r', [-32.5, 20, -35], [-30.5, 31, -25], 'ir'),
        L('ham_face_b', 'fore_r', [-13.5, 20, -35], [-11.5, 31, -25], 'ir'),
    ]
    for k, (y, z) in enumerate(((22.5, -27.5), (28.5, -27.5), (22.5, -32.5), (28.5, -32.5))):
        b.append(post(f'hsp{k}a', 'fore_r', (-32, y, z), (-36, y, z), 2.2, 2.2, 'ir'))
        b.append(post(f'hsp{k}b', 'fore_r', (-12, y, z), (-8, y, z), 2.2, 2.2, 'ir'))
    return b


def model():
    return torso() + hips() + head() + jaw() + forge() + door() + leg() + arms()


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    r = build(model(), MATS, BONES, out / 'forge_giant_F.geo.json', out / 'forge_giant_F.png', 2,
              'geometry.forge_giant_lowpoly', glow_png=out / 'forge_giant_glow.png')
    print(r)
