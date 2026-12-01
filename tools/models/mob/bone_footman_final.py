# -*- coding: utf-8 -*-
"""骸の歩兵（bone_footman）の箱の模型（12/02、全自動の 1 案で清書）。
Blockbench（MCP）での手直し（12/02）: 兜を 6° 斜めにかぶらせる・下あごを 12° 開く・盾の板に割れ目を筆で 7 画素。正本は tools/sources/mob_box/bone_footman.geo.json と bone_footman_hand.bbmodel（絵は bb_texture.py で取り出す）。この設計ファイルから作り直すと手直しが消えるので、作り直すときは Blockbench で同じ直しを入れる。
  python -I tools/models/mob/bone_footman_final.py <出力フォルダ>
錆びた鎧の昔の兵。盾を構えて前から受け、横から弱い（doc 44）。共通の骨の体は bone_kit.py。
形: 鼻当てのある丸い錆びた兜・錆びた鎖帷子（下は破れてあばらが見える）・左肩だけの肩当て・藍の前垂れ（金の鐘の印、裾が破れる）・
右の前腕の籠手と脛当て・右手に下へ向けて持つ刃こぼれの剣・左の前腕の前に構える八角の木の盾（藍に金の鐘、鉄の縁と鋲）。
光る所: 目の穴の奥の青白い火。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bone_kit as K  # noqa: E402
from mobkit import Box, build  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/bone_footman_lowpoly.geo.json'
P = K.P

BELL = ['...y...', '..yYy..', '..yYy..', '.yYYYy.', '.yyyyy.', '...y...']


def footman():
    b = K.body()
    b += [
        # 兜: 丸い鉢・縁の帯・頂の鋲・鼻当て
        Box('helm', 'head', [-4.1, 29.8, -4.1], [4.1, 33.4, 4.1], 'ir',
            art={'north': (['...oo...', '..o..o..', '.....o..', 'RRRRRRRR'], P, '')}),
        Box('helm_top', 'head', [-2.6, 33.4, -2.6], [2.6, 34.2, 2.6], 'ir'),
        Box('helm_knob', 'head', [-0.6, 34.2, -0.6], [0.6, 35.0, 0.6], 'st'),
        Box('helm_rim', 'head', [-4.4, 29.4, -4.4], [4.4, 30.2, 4.4], 'st'),
        Box('nasal', 'head', [-0.55, 26.8, -4.7], [0.55, 29.4, -4.1], 'st'),
        # 鎖帷子（胸から肩。下は破れてあばら）
        Box('mail', 'body', [-4.1, 18.6, -2.2], [4.1, 24.2, 2.2], 'ml'),
        Box('mail_rag', 'body', [-4.1, 17.0, -2.25], [4.1, 18.6, 2.25], 'cl', rim=False,
            art={f: (['mMmMmMmM', 'm..Mm..m'], P, '') for f in ('north', 'south')}),
        Box('pauldron', 'left_arm', [3.6, 21.0, -2.6], [7.6, 24.8, 2.6], 'ir',
            art={'up': (['RRRR', 'RooR', 'RRRR', 'RRRR', 'RoRR'], P, ''), 'east': (['.....', 'r.r.r', '.....', 'RRRRR'], P, '')}),
        # 帯と藍の前垂れ（金の鐘の印、裾が破れる）
        Box('belt', 'body', [-3.8, 12.4, -2.0], [3.8, 13.6, 2.0], 'lt', art={'north': (['...yy...'[:8]], P, '')}),
        Box('tabard', 'body', [-2.6, 4.6, -2.15], [2.6, 12.6, -2.15], 'cl', rim=False,
            art={'north': (['ttttt', 'tTTTt', 'tyYyt', 'tTyTt', 'ttttt', 'tTtTt', 't.tt.', '..t..'], P, ''),
                 'south': (['ttttt'] * 6 + ['t.tt.', '..t..'], P, '')}),
        Box('tabard_back', 'body', [-2.6, 7.0, 2.15], [2.6, 12.6, 2.15], 'cl', rim=False,
            art={f: (['ttttt', 'tTttt', 'ttttT', 'tt.tt', '.t..t'], P, '') for f in ('north', 'south')}),
        # 右の前腕の籠手・脛当て（左右）
        Box('vambrace_r', 'right_forearm', [-7.0, 11.8, -1.2], [-4.4, 15.2, 1.2], 'ir',
            art={'north': (['RRR', 'o..', '...', 'RRR'], P, '')}),
        Box('greave_l', 'leg_l', [0.9, 1.6, -1.3], [3.3, 5.0, -0.6], 'ir', art={'north': (['RRR', '.o.', '.o.'], P, '')}),
        Box('greave_r', 'leg_r', [-3.3, 1.6, -1.3], [-0.9, 5.0, -0.6], 'ir', art={'north': (['RRR', '...', 'o..'], P, '')}),
        # 剣: 下へ向けて持つ。柄頭・柄・鍔・刃こぼれの刃
        Box('pommel', 'weapon', [-6.7, 12.4, -1.1], [-5.3, 13.4, 0.1], 'st'),
        Box('grip', 'weapon', [-6.5, 9.0, -0.9], [-5.5, 12.4, -0.1], 'lt', art={f: (['l', 'L', 'l', 'L'], P, '') for f in ('north', 'south', 'east', 'west')}),
        Box('guard', 'weapon', [-6.8, 8.2, -2.8], [-5.2, 9.0, 1.8], 'st'),
        Box('blade', 'weapon', [-6.3, 0.8, -1.6], [-5.7, 8.2, 0.6], 'st', rot=[-10, 0, 0], pivot=[-6, 8.6, -0.5],
            art={f: (['.oo', 'MMM', 'MoM', 'MMM', 'MM.', 'oMM', 'MMM', '.M.'], P, '') for f in ('east', 'west')}),
        # 盾: 左の前腕の前に構える八角の板（前から受ける）
        Box('shield', 'offhand', [2.2, 9.2, -3.2], [10.2, 16.6, -2.4], 'wd',
            art={'north': (['tttttttt', 'tttyYttt', 'ttyYYytt', 'tt.yYytt', 'ttyyyytt', 'tttYttt.', 'tTtttTtt'], P, ''),
                 'south': (['dDdDdDdD', 'dddddddd', 'llllllll', 'dDdDdDdD', 'dddddddd', 'llllllll', 'dDdDdDdD'], P, '')}),
        Box('shield_cap_t', 'offhand', [3.4, 16.6, -3.2], [9.0, 17.6, -2.4], 'st'),
        Box('shield_cap_b', 'offhand', [3.4, 8.2, -3.2], [9.0, 9.2, -2.4], 'st'),
        Box('shield_rim_l', 'offhand', [10.2, 9.2, -3.25], [10.6, 16.6, -2.35], 'st'),
        Box('shield_rim_r', 'offhand', [1.8, 9.2, -3.25], [2.2, 16.6, -2.35], 'st'),
        Box('shield_boss', 'offhand', [5.0, 11.8, -4.0], [7.4, 14.2, -3.2], 'st', art={'north': (['Mm', 'mk'], P, '')}),
        Box('shield_strap', 'offhand', [5.0, 10.4, -2.4], [6.6, 11.4, -1.0], 'lt'),
    ]
    by = {x.name: x for x in b}
    by['mail'].tiles = [(('north', 'south', 'east', 'west'), ['Mm', 'mM'] * 3, P, '', 0)]
    return b


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    r = build(footman(), K.MATS, BONES, out / 'bone_footman_F.geo.json', out / 'bone_footman_F.png', 1, 'geometry.bone_footman_lowpoly',
              glow_png=out / 'bone_footman_F_glow.png')
    print(r)
