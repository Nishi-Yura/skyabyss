# -*- coding: utf-8 -*-
"""名のない形（nameless_shape）の箱のラフ（12/02、手順 1 の組 moon03）。
  python -I tools/models/mob/nameless_shape_final.py <出力フォルダ>
深み（doc 36 の 4.1 A 折れた殻）の敵。宙に浮いて人との距離を保ち、狙いの線を見せてから欠片を撃つ。前は -Z。骨は今の geo のまま。
形: 中身の抜けた卵形の殻が上で折れ、折れた上の蓋は椀から離れて浮き、前（-Z）へ口を開くように傾く（骨 core）。口の奥に光る核。
殻の縁は不揃いに欠けた歯（骨 shard）。殻の下から黒い膜が千切れて垂れ（骨 cloth・hem）、まわりを殻の欠片が大小ふぞろいに回る（骨 ring）。
色: 殻は古い骨の灰白（黒い割れ線と明るい縁）/ 膜は深みの青黒 / 光る所は殻の中の核だけ（冷たい藤色）。
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, build  # noqa: E402
from ash_kit import draw, check  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/nameless_shape_lowpoly.geo.json'

MATS = {
    'sh': {'ramp': ['#4a4842', '#5e5b53', '#737066', '#88847a', '#9c988c', '#b0ab9e', '#c3bfb1', '#d6d2c4'], 'pat': 'plain', 'noise': 0.4},
    'in': {'ramp': ['#06050a', '#0a0910', '#100e18', '#171422', '#1f1b2d', '#282339', '#332d47', '#403857'], 'pat': 'plain', 'noise': 0.2},
    'mb': {'ramp': ['#05070b', '#090c12', '#0e121a', '#141a24', '#1b222f', '#232c3b', '#2d3849', '#3a4659'], 'pat': 'plain', 'noise': 0.3},
    'co': {'ramp': ['#5a3c7a', '#704895', '#8656ad', '#9c6cc4', '#b388d8', '#c9a6e8', '#ddc4f4', '#f0e4ff'], 'pat': 'plain', 'noise': 0.4, 'glow': True, 'bias': 1.5},
    'cl': {'ramp': ['#000000'] * 8, 'pat': 'clear'},
}
P = {
    'k': '#14120f', 'K': '#2a2722', 'p': '#e4e0d2', 's': '#88847a',
    'v': '#b388d8', 'V': '#f0e4ff', 'i': '#100e18', 'I': '#282339',
    'm': '#0e121a', 'M': '#232c3b', 'e': '#3a4659',
}


def crack(seed):
    """殻の面の割れ線: 上の縁から下へ 1 本のジグザグ（黒）と、その右の明るい縁"""
    def fn(x, y, w, h):
        per = 5 + seed % 4
        if y > h - 2 - seed % 3:
            return '.'
        t = y % (per * 2)
        c = w // 2 + (seed % 3 - 1) * (w // 4) + (t if t < per else per * 2 - t) - per // 2 + (y // (per * 2)) * (1 if seed % 2 else -2)
        if x == c:
            return 'k'
        if x == c + 1:
            return 'p'
        return '.'
    return fn


def model():
    b = []
    # ---- 殻の下の椀（core）: 卵の下半分を 3 段で丸める
    cup = Box('cup', 'core', [-4.4, 8.0, -4.4], [4.4, 12.6, 4.4], 'sh')
    for i, f in enumerate(('north', 'east', 'south', 'west')):
        draw(cup, f, crack(i), P)
    # 上の面は空洞（暗い内側）。真ん中に核が座る
    draw(cup, 'up', lambda x, y, w, h: 'p' if x in (0, w - 1) or y in (0, h - 1) else 'i' if x in (1, w - 2) or y in (1, h - 2) else 'I', P)
    b.append(cup)
    b.append(Box('cup_low', 'core', [-3.4, 6.2, -3.4], [3.4, 8.2, 3.4], 'sh'))
    b.append(Box('cup_tip', 'core', [-2.0, 5.0, -2.0], [2.0, 6.4, 2.0], 'sh'))
    # 核（光る）: 椀の口から少しのぞく
    b.append(Box('core_orb', 'core', [-2.4, 10.4, -2.4], [2.4, 14.4, 2.4], 'co'))
    b.append(Box('core_in', 'core', [-1.6, 14.2, -1.6], [1.6, 15.0, 1.6], 'co'))
    # ---- 折れて浮く上の蓋（core）: 椀から 2.6 浮かせ、後ろの縁を軸に前を上げる（口を前へ開く）
    LR = dict(rot=[-36, 0, 10], pivot=[0, 15.2, 4.6])
    lid = Box('lid', 'core', [-4.4, 15.2, -4.4], [4.4, 18.0, 4.4], 'sh', **LR)
    for i, f in enumerate(('north', 'south', 'west', 'east')):
        draw(lid, f, crack(i + 4), P)
    draw(lid, 'down', lambda x, y, w, h: 'p' if x in (0, w - 1) or y in (0, h - 1) else 'i', P)
    b.append(lid)
    lid_top = Box('lid_top', 'core', [-3.4, 17.8, -3.4], [3.4, 19.6, 3.4], 'sh', **LR)
    b.append(lid_top)
    b.append(Box('lid_crown', 'core', [-1.8, 19.4, -1.8], [1.8, 20.6, 1.8], 'sh', **LR))
    # ---- 椀の口の欠けた歯（shard）: 高さふぞろい、少し外へ反る
    teeth = [(-2.6, -3.9, 2.6, 8), (3.9, 1.2, 1.6, 0), (0.8, 3.9, 2.0, -8), (-3.9, 2.4, 1.2, 0)]
    for i, (x, z, h, tilt) in enumerate(teeth):
        side_x = abs(x) > 3.5
        rx = 0 if side_x else (-14 if z < 0 else 14)
        rz = (14 if x < 0 else -14) if side_x else tilt
        t = Box(f'tooth{i}', 'shard', [x - 0.8, 12.0, z - 0.5] if not side_x else [x - 0.5, 12.0, z - 0.8],
                [x + 0.8, 12.6 + h, z + 0.5] if not side_x else [x + 0.5, 12.6 + h, z + 0.8], 'sh',
                rot=[rx, 0, rz], pivot=[x, 12.0, z])
        b.append(t)
    # ---- 垂れる膜（cloth）: 十字の透ける板。千切れた裾
    def tatter(seed, glowless=True):
        def fn(x, y, w, h):
            ln = h - 2 - int(abs(math.sin(x * 1.7 + seed)) * (h * 0.55))
            if y > ln:
                return ' '
            if y == ln:
                return 'e'
            return 'M' if (x + seed) % 4 == 0 else 'm'
        return fn
    for nm, frm, to in (('cloth_x', [-3.6, 1.0, 0], [3.6, 7.0, 0]), ('cloth_z', [0, 1.4, -3.6], [0, 7.0, 3.6])):
        c = Box(nm, 'cloth', frm, to, 'cl', rim=False)
        for f in (('north', 'south') if nm == 'cloth_x' else ('east', 'west')):
            draw(c, f, tatter(len(nm) + (0 if f in ('north', 'east') else 2)), P)
        b.append(c)
    # 裾（hem）: 斜めの板に短い千切れ
    for i, ang in enumerate((45, -45)):
        c = Box(f'hem{i}', 'hem', [-2.6, -1.2, 0], [2.6, 3.0, 0], 'cl', rim=False, rot=[0, ang, 0], pivot=[0, 1.0, 0])
        draw(c, 'north', tatter(3 + i), P)
        draw(c, 'south', tatter(5 + i), P)
        b.append(c)
    # ---- 回る殻の欠片（ring）: 半径 7〜8.5、高さと大きさをふぞろいに。どれも内側へ反る
    frags = [(0, 7.4, 14.0, 4.6, 4.0, 20), (62, 8.2, 17.4, 2.6, 2.4, -25), (118, 7.2, 11.6, 3.6, 3.0, 10),
             (176, 8.4, 15.6, 5.2, 3.4, -15), (236, 7.6, 9.6, 2.2, 2.6, 30), (298, 8.0, 12.8, 3.2, 4.4, -8)]
    for i, (deg, r, y, w, h, tilt) in enumerate(frags):
        a = math.radians(deg)
        cx, cz = r * math.sin(a), -r * math.cos(a)
        f = Box(f'frag{i}', 'ring', [cx - w / 2, y - h / 2, cz - 0.45], [cx + w / 2, y + h / 2, cz + 0.45], 'sh',
                rot=[tilt, deg, tilt * 0.5], pivot=[cx, y, cz])
        draw(f, 'north', crack(i), P)
        b.append(f)
    return b


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    m = model()
    check(m, MATS)
    r = build(m, MATS, BONES, out / 'nameless_shape_F.geo.json', out / 'nameless_shape_F.png', 2,
              'geometry.nameless_shape_lowpoly', glow_png=out / 'nameless_shape_glow.png')
    print(r)
