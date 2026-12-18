# -*- coding: utf-8 -*-
"""巡礼者の羽（pilgrim_plume）の箱の模型のラフ（12/02、手順 1 の組 moon04）。
  python -I tools/models/mob/pilgrim_plume_final.py <出力フォルダ>
終章「雲海」の島 4「約束の島」の主（先触れ。doc 50 の 4.2.4）。雲上の巡礼者の片方の翼だけが降りてきて、主の間の上に浮かぶ。羽ばたき・羽の雨・先触れの印・審きの光。
形: 付け根から左上へ折れて伸びる金の前縁の骨（腕 → 手先の 2 節。上の縁に釘が並ぶ）と、そこから垂れる大きな扇。
  腕の下は下へまっすぐ垂れる次列の羽、手先の下は外へ大きく開く初列の羽、前縁の下に短い雨覆いの段。羽は厚さ 0 の透ける板に描く。
  手先から鎖で鈴と紙の札が垂れる（前と後ろに交互）。付け根に金の輪（後光。回る）と光の珠。
色: 羽は雲の白（先が灰、軸は淡い金）/ 前縁の骨と輪と鈴は淡い金 / 鎖と釘は灰青の鉄 / 札は雲の白に紫黒の字。
光る所: 付け根の朝の光の珠だけ（輪の内に浮く）。
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, seg, build  # noqa: E402
from ash_kit import rod_z, draw, check  # noqa: E402
import cloud_kit as C  # noqa: E402

P = C.P
MATS = dict(C.MATS)
ROOT0 = (8.0, 30.0)
JOINT = (-14.0, 66.0)
TIP = (-41.0, 82.0)


def lerp(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


def feather_art(w, h, tipdark=True, short=False):
    """羽の絵（w = 長さ方向、h = 幅）。x = 0 が付け根、x = w - 1 が先"""
    out = []
    for y in range(h):
        row = ''
        for x in range(w):
            t = x / max(1, w - 1)
            hw = (h / 2) * min(1.0, (1.0 - t) / 0.22 + 0.15)
            d = abs(y + 0.5 - h / 2)
            if d > hw:
                row += ' '
            elif d < 0.6 and t < 0.88:
                row += 'A'
            elif d > hw - 1.0:
                row += 'g' if tipdark else 'G'
            elif tipdark and t > 0.78:
                row += 'd' if t > 0.9 else 'g'
            elif tipdark and t > 0.66:
                row += 'G'
            else:
                row += 'W' if y < h / 2 else 'w'
        out.append(row)
    return out


def feather(name, bone, a, b, width, z, short=False):
    """a（付け根）から b（先）へ伸びる厚さ 0 の羽の板（XY の面）"""
    f = seg(name, bone, [a[0], a[1], z], [b[0], b[1], z], width, 0.0, 'clear', rim=False)
    w = max(4, int(math.dist(a, b) * 2))
    h = max(4, int(width * 2))
    art = feather_art(w, h, tipdark=not short)
    f.art = {'north': ([ln[::-1] for ln in art], P, ''), 'south': (art, P, '')}  # 北の面は長さの向きが逆に出る（下見で確かめた）
    return f


def body():
    b = [
        Box('sock', 'body', [5.2, 27.2, -2.4], [10.8, 32.8, 2.4], 'au'),
        Box('orb', 'body', [6.0, 28.0, -3.4], [10.0, 32.0, 3.4], 'gw'),
        Box('orb2', 'body', [5.4, 28.6, -2.8], [10.6, 31.4, 2.8], 'gw'),
    ]
    return b


def halo():
    b = C.ring('halo', 'halo', ROOT0, 9.0, 10.4, -1.4, -0.6, 'au', n=16)
    for i, s in enumerate(b):
        for f in ('north', 'south'):
            draw(s, f, lambda x, y, w, h: 'Y' if y == h - 1 else '.', P)
    # 四方の光の刺
    for i, a in enumerate((0, 90, 180, 270)):
        b.append(C.arc_seg(f'ray{i}', 'halo', ROOT0, 10.2, 13.0, a, 1.0, -1.2, -0.8, 'au'))
    return b


def arm():
    b = [rod_z('edge_a', 'arm', (8.0, 30.0, 0.0), (JOINT[0], JOINT[1], 0.0), 3.2, 3.6, 'au'),
         Box('elbow', 'arm', [JOINT[0] - 2.6, JOINT[1] - 2.6, -2.0], [JOINT[0] + 2.6, JOINT[1] + 2.6, 2.0], 'au')]
    # 上の縁の釘
    for i, t in enumerate((0.25, 0.45, 0.65, 0.85)):
        p = lerp(ROOT0, JOINT, t)
        b.append(rod_z(f'nail{i}', 'arm', (p[0] - 0.4, p[1] + 1.0, 0.0), (p[0] + 0.6, p[1] + 4.0, 0.0), 1.0, 1.0, 'fe'))
    # 次列の羽（下へ垂れる）
    tips = ((6.5, 20.0), (2.5, 15.0), (-1.5, 12.5), (-5.5, 12.0), (-9.5, 13.0), (-13.5, 16.0))
    for i, (t, tip) in enumerate(zip((0.15, 0.3, 0.45, 0.6, 0.75, 0.9), tips)):
        a = lerp(ROOT0, JOINT, t)
        b.append(feather(f'sec{i}', 'arm', a, tip, 6.0, 0.25 if i % 2 else 0.6))
    # 雨覆い（短い段、前と後ろ）
    for i, t in enumerate((0.12, 0.28, 0.44, 0.6, 0.76, 0.92)):
        a = lerp(ROOT0, JOINT, t)
        b.append(feather(f'cov{i}', 'arm', a, (a[0] + 1.0, a[1] - 11.0), 5.0, -0.3, short=True))
        b.append(feather(f'covb{i}', 'arm', a, (a[0] + 1.0, a[1] - 9.0), 5.0, 1.2, short=True))
    return b


def hand():
    b = [rod_z('edge_b', 'hand', (JOINT[0], JOINT[1], 0.0), TIP + (0.0,), 2.8, 3.0, 'au'),
         rod_z('claw', 'hand', (TIP[0] + 1.0, TIP[1] - 0.6, 0.0), (TIP[0] - 4.0, TIP[1] - 4.0, 0.0), 2.2, 2.4, 'au')]
    for i, t in enumerate((0.3, 0.6, 0.85)):
        p = lerp(JOINT, TIP, t)
        b.append(rod_z(f'nailh{i}', 'hand', (p[0] - 0.4, p[1] + 1.0, 0.0), (p[0] + 0.4, p[1] + 3.6, 0.0), 1.0, 1.0, 'fe'))
    # 初列の羽（外へ大きく開く）
    tips = ((-15.0, 40.0), (-21.0, 38.0), (-27.0, 37.0), (-33.0, 37.0), (-39.0, 40.0), (-45.0, 47.0), (-48.0, 58.0))
    for i, (t, tip) in enumerate(zip((0.02, 0.18, 0.34, 0.5, 0.66, 0.82, 0.98), tips)):
        a = lerp(JOINT, TIP, t)
        b.append(feather(f'pri{i}', 'hand', a, tip, 6.4, 0.25 if i % 2 else 0.6))
    for i, t in enumerate((0.1, 0.35, 0.6, 0.85)):
        a = lerp(JOINT, TIP, t)
        b.append(feather(f'covh{i}', 'hand', a, (a[0] - 1.5, a[1] - 11.0), 5.0, -0.3, short=True))
        b.append(feather(f'covhb{i}', 'hand', a, (a[0] - 1.5, a[1] - 9.0), 5.0, 1.2, short=True))
    return b


TAGS = ((-37.3605, 40.5704), (-34.811, 39.701), (-31.3676, 44.2247), (-24.9154, 55.1567), (-20.8012, 54.3329),
        (-18.5954, 59.889), (-12.8249, 64.5283))


def tags():
    b = []
    for i, (x, y) in enumerate(TAGS):
        bone = f'sw_tag{i}'
        z = -1.6 if i % 2 == 0 else 2.0
        b += C.chain(f't{i}_ch', bone, (x, y + 1.0, z), (x, y - 4.0, z), link=1.8, thick=0.5, mat='fe')
        if i % 2 == 0:  # 紙の札
            t = Box(f't{i}_paper', bone, [x - 1.4, y - 10.5, z - 0.2], [x + 1.4, y - 3.8, z + 0.2], 'cw')
            for f in ('north', 'south'):
                draw(t, f, lambda xx, yy, w, h: 'k' if xx == w // 2 and 1 < yy < h - 2 and yy % 3 else ('K' if yy == 0 else '.'), P)
            b.append(t)
        else:  # 鈴
            b.append(Box(f't{i}_bell', bone, [x - 1.5, y - 7.6, z - 1.5], [x + 1.5, y - 4.2, z + 1.5], 'au'))
            b.append(Box(f't{i}_lip', bone, [x - 1.9, y - 8.2, z - 1.9], [x + 1.9, y - 7.4, z + 1.9], 'au'))
            b.append(Box(f't{i}_tongue', bone, [x - 0.4, y - 9.2, z - 0.4], [x + 0.4, y - 8.0, z + 0.4], 'fe'))
    return b


def model():
    return body() + halo() + arm() + hand() + tags()


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    boxes = model()
    check(boxes, MATS)
    r = build(boxes, MATS, C.bones('pilgrim_plume'), out / 'pilgrim_plume_F.geo.json', out / 'pilgrim_plume_F.png', 2,
              'geometry.pilgrim_plume_lowpoly', glow_png=out / 'pilgrim_plume_glow.png')
    print(r)
