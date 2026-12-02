# -*- coding: utf-8 -*-
"""雷尾の鼬（bolt_weasel）の箱の模型のラフ（12/02、手順 1）。
  python -I tools/models/mob/bolt_weasel_final.py <出力フォルダ>
風待（雷・嵐の土地）の稀な小獣。稲妻のように左右へ折れて走り、尾から火花を散らして逃げる（doc 44 §稀な小獣）。前は -Z、1 単位 = 2 画素。骨は今の geo のまま。
形: 背が弓なりに盛り上がった細長い胴・低く前へ出た楔の頭と丸い耳・とても短い 2 節の脚（前と後ろで折れ方を変える）・
立ち上がる 2 節の尾の先に、折れ線の稲妻の房（厚さ 0 の板を十字に 2 枚。どの向きからも稲妻に見える）。
色: 体は青みの灰（背は暗く、脇に明るいジグザグの毛の線 1 本）/ 腹・喉・頬は生成り / 目のまわりは暗い隈（鼬の仮面）/ 爪は白 /
光る所は尾の先の稲妻だけ（黄と白）。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror, build, seg, face_wh  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/bolt_weasel_lowpoly.geo.json'
PPU = 2

MATS = {
    'fu': {'ramp': ['#272c3a', '#303646', '#3a4153', '#454d61', '#515a6f', '#5e687e', '#6c778d', '#7b879d'], 'pat': 'plain', 'noise': 0.3},
    'dk': {'ramp': ['#16181f', '#1c1f28', '#232731', '#2a2f3a', '#323744', '#3a404e', '#434958', '#4c5363'], 'pat': 'plain', 'noise': 0.3},
    'bl': {'ramp': ['#8a8370', '#9c947f', '#ada58f', '#bdb59f', '#cbc3ad', '#d7d0ba', '#e2dbc6', '#ece6d3'], 'pat': 'plain', 'noise': 0.2},
    'bn': {'ramp': ['#8f8a7c', '#a19c8d', '#b2ad9e', '#c2beaf', '#d1cdbf', '#dedbcf', '#e9e7dd', '#f3f2ea'], 'pat': 'plain', 'noise': 0.1},
    'cl': {'ramp': ['#000000'] * 8, 'pat': 'clear'},
}

P = {
    'k': '#0e0f14', 'D': '#1c1f28', 'd': '#2a2f3a', 'f': '#454d61', 'F': '#6c778d', 'z': '#a6b2c6',
    'b': '#d7d0ba', 'B': '#ece6d3', 'n': '#3a2226', 'w': '#f3f2ea', 'e': '#d8e2ee',
    'o': '#d39a16', 'y': '#ffd83a', 'Y': '#fff6c0',
}


def px(box, face):
    """面の画素の大きさ (幅, 高さ)"""
    i = ('north', 'south', 'east', 'west', 'up', 'down').index(face)
    return face_wh(box, PPU)[i]


def paint(box, faces, fn):
    """fn(x, y, w, h) -> 字 で面を描く"""
    for f in faces:
        w, h = px(box, f)
        box.art[f] = ([''.join(fn(x, y, w, h) for x in range(w)) for y in range(h)], P, 'oyY')
    return box


ZIG = (0, 0, 1, 2, 2, 1)


def side_fur(x, y, w, h):
    """脇: 上 2 行は暗い背、真ん中に明るいジグザグの毛の線、下 2 行は生成りの腹"""
    if y <= 1:
        return 'D' if y == 0 else 'd'
    if y >= h - 2:
        return 'b' if y == h - 2 else 'B'
    mid = (h - 2) // 2 - 1
    if y in (mid + ZIG[x % 6] - 1, mid + ZIG[x % 6]):
        return 'z' if y == mid + ZIG[x % 6] - 1 else 'f'
    return '.'


def back_fur(x, y, w, h):
    """背: 真ん中の暗い筋と、縁の毛の線"""
    if abs(x - (w - 1) / 2) < 1.1:
        return 'D'
    if x in (0, w - 1):
        return 'd'
    return '.'


def body():
    b = [
        paint(Box('chest', 'body', [-2.1, 2.2, -6.8], [2.1, 6.2, -1.0], 'fu'), ('east', 'west'), side_fur),
        paint(Box('arch', 'body', [-2.3, 2.4, -1.8], [2.3, 8.4, 3.8], 'fu'), ('east', 'west'), side_fur),
        paint(Box('hips', 'body', [-2.1, 2.4, 2.6], [2.1, 7.6, 7.0], 'fu', rot=[16, 0, 0], pivot=[0, 4.5, 2.8]), ('east', 'west'), side_fur),
        Box('belly', 'body', [-1.6, 1.8, -6.2], [1.6, 2.4, 5.6], 'bl'),
        Box('neck', 'body', [-1.6, 3.4, -8.2], [1.6, 6.6, -6.2], 'fu', rot=[-14, 0, 0], pivot=[0, 5.0, -6.4]),
    ]
    paint(b[0], ('up',), back_fur)
    paint(b[1], ('up',), back_fur)
    paint(b[2], ('up',), back_fur)
    # 喉の生成り
    b[4].art['north'] = (['ffff', 'ffff', 'bbbb', 'bBBb', 'bBBb', 'BBBB'] + ['BBBB'] * 2, P, '')
    return b


def head():
    # 頭蓋（後ろが広い楔）。前の面: 上は毛、目のまわりの暗い隈、下は生成りの頬
    skull = Box('skull', 'head', [-2.0, 4.6, -9.6], [2.0, 8.0, -6.0], 'fu')
    skull.art['north'] = ([
        'FFFFFFFF',
        'ffffffff',
        'DDDffDDD',
        'DkeffekD',
        'DDbffbDD',
        'bbbbbbbb',
        'BBBBBBBB'], P, '')
    side = ['FFFFFFF', 'fffffff', 'ffDDDff', 'fDkeDff', 'fbDDbff', 'bbbbbbb', 'BBBBBBB']
    skull.art['west'] = (side, P, '')
    skull.art['east'] = ([ln[::-1] for ln in side], P, '')
    skull.art['up'] = (['dffffffd', 'ffffffff', 'ffffffff', 'ffDDDDff', 'ffffffff', 'ffffffff', 'ffffffff'], P, '')
    snout = Box('snout', 'head', [-1.2, 4.7, -11.6], [1.2, 6.8, -9.4], 'fu', rot=[6, 0, 0], pivot=[0, 5.0, -9.6])
    snout.art['north'] = (['ffff', 'fkkf', 'bkkb', 'BBBB'], P, '')
    snout.art['up'] = (['FFFF', 'ffff', 'ffff', 'ffff'], P, '')
    jaw = Box('jaw', 'head', [-1.0, 4.3, -11.0], [1.0, 4.8, -8.8], 'bl')
    jaw.art['north'] = (['wnnw'], P, '')
    ear = Box('ear_l', 'head', [1.0, 7.8, -7.6], [2.2, 9.2, -6.6], 'fu', rot=[-10, 0, 14], pivot=[1.6, 7.8, -7.1])
    ear.art['north'] = (['dd', 'nb', 'nb'], P, '')
    ear.art['south'] = (['ff', 'ff', 'ff'], P, '')
    return [skull, snout, jaw, ear, mirror(ear, 'ear_r')]


def legs():
    out = []
    # 前脚: 肩から肘へ少し前へ、前腕は真下より前へ。足先に白い爪
    fl = [
        seg('fl_up', 'leg_fl', (1.5, 4.6, -4.2), (1.6, 1.9, -5.0), 1.5, 1.4, 'fu'),
        seg('fl_lo', 'leg_fl_lo', (1.6, 2.2, -5.0), (1.7, 0.5, -5.7), 1.1, 1.1, 'fu'),
        Box('fl_paw', 'leg_fl_lo', [1.0, 0.0, -6.6], [2.4, 0.8, -5.0], 'dk'),
        Box('fl_claw', 'leg_fl_lo', [1.1, 0.0, -7.2], [2.3, 0.5, -6.6], 'bn',
            art={'north': (['w.w', '.w.'][:1], P, ''), 'up': (['w.w', 'www'][:1], P, '')}),
    ]
    # 後ろ脚: 太い腿（胴へ沈める）→ 脛は後ろへ下り、足首から前へ折れて長い足
    bl = [
        Box('bl_haunch', 'leg_bl', [0.9, 2.4, 3.0], [2.5, 5.6, 5.6], 'fu'),
        seg('bl_up', 'leg_bl', (1.7, 3.6, 4.0), (1.7, 1.9, 4.8), 1.4, 1.4, 'fu'),
        seg('bl_lo', 'leg_bl_lo', (1.7, 2.2, 4.8), (1.7, 0.5, 4.2), 1.1, 1.1, 'fu'),
        Box('bl_paw', 'leg_bl_lo', [1.0, 0.0, 2.8], [2.4, 0.8, 4.8], 'dk'),
        Box('bl_claw', 'leg_bl_lo', [1.1, 0.0, 2.3], [2.3, 0.5, 2.8], 'bn'),
    ]
    paint(bl[0], ('east', 'west'), lambda x, y, w, h: 'F' if y == 0 else ('b' if y >= h - 1 else '.'))
    for x in fl + bl:
        out.append(x)
        out.append(mirror(x, x.name + '_r', {'leg_fl': 'leg_fr', 'leg_fl_lo': 'leg_fr_lo',
                                             'leg_bl': 'leg_br', 'leg_bl_lo': 'leg_br_lo'}[x.bone]))
    return out


BOLT = [
    '..........YY.',
    '.........YyY.',
    '........Yyo..',
    '.......Yyo...',
    '......YyyyYY.',
    '.........Yyo.',
    '........Yyo..',
    '.......Yyo...',
    '......YyyyY..',
    '........Yyo..',
    '.......Yyo...',
    '.....zzyo....',
    '....zFFFz....',
    '...FfffF.....',
]


def tail():
    t1 = seg('tail_a', 'tail', (0, 5.0, 5.6), (0, 9.6, 10.2), 2.8, 2.8, 'fu')
    t2 = seg('tail_b', 'tail2', (0, 9.2, 9.8), (0, 11.6, 13.0), 2.4, 2.4, 'fu')
    for t in (t1, t2):
        paint(t, ('up', 'down', 'north', 'south'), lambda x, y, w, h: 'D' if y in (0, h - 1) else '.')
    ew = {'east': (BOLT, P, 'oyY'), 'west': ([ln[::-1] for ln in BOLT], P, 'oyY')}
    bolt = Box('bolt', 'tail2', [0, 10.0, 10.8], [0, 19.0, 19.0], 'cl', rim=False, art=ew)
    bolt2 = Box('bolt_x', 'tail2', [0, 10.4, 11.4], [0, 18.0, 18.0], 'cl', rim=False, rot=[0, 90, 0], pivot=[0, 13.5, 14.0],
                art={'east': (BOLT, P, 'oyY'), 'west': ([ln[::-1] for ln in BOLT], P, 'oyY')})
    return [t1, t2, bolt, bolt2]


def model():
    return body() + head() + legs() + tail()


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    r = build(model(), MATS, BONES, out / 'bolt_weasel_F.geo.json', out / 'bolt_weasel_F.png', PPU,
              'geometry.bolt_weasel_lowpoly', glow_png=out / 'bolt_weasel_glow.png')
    print(r)
