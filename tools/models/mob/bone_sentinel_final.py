# -*- coding: utf-8 -*-
"""骨の番兵（bone_sentinel）の箱の模型（12/02、手順 1 のラフ。組 whale02）。
  python -I tools/models/mob/bone_sentinel_final.py <出力フォルダ>
岩鯨の背を守る番兵。鯨の骨を組んで立った骸で、正面の傷を骨の盾で半分にする（doc 02 の 5.1）。前は -Z、左は +X。骨は今の geo のまま。
形: 胸は大きな鯨の椎骨（丸い円盤の面）・両肩へ斜めに張り出す横突起（角のような肩）・背から頭の後ろへ高く立つ棘突起（帆）・
頭は前へ長く突き出る鯨の頭骨（白い歯の並ぶ下あご）・腰を抱く二本の肋・太い骨の脚と幅広の足。
左手（socket_off）に鯨の肩甲骨の大盾（上が広い扇、表に斜めの稜と苔）、右手に歯の並ぶ鯨のあご骨の棍。
色: 冷たい生成りの骨 / 苔の緑（肩・膝・盾の上）/ 腱の焦げ茶の縛り / 光る所は胸の椎骨の穴（髄の青緑の火。前と背の両方）。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror_lr, build, seg, rod_up, rod_fwd  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/bone_sentinel_lowpoly.geo.json'

MATS = {
    'bn': {'ramp': ['#4f4d47', '#66635a', '#7e7a6e', '#979283', '#afaa98', '#c5c0ac', '#d8d4c1', '#e9e6d6'], 'pat': 'plain', 'noise': 0.3, 'grad': 1.4},
    # seg で回した板は向きで下の面の暗さになるので、どの面も同じ明るさにした骨（盾の稜）
    'bnf': {'ramp': ['#4f4d47', '#66635a', '#7e7a6e', '#979283', '#afaa98', '#c5c0ac', '#d8d4c1', '#e9e6d6'], 'pat': 'plain', 'noise': 0.3,
            'dirb': {f: 4.8 for f in ('up', 'north', 'south', 'east', 'west', 'down')}},
    'mo': {'ramp': ['#1e2a14', '#26361a', '#304320', '#3b5127', '#47602e', '#546f36', '#617e3f', '#6f8d49'], 'pat': 'plain', 'noise': 0.3},
    'sn': {'ramp': ['#1e120d', '#2a1912', '#372117', '#442a1c', '#523322', '#603d28', '#6e472f', '#7c5236'], 'pat': 'plain', 'noise': 0.3},
    'dk': {'ramp': ['#121110', '#181715', '#1e1d1a', '#252320', '#2c2a26', '#34312c', '#3c3933', '#45413a'], 'pat': 'plain', 'noise': 0.3},
    'cl': {'ramp': ['#000000'] * 8, 'pat': 'clear'},
}

P = {
    'k': '#121110', 'K': '#2c2a26', 'b': '#979283', 'B': '#c5c0ac', 'w': '#e9e6d6', 'W': '#d8d4c1', 'd': '#66635a',
    'm': '#304320', 'M': '#546f36', 'n': '#6f8d49',
    's': '#372117', 'S': '#603d28',
    'g': '#5fd6c4', 'G': '#c8fff4',
}
GLOW = 'gG'


def A(lines):
    return (lines, P, GLOW)


def dbl(lines):
    """1 単位 = 1 字で描いた絵を ppu=2 の面へ（縦横 2 倍）"""
    out = []
    for ln in lines:
        r = ''.join(c * 2 for c in ln)
        out += [r, r]
    return out


# 胸の椎骨の前（14 x 14）: 丸い円盤の縁（明るい）と影・真ん中の髄の穴が青緑に光る
VERT = [
    '....wwwwww....',
    '..wwBBBBBBww..',
    '.wBBbbbbbbBBw.',
    '.wBbbbbbbbbBd.',
    'wBbbbkkkkbbbBd',
    'wBbbkggggkbbBd',
    'wBbbkgGGgkbbBd',
    'wBbbkgGGgkbbBd',
    'wBbbkggggkbbBd',
    'wBbbbkkkkbbbBd',
    '.wBbbbbbbbbBd.',
    '.wBBbbbbbbBdd.',
    '..ddBBBBBBdd..',
    '....dddddd....',
]
# 苔の房（上の面に重ねる）
MOSS_UP = ['nMMn', 'MmmM', 'mMnm', 'Mmmn']


def body():
    b = [
        # 骨盤（平たく横に広い）と背骨の 2 節
        Box('pelvis', 'body', [-4.4, 9.4, -2.2], [4.4, 12.2, 2.2], 'bn',
            art={'north': A(dbl(['BBBBBBBBB', 'bkbbbbbkb', 'ddbbbbbdd'])[:6])}),
        Box('lumbar1', 'body', [-1.6, 12.0, -1.4], [1.6, 13.6, 1.8], 'bn'),
        Box('lumbar_disc', 'body', [-1.9, 13.4, -1.7], [1.9, 14.2, 2.1], 'dk'),
        Box('lumbar2', 'body', [-1.7, 14.0, -1.5], [1.7, 15.4, 1.9], 'bn'),
        # 胸: 大きな鯨の椎骨（前と背に円盤の面、真ん中が光る）
        Box('chest', 'body', [-3.5, 15.2, -3.2], [3.5, 22.2, 3.2], 'bn', art={'north': A(VERT), 'south': A(VERT)}),
        Box('chest_rim', 'body', [-3.0, 22.0, -2.6], [3.0, 22.8, 2.6], 'bn'),
        # 首の 2 節
        Box('neck1', 'body', [-1.3, 22.6, -1.0], [1.3, 24.4, 1.6], 'bn'),
    ]
    # 横突起: 胸の脇から肩の上へ斜めに張り出す角のような骨（上に苔）
    tp = seg('trans_l', 'body', (2.8, 20.4, 0.2), (9.6, 24.2, 0.6), 3.0, 4.6, 'bn')
    tip = seg('trans_tip_l', 'body', (9.0, 23.8, 0.6), (11.2, 26.2, 1.0), 1.8, 2.8, 'bn')
    moss = seg('trans_moss_l', 'body', (3.4, 22.2, 0.0), (9.2, 25.5, 0.4), 0.8, 4.0, 'mo')
    lash = Box('lash_l', 'body', [2.9, 19.6, -2.2], [4.6, 22.6, 2.6], 'sn', art={'north': A(['SSSS', 'ssss'] * 3), 'south': A(['SSSS', 'ssss'] * 3)})  # 巻いた腱の筋
    b += [tp, tip, moss, lash]
    # 棘突起: 背から頭の後ろへ高く立つ帆（2 節。少し後ろへ反る）
    sp1 = rod_up('spine_a', 'body', (0, 21.0, 2.6), (0, 28.4, 4.4), 2.0, 4.0, 'bn')
    sp2 = rod_up('spine_b', 'body', (0, 27.8, 4.3), (0, 33.4, 6.6), 1.4, 2.8, 'bn', ext0=0.4)
    b += [sp1, sp2]
    # 肋: 背から脇を回って腹の前へ（2 節）。縛りの腱
    b += [rod_up('rib_a_l', 'body', (4.3, 15.4, 0.6), (2.6, 19.6, 2.8), 1.4, 1.4, 'bn', ext0=0.3),
          rod_up('rib_b_l', 'body', (2.6, 12.6, -2.6), (4.2, 15.6, 0.8), 1.3, 1.3, 'bn', ext1=0.3),
          Box('wrap', 'body', [-3.7, 16.6, -3.4], [3.7, 17.6, 3.4], 'sn')]
    return b


def head():
    return [
        # 頭骨の後ろ（頭蓋）
        Box('cranium', 'head', [-3.0, 24.2, -2.6], [3.0, 29.0, 2.8], 'bn',
            art={'up': A(dbl(['BBBBBB', 'BbbbbB', 'BbddbB', 'BbbbbB', 'BbbbbB']))}),
        # 目の上の張り出し（眉の板）と、深い眼窩
        Box('brow', 'head', [-3.5, 27.6, -4.2], [3.5, 29.0, -1.6], 'bn'),
        Box('eye_l', 'head', [1.9, 25.6, -4.4], [3.3, 27.7, -2.2], 'dk', art={'east': A(['kkkk', 'kKKk', 'kKkk', 'kkkk', 'wwww']), 'north': A(['kkk', 'kKk', 'kkk', 'kkk', 'www'])}),
        # 吻（前へ長く突き出る上あご。先は細く低く）
        Box('snout', 'head', [-2.2, 25.2, -8.0], [2.2, 27.8, -2.4], 'bn',
            art={'up': A(dbl(['BBbb', 'bbbb', 'bbbb', 'bbbb', 'bbbb', 'BbbB'])),
                 'west': A(dbl(['BbbbbB', 'bbbbbb']) + ['wWwWwWwWwWww'] * 1),
                 'east': A(dbl(['BbbbbB', 'bbbbbb']) + ['wwWwWwWwWwWw'] * 1)}),
        Box('snout_tip', 'head', [-1.6, 25.2, -10.4], [1.6, 27.0, -7.8], 'bn', rot=[8, 0, 0], pivot=[0, 26.0, -8.0],
            art={'north': A(['BBBBBB', 'bbkkbb', 'bbbbbb', 'wwwwww'])}),
        # 下あご（白い歯の並び。12/02 Blockbench: 少し開いた）
        Box('jaw', 'head', [-2.0, 23.6, -9.6], [2.0, 25.2, -1.8], 'bn', rot=[-12, 0, 0], pivot=[0, 25.0, -2.0],
            art={'north': A(['wkwkwkwk', 'bbbbbbbb', 'dddddddd'])}),
        Box('teeth', 'head', [-1.9, 25.0, -9.4], [1.9, 25.8, -2.4], 'cl', rim=False, rot=[-12, 0, 0], pivot=[0, 25.0, -2.0],
            art={'east': A(['w.w.w.w.w.w.w.', 'WwWwWwWwWwWwWw']), 'west': A(['.w.w.w.w.w.w.w', 'wWwWwWwWwWwWwW'])}),
    ]


def arm(side):
    """左腕（+X）。右は鏡。前腕の先は大きな骨の拳"""
    return [
        Box('humerus_l', 'left_arm', [4.3, 14.4, -1.3], [6.8, 20.6, 1.3], 'bn', rot=[0, 0, 4], pivot=[5.5, 20, 0]),
        Box('elbow_l', 'left_arm', [4.0, 13.4, -1.6], [7.0, 15.2, 1.5], 'bn',
            art={'up': A(['MMnM', 'mMMm'] * 1 + ['bbbbbb'] * 4)}),
        Box('ulna_l', 'left_forearm', [4.5, 8.2, -1.1], [6.6, 14.0, 1.1], 'bn'),
        Box('cuff_l', 'left_forearm', [4.2, 10.6, -1.4], [6.9, 11.6, 1.4], 'sn'),
        Box('fist_l', 'left_forearm', [4.1, 5.8, -1.7], [7.0, 8.6, 1.6], 'bn',
            art={'north': A(['BBBBBB', 'bkbkbk', 'bbbbbb', 'wwwwww', 'dddddd'])}),
    ]


def legs():
    b = [
        Box('femur_l', 'leg_l', [1.0, 5.6, -1.3], [3.6, 10.8, 1.3], 'bn', rot=[0, 0, -3], pivot=[2, 10, 0]),
        Box('knee_l', 'leg_l', [0.6, 4.4, -1.9], [4.0, 6.4, 1.5], 'bn',
            art={'up': A(dbl(['MnMm', 'mMMn', 'bbbb'])), 'north': A(['MnMMnM', 'bmbbMb', 'bbbbbb', 'dddddd'])}),
        Box('tibia_l', 'leg_l', [1.2, 1.2, -1.0], [3.4, 4.6, 1.2], 'bn', rot=[6, 0, 0], pivot=[2.3, 4.6, 0]),
        Box('foot_l', 'leg_l', [0.3, 0.0, -3.6], [4.2, 1.5, 1.8], 'bn',
            art={'north': A(['wwwwwwww', 'bkbbkbbk', 'dddddddd'])}),
        Box('toe_l', 'leg_l', [0.6, 0.0, -4.6], [3.9, 0.9, -3.4], 'bn', art={'north': A(['wWwWwW', 'BBBBBB'])}),
    ]
    return b


def shield():
    """左手の受け口（socket_off、支点 7.5, 9, 0）の鯨の肩甲骨の大盾。板は X に薄く、表は外（+X）。
    上が広い扇: 上の帯・中・下の尖り。表に斜めの稜（肩甲棘）と上の縁の苔。握りの腱は拳へ"""
    sx0, sx1 = 8.8, 10.2
    FACE_MID = dbl(['bbbbbbbb', 'dbbbbbbd', 'bdbbbbdb', 'bbddddbb', 'bbbbbbbb', 'bbbbbbbb', 'dbbbbbbd', 'bddddddb'][:7])

    def crack(rows):
        # 12/02 Blockbench: 表（外）に受けた傷のひび
        r = [list(x) for x in rows]
        for x, y in ((4, 4), (5, 5), (5, 6), (6, 7), (7, 8), (7, 9), (8, 9)):
            r[y][x] = 'K'
        return [''.join(x) for x in r]
    FACE_TOP = dbl(['nMMnMMnMn', 'BBBBBBBBB', 'bbbbbbbbb', 'bbdbbbbbb'])
    return [
        Box('sh_top', 'socket_off', [sx0, 13.6, -4.6], [sx1, 19.4, 4.6], 'bn',
            art={'east': A(FACE_TOP), 'west': A(FACE_TOP)},
            ),
        Box('sh_mid', 'socket_off', [sx0, 6.6, -3.8], [sx1, 13.8, 3.8], 'bn', art={'east': A(crack(FACE_MID)), 'west': A(FACE_MID)}),
        Box('sh_low', 'socket_off', [sx0, 1.6, -2.6], [sx1, 6.8, 2.6], 'bn'),
        Box('sh_tip', 'socket_off', [sx0 + 0.1, -0.2, -1.4], [sx1 - 0.1, 1.8, 1.4], 'bn', art={'east': A(['dddd', 'bbbb', 'bbbb', 'wwww'])}),
        Box('sh_rim_t', 'socket_off', [sx0 - 0.2, 19.2, -3.8], [sx1 + 0.2, 20.2, 3.8], 'bn',
            art={'up': A(dbl(['nMmMMnMm'] * 2)[:3])}),
        # 肩甲棘: 表の斜めの稜（上の前から下の後ろへ）
        rod_up('sh_ridge', 'socket_off', (sx1 - 0.2, 3.6, 1.6), (sx1 - 0.2, 17.8, -3.0), 1.4, 1.6, 'bnf'),
        rod_up('sh_ridge_in', 'socket_off', (sx0 + 0.2, 3.6, 1.6), (sx0 + 0.2, 17.8, -3.0), 1.4, 1.6, 'bnf'),
        # 握り（腱で拳へ）
        Box('sh_grip', 'socket_off', [6.8, 6.8, -0.8], [sx0 + 0.2, 8.2, 0.8], 'sn'),
    ]


def club():
    """右手の鯨のあご骨の棍: 拳から前下へ、反った骨に白い歯の並び"""
    a = rod_up('club_a', 'right_forearm', (-5.6, 3.4, -5.6), (-5.6, 7.2, -0.8), 2.2, 2.6, 'bn', ext0=0.6)
    c = rod_fwd('club_b', 'right_forearm', (-5.6, 3.8, -5.2), (-5.6, 3.0, -10.4), 3.2, 2.4, 'bn')
    # 歯の並び: 幅 0 の板（rod_fwd なので絵は東西の面。長さは横）
    t = rod_fwd('club_teeth', 'right_forearm', (-5.6, 5.2, -5.4), (-5.6, 4.4, -10.2), 1.4, 0.0, 'cl', rim=False)
    t.art = {'east': A(['.w.w.w.w.w', 'wWwWwWwWwW']), 'west': A(['w.w.w.w.w.', 'WwWwWwWwWw'])}
    return [a, c, t, Box('club_wrap', 'right_forearm', [-6.9, 6.0, -1.9], [-4.3, 7.4, 0.3], 'sn')]


def model():
    b = body() + head() + arm('l') + legs()
    by = {x.name: x for x in b}
    pairs = {'trans_l': ('trans_r', 'body'), 'trans_tip_l': ('trans_tip_r', 'body'), 'trans_moss_l': ('trans_moss_r', 'body'), 'lash_l': ('lash_r', 'body'),
             'rib_a_l': ('rib_a_r', 'body'), 'rib_b_l': ('rib_b_r', 'body'), 'eye_l': ('eye_r', 'head'),
             'humerus_l': ('humerus_r', 'right_arm'), 'elbow_l': ('elbow_r', 'right_arm'),
             'ulna_l': ('ulna_r', 'right_forearm'), 'cuff_l': ('cuff_r', 'right_forearm'), 'fist_l': ('fist_r', 'right_forearm'),
             'femur_l': ('femur_r', 'leg_r'), 'knee_l': ('knee_r', 'leg_r'), 'tibia_l': ('tibia_r', 'leg_r'),
             'foot_l': ('foot_r', 'leg_r'), 'toe_l': ('toe_r', 'leg_r')}
    for src, (nm, bone) in pairs.items():
        b.append(mirror_lr(by[src], nm, bone))
    return b + shield() + club()


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    r = build(model(), MATS, BONES, out / 'bone_sentinel_F.geo.json', out / 'bone_sentinel_F.png', 2,
              'geometry.bone_sentinel_lowpoly', glow_png=out / 'bone_sentinel_glow.png')
    print(r)
