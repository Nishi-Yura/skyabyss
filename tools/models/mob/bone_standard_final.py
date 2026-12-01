# -*- coding: utf-8 -*-
"""骸の旗手（bone_standard）の箱の模型（12/02、全自動の 1 案で清書）。
Blockbench（MCP）での手直し（12/02）: 下あごを 10° 開く・紅の房を横へ振る・旗の布と横木を風で傾ける・旗に焦げを筆で 10 画素。正本は tools/sources/mob_box/bone_standard.geo.json と bone_standard_hand.bbmodel（絵は bb_texture.py で取り出す）。この設計ファイルから作り直すと手直しが消えるので、作り直すときは Blockbench で同じ直しを入れる。
  python -I tools/models/mob/bone_standard_final.py <出力フォルダ>
亡者の野営の頭。破れた軍旗を背負う（doc 44）。骨の座標は 1.15 倍（geo の骨のまま）。共通の骨の体は bone_kit.py。
歩兵・弓兵と形を分ける: 背の高い軍旗（藍に金の鐘、裾が裂けて焦げ穴、竿の先に金の鐘の飾り）/
頭立ての兜（鉢の上に色あせた紅の毛の房が後ろへ垂れる。三体でただ一つの紅）/ 金の縁の胸当てと両肩の肩当て / 草摺 / 藍の破れたマント /
右手に下へ向けた長剣（「薙ぐ」で腕が前へ出ると水平になる）。光る所: 目の穴の奥の青白い火。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bone_kit as K  # noqa: E402
from mobkit import Box, mirror, build  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/bone_standard_lowpoly.geo.json'
P = dict(K.P, c='#5e1f1c', C='#8a3a2e', e='#2a0d0c')
MATS = dict(K.MATS, pl={'ramp': ['#2a0d0c', '#3c1412', '#4e1a17', '#5e1f1c', '#702823', '#8a3a2e', '#9c4a3a', '#ad5a48'], 'pat': 'hair'})
s = 1.15
S = K.S

BANNER = [
    'tttttttttttt', 'tTttttttttTt', 'tttttyyttttt', 'ttttyYYytttt', 'ttttyYYytttt', 'tttyYYYYyttt', 'tttyyyyyyttt',
    'ttttttyttttt', 'tttttttttttt', 'tTtttt.ttTtt', 'ttttt...tttt', 'tt.ttt.ttt.t', 't..tt..t.t..', '.....t...t..',
]


def standard():
    b = K.body(s, ribs=False)
    X = lambda name, bone, f, t, mat, **kw: Box(name, bone, S(f, s), S(t, s), mat, **kw)  # noqa: E731
    b += [
        # 頭立ての兜
        X('helm', 'head', [-4.1, 29.6, -4.1], [4.1, 33.2, 4.1], 'ir', art={'north': (['..oo.oo..', '.........', 'RRRRRRRRR', 'yyyyyyyyy'], P, '')}),
        X('helm_rim', 'head', [-4.4, 29.2, -4.4], [4.4, 30.0, 4.4], 'gd'),
        X('helm_brow', 'head', [-3.6, 28.4, -4.6], [3.6, 29.2, -4.1], 'st'),
        X('crest_base', 'head', [-0.8, 33.2, -3.6], [0.8, 34.4, 3.6], 'gd'),
        X('crest', 'head', [-0.7, 34.4, -3.4], [0.7, 37.0, 3.0], 'pl',
          art={f: (['.cCCcc', 'cCcCcc', 'cccccc'], P, '') for f in ('east', 'west')}),
        X('plume', 'head', [-0.7, 30.8, 3.0], [0.7, 36.4, 3.8], 'pl', rot=[-8, 0, 0], pivot=[0, 36, 3.4]),
        # 胸当て（金の縁）・肩当て・草摺・帯
        X('cuirass', 'body', [-4.2, 15.6, -2.4], [4.2, 23.6, 2.4], 'ir',
          art={'north': (['yyyyyyyy', 'y..oo..y', 'y......y', 'y..yy..y', 'y......y', 'y.o....y', 'y......y', 'yyyyyyyy'], P, '')}),
        X('pauldron_l', 'left_arm', [3.6, 21.0, -2.6], [7.8, 24.8, 2.6], 'ir',
          art={'up': (['yyyy', 'yRRy', 'yooy', 'yRRy', 'yyyy'], P, ''), 'east': (['yyyyy', 'R.R.R', '.....', 'yyyyy'], P, ''),
               'west': (['yyyyy', 'R.R.R', '.....', 'yyyyy'], P, '')}),
        X('belt', 'body', [-4.0, 13.6, -2.3], [4.0, 15.6, 2.3], 'lt', art={'north': (['........', '...yy...'], P, '')}),
        X('tasset_f', 'body', [-3.8, 9.0, -2.5], [3.8, 13.6, -1.9], 'ir', art={'north': (['RRRRRRRR', 'r..r..r.', 'RRRRRRRR', '.o..r..r', 'RRRRRRRR'], P, '')}),
        X('tasset_s', 'body', [-4.1, 9.6, -1.9], [4.1, 13.6, 1.9], 'ir'),
        # マント（背）と裂けた裾
        X('cape', 'body', [-4.4, 9.0, 2.4], [4.4, 23.6, 2.9], 'tb', art={'south': (['ttttttttt', 'tTtttTttt'] + ['ttttttttt', 'tttTttttt'] * 6 + ['ttttTtttt'], P, '')}),
        X('cape_rag', 'body', [-4.4, 5.6, 2.65], [4.4, 9.0, 2.65], 'cl', rim=False,
          art={f: (['ttTtttTtt', 'tt.tt.tt.', 't...t..t.'], P, '') for f in ('north', 'south')}),
        # 脛当て
        X('greave_l', 'leg_l', [0.9, 1.6, -1.3], [3.3, 5.0, -0.6], 'ir', art={'north': (['yyy', '.o.', 'RRR'], P, '')}),
        # 長剣: 下へ向けて持つ
        X('pommel', 'weapon', [-6.8, 12.4, -1.2], [-5.2, 13.6, 0.2], 'gd'),
        X('grip', 'weapon', [-6.5, 9.0, -0.9], [-5.5, 12.4, -0.1], 'lt', art={f: (['l', 'L', 'l', 'L'], P, '') for f in ('north', 'south', 'east', 'west')}),
        X('guard', 'weapon', [-6.9, 8.2, -3.4], [-5.1, 9.0, 2.4], 'gd'),
        X('blade', 'weapon', [-6.3, 0.8, -1.7], [-5.7, 8.2, 0.7], 'st', rot=[-10, 0, 0], pivot=[-6, 8.6, -0.5],
          art={f: (['MMM', 'MyM', 'MMM', 'oMM', 'MMM', 'MMo', 'MMM', 'M.M', 'MMM', '.M.'], P, '') for f in ('east', 'west')}),
        # 軍旗（banner の骨）: 竿・横木・布・竿先の金の鐘
        X('pole', 'banner', [-0.6, 3.0, 4.6], [0.6, 41.0, 5.8], 'wd', art={f: (['d', 'D', 'd', 'd'] * 9 + ['yy'], P, '') for f in ('north', 'south', 'east', 'west')}),
        X('crossbar', 'banner', [-6.6, 38.4, 4.7], [6.6, 39.4, 5.7], 'wd'),
        X('cloth', 'banner', [-6.2, 24.0, 5.9], [6.2, 38.4, 5.9], 'cl', rim=False,
          art={'south': (BANNER, P, ''), 'north': ([r[::-1] for r in BANNER], P, '')}),
        X('finial', 'banner', [-1.0, 41.0, 4.2], [1.0, 43.4, 6.2], 'gd', art={'north': (['.y', 'yY', 'yy'], P, ''), 'south': (['y.', 'Yy', 'yy'], P, '')}),
        X('finial_tip', 'banner', [-0.4, 43.4, 4.8], [0.4, 44.4, 5.6], 'gd'),
        X('strap_ring', 'body', [-1.2, 18.0, 2.9], [1.2, 19.4, 4.7], 'lt'),
    ]
    by = {x.name: x for x in b}
    b.append(mirror(by['pauldron_l'], 'pauldron_r', 'right_arm'))
    b.append(mirror(by['greave_l'], 'greave_r', 'leg_r'))
    return b


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    r = build(standard(), MATS, BONES, out / 'bone_standard_F.geo.json', out / 'bone_standard_F.png', 1, 'geometry.bone_standard_lowpoly',
              glow_png=out / 'bone_standard_F_glow.png')
    print(r)
