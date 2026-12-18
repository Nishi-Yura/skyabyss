# -*- coding: utf-8 -*-
"""望の灯守（full_keeper）の箱の模型のラフ（12/02、手順 1・組 other03）。
  python -I tools/models/mob/full_keeper_final.py <出力フォルダ>
六章 月の土地「満月の野」の区画の主（doc 46。FullKeeper）。前は -Z。骨は今の geo のまま。背の銀の三日月と星屑は PaperCutLayer（MOON）が描くので箱にしない。
形: 脚を見せず三段の長衣で滑る大きな灯台守。頭は黒い硝子の角灯の籠（銀の枠・上を向く三日月の鎧戸の目）を、後ろ上へ尖る影の頭巾が包む。
銀の板を三枚重ねた肩当て、肘から広がる鐘の袖に銀の縁と細い銀の指三本。胸は銀の肋の籠を左右に開き、真ん中に満月の珠（orb）。右に三日月の鉤の灯の杖。
色: 青灰の長衣（裾に満ち欠けの円の列）/ 影の外套の紺 / 銀 / 黒い硝子。
光る所: 胸の満月の珠だけ（orb は大きさが動くので支点 (0,43,-1) に中心を合わせる。輪 sw_orbring0・1 も同じ中心）。
段の絵 _s1・_s2 は始祖と同じ式で暗くした写し（光る画素はそのまま）。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror, build  # noqa: E402
from ash_kit import draw, check, ramp, rod_z  # noqa: E402
from founder_final import stages  # noqa: E402  同じ組の自分のファイル

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/full_keeper_lowpoly.geo.json'

MATS = {
    'rb': {'ramp': ramp('#363a52', '#c8d0e6'), 'pat': 'cloth', 'noise': 0.4},    # 青灰の長衣
    'sh': {'ramp': ramp('#0a0a16', '#3e3e66'), 'pat': 'cloth', 'noise': 0.4},    # 影の外套
    'sv': {'ramp': ramp('#3a3e52', '#f4f7ff'), 'pat': 'metal', 'noise': 0.2},    # 銀
    'gs': {'ramp': ramp('#04040a', '#262640'), 'pat': 'plain', 'noise': 0.2},    # 黒い硝子
    'gl': {'ramp': ramp('#a8bce0', '#ffffff'), 'pat': 'plain', 'noise': 0.3, 'glow': True},  # 満月の珠
}
P = {'k': '#04040a', 'n': '#1c1c34', 'W': '#f4f7ff', 'w': '#aeb8d4', 's': '#6a7290', 'Y': '#fff2c0', 'y': '#e8c870',
     'm': '#8a9ac8', 'M': '#dfe8ff'}
GLOW = 'mM'


def phases(y0):
    """裾の満ち欠け: 10 画素ごとに円（半径 3）。左から新月 → 満月 → 新月の順に、明るい部分の幅を変える"""
    def f(x, y, w, h):
        i, cx, cy = x // 10, x % 10 - 4.5, y - y0 - 3
        if cx * cx + cy * cy > 10.5:
            return '.'
        ph = (0, 2, 4, 6, 4, 2)[i % 6]  # 明るい列の数
        return 'W' if cx > 3 - ph else 'n'
    return f


def hem_rim(x, y, w, h):
    return 'W' if y == h - 2 else '.'


def plate(x, y, w, h):
    return 'W' if y == 0 else 's' if y == h - 1 else '.'


def keeper():
    b = []
    # ================= 長衣（robe。三段で裾が広い）
    lo = Box('robe_lo', 'robe', [-13.4, 0.6, -13.4], [13.4, 6.0, 13.4], 'rb')
    core = Box('robe_core', 'robe', [-8.8, 4.0, -8.0], [8.8, 36.0, 8.0], 'rb')
    for f in ('north', 'south', 'east', 'west'):
        draw(lo, f, lambda x, y, w, h: 'W' if y == h - 2 else 's' if y == 1 else '.')
    b += [lo, core]
    # 裾の板 4 枚（下が広く上は胴へ寄る鐘の形。満ち欠けの円は板の下の方に）
    pf = Box('robe_front', 'robe', [-11.6, 4.0, -12.6], [11.6, 32.0, -11.0], 'rb', rot=[-7, 0, 0], pivot=[0, 4.0, -11.8])
    pb = Box('robe_back', 'robe', [-11.6, 4.0, 11.0], [11.6, 32.0, 12.6], 'rb', rot=[7, 0, 0], pivot=[0, 4.0, 11.8])
    ps = Box('robe_side_l', 'robe', [-12.6, 4.0, -11.0], [-11.0, 32.0, 11.0], 'rb', rot=[0, 0, 7], pivot=[-11.8, 4.0, 0])
    pr = Box('robe_side_r', 'robe', [11.0, 4.0, -11.0], [12.6, 32.0, 11.0], 'rb', rot=[0, 0, -7], pivot=[11.8, 4.0, 0])
    for x in (pf, pb):
        for f in ('north', 'south'):
            draw(x, f, lambda xx, y, w, h: phases(h - 12)(xx, y, w, h) if h - 12 <= y <= h - 5 else 'w' if xx % 12 == 5 and y < h - 13 else '.')
    for x in (ps, pr):
        for f in ('east', 'west'):
            draw(x, f, lambda xx, y, w, h: phases(h - 12)(xx, y, w, h) if h - 12 <= y <= h - 5 else 'w' if xx % 12 == 5 and y < h - 13 else '.')
    b += [pf, pb, ps, pr]
    # 影の外套（chest。背と両脇を覆い、裾は長衣の中段まで）
    cloak = Box('cloak_back', 'chest', [-10.0, 14.0, 5.6], [10.0, 55.0, 8.2], 'sh')
    for f in ('north', 'south'):
        draw(cloak, f, lambda x, y, w, h: 'k' if x % 8 == 3 and y > 4 else '.')
    side = Box('cloak_side_r', 'chest', [9.0, 18.0, -4.0], [10.6, 54.0, 7.0], 'sh')
    b += [cloak, side, mirror(side, 'cloak_side_l')]

    # ================= 胸（真ん中を珠のために開けた籠）
    back = Box('chest_back', 'chest', [-8.4, 33.0, 0.8], [8.4, 55.0, 6.4], 'sh')
    upper = Box('chest_up', 'chest', [-8.4, 48.4, -6.4], [8.4, 55.0, 1.0], 'sh')
    belly = Box('chest_low', 'chest', [-8.0, 33.0, -6.0], [8.0, 37.4, 1.0], 'sh')
    flank = Box('chest_side_r', 'chest', [5.8, 37.0, -6.2], [8.4, 48.8, 1.0], 'sh')
    b += [back, upper, belly, flank, mirror(flank, 'chest_side_l')]
    # 銀の肋: 脇から前へ回り込み、真ん中 9 単位は開ける
    for i, y in enumerate((46.0, 42.6, 39.2)):
        rib = Box(f'rib_r{i}', 'chest', [5.6, y, -7.6], [9.0, y + 1.4, -5.8], 'sv', rot=[0, 14, 0], pivot=[8.6, y, -6.0])
        b += [rib, mirror(rib, f'rib_l{i}')]
    keel = Box('sternum', 'chest', [-1.0, 48.6, -7.4], [1.0, 54.6, -6.0], 'sv')
    draw(keel, 'north', lambda x, y, w, h: 'W' if x == 0 else '.')
    b.append(keel)
    # 満月の珠（orb。中心 (0, 43, -1)）と二つの輪
    orb = Box('orb', 'orb', [-4.8, 38.2, -5.8], [4.8, 47.8, 3.8], 'gl')
    craters = lambda x, y, w, h: 'm' if (x, y) in ((4, 5), (5, 5), (4, 6), (12, 11), (13, 11), (12, 12), (7, 14), (14, 4)) else '.'
    for f in ('north', 'south', 'east', 'west', 'up', 'down'):
        draw(orb, f, craters)
    b.append(orb)
    oc = (0, 43.0, -1.0)
    r0 = [Box('ring0_top', 'sw_orbring0', [-0.4, 49.4, -8.0], [0.4, 50.2, 6.0], 'sv'),
          Box('ring0_bot', 'sw_orbring0', [-0.4, 35.8, -8.0], [0.4, 36.6, 6.0], 'sv'),
          Box('ring0_fr', 'sw_orbring0', [-0.4, 36.2, -8.4], [0.4, 49.8, -7.6], 'sv'),
          Box('ring0_bk', 'sw_orbring0', [-0.4, 36.2, 5.6], [0.4, 49.8, 6.4], 'sv')]
    r1 = [Box('ring1_top', 'sw_orbring1', [-7.0, 49.4, -1.4], [7.0, 50.2, -0.6], 'sv'),
          Box('ring1_bot', 'sw_orbring1', [-7.0, 35.8, -1.4], [7.0, 36.6, -0.6], 'sv'),
          Box('ring1_l', 'sw_orbring1', [-7.4, 36.2, -1.4], [-6.6, 49.8, -0.6], 'sv'),
          Box('ring1_r', 'sw_orbring1', [6.6, 36.2, -1.4], [7.4, 49.8, -0.6], 'sv')]
    assert all(abs((x.frm[1] + x.to[1]) / 2 - oc[1]) < 7.5 for x in r0 + r1)
    b += r0 + r1

    # ================= 頭（黒い硝子の角灯の籠 + 影の頭巾）
    lamp = Box('lantern', 'head', [-4.4, 56.6, -5.6], [4.4, 65.6, 3.0], 'gs')

    def lamp_front(x, y, w, h):
        if x in (0, w - 1) or y in (0, h - 1) or x % 4 == 0:
            return 'W' if y == 0 else 'w'
        # 上を向く三日月の鎧戸の目（下の弧が明るい）
        cx, cy = x - (w - 1) / 2, y - 5.0
        d = cx * cx + cy * cy
        if 9 <= d <= 22 and cy > 0:
            return 'Y'
        if 9 <= d <= 22 and cy > -1.5:
            return 'y'
        return '.'
    draw(lamp, 'north', lamp_front)
    for f in ('east', 'west'):
        draw(lamp, f, lambda x, y, w, h: 'w' if x in (0, w - 1) or y in (0, h - 1) or y == h // 2 else '.')
    cap = Box('lantern_cap', 'head', [-3.4, 65.4, -4.6], [3.4, 67.2, 2.0], 'sv')
    knob = Box('lantern_ring', 'head', [-1.0, 67.0, -2.2], [1.0, 69.0, -0.4], 'sv')
    hood = Box('hood', 'head', [-6.0, 56.0, -2.4], [6.0, 68.6, 6.0], 'sh')
    hl = Box('hood_edge_r', 'head', [4.2, 56.0, -6.8], [6.2, 67.6, -2.0], 'sh')
    for x in (hl,):
        draw(x, 'north', lambda xx, y, w, h: 'w' if xx == 0 else '.')
    tip = rod_z('hood_tip', 'head', [0, 67.0, 2.2], [0, 76.0, 2.2], 5.4, 6.0, 'sh')
    tip.to[2] += 0  # 頭巾の先は真上へ。後ろへの反りは清書で
    b += [lamp, cap, knob, hood, hl, mirror(hl, 'hood_edge_l'), tip]

    # ================= 肩当て（銀の板 3 枚）と腕
    for i, (y0, y1, x1) in enumerate(((51.0, 55.6, 18.0), (48.4, 52.4, 19.0), (45.8, 49.6, 19.6))):
        pl = Box(f'paul_l{i}', 'arm_l', [-x1, y0, -5.6 + i * 0.4], [-8.4, y1, 5.6 - i * 0.4], 'sv', rot=[0, 0, 10 + i * 6], pivot=[-9.0, 53.0, 0])
        for f in ('north', 'south', 'east', 'west', 'up'):
            draw(pl, f, plate)
        b += [pl, mirror(pl, f'paul_r{i}', 'arm_r')]
    up = Box('arm_l_up', 'arm_l', [-15.4, 38.0, -3.4], [-9.4, 50.0, 2.4], 'sh')
    sl = Box('sleeve_l', 'fore_l', [-18.6, 27.0, -7.0], [-11.4, 39.0, 2.6], 'sh')
    bell = Box('sleeve_bell_l', 'fore_l', [-20.0, 23.6, -8.4], [-10.0, 27.6, 4.0], 'sh')
    rim = Box('sleeve_rim_l', 'fore_l', [-20.4, 22.8, -8.8], [-9.6, 24.0, 4.4], 'sv')
    b += [up, sl, bell, rim, mirror(up, 'arm_r_up', 'arm_r'), mirror(sl, 'sleeve_r', 'fore_r'),
          mirror(bell, 'sleeve_bell_r', 'fore_r'), mirror(rim, 'sleeve_rim_r', 'fore_r')]
    for j, (fx, fz) in enumerate(((-17.0, -5.4), (-15.0, -6.0), (-13.0, -5.4))):
        fg = Box(f'finger_l{j}', 'fore_l', [fx - 0.5, 17.6 + (j % 2), fz - 0.5], [fx + 0.5, 23.2, fz + 0.5], 'sv')
        b += [fg, mirror(fg, f'finger_r{j}', 'fore_r')]

    # ================= 三日月の鉤の灯の杖（staff）
    shaft = Box('staff_shaft', 'staff', [15.4, 1.0, -7.6], [16.6, 72.0, -6.4], 'sv')
    draw(shaft, 'north', lambda x, y, w, h: 's' if y % 12 == 0 else '.')
    arc = [rod_z('moon_a', 'staff', [16.0, 71.0, -7.0], [19.6, 74.6, -7.0], 1.6, 1.6, 'sv'),
           rod_z('moon_b', 'staff', [19.2, 74.0, -7.0], [19.6, 79.0, -7.0], 1.6, 1.6, 'sv'),
           rod_z('moon_c', 'staff', [19.6, 78.4, -7.0], [16.8, 81.6, -7.0], 1.6, 1.2, 'sv')]
    lampette = Box('staff_lamp', 'staff', [16.2, 75.0, -8.2], [18.0, 77.6, -5.8], 'gs')
    draw(lampette, 'north', lambda x, y, w, h: 'y' if 0 < x < w - 1 and 0 < y < h - 1 else 'w')
    draw(lampette, 'south', lambda x, y, w, h: 'y' if 0 < x < w - 1 and 0 < y < h - 1 else 'w')
    hook = Box('staff_lamp_hook', 'staff', [16.9, 77.4, -7.2], [17.3, 79.0, -6.8], 'sv')
    b += [shaft] + arc + [lampette, hook]
    return b


def art_pal(boxes):
    for x in boxes:
        x.art = {f: (ln, P, GLOW) for f, (ln, _, _) in x.art.items()}
    return boxes


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    m = art_pal(keeper())
    check(m, MATS)
    print(build(m, MATS, BONES, out / 'full_keeper_F.geo.json', out / 'full_keeper_F.png', 2,
                'geometry.full_keeper_lowpoly', glow_png=out / 'full_keeper_glow.png'))
    stages(out, 'full_keeper')
