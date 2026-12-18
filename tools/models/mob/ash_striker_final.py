# -*- coding: utf-8 -*-
"""灰の打ち手（ash_striker）の箱の模型のラフ（12/02、手順 1・組 ember02）。
  python -I tools/models/mob/ash_striker_final.py <出力フォルダ>
終章の炉の島の雑兵。前の灰炉の鍛冶の抜け殻で、大槌を担いで振り下ろす（doc 50）。前は -Z（root の回転なし）。骨は今の geo のまま。
形: 背を丸めて肩を張った低い鍛冶。頭は革の頭巾に鉄の覗き板（横一本の暗い溝）、膝まで垂れる厚い革の前掛け、
右肩だけ厚い鉄の肩当て・左の前腕は鎖巻き（左右で違う）、右手に柄の長い大槌（頭は金床の形の鉄塊）を立てて担ぐ。
色: 体は焼けた灰の布 / 前掛けと頭巾は焦げた革 / 鉄は青みの黒 / 青銅の箍と鋲 / 柄は煤けた木。
光る所は大槌の打ち面（前と後ろ）だけ。熱の継ぎ目が溶けて走る。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror, build, darken  # noqa: E402
from ash_kit import draw, draw2, check, rod_x, ramp  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
STAGE = 0  # 段: 0 形 1 元・1 歪み・2 崩れ（doc 36 §4.2。暗くし、光る割れ目を足し、部品を欠いて浮かせる）
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/ash_striker_lowpoly.geo.json'

MATS = {
    'as': {'ramp': ramp('#2e2b29', '#8d8781'), 'pat': 'plain', 'noise': 0.3},     # 焼けた灰の布
    'lt': {'ramp': ramp('#24160d', '#7a5432'), 'pat': 'plain', 'noise': 0.3},   # 焦げた革
    'ir': {'ramp': ramp('#15161b', '#5d6470'), 'pat': 'plain', 'noise': 0.3},     # 鉄
    'br': {'ramp': ramp('#3a2510', '#c08a42'), 'pat': 'plain', 'noise': 0.2},     # 青銅
    'wd': {'ramp': ramp('#1e140c', '#5e4630'), 'pat': 'plain', 'noise': 0.3},      # 煤けた木
    'dk': {'ramp': ramp('#0b0a0a', '#2a2624'), 'pat': 'plain', 'noise': 0.2},
}

P = {
    'k': '#0c0b0b', 'd': '#3a3633', 'a': '#5f5a55', 'A': '#8d8781', 'S': '#b3aca3',
    'm': '#2a190e', 'l': '#55391f', 'L': '#8a6238', 'n': '#1b110a',
    'j': '#15161b', 'i': '#3a3f48', 'I': '#6d7684', 'J': '#a4adba',
    'b': '#7a5426', 'B': '#c99748',
    'h': '#a8261a', 'o': '#ee6a1c', 'y': '#ffc24a', 'Y': '#fff0b0',
}


def apron_n(x, y, w, h):
    """前掛けの前: 縁の明るい縫い目・上の青銅の鋲・裾の焦げの破れ・真ん中の焼け焦げの手形（槌の火の粉）"""
    if y == 0:
        return 'L'
    if y == 1:
        return 'm'
    if x in (0, w - 1):
        return 'L'
    if x in (1, w - 2) or y == h - 1:
        return 'n'
    cx, cy = w // 2, h * 2 // 5
    if abs(x - cx) + abs(y - cy) == 3:
        return 'n'
    if abs(x - cx) <= 1 and abs(y - cy) <= 1:
        return 'm'
    return '.'


def chest_n(x, y, w, h):
    """胴の前（前掛けの上に見える所）: 襟の革の縁と、真ん中の重ね合わせの線"""
    if y < 2:
        return 'l' if y == 1 else 'L'
    if x in (3, 4, w - 5, w - 4):
        return 'l' if x in (3, w - 4) else 'm'
    if x == w // 2 or x == w // 2 - 1:
        return 'd'
    return '.'


def back_s(x, y, w, h):
    """背: 前掛けの紐が X に交わる。焼けた布の大きな繕い"""
    cx = w / 2 - 0.5
    t = (y + 1) * (w / 2) / h
    if abs(abs(x - cx) - (w / 2 - t)) < 1.0:
        return 'l'
    if y < 2:
        return 'A'
    if 3 <= y <= 6 and 1 <= x <= 3:
        return 'a' if y in (3, 6) or x in (1, 3) else 'd'
    return '.'


def mask_n(x, y, w, h):
    """覗き板: 縁の明るい鉄・横一本の暗い溝（中は空っぽ）・下に息の穴 3 つ"""
    if y == 0 or x in (0, w - 1):
        return 'I'
    if y == h - 1:
        return 'j'
    if y in (h // 2 - 1, h // 2) and 1 < x < w - 2:
        return 'k'
    if y == h // 2 - 2 and 1 < x < w - 2:
        return 'J'
    if y == h - 3 and x in (w // 2 - 3, w // 2, w // 2 + 2):
        return 'k'
    if (x, y) in ((1, 1), (w - 2, 1)):
        return 'B'
    return '.'


def hood_side(x, y, w, h):
    """頭巾の横: 縫い目と焦げた裾"""
    if y == h - 1 or x == w // 2:
        return 'n'
    return '.'


def chain(x, y, w, h):
    """鎖巻き（12/02 無地に）: 互い違いの輪の模様をやめ、太い巻きの帯 3 本（上の縁が明るく、下に暗い溝）"""
    band = max(3, h // 3)
    r = y % band
    if r == 0:
        return 'J'
    if r == band - 1:
        return 'k'
    return 'i'


def pauldron(x, y, w, h):
    """右の肩当て: 3 枚の重ね板（各板の上の縁を明るく）・青銅の鋲"""
    band = h // 3 if h >= 6 else 2
    if y % band == 0:
        return 'J'
    if y % band == band - 1:
        return 'j'
    return '.'


def hammer_face(x, y, w, h):
    """大槌の打ち面: 縁は鉄、中は熱で溶けた橙。継ぎ目の稲妻（金床の芯へ走る）"""
    if x in (0, w - 1) or y in (0, h - 1):
        return 'i'
    if x in (1, w - 2) or y in (1, h - 2):
        return 'h'
    cx = (w - 1) / 2
    if abs(x - cx - ((y % 4) - 1.5) * 0.7) < 0.8:
        return 'Y'
    return 'o'


def hammer_side(x, y, w, h):
    """大槌の頭の横: 金床の段（上が張り出し、腰がくびれる）と、両端の熱の継ぎ目・青銅の箍"""
    if x in (0, w - 1):
        return 'o' if 1 <= y < h - 1 else 'h'
    if x in (1, w - 2):
        return 'h'
    if y == 0:
        return 'J'
    if y == h - 1:
        return 'j'
    if abs(x - w / 2 + 0.5) < 1:
        return 'B'
    if y == 1:
        return 'I'
    return '.'


def striker():
    b = []
    # ---- 胴（背を丸めた低い鍛冶）
    chest = Box('chest', 'body', [-5.5, 18.5, -3.5], [5.5, 25.5, 2.5], 'as', rot=[18, 0, 0], pivot=[0, 18.5, 0])
    draw(chest, 'north', chest_n, P)
    draw(chest, 'south', back_s, P)
    b.append(chest)
    hump = Box('hump', 'body', [-4.5, 22, 1.0], [4.5, 26.5, 4.0], 'as', rot=[18, 0, 0], pivot=[0, 18.5, 0])
    draw(hump, 'up', lambda x, y, w, h: 'A' if y < 2 else '.', P)
    b.append(hump)
    waist = Box('waist', 'body', [-4.5, 12.5, -2.5], [4.5, 19.5, 2.5], 'as')
    b.append(waist)
    belt = Box('belt', 'body', [-5.0, 13, -3.0], [5.0, 15, 3.0], 'lt')
    draw2(belt, ('north',), lambda x, y, w, h: 'B' if 8 <= x <= 11 else ('b' if x in (7, 12) else ('L' if y == 0 else '.')), P)
    b.append(belt)
    # 前掛け（膝の下まで垂れる厚い革）。裾は少し前へ張り出す
    apron = Box('apron', 'body', [-4.5, 4.5, -3.8], [4.5, 19.5, -3.0], 'lt', rot=[-4, 0, 0], pivot=[0, 19.5, -3.4])
    draw(apron, 'north', apron_n, P)
    draw(apron, 'south', lambda x, y, w, h: 'n' if y == h - 1 else '.', P)
    b.append(apron)
    # 肩の外套（頭巾の裾。肩をつなぐ）
    yoke = Box('yoke', 'body', [-6.5, 23.5, -3.0], [6.5, 26.0, 3.0], 'lt', rot=[18, 0, 0], pivot=[0, 18.5, 0])
    draw(yoke, 'north', lambda x, y, w, h: 'L' if y == 0 else ('n' if y == h - 1 else '.'), P)
    b.append(yoke)

    # ---- 頭（革の頭巾 + 鉄の覗き板。胸より前へ低く）
    hood = Box('hood', 'head', [-3.5, 23.5, -6.5], [3.5, 30.0, 0.0], 'lt')
    for f in ('east', 'west'):
        draw(hood, f, hood_side, P)
    draw(hood, 'up', lambda x, y, w, h: 'L' if x == w // 2 else '.', P)
    b.append(hood)
    mask = Box('mask', 'head', [-3.0, 24.0, -7.5], [3.0, 29.0, -6.5], 'ir')
    draw(mask, 'north', mask_n, P)
    b.append(mask)
    tail = Box('hood_tail', 'head', [-1.5, 27.5, -1.0], [1.5, 29.5, 4.0], 'lt', rot=[-32, 0, 0], pivot=[0, 29.0, -0.5])  # 12/02 Blockbench: 頭巾の垂れを反らせた
    draw(tail, 'up', lambda x, y, w, h: 'L' if y < 2 else ('n' if x == w // 2 else '.'), P)
    b.append(tail)
    brow = Box('brow', 'head', [-3.8, 29.0, -7.3], [3.8, 30.2, -4.0], 'lt')
    draw(brow, 'north', lambda x, y, w, h: 'L' if y == 0 else 'n', P)
    b.append(brow)

    # ---- 左腕（鎖巻きの前腕）
    ua_l = Box('upper_l', 'arm_l', [-8.0, 17.0, -2.5], [-4.5, 25.0, 1.5], 'as')
    b.append(ua_l)
    fa_l = Box('fore_l', 'arm_l', [-8.3, 11.5, -2.8], [-4.2, 17.5, 1.8], 'ir')
    for f in ('north', 'south', 'east', 'west'):
        draw(fa_l, f, chain, P)
    b.append(fa_l)
    fist_l = Box('fist_l', 'arm_l', [-8.0, 9.5, -2.5], [-4.5, 12.0, 1.5], 'lt')
    draw(fist_l, 'north', lambda x, y, w, h: 'n' if y == h - 1 or x % 2 == 1 else '.', P)
    b.append(fist_l)
    pad_l = Box('pad_l', 'arm_l', [-8.5, 22.5, -3.0], [-4.0, 25.5, 2.0], 'lt')
    draw(pad_l, 'up', lambda x, y, w, h: 'L' if x in (0, w - 1) or y in (0, h - 1) else '.', P)
    b.append(pad_l)

    # ---- 右腕（槌の腕。厚い鉄の肩当てと籠手）
    ua_r = Box('upper_r', 'arm_r', [4.5, 17.0, -2.5], [8.0, 25.0, 1.5], 'as')
    b.append(ua_r)
    pd = Box('pauldron', 'arm_r', [3.6, 21.5, -3.8], [10.0, 27.5, 2.8], 'ir', rot=[0, 0, -16], pivot=[5.0, 24.0, -0.5])
    for f in ('north', 'south', 'east'):
        draw(pd, f, pauldron, P)
    draw(pd, 'up', lambda x, y, w, h: 'J' if x in (0, w - 1) or y in (0, h - 1) else ('B' if (x, y) in ((3, 3), (w - 4, h - 4), (3, h - 4), (w - 4, 3)) else '.'), P)
    b.append(pd)
    pd2 = Box('pauldron_top', 'arm_r', [4.5, 27.0, -2.8], [8.5, 28.5, 1.8], 'ir', rot=[0, 0, -16], pivot=[5.0, 24.0, -0.5])
    draw(pd2, 'north', lambda x, y, w, h: 'J' if y == 0 else '.', P)
    b.append(pd2)
    fa_r = Box('gauntlet_r', 'arm_r', [4.2, 11.0, -3.0], [8.6, 17.5, 2.0], 'ir')
    for f in ('north', 'south', 'east', 'west'):
        draw(fa_r, f, lambda x, y, w, h: 'J' if y == 0 else ('B' if y == 2 else ('j' if y == h - 1 else '.')), P)
    b.append(fa_r)
    fist_r = Box('fist_r', 'arm_r', [4.4, 9.5, -2.8], [8.4, 11.5, 1.6], 'ir')
    b.append(fist_r)

    # ---- 大槌（hammer の骨。拳から前上へ立てて担ぐ。頭は金床の形の鉄塊）
    a, e = (6.4, 8.5, -3.0), (6.4, 30.0, -4.8)   # 12/02: 槌の頭が顔の前に来て顔を隠したので、肩の上へ上げて外へずらした
    shaft = rod_x('shaft', 'hammer', a, e, 1.4, 1.4, 'wd')
    draw2(shaft, ('north', 'south', 'east', 'west'), lambda x, y, w, h: 'b' if y in (4, 5, h - 9, h - 8) else ('m' if 12 <= y <= 18 else '.'), P)
    b.append(shaft)
    th = shaft.rot[0]
    piv = list(e)
    # 頭: 柄の先に直角（金床の段: 上の張り出し板 + 腰）。前と後ろが打ち面
    head = Box('hammer_head', 'hammer', [e[0] - 3.2, e[1] - 4.5, e[2] - 6.0], [e[0] + 3.2, e[1] + 1.5, e[2] + 3.0], 'ir', rot=[th, 0, 0], pivot=piv)
    draw(head, 'north', hammer_face, P, 'oyYh')
    draw(head, 'south', hammer_face, P, 'oyYh')
    draw(head, 'east', hammer_side, P, 'oh')
    draw(head, 'west', hammer_side, P, 'oh')
    draw(head, 'up', lambda x, y, w, h: 'h' if y in (0, h - 1) else ('J' if x in (0, w - 1) else '.'), P)
    b.append(head)
    cap = Box('hammer_cap', 'hammer', [e[0] - 3.6, e[1] + 1.5, e[2] - 6.5], [e[0] + 3.6, e[1] + 3.0, e[2] + 4.0], 'ir', rot=[th, 0, 0], pivot=piv)
    draw(cap, 'up', lambda x, y, w, h: 'J' if x in (0, w - 1) or y in (0, h - 1) else '.', P)
    for f in ('east', 'west', 'north', 'south'):
        draw(cap, f, lambda x, y, w, h: 'J' if y == 0 else 'j' if y == h - 1 else '.', P)
    b.append(cap)
    # 後ろの金床の角（細る 2 段）
    horn = Box('hammer_horn', 'hammer', [e[0] - 2.0, e[1] - 2.0, e[2] + 3.0], [e[0] + 2.0, e[1] + 2.5, e[2] + 6.5], 'ir', rot=[th, 0, 0], pivot=piv)
    draw(horn, 'south', lambda x, y, w, h: 'J' if y == 0 else ('h' if y == h - 1 else '.'), P)
    horn2 = Box('hammer_horn2', 'hammer', [e[0] - 1.0, e[1] - 0.5, e[2] + 6.0], [e[0] + 1.0, e[1] + 2.0, e[2] + 9.0], 'ir', rot=[th, 0, 0], pivot=piv)
    draw(horn2, 'up', lambda x, y, w, h: 'J' if x == 0 else '.', P)
    b += [horn, horn2]
    pom = Box('hammer_butt', 'hammer', [a[0] - 1.1, a[1] - 1.8, a[2] - 1.1], [a[0] + 1.1, a[1] + 0.2, a[2] + 1.1], 'br', rot=[th, 0, 0], pivot=list(a))
    b.append(pom)

    # ---- 脚（短く太い。鉄の爪先の長靴。前掛けの後ろ）
    leg = [
        Box('thigh_l', 'leg_l', [-3.6, 6.0, -2.0], [-0.1, 12.5, 2.0], 'as'),
        Box('shin_l', 'leg_l', [-3.4, 3.0, -1.8], [-0.3, 6.5, 1.8], 'lt'),
        Box('boot_l', 'leg_l', [-3.9, 0.0, -3.6], [0.1, 3.5, 2.2], 'lt'),
        Box('toe_l', 'leg_l', [-3.7, 0.0, -4.4], [-0.1, 2.0, -2.6], 'ir'),
    ]
    draw(leg[2], 'north', lambda x, y, w, h: 'L' if y == 0 else ('n' if y == h - 1 else '.'), P)
    draw(leg[3], 'north', lambda x, y, w, h: 'J' if y == 0 else '.', P)
    draw(leg[3], 'up', lambda x, y, w, h: 'J' if y == 0 else '.', P)
    for x in leg:
        b.append(x)
        b.append(mirror(x, x.name[:-2] + '_r', 'leg_r'))
    return stage_shape(b)


def crack_line(x, y, w, h, x0):
    """光る割れ目 1 本: 上から下へ 3 行ごとに 1 列ずれる"""
    return x == x0 + (y // 3) % 3 - 1


def stage_shape(b):
    """歪み: 体に熾の割れ目が走り、覗き板が傾き、肩当ての上の板が落ちる。
    崩れ: 割れ目が増え、肩当てが肩から離れて浮き、槌の角の先が割れて浮き、眉庇が欠ける"""
    if STAGE == 0:
        return b
    by = {x.name: x for x in b}
    for nm, f, x0 in (('chest', 'north', 3), ('chest', 'south', 7), ('waist', 'east', 4), ('upper_r', 'north', 3)):
        if STAGE < 2 and nm in ('waist', 'upper_r'):
            continue
        bx = by[nm]
        old = bx.art.get(f)
        base = old[0] if old else None

        def fn(x, y, w, h, base=base, x0=x0):
            if crack_line(x, y, w, h, x0):
                return 'y' if y % 4 == 0 else 'o'
            return base[y][x] if base else '.'
        draw(bx, f, fn, P, 'oyYh')
    m = by['mask']
    m.rot, m.pivot = [0, 0, 8 if STAGE == 1 else 14], [0, 26.5, -7.0]
    drop = {'pauldron_top'} | ({'brow'} if STAGE >= 2 else set())
    b = [x for x in b if x.name not in drop]
    if STAGE >= 2:
        pd = by['pauldron']
        pd.frm = [pd.frm[0] + 1.6, pd.frm[1] + 2.0, pd.frm[2]]
        pd.to = [pd.to[0] + 1.6, pd.to[1] + 2.0, pd.to[2]]
        pd.rot = [0, 8, -30]
        h2 = by['hammer_horn2']
        h2.frm = [h2.frm[0], h2.frm[1] + 1.0, h2.frm[2] + 1.8]
        h2.to = [h2.to[0], h2.to[1] + 1.0, h2.to[2] + 1.8]
        h2.rot = [h2.rot[0] + 20, 0, 12]
    return b


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    P0 = dict(P)
    for st, sfx in ((0, ''), (1, '_s1'), (2, '_s2')):
        STAGE = st
        mats, pal = darken(MATS, P0, (1.0, 0.82, 0.66)[st], keep='hoyY')
        P.clear(); P.update(pal)
        m = striker()
        check(m, mats)
        r = build(m, mats, BONES, out / f'ash_striker{sfx}_F.geo.json', out / f'ash_striker{sfx}_F.png', 2,
                  f'geometry.ash_striker{sfx}_lowpoly', glow_png=out / f'ash_striker{sfx}_glow.png')
        print(sfx or 'base', r)
