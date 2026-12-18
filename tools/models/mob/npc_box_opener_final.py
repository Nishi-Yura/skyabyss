# -*- coding: utf-8 -*-
"""封切り師（npc_box_opener）の箱の模型（12/02、手順 1 のラフ。組 npc01）。
  python -I tools/models/mob/npc_box_opener_final.py <出力フォルダ>
都と四つの町の鍛冶屋のそばで封の箱を開ける封蝋の匠（doc 52・35）。赤ら顔で口ひげの、腕の確かな中年。
形: 禿げた頭に灰の横髪、こめかみの革の弦で片目に掛けた真鍮の拡大鏡（左右非対称）/ 大きな口ひげ / 錆赤の胴着に生成りのシャツ、袖まくり /
膝までの生成りの前掛け、革の差し込みに道具 / 左腕で胸に抱えた樫の封の箱（真鍮の帯・赤い封蝋・紐）/ 右手に封を切る小刀。
色: 胴着は錆びた赤茶、シャツは生成り、前掛けは生成り、箱は樫と真鍮、封蝋と襟巻きは赤。光る所はない。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, build, seg  # noqa: E402
from ash_kit import check  # noqa: E402
from npc01_kit import PPU, bones, mat, pair, mir, legs, arm_up, arm_down, head  # noqa: E402

NAME = 'npc_box_opener'
MATS = {
    'sk': mat((222, 160, 128), noise=0.2),
    'hr': mat((150, 140, 132), 'hair'),
    'ct': mat((128, 58, 44), 'cloth', 0.3),
    'sh': mat((200, 188, 164), 'cloth', 0.3, lo=0.5, hi=1.22),
    'tr': mat((64, 36, 28), 'leather', 0.4),
    'lt': mat((120, 80, 48), 'leather', 0.6),
    'ap': mat((214, 200, 168), 'cloth', 0.3, lo=0.5, hi=1.18),
    'br': mat((206, 168, 86), 'metal', 0.3),
    'pn': mat((56, 46, 42), 'cloth', 0.3),
    'bt': mat((48, 34, 26), 'leather', 0.5),
    'wd': mat((130, 88, 50), 'wood', 0.4),
    'wx': mat((176, 36, 40), 'plain', 0.2),
    'ir': mat((150, 156, 166), 'metal', 0.2),
}
P = {'s': '#dea080', 'w': '#c88a6c', 'h': '#a8a098', 'b': '#8c847c', 'W': '#f4ece0', 'k': '#4a3424', 'd': '#bc8466',
     'R': '#d07a68', 'm': '#6a2a24', 'X': '#7a1418', 'x': '#c43a3c', 'O': '#ff8a80', 'G': '#202830', 'g': '#8ab0c0', 'B': '#e8c070'}

FACE = [
    'ssssssssssssssss',
    'ssssssssssssssss',
    'ssssssssssssssss',
    'sssswwwwwwwwssss',
    'ssssssssssssssss',
    'ssssssssssssssss',
    'hsbbbbssssbbbbsh',
    'hssWkssssssWkssh',
    'hssddssssssddssh',
    'sssssssddsssssss',
    'ssssssdRRdssssss',
    'sshhhhhhhhhhhhss',
    'shhhsssssssshhhs',
    'ssssssmmmmmdssss',
    'ssssssssssssssss',
    'ssssssssssssssss',
]


def body():
    tw = 4.4
    b = legs('pn', 'bt', 4.0, 'lt')
    b += [
        Box('torso', 'body', [-tw, 11.8, -2.2], [tw, 21.6, 2.2], 'ct'),
        # 胴着の前の合わせから覗くシャツと、真鍮のボタン
        Box('shirt', 'body', [-1.2, 13.0, -2.45], [1.2, 21.6, -2.15], 'sh'),
        Box('collar', 'body', [-3.4, 20.6, -2.7], [3.4, 22.2, 2.7], 'sh'),
        Box('scarf', 'body', [-1.4, 19.0, -3.0], [1.4, 21.2, -2.5], 'wx'),
        Box('belt', 'body', [-4.6, 11.4, -2.5], [4.6, 12.8, 2.5], 'tr'),
        Box('buckle', 'body', [-1.0, 11.5, -2.8], [1.0, 12.7, -2.5], 'br'),
        # 膝までの革の前掛けと、道具の差し込み（小槌の柄・封蝋の棒）
        Box('apron', 'hem', [-3.8, 4.4, -2.95], [3.8, 12.2, -2.4], 'ap'),
        Box('apron_pk', 'hem', [-2.6, 7.4, -3.25], [2.6, 10.0, -2.9], 'lt'),
        Box('tool_a', 'hem', [-1.8, 9.2, -3.2], [-1.0, 11.8, -2.6], 'wd'),
        Box('tool_b', 'hem', [1.0, 9.4, -3.2], [1.8, 11.4, -2.6], 'wx'),
        Box('back_hem', 'hem', [-4.4, 8.8, 1.6], [4.4, 12.2, 2.6], 'ct'),
    ]
    sh = next(x for x in b if x.name == 'shirt')
    sh.art['north'] = (['.' * 5] * 3 + ['..B..', '.....', '.....', '..B..', '.....', '.....', '..B..'] + ['.' * 5] * 7, P, '')
    b += pair(
        Box('pouch_l', 'body', [3.4, 9.6, -2.0], [5.0, 12.6, 1.4], 'lt'),
        # 白いシャツの袖（まくって肘に折り返し）
        arm_up(tw, 'sh', 3.0),
        Box('roll_l', 'armL', [tw - 0.2, 15.0, -1.75], [tw + 3.2, 16.6, 1.75], 'sh'),
        Box('vestsh_l', 'armL', [tw - 0.1, 19.4, -1.7], [tw + 1.0, 21.8, 1.7], 'ct'),
    )
    # 左腕は前へ曲げて箱を胸に抱える（肘 (5,16,-1) → 手首 (3,15,-5.4)）
    b += [seg('fore_l', 'foreL', (5.9, 16.4, -0.2), (3.4, 15.2, -5.4), 2.6, 2.6, 'sk'),
          seg('hand_l', 'foreL', (3.6, 15.3, -5.0), (2.2, 15.0, -7.4), 2.2, 2.6, 'sk')]
    b += [mir(x) for x in arm_down(tw, 'sk', 3.0, 'sk')]
    # 右手の封を切る小刀（受け口 prop_r）
    b += [Box('knife_grip', 'prop_r', [-6.4, 10.2, -2.4], [-5.4, 11.4, 0.6], 'wd'),
          Box('knife_guard', 'prop_r', [-6.6, 10.0, -2.8], [-5.2, 11.6, -2.3], 'br'),
          Box('knife_blade', 'prop_r', [-6.2, 10.3, -6.2], [-5.6, 11.3, -2.7], 'ir')]
    # 胸に抱えた樫の封の箱（受け口 prop_l）
    box = Box('sbox', 'prop_l', [-3.0, 15.6, -8.0], [3.6, 19.8, -3.0], 'wd')
    lid = Box('slid', 'prop_l', [-3.2, 19.6, -8.2], [3.8, 20.8, -2.8], 'tr')
    seal = Box('seal', 'prop_l', [-0.4, 16.2, -8.45], [1.4, 18.6, -7.95], 'wx')
    seal.art['north'] = (['.XXX', 'XxOx', 'xOxX', 'XxxX', '.XX.'], P, '')
    b += [box, lid, seal,
          Box('ribbon', 'prop_l', [0.1, 20.6, -8.3], [0.9, 21.1, -2.9], 'wx'),
          Box('ribbon_f', 'prop_l', [0.1, 18.4, -8.35], [0.9, 20.8, -8.05], 'wx')]
    for i, x in enumerate((-2.2, 2.6)):
        b.append(Box(f'band{i}', 'prop_l', [x - 0.4, 15.4, -8.25], [x + 0.4, 21.0, -2.75], 'br'))
    return b


def head_parts():
    b = [head('sk', FACE, P)]
    b += [
        Box('hair_back', 'hairB', [-4.3, 22.8, 3.8], [4.3, 27.4, 4.45], 'hr'),
        # 片目に真鍮の拡大鏡（左の目の前へ突き出す筒）
        Box('loupe', 'head', [0.8, 24.4, -6.4], [3.4, 27.0, -4.0], 'br'),
        Box('loupe_arm', 'head', [3.2, 25.4, -4.6], [4.6, 26.0, -1.2], 'tr'),
    ]
    lp = b[-2]
    lp.art['north'] = (['BBBBB', 'BGggB', 'BGGgB', 'BGGGB', 'BBBBB'], P, '')
    b += pair(
        Box('hside_l', 'head', [3.8, 23.6, -1.8], [4.45, 27.0, 4.4], 'hr'),
        Box('ear_l', 'head', [3.9, 24.2, -0.8], [4.8, 26.0, 0.8], 'sk'),
    )
    return b


def model():
    return body() + head_parts()


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    boxes = model()
    check(boxes, MATS)
    r = build(boxes, MATS, bones(NAME), out / f'{NAME}_F.geo.json', out / f'{NAME}_F.png', PPU,
              f'geometry.{NAME}_lowpoly', glow_png=out / f'{NAME}_glow.png')
    print(r)
