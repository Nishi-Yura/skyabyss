# -*- coding: utf-8 -*-
"""鞴の小鬼（bellows_imp）の箱の模型（12/02、手順 1 のラフ。組 ember04）。
  python -I tools/models/mob/bellows_imp_final.py <出力フォルダ>
熔けた坑道の道中の敵（doc 55 の 4・BellowsImp.java）。背の鞴で前へ火を吹き、寄られたら火掻き棒で突く。前は -Z、左は +X（arm_l・leg_l が +X）。
骨は今の geo のまま。火掻き棒は今のメッシュと同じく arm_r の中に作る（受け口の骨はない）。
形: 大きな頭（横へ張る尖り耳・短い角 2 本・鉤鼻・歯をむいた口）の猫背の小鬼。短い蟹股の脚に大きな足・革の前掛け。
背に縦の鞴（木の板 2 枚の間に革の蛇腹）。鞴の上から鉄の筒が左の肩の上を越えて前へ突き出る（火の口）。右手に長い火掻き棒（先は鉤）。
色: 肌は煤けた赤茶（腹は明るい）/ 前掛け・蛇腹は焦げ茶の革 / 鞴の板は木 / 筒・棒は鉄 / 歯・爪・角は骨の白 / 目は黄（光らない）/
光る所は筒の口の中の熾だけ。
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror, build  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/bellows_imp_lowpoly.geo.json'

MATS = {
    'sk': {'ramp': ['#2a1612', '#351c16', '#40231b', '#4c2a20', '#583226', '#653a2c', '#724333', '#7f4c3a'], 'pat': 'plain', 'noise': 0.3},
    'bl': {'ramp': ['#5a3426', '#673c2c', '#744533', '#814e3a', '#8e5842', '#9b634b', '#a86e54', '#b5795d'], 'pat': 'plain', 'noise': 0.3},
    'lt': {'ramp': ['#1e140d', '#271a11', '#302016', '#3a271b', '#442e20', '#4e3526', '#583d2c', '#634532'], 'pat': 'plain', 'noise': 0.3},
    'wd': {'ramp': ['#3a2614', '#462f19', '#52381e', '#5f4124', '#6c4b2a', '#795530', '#865f37', '#93693e'], 'pat': 'plain', 'noise': 0.3},
    'fe': {'ramp': ['#16171a', '#1e2024', '#272a2e', '#303439', '#3a3e44', '#454a50', '#50565d', '#5c636a'], 'pat': 'plain', 'noise': 0.3},
    'bn': {'ramp': ['#6e6450', '#837861', '#988d74', '#aca288', '#bfb69c', '#d0c8b0', '#dfd8c3', '#ece7d5'], 'pat': 'plain', 'noise': 0.2},
    'ht': {'ramp': ['#3a1008', '#4a140a', '#5a190c', '#6c1f0e', '#7e2610', '#902e12', '#a23614', '#b43f16'], 'pat': 'plain', 'noise': 0.3},
}

P = {
    's': '#583226', 'S': '#724333', 'D': '#2a1612', 'd': '#40231b',
    'y': '#e8c04a', 'Y': '#fff0a0', 'k': '#120a08', 'w': '#ece7d5', 'W': '#bfb69c',
    'n': '#653a2c', 'N': '#7f4c3a',
    'l': '#302016', 'L': '#583d2c', 't': '#8a6a40',
    'f': '#272a2e', 'F': '#5c636a',
    'g': '#f07a20', 'G': '#ffb43a', 'Q': '#ffe88a',
}


def zseg(name, bone, a, b, h, w, mat, ext=(0.0, 0.0), **kw):
    """a から b へ伸びる角材。Z に長い箱を X と Y だけで回す（断面が転がらない）。ext = 両端の伸ばし（親へ沈める分）"""
    dx, dy, dz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
    ln = math.sqrt(dx * dx + dy * dy + dz * dz)
    rx = math.degrees(math.asin(dy / ln))
    ry = math.degrees(math.atan2(dx, dz))
    return Box(name, bone, [a[0] - w / 2, a[1] - h / 2, a[2] - ext[0]], [a[0] + w / 2, a[1] + h / 2, a[2] + ln + ext[1]], mat,
               rot=[round(rx, 3), round(ry, 3), 0], pivot=list(a), **kw)


# 顔（13 x 11 画素）: 太い眉・黄の目・鉤鼻の付け根・歯をむいた口
FACE = [
    'sssssssssssss',
    'sssssssssssss',
    'sDDDDsssDDDDs',
    'sdyYDsssDYyds',
    'ssDDsssssDDss',
    'sssssnNnsssss',
    'ssssnnNnnssss',
    'skkkkkkkkkkks',
    'skwkwkwkwkwks',
    'sskwkkkkkwkss',
    'sssssssssssss',
]
# 鞴の蛇腹（脇、z 5 x y 14 画素）: 横の襞
PLEAT_SIDE = ['lLLLl', 'lllll', 'tlllt'] * 4 + ['lLLLl', 'lllll']
# 前掛け（13 x 11）: 縫い目の縁と焦げ跡
APRON = ['lllllllllllll', 'ltLLLLLLLLLtl', 'lLLLLLLLLLLLl', 'lLLLdLLLLLLLl', 'lLLLLLLLLdLLl', 'lLLLLLLLLLLLl',
         'lLLdLLLLLLLLl', 'lLLLLLLLLLLLl', 'lLLLLLLLdLLLl', 'ltLLLLLLLLLtl', 'l.l.l.l.l.l.l']
# 筒の口（4 x 4、光る熾）
MOUTH = ['FFFFF', 'FfgfF', 'FgGQF', 'FfGfF', 'FFFFF']


def model():
    b = [
        # 腰（骨 body）: 帯と前掛け
        Box('belt', 'body', [-3.75, 9.25, -3.0], [3.75, 10.75, 3.0], 'lt',
            art={'north': (['lllllllllllllll', 'lllllfFFfllllll', 'lllllfFFfllllll'], P, '')}),
        Box('hips', 'body', [-3.25, 7.5, -2.5], [3.25, 9.5, 2.5], 'sk'),
        Box('apron', 'body', [-3.25, 4.25, -3.25], [3.25, 9.75, -2.5], 'lt', art={'north': (APRON, P, '')}),
        # 胴（骨 torso）: 太鼓腹の猫背。肩の瘤は前へずらす
        Box('torso_main', 'torso', [-4.0, 10.0, -3.5], [4.0, 16.0, 3.0], 'sk'),
        Box('belly', 'torso', [-3.25, 10.25, -4.5], [3.25, 14.25, -3.25], 'bl'),
        Box('hump', 'torso', [-3.75, 15.75, -4.0], [3.75, 18.0, 2.5], 'sk'),
        Box('strap_l', 'torso', [1.5, 10.5, -4.75], [2.5, 17.75, -3.5], 'lt'),
        # 背の鞴: 木の板 2 枚・革の蛇腹・上の取っ手・鉄の帯
        Box('board_in', 'torso', [-3.25, 10.5, 3.0], [3.25, 18.5, 3.75], 'wd'),
        Box('pleat', 'torso', [-2.75, 11.0, 3.75], [2.75, 18.0, 6.25], 'lt',
            art={'east': (PLEAT_SIDE, P, ''), 'west': (PLEAT_SIDE, P, ''), 'up': (['lLlLlLlLlLl'] * 5, P, '')}),
        Box('board_out', 'torso', [-3.25, 10.5, 6.25], [3.25, 18.5, 7.0], 'wd',
            art={'south': (['fffffffffffff', 'FFFFFFFFFFFFF'] + ['.............'] * 5 + ['......F......', '.....FfF.....', '......F......']
                           + ['.............'] * 4 + ['FFFFFFFFFFFFF', 'fffffffffffff'], P, '')}),
        Box('grip', 'torso', [-0.5, 18.5, 6.25], [0.5, 20.75, 7.0], 'wd'),
        Box('grip_bar', 'torso', [-1.75, 20.5, 6.0], [1.75, 21.25, 7.25], 'wd'),
        Box('nozzle_base', 'torso', [1.25, 17.75, 3.5], [3.25, 19.25, 5.75], 'fe'),
        zseg('pipe_up', 'torso', (2.5, 18.5, 4.5), (3.75, 22.5, 2.0), 1.5, 1.5, 'fe', ext=(0, 0.5)),
        zseg('pipe_fw', 'torso', (3.75, 22.5, 2.0), (3.75, 22.75, -5.0), 1.5, 1.5, 'fe', ext=(0.5, 0)),
        Box('pipe_mouth', 'torso', [2.5, 21.5, -6.75], [5.0, 24.0, -5.0], 'fe',
            art={'north': (MOUTH, P, 'gGQ')}),
        # 頭: 大きく、尖り耳が横へ張る。角は短く前へ
        Box('head_main', 'head', [-3.25, 16.5, -5.5], [3.25, 22.0, 0.0], 'sk',
            art={'north': (FACE, P, ''), 'up': (['sssssssssssss'] * 11, P, '')}),
        Box('jaw', 'head', [-2.75, 15.75, -5.25], [2.75, 16.75, -1.0], 'sk'),
        Box('nose', 'head', [-0.75, 17.75, -6.5], [0.75, 19.5, -5.25], 'sk', rot=[-22, 0, 0], pivot=[0, 19.5, -5.5],
            art={'north': (['SSS', 'sss', 'sss', 'kNk'], P, '')}),
        zseg('ear_l', 'head', (3.0, 19.25, -2.5), (6.25, 20.75, -2.0), 2.0, 1.0, 'sk', ext=(0.5, 0)),
        zseg('eart_l', 'head', (6.25, 20.75, -2.0), (7.75, 21.75, -1.75), 1.0, 0.5, 'sk', ext=(0.25, 0)),
        zseg('horn_l', 'head', (1.75, 21.5, -2.5), (2.25, 23.5, -4.25), 1.25, 1.25, 'bn', ext=(0.5, 0)),
        # 左の腕（+X）: 細く長い。鞴を押す手
        zseg('uarm_l', 'arm_l', (4.75, 15.5, 0.5), (5.25, 10.5, 0.5), 1.75, 1.75, 'sk', ext=(0.25, 0.25)),
        zseg('farm_l', 'arm_l', (5.25, 10.5, 0.5), (5.0, 7.0, -0.5), 1.5, 1.5, 'sk', ext=(0.25, 0)),
        Box('cuff_l', 'arm_l', [4.0, 8.0, -0.75], [6.25, 9.25, 1.5], 'lt'),
        Box('hand_l', 'arm_l', [4.0, 5.5, -1.75], [6.0, 7.25, 0.5], 'sk'),
        Box('claw_l', 'arm_l', [4.0, 5.0, -2.25], [6.0, 5.75, -1.25], 'bn', art={'north': (['w.w.', 'w.w.'], P, '')}),
        # 脚（左 +X）: 短い蟹股。大きな足に白い爪
        Box('thigh_l', 'leg_l', [1.5, 4.25, -1.5], [4.25, 9.25, 1.5], 'sk', rot=[0, 0, -8], pivot=[2.8, 8.6, 0]),
        Box('shin_l', 'leg_l', [2.0, 1.0, -1.25], [4.25, 5.0, 1.25], 'sk'),
        Box('wrap_l', 'leg_l', [1.75, 2.0, -1.5], [4.5, 3.5, 1.5], 'lt'),
        Box('foot_l', 'leg_l', [1.5, 0.0, -3.5], [4.75, 1.5, 1.5], 'sk'),
        Box('toe_l', 'leg_l', [1.5, 0.0, -4.0], [4.75, 0.75, -3.5], 'bn', art={'north': (['w.w.w.', 'w.w.w.'], P, '')}),
        # 右の腕（-X）: 前へ火掻き棒を構える（左右で違う）
        zseg('uarm_r', 'arm_r', (-4.4, 15.5, 0.0), (-5.0, 11.0, -3.0), 1.75, 1.75, 'sk', ext=(0.25, 0.25)),
        zseg('farm_r', 'arm_r', (-5.0, 11.0, -3.0), (-4.75, 10.0, -6.5), 1.5, 1.5, 'sk', ext=(0.25, 0)),
        Box('cuff_r', 'arm_r', [-6.0, 9.75, -5.75], [-3.75, 11.25, -4.25], 'lt'),
        Box('hand_r', 'arm_r', [-5.75, 9.0, -8.0], [-3.75, 11.0, -6.0], 'sk'),
        zseg('poker_grip', 'arm_r', (-4.75, 10.0, -4.0), (-4.75, 9.75, -9.0), 1.0, 1.0, 'wd'),
        zseg('poker', 'arm_r', (-4.75, 9.75, -9.0), (-4.75, 9.0, -19.5), 0.75, 0.75, 'fe', ext=(0.5, 0)),
        zseg('poker_hook', 'arm_r', (-4.75, 9.0, -19.5), (-4.75, 7.25, -21.25), 0.75, 0.75, 'ht', ext=(0.25, 0)),
        zseg('poker_tip', 'arm_r', (-4.75, 9.0, -19.5), (-4.75, 9.0, -21.0), 0.75, 0.75, 'ht', ext=(0.25, 0)),
    ]
    sw = {'head': 'head', 'leg_l': 'leg_r', 'torso': 'torso'}
    out = []
    for x in b:
        out.append(x)
        # 左の腕は鏡にしない（右は火掻き棒の構えで別に作った）
        if x.name.endswith('_l') and x.bone != 'arm_l':
            out.append(mirror(x, x.name[:-2] + '_r', sw[x.bone]))
    return out


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    r = build(model(), MATS, BONES, out / 'bellows_imp_F.geo.json', out / 'bellows_imp_F.png', 2,
              'geometry.bellows_imp_lowpoly', glow_png=out / 'bellows_imp_glow.png')
    print(r)
