# -*- coding: utf-8 -*-
"""晶の目玉（crystal_eye）の箱の模型のラフ（12/02、手順 1）。
  python -I tools/models/mob/crystal_eye_final.py <出力フォルダ>
雷晶の空洞の道中の敵（doc 55 の 4.7）。宙に浮き、見つめた所（人の足もと）に雷を落とす。前は -Z、骨 wing_l は +X。
形: 暗い岩の瞼に包まれた大きな一つ目（縦の瞳）・岩の背から後ろと下へ伸びる淡い青の結晶の房（下の長い結晶で浮く「錘」の影）・
目のまわりを回る 8 つの浮く結晶の輪（骨 ring。見つめる技で回る）・左右の薄い結晶の羽（wing_l/r。羽ばたく）。
色: 瞼と岩は暗い青紫の石 / 結晶は淡い青（縁が白）/ 白目は生成り。
光る所: 瞳のまわりの虹彩だけ（雷の黄。見つめた所に雷が落ちるので、目そのものが技の印）。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box as L, mirror_lr as mirror, build, rod_up, rod_fwd  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/crystal_eye_lowpoly.geo.json'

MATS = {
    'st': {'ramp': ['#16141f', '#1d1a29', '#252134', '#2e293f', '#38324b', '#433c58', '#4f4766', '#5c5374'], 'pat': 'plain', 'noise': 0.3},
    'cr': {'ramp': ['#2c5f94', '#3672a8', '#4386bb', '#5399cc', '#66acdb', '#7cbfe8', '#96d1f2', '#b4e2fa'], 'pat': 'crystal', 'noise': 0.2},  # 結晶の三つの面（模様でなく陰）
    'ey': {'ramp': ['#9a958a', '#aba69a', '#bbb6aa', '#cac5b9', '#d7d3c7', '#e3dfd4', '#edeae0', '#f6f4ec'], 'noise': 0.15},
    'dk': {'ramp': ['#05050a', '#08080e', '#0c0c13', '#101018', '#15151e', '#1a1a24', '#20202b', '#262632'], 'noise': 0.1},
    'cl': {'ramp': ['#000000'] * 8, 'pat': 'clear'},
}

P = {
    'k': '#05050a', 'd': '#252134', 's': '#4f4766', 'S': '#7a7092',
    'c': '#4386bb', 'C': '#7cbfe8', 'B': '#b4e2fa', 'W': '#eaf8ff',
    'e': '#e3dfd4', 'E': '#f6f4ec', 'r': '#bbb6aa',
    'y': '#f2c230', 'Y': '#fff2a8', 'o': '#c98a12',
}


def dbl(lines):
    out = []
    for ln in lines:
        w = ''.join(c * 2 for c in ln)
        out += [w, w]
    return out


# 目の前の面（5.6 x 5.6 単位 → 11 x 11 画素）: 白目の中に黄の虹彩と黒い縦の瞳
EYE = [
    'reeeeeeeeer',
    'eeeeyyyeeee',
    'eeeyYyYyeee',
    'eeyYyoEyYee',  # 12/02 Blockbench: 瞳の光の点
    'eeyyokkoyye',
    'eyYyokkoYye',
    'eeyyokkoyye',
    'eeyYyokyYee',
    'eeeyYyYyeee',
    'eeeeyyyeeee',
    'reeeeeeeeer',
]
# 羽の結晶の板（上と下から見た絵。外へ尖る 3 本の結晶）: 7 x 5 単位 → 14 x 10 画素ほどに引き伸ばされる
WING = [
    'BBC...........',
    'BCCCB.........',
    'CcCCCCBB......',
    'ccCcCCCCCBW...',
    'cccccCCCCCCBBW',
    'ccccCCCCCBB...',
    'cccCCCBB......',
    'ccCCB..BW.....',
    'cCB....CBW....',
    'cB......CB....',
]
# 瞼の雷の溝（瞼の上の面）
LID_UP = ['SSSSSSSS', 's.s..s.s', 's..ss..s', 'ssssssss']


def body():
    bone = 'body'
    b = [
        # 岩の芯（目の後ろの丸い塊）
        L('core', bone, [-3.6, 14.4, -3.0], [3.6, 21.6, 3.6], 'st'),
        L('core_back', bone, [-2.8, 15.2, 3.4], [2.8, 20.8, 5.0], 'st'),
        # 目: 前の大きな面
        L('eye', bone, [-2.8, 15.2, -3.8], [2.8, 20.8, -2.8], 'ey', art={'north': (EYE, P, 'yYo')}),
        # 瞼: 上は厚く前へ張り出す庇、下は薄い。左右の縁
        L('lid_up', bone, [-4.0, 20.4, -4.8], [4.0, 22.4, -1.6], 'st', rot=[-16, 0, 0], pivot=[0, 20.8, -1.6],  # 12/02 Blockbench: 庇を重く
          
          art={'up': (dbl(LID_UP), P, '')}),
        L('lid_lo', bone, [-3.6, 13.8, -4.4], [3.6, 15.4, -1.8], 'st', rot=[10, 0, 0], pivot=[0, 15.0, -1.8]),
        L('lid_side_l', bone, [3.0, 14.8, -4.2], [4.2, 21.0, -1.6], 'st'),
    ]
    b.append(mirror(b[-1], 'lid_side_r'))
    # 瞼の角の岩の欠け（左右）: 四角い箱の影を崩す
    ch = L('chip_l', bone, [2.8, 20.6, -2.4], [5.0, 22.6, 2.4], 'st', rot=[0, 0, -20], pivot=[3.6, 21.0, 0])
    ch2 = L('chip2_l', bone, [3.0, 13.8, -2.0], [4.6, 15.8, 2.6], 'st', rot=[0, 0, 22], pivot=[3.6, 15.0, 0])
    b += [ch, mirror(ch, 'chip_r'), ch2, mirror(ch2, 'chip2_r')]
    # 背の結晶の房: 後ろ上へ大 1・脇へ斜めの中 2・後ろへ小 2
    cr = [
        rod_up('cr_top', bone, (0.0, 20.6, 1.6), (0.6, 27.6, 5.6), 2.2, 2.2, 'cr'),
        rod_up('cr_top2', bone, (0.5, 26.8, 5.0), (0.8, 29.4, 6.8), 1.2, 1.2, 'cr', ext0=0.4),
        rod_up('cr_side_l', bone, (2.0, 20.4, 3.0), (3.6, 24.0, 6.6), 1.4, 1.4, 'cr'),
        rod_fwd('cr_back_l', bone, (1.4, 16.8, 4.0), (3.4, 15.6, 9.0), 1.2, 1.2, 'cr'),
    ]
    for x in cr:
        b.append(x)
        if x.name.endswith('_l'):
            b.append(mirror(x, x.name[:-2] + '_r'))
    # 下の結晶（錘）: 長い 1 本と脇の短い 2 本。先は白
    b += [
        rod_up('cr_hang', bone, (0.0, 8.6, 1.4), (0.0, 15.0, 0.6), 2.4, 2.4, 'cr'),
        rod_up('cr_hang_tip', bone, (0.0, 7.0, 1.6), (0.0, 9.2, 1.4), 1.2, 1.2, 'cr', ext1=0.4),
    ]
    h = rod_up('cr_hang_l', bone, (3.6, 10.6, 2.2), (1.6, 15.0, 1.0), 1.4, 1.4, 'cr')
    b += [h, mirror(h, 'cr_hang_r')]
    return b


def ring():
    bone = 'ring'
    out = []
    # 目のまわりを回る 8 つの浮く結晶（菱形。45 度回した小さな箱）。上下左右の 4 つは大きく
    import math
    for i in range(8):
        a = math.radians(i * 45 + 112.5)
        r = 8.2
        cx, cy = r * math.cos(a), 18.0 + r * math.sin(a)
        s = 1.4 if i % 2 == 0 else 0.9
        out.append(L(f'ring{i}', bone, [cx - s, cy - s, -5.0], [cx + s, cy + s, -3.8], 'cr', rot=[0, 0, 45 + i * 45], pivot=[cx, cy, -4.4]))
    return out


def wings():
    bone = 'wing_l'
    b = [
        # 羽の付け根の岩と、前の縁の結晶の桁
        L('wroot_l', bone, [3.0, 17.6, -1.2], [5.0, 19.2, 1.6], 'st'),
        rod_fwd('wspar_l', bone, (4.6, 18.4, -0.6), (11.6, 19.6, -1.6), 1.0, 1.0, 'cr'),
        # 羽の膜: 厚さ 0 の横の板に結晶の絵（上と下）
        L('wplate_l', bone, [4.6, 18.4, -1.6], [12.0, 18.4, 3.8], 'cl', rim=False,
          art={'up': (WING, P, ''), 'down': (WING, P, '')}),
    ]
    out = []
    for x in b:
        out.append(x)
        out.append(mirror(x, x.name[:-2] + '_r', 'wing_r'))
    return out


def model():
    return body() + ring() + wings()


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    r = build(model(), MATS, BONES, out / 'crystal_eye_F.geo.json', out / 'crystal_eye_F.png', 2,
              'geometry.crystal_eye_lowpoly', glow_png=out / 'crystal_eye_glow.png')
    print(r)
