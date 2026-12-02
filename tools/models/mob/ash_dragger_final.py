# -*- coding: utf-8 -*-
"""灰ひきずり（ash_dragger）の箱の模型（12/02、手順 1 のラフ。組 ember01）。
  python -I tools/models/mob/ash_dragger_final.py <出力フォルダ>
四章の灰の土地の小さな虫（doc 42 の「火除けの薬」・doc 13 の燠虫の転がりの予習）。敵意なし。灰の袋を引きずって歩き、
人が寄ると丸まって煤の窯の跡へ転がって逃げる。選ばれたラフ A「灰袋の団子虫」を箱で。前は -Z、左は -X。骨は今の geo のまま。
形: 背が高く弧を描く 6 枚の甲の板（前と後ろの板は外へ傾く。板の脇は下へ反る縁）・板の下に隠れる小さな頭と 2 本の長い触角・
腹は錆色・6 本の短い脚（節ごとに向きを変える。先は白い爪）・尾の板から縄で引く麻の灰袋（口が開いて灰が盛り上がる）。
色: 甲は青みの玄武岩（無地。板の前の端と左右の端に明るい縁の線）/ 腹は錆 / 袋は麻 / 爪は骨の白。
光る所: 袋の口の灰の中の熾（温かい灰。頼みで取りに来る物）と、袋の両脇の破れから覗く熾だけ。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror, build, seg, face_wh, FACES  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/ash_dragger_lowpoly.geo.json'
PPU = 2

MATS = {
    'pl': {'ramp': ['#1c1a20', '#25232a', '#302e36', '#3b3a44', '#474752', '#555561', '#646471', '#767683'], 'noise': 0.3},
    'as': {'ramp': ['#5a5650', '#6e6a63', '#827d76', '#97928a', '#aca69d', '#c0bab0', '#d2ccc2', '#e2ddd4'], 'noise': 0.3},
    'bl': {'ramp': ['#2a140e', '#3a1c13', '#4a2418', '#5a2c1e', '#6a3523', '#7a3f29', '#8a4a30', '#9a5638'], 'noise': 0.3},
    'hm': {'ramp': ['#3e3222', '#4f4029', '#605031', '#71603a', '#827043', '#93804d', '#a39058', '#b2a064'], 'noise': 0.3},
    'lg': {'ramp': ['#141216', '#1c191e', '#242027', '#2d2930', '#37323a', '#413b44', '#4b454f', '#565059'], 'noise': 0.2},
    'cw': {'ramp': ['#6e6450', '#837861', '#988d74', '#aca288', '#bfb69c', '#d0c8b0', '#dfd8c3', '#ece7d5'], 'noise': 0.2},
    'cl': {'ramp': ['#000000'] * 8, 'pat': 'clear'},
}
P = {
    'k': '#121014', 'd': '#25232a', 'p': '#3b3a44', 'P': '#555561', 'L': '#767683',
    'a': '#97928a', 'A': '#c0bab0', 'W': '#e2ddd4',
    'h': '#4f4029', 'H': '#71603a', 'j': '#93804d', 'J': '#b2a064',
    'e': '#d04812', 'E': '#ff8a2a', 'Y': '#ffc860', 'r': '#5a2c1e', 'R': '#7a3f29',
    'w': '#ece7d5', 'v': '#bfb69c',
}


def paint(box, face, fn, glow=''):
    """面の大きさ（ppu=2）を道具から引いて、fn(x, y, w, h) -> 字 で絵を作る（大きさの食い違いで切られない）"""
    w, h = face_wh(box, PPU)[FACES.index(face)]
    box.art[face] = ([''.join(fn(x, y, w, h) for x in range(w)) for y in range(h)], P, glow)
    return box


def spots_up(x, y, w, h):
    # 板の上: 前の端は明るい縁、後ろの端は継ぎ目、左右の端は縁の線（斑は置かない。無地）
    if y == h - 1:
        return 'd'
    if y == 0:
        return 'L'
    if x in (0, w - 1):
        return 'P'
    return '.'


def side_band(x, y, w, h):
    # 段の脇（東西）: 上の縁は灰の明るい線、後ろの端は継ぎ目
    if x == w - 1:
        return 'd'
    if y == 0:
        return 'A'
    return '.'


def plates():
    """甲: 板ごとに 3 段（稜・肩・裾）で断面を丸屋根にし、前後の板は外へ傾けて扇に開く"""
    b = []
    zs = [-4.6, -2.6, -0.6, 1.4, 3.4, 5.2]
    for i, zc in enumerate(zs):
        arch = 1 - (zc / 6.6) ** 2
        top = 5.4 + 2.4 * arch
        half = 3.2 + 0.7 * arch
        tilt = -zc * 2.8
        rp = dict(rot=[tilt, 0, 0], pivot=[0, 3.0, zc])
        crown = Box(f'crown{i}', 'body', [-1.9, 3.2, zc - 1.2], [1.9, top, zc + 1.2], 'pl', **rp)
        paint(crown, 'up', spots_up)
        b.append(crown)
        sh = Box(f'shoulder{i}_l', 'body', [-half + 0.9, 2.4, zc - 1.15], [-1.7, top - 1.1, zc + 1.15], 'pl', **rp)
        paint(sh, 'up', spots_up)
        paint(sh, 'west', side_band)
        hem = Box(f'hem{i}_l', 'body', [-half - 0.2, 1.0, zc - 1.1], [-half + 1.1, top - 2.6, zc + 1.1], 'pl', **rp)
        paint(hem, 'up', lambda x, y, w, h: 'L' if y == 0 else ('d' if y == h - 1 else '.'))
        paint(hem, 'west', lambda x, y, w, h: 'd' if x == w - 1 else ('A' if y == 0 else ('k' if y == h - 1 else '.')))
        for x in (sh, hem):
            b += [x, mirror(x, x.name[:-2] + '_r')]
    core = Box('core', 'body', [-3.0, 1.4, -5.0], [3.0, 4.0, 5.4], 'pl')
    belly = Box('belly', 'body', [-2.6, 0.8, -5.2], [2.6, 1.6, 5.4], 'bl')
    paint(belly, 'down', lambda x, y, w, h: 'R' if y % 3 == 0 else '.')
    return b + [core, belly]


def head():
    hd = Box('head_core', 'head', [-2.3, 1.4, -8.6], [2.3, 4.4, -4.6], 'lg')
    # 頭: 板の下から覗く小さな黒い頭。前の面に目の列と白い大顎
    paint(hd, 'north', lambda x, y, w, h: 'W' if y == h - 1 and x in (1, 2, w - 2, w - 3) else
          ('k' if y == 2 and x in (0, 1, w - 1, w - 2) else ('L' if y == 0 else '.')))
    shield = Box('head_shield', 'head', [-3.0, 3.6, -9.0], [3.0, 5.4, -4.6], 'pl', rot=[14, 0, 0], pivot=[0, 4.6, -4.8])
    paint(shield, 'up', lambda x, y, w, h: 'L' if y == 0 else ('k' if y == h - 1 else '.'))
    paint(shield, 'north', lambda x, y, w, h: 'L' if y == 0 else ('k' if y == h - 1 else '.'))
    b = [hd, shield]
    # 大顎（白、左右）
    mj = Box('mandible_l', 'head', [-1.8, 1.2, -9.4], [-0.6, 2.0, -8.4], 'cw')
    b += [mj, mirror(mj, 'mandible_r')]
    # 触角: 2 節。根は頭の脇、上へ外へ、先は前へ垂れる（細いので seg の断面の転がりは目立たない）
    a1 = seg('ant1_l', 'head', (-1.6, 3.4, -8.4), (-3.4, 5.2, -11.0), 0.7, 0.7, 'lg')
    a2 = seg('ant2_l', 'head', (-3.4, 5.2, -11.0), (-4.6, 3.6, -13.0), 0.6, 0.6, 'lg')
    a3 = Box('anttip_l', 'head', [-4.95, 3.25, -13.35], [-4.25, 3.95, -12.65], 'cw')
    for x in (a1, a2, a3):
        b += [x, mirror(x, x.name[:-2] + '_r')]
    return b


def tail():
    b = []
    pyg = Box('pygidium', 'tail', [-2.6, 1.4, 5.6], [2.6, 5.4, 7.6], 'pl', rot=[-18, 0, 0], pivot=[0, 3.4, 5.6])
    paint(pyg, 'up', lambda x, y, w, h: 'L' if y == 0 else ('k' if y == h - 1 else '.'))
    paint(pyg, 'south', lambda x, y, w, h: 'k' if y == h - 1 else ('A' if y == 0 else '.'))
    b.append(pyg)
    # 縄（麻）: 尾の板の下から袋の口へ 2 本
    for s, nm in ((-1, 'rope_l'), (1, 'rope_r')):
        b.append(seg(nm, 'tail', (s * 1.0, 2.4, 6.6), (s * 1.3, 2.0, 9.0), 0.5, 0.5, 'hm'))
    # 袋: 麻のふくらみ（地を引きずるので底は地に近い）と、縛った口
    sack = Box('sack', 'tail', [-3.1, 0.1, 8.6], [3.1, 3.2, 13.2], 'hm', rot=[0, 7, 6], pivot=[0, 2.0, 8.6])

    def sack_side(x, y, w, h):
        # 継ぎ当てと縫い目、灰の汚れ、破れから覗く熾（両脇とも）
        if 3 <= x <= 5 and 3 <= y <= 4:
            return 'E' if 4 <= x <= 4 or y == 3 else 'e'
        if (x == 2 or x == 6) and 2 <= y <= 5:
            return 'h'
        if y >= h - 2:
            return 'a'
        return '.'
    paint(sack, 'west', sack_side, 'eE')
    paint(sack, 'east', lambda x, y, w, h: sack_side(w - 1 - x, y, w, h), 'eE')
    paint(sack, 'south', lambda x, y, w, h: 'a' if y >= h - 2 else ('h' if x in (3, w - 4) else ('J' if y == 0 else '.')))
    b.append(sack)
    neck = Box('sack_neck', 'tail', [-1.8, 2.0, 7.8], [1.8, 4.2, 9.4], 'hm')
    paint(neck, 'up', lambda x, y, w, h: 'J')
    b.append(neck)
    # 口から盛り上がる灰と、その中の熾（光るのはここ）
    ash = Box('sack_ash', 'tail', [-1.6, 4.0, 8.4], [1.6, 5.0, 10.6], 'as')

    def ash_up(x, y, w, h):
        if (x, y) in ((3, 2), (4, 2), (3, 3), (6, 4), (5, 3), (2, 4)):
            return 'Y' if (x, y) == (3, 2) else 'E'
        if (x, y) in ((4, 3), (2, 3), (6, 3), (5, 4)):
            return 'e'
        return '.'
    paint(ash, 'up', ash_up, 'eEY')
    b.append(ash)
    lump = Box('sack_lump', 'tail', [-2.5, 3.0, 9.2], [2.5, 4.4, 12.6], 'hm', rot=[0, 7, 6], pivot=[0, 2.0, 8.6])
    paint(lump, 'up', lambda x, y, w, h: 'J' if y == 0 else '.')
    b.append(lump)
    return b


def legs():
    b = []
    for i, (z, dz) in enumerate(((-3.0, -1.6), (0.0, 0.0), (3.0, 1.8)), start=1):
        bone = f'leg_l{i}'
        k = (-4.9, 1.8, z + dz * 0.5)
        f = (-5.9, 0.2, z + dz)
        b += [seg(f'thigh{i}_l', bone, (-3.0, 2.4, z), k, 1.1, 1.2, 'lg'),
              seg(f'shin{i}_l', bone, k, f, 0.9, 1.0, 'lg'),
              Box(f'claw{i}_l', bone, [f[0] - 0.9, 0.0, f[2] - 0.5], [f[0] + 0.3, 0.6, f[2] + 0.5], 'cw')]
    out = []
    for x in b:
        out += [x, mirror(x, x.name[:-2] + '_r', x.bone.replace('_l', '_r'))]
    return out


def model():
    return plates() + head() + tail() + legs()


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    r = build(model(), MATS, BONES, out / 'ash_dragger_F.geo.json', out / 'ash_dragger_F.png', PPU,
              'geometry.ash_dragger_lowpoly', glow_png=out / 'ash_dragger_glow.png')
    print(r)
