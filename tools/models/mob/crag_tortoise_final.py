# -*- coding: utf-8 -*-
"""峰の甲羅（crag_tortoise）の箱の模型（12/02、手順 1 のラフ）。
  python -I tools/models/mob/crag_tortoise_final.py <出力フォルダ>
嵐の高地の亀。人が近いと甲羅に籠り（頭を 3 引く）、1 秒の予告で前へ体当たり（doc 44 の 4.1、`CragTortoise`）。前は -Z。骨は今の geo のまま（leg_fl は +X）。
形: 甲羅が山。低い裾の上に丸い甲、その上に大きな峰 1 つ（少し後ろ寄り・傾いた 3 段）と小さな峰 2 つ（前右・後左で非対称）。峰の頂に雪。
  甲羅の前に庇が張り出し、籠ると頭がその下へ潜る。頭は鈍い楔に鉤の嘴、眉に小さな岩。脚は太く短い柱を外へ開き、白い爪 3 本。短い尖った尾。
色: 甲羅は青みの粘板岩（板の継ぎ目を暗い線・上の縁を明るい線で描く）/ 峰の頂は雪の白 / 肌は暗い焦げ茶（腹側は明るい）/ 嘴・爪は骨の白。
光る所: 大きな峰の割れ目だけ（雷に打たれた跡のジグザグ。淡い黄白。四方の面に描く）。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror, build, seg, face_wh  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/crag_tortoise_lowpoly.geo.json'
PPU = 2

MATS = {
    'rk': {'ramp': ['#22272e', '#2c323a', '#373e47', '#434b55', '#505964', '#5e6873', '#6d7782', '#7e8892'], 'pat': 'plain', 'noise': 0.3},
    'rd': {'ramp': ['#1a1e24', '#21262d', '#293037', '#323a42', '#3c444d', '#464f59', '#515a64', '#5c6570'], 'pat': 'plain', 'noise': 0.3},
    'sn': {'ramp': ['#9aa4b0', '#aab3be', '#b9c2cb', '#c7cfd7', '#d4dbe2', '#e0e6eb', '#ebf0f3', '#f6f8fa'], 'pat': 'plain', 'noise': 0.2},
    'sk': {'ramp': ['#211a14', '#2a2119', '#33291f', '#3d3125', '#483a2c', '#534434', '#5e4e3c', '#6a5944'], 'pat': 'plain', 'noise': 0.3},
    'bl': {'ramp': ['#4e4232', '#5b4e3b', '#685a45', '#76674f', '#83745a', '#918265', '#9f9071', '#ad9e7d'], 'pat': 'plain', 'noise': 0.3},
    'bn': {'ramp': ['#7a7262', '#8e8674', '#a29a87', '#b5ae9a', '#c6c0ad', '#d6d1c0', '#e4e0d2', '#f0ede3'], 'pat': 'plain', 'noise': 0.2},
    'cl': {'ramp': ['#000000'] * 8, 'pat': 'clear'},
}

P = {
    'k': '#14171c', 'd': '#262c33', 'D': '#1c2026', 'r': '#4a535d', 'S': '#8d97a2', 'L': '#a3adb7',
    'w': '#f2f5f8', 'W': '#cfd7df', 'g': '#fff3a8', 'G': '#fffbe0', 'y': '#e8c860',
    'h': '#1a140f', 'H': '#6e5c47', 'b': '#e8e3d4', 'B': '#b8b09c', 'e': '#0c0a08',
}


def paint(b, faces, fn, glow=''):
    """面の画素を関数で描く（1 単位 = 2 画素）。fn(x, y, w, h) -> 字（'.' は下地のまま）"""
    dims = dict(zip(('north', 'south', 'east', 'west', 'up', 'down'), face_wh(b, PPU)))
    for f in faces:
        w, h = dims[f]
        b.art[f] = ([''.join(fn(x, y, w, h) for x in range(w)) for y in range(h)], P, glow)
    return b


def scutes(x, y, w, h):
    """甲の板: 大きな板（12 x 8 画素）を半分ずつずらす。継ぎ目は暗く、板の上の縁だけ明るい"""
    # 大きな板を 3 枚だけ（継ぎ目は縦 2 本、上の縁を明るく）。石垣に見える細かい目地は入れない
    if x in (w // 3, w - 1 - w // 3):
        return 'D'
    if y == 0:
        return 'S'
    return '.'


def marginal(x, y, w, h):
    """裾の縁の板（亀の縁甲板）: 縦の継ぎ目だけ。板の上の縁を明るく、下を暗く"""
    if x in (w // 4, w // 2, w - 1 - w // 4):
        return 'D'
    if y == 0:
        return 'L'
    if y == 1:
        return 'S'
    if y == h - 1:
        return 'k'
    return '.'


def strata(x, y, w, h):
    """峰の横の地層: 列ごとに高さのずれた暗い線（山の岩肌）"""
    if y == 0:
        return 'r'
    return '.'


def crack(x, y, w, h):
    """雷の割れ目: 上から下へ斜めに走る細いジグザグ（芯 1 画素は明るい黄白、両脇は黄、その外は暗い）"""
    zig = (0, 1, 2, 3, 2, 1, 2, 3, 4, 3)
    c = w // 2 - 2 + zig[y % len(zig)]
    if x == c:
        return 'G'
    if x == c + 1:
        return 'g'
    if x in (c - 1, c + 2):
        return 'k'
    o = strata(x, y, w, h)
    return o


def crack_snow(x, y, w, h):
    """峰の上の段: 上の数行は雪（下へぎざぎざに垂れる）、その下は割れ目"""
    if y == 0:
        return 'L'
    return crack(x, y, w, h)


def ledge(x, y, w, h):
    """峰の段の縁: 上を明るく、下を暗く"""
    if y == 0:
        return 'L'
    if y == h - 1:
        return 'D'
    return '.'


def snowcap(x, y, w, h):
    return 'L' if y == 0 or x == 0 else '.'


def shell():
    sides = ('east', 'west', 'north', 'south')
    b = [
        # 裾: 低く広い
        paint(Box('skirt', 'body', [-9.5, 5.5, -9.0], [9.5, 8.5, 9.5], 'rk', rot=[-5, 0, 0], pivot=[0, 6, 9]), sides, marginal),
        # 甲: 段で細る山の裾野
        paint(Box('tier1', 'body', [-8.2, 8.0, -7.8], [8.2, 11.0, 8.2], 'rk', rot=[-5, 0, 0], pivot=[0, 6, 9]), sides, scutes),
        paint(Box('tier2', 'body', [-6.4, 10.5, -6.0], [6.4, 13.0, 6.6], 'rk', rot=[0, 6, 0], pivot=[0, 10.5, 0.3]), sides, strata),
        # 庇: 前へ張り出し、少し下を向く（籠った頭がこの下に入る）
        paint(Box('visor', 'body', [-6.5, 7.5, -14.0], [6.5, 10.0, -8.0], 'rk', rot=[-14, 0, 0], pivot=[0, 9.0, -8.5]),
              ('north', 'east', 'west'), ledge),
        Box('rear_lip', 'body', [-5.5, 6.5, 9.0], [5.5, 9.0, 11.0], 'rk', rot=[12, 0, 0], pivot=[0, 8.0, 9.5]),
        Box('plastron', 'body', [-8.5, 4.8, -8.0], [8.5, 5.6, 8.5], 'bl'),
        # 大きな峰: 少し後ろ寄りに 3 段。割れ目が光る
        paint(Box('peak1', 'body', [-4.6, 12.5, -3.5], [4.6, 16.5, 5.0], 'rd', rot=[0, -8, 0], pivot=[0, 12.5, 0.8]), sides, crack, 'gG'),
        paint(paint(Box('peak2', 'body', [-3.0, 16.0, -2.0], [3.0, 18.4, 3.5], 'rd', rot=[0, 14, 4], pivot=[0, 16, 0.8]), sides, crack_snow, 'gG'), ('up',), snowcap),
        # 小さな峰（前右・後左）: 外へ傾き、頂に雪
        seg('peak_fr', 'body', (-4.5, 11.0, -4.0), (-7.0, 16.5, -6.0), 4.6, 4.6, 'rd'),
        seg('peak_fr2', 'body', (-6.6, 16.0, -5.7), (-7.2, 17.6, -6.3), 2.6, 2.6, 'rk'),
        seg('peak_bl', 'body', (5.0, 11.0, 4.0), (7.4, 15.4, 6.0), 4.2, 4.2, 'rd'),
        seg('peak_bl2', 'body', (7.1, 15.0, 5.8), (7.8, 16.8, 6.3), 2.2, 2.2, 'rk'),
        # 甲の脇の小岩（左右で位置を変える）
        Box('knob_a', 'body', [7.0, 8.5, -5.0], [10.0, 11.0, -2.0], 'rd', rot=[0, 20, -10], pivot=[8, 9.5, -3.5]),
        Box('knob_b', 'body', [-10.0, 8.5, 1.5], [-7.0, 10.5, 4.5], 'rd', rot=[0, -15, 12], pivot=[-8, 9.5, 3]),
    ]
    return b


def eye_fn(x, y, w, h):
    return '.'


def head():
    b = [
        Box('neck', 'head', [-2.6, 4.0, -11.0], [2.6, 8.6, -6.5], 'sk'),
        Box('skull', 'head', [-3.2, 4.0, -14.0], [3.2, 9.4, -9.0], 'sk'),
        # 鉤の嘴: 上は前へ下りる鉤、下あごは明るい
        paint(Box('beak_up', 'head', [-2.4, 5.4, -16.5], [2.4, 8.8, -13.5], 'bn', rot=[-18, 0, 1.5], pivot=[0, 8.4, -13.7]),
              ('north', 'east', 'west'), lambda x, y, w, h: 'B' if y == h - 1 else '.'),
        Box('beak_lo', 'head', [-2.2, 3.6, -15.3], [2.2, 5.0, -12.5], 'bn'),
        Box('mouth', 'head', [-2.5, 4.9, -14.9], [2.5, 5.5, -12.5], 'sk'),
        # 眉の小さな岩（山の甲と同じ石）
        Box('brow', 'head', [-3.6, 8.8, -13.5], [3.6, 10.2, -10.1], 'rk', rot=[-10, 0, 1.5], pivot=[0, 9.2, -11.5]),
        Box('brow_crag', 'head', [-1.3, 9.8, -12.5], [1.3, 11.8, -10.3], 'rd', rot=[-16, 18, 1.5], pivot=[0, 10.2, -11.3]),
        # 目: 眉の下の小さな暗い目と明るい縁
        paint(Box('eye_l', 'head', [3.0, 7.2, -13.1], [3.5, 8.6, -11.5], 'sk'), ('east',),
              lambda x, y, w, h: 'e' if y >= 1 else 'B'),
    ]
    b.append(mirror(b[-1], 'eye_r', 'head'))
    return b


def leg(tag, x, z, front):
    """太く短い脚。front なら足先をやや前へ、後ろ脚は後ろへ。x は骨の支点の X（符号のまま）"""
    s = 1 if x > 0 else -1
    dz = -1.5 if front else 1.5
    bone = f'leg_{tag}'
    foot = (x + s * 2.4, 1.2, z + dz)
    b = [
        seg(f'{tag}_up', bone, (x - s * 0.5, 7.0, z), (x + s * 2.0, 3.0, z + dz * 0.6), 5.0, 5.0, 'sk'),
        seg(f'{tag}_lo', bone, (x + s * 1.6, 3.8, z + dz * 0.5), foot, 4.6, 4.6, 'sk'),
        # 前に貼った岩の鱗（甲羅と同じ石）
        seg(f'{tag}_plate', bone, (x + s * 0.8, 6.0, z - 2.4), (x + s * 2.4, 2.8, z - 2.6 + dz * 0.4), 1.2, 3.6, 'rk'),
        Box(f'{tag}_foot', bone, [foot[0] - 2.6, 0.0, foot[2] - 2.8], [foot[0] + 2.6, 1.8, foot[2] + 2.4], 'sk'),
    ]
    cz = foot[2] - 2.8 if front else foot[2] - 2.8
    for i, dx in enumerate((-1.7, 0, 1.7)):
        b.append(Box(f'{tag}_cl{i}', bone, [foot[0] + dx - 0.6, 0.0, cz - 1.4], [foot[0] + dx + 0.6, 1.2, cz + 0.4], 'bn',
                     rot=[-14, 0, 0], pivot=[foot[0] + dx, 1.0, cz]))
    return b


def tail():
    return [
        seg('tail_a', 'tail', (0, 6.2, 8.0), (0, 5.2, 12.5), 3.0, 3.4, 'sk'),
        seg('tail_b', 'tail', (0, 5.4, 12.0), (0, 4.4, 15.2), 1.6, 1.8, 'sk'),
        Box('tail_knob', 'tail', [-1.2, 6.2, 9.2], [1.2, 7.4, 11.0], 'rk', rot=[-20, 0, 0], pivot=[0, 6.6, 10]),
    ]


def model():
    b = shell() + head() + tail()
    b += leg('fl', 5.0, -5.0, True) + leg('fr', -5.0, -5.0, True)
    b += leg('bl', 5.0, 5.0, False) + leg('br', -5.0, 5.0, False)
    return b


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    r = build(model(), MATS, BONES, out / 'crag_tortoise_F.geo.json', out / 'crag_tortoise_F.png', PPU,
              'geometry.crag_tortoise_lowpoly', glow_png=out / 'crag_tortoise_glow.png')
    print(r)
