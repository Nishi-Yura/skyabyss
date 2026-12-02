# -*- coding: utf-8 -*-
"""火の粉蛾（ember_moth）の箱の模型のラフ（12/02、手順 1）。
  python -I tools/models/mob/ember_moth_final.py <出力フォルダ>
余燼の背の小さな飛ぶ敵（doc 13）。3〜6 体の群れで、いちばん熱いものへ寄る。死ぬと火の粉が散る。1 単位 = 2 画素。骨は今の geo のまま。
geo の root が Y 180° 回るので、geo の座標では頭が +Z（ゲームでは前）。
形: 燃え殻のような灰色の大きな前翅と小さな後翅（厚さ 0 の板、上下の両面に絵）・翅の縁は焼けて欠け、欠けた縁が燠で赤く残る・
翅の真ん中に黒い目玉の紋・白い灰の毛の襟・羽根飾りの触角・灰の帯のある黒い腹。
色: 翅は灰（暗い翅脈）/ 体は煤の黒 / 襟と腹の帯は灰の白 / 目は黒に白い光。
光る所は翅の焼けた縁だけ（左右・上下とも同じ）。
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror, build  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/ember_moth_lowpoly.geo.json'


def ybeam(name, bone, a, b, w, d, mat, **kw):
    """a と b を結ぶ、おもに上下の角材。X と Z だけで回す（断面が転がらない）"""
    if b[1] < a[1]:
        a, b = b, a
    dv = [b[i] - a[i] for i in range(3)]
    ln = math.sqrt(sum(v * v for v in dv))
    rot = [-math.degrees(math.asin(dv[2] / ln)), 0, math.degrees(math.atan2(dv[0], dv[1]))]
    return Box(name, bone, [a[0] - w / 2, a[1], a[2] - d / 2], [a[0] + w / 2, a[1] + ln, a[2] + d / 2], mat, rot=rot, pivot=list(a), **kw)


MATS = {
    'ch': {'ramp': ['#0e0c0c', '#161313', '#1e1a19', '#27221f', '#302a26', '#3a332e', '#453c36', '#51473f'], 'pat': 'plain', 'noise': 0.3},
    'fz': {'ramp': ['#6a645e', '#7a736c', '#8b847b', '#9c948a', '#ada59a', '#bdb5a9', '#ccc4b8', '#dbd4c8'], 'pat': 'plain', 'noise': 0.3},
    'cl': {'ramp': ['#000000'] * 8, 'pat': 'clear'},
}

P = {
    'k': '#0d0b0a', 'd': '#3a342f', 'a': '#6e665d', 'A': '#8e857a', 'B': '#aea596', 'C': '#cdc5b6',
    'o': '#c8460e', 'O': '#f2801e', 'Y': '#ffcf62', 'e': '#050404', 'E': '#e8e4dc',
}
G = 'oOY'


def wing_art(w, h, reach, spot):
    """翅の絵（列 0 = 付け根、行 0 = 前の縁）。reach(r) = その行の翅の長さ。縁の 1〜2 画素は焼けて燠が残る"""
    rows = []
    for r in range(h):
        n = reach(r)
        bite = (r * 7) % 5 == 0  # 焼けて欠けた所
        if bite:
            n -= 2
        line = []
        for c in range(w):
            if c >= n:
                line.append(' ')
            elif c == n - 1:
                line.append('O' if r % 3 else 'Y')
            elif c == n - 2:
                line.append('o')
            elif c == n - 3 and bite:
                line.append('o')
            elif (spot[0] - c) ** 2 + ((spot[1] - r) * 1.2) ** 2 <= 4:
                line.append('k' if (spot[0] - c) ** 2 + ((spot[1] - r) * 1.2) ** 2 > 1 else 'B')
            elif (spot[0] - c) ** 2 + ((spot[1] - r) * 1.2) ** 2 <= 7:
                line.append('C')
            elif r == 0 or c == 0:
                line.append('d')
            elif (c - r // 2) % 6 == 0 and c < n - 3:
                line.append('d')  # 付け根から外へ走る翅脈
            elif r < 3:
                line.append('A')
            else:
                line.append('a')
        rows.append(''.join(line)[::-1])  # 面の列 0 は翅の外の端
    return rows[::-1]  # 面の行 0 は後ろ（-Z）の縁


FORE = wing_art(22, 18, lambda r: 22 - int(r * 0.85) if r > 1 else 21 - r, (12, 6))
HIND = wing_art(16, 15, lambda r: 13 + min(r, 3) - max(0, r - 8), (7, 7))


DIH = -12  # 翅を外へ少し上げる（浅い V）


def model():
    up_dn = lambda a: {'up': (a, P, G), 'down': (a, P, G)}
    b = [
        # 胸と白い灰の襟
        Box('thorax', 'body', [-1.75, 6.5, 0.0], [1.75, 10.0, 4.0], 'ch'),
        Box('collar', 'body', [-2.25, 6.25, 2.75], [2.25, 10.75, 4.25], 'fz'),
        Box('mane', 'body', [-1.5, 10.0, 0.5], [1.5, 10.75, 3.0], 'fz'),
        # 腹（後ろへ細る節。灰の帯）
        Box('abd0', 'body', [-1.5, 6.5, -3.5], [1.5, 9.5, 0.25], 'ch', rot=[8, 0, 0], pivot=[0, 8, 0],
            art={f: (['BBBBBB', 'dddddd', 'kkkkkk', 'kkkkkk', 'kkkkkk', 'dddddd'] if f in ('north', 'south') else
                     ['B' + 'k' * 6 + 'B'] * 6, P, '') for f in ('east', 'west', 'up', 'down')}),
        Box('abd1', 'body', [-1.25, 6.75, -6.5], [1.25, 8.75, -3.25], 'ch', rot=[12, 0, 0], pivot=[0, 8, 0]),
        Box('abd_band', 'body', [-1.4, 6.6, -4.0], [1.4, 8.9, -3.5], 'fz', rot=[12, 0, 0], pivot=[0, 8, 0]),
        Box('abd2', 'body', [-0.75, 7.0, -8.75], [0.75, 8.25, -6.25], 'ch', rot=[16, 0, 0], pivot=[0, 8, 0]),
        Box('abd_band2', 'body', [-0.9, 6.9, -6.75], [0.9, 8.4, -6.25], 'fz', rot=[16, 0, 0], pivot=[0, 8, 0]),
        # 頭: 大きな黒い目・羽根飾りの触角
        Box('head_c', 'head', [-1.5, 7.0, 3.75], [1.5, 9.75, 6.25], 'ch'),
        Box('eye_l', 'head', [1.25, 7.25, 4.25], [2.25, 9.25, 6.0], 'ch',
            art={f: (['eeee', 'eEee', 'eeee', 'eeee'], P, '') for f in ('east', 'west', 'north', 'south', 'up')}),
        Box('ant_l', 'head', [0.75, 9.5, 5.0], [0.75, 14.0, 9.5], 'cl', rot=[0, 0, 32], pivot=[0.75, 9.5, 5.5], rim=False,
            art={f: (['.........d', '.......dA.', '.....dA.A.', '....dA.A..', '...dA.A...', '..dA.A....', '.dA.A.....', 'dA.A......', 'd.A.......'], P, '')
                 for f in ('east', 'west')}),
        # 翅（付け根は胸に沈める）
        Box('fore_l', 'wing_l', [1.25, 8.5, -1.0], [12.25, 8.5, 8.0], 'cl', rim=False, art=up_dn(FORE), rot=[0, 0, DIH], pivot=[1.25, 8.5, 3.0]),
        Box('hind_l', 'wing_l', [1.25, 8.25, -6.5], [9.25, 8.25, 1.0], 'cl', rim=False, art=up_dn(HIND), rot=[0, 0, DIH * 0.6], pivot=[1.25, 8.25, -2.0]),
        Box('spar_l', 'wing_l', [1.25, 8.25, 7.25], [11.0, 8.75, 8.0], 'ch', rot=[0, 0, DIH], pivot=[1.25, 8.5, 3.0]),
    ]
    for i, z in enumerate((3.25, 1.75, 0.5)):
        b.append(ybeam(f'leg{i}_l', 'body', [1.25, 7.0, z], [2.75, 4.5, z + (1.0 - i)], 0.5, 0.5, 'ch'))
    out = []
    for x in b:
        out.append(x)
        if x.name.endswith('_l'):
            out.append(mirror(x, x.name[:-2] + '_r', x.bone.replace('_l', '_r') if x.bone.startswith('wing') else x.bone))
    return out


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    r = build(model(), MATS, BONES, out / 'ember_moth_F.geo.json', out / 'ember_moth_F.png', 2,
              'geometry.ember_moth_lowpoly', glow_png=out / 'ember_moth_glow.png')
    print(r)
