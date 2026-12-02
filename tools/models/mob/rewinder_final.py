# -*- coding: utf-8 -*-
"""戻し手（rewinder）の箱の模型のラフ（12/02、手順 1 の組 moon04）。
  python -I tools/models/mob/rewinder_final.py <出力フォルダ>
終章「雲海」の島 3「炉の島」の主（doc 50 の 4.2.3）。前の灰炉の最後の鍛冶頭の影。技は槌の打ち下ろし・薙ぎ・足跡が燃える（どれも巻き戻ってもう一度）。
形: プレイヤーの 1.5 倍の背の、ひょろ長い猫背の鍛冶頭。膝まで届く長い腕（左に火箸、右に頭が前後に長い大槌を下げる）。
  白い長い髭と編んだ髭の先、革の帽子に押し上げた眼鏡。灰色の革の前掛けと後ろに割れた裾。右肩だけ鉄の肩当て。
  背に浮く割れた金の歯車の輪（巻き戻しの印。上の左が欠ける）と、輪に噛む大小の歯車（高さ違い）。
色: 体は灰の雲 / 前掛け・帽子・手袋は深い灰青の革 / 髭は雲の白 / 輪と眼鏡の縁と帯の留め金は淡い金 / 槌・火箸・肩当ては灰青の鉄。
光る所: 背の輪の目盛り（時計の刻みのように両面に白く光る）だけ。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror, build  # noqa: E402
from ash_kit import rod_x, draw, check  # noqa: E402
import cloud_kit as C  # noqa: E402

P = C.P


def legs():
    b = [
        rod_x('thigh_l', 'leg_l', (-2.2, 12.6, -1.4), (-2.2, 24.6, 0.2), 3.2, 3.4, 'cg'),
        rod_x('shin_l', 'leg_l', (-2.2, 2.4, 0.6), (-2.2, 13.6, -1.4), 2.6, 2.8, 'cg'),
        Box('knee_l', 'leg_l', [-3.6, 11.6, -3.4], [-0.8, 14.4, -0.6], 'cd'),
        Box('boot_l', 'leg_l', [-3.8, 0, -4.4], [-0.6, 3.4, 2.0], 'cd'),
        Box('toe_l', 'leg_l', [-3.6, 0, -5.4], [-0.8, 1.8, -3.6], 'fe'),
    ]
    out = []
    for x in b:
        out.append(x)
        out.append(mirror(x, x.name[:-2] + '_r', 'leg_r'))
    return out


def body():
    b = [
        Box('pelvis', 'body', [-4.6, 21, -3.2], [4.6, 28, 3.2], 'cd'),
        Box('belt', 'body', [-4.9, 26.2, -3.6], [4.9, 28.2, 3.6], 'fe'),
        Box('buckle', 'body', [-1.4, 25.8, -4.3], [1.4, 28.6, -3.3], 'au'),
        rod_x('belly', 'body', (0, 27, 0.4), (0, 35, -0.8), 8.4, 6.0, 'cg'),
        rod_x('chest', 'body', (0, 34, -0.6), (0, 44.2, -5.4), 11, 7, 'cg'),
        Box('yoke', 'body', [-7.4, 40.8, -8.4], [7.4, 44.6, -1.6], 'cg'),
        # 右肩だけ鉄の肩当て（2 枚の重ね）
        Box('paul', 'body', [5.0, 41.6, -9.2], [10.6, 46.6, -1.0], 'fe', rot=[0, 0, -16], pivot=[6, 43, -5.0]),
        Box('paul2', 'body', [6.6, 39.4, -8.6], [11.2, 42.8, -1.6], 'fe', rot=[0, 0, -24], pivot=[7, 41, -5.0]),
        # 左肩は革の帯だけ
        Box('strap', 'body', [-7.0, 43.8, -7.6], [-4.6, 45.0, -2.4], 'cd'),
        # 前掛け: 胸当てと、裾へ広がる前垂れ
        rod_x('bib', 'body', (0, 25, -4.4), (0, 42.2, -9.2), 8.0, 0.8, 'cd'),
        rod_x('apron', 'body', (0, 4.6, -6.6), (0, 26, -4.2), 10.6, 0.8, 'cd'),
        rod_x('neckstrap', 'body', (0, 41.6, -9.4), (0, 44.8, -8.6), 9.0, 0.6, 'cd'),
        # 後ろの裾（割れた二枚）
        rod_x('tail_l', 'body', (-2.7, 7.0, 3.6), (-2.7, 27.5, 2.6), 4.6, 0.8, 'cd'),
        rod_x('tail_r', 'body', (2.9, 9.5, 3.5), (2.9, 27.5, 2.6), 4.6, 0.8, 'cd'),
        # 背から輪へ渡す軸
        Box('axle', 'body', [-0.9, 41.1, -2.5], [0.9, 42.9, 4.6], 'fe'),
    ]
    by = {x.name: x for x in b}
    # 前掛け: 縁の縫い目・焦げ跡・道具の物入れ（前と後ろ）
    def apron_art(x, y, w, h):
        if x in (1, w - 2) and y % 2 == 0:
            return 'g'
        if h * 0.55 < y < h * 0.75 and w * 0.25 < x < w * 0.75:
            return 'K' if y in (int(h * 0.55) + 1,) or x in (int(w * 0.25) + 1, int(w * 0.75) - 1) else 'd'
        if (x - 3) ** 2 + (y - h * 0.3) ** 2 < 5:
            return 'k'
        if y == h - 1:
            return 'k' if x % 3 == 0 else 'd'
        return '.'
    draw(by['apron'], 'north', apron_art, P)
    draw(by['bib'], 'north', lambda x, y, w, h: 'g' if x in (1, w - 2) and y % 2 == 0 else ('K' if y == h // 2 and 2 < x < w - 3 else '.'), P)
    for n in ('tail_l', 'tail_r'):
        draw(by[n], 'south', lambda x, y, w, h: ('k' if (x + 1) % 3 == 0 else 'd') if y >= h - 2 else ('g' if x == 0 and y % 2 == 0 else '.'), P)
        draw(by[n], 'north', lambda x, y, w, h: ('k' if (x + 1) % 3 == 0 else 'd') if y >= h - 2 else '.', P)
    # 背: 前掛けの紐が交差する
    draw(by['chest'], 'south', lambda x, y, w, h: 'd' if abs(x - (w - 1) * y / (h - 1)) < 1.2 or abs((w - 1 - x) - (w - 1) * y / (h - 1)) < 1.2 else '.', P)
    # 肩当ての鋲（金）
    draw(by['paul'], 'north', lambda x, y, w, h: 'A' if (x in (1, w - 2) and y in (1, h - 2)) else '.', P)
    draw(by['paul'], 'south', lambda x, y, w, h: 'A' if (x in (1, w - 2) and y in (1, h - 2)) else '.', P)
    draw(by['paul'], 'up', lambda x, y, w, h: 'A' if (x in (1, w - 2) and y in (1, h - 2)) else '.', P)
    return b


def head():
    b = [
        Box('head', 'head', [-3.2, 43.8, -9.2], [3.2, 50.4, -2.8], 'cg'),
        Box('nose', 'head', [-0.8, 45, -10.4], [0.8, 47.6, -9], 'cg'),
        # 革の帽子と耳当て
        Box('cap', 'head', [-3.7, 49, -9.8], [3.7, 52, -2.2], 'cd'),
        Box('cap_top', 'head', [-2.8, 51.8, -8.6], [2.8, 53.2, -3.4], 'cd'),
        Box('flap_l', 'head', [-4, 44.8, -7.2], [-3, 49.4, -3.2], 'cd'),
        # 押し上げた眼鏡（金の縁）
        Box('goggle_l', 'head', [-3, 51.4, -10.4], [-0.4, 53.4, -9.0], 'au'),
        Box('goggle_bar', 'head', [-0.6, 52.0, -10.0], [0.6, 53.0, -9.2], 'au'),
        # 白い長い髭と、編んだ先
        Box('beard', 'head', [-3, 39.4, -10.4], [3, 45.8, -7.8], 'cw'),
        Box('beard2', 'head', [-2.2, 36.2, -10.2], [2.2, 39.8, -8.2], 'cw'),
        rod_x('braid', 'head', (0.6, 31, -9.6), (0.6, 36.6, -9.2), 1.8, 1.6, 'cw'),
        Box('bead', 'head', [-0.6, 32, -10.6], [1.8, 33.8, -8.2], 'au'),
    ]
    b.append(mirror(b[4], 'flap_r'))
    b.append(mirror(b[5], 'goggle_r'))
    by = {x.name: x for x in b}
    # 顔: 帽子の陰（上の 2 行）、小さな淡い目、頬の皺
    def face(x, y, w, h):
        if y < 2:
            return 'k'
        if y == 3 and x in (2, 3, w - 4, w - 3):
            return 'G'
        if y == 3:
            return 'K'
        if y == 5 and x in (1, w - 2):
            return 'd'
        return '.'
    draw(by['head'], 'north', face, P)
    # 眼鏡の玉（暗い硝子に明るい点）
    for n in ('goggle_l', 'goggle_r'):
        draw(by[n], 'north', lambda x, y, w, h: 'k' if 0 < x < w - 1 and 0 < y < h - 1 else '.', P)
        by[n].art['north'] = ([ln[:1] + ('G' if i == 1 else ln[1]) + ln[2:] for i, ln in enumerate(by[n].art['north'][0])], P, '')
    # 髭の流れ
    for n in ('beard', 'beard2'):
        for f in ('north', 'east', 'west'):
            draw(by[n], f, lambda x, y, w, h: 'g' if (x + y // 3) % 3 == 0 and y > 0 else '.', P)
    by['braid'].tiles = [(('north', 'south', 'east', 'west'), ['wg', 'gw'], P, '', 0)]
    return b


def arms():
    b = [
        rod_x('upper_l', 'arm_l', (-7.0, 33.0, -2.2), (-6.6, 43.8, -4.6), 3.4, 3.4, 'cg'),
        rod_x('fore_l', 'arm_l', (-7.3, 23.6, -4.2), (-7.3, 34.0, -2.2), 3.0, 3.0, 'cg'),
        Box('cuff_l', 'arm_l', [-9.0, 30.8, -4.2], [-5.5, 33.8, -0.2], 'cd'),
        Box('glove_l', 'arm_l', [-9.2, 20.4, -6.4], [-5.4, 25.6, -2.2], 'cd'),
    ]
    out = []
    for x in b:
        out.append(x)
        out.append(mirror(x, x.name[:-2] + '_r', 'arm_r'))
    # 右（槌の腕）だけ鉄の籠手
    out.append(rod_x('bracer_r', 'arm_r', (7.4, 25.4, -3.8), (7.4, 31.0, -2.4), 4.4, 4.4, 'fe'))
    return out


def tongs():
    return [
        rod_x('tg_a', 'tongs', (-7.2, 3.0, -6.8), (-7.2, 12.2, -4.6), 1.3, 1.3, 'fe'),
        rod_x('tg_b', 'tongs', (-7.6, 3.0, -2.2), (-7.6, 12.2, -4.0), 1.3, 1.3, 'fe'),
        rod_x('tg_c', 'tongs', (-7.2, 11.6, -4.6), (-7.2, 22.6, -5.0), 1.3, 1.3, 'fe'),
        rod_x('tg_d', 'tongs', (-7.6, 11.6, -4.0), (-7.6, 22.6, -3.6), 1.3, 1.3, 'fe'),
        Box('tg_pin', 'tongs', [-8.4, 11.0, -5.2], [-6.4, 13.0, -3.4], 'au'),
        Box('tg_tip_a', 'tongs', [-7.9, 1.6, -7.8], [-6.5, 3.6, -6.2], 'fe'),
        Box('tg_tip_b', 'tongs', [-8.3, 1.6, -2.8], [-6.9, 3.6, -1.2], 'fe'),
    ]


def hammer():
    b = [
        rod_x('haft', 'hammer', (7.4, 7.0, -4.2), (7.4, 23.6, -4.2), 1.6, 1.6, 'cd'),
        Box('hhead', 'hammer', [4.8, 2.6, -9.0], [10.0, 7.8, 0.6], 'fe'),
        Box('hhead2', 'hammer', [5.45, 3.25, -8.8], [9.35, 7.15, 0.4], 'fe', rot=[0, 0, 45], pivot=[7.4, 5.2, -4.2]),
        Box('peen', 'hammer', [5.8, 3.4, -12.2], [9.0, 7.0, -8.8], 'fe'),
        Box('peen_tip', 'hammer', [6.4, 4.0, -13.6], [8.4, 6.4, -12.0], 'fe'),
        Box('hband', 'hammer', [4.4, 2.2, -9.4], [10.4, 8.2, -8.4], 'au'),
        Box('hband2', 'hammer', [4.4, 2.2, -2.2], [10.4, 8.2, -1.2], 'au'),
        Box('hface', 'hammer', [4.4, 2.2, 0.4], [10.4, 8.2, 1.6], 'fe'),
        Box('hwedge', 'hammer', [6.6, 7.6, -5.2], [8.2, 9.0, -3.2], 'au'),
    ]
    by = {x.name: x for x in b}
    # 槌の頭の脇: 打ち跡の傷と明るい縁
    for f in ('east', 'west'):
        draw(by['hhead'], f, lambda x, y, w, h: 'F' if y == 0 else ('f' if (x * 7 + y * 3) % 11 == 0 else '.'), P)
    draw(by['hface'], 'south', lambda x, y, w, h: 'F' if x in (0, w - 1) or y in (0, h - 1) else '.', P)
    return b


C0 = (0, 42, 5.2)


def wheel():
    b = []
    seg = C.ring('ring', 'wheel', C0, 9.6, 12.4, 4.3, 5.9, 'au', n=16, skip=(1, 2))
    # 目盛り（両面）: 片ごとに真ん中の刻みが白く光る
    for i, s in enumerate(seg):
        for f in ('north', 'south'):
            draw(s, f, lambda x, y, w, h, i=i: ('L' if (x in (w // 2 - 1, w // 2) and 0 < y < h - 1 and (i % 4 == 0 or y >= h // 2))
                                              else ('a' if y == h - 1 else '.')), P, glow='L')
    b += seg
    # 外の歯（欠けた所の近くは抜く）
    for i in range(32):
        if 1 <= i <= 6:
            continue
        b.append(C.arc_seg(f'tooth{i}', 'wheel', C0, 12.0, 13.5, 360.0 * i / 32, 1.4, 4.5, 5.7, 'au'))
    # 欠けた端のぎざぎざ
    b.append(C.arc_seg('chip0', 'wheel', C0, 9.6, 11.2, 28, 2.0, 4.3, 5.9, 'au'))
    b.append(C.arc_seg('chip1', 'wheel', C0, 10.8, 12.4, 50, 2.0, 4.3, 5.9, 'au'))
    # 輻と軸
    for i, a in enumerate((150, 270)):
        b.append(C.arc_seg(f'spoke{i}', 'wheel', C0, 1.0, 10.0, a, 1.2, 4.6, 5.6, 'fe'))
    b.append(Box('hub', 'wheel', [-1.6, 40.4, 4.0], [1.6, 43.6, 6.4], 'au'))
    # 輪に噛む大小の歯車（高さ違い）
    b += C.gear('g0', 'sw_gear0', (12.9384, 37.9885), 3.6, 5.9, 7.1, 'fe', teeth=8, hub_mat='au')
    b += C.gear('g1', 'sw_gear1', (-13.2478, 44.9885), 2.8, 5.9, 7.1, 'fe', teeth=6, hub_mat='au')
    return b


def model():
    return legs() + body() + head() + arms() + tongs() + hammer() + wheel()


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    boxes = model()
    check(boxes, C.MATS)
    r = build(boxes, C.MATS, C.bones('rewinder'), out / 'rewinder_F.geo.json', out / 'rewinder_F.png', 2,
              'geometry.rewinder_lowpoly', glow_png=out / 'rewinder_glow.png')
    print(r)
