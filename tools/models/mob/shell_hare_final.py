# -*- coding: utf-8 -*-
"""殻背の兎（shell_hare）の箱の模型（12/02、手順 1 の設計ファイル）。
  python -I tools/models/mob/shell_hare_final.py <出力フォルダ>
新月の谷の敵（doc 46 の 4.3、選んだ案 B 欠けた三日月の兎）。群れで星の穴の巣を守り、近くは後ろ足で蹴り、離れると高く跳んで
宙で裏返り、三日月の殻を下にして落ちて押し潰す。前は -Z、左（ear_l・arm_l・leg_l）は -X、1 単位 = 1 画素。骨は今の geo のまま。
形: 背に厚い三日月の殻板（肩から尻へ大きく弧を描き、角は下へ。前の角は欠けて短い）・縁は銀・面にあばたの穴。
丸い胴と大きな後ろの腿・長い後ろ足・小さな前足・立った長い耳（先に星の光）・白い丸い尾。
色: 月の岩の灰の毛 / 腹と尾は淡い灰白 / 殻は暗い玄武岩の灰にあばた、縁の線は銀 / 目は黒。光る所は耳の先の星だけ。
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror, build, darken  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/shell_hare_lowpoly.geo.json'

MATS = {
    'fu': {'ramp': ['#7d8390', '#8b919d', '#999fab', '#a7adb8', '#b5bac4', '#c3c7d0', '#d0d4db', '#dde0e6'], 'pat': 'hair', 'noise': 0.2},  # 12/02 手順 2: まだらを弱めた
    'lt': {'ramp': ['#9aa0aa', '#a8aeb7', '#b5bbc3', '#c2c7ce', '#cdd1d7', '#d7dae0', '#e0e3e8', '#e9ebef'], 'pat': 'plain', 'noise': 0.3},
    'sh': {'ramp': ['#232833', '#2c323e', '#363c49', '#404755', '#4b5261', '#565e6e', '#62697a', '#6e7687'], 'pat': 'plain', 'noise': 0.2},  # stone の点はざらつくので、あばたは絵で 2 か所に
    'ag': {'ramp': ['#7d8594', '#8f97a5', '#a1a9b6', '#b3bac5', '#c4cad3', '#d3d8df', '#e1e5ea', '#eef1f4'], 'pat': 'metal', 'noise': 0.2},
    'dk': {'ramp': ['#0f1118', '#14171f', '#1a1d26', '#1f232d', '#252934', '#2b2f3b', '#313642', '#373c49'], 'pat': 'plain', 'noise': 0.2},
    'st': {'ramp': ['#6fa6e8', '#7eb2ee', '#8dbdf3', '#9cc8f7', '#acd3fa', '#bcdcfc', '#cde6fe', '#e0f0ff'], 'pat': 'plain', 'noise': 0.2, 'glow': True},
}

P = {
    'k': '#0f1118', 'f': '#b5bac4', 'F': '#d0d4db', 'd': '#8b919d', 'l': '#cdd1d7', 'L': '#e9ebef',
    's': '#404755', 'S': '#565e6e', 'c': '#232833', 'a': '#d3d8df', 'A': '#eef1f4', 'p': '#a9b7cc',
    'e': '#9cc8f7', 'E': '#e0f0ff',
}

# 殻の外の面（上）: 両の縁は銀の線、真ん中にあばたの穴。幅 5 の面へ
CRATER_UP = [
    ['aSsSa', 'asSca', 'aSsSa'],
    ['asSsa', 'acsSa', 'asSsa'],
    ['aSsca', 'aSssa', 'asSSa'],
]
# 頭の前（4 x 3）: 黒い目は脇へ寄せ、鼻は淡い
HEAD_N = ['ffff', 'kffk', 'flLf']
# 頭の横（4 x 3、東の面。右が前）
HEAD_E = ['dfff', 'ffkf', 'llll']
# 耳の外と内（1 x 6・内は淡い青灰）
EAR_IN = ['p', 'p', 'p', 'p', 'l', 'l']
# 星の先（2 x 2）
STAR = ['Ee', 'eE']


def crescent(stage=0):
    """三日月の殻: 中心から角度ごとに箱を並べて弧にする。厚さは頂で厚く角で細い。前の角（負の角）は欠けて短い"""
    cy, cz = 2.3, 0.8          # 弧の中心（y, z）
    r_in = 3.5                  # 内の半径（胴の背へ少し沈む）
    out = []
    angs = [-55 + 12.7 * k for k in range(11)]
    for i, a in enumerate(angs):
        t = math.radians(a)
        thick = 1.0 + 3.4 * math.cos(math.radians(a * 1.05)) ** 2   # 頂で 4.4、角で 1.2
        half_w = 1.5 + 0.8 * math.cos(t)                            # 頂で 2.3、角で 1.7
        r_mid = r_in + thick / 2
        py = cy + r_mid * math.cos(t)
        pz = cz + r_mid * math.sin(t)
        seg = 2 * r_mid * math.sin(math.radians(6.35)) + 0.35          # 隣と重ねる
        uw, ud = max(1, int(round(2 * half_w))), max(1, int(round(seg)))
        # 12/02 手順 2: 規則のまだらと縁の縞をやめ、あばたは 3 番と 7 番の 2 か所だけ
        art = {'up': ([''.join('a' if x in (0, uw - 1) else ('c' if i in (3, 7) and abs(x - uw // 2) <= 0 and y == ud // 2 else 's') for x in range(uw)) for y in range(ud)], P, '')}
        rim = ['a' * 9, 'S' * 9, 'S' * 9, 's' * 9, 's' * 9]
        art['east'] = ([ln[:max(1, int(round(seg)))] for ln in rim[:max(1, int(round(thick)))]], P, '')
        art['west'] = art['east']
        if stage >= 2 and i in (8, 9):
            continue   # 崩れ: 殻の後ろが割れて欠ける
        out.append(Box(f'moon_{i}', 'shell', [-half_w, py - thick / 2, pz - seg / 2], [half_w, py + thick / 2, pz + seg / 2], 'sh',
                       rot=[-a, 0, 0], pivot=[0, py, pz], art=art, rim=False))  # 節ごとの縁取りは縞に見えた（12/02）
    # 前の角の欠け: 細い折れ口（銀の縁が見える）
    a = -68
    t = math.radians(a)
    py, pz = cy + (r_in + 0.5) * math.cos(t), cz + (r_in + 0.5) * math.sin(t)
    out.append(Box('moon_chip', 'shell', [-1.4, py - 0.5, pz - 0.7], [1.4, py + 0.5, pz + 0.7], 'ag', rot=[-a, 0, 0], pivot=[0, py, pz]))
    # 後ろの角の先: 銀の尖り
    a = 88
    t = math.radians(a)
    py, pz = cy + (r_in + 0.5) * math.cos(t), cz + (r_in + 0.5) * math.sin(t)
    if stage >= 2:
        pz += 1.6   # 崩れ: 先は割れて離れ、浮く
    out.append(Box('moon_tip', 'shell', [-1.0, py - 0.5, pz - 1.0], [1.0, py + 0.5, pz + 1.0], 'ag', rot=[-a, 0, 25 if stage >= 2 else 0], pivot=[0, py, pz]))  # 崩れの先は傾く（12/02 Blockbench）
    # 歪み・崩れ: 殻の頂に光る割れ目（段ごとに長く）
    if stage >= 1:
        crack = (4, 5, 6) if stage == 1 else (2, 3, 4, 5, 6, 7)
        for x in out:
            if x.name in [f'moon_{k}' for k in crack]:
                w = max(1, int(round(x.size()[0])))
                x.decals = {'up': [(w // 2, 0, 'st', 3)]}
    return out


def hare(stage=0):
    """stage 0〜2 = 形 1 元・2 歪み・3 崩れ（doc 36 §4.2）。歪み: 暗く、殻の頂に光る割れ目。崩れ: さらに暗く、割れ目が伸び、殻の後ろが欠けて先が浮く（12/02 手順 2）"""
    b = [
        # 胴: 丸い。胸は小さく、腰が大きい
        Box('torso', 'body', [-2.3, 1.8, -3.6], [2.3, 6.0, 3.4], 'fu',
            art={'up': (['fffff', 'fdfff', 'ffdff', 'fffff', 'fdfdf', 'fffff', 'fffff'], P, '')}),
        Box('rump', 'body', [-2.7, 1.8, 0.8], [2.7, 5.8, 4.8], 'fu'),
        Box('belly', 'body', [-1.9, 1.4, -3.2], [1.9, 1.8, 3.6], 'lt'),
        Box('chest', 'body', [-1.6, 2.2, -4.2], [1.6, 5.2, -3.4], 'lt'),
        Box('tail', 'body', [-1.0, 3.2, 4.6], [1.0, 5.2, 6.0], 'lt'),
        # 頭: 小さく丸い。短い鼻づら・脇の目
        Box('skull', 'head', [-1.8, 4.4, -6.2], [1.8, 7.4, -2.6], 'fu',
            art={'north': (HEAD_N, P, ''), 'east': (HEAD_E, P, ''), 'west': ([ln[::-1] for ln in HEAD_E], P, '')}),
        Box('snout', 'head', [-1.3, 4.5, -7.0], [1.3, 6.5, -6.0], 'lt', art={'north': (['lpl', 'lLl'], P, '')}),
        Box('cheek_l', 'head', [-2.1, 4.6, -5.6], [-1.5, 6.2, -3.4], 'fu'),
        # 耳（左 = -X）: 長く立ち、少し後ろへ倒れる。内は淡い青灰、先に星
        Box('ear_l', 'ear_l', [-1.6, 6.8, -4.0], [-0.4, 12.4, -3.0], 'fu', rot=[-10, 0, -8], pivot=[-1.0, 7.2, -3.4],
            art={'north': (EAR_IN, P, '')}),
        Box('ear_star_l', 'ear_l', [-1.8, 12.0, -4.3], [-0.2, 13.6, -2.7], 'st', rot=[-10, 0, -8], pivot=[-1.0, 7.2, -3.4],
            art={f: (STAR, P, 'eE') for f in ('north', 'south', 'east', 'west')}),
        # 前足（小さい）
        Box('arm_l', 'arm_l', [-2.0, 0.0, -4.6], [-0.8, 3.4, -3.2], 'fu', art={'north': (['f', 'f', 'l'], P, '')}),
        # 後ろ足: 大きな腿と長い足
        Box('thigh_l', 'leg_l', [-3.2, 1.4, 0.2], [-1.2, 5.0, 4.0], 'fu'),
        Box('foot_l', 'leg_l', [-3.0, 0.0, -1.4], [-1.4, 1.2, 3.8], 'fu', art={'up': (['ll', 'ff', 'ff', 'ff', 'ff'], P, '')}),
    ]
    b += crescent(stage)
    by = {x.name: x for x in b}
    pairs = {'cheek_l': ('cheek_r', 'head'), 'ear_l': ('ear_r', 'ear_r'), 'ear_star_l': ('ear_star_r', 'ear_r'),
             'arm_l': ('arm_r', 'arm_r'), 'thigh_l': ('thigh_r', 'leg_r'), 'foot_l': ('foot_r', 'leg_r')}
    for src, (nm, bone) in pairs.items():
        b.append(mirror(by[src], nm, bone))
    return b


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    P0 = dict(P)
    for st, sfx in ((0, ''), (1, '_s1'), (2, '_s2')):
        mats, pal = darken(MATS, P0, (1.0, 0.82, 0.66)[st], keep='eE')
        P.clear(); P.update(pal)
        r = build(hare(st), mats, BONES, out / f'shell_hare{sfx}_F.geo.json', out / f'shell_hare{sfx}_F.png', 1,
                  f'geometry.shell_hare{sfx}_lowpoly', glow_png=out / f'shell_hare{sfx}_glow.png')
        print(sfx or 'base', r)
