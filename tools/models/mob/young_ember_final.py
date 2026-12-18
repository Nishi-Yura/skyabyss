# -*- coding: utf-8 -*-
"""余燼の仔（young_ember）の箱の模型のラフ（12/02、手順 1。組 ember08）。
  python -I tools/models/mob/young_ember_final.py <出力フォルダ>
余燼の巨神（皮が岩になる火蜥蜴）の子。呼び鈴で現れ、パーティ 6 人を背の鞍に乗せて地面を駆け、溶岩を渡る乗り物（doc 28・09、YoungKind.EMBER）。
座標は geo のまま（骨 root が Y に 180° 回るので、ここでは頭が +Z、尾が -Z）。1 単位 = 2 画素。鞍の上面は平らな y 40（席は x ±16・z 0 と ±32）。
形: 体の半分近い丸く大きな頭（子どもの比率）と短い鼻先・小さな目と岩の眉・頭の上に生えかけの殻の瘤 3 つ・首を持ち上げ尾は垂れて -X へ曲がる・
横へ張り出す太く短い山椒魚の脚・脇腹と尾の背に親ゆずりの黒い殻の板の列・背には親の背を写した玄武岩の鞍（6 席の凝灰岩の座）と前の殻の握り。
色: 赤茶の肌 + 脇の灰茶の帯と暗い斑（山椒魚の模様）/ 腹は温い凝灰岩の色 / 殻は黒い玄武岩に明るい縁 / 指先・歯は骨の白。
光る所は胸の窪みの燠の心臓（骨 core。脈打って大きさが変わる）と、そこから胸の殻へ走る短い熱の筋だけ。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror, build  # noqa: E402
from ash_kit import draw as _draw, check, rod_x, rod_z  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/young_ember_lowpoly.geo.json'
PPU = 2

MATS = {
    'sk': {'ramp': ['#2a1410', '#3a1c15', '#4b251b', '#5d2f21', '#703a28', '#83462f', '#965337', '#a86142'], 'pat': 'plain', 'noise': 0.35},
    'gb': {'ramp': ['#2a2522', '#36302c', '#433c37', '#514943', '#5f564f', '#6e645c', '#7d736a', '#8d8279'], 'pat': 'plain', 'noise': 0.5},
    'bl': {'ramp': ['#5c4c3e', '#6d5b4b', '#7f6b59', '#917c68', '#a38d78', '#b49e88', '#c4ae98', '#d3bfaa'], 'pat': 'plain', 'noise': 0.3},
    'sh': {'ramp': ['#0c0c0e', '#131315', '#1a1a1d', '#222226', '#2b2b30', '#35353b', '#414148', '#4e4e57'], 'pat': 'stone', 'noise': 0.4},
    'tf': {'ramp': ['#4a3f36', '#584b40', '#66574b', '#756457', '#847163', '#937f70', '#a28d7d', '#b09b8a'], 'pat': 'stone', 'noise': 0.3},
    'bn': {'ramp': ['#6b6352', '#857c69', '#9f9681', '#b8b09a', '#cdc6b0', '#ddd7c3', '#ebe6d5', '#f7f3e6'], 'pat': 'plain', 'noise': 0.2},
    'vd': {'ramp': ['#080506', '#0b0708', '#0e090a', '#120b0c', '#150d0e', '#180f10', '#1b1112', '#1e1314'], 'pat': 'plain', 'noise': 0.1},
    'mo': {'ramp': ['#2a0705', '#3a0b07', '#4a1009', '#5a150c', '#6b1a0f', '#7c2013', '#8d2617', '#9e2d1b'], 'pat': 'plain', 'noise': 0.3},
    'em': {'ramp': ['#8a2205', '#a83308', '#c8480c', '#e26412', '#f5831c', '#ffa532', '#ffc75c', '#ffe59a'], 'pat': 'plain', 'noise': 1.0, 'glow': True},
}
P = {
    'k': '#0c0c0e', 'K': '#1a1a1d', 'q': '#2b2b30', 'Q': '#4e4e57', 'L': '#6a6a74',
    's': '#4b251b', 'S': '#703a28', 'z': '#965337', 'g': '#514943', 'G': '#6e645c',
    'p': '#a38d78', 'P': '#c4ae98', 't': '#66574b', 'T': '#937f70',
    'b': '#f7f3e6', 'B': '#b8b09a', 'r': '#4a1009', 'R': '#7c2013',
    'e': '#e26412', 'E': '#ffc75c', 'y': '#ffe59a',
}
GLOW = 'eEy'


def draw(b, f, fn, glow=''):
    return _draw(b, f, fn, P, glow)


def plate_face(x, y, w, h):
    """殻の板: 明るい上の縁と外の縁、内は暗い玄武岩、下の縁は影"""
    if y == 0:
        return 'L'
    if y == h - 1:
        return 'k'
    if x in (0, w - 1):
        return 'Q'
    return 'q' if (x + y * 2) % 7 else 'K'


def flank_band(x, y, w, h):
    """脇腹: 上は赤茶、真ん中に灰茶の帯、下は腹へ明るく"""
    f = y / max(1, h - 1)
    if f < 0.08:
        return 'z'
    if 0.35 < f < 0.55:
        return 'G' if (x // 3 + y) % 5 == 0 else 'g'
    if f >= 0.82:
        return 'p'
    # 山椒魚の斑: 帯の上に、間をあけて並ぶ 4×3 の暗い斑（乱数でなく並び）
    if 0.12 < f < 0.32 and (x % 14) < 4 and ((y + (x // 14) * 3) % 8) < 3:
        return 's'
    return '.'


def body():
    b = []
    torso = Box('torso', 'body', [-30, 18, -54], [30, 38, 54], 'sk')
    draw(torso, 'east', flank_band)
    draw(torso, 'west', flank_band)
    # 胸の前の面: 真ん中の窪みの奥（心臓の後ろ）は暗い赤
    draw(torso, 'south', lambda x, y, w, h: 'r' if abs(x - w / 2) < 14 and 8 < y < h - 4 else ('p' if y >= h - 6 else '.'))
    belly = Box('belly', 'body', [-26, 15.5, -46], [26, 19, 48], 'bl')
    hips = Box('haunch_wide', 'body', [-33, 18, -48], [33, 32, -26], 'sk')
    shoulder = Box('shoulder_wide', 'body', [-33, 21, 26], [33, 36, 50], 'sk')
    for x in (hips, shoulder):
        draw(x, 'east', flank_band)
        draw(x, 'west', flank_band)
    b += [torso, belly, hips, shoulder]
    # 脇腹の殻の板（左 +X。少し外へ傾け、前から後ろへ大小を変える）
    for i, (z0, z1, y0, y1, rz) in enumerate(((22, 46, 26, 37, 14), (-4, 20, 25, 38, 18), (-30, -6, 25, 37, 14), (-50, -32, 24, 34, 10))):
        pl = Box(f'flank_plate{i}_l', 'body', [29.0, y0, z0], [33.0, y1, z1], 'sh', rot=[0, 0, -rz], pivot=[30.0, y1, (z0 + z1) / 2])
        draw(pl, 'east', plate_face)
        b.append(pl)
    # 胸の殻の囲い（心臓の窪み。core が脈打っても当たらないよう 1.5 単位あける）。前の縁に心臓から走る熱の筋
    for nm, x0, x1 in (('chest_frame_l', 7.0, 15.0),):
        fr = Box(nm, 'body', [x0, 19, 62], [x1, 37, 77], 'sh')

        def frame_face(x, y, w, h):
            if x == 0 and 6 <= y <= h - 8:
                return 'E'
            if x == 1 and 8 <= y <= h - 10 and y % 3 == 0:
                return 'e'
            return plate_face(x, y, w, h)
        draw(fr, 'south', frame_face, GLOW)
        b.append(fr)
    bot = Box('chest_floor', 'body', [-15, 17, 60], [15, 21.5, 77], 'sh')
    draw(bot, 'south', lambda x, y, w, h: plate_face(x, y, w, h))
    draw(bot, 'up', lambda x, y, w, h: 'r' if 14 <= x < w - 14 and y < h - 2 else 'K')
    throat = Box('throat', 'body', [-10, 20, 54], [10, 38, 63], 'mo')
    b += [bot, throat]
    out = []
    for x in b:
        out.append(x)
        if x.name.endswith('_l'):
            out.append(mirror(x, x.name[:-2] + '_r'))
    return out


def saddle():
    """親の背を写した玄武岩の鞍。上面は平らな y 40。6 席は凝灰岩の座を絵で描く（出っ張らない）"""
    b = []
    slab = Box('saddle_slab', 'saddle', [-25, 36.5, -44], [25, 40, 44], 'sh')

    def top(x, y, w, h):
        # 上の面: x は -X→+X、y は z の向き。席 = x ±16・z 0 と ±32 を中心に 18×18 の座
        X = (x + 0.5) / 2 - 25
        Z = 44 - (y + 0.5) / 2
        for sx in (-16, 16):
            for sz in (-32, 0, 32):
                if abs(X - sx) < 8.5 and abs(Z - sz) < 8.5:
                    if abs(X - sx) > 7.5 or abs(Z - sz) > 7.5:
                        return 't'
                    return 'T' if (x // 2 + y // 2) % 4 else 'p'
        if x in (0, w - 1) or y in (0, h - 1):
            return 'L'
        return 'q' if (x // 6 + y // 6) % 2 else 'K'
    draw(slab, 'up', top)
    b.append(slab)
    # 縁の殻（席の外: |x| >= 24.5、|z| >= 42）
    for i, (z0, z1, hgt) in enumerate(((-40, -14, 3.6), (-12, 12, 4.6), (14, 40, 3.6))):
        rim = Box(f'saddle_rim{i}_l', 'saddle', [24.5, 37, z0], [28.5, 40 + hgt, z1], 'sh', rot=[0, 0, -10], pivot=[26, 37, (z0 + z1) / 2])
        draw(rim, 'east', plate_face)
        draw(rim, 'west', plate_face)
        b.append(rim)
    grip = Box('saddle_grip', 'saddle', [-12, 38, 43], [12, 48, 48], 'sh', rot=[-14, 0, 0], pivot=[0, 38, 45])
    draw(grip, 'north', plate_face)
    draw(grip, 'south', plate_face)
    tailrim = Box('saddle_back', 'saddle', [-20, 37, -48], [20, 43, -43.5], 'sh', rot=[12, 0, 0], pivot=[0, 37, -45])
    draw(tailrim, 'north', plate_face)
    b += [grip, tailrim]
    out = []
    for x in b:
        out.append(x)
        if x.name.endswith('_l'):
            out.append(mirror(x, x.name[:-2] + '_r'))
    return out


def core():
    c = Box('core_heart', 'core', [-4.5, 23.5, 66], [4.5, 32.5, 74], 'em')
    fn = lambda x, y, w, h: 'y' if 4 <= x < w - 4 and 4 <= y < h - 4 else ('E' if (x + y) % 3 else 'e')
    for f in ('south', 'east', 'west', 'up', 'north'):
        draw(c, f, fn, GLOW)
    return [c]


def neck_head():
    b = []
    nk = rod_x('neck', 'neck', (0, 33, 48), (0, 53, 80), 30, 20, 'sk')
    b.append(nk)
    nk2 = rod_x('neck_ridge', 'neck', (0, 41, 50), (0, 60, 74), 18, 6, 'sh')
    b.append(nk2)
    # 頭: 丸く大きな頭（子どもの比率）
    hd = Box('head_main', 'head', [-23, 46, 68], [23, 68, 100], 'sk')

    def head_side(x, y, w, h):
        # 東西の面の x は z の向き。前の下に口の線（明るい唇）
        if y == h - 1:
            return 'P'
        if y == h - 2:
            return 'k'
        return flank_band(x, y + 4, w, h + 8)
    draw(hd, 'east', head_side)
    draw(hd, 'west', head_side)
    draw(hd, 'south', lambda x, y, w, h: 'P' if y == h - 1 else ('k' if y == h - 2 else ('z' if y == 0 else '.')))
    cap = Box('head_cap', 'head', [-18, 68, 72], [18, 71, 96], 'sk')
    snout = Box('snout', 'head', [-18, 46, 99], [18, 60, 107], 'sk')
    draw(snout, 'south', lambda x, y, w, h: 'P' if y == h - 1 else ('k' if y == h - 2 else (
        'K' if y in (5, 6) and (abs(x - 8) <= 1 or abs(x - (w - 9)) <= 1) else '.')))
    draw(snout, 'east', lambda x, y, w, h: 'P' if y == h - 1 else ('k' if y == h - 2 else '.'))
    draw(snout, 'west', lambda x, y, w, h: 'P' if y == h - 1 else ('k' if y == h - 2 else '.'))
    b += [hd, cap, snout]
    # 目（左 +X）: 小さく黒い目に明るい縁、その上に岩の眉の板
    eye = Box('eye_l', 'head', [22.4, 57, 88], [24.0, 63, 95], 'vd')
    draw(eye, 'east', lambda x, y, w, h: 'b' if (x, y) in ((w - 3, 2), (w - 4, 2)) else ('B' if x in (0, w - 1) or y in (0, h - 1) else 'k'))
    brow = Box('brow_l', 'head', [15, 63, 84], [25, 67, 98], 'sh', rot=[0, 0, -14], pivot=[20, 63, 91])
    draw(brow, 'east', plate_face)
    draw(brow, 'south', plate_face)
    b += [eye, brow]
    # 頭の上の生えかけの殻の瘤（真ん中は大きく、左右は小さく後ろへ）
    for i, (x, z, s, hg, rx) in enumerate(((0, 86, 7, 8, -20), (10, 80, 5, 6, -28))):
        nub = Box(f'nub{i}_l', 'head', [x - s / 2, 69, z - s / 2], [x + s / 2, 69 + hg, z + s / 2], 'sh', rot=[rx, 0, 0], pivot=[x, 69, z])
        draw(nub, 'south', plate_face)
        draw(nub, 'north', plate_face)
        b.append(nub)
    b.append(Box('nub_back', 'head', [-3, 68, 71], [3, 74, 77], 'sh', rot=[-30, 0, 0], pivot=[0, 68, 74]))
    # 下あご（jaw の支点 0,46,88）: 明るい唇の線と小さな白い歯
    jw = Box('jaw_low', 'jaw', [-19, 38, 78], [19, 46.5, 106], 'sk')
    draw(jw, 'south', lambda x, y, w, h: 'P' if y == 0 else ('p' if y >= h - 3 else '.'))
    draw(jw, 'up', lambda x, y, w, h: 'R' if 2 <= x < w - 2 and y >= 2 else 'P')
    draw(jw, 'down', lambda x, y, w, h: 'p')
    chin = Box('jaw_throat', 'jaw', [-15, 35, 76], [15, 38.5, 100], 'bl')
    b += [jw, chin]
    for i, x in enumerate((-13, -6, 6, 13)):
        b.append(Box(f'tooth{i}', 'jaw', [x - 1, 46.5, 103.5], [x + 1, 48.5, 105.5], 'bn'))
    out = []
    for x in b:
        out.append(x)
        if x.name.endswith('_l'):
            out.append(mirror(x, x.name[:-2] + '_r'))
    return out


def tail():
    b = []
    t1 = rod_x('tail1', 'tail', (0, 30, -48), (0, 22, -84), 26, 18, 'sk')
    draw(t1, 'east', lambda x, y, w, h: flank_band(x, y, w, h))
    draw(t1, 'west', lambda x, y, w, h: flank_band(x, y, w, h))
    b.append(t1)
    # 尾の先: 垂れて -X へずれる（2 段）
    t2 = rod_x('tail2', 'tail2', (-3, 23, -80), (-3, 16, -104), 18, 13, 'sk')
    t3 = rod_x('tail3', 'tail2', (-7, 17, -100), (-7, 13, -122), 11, 8, 'sk')
    b += [t2, t3]
    # 尾の背の殻の板の列（先まで、だんだん小さく）
    for i, (x, y, z, s, bone) in enumerate(((0, 38, -54, 7, 'tail'), (0, 35, -64, 6, 'tail'), (0, 32, -74, 5.4, 'tail'),
                                           (-3, 29, -84, 4.6, 'tail2'), (-3, 26.6, -93, 4, 'tail2'), (-7, 22, -104, 3.4, 'tail2'),
                                           (-7, 20.4, -113, 2.8, 'tail2'))):
        pl = Box(f'tail_plate{i}', bone, [x - 1.6, y - 3, z - s], [x + 1.6, y + s * 0.8, z + s * 0.4], 'sh',
                 rot=[24, 0, 0], pivot=[x, y - 3, z])
        draw(pl, 'east', plate_face)
        draw(pl, 'west', plate_face)
        b.append(pl)
    return b


def legs():
    b = []
    for tag, z, bone in (('fl', 40, 'leg_fl'), ('bl', -40, 'leg_bl')):
        fwd = 4 if z > 0 else -2
        b.append(Box(f'{tag}_hip', bone, [22, 16, z - 8], [32, 30, z + 8], 'sk'))
        up = rod_z(f'{tag}_upper', bone, (28, 24, z), (42, 17, z), 13, 11, 'sk')
        draw(up, 'up', lambda x, y, w, h: 'z' if y in (0, h - 1) else '.')
        b.append(up)
        b.append(Box(f'{tag}_elbow_plate', bone, [37, 18, z - 6], [46, 27, z + 6], 'sh', rot=[0, 0, -20], pivot=[42, 22, z]))
        lo = rod_z(f'{tag}_lower', bone, (42, 20, z + fwd), (44, 3, z + fwd), 10, 9, 'sk')
        b.append(lo)
        ft = Box(f'{tag}_foot', bone, [37, 0, z + fwd - 7], [50, 4, z + fwd + 7], 'sk')
        draw(ft, 'up', lambda x, y, w, h: 'z' if x in (0, w - 1) or y in (0, h - 1) else '.')
        b.append(ft)
        for i, (dx, dz) in enumerate(((-4.5, 1), (-1.2, 2.2), (2.2, 2.2), (5.4, 0.6))):
            cx = 43.5 + dx
            cz = z + fwd + 7 + dz - 2
            b.append(Box(f'{tag}_toe{i}', bone, [cx - 1.6, 0, cz - 2], [cx + 1.6, 3.2, cz + 2.6], 'sk'))
            b.append(Box(f'{tag}_claw{i}', bone, [cx - 1.1, 0, cz + 2.4], [cx + 1.1, 2.0, cz + 4.4], 'bn'))
    out = []
    for x in b:
        out.append(x)
        out.append(mirror(x, x.name + '_m', x.bone[:-1] + 'r'))
    return out


def model():
    return body() + saddle() + core() + neck_head() + tail() + legs()


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    m = model()
    check(m, MATS)
    r = build(m, MATS, BONES, out / 'young_ember_F.geo.json', out / 'young_ember_F.png', PPU,
              'geometry.young_ember_lowpoly', glow_png=out / 'young_ember_glow.png')
    print(r)
