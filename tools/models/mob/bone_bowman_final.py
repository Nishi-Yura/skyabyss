# -*- coding: utf-8 -*-
"""骸の弓兵（bone_bowman）の箱の模型（12/02、全自動の 1 案で清書）。
Blockbench（MCP）での手直し（12/02）: 崩れた兜をさらに 8° ずらす・下あごを 10° 開く・肩布を傾け、矢筒の旗の布切れをひねる・矢の羽を筆で。正本は tools/sources/mob_box/bone_bowman.geo.json と bone_bowman_hand.bbmodel（絵は bb_texture.py で取り出す）。この設計ファイルから作り直すと手直しが消えるので、作り直すときは Blockbench で同じ直しを入れる。
  python -I tools/models/mob/bone_bowman_final.py <出力フォルダ>
崩れた兜の弓兵。矢に古い旗の布（doc 44）。共通の骨の体は bone_kit.py。歩兵と形を分ける:
兜は左半分が崩れ落ちて頭骨がのぞき、右の頬当てだけが垂れる / 鎧はなく、肩から藍の破れた肩布 /
胸を斜めに渡る革帯と背の矢筒（矢羽の代わりに古い旗の藍と金の布切れ）/ 左手の弓は休めで前後に寝かせる（「射る」で腕を上げると立つ）。
光る所: 目の穴の奥の青白い火。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bone_kit as K  # noqa: E402
from mobkit import Box, build  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/bone_bowman_lowpoly.geo.json'
P = K.P


def bowman():
    b = K.body()
    b += [
        # 崩れた兜: 右半分の鉢・崩れた縁・右の頬当て
        Box('helm_half', 'head', [-4.1, 29.8, -4.1], [0.6, 33.0, 4.1], 'ir',
            art={'north': (['..oo.', '.o...', 'RRRRR'], P, ''), 'east': (['o.o.o.o.', '.o.o.o.o', '........'], P, '')}),
        Box('helm_chip', 'head', [0.6, 29.8, 0.4], [2.6, 31.6, 4.1], 'ir'),
        Box('helm_rim', 'head', [-4.4, 29.4, -4.4], [0.8, 30.2, 4.4], 'st'),
        Box('cheek_r', 'head', [-4.4, 25.4, -3.6], [-3.7, 29.4, -0.4], 'ir', rot=[0, 0, -8], pivot=[-4.0, 29.4, -2.0],
            art={'west': (['RRR', 'o..', '.o.', 'RRR'], P, ''), 'east': (['RRR', '...', '...', 'RRR'], P, '')}),
        # 肩布と頭巾（藍、破れ）
        Box('mantle', 'body', [-4.6, 20.8, -2.6], [4.6, 24.4, 2.6], 'tb',
            art={'north': (['ttTttTttt', 'tttTtttTt', 'tt.ttt.tt'], P, '')}),
        Box('mantle_rag', 'body', [-4.6, 17.8, 2.65], [4.6, 20.8, 2.65], 'cl', rim=False,
            art={f: (['tTttTtttT', 'tt.tt.tt.', 't...t..t.'], P, '') for f in ('north', 'south')}),
        # 胸を斜めに渡る革帯と腰帯
        Box('strap', 'body', [-0.7, 13.8, -2.3], [1.0, 24.4, 2.3], 'lt', rot=[0, 0, 36], pivot=[0, 19, 0]),
        Box('belt', 'body', [-3.8, 12.4, -2.0], [3.8, 13.6, 2.0], 'lt'),
        Box('pouch', 'body', [1.6, 10.6, -2.6], [3.8, 13.0, -1.0], 'lt'),
        # 背の矢筒（斜め、矢羽は旗の布切れ）
        Box('quiver', 'body', [-1.6, 12.0, 2.6], [1.6, 22.6, 5.2], 'lt', rot=[0, 0, -24], pivot=[0, 17, 3.9],
            art={'south': (['lll', 'LLL', '...', '...', 'yyy', '...', '...', '...', 'LLL', 'lll'], P, '')}),
        Box('arrows', 'body', [-1.2, 22.6, 3.0], [1.2, 24.8, 4.8], 'wd', rot=[0, 0, -24], pivot=[0, 17, 3.9]),
        Box('flags', 'body', [-1.8, 24.8, 3.9], [1.8, 27.6, 3.9], 'cl', rim=False, rot=[0, 0, -24], pivot=[0, 17, 3.9],
            art={f: (['t.T.', 'tyTt', 'tYty', '.t.t'], P, '') for f in ('north', 'south')}),
        # 弓: 左手。休めで前後に寝かせる（握り・上下の腕・弦）
        Box('bow_grip', 'offhand', [5.2, 9.6, -1.6], [6.8, 11.2, 0.6], 'lt'),
        Box('bow_arm_f', 'offhand', [5.4, 9.9, -9.0], [6.6, 10.9, -1.6], 'wd', rot=[-8, 0, 0], pivot=[6, 10.4, -1.6]),
        Box('bow_arm_b', 'offhand', [5.4, 9.9, 0.6], [6.6, 10.9, 8.0], 'wd', rot=[8, 0, 0], pivot=[6, 10.4, 0.6]),
        Box('bow_tip_f', 'offhand', [5.5, 10.6, -10.6], [6.5, 12.2, -8.6], 'bn'),
        Box('bow_tip_b', 'offhand', [5.5, 10.6, 7.6], [6.5, 12.2, 9.6], 'bn'),
        Box('bow_string', 'offhand', [6.0, 12.0, -9.8], [6.0, 12.2, 8.8], 'cl', rim=False,
            art={f: (['w' * 19], P, '') for f in ('east', 'west')}),
    ]
    by = {x.name: x for x in b}
    by['strap'].tiles = [(('north', 'south'), ['L', 'l', 'l'], P, '', 0)]
    return b


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    r = build(bowman(), K.MATS, BONES, out / 'bone_bowman_F.geo.json', out / 'bone_bowman_F.png', 1, 'geometry.bone_bowman_lowpoly',
              glow_png=out / 'bone_bowman_F_glow.png')
    print(r)
