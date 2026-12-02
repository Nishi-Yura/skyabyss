# -*- coding: utf-8 -*-
"""最後の鐘守（last_bellkeeper）の箱の模型のラフ（12/02、手順 1 の組 other04）。
  python -I tools/models/mob/last_bellkeeper_final.py <出力フォルダ>
終章 鐘の島の主（doc 50）。前の都の最後の鐘守の影。撞木の打ち下ろし・鐘の波・無音・亡者を呼ぶ。見せ方は「雲の喪章」（灰白の雲の体、光は白）。
前は -Z。arm_l は -X、撞木（staff）は +X の手。骨は今の geo のまま（sw_hem0〜13・sw_arm_* に小鐘を 1 つずつ）。
形: 背の高い痩せた姿に地面まで広がる長い外套。頭は広い平たい笠と顔を隠す喪の垂れ布。背に負った鐘楼の枠（二本の柱と頭より高い横木）から大きな鐘が下がる。
右手に頭より高い T の字の撞木。鐘の名の三体（野兎・寄居蟹・亡者）と違い、鐘は背の上で頭より高く、枠の横木が肩より広く出る。
色: 外套は雲の白から深い灰青の段 / 帯・垂れ布・裾の雲の紋は深い灰青 / 鐘と撞木は灰の金物 / 光る所は大鐘の舌（白）だけ。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import json  # noqa: E402
from mobkit import Box, mirror, build, seg  # noqa: E402
from ash_kit import check, ramp  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/last_bellkeeper_lowpoly.geo.json'

MATS = {
    'cw': {'ramp': ramp('#4a5468', '#f3f5f9'), 'pat': 'cloth', 'noise': 0.3},
    'cd': {'ramp': ramp('#161b27', '#56607a'), 'pat': 'plain', 'noise': 0.3},
    'bl': {'ramp': ramp('#3e4658', '#e2e6ee'), 'pat': 'metal', 'noise': 0.3},
    'wd': {'ramp': ramp('#2a2c34', '#8a8e9a'), 'pat': 'wood', 'noise': 0.3},
    'wg': {'ramp': ramp('#c8d4e8', '#ffffff'), 'pat': 'plain', 'noise': 0.1, 'glow': True},
    'cl': {'ramp': ['#000000'] * 8, 'pat': 'clear'},
}

P = {'d': '#1e2433', 'D': '#3a4358', 'w': '#f3f5f9', 'g': '#8a93a8', 'k': '#0e1119'}

# 裾の雲の紋（波打つ雲の帯。下から 4 行）
CLOUD = [
    '..DD....DD..',
    '.DwwD..DwwD.',
    'DwwwwDDwwwwD',
    'dddddddddddd',
]
# 鐘の帯（上下の 2 本の線と雲の紋）
BELL_BAND = ['gggggggggggg', '............', '..dd....dd..', '.d..d..d..d.', '............', 'gggggggggggg']
# 喪の垂れ布（透ける板）
VEIL = [
    'dddddddddddd',
    'dDddDddDddDd',
    'dddddddddddd',
    'dDddddddDddd',
    'dddddDdddddd',
    'ddDddddddDdd',
    'dddd.dddd.dd',
    'd.dd.dd.d.dd',
    'd.d..dd.d..d',
    '..d...d....d',
]


def coat():
    b = [
        Box('chest', 'body', [-4.8, 40.0, -3.4], [4.8, 54.0, 3.4], 'cw'),
        Box('mantle', 'body', [-7.4, 46.0, -4.4], [7.4, 53.0, 4.4], 'cw'),
        Box('collar', 'body', [-3.6, 52.6, -3.0], [3.6, 56.0, 2.6], 'cd'),
        Box('sash', 'body', [-5.4, 38.0, -4.0], [5.4, 40.6, 4.0], 'cd'),
        Box('coat_mid', 'body', [-6.4, 24.0, -5.0], [6.4, 39.0, 5.0], 'cw'),
        Box('coat_low', 'body', [-8.0, 14.0, -6.0], [8.0, 25.0, 6.0], 'cw'),
        Box('hem', 'body', [-9.2, 7.4, -6.8], [9.2, 15.0, 6.8], 'cw'),
        # 前の合わせ目（暗い帯、上から裾まで）
        Box('front_seam', 'body', [-0.8, 7.6, -7.0], [0.8, 38.0, -6.8], 'cd'),
        Box('seam_up', 'body', [-0.7, 40.2, -3.6], [0.7, 52.6, -3.4], 'cd'),
    ]
    by = {x.name: x for x in b}
    by['hem'].tiles.append((('north', 'south', 'east', 'west'), CLOUD, P, '', -4))
    by['coat_low'].tiles.append((('north', 'south', 'east', 'west'), ['dddddddd'], P, '', -1))
    # 足先（裾の前から少し出る）
    b += [
        Box('foot_l', 'leg_l', [-4.4, 0.0, -8.4], [-1.6, 2.0, -4.8], 'cd'),
        Box('foot_r', 'leg_r', [1.6, 0.0, -8.4], [4.4, 2.0, -4.8], 'cd'),
        Box('shin_l', 'leg_l', [-4.2, 1.8, -6.4], [-1.8, 8.0, -3.0], 'cd'),
        Box('shin_r', 'leg_r', [1.8, 1.8, -6.4], [4.2, 8.0, -3.0], 'cd'),
    ]
    return b


def frame():
    """背の鐘楼の枠: 肩の後ろから立つ二本の柱と、頭より高い横木（肩より広く出る）"""
    b = [
        Box('pack', 'body', [-5.6, 40.0, 3.0], [5.6, 50.0, 5.4], 'wd'),
        Box('post_l', 'body', [-11.6, 38.0, 11.0], [-9.8, 70.0, 13.0], 'wd'),
        Box('arm_lw', 'body', [-11.0, 44.0, 3.6], [-4.0, 46.0, 12.2], 'wd'),
        Box('beam', 'body', [-14.6, 69.0, 10.4], [14.6, 71.6, 13.6], 'wd'),
        Box('beam_cap_l', 'body', [-15.4, 68.4, 10.0], [-13.8, 72.2, 14.0], 'bl'),
    ]
    by = {x.name: x for x in b}
    for nm in ('post_l', 'arm_lw', 'beam_cap_l'):
        b.append(mirror(by[nm], nm.replace('_l', '_r')))
    return b


def bell():
    cz = 12.0
    b = [
        Box('b_loop', 'bell', [-1.0, 64.0, cz - 1.6], [1.0, 69.4, cz + 1.6], 'bl'),
        Box('b_crown', 'bell', [-3.0, 61.0, cz - 3.0], [3.0, 64.4, cz + 3.0], 'bl'),
        Box('b_shoulder', 'bell', [-5.6, 55.0, cz - 5.6], [5.6, 61.4, cz + 5.6], 'bl'),
        Box('b_waist', 'bell', [-6.8, 46.0, cz - 6.8], [6.8, 55.4, cz + 6.8], 'bl'),
        Box('b_lip', 'bell', [-8.6, 41.0, cz - 8.0], [8.6, 46.4, cz + 8.0], 'bl'),
        # 口の中の暗がり（下から見える）と、光る舌
        Box('b_mouth', 'bell', [-7.6, 41.0 - 0.01, cz - 7.0], [7.6, 41.4, cz + 7.0], 'cd'),
        Box('b_tongue', 'bell', [-0.6, 40.0, cz - 0.6], [0.6, 52.0, cz + 0.6], 'cd'),
        Box('b_clapper', 'bell', [-1.8, 36.6, cz - 1.8], [1.8, 40.4, cz + 1.8], 'wg'),
    ]
    by = {x.name: x for x in b}
    by['b_waist'].tiles.append((('north', 'south', 'east', 'west'), BELL_BAND, P, '', 4))
    by['b_lip'].tiles.append((('north', 'south', 'east', 'west'), ['gggggggggggg'], P, '', 1))
    return b


def arms():
    b = [
        Box('ua_l', 'arm_l', [-9.6, 40.0, -2.6], [-5.6, 51.0, 2.6], 'cw'),
        Box('cuff_l', 'arm_l', [-10.8, 30.0, -4.0], [-5.0, 40.4, 3.4], 'cw', rot=[-8, 0, 0], pivot=[-7.2, 40, 0]),
        Box('cuff_l_band', 'arm_l', [-11.0, 30.0, -4.2], [-4.8, 31.4, 3.6], 'cd', rot=[-8, 0, 0], pivot=[-7.2, 40, 0]),
        Box('hand_l', 'arm_l', [-8.8, 27.6, -2.4], [-6.4, 30.6, 0.6], 'cd'),
        Box('ua_r', 'arm_r', [5.6, 40.0, -2.6], [9.6, 51.0, 2.6], 'cw'),
        seg('fa_r', 'arm_r', [7.8, 41.6, -0.6], [8.4, 34.6, -4.6], 5.4, 5.4, 'cw'),
        Box('cuff_r_band', 'arm_r', [5.4, 33.0, -7.6], [11.2, 35.0, -2.2], 'cd'),
        Box('hand_r', 'arm_r', [7.0, 31.0, -6.2], [9.8, 34.0, -3.6], 'cd'),
        # 撞木: 長い柄と、頭より高い横の打ち木
        Box('st_pole', 'staff', [7.7, 6.0, -5.7], [9.1, 58.0, -4.3], 'wd'),
        Box('st_head', 'staff', [6.2, 56.0, -12.4], [11.4, 60.6, 2.4], 'wd'),
        Box('st_cap_a', 'staff', [5.8, 55.6, -13.2], [11.8, 61.0, -12.0], 'bl'),
        Box('st_cap_b', 'staff', [5.8, 55.6, 2.0], [11.8, 61.0, 3.2], 'bl'),
        Box('st_foot', 'staff', [7.4, 5.0, -6.0], [9.4, 7.4, -4.0], 'bl'),
    ]
    by = {x.name: x for x in b}
    by['st_head'].tiles.append((('east', 'west', 'up', 'down'), ['..............dd..............'], P, '', 0))
    return b


def head():
    return [
        Box('head', 'head', [-3.2, 55.0, -3.4], [3.2, 61.6, 2.8], 'cd'),
        Box('hat', 'head', [-7.6, 61.0, -7.4], [7.6, 62.4, 6.8], 'cw'),
        Box('hat_top', 'head', [-3.6, 62.2, -3.6], [3.6, 64.2, 3.0], 'cw'),
        Box('hat_knob', 'head', [-1.0, 64.0, -1.4], [1.0, 65.6, 0.8], 'cd'),
        Box('veil_f', 'head', [-5.6, 53.4, -5.4], [5.6, 61.0, -5.4], 'cl', rim=False,
            art={'north': (VEIL, P, ''), 'south': (VEIL, P, '')}),
        Box('veil_l', 'head', [-5.4, 54.4, -5.2], [-5.4, 61.0, 4.8], 'cl', rim=False,
            art={'east': (VEIL, P, ''), 'west': (VEIL, P, '')}),
        Box('veil_r', 'head', [5.4, 54.4, -5.2], [5.4, 61.0, 4.8], 'cl', rim=False,
            art={'east': (VEIL, P, ''), 'west': (VEIL, P, '')}),
    ]


def small_bells():
    """sw_* の骨の支点に、上を沈めて下がる小鐘（舌付き）"""
    g = json.loads(BONES.read_text(encoding='utf-8'))['minecraft:geometry'][0]['bones']
    b = []
    for bn in g:
        n = bn['name']
        if not n.startswith('sw_'):
            continue
        x, y, z = bn['pivot']
        s = 1.0 if n.startswith('sw_arm') else 1.2
        b += [
            Box(f'{n}_c', n, [x - 0.5 * s, y - 0.6 * s, z - 0.5 * s], [x + 0.5 * s, y + 0.4, z + 0.5 * s], 'bl'),
            Box(f'{n}_b', n, [x - 1.0 * s, y - 2.6 * s, z - 1.0 * s], [x + 1.0 * s, y - 0.5 * s, z + 1.0 * s], 'bl', rim=False),
            Box(f'{n}_t', n, [x - 0.35, y - 3.3 * s, z - 0.35], [x + 0.35, y - 2.5 * s, z + 0.35], 'cd', rim=False),
        ]
    return b


def model():
    return coat() + frame() + bell() + arms() + head() + small_bells()


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    m = model()
    check(m, MATS)
    r = build(m, MATS, BONES, out / 'last_bellkeeper_F.geo.json', out / 'last_bellkeeper_F.png', 2,
              'geometry.last_bellkeeper_lowpoly', glow_png=out / 'last_bellkeeper_glow.png')
    print(r)
