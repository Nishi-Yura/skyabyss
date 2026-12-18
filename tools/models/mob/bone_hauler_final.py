# -*- coding: utf-8 -*-
"""骨負い（bone_hauler）の箱の模型（12/02、全自動の 1 案で清書）。
  python -I tools/models/mob/bone_hauler_final.py <出力フォルダ>
岩鯨の追いかけっこの獣（敵意なし）。骨の籠を背負った四足の苔の獣。人を見ると逃げる（doc 44）。前は -Z、左は -X、1 単位 = 1 画素。骨は今の geo のまま。
形: 低くずんぐりした胴に長い苔の毛が垂れる（脇の縁は厚さ 0 の板）・肩の瘤・低く下げた頭に茶の鼻づらと、毛に半分隠れた小さな目・
垂れた耳・短い太い脚と黒い蹄・ふさの尾。背に編んだ籠を革の帯で負い、籠から骨（長い骨・頭骨・肋）がはみ出る。
色: 苔の毛はオリーブ（苔這いの青緑とは分ける）/ 毛の奥は濃い / 鼻づらは茶 / 籠は明るい木 / 帯は革 / 骨は象牙 / 目は黒に白い光。光る所はない。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror, build  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/bone_hauler_lowpoly.geo.json'

MATS = {
    'mf': {'ramp': ['#2b2d18', '#36391e', '#424525', '#4f522c', '#5c5f34', '#6a6c3d', '#787a46', '#868850'], 'pat': 'hair', 'noise': 0.5},
    'md': {'ramp': ['#161709', '#1d1f0d', '#252711', '#2d2f16', '#36381b', '#3f4121', '#484a27', '#52542d'], 'pat': 'hair', 'noise': 0.5},
    'mz': {'ramp': ['#2e1f14', '#3a281a', '#463121', '#533a28', '#604430', '#6d4e38', '#7a5841', '#88634a'], 'pat': 'plain', 'noise': 0.4},
    'hf': {'ramp': ['#0d0b0a', '#141110', '#1b1715', '#221d1a', '#29231f', '#302924', '#372f29', '#3e352e'], 'pat': 'plain', 'noise': 0.3},
    'wd': {'ramp': ['#4a3218', '#5a3e1e', '#6a4a25', '#7a572d', '#8a6436', '#9a7240', '#a9804b', '#b88e57'], 'pat': 'wood', 'noise': 0.4},
    'lt': {'ramp': ['#1e130c', '#291a10', '#342115', '#40291a', '#4c3120', '#583a26', '#65432c', '#724d33'], 'pat': 'leather'},
    'bn': {'ramp': ['#6e6450', '#837861', '#988d74', '#aca288', '#bfb69c', '#d0c8b0', '#dfd8c3', '#ece7d5'], 'pat': 'plain', 'noise': 0.35},
    'cl': {'ramp': ['#000000'] * 8, 'pat': 'clear'},
}

P = {
    'k': '#0d0b0a', 'W': '#f2efe4', 'm': '#36391e', 'M': '#5c5f34', 'n': '#787a46', 'N': '#868850', 'd': '#1d1f0d',
    'z': '#533a28', 'Z': '#7a5841', 'w': '#9a7240', 'v': '#6a4a25', 'V': '#b88e57', 'b': '#ece7d5', 'B': '#bfb69c', 's': '#988d74',
    'l': '#40291a', 'L': '#65432c',
}

# 脇に垂れる毛の縁（14 x 4。上は濃く、下はぎざぎざ）
FRINGE = ['mMmMmMmMmMmMmM', 'MmnMmMnmMmMnMm', 'm.Mm.mM.mM.mMm', '..m...m..m...m']
# 籠の編み目（小さな模様を面いっぱいに繰り返す）
WEAVE = ['Vwww', 'vvvv']


def hauler():
    b = [
        # 胴: 低くずんぐり、肩の瘤、腹は濃い
        Box('torso', 'body', [-4.0, 5.0, -7.0], [4.0, 11.0, 7.0], 'mf',
            art={'south': (['MMMMMMMM', 'mMmMmMmM', '........', '........', '........', 'mmmmmmmm'], P, '')}),
        Box('hump', 'body', [-3.6, 11.0, -6.6], [3.6, 12.2, -2.4], 'mf', art={'up': (['.nNn.n.', 'nNnNnNn', 'NnNnNnN', '.n.nNn.'], P, '')}),
        Box('belly', 'body', [-3.4, 4.6, -6.2], [3.4, 5.0, 6.2], 'md'),
        Box('fringe_l', 'body', [-4.05, 3.2, -7.0], [-4.05, 7.2, 7.0], 'cl', rim=False, art={f: (FRINGE, P, '') for f in ('east', 'west')}),
        Box('chest_fringe', 'body', [-3.6, 3.4, -7.05], [3.6, 6.4, -7.05], 'cl', rim=False,
            art={f: (['MmMmMmM', 'm.MmM.m', '..m.m..'], P, '') for f in ('north', 'south')}),
        # 籠を負う革の帯（胴に巻く）
        Box('strap', 'body', [-4.15, 6.0, -2.0], [4.15, 11.1, -0.8], 'lt', art={'up': (['LlLlLlLl'], P, '')}),
        # 頭: 低い頭・茶の鼻づら・黒い鼻・毛に半分隠れた目・小さな骨の角
        Box('head_box', 'head', [-2.6, 6.4, -12.0], [2.6, 10.8, -7.0], 'mf'),
        Box('muzzle', 'head', [-1.7, 6.2, -13.6], [1.7, 8.8, -11.6], 'mz',
            art={'north': (['.kk.', 'zZZz', 'zzzz'], P, ''), 'up': (['zZZz', 'ZzzZ'], P, '')}),
        Box('eye_l', 'head', [-2.4, 8.6, -12.15], [-1.0, 9.8, -12.0], 'hf', art={'north': (['Wk'], P, '')}),
        Box('brow', 'head', [-2.8, 9.4, -12.4], [2.8, 11.2, -11.4], 'mf', art={'north': (['NnNnN', 'n.Mn.'], P, '')}),
        Box('brow_fringe', 'head', [-2.7, 8.4, -12.45], [2.7, 9.4, -12.45], 'cl', rim=False,
            art={f: (['m.M.m'], P, '') for f in ('north', 'south')}),
        Box('horn_l', 'head', [-2.6, 10.8, -10.6], [-1.6, 12.4, -9.6], 'bn', rot=[0, 0, 15], pivot=[-2.1, 10.8, -10.1]),
        # 耳: 垂れる
        Box('ear_l_box', 'ear_l', [-4.4, 9.8, -10.8], [-1.6, 10.8, -9.6], 'mf', rot=[0, 0, 55], pivot=[-1.6, 11.0, -10.2],
            art={'north': (['zMMm'], P, '')}),
        # 籠: 編んだ木・縁・中から骨
        Box('basket_box', 'basket', [-3.2, 11.2, -3.4], [3.2, 15.4, 3.4], 'wd'),
        Box('basket_rim', 'basket', [-3.7, 15.0, -3.9], [3.7, 16.2, 3.9], 'wd', art={'up': (['VVVVVVV'] + ['V.....V'] * 5 + ['VVVVVVV'], P, '')}),
        Box('basket_fill', 'basket', [-3.0, 15.2, -3.0], [3.0, 15.7, 3.0], 'hf'),
        Box('bone_long', 'basket', [-2.2, 14.8, -1.6], [-1.2, 20.8, -0.6], 'bn', rot=[12, 0, 18], pivot=[-1.7, 14.8, -1.1],
            art={f: (['b', 'B', '.', '.', '.', 'b'], P, '') for f in ('north', 'south')}),
        Box('bone_knob', 'basket', [-3.0, 20.0, -2.0], [-0.6, 21.2, -0.2], 'bn', rot=[12, 0, 18], pivot=[-1.7, 14.8, -1.1]),
        Box('bone_two', 'basket', [0.8, 14.8, 0.4], [1.8, 19.2, 1.4], 'bn', rot=[-14, 0, -12], pivot=[1.3, 14.8, 0.9]),
        Box('bone_skull', 'basket', [-0.4, 15.4, 0.8], [2.6, 17.8, 3.2], 'bn',
            art={'north': (['...', 'k.k', '.s.'], P, ''), 'east': (['...', '.k.', '...'], P, '')}),
        Box('bone_rib', 'basket', [-2.6, 15.4, 1.8], [-0.4, 18.4, 1.8], 'cl', rim=False,
            art={f: (['.bb', 'b..', 'b..'], P, '') for f in ('north', 'south')}),
        # 尾: ふさ
        Box('tail_tuft', 'tail', [-1.4, 5.8, 6.6], [1.4, 9.8, 9.8], 'md', rot=[-24, 0, 0], pivot=[0, 9.0, 7.0],
            art={'south': (['MmM', 'mMm', 'm.m', '.m.'], P, '')}),
        # 脚: 短く太い、上に毛、下に黒い蹄
        Box('leg_fl_box', 'leg_fl', [-4.4, 1.0, -7.4], [-1.6, 7.4, -4.6], 'mf'),
        Box('hoof_fl', 'leg_fl', [-4.6, 0, -7.8], [-1.4, 1.2, -4.4], 'hf', art={'north': (['.k.'], P, '')}),
        Box('leg_bl_box', 'leg_bl', [-4.4, 1.0, 4.6], [-1.6, 7.4, 7.4], 'mf'),
        Box('hoof_bl', 'leg_bl', [-4.6, 0, 4.2], [-1.4, 1.2, 7.6], 'hf'),
    ]
    by = {x.name: x for x in b}
    by['torso'].tiles = [(('east', 'west'), ['nM'], P, '', 0), (('east', 'west'), ['M.m.'], P, '', 1)]
    by['basket_box'].tiles = [(('north', 'south', 'east', 'west'), WEAVE, P, '', y) for y in (0, 2)]
    for n in ('leg_fl_box', 'leg_bl_box'):
        by[n].tiles = [(('north', 'south', 'east', 'west'), ['M', 'm'], P, '', 0)]
    pairs = {'fringe_l': ('fringe_r', 'body'), 'eye_l': ('eye_r', 'head'), 'horn_l': ('horn_r', 'head'),
             'ear_l_box': ('ear_r_box', 'ear_r'), 'leg_fl_box': ('leg_fr_box', 'leg_fr'), 'hoof_fl': ('hoof_fr', 'leg_fr'),
             'leg_bl_box': ('leg_br_box', 'leg_br'), 'hoof_bl': ('hoof_br', 'leg_br')}
    for src, (nm, bone) in pairs.items():
        b.append(mirror(by[src], nm, bone))
    return b


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    r = build(hauler(), MATS, BONES, out / 'bone_hauler_F.geo.json', out / 'bone_hauler_F.png', 1, 'geometry.bone_hauler_lowpoly')
    print(r)
