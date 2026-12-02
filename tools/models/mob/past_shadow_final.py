# -*- coding: utf-8 -*-
"""前の私の影（past_shadow）の箱のラフ（12/02、手順 1 の組 moon03）。
  python -I tools/models/mob/past_shadow_final.py <出力フォルダ>
深み（doc 36 の 4.1 C 濡れた影）の敵。人の歩いた道を 3 秒遅れでなぞり、殴られると鏡のように殴り返す。
前は +Z（アニメ mirror が arm_r を X +110 に上げる = 前へ。arm_r は x -3.2 なので前 +Z で右手が -X）。骨は今の geo のまま。
形: 人と同じ比率の痩せた影。腕だけ少し長く手先が膝まで垂れる。頭から肩へ濡れて垂れた髪の房・首に千切れた襟巻き（背へ流れる）・
足もとは溶けて広がる水たまり。体じゅうを上から下へ流れる濡れた筋。
色: 体は墨の青黒（縁に濡れた明るい線）/ 差し色は色の抜けた赤い襟巻き（前の私が巻いていた物）/ 光る所は指先から落ちる滴だけ（淡い水色）。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror, build  # noqa: E402
from ash_kit import draw, check, rod_z  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/past_shadow_lowpoly.geo.json'

MATS = {
    'ink': {'ramp': ['#05060a', '#090b12', '#0e111b', '#141926', '#1b2232', '#242d41', '#323d55', '#4a5876'], 'pat': 'plain', 'noise': 0.3},
    'in2': {'ramp': ['#030407', '#06070c', '#0a0c13', '#0f121c', '#151a27', '#1c2333', '#273044', '#3a4560'], 'pat': 'plain', 'noise': 0.2},
    'sc': {'ramp': ['#1e0c0d', '#2a1012', '#381517', '#471b1c', '#562322', '#652c28', '#74372f', '#844438'], 'pat': 'cloth', 'noise': 0.3},
    'cl': {'ramp': ['#000000'] * 8, 'pat': 'clear'},
    'clp': {'ramp': ['#0a0c13'] * 8, 'pat': 'clear'},
}
P = {
    'k': '#020306', 'd': '#0c0f18', 'm': '#1b2232', 'w': '#3c4a66', 'W': '#6c82aa',
    'g': '#7fd8ee', 'G': '#d8fbff',
    'r': '#5a2522', 'R': '#7e3a31', 'x': '#2a1012',
}

# 流れる筋の列（列ごとの長さ。0 は筋なし）
STREAK = [0, 5, 0, 0, 9, 0, 3, 0, 0, 12, 0, 0, 6, 0, 2, 0, 0, 8, 0, 0, 4, 0, 11, 0]


def streaks(top_light=True):
    def fn(x, y, w, h):
        L = STREAK[x % len(STREAK)]
        if L and y < min(L, h - 1):
            return 'W' if y == L - 1 else 'w' if y % 3 != 2 else '.'
        return '.'
    return fn


def drip_plate(seed=0, lit=True, cols=((1, 5), (3, 8), (5, 4))):
    """垂れる滴（透ける板）。lit なら先の 'g' 'G' が光る、でなければ濡れた明るい色"""

    def fn(x, y, w, h):
        for cx, ln in cols:
            if x == (cx + seed) % w:
                if y < ln - 2:
                    return 'm'
                if y < ln:
                    return 'g' if lit else 'w'
                if y == ln:
                    return 'G' if lit else 'W'
        return ' '
    return fn


def model():
    b = []
    # ---- 胴: 痩せた人の胴。胸が少し前（+Z）へ、肩が落ちる
    torso = Box('torso', 'body', [-3.4, 12.0, -1.6], [3.4, 22.2, 1.6], 'ink')
    for f in ('east', 'west', 'north', 'south'):
        draw(torso, f, streaks(), P)
    b.append(torso)
    chest = Box('chest', 'body', [-3.0, 16.4, 1.4], [3.0, 21.6, 2.2], 'ink')
    draw(chest, 'south', lambda x, y, w, h: 'w' if (x in (2, w - 3) and y > 2) else '.', P)
    b.append(chest)
    b.append(Box('hips', 'body', [-3.2, 11.6, -1.4], [3.2, 13.6, 1.4], 'in2'))
    # 襟巻き: 首を巻く輪と、背（-Z）へ流れる千切れた尾
    scarf = Box('scarf', 'body', [-2.8, 21.4, -2.0], [2.8, 23.0, 2.0], 'sc')
    for f in ('east', 'west', 'north', 'south'):
        draw(scarf, f, lambda x, y, w, h: 'R' if y == 0 and x % 3 == 0 else 'x' if y == h - 1 and x % 4 == 1 else '.', P)
    b.append(scarf)
    tail = [
        'RRrr....',
        'rRrr....',
        '.rRr....',
        '.rrR....',
        '..rRr...',
        '..rrR...',
        '...rRr..',
        '...rrR..',
        '....rRr.',
        '....r.r.',
        '.....r..',
        '.....r..',
    ]
    b.append(Box('scarf_tail', 'body', [-0.6, 11.0, -2.1], [5.4, 22.0, -2.1], 'cl', rim=False, rot=[-24, 0, 8], pivot=[1.2, 22.0, -2.0],
                 art={'north': (tail, P, ''), 'south': ([ln[::-1] for ln in tail], P, '')}))
    # ---- 頭: 人の頭より少し小さく、濡れて垂れた髪の房が前と脇へ
    head = Box('head', 'head', [-2.5, 22.0, -2.0], [2.5, 27.0, 2.8], 'ink')
    face = [
        'mmmmmmmmmm',
        'mmmmmmmmmm',
        'mdddmmdddm',
        'mmmmmmmmmm',
        'mdWdmmdWdm',
        'mddkmmkddm',
        'mmmmmmmmmm',
        'mmmmddmmmm',
        'mmmmmmmmmm',
        'mmmmmmmmmm',
    ]
    head.art['south'] = (face, P, '')
    b.append(head)
    hair_f = Box('hair_front', 'head', [-2.7, 25.2, 2.2], [2.7, 27.4, 3.1], 'in2')
    draw(hair_f, 'south', lambda x, y, w, h: 'w' if x % 3 == 1 and y < 2 else '.', P)
    b.append(hair_f)
    b.append(Box('hair_top', 'head', [-2.7, 26.8, -2.3], [2.7, 27.6, 3.1], 'in2'))
    b.append(Box('hair_back', 'head', [-2.7, 21.8, -2.8], [2.7, 27.4, -1.6], 'in2'))
    # 脇へ垂れる房（左右）: 頭の脇から肩の下まで、先は滴の板
    lock = rod_z('lock_l', 'head', [2.4, 27.6, 0.2], [3.3, 19.6, 0.2], 2.6, 1.1, 'in2')
    lock_tip = Box('lock_tip_l', 'head', [3.2, 15.8, -1.1], [3.2, 20.2, 1.5], 'cl', rim=False)
    draw(lock_tip, 'east', drip_plate(1, False), P)
    draw(lock_tip, 'west', drip_plate(1, False), P)
    b += [lock, lock_tip]
    # 後ろ髪: 背へ垂れる濡れた房（透ける板）
    hb = ['mmmmmmmmmmmm', 'mmmmmmmmmmmm', 'mmmmmmmmmmmm', 'mm.mmmm.mmmm', 'mm.mm.m.mm.m', 'm..mm...m..m',
          'm...m...m...', 'm.......m...', 'w.......w...', 'W.......W...']
    b.append(Box('hair_tail', 'head', [-2.6, 17.0, -2.85], [2.6, 22.4, -2.85], 'cl', rim=False,
                 art={'north': (hb, P, ''), 'south': ([ln[::-1] for ln in hb], P, '')}))
    # 腰から下へ滴る裾（前後と脇の透ける板）
    hem = ['mmmmmmmmmmmmmm', 'mm.mmm.mmmm.mm', 'm..m.m..m.m..m', 'm....m....m...', '.....w....w...', '..........W...']
    for nm, frm, to, f in (('hem_f', [-3.4, 8.6, 1.65], [3.4, 12.2, 1.65], 'south'), ('hem_b', [-3.4, 8.6, -1.65], [3.4, 12.2, -1.65], 'north')):
        bx = Box(nm, 'body', frm, to, 'cl', rim=False)
        bx.art = {'south': (hem if f == 'south' else [ln[::-1] for ln in hem], P, ''), 'north': ([ln[::-1] for ln in hem] if f == 'south' else hem, P, '')}
        b.append(bx)
    # 前の房の先の滴（透ける板）
    fringe = ['m.m..m.m..', 'm.m..m.m..', 'w....w....', 'W.........']
    b.append(Box('fringe', 'head', [-2.5, 23.2, 3.15], [2.5, 25.2, 3.15], 'cl', rim=False,
                 art={'south': (fringe, P, ''), 'north': ([ln[::-1] for ln in fringe], P, '')}))
    # ---- 腕（左 = +X。右は鏡）: 肩の丸み → 長い腕を少し外へ → 垂れる手
    sh = Box('shoulder_l', 'arm_l', [2.4, 19.4, -1.5], [4.6, 22.4, 1.5], 'ink')
    arm = rod_z('arm_up_l', 'arm_l', [3.6, 21.0, 0], [4.7, 9.6, 0], 2.6, 2.2, 'ink')
    for f in ('north', 'south', 'up', 'down'):
        draw(arm, f, lambda x, y, w, h: 'w' if (y in (1, 2) and x % 5 == 2) else '.', P)
    hand = Box('hand_l', 'arm_l', [3.6, 7.0, -1.3], [5.8, 10.0, 1.3], 'in2')
    LC = ((0, 14), (2, 22), (4, 9), (5, 17))
    drip = Box('drip_l', 'arm_l', [4.7, 0.6, -1.3], [4.7, 7.2, 1.3], 'cl', rim=False)
    draw(drip, 'east', drip_plate(0, True, LC), P, 'gG')
    draw(drip, 'west', drip_plate(0, True, LC), P, 'gG')
    drip2 = Box('drip2_l', 'arm_l', [3.6, 1.4, 0.0], [5.8, 7.2, 0.0], 'cl', rim=False)
    draw(drip2, 'north', drip_plate(1, True, ((0, 10), (3, 16))), P, 'gG')
    draw(drip2, 'south', drip_plate(1, True, ((0, 10), (3, 16))), P, 'gG')
    b += [sh, arm, hand, drip, drip2]
    # ---- 脚（左 = +X。右は鏡）: 上は胴へ 1.5 沈める。足は溶けて水たまりへ
    leg = Box('leg_l', 'leg_l', [0.2, 1.4, -1.3], [3.0, 13.4, 1.3], 'ink')
    for f in ('east', 'west', 'north', 'south'):
        draw(leg, f, lambda x, y, w, h: 'w' if (x % 4 == 1 and y < 6 + (x % 3) * 3) else '.', P)
    foot = Box('foot_l', 'leg_l', [-0.1, 0.0, -1.7], [3.4, 1.6, 2.2], 'in2')
    flare = Box('flare_l', 'leg_l', [-0.6, 0.0, -2.4], [3.9, 0.7, 2.9], 'in2')
    b += [leg, foot, flare]
    out = []
    for x in b:
        out.append(x)
    by = {x.name: x for x in b}
    pairs = {'lock_l': ('lock_r', 'head'), 'lock_tip_l': ('lock_tip_r', 'head'), 'shoulder_l': ('shoulder_r', 'arm_r'), 'arm_up_l': ('arm_up_r', 'arm_r'),
             'hand_l': ('hand_r', 'arm_r'), 'drip_l': ('drip_r', 'arm_r'), 'drip2_l': ('drip2_r', 'arm_r'), 'leg_l': ('leg_r', 'leg_r'), 'foot_l': ('foot_r', 'leg_r'), 'flare_l': ('flare_r', 'leg_r')}
    for src, (nm, bone) in pairs.items():
        out.append(mirror(by[src], nm, bone))
    # 足もとの水たまり（root。動かない薄い板）
    pud = Box('puddle', 'root', [-5.2, 0.05, -3.8], [5.2, 0.05, 4.2], 'clp', rim=False)
    draw(pud, 'up', lambda x, y, w, h: ' ' if ((x - w / 2 + 0.5) ** 2 / (w / 2) ** 2 + (y - h / 2 + 0.5) ** 2 / (h / 2) ** 2) > 1 else
         'w' if ((x - w / 2 + 0.5) ** 2 / (w / 2) ** 2 + (y - h / 2 + 0.5) ** 2 / (h / 2) ** 2) > 0.75 else 'd', P)
    out.append(pud)
    return out


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    m = model()
    check(m, MATS)
    r = build(m, MATS, BONES, out / 'past_shadow_F.geo.json', out / 'past_shadow_F.png', 2,
              'geometry.past_shadow_lowpoly', glow_png=out / 'past_shadow_glow.png')
    print(r)
