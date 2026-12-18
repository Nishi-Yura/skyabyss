# -*- coding: utf-8 -*-
"""殻負いの大蛸（shell_octopus）の箱の模型（12/02、手順 1 の設計ファイル）。
  python -I tools/models/mob/shell_octopus_final.py <出力フォルダ>
潮の洞の主（doc 55 の 1 章）。背の大きな巻貝の殻の口から頭と腕を出し、腕で叩きつけ・薙ぎ・墨・殻ごもり・渦。腕は切られると骨ごと消える。
前は -Z、腕 arm0・arm1 は -X、1 単位 = 1 画素。骨は今の geo のまま（腕は 5 本。doc の八本とは違う）。
形: 背に高い巻貝（段が上へ細り、右 +X へ傾いて巻く。肩に棘の列・縫い目の明るい線・片側に赤い珊瑚の枝・両側にフジツボ）・
殻の口の厚い唇から出る紅紫の頭（大きな丸い頭・両脇の横長の瞳・上下に割れる黒い嘴、奥に鉤の歯の輪）・前へ扇に伸びる太い腕 5 本（裏に吸盤と骨の鉤）。
色: 肌は深い紅紫に淡い斑 / 殻は焦げ茶と砂色の縞・縁は生成り / 珊瑚は赤 / 嘴は黒 / 瞳は金に黒の横棒。
光る所は殻と腕の先の青緑の斑（doc 55 の「殻と腕の先に光る斑」）。
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror, build  # noqa: E402
import geo_preview as gp  # noqa: E402  箱の回しの向きを下見と同じ式で確かめる

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/shell_octopus_lowpoly.geo.json'

MATS = {
    'sk': {'ramp': ['#3a1424', '#4a1a2e', '#5a2138', '#6b2943', '#7c314e', '#8d3a59', '#9d4564', '#ad5170'], 'pat': 'plain', 'noise': 0.3},
    'su': {'ramp': ['#8c5a64', '#9c6870', '#ab777d', '#b9878b', '#c69899', '#d2a9a8', '#ddbab7', '#e7cbc6'], 'pat': 'plain', 'noise': 0.3},
    'sl': {'ramp': ['#3b2620', '#4d3127', '#5f3d2e', '#724b37', '#865b40', '#996c4b', '#ab7e57', '#bc9165'], 'pat': 'plain', 'noise': 0.3},
    'sc': {'ramp': ['#9c8a6a', '#ab9a79', '#b9a887', '#c6b595', '#d2c2a3', '#dccfb1', '#e5dabe', '#eee5cb'], 'pat': 'plain', 'noise': 0.3},
    'co': {'ramp': ['#5e1820', '#741f28', '#8a2731', '#a0303b', '#b53b45', '#c64a51', '#d45c5f', '#e0706e'], 'pat': 'plain', 'noise': 0.3},
    'bc': {'ramp': ['#6c6a62', '#7b7970', '#8b887e', '#9a978c', '#a9a69a', '#b8b5a8', '#c6c3b6', '#d3d0c3'], 'pat': 'plain', 'noise': 0.3},
    'bk': {'ramp': ['#0c0a0b', '#131012', '#1a1618', '#211c1e', '#282225', '#30292c', '#383033', '#40383b'], 'pat': 'plain', 'noise': 0.2},
    'mo': {'ramp': ['#12060a', '#1a090e', '#220c12', '#2a1016', '#32141a', '#3a181e', '#421c22', '#4a2026'], 'pat': 'plain', 'noise': 0.2},
    'bn': {'ramp': ['#8a8270', '#9b9381', '#aca492', '#bcb5a3', '#cbc4b3', '#d8d2c2', '#e3dfd1', '#eeebdf'], 'pat': 'plain', 'noise': 0.2},
    'gw': {'ramp': ['#3fb7a6', '#4cc4b2', '#5ad0be', '#6adbc9', '#7ce4d3', '#90ecdd', '#a6f3e7', '#bef9f0'], 'pat': 'plain', 'noise': 0.2, 'glow': True},
    'cl': {'ramp': ['#000000'] * 8, 'pat': 'clear'},
}

P = {
    'k': '#0c0a0b', 'm': '#220c12', 'M': '#3a181e', 'w': '#e3dfd1', 'W': '#bcb5a3',
    'r': '#7c314e', 'R': '#9d4564', 'q': '#5a2138', 'p': '#c87590',
    'y': '#d9a531', 'Y': '#f2cf63', 'o': '#8a5a14',
    'g': '#7ce4d3', 'G': '#bef9f0', 'L': '#fff6d0',
    's': '#865b40', 'S': '#ab7e57', 'd': '#4d3127', 'c': '#dccfb1', 'C': '#eee5cb',
    'u': '#d2a9a8', 'U': '#e7cbc6', 'b': '#9c6870',
}


def bone_pivots():
    import json
    g = json.loads(BONES.read_text(encoding='utf-8'))['minecraft:geometry'][0]['bones']
    return {b['name']: b['pivot'] for b in g}


def rotated_end(frm, to, rot, pivot, local_end):
    """下見（geo_preview）と同じ式で、箱の中の点 local_end が回したあとどこへ行くか（geo の座標）"""
    p = [-local_end[0], local_end[1], local_end[2]]
    q = gp.rot_about(p, gp.bb_rot(rot), gp.bb_piv(pivot))
    return [-q[0], q[1], q[2]]


# ---- 面の絵を手順で作る（乱数なし） ----

def face_rows(w, h, fn):
    return [''.join(fn(x, y) for x in range(w)) for y in range(h)]


def head_front(w, h, cy, rad):
    """頭の前: 嘴のまわりの暗い口の円と、白い鉤の歯の輪（上下左右と斜めの 8 本）、外に濃い縁"""
    cx = (w - 1) / 2

    def f(x, y):
        dx, dy = x - cx, y - cy
        d = math.hypot(dx, dy)
        if d < rad - 1.0:
            return 'm'
        if d < rad:
            # 歯は 8 方向だけ白、間は暗い歯茎
            a = math.degrees(math.atan2(dy, dx)) % 45
            return 'w' if a < 12 or a > 33 else 'M'
        if d < rad + 1:
            return 'q'
        return '.'
    return face_rows(w, h, f)


# 頭の上（16 x 9、行 0 が後ろ）: 外套の淡い斑を 3 つ（左右と真ん中の後ろ。置いた位置）
HEAD_UP = [
    '................',
    '.......pp.......',
    '.......pp.......',
    '..pp........pp..',
    '..pp........pp..',
    '................',
    '................',
    '................',
    '................',
]


def arm_under(w, h):
    """腕の裏: 二列の吸盤（淡い桃の輪）と、その間に骨の鉤"""
    def f(x, y):
        col = 0 if x < w / 2 else 1
        yy = (y + col * 2) % 4
        xx = x - (w // 4 if col == 0 else 3 * w // 4)
        if abs(xx) <= 0 and yy == 1:
            return 'b'
        if abs(xx) <= 1 and yy in (0, 1, 2):
            return 'U' if yy != 1 else 'u'
        if yy == 3 and x == w // 2:
            return 'w'
        return '.'
    return face_rows(w, h, f)


def shell_side(w, h, glow=True):
    """殻の脇: 上に縫い目の明るい線 2 行、真ん中より下に砂色の帯と焦げ茶の帯（巻きの縞）。
    光る斑は砂色の帯の上に 2 つ（面の 1/3 と 2/3。2 x 1 の粒）"""
    band = max(3, h * 2 // 3)

    def f(x, y):
        if y == 0:
            return 'C'
        if y == 1:
            return 'c'
        if y == band - 1:
            return 'S'
        if y == band or y == band + 1:
            return 'd'
        if h >= 14 and y == h // 3:
            return 'd'   # 高い段は上にもう 1 本の細い縞
        if h >= 14 and y == h // 3 + 1:
            return 'S'
        if glow and w >= 8 and y == band - 2 and x in (w // 3, w // 3 + 1, 2 * w // 3, 2 * w // 3 + 1):
            return 'g'
        return '.'
    return face_rows(w, h, f)


def shell_top(w, h):
    """段の上: 縁は生成り、内側にもう一回り焦げ茶の線（上の段の付け根の影）"""
    def f(x, y):
        if x in (0, w - 1) or y in (0, h - 1):
            return 'c'
        if x in (1, w - 2) or y in (1, h - 2):
            return 'S'
        return '.'
    return face_rows(w, h, f)


def arm(k, pv):
    """腕 k: 支点 arm k → arm k_m → arm k_tip → 先（_tip の向きを延ばす）。節ごとに半分の箱 2 つで下がりと細りを出す"""
    names = [f'arm{k}', f'arm{k}_m', f'arm{k}_tip']
    pts = [pv[n] for n in names]
    last = [pts[2][i] + (pts[2][i] - pts[1][i]) * 0.95 for i in range(3)]
    pts.append(last)
    widths = [6.0, 4.8, 3.6, 1.8]
    out = []
    for s in range(3):
        a, b = pts[s], pts[s + 1]
        dx, dz = b[0] - a[0], b[2] - a[2]
        horiz = math.hypot(dx, dz)
        for h in range(2):
            t0, t1 = h / 2, (h + 1) / 2
            c = [a[i] + (b[i] - a[i]) * (t0 + t1) / 2 for i in range(3)]
            wv = widths[s] + (widths[s + 1] - widths[s]) * (t0 + t1) / 2
            hv = wv * 0.8
            back = 2.0 if h == 0 and s > 0 else 0.6   # 関節は親へ深く沈める
            length = horiz / 2 + back + 0.6
            zc = 0  # 箱の中で、前（-Z）へ寄せる量
            frm = [c[0] - wv / 2, c[1] - hv / 2 + 0.6, c[2] - horiz / 4 - 0.6]
            to = [c[0] + wv / 2, c[1] + hv / 2 + 0.6, c[2] + horiz / 4 + back]
            # -Z が腕の先を向くよう Y で回す。符号は下見の式で確かめて決める
            want = [c[0] + dx / horiz * horiz / 4, c[2] + dz / horiz * horiz / 4]
            best = None
            for sg in (1, -1):
                ang = sg * math.degrees(math.atan2(dx, -dz))
                e = rotated_end(frm, to, [0, ang, 0], c, [c[0], c[1], c[2] - horiz / 4])
                err = math.hypot(e[0] - want[0], e[2] - want[1])
                if best is None or err < best[0]:
                    best = (err, ang)
            assert best[0] < 0.6, (k, s, h, best)
            nm = f'a{k}_{s}{h}'
            w_px, l_px = max(1, int(round(wv))), max(1, int(round(to[2] - frm[2])))
            art = {'down': (arm_under(w_px, l_px), P, '')}
            if s == 2 and h == 1:
                # 腕の先: 光る斑は背の真ん中に 1 列、1 画素おき（上と裏の両方）
                spots = face_rows(w_px, l_px, lambda x, y: 'g' if x == w_px // 2 and y % 2 == 0 and y < l_px - 1 else '.')
                art['up'] = (spots, P, 'g')
                art['down'] = (spots, P, 'g')
            elif s == 0 and h == 0:
                # 腕の根の背: 淡い桃の筋（外套の斑から続く）
                art['up'] = (face_rows(w_px, l_px, lambda x, y: 'p' if x == w_px // 2 else '.'), P, '')
            out.append(Box(nm, names[s], frm, to, 'sk', rot=[0, round(best[1], 3), 0], pivot=[round(v, 4) for v in c], art=art))
    # 先の尖り
    a, b = pts[2], pts[3]
    dx, dz = b[0] - a[0], b[2] - a[2]
    ang = out[-1].rot[1]
    c = [b[0] - dx * 0.02, b[1] + 0.6, b[2] - dz * 0.02]
    out.append(Box(f'a{k}_point', names[2], [c[0] - 0.6, c[1] - 0.5, c[2] - 2.6], [c[0] + 0.6, c[1] + 0.5, c[2] + 0.4], 'sk',
                   rot=[0, ang, 0], pivot=[round(v, 4) for v in c]))
    return out


def octopus():
    pv = bone_pivots()
    b = []
    # ---- 殻: 段が上へ細り、右（+X）へ寄って巻く ----
    tiers = [  # (中心 x, 中心 z, 半幅 x, 半幅 z, y0, y1, Y の回し)。上の段ほど右（+X）へ寄り、回って巻く。座標は整数
        (0, 8, 17, 14, 4, 24, 0),
        (2, 9, 13, 11, 23, 33, 18),
        (4, 10, 10, 8, 32, 41, 36),
        (6, 10, 6, 5, 40, 46, 54),
        (7, 10, 4, 3, 45, 50, 72),
    ]
    for i, (cx, cz, hx, hz, y0, y1, ry) in enumerate(tiers):
        rot = [0, ry, 0] if ry else None
        piv = [cx, (y0 + y1) / 2, cz]
        # 芯の箱と、左右へ張り出す低い箱の 2 つで段の角を落とす（一番上の段は芯だけ）
        parts = [('a', hx, hz, y1)] + ([('b', hx + 2, hz - 4, y1 - 1)] if i < 4 else [])
        for part, ax, az, yt in parts:
            x0, x1, z0, z1 = cx - ax, cx + ax, cz - az, cz + az
            w, h, d = x1 - x0, yt - y0, z1 - z0
            art = {'east': (shell_side(d, h), P, 'g'), 'west': (shell_side(d, h), P, 'g'),
                   'south': (shell_side(w, h), P, 'g'), 'north': (shell_side(w, h, glow=False), P, ''),
                   'up': (shell_top(w, d), P, '')}
            b.append(Box(f'whorl_{i}{part}', 'shell', [x0, y0, z0], [x1, yt, z1], 'sl', rot=rot, pivot=piv if rot else None, art=art))
        # 縫い目の帯（段の下の縁を 1 画素張り出す）
        if i > 0:
            b.append(Box(f'suture_{i}', 'shell', [cx - hx - 1, y0, cz - hz - 1], [cx + hx + 1, y0 + 1, cz + hz + 1], 'sc',
                         rot=rot, pivot=piv if rot else None))
    b.append(Box('spire', 'shell', [6, 49, 9], [9, 55, 12], 'sc', rot=[0, 0, -16], pivot=[7.5, 49.5, 10.5]))
    # 肩の棘の列（段 0 の上の縁、左右に）
    for j, z in enumerate((-4, 3, 10, 17)):
        b.append(Box(f'knob_l{j}', 'shell', [-23, 20, z - 1], [-18, 25, z + 1], 'sc', rot=[0, 0, 22], pivot=[-18.5, 21.0, z]))
        b.append(Box(f'knob_r{j}', 'shell', [18, 20, z - 1], [23, 25, z + 1], 'sc', rot=[0, 0, -22], pivot=[18.5, 21.0, z]))
    # 殻の口の厚い唇（前）。中は暗い
    b += [
        Box('lip_top', 'shell', [-18.0, 22.0, -9.0], [18.0, 26.0, -5.0], 'sc',
            art={'north': (face_rows(36, 4, lambda x, y: 'C' if y == 0 else ('s' if (x // 3) % 2 and y == 3 else '.')), P, '')}),
        Box('lip_l', 'shell', [-18.0, 3.0, -9.0], [-13.0, 22.0, -5.0], 'sc'),
        Box('lip_r', 'shell', [13.0, 3.0, -9.0], [18.0, 22.0, -5.0], 'sc'),
        Box('lip_low', 'shell', [-14.0, 3.0, -8.0], [14.0, 5.0, -5.0], 'sc'),
        Box('mouth_dark', 'shell', [-13.5, 4.5, -7.6], [13.5, 22.5, -7.0], 'mo'),
    ]
    # 珊瑚の枝（左の殻の脇だけ。非対称）とフジツボ（両側）
    b += [
        Box('coral_a', 'shell', [-19.5, 14.0, 6.0], [-16.5, 26.0, 9.0], 'co', rot=[0, 0, 16], pivot=[-17.0, 14.0, 7.5]),
        Box('coral_b', 'shell', [-24.0, 22.0, 6.5], [-21.5, 29.0, 8.5], 'co', rot=[0, 0, 38], pivot=[-21.0, 22.0, 7.5]),
        Box('coral_c', 'shell', [-17.0, 25.0, 10.0], [-15.0, 33.0, 12.0], 'co', rot=[0, 0, -10], pivot=[-16.0, 25.0, 11.0]),
        Box('coral_d', 'shell', [-14.0, 33.0, 4.0], [-12.0, 38.0, 6.0], 'co', rot=[0, 0, 24], pivot=[-13.0, 33.0, 5.0]),
    ]
    # フジツボ（2 x 2 x 1、外の面に置く。張り出しの箱 b は x ±19 で z -2..18、芯 a は x ±17）
    barn = [(-19, 8, 1), (-19, 14, 11), (-17, 10, 19), (-15, 26, 13)]
    for j, (x, y, z) in enumerate(barn):
        bx = Box(f'barn_l{j}', 'shell', [x - 1, y, z], [x, y + 2, z + 2], 'bc',
                 art={'west': (['Ww', 'dW'], P, '')})
        b.append(bx)
        b.append(mirror(bx, f'barn_r{j}', 'shell'))
    # ---- 外套（体）: 腕の根・頭・殻の口の間を埋める ----
    b += [
        Box('mantle', 'body', [-12.0, 4.0, -15.0], [12.0, 15.0, -4.0], 'sk'),
        Box('mantle_low', 'body', [-9.0, 3.0, -14.0], [9.0, 6.0, -6.0], 'sk'),
    ]
    # ---- 頭: 大きな丸い頭・横長の瞳・暗い口と歯の輪 ----
    # 頭は芯と 3 方向の箱（整数の座標。12/02 ユーザーの選んだ玉の形）。前へ出た箱の前の面に口の円
    b += [
        Box('head_core', 'head', [-10, 10, -17], [10, 24, -4], 'sk'),
        Box('head_x', 'head', [-12, 12, -15], [12, 22, -6], 'sk'),
        Box('head_y', 'head', [-8, 9, -15], [8, 27, -6], 'sk', art={'up': (HEAD_UP, P, '')}),
        Box('head_z', 'head', [-7, 10, -19], [7, 22, -1], 'sk',
            art={'north': (head_front(14, 12, 7.0, 4.0), P, '')}),
        Box('brow_l', 'head', [-13, 23, -20], [-6, 25, -13], 'sk', rot=[0, 0, -20], pivot=[-9.5, 24.0, -16.5]),  # 12/02 Blockbench: 眉を険しく
        Box('eye_l', 'head', [-13, 17, -19], [-7, 23, -13], 'sk',
            art={'west': (['RRRRRR', 'RoyyRR', 'oYYyyo', 'kkkkkk', 'oyyyyo', 'qqqqqq'], P, ''),
                 'north': (['RRRRRR', 'RoLYoR',  # 12/02 Blockbench: 左上の光の点
                           'oyYYyo', 'kkkkkk', 'oyyyyo', 'qRooRq'], P, ''),
                 'up': (['RRRRRR'] * 6, P, '')}),
    ]
    by = {x.name: x for x in b}
    for nm in ('brow_l', 'eye_l'):
        b.append(mirror(by[nm], nm[:-1] + 'r', 'head'))
    # 光の点は両目とも左上（光は一つの向きから。鏡にしない）
    b[-1].art['north'] = (['RRRRRR', 'RoLYoR', 'oyYYyo', 'kkkkkk', 'oyyyyo', 'qRooRq'], P, '')
    # 嘴（上は鉤、下は短い）
    b += [
        Box('beak_up', 'beak_u', [-2.2, 13.8, -21.0], [2.2, 17.6, -16.0], 'bk',
            art={'north': (['kkkk', 'MkkM', 'kkkk', 'kWWk'], P, '')}),
        Box('beak_hook', 'beak_u', [-1.4, 12.2, -22.4], [1.4, 15.0, -19.8], 'bk', rot=[-20, 0, 0], pivot=[0, 14.0, -20.6]),
        Box('beak_lo', 'beak_d', [-1.9, 9.4, -20.4], [1.9, 13.0, -16.0], 'bk',
            art={'north': (['kWWk', 'kkkk', 'MkkM', 'kkkk'], P, '')}),
    ]
    for k in range(5):
        b += arm(k, pv)
    return b


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    r = build(octopus(), MATS, BONES, out / 'shell_octopus_F.geo.json', out / 'shell_octopus_F.png', 1,
              'geometry.shell_octopus_lowpoly', glow_png=out / 'shell_octopus_glow.png')
    print(r)
