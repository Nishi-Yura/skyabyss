# -*- coding: utf-8 -*-
"""心臓の番人（heart_warden）の箱の模型のラフ（12/02、手順 1 の組 other04）。
  python -I tools/models/mob/heart_warden_final.py <出力フォルダ>
五章 深淵の底「心臓の間」の主（doc 36 の 6）。見せ方は B 錆の門番（鍵持ちの騎士、doc 01）。爪・踏み込み・回し払い・叩きつけ・肋の棘・鼓動の波。
前は -Z。arm_l / leg_l は -X 側。骨は今の geo のまま（胴は ribs、body は腰だけ、heart は胸の錠）。
形: 錆びた鉄の背骨の板から骨の肋が前へ回る胸の籠。籠の前に心臓の代わりの大きな錠前（鍵穴）。-X の肩に門の格子の大きな肩当て（+X は小さな丸い肩当て）、
-X の腕は前腕が骨の三本爪、+X の腕は鉄の籠手で地面へ届く大きな鍵を逆さに握る。兜は格子の面頬に骨の角（+X の角は折れている）、頭の後ろに鍵穴の形の鉄の枠。
色: 錆びた鉄（暗い赤茶）/ 骨（生成り）/ 錠前・鍵・枠は古い金 / 籠の奥は暗がり / 光る所は胸の錠前の鍵穴（深淵の青緑）だけ。門の格子と鍵穴の印は背にも描く。
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror, build, seg, dbl  # noqa: E402
from ash_kit import check, ramp, rod_z  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/heart_warden_lowpoly.geo.json'

MATS = {
    'ir': {'ramp': ramp('#1a0d0a', '#a0583a'), 'pat': 'metal', 'noise': 0.6},
    'ir2': {'ramp': ramp('#120907', '#6e3a26'), 'pat': 'metal', 'noise': 0.5},
    'bn': {'ramp': ramp('#4e4234', '#ece2c6'), 'pat': 'plain', 'noise': 0.4},
    'au': {'ramp': ramp('#33240c', '#f2d27a'), 'pat': 'metal', 'noise': 0.3},
    'dk': {'ramp': ramp('#040607', '#1c2426'), 'pat': 'plain', 'noise': 0.2},
    'cl': {'ramp': ['#000000'] * 8, 'pat': 'clear'},
}

P = {
    'G': '#f2d27a', 'g': '#8a6a2a', 'T': '#9ffff0', 't': '#2fc2b0', 'k': '#050708', 'K': '#1c2426',
    'u': '#c06a3a', 'r': '#3a1a10', 'b': '#ece2c6',
}

LOCK = [
    'GGGGGGGGGG',
    'G........G',
    'G...tt...G',
    'G..tTTt..G',
    'G..tTTt..G',
    'G...TT...G',
    'G...TT...G',
    'G..tTTt..G',
    'G..tTTt..G',
    'G........G',
    'GGGGGGGGGG',
]


def bars(w, h, step=3):
    """門の格子（縦の棒と横の 2 本）。1 字 = 1 画素"""
    out = []
    for y in range(h):
        row = ''
        for x in range(w):
            if y in (0, h - 1) or x in (0, w - 1):
                row += 'u'
            elif y in (h // 3, 2 * h // 3):
                row += 'r'
            elif x % step == 0:
                row += 'r'
            else:
                row += '.'
        out.append(row)
    return out


def legs():
    b = [
        Box('thigh_l', 'leg_l', [-6.0, 13.0, -3.6], [-1.2, 24.6, 2.6], 'ir'),
        Box('knee_l', 'leg_l', [-5.8, 11.0, -4.6], [-1.4, 15.0, -1.0], 'bn'),
        Box('shin_l', 'leg_l', [-5.6, 3.0, -2.4], [-1.6, 13.4, 2.6], 'ir', rot=[6, 0, 0], pivot=[-3.5, 13, 0]),
        Box('boot_l', 'leg_l', [-6.4, 0.0, -6.4], [-0.8, 3.6, 3.2], 'ir2'),
        Box('toe_l', 'leg_l', [-5.6, 0.0, -8.2], [-1.6, 2.2, -6.0], 'ir2'),
    ]
    b += [mirror(x, x.name[:-2] + '_r', 'leg_r') for x in list(b)]
    return b


def pelvis():
    gate_f = (bars(16, 12, 4), P, '')
    return [
        Box('hips', 'body', [-6.2, 20.0, -3.8], [6.2, 27.0, 3.8], 'ir2'),
        Box('tasset_f', 'body', [-5.6, 14.4, -4.6], [5.6, 21.0, -3.6], 'ir', rot=[-8, 0, 0], pivot=[0, 21, -4]),
        Box('tasset_b', 'body', [-5.6, 14.4, 3.6], [5.6, 21.0, 4.6], 'ir', rot=[8, 0, 0], pivot=[0, 21, 4]),
        Box('belt', 'body', [-6.6, 24.0, -4.2], [6.6, 26.0, 4.2], 'au'),
    ]


def ribs():
    back_art = bars(26, 36, 4)
    # 背の真ん中に鍵穴の印（光らない暗い穴）
    for y, row in enumerate(['kkk', 'kkk', '.k.', 'kkk', 'kkk']):
        r = list(back_art[14 + y])
        r[11:14] = list(row.replace('.', 'r'))
        back_art[14 + y] = ''.join(r)
    b = [
        Box('core', 'ribs', [-5.0, 26.0, -3.6], [5.0, 43.6, 2.6], 'dk'),
        Box('spine', 'ribs', [-6.6, 26.0, 1.6], [6.6, 44.0, 5.6], 'ir', art={'south': (back_art, P, '')}),
        Box('chest_top', 'ribs', [-7.0, 40.6, -4.8], [7.0, 44.6, 4.0], 'ir'),
        Box('collar', 'ribs', [-4.6, 43.6, -3.4], [4.6, 46.4, 3.0], 'ir2'),
        Box('sternum_top', 'ribs', [-1.2, 36.6, -5.0], [1.2, 41.0, -3.6], 'bn'),
    ]
    # 骨の肋: 前の弧（真ん中を錠前が隠す）と脇の弧
    for i, y in enumerate((38.4, 35.6, 32.8, 30.0, 27.4)):
        w = 6.0 - i * 0.25
        b.append(Box(f'rib_f{i}', 'ribs', [-w, y, -4.6], [-1.0, y + 1.4, -3.4], 'bn'))
        b.append(Box(f'rib_s{i}', 'ribs', [-w - 0.4, y - 0.4, -4.2], [-w + 0.8, y + 1.2, 2.0], 'bn'))
    out = []
    for x in b:
        out.append(x)
        if x.name.startswith('rib_'):
            out.append(mirror(x, x.name + 'm'))
    return out


def heart():
    return [
        Box('lock', 'heart', [-2.5, 29.8, -5.8], [2.5, 35.3, -3.6], 'au', art={'north': (LOCK, P, 'Tt')}),
        Box('shackle_l', 'heart', [-1.9, 35.0, -5.0], [-1.0, 38.0, -4.0], 'au'),
        Box('shackle_r', 'heart', [1.0, 35.0, -5.0], [1.9, 38.0, -4.0], 'au'),
        Box('shackle_t', 'heart', [-1.9, 37.4, -5.0], [1.9, 38.4, -4.0], 'au'),
    ]


def head():
    visor = []
    for y in range(10):
        if y in (0, 9):
            visor.append('u' * 14)
        elif y in (3, 4):
            visor.append('u' + ''.join('k' if x % 3 else 'u' for x in range(12)) + 'u')
        else:
            visor.append('u' + ''.join('r' if x % 3 == 0 else '.' for x in range(12)) + 'u')
    b = [
        Box('helm', 'head', [-4.0, 45.0, -4.4], [4.0, 54.0, 3.4], 'ir'),
        Box('visor', 'head', [-3.6, 46.4, -5.2], [3.6, 51.4, -4.2], 'ir2', art={'north': (visor, P, '')}),
        Box('brim', 'head', [-4.6, 51.6, -5.4], [4.6, 53.0, 3.8], 'ir2'),
        Box('crest', 'head', [-0.8, 54.0, -4.0], [0.8, 56.4, 3.2], 'au'),
        # 骨の角: -X は長く上へ曲がる、+X は折れて短い
        seg('horn_l1', 'head', [-3.6, 51.0, -0.5], [-8.4, 56.0, 0.5], 2.4, 2.4, 'bn'),
        seg('horn_l2', 'head', [-8.0, 55.4, 0.4], [-9.6, 62.0, 1.6], 1.6, 1.6, 'bn'),
        seg('horn_r1', 'head', [3.6, 51.0, -0.5], [7.4, 54.4, 0.3], 2.4, 2.4, 'bn'),
    ]
    # 頭の後ろの鍵穴の形の鉄の枠（丸い輪 + 下へすぼむ脚）
    cx, cy, cz, r = 0.0, 58.0, 6.6, 6.4
    n = 10
    for i in range(n):
        a0 = math.radians(-60 + i * (300 / n))
        a1 = math.radians(-60 + (i + 1) * (300 / n))
        p0 = [cx + r * math.cos(a0), cy + r * math.sin(a0), cz]
        p1 = [cx + r * math.cos(a1), cy + r * math.sin(a1), cz]
        dx, dy = p1[0] - p0[0], p1[1] - p0[1]
        e = 0.3 / math.hypot(dx, dy)
        b.append(rod_z(f'halo{i}', 'head', [p0[0] - dx * e, p0[1] - dy * e, cz], [p1[0] + dx * e, p1[1] + dy * e, cz], 1.2, 1.4, 'au'))
    b.append(rod_z('halo_leg_l', 'head', [-3.4, 52.8, cz], [-5.6, 42.0, cz], 1.2, 1.4, 'au'))
    b.append(rod_z('halo_leg_r', 'head', [3.4, 52.8, cz], [5.6, 42.0, cz], 1.2, 1.4, 'au'))
    b.append(Box('halo_foot', 'head', [-6.2, 41.0, cz - 0.6], [6.2, 42.4, cz + 0.6], 'au'))
    b.append(Box('halo_post', 'head', [-1.0, 46.0, 3.0], [1.0, 49.0, cz], 'ir2'))
    return b


def arm_l():
    """-X: 門の格子の大きな肩当てと、骨の三本爪"""
    g = bars(12, 26, 3)
    b = [
        Box('ua_l', 'arm_l', [-10.0, 32.0, -2.2], [-6.0, 41.6, 2.2], 'ir'),
        Box('gate_pad', 'arm_l', [-12.6, 37.0, -4.4], [-6.0, 50.0, 4.4], 'ir2',
            art={'west': (g if len(g[0]) == 18 else bars(18, 26, 3), P, ''), 'north': (bars(13, 26, 3), P, ''), 'south': (bars(13, 26, 3), P, '')}),
        Box('gate_spike0', 'arm_l', [-12.2, 50.0, -3.6], [-11.2, 52.6, -2.6], 'ir'),
        Box('gate_spike1', 'arm_l', [-12.2, 50.0, -0.5], [-11.2, 53.4, 0.5], 'ir'),
        Box('gate_spike2', 'arm_l', [-12.2, 50.0, 2.6], [-11.2, 52.6, 3.6], 'ir'),
        Box('elbow_l', 'arm_l', [-9.8, 29.4, -2.6], [-6.2, 33.0, 2.0], 'bn'),
        seg('fa_l', 'arm_l', [-8.0, 31.0, -0.4], [-8.4, 22.0, -3.6], 2.6, 2.6, 'bn'),
        Box('palm_l', 'arm_l', [-10.0, 19.6, -5.4], [-6.6, 23.0, -2.0], 'bn'),
    ]
    for i, dz in enumerate((-4.8, -3.6, -2.4)):
        tip = [-8.3 + (i - 1) * 1.6, 12.6, dz - 2.6]
        b.append(seg(f'claw_l{i}', 'arm_l', [-8.3 + (i - 1) * 1.2, 20.4, -3.7], tip, 1.0, 1.0, 'bn'))
    return b


def arm_r():
    """+X: 小さな丸い肩当てと鉄の籠手、逆さに握る大きな鍵"""
    b = [
        Box('ua_r', 'arm_r', [6.0, 32.0, -2.2], [10.0, 41.6, 2.2], 'ir'),
        Box('pad_r', 'arm_r', [5.6, 39.0, -3.6], [11.0, 44.0, 3.6], 'ir2'),
        Box('pad_r2', 'arm_r', [6.4, 43.6, -2.6], [10.0, 45.2, 2.6], 'ir2'),
        Box('elbow_r', 'arm_r', [6.2, 29.4, -2.6], [9.8, 33.0, 2.0], 'ir2'),
        seg('fa_r', 'arm_r', [8.0, 31.0, -0.4], [8.0, 23.0, -3.0], 3.2, 3.2, 'ir'),
        Box('fist_r', 'arm_r', [6.2, 20.4, -5.0], [9.8, 24.6, -1.0], 'ir2'),
        # 鍵: 拳の上に輪の持ち手、下へ長い軸、地面の近くに歯
        Box('key_bow_t', 'arm_r', [7.0, 33.0, -8.0], [9.0, 35.0, 2.0], 'au'),
        Box('key_bow_f', 'arm_r', [7.0, 25.0, -8.0], [9.0, 34.0, -6.0], 'au'),
        Box('key_bow_b', 'arm_r', [7.0, 25.0, 0.0], [9.0, 34.0, 2.0], 'au'),
        Box('key_neck', 'arm_r', [6.8, 23.4, -5.0], [9.2, 26.6, -1.0], 'au'),
        Box('key_shaft', 'arm_r', [7.0, 4.0, -4.2], [9.0, 21.0, -1.8], 'au'),
        Box('key_ring', 'arm_r', [6.6, 16.6, -4.8], [9.4, 18.6, -1.2], 'au'),
        Box('key_bit0', 'arm_r', [7.2, 1.6, -9.0], [8.8, 5.2, -4.0], 'au'),
        Box('key_bit1', 'arm_r', [7.2, 6.2, -7.6], [8.8, 9.0, -4.0], 'au'),
        Box('key_tip', 'arm_r', [6.8, 0.6, -4.6], [9.2, 4.4, -1.4], 'au'),
    ]
    return b


def model():
    return legs() + pelvis() + ribs() + heart() + head() + arm_l() + arm_r()


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    m = model()
    check(m, MATS)
    r = build(m, MATS, BONES, out / 'heart_warden_F.geo.json', out / 'heart_warden_F.png', 2,
              'geometry.heart_warden_lowpoly', glow_png=out / 'heart_warden_glow.png')
    print(r)
