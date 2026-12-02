# -*- coding: utf-8 -*-
"""羽守（feather_warden）の箱の模型（12/02、手順 1 のラフ）。
  python -I tools/models/mob/feather_warden_final.py <出力フォルダ>
雷翼の背（storm_back）の敵。外套を広げたまま空洞になった風の民の番人で、凪は歩いて番をし、嵐で外套を広げて跳び、一直線に突っ込む（doc 12 §5.1、FeatherWarden）。
設計は前 -Z で書き、最後に zflip で前を +Z に返す（root が 180°。前のメッシュも腕と鉤槍が +Z）。1 単位 = 2 画素。骨は今の geo のまま。
形: 大きな銅の鷲兜（前へ張り出す鉤の嘴の庇・左右の頬当て・後ろへ流れる銅と灰青の冠羽・頂の避雷針。兜の奥は空で黒い）・
六角の銅の胸当て・肩に重ねた羽の板の肩当て・背から地面近くまで垂れる灰青の羽の外套（左右 2 枚。突撃で翼のように開く）・
右手は鉤槍を握る拳（鉤槍 hooked_glaive は別の模型で、受け口 socket_main に付く）・左手は白い大きな鉤爪の籠手・脚は鳥の爪の鉄靴。
色: 鎧は銅 / 下の衣は暗い灰青 / 羽は灰青に白い先 / 籠手・靴は黒い鉄 / 爪は骨の白。
光る所は胸当ての真ん中を縦に走る稲妻の裂け目だけ（空洞に溜まった嵐がのぞく）。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror, build, seg, face_wh, FACES  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/feather_warden_lowpoly.geo.json'
PPU = 2

MATS = {
    'cu': {'ramp': ['#3e1d0c', '#5a2b13', '#783c1b', '#954f25', '#b06431', '#c87c40', '#dc9a58', '#ecbb7c'], 'pat': 'plain', 'noise': 0.35},
    'sl': {'ramp': ['#141920', '#1a2029', '#212833', '#29313e', '#323b49', '#3c4656', '#475264', '#535f73'], 'pat': 'plain', 'noise': 0.3},
    'fe': {'ramp': ['#1e2632', '#26303e', '#303b4b', '#3b4759', '#485568', '#566479', '#66758b', '#79899f'], 'pat': 'plain', 'noise': 0.25},
    'ir': {'ramp': ['#0e1014', '#14171c', '#1b1f25', '#22272e', '#2b3038', '#343a43', '#3e454f', '#49505b'], 'pat': 'plain', 'noise': 0.25},
    'bn': {'ramp': ['#5b5444', '#746c59', '#8e866f', '#a89f86', '#c0b89e', '#d5ceb5', '#e6e0ca', '#f4f0e0'], 'pat': 'plain', 'noise': 0.2},
    'vd': {'ramp': ['#050607', '#07080a', '#090a0d', '#0b0d10', '#0d0f13', '#101217', '#13161b', '#161a20'], 'pat': 'plain', 'noise': 0.1},
    'cl': {'ramp': ['#000000'] * 8, 'pat': 'clear'},
}

P = {
    'k': '#07080a', 'K': '#1b1f25', 'i': '#343a43',
    'c': '#5a2b13', 'C': '#954f25', 'm': '#b06431', 'o': '#dc9a58', 'O': '#ecbb7c',
    'f': '#26303e', 'F': '#3b4759', 's': '#566479', 'S': '#79899f', 'w': '#e8edf2', 'W': '#b9c4d0',
    'b': '#f4f0e0', 'B': '#a89f86',
    'g': '#9fd8ff', 'G': '#f0fbff',
}
GLOW = 'gG'


def wh(b, f):
    return dict(zip(FACES, face_wh(b, PPU)))[f]


def draw(b, f, fn, glow=''):
    w, h = wh(b, f)
    b.art[f] = ([''.join(fn(x, y, w, h) for x in range(w)) for y in range(h)], P, glow)


def zigzag_x(y, w):
    """胸の稲妻: 行ごとに真ん中から左右へ 2 画素ずつ振れる"""
    c = w // 2
    return c + (-1, 0, 1, 0)[(y // 2) % 4]


def breast(x, y, w, h):
    # 六角の胸当て: 縁を明るい線、内は暗めの銅、真ん中に稲妻の裂け目（光る）
    cut = max(0, 3 - y) if y < 3 else max(0, y - (h - 4))
    if x < cut or x >= w - cut:
        return 'k'
    if x == cut or x == w - 1 - cut or y == 0 or y == h - 1:
        return 'O'
    zx = zigzag_x(y, w)
    if x == zx:
        return 'G'
    if abs(x - zx) == 1:
        return 'g' if y % 2 == 0 else 'c'
    if x in (cut + 2, w - 3 - cut):
        return 'C'
    return 'm'


def feather_rows(x, y, w, h, tip=True):
    # 羽の段: 4 行ごとに下の縁を丸く（U の字）、最後の 2 行は白い先
    if tip and y >= h - 2:
        return 'w'
    # 羽の段: 5 行ごとに段の下の影（無地の段だけ。まだらにしない）
    return 'f' if y % 5 == 4 else 'F'


def zflip(boxes):
    """前後を返す（z を反転）。北と南の面を入れ替え、東西の面の絵は左右、上下の面の絵は行の順を返す（rib_archer_final と同じ）"""
    sw = {'north': 'south', 'south': 'north'}
    for x in boxes:
        x.frm, x.to = [x.frm[0], x.frm[1], -x.to[2]], [x.to[0], x.to[1], -x.frm[2]]
        if x.pivot is not None:
            x.pivot = [x.pivot[0], x.pivot[1], -x.pivot[2]]
        if x.rot is not None:
            x.rot = [-x.rot[0], -x.rot[1], x.rot[2]]
        art = {}
        for f, (lines, pal, gl) in x.art.items():
            if f in ('up', 'down'):
                lines = lines[::-1]
            else:
                lines = [ln[::-1] for ln in lines]
            art[sw.get(f, f)] = (lines, pal, gl)
        x.art = art
        x.tiles = [(tuple(sw.get(f, f) for f in fs), ln, pal, g, y0) for fs, ln, pal, g, y0 in x.tiles]
    return boxes


def pair(boxes, src='_r', dst='_l'):
    """右（-X）の箱に左（+X）の鏡を足す。骨の名前も _r → _l"""
    out = []
    for x in boxes:
        out.append(x)
        if x.name.endswith(src):
            bone = x.bone[:-2] + dst if x.bone.endswith(src) else x.bone
            out.append(mirror(x, x.name[:-2] + dst, bone))
    return out


def body():
    b = []
    hips = Box('hips', 'body', [-4.6, 10.4, -2.8], [4.6, 14.4, 2.8], 'sl')
    belt = Box('belt', 'body', [-4.9, 13.4, -3.3], [4.9, 15.0, 3.1], 'ir')
    draw(belt, 'north', lambda x, y, w, h: 'o' if abs(x - w // 2) <= 1 else ('i' if y == 0 else 'K'))
    torso = Box('torso', 'body', [-4.5, 14.6, -2.9], [4.5, 24.4, 2.9], 'sl')
    plate = Box('breastplate', 'body', [-5.0, 15.6, -4.1], [5.0, 24.6, -2.6], 'cu')
    draw(plate, 'north', breast, GLOW)
    backp = Box('backplate', 'body', [-4.8, 15.2, 2.4], [4.8, 24.2, 3.6], 'cu')
    draw(backp, 'south', lambda x, y, w, h: 'O' if y == 0 or x in (0, w - 1) else ('C' if (y % 4 == 0) else 'm'))
    collar = Box('collar', 'body', [-3.8, 23.8, -3.2], [3.8, 25.8, 2.8], 'ir')
    b += [hips, belt, torso, plate, backp, collar]
    # 腰の羽の草摺（前は左右 2 枚・後ろ 1 枚。前を少し外へ開く）
    for nm, x0, x1, ry in (('tasset_r', -4.8, -0.6, 8),):
        t = Box(nm, 'body', [x0, 7.4, -3.6], [x1, 13.6, -3.0], 'fe', rot=[10, ry, 0], pivot=[(x0 + x1) / 2, 13.6, -3.3])
        draw(t, 'north', lambda x, y, w, h: feather_rows(x, y + 2, w, h + 2))
        b.append(t)
    back_t = Box('tasset_back', 'body', [-4.4, 7.8, 3.0], [4.4, 13.6, 3.6], 'fe', rot=[-10, 0, 0], pivot=[0, 13.6, 3.3])
    draw(back_t, 'south', lambda x, y, w, h: feather_rows(x, y + 2, w, h + 2))
    b.append(back_t)
    return pair(b)


def head():
    b = []
    b.append(Box('neck', 'head', [-2.0, 24.4, -1.8], [2.0, 27.0, 1.8], 'vd'))
    dome = Box('helm', 'head', [-4.4, 26.4, -4.4], [4.4, 34.0, 4.2], 'cu')

    def helm_side(x, y, w, h, flip=False):
        xx = w - 1 - x if flip else x      # xx = 0 が前
        if y == 0:
            return 'O'
        if 3 <= y <= 4 and 2 <= xx <= 6:     # 鷲の目の彫り（光らない）
            return 'k' if y == 4 or xx in (3, 4, 5) else 'c'
        if y % 4 == 2 and xx > 7:
            return 'C'                          # 羽の段の線
        return 'm'
    draw(dome, 'west', helm_side)
    draw(dome, 'east', lambda x, y, w, h: helm_side(x, y, w, h, True))
    draw(dome, 'north', lambda x, y, w, h: 'k' if y >= h - 9 and 1 <= x < w - 1 else ('O' if y == 0 else 'm'))
    draw(dome, 'south', lambda x, y, w, h: 'O' if y == 0 else ('C' if y % 4 == 2 else 'm'))
    crown = Box('helm_top', 'head', [-3.6, 34.0, -3.6], [3.6, 35.4, 3.2], 'cu')
    brow = Box('brow', 'head', [-4.8, 32.4, -5.6], [4.8, 34.4, -3.4], 'cu', rot=[-8, 0, 0], pivot=[0, 33.4, -3.4])
    draw(brow, 'north', lambda x, y, w, h: 'O' if y == 0 else ('c' if y == h - 1 else 'm'))
    beak = Box('beak', 'head', [-2.0, 30.6, -9.0], [2.0, 33.4, -4.6], 'cu')
    draw(beak, 'up', lambda x, y, w, h: 'O' if x in (0, w - 1) else ('o' if abs(x - w // 2) < 1 else 'm'))
    draw(beak, 'west', lambda x, y, w, h: 'O' if y == 0 else ('c' if y == h - 1 else 'm'))
    draw(beak, 'east', lambda x, y, w, h: 'O' if y == 0 else ('c' if y == h - 1 else 'm'))
    hook = Box('beak_hook', 'head', [-1.3, 28.2, -10.0], [1.3, 31.0, -8.0], 'cu', rot=[-18, 0, 0], pivot=[0, 31, -8.6])
    draw(hook, 'north', lambda x, y, w, h: 'O' if y == 0 else ('o' if y >= h - 2 else 'm'))
    cheek = Box('cheek_r', 'head', [-4.9, 26.0, -6.0], [-3.4, 31.6, -1.4], 'cu', rot=[0, -10, 0], pivot=[-4.1, 28.8, -1.4])
    draw(cheek, 'west', lambda x, y, w, h: 'O' if x == 0 or y == h - 1 else 'm')
    b += [dome, crown, brow, beak, hook, cheek]
    # 冠羽: 後ろへ流れる銅の羽 3 枚（左右）と、その間の灰青の羽の板
    for i, (x, y0, y1, z1, h) in enumerate(((-2.8, 32.8, 36.4, 10.8, 1.6), (-3.6, 30.0, 33.4, 9.0, 1.4), (-3.4, 27.6, 29.0, 7.6, 1.2))):
        b.append(seg(f'crest{i}_r', 'head', (x, y0, 2.4), (x - 0.8, y1, z1), h, 2.2, 'cu' if i == 0 else 'fe'))
    fan = [
        '.....FFs',
        '...FFFsS',
        '.FFFsSSw',
        'FFsSSww.',
        'FsSSw...',
        'sSw.....',
    ]
    for nm, x in (('crest_fan_a', -1.2), ('crest_fan_b', 1.2)):
        cf = Box(nm, 'head', [x, 31.0, 1.6], [x, 38.4, 10.0], 'cl', rim=False)
        cf.art = {'west': (fan, P, ''), 'east': ([ln[::-1] for ln in fan], P, '')}
        b.append(cf)
    b.append(seg('rod', 'head', (0, 35.0, -0.6), (0, 41.2, 0.6), 0.8, 0.8, 'cu'))
    b.append(Box('rod_ring', 'head', [-1.0, 37.2, -0.6], [1.0, 37.8, 1.4], 'ir'))
    return pair(b)


def arms():
    b = []
    # 右腕（-X、鉤槍の手）。肩当ては羽の板を 3 段に重ね、外の端を下げる
    b.append(Box('upper_arm_r', 'arm_r', [-7.6, 17.0, -1.9], [-4.0, 23.6, 1.9], 'sl'))
    for i, (y0, y1, x0, rz, z) in enumerate(((22.4, 26.2, -10.0, -14, 3.4), (20.4, 23.4, -10.4, -24, 3.0), (18.6, 21.2, -10.0, -34, 2.6))):
        pd = Box(f'pauldron{i}_r', 'arm_r', [x0, y0, -z], [-3.4, y1, z], 'cu', rot=[0, 0, rz], pivot=[-4.0, y1, 0])
        draw(pd, 'up', lambda x, y, w, h: 'O' if x == 0 or y in (0, h - 1) else ('C' if x % 4 == 0 else 'm'))
        draw(pd, 'west', lambda x, y, w, h: 'O' if y == 0 else ('c' if y == h - 1 else 'm'))
        draw(pd, 'north', lambda x, y, w, h: 'O' if y == 0 else ('c' if y == h - 1 else 'm'))
        b.append(pd)
    b = pair(b)
    # 右の前腕: 肘から拳（受け口 socket_main の支点）へ前へ傾く銅の籠手・黒い鉄の拳
    b.append(seg('forearm_r', 'forearm_r', (-6.6, 17.8, -1.4), (-6.6, 13.2, -3.8), 3.2, 3.2, 'ir'))
    b.append(seg('cuff_r', 'forearm_r', (-6.6, 15.0, -2.85), (-6.6, 13.8, -3.5), 3.6, 3.6, 'cu'))
    b.append(Box('elbow_r', 'forearm_r', [-8.4, 16.4, -3.0], [-4.8, 19.0, 0.2], 'ir'))
    fist = Box('fist_r', 'forearm_r', [-8.0, 10.8, -5.6], [-5.2, 13.8, -3.0], 'ir')
    draw(fist, 'north', lambda x, y, w, h: 'b' if y in (1, 4) and x % 2 == 0 else 'K')
    b.append(fist)
    # 左の前腕: 前へ下ろした手に白い大きな鉤爪 4 本（鷲の足のような籠手）
    b.append(seg('forearm_l', 'forearm_l', (6.6, 17.8, -0.4), (6.8, 11.6, -2.2), 3.2, 3.2, 'ir'))
    b.append(seg('cuff_l', 'forearm_l', (6.75, 13.4, -1.7), (6.8, 12.2, -2.05), 3.6, 3.6, 'cu'))
    b.append(Box('elbow_l', 'forearm_l', [4.8, 16.4, -2.0], [8.4, 19.0, 1.2], 'ir'))
    b.append(Box('claw_hand_l', 'forearm_l', [5.2, 9.4, -3.8], [8.4, 12.4, -0.8], 'ir'))
    for i, (x, z, dz) in enumerate(((5.6, -3.4, -1.2), (6.6, -3.6, -1.6), (7.6, -3.4, -1.2), (8.0, -1.0, 0.8))):
        b.append(seg(f'talon{i}_l', 'forearm_l', (x, 10.2, z), (x + (0.6 if i == 3 else 0), 6.8, z + dz), 0.9, 0.9, 'bn'))
    return b


def legs():
    b = []
    b.append(Box('thigh_r', 'leg_r', [-4.0, 8.0, -1.9], [-0.4, 13.6, 1.9], 'sl'))
    knee = Box('knee_r', 'leg_r', [-4.3, 6.6, -2.7], [-0.1, 9.6, -0.9], 'cu', rot=[12, 0, 0], pivot=[-2.2, 8.0, -1.8])
    draw(knee, 'north', lambda x, y, w, h: 'O' if y == 0 or x in (0, w - 1) else ('o' if abs(x - w // 2) < 1 else 'm'))
    greave = Box('greave_r', 'leg_r', [-3.9, 1.8, -2.1], [-0.5, 8.0, 1.7], 'ir')
    draw(greave, 'north', lambda x, y, w, h: 'm' if y in (1, 2) else ('O' if y == 0 else ('i' if x in (0, w - 1) else 'K')))
    boot = Box('boot_r', 'leg_r', [-4.2, 0.0, -3.4], [-0.2, 2.0, 2.0], 'ir')
    b += [knee, greave, boot]
    for i, x in enumerate((-3.6, -2.2, -0.8)):
        b.append(seg(f'toe{i}_r', 'leg_r', (x, 1.0, -3.0), (x + (x + 2.2) * 0.4, 0.2, -5.6), 0.9, 1.0, 'bn'))
    b.append(seg('spur_r', 'leg_r', (-2.2, 1.0, 1.8), (-2.2, 0.2, 3.6), 0.8, 0.9, 'bn'))
    return pair(b)


def cloak():
    """背の羽の外套（右 cloak_r = -X）。肩の銅の留め・羽の段の板・下の縁の白い先の切れ込み（透ける板）"""
    b = []
    panel = Box('cloak_panel_r', 'cloak_r', [-9.2, 5.6, 3.4], [-0.4, 24.0, 4.2], 'fe', rot=[-4, -12, 0], pivot=[-0.5, 24.5, 3.0])
    draw(panel, 'south', lambda x, y, w, h: feather_rows(x, y, w, h, False))
    draw(panel, 'north', lambda x, y, w, h: 'F' if y == 0 else 'f')
    draw(panel, 'west', lambda x, y, w, h: 'S' if y % 5 == 4 else 's')
    edge = [
        'FFFFFFFFFFFFFFFF',
        'FFFFFFFFFFFFFFFF',
        'fSwfSwfSwfSwfSwf',
        'sSw.Sw.SwsSw.Sw.',
        '.Sw..w.Sw..w.Sw.',
        '..w....Sw....w..',
        '.......w........',
    ]
    hem = Box('cloak_hem_r', 'cloak_r', [-9.4, 1.4, 3.8], [-0.4, 6.0, 3.8], 'cl', rim=False, rot=[-4, -12, 0], pivot=[-0.5, 24.5, 3.0])
    hem.art = {'south': (edge, P, ''), 'north': ([ln[::-1] for ln in edge], P, '')}
    clasp = Box('cloak_clasp_r', 'cloak_r', [-4.6, 22.6, 2.4], [-0.8, 25.4, 4.6], 'cu')
    draw(clasp, 'south', lambda x, y, w, h: 'O' if y == 0 or x in (0, w - 1) else 'm')
    mantle = Box('cloak_mantle_r', 'cloak_r', [-8.6, 21.8, 3.0], [-0.4, 24.8, 4.8], 'fe', rot=[-4, -12, 0], pivot=[-0.5, 24.5, 3.0])
    draw(mantle, 'south', lambda x, y, w, h: 'S' if y == h - 1 else 'F')
    draw(mantle, 'up', lambda x, y, w, h: 'S')
    b += [panel, hem, clasp, mantle]
    return pair(b)


def glaive():
    """羽守の鉤槍（骨 socket_main。支点は拳の中、z 反転の前の座標で (-6.6, 12.4, -4.3)。柄は +y、骨の回し -15° で前へ倒れる）。
    骨の白い柄・銅の口金と石突き・葉形の銅の穂・外（-X）へ張り出して下へ巻く銅の鉤。光らせない"""
    X, Y, Z = -6.6, 12.4, -4.3
    b = [
        Box('glaive_shaft', 'socket_main', [X - 0.6, Y - 11.0, Z - 0.6], [X + 0.6, Y + 29.0, Z + 0.6], 'bn'),
        Box('glaive_butt', 'socket_main', [X - 0.9, Y - 12.4, Z - 0.9], [X + 0.9, Y - 10.6, Z + 0.9], 'cu'),
        Box('glaive_wrap', 'socket_main', [X - 0.8, Y + 4.0, Z - 0.8], [X + 0.8, Y + 6.0, Z + 0.8], 'ir'),
        Box('glaive_collar', 'socket_main', [X - 1.1, Y + 28.4, Z - 1.1], [X + 1.1, Y + 30.6, Z + 1.1], 'cu'),
        Box('glaive_blade', 'socket_main', [X - 1.6, Y + 30.4, Z - 0.5], [X + 1.6, Y + 34.4, Z + 0.5], 'cu'),
        Box('glaive_tip', 'socket_main', [X - 0.9, Y + 34.2, Z - 0.4], [X + 0.9, Y + 36.6, Z + 0.4], 'cu'),
        # 鉤: 口金から外へ上がり、先で下へ巻く（3 節）
        seg('glaive_hook0', 'socket_main', (X - 0.6, Y + 29.6, Z), (X - 5.0, Y + 31.6, Z), 1.4, 1.0, 'cu'),
        seg('glaive_hook1', 'socket_main', (X - 4.6, Y + 31.6, Z), (X - 8.6, Y + 31.0, Z), 1.2, 1.0, 'cu'),
        seg('glaive_hook2', 'socket_main', (X - 8.4, Y + 31.4, Z), (X - 10.4, Y + 28.4, Z), 1.0, 0.8, 'cu'),
    ]
    draw(b[4], 'north', lambda x, y, w, h: 'O' if x in (0, w - 1) else ('o' if x == w // 2 else 'm'))
    draw(b[4], 'south', lambda x, y, w, h: 'O' if x in (0, w - 1) else ('o' if x == w // 2 else 'm'))
    draw(b[5], 'north', lambda x, y, w, h: 'O' if x in (0, w - 1) or y == 0 else 'm')
    draw(b[5], 'south', lambda x, y, w, h: 'O' if x in (0, w - 1) or y == 0 else 'm')
    draw(b[3], 'north', lambda x, y, w, h: 'O' if y == 0 else ('c' if y == h - 1 else 'm'))
    draw(b[3], 'south', lambda x, y, w, h: 'O' if y == 0 else ('c' if y == h - 1 else 'm'))
    for hb in b[6:]:
        draw(hb, 'up', lambda x, y, w, h: 'O')
    return b


def model():
    return zflip(body() + head() + arms() + legs() + cloak() + glaive())


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    r = build(model(), MATS, BONES, out / 'feather_warden_F.geo.json', out / 'feather_warden_F.png', PPU,
              'geometry.feather_warden_lowpoly', glow_png=out / 'feather_warden_glow.png')
    print(r)
