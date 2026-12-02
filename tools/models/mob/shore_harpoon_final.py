# -*- coding: utf-8 -*-
"""潮の番人の銛（shore_harpoon）の箱の模型（12/02、手順 1 の設計ファイル）。
  python -I tools/models/mob/shore_harpoon_final.py <出力フォルダ>
独り立ちの敵ではなく、潮の番人（shore_warden。珊瑚憑きの変種）が右手の受け口 socket_main に持つ銛。今は別メッシュ
（lowpoly/shore_harpoon.json、GearLayer.lowPoly）。README の流儀（骨棘の射手の弓）どおり、番人の設計ファイルの socket_main に
この harpoon() の箱を足して描き手の行を消す前提で、ここでは箱の並びだけを作る（番人の geo の骨に入れて下見する）。
座標は前のメッシュと同じ: 原点 = 受け口の支点（握りの中心）、長い軸は +Y（-17 が石突き、+35 が穂先）。1 単位 = 1 画素。
形: 流木の長い柄（握りに縄の巻き）・鯨骨の石突き・穂の根に鉄の口金と、そこから両脇へ芽吹く赤い珊瑚・後ろへ反った返しが左右に二段の骨の穂。
色: 柄は濡れた焦げ茶の木 / 縄は褪せた生成り / 穂と石突きは鯨骨の白 / 口金は錆びた鉄 / 珊瑚は赤。光る所はない（番人の体の光に任せる）。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror, build  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/shore_warden_lowpoly.geo.json'
SOCKET = 'socket_main'
PIV = (-4.5, 13.8, 3.0)   # 番人の geo の socket_main の支点

MATS = {
    'wd': {'ramp': ['#2c1e13', '#382719', '#45301f', '#523a26', '#5f442c', '#6c4e33', '#7a593a', '#886542'], 'pat': 'plain', 'noise': 0.3},
    'rp': {'ramp': ['#7d7059', '#8c7f67', '#9b8e75', '#aa9d84', '#b8ac93', '#c5baa2', '#d1c7b1', '#dcd3bf'], 'pat': 'plain', 'noise': 0.2},
    'bn': {'ramp': ['#8f8270', '#a09381', '#b0a492', '#c0b5a3', '#cec4b3', '#dad2c2', '#e5ded0', '#efeadf'], 'pat': 'plain', 'noise': 0.3},
    'fe': {'ramp': ['#2f2c2a', '#3a3633', '#46403b', '#534a42', '#61544a', '#6e6056', '#7b6d63', '#887b71'], 'pat': 'metal', 'noise': 0.4},
    'co': {'ramp': ['#5e1820', '#741f28', '#8a2731', '#a0303b', '#b53b45', '#c64a51', '#d45c5f', '#e0706e'], 'pat': 'plain', 'noise': 0.4},
    'cl': {'ramp': ['#000000'] * 8, 'pat': 'clear'},
}

P = {
    'w': '#efeadf', 'W': '#cec4b3', 'v': '#a09381', 'k': '#3a3633', 'r': '#a0303b', 'R': '#d45c5f',
}

# 穂の板（8 x 10、厚さ 0。上が穂先）: 真ん中の刃と、後ろへ反った返しが左右に二段。縁は明るく、芯に影の線
BLADE = [
    '...ww...',
    '...wW...',
    '..wWWw..',
    '.wwWvww.',
    'ww.Wv.ww',
    'w..Wv..w',
    '..wWvw..',
    '.wwWvww.',
    'ww.Wv.ww',
    'w..Wv..w',
]


def at(x0, y0, z0, x1, y1, z1):
    """受け口の支点からの座標 → 番人の geo の座標"""
    return [PIV[0] + x0, PIV[1] + y0, PIV[2] + z0], [PIV[0] + x1, PIV[1] + y1, PIV[2] + z1]


def box(name, mat, a, b, **kw):
    f, t = at(*a, *b)
    if kw.get('pivot') is not None:
        p = kw['pivot']
        kw['pivot'] = [PIV[0] + p[0], PIV[1] + p[1], PIV[2] + p[2]]
    return Box(name, SOCKET, f, t, mat, **kw)


def harpoon():
    b = [
        # 柄と石突き
        box('hp_shaft', 'wd', (-0.7, -16.0, -0.7), (0.7, 23.0, 0.7)),
        box('hp_butt', 'bn', (-1.0, -17.4, -1.0), (1.0, -15.2, 1.0), art={'down': (['wW', 'Ww'], P, '')}),
        box('hp_butt_ring', 'fe', (-0.9, -15.4, -0.9), (0.9, -14.6, 0.9)),
        # 握りの縄（二か所）と、穂の下の縄の巻き
        box('hp_grip', 'rp', (-0.9, -3.0, -0.9), (0.9, 3.0, 0.9)),
        box('hp_grip_lo', 'rp', (-0.85, -7.0, -0.85), (0.85, -5.6, 0.85)),
        box('hp_lash', 'rp', (-0.9, 10.0, -0.9), (0.9, 12.0, 0.9)),
        # 口金（鉄）と、その上の鯨骨の根
        box('hp_socket', 'fe', (-1.3, 16.6, -1.3), (1.3, 20.0, 1.3)),
        box('hp_socket_lip', 'fe', (-1.6, 19.4, -1.6), (1.6, 20.6, 1.6)),
        box('hp_root', 'bn', (-1.0, 20.4, -0.7), (1.0, 25.0, 0.7)),
        # 穂: 芯の厚み（横から見える刃）と、返しを描いた厚さ 0 の板（表裏）
        box('hp_core', 'bn', (-0.6, 24.6, -0.5), (0.6, 33.0, 0.5)),
        box('hp_tip', 'bn', (-0.3, 32.6, -0.3), (0.3, 35.0, 0.3)),
        box('hp_blade', 'cl', (-3.7, 25.0, 0.0), (3.7, 35.0, 0.0), rim=False,
            art={'north': (BLADE, P, ''), 'south': ([ln[::-1] for ln in BLADE], P, '')}),
        # 珊瑚の芽（口金から左右へ。左は 2 本、右は 1 本で形を崩す）
        box('hp_coral_a', 'co', (1.0, 17.4, -0.5), (3.6, 18.4, 0.5), rot=[0, 0, 35], pivot=(1.0, 17.8, 0.0)),
        box('hp_coral_b', 'co', (2.6, 18.6, -0.4), (3.4, 21.2, 0.4)),
        box('hp_coral_c', 'co', (-3.2, 18.0, -0.5), (-1.0, 19.0, 0.5), rot=[0, 0, -40], pivot=(-1.0, 18.4, 0.0)),
    ]
    return b


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    r = build(harpoon(), MATS, BONES, out / 'shore_harpoon_F.geo.json', out / 'shore_harpoon_F.png', 1,
              'geometry.shore_harpoon_preview', glow_png=out / 'shore_harpoon_glow.png')
    print(r)
