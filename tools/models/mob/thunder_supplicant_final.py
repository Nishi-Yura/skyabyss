# -*- coding: utf-8 -*-
"""雷乞い（thunder_supplicant）の箱の模型（12/02、手順 1 のラフ）。
  python -I tools/models/mob/thunder_supplicant_final.py <出力フォルダ>
雷翼の背の敵（doc 12）。間合いを保ち、杖を頭上へ掲げて人の足もとに雷の輪を呼ぶ。root が Y 180° 回っているので geo の前は +Z、
骨は今の geo のまま。杖（supplicant_staff）は別の模型で socket_main に付く（StormMobRenderers.java:54）ので作らない。
形: 頭は銅の鳥籠（風見の籠）。格子の中に頭巾の頭と骨の面、籠の上の方に捕らえた雷の玉、てっぺんに風見の矢。
細い胴に羊皮紙色の肩掛け・前へ屈んだ構え・広い袖・裾の広がった長い衣（後ろへ流れ、裾はぼろ）。脚は無く衣だけ。
色: 衣は暗い藍（裾に生成りの稲妻の刺繍）/ 肩掛けと手の布は羊皮紙 / 籠は銅 / 頭巾は黒 / 面は骨の白。
光る所は籠の中の雷の玉だけ（淡い水色）。
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror, build, face_wh, FACES  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/thunder_supplicant_lowpoly.geo.json'
PPU = 2


# ---- この組の道具（storm_ram_final.py と同じ） ----
def mir(b, name, bone):
    m = mirror(b, name, bone)
    for f in ('east', 'west'):
        if f in m.art:
            lines, pal, gl = m.art[f]
            m.art[f] = ([ln[::-1] for ln in lines], pal, gl)
    return m


def wh(b, face):
    return dict(zip(FACES, face_wh(b, PPU)))[face]


def paint(b, faces, fn, pal, glow=''):
    for f in faces:
        w, h = wh(b, f)
        b.art[f] = (fn(w, h, f), pal, glow)
    return b


def fixed(lines):
    return lambda w, h, f: lines


def check_art(boxes, mats):
    for b in boxes:
        if mats[b.mat].get('pat') == 'clear':
            continue
        for f, (lines, _, _) in b.art.items():
            w, h = wh(b, f)
            assert len(lines) == h and all(len(ln) == w for ln in lines), f'絵の大きさ違い {b.name}.{f}: 面 {w}x{h} / 絵 {len(lines[0])}x{len(lines)}'


MATS = {
    'rb': {'ramp': ['#121828', '#171e31', '#1d253b', '#232c45', '#2a344f', '#323d5a', '#3b4766', '#455272'], 'pat': 'plain', 'noise': 0.3},
    'sh': {'ramp': ['#6f6455', '#857a69', '#9a8f7d', '#ada391', '#bfb6a4', '#cfc7b6', '#ddd6c7', '#e9e3d6'], 'pat': 'plain', 'noise': 0.3},
    'cu': {'ramp': ['#3d2717', '#4f331e', '#624026', '#754e2f', '#885d38', '#9a6d43', '#ab7e50', '#bb905f'], 'pat': 'plain', 'noise': 0.3},
    'hd': {'ramp': ['#0b0c12', '#0f1118', '#14161e', '#191c25', '#1f222c', '#252833', '#2b2f3b', '#323643'], 'pat': 'plain', 'noise': 0.2},
    'mk': {'ramp': ['#8a8170', '#9d9482', '#b0a794', '#c1b9a6', '#d0c9b7', '#ddd7c6', '#e8e3d4', '#f2eee2'], 'pat': 'plain', 'noise': 0.2},
    'og': {'ramp': ['#6fc8f2', '#83d2f6', '#97dcf9', '#abe5fb', '#bfeefd', '#d2f5fe', '#e4fbff', '#f4feff'], 'pat': 'plain', 'noise': 0.2, 'glow': True},
    'cl': {'ramp': ['#000000'] * 8, 'pat': 'clear'},
}

P = {
    'c': '#9a6d43', 'C': '#d0a06a', 'd': '#3d2717', 'z': '#d6cbb4', 'Z': '#a89c84', 'k': '#0b0c12', 'K': '#2a2d38',
    'r': '#1d253b', 'R': '#2a344f', 'q': '#5a3a22', 'p': '#c9c0ab', 'e': '#f4feff', 'E': '#97dcf9', 'n': '#14161e',
}


def zig_band(top_from_bottom=6, ch='z', ch2='Z'):
    """衣の裾の刺繍: 下から top_from_bottom 行の所に生成りの稲妻のジグザグ（2 画素の太さ）"""
    def fn(w, h, f):
        out = []
        for y in range(h):
            row = []
            for x in range(w):
                zy = h - top_from_bottom + (0, 1, 2, 3, 2, 1)[x % 6] - 2
                c = ch if y == zy else (ch2 if y == zy + 1 else '.')
                if y >= h - 2:
                    c = 'Z'
                row.append(c)
            out.append(''.join(row))
        return out
    return fn


def cage(w, h, f):
    """籠の格子: 縦の銅の棒（3 画素ごと）と上・中・下の輪"""
    out = []
    for y in range(h):
        row = []
        for x in range(w):
            ring = y in (0, 1, h // 2, h - 2, h - 1)
            bar = x % 4 in (0, 1)
            if ring:
                c = 'C' if y in (0, h // 2) else 'c'
            elif bar:
                c = 'C' if x % 4 == 0 else 'c'
            else:
                c = '.'
            row.append(c)
        out.append(''.join(row))
    return out


def tatter(w, h, f):
    """ぼろの裾: 藍の布で、下の縁が不揃いに裂ける"""
    cut = [(h - 1 - (0, 3, 1, 5, 2, 0, 4, 1)[(x // 2) % 8]) for x in range(w)]
    return [''.join(('R' if y < 2 else 'r') if y <= cut[x] else '.' for x in range(w)) for y in range(h)]


def head():
    b = [
        Box('collar', 'head', [-4.4, 21.0, -2.4], [4.4, 22.4, 6.4], 'cu'),
        paint(Box('hood', 'head', [-3.0, 22.2, -1.2], [3.0, 30.0, 5.2], 'hd'), (), None, P),
        paint(Box('mask', 'head', [-2.6, 23.0, 5.2], [2.6, 28.6, 5.9], 'mk'), ('south',),
              fixed(['pppppppppp', 'pppppppppp', 'pkkpppkkpp', 'pkkkpkkkpp', 'pppppppppp', 'ppppKppppp', 'pppKKppppp',
                     'ppppKppppp', 'pppKpppppp', 'pppppppppp', 'pppppppppp']), P),
        Box('hood_top', 'head', [-2.4, 30.0, -0.6], [2.4, 31.0, 4.6], 'hd'),
        Box('orb', 'head', [-1.5, 31.6, 0.5], [1.5, 34.6, 3.5], 'og'),
        Box('cap', 'head', [-4.2, 36.0, -2.2], [4.2, 37.2, 6.2], 'cu'),
        Box('dome', 'head', [-2.6, 37.2, -0.6], [2.6, 38.6, 4.6], 'cu'),
        Box('vane_pole', 'head', [-0.4, 38.6, 1.6], [0.4, 43.0, 2.4], 'cu'),
        paint(Box('vane', 'head', [0, 41.0, -2.6], [0, 43.6, 6.6], 'cl', rim=False), ('east', 'west'),
              fixed(['.......cC.........', 'cccccccccccccCcc..', 'CCCCCCCCCCCCCCCCCc', 'ccc.....cC......c.', 'c........c........']), P),
    ]
    # 格子の板（前後と左右）と角の柱
    b.append(paint(Box('bars_s', 'head', [-4.1, 22.4, 6.1], [4.1, 36.0, 6.1], 'cl', rim=False), ('north', 'south'), cage, P))
    b.append(paint(Box('bars_n', 'head', [-4.1, 22.4, -2.1], [4.1, 36.0, -2.1], 'cl', rim=False), ('north', 'south'), cage, P))
    b.append(paint(Box('bars_l', 'head', [4.1, 22.4, -2.1], [4.1, 36.0, 6.1], 'cl', rim=False), ('east', 'west'), cage, P))
    b.append(mir(b[-1], 'bars_r', 'head'))
    for i, (x, z) in enumerate(((3.7, -1.8), (3.7, 5.8))):
        p = Box(f'post{i}_l', 'head', [x - 0.5, 22.4, z - 0.5], [x + 0.5, 36.0, z + 0.5], 'cu')
        b += [p, mir(p, f'post{i}_r', 'head')]
    # 屈んだ構え: 籠を少し前（+Z）へ
    for x in b:
        x.frm[2] += 1.2
        x.to[2] += 1.2
    return b


def body():
    return [
        Box('torso', 'body', [-3.4, 13.4, -2.0], [3.4, 21.4, 4.8], 'rb', rot=[-16, 0, 0], pivot=[0, 14, 1]),
        paint(Box('shawl', 'body', [-4.8, 18.6, -2.8], [4.8, 21.8, 5.8], 'sh', rot=[-16, 0, 0], pivot=[0, 14, 1]),
              ('north', 'south', 'east', 'west'), zig_band(4, 'r', 'R'), P),
        paint(Box('shawl_tail', 'body', [-3.6, 13.0, -3.4], [3.6, 18.8, -2.6], 'sh', rot=[-16, 0, 0], pivot=[0, 14, 1]),
              ('north',), zig_band(3, 'r', 'R'), P),
    ]


def robe():
    return [
        paint(Box('skirt_up', 'robe', [-4.4, 6.0, -2.8], [4.4, 14.6, 5.6], 'rb'), (), None, P),
        paint(Box('skirt_lo', 'robe', [-7.2, 0.0, -6.0], [7.2, 7.2, 7.2], 'rb', rot=[-8, 0, 0], pivot=[0, 7, 0.8]),
              ('north', 'south', 'east', 'west'), zig_band(5), P),
        paint(Box('trail', 'robe', [-5.4, 0.0, -5.0], [5.4, 11.0, -5.0], 'cl', rot=[-24, 0, 0], pivot=[0, 11, -5.0], rim=False),
              ('north', 'south'), tatter, P),
        paint(Box('hem_f', 'robe', [-7.0, -1.6, 7.0], [7.0, 0.6, 7.0], 'cl', rot=[-8, 0, 0], pivot=[0, 7, 0.8], rim=False),
              ('north', 'south'), tatter, P),
    ]


def arms():
    b = [
        Box('sleeve_l', 'arm_l', [3.0, 13.0, -2.2], [6.8, 20.2, 2.4], 'rb'),
        # 広い袖: 肘から手首へ広がる袖の下の垂れ（腕を棒に見せない）
        Box('sleeve_drop_l', 'arm_l', [3.2, 11.6, -1.6], [6.6, 14.0, 2.2], 'rb', rot=[-10, 0, 0], pivot=[4.9, 14, 0.3]),
        Box('shoulder_l', 'arm_l', [3.2, 18.4, -2.2], [6.8, 21.0, 2.6], 'sh'),
        paint(Box('cuff_l', 'forearm_l', [3.0, 9.6, -0.2], [6.6, 14.4, 6.4], 'rb', rot=[-14, 0, 0], pivot=[4.8, 13, 2]),
              ('east', 'west', 'north', 'south'), zig_band(3), P),
        Box('hand_l', 'forearm_l', [3.8, 9.0, 4.4], [5.8, 11.6, 6.9], 'sh'),
        paint(Box('cuff_rag_l', 'forearm_l', [6.6, 7.0, 0.4], [6.6, 10.0, 6.2], 'cl', rot=[-14, 0, 0], pivot=[4.8, 13, 2], rim=False),
              ('east', 'west'), tatter, P),
    ]
    out = []
    for x in b:
        out.append(x)
        out.append(mir(x, x.name.replace('_l', '_r'), x.bone.replace('_l', '_r')))
    return out


def staff():
    """雷乞いの杖（骨 socket_main。支点 (-4.8, 10.5, 5.2)、柄は +y、骨の回し -25° で前へ倒れる）。
    銅の柄・手の布の巻き・頭に雷を受ける四角の輪と、輪の中の生成りの稲妻の板・石突き。光らせない（光るのは籠の玉だけ）"""
    X, Y, Z = -4.8, 10.5, 5.2
    b = [
        Box('staff_shaft', 'socket_main', [X - 0.6, Y - 9.0, Z - 0.6], [X + 0.6, Y + 25.0, Z + 0.6], 'cu'),
        Box('staff_foot', 'socket_main', [X - 0.9, Y - 10.2, Z - 0.9], [X + 0.9, Y - 8.6, Z + 0.9], 'hd'),
        Box('staff_wrap', 'socket_main', [X - 0.85, Y - 1.4, Z - 0.85], [X + 0.85, Y + 2.6, Z + 0.85], 'sh'),
        Box('staff_knot', 'socket_main', [X - 1.1, Y + 24.4, Z - 1.1], [X + 1.1, Y + 26.0, Z + 1.1], 'hd'),
        # 頭の輪（x-y の面に立つ四角）
        Box('ring_b', 'socket_main', [X - 2.25, Y + 25.8, Z - 0.5], [X + 2.25, Y + 26.8, Z + 0.5], 'cu'),
        Box('ring_t', 'socket_main', [X - 2.25, Y + 30.6, Z - 0.5], [X + 2.25, Y + 31.6, Z + 0.5], 'cu'),
        Box('ring_l', 'socket_main', [X + 1.25, Y + 26.6, Z - 0.5], [X + 2.25, Y + 30.8, Z + 0.5], 'cu'),
        Box('ring_r', 'socket_main', [X - 2.25, Y + 26.6, Z - 0.5], [X - 1.25, Y + 30.8, Z + 0.5], 'cu'),
    ]
    ZIG = ['..zz', '.zz.', 'zz..', '.zz.', '..zz', '.zz.', 'zz..', '.z..']
    b.append(paint(Box('ring_bolt', 'socket_main', [X - 1.25, Y + 26.8, Z], [X + 1.25, Y + 30.6, Z], 'cl', rim=False),
                   ('north', 'south'), lambda w, h, f: [ln[:w].ljust(w, '.') for ln in (ZIG * 2)[:h]], P))
    for x in b[4:8]:
        paint(x, ('north', 'south'), lambda w, h, f: ['C' * w] + ['c' * w] * (h - 1), P)
    return b


def model():
    return head() + body() + robe() + arms() + staff()


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    boxes = model()
    check_art(boxes, MATS)
    r = build(boxes, MATS, BONES, out / 'thunder_supplicant_F.geo.json', out / 'thunder_supplicant_F.png', PPU,
              'geometry.thunder_supplicant_lowpoly', glow_png=out / 'thunder_supplicant_glow.png')
    print(r)
