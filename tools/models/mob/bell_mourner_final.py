# -*- coding: utf-8 -*-
"""鐘の亡者（bell_mourner）の箱の模型のラフ（12/02、手順 1 の組 other01）。
  python -I tools/models/mob/bell_mourner_final.py <出力フォルダ>
鐘の島の雲の敵。前の都の人の抜け殻で、割れた鐘を抱えて歩く。鐘を頭上へ振り上げて鳴らすと、まわりの鐘雲がほどける（doc 50 の 4.2.1・BellMourner）。
前は -Z、1 単位 = 2 画素。骨は今の geo のまま。
形: やせて背の高い人の形（体の比率は人のまま）。胴を前へ傾けた猫背・頭を前へ突き出し、先が後ろへ垂れる尖った頭巾と、背へ長く垂れる喪の帳・
    頭巾の奥に白い面（目は暗い穴、頬に涙の筋）・細く長い腕で腹の前に大きな割れた鐘を抱く・裾の破れた長い衣・骨ばった素足。
色: 衣は色の抜けた鈍い灰紫（喪服）/ 面と手足は骨の白 / 鐘は古い真鍮（緑青の垂れ）/ 光る所は鐘の割れ目だけ（青緑。鳴らすと鐘雲を消す力の出どころ）。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror, build, seg  # noqa: E402
from ash_kit import draw as _draw, check, ramp, rod_x  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/bell_mourner_lowpoly.geo.json'

MATS = {
    'sh': {'ramp': ramp('#1c1c24', '#8c8a9c'), 'pat': 'cloth', 'noise': 0.4},   # 喪の衣
    'bn': {'ramp': ramp('#6a665c', '#f0ece0'), 'pat': 'plain', 'noise': 0.3},   # 面・手足の骨の白
    'bz': {'ramp': ramp('#3a2810', '#e8c880'), 'pat': 'metal', 'noise': 0.4},   # 古い真鍮の鐘
    'in': {'ramp': ramp('#050608', '#1c2024'), 'pat': 'plain', 'noise': 0.1},   # 鐘の中・頭巾の奥の闇
    'shc': {'ramp': ['#000000'] * 8, 'pat': 'clear'},                           # 透ける布の板（裾・帳）
}

P = {
    'k': '#08080c', 'd': '#262630', 's': '#55546a', 'S': '#8c8a9c', 'w': '#f0ece0', 'W': '#b4ae9e', 'x': '#4a463e',
    'b': '#7a5a2a', 'B': '#f4dca0', 'v': '#4a7a64', 'c': '#7ff0d0', 'C': '#e8fff8', 'n': '#2a1c0c',
}


def draw(b, face, fn, pal=P, glow=''):
    return _draw(b, face, fn, pal, glow)


def rag(fill='s', edge='d', seed=0):
    """破れた裾の布（透ける板）: 下の縁がぎざぎざ"""
    def fn(x, y, w, h):
        cut = (3, 0, 5, 2, 0, 6, 1, 4, 0, 5, 2, 7)[(x // 2 + seed) % 12]
        if y >= h - cut:
            return ' '
        if y == h - cut - 1:
            return edge
        if y == 0:
            return 'S'
        return edge if x % 6 == 0 else fill
    return fn


def mourner():
    b = []
    # ---- 胴: 前へ傾けた猫背。肩の上に喪の肩掛け ----
    lean = dict(rot=[14, 0, 0], pivot=[0, 13, 0])
    torso = Box('torso', 'body', [-3.0, 12.6, -1.8], [3.0, 24.0, 1.8], 'sh', **lean)
    draw(torso, 'north', lambda x, y, w, h: 'S' if y == 0 else 'd' if x in (w // 2 - 1, w // 2) and y > 4 else '.')
    draw(torso, 'south', lambda x, y, w, h: 'w' if x in (w // 2 - 1, w // 2) and y % 3 == 1 and y < h - 6 else '.')  # 衣を透ける背骨
    mantle = Box('mantle', 'body', [-3.8, 20.6, -2.4], [3.8, 24.4, 2.6], 'sh', **lean)
    for f in ('north', 'south', 'east', 'west'):
        draw(mantle, f, lambda x, y, w, h: 'S' if y == 0 else 'd' if y >= h - 2 and x % 3 == 0 else '.')
    hump = Box('hump', 'body', [-2.6, 21.0, 1.6], [2.6, 25.2, 3.6], 'sh', **lean)
    sash = Box('sash', 'body', [-3.2, 13.0, -2.0], [3.2, 14.4, 2.0], 'sh', **lean)
    draw(sash, 'north', lambda x, y, w, h: 'k' if x % 4 == 0 else 'd')
    b += [torso, mantle, hump, sash]
    # 裾の長い衣（前・後・左右の透ける板。脚の動きを隠さないよう脚の外側に）
    b.append(Box('skirt_f', 'body', [-3.4, 3.0, -2.2], [3.4, 13.4, -2.2], 'shc', rim=False, rot=[-8, 0, 0], pivot=[0, 13.4, -2.2]))
    b.append(Box('skirt_b', 'body', [-3.4, 2.0, 2.2], [3.4, 13.4, 2.2], 'shc', rim=False, rot=[8, 0, 0], pivot=[0, 13.4, 2.2]))
    b.append(Box('skirt_l', 'body', [-3.4, 3.4, -2.2], [-3.4, 13.4, 2.2], 'shc', rim=False, rot=[0, 0, 8], pivot=[-3.4, 13.4, 0]))
    b.append(Box('skirt_r', 'body', [3.4, 3.4, -2.2], [3.4, 13.4, 2.2], 'shc', rim=False, rot=[0, 0, -8], pivot=[3.4, 13.4, 0]))
    for i, n in enumerate(('skirt_f', 'skirt_b', 'skirt_l', 'skirt_r')):
        x = b[-4 + i]
        fs = ('north', 'south') if n in ('skirt_f', 'skirt_b') else ('east', 'west')
        w = int(round((x.to[0] - x.frm[0] if n in ('skirt_f', 'skirt_b') else x.to[2] - x.frm[2]) * 2))
        h = int(round((x.to[1] - x.frm[1]) * 2))
        lines = [''.join(rag('S', 's', seed=i * 3)(xx, yy, w, h) for xx in range(w)) for yy in range(h)]
        for f in fs:
            x.art[f] = (lines, P, '')

    # ---- 頭: 前へ突き出た尖った頭巾・奥の白い面・後ろへ垂れる頭巾の先と喪の帳 ----
    hood = Box('hood', 'head', [-2.9, 24.4, -5.6], [2.9, 30.0, 0.6], 'sh')

    def hood_front(x, y, w, h):
        # 頭巾の口: 縁の明るい線と奥の闇
        if 2 <= x <= w - 3 and 2 <= y <= h - 2:
            return 'k'
        if (x in (1, w - 2) and y >= 1) or y == 1:
            return 'S'
        return '.'
    draw(hood, 'north', hood_front)
    for f in ('east', 'west'):
        draw(hood, f, lambda x, y, w, h: 'S' if x == 0 and f == 'west' or x == w - 1 and f == 'east' else 'd' if y % 4 == 3 and x > 3 else '.')
    upper = Box('hood_upper', 'head', [-2.2, 29.6, -4.6], [2.2, 31.2, 0.4], 'sh')
    brim = Box('hood_brim', 'head', [-3.1, 28.8, -6.6], [3.1, 30.0, -5.2], 'sh')
    draw(brim, 'north', lambda x, y, w, h: 'S' if y == 0 else 'd' if y == h - 1 else '.')
    peak = rod_x('hood_peak', 'head', [0, 30.4, -0.6], [0, 31.8, 4.0], 2.6, 2.2, 'sh')
    tip = rod_x('hood_tip', 'head', [0, 31.4, 3.4], [0, 27.0, 6.2], 1.8, 1.6, 'sh')
    mask = Box('mask', 'head', [-1.6, 25.2, -5.85], [1.6, 28.8, -5.55], 'bn')

    def mask_n(x, y, w, h):
        # 暗い目の穴・頬に涙の筋・口の縦の割れ
        if y in (2, 3) and x in (1, 2, w - 3, w - 2):
            return 'k'
        if y >= 4 and x in (1, w - 2) and y < h - 1:
            return 'x'
        if y >= h - 3 and x == w // 2:
            return 'x'
        if y == 0:
            return 'W'
        return '.'
    draw(mask, 'north', mask_n)
    veil = Box('veil', 'head', [-2.6, 15.0, 1.2], [2.6, 27.0, 1.2], 'shc', rim=False, rot=[-10, 0, 0], pivot=[0, 27, 1.2])
    vl = [''.join(rag('d', 'k', 5)(xx, yy, 10, 24) for xx in range(10)) for yy in range(24)]
    veil.art = {'north': (vl, P, ''), 'south': (vl, P, '')}
    b += [hood, upper, brim, peak, tip, mask, veil]

    # ---- 腕（左。右は鏡）: 細く長い。肩から肘は外へ下り、前腕は鐘の脇へ。袖は広く破れる ----
    sh, el, hd = [-3.4, 23.0, 0.0], [-4.6, 17.6, -1.6], [-4.2, 16.2, -5.6]
    arm = [
        seg('upper_l', 'arm_l', sh, el, 2.6, 2.6, 'sh'),
        seg('fore_l', 'arm_l', el, hd, 1.6, 1.6, 'bn'),
        Box('hand_l', 'arm_l', [hd[0] - 0.4, hd[1] - 2.0, hd[2] - 1.4], [hd[0] + 1.0, hd[1] + 0.6, hd[2] + 1.2], 'bn'),
        Box('cuff_l', 'arm_l', [el[0] - 1.6, el[1] - 2.4, el[2] - 1.6], [el[0] + 1.6, el[1] + 0.8, el[2] + 1.6], 'sh'),
    ]
    draw(arm[2], 'east', lambda x, y, w, h: 'x' if x % 2 == 1 and y >= h - 2 else '.')
    draw(arm[2], 'west', lambda x, y, w, h: 'x' if x % 2 == 1 and y >= h - 2 else '.')
    sleeve = Box('sleeve_l', 'arm_l', [el[0] - 1.6, el[1] - 4.0, el[2] - 1.6], [el[0] + 1.6, el[1] - 2.4, el[2] - 1.6], 'shc', rim=False)
    sleeve.art = {f: ([''.join(rag('s', 'd', 2)(xx, yy, 6, 3) for xx in range(6)) for yy in range(3)], P, '') for f in ('north', 'south')}
    arm.append(sleeve)
    for x in arm:
        b += [x, mirror(x, x.name[:-2] + '_r', 'arm_r')]

    # ---- 脚: 細い脚に巻いた布と骨の素足 ----
    leg = Box('leg_l', 'leg_l', [-2.6, 1.0, -1.1], [-0.3, 12.4, 1.1], 'sh')
    for f in ('north', 'south', 'east', 'west'):
        draw(leg, f, lambda x, y, w, h: 'd' if (y + x // 2) % 5 == 0 else '.')
    foot = Box('foot_l', 'leg_l', [-2.7, 0.0, -2.8], [-0.2, 1.4, 1.1], 'bn')
    draw(foot, 'north', lambda x, y, w, h: 'x' if x % 2 == 1 and y >= 1 else '.')
    for x in (leg, foot):
        b += [x, mirror(x, x.name[:-2] + '_r', 'leg_r')]

    # ---- 割れた鐘（腹の前に抱く）: 口が下。前と後ろに大きな割れ目（光る）、口の縁の欠け ----
    cz = -5.6

    def crack(x, y, w, h):
        # 上から下へ折れて走る割れ目。左右に枝
        path = {0: 3, 1: 3, 2: 4, 3: 4, 4: 5, 5: 5, 6: 4, 7: 4, 8: 3, 9: 3}
        cx = path.get(y * 10 // h, 3) + w // 2 - 4
        if x == cx:
            return 'c'
        if x == cx + 1 and y % 4 == 1:
            return 'C'
        if y == h // 2 and cx + 1 <= x <= cx + 3:
            return 'c'
        if x == cx - 1 and y % 3 == 0:
            return 'n'
        if x % 5 == 1 and y > h // 2 and y % 4 != 0:
            return 'v'
        return '.'
    body = Box('bell_body', 'bell', [-3.6, 14.0, cz - 3.6], [3.6, 19.2, cz + 3.6], 'bz')
    for f in ('north', 'south'):
        draw(body, f, crack, glow='cC')
    for f in ('east', 'west'):
        draw(body, f, lambda x, y, w, h: 'v' if x % 5 == 1 and y > h // 2 and y % 4 != 0 else 'B' if y == 0 else '.')
    shoulder = Box('bell_shoulder', 'bell', [-3.0, 19.0, cz - 3.0], [3.0, 20.6, cz + 3.0], 'bz')
    crown = Box('bell_crown', 'bell', [-2.2, 20.4, cz - 2.2], [2.2, 21.4, cz + 2.2], 'bz')
    loop = Box('bell_loop', 'bell', [-0.8, 21.2, cz - 0.4], [0.8, 22.8, cz + 0.4], 'bz')
    draw(loop, 'north', lambda x, y, w, h: 'k' if x in (1, 2) and 1 <= y <= h - 1 else '.')
    draw(loop, 'south', lambda x, y, w, h: 'k' if x in (1, 2) and 1 <= y <= h - 1 else '.')
    R, T = 4.3, 0.8
    lips = [Box('lip_f', 'bell', [-R, 13.0, cz - R], [R, 14.4, cz - R + T], 'bz'),
            Box('lip_b', 'bell', [-R, 13.0, cz + R - T], [R, 14.4, cz + R], 'bz'),
            Box('lip_e', 'bell', [R - T, 13.0, cz - R + T], [R, 14.4, cz + R - T], 'bz'),
            Box('lip_w', 'bell', [-R, 13.0, cz - R + T], [-R + T, 14.4, cz + R - T], 'bz')]
    # 縁の欠け（前と後ろの同じ所）: 割れ目の下の 2 画素を闇に
    for x in lips[:2]:
        for f in ('north', 'south'):
            draw(x, f, lambda x_, y, w, h: 'k' if w // 2 - 1 <= x_ <= w // 2 + 1 and y >= 1 else 'c' if x_ == w // 2 - 2 and y >= 1 else 'B' if y == 0 else '.',
                 glow='c')
    inner = Box('bell_inner', 'bell', [-R + T, 13.4, cz - R + T], [R - T, 14.0, cz + R - T], 'in')
    b += [body, shoulder, crown, loop, inner] + lips
    return b


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    m = mourner()
    check(m, MATS)
    r = build(m, MATS, BONES, out / 'bell_mourner_F.geo.json', out / 'bell_mourner_F.png', 2,
              'geometry.bell_mourner_lowpoly', glow_png=out / 'bell_mourner_glow.png')
    print(r)
