# -*- coding: utf-8 -*-
"""迷い灯（stray_wisp）の箱の模型（12/02、全自動の 1 案で清書）。
Blockbench（MCP）での手直し（12/02）: 屋根を 7° 傾ける・折れた柱の上を外へ曲げる・吊り環をひねる・屋根と柱に苔を筆で 10 画素。正本は tools/sources/mob_box/stray_wisp.geo.json と stray_wisp_hand.bbmodel（絵は bb_texture.py で取り出す）。この設計ファイルから作り直すと手直しが消えるので、作り直すときは Blockbench で同じ直しを入れる。
  python -I tools/models/mob/stray_wisp_final.py <出力フォルダ>
草原の夜に浮く青い灯（doc 44）。前は -Z、1 単位 = 1 画素。骨は今の geo のまま（core / cage / tail / mote_a / mote_b）。
炎の縁は十字に組んだ厚さ 0 の板（ぎざぎざの舌）。
形: 道に落ちた古い角灯の枠（cage、錆びた鉄と苔。柱が 1 本折れ、底板が半分欠ける）の中に青白い炎（core）。
炎には黒い二つの目のような穴。欠けた底から炎の尾（tail）が細く垂れ、まわりを小さな火の粉（mote）が回る。
光る所: 炎・尾・火の粉（発光マスク）。枠は光らない。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, build  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/stray_wisp_lowpoly.geo.json'

MATS = {
    'fb': {'ramp': ['#2f6fb0', '#3d85c8', '#4f9bda', '#66b2e8', '#82c6f2', '#a2d8f8', '#c4e8fc', '#e6f6ff'], 'pat': 'plain', 'noise': 0.6, 'glow': True, 'grad': 0.4},
    'fd': {'ramp': ['#1c3f78', '#24508f', '#2d62a6', '#3a75bb', '#4a89cc', '#5d9dda', '#74b1e6', '#8ec4f0'], 'pat': 'plain', 'noise': 0.8, 'glow': True},
    'ir': {'ramp': ['#141210', '#1c1916', '#25211d', '#2f2a24', '#3a332c', '#463d34', '#53483d', '#605447'], 'pat': 'metal', 'noise': 0.6},
    'cl': {'ramp': ['#000000'] * 8, 'pat': 'clear'},
}

P = {'k': '#0c1424', 'w': '#f4fbff', 'b': '#82c6f2', 'B': '#c4e8fc', 'u': '#6a3a22', 'U': '#8a4e2a', 'm': '#4a5a2a', 'M': '#62733a',
     'i': '#25211d', 'I': '#463d34', 'd': '#2d62a6'}

FLAME = ['...b...', '..bb...', '..bBb..', '.bBBb..', '.bBBBb.', 'bBBBBb.', 'bBBBBBb', '.bBBBBb', 'bBBBBb.', '.b.b.b.']

# 炎の前の顔: 黒い二つの穴（目）と、その下の淡い口
FACE = ['wBBw', 'kBBk', 'kBBk', 'BbbB']


def wisp():
    b = [
        # 炎（core）: 胴・上の舌・先
        Box('flame', 'core', [-2, 15.6, -2], [2, 19.6, 2], 'fb', art={'north': (FACE, P, 'wBbk'),
                                                                        'south': (['BwwB', 'BBBB', 'bBBb', 'bbbb'], P, 'wBb')}),
        Box('tongue_x', 'core', [-3.5, 14.6, 0], [3.5, 24.6, 0], 'cl', rim=False, art={f: (FLAME, P, 'bB') for f in ('north', 'south')}),
        Box('tongue_z', 'core', [0, 14.6, 0], [0, 24.6, 3.5], 'cl', rim=False, art={f: ([r[3:] for r in FLAME], P, 'bB') for f in ('east', 'west')}),
        Box('flame_top', 'core', [-1.2, 19.6, -1.2], [1.2, 21.8, 1.2], 'fb'),
        Box('flame_tip', 'core', [-0.6, 21.8, -0.2], [0.6, 23.2, 1.0], 'fb'),
        # 角灯の枠（cage）: 屋根・底板（半分欠け）・柱 3 本と折れた 1 本・吊り環
        Box('roof', 'cage', [-3.2, 22.6, -3.2], [3.2, 23.4, 3.2], 'ir',
            art={'up': (['iIiiIi', 'I....I', 'i.mm.i', 'i.Mm.i', 'I....I', 'iIiiIi'], P, ''),
                 'north': (['uiIiiu'], P, ''), 'east': (['iiuIMi'], P, '')}),
        Box('roof_cap', 'cage', [-1.6, 23.4, -1.6], [1.6, 24.0, 1.6], 'ir'),
        Box('ring', 'cage', [0, 24.0, -1.6], [0, 26.6, 1.6], 'cl', rim=False,
            art={f: (['.II.', 'I..I', 'I..i', '.ii.'], P, '') for f in ('east', 'west')}),
        Box('floor', 'cage', [-3.2, 14.4, -3.2], [0.6, 15.2, 3.2], 'ir', art={'up': (['iiii', 'iUui', 'iuii', 'iiii', 'iUii', 'iiii'], P, '')}),
        Box('floor_shard', 'cage', [0.6, 14.4, 1.2], [2.0, 15.2, 3.2], 'ir'),
        Box('post_nw', 'cage', [-3.2, 15.2, -3.2], [-2.4, 22.6, -2.4], 'ir', art={'north': (['i', 'I', 'u', 'i', 'i', 'U', 'i'], P, '')}),
        Box('post_sw', 'cage', [-3.2, 15.2, 2.4], [-2.4, 22.6, 3.2], 'ir', art={'south': (['i', 'm', 'M', 'i', 'u', 'i', 'i'], P, '')}),
        Box('post_ne', 'cage', [2.4, 15.2, -3.2], [3.2, 22.6, -2.4], 'ir'),
        Box('post_se_top', 'cage', [2.4, 19.8, 2.4], [3.2, 22.6, 3.2], 'ir', art={'down': (['U'], P, '')}),
        Box('post_se_stub', 'cage', [2.4, 15.2, 2.4], [3.2, 16.4, 3.2], 'ir', art={'up': (['U'], P, '')}),
        # 屋根と底のあいだの帯（窓の桟）
        Box('bar_n', 'cage', [-2.4, 20.6, -3.1], [2.4, 21.2, -2.7], 'ir'),
        Box('bar_w', 'cage', [-3.1, 20.6, -2.4], [-2.7, 21.2, 2.4], 'ir'),
        # 炎の尾（tail）: 欠けた底から細く垂れる
        Box('tail0', 'tail', [-1.4, 11.8, -1.4], [1.4, 14.4, 1.4], 'fd'),
        Box('tail1', 'tail', [-0.9, 9.6, -0.6], [0.9, 11.8, 1.2], 'fd'),
        Box('tail2', 'tail', [-0.5, 7.6, -0.1], [0.5, 9.6, 0.9], 'fd'),
        # 火の粉
        Box('mote_a', 'mote_a', [4.4, 19.4, -0.6], [5.6, 20.6, 0.6], 'fb'),
        Box('mote_a2', 'mote_a', [-5.4, 21.0, 1.6], [-4.6, 21.8, 2.4], 'fb'),
        Box('mote_b', 'mote_b', [-0.5, 16.6, 4.4], [0.7, 17.8, 5.6], 'fb'),
        Box('mote_b2', 'mote_b', [0.6, 14.2, -5.4], [1.4, 15.0, -4.6], 'fd'),
    ]
    return b


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    r = build(wisp(), MATS, BONES, out / 'stray_wisp_F.geo.json', out / 'stray_wisp_F.png', 1, 'geometry.stray_wisp_lowpoly',
              glow_png=out / 'stray_wisp_F_glow.png')
    print(r)
