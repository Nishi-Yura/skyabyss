# -*- coding: utf-8 -*-
"""岩鯨（stone_whale）の箱の模型（12/02、手順 1 のラフ）。
  python -I tools/models/mob/stone_whale_final.py <出力フォルダ>
第一の巨神。空を泳ぐ「皮が岩になる鯨」で、休むと背の左のわき腹の錨石から鎖を地上へ垂らす（doc 02）。描画は 8 倍、前は -Z、左（_l・_left）は +X。
骨は今の geo のまま（ruins・spine・chain は body の子で支点 0,40,0 / 0,40,60）。1 単位 = 1 画素（tide_shell と同じ）。
形: 額のふくらんだ大きな四角い頭と長い下あご（喉のひだ）・太い胴が尾へ細る・長い胸びれ・後ろへ反る大きな尾びれ。
背は明るい茶の岩の殻の板が重なり、真ん中を背骨の骨の棘が尾まで並ぶ。背に半ば埋まって傾いた石の門と折れた柱（ruins）。左のわき腹の後ろに錨石と鉄の輪（chain）。
色: 皮は青灰（腹は明るく、喉のひだの線）/ 岩の殻は明るい茶（暗い継ぎ目）/ 骨の棘は生成り / 遺跡は灰の石と苔 / 口は暗い紫茶。
光る所は錨石の刻みだけ（乗り込む印。目は光らせない）。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror, build, seg  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/stone_whale_lowpoly.geo.json'
PPU = 1

MATS = {
    'sk': {'ramp': ['#252c37', '#2d3541', '#363f4c', '#404a57', '#4b5562', '#57616e', '#636d7a', '#707a86'], 'pat': 'plain', 'noise': 0.5},
    'bl': {'ramp': ['#4e5864', '#5a6470', '#66707c', '#727c88', '#7e8893', '#8a949e', '#97a0a9', '#a4acb4'], 'pat': 'plain', 'noise': 0.3},
    'rs': {'ramp': ['#4a3c2c', '#574733', '#64523b', '#715e44', '#7e6a4d', '#8b7757', '#988462', '#a5916d'], 'pat': 'plain', 'noise': 0.6},
    'bn': {'ramp': ['#6e6450', '#837861', '#988d74', '#aca288', '#bfb69c', '#d0c8b0', '#dfd8c3', '#ece7d5'], 'pat': 'plain', 'noise': 0.3},
    'st': {'ramp': ['#3e3c3a', '#4a4845', '#565350', '#625f5b', '#6e6b66', '#7b7771', '#88847d', '#959189'], 'pat': 'plain', 'noise': 0.5},
    'mo': {'ramp': ['#150f14', '#1c141a', '#231920', '#2a1f27', '#31252e', '#382b35', '#40313c', '#483743'], 'pat': 'plain', 'noise': 0.2},
    'ms': {'ramp': ['#22301a', '#2a3b1f', '#334624', '#3c5229', '#465e2e', '#506a33', '#5b7739', '#67843f'], 'pat': 'plain', 'noise': 0.6},
    'ir': {'ramp': ['#1f2125', '#282b30', '#31353b', '#3b3f46', '#464a52', '#51565e', '#5c616a', '#686d76'], 'pat': 'metal', 'noise': 0.3},
    'an': {'ramp': ['#2e2a2c', '#363134', '#3e383b', '#463f43', '#4e474b', '#575053', '#60585b', '#696164'], 'pat': 'plain', 'noise': 0.4},
}

P = {
    'k': '#120d10', 'd': '#252c37', 'D': '#1b2129', 'l': '#a4acb4', 'L': '#7e8893',
    'r': '#3a2e22', 'R': '#a5916d', 'w': '#ece7d5', 'W': '#bfb69c', 'm': '#2a1f27',
    'g': '#f2c052', 'G': '#fbe08a', 'v': '#5b7739', 'e': '#d8d2c0', 'E': '#0e0b0c',
}


def T(box, faces, rows, y0=0, gl=''):
    box.tiles.append((tuple(faces), rows, P, gl, y0))
    return box


SIDES = ('east', 'west')
ALL4 = ('north', 'south', 'east', 'west')
PLEATS = ['llLDLl'] * 120               # 喉と腹のひだ（下の面に縦の線）
SHELL_SEAM = ['rRRRRRRRRRRRRRRrRRRRRRRRRRRRRRRRRRRRRRr', 'r.............r..........r..............', '.r.............r..........r.............']
SHELL_SIDE = ['RRRRRRRRRRRR', '...r........', '.......r....']
LIP = ['wwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwww']


def body():
    b = [
        T(Box('trunk', 'body', [-30.0, 16.0, -58.0], [30.0, 60.0, 30.0], 'sk'), SIDES, ['lLlllLll', 'LlllLlll'], -2),
        T(Box('rear', 'body', [-25.0, 21.0, 26.0], [25.0, 57.0, 60.0], 'sk'), SIDES, ['lLlllLll'], -2),
        T(Box('belly', 'body', [-25.0, 11.4, -54.0], [25.0, 16.4, 22.0], 'bl'), ('down',), PLEATS),
        T(Box('chest', 'body', [-22.0, 8.0, -58.0], [22.0, 12.0, -14.0], 'bl'), ('down',), PLEATS),
        # 岩の殻の板（背。少しずつ回して重ねる）
        T(Box('shell_a', 'body', [-24.0, 57.0, -56.0], [22.0, 65.0, -24.0], 'rs', rot=[-3, 2, 2], pivot=[0, 60, -40]), ALL4, SHELL_SIDE),
        T(Box('shell_b', 'body', [-22.0, 56.0, -27.0], [24.0, 63.0, 6.0], 'rs', rot=[2, -3, -2], pivot=[0, 59, -10]), ALL4, SHELL_SIDE),
        T(Box('shell_c', 'body', [-18.0, 53.6, 3.0], [18.0, 60.0, 36.0], 'rs', rot=[5, 3, 1], pivot=[0, 56, 20]), ALL4, SHELL_SIDE),
        T(Box('shell_d', 'body', [-14.0, 51.0, 33.0], [14.0, 57.0, 60.0], 'rs', rot=[7, -2, -1], pivot=[0, 54, 46]), ALL4, SHELL_SIDE),
        # わき腹の岩の板（左右。右は少し角度を変える）
        T(Box('flank_a_l', 'body', [22.0, 50.0, -50.0], [31.0, 60.0, -16.0], 'rs', rot=[4, 0, -22], pivot=[27, 56, -33]), ALL4, SHELL_SIDE),
        T(Box('flank_b_l', 'body', [20.0, 48.0, -12.0], [28.0, 57.0, 22.0], 'rs', rot=[-3, 2, -26], pivot=[25, 53, 5]), ALL4, SHELL_SIDE),
    ]
    for x in list(b):
        if x.name.endswith('_l'):
            m = mirror(x, x.name[:-2] + '_r')
            m.rot = [m.rot[0] + 3, m.rot[1] - 2, m.rot[2] + 2]
            b.append(m)
    for x in b[3:7]:
        T(x, ('up',), SHELL_SEAM, 0)
    return b


def spine():
    """背骨の骨の棘: 殻の板を突き抜けて尾の付け根まで並ぶ（前が高い）"""
    b = []
    # 高さ・傾き・太さを 1 本ずつ変える（櫛のように平行に並べない）。前の群れが高く、尾へ低い
    rows = ((-52, 74, 6, 3.4), (-42, 80, 12, 4.4), (-33, 75, 18, 3.6), (-22, 72, 9, 3.0), (-8, 70, 16, 3.8),
            (6, 66, 22, 3.0), (17, 68, 12, 3.4), (36, 62, 20, 2.8), (48, 59, 14, 2.6), (58, 56, 24, 2.4))
    for i, (z, top, lean, th) in enumerate(rows):
        base = 58.0 if z < 30 else 52.0
        x0 = (-1.0, 1.2, 0.0, -1.4, 0.8, 0.0, -0.8, 1.0, 0.0, -0.6)[i]
        b.append(seg(f'spine{i}', 'spine', (x0, base, z), (x0 * 1.6, top, z + lean * 0.5), th, th + 1.4, 'bn'))
    return b


def ruins():
    """半ば埋まって傾いた石の門（後ろ寄り）と、前の折れた柱・倒れた板"""
    piv = [0, 64, 24]
    b = [
        Box('pillar_a', 'ruins', [-11.4, 58.0, 20.0], [-6.6, 76.0, 25.0], 'st', rot=[0, 0, -9], pivot=piv),
        Box('pillar_b', 'ruins', [5.6, 58.0, 20.0], [10.4, 70.0, 25.0], 'st', rot=[0, 0, -9], pivot=piv),
        Box('lintel', 'ruins', [-12.6, 75.0, 19.4], [6.0, 79.0, 25.6], 'st', rot=[0, 0, -9], pivot=piv),
        Box('lintel_moss', 'ruins', [-12.0, 79.0, 20.0], [0.0, 80.0, 25.0], 'ms', rot=[0, 0, -9], pivot=piv),
        Box('broken_a', 'ruins', [-9.0, 60.0, -44.0], [-4.0, 70.0, -39.0], 'st', rot=[6, 10, 8], pivot=[-6.5, 60, -41.5]),
        Box('broken_b', 'ruins', [5.0, 60.0, -32.0], [9.0, 66.0, -28.0], 'st', rot=[-4, 0, -6], pivot=[7, 60, -30]),
        Box('slab_a', 'ruins', [-6.0, 62.0, -14.0], [8.0, 64.0, -2.0], 'st', rot=[0, 14, 8], pivot=[1, 63, -8]),
        Box('moss_a', 'ruins', [-10.0, 63.0, -58.0], [2.0, 65.0, -48.0], 'ms', rot=[-3, 2, 2], pivot=[0, 60, -40]),
        Box('moss_b', 'ruins', [8.0, 61.0, -6.0], [16.0, 63.0, 6.0], 'ms', rot=[2, -3, -2], pivot=[0, 59, -10]),
    ]
    for x in b[:3]:
        T(x, ALL4, ['RRRRRRR', '.......', 'r...r..', '.......', '..r...r'], 0)
    return b


def chain():
    """左のわき腹の後ろの錨石と鉄の輪。刻みが光る（乗り込む印）"""
    rune = ['..g...', '.gGg..', '..g...', '..g...', '.g.g..', 'g...g.']
    stone = Box('anchor', 'chain', [18.0, 24.0, 56.5], [26.0, 40.0, 65.5], 'an',
                art={'east': ([r * 2 for r in rune * 3], P, 'gG'), 'north': ([r for r in rune * 3], P, 'gG'),
                     'south': ([r for r in rune * 3], P, 'gG')})
    return [
        stone,
        Box('anchor_cap', 'chain', [17.4, 39.6, 56.0], [26.6, 42.0, 66.0], 'st'),
        Box('ring_t', 'chain', [25.6, 28.0, 58.5], [27.6, 30.0, 63.5], 'ir'),
        Box('ring_b', 'chain', [25.6, 20.0, 58.5], [27.6, 22.0, 63.5], 'ir'),
        Box('ring_f', 'chain', [25.6, 20.0, 57.5], [27.6, 30.0, 59.5], 'ir'),
        Box('ring_k', 'chain', [25.6, 20.0, 62.5], [27.6, 30.0, 64.5], 'ir'),
    ]


def head():
    b = [
        T(Box('skull', 'head', [-28.0, 32.0, -108.0], [28.0, 66.0, -56.0], 'sk'), SIDES, ['lLlllLll'], -2),
        Box('forehead', 'head', [-21.0, 64.0, -104.0], [21.0, 72.0, -64.0], 'sk'),
        T(Box('snout', 'head', [-23.0, 34.0, -130.0], [23.0, 63.0, -106.0], 'sk'), SIDES, ['lLlllLll'], -2),
        Box('snout_top', 'head', [-17.0, 62.0, -126.0], [17.0, 67.0, -104.0], 'sk'),
        T(Box('hshell_a', 'head', [-18.0, 70.0, -100.0], [16.0, 75.0, -70.0], 'rs', rot=[-4, 3, 2], pivot=[0, 72, -85]), ALL4, SHELL_SIDE),
        T(Box('hshell_b', 'head', [-14.0, 65.0, -124.0], [12.0, 69.0, -104.0], 'rs', rot=[-8, -3, -2], pivot=[0, 67, -114]), ALL4, SHELL_SIDE),
        Box('upper_lip', 'head', [-24.0, 32.0, -131.0], [24.0, 35.0, -64.0], 'bn'),
        # 目: 頭の横の低い所（光らない。白い縁と黒い瞳）
        Box('eye_l', 'head', [27.6, 40.0, -96.0], [29.0, 46.0, -88.0], 'bn',
            art={'east': (['WWWWWWWW', 'WeeeeeeW', 'WeEEEEeW', 'WeEEEEeW', 'WeeeeeeW', 'WWWWWWWW'], P, '')}),
        Box('brow_l', 'head', [24.0, 46.0, -100.0], [30.0, 50.0, -84.0], 'rs', rot=[0, 0, -12], pivot=[27, 48, -92]),
    ]
    out = []
    for x in b:
        out.append(x)
        if x.name.endswith('_l'):
            out.append(mirror(x, x.name[:-2] + '_r', 'head'))
    return out


def jaw():
    return [
        T(T(Box('jaw_main', 'jaw', [-25.0, 15.0, -128.0], [25.0, 32.0, -64.0], 'sk'), ('down',), PLEATS), SIDES, ['lLlllLll'], -2),
        T(Box('jaw_belly', 'jaw', [-21.0, 12.0, -118.0], [21.0, 15.4, -66.0], 'bl'), ('down',), PLEATS),
        T(Box('mouth', 'jaw', [-23.0, 31.0, -127.0], [23.0, 32.4, -65.0], 'mo'), ('north', 'east', 'west'), LIP, 0),
        Box('lower_lip', 'jaw', [-25.6, 29.0, -129.0], [25.6, 32.0, -126.0], 'bn'),
    ]


def tail():
    return [
        T(Box('stock_a', 'tail', [-20.0, 25.0, 56.0], [20.0, 55.0, 100.0], 'sk'), SIDES, ['lLlllLll'], -2),
        T(Box('stock_b', 'tail', [-13.0, 31.0, 96.0], [13.0, 51.0, 138.0], 'sk'), SIDES, ['lLlllLll'], -2),
        T(Box('tshell_a', 'tail', [-14.0, 54.0, 58.0], [14.0, 59.0, 96.0], 'rs', rot=[6, 2, 0], pivot=[0, 56, 77]), ALL4, SHELL_SIDE),
        T(Box('tshell_b', 'tail', [-9.0, 50.0, 96.0], [9.0, 54.0, 132.0], 'rs', rot=[5, -2, 0], pivot=[0, 52, 114]), ALL4, SHELL_SIDE),
        Box('keel', 'tail', [-3.0, 24.0, 70.0], [3.0, 31.0, 134.0], 'sk'),
    ]


def fluke():
    b = [
        Box('fluke_c', 'fluke', [-14.0, 36.0, 132.0], [14.0, 45.0, 152.0], 'sk'),
        seg('fluke_a_l', 'fluke', (10.0, 40.5, 138.0), (60.0, 40.5, 160.0), 6.0, 20.0, 'sk'),
        seg('fluke_b_l', 'fluke', (40.0, 40.5, 150.0), (64.0, 40.5, 166.0), 4.0, 10.0, 'sk'),
        seg('fluke_e_l', 'fluke', (14.0, 40.5, 128.0), (58.0, 40.5, 150.0), 3.0, 4.0, 'bl'),
    ]
    out = []
    for x in b:
        out.append(x)
        if x.name.endswith('_l'):
            out.append(mirror(x, x.name[:-2] + '_r', 'fluke'))
    return out


def fins():
    b = [
        seg('fin_a_left', 'fin_left', (27.0, 33.0, -50.0), (56.0, 22.0, -38.0), 6.0, 24.0, 'sk'),
        seg('fin_b_left', 'fin_left', (52.0, 23.6, -40.0), (76.0, 12.0, -26.0), 4.0, 16.0, 'sk'),
        seg('fin_e_left', 'fin_left', (28.0, 30.0, -62.0), (74.0, 10.0, -36.0), 2.6, 3.0, 'bl'),
        Box('fin_root_left', 'fin_left', [24.0, 26.0, -60.0], [32.0, 38.0, -38.0], 'sk'),
    ]
    out = []
    for x in b:
        out.append(x)
        out.append(mirror(x, x.name.replace('_left', '_right'), 'fin_right'))
    return out


def model():
    return body() + spine() + ruins() + chain() + head() + jaw() + tail() + fluke() + fins()


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    r = build(model(), MATS, BONES, out / 'stone_whale_F.geo.json', out / 'stone_whale_F.png', PPU,
              'geometry.stone_whale_lowpoly', glow_png=out / 'stone_whale_glow.png', tex_w=512)
    print(r)
