# -*- coding: utf-8 -*-
"""鯨骨の番兵長（whalebone_captain）の箱の模型のラフ（12/02、手順 1）。
  python -I tools/models/mob/whalebone_captain_final.py <出力フォルダ>
岩鯨の背の中ボス。番兵長の間で鉾を振り、跳んで叩きつけ、床から骨の槍を噴き出させる（doc 02 5.2）。前は -Z、右は -X、1 単位 = 2 画素。骨は今の geo のまま。
形: 胴より広い鯨の頭骨の兜（前へ突き出た吻・暗い眼窩・左右の下あごの骨が後ろへ反る角。左の角だけ折れている）・肩が高く前へ傾いた厚い石の胴に
鯨の肋の帯と胸骨の竜骨・右肩は石の大板に椎骨、左肩は立った肩甲骨の扇（左右非対称）・太い腕と骨の腕甲・短い柱の脚・右肩からだけ垂れる破れた紅の外套。
右手（socket_main）に鯨骨の鉾（下へ尾びれの刃、前へ骨の穂先）。今の GearLayer の captain_pike は取り込みのときに外す。
色: 青灰の石 / 骨の白 / 紅の布（差し色）/ 光る所は背骨の椎骨の継ぎ目（鯨の髄の水色）だけ。
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror, build, seg  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/whalebone_captain_lowpoly.geo.json'

MATS = {
    'st': {'ramp': ['#1a1f29', '#222834', '#2a313f', '#323a4a', '#3b4456', '#454f62', '#515c70', '#5e6a7f'], 'pat': 'plain', 'noise': 0.5},
    'sd': {'ramp': ['#12161d', '#181d26', '#1e242f', '#252c38', '#2c3442', '#343d4d', '#3d4758', '#475264'], 'pat': 'plain', 'noise': 0.4},
    'bn': {'ramp': ['#6f6857', '#857d69', '#9b927c', '#b0a890', '#c3bca3', '#d4ceb6', '#e3dec8', '#f0ecdb'], 'pat': 'plain', 'noise': 0.4},
    'cr': {'ramp': ['#2a0b0d', '#380f12', '#461418', '#55191d', '#641f23', '#73272a', '#833032', '#923a3a'], 'pat': 'cloth', 'noise': 0.3},
    'wd': {'ramp': ['#1d1510', '#261c15', '#30241a', '#3a2c20', '#453527', '#503e2e', '#5b4835', '#67523d'], 'pat': 'wood', 'noise': 0.3},
    'dk': {'ramp': ['#07090c', '#0b0e12', '#0f1318', '#13181e', '#171d24', '#1b222a', '#1f2730', '#232c36'], 'pat': 'plain', 'noise': 0.2},
    'gl': {'ramp': ['#2a8fa8', '#3aaac4', '#4cc4dc', '#5fe8ff', '#86eeff', '#a8f4ff', '#c8f8ff', '#e2fcff'], 'pat': 'plain', 'noise': 0.2, 'glow': True},
    'cl': {'ramp': ['#000000'] * 8, 'pat': 'clear'},
}

P = {
    'B': '#f0ecdb', 'b': '#c3bca3', 'n': '#857d69', 'k': '#12161d', 'K': '#07090c',
    'r': '#73272a', 'R': '#923a3a', 'q': '#461418', 'Q': '#2a0b0d',
    's': '#3b4456', 'S': '#5e6a7f', 'E': '#e8f2f0', 'g': '#5fe8ff', 'G': '#c8f8ff',
}

# 肋の帯（胸の四面を一周する: 明るい上の縁・骨・下の影）
RIB = ['B', 'b', 'b', 'n', 'k']
# 腕甲の縞
BRACER = ['k', '.', '.', 'n', '.', '.']


def tl(b, *tiles):
    b.tiles = list(tiles)
    return b


def chain(name, bone, pts, h, w, mat, over=0.9):
    """点を順につなぐ角材（継ぎ目は次の節へ少し伸ばして隙間をなくす）"""
    out = []
    for i in range(len(pts) - 1):
        a, b = pts[i], pts[i + 1]
        d = [b[k] - a[k] for k in range(3)]
        ln = math.sqrt(sum(v * v for v in d))
        e = [b[k] + d[k] / ln * over for k in range(3)] if i < len(pts) - 2 else b
        out.append(seg(f'{name}{i}', bone, a, e, h, w, mat))
    return out


def tabard_art():
    w, h = 13, 12
    rows = []
    for y in range(h):
        r = ''
        for x in range(w):
            c = 'r'
            if x in (0, w - 1):
                c = 'q'
            if y == 0:
                c = 'R'
            # 鯨の尾の紋（骨の白）
            if 3 <= y <= 7:
                cx = x - 6
                if (y == 3 and abs(cx) in (3, 4)) or (y == 4 and abs(cx) in (2, 3)) or (y == 5 and abs(cx) <= 1) or (y in (6, 7) and cx == 0):
                    c = 'B'
            if y >= h - 2 and (x * 7 + y) % 3 == 0:
                c = ' '
            if y == h - 1 and x % 2 == 1:
                c = ' '
            r += c
        rows.append(r)
    return rows


def cape_art():
    w, h = 12, 28
    rows = []
    for y in range(h):
        r = ''
        for x in range(w):
            c = 'r'
            if x % 4 == 1:
                c = 'q'
            if x % 4 == 2 and y > 3:
                c = 'R' if y % 6 < 3 else 'r'
            if y < 2:
                c = 'R'
            tear = h - 1 - [3, 1, 4, 2, 0, 5, 2, 1, 6, 3, 1, 4][x]
            if y > tear:
                c = ' '
            elif y == tear:
                c = 'Q'
            if 9 <= y <= 11 and x in (5, 6, 7) and not (y == 11 and x == 6):
                c = 'B'
            r += c
        rows.append(r)
    return rows


def fringe_art(w):
    rows = ['R' * w, 'r' * w]
    for y in range(4):
        rows.append(''.join('r' if x % 2 == 0 else ' ' for x in range(w)))
    rows.append(''.join('b' if x % 2 == 0 else ' ' for x in range(w)))
    return rows


def legs():
    b = [
        Box('thigh_r', 'legR', [-8.8, 4, -4.5], [-0.6, 14, 3.5], 'st'),
        Box('knee_r', 'legR', [-8.4, 5, -5.6], [-1.0, 9.6, -4.0], 'bn'),
        Box('foot_r', 'legR', [-9.6, 0, -9.0], [0.2, 3.6, 4.0], 'sd'),
    ]
    for i, x in enumerate((-8.2, -4.7, -1.2)):
        b.append(Box(f'toe_r{i}', 'legR', [x - 1.2, 0, -11.0], [x + 1.2, 2.2, -8.4], 'bn'))
    return b + [mirror(x, x.name[:-1] + 'l' if x.name.endswith('_r') else x.name.replace('_r', '_l'), 'legL') for x in b]


CH = dict(rot=[10, 0, 0], pivot=[0, 21, -3])


def torso():
    b = [
        Box('pelvis', 'body', [-10, 9, -7], [10, 15.5, 5], 'st'),
        tl(Box('belt', 'body', [-10.6, 13, -7.6], [10.6, 16, 5.6], 'sd'), (('north', 'south', 'east', 'west'), ['n.'], P, '', 2)),
        Box('buckle', 'body', [-2.2, 12.4, -8.4], [2.2, 16.6, -7.2], 'bn'),
        Box('abdomen', 'body', [-10, 14.5, -8.5], [10, 22.5, 5.5], 'st'),
        tl(Box('chest', 'body', [-13, 21, -12], [13, 35, 6], 'st', **CH),
           *[(('north', 'south', 'east', 'west'), [c], P, '', y0 + i) for y0 in (5, 12, 19) for i, c in enumerate(RIB)]),
        Box('keel', 'body', [-1.8, 22, -13.4], [1.8, 34.4, -11.2], 'bn', **CH),
        Box('gorget', 'body', [-11.5, 32.5, -11.6], [11.5, 36, 3.6], 'bn', **CH),
        # 背骨の髄（椎骨の継ぎ目から光る）
        Box('marrow', 'body', [-1.7, 16.5, 2.5], [1.7, 34.2, 7.4], 'gl'),
        # 前垂れと後ろ垂れ（透ける板）
        Box('tabard_f', 'body', [-6.5, 2, -8.7], [6.5, 14, -8.7], 'cl', rim=False,
            art={'north': (tabard_art(), P, ''), 'south': (tabard_art(), P, '')}),
        Box('tabard_b', 'body', [-6.5, 2, 5.7], [6.5, 14, 5.7], 'cl', rim=False,
            art={'north': (tabard_art(), P, ''), 'south': (tabard_art(), P, '')}),
    ]
    # 椎骨: 体の芯と、後ろ上へ反る棘突起（長さは真ん中が長い）
    lens = (2.5, 3.5, 5.0, 6.0, 6.5, 5.5, 4.2, 2.8)
    for i, L in enumerate(lens):
        y = 18 + 2 * i
        bone = f'spine{i}'
        b.append(Box(f'vert{i}', bone, [-2.1, y - 0.55, 2.5], [2.1, y + 0.55, 8.6], 'bn'))
        b.append(Box(f'proc{i}', bone, [-0.6, y - 0.6, 8.0], [0.6, y + 0.8, 8.0 + L], 'bn', rot=[28, 0, 0], pivot=[0, y, 8.0]))
    return b


def arms():
    r = [
        Box('uarm_r', 'armR', [-19, 18, -4.5], [-10, 29, 4.5], 'st'),
        tl(Box('farm_r', 'forearmR', [-19.2, 11, -4.8], [-9.8, 19.5, 4.8], 'st')),
        tl(Box('bracer_r', 'forearmR', [-19.8, 12, -5.4], [-9.2, 17, 5.4], 'bn'),
           (('north', 'south', 'east', 'west'), BRACER, P, '', 0)),
        Box('fist_r', 'handR', [-19, 5, -4.5], [-10, 12, 4], 'sd'),
        Box('knuck_r', 'handR', [-19.5, 4.6, -5.3], [-9.5, 7.4, -2.4], 'bn'),
    ]
    out = list(r)
    for x in r:
        nb = {'armR': 'armL', 'forearmR': 'forearmL', 'handR': 'handL'}[x.bone]
        out.append(mirror(x, x.name[:-1] + 'l', nb))
    # 右肩: 石の大板と、上に寝かせた鯨の椎骨
    out += [
        Box('paul_r', 'armR', [-25, 28.5, -9], [-8.5, 35, 8], 'st', rot=[0, 0, 12], pivot=[-12, 31, 0]),
        tl(Box('paul_r_rim', 'armR', [-25.6, 27.6, -9.6], [-16, 29.6, 8.6], 'bn', rot=[0, 0, 12], pivot=[-12, 31, 0])),
        Box('pvert_r', 'armR', [-20, 34, -3], [-14, 39, 3], 'bn'),
        Box('pwing_r', 'armR', [-23.5, 37, -1.2], [-10.5, 38.8, 1.2], 'bn'),
        Box('pspike_r', 'armR', [-17.8, 38.5, -1.4], [-16.2, 44.5, 1.4], 'bn', rot=[0, 0, 8], pivot=[-17, 38.5, 0]),
    ]
    # 左肩: 石の帽子と、立った肩甲骨の扇
    out += [
        Box('paul_l', 'armL', [8.5, 28.5, -7.5], [21, 34, 6.5], 'st'),
        tl(Box('scap_l', 'armL', [18.6, 28.5, -9.5], [20.6, 44, 9.5], 'bn', rot=[0, 0, -16], pivot=[19.6, 29, 0]),
           (('east', 'west'), ['.', '.', '.', 'n', '.', '.', '.', '.', 'n'], P, '', 4)),
        Box('scap_l2', 'armL', [15.8, 28.5, -6.5], [17.4, 39, 6.5], 'bn', rot=[0, 0, -10], pivot=[16.6, 29, 0]),
    ]
    # 肩の房（透ける板。前・後ろ・外の三方）
    fr = fringe_art(14)
    out += [
        Box('fr_r_f', 'sw_fringe_armR', [-24, 22, -9.4], [-10, 28.6, -9.4], 'cl', rim=False, art={'north': (fr, P, ''), 'south': (fr, P, '')}),
        Box('fr_r_b', 'sw_fringe_armR', [-24, 22, 8.4], [-10, 28.6, 8.4], 'cl', rim=False, art={'north': (fr, P, ''), 'south': (fr, P, '')}),
        Box('fr_r_o', 'sw_fringe_armR', [-25.4, 22, -9], [-25.4, 28.6, 8], 'cl', rim=False, art={'east': (fr, P, ''), 'west': (fr, P, '')}),
        Box('fr_l_f', 'sw_fringe_armL', [9.5, 22.5, -7.8], [21, 28.6, -7.8], 'cl', rim=False, art={'north': (fr, P, ''), 'south': (fr, P, '')}),
        Box('fr_l_b', 'sw_fringe_armL', [9.5, 22.5, 6.8], [21, 28.6, 6.8], 'cl', rim=False, art={'north': (fr, P, ''), 'south': (fr, P, '')}),
    ]
    return out


def head():
    cav = ['K' * 36 for _ in range(7)]
    for ex in (8, 9, 26, 27):
        cav[3] = cav[3][:ex] + 'E' + cav[3][ex + 1:]
    sut = (['.', '.', '.', '.', '.', '.', 'n', '.', '.', '.', '.', '.', '.', '.', '.', 'n'])
    b = [
        Box('neck', 'head', [-6, 31, -9], [6, 36, 1], 'sd'),
        tl(Box('skull', 'head', [-10.5, 34.5, -12], [10.5, 43, 5], 'bn'), (('east', 'west', 'south'), sut, P, '', 2)),
        Box('dome', 'head', [-8.5, 42.5, -10], [8.5, 45, 3], 'bn'),
        Box('snout', 'head', [-7.5, 35.5, -21], [7.5, 41, -11], 'bn', rot=[8, 0, 0], pivot=[0, 38, -11]),
        Box('snout_ridge', 'head', [-2, 40.5, -20], [2, 42.5, -11], 'bn', rot=[8, 0, 0], pivot=[0, 38, -11]),
        Box('cavity', 'head', [-9, 33, -13.2], [9, 36.5, -10], 'dk', art={'north': (cav, P, '')}),
        Box('brow', 'head', [-11, 39.5, -13.6], [11, 42, -11.5], 'bn'),
        Box('crest_cloth', 'head', [-3, 37, 4.5], [3, 44, 6.2], 'cr'),
    ]
    # 下あごの骨の角: 右は長く後ろ上へ反る、左は途中で折れている
    b += chain('jaw_r', 'head', [(-10, 36, -6), (-14.8, 40, 0), (-15, 46, 6), (-11.5, 51, 10.5)], 3.4, 3.0, 'bn')
    b += chain('jaw_l', 'head', [(10, 36, -6), (14.8, 40, 0), (15.2, 43.6, 3.8)], 3.4, 3.0, 'bn')
    b.append(Box('jaw_l_break', 'head', [13.6, 43, 2.6], [16.8, 45.2, 5.2], 'sd', rot=[30, 0, 10], pivot=[15.2, 44, 3.8]))
    return b


def cape():
    return [
        Box('cape_roll', 'sw_cape', [-14, 32, 4.5], [-1, 35.5, 10], 'cr'),
        Box('cape', 'sw_cape', [-13.5, 6, 9.7], [-1.5, 33, 9.7], 'cl', rim=False,
            art={'north': (cape_art(), P, ''), 'south': (cape_art(), P, '')}),
    ]


def pike():
    """鯨骨の鉾（socket_main。支点 (-14.5, 8.5, -0.25)。柄は Z に沿い、穂先は -Z、刃は -Y）"""
    x0, y0 = -14.5, 8.5
    blade = []
    for y in range(22):
        r = ''
        for x in range(26):
            # 尾びれの形: 上が柄、下へ二つに分かれた弧
            fy = y / 21.0
            half = 13 - abs(x - 13)
            inside = half > 1 + fy * 3 if fy < 0.75 else (half > 2 and abs(x - 13) > 3 + (fy - 0.75) * 30)
            if y < 2 and 6 <= x <= 20:
                inside = True
            r += ('b' if inside else ' ')
        blade.append(r)
    # 刃の縁を明るく
    for y in range(len(blade)):
        row = list(blade[y])
        for x in range(len(row)):
            if row[x] == 'b':
                edge = any(not (0 <= xx < 26 and 0 <= yy < 22) or blade[yy][xx] == ' '
                           for xx, yy in ((x - 1, y), (x + 1, y), (x, y + 1)))
                if edge and y > 1:
                    row[x] = 'B'
                elif (x + y) % 9 == 0:
                    row[x] = 'n'
        blade[y] = ''.join(row)
    b = [
        tl(Box('shaft', 'socket_main', [x0 - 1, y0 - 1, -24], [x0 + 1, y0 + 1, 15.5], 'wd')),
        Box('wrap0', 'socket_main', [x0 - 1.4, y0 - 1.4, -15], [x0 + 1.4, y0 + 1.4, -12.5], 'bn'),
        Box('wrap1', 'socket_main', [x0 - 1.4, y0 - 1.4, 7], [x0 + 1.4, y0 + 1.4, 9.5], 'bn'),
        Box('butt', 'socket_main', [x0 - 1.6, y0 - 1.6, 15], [x0 + 1.6, y0 + 1.6, 18], 'st'),
        Box('collar', 'socket_main', [x0 - 1.8, y0 - 1.8, -27], [x0 + 1.8, y0 + 1.8, -22], 'bn'),
        Box('tip', 'socket_main', [x0 - 1.2, y0 - 1.2, -32.5], [x0 + 1.2, y0 + 1.2, -26.5], 'bn'),
        Box('tip2', 'socket_main', [x0 - 0.6, y0 - 0.6, -35], [x0 + 0.6, y0 + 0.6, -32], 'bn'),
        Box('blade', 'socket_main', [x0, y0 - 12.5, -31], [x0, y0 - 1.5, -18], 'cl', rim=False,
            art={'east': (blade, P, ''), 'west': ([r[::-1] for r in blade], P, '')}),
        Box('blade_spine', 'socket_main', [x0 - 0.7, y0 - 3.5, -29], [x0 + 0.7, y0 - 1.2, -20], 'bn'),
        Box('tassel', 'socket_main', [x0, y0 - 7, -23], [x0, y0 - 1.5, -21], 'cl', rim=False,
            art={'east': (['RR', 'rr', 'r ', 'r.', 'rr', ' r'], P, ''), 'west': (['RR', 'rr', ' r', '.r', 'rr', 'r '], P, '')}),
    ]
    return b


def model():
    return legs() + torso() + arms() + head() + cape() + pike()


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    r = build(model(), MATS, BONES, out / 'whalebone_captain_F.geo.json', out / 'whalebone_captain_F.png', 2,
              'geometry.whalebone_captain_lowpoly', glow_png=out / 'whalebone_captain_glow.png')
    print(r)
