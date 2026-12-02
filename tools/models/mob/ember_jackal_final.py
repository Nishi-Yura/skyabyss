# -*- coding: utf-8 -*-
"""熾の山犬（ember_jackal）の箱の模型（12/02、手順 1 のラフ。組 ember04）。
  python -I tools/models/mob/ember_jackal_final.py <出力フォルダ>
灰の荒野の群れの獣（doc 44・EmberJackal.java）。3〜4 頭で出て、一頭が座って吠えると仲間が人の背中側へ回り込んで噛む。
前は -Z、左は +X（leg_fl・ear_l が +X）。骨は今の geo のまま。
形: 痩せた山犬。肩が高く腰が低い前のめり・細くくびれた腹・首の後ろから背の中ほどまで逆立つ毛の板・大きく立った耳・
細長い鼻面と白い歯の唇の線・前脚は手先を前へ、後ろ脚は飛節を後ろへ。垂れた房の尾。
色: 毛は灰（背の鞍は炭色、腹と胸は淡い灰白）/ 背の毛の割れ目に鈍い熾の赤（光らない）/ 歯・爪は骨の白 /
光る所は尾の先の房（熾の橙と芯の黄）だけ。
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror, build  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/ember_jackal_lowpoly.geo.json'

MATS = {
    'fu': {'ramp': ['#2e2c2a', '#3a3735', '#474340', '#55504c', '#635d58', '#726b65', '#817a73', '#908880'], 'pat': 'plain', 'noise': 0.3},
    'sd': {'ramp': ['#141312', '#1b1918', '#22201e', '#2a2725', '#322e2c', '#3b3734', '#45403c', '#4f4945'], 'pat': 'plain', 'noise': 0.3},
    'pl': {'ramp': ['#6a655e', '#78736b', '#868078', '#948e85', '#a29b92', '#b0a99f', '#beb7ac', '#ccc5b9'], 'pat': 'plain', 'noise': 0.3},
    'bn': {'ramp': ['#6e6450', '#837861', '#988d74', '#aca288', '#bfb69c', '#d0c8b0', '#dfd8c3', '#ece7d5'], 'pat': 'plain', 'noise': 0.2},
    'mo': {'ramp': ['#1c0808', '#260b0b', '#300e0e', '#3a1212', '#451616', '#501a1a', '#5b1f1e', '#662422'], 'pat': 'plain', 'noise': 0.2},
    'em': {'ramp': ['#b8401a', '#cc4e1c', '#de5e1e', '#ee7022', '#f8862a', '#ff9e36', '#ffb848', '#ffd060'], 'pat': 'plain', 'noise': 0.3, 'glow': True},
    'cl': {'ramp': ['#000000'] * 8, 'pat': 'clear'},
}

P = {
    'd': '#22201e', 'D': '#141312', 'i': '#3e3936', 's': '#55504c', 'S': '#726b65', 'b': '#a29b92', 'B': '#beb7ac',
    'r': '#5a1c12', 'o': '#a83a18', 'O': '#d2581e',
    'w': '#ece7d5', 'W': '#bfb69c', 'k': '#0c0a0a', 'e': '#c86a1a', 'E': '#ffb040',
    'g': '#f08a2a', 'G': '#ffd060',
}


def zseg(name, bone, a, b, h, w, mat, ext=(0.0, 0.0), **kw):
    """a から b へ伸びる角材。Z に長い箱を X と Y だけで回す（断面が転がらない）。ext = 両端の伸ばし（親へ沈める分）"""
    dx, dy, dz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
    ln = math.sqrt(dx * dx + dy * dy + dz * dz)
    rx = math.degrees(math.asin(dy / ln))
    ry = math.degrees(math.atan2(dx, dz))
    return Box(name, bone, [a[0] - w / 2, a[1] - h / 2, a[2] - ext[0]], [a[0] + w / 2, a[1] + h / 2, a[2] + ln + ext[1]], mat,
               rot=[round(rx, 3), round(ry, 3), 0], pivot=list(a), **kw)


def fur(w, h, sad, bel, marks=()):
    """脇の毛の絵（w x h 画素、前が左）: 上 sad 行は炭色の鞍、下 bel 行は淡い腹。marks = [(x, y, 字)]"""
    rows = []
    for y in range(h):
        if y < sad:
            c = 'd'
        elif y >= h - bel:
            c = 'b'
        else:
            c = 's'
        rows.append([c] * w)
    # 鞍と灰の境はぎざぎざ（毛先）
    for x in range(w):
        if sad and sad < h and x % 3 == 1:
            rows[sad][x] = 'd'
        if bel and h - bel - 1 >= 0 and x % 3 == 0:
            rows[h - bel - 1][x] = 'b'
    for x, y, ch in marks:
        if 0 <= x < w and 0 <= y < h:
            rows[y][x] = ch
    return [''.join(r) for r in rows]


def rev(lines):
    return [ln[::-1] for ln in lines]


# 背の毛の割れ目（鈍い熾）: 鞍に斜めの裂け目
CRACK = [(2, 0, 'r'), (3, 1, 'o'), (4, 1, 'o'), (5, 2, 'O'), (6, 2, 'o'), (7, 3, 'r')]
# 逆立つ毛の板（東の面、前が右）
HACKLE = [
    '......d.....d.....',
    '...d..dd...dd..d..',
    '..dd.ddd..ddd.dd..',
    '.ddddddddddddddd..',
    'dddddddddddddddddd',
]
# 尾の先の房（光る）
TUFT = [
    '..gG..',
    '.gGGg.',
    'gGGGGg',
    '.gGGg.',
]


def model():
    chest_s = fur(12, 14, 4, 4, CRACK)
    waist_s = fur(12, 8, 3, 2, [(3, 0, 'r'), (4, 1, 'o'), (5, 1, 'o'), (6, 2, 'r')])
    hip_s = fur(8, 8, 3, 2, [(2, 0, 'r'), (3, 1, 'o'), (6, 1, 'r')])
    b = [
        # 胴（骨 body）: 胸は高く、腹はくびれ、腰は低い
        Box('chest', 'body', [-2.5, 7.5, -7.0], [2.5, 14.5, -1.0], 'fu',
            art={'west': (chest_s, P, ''), 'east': (rev(chest_s), P, ''),
                 'up': (['dddddddddd'] * 3 + ['ddrooddddd', 'dddddoordd'] + ['dddddddddd'] * 7, P, ''),
                 'north': (['ssssssssss'] * 2 + ['sbsbbbbsbs'] + ['bbbbbbbbbb'] * 10, P, '')}),
        Box('waist', 'body', [-2.0, 9.0, -1.5], [2.0, 13.0, 4.5], 'fu', rot=[-4, 0, 0], pivot=[0, 11, 4.5],
            art={'west': (waist_s, P, ''), 'east': (rev(waist_s), P, ''), 'up': (['dddddddd'] * 12, P, '')}),
        Box('hips', 'body', [-2.25, 8.0, 3.5], [2.25, 12.0, 7.5], 'fu',
            art={'west': (hip_s, P, ''), 'east': (rev(hip_s), P, ''), 'up': (['ddddddddd'] * 8, P, ''),
                 'south': (['ddddddddd', 'dsssssssd'] + ['sssssssss'] * 6, P, '')}),
        Box('hackle', 'body', [0, 13.5, -8.0], [0, 16.0, 1.0], 'cl', rim=False,
            art={'east': (HACKLE, P, ''), 'west': (rev(HACKLE), P, '')}),
        # 首: 胸の上から頭の付け根へ。のどは淡い
        zseg('neck_a', 'neck', (0, 12.5, -5.0), (0, 14.5, -8.5), 3.5, 3.0, 'fu', ext=(0.5, 0.5),
             art={'up': (['dddddd'] * 9, P, ''), 'down': (['bbbbbb'] * 9, P, '')}),
        # 頭: 細い頭蓋・細長い鼻面（先が少し下がる）・黒い鼻・白い唇の線
        Box('skull', 'head', [-1.75, 13.25, -10.0], [1.75, 16.25, -7.0], 'fu',
            art={'west': (['dddddd', 'ssssSs', 'kEsSss', 'kesssd', 'bbsssd', 'bbbsss'], P, ''),
                 'east': (rev(['dddddd', 'ssssSs', 'kEsSss', 'kesssd', 'bbsssd', 'bbbsss']), P, ''),
                 'north': (['dddddd', 'ssssss', 'ssssss', 'ssssss', 'ssssss', 'ssssss'], P, ''),
                 'up': (['dddddd'] * 6, P, '')}),
        Box('snout', 'head', [-1.0, 13.75, -13.5], [1.0, 15.25, -9.5], 'fu', rot=[6, 0, 0], pivot=[0, 14.5, -9.75],
            art={'west': (['ssssssss', 'ssssssss', 'wWwwWwww'], P, ''), 'east': (['ssssssss', 'ssssssss', 'wwwwWwwW'], P, ''),
                 'north': (['skks', 'ssss', 'wwww'], P, ''), 'up': (['kkkk', 'ssss'] + ['dsSd'] * 6, P, '')}),
        Box('jaw_a', 'jaw', [-0.75, 12.75, -13.0], [0.75, 13.75, -9.25], 'pl', rot=[6, 0, 0], pivot=[0, 13.6, -9.4],
            art={'west': (['w.w.w.w', 'bbbbbbb'], P, ''), 'east': (['.w.w.w.w', 'bbbbbbbb'], P, ''),
                 'up': (['mm', 'mm', 'mm', 'mm', 'mm', 'mm', 'mm', 'mm'], {'m': '#451616'}, '')}),
        # 耳（左 +X）: 大きく立つ。内は暗い熾の赤
        Box('ear_l', 'ear_l', [0.25, 15.75, -8.75], [2.25, 17.75, -7.75], 'fu', rot=[-8, 0, 20], pivot=[1.2, 16.2, -8.2],
            art={'north': (['ssss', 'siis', 'siis', 'siis'], P, '')}),
        Box('earmid_l', 'ear_l', [0.5, 17.5, -8.6], [2.0, 19.0, -7.9], 'fu', rot=[-8, 0, 20], pivot=[1.2, 16.2, -8.2],
            art={'north': (['sis', 'sis', 'sis'], P, '')}),
        Box('eartip_l', 'ear_l', [0.75, 18.75, -8.45], [1.75, 20.0, -8.05], 'sd', rot=[-8, 0, 20], pivot=[1.2, 16.2, -8.2]),
        # 尾: 付け根から垂れ、二節目は太い房。先は光る熾
        zseg('tail_a', 'tail', (0, 11.6, 6.4), (0, 9.8, 9.8), 1.5, 1.5, 'fu', ext=(0.5, 0.3)),
        zseg('tail_b', 'tail2', (0, 9.8, 9.8), (0, 5.5, 11.5), 2.5, 2.5, 'fu', ext=(0.5, 0)),
        zseg('tail_tip', 'tail2', (0, 5.5, 11.5), (0, 3.25, 11.75), 2.0, 2.0, 'em', ext=(0.25, 0),
             art={f: (TUFT, P, 'gG') for f in ('north', 'south', 'east', 'west')}),
    ]
    # 脚（左 +X。右は鏡）: 前は手先を前へ、後ろは飛節を後ろへ
    legs = [
        # 前: 肩の太い上腕・細い前腕・足・白い爪
        zseg('fl_up_l', 'leg_fl', (2.1, 10.5, -4.4), (2.1, 5.0, -5.0), 2.0, 1.75, 'fu', ext=(0, 0.5)),
        zseg('fl_lo_l', 'leg_fl_lo', (2.1, 5.0, -5.0), (2.1, 1.0, -6.4), 1.25, 1.25, 'fu', ext=(0.3, 0)),
        Box('fl_paw_l', 'leg_fl_lo', [1.35, 0.0, -7.5], [2.85, 1.25, -5.5], 'sd'),
        Box('fl_claw_l', 'leg_fl_lo', [1.35, 0.0, -8.0], [2.85, 0.5, -7.5], 'bn', art={'north': (['w.w', 'w.w'], P, '')}),
        # 後ろ: 太い腿（後ろへ）・細い脛（前へ下りる）・足
        zseg('bl_up_l', 'leg_bl', (2.1, 10.5, 4.6), (2.1, 5.4, 6.2), 2.75, 2.0, 'fu', ext=(0, 0.5)),
        zseg('bl_lo_l', 'leg_bl_lo', (2.1, 5.4, 6.2), (2.1, 1.0, 5.4), 1.25, 1.25, 'fu', ext=(0.3, 0)),
        Box('bl_paw_l', 'leg_bl_lo', [1.35, 0.0, 3.9], [2.85, 1.25, 5.9], 'sd'),
        Box('bl_claw_l', 'leg_bl_lo', [1.35, 0.0, 3.4], [2.85, 0.5, 3.9], 'bn', art={'north': (['w.w', 'w.w'], P, '')}),
    ]
    b += legs
    sw = {'leg_fl': 'leg_fr', 'leg_fl_lo': 'leg_fr_lo', 'leg_bl': 'leg_br', 'leg_bl_lo': 'leg_br_lo', 'ear_l': 'ear_r'}
    out = []
    for x in b:
        out.append(x)
        if x.name.endswith('_l'):
            out.append(mirror(x, x.name[:-2] + '_r', sw[x.bone]))
    return out


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    r = build(model(), MATS, BONES, out / 'ember_jackal_F.geo.json', out / 'ember_jackal_F.png', 2,
              'geometry.ember_jackal_lowpoly', glow_png=out / 'ember_jackal_glow.png')
    print(r)
