# -*- coding: utf-8 -*-
"""老いた歩哨（elder_sentry）の箱の模型（12/02、手順 1 のラフ。組 other02）。
  python -I tools/models/mob/elder_sentry_final.py <出力フォルダ>
一章の割れ殻の洞の主（doc 55）。洞の奥で立ち続けて苔と茸に覆われた古い骨の歩哨。振りかぶり・突進・骨笛の合図・踏みしめ。前は -Z、左は +X。骨は今の geo のまま。
形: 骨の番兵・老番兵と逆の、細く背の高い猫背。頭骨から大きな棚の茸が生えて広い笠（つば）になり、つばの前から苔の幕が顔へ垂れる。
左肩は前、右肩は背に苔の房（揺れの骨の支点がもとから左右で違うのを生かす）。背に破れた苔の外套。
左手の盾は割れた大きな二枚貝の殻（放射の筋・斜めの割れ目）。右手に苔むした骨の棍。前腕に蔦。
色: 湿った灰の骨 / 苔の緑 / 茸の黄土の輪 / 殻の白と薄紫 / 光る所は茸（笠の裏のひだと肩の小さな茸の傘。黄緑）。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror, build, seg, dbl  # noqa: E402
from ash_kit import draw, check, wh  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/elder_sentry_lowpoly.geo.json'

MATS = {
    'bn': {'ramp': ['#3e413c', '#51544d', '#666860', '#7c7d73', '#919186', '#a5a598', '#b8b8aa', '#c9c9bb'], 'pat': 'plain', 'noise': 0.6, 'grad': 1.2},
    'bnf': {'ramp': ['#3e413c', '#51544d', '#666860', '#7c7d73', '#919186', '#a5a598', '#b8b8aa', '#c9c9bb'], 'pat': 'plain', 'noise': 0.4,
            'dirb': {f: 4.8 for f in ('up', 'north', 'south', 'east', 'west', 'down')}},
    'mo': {'ramp': ['#18240f', '#1f2e13', '#273a18', '#30471d', '#3a5523', '#45632a', '#517232', '#5e813b'], 'pat': 'hair', 'noise': 0.9},
    'fu': {'ramp': ['#3a2814', '#4c3519', '#5f431f', '#735226', '#87622e', '#9a7338', '#ad8545', '#bf9855'], 'pat': 'plain', 'noise': 0.4},
    'sh': {'ramp': ['#5a5266', '#6c6478', '#7f778a', '#938b9c', '#a8a0ae', '#bcb5c0', '#cfc9d1', '#e1dce2'], 'pat': 'plain', 'noise': 0.4},
    'vn': {'ramp': ['#142010', '#1b2b15', '#23371a', '#2c4320', '#365026', '#415e2c', '#4c6c33', '#587a3a'], 'pat': 'leather'},
    'dk': {'ramp': ['#0e0f0d', '#141512', '#1a1b17', '#20221d', '#272923', '#2e3029', '#35372f', '#3c3e35'], 'pat': 'plain', 'noise': 0.3},
    'gl': {'ramp': ['#9fd44a', '#b4e05e', '#c8ec78', '#dcf598'] + ['#f0ffc8'] * 4, 'pat': 'plain', 'noise': 0, 'glow': True},
    'cl': {'ramp': ['#000000'] * 8, 'pat': 'clear'},
}
P = {
    'k': '#0e0f0d', 'K': '#20221d', 'b': '#7c7d73', 'B': '#a5a598', 'w': '#c9c9bb', 'd': '#51544d',
    'm': '#273a18', 'M': '#45632a', 'n': '#5e813b', 'N': '#7fa04e',
    'f': '#5f431f', 'F': '#87622e', 'o': '#ad8545', 'O': '#d4b070',
    's': '#938b9c', 'S': '#cfc9d1', 'v': '#6c6478', 'x': '#3c3448',
    'g': '#b4e05e', 'G': '#f0ffc8', 'q': '#23371a',
}
GLOW = 'gG'


def A(lines):
    return (lines, P, GLOW)


def fit(boxes):
    """art を面の画素の大きさへ近い画素で合わせる（ラフなので行・列の数の合わせは道具に任せる）"""
    for b in boxes:
        for f, (ln, pal, gl) in list(b.art.items()):
            w, h = wh(b, f)
            W0 = max(len(r) for r in ln)
            if len(ln) != h or W0 != w or any(len(r) != W0 for r in ln):
                ln = [r.ljust(W0, r[-1]) for r in ln]
                b.art[f] = ([''.join(ln[int(y * len(ln) / h)][int(x * W0 / w)] for x in range(w)) for y in range(h)], pal, gl)
    return boxes


# 垂れる苔の房（透ける板）: 上は密、下へ不揃いに切れる
MOSS_HANG = ['MnMmMnMMmMnM', 'mMmMmmMmMmmM', 'mM mMm mMm m', 'm  mM  mM  m', '   m    m   ', '   m        ']
MOSS_UP = ['nMm.MnN.mM', 'MmMn.mMMnN']


def body():
    return [
        Box('pelvis', 'body', [-3.6, 10.6, -2.2], [3.6, 13.4, 2.4], 'bn', art={'north': A(dbl(['BBBBBBB', 'bkbbbkb', 'dbbbbbd'])[:6])}),
        Box('spine', 'body', [-1.2, 13.0, -0.6], [1.2, 17.4, 2.2], 'bn', rot=[14, 0, 0], pivot=[0, 13.0, 0.8]),
        Box('ribs', 'body', [-4.4, 16.4, -3.0], [4.4, 24.0, 2.8], 'bn', rot=[24, 0, 0], pivot=[0, 16.4, 1.0],
            art={'north': A(dbl(['BBBBBBBBB', 'bkkkbkkkb', 'BBBBbBBBB', 'bkkkbkkkb', 'BBBBbBBBB', 'bkkbbbkkb', 'BBBBBBBBB', 'ddddddddd'])[:15])}),
        Box('vine_belt', 'body', [-3.9, 12.8, -2.6], [3.9, 14.0, 2.8], 'vn'),
        # 背の苔のこぶ（猫背の背中を丸く見せる）と、そこから垂れる破れた苔の外套（透ける板）
        Box('back_moss', 'body', [-4.0, 19.0, 1.8], [4.0, 25.6, 6.0], 'mo', rot=[24, 0, 0], pivot=[0, 19.0, 2.0]),
        Box('cloak', 'body', [-5.0, 5.0, 4.6], [5.0, 21.0, 4.6], 'cl', rim=False, rot=[-10, 0, 0], pivot=[0, 21.0, 4.6],
            art={'south': A(['MnMmMnMMmMnMMnMm', 'mMmMmmMmMmmMmMmM', 'mMmnMmMmMnmMmMmm', 'MmMmMmnMmMmMmnMm', 'mMmMmMmMmMmMmMmM',
                             'mMm MmMmMm MmMmm', 'Mm  mMmMm  mMmMm', 'm   mMm m   mMm ', 'm    m  m    m  ', '     m       m  ']),
                 'north': A(['MnMmMnMMmMnMMnMm', 'mMmMmmMmMmmMmMmM', 'mmMnMmMmMnmMmMmm', 'MmMnMmnMmMmMmmMm', 'mMmMmMmMmMmMmMmM',
                             'mmMmMmMmM mMmMm ', 'mMmMm  mMmMm  mM', ' mMm   m mMm   m', '  m  m    m    m', '  m       m     '])}),
    ]


def head():
    GILLS = []
    for y in range(28):
        GILLS.append(''.join('g' if (x * 7 + y * 3) % 9 == 0 or x % 6 == 0 else ('G' if (x % 6 == 3 and y % 4 == 1) else 'f') for x in range(30)))
    RINGS = ['OOOOOOOOOOOOOOO', 'OooooooooooooOO', 'OoFFFFFFFFFFFoO', 'OoFffffffffFFoO', 'OoFfFFFFFFFfFoO', 'OoFfFfffffFfFoO', 'OoFfFfNNMfFfFoO']
    RINGS = RINGS + RINGS[::-1]
    return [
        # 小さく前へ突き出た頭骨（あごが少し開く）
        Box('skull', 'head', [-2.8, 26.4, -5.6], [2.8, 31.6, 0.6], 'bn',
            art={'north': A(dbl(['BBBBBB', 'BkkBkk', 'bkkbkk', 'bbbKbb', 'dddddd'][:5]))}),
        Box('jaw', 'head', [-2.4, 24.4, -5.4], [2.4, 26.2, -0.6], 'bn', rot=[-14, 0, 0], pivot=[0, 26.2, -0.6],
            art={'north': A(['wkwkwkwkwk', 'bbbbbbbbbb', 'dddddddddd', 'dddddddddd'])}),
        # 頭骨から生えた棚の茸: 広い笠（つば）と、上の小さな段（少し回した非対称）
        Box('cap_stem', 'head', [-2.2, 31.2, -3.6], [2.2, 33.6, 0.4], 'fu'),
        Box('cap_brim2', 'head', [-6.0, 33.1, -9.6], [6.0, 34.9, 6.4], 'fu',
            art={'down': A(GILLS), 'up': A(RINGS),
                 'north': A(dbl(['OOOOOOOOOOOO', 'FfFfFfFfFfFf'])[:4]), 'south': A(dbl(['OOOOOOOOOOOO', 'FfFfFfFfFfFf'])[:4])}),
        Box('cap_brim', 'head', [-8.0, 33.2, -7.4], [8.0, 35.0, 4.2], 'fu',
            art={'down': A(GILLS), 'up': A(RINGS),
                 'north': A(dbl(['OOOOOOOOOOOOOOO', 'FfFfFfFfFfFfFfF'])[:4]), 'south': A(dbl(['OOOOOOOOOOOOOOO', 'FfFfFfFfFfFfFfF'])[:4]),
                 'east': A(dbl(['OOOOOOOOOOOOOO', 'FfFfFfFfFfFfFf'])[:4]), 'west': A(dbl(['OOOOOOOOOOOOOO', 'FfFfFfFfFfFfFf'])[:4])}),
        Box('cap_top', 'head', [-4.4, 34.8, -5.8], [5.2, 36.8, 3.0], 'fu', rot=[0, 18, 0], pivot=[0.4, 35.0, -1.4],
            art={'up': A(['OOOOOOOOOOOOOOOOOOO', 'OoooooooooooooooooO', 'OoFFFFFFFFFFFFFFFoO', 'OoFfffffffffffffFoO'] +
                         ['OoFfNMMffffffffffoO'] * 1 + ['OoFfffffffffffffFoO'] * 9 + ['OoFFFFFFFFFFFFFFFoO', 'OoooooooooooooooooO', 'OOOOOOOOOOOOOOOOOOO']),
                 'down': A(['ggfgfggfgfggfgfggfg'] * 17)}),
        Box('cap_tuft', 'head', [-1.8, 36.6, -3.0], [1.6, 37.8, 0.4], 'mo'),
    ]


def moss_head():
    # 揺れの骨 sw_moss_head（支点 -0.63, 37.19, -6.43）: つばの前の縁から顔へ垂れる苔の幕
    return [Box('veil', 'sw_moss_head', [-4.6, 27.4, -8.8], [4.0, 33.6, -8.8], 'cl', rim=False,
                art={'north': A(MOSS_HANG), 'south': A(MOSS_HANG)}),
            Box('veil_root', 'sw_moss_head', [-4.8, 32.8, -9.2], [4.2, 33.6, -8.2], 'mo')]


def shroom(name, bone, x, y, z, s):
    """小さな茸: 白い軸と光る傘"""
    return [Box(name + '_st', bone, [x - s * 0.25, y, z - s * 0.25], [x + s * 0.25, y + s * 0.9, z + s * 0.25], 'bnf'),
            Box(name + '_cp', bone, [x - s * 0.6, y + s * 0.8, z - s * 0.6], [x + s * 0.6, y + s * 1.25, z + s * 0.6], 'gl')]


def moss_shoulders():
    # 左肩の苔は前（支点 z -2.9）、右肩の苔は背（支点 z +1.56）。どちらも肩の上の塊 + 垂れ + 小さな茸
    L = [Box('moss_l', 'sw_moss_left_arm', [3.8, 21.8, -4.6], [8.6, 24.6, 1.4], 'mo', art={'up': A(MOSS_UP)}),
         Box('moss_l_hang', 'sw_moss_left_arm', [4.4, 15.8, -4.8], [8.4, 22.2, -4.8], 'cl', rim=False,
             art={'north': A(MOSS_HANG), 'south': A(MOSS_HANG)})]
    L += shroom('shr_l1', 'sw_moss_left_arm', 6.8, 24.4, -2.6, 2.2) + shroom('shr_l2', 'sw_moss_left_arm', 5.0, 24.4, -0.4, 1.4)
    R = [Box('moss_r', 'sw_moss_right_arm', [-8.6, 21.8, -1.2], [-3.8, 24.6, 4.6], 'mo', art={'up': A(MOSS_UP)}),
         Box('moss_r_hang', 'sw_moss_right_arm', [-8.4, 14.6, 4.8], [-4.4, 22.2, 4.8], 'cl', rim=False,
             art={'north': A(MOSS_HANG), 'south': A(MOSS_HANG)})]
    R += shroom('shr_r1', 'sw_moss_right_arm', -6.6, 24.4, 2.4, 2.2) + shroom('shr_r2', 'sw_moss_right_arm', -4.8, 24.4, 0.2, 1.4)
    return L + R


def arms():
    return [
        Box('humerus_l', 'left_arm', [5.2, 16.8, -1.1], [7.2, 22.6, 1.1], 'bn'),
        Box('elbow_l', 'left_arm', [5.0, 15.8, -1.4], [7.4, 17.4, 1.3], 'bn'),
        Box('ulna_l', 'left_forearm', [5.3, 10.6, -1.0], [7.1, 16.2, 1.0], 'bn'),
        Box('vine_l1', 'left_forearm', [5.0, 14.0, -1.3], [7.4, 14.8, 1.3], 'vn'),
        Box('vine_l2', 'left_forearm', [5.0, 11.6, -1.3], [7.4, 12.4, 1.3], 'vn'),
        Box('leaf_l', 'left_forearm', [7.4, 11.0, -1.8], [7.4, 13.4, 0.6], 'cl', rim=False,
            art={'east': A(['..nN', '.nNM', 'nNMm', '.Mm.', '..m.']), 'west': A(['Nn..', 'MNn.', 'mMNn', '.mM.', '.m..'])}),
        Box('hand_l', 'left_forearm', [5.0, 8.4, -1.5], [7.4, 10.8, 1.5], 'bn', art={'north': A(['BBBB', 'bkbk', 'bbbb', 'wwww'])}),
    ]


def legs():
    return [
        Box('femur_l', 'leg_l', [1.2, 6.2, -1.1], [3.4, 11.4, 1.1], 'bn'),
        Box('knee_l', 'leg_l', [0.9, 5.0, -1.5], [3.7, 6.8, 1.3], 'bn', art={'up': A(dbl(['MnMm', 'bbbb', 'bbbb'])[:5])}),
        Box('tibia_l', 'leg_l', [1.3, 1.2, -0.9], [3.3, 5.4, 1.1], 'bn'),
        Box('foot_l', 'leg_l', [0.7, 0.0, -3.4], [3.9, 1.4, 1.4], 'bn', art={'north': A(['wkwkwk', 'bbbbbb', 'dddddd']),
                                                                             'up': A(dbl(['MnmM', 'mMnm', 'bbbb', 'bbbb', 'bbbb'])[:10])}),
    ]


def club():
    """右手の苔むした骨の棍: 拳から下へ（休めで地面の手前まで）。先は太い節"""
    a = seg('club', 'right_forearm', (-6.2, 9.4, -0.4), (-6.6, 3.0, -2.6), 1.6, 1.6, 'bnf')
    hd = Box('club_head', 'right_forearm', [-8.2, 0.6, -4.4], [-5.0, 4.0, -1.2], 'bn', rot=[18, 0, 0], pivot=[-6.6, 3.0, -2.6],
             art={'up': A(dbl(['MnMm', 'mMnM', 'bbbb', 'bbbb'])[:6] + ['bbbbbbb'] * 1)})
    wrap = Box('club_wrap', 'right_forearm', [-7.4, 8.4, -1.6], [-5.0, 9.6, 0.8], 'vn')
    return [a, hd, wrap]


def shield():
    """左手の受け口（shield、支点 8.4, 10.08, 0）の割れた二枚貝の殻の盾。板は X に薄く、表は外（+X）。
    蝶番が上、下へ広がる丸い扇（上から段ごとに広く、いちばん下で丸く閉じる）。放射の筋と斜めの割れ目は表裏とも"""
    x0, x1 = 8.6, 10.2
    rows = [(17.6, 19.4, 1.6), (15.6, 17.8, 3.8), (13.2, 15.8, 5.4), (10.2, 13.4, 6.4), (6.8, 10.4, 6.8), (4.2, 7.0, 6.0), (2.6, 4.4, 4.2)]
    b = []
    for i, (y0, y1, hz) in enumerate(rows):
        bx = Box(f'sh_{i}', 'shield', [x0, y0, -hz], [x1, y1, hz], 'sh')

        def fn(x, y, w, h, i=i, hz=hz):
            zc = (x + 0.5) / w * 2 * hz - hz  # 面の上の z（-hz〜hz）
            # 放射の筋: 蝶番（y 19.4, z 0）から広がる線
            yy = y1 - (y + 0.5) / h * (y1 - y0)
            ang = zc / max(0.6, 19.4 - yy)
            if abs((ang * 2.4) % 1.0 - 0.5) < 0.1:
                return 'v'
            # 斜めの割れ目（上の前から下の後ろへ、ぎざぎざ）
            cz = -3.0 + (19.4 - yy) * 0.55 + (1.0 if int(yy) % 2 else 0.0)
            if abs(zc - cz) < 0.7:
                return 'x'
            if y == 0 and i > 0:
                return 'S'
            return '.'
        from ash_kit import draw as _d
        _d(bx, 'east', fn, P)
        _d(bx, 'west', lambda x, y, w, h, fn=fn: fn(w - 1 - x, y, w, h), P)
        b.append(bx)
    b.append(Box('sh_hinge', 'shield', [x0 - 0.3, 18.8, -2.0], [x1 + 0.3, 20.2, 2.0], 'sh'))
    b.append(Box('sh_grip', 'shield', [7.2, 9.6, -0.8], [x0 + 0.2, 11.0, 0.8], 'vn'))
    return b


def model():
    b = body() + head() + arms() + legs()
    by = {x.name: x for x in b}
    pairs = {'humerus_l': ('humerus_r', 'right_arm'), 'elbow_l': ('elbow_r', 'right_arm'),
             'ulna_l': ('ulna_r', 'right_forearm'), 'vine_l1': ('vine_r1', 'right_forearm'), 'vine_l2': ('vine_r2', 'right_forearm'),
             'leaf_l': ('leaf_r', 'right_forearm'), 'hand_l': ('hand_r', 'right_forearm'),
             'femur_l': ('femur_r', 'leg_r'), 'knee_l': ('knee_r', 'leg_r'), 'tibia_l': ('tibia_r', 'leg_r'), 'foot_l': ('foot_r', 'leg_r')}
    for src, (nm, bone) in pairs.items():
        b.append(mirror(by[src], nm, bone))
    return b + moss_head() + moss_shoulders() + club() + shield()


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    m = fit(model())
    check(m, MATS)
    r = build(m, MATS, BONES, out / 'elder_sentry_F.geo.json', out / 'elder_sentry_F.png', 2,
              'geometry.elder_sentry_lowpoly', glow_png=out / 'elder_sentry_glow.png')
    print(r)
