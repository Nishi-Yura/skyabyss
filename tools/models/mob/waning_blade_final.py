# -*- coding: utf-8 -*-
"""残月の剣守（waning_blade）の箱のラフ（12/02、手順 1 の組 moon05）。
  python -I tools/models/mob/waning_blade_final.py <出力フォルダ>
下弦の淵の主（doc 46 の 4.6「下弦の剣士」）。3 秒後ろを残像がなぞる剣士。三日月の薙ぎ・踏み込みの突き・飛ぶ三日月の刃。
形: 背の高い細身の鎧武者。顔のない銀の面、頭の左に大きな下弦の半輪の前立て。三枚の板の肩当て（両肩）、
膝下までの藍の垂れ。左肩から背へ外套が垂れ、裾は裂けて星の欠片になって散る。右手に反りの深い三日月の刀、左の腰に空の鞘。
左右非対称: 前立て・外套・鞘は左だけ（刀は右）。
色: 鎧は藍の黒 / 垂れと外套は藍 / 差し色は銀（面・前立て・板の縁・胸の欠けた月の印）/ 光る所は三日月の刀身だけ（淡い青白）。
前は -Z、左は -X、1 単位 = 2 画素。骨は今の geo のまま（刀は sword の骨）。
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror, build, seg  # noqa: E402
from ash_kit import draw, check, rod_x, rod_z, ramp  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/waning_blade_lowpoly.geo.json'

MATS = {
    'ar': {'ramp': ramp('#0c0c1c', '#565882'), 'pat': 'metal', 'noise': 0.2},
    'cb': {'ramp': ramp('#0a0d24', '#3a4888'), 'pat': 'cloth', 'noise': 0.2},
    'sv': {'ramp': ramp('#5a6074', '#f0f4fc'), 'pat': 'metal', 'noise': 0.15},
    'wr': {'ramp': ramp('#08080e', '#34344a'), 'pat': 'leather', 'noise': 0.2},
    'bl': {'ramp': ramp('#8cb8ff', '#ffffff'), 'noise': 0.05, 'glow': True},
    'cl': {'ramp': ['#000000'] * 8, 'pat': 'clear'},
}
P = {
    'k': '#05050c', 'd': '#141428', 'm': '#262a4a', 'w': '#5a6494', 'W': '#8c98c8',
    'c': '#1a2250', 'C': '#3a4888',
    's': '#a8b0c4', 'S': '#f0f4fc', 'x': '#5a6074',
    'g': '#a8c8ff', 'G': '#ffffff',
}


def rim(fn=None):
    """板の縁: 上と脇に銀の細い線"""
    def f(x, y, w, h):
        if y == 0:
            return 'S'
        if x in (0, w - 1):
            return 's'
        return fn(x, y, w, h) if fn else '.'
    return f


def moon_mark(x, y, w, h):
    """欠けた月の印（左から光る下弦。右上が欠ける）"""
    cx, cy, r = w / 2 - 0.5, h / 2 - 0.5, min(w, h) / 2 - 1.5
    d = (x - cx) ** 2 + (y - cy) ** 2
    d2 = (x - cx - r * 0.7) ** 2 + (y - cy + r * 0.3) ** 2
    if d <= r * r and d2 > (r * 0.85) ** 2:
        return 'S' if d > (r - 1.2) ** 2 else 's'
    if r * r < d <= (r + 1) ** 2 and d2 > (r * 0.85) ** 2:
        return 'x'
    return '.'


def model():
    b = []
    # ---- 腰と垂れ（body）
    b.append(Box('hips', 'body', [-4.6, 23.6, -2.8], [4.6, 29.0, 2.8], 'ar'))
    belt = Box('belt', 'body', [-4.9, 26.6, -3.1], [4.9, 28.2, 3.1], 'wr')
    b.append(belt)
    tas = lambda x, y, w, h: ('S' if y == 0 else 'C' if x in (0, w - 1) else 'k' if y == h - 1 else
                              'm' if x % 6 == 3 else '.')
    for nm, frm, to, rx in (('tasset_fl', [-4.6, 9.0, -3.6], [-0.2, 27.0, -2.9], -6), ('tasset_fr', [0.2, 9.0, -3.6], [4.6, 27.0, -2.9], -6),
                            ('tasset_bl', [-4.6, 8.0, 2.9], [-0.2, 27.0, 3.6], 6), ('tasset_br', [0.2, 8.0, 2.9], [4.6, 27.0, 3.6], 6)):
        t = Box(nm, 'body', frm, to, 'cb', rot=[rx, 0, 0], pivot=[(frm[0] + to[0]) / 2, 27.0, (frm[2] + to[2]) / 2])
        for f in ('north', 'south'):
            draw(t, f, tas, P)
        b.append(t)
    for nm, x0, x1 in (('tasset_sl', -5.4, -4.7), ('tasset_sr', 4.7, 5.4)):
        t = Box(nm, 'body', [x0, 12.0, -2.6], [x1, 27.0, 2.6], 'cb', rot=[0, 0, 6 if x0 < 0 else -6], pivot=[(x0 + x1) / 2, 27.0, 0])
        for f in ('east', 'west'):
            draw(t, f, tas, P)
        b.append(t)
    # 空の鞘（左の腰から後ろ下へ。口は銀）
    b.append(seg('scabbard', 'body', [-5.6, 25.4, -2.0], [-7.4, 13.0, 9.0], 1.4, 1.8, 'wr'))
    b.append(seg('scab_mouth', 'body', [-5.5, 26.2, -2.6], [-5.8, 24.6, -1.0], 2.0, 2.4, 'sv'))
    b.append(seg('scab_tip', 'body', [-7.2, 14.0, 8.2], [-7.5, 12.6, 9.6], 1.7, 2.1, 'sv'))
    # ---- 胴（chest）: 細い胴に胸の板。前と背に欠けた月の印
    b.append(Box('waist', 'chest', [-4.0, 28.8, -2.6], [4.0, 32.4, 2.6], 'ar'))
    b.append(Box('torso', 'chest', [-5.2, 32.0, -3.0], [5.2, 44.6, 3.0], 'ar'))
    bp = Box('breast', 'chest', [-4.6, 34.4, -3.9], [4.6, 43.8, -2.9], 'ar')
    draw(bp, 'north', rim(moon_mark), P)
    bk = Box('backplate', 'chest', [-4.6, 34.4, 2.9], [4.6, 43.8, 3.9], 'ar')
    draw(bk, 'south', rim(moon_mark), P)
    b += [bp, bk]
    b.append(Box('collar', 'chest', [-3.4, 43.8, -3.0], [3.4, 46.6, 3.0], 'ar'))
    # ---- 頭: 細い兜と顔のない銀の面。左に下弦の半輪の前立て
    b.append(Box('helm', 'head', [-3.4, 46.0, -3.4], [3.4, 53.6, 3.6], 'ar'))
    b.append(Box('helm_top', 'head', [-2.8, 53.4, -2.8], [2.8, 55.0, 3.0], 'ar'))
    b.append(Box('helm_ridge', 'head', [-0.5, 53.0, -3.6], [0.5, 55.6, 3.8], 'sv'))
    for nm, x0, x1 in (('neckguard_l', -4.2, -3.2), ('neckguard_r', 3.2, 4.2)):
        b.append(Box(nm, 'head', [x0, 45.6, -2.8], [x1, 50.2, 3.8], 'ar', rot=[0, 0, -10 if x0 < 0 else 10], pivot=[(x0 + x1) / 2, 50.2, 0]))
    face = Box('face', 'head', [-2.9, 46.4, -4.2], [2.9, 52.6, -3.3], 'sv')
    draw(face, 'north', lambda x, y, w, h: ('S' if y == 0 else 'x' if x == w // 2 and 3 < y < h - 2 else
                                            '.'), P)
    b.append(face)
    arc = [(-3.2, 49.0), (-6.6, 51.0), (-8.4, 55.0), (-8.2, 59.4), (-6.2, 63.0), (-3.4, 65.0)]
    for i in range(len(arc) - 1):
        (ax, ay), (bx, by) = arc[i], arc[i + 1]
        dx, dy = bx - ax, by - ay
        L = math.hypot(dx, dy)
        ex, ey = dx / L * 0.4, dy / L * 0.4
        t = 2.0 - i * 0.25
        r = rod_z(f'crest{i}', 'head', [ax - ex, ay - ey, 0.2], [bx + ex, by + ey, 0.2], 1.0, t, 'sv')
        draw(r, 'north', lambda x, y, w, h: 'x' if y == h - 1 else '.', P)
        draw(r, 'south', lambda x, y, w, h: 'x' if y == h - 1 else '.', P)
        b.append(r)
    # ---- 腕（左 = -X）。肩当ては三枚の板（両肩）
    for k in range(3):
        p = Box(f'paul{k}_l', 'arm_l', [-11.4 + k * 0.5, 43.4 - k * 2.2, -3.4], [-5.8 - k * 0.2, 45.2 - k * 2.2, 3.4], 'ar',
                rot=[0, 0, 16 + k * 8], pivot=[-6.2, 44.6 - k * 2.2, 0])
        draw(p, 'up', lambda x, y, w, h: 'S' if y in (0, h - 1) or x in (0, w - 1) else '.', P)
        draw(p, 'west', rim(), P)
        draw(p, 'north', rim(), P)
        draw(p, 'south', rim(), P)
        b.append(p)
    b.append(Box('upper_l', 'arm_l', [-10.2, 33.4, -1.5], [-7.2, 43.6, 1.5], 'ar'))
    b.append(Box('fore_l', 'fore_l', [-11.8, 24.6, -1.7], [-8.6, 34.0, 1.7], 'ar'))
    vb = Box('vamb_l', 'fore_l', [-12.2, 27.0, -2.0], [-8.2, 31.6, 2.0], 'ar')
    for f in ('west', 'north', 'south', 'east'):
        draw(vb, f, rim(), P)
    b += [vb, Box('hand_l', 'fore_l', [-11.8, 21.6, -1.5], [-8.8, 24.9, 1.5], 'ar')]
    # 右腕（鏡）。前腕と手は fore_r
    by = {x.name: x for x in b}
    for src in ('paul0_l', 'paul1_l', 'paul2_l', 'upper_l'):
        b.append(mirror(by[src], src[:-2] + '_r', 'arm_r'))
    for src in ('fore_l', 'vamb_l', 'hand_l'):
        b.append(mirror(by[src], src[:-2] + '_r', 'fore_r'))
    # ---- 三日月の刀（sword の骨）: 柄は手を前後に貫き、刀身は前へ沈んでから大きく反り上がる
    b.append(rod_x('grip', 'sword', [10.4, 23.2, 1.6], [10.4, 23.2, -4.6], 1.1, 1.1, 'wr'))
    b.append(Box('tsuba', 'sword', [9.2, 21.9, -5.2], [11.6, 24.5, -4.5], 'sv'))
    blade = [(23.0, -4.8), (22.2, -10.5), (22.4, -16.4), (24.0, -21.8), (27.0, -26.0), (30.6, -28.4)]
    for i in range(len(blade) - 1):
        (ay, az), (by_, bz) = blade[i], blade[i + 1]
        dy, dz = by_ - ay, bz - az
        L = math.hypot(dy, dz)
        ey, ez = dy / L * 0.35, dz / L * 0.35
        d = 3.0 - i * 0.4
        bl = rod_x(f'blade{i}', 'sword', [10.4, ay - ey, az - ez], [10.4, by_ + ey, bz + ez], 0.6, d, 'bl')
        # 峰（外側の縁）は少し暗い線、刃（内側）は白
        # east と west は Z の向きが逆なので、west は x を返す
        draw(bl, 'east', lambda x, y, w, h: 'g' if x == 0 else 'G' if x == w - 1 else '.', P, 'gG')
        draw(bl, 'west', lambda x, y, w, h: 'G' if x == 0 else 'g' if x == w - 1 else '.', P, 'gG')
        b.append(bl)
    # ---- 脚（左 = -X。右は鏡）: 腿 → 膝の板 → 脛当て → 尖った足
    b.append(Box('thigh_l', 'leg_l', [-5.4, 13.6, -2.2], [-1.4, 26.4, 2.2], 'ar'))
    kn = Box('knee_l', 'leg_l', [-5.7, 12.4, -3.2], [-1.1, 16.0, -1.6], 'ar')
    draw(kn, 'north', rim(), P)
    b.append(kn)
    gr = Box('greave_l', 'shin_l', [-5.5, 1.6, -2.6], [-1.7, 14.2, 2.0], 'ar')
    draw(gr, 'north', rim(lambda x, y, w, h: 'm' if x == w // 2 and y > 2 else '.'), P)
    b.append(gr)
    b.append(Box('foot_l', 'shin_l', [-5.7, 0.0, -5.4], [-1.5, 2.2, 2.4], 'ar'))
    b.append(seg('toe_l', 'shin_l', [-3.6, 1.0, -5.0], [-3.6, 0.6, -7.0], 1.6, 3.0, 'sv'))
    by = {x.name: x for x in b}
    for src in ('thigh_l', 'knee_l'):
        b.append(mirror(by[src], src[:-2] + '_r', 'leg_r'))
    for src in ('greave_l', 'foot_l', 'toe_l'):
        b.append(mirror(by[src], src[:-2] + '_r', 'shin_r'))
    # ---- 外套（cape の骨）: 左肩から背へ。裾は裂けて星の欠片へ薄れる
    b.append(Box('cape_sh', 'cape', [-9.8, 41.0, -2.6], [-3.6, 45.4, 3.6], 'cb', rot=[0, 0, 12], pivot=[-5.0, 44.0, 0]))
    cp = Box('cape', 'cape', [-10.4, 16.0, 3.8], [1.8, 45.0, 4.8], 'cb', rot=[10, 0, 5], pivot=[-3.0, 44.0, 4.2])
    draw(cp, 'south', lambda x, y, w, h: 'C' if x in (0, w - 1) else 'k' if x % 7 == 3 and y > h * 0.4 else '.', P)
    b.append(cp)
    tear = [
        'ccccccccccccccccccccccc',
        'cccccccc.ccccccccc.cccc',
        'ccccc.cc..cccccc.c..ccc',
        'cc.cc..c...ccc.c....cc.',
        'c..c...c....c..c.....c.',
        'c..c....W....c.......c.',
        'c......WSW...........W.',
        '........W...S.......WSW',
        '...S..........W......W.',
        '..SSS........WSW.......',
        '...S..........W....S...',
        '.........W.............',
        '........WSW.....S......',
        '.........W.............',
    ]
    b.append(Box('cape_tear', 'cape', [-10.4, 2.0, 4.6], [1.8, 16.2, 4.6], 'cl', rim=False, rot=[10, 0, 5], pivot=[-3.0, 44.0, 4.2],
                 art={'south': (tear, P, ''), 'north': ([l[::-1] for l in tear], P, '')}))
    return b


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    m = model()
    check(m, MATS)
    r = build(m, MATS, BONES, out / 'waning_blade_F.geo.json', out / 'waning_blade_F.png', 2,
              'geometry.waning_blade_lowpoly', glow_png=out / 'waning_blade_glow.png')
    print(r)
