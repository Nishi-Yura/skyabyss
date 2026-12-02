# -*- coding: utf-8 -*-
"""灰被りの大蜥蜴（ash_lizard）の箱の模型（12/02、手順 1 のラフ。組 ember01）。
  python -I tools/models/mob/ash_lizard_final.py <出力フォルダ>
灰の荒野の名のある強敵（doc 44 の 5）。頭を持ち上げて灰と熾火を吐き、体をひねって尾で薙ぎ、寄れば噛む。前は -Z。骨は今の geo のまま
（fore_l・hind_l は +X 側）。当たりの部品（doc 47）に合わせ、鼻先 z -41・尾の先 z 62・幅は今のメッシュと同じ。
形: 低く這う大蜥蜴（背晶の大蜥蜴の立った構えと違い、肘と膝を横へ張り出して腹を地に近く）・平たく幅の広い頭と重い下あご・
背骨に沿って冷えた溶岩の塊が尾の先まで並ぶ（左の肩だけ大きな岩塊、尾の先は岩の瘤。右の眉の角は折れて短い = 左右の非対称）。
色: 肌は煤の黒 + 背から脇へ下りる灰白の帯（毒蜥蜴の帯の模様）/ 腹は温い灰 / 溶岩の塊は焦げ茶の岩 / 爪・歯・唇の縁は骨の白 / 口の中は暗い赤。
光る所: 溶岩の塊の根もとの継ぎ目（暗い岩の板の継ぎ目が光る）と、口を開けたときだけ見える喉の奥の熾。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror, build, seg, face_wh, FACES  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/ash_lizard_lowpoly.geo.json'
PPU = 2

MATS = {
    'sk': {'ramp': ['#141211', '#1b1816', '#221e1b', '#2a2521', '#332d28', '#3d3630', '#484039', '#544b43'], 'noise': 0.3},
    'bl': {'ramp': ['#3a3530', '#47413b', '#544e47', '#625b53', '#70695f', '#7e776c', '#8c8579', '#9a9386'], 'noise': 0.3},
    'rk': {'ramp': ['#1a100c', '#23160f', '#2d1d13', '#382417', '#432c1c', '#4f3522', '#5c3f29', '#6a4a31'], 'pat': 'plain', 'noise': 0.3},
    'cw': {'ramp': ['#6e6a60', '#838076', '#98958b', '#adaa9f', '#c1beb3', '#d3d0c6', '#e2dfd6', '#efede6'], 'noise': 0.2},
    'mo': {'ramp': ['#1e0806', '#2a0b08', '#360f0a', '#43130c', '#50180e', '#5d1d11', '#6a2314', '#782917'], 'noise': 0.2},
    'gl': {'ramp': ['#a8300c', '#c83e10', '#e05016', '#f0641e', '#ff7a2a', '#ff9638', '#ffb44a', '#ffc860'], 'noise': 0.3, 'glow': True},
    'cl': {'ramp': ['#000000'] * 8, 'pat': 'clear'},
}
P = {
    'k': '#0e0c0b', 'd': '#1b1816', 's': '#2a2521', 'S': '#3d3630',
    'a': '#8a857c', 'A': '#b4afa5', 'W': '#e2dfd6', 'w': '#c1beb3',
    'r': '#2d1d13', 'R': '#4f3522', 'q': '#6a4a31',
    'e': '#e05016', 'E': '#ff8a2a', 'Y': '#ffc860',
    'm': '#43130c', 'M': '#6a2314', 'o': '#c87a2a', 'O': '#ffd27a',
}


def paint(box, face, fn, glow=''):
    """面の大きさ（ppu=2）を道具から引いて fn(x, y, w, h) -> 字 で絵を作る（大きさが合わずに切られることがない）"""
    w, h = face_wh(box, PPU)[FACES.index(face)]
    box.art[face] = ([''.join(fn(x, y, w, h) for x in range(w)) for y in range(h)], P, glow)
    return box


def band(z):
    """灰白の帯: 全体の z で決めるので、背と脇の帯がつながる（16 単位ごとに幅 3 単位）"""
    return (z + 64) % 10 < 3.4


def banded(box, sides=True, top=True):
    """背（上の面）に横の帯、脇の面に背から下りる帯（下へ行くほど細くなり、腹の手前で切れる）"""
    z0, z1 = box.frm[2], box.to[2]
    if top:
        paint(box, 'up', lambda x, y, w, h: ('A' if (x + y) % 5 else 'a') if band(z0 + (y + 0.5) / PPU) else '.')
    if sides:
        def west(x, y, w, h, zf=lambda x, w: z0 + (x + 0.5) / PPU):
            z = zf(x, w)
            if band(z) and y < h * 0.7 - (1 if band(z - 0.5) != band(z + 0.5) else 0):
                return 'A' if y < 2 else 'a'
            if y == h - 1:
                return 'd'
            return '.'
        paint(box, 'west', west)
        paint(box, 'east', lambda x, y, w, h: west(x, y, w, h, zf=lambda x, w: z1 - (x + 0.5) / PPU))
    return box


def lump(name, bone, cx, cz, y0, w, d, hgt, rot=(0, 0, 0)):
    """冷えた溶岩の塊: 広い根の板 + 狭い上の板。根の板の下の縁が熾の継ぎ目（両脇と前後）"""
    seam = lambda x, y, w_, h: 'E' if y == h - 1 and x % 3 else ('e' if y == h - 1 or (y == h - 2 and x % 4 == 1) else ('q' if y == 0 else '.'))
    base = Box(name + 'a', bone, [cx - w / 2, y0 - 0.6, cz - d / 2], [cx + w / 2, y0 + hgt * 0.55, cz + d / 2], 'rk',
               rot=list(rot), pivot=[cx, y0, cz])
    for f in ('north', 'south', 'east', 'west'):
        paint(base, f, seam, 'eE')
    top = Box(name + 'b', bone, [cx - w * 0.32, y0 + hgt * 0.5, cz - d * 0.34], [cx + w * 0.32, y0 + hgt, cz + d * 0.34], 'rk',
              rot=list(rot), pivot=[cx, y0, cz])
    paint(top, 'up', lambda x, y, w_, h: 'q' if y == 0 or x == 0 else ('r' if (x + y) % 4 == 0 else '.'))
    return [base, top]


# ---------------------------------------------------------------- 頭
UPPER_TEETH = ['W.W.W.W.W.W.W', 'w.W.w.W.w.W.w']


def head():
    b = []
    skull = Box('skull', 'head', [-8.2, 14.6, -36.5], [8.2, 20.2, -22.5], 'sk', rot=[-4, 0, 0], pivot=[0, 16, -22.5])
    banded(skull, sides=False)
    paint(skull, 'down', lambda x, y, w, h: 'm' if (x + y) % 4 else 'M')
    snout = Box('snout', 'head', [-6.6, 13.4, -41.0], [6.6, 18.6, -36.0], 'sk')
    paint(snout, 'north', lambda x, y, w, h: 'W' if y == h - 1 else ('k' if y == 3 and x in (3, 4, w - 4, w - 5) else ('S' if y == 0 else '.')))
    lip = lambda x, y, w, h: 'W' if y == h - 1 else ('A' if y == 0 and x % 4 == 0 else '.')
    paint(snout, 'west', lip)
    paint(snout, 'east', lip)
    paint(snout, 'up', lambda x, y, w, h: 'S' if y == 0 else ('A' if band(-41 + (y + 0.5) / PPU) else '.'))
    paint(snout, 'down', lambda x, y, w, h: 'm')
    b += [skull, snout]
    # 頬・首の付け根（下あごの蝶番の上と後ろ）
    jowl = Box('jowl', 'head', [-9.4, 10.6, -28.5], [9.4, 18.6, -19.0], 'sk')
    banded(jowl)
    b.append(jowl)
    # 唇の縁の白い線（上あごの脇。左右）と上の歯（透ける板）
    lipl = Box('lip_l', 'head', [-7.0, 13.0, -40.4], [-6.0, 14.4, -28.0], 'cw')
    b += [lipl, mirror(lipl, 'lip_r')]
    tf = Box('teeth_up_f', 'head', [-6.0, 12.2, -40.6], [6.0, 13.4, -40.6], 'cl', rim=False)
    paint(tf, 'north', lambda x, y, w, h: 'W' if x % 3 == 0 else ('w' if x % 3 == 1 and y == 0 else ' '))
    paint(tf, 'south', lambda x, y, w, h: 'W' if x % 3 == 0 else ('w' if x % 3 == 1 and y == 0 else ' '))
    ts = Box('teeth_up_l', 'head', [-6.3, 12.2, -40.0], [-6.3, 13.4, -29.0], 'cl', rim=False)
    paint(ts, 'west', lambda x, y, w, h: 'W' if x % 3 == 0 else ('w' if x % 3 == 1 and y == 0 else ' '))
    paint(ts, 'east', lambda x, y, w, h: 'W' if x % 3 == 0 else ('w' if x % 3 == 1 and y == 0 else ' '))
    b += [tf, ts, mirror(ts, 'teeth_up_r')]
    # 眉の溶岩の板と目（小さく暗い琥珀。光らない）
    brow = Box('brow_l', 'head', [-8.8, 19.6, -34.0], [-3.4, 21.8, -26.5], 'rk', rot=[-8, 0, 6], pivot=[-6, 20, -30])
    paint(brow, 'west', lambda x, y, w, h: 'e' if y == h - 1 and x % 2 else ('q' if y == 0 else '.'), 'e')
    paint(brow, 'east', lambda x, y, w, h: 'e' if y == h - 1 and x % 2 else ('q' if y == 0 else '.'), 'e')
    paint(brow, 'north', lambda x, y, w, h: 'e' if y == h - 1 and x % 2 else ('q' if y == 0 else '.'), 'e')
    b += [brow, mirror(brow, 'brow_r')]
    eye = Box('eye_l', 'head', [-8.6, 17.4, -33.2], [-7.4, 19.2, -30.6], 'sk')
    paint(eye, 'west', lambda x, y, w, h: 'O' if (x, y) == (1, 1) else ('o' if y >= 1 and 0 < x < w - 1 else 'k'))
    b += [eye, mirror(eye, 'eye_r')]
    # 眉の角: 左は長く後ろへ反る、右は折れて短い（非対称）
    b.append(seg('horn_l', 'head', (-6.6, 21.0, -28.4), (-9.4, 24.6, -20.6), 2.4, 2.4, 'rk'))
    b.append(seg('horn_r', 'head', (6.6, 21.0, -28.4), (7.6, 22.8, -25.4), 2.4, 2.4, 'rk'))
    b.append(Box('horn_r_stub', 'head', [6.6, 22.2, -26.4], [8.6, 23.4, -24.4], 'rk'))  # 折れ口
    # 頭の上の溶岩の板（首の背へ続く列の始まり）
    b += lump('hlump0', 'head', 0, -24.5, 19.6, 7.0, 5.0, 3.6, (-6, 4, 0))
    # 喉の奥の熾（口を開けたときだけ見える）
    b.append(Box('throat', 'head', [-3.6, 12.0, -30.0], [3.6, 14.2, -27.6], 'gl'))
    return b


def jaw():
    b = []
    j = Box('jaw_main', 'jaw', [-6.4, 8.8, -40.2], [6.4, 12.2, -27.4], 'sk')
    paint(j, 'up', lambda x, y, w, h: 'W' if x in (0, w - 1) or y == 0 else ('M' if x in (w // 2 - 1, w // 2) and y > 2 else 'm'))
    paint(j, 'north', lambda x, y, w, h: 'W' if y == 0 else ('a' if y == h - 1 else '.'))
    paint(j, 'west', lambda x, y, w, h: 'W' if y == 0 else ('A' if band(-40.2 + (x + 0.5) / PPU) and y < h - 2 else '.'))
    paint(j, 'east', lambda x, y, w, h: 'W' if y == 0 else ('A' if band(-27.4 - (x + 0.5) / PPU) and y < h - 2 else '.'))
    paint(j, 'down', lambda x, y, w, h: 'a' if (x + y) % 3 else 'A')
    b.append(j)
    tf = Box('teeth_lo_f', 'jaw', [-5.6, 12.2, -39.6], [5.6, 13.4, -39.6], 'cl', rim=False)
    paint(tf, 'north', lambda x, y, w, h: 'W' if x % 3 == 1 else ('w' if x % 3 == 2 and y == h - 1 else ' '))
    paint(tf, 'south', lambda x, y, w, h: 'W' if x % 3 == 1 else ('w' if x % 3 == 2 and y == h - 1 else ' '))
    ts = Box('teeth_lo_l', 'jaw', [-5.9, 12.2, -39.0], [-5.9, 13.4, -29.0], 'cl', rim=False)
    paint(ts, 'west', lambda x, y, w, h: 'W' if x % 3 == 1 else ' ')
    paint(ts, 'east', lambda x, y, w, h: 'W' if x % 3 == 1 else ' ')
    b += [tf, ts, mirror(ts, 'teeth_lo_r')]
    chin = Box('chin', 'jaw', [-5.0, 8.2, -38.0], [5.0, 8.8, -29.0], 'bl')
    b.append(chin)
    return b


# ---------------------------------------------------------------- 胴
def body():
    b = []
    chest = banded(Box('chest', 'body', [-10.6, 8.4, -21.0], [10.6, 22.4, -6.0], 'sk', rot=[-5, 0, 0], pivot=[0, 15, -6]))
    waist = banded(Box('waist', 'body', [-10.0, 7.8, -7.0], [10.0, 20.4, 8.0], 'sk', rot=[-4, 0, 0], pivot=[0, 14, 8]))
    hips = banded(Box('hips', 'body', [-10.4, 7.6, 7.0], [10.4, 18.8, 20.0], 'sk', rot=[3, 0, 0], pivot=[0, 13, 7]))
    belly = Box('belly', 'body', [-8.4, 6.4, -19.0], [8.4, 8.0, 18.5], 'bl')
    paint(belly, 'down', lambda x, y, w, h: 'A' if y % 4 == 0 else '.')
    neck = banded(Box('neck', 'body', [-8.6, 9.4, -25.0], [8.6, 20.4, -19.0], 'sk', rot=[-10, 0, 0], pivot=[0, 15, -19]))
    b += [chest, waist, hips, belly, neck]
    # 背骨の溶岩の塊の列（前ほど大きい）。肩は左だけ大きな岩塊（非対称）
    row = [(-21.0, 21.4, 7.0, 5.0, 4.2, (-6, -5, 0)), (-14.5, 23.0, 9.0, 6.0, 5.6, (-4, 6, 0)), (-8.0, 22.4, 8.0, 5.6, 4.8, (2, -4, 0)),
           (-1.5, 20.8, 7.4, 5.4, 4.4, (-3, 5, 0)), (5.0, 20.0, 6.8, 5.0, 4.0, (3, -6, 0)), (11.5, 19.0, 6.2, 4.8, 3.6, (-2, 4, 0)),
           (17.5, 18.2, 5.6, 4.4, 3.2, (4, -3, 0))]
    for i, (z, y, w, d, h, r) in enumerate(row):
        b += lump(f'blump{i}', 'body', 0, z, y, w, d, h, r)
    b += lump('shoulder_l', 'body', -7.0, -14.0, 20.0, 7.6, 8.6, 6.4, (-6, 12, 14))
    b += lump('shoulder_r', 'body', 7.6, -12.0, 19.4, 4.6, 5.0, 3.2, (4, -8, -12))
    return b


# ---------------------------------------------------------------- 脚（横へ張り出す）
def claw_row(tag, bone, fx, fz, out):
    """足の先の 4 本の白い爪（前へ、外へ少し開く）"""
    b = []
    for i, dx in enumerate((-2.4, -0.8, 0.8, 2.4)):
        x = fx + dx
        c = seg(f'{tag}_cl{i}', bone, (x, 1.0, fz - 0.6), (x + out * (i - 1.5) * 0.5, 0.3, fz - 3.6), 1.3, 1.2, 'cw')
        b.append(c)
    return b


def leg(tag, bone, s, sh, elbow, wrist, foot_z):
    """s: 外側の符号。sh: 付け根、elbow: 肘（横へ張り出し付け根より高い）、wrist: 手首（地の近く）"""
    up = seg(f'{tag}_up', bone, sh, elbow, 6.2, 6.6, 'sk')
    banded(up, sides=False, top=False)
    paint(up, 'up', lambda x, y, w, h: 'A' if x % 8 < 2 else '.')
    knob = Box(f'{tag}_kn', bone, [elbow[0] - 3.2, elbow[1] - 3.2, elbow[2] - 3.2], [elbow[0] + 3.2, elbow[1] + 3.0, elbow[2] + 3.2], 'sk')
    paint(knob, 'up', lambda x, y, w, h: 'A' if y in (5, 6) else '.')
    fore = seg(f'{tag}_lo', bone, elbow, wrist, 4.6, 4.8, 'sk')
    paint(fore, 'up', lambda x, y, w, h: 'a' if x % 7 < 2 else '.')
    fx, fz = wrist[0] + s * 0.8, foot_z
    foot = Box(f'{tag}_ft', bone, [fx - 3.4, 0.0, fz - 1.0], [fx + 3.4, 2.8, wrist[2] + 2.4], 'sk')
    paint(foot, 'up', lambda x, y, w, h: 'A' if y == 0 else ('a' if x % 3 == 0 and y < 3 else '.'))
    paint(foot, 'north', lambda x, y, w, h: 'A' if y == 0 else '.')
    return [up, knob, fore, foot] + claw_row(tag, bone, fx, fz - 0.6, s)


def legs():
    b = []
    b += leg('fore_l', 'fore_l', 1, (9.0, 14.0, -14.4), (17.0, 14.6, -15.0), (21.0, 2.6, -19.6), -22.2)
    b += leg('hind_l', 'hind_l', 1, (9.0, 13.4, 14.4), (17.4, 14.0, 15.6), (21.4, 2.6, 19.6), 17.4)
    out = []
    for x in b:
        out += [x, mirror(x, x.name.replace('_l', '_r', 1), x.bone.replace('_l', '_r'))]
    return out


# ---------------------------------------------------------------- 尾
def tail():
    b = []
    t1 = banded(Box('tail1', 'tail', [-7.4, 8.2, 19.0], [7.4, 18.6, 32.0], 'sk', rot=[4, 0, 0], pivot=[0, 13.7, 20.8]))
    t2 = banded(Box('tail2a', 'tail', [-5.8, 8.2, 31.0], [5.8, 16.0, 42.6], 'sk', rot=[5, 0, 0], pivot=[0, 13.7, 20.8]))
    t3 = banded(Box('tail3', 'tail2', [-4.2, 8.6, 41.0], [4.2, 14.4, 52.4], 'sk', rot=[4, 0, 0], pivot=[0, 11.8, 41.6]))
    t4 = banded(Box('tail4', 'tail2', [-2.8, 9.0, 51.6], [2.8, 12.8, 59.6], 'sk', rot=[6, 0, 0], pivot=[0, 11.8, 41.6]))
    b += [t1, t2, t3, t4]
    for i, (z, y, w, d, h, bone) in enumerate(((25.0, 18.0, 5.2, 4.4, 3.0, 'tail'), (36.5, 15.2, 4.2, 4.0, 2.6, 'tail'),
                                               (46.5, 13.6, 3.4, 3.6, 2.2, 'tail2'))):
        b += lump(f'tlump{i}', bone, 0, z, y, w, d, h, (6, (-1) ** i * 5, 0))
    # 尾の先の岩の瘤（右へ寄せる。非対称）
    b += lump('club', 'tail2', 0.8, 59.6, 9.6, 6.2, 5.4, 4.6, (4, 14, 8))
    club_lo = Box('club_lo', 'tail2', [-2.2, 8.4, 57.4], [3.8, 10.2, 62.2], 'rk', rot=[4, 14, 8], pivot=[0.8, 9.6, 59.6])
    b.append(club_lo)
    return b


def model():
    return head() + jaw() + body() + legs() + tail()


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    r = build(model(), MATS, BONES, out / 'ash_lizard_F.geo.json', out / 'ash_lizard_F.png', PPU,
              'geometry.ash_lizard_lowpoly', glow_png=out / 'ash_lizard_glow.png')
    print(r)
