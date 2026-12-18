# -*- coding: utf-8 -*-
"""焼けた羽守（scorched_warden）の箱の模型（12/02、手順 1 のラフ。組 ember08）。
  python -I tools/models/mob/scorched_warden_final.py <出力フォルダ>
雷翼の土地（三章の地上）の焼けた見張り塔の頂の主（名づき。Ch3Mobs・ScorchedWarden）。羽守の変種で、塔の柱の雷に焼かれ続けた番人。
雷の輪（外套を開いて身を沈める）・外套の跳躍・鉤槍の薙ぎ。設計は前 -Z で書き、最後に zflip で前を +Z に返す（root が 180°）。1 単位 = 2 画素。
形: 羽守より大きな焦げた鷲兜（冠羽は左だけ大きく残り、右は焼け落ちた根もと・頂の避雷針は熱で横へ曲がる）・右肩だけ重い焦げた肩当てと
逆立つ焼けた羽の房（左肩は小さな鉄の当て）・外套は左が長く右が膝の上で焼け切れ、縁は焦げて裂けた羽（骨 sw_feath_cloak_*）。
色: 鎧は焦げた銅（黒ずんだ茶）/ 衣と外套は炭の黒 + 灰の羽 / 兜と右肩に青白い雷の焦げ筋（枝分かれの線。光らない）/ 爪は骨の白。
光る所は外套の裾の焦げた羽の先だけ（燠のように橙に光る。doc 15「外套の縁の焦げた羽根」）。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror, build, seg  # noqa: E402
from ash_kit import draw as _draw, check  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/scorched_warden_lowpoly.geo.json'
PPU = 2

MATS = {
    'cu': {'ramp': ['#150d09', '#1f140e', '#2a1b13', '#362319', '#432c20', '#523727', '#634430', '#78553d'], 'pat': 'plain', 'noise': 0.4},
    'ch': {'ramp': ['#0b0a0a', '#100f0e', '#161413', '#1c1a18', '#23201e', '#2b2825', '#34302d', '#3e3a36'], 'pat': 'cloth', 'noise': 0.3},
    'fe': {'ramp': ['#1d1c1c', '#272626', '#323030', '#3e3b3a', '#4b4846', '#595553', '#686462', '#787472'], 'pat': 'plain', 'noise': 0.3},
    'ir': {'ramp': ['#0d0e10', '#131417', '#1a1b1f', '#212328', '#2a2c31', '#33363c', '#3d4047', '#484b52'], 'pat': 'metal', 'noise': 0.25},
    'bn': {'ramp': ['#5b5444', '#746c59', '#8e866f', '#a89f86', '#c0b89e', '#d5ceb5', '#e6e0ca', '#f4f0e0'], 'pat': 'plain', 'noise': 0.2},
    'vd': {'ramp': ['#050505', '#070707', '#090909', '#0b0b0b', '#0d0d0d', '#101010', '#131313', '#161616'], 'pat': 'plain', 'noise': 0.1},
    'cl': {'ramp': ['#000000'] * 8, 'pat': 'clear'},
}
P = {
    'k': '#070707', 'K': '#161413', 'q': '#23201e', 'Q': '#34302d',
    'c': '#1f140e', 'C': '#362319', 'm': '#432c20', 'o': '#634430', 'O': '#8f6444',
    'f': '#272626', 'F': '#3e3b3a', 's': '#595553', 'S': '#787472', 'w': '#cfe6f5', 'W': '#8fb2cc',
    'b': '#f4f0e0', 'B': '#a89f86',
    'e': '#e2581a', 'E': '#ffb347', 'r': '#8a2a0c',
}
GLOW = 'eE'


def draw(b, f, fn, glow=''):
    return _draw(b, f, fn, P, glow)


def scar(x, y, w, h, base='m', edge='O', seed=0):
    """青白い雷の焦げ筋: 上から下へ揺れながら走る幹と、2 本の枝（光らない）"""
    if y == 0:
        return edge
    c = w * (0.35 + 0.3 * ((seed * 7) % 3) / 2)
    tx = int(round(c + (1, 0, -1, 0, 1, 2)[(y + seed) % 6] * 1.0))
    if x == tx:
        return 'w'
    if abs(x - tx) == 1 and (y + x) % 2 == 0:
        return 'W'
    # 枝: 幹から斜め下へ
    for by, d in ((h // 3, 1), (h * 2 // 3, -1)):
        if y >= by and x == tx + d * (y - by + 1) and y - by < 4:
            return 'W'
    return base


def zflip(boxes):
    """前後を返す（z を反転）。北と南の面を入れ替え、東西の面の絵は左右、上下の面の絵は行の順を返す"""
    sw = {'north': 'south', 'south': 'north'}
    for x in boxes:
        x.frm, x.to = [x.frm[0], x.frm[1], -x.to[2]], [x.to[0], x.to[1], -x.frm[2]]
        if x.pivot is not None:
            x.pivot = [x.pivot[0], x.pivot[1], -x.pivot[2]]
        if x.rot is not None:
            x.rot = [-x.rot[0], -x.rot[1], x.rot[2]]
        art = {}
        for f, (lines, pal, gl) in x.art.items():
            lines = lines[::-1] if f in ('up', 'down') else [ln[::-1] for ln in lines]
            art[sw.get(f, f)] = (lines, pal, gl)
        x.art = art
        x.tiles = [(tuple(sw.get(f, f) for f in fs), ln, pal, g, y0) for fs, ln, pal, g, y0 in x.tiles]
    return boxes


def pair(boxes, src='_r', dst='_l'):
    out = []
    for x in boxes:
        out.append(x)
        if x.name.endswith(src):
            bone = x.bone[:-2] + dst if x.bone.endswith(src) else x.bone
            out.append(mirror(x, x.name[:-2] + dst, bone))
    return out


def body():
    b = []
    hips = Box('hips', 'body', [-4.6, 10.4, -2.8], [4.6, 14.4, 2.8], 'ch')
    belt = Box('belt', 'body', [-4.9, 13.2, -3.3], [4.9, 15.0, 3.1], 'ir')
    draw(belt, 'north', lambda x, y, w, h: 'o' if abs(x - w // 2) <= 1 else ('Q' if y == 0 else 'K'))
    torso = Box('torso', 'body', [-4.6, 14.6, -2.9], [4.6, 24.4, 2.9], 'ch')
    # 胸当て: 羽守の六角を焼いた形。上の縁が溶けて垂れ、真ん中に青白い焦げ筋（光らない）
    plate = Box('breastplate', 'body', [-5.2, 15.4, -4.2], [5.2, 24.6, -2.6], 'cu')

    def breast(x, y, w, h):
        cut = max(0, 3 - y) if y < 3 else max(0, y - (h - 4))
        if x < cut or x >= w - cut:
            return 'k'
        if x == cut or x == w - 1 - cut or y == h - 1:
            return 'o'
        if y == 0:
            return 'O' if x % 3 else 'C'
        if y <= 2 and x % 4 == 1:       # 溶けて垂れた縁
            return 'C'
        return scar(x, y, w, h, 'm', 'O', 1)
    draw(plate, 'north', breast)
    backp = Box('backplate', 'body', [-4.8, 15.2, 2.4], [4.8, 24.2, 3.6], 'cu')
    draw(backp, 'south', lambda x, y, w, h: scar(x, y, w, h, 'm', 'O', 2))
    collar = Box('collar', 'body', [-4.0, 23.8, -3.4], [4.0, 26.0, 3.0], 'ir')
    b += [hips, belt, torso, plate, backp, collar]
    # 腰の草摺: 焦げた鉄の板（前 2 枚・後ろ 1 枚）
    t = Box('tasset_r', 'body', [-4.8, 8.0, -3.6], [-0.6, 13.6, -3.0], 'cu', rot=[10, 8, 0], pivot=[-2.7, 13.6, -3.3])
    draw(t, 'north', lambda x, y, w, h: 'O' if y == 0 else ('c' if y == h - 1 or x in (0, w - 1) else ('C' if y % 4 == 3 else 'm')))
    b.append(t)
    bt = Box('tasset_back', 'body', [-4.4, 8.4, 3.0], [4.4, 13.6, 3.6], 'ch', rot=[-10, 0, 0], pivot=[0, 13.6, 3.3])
    b.append(bt)
    return pair(b)


def head():
    """大きな焦げた鷲兜（羽守より一回り大きく）。冠羽は左だけ、右は焼け落ちた根もと。避雷針は横へ曲がる"""
    b = []
    b.append(Box('neck', 'head', [-2.0, 24.4, -1.8], [2.0, 27.0, 1.8], 'vd'))
    dome = Box('helm', 'head', [-5.0, 26.2, -5.0], [5.0, 35.0, 4.6], 'cu')

    def side(x, y, w, h, flip=False, sd=0):
        xx = w - 1 - x if flip else x       # xx = 0 が前
        if y == 0:
            return 'O'
        if 4 <= y <= 5 and 2 <= xx <= 7:
            return 'k' if y == 5 or xx in (3, 4, 5, 6) else 'c'
        return scar(xx, y, w, h, 'm', 'O', sd)
    draw(dome, 'west', lambda x, y, w, h: side(x, y, w, h, False, 0))
    draw(dome, 'east', lambda x, y, w, h: side(x, y, w, h, True, 2))
    # 前: 面の下半分は空洞（黒）。上の縁に青白い焦げ
    draw(dome, 'north', lambda x, y, w, h: 'k' if y >= h - 10 and 1 <= x < w - 1 else ('O' if y == 0 else scar(x, y, w, h, 'm', 'O', 1)))
    draw(dome, 'south', lambda x, y, w, h: scar(x, y, w, h, 'm', 'O', 0))
    crown = Box('helm_top', 'head', [-4.2, 35.0, -4.2], [4.2, 36.4, 3.8], 'cu')
    draw(crown, 'up', lambda x, y, w, h: 'w' if x == w // 2 + (y % 3) - 1 else ('O' if x in (0, w - 1) or y in (0, h - 1) else 'm'))
    brow = Box('brow', 'head', [-5.4, 33.2, -6.4], [5.4, 35.4, -4.0], 'cu', rot=[-8, 0, 0], pivot=[0, 34.2, -4.0])
    draw(brow, 'north', lambda x, y, w, h: 'O' if y == 0 else ('c' if y == h - 1 else ('w' if x == 4 or (x == 5 and y == 2) else 'm')))
    beak = Box('beak', 'head', [-2.2, 31.0, -10.2], [2.2, 34.0, -5.0], 'cu')
    draw(beak, 'up', lambda x, y, w, h: 'O' if x in (0, w - 1) else 'm')
    hook = Box('beak_hook', 'head', [-1.5, 28.2, -11.4], [1.5, 31.4, -9.0], 'cu', rot=[-18, 0, 0], pivot=[0, 31.4, -9.8])
    draw(hook, 'north', lambda x, y, w, h: 'O' if y == 0 else ('B' if y >= h - 2 else 'm'))
    cheek = Box('cheek_r', 'head', [-5.5, 25.6, -6.6], [-3.8, 32.0, -1.4], 'cu', rot=[0, -10, 0], pivot=[-4.6, 28.8, -1.4])
    draw(cheek, 'west', lambda x, y, w, h: 'O' if x == 0 or y == h - 1 else 'm')
    b += [dome, crown, brow, beak, hook]
    b = pair(b + [cheek])
    # 冠羽（左 = +X だけ大きく残る）: 銅の羽 3 本 + 灰の羽の板。右は焼けて短い根もと 2 本
    for i, (x, y0, y1, z1, h) in enumerate(((3.2, 33.8, 40.6, 12.8, 2.0), (4.0, 31.0, 35.8, 11.6, 1.8), (3.8, 28.4, 30.6, 9.8, 1.4))):
        b.append(seg(f'crest{i}_l', 'head', (x, y0, 3.0), (x + 1.4, y1, z1), h, 2.6, 'cu' if i == 0 else 'fe'))
    fan = [
        '......FFss',
        '....FFFsSS',
        '..FFFsSSs.',
        'FFFsSSsr..',
        'FsSSsr....',
        'sSsK......',
        'sK........',
    ]
    for nm, x in (('crest_fan_a', 2.4), ('crest_fan_b', 4.4)):
        cf = Box(nm, 'head', [x, 31.0, 2.0], [x, 41.0, 12.0], 'cl', rim=False)
        cf.art = {'west': (fan, P, ''), 'east': ([ln[::-1] for ln in fan], P, '')}
        b.append(cf)
    for i, (x, z) in enumerate(((-3.4, 2.6), (-4.2, 0.6))):
        b.append(seg(f'crest_stub{i}', 'head', (x, 33.6, z), (x - 0.6, 36.0, z + 2.0), 1.6, 1.6, 'ch'))
    # 避雷針: 頂から立ち、熱で右へ折れ曲がる。先に溶けた玉
    b.append(seg('rod', 'head', (0, 36.0, -0.4), (0, 40.4, 0.2), 1.0, 1.0, 'ir'))
    b.append(seg('rod_bent', 'head', (0, 40.0, 0.2), (-3.6, 42.2, 0.6), 1.0, 1.0, 'ir'))
    b.append(Box('rod_drip', 'head', [-4.4, 41.2, -0.2], [-3.0, 42.8, 1.4], 'ir'))
    return b


def arms():
    b = []
    # 右腕（-X、鉤槍の手）: 重い焦げた肩当て 3 段 + 逆立つ焼けた羽の房
    b.append(Box('upper_arm_r', 'arm_r', [-7.8, 17.0, -2.0], [-4.0, 23.6, 2.0], 'ch'))
    for i, (y0, y1, x0, rz, z) in enumerate(((22.6, 27.6, -12.4, -12, 4.4), (20.2, 24.4, -12.8, -22, 4.0), (18.0, 21.6, -12.0, -32, 3.4))):
        pd = Box(f'pauldron{i}', 'arm_r', [x0, y0, -z], [-3.4, y1, z], 'cu', rot=[0, 0, rz], pivot=[-4.0, y1, 0])
        draw(pd, 'up', lambda x, y, w, h, i=i: 'O' if x == 0 or y in (0, h - 1) else scar(y, x, h, w, 'm', 'O', i))
        draw(pd, 'west', lambda x, y, w, h, i=i: 'O' if y == 0 else ('c' if y == h - 1 else scar(x, y, w, h, 'm', 'O', i + 1)))
        draw(pd, 'north', lambda x, y, w, h: 'O' if y == 0 else ('c' if y == h - 1 else 'm'))
        draw(pd, 'south', lambda x, y, w, h: 'O' if y == 0 else ('c' if y == h - 1 else 'm'))
        b.append(pd)
    # 肩の焼けた羽の房: 外と上へ逆立つ透ける板 3 枚（前と後ろへ開く）
    plume = [
        '.....s.F..',
        '....sSFs..',
        '...FsSs.F.',
        '..FsSsFs..',
        '.FsSsFF...',
        'FfsSF.....',
        'ffFF......',
    ]
    for i, (ry, rz) in enumerate(((-25, 18), (5, 28), (35, 18))):
        pl = Box(f'shoulder_plume{i}', 'arm_r', [-12.0, 25.0, 0], [-4.0, 33.0, 0], 'cl', rim=False, rot=[0, ry, rz], pivot=[-5.0, 25.0, 0])
        pl.art = {'north': (plume, P, ''), 'south': ([ln[::-1] for ln in plume], P, '')}
        b.append(pl)
    # 左腕（+X）: 小さな鉄の肩の当てだけ（右と非対称）
    b.append(Box('upper_arm_l', 'arm_l', [4.0, 17.0, -2.0], [7.8, 23.6, 2.0], 'ch'))
    lp = Box('pauldron_l', 'arm_l', [3.6, 21.6, -2.6], [8.6, 25.0, 2.6], 'ir', rot=[0, 0, 14], pivot=[4.0, 25.0, 0])
    draw(lp, 'up', lambda x, y, w, h: 'Q' if x in (0, w - 1) or y in (0, h - 1) else 'K')
    b.append(lp)
    # 右の前腕: 肘から拳（受け口 socket_main）へ前へ傾く籠手・黒い鉄の拳（鉤槍は別の模型）
    b.append(seg('forearm_r', 'forearm_r', (-6.6, 17.8, -1.4), (-6.6, 13.2, -3.8), 3.4, 3.4, 'ir'))
    b.append(seg('cuff_r', 'forearm_r', (-6.6, 15.0, -2.85), (-6.6, 13.8, -3.5), 3.8, 3.8, 'cu'))
    b.append(Box('elbow_r', 'forearm_r', [-8.4, 16.4, -3.0], [-4.8, 19.0, 0.2], 'ir'))
    fist = Box('fist_r', 'forearm_r', [-8.0, 10.8, -5.6], [-5.2, 13.8, -3.0], 'ir')
    draw(fist, 'north', lambda x, y, w, h: 'b' if y in (1, 4) and x % 2 == 0 else 'K')
    b.append(fist)
    # 左の前腕: 焼けた鉤爪の籠手（爪は骨の白、2 本は折れて短い）
    b.append(seg('forearm_l', 'forearm_l', (6.6, 17.8, -0.4), (6.8, 11.6, -2.2), 3.4, 3.4, 'ir'))
    b.append(Box('elbow_l', 'forearm_l', [4.8, 16.4, -2.0], [8.4, 19.0, 1.2], 'ir'))
    b.append(Box('claw_hand_l', 'forearm_l', [5.2, 9.4, -3.8], [8.4, 12.4, -0.8], 'ir'))
    for i, (x, z, dz, ln) in enumerate(((5.6, -3.4, -1.2, 3.6), (6.6, -3.6, -1.6, 1.6), (7.6, -3.4, -1.2, 3.4), (8.0, -1.0, 0.8, 1.4))):
        b.append(seg(f'talon{i}_l', 'forearm_l', (x, 10.2, z), (x + (0.6 if i == 3 else 0), 10.2 - ln, z + dz * ln / 3.4), 1.0, 1.0, 'bn'))
    return b


def legs():
    b = []
    b.append(Box('thigh_r', 'leg_r', [-4.0, 8.0, -1.9], [-0.4, 13.6, 1.9], 'ch'))
    knee = Box('knee_r', 'leg_r', [-4.3, 6.6, -2.7], [-0.1, 9.6, -0.9], 'cu', rot=[12, 0, 0], pivot=[-2.2, 8.0, -1.8])
    draw(knee, 'north', lambda x, y, w, h: 'O' if y == 0 or x in (0, w - 1) else 'm')
    greave = Box('greave_r', 'leg_r', [-3.9, 1.8, -2.1], [-0.5, 8.0, 1.7], 'ir')
    draw(greave, 'north', lambda x, y, w, h: 'Q' if y == 0 else ('q' if x in (0, w - 1) else 'K'))
    boot = Box('boot_r', 'leg_r', [-4.2, 0.0, -3.4], [-0.2, 2.0, 2.0], 'ir')
    b += [knee, greave, boot]
    for i, x in enumerate((-3.6, -2.2, -0.8)):
        b.append(seg(f'toe{i}_r', 'leg_r', (x, 1.0, -3.0), (x + (x + 2.2) * 0.4, 0.2, -5.8), 1.0, 1.0, 'bn'))
    b.append(seg('spur_r', 'leg_r', (-2.2, 1.0, 1.8), (-2.2, 0.2, 3.8), 0.9, 0.9, 'bn'))
    return pair(b)


def burnt_feathers(x, y, w, h):
    """外套の外の面: 上は灰の羽の段、下へ行くほど炭に焦げる"""
    burn = y / max(1, h - 1)
    r = y % 5
    k = (x + (y // 5) * 2) % 4
    if burn > 0.55 and (x * 7 + y * 3) % 5 < int((burn - 0.5) * 8):
        return 'k' if (x + y) % 3 else 'K'
    if r == 4:
        return 'f' if k in (0, 3) else 'S'
    if r == 0:
        return 'F'
    return 's' if k == 1 else 'F'


def fringe(w=16):
    """焦げて裂けた羽の縁（透ける板）。先が燠のように光る"""
    rows = [
        'FsFsFsFsFsFsFsFs',
        'KsKFsKFsKsKFsKFs',
        'kKk.KkK.kKk.KkKk',
        'kKe.kKe..Ke.kKe.',
        '.ke..ke..ke..kE.',
        '.eE..E...E...e..',
        '..E..........E..',
    ]
    return rows


def cloak_side(sd, bottom):
    """片側の外套（sd = 'r' は -X）。bottom = 外套の板の下の端の高さ。裾の焦げた羽は骨 sw_feath_cloak_*"""
    b = []
    sx = -1 if sd == 'r' else 1
    ry = -12 * sx
    piv = [-0.5, 24.5, 3.0] if sd == 'r' else [0.5, 24.5, 3.0]
    x0, x1 = (-9.2, -0.4) if sd == 'r' else (0.4, 9.2)
    bone = f'cloak_{sd}'
    panel = Box(f'cloak_panel_{sd}', bone, [x0, bottom, 3.4], [x1, 24.0, 4.2], 'fe', rot=[-4, ry, 0], pivot=piv)
    draw(panel, 'south', burnt_feathers)
    draw(panel, 'north', lambda x, y, w, h: 'q' if (x + y) % 4 else 'K')       # 内側（雷の輪で開くと見える）
    draw(panel, 'west' if sd == 'r' else 'east', lambda x, y, w, h: 'S' if y % 5 == 4 else 's')
    fr = fringe()
    hem = Box(f'cloak_hem_{sd}', f'sw_feath_cloak_{sd}', [x0 - 0.2 * -sx, bottom - 5.0, 3.85], [x1, bottom + 1.6, 3.85], 'cl',
              rim=False, rot=[-4, ry, 0], pivot=piv)
    hem.art = {'south': (fr, P, GLOW), 'north': ([ln[::-1] for ln in fr], P, GLOW)}
    clasp = Box(f'cloak_clasp_{sd}', bone, [-4.6, 22.6, 2.4], [-0.8, 25.4, 4.6], 'cu')
    if sd == 'l':
        clasp = mirror(clasp, f'cloak_clasp_{sd}', bone)
    mantle = Box(f'cloak_mantle_{sd}', bone, [x0, 21.8, 3.0], [x1, 24.8, 4.8], 'fe', rot=[-4, ry, 0], pivot=piv)
    draw(mantle, 'south', lambda x, y, w, h: 'S' if y == h - 1 else ('s' if (x + y) % 3 == 0 else 'F'))
    draw(mantle, 'north', lambda x, y, w, h: 'q')
    b += [panel, hem, clasp, mantle]
    return b


def model():
    return zflip(body() + head() + arms() + legs() + cloak_side('l', 8.0) + cloak_side('r', 17.4))


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    m = model()
    check(m, MATS)
    r = build(m, MATS, BONES, out / 'scorched_warden_F.geo.json', out / 'scorched_warden_F.png', PPU,
              'geometry.scorched_warden_lowpoly', glow_png=out / 'scorched_warden_glow.png')
    print(r)
