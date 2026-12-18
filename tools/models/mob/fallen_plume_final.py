# -*- coding: utf-8 -*-
"""落ち羽（fallen_plume）の箱の模型（12/02、手順 1 のラフ）。
  python -I tools/models/mob/fallen_plume_final.py <出力フォルダ>
約束の島（雲海の終わり。doc 50 の 4.2.4、`story/finale/mob/FallenPlume`）の敵。巡礼者の翼から抜け落ちた白い大きな羽が宙に浮き、
  横に倒れて（骨 body を X に 75 度）地面の光の筋に沿って羽根の矢を撃つ。まわりを小さな羽根の矢 3 本（骨 quills）が回る。
形: 長さ約 2.7 ブロックの 1 枚の羽を縦に立てる。根の羽柄は下へ鋭く尖り、金の輪 2 つ。軸のすぐ上にふわふわの綿毛。
  羽弁は左右で幅が違う（右が広い・左が狭い。本物の風切羽）。羽弁は段ごとに上外へ流れ、中ほどに 1 か所の割れ目。先は細く丸い。
  小さな羽根の矢は金の軸を下へ向け、矢羽は十字の板（どの向きからも見える）。
色: 羽は白（羽枝の斜めの線を冷たい灰で）/ 縁はうすい青灰の影 / 軸と輪は金（暗い金の縁）。
光る所: 金の軸の芯の一筋（朝の光が通う）。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, build, seg, face_wh  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/fallen_plume_lowpoly.geo.json'
PPU = 2

MATS = {
    'wh': {'ramp': ['#8a93a3', '#9ea7b6', '#b2bac7', '#c5ccd7', '#d6dce4', '#e5e9ef', '#f1f3f7', '#fbfcfd'], 'pat': 'plain', 'noise': 0.2},
    'gd': {'ramp': ['#5e4214', '#77551a', '#916a22', '#aa802c', '#c29838', '#d7b04a', '#e8c762', '#f5dc84'], 'pat': 'metal', 'noise': 0.2},
    'hn': {'ramp': ['#6e5a34', '#82703f', '#97854c', '#ab9a5b', '#beae6c', '#cfc07f', '#ddd093', '#e9dea8'], 'pat': 'plain', 'noise': 0.2},
    'cl': {'ramp': ['#000000'] * 8, 'pat': 'clear'},
}

P = {
    'w': '#fbfcfd', 'W': '#e5e9ef', 'g': '#b2bac7', 'G': '#8a93a3', 's': '#c5ccd7',
    'y': '#f5dc84', 'Y': '#fff6d0', 'o': '#916a22', 'O': '#5e4214',
}


def paint(b, faces, fn, glow=''):
    dims = dict(zip(('north', 'south', 'east', 'west', 'up', 'down'), face_wh(b, PPU)))
    for f in faces:
        w, h = dims[f]
        b.art[f] = ([''.join(fn(x, y, w, h, f) for x in range(w)) for y in range(h)], P, glow)
    return b


def barbs(side):
    """羽弁の面: 軸から外へ上がる斜めの羽枝の線。外の縁は影の灰、軸に近い縁は明るい"""
    def fn(x, y, w, h, f):
        # 面の左右は north と south で逆になる。外側（軸から遠い）を out で数える
        flip = (f == 'south') != (side > 0)
        out = (w - 1 - x) if flip else x
        if out <= 0:
            return 'g'
        if out >= w - 1:
            return 'W'
        if (y + (w - out) // 2) % 4 == 0:
            return 'g'
        if (y + (w - out) // 2) % 4 == 1:
            return 'w'
        return '.'
    return fn


def shaft(x, y, w, h, f):
    """金の軸: 真ん中の一筋が光る"""
    if x == w // 2:
        return 'Y'
    if x in (0, w - 1):
        return 'o'
    return '.'


def ring(x, y, w, h, f):
    return 'y' if y == 0 else ('O' if y == h - 1 else '.')


def feather():
    sides = ('north', 'south', 'east', 'west')
    b = [
        # 羽柄（根）: 下へ鋭く尖る。金の輪 2 つ
        seg('calamus', 'body', (0, 15.0, 0), (0, 6.0, 0), 1.8, 1.8, 'hn'),
        seg('calamus_tip', 'body', (0, 6.6, 0), (0, 1.8, 0), 1.0, 1.0, 'gd'),
        paint(Box('ring1', 'body', [-1.4, 11.6, -1.4], [1.4, 12.8, 1.4], 'gd'), sides, ring),
        paint(Box('ring2', 'body', [-1.2, 8.2, -1.2], [1.2, 9.2, 1.2], 'gd'), sides, ring),
        # 軸: 先へ少しずつ反る 3 本（光る芯の一筋）
        paint(Box('rachis1', 'body', [-0.8, 14.5, -0.8], [0.8, 27.0, 0.8], 'gd'), sides, shaft, 'Y'),
        paint(Box('rachis2', 'body', [-0.7, 26.5, -0.7], [0.7, 38.0, 0.7], 'gd'), sides, shaft, 'Y'),
        paint(Box('rachis3', 'body', [-0.5, 37.6, -0.5], [0.5, 45.0, 0.5], 'gd'), sides, shaft, 'Y'),
        # 綿毛（根の上のふわふわ。十字の板で四方から見える）
    ]
    for i, (dx, rz) in enumerate(((-1, 28), (1, -28), (-0.5, 50), (0.5, -50))):
        b.append(Box(f'down{i}', 'body', [dx - 0.5, 13.4, -1.2], [dx + 0.5, 17.0, 1.2], 'wh',
                     rot=[0, 45 * i, rz], pivot=[dx, 14.0, 0]))
    # 羽弁: 右（+X）が広い。段ごとに (下の高さ, 上の高さ, 幅, 傾き)
    right = ((15.0, 21.0, 3.2, -10), (20.5, 27.5, 5.2, -14), (27.0, 33.0, 5.8, -14), (33.8, 40.0, 4.6, -10), (39.6, 45.4, 2.6, -5))
    left = ((16.0, 22.5, 2.2, 10), (22.0, 29.0, 3.4, 13), (29.8, 35.5, 3.8, 12), (35.0, 41.0, 3.0, 9), (40.5, 45.0, 1.8, 5))
    for side, rows, tag in ((1, right, 'r'), (-1, left, 'l')):
        for i, (y0, y1, wd, rz) in enumerate(rows):
            x0 = side * 0.4
            frm = [x0, y0, -0.35] if side > 0 else [x0 - wd, y0, -0.35]
            to = [x0 + wd, y1, 0.35] if side > 0 else [x0, y1, 0.35]
            b.append(paint(Box(f'vane_{tag}{i}', 'body', frm, to, 'wh', rot=[0, 0, rz], pivot=[x0, y0, 0]),
                           ('north', 'south'), barbs(side)))
    return b


FLETCH = [
    '.ww.',
    'wWWw',
    'wWWw',
    'wsWw',
    'wssw',
    '.ss.',
]


def quills():
    b = []
    for i, (x, z, y) in enumerate(((7.0, 0.0, 24.0), (-3.5, 6.1, 20.0), (-3.5, -6.1, 22.0))):
        b.append(seg(f'q{i}_shaft', 'quills', (x, y + 6.0, z), (x, y - 3.0, z), 0.8, 0.8, 'gd'))
        b.append(seg(f'q{i}_tip', 'quills', (x, y - 2.6, z), (x, y - 5.0, z), 0.5, 0.5, 'gd'))
        for sd, ry in (('a', 0), ('b', 90)):
            b.append(Box(f'q{i}_f{sd}', 'quills', [x, y + 1.0, z - 1.3], [x, y + 6.5, z + 1.3], 'cl', rim=False,
                         rot=[0, ry, 0], pivot=[x, y, z],
                         art={'east': (FLETCH, P, ''), 'west': (FLETCH, P, '')}))
    return b


def model():
    return feather() + quills()


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    r = build(model(), MATS, BONES, out / 'fallen_plume_F.geo.json', out / 'fallen_plume_F.png', PPU,
              'geometry.fallen_plume_lowpoly', glow_png=out / 'fallen_plume_glow.png')
    print(r)
