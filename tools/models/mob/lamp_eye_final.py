# -*- coding: utf-8 -*-
"""灯守の目（lamp_eye）のラフ（12/02、手順 1 の箱の設計、組 moon01）。
  python -I tools/models/mob/lamp_eye_final.py <出力フォルダ>
終章の島 2「灯の島」の主（doc 50）。灯台の灯の籠に宿った一つ目で、主の間の真ん中に浮かぶ。前は -Z、1 単位 = 2 画素。骨は今の geo のまま（塔の側の目 tower_eye と同じ骨で、アニメは別）。
形: 宙に浮く灯台の灯室。下は段で細る受け皿と垂れる滴の飾り（台座・柱は無い）・八つ角の星形の床と 7 本の柱（前は開く）・上は大きく張り出した八つ角の星形の笠の屋根（角まで ±14.7）と換気の玉・傾いた避雷の針と片側の風見（非対称 1）・
籠の左上と右下に浮くフレネルの割れたレンズ（非対称 2）・籠の中に暗い目玉と、前に段の枠（レンズの輪）・目の左右から後ろに鎧戸の板（骨 shutter_l は -X。閉じるとき y +100 で回る。置き方は tower_eye と同じ）。
色: 雲の灰白（doc 50 の終章の主の見せ方: 明るさの段だけ。暗い所は深い灰青）/ 枠・柱は深い灰青 / 目玉も深い灰青 / 光る所は目の虹彩（レンズの同心の白い輪）だけ。
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror, build, seg  # noqa: E402
from ash_kit import draw, check  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/lamp_eye_lowpoly.geo.json'

MATS = {
    'cw': {'ramp': ['#4e5468', '#636a80', '#7b8298', '#959cb0', '#afb5c6', '#c8ccd9', '#dfe2ea', '#f3f4f8'], 'noise': 0.25},
    'cb': {'ramp': ['#151925', '#1c2130', '#242a3c', '#2d3448', '#373f55', '#424b62', '#4e5870', '#5b657e'], 'noise': 0.25, 'pat': 'metal'},
    'ln': {'ramp': ['#7d8aa6', '#909cb6', '#a3aec5', '#b6bfd3', '#c8cfe0', '#d8deeb', '#e6ebf4', '#f2f5fb'], 'noise': 0.1, 'pat': 'crystal'},
    'cl': {'ramp': ['#000000'] * 8, 'pat': 'clear'},
}

P = {
    'k': '#0e111a', 'K': '#242a3c', 'b': '#373f55', 'B': '#5b657e',
    'g': '#c8d2ea', 'G': '#eef2fa', 'W': '#ffffff',
    'c': '#959cb0', 'C': '#dfe2ea', 'l': '#b6bfd3', 'L': '#f2f5fb', 'd': '#636a80',
}


def iris(w, h):
    """虹彩: 灯台のレンズの同心の白い輪（光る）と暗い溝、丸い暗い瞳、左上のきらめき"""
    cx, cy = (w - 1) / 2, (h - 1) / 2
    rows = []
    for y in range(h):
        row = ''
        for x in range(w):
            r = math.hypot(x - cx, y - cy)
            if r > w * 0.48:
                row += '.'
            elif r < 2.6:
                row += 'k'
            elif r < 3.6:
                row += 'K'
            else:
                ring = int((r - 3.6) / 1.7)
                row += ('G' if ring % 2 == 0 else 'b') if r < w * 0.44 else 'B'
        rows.append(row)
    for (x, y) in ((int(cx - 2), int(cy - 2)), (int(cx - 1), int(cy - 2)), (int(cx - 2), int(cy - 1))):
        rows[y] = rows[y][:x] + 'W' + rows[y][x + 1:]
    return rows


def ribs(x, y, w, h):
    """笠と受け皿の脇: 縦の暗い桟（屋根の板の継ぎ目）"""
    return 'K' if x in (0, w // 2) else '.'


def louver(x, y, w, h):
    """鎧戸: 暗い縁取りと横の羽板（明るい板 2 画素・暗い隙 1 画素）"""
    if x in (0, w - 1) or y in (0, h - 1):
        return 'K'
    return 'C' if y % 3 == 0 else ('c' if y % 3 == 1 else 'd')


def lens_art(x, y, w, h):
    """割れたフレネルのレンズ: 外の角を中心にした同心の弧の段"""
    r = math.hypot(x + 2, y - h - 2)
    k = int(r / 2.2) % 2
    return 'L' if (r % 2.2) < 0.8 else ('l' if k else 'C')


def oct_(name, bone, p, y0, y1, mat, art=None):
    """八つ角の星の段: 同じ大きさの四角と 45 度回した四角（角は p×1.41 まで出る）。回した方は上下を 0.15 内へ（面の重なりのちらつきを避ける）"""
    a = Box(name, bone, [-p, y0, -p], [p, y1, p], mat)
    c = Box(name + '_o', bone, [-p, y0 + 0.15, -p], [p, y1 - 0.15, p], mat, rot=[0, 45, 0], pivot=[0, (y0 + y1) / 2, 0])
    if art:  # 継ぎ目の桟は 45 度回した方の面だけ（重ねると縞が細かくなりすぎる）
        for f in ('north', 'south', 'east', 'west'):
            draw(c, f, art, P)
    return [a, c]


def model():
    b = []
    C = 'cage'
    # 下: 段で細る受け皿と垂れる滴（宙に浮く。台座・柱は無い）
    b += oct_('base1', C, 8.2, 11.6, 13.4, 'cb')
    b += oct_('base2', C, 6.6, 9.4, 11.6, 'cw', ribs)
    b += oct_('base3', C, 4.6, 6.8, 9.4, 'cw')
    b += oct_('base4', C, 2.6, 4.4, 6.8, 'cb')
    b += [Box('drip', C, [-1.3, 1.0, -1.3], [1.3, 4.4, 1.3], 'cw', rot=[0, 45, 0], pivot=[0, 2.7, 0]),
          Box('drip_tip', C, [-0.6, -0.6, -0.6], [0.6, 1.2, 0.6], 'cb')]
    # 柱 7 本（前は開ける）と、上の回廊の輪
    for i, th in enumerate(range(45, 360, 45)):
        t = math.radians(th)
        x, z = 10.0 * math.sin(t), -10.0 * math.cos(t)
        b.append(Box(f'post{i}', C, [x - 0.7, 13.0, z - 0.7], [x + 0.7, 31.4, z + 0.7], 'cb', rot=[0, 45 if th % 90 else 0, 0], pivot=[x, 22, z]))
    b += oct_('gallery', C, 10.2, 31.0, 32.6, 'cb')
    # 上: 張り出した八角の笠（大きな頭）・段・換気の玉・傾いた針と風見
    b += oct_('roof1', C, 10.4, 32.6, 34.4, 'cw', ribs)
    b += oct_('roof2', C, 8.4, 34.4, 36.8, 'cw')
    b += oct_('roof3', C, 6.2, 36.8, 39.0, 'cw', ribs)
    b += oct_('roof4', C, 4.2, 39.0, 40.8, 'cb')
    vent = oct_('vent', C, 2.8, 40.8, 44.2, 'cw')
    for v in vent:
        draw(v, 'north', lambda x, y, w, h: 'K' if 1 < y < h - 2 and x % 3 == 1 else '.', P)
        draw(v, 'south', lambda x, y, w, h: 'K' if 1 < y < h - 2 and x % 3 == 1 else '.', P)
    b += vent
    b += oct_('vent_cap', C, 1.6, 44.2, 45.2, 'cb')
    tip = (2.2, 51.6, 0.8)
    b.append(seg('rod', C, (0, 44.8, 0), tip, 0.7, 0.7, 'cb'))
    vane = Box('vane', C, [0.8, 48.2, 0.4], [5.6, 50.2, 0.4], 'cl', rim=False)
    arrow = lambda x, y, w, h: ('B' if (x < 3 and abs(y - (h - 1) / 2) <= x * 0.8) or (x >= 3 and abs(y - (h - 1) / 2) < 0.6) or
                                (x > w - 4 and abs(y - (h - 1) / 2) < 1.6) else '.')
    draw(vane, 'north', arrow, P)
    draw(vane, 'south', arrow, P)
    b.append(vane)
    # 浮く割れたレンズ 2 枚（左上・右下。左右で違う所・違う向き）
    for nm, c0, sz, rot in (('lens_a', (-16.0, 25.0, -1.0), (1.0, 9.0, 6.4), [12, 20, -16]),
                            ('lens_b', (14.4, 14.6, 1.6), (1.0, 7.0, 5.2), [-10, -28, 22])):
        lz = Box(nm, C, [c0[0] - sz[0] / 2, c0[1] - sz[1] / 2, c0[2] - sz[2] / 2],
                 [c0[0] + sz[0] / 2, c0[1] + sz[1] / 2, c0[2] + sz[2] / 2], 'ln', rot=rot, pivot=list(c0))
        for f in ('east', 'west'):
            draw(lz, f, lens_art, P)
        b.append(lz)
    # 目玉（暗い灰青の玉）と、前のレンズの枠 2 段
    E = 'eye'
    b += [
        Box('ball', E, [-5.2, 16.6, -5.4], [5.2, 27.4, 5.2], 'cb', art={'north': (iris(21, 22), P, 'GW')}),
        Box('ball_w', E, [-6.6, 18.2, -3.6], [6.6, 25.8, 3.6], 'cb'),
        Box('ball_h', E, [-3.8, 15.2, -3.8], [3.8, 28.8, 3.8], 'cb'),
        Box('ball_d', E, [-3.6, 18.4, -5.0], [3.6, 25.6, 6.6], 'cb'),
    ]
    for k, (p, z0, z1) in enumerate(((6.2, -6.6, -5.0),)):
        t = 0.9
        b += [
            Box(f'lensring{k}_t', E, [-p, 22 + p - t, z0], [p, 22 + p, z1], 'cw'),
            Box(f'lensring{k}_b', E, [-p, 22 - p, z0], [p, 22 - p + t, z1], 'cw'),
            Box(f'lensring{k}_l', E, [-p, 22 - p + t, z0], [-p + t, 22 + p - t, z1], 'cw'),
            Box(f'lensring{k}_r', E, [p - t, 22 - p + t, z0], [p, 22 + p - t, z1], 'cw'),
        ]
    # 鎧戸（shutter_l = -X の脇から後ろ。右は鏡）: 灯室を囲む 3 枚の板
    L = 'shutter_l'
    for i, th in enumerate((262, 228, 194)):
        pn = Box(f'shutter{i}_l', L, [-2.9, 15.6, -9.2], [2.9, 28.6, -8.4], 'cw', rot=[0, 360 - th, 0], pivot=[0, 22, 0])
        for f in ('north', 'south'):
            draw(pn, f, louver, P)
        b.append(pn)
        b.append(mirror(pn, f'shutter{i}_r', 'shutter_r'))
    return b


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    bx = model()
    check(bx, MATS)
    r = build(bx, MATS, BONES, out / 'lamp_eye_F.geo.json', out / 'lamp_eye_F.png', 2,
              'geometry.lamp_eye_lowpoly', glow_png=out / 'lamp_eye_glow.png')
    print(r)
