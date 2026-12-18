# -*- coding: utf-8 -*-
"""骨鎧の野盗王（fort_warlord）の箱の模型のラフ（12/02、手順 1・組 other03）。
  python -I tools/models/mob/fort_warlord_final.py <出力フォルダ>
岩鯨の土地の奥のダンジョン「崩れた見張りの砦」の主（doc 55）。描画 1.9 倍。前は -Z。骨は今の geo のまま（大鉈は fore_r の中）。
形: 胸板の厚い大男が、岩鯨の頭骨を兜にかぶる（前へ長く突き出た上あご・helm_jaw の下あごが吠えると開く・頭の上に背びれの骨の板 3 枚）。
右肩だけ鯨の背骨を三重に重ねた大きな肩当てと骨の棘、左肩は毛皮。胸に肋骨の弧、腰に骨の角笛（左 +X、scream で左手が届く）。
色: 革の茶 / 骨の白 / 外套と腰布の暗い赤 / 毛皮の黒茶（野盗の頭の鉄の兜・眼帯とは別の影）。
光る所: 兜の額（と後ろ）に打ち込んだ岩鯨の青緑の石だけ。目の穴の奥は暗い赤（光らない）。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror, build  # noqa: E402
from ash_kit import draw, check, ramp, rod_x  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/fort_warlord_lowpoly.geo.json'

MATS = {
    'lt': {'ramp': ramp('#21150e', '#7a5236'), 'pat': 'leather', 'noise': 0.4},
    'bn': {'ramp': ramp('#5a5446', '#eee8d8'), 'pat': 'plain', 'noise': 0.4},
    'cl': {'ramp': ramp('#2a0c0a', '#94422d'), 'pat': 'cloth', 'noise': 0.4},
    'fu': {'ramp': ramp('#141110', '#6a5c4e'), 'pat': 'hair', 'noise': 0.5},
    'ir': {'ramp': ramp('#1a1a20', '#9a9aa2'), 'pat': 'metal', 'noise': 0.2},
    'sk': {'ramp': ramp('#3a2418', '#b08668'), 'pat': 'plain', 'noise': 0.3},
    'dk': {'ramp': ramp('#060505', '#1e1714'), 'pat': 'plain', 'noise': 0.2},
    'cc': {'ramp': ['#000000'] * 8, 'pat': 'clear'},
}
P = {
    'k': '#0a0706', 'd': '#3a3226', 'b': '#a89e88', 'W': '#f4f0e4', 'e': '#8a2216', 'E': '#c43a22',
    'G': '#7af0dc', 'g': '#2a9a8a', 'l': '#2a1a10', 'L': '#9a7046', 'r': '#5a1a12', 'R': '#a8482e',
    'f': '#1e1814', 'F': '#5a4c40', 'i': '#2a2a30', 'I': '#d8dce2', 'u': '#6a3a22',
}
GLOW = 'Gg'


def bone_plate(x, y, w, h):
    """骨の板: 上の縁が明るく、縦の古いひびと下の縁の影"""
    if y == 0:
        return 'W'
    if y == h - 1:
        return 'd'
    if x == (w * 2) // 5 and 1 < y < h - 2 and y % 3:
        return 'b'
    return '.'


def fur_edge(x, y, w, h):
    """毛皮: 下の縁を房に刻む（暗い）。上は明るい毛先"""
    if y >= h - 2 and (x // 2) % 2 == (1 if y == h - 1 else 0):
        return 'f'
    if y == 0 and x % 3 == 0:
        return 'F'
    return '.'


def warlord():
    b = []
    # ================= 腰（body）
    waist = Box('waist', 'body', [-7.6, 22.5, -5.2], [7.6, 31.0, 5.4], 'lt')
    belt = Box('belt', 'body', [-8.1, 25.2, -5.7], [8.1, 27.8, 5.9], 'lt')
    draw(belt, 'north', lambda x, y, w, h: 'l' if y in (0, h - 1) else 'L' if x % 6 == 0 else '.')
    draw(belt, 'south', lambda x, y, w, h: 'l' if y in (0, h - 1) else 'L' if x % 6 == 0 else '.')
    buckle = Box('buckle', 'body', [-1.8, 24.6, -6.4], [1.8, 28.4, -5.4], 'bn')
    draw(buckle, 'north', lambda x, y, w, h: 'k' if y == 2 and x in (1, 5) else 'k' if y == 5 and x in (2, 4) else '.')
    flap_f = Box('flap_f', 'body', [-4.2, 14.5, -5.6], [4.2, 25.5, -4.8], 'cl')
    flap_b = Box('flap_b', 'body', [-4.8, 14.0, 4.8], [4.8, 25.5, 5.6], 'cl')
    for x in (flap_f, flap_b):
        for f in ('north', 'south'):
            draw(x, f, lambda xx, y, w, h: 'R' if y == 0 else 'r' if xx in (1, w - 2) else ' ' if y >= h - 2 and (xx // 3) % 2 else '.')
    tas = Box('tasset_r', 'body', [-8.6, 17.5, -4.2], [-5.0, 25.6, 3.8], 'bn', rot=[0, 0, -8], pivot=[-6.0, 25.6, 0])
    for f in ('north', 'south', 'east', 'west'):
        draw(tas, f, bone_plate)
    b += [waist, belt, buckle, flap_f, flap_b, tas, mirror(tas, 'tasset_l')]
    # 角笛（左腰 +X。骨の角が後ろへ曲がり、口は鉄）
    horn = [
        rod_x('horn_a', 'body', [8.9, 24.6, -3.6], [8.9, 21.0, -1.0], 2.4, 2.4, 'bn'),
        rod_x('horn_b', 'body', [8.9, 21.4, -1.4], [8.9, 20.4, 2.6], 1.8, 1.8, 'bn'),
        rod_x('horn_c', 'body', [8.9, 20.6, 2.2], [8.9, 22.6, 4.6], 1.2, 1.2, 'bn'),
        Box('horn_mouth', 'body', [7.6, 24.2, -5.0], [10.2, 26.0, -2.4], 'ir'),
        Box('horn_strap', 'body', [7.9, 21.0, -0.6], [8.4, 27.6, 0.4], 'lt'),
    ]
    for x in horn[:3]:
        for f in ('east', 'west', 'north', 'south'):
            draw(x, f, lambda xx, y, w, h: 'd' if y % 3 == 2 else '.')
    b += horn

    # ================= 胸（torso）
    chest = Box('chest', 'torso', [-9.2, 30.0, -6.2], [9.2, 44.5, 6.8], 'lt')
    belly = Box('belly', 'torso', [-8.2, 28.0, -5.8], [8.2, 31.5, 6.0], 'lt')
    b += [chest, belly]
    sternum = Box('sternum', 'torso', [-1.3, 31.0, -7.2], [1.3, 43.5, -5.8], 'bn')
    draw(sternum, 'north', lambda x, y, w, h: 'd' if y % 4 == 3 else 'W' if y % 4 == 0 else '.')
    b.append(sternum)
    for i, y in enumerate((40.6, 37.0, 33.4)):
        rib = Box(f'rib_r{i}', 'torso', [-9.0 + i * 0.6, y, -7.0], [-1.0, y + 1.7, -5.9], 'bn', rot=[0, 0, 12 + i * 5], pivot=[-1.0, y + 0.85, -6.4])
        draw(rib, 'north', lambda x, yy, w, h: 'W' if yy == 0 else 'd' if yy == h - 1 else '.')
        b += [rib, mirror(rib, f'rib_l{i}')]
    mantle = Box('mantle', 'torso', [-10.6, 41.0, -7.2], [10.6, 46.6, 8.4], 'fu')
    for f in ('north', 'south', 'east', 'west'):
        draw(mantle, f, fur_edge)
    b.append(mantle)

    # ================= 頭（鯨の頭骨の兜）
    neck = Box('neck', 'head', [-3.6, 43.0, -4.2], [3.6, 48.4, 2.6], 'dk')
    cran = Box('cranium', 'head', [-6.2, 47.4, -6.6], [6.2, 57.0, 4.4], 'bn')

    def skull_front(x, y, w, h):
        # 目の穴 2 つ（暗い中に赤い目）と、額の青緑の石
        for cx in (3, w - 4):
            if abs(x - cx) <= 2 and 7 <= y <= 11:
                return 'E' if (abs(x - cx) == 0 and y == 9) else 'k'
            if abs(x - cx) == 3 and 7 <= y <= 11:
                return 'd'
        if w // 2 - 1 <= x <= w // 2 and 2 <= y <= 4:
            return 'G' if y == 3 else 'g'
        if y == 0:
            return 'W'
        return '.'
    draw(cran, 'north', skull_front)
    draw(cran, 'south', lambda x, y, w, h: ('G' if y == 6 else 'g') if w // 2 - 1 <= x <= w // 2 and 5 <= y <= 7 else 'd' if x == w // 2 and y > 9 else '.')
    for f in ('east', 'west'):
        draw(cran, f, lambda x, y, w, h: 'W' if y == 0 else 'd' if (x + y) % 11 == 0 else '.')
    snout = Box('snout', 'head', [-4.0, 48.8, -14.4], [4.0, 53.0, -6.0], 'bn')
    teeth_dn = lambda x, y, w, h: ('W' if x % 2 == 0 else 'k') if y == h - 1 else ('W' if x % 2 == 0 else '.') if y == h - 2 else 'W' if y == 0 else '.'
    for f in ('east', 'west'):
        draw(snout, f, teeth_dn)
    draw(snout, 'north', lambda x, y, w, h: 'k' if y == 2 and x in (3, w - 4) else teeth_dn(x, y, w, h))
    draw(snout, 'down', lambda x, y, w, h: 'W' if (x in (0, w - 1) and y % 2 == 0) or (y == 0 and x % 2 == 0) else 'k')
    cheek = Box('cheek_r', 'head', [-7.6, 46.4, -6.0], [-5.8, 52.4, 1.2], 'bn')
    draw(cheek, 'west', bone_plate)
    gap = Box('mouth_dark', 'head', [-3.0, 46.4, -9.8], [3.0, 49.2, -4.0], 'dk')
    b += [neck, cran, snout, cheek, mirror(cheek, 'cheek_l'), gap]
    # 頭の上の背びれの骨（3 枚、後ろへ低く）
    for i, (z0, z1, y1) in enumerate(((-4.6, -0.6, 65.0), (-0.9, 2.8, 62.0), (2.4, 5.6, 59.4))):
        fin = Box(f'fin{i}', 'head', [-0.75, 56.0, z0], [0.75, y1, z1], 'bn', rot=[-12, 0, 0], pivot=[0, 56.5, (z0 + z1) / 2])
        for f in ('east', 'west'):
            draw(fin, f, lambda x, y, w, h: 'W' if x == 0 or y == 0 else 'd' if x == w - 1 else '.')
        b.append(fin)
    # 下あご（helm_jaw。歯は上向き）
    jaw = Box('jaw', 'helm_jaw', [-3.6, 46.0, -12.8], [3.6, 48.8, 0.2], 'bn')
    teeth_up = lambda x, y, w, h: ('W' if x % 2 == 1 else 'k') if y == 0 else 'd' if y == h - 1 else '.'
    for f in ('east', 'west', 'north'):
        draw(jaw, f, teeth_up)
    draw(jaw, 'up', lambda x, y, w, h: 'W' if (x in (0, w - 1) and y % 2 == 1) else 'k')
    b.append(jaw)

    # ================= 外套（cape。下の縁は破れた透ける板）
    cape = Box('cape', 'cape', [-8.4, 17.0, 6.8], [8.4, 42.5, 8.0], 'cl')
    for f in ('north', 'south'):
        draw(cape, f, lambda x, y, w, h: 'R' if y == 0 else 'r' if x % 8 == 3 and y > 2 else '.')
    rag = Box('cape_rag', 'cape', [-8.4, 11.0, 7.4], [8.4, 17.2, 7.4], 'cc', rim=False)
    rag_fn = lambda x, y, w, h: 'r' if y < h - 1 - ((x * 7) % 5) * 2 else '.'
    draw(rag, 'north', rag_fn)
    draw(rag, 'south', lambda x, y, w, h: rag_fn(w - 1 - x, y, w, h))
    b += [cape, rag]

    # ================= 腕
    up_r = Box('arm_r_up', 'arm_r', [-14.2, 30.5, -3.6], [-7.0, 42.5, 3.6], 'lt')
    up_l = mirror(up_r, 'arm_l_up', 'arm_l')
    fo_r = Box('fore_r', 'fore_r', [-15.2, 21.0, -4.0], [-9.8, 31.6, 2.0], 'lt')
    brc_r = Box('bracer_r', 'fore_r', [-15.7, 22.4, -4.5], [-9.3, 27.4, 2.5], 'bn')
    for f in ('north', 'south', 'east', 'west'):
        draw(brc_r, f, lambda x, y, w, h: 'W' if y == 0 else 'd' if y == h - 1 or x % 5 == 2 else '.')
    fist_r = Box('fist_r', 'fore_r', [-15.8, 16.4, -4.6], [-9.2, 21.4, 2.4], 'sk')
    draw(fist_r, 'north', lambda x, y, w, h: 'd' if x % 3 == 2 and y < 4 else '.')
    b += [up_r, up_l, fo_r, brc_r, fist_r,
          mirror(fo_r, 'fore_l', 'fore_l'), mirror(brc_r, 'bracer_l', 'fore_l'), mirror(fist_r, 'fist_l', 'fore_l')]
    # 右肩: 鯨の背骨を三重に（大きく、外へ垂れる）+ 骨の棘 2 本
    p1 = Box('spaul_1', 'arm_r', [-16.6, 41.4, -5.4], [-6.0, 46.0, 5.4], 'bn', rot=[0, 0, 14], pivot=[-8.0, 43.0, 0])
    p2 = Box('spaul_2', 'arm_r', [-17.4, 38.2, -5.0], [-9.0, 42.0, 5.0], 'bn', rot=[0, 0, 20], pivot=[-8.0, 43.0, 0])
    p3 = Box('spaul_3', 'arm_r', [-17.8, 35.4, -4.4], [-11.6, 38.6, 4.4], 'bn', rot=[0, 0, 26], pivot=[-8.0, 43.0, 0])
    for x in (p1, p2, p3):
        for f in ('north', 'south', 'east', 'west', 'up'):
            draw(x, f, bone_plate)
    sp1 = Box('spike_1', 'arm_r', [-13.6, 45.0, -2.6], [-11.8, 52.0, -0.8], 'bn', rot=[0, 0, 18], pivot=[-12.7, 45.0, -1.7])
    sp2 = Box('spike_2', 'arm_r', [-13.0, 45.0, 1.4], [-11.4, 50.0, 3.0], 'bn', rot=[0, 0, 26], pivot=[-12.2, 45.0, 2.2])
    for x in (sp1, sp2):
        for f in ('north', 'south', 'east', 'west'):
            draw(x, f, lambda xx, y, w, h: 'W' if xx == 0 else 'd' if xx == w - 1 else '.')
    b += [p1, p2, p3, sp1, sp2]
    # 左肩: 毛皮の当てと革の帯
    fp = Box('fur_pad_l', 'arm_l', [6.6, 39.6, -4.6], [14.6, 45.4, 4.6], 'fu', rot=[0, 0, -10], pivot=[9.0, 43.0, 0])
    for f in ('north', 'south', 'east', 'west'):
        draw(fp, f, fur_edge)
    st = Box('strap_l', 'arm_l', [8.2, 35.0, -3.9], [13.4, 36.4, 3.9], 'lt')
    b += [fp, st]

    # ================= 大鉈（fore_r。拳を前へ抜ける柄から、刃が前下へ）
    grip = rod_x('cleaver_grip', 'fore_r', [-12.5, 21.0, 2.6], [-12.5, 16.2, -6.4], 1.6, 1.6, 'lt')
    draw(grip, 'east', lambda x, y, w, h: 'l' if y % 2 else '.')
    guard = rod_x('cleaver_guard', 'fore_r', [-12.5, 18.4, -3.6], [-12.5, 15.6, -7.2], 2.4, 3.8, 'bn')
    blade = rod_x('cleaver_blade', 'fore_r', [-12.5, 16.4, -6.6], [-12.5, -3.4, -14.4], 1.0, 8.6, 'ir')

    def blade_side(x, y, w, h):
        # 長い向き = 行。列の一端が刃（明るい）、他端が峰（暗い）。ところどころ刃こぼれと錆
        if x <= 1:
            return 'k' if (y % 11 == 7 and x == 0) else 'I'
        if x >= w - 2:
            return 'i'
        if (x * 3 + y * 5) % 23 == 0:
            return 'u'
        return '.'
    for f in ('east', 'west'):
        draw(blade, f, blade_side)
    draw(blade, 'north', lambda x, y, w, h: 'I')
    b += [grip, guard, blade]

    # ================= 脚
    th = Box('thigh_r', 'leg_r', [-7.8, 14.0, -3.4], [-1.6, 26.5, 3.4], 'lt')
    sh = Box('shin_r', 'leg_r_lo', [-8.2, 3.5, -3.6], [-2.2, 14.8, 2.8], 'fu')
    for f in ('north', 'south', 'east', 'west'):
        draw(sh, f, lambda x, y, w, h: 'l' if y % 5 == 2 else '.')
    boot = Box('boot_r', 'leg_r_lo', [-8.6, 0.0, -6.4], [-1.8, 4.8, 3.2], 'lt')
    draw(boot, 'north', lambda x, y, w, h: 'W' if y == h - 2 and x % 3 == 1 else '.')
    knee = Box('knee_r', 'leg_r_lo', [-7.8, 11.0, -4.8], [-2.6, 16.2, -3.2], 'bn')
    draw(knee, 'north', bone_plate)
    b += [th, sh, boot, knee, mirror(th, 'thigh_l', 'leg_l'), mirror(sh, 'shin_l', 'leg_l_lo'),
          mirror(boot, 'boot_l', 'leg_l_lo'), mirror(knee, 'knee_l', 'leg_l_lo')]
    return b


def art_pal(boxes):
    for x in boxes:
        x.art = {f: (ln, P, GLOW) for f, (ln, _, _) in x.art.items()}
    return boxes


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    m = art_pal(warlord())
    check(m, MATS)
    print(build(m, MATS, BONES, out / 'fort_warlord_F.geo.json', out / 'fort_warlord_F.png', 2,
                'geometry.fort_warlord_lowpoly', glow_png=out / 'fort_warlord_glow.png'))
