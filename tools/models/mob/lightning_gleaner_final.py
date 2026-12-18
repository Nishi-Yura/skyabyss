# -*- coding: utf-8 -*-
"""雷拾い（lightning_gleaner）の箱の模型（12/02、手順 1 のラフ）。
  python -I tools/models/mob/lightning_gleaner_final.py <出力フォルダ>
三章の雷の高台の小物（敵意なし）。銅の脚の長い鳥で、雷の落ちた跡をついばみ、光る空石を背の荷で巣へ運ぶ。人が来ると荷を落として逃げる（LightningGleaner・ラフ C 避雷の鶴）。
前は -Z、左は -X、1 単位 = 2 画素。骨は今の geo のまま（荷は骨 pack ごと消える）。
形: 細く長い黒い脚（銅線を巻いた帯 3 つ）と後ろへ折れる膝・白い楕円の胴・尾にかぶさる黒い飾り羽の房（透ける板）・
細く長い黒い首と小さな白い頭・長い嘴・頭の上に銅線の三叉の冠（小さな避雷針）・背に焦げた布で括った銅線の巻きと荷。
色: 胴は白（灰の鱗の縁）/ 首・脚・飾り羽は墨 / 冠と巻き線は銅 / 布は焦げ茶 / 嘴は骨の黄。
光る所は荷の口からのぞく空石 2 つだけ（雷拾いの原で拾った光る石。荷を落とすと光も消える）。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror, build, seg, face_wh, FACES  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/lightning_gleaner_lowpoly.geo.json'
PPU = 2

MATS = {
    'wh': {'ramp': ['#7d8794', '#929ca8', '#a8b1bb', '#bcc4cc', '#ced5db', '#dde2e7', '#eaeef1', '#f6f8fa'], 'pat': 'plain', 'noise': 0.25},
    'kl': {'ramp': ['#0b0c0f', '#111318', '#171a20', '#1e2129', '#262a33', '#2f343e', '#393f4a', '#454c58'], 'pat': 'plain', 'noise': 0.25},
    'cu': {'ramp': ['#3e1d0c', '#5a2b13', '#783c1b', '#954f25', '#b06431', '#c87c40', '#dc9a58', '#ecbb7c'], 'pat': 'plain', 'noise': 0.3},
    'sc': {'ramp': ['#1d140e', '#281b12', '#332318', '#3f2c1e', '#4b3524', '#583f2b', '#664a33', '#74563c'], 'pat': 'plain', 'noise': 0.3},
    'bn': {'ramp': ['#7d6c3c', '#97844a', '#ae9a5a', '#c4b06c', '#d6c47f', '#e4d493', '#efe2a8', '#f8eec0'], 'pat': 'plain', 'noise': 0.2},
    'gl': {'ramp': ['#3f7fb8', '#4f93ca', '#64a8da', '#7cbde7', '#97d0f1', '#b4e1f8', '#d0eefc', '#ecf9ff'], 'pat': 'crystal', 'noise': 0.1, 'glow': True},
    'cl': {'ramp': ['#000000'] * 8, 'pat': 'clear'},
}

P = {
    'k': '#0b0c0f', 'K': '#1e2129', 'q': '#393f4a', 'Q': '#5a616d',
    'w': '#f6f8fa', 'W': '#ced5db', 'v': '#a8b1bb',
    'c': '#783c1b', 'C': '#b06431', 'o': '#dc9a58', 'O': '#ecbb7c',
    's': '#332318', 'S': '#583f2b', 'r': '#74563c',
    'b': '#e2d8a8', 'B': '#8f8358', 'a': '#d89a2a',
}


def wh(b, f):
    return dict(zip(FACES, face_wh(b, PPU)))[f]


def draw(b, f, fn, glow=''):
    w, h = wh(b, f)
    b.art[f] = ([''.join(fn(x, y, w, h) for x in range(w)) for y in range(h)], P, glow)


def scallop(x, y, w, h):
    # 白い羽: 無地。下の 2 行だけ灰の陰（まだらにしない）
    return 'W' if y >= h - 2 else 'w'


def model():
    b = []
    # 胴: 白い楕円（前が少し上がる）。腹は灰の陰
    # 丸い胴 = 芯 + 3 軸の箱（整数の座標。角が落ちて楕円に見える）
    lean = dict(rot=[-8, 0, 0], pivot=[0, 15, 0])
    body = Box('body_main', 'body', [-2, 13, -3], [2, 17, 2], 'wh', **lean)
    body_x = Box('body_x', 'body', [-3, 14, -2], [3, 16, 1], 'wh', **lean)
    body_y = Box('body_y', 'body', [-1, 12, -2], [1, 18, 1], 'wh', **lean)
    body_z = Box('body_z', 'body', [-1, 14, -4], [1, 16, 3], 'wh', **lean)
    for bx in (body, body_x, body_y, body_z):
        for f in ('east', 'west', 'up', 'north', 'south'):
            draw(bx, f, scallop)
    b += [body_x, body_y, body_z]
    rump = Box('rump', 'body', [-1.9, 13.2, 2.0], [1.9, 16.8, 4.8], 'wh', rot=[-16, 0, 0], pivot=[0, 15, 2.0])
    for f in ('east', 'west', 'up', 'south'):
        draw(rump, f, scallop)
    b.append(rump)
    breast = Box('breast', 'body', [-2.2, 13.2, -4.4], [2.2, 17.0, -3.0], 'wh', rot=[-8, 0, 0], pivot=[0, 15, 0])
    draw(breast, 'north', scallop)
    belly = Box('belly', 'body', [-2.0, 12.0, -2.4], [2.0, 12.8, 2.8], 'wh')
    b += [body, breast, belly]

    # 尾: 短い白い尾と、その上にかぶさる黒い飾り羽の房（左右の透ける板 + 真ん中の板）
    b.append(Box('tail_main', 'tail', [-1.6, 13.6, 3.2], [1.6, 15.4, 6.0], 'wh', rot=[-12, 0, 0], pivot=[0, 14.4, 3.4]))
    plume = [
        'kK........',
        'kKKk......',
        'qkKKkk....',
        '.qkKKKkk..',
        '..qkkKKKk.',
        '...qqkkKKk',
        '....q.qkkK',
        '......q.qk',
        '........q.',
    ]
    for nm, x, ry in (('plume_a', -1.6, -8), ('plume_b', 1.6, 8)):
        pl = Box(nm, 'tail', [x, 10.6, 2.6], [x, 16.0, 9.4], 'cl', rim=False, rot=[0, ry, 0], pivot=[x, 16, 2.6])
        pl.art = {'east': ([ln[::-1] for ln in plume], P, ''), 'west': (plume, P, '')}
        b.append(pl)
    mid = Box('plume_c', 'tail', [0, 11.4, 3.0], [0, 16.2, 8.6], 'cl', rim=False)
    mid.art = {'east': ([ln[::-1] for ln in plume], P, ''), 'west': (plume, P, '')}
    b.append(mid)

    # 翼（左。右は鏡）: 体の脇にたたんだ白い翼と、後ろの縁の黒い風切
    wing = Box('wing_main_l', 'wing_l', [-3.2, 13.4, -2.2], [-2.0, 17.2, 4.4], 'wh', rot=[-8, 0, 0], pivot=[-2.6, 16, -1])

    def wing_side(x, y, w, h):
        if x >= w - 4:                       # 後ろの端は黒い風切
            return 'k'
        return scallop(x, y, w, h)
    draw(wing, 'west', wing_side)
    draw(wing, 'east', lambda x, y, w, h: wing_side(w - 1 - x, y, w, h))
    draw(wing, 'up', lambda x, y, w, h: 'k' if y >= h - 4 else 'w')
    b.append(wing)

    # 首: 細く長い墨の首（2 節）。頭: 小さな白い頭と長い嘴、銅線の冠
    b.append(seg('neck_lo', 'neck', (0, 15.4, -2.8), (0, 19.6, -3.9), 2.0, 2.0, 'kl'))
    b.append(seg('neck_hi', 'neck', (0, 19.0, -3.8), (0, 22.8, -4.3), 1.6, 1.6, 'kl'))
    head = Box('head_main', 'head', [-1.2, 21.6, -6.2], [1.2, 24.2, -3.2], 'wh')

    def head_side(x, y, w, h, flip=False):
        xx = w - 1 - x if flip else x
        if y >= h - 2 and xx >= 2:
            return 'k'                       # 喉から首へつながる墨
        if y == 1 and 1 <= xx <= 2:
            return 'a' if xx == 1 else 'k'   # 目
        return 'w'
    draw(head, 'west', head_side)
    draw(head, 'east', lambda x, y, w, h: head_side(x, y, w, h, True))
    draw(head, 'south', lambda x, y, w, h: 'k' if y >= h - 2 else 'w')
    b.append(head)
    b.append(seg('beak_up', 'head', (0, 23.1, -6.0), (0, 22.5, -10.6), 0.7, 0.8, 'bn'))
    b.append(seg('beak_lo', 'head', (0, 22.5, -6.0), (0, 22.1, -9.8), 0.5, 0.6, 'bn'))
    cap = Box('crown_cap', 'head', [-1.0, 24.0, -5.4], [1.0, 24.8, -3.6], 'cu')
    draw(cap, 'up', lambda x, y, w, h: 'C' if y == 0 else 'o')
    b.append(cap)
    # 銅線の三叉（真ん中は高く、左右は外へ開く。左右とも同じ形）
    b.append(seg('crown_mid', 'head', (0, 24.4, -4.6), (0, 27.8, -5.2), 0.6, 0.6, 'cu'))
    b.append(seg('crown_l', 'head', (-0.6, 24.4, -4.2), (-1.8, 26.8, -3.6), 0.5, 0.5, 'cu'))
    b.append(Box('crown_ball', 'head', [-0.5, 27.4, -5.7], [0.5, 28.4, -4.7], 'cu'))

    # 脚（左。右は鏡）: 白い腿・黒い脛・後ろへ折れる膝・黒い長い足・銅線の帯・長い趾
    leg = 'leg_l'
    x0 = -1.2
    b.append(Box('thigh_l', leg, [x0 - 1.1, 10.6, -1.0], [x0 + 1.0, 13.2, 1.6], 'wh'))
    knee = (x0, 6.8, 1.4)
    b.append(seg('tibia_l', leg, (x0, 11.0, 0.3), knee, 1.0, 1.0, 'kl'))
    b.append(Box('knee_l', leg, [x0 - 0.7, 6.2, 0.7], [x0 + 0.7, 7.6, 2.1], 'kl'))
    ankle = (x0, 0.9, -0.2)
    b.append(seg('tarsus_l', leg, knee, ankle, 0.9, 0.9, 'kl'))
    for i, t in enumerate((0.25, 0.5, 0.75)):
        p = [knee[k] + (ankle[k] - knee[k]) * t for k in range(3)]
        q = [knee[k] + (ankle[k] - knee[k]) * (t + 0.09) for k in range(3)]
        b.append(seg(f'wire{i}_l', leg, tuple(p), tuple(q), 1.3, 1.3, 'cu'))
    b.append(Box('foot_l', leg, [x0 - 0.6, 0.0, -0.8], [x0 + 0.6, 0.9, 0.4], 'kl'))
    for i, (dx, ry) in enumerate(((-0.9, 22), (0, 0), (0.9, -22))):
        tip = (x0 + dx * 2.6, 0.3, -3.6 + abs(dx) * 0.6)
        b.append(seg(f'toe{i}_l', leg, (x0, 0.4, -0.4), tip, 0.6, 0.6, 'kl'))
    b.append(seg('toe_b_l', leg, (x0, 0.4, 0.2), (x0, 0.3, 1.6), 0.5, 0.5, 'kl'))

    # 背の荷（骨 pack）: 焦げた布の包み・銅線の巻き・胴を回る帯・口からのぞく光る空石 2 つ
    bag = Box('bag', 'pack', [-1.9, 17.2, -0.4], [1.9, 19.8, 3.4], 'sc', rot=[-8, 0, 0], pivot=[0, 17, 0.8])

    def bag_side(x, y, w, h):
        if y == 0:
            return 'r'
        if x in (2, w - 3):
            return 's'                      # 縛った縄の縦の線
        return 'S'
    for f in ('east', 'west', 'north', 'south'):
        draw(bag, f, bag_side)
    coil = Box('coil', 'pack', [-2.6, 19.2, -0.2], [2.6, 20.6, 1.4], 'cu', rot=[-8, 0, 0], pivot=[0, 17, 0.8])
    coil.tiles = [(('north', 'south', 'up', 'down'), ['oCc'], P, '', 0), (('north', 'south'), ['cCo'], P, '', 2)]
    strap = Box('strap', 'pack', [-2.8, 14.8, 0.6], [2.8, 17.4, 1.4], 'sc')
    knot = Box('strap_knot', 'pack', [-0.7, 13.9, -4.5], [0.7, 15.1, -3.9], 'sc')
    band = Box('strap_band', 'pack', [-2.4, 14.2, -3.9], [2.4, 15.0, -3.4], 'sc')
    stone_a = Box('stone_a', 'pack', [-1.2, 19.4, 1.6], [0.0, 20.8, 2.8], 'gl', rot=[-8, 0, 12], pivot=[-0.6, 19.4, 2.2])
    stone_b = Box('stone_b', 'pack', [0.3, 19.4, 2.0], [1.3, 20.5, 3.0], 'gl', rot=[-8, 0, -14], pivot=[0.8, 19.4, 2.5])
    b += [bag, coil, strap, knot, band, stone_a, stone_b]

    out = []
    for x in b:
        out.append(x)
        if x.name.endswith('_l'):
            bone = x.bone.replace('_l', '_r') if x.bone.endswith('_l') else x.bone
            out.append(mirror(x, x.name[:-2] + '_r', bone))
    return out


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    r = build(model(), MATS, BONES, out / 'lightning_gleaner_F.geo.json', out / 'lightning_gleaner_F.png', PPU,
              'geometry.lightning_gleaner_lowpoly', glow_png=out / 'lightning_gleaner_glow.png')
    print(r)
