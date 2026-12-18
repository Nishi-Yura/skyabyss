# -*- coding: utf-8 -*-
"""語り部（storyteller）の箱の模型（12/02、手順 1 のラフ。組 other05）。
  python -I tools/models/mob/storyteller_final.py <出力フォルダ>
鐘の宿りに残る最後の鐘守の老婆（NPC。doc 01・07。ユーザーが NPC の手本にした今のメッシュの形をそのまま箱へ移す。作り替えない）。
root が Y 180° 回っているので geo の前は +Z。骨は今の geo のまま。小柄（頭巾の先まで約 31 単位）。
形: 先が後ろ上へ尖る高い青い頭巾 / 青い襟巻き / 白い髪の房が頭巾の口から両脇に垂れる / 灰茶の長衣は裾が広がる /
両手を前で組む / 腰に黄土の紐の帯、左前に結び目の垂れ / 足は長衣の下から靴先だけ。
色: 頭巾と襟巻きは藍の青 / 長衣は暖かい灰 / 紐は黄土 / 肌は日焼けの肌色 / 髪と眉は白。光る所は目（今の模型と顔の絵と同じ淡い水色）。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror, build, seg  # noqa: E402
from ash_kit import draw, check, rod_x  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/storyteller_lowpoly.geo.json'
PPU = 2


def mir(b, name, bone):
    """mobkit.mirror は east/west の絵の前後を返さないので、ここで返す"""
    m = mirror(b, name, bone)
    for f in ('east', 'west'):
        if f in m.art:
            lines, pal, gl = m.art[f]
            m.art[f] = ([ln[::-1] for ln in lines], pal, gl)
    return m


MATS = {
    'hd': {'ramp': ['#16224a', '#1c2c5e', '#233872', '#2b4586', '#345398', '#3f62aa', '#4b72ba', '#5a83c8'], 'pat': 'cloth', 'noise': 0.3},
    'rb': {'ramp': ['#2e2a26', '#3a3530', '#46413a', '#534d45', '#605950', '#6d665c', '#7b7368', '#898175'], 'pat': 'cloth', 'noise': 0.3},
    'sw': {'ramp': ['#3c3832', '#4a453e', '#58524a', '#665f56', '#746c62', '#827a6f', '#90887c', '#9e968a'], 'pat': 'cloth', 'noise': 0.3},
    'cd': {'ramp': ['#4a3210', '#5e4016', '#744f1c', '#8a5f24', '#a0702e', '#b4823a', '#c69448', '#d6a85a'], 'pat': 'plain', 'noise': 0.4},
    'sk': {'ramp': ['#6e4632', '#82553e', '#96654a', '#a87657', '#b98764', '#c89873', '#d6a983', '#e2b995'], 'pat': 'plain', 'noise': 0.2},
    'hr': {'ramp': ['#8c8c90', '#a0a0a4', '#b2b2b6', '#c2c2c6', '#d0d0d4', '#dcdce0', '#e8e8ec', '#f4f4f6'], 'pat': 'hair', 'noise': 0.3},
    'bt': {'ramp': ['#1e140c', '#281b10', '#332215', '#3e2a1a', '#4a3220', '#563b26', '#62452d', '#6e4f35'], 'pat': 'leather', 'noise': 0.5},
}

P = {
    'h': '#e8e8ec', 'W': '#f4f4f6', 's': '#c89873', 'd': '#96654a', 'n': '#a87657', 'm': '#6e4632',
    'e': '#96e0f0', 'E': '#defcff', 'k': '#1c2c5e', 'K': '#5a83c8', 'c': '#a0702e', 'C': '#d6a85a', 'r': '#46413a', 'R': '#7b7368',
}

FACE = [
    'hhhhhhhhhhhh',
    'hhhhssssshhh',
    'hhssssssssh h'.replace(' ', '')[:12],
    'hssssssssssh',
    'hsWWssssWWsh',
    'hsEessssEesh',
    'hssssssssssh',
    'hsdsssssssdh',
    'hssssnnssssh',
    'hssssssssssh',
    'hssdmmmmdssh',
    'hssssssssssh',
    'ssssssssssss',
    'ssdssssssdss',
]


def head():
    face = Box('face', 'head', [-3.0, 16.6, -1.6], [3.0, 23.6, 4.8], 'sk')
    face.art['south'] = (FACE, P, 'eE')
    b = [face]
    # 白い髪の房（頭巾の口の両脇）と後ろ髪
    lock = Box('lock_l', 'hair', [2.4, 15.4, 3.0], [3.6, 22.4, 5.0], 'hr')
    b += [lock, mir(lock, 'lock_r', 'hair')]
    # 頭巾: 後ろ・両脇・上の殻と、口の明るい縁
    b += [
        Box('hood_back', 'hair2', [-3.9, 16.0, -3.6], [3.9, 25.0, -1.4], 'hd'),
        Box('hood_top', 'hair2', [-3.9, 23.4, -1.6], [3.9, 25.0, 5.4], 'hd'),
    ]
    side = Box('hood_side_l', 'hair2', [3.0, 16.0, -1.6], [3.9, 23.6, 5.4], 'hd')
    rim = Box('hood_rim_l', 'hair2', [2.6, 15.6, 5.0], [4.1, 23.6, 5.9], 'hd')
    b += [side, mir(side, 'hood_side_r', 'hair2'), rim, mir(rim, 'hood_rim_r', 'hair2'),
          Box('hood_rim_top', 'hair2', [-4.1, 23.2, 5.0], [4.1, 25.2, 5.9], 'hd')]
    # 高く尖る先（後ろ上へ反る）
    b += [
        Box('hood_tip0', 'hair2', [-3.2, 24.4, -3.0], [3.2, 27.6, 3.6], 'hd', rot=[12, 0, 0], pivot=[0, 25, 0]),
        Box('hood_tip1', 'hair2', [-2.3, 27.0, -2.6], [2.3, 30.0, 2.2], 'hd', rot=[26, 0, 0], pivot=[0, 26, 0]),
        Box('hood_tip2', 'hair2', [-1.3, 29.4, -1.8], [1.3, 32.2, 0.8], 'hd', rot=[42, 0, 0], pivot=[0, 26, 0]),
    ]
    return b


def body():
    b = [
        Box('robe_up', 'body', [-3.6, 7.6, -2.4], [3.6, 14.0, 2.8], 'rb'),
        Box('robe_mid', 'body', [-4.2, 4.0, -2.9], [4.2, 8.2, 3.3], 'rb'),
        Box('robe_lo', 'body', [-4.8, 1.0, -3.4], [4.8, 4.4, 3.8], 'rb'),
        Box('belt', 'body', [-3.8, 9.0, -2.6], [3.8, 10.2, 3.0], 'cd'),
    ]
    # 長衣の前の合わせ（縦の暗い線）と裾の明るい縁
    b[2].art['south'] = ([('R' if y >= 5 else '.') * 19 if False else ''.join('R' if y >= 5 else ('r' if x == 9 else '.') for x in range(19)) for y in range(7)], P, '')
    b[1].art['south'] = ([''.join('r' if x == 8 else '.' for x in range(17)) for _ in range(8)], P, '')
    # 襟巻き（shawl）: 肩を覆う青い短い肩掛けと、前に垂れる端
    b += [
        Box('shawl', 'shawl', [-4.8, 12.4, -3.0], [4.8, 16.4, 3.4], 'sw'),
        Box('shawl_flap', 'shawl', [-2.6, 13.2, 3.2], [1.0, 15.6, 4.6], 'hd'),
        Box('shawl_neck', 'shawl', [-3.8, 15.2, -2.6], [3.8, 18.0, 4.4], 'hd'),
    ]
    # 結び目と垂れる紐（cord）
    b += [
        Box('knot', 'cord', [1.4, 9.0, 2.8], [3.0, 10.8, 3.8], 'cd'),
        rod_x('cord_a', 'cord', (1.8, 4.6, 3.4), (1.8, 9.4, 3.4), 0.8, 0.8, 'cd'),
        rod_x('cord_b', 'cord', (2.6, 5.6, 3.6), (2.6, 9.4, 3.4), 0.8, 0.8, 'cd'),
        Box('tassel_a', 'cord', [1.2, 3.8, 2.8], [2.4, 5.0, 4.0], 'cd'),
    ]
    # 手を前で組む: 袖と手
    sl = Box('sleeve_l', 'armL', [3.4, 11.0, -1.4], [5.6, 16.2, 2.2], 'sw')
    cuff = Box('cuff_l', 'armL', [0.8, 10.0, 0.6], [5.0, 12.6, 4.8], 'sw')
    hand = Box('hand_l', 'armL', [-0.2, 10.4, 3.8], [1.8, 12.0, 5.4], 'sk')
    b += [sl, mir(sl, 'sleeve_r', 'armR'), cuff, mir(cuff, 'cuff_r', 'armR'), hand]
    hr = mir(hand, 'hand_r', 'armR')
    hr.frm[1] += 0.4
    hr.to[1] += 0.4
    hr.frm[2] += 0.3
    hr.to[2] += 0.3
    b.append(hr)
    # 靴先
    ft = Box('foot_l', 'legL', [0.4, 0.0, -1.0], [2.8, 1.6, 4.4], 'bt')
    b += [ft, mir(ft, 'foot_r', 'legR')]
    return b


def model():
    return head() + body()


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    boxes = model()
    check(boxes, MATS)
    r = build(boxes, MATS, BONES, out / 'storyteller_F.geo.json', out / 'storyteller_F.png', PPU,
              'geometry.storyteller_lowpoly', glow_png=out / 'storyteller_glow.png')
    print(r)
