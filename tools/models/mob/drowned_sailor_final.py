# -*- coding: utf-8 -*-
"""沈み船の水夫（drowned_sailor）の箱の模型（12/02、手順 1 の設計ファイル）。
  python -I tools/models/mob/drowned_sailor_final.py <出力フォルダ>
潮の洞・沈んだ神殿の道中の敵。5〜10 離れて銛を投げ、当たると引き寄せる（doc 55）。前は -Z、1 単位 = 1 画素。骨は今の geo のまま。
形: 太い樽の胴に油布の長い外套（立てた襟・前の留め具）・つばの広い雨帽子（後ろのつばは首へ垂れる）・顔の下半分を覆う海藻の髭・
左肩から右の腰へ掛けた綱・右手に前へ構えた銛（返しのある鉄の穂、柄の尻に綱）・左手に提げた船の角灯・長靴。細身で珊瑚の冠の珊瑚憑きとは影で別に見える。
色: 外套と帽子は色あせた油布の黄土 / ズボンは紺 / 肌は水死の青白い緑 / 髭は暗い海藻 / 綱は麻 / 銛は錆びた鉄と流木 / 角灯は真鍮。
光る所は角灯の中の灯（沈んだ船でまだ燃えている青緑の火）だけ。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror, build  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/drowned_sailor_lowpoly.geo.json'

MATS = {
    'oc': {'ramp': ['#3a3318', '#4a4120', '#5b5029', '#6c5f32', '#7d6e3b', '#8e7e46', '#9e8d52', '#ad9c5f'], 'pat': 'plain', 'noise': 0.2},  # 12/02 手順 2: まだらをやめゆるい陰だけ
    'tr': {'ramp': ['#12161f', '#181d28', '#1e2431', '#252c3a', '#2c3444', '#343d4e', '#3c4658', '#454f62'], 'pat': 'cloth', 'noise': 0.3},
    'bt': {'ramp': ['#120e0b', '#18130f', '#1f1813', '#261e17', '#2d241b', '#352a20', '#3d3125', '#45382a'], 'pat': 'leather', 'noise': 0.4},
    'sk': {'ramp': ['#2e3d3a', '#384a46', '#435752', '#4f645e', '#5b716a', '#687e76', '#768b82', '#84988e'], 'pat': 'plain', 'noise': 0.4},
    'kp': {'ramp': ['#121a10', '#182315', '#1f2c1a', '#26351f', '#2e3f25', '#36482b', '#3f5231', '#485c37'], 'pat': 'hair', 'noise': 0.6},
    'rp': {'ramp': ['#4a3e28', '#584a30', '#665639', '#746242', '#826f4b', '#907c55', '#9e8960', '#ab966b'], 'pat': 'plain', 'noise': 0.3},
    'ir': {'ramp': ['#1a1714', '#24201b', '#2e2922', '#38322a', '#433b32', '#4e453a', '#5a4f43', '#665a4c'], 'pat': 'metal', 'noise': 0.4},
    'wd': {'ramp': ['#2e261e', '#392f25', '#44382c', '#4f4234', '#5a4c3c', '#665644', '#72614d', '#7e6b56'], 'pat': 'wood', 'noise': 0.4},
    'br': {'ramp': ['#3a2c12', '#4a3917', '#5a461d', '#6b5424', '#7c622b', '#8d7134', '#9d7f3e', '#ac8d49'], 'pat': 'metal', 'noise': 0.4},
    'lg': {'ramp': ['#2f8f7c', '#3aa08b', '#47b19a', '#56c1a9', '#68d0b7', '#7edec5', '#98ead3', '#b8f5e3'], 'pat': 'plain', 'noise': 0.3, 'glow': True},
    'cl': {'ramp': ['#000000'] * 8, 'pat': 'clear'},
}

P = {
    'k': '#0b0d0c', 'd': '#2e3d3a', 's': '#5b716a', 'S': '#84988e', 'W': '#d9dccf', 'w': '#aeb6aa',
    'o': '#5b5029', 'O': '#ad9c5f', 'q': '#3a3318', 'Q': '#c4b277',
    'g': '#1f2c1a', 'G': '#3f5231', 'H': '#5a6e3e',
    'r': '#665639', 'R': '#ab966b', 'i': '#2e2922', 'I': '#7a6d5e', 'u': '#6a3a22', 'U': '#8a4a26',
    'b': '#5a461d', 'B': '#c9a457', 'l': '#56c1a9', 'L': '#d8fff2',
    'n': '#1e2431', 'N': '#3c4658', 't': '#261e17', 'T': '#4a3c2c', 'x': '#c8c4b0',
}

# 外套の前（12 x 11）: 前の合わせと木の留め具、腰の皺、左の腰に藤壺の塊（散らさない。12/02 手順 2）
COAT_N = [
    'OOOOOOOOOOOO',
    'ooooqOOqoooo',
    'oooooqqooooo',
    'oooooqxqoooo',
    'oooooqqooooo',
    'ooooqqxqoooo',
    'ooooqqqqoooo',
    'oooooqxqooxo',
    'ooooqqqqowwo',
    'oqooqqqqoxwo',
    'qoqqqqqqqqoq',
]
# 外套の背（12 x 11）: 背の縫い目と裾の破れ
COAT_S = [
    'OOOOOOOOOOOO',
    'oooooqoooooo',
    'oooooqoooooo',
    'oooooqoooooo',
    'oooooqoooooo',
    'oooooqoooooo',
    'oooooqoooooo',
    'oooooqoooooo',
    'ooqooqoooooo',
    'oooooqooqooo',
    'qoqqqqqqqoqq',
]
# 顔（7 x 6）: つばの影・濁った白目（2 画素）・こけた頬。下は髭に隠れる
FACE_N = [
    'ddddddd',
    'sWWsWWs',
    'sddsdds',
    'sssssss',
    'ssdddss',
    'sssssss',
]
# 海藻の髭の房（透ける板 7 x 5）
BEARD = ['gGgGGgG', 'gGgGGgG', 'g.gGG.G', 'g..G..G', '...G...']
# 帽子の後ろの垂れ（11 x 5、上は東西の面）
FLAP = ['OOOOOOOOOOO', 'ooooooooooo', 'ooooooooooo',  # 12/02 Blockbench: 2 つの暗い点が後ろの顔に見えたので消した
        'ooooooooooo', 'qqqqqqqqqqq']
# 銛の穂（透ける板 7 x 6、東西の面。左が前）: 上下の返しと尖り
HEAD_SIDE = [
    '..I....',
    '.IiI...',
    'IIIIIIi',
    'iIIIIIi',
    '.iIi...',
    '..i....',
]
# 角灯の硝子（4 x 5）: 枠の棒と中の火
PANE = ['bBBb', 'bLlb', 'BlLB', 'bllb', 'bBBb']


def sailor():
    b = [
        # ---- 脚（左。右は鏡）: 紺のズボンと折り返しの長靴
        Box('trouser_l', 'leg_l', [1.4, 4.0, -1.9], [5.2, 13.6, 1.9], 'tr',
            art={'north': (['NNNN', 'nnnn', 'nnnn', 'nNnn', 'nnnn', 'nnnn', 'nnnn', 'nnnN', 'nnnn', 'nnnn'], P, '')}),
        Box('boot_l', 'leg_l', [1.2, 0.0, -2.8], [5.4, 4.2, 2.1], 'bt'),
        Box('cuff_l', 'leg_l', [1.0, 3.6, -2.4], [5.6, 5.0, 2.3], 'bt', art={f: (['TTTTT', 'ttttt'], P, '') for f in ('north', 'south', 'east', 'west')}),
        # ---- 腰（骨 body）: 外套の裾（前は割れて脚が出る）
        Box('skirt_b', 'body', [-6.0, 9.4, 0.4], [6.0, 15.0, 3.8], 'oc',
            art={'south': (['oooooqoooooo', 'oooooqoooooo', 'ooooqqqooooo', 'oooooqoooooo', 'ooqooqooqooo', 'q.qq.qq.qq.q'], P, '')}),
        Box('skirt_l', 'body', [1.2, 9.6, -3.8], [6.0, 15.0, 0.4], 'oc',
            art={'north': (['ooooo', 'ooooo', 'ooqoo', 'ooooo', 'ooooo', 'qq.qq'], P, '')}),
        Box('skirt_r', 'body', [-6.0, 9.6, -3.8], [-1.2, 15.0, 0.4], 'oc',
            art={'north': (['ooooo', 'ooooo', 'ooqoo', 'ooooo', 'ooooo', 'qq.qq'], P, '')}),
        # ---- 胴（骨 torso）: 樽の外套・帯・立てた襟・肩から掛けた綱
        Box('coat', 'torso', [-6.2, 14.2, -3.6], [6.2, 25.2, 3.4], 'oc',
            art={'north': (COAT_N, P, ''), 'south': (COAT_S, P, '')}),
        Box('belt', 'torso', [-6.5, 14.6, -3.9], [6.5, 16.0, 3.7], 'bt',
            art={'north': (['TTTTTBBTTTTTT', 'ttttbttbttttt'], P, '')}),
        Box('collar', 'torso', [-4.6, 24.2, -3.2], [4.6, 27.0, 2.8], 'oc',
            art={'north': (['OOOOOOOOO', 'ooqoooqoo', 'oooqkqooo'], P, ''), 'up': (['OOOOOOOOO', 'okkkkkkko', 'okkkkkkko', 'okkkkkkko', 'okkkkkkko', 'OOOOOOOOO'], P, '')}),
        Box('rope_f', 'torso', [-0.9, 12.6, -4.2], [0.9, 28.4, -3.5], 'rp', rot=[0, 0, -36], pivot=[0, 20.4, -3.85],
            art={'north': (['Rr'] * 16, P, '')}),
        Box('rope_b', 'torso', [-0.9, 12.6, 3.3], [0.9, 28.4, 4.0], 'rp', rot=[0, 0, -36], pivot=[0, 20.4, 3.65],
            art={'south': (['rR'] * 16, P, '')}),
        Box('coil', 'torso', [-7.6, 12.0, -2.6], [-5.8, 17.6, 2.6], 'rp',
            art={f: (['RRRRRR', 'rrrrrr', 'RRRRRR', 'rrrrrr', 'RRRRRR', 'rrrrrr'], P, '') for f in ('east', 'west')}),
        Box('barn_back', 'torso', [2.6, 19.0, 3.4], [4.6, 20.6, 3.9], 'sk', art={'south': (['xw', 'wx'], P, '')}),  # 12/02 Blockbench: 黒の点が目に見えたので明るく
        # ---- 頭: 顔・海藻の髭・雨帽子（広いつば・後ろの垂れ）
        Box('face', 'head', [-3.4, 26.0, -3.8], [3.4, 32.0, 2.6], 'sk',
            art={'north': (FACE_N, P, ''), 'east': (['ssssss', 'ssssds', 'sssdds', 'ssssss', 'ssssss', 'ssssss'], P, ''),
                 'west': (['ssssss', 'sdssss', 'sddsss', 'ssssss', 'ssssss', 'ssssss'], P, '')}),
        Box('beard', 'head', [-3.6, 25.0, -4.4], [3.6, 27.6, -2.4], 'kp',
            art={'north': (['HGgHGgH', 'GgGGgGG', 'gGgGGgG'], P, ''), 'up': (['HGgHGgH', 'GgGGgGG'], P, ''), 'east': (['GG', 'gG'], P, ''), 'west': (['GG', 'Gg'], P, '')}),
        Box('beard_tuft', 'head', [-3.2, 21.6, -4.45], [3.2, 25.2, -4.45], 'cl', rim=False,
            art={'north': (BEARD, P, ''), 'south': ([ln[::-1] for ln in BEARD], P, '')}),
        Box('nose', 'head', [-0.6, 27.4, -4.5], [0.6, 29.0, -3.6], 'sk', art={'north': (['S', 'd'], P, '')}),
        Box('hat_crown', 'head', [-3.9, 31.6, -3.6], [3.9, 34.2, 3.0], 'oc',
            art={f: (['OOOOOOOO', 'oooooooo', 'qqqqqqqq'], P, '') for f in ('north', 'south')}),
        Box('hat_top', 'head', [-3.2, 34.0, -3.0], [3.2, 35.0, 2.4], 'oc', art={'up': (['OOOOOO', 'oooooo', 'ooqooo', 'oooooo', 'oooooo', 'OOOOOO'], P, '')}),
        Box('hat_brim', 'head', [-6.0, 31.0, -6.4], [6.0, 31.8, 4.4], 'oc', rot=[-3, 0, 0], pivot=[0, 31.4, 0],
            art={'up': (['OOOOOOOOOOOO'] + ['oooooooooooo'] * 9 + ['OOOOOOOOOOOO'], P, ''),
                 'down': (['qqqqqqqqqqqq'] * 11, P, '')}),
        Box('hat_flap', 'head', [-5.4, 26.4, 3.6], [5.4, 31.4, 4.4], 'oc', rot=[-22, 0, 0], pivot=[0, 31.2, 4.0],
            art={'south': (FLAP, P, ''), 'north': (['qqqqqqqqqqq'] * 5, P, '')}),
        Box('hat_tie_l', 'head', [3.4, 26.4, -1.2], [3.8, 31.2, -0.6], 'rp'),
        Box('hat_tie_r', 'head', [-3.8, 26.4, -1.2], [-3.4, 31.2, -0.6], 'rp'),
        # ---- 右腕: 肩・上腕・前へ出した前腕と拳、銛（前へ水平）
        Box('shoulder_r', 'arm_r', [-9.0, 22.6, -2.4], [-5.0, 25.4, 2.4], 'oc', art={'up': (['OOOO', 'oooo', 'oooo', 'oooo', 'OOOO'], P, '')}),
        Box('uparm_r', 'arm_r', [-8.6, 17.4, -1.9], [-5.4, 23.0, 1.9], 'oc'),
        Box('forearm_r', 'arm_r', [-8.4, 17.0, -9.0], [-5.6, 20.4, -1.0], 'oc',
            art={'up': (['qqq', 'ooo', 'ooo', 'ooo', 'ooo', 'ooo', 'ooo', 'OOO'], P, '')}),
        Box('fist_r', 'arm_r', [-8.6, 16.8, -11.2], [-5.4, 20.6, -8.8], 'sk',
            art={'north': (['sSs', 'dsd', 'sds', 'ddd'], P, ''), 'west': (['Ss', 'ds', 'sd', 'dd'], P, '')}),
        Box('shaft', 'arm_r', [-7.5, 18.2, -24.6], [-6.5, 19.2, 6.4], 'wd',
            art={f: (['rRrR' + 'n' * 27], P, '') for f in ('up', 'down')}),
        Box('socket', 'arm_r', [-7.8, 17.9, -27.2], [-6.2, 19.5, -24.4], 'ir',
            art={f: (['Iiu'], P, '') for f in ('up', 'down', 'east', 'west')}),
        Box('head_v', 'arm_r', [-7.0, 15.8, -33.4], [-7.0, 21.8, -26.4], 'cl', rim=False,
            art={'west': (HEAD_SIDE, P, ''), 'east': ([ln[::-1] for ln in HEAD_SIDE], P, '')}),
        Box('head_h', 'arm_r', [-10.0, 18.7, -33.4], [-4.0, 18.7, -26.4], 'cl', rim=False,
            art={'up': (['..I..', '.III.', 'iIIIi', '.IIi.', '..I..', '..I..', '..i..'], P, ''),
                 'down': (['..I..', '.III.', 'iIIIi', '.IIi.', '..I..', '..I..', '..i..'], P, '')}),
        Box('butt_knot', 'arm_r', [-7.9, 17.8, 4.4], [-6.1, 19.6, 6.0], 'rp', art={f: (['Rr', 'rR'], P, '') for f in ('north', 'south', 'east', 'west', 'up')}),
        Box('butt_rope', 'arm_r', [-7.4, 13.0, 5.0], [-6.6, 18.0, 5.8], 'rp', rot=[0, 0, 18], pivot=[-7.0, 18.0, 5.4]),
        # ---- 左腕: 肩・上腕・少し前へ出した前腕と手、提げた角灯
        Box('shoulder_l', 'arm_l', [5.0, 22.6, -2.4], [9.0, 25.4, 2.4], 'oc', art={'up': (['OOOO', 'oooo', 'oooo', 'oooo', 'OOOO'], P, '')}),
        Box('uparm_l', 'arm_l', [5.4, 17.6, -1.9], [8.6, 23.0, 1.9], 'oc'),
        Box('forearm_l', 'arm_l', [5.5, 12.6, -1.5], [8.5, 18.6, 1.5], 'oc', rot=[-40, 0, 0], pivot=[7.0, 18.2, 0],
            art={f: (['ooo', 'ooo', 'ooo', 'ooo', 'qqq', 'OOO'], P, '') for f in ('north', 'south', 'east', 'west')}),
        Box('hand_l', 'arm_l', [5.4, 10.2, -1.5], [8.6, 12.8, 1.5], 'sk', rot=[-40, 0, 0], pivot=[7.0, 18.2, 0]),
        Box('lamp_ring', 'arm_l', [6.6, 10.0, -5.0], [7.4, 12.6, -4.2], 'br'),
        Box('lamp_cap', 'arm_l', [4.9, 9.4, -6.6], [9.1, 10.6, -2.4], 'br', art={'up': (['BBBB', 'bkkb', 'bkkb', 'BBBB'], P, '')}),
        Box('lamp_glass', 'arm_l', [5.4, 4.6, -6.1], [8.6, 9.6, -2.9], 'lg',
            art={f: (PANE, P, 'lL') for f in ('north', 'south', 'east', 'west')}),
        Box('lamp_base', 'arm_l', [4.9, 3.6, -6.6], [9.1, 4.8, -2.4], 'br'),
    ]
    by = {x.name: x for x in b}
    for src, (nm, bone) in {'trouser_l': ('trouser_r', 'leg_r'), 'boot_l': ('boot_r', 'leg_r'), 'cuff_l': ('cuff_r', 'leg_r')}.items():
        b.append(mirror(by[src], nm, bone))
    return b


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    r = build(sailor(), MATS, BONES, out / 'drowned_sailor_F.geo.json', out / 'drowned_sailor_F.png', 1,
              'geometry.drowned_sailor_lowpoly', glow_png=out / 'drowned_sailor_glow.png')
    print(r)
