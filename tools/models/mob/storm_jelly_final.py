# -*- coding: utf-8 -*-
"""雷雲くらげ（storm_jelly）の箱の模型（12/02、手順 1 の設計ファイル）。
  python -I tools/models/mob/storm_jelly_final.py <出力フォルダ>
嵐の高地の漂う敵。地面から浮いた傘が人へ寄り、近いと縮んで光を強め（予告 1.2 秒）、まわりへ放電する（doc 44・StormJelly）。
骨は今の geo のまま（bell の下に core と触手 t0〜t5。傘の支点は y40 = 2.5 ブロック）。前は -Z、1 単位 = 2 画素。
形: 横に広い雷雲の傘（平たい土台の上に大小のこぶを不揃いに重ねる。洞の水母の縦長の兜形と影で分ける）・
傘の下に吊られた光る芯・縁から垂れるちぎれ雲の房・芯のまわりから床近くまで垂れる 6 本の稲妻の糸（長短を交互に）。
色: 雲は暗い青灰（下ほど暗く、こぶの上は明るい灰白）/ 傘の裏は濃紺 / 糸の根は淡い灰青。
光る所は芯と、そこから流れる糸の稲妻の線（淡い黄白。雲の青灰と離す）。
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, build, face_wh, FACES  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/storm_jelly_lowpoly.geo.json'
PPU = 2

MATS = {
    'cd': {'ramp': ['#2c3244', '#384052', '#454e62', '#535d72', '#626c82', '#737e93', '#8791a6', '#9ea8ba'], 'pat': 'plain', 'noise': 0.3, 'grad': 1.6},
    'cu': {'ramp': ['#4a5468', '#5a6479', '#6c768c', '#7e889d', '#9099ad', '#a3acbe', '#b8c0cf', '#cdd3df'], 'pat': 'plain', 'noise': 0.3, 'grad': 1.4},
    'cw': {'ramp': ['#66708a', '#7a849c', '#8e98ae', '#a3acc0', '#b8c0d0', '#cbd2de', '#dde2eb', '#eef1f6'], 'pat': 'plain', 'noise': 0.3, 'grad': 1.4},
    'un': {'ramp': ['#151a28', '#1b2132', '#22293c', '#2a3246', '#323b50', '#3b455a', '#454f64', '#50596e'], 'pat': 'plain', 'noise': 0.3},
    'th': {'ramp': ['#5c6a86', '#6c7a96', '#7d8ba6', '#8f9cb5', '#a2aec4', '#b5c0d2', '#c8d1df', '#dbe2ec'], 'pat': 'plain', 'noise': 0.3},
    'co': {'ramp': ['#c9a640', '#d8b850', '#e6c862', '#f0d676', '#f6e28c', '#fbeca6', '#fff4c2', '#fffbe2'], 'pat': 'plain', 'noise': 0.3, 'glow': True},
    'cl': {'ramp': ['#000000'] * 8, 'pat': 'clear'},
}

P = {
    'd': '#2a3246', 'D': '#1b2132', 'c': '#535d72', 'C': '#6c768c', 'g': '#8791a6', 'G': '#b8c0cf', 'w': '#dbe2ec',
    'z': '#f6e28c', 'Z': '#fffbe2', 'y': '#e0c060',
}


def fit(lines, w, h):
    H0, W0 = len(lines), max(len(ln) for ln in lines)
    lines = [ln.ljust(W0, '.') for ln in lines]
    return [''.join(lines[int(y * H0 / h)][int(x * W0 / w)] for x in range(w)) for y in range(h)]


def A(b, f, lines, glow='', pal=P):
    w, h = dict(zip(FACES, face_wh(b, PPU)))[f]
    if len(lines) != h or len(lines[0]) != w:
        lines = fit(lines, w, h)
    b.art[f] = (lines, pal, glow)
    return b


def both(b, lines, faces=('east', 'west'), glow=''):
    A(b, faces[0], lines, glow)
    A(b, faces[1], [ln[::-1] for ln in lines], glow)
    return b


# こぶの下の縁の渦（脇の面の下 3 行に繰り返す）
SCALLOP = ['..cc....', '.cDDc..c', 'cDddDccD']


def lump(name, frm, to, mat='cu'):
    bx = Box(name, 'bell', frm, to, mat)
    bx.tiles.append((('north', 'south', 'east', 'west'), SCALLOP, P, '', -3))
    return bx


def thread_art(h, seed):
    """稲妻の糸（幅 8、上が根）。光る 1 画素の線が斜めに折れながら下り、折れ目に小さな枝。先は途切れる"""
    rows = []
    for y in range(h):
        t = (y + seed) % 10
        x = 2 + (t if t < 5 else 10 - t) * 0.8
        if y > h - 5 and (y + seed) % 2:
            rows.append('........')
            continue
        r = ''
        for i in range(8):
            if abs(i - x) < 0.5:
                r += 'Z'
            elif t in (0, 5) and abs(i - x) < 1.6:
                r += 'z'
            elif abs(i - x) < 1.2 and y < 6:
                r += 'w'
            else:
                r += '.'
        rows.append(r)
    return rows


TS = -1  # 糸を外へ開く Z の向き（下見で確かめる）
TATTER = ['GgGGgGGgGgGG', 'gCgCggCgCgCg', 'CC.C.cC.CC.C', 'c..c..c..c.c', '...c.....c..']


def jelly():
    b = []
    # 傘の土台: 十字に重ねた平たい箱（角を落とす）と、裏の濃紺
    b.append(lump('base_a', [-8.4, 36.6, -6.2], [8.4, 40.8, 6.2], 'cd'))
    b.append(lump('base_b', [-6.2, 36.6, -8.4], [6.2, 40.8, 8.4], 'cd'))
    b.append(Box('under', 'bell', [-7.0, 36.2, -7.0], [7.0, 36.8, 7.0], 'un'))
    # こぶ: 大きな真ん中の峰と、不揃いな大小のこぶ
    b.append(lump('dome', [-5.2, 39.6, -5.0], [5.0, 46.4, 5.2]))
    b.append(lump('lump_w', [-10.2, 38.2, -3.4], [-3.6, 44.0, 3.6]))
    b.append(lump('lump_e', [3.0, 38.6, -5.0], [9.6, 45.0, 1.4], 'cw'))
    b.append(lump('lump_s', [-3.4, 38.4, 3.0], [4.2, 43.4, 9.6]))
    b.append(lump('lump_n', [-4.6, 39.8, -9.8], [1.8, 44.6, -3.6]))
    b.append(lump('lump_se', [2.6, 38.8, 2.4], [8.6, 42.8, 8.0]))
    b.append(lump('lump_nw', [-8.6, 38.6, -8.0], [-3.2, 42.0, -2.8]))
    b.append(lump('top_a', [-1.6, 45.6, -2.4], [3.8, 50.0, 2.8], 'cw'))
    b.append(lump('top_b', [-4.6, 44.8, -1.0], [-0.6, 47.8, 3.4], 'cw'))
    # 縁から垂れるちぎれ雲の房（板を傘の縁に 6 枚。左右・前後の両方）
    for i in range(6):
        a = math.radians(30 + 60 * i)
        x, z = 7.4 * math.sin(a), -7.4 * math.cos(a)
        p = Box(f'tatter{i}', 'bell', [x - 3.0, 34.2, z], [x + 3.0, 37.4, z], 'cl', rim=False,
                rot=[0, -(30 + 60 * i), 0], pivot=[x, 36.0, z])
        b.append(both(p, TATTER, ('north', 'south')))
    # 芯（骨 core）: 吊られた光る塊と、十字の光の板
    b.append(Box('core_in', 'core', [-2.8, 32.4, -2.8], [2.8, 37.6, 2.8], 'co'))
    b.append(Box('core_cap', 'core', [-3.0, 37.4, -3.0], [3.0, 38.4, 3.0], 'un'))
    # 触手 t0〜t5: 根の短い角材（傘へ沈める）+ 十字の稲妻の板。長短を交互に
    for i in range(6):
        bone = f't{i}'
        px, pz = 3.2 * math.cos(math.radians(30 + 60 * i)), 3.2 * math.sin(math.radians(30 + 60 * i))  # t0 = (2.77, 1.6)
        bot = 8.0 if i % 2 == 0 else 16.0
        b.append(Box(f'root{i}', bone, [px - 0.6, 30.0, pz - 0.6], [px + 0.6, 37.2, pz + 0.6], 'th'))
        h = int(round((31.0 - bot) * PPU))
        art = thread_art(h, i * 3)
        ca, sa = px / 3.2, pz / 3.2
        tilt = dict(rot=[10 * sa, 0, 10 * ca * TS], pivot=[px, 31.0, pz])
        pa = Box(f'thr{i}a', bone, [px - 2.0, bot, pz], [px + 2.0, 31.0, pz], 'cl', rim=False, **tilt)
        pb = Box(f'thr{i}b', bone, [px, bot, pz - 2.0], [px, 31.0, pz + 2.0], 'cl', rim=False, **tilt)
        b.append(both(pa, art, ('north', 'south'), 'zZ'))
        b.append(both(pb, art, ('east', 'west'), 'zZ'))
    return b


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    r = build(jelly(), MATS, BONES, out / 'storm_jelly_F.geo.json', out / 'storm_jelly_F.png', PPU,
              'geometry.storm_jelly_lowpoly', glow_png=out / 'storm_jelly_glow.png')
    print(r)
