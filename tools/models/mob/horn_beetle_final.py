# -*- coding: utf-8 -*-
"""雷角の兜虫（horn_beetle）の箱の模型（12/02、手順 1 のラフ）。
  python -I tools/models/mob/horn_beetle_final.py <出力フォルダ>
雷晶の空洞の道中の敵（doc 55 の 4 の 7）。頭を上げて二本の角の間に雷を溜め、前へ放つ（アニメ bolt で head が 22° 上がる）。
前は -Z、_l は +X、1 単位 = 2 画素。骨は今の geo のまま。
形: ヘラクレス型の上下二本の角（上の角は胸の盾から前へ伸びて先が下へ曲がり、下の角は小さな頭から前へ伸びて先が上へ反る。間の隙間が雷の溜まる所）・
高く丸い藍の鞘翅（真ん中の合わせ目）・胸の盾（head の骨。頭と一緒に上がる）・片側 3 本の節の脚（前は前へ、後ろは後ろへ開く。先は白い爪）。
色: 殻は濃い藍（縁は明るい青灰の線）/ 腹と脚は黒い藍 / 鞘翅に淡い黄の稲妻の模様（主題）/ 爪は骨の白 / 目は琥珀。
光る所は二本の角の向き合う内側の縁だけ（雷を溜める所。稲妻の淡い黄）。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror_lr, build, rod_up, rod_fwd  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/horn_beetle_lowpoly.geo.json'

MATS = {
    'sh': {'ramp': ['#0c0d1e', '#141630', '#1c2042', '#252b54', '#303866', '#3d4678', '#4c578b', '#5e6a9e'], 'pat': 'plain', 'noise': 0.3},
    'hn': {'ramp': ['#0a0a16', '#111224', '#191a32', '#222440', '#2c2f50', '#383c62', '#464b74', '#575d88'], 'pat': 'plain', 'noise': 0.25},
    'ub': {'ramp': ['#0e0e16', '#15151f', '#1c1c28', '#242432', '#2d2d3d', '#373748', '#424254', '#4e4e61'], 'pat': 'plain', 'noise': 0.3},
    'bn': {'ramp': ['#77736a', '#8b877d', '#9f9b91', '#b3afa4', '#c6c2b7', '#d6d3c9', '#e4e2d9', '#f0eee7'], 'pat': 'plain', 'noise': 0.2},
    # 12/02 手順 2: 光は体の藍から離して稲妻の淡い黄に（決まり 9。鞘翅の稲妻の模様と同じ主題）
    'gl': {'ramp': ['#c8a838', '#d4b644', '#dec452', '#e8d062', '#f0dc74', '#f6e688', '#fbf0a0', '#fff8c8'], 'pat': 'plain', 'noise': 0.3, 'glow': True},
    'cl': {'ramp': ['#000000'] * 8, 'pat': 'clear'},
}

P = {
    'k': '#07070f', 'D': '#141630', 'd': '#252b54', 's': '#3d4678', 'L': '#7a86b8', 'l': '#5e6a9e',
    'y': '#f0e07a', 'Y': '#b8a64e', 'a': '#e0a030', 'A': '#ffd870',
    'g': '#7ccaf6', 'G': '#d8f4ff', 'w': '#f0eee7', 'W': '#b3afa4',
}


def zig_lines(w, h, along_x, amp, period, col='y', edge='Y'):
    """w x h の面に稲妻のジグザグ（1 本）。along_x = 横へ走る（縦の面）/ 縦へ走る（上の面）"""
    g = [['.'] * w for _ in range(h)]
    n = w if along_x else h
    c = (h if along_x else w) // 2
    prev = None
    for i in range(n):
        ph = i % period
        off = (ph if ph < period // 2 else period - ph) - period // 4
        off = int(off * amp * 4 / max(1, period))
        v = c + off
        pts = [v] if prev is None else list(range(min(prev, v), max(prev, v) + 1))
        for q in pts:
            for dq, ch in ((0, col), (1, edge)):
                qq = q + dq
                if along_x and 0 <= qq < h:
                    if g[qq][i] == '.' or ch == col:
                        g[qq][i] = ch
                elif not along_x and 0 <= qq < w:
                    if g[i][qq] == '.' or ch == col:
                        g[i][qq] = ch
        prev = v
    return [''.join(r) for r in g]


def beetle():
    b = []
    # ---- 体: 腹の芯・左の鞘翅（右は写し）・鞘翅の肩の丸み・後ろのすぼまり
    b.append(Box('abdomen', 'body', [-6.0, 4.4, -6.0], [6.0, 9.0, 9.0], 'ub'))
    tilt = {'rot': [-7, 0, 12], 'pivot': [0, 13.0, -5.6]}
    ely = Box('elytron_l', 'body', [0.0, 5.6, -5.6], [7.6, 13.0, 9.6], 'sh', **tilt)
    ely.art = {'up': (zig_lines(15, 30, False, 4, 14), P, ''),
               'east': (zig_lines(30, 15, True, 3, 14), P, '')}
    ely.tiles = [(('east', 'north', 'south'), ['L'], P, '', 0)]
    hump = Box('ely_hump_l', 'body', [0.0, 12.6, -4.6], [5.4, 15.2, 8.2], 'sh', **tilt)
    hump.art = {'up': (zig_lines(11, 26, False, 3, 14), P, '')}
    hump.tiles = [(('east', 'north', 'south'), ['L'], P, '', 0)]
    tip = Box('ely_tip_l', 'body', [0.0, 5.8, 9.0], [6.4, 11.8, 11.6], 'sh', rot=[-30, 0, 12],  # 12/02 Blockbench: 尻を反らす
               pivot=[0, 13.0, -5.6])
    tip.tiles = [(('east', 'up', 'south'), ['L'], P, '', 0)]
    b += [ely, hump, tip]
    # ---- 胸の盾（head の骨）: 鞘翅の前へ沈めて継ぐ。前の縁は厚い
    pron = Box('pronotum', 'head', [-5.6, 7.0, -12.6], [5.6, 13.6, -5.0], 'sh')
    pron.art = {'up': (['L' * 22] + ['l' + 's' * 20 + 'l'] * 2 + ['s' * 22] * 11 + ['d' * 22] * 2, P, '')}
    # 12/02 Blockbench: 胸の盾の上にも小さな稲妻（鞘翅の模様の続き）
    up = [list(r) for r in pron.art['up'][0]]
    for x, y in ((11, 4), (10, 5), (11, 6), (12, 6), (11, 7), (10, 8)):
        up[y][x] = 'y'
    pron.art['up'] = ([''.join(r) for r in up], P, '')
    pron.tiles = [(('east', 'west', 'north'), ['L'], P, '', 0)]
    pron_lip = Box('pron_lip', 'head', [-4.6, 11.0, -14.0], [4.6, 14.2, -12.2], 'sh', rot=[18, 0, 0], pivot=[0, 13.6, -12.4])
    pron_lip.tiles = [(('east', 'west', 'north', 'up'), ['L'], P, '', 0)]
    b += [pron, pron_lip]
    # 小さな頭（下の角の根）・琥珀の目
    b.append(Box('head_s', 'head', [-2.8, 6.0, -15.2], [2.8, 10.4, -11.8], 'hn'))
    eye = Box('eye_l', 'head', [2.6, 8.2, -14.6], [3.2, 9.6, -13.2], 'hn',
              art={'east': (['AaA', 'aaa', 'Aaa'], P, ''), 'west': (['AaA', 'aaa', 'aaA'], P, ''),
                   'north': (['aA', 'aa', 'aa'], P, '')})
    b.append(eye)
    # ---- 上の角: 胸の盾の前から前・少し上へ、先は下へ曲がる。下の面（内側）が光る
    up_pts = [(0, 12.6, -12.0), (0, 16.6, -16.4), (0, 17.6, -21.4), (0, 14.4, -25.2)]
    up_hw = [(3.8, 3.4), (3.0, 2.8), (2.2, 2.0)]
    for i in range(3):
        h, w = up_hw[i]
        s = rod_fwd(f'horn_up{i}', 'head', up_pts[i], up_pts[i + 1], h, w, 'hn', ext1=0.5 if i < 2 else 0)
        n = max(1, int(round(((up_pts[i + 1][1] - up_pts[i][1]) ** 2 + (up_pts[i + 1][2] - up_pts[i][2]) ** 2) ** 0.5 * 2)))
        hh = int(round(h * 2))
        b.append(s)
        # 内側（下）の光る縁: 角の下へ半分沈めた細い角材
        pa, pb = up_pts[i], up_pts[i + 1]
        dy = h / 2 - 0.2
        b.append(rod_fwd(f'horn_up_glow{i}', 'head', (0, pa[1] - dy, pa[2]), (0, pb[1] - dy, pb[2]), 0.8, w * 0.6, 'gl'))
    # 上の角の下の歯（内側に 2 本。白い歯の先）
    b.append(Box('horn_up_tooth', 'head', [-0.7, 14.0, -21.0], [0.7, 16.4, -19.8], 'bn'))
    # ---- 下の角: 小さな頭から前へ、先は上へ反る。上の面（内側）が光る
    lo_pts = [(0, 8.0, -14.4), (0, 8.4, -19.4), (0, 10.4, -23.2), (0, 12.8, -25.0)]
    lo_hw = [(3.0, 3.0), (2.4, 2.2), (1.8, 1.6)]
    for i in range(3):
        h, w = lo_hw[i]
        s = rod_fwd(f'horn_lo{i}', 'head', lo_pts[i], lo_pts[i + 1], h, w, 'hn', ext1=0.5 if i < 2 else 0)
        n = max(1, int(round(((lo_pts[i + 1][1] - lo_pts[i][1]) ** 2 + (lo_pts[i + 1][2] - lo_pts[i][2]) ** 2) ** 0.5 * 2)))
        hh = int(round(h * 2))
        b.append(s)
        pa, pb = lo_pts[i], lo_pts[i + 1]
        dy = h / 2 - 0.2
        b.append(rod_fwd(f'horn_lo_glow{i}', 'head', (0, pa[1] + dy, pa[2]), (0, pb[1] + dy, pb[2]), 0.8, w * 0.6, 'gl'))
    # ---- 脚（左 = +X。3 本とも legs_l の骨。前は前へ、後ろは後ろへ開き、節ごとに角度を変える）
    legs = [
        # 根元, 膝, 足首, 足先, 太さ
        ((5.4, 6.4, -4.4), (8.8, 8.6, -7.0), (10.4, 3.0, -9.4), (10.8, 0.2, -11.2)),
        ((5.8, 6.0, 0.4), (9.8, 8.2, 0.2), (11.2, 2.6, 1.0), (11.8, 0.2, 1.8)),
        ((5.6, 6.2, 4.8), (9.2, 8.6, 7.6), (10.8, 3.0, 10.6), (11.2, 0.2, 12.6)),
    ]
    for i, (r, k, a, f) in enumerate(legs):
        b.append(rod_up(f'femur{i}_l', 'legs_l', r, k, 2.2, 2.2, 'ub', ext1=0.6))
        b.append(rod_up(f'tibia{i}_l', 'legs_l', a, k, 1.8, 1.8, 'ub', ext1=0.4))
        c = rod_up(f'claw{i}_l', 'legs_l', f, a, 1.2, 1.2, 'bn', ext1=0.4)
        b.append(c)
    by = {x.name: x for x in b}
    for nm in [x.name for x in b if x.name.endswith('_l')]:
        bone = 'legs_r' if by[nm].bone == 'legs_l' else by[nm].bone
        b.append(mirror_lr(by[nm], nm[:-2] + '_r', bone))
    return b


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    r = build(beetle(), MATS, BONES, out / 'horn_beetle_F.geo.json', out / 'horn_beetle_F.png', 2,
              'geometry.horn_beetle_lowpoly', glow_png=out / 'horn_beetle_glow.png')
    print(r)
