# -*- coding: utf-8 -*-
"""老番兵（elder_sentinel）の箱の模型（12/02、手順 1 のラフ。組 other02）。
  python -I tools/models/mob/elder_sentinel_final.py <出力フォルダ>
岩鯨の背の詰所の長（小さな中ボス。doc 02 の 5.1）。盾の突進・足踏み・骨笛で射手を呼ぶ。普通の殴りはない。前は -Z、左は +X。骨は今の geo のまま。
形: 骨の番兵（細く高い・背の帆・前へ長い吻・扇の盾）と逆の、幅広く低く前へかがむ巨体。背に岩鯨の甲の板を 3 枚の瓦のように背負い、
頭はその下に沈む短く四角い鯨の頭骨（重い眉の板・下へ曲がる 2 本の牙）。左肩は大きな石の肩当て、右肩は小さな骨の板（左右非対称）。
甲には古い折れた槍が斜めに刺さったまま（非対称 2）。左手の盾は狭間のある石の壁のかけら（骨の枠）。右手に骨笛。
色: 黄ばんだ古い骨 / 岩鯨の甲の青灰の石 / 苔の緑 / 腱の焦げ茶 / 光る所は甲の板の継ぎ目の琥珀の裂け目（前・背・脇とも）。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror, build, seg, dbl  # noqa: E402
from ash_kit import draw, check, rod_x  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/elder_sentinel_lowpoly.geo.json'

MATS = {
    'bn': {'ramp': ['#4d4536', '#655b47', '#7d7259', '#958a6c', '#aca27f', '#c1b792', '#d3caa5', '#e2dab6'], 'pat': 'plain', 'noise': 0.5, 'grad': 1.2},
    'bnf': {'ramp': ['#4d4536', '#655b47', '#7d7259', '#958a6c', '#aca27f', '#c1b792', '#d3caa5', '#e2dab6'], 'pat': 'plain', 'noise': 0.4,
            'dirb': {f: 5.0 for f in ('up', 'north', 'south', 'east', 'west', 'down')}},
    'st': {'ramp': ['#2a2e33', '#2d3238', '#383e45', '#444b53', '#515962', '#5f6771', '#6d7680', '#7c8590'], 'pat': 'stone', 'noise': 0.7},
    'mo': {'ramp': ['#1e2a14', '#26361a', '#304320', '#3b5127', '#47602e', '#546f36', '#617e3f', '#6f8d49'], 'pat': 'plain', 'noise': 0.9},
    'sn': {'ramp': ['#1e120d', '#2a1912', '#372117', '#442a1c', '#523322', '#603d28', '#6e472f', '#7c5236'], 'pat': 'leather'},
    'dk': {'ramp': ['#0f0e0c', '#151311', '#1b1916', '#211f1b', '#282520', '#2f2b25', '#36322b', '#3d3831'], 'pat': 'plain', 'noise': 0.3},
    'wd': {'ramp': ['#22160c', '#301f11', '#3f2917', '#4e341e', '#5e4026', '#6f4d2f', '#815b38', '#936a43'], 'pat': 'wood'},
    'ir': {'ramp': ['#20160f', '#2e1f14', '#3d2a1a', '#4d3621', '#5d4229', '#6d4f33', '#7c5d3e', '#8b6b4a'], 'pat': 'stone', 'noise': 0.8},
}
P = {
    'k': '#0f0e0c', 'K': '#211f1b', 'b': '#958a6c', 'B': '#c1b792', 'w': '#e2dab6', 'd': '#655b47',
    's': '#383e45', 'S': '#5f6771', 'T': '#7c8590', 't': '#2d3238',
    'm': '#304320', 'M': '#546f36', 'n': '#6f8d49', 'l': '#372117', 'L': '#603d28',
    'a': '#e0741c', 'A': '#ffb84a', 'Y': '#ffe08a',
}
GLOW = 'aAY'


def A(lines):
    return (lines, P, GLOW)


def fit(boxes):
    """art を面の画素の大きさへ近い画素で合わせる（ラフなので行・列の数の合わせは道具に任せる）"""
    from ash_kit import wh
    for b in boxes:
        for f, (ln, pal, gl) in list(b.art.items()):
            w, h = wh(b, f)
            if len(ln) != h or any(len(r) != len(ln[0]) for r in ln) or len(ln[0]) != w:
                W0 = max(len(r) for r in ln)
                ln = [r.ljust(W0, r[-1]) for r in ln]
                b.art[f] = ([''.join(ln[int(y * len(ln) / h)][int(x * W0 / w)] for x in range(w)) for y in range(h)], pal, gl)
    return boxes


# 甲の板の下の縁の継ぎ目（2 行）: 暗い割れ目の中に琥珀の光
SEAM = ['kAYAkkaAAkkAYAak', 'kkakkkkakkkkakkk']
MOSS_UP = ['nMm..Mn.mM', 'MmMn.mMMn.']


def shell(name, frm, to, rx, pv, rz=0):
    b = Box(name, 'body', frm, to, 'st', rot=[rx, 0, rz], pivot=pv)
    b.tiles = [(('north', 'south', 'east', 'west'), SEAM, P, GLOW, -2), (('up',), MOSS_UP, P, '', 0)]
    return b


def body():
    b = [
        # 骨盤・腹・胸（胸は前へかがむ）
        Box('pelvis', 'body', [-5.4, 12.2, -3.0], [5.4, 16.4, 3.2], 'bn',
            art={'north': A(dbl(['BBBBBBBBBBB', 'bdkbbbbbkdb', 'lLlLlLlLlLl', 'dbbbbbbbbbd'])[:8])}),
        Box('belt', 'body', [-5.7, 15.6, -3.3], [5.7, 16.8, 3.5], 'sn'),
        Box('belly', 'body', [-5.0, 16.4, -3.0], [5.0, 21.4, 3.4], 'bn'),
        Box('chest', 'body', [-6.6, 20.2, -4.0], [6.6, 28.6, 4.4], 'bn', rot=[20, 0, 0], pivot=[0, 20.2, 0],
            art={'north': A(dbl(['BBBBBBBBBBBBB', 'bkkkkbbbkkkkb', 'BBBBBBlBBBBBB', 'bkkkkbLbkkkkb', 'BBBBBBlBBBBBB',
                                 'bkkkbbLbbkkkb', 'BBBBBBlBBBBBB', 'dddddddddddd'])[:17])}),
        Box('neck', 'body', [-2.4, 26.0, -6.0], [2.4, 30.0, 0.6], 'bn', rot=[24, 0, 0], pivot=[0, 26.0, -2.5]),
        # 背の岩鯨の甲（3 枚の瓦。上の板ほど前・下の板ほど背へ。下の縁の継ぎ目が光る）
        shell('shell_top', [-5.6, 34.0, -3.4], [5.6, 39.6, 4.2], -14, [0, 34.0, 0.4]),
        shell('shell_cap', [-3.4, 38.6, -2.0], [3.4, 41.0, 3.0], -20, [0, 38.6, 0.5]),
        shell('shell_mid', [-8.6, 29.0, -2.0], [8.6, 35.4, 7.0], -18, [0, 29.0, 2.5]),
        shell('shell_low', [-7.0, 22.4, 1.6], [7.0, 29.8, 8.4], -10, [0, 22.4, 5.0]),
        # 甲の脇の垂れ（肩の上へ外へ開いて垂れる。上の甲から前へかぶさる重い外套の形）
        shell('shell_side_l', [5.4, 25.6, -2.6], [9.6, 33.2, 6.4], -6, [6.0, 33.0, 2.0], -18),
        shell('shell_side_r', [-9.6, 25.6, -2.6], [-5.4, 33.2, 6.4], -6, [-6.0, 33.0, 2.0], 18),
        # 古い折れた槍（甲に右の背から斜めに刺さったまま）
        seg('spear', 'body', (-2.6, 31.0, 4.0), (-8.6, 42.0, 10.4), 1.0, 1.0, 'wd'),
        seg('spear_head', 'body', (-2.0, 30.2, 3.4), (-3.4, 32.6, 4.8), 1.6, 1.6, 'ir'),
        Box('spear_rag', 'body', [-7.0, 36.4, 7.6], [-5.6, 39.6, 9.0], 'sn'),
    ]
    return b


def head():
    FACE = dbl(['BBBBBBBB', 'bkkbbkkb', 'bkwbbwkb', 'bbbbbbbb', 'dbbbbbbd'])
    return [
        # 短く四角い鯨の頭骨（甲の下へ沈め、前へ突き出す）
        Box('skull', 'head', [-3.8, 27.4, -10.4], [3.8, 32.4, -3.4], 'bn', art={'north': A(FACE[:10])}),
        Box('brow', 'head', [-4.6, 31.6, -11.4], [4.6, 33.8, -4.4], 'bn',
            art={'north': A(dbl(['wwwwwwwwk', 'BBBBBBBBB'][:2])[:4]), 'up': A(dbl(['MnMm.MnMm', 'BBBBBBBBB', 'bbbbbbbbb',
                                                                                    'bbbbbbbbb', 'bbbbbbbbb', 'bbbbbbbbb', 'bbbbbbbbb'])[:14])}),
        Box('jaw', 'head', [-3.4, 25.6, -11.0], [3.4, 27.6, -4.8], 'bn', rot=[-4, 0, 0], pivot=[0, 27.4, -4.8],
            art={'north': A(dbl(['wkwkwkw', 'bbbbbbb'])[:4])}),
        # 2 本の牙（あごの角から下へ、先は前へ反る）
        seg('tusk_a_l', 'head', (2.7, 26.8, -10.0), (3.6, 22.8, -11.2), 1.4, 1.4, 'bnf'),
        seg('tusk_b_l', 'head', (3.6, 23.2, -11.2), (3.2, 22.4, -13.4), 1.1, 1.1, 'bnf'),
    ]


def arms():
    return [
        Box('humerus_l', 'left_arm', [5.8, 19.8, -1.9], [9.2, 26.4, 1.9], 'bn'),
        Box('elbow_l', 'left_arm', [5.5, 18.6, -2.2], [9.5, 20.6, 2.1], 'bn'),
        Box('ulna_l', 'left_forearm', [5.9, 13.4, -1.7], [9.0, 19.0, 1.7], 'bn'),
        Box('bracer_l', 'left_forearm', [5.6, 14.6, -2.0], [9.3, 17.6, 2.0], 'st'),
        Box('fist_l', 'left_forearm', [5.6, 10.4, -2.2], [9.4, 13.8, 2.2], 'bn',
            art={'north': A(dbl(['BBBB', 'bkbk', 'wwww'])[:6] + ['dddddddd'])}),
    ]


def shoulders():
    # 左肩は大きな石の肩当て（2 段）、右肩は小さな骨の板（左右非対称）
    pl = Box('pauldron_l', 'left_arm', [5.4, 25.0, -4.8], [13.4, 32.0, 4.8], 'st', rot=[0, 0, 8], pivot=[6.0, 26.0, 0])
    pl.tiles = [(('north', 'south', 'east', 'west'), SEAM, P, GLOW, -2), (('up',), MOSS_UP, P, '', 0)]
    pl2 = Box('pauldron_l2', 'left_arm', [7.4, 21.6, -4.0], [13.6, 25.6, 4.0], 'st', rot=[0, 0, -10], pivot=[7.0, 25.0, 0])
    pr = Box('pauldron_r', 'right_arm', [-10.6, 25.0, -3.4], [-5.4, 29.0, 3.4], 'bn', rot=[0, 0, -12], pivot=[-6.0, 28.0, 0],
             art={'up': A(dbl(['BBBBBB', 'BbbbbB', 'BbllbB', 'BbbbbB'])[:7] + ['bbbbbbbbbbbbbb'] * 0)})
    return [pl, pl2, pr]


def legs():
    return [
        Box('femur_l', 'leg_l', [1.0, 7.6, -2.3], [5.4, 13.8, 2.3], 'bn'),
        Box('tasset_l', 'leg_l', [0.6, 8.8, -3.4], [5.8, 13.2, -2.2], 'st',
            art={'north': A(dbl(['TTTTT', 'SsSsS', 'sSsSs', 'sssss'])[:9])}),
        Box('knee_l', 'leg_l', [0.6, 5.4, -3.4], [5.8, 8.4, 2.0], 'st', art={'up': A(dbl(['MnMmn', 'SSSSS', 'sssss'])[:11])}),
        Box('shin_l', 'leg_l', [1.4, 1.4, -1.9], [5.0, 6.0, 1.9], 'bn'),
        Box('foot_l', 'leg_l', [0.3, 0.0, -5.0], [6.1, 1.9, 2.4], 'bn', art={'north': A(dbl(['wwwwww', 'bkbkbk'])[:4])}),
        Box('toe_l', 'leg_l', [0.6, 0.0, -6.2], [5.8, 1.0, -4.8], 'bnf', art={'north': A(dbl(['wkwkw.'[:5]]) + ['wwwwwwwwww'])}),
    ]


def flute():
    """右手の骨笛: 拳から前下へ短く。穴は暗い点（光らない）"""
    f = seg('flute', 'right_forearm', (-7.4, 11.6, -1.6), (-7.4, 6.0, -5.0), 1.6, 1.6, 'bnf')
    f.art = {'north': A(['BBBBBBBBBBBB', 'bbkbbkbbkbbb', 'bbbbbbbbbbbb']), 'south': A(['BBBBBBBBBBBB', 'bbbkbbkbbkbb', 'bbbbbbbbbbbb']),
             'up': A(['bbkbbkbbkbbb', 'bbkbbkbbkbbb', 'bbbbbbbbbbbb'])}
    cord = Box('flute_cord', 'right_forearm', [-9.4, 11.0, -2.4], [-5.4, 12.2, 2.4], 'sn')
    return [f, cord]


def shield():
    """左手の受け口（shield、支点 10.08, 12.1, 0）の盾: 狭間のある石の壁のかけら。表は外（+X）、裏も同じ石積み"""
    BR = ['wwwwwwwwwwwwwwwwwwwwwwwwww'] + (['TTTTTSTTTTTTTSTTTTTTTSTTTT', 'SSSSStSSSSSSStSSSSSSStSSSS', 'SSSSStSSSSSSStSSSSSSStSSSS', 'tttttttttttttttttttttttttt',
                                           'TTTSTTTTTTTSTTTTTTTSTTTTTT', 'SSStSSSSSSStSSSSSSStSSSSSS', 'SSStSSSSSSStSSSSSSStSSSSSS', 'tttttttttttttttttttttttttt'] * 7)
    wall_face = BR[:52]
    x0, x1 = 10.6, 12.8
    b = [Box('sh_wall', 'shield', [x0, 1.0, -6.6], [x1, 27.0, 6.6], 'st', art={'east': A([ln[:26] for ln in wall_face]),
                                                                                 'west': A([ln[:26] for ln in wall_face])})]
    for i, (z0, z1) in enumerate([(-6.6, -3.8), (-1.4, 1.4), (3.8, 6.6)]):
        b.append(Box(f'sh_merlon{i}', 'shield', [x0, 26.8, z0], [x1, 30.4, z1], 'st'))
    # 骨の枠（前後の縁と下の帯）
    b += [Box('sh_frame_f', 'shield', [x0 - 0.4, 0.6, -8.0], [x1 + 0.4, 28.4, -6.4], 'bn'),
          Box('sh_frame_b', 'shield', [x0 - 0.4, 0.6, 6.4], [x1 + 0.4, 28.4, 8.0], 'bn'),
          Box('sh_frame_low', 'shield', [x0 - 0.3, 0.6, -6.6], [x1 + 0.3, 2.2, 6.6], 'bn'),
          Box('sh_grip', 'shield', [8.8, 11.0, -1.0], [x0 + 0.2, 13.0, 1.0], 'sn')]
    return b


def model():
    b = body() + head() + arms() + legs()
    by = {x.name: x for x in b}
    pairs = {'tusk_a_l': ('tusk_a_r', 'head'), 'tusk_b_l': ('tusk_b_r', 'head'),
             'humerus_l': ('humerus_r', 'right_arm'), 'elbow_l': ('elbow_r', 'right_arm'),
             'ulna_l': ('ulna_r', 'right_forearm'), 'bracer_l': ('bracer_r', 'right_forearm'), 'fist_l': ('fist_r', 'right_forearm'),
             'femur_l': ('femur_r', 'leg_r'), 'tasset_l': ('tasset_r', 'leg_r'), 'knee_l': ('knee_r', 'leg_r'),
             'shin_l': ('shin_r', 'leg_r'), 'foot_l': ('foot_r', 'leg_r'), 'toe_l': ('toe_r', 'leg_r')}
    for src, (nm, bone) in pairs.items():
        b.append(mirror(by[src], nm, bone))
    return b + shoulders() + flute() + shield()


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    m = fit(model())
    check(m, MATS)
    r = build(m, MATS, BONES, out / 'elder_sentinel_F.geo.json', out / 'elder_sentinel_F.png', 2,
              'geometry.elder_sentinel_lowpoly', glow_png=out / 'elder_sentinel_glow.png')
    print(r)
