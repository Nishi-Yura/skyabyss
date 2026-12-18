# -*- coding: utf-8 -*-
"""煤の子（soot_child）の箱の模型（12/02、手順 1 のラフ。組 ember08）。
  python -I tools/models/mob/soot_child_final.py <出力フォルダ>
淵の灰の層（余燼）の群れの敵（doc 36 §4）。2〜4 匹で囲み、跳ねて噛む。小さい（当たり 0.45）。前は -Z（root は回らない）。骨は今の geo のまま。
形: 丸い煤の団子の体に、上から蓋のように載る大きな頭（顎は体の骨 jaw に付き、噛むと下へ開く）・骨の白の大きな歯・
頭の上で燻る燠の塊から後ろへ立ちのぼる煙の尾（骨 wisp・wisp_2。厚さ 0 の板の絵）・短い腕と足に白い爪・体の脇と背に煤の毛羽（透ける板）。
色: 体は煤の黒茶 / 腹は灰白の帯 / 目は灰白の点（光らない）/ 歯・爪は骨の白 / 口の中は暗い赤。
光る所は頭の上の燠の塊だけ（煤の子は燠から出た煤。群れが暗がりで小さな火の点になる）。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror, build, seg, darken  # noqa: E402
from ash_kit import draw, check  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/soot_child_lowpoly.geo.json'
PPU = 2
STAGE = 0   # 段: 0 形 1 元・1 歪み・2 崩れ（doc 36 §4.2。暗くし、光る割れ目を足し、部品を欠いて浮かせる）

MATS = {
    'st': {'ramp': ['#0b0908', '#12100e', '#1a1714', '#231f1b', '#2d2823', '#38322c', '#443d36', '#514942'], 'pat': 'plain', 'noise': 0.3},
    'ab': {'ramp': ['#3d3833', '#4f4943', '#625b54', '#766e66', '#8a827a', '#9e968d', '#b3aca2', '#c8c2b8'], 'pat': 'plain', 'noise': 0.3},
    'bn': {'ramp': ['#6b6352', '#857c69', '#9f9681', '#b8b09a', '#cdc6b0', '#ddd7c3', '#ebe6d5', '#f7f3e6'], 'pat': 'plain', 'noise': 0.2},
    'mo': {'ramp': ['#1c0504', '#2a0806', '#3a0c08', '#4a110b', '#5a160e', '#6b1c12', '#7c2316', '#8d2a1b'], 'pat': 'plain', 'noise': 0.3},
    'em': {'ramp': ['#7a1d05', '#9c2c08', '#c0420c', '#dc5e12', '#f07d1c', '#fb9f34', '#ffc35e', '#ffe39a'], 'pat': 'plain', 'noise': 0.3, 'glow': True},
    'cl': {'ramp': ['#000000'] * 8, 'pat': 'clear'},
}
P = {
    'k': '#0b0908', 'K': '#1a1714', 'd': '#2d2823', 'D': '#443d36',
    'a': '#766e66', 'A': '#9e968d', 'h': '#c8c2b8',
    'b': '#f7f3e6', 'B': '#b8b09a',
    'r': '#3a0c08', 'R': '#6b1c12',
    's': '#3a3632', 'S': '#57524c', 'T': '#7d7770',
    'e': '#dc5e12', 'E': '#ffc35e',
}


def crack(x, y, w, h, x0=None):
    """光る割れ目 1 本（段 1 から）: 上から斜め下へ、2 行ごとに 1 列ずれる"""
    x0 = w // 3 if x0 is None else x0
    return STAGE >= 1 and 0 <= y < h and x == x0 + y // 2


def body():
    b = []
    core = Box('belly_core', 'body', [-2.4, 0.6, -2.3], [2.4, 3.8, 2.3], 'st')
    # 腹の灰白の帯（前の面の下半分を丸く）と、口の奥（顎が開くと見える所）を暗い赤に
    draw(core, 'north', lambda x, y, w, h: (
        'r' if y <= 1 and 2 <= x < w - 2 else
        ('A' if (y >= 3 and abs(x - (w - 1) / 2) <= 2.6 - (y - 3) * 0.2 and y < h - 1) else
         ('a' if y >= 3 and abs(x - (w - 1) / 2) <= 3.6 and y < h - 1 else ('D' if y == 2 else 'd')))), P)
    draw(core, 'south', lambda x, y, w, h: 'D' if y == 0 else ('e' if STAGE >= 2 and crack(x, y, w, h) else 'd'), P, 'e')
    wide = Box('belly_wide', 'body', [-2.0, 0.2, -2.6], [2.0, 4.1, 2.6], 'st')
    draw(wide, 'north', lambda x, y, w, h: 'r' if y <= 2 and 1 <= x < w - 1 else (
        'A' if abs(x - (w - 1) / 2) <= 2.5 and 3 < y < h - 1 else ('D' if y == 3 else 'd')), P)
    # 腹の真ん中を一番太く（丸く見せる帯）
    mid = Box('belly_mid', 'body', [-2.7, 1.2, -1.9], [2.7, 3.3, 1.9], 'st')
    draw(mid, 'south', lambda x, y, w, h: 'D' if y == 0 else 'd', P)
    b += [core, wide, mid]
    # 煤の毛羽: 脇から外へ跳ねる透ける板（左右の対）と尻の房。縁を明るい灰で読ませる
    tuft = [
        'D......D....',
        'aD....Da..D.',
        'dDa..DdD.Dd.',
        'ddDaDddDDdda',
        'dddddddddddd',
    ]
    f = Box('fluff_back', 'body', [-2.0, 0.8, 2.75], [2.0, 3.6, 2.75], 'cl', rim=False, rot=[-25, 0, 0], pivot=[0, 0.8, 2.75])
    f.art = {'south': (tuft, P, ''), 'north': ([ln[::-1] for ln in tuft], P, '')}
    b.append(f)
    # 顎（jaw の支点 0,2.3,-1.6 から前へ）: 下あごと骨の白の歯
    jaw = Box('jaw', 'jaw', [-2.0, 1.2, -3.1], [2.0, 2.4, -1.2], 'st')
    draw(jaw, 'north', lambda x, y, w, h: 'b' if y == 0 and x % 2 == 0 else ('B' if y == 0 else ('a' if y == h - 1 else 'd')), P)
    draw(jaw, 'up', lambda x, y, w, h: 'R' if 1 <= x < w - 1 and y >= 1 else 'b', P)
    b.append(jaw)
    for i, x in enumerate((-1.4, 1.4)):
        b.append(Box(f'fang_low{i}', 'jaw', [x - 0.35, 2.4, -3.0], [x + 0.35, 3.0, -2.5], 'bn'))
    return b


def head():
    b = []
    hd = Box('head', 'head', [-2.9, 2.9, -3.0], [2.9, 6.0, 2.2], 'st')

    def face(x, y, w, h):
        cx = (w - 1) / 2
        # 目: 灰白の点 2 つ（2×2）と上の暗い眉
        for ex in (cx - 2.0, cx + 2.0):
            if abs(x - ex) <= 0.5 and 2 <= y <= 3:
                return 'h'
            if abs(x - ex) <= 1.6 and y == 1:
                return 'k'
        # 上あごの歯の列（下の縁）
        if y == h - 1:
            return 'b' if x % 2 == 0 else 'B'
        if y == h - 2:
            return 'K'
        return 'D' if y == 0 else 'd'
    draw(hd, 'north', face, P)
    draw(hd, 'up', lambda x, y, w, h: 'D' if x in (0, w - 1) or y in (0, h - 1) else ('e' if crack(x, y, w, h, 2) else 'd'), P, 'e')
    draw(hd, 'south', lambda x, y, w, h: 'D' if y == 0 else ('e' if crack(x, y, w, h) else 'd'), P, 'e')
    b.append(hd)
    brow = Box('brow', 'head', [-3.0, 5.2, -3.3], [3.0, 6.2, -2.4], 'st', rot=[0, 0, -6], pivot=[0, 5.7, -2.85])  # 12/02 Blockbench: 眉を傾けた
    draw(brow, 'north', lambda x, y, w, h: 'D' if y == 0 else 'K', P)
    b.append(brow)
    # 上の牙（左右）
    for i, x in enumerate((-1.7, 1.7)):
        if STAGE >= 2 and i == 1:      # 崩れ: 右の上の牙が欠ける
            continue
        b.append(Box(f'fang_up{i}', 'head', [x - 0.4, 2.3, -2.8], [x + 0.4, 3.0, -2.2], 'bn'))
    if STAGE < 2:
        cap = Box('head_cap', 'head', [-2.4, 5.8, -2.5], [2.4, 6.5, 1.8], 'st', rot=[0, 0, 8 * STAGE], pivot=[0, 6.0, 0])
    else:               # 崩れ: 頭の蓋が割れて前の半分が浮く
        cap = Box('head_cap', 'head', [-2.4, 5.8, -0.4], [2.4, 6.5, 1.8], 'st')
        b.append(Box('cap_shard', 'head', [-2.2, 7.0, -3.0], [1.4, 7.7, -1.0], 'st', rot=[-14, 0, 12], pivot=[-0.4, 7.3, -2.0]))
    b.append(cap)
    # 頭の上のぼさぼさの煤の房（十字の透ける板）。その真ん中で燠が燻る
    mane = [
        '.D....D...D.',
        '.aD..Da..Da.',
        'DdaDDddDDdD.',
        'dddddddddddd',
    ]
    for nm, rot in (('mane_a', 0), ('mane_b', 90)):
        m = Box(nm, 'head', [-2.4, 6.2, -0.5], [2.4, 7.8, -0.5], 'cl', rim=False, rot=[0, rot, 0], pivot=[0, 6.2, -0.5])
        m.art = {'north': (mane, P, ''), 'south': ([ln[::-1] for ln in mane], P, '')}
        b.append(m)
    # 燠（光る）: 傾いた大小 2 つの塊。煤の縁に半ば沈む
    c1 = Box('coal', 'head', [-0.9, 6.1, -0.2], [0.9, 7.4, 1.6], 'em', rot=[0, 25, 12], pivot=[0, 6.5, 0.7])
    draw(c1, 'up', lambda x, y, w, h: 'E' if x == w // 2 else 'e', P, 'eE')
    c2 = Box('coal_small', 'head', [0.4, 6.1, 0.8], [1.4, 6.9, 1.8], 'em', rot=[0, -20, -15], pivot=[0.9, 6.3, 1.3])
    rim = Box('coal_rim', 'head', [-1.5, 6.3, -0.8], [1.5, 6.8, 2.1], 'st')
    draw(rim, 'up', lambda x, y, w, h: 'K' if 1 <= x < w - 1 and 1 <= y < h - 1 else 'D', P)
    b += [c1, c2, rim]
    return b


def wisps():
    """煙の尾: 燠から後ろ上へ立つ透ける板 2 枚（十字に）。根もとは燠に沈める"""
    smoke1 = [
        '.....STTS',
        '....STTTs',
        '...sSTTs.',
        '..sSTTs..',
        '.sSTTs...',
        'sSTTs....',
        'SSTs.....',
        'SSs......',
    ]
    smoke2 = [
        '...ST',
        '..STs',
        '.STTs',
        'sSTs.',
        'SSTs.',
        'STs..',
    ]
    b = []
    w1 = Box('wisp_a', 'wisp', [0, 6.6, 0.4], [0, 9.2, 3.8], 'cl', rim=False)
    w1.art = {'east': (smoke1, P, ''), 'west': ([ln[::-1] for ln in smoke1], P, '')}
    w1b = Box('wisp_b', 'wisp', [-1.2, 6.6, 1.6], [1.2, 8.8, 1.6], 'cl', rim=False)
    w1b.art = {'south': (smoke2, P, ''), 'north': (smoke2, P, '')}
    w2 = Box('wisp2_a', 'wisp_2', [0, 8.4, 2.6], [0, 10.4, 4.6], 'cl', rim=False)
    w2.art = {'east': (smoke2, P, ''), 'west': ([ln[::-1] for ln in smoke2], P, '')}
    b += [w1, w1b, w2]
    return b


def limbs():
    b = []
    # 腕（arm_r = -X）: 短く前下へ。先に白い爪 2 本
    b.append(seg('arm_r', 'arm_r', (-2.2, 2.8, -0.2), (-3.6, 1.0, -1.2), 1.3, 1.3, 'st'))
    for i, dz in enumerate((-0.4, 0.4)):
        b.append(seg(f'claw{i}_r', 'arm_r', (-3.5, 1.2, -1.2 + dz), (-3.9, 0.3, -2.0 + dz), 0.5, 0.5, 'bn'))
    # 足（leg_r）: ずんぐりした足と白い爪 3 本
    foot = Box('foot_r', 'leg_r', [-2.0, 0.0, -1.7], [-0.4, 1.4, 0.6], 'st')
    draw(foot, 'north', lambda x, y, w, h: 'D' if y == 0 else 'd', P)
    b.append(foot)
    for i, x in enumerate((-1.8, -1.2, -0.6)):
        b.append(Box(f'toe{i}_r', 'leg_r', [x - 0.25, 0.0, -2.3], [x + 0.25, 0.5, -1.5], 'bn'))
    out = []
    for x in b:
        out.append(x)
        out.append(mirror(x, x.name[:-2] + '_l', x.bone[:-2] + '_l'))
    return out


def model():
    return body() + head() + wisps() + limbs()


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    P0 = dict(P)
    for st, sfx in ((0, ''), (1, '_s1'), (2, '_s2')):
        STAGE = st
        mats, pal = darken(MATS, P0, (1.0, 0.82, 0.66)[st], keep='eE')
        P.clear(); P.update(pal)
        m = model()
        check(m, mats)
        r = build(m, mats, BONES, out / f'soot_child{sfx}_F.geo.json', out / f'soot_child{sfx}_F.png', PPU,
                  f'geometry.soot_child{sfx}_lowpoly', glow_png=out / f'soot_child{sfx}_glow.png')
        print(sfx or 'base', r)
