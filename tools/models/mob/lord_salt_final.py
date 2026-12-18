# -*- coding: utf-8 -*-
"""白殻の主（lord_salt）の箱の模型（12/02、手順 1 の設計ファイル）。
  python -I tools/models/mob/lord_salt_final.py <出力フォルダ>
深淵の層の主（doc 15 の 9.7・doc 36）。塩の白の巨きな巻貝。殻が閉じると首を引っこめる（アニメ closed）。前は -Z、左は -X、1 単位 = 1 画素。骨は今の geo のまま。
形: 太い管が渦を巻いて縮んでいく巨殻（管の節は回した箱をつないで描く。巻くほど左 -X へずれる）・前の下で開く厚い口の縁・
殻の右肩から立つ塩の結晶の柱の群れと、その上に浮く塩のかけら・殻の背から突き出す細い管の口（渦の管）・
広く平たい足と後ろへ細る足の尾・前へ高く伸ばした太い首・大きな頭（下に厚い唇と口の触手）・頭の上の二本の長い目の柄。
色: 殻は塩の白（影は冷たい灰）と巻きの筋の灰青 / 体は青みの灰の肉に白い塩の粒 / 結晶は白と淡い青緑 / 口の中と管の口は暗い藍。
光る所は足の縁をめぐる粘液（青緑）だけ（doc 15 の「足の縁の光る粘液」）。
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror, build  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/lord_salt_lowpoly.geo.json'

MATS = {
    'sh': {'ramp': ['#6c7476', '#828a8b', '#99a1a1', '#b0b7b6', '#c6cccb', '#d8dddb', '#e7ebe9', '#f4f7f5'], 'pat': 'plain', 'noise': 0.5},
    'sg': {'ramp': ['#4a5560', '#59656f', '#68757e', '#78858d', '#88959c', '#99a5ab', '#aab5ba', '#bbc5c9'], 'pat': 'plain', 'noise': 0.4},
    'fl': {'ramp': ['#3e4748', '#4b5556', '#596364', '#677172', '#757f80', '#848d8e', '#939c9c', '#a3abab'], 'pat': 'plain', 'noise': 0.7},
    'fs': {'ramp': ['#5d6769', '#6c7678', '#7b8587', '#8a9496', '#9aa3a4', '#aab2b3', '#bac1c2', '#cad0d0'], 'pat': 'stone', 'noise': 0.6},
    'cr': {'ramp': ['#6fa9a6', '#82b9b5', '#96c8c3', '#abd6d0', '#c0e2dc', '#d4ece7', '#e6f5f1', '#f6fcfa'], 'pat': 'crystal', 'noise': 0.2},
    'mo': {'ramp': ['#0b0f1c', '#101528', '#161c33', '#1c233e', '#232b49', '#2b3454', '#343e60', '#3d486c'], 'pat': 'plain', 'noise': 0.2},
    'gl': {'ramp': ['#3fa99f', '#55bbb0', '#6bcbc0', '#82d8ce', '#99e3da', '#b0ece5', '#c8f4ee', '#e0fbf7'], 'pat': 'plain', 'noise': 0.3, 'glow': True},
    'ey': {'ramp': ['#05070c', '#0a0d15', '#10141e', '#161b27', '#1d2330', '#242b39', '#2c3443', '#353e4d'], 'pat': 'plain', 'noise': 0.1},
    'cl': {'ramp': ['#000000'] * 8, 'pat': 'clear'},
}

P = {
    'w': '#f4f7f5', 'W': '#ffffff', 'v': '#c6cccb', 'u': '#99a1a1', 'b': '#68757e', 'B': '#4a5560',
    'f': '#596364', 'F': '#a3abab', 's': '#e7ebe9',
    'm': '#161c33', 'M': '#2b3454', 'k': '#05070c', 'K': '#353e4d',
    't': '#82d8ce', 'T': '#c8f4ee',
}

# 殻の管の渦: 中心 (y CY, z CZ)、角 a = A0 - t、管の芯の半径 R0·exp(-K t)
CY, CZ = 24.0, 7.0
A0, R0, K = 225.0, 15.0, 0.0018
T_END, STEP = 700.0, 20.0


def shell_tube():
    """回した箱をつないだ渦の管。巻くほど細く、左（-X）へずれる"""
    b = []
    t, i = 0.0, 0
    while t <= T_END:
        a = math.radians(A0 - t)
        r = R0 * math.exp(-K * t)
        th = 9.6 * math.exp(-K * t)        # 管の太さ（y-z）
        wx = 20.0 * math.exp(-K * 0.9 * t)  # 管の幅（x）
        xc = -t / 360.0 * 12.0              # 巻くほど左へ
        zc, yc = CZ + r * math.cos(a), CY + r * math.sin(a)
        dz, dy = math.sin(a), -math.cos(a)  # 進む向き（t が増える向き）
        beta = math.degrees(math.atan2(dy, dz))
        ln = r * math.radians(STEP) * 1.12 + 0.6
        bx = Box(f'tube_{i:02d}', 'shell', [xc - wx / 2, yc - th / 2, zc - ln / 2], [xc + wx / 2, yc + th / 2, zc + ln / 2],
                 'sh', rot=[round(beta, 2), 0, 0], pivot=[round(xc, 3), round(yc, 3), round(zc, 3)])
        # 管の節の筋（巻きの向きに直角）: 東西の面は縦の筋、上下の面は 1 行の筋
        bx.tiles = [(('east', 'west'), ['vwwwu'], P, '', 0), (('east', 'west'), ['vwwwu'], P, '', 1),
                    (('up', 'down'), ['b'], P, '', 0)]
        if i % 2 == 0:
            bx.tiles.append((('up', 'down', 'north', 'south'), ['bu'], P, '', 1))
        b.append(bx)
        t += STEP
        i += 1
    return b


def lord():
    b = shell_tube()
    b += [
        # 殻の芯（渦の内側を塞ぐ）と、前の下の厚い口の縁（首はここから出入りする）
        Box('shell_core', 'shell', [-20.0, 20.4, 3.4], [-10.0, 27.6, 10.6], 'sg'),
        Box('umbilicus', 'shell', [-8.0, 17.0, 0.0], [-1.0, 31.0, 14.0], 'sg'),
        Box('lip_top', 'shell', [-9.8, 15.0, -9.0], [9.8, 18.4, -2.0], 'sh', rot=[-20, 0, 0], pivot=[0, 16.0, -4.0]),
        Box('lip_l', 'shell', [-11.4, 4.0, -8.6], [-7.6, 17.4, -2.4], 'sh', rot=[0, 12, 0], pivot=[-9.0, 10.0, -4.0]),
        Box('aperture', 'shell', [-7.8, 6.0, -6.6], [7.8, 15.4, -3.4], 'mo'),
        # 殻の右肩の塩の結晶の柱（高さを変えて三本）と、上に浮くかけら
        Box('spire_a', 'shell', [4.0, 30.0, 4.0], [8.0, 48.0, 8.0], 'cr', rot=[-8, 0, -14], pivot=[6.0, 31.0, 6.0]),
        Box('spire_b', 'shell', [7.6, 28.0, 8.0], [10.6, 41.0, 11.0], 'cr', rot=[10, 0, -30], pivot=[9.0, 29.0, 9.5]),
        Box('spire_c', 'shell', [3.0, 29.0, 9.6], [5.6, 38.0, 12.2], 'cr', rot=[24, 0, 6], pivot=[4.3, 30.0, 11.0]),
        Box('spire_foot', 'shell', [2.4, 28.0, 2.6], [10.4, 32.0, 12.6], 'fs'),
        Box('shard_a', 'shell', [8.6, 51.0, 3.0], [11.4, 56.0, 5.8], 'cr', rot=[0, 45, 18], pivot=[10.0, 53.5, 4.4]),
        Box('shard_b', 'shell', [2.0, 52.0, 10.0], [4.0, 55.6, 12.0], 'cr', rot=[0, 45, -20], pivot=[3.0, 53.8, 11.0]),
        Box('shard_c', 'shell', [12.0, 45.0, 11.0], [13.6, 48.0, 12.6], 'cr', rot=[30, 45, 0], pivot=[12.8, 46.5, 11.8]),
        # 殻の背から突き出す管の口（渦の管）
        Box('spout_a', 'shell', [-7.0, 31.0, 14.6], [-2.6, 42.0, 19.0], 'sh', rot=[-45, 0, 0], pivot=[-4.8, 33.4, 16.8]),
        Box('spout_b', 'shell', [-11.0, 19.6, 18.2], [-7.4, 29.0, 21.8], 'sh', rot=[-75, 0, 8], pivot=[-9.2, 22.4, 20.0]),
        # 足（骨 body）: 広く平たい足・その上の肉・前の細り・縁の光る粘液
        Box('foot', 'body', [-11.0, 0.6, -19.0], [11.0, 6.6, 14.0], 'fl'),
        Box('mantle', 'body', [-9.4, 6.0, -14.0], [9.4, 10.6, 11.0], 'fs'),
        Box('hump', 'body', [-10.0, 9.6, -6.0], [6.0, 14.6, 16.0], 'fs'),
        Box('foot_front', 'body', [-8.4, 0.6, -24.6], [8.4, 5.0, -18.6], 'fl'),
        Box('slime', 'body', [-11.5, 0.0, -19.5], [11.5, 1.2, 14.5], 'gl'),
        Box('slime_front', 'body', [-8.9, 0.0, -25.1], [8.9, 1.2, -18.6], 'gl'),
        # 足の尾（骨 tail）: 後ろへ細る三段と縁の粘液
        Box('tail_a', 'tail', [-8.6, 0.6, 13.0], [8.6, 5.6, 21.0], 'fl'),
        Box('tail_b', 'tail', [-5.6, 0.6, 20.4], [5.6, 4.2, 27.0], 'fl'),
        Box('tail_c', 'tail', [-3.0, 0.6, 26.4], [3.0, 2.8, 31.0], 'fl'),
        Box('tslime_a', 'tail', [-9.1, 0.0, 13.0], [9.1, 1.2, 21.5], 'gl'),
        Box('tslime_b', 'tail', [-6.1, 0.0, 21.0], [6.1, 1.2, 27.5], 'gl'),
        Box('tslime_c', 'tail', [-3.5, 0.0, 27.0], [3.5, 1.2, 31.5], 'gl'),
        # 首（骨 neck、支点 (0, 11.5, -11.5)）: 前へ高く伸びる太い首。根は足に深く沈める
        Box('neck_low', 'neck', [-6.0, 3.0, -16.5], [6.0, 18.0, -6.5], 'fl', rot=[NECK, 0, 0], pivot=[0, 11.5, -11.5]),
        Box('neck_high', 'neck', [-4.8, 14.0, -15.6], [4.8, 33.0, -7.4], 'fl', rot=[NECK, 0, 0], pivot=[0, 11.5, -11.5]),
        # 頭（骨 head、支点 (0, 27.6, -24.15)）: 大きな丸い頭・厚い唇・口・口の触手
        Box('skull', 'head', [-7.6, 22.4, -34.0], [7.6, 33.0, -19.0], 'fl'),
        Box('brow', 'head', [-6.6, 32.0, -32.0], [6.6, 34.6, -20.6], 'fs'),
        Box('lip_up', 'head', [-8.6, 21.8, -38.0], [8.6, 26.2, -31.0], 'fs'),
        Box('lip_lo', 'head', [-7.6, 19.0, -37.0], [7.6, 22.2, -30.0], 'fl'),
        Box('mouth', 'head', [-6.0, 21.4, -37.8], [6.0, 22.6, -31.6], 'mo'),
        Box('feeler_l', 'head', [-13.0, 19.6, -37.6], [-7.6, 21.8, -34.0], 'fl', rot=[0, -24, -12], pivot=[-8.0, 20.6, -35.0]),
        # 目の柄（骨 stalk_l / stalk_r）: 長い柄と先の目の玉
        Box('stalk_l', 'stalk_l', [-3.6, 30.0, -26.4], [-1.6, 44.0, -24.4], 'fl', rot=[0, 0, 12], pivot=[-2.53, 32.2, -25.3]),
        Box('eye_l', 'stalk_l', [-6.6, 42.4, -27.6], [-2.4, 46.6, -23.4], 'fs', rot=[0, 0, 12], pivot=[-2.53, 32.2, -25.3]),
    ]
    by = {x.name: x for x in b}
    # 体の塩の粒・唇の縁・口の雫（光らない）
    by['foot'].tiles = [(('north', 'south', 'east', 'west'), ['F..f.F...f'], P, '', 1), (('north', 'south', 'east', 'west'), ['.f...F..f.'], P, '', 3)]
    by['mantle'].tiles = [(('north', 'south', 'east', 'west'), ['s..ss...s.'], P, '', 1)]
    by['neck_high'].tiles = [(('north', 'south', 'east', 'west'), ['F.f..'], P, '', 4), (('north', 'south', 'east', 'west'), ['.f..F'], P, '', 10)]
    by['lip_up'].tiles = [(('north', 'east', 'west'), ['s'], P, '', -1)]
    by['lip_lo'].tiles = [(('north', 'east', 'west'), ['F'], P, '', 0), (('north',), ['..T......T....'], P, '', 1)]
    by['brow'].tiles = [(('up',), ['Fs'], P, '', 1)]
    by['eye_l'].art = {f: (['....', '.kk.', '.kK.', '....'], P, '') for f in ('north', 'west', 'east', 'south')}
    um = []
    for y in range(14):
        row = ''
        for z in range(14):
            d = max(abs(y - 6.5), abs(z - 6.5))
            row += 'v' if d > 5.5 else ('b' if 4.5 < d <= 5.5 else ('u' if 2.5 < d <= 3.5 else ('B' if d <= 1 else 'v')))
        um.append(row)
    by['umbilicus'].art = {'east': (um, P, '')}
    by['aperture'].tiles = [(('north',), ['M'], P, '', 0)]
    for n in ('spout_a', 'spout_b'):
        by[n].tiles = [(('north', 'south', 'east', 'west'), ['vwu'], P, '', -1)]
        by[n].art = {'up': (['bbbb', 'bmmb', 'bmmb', 'bbbb'], P, '')}
    for src, nm, bone in (('feeler_l', 'feeler_r', 'head'), ('stalk_l', 'stalk_r', 'stalk_r'), ('eye_l', 'eye_r', 'stalk_r'),
                          ('lip_l', 'lip_r', 'shell')):
        b.append(mirror(by[src], nm, bone))
    return b


NECK = 38

if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    r = build(lord(), MATS, BONES, out / 'lord_salt_F.geo.json', out / 'lord_salt_F.png', 1,
              'geometry.lord_salt_lowpoly', glow_png=out / 'lord_salt_glow.png')
    print(r)
