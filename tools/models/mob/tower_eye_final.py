# -*- coding: utf-8 -*-
"""側の目（tower_eye）のラフ（12/02、手順 1 の箱の設計）。
  python -I tools/models/mob/tower_eye_final.py <出力フォルダ>
あいだの塔の橋の左右の台に据わる目（doc 54 の 2.5 の Eyes of War）。光線を撃つ。小は 1 倍、大は 1.8 倍で同じ模型。前は -Z、1 単位 = 2 画素。骨は今の geo のまま。
形: 白い石の段の台座と細る柱・柱の上の金の襟から、宙に浮いた金の輪（ところどころ欠けた環）と斜めの金の支柱・輪の中に大きな白い目玉（縦の瞳孔）・
目の後ろ左右に白い石の瞼の殻（骨 shutter_l は -X、shutter_r は +X。閉じるとき y で ±100 度回って前を覆う）・頭上に浮く割れた白い石の尖塔（塔の砕けた欠片の主題）。
色: 白い石（主の面と同じ）/ 金の縁・輪 / 欠片の割れ目に紫（光らない）/ 瞳孔は黒。
光る所: 目の虹彩の金の輪だけ（光線を撃つ所。前の面だけ）。
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror, build, seg  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/tower_eye_lowpoly.geo.json'

MATS = {
    'ws': {'ramp': ['#6e675a', '#857d6d', '#9c9482', '#b2ab97', '#c6bfab', '#d8d2bf', '#e6e0cf', '#f2ecdd'], 'noise': 0.25},
    'gd': {'ramp': ['#4a3210', '#644416', '#7e581d', '#986c24', '#b2842e', '#c99c3c', '#dcb552', '#ecd072'], 'noise': 0.2, 'pat': 'metal'},
    'ey': {'ramp': ['#9a8f7a', '#b0a58f', '#c4baa4', '#d6cdb8', '#e4dccb', '#efe9db', '#f7f3e8', '#fdfbf4'], 'noise': 0.1},
    'dk': {'ramp': ['#0c0a0e', '#121016', '#18151d', '#1f1b25', '#26212d', '#2e2836', '#362f40', '#3f374a'], 'noise': 0.2},
    'cl': {'ramp': ['#000000'] * 8, 'pat': 'clear'},
}

P = {
    'k': '#0c0a0e', 'K': '#26212d', 'i': '#c99c3c', 'I': '#f0d27a', 'J': '#fff1b8', 'W': '#ffffff',
    'g': '#7e581d', 'G': '#dcb552', 'p': '#3c2058', 'P': '#7a48b0', 's': '#9c9482', 'S': '#f2ecdd', 'e': '#c4baa4',
}


def iris(w, h):
    """目の前の面: 金の虹彩の輪（外の暗い縁・明るい内側）と縦に裂けた黒い瞳孔、左上に白いきらめき"""
    cx, cy = (w - 1) / 2, (h - 1) / 2
    rows = []
    for y in range(h):
        row = ''
        for x in range(w):
            dx, dy = x - cx, y - cy
            r = math.hypot(dx, dy)
            if r > w * 0.40:
                row += 'e' if r > w * 0.47 else '.'
            elif r > w * 0.36:
                row += 'g'
            elif abs(dx) < 1.6 - abs(dy) * 0.04 and abs(dy) < h * 0.30:
                row += 'k'
            elif abs(dx) < 2.6 and abs(dy) < h * 0.30:
                row += 'K'
            elif r > w * 0.28:
                row += 'i'
            elif r > w * 0.17:
                row += 'I'
            else:
                row += 'J'
        rows.append(row)
    # きらめき
    for (x, y) in ((int(cx - 5), int(cy - 6)), (int(cx - 4), int(cy - 6)), (int(cx - 5), int(cy - 5))):
        rows[y] = rows[y][:x] + 'W' + rows[y][x + 1:]
    return rows


def crack(w, h, seed):
    """欠片の割れ目: 紫の細い筋（縦に折れながら下りる）。縁は明るい石"""
    rows = [['.'] * w for _ in range(h)]
    x = w // 2 + (seed % 3) - 1
    for y in range(1, h - 1):
        x = max(1, min(w - 2, x + ((y * 7 + seed) % 3) - 1))
        rows[y][x] = 'P' if y % 3 else 'p'
    return [''.join(r) for r in rows]


def model():
    b = []
    C = 'cage'
    # 台座: 段の石・金の帯・細る柱・金の襟
    b += [
        Box('base', C, [-8.0, 0.0, -8.0], [8.0, 2.6, 8.0], 'ws'),
        Box('base_band', C, [-6.6, 2.6, -6.6], [6.6, 3.6, 6.6], 'gd'),
        Box('step', C, [-5.6, 3.6, -5.6], [5.6, 5.6, 5.6], 'ws'),
        Box('column', C, [-3.6, 5.6, -3.6], [3.6, 12.0, 3.6], 'ws',
            art={f: (['....SS....', '....ss....'] * 7, P, '') for f in ('north', 'south', 'east', 'west')}),
        Box('collar', C, [-5.4, 12.0, -5.4], [5.4, 13.6, 5.4], 'gd'),
        Box('cup', C, [-4.6, 13.6, -4.6], [4.6, 15.6, 4.6], 'ws'),
    ]
    # 欠けた金の輪（8 つのうち 2 つが無い）と斜めの支柱 4 本
    R, TILT = 10.6, math.tan(math.radians(34))

    def ring_pt(deg):
        t = math.radians(deg)
        x, z = R * math.sin(t), -R * math.cos(t)
        return (x, 22.0 + z * TILT, z)

    for i in range(12):
        if i in (2, 3, 9):
            continue
        b.append(seg(f'ring{i}', C, ring_pt(i * 30 + 2), ring_pt(i * 30 + 28), 1.8, 1.4, 'gd'))
    for i, deg in enumerate((45, 135, 225, 315)):
        x, y, z = ring_pt(deg)
        b.append(seg(f'strut{i}', C, (x * 0.36, 13.0, z * 0.36), (x * 0.96, y, z * 0.96), 1.4, 1.4, 'gd'))
    # 頭上の浮く尖塔: 金の座・割れた白い石の大きな欠片・まわりの小さな欠片
    b += [
        Box('crown_seat', C, [-2.4, 31.0, -2.4], [2.4, 32.6, 2.4], 'gd'),
        Box('spire', C, [-2.8, 33.6, -2.8], [2.8, 43.0, 2.8], 'ws', rot=[0, 45, 0], pivot=[0, 38, 0],
            art={f: (crack(11, 19, k), P, '') for k, f in enumerate(('north', 'south', 'east', 'west'))}),
        Box('spire_tip', C, [-1.6, 43.6, -1.6], [1.6, 47.4, 1.6], 'ws', rot=[0, 45, 0], pivot=[0, 45, 0]),
    ]
    for i in range(4):
        a = i * 90
        r = math.radians(a)
        x, z = 5.4 * math.sin(r), -5.4 * math.cos(r)
        b.append(Box(f'shard{i}', C, [x - 1.1, 33.0 + (i % 2) * 2.0, z - 1.1], [x + 1.1, 38.0 + (i % 2) * 2.0, z + 1.1], 'ws',
                     rot=[(-14 if i % 2 else 14) if i in (0, 2) else 0, a, 0 if i in (0, 2) else (14 if i == 1 else -14)],
                     pivot=[x, 35.0, z], art={f: (crack(4, 10, i + k), P, '') for k, f in enumerate(('north', 'south', 'east', 'west'))}))
    # 目玉: 角を落とした塊（3 つの箱を十字に重ねる）。前の面に虹彩
    E = 'eye'
    b += [
        Box('ball', E, [-6.4, 16.0, -7.0], [6.4, 28.0, 5.6], 'ey', art={'north': (iris(26, 24), P, 'iIJW')}),
        Box('ball_w', E, [-7.0, 18.0, -6.4], [7.0, 26.0, 5.0], 'ey'),
        Box('ball_h', E, [-4.4, 15.2, -6.4], [4.4, 28.8, 5.0], 'ey'),
        Box('brow', E, [-5.6, 27.0, -7.6], [5.6, 28.6, -5.0], 'gd'),
        Box('lower_lid', E, [-4.8, 15.0, -7.4], [4.8, 16.4, -5.0], 'gd'),
    ]
    # 瞼の殻（shutter_l は -X の側。後ろへ回り込む白い石の板と金の縁）
    L = 'shutter_l'
    lid = [
        Box('lid_side_l', L, [-8.6, 16.8, -3.6], [-7.6, 27.2, 4.2], 'ws',
            art={'west': (['G' * 16] + ['S' + 's' * 15] * 18 + ['G' * 16] + ['g' * 16], P, '')}),
        Box('lid_corner_l', L, [-7.2, 16.8, 3.2], [-6.2, 27.2, 8.6], 'ws', rot=[0, 45, 0], pivot=[-6.7, 22, 5.9]),
        Box('lid_back_l', L, [-4.6, 16.8, 7.6], [0.2, 27.2, 8.6], 'ws'),
        Box('lid_lip_l', L, [-9.2, 17.6, -4.2], [-7.0, 26.4, -3.2], 'gd'),
    ]
    for x in lid:
        b.append(x)
        b.append(mirror(x, x.name[:-2] + '_r', 'shutter_r'))
    return b


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    r = build(model(), MATS, BONES, out / 'tower_eye_F.geo.json', out / 'tower_eye_F.png', 2,
              'geometry.tower_eye_lowpoly', glow_png=out / 'tower_eye_glow.png')
    print(r)
