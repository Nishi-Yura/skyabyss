# -*- coding: utf-8 -*-
"""背晶の大蜥蜴（crystal_lizard）の 3 案ラフ（2 周目: 作り込みを上げた）。箱は 1 つずつ手で置いた数値（geo の座標、骨は今のまま）。
  python -I tools/models/mob/crystal_lizard_rough.py <出力フォルダ> [A|B|C ...]
描く倍率 2.0 なので 1 単位 = 2 画素（世界で 16 画素 / ブロック、プレイヤーの肌と同じ細かさ）。前は -Z、左は +X。

1 周目が安く見えた理由と直し: 同じ太さの箱の並び → 脚は 3 段で先細り・肩と腰の盛り上がり・背の稜線・眉と顎の段 /
一様な紺 → 背は暗く腹は明るい黄土、鱗の粒に光と影 / 結晶が角柱 → 段で尖らせた束を岩の台座に立てる /
顔がない → 眉の張り出し・光る目と暗い眼窩・鼻の穴・上下の牙の列。
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror, build  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/crystal_lizard_lowpoly.geo.json'

# 色: 鱗 = 青灰（背が暗く脇が明るい）/ 腹・顎 = 灰黄土 / 岩と板 = 暗い灰茶 / 結晶 = 雷の水色（光る）/ 爪と牙 = 骨の白
MATS = {
    'sc': {'ramp': ['#121826', '#1a2336', '#243048', '#2f3e5a', '#3c4e6e', '#4c6184', '#62789c', '#7e95b6'], 'pat': 'scale', 'grad': 1.3,
           'dirb': {'up': 2.6}, 'spot': ['#5c4a2c', '#8e7646', '#bca26a'], 'spotp': 0.05},  # 背は暗く、脇に黄土の斑
    'bl': {'ramp': ['#463822', '#5c4a2c', '#756038', '#8e7646', '#a68c56', '#bca26a', '#d0b882', '#e4d0a2'], 'pat': 'leather', 'grad': 0.6},
    'rk': {'ramp': ['#16151a', '#211f25', '#2d2a31', '#3a363d', '#48434a', '#57515a', '#68616a', '#7b737c'], 'pat': 'stone', 'grad': 1.0},
    'hn': {'ramp': ['#3e3426', '#5a4c36', '#786548', '#94805c', '#ae9a72', '#c6b28a', '#dccaa6', '#efe2c6'], 'pat': 'stone', 'grad': 1.2},
    'cr': {'ramp': ['#1e4a86', '#2c64aa', '#3f82cc', '#5aa2e6', '#7cc0f6', '#a2d8fc', '#cceafe', '#f6fdff'], 'pat': 'crystal', 'glow': True, 'grad': 0.5},
    'dk': {'ramp': ['#05060a', '#090b12', '#0f121b', '#151a26', '#1c2232', '#242b3e', '#2d364b', '#384259'], 'pat': 'stone', 'noise': 0.6},
    'tw': {'ramp': ['#6e6250', '#887a64', '#a2947c', '#bcae94', '#d2c6ae', '#e4dac6', '#f2ecde', '#fffbf2'], 'pat': 'plain', 'noise': 0.3},
    'ey': {'ramp': ['#ffd860', '#ffe680', '#fff0a0', '#fff6c0', '#fffbe0', '#ffffff', '#ffffff', '#ffffff'], 'pat': 'plain', 'glow': True, 'noise': 0, 'grad': 0},
}

FORE = ((8.05, 15, -11.8), (15.525, 9.5, -9.8))
HIND = ((8.05, 15, 13.8), (15.525, 9.5, 11.3))
L = Box


def sym(boxes, keep=()):
    """名前に _l を含む箱を右へ写す（keep で始まる名前は真ん中に置くので写さない）"""
    out = []
    for x in boxes:
        out.append(x)
        if '_l' in x.name and not x.name.startswith(keep or ('\0',)):
            out.append(mirror(x, x.name.replace('_l', '_r', 1)))
    return out


def leg(tag, up, lo, thick=1.0, elbow_crystal=False):
    """3 段の脚: 肩の塊 → 上腕（外へ下がる）→ 前腕（先細り）→ 手首 → 足と 3 本の指と爪。左だけ作り、右は写す"""
    ux, uy, uz = up
    lx, ly, lz = lo
    t = thick
    b = [
        L(f'{tag}_sh', f'{tag}_l', [ux - 2, uy - 4, uz - 4 * t], [ux + 3, uy + 3.5, uz + 4 * t], 'sc'),
        L(f'{tag}_ua', f'{tag}_l', [ux + 2, ly - 0.5, uz - 3.2 * t], [lx + 1.6, uy + 1, uz + 3.2 * t], 'sc'),
        L(f'{tag}_fa', f'{tag}_l_lo', [lx - 2.3 * t, 4, lz - 2.6 * t], [lx + 2.3 * t, ly + 1, lz + 2.6 * t], 'sc'),
        L(f'{tag}_wr', f'{tag}_l_lo', [lx - 1.8 * t, 2, lz - 2.1 * t], [lx + 1.8 * t, 4.2, lz + 2.1 * t], 'sc'),
        L(f'{tag}_ft', f'{tag}_l_lo', [lx - 3, 0, lz - 4], [lx + 3, 2.2, lz + 2.6], 'dk'),
    ]
    for i, dx in enumerate((-2.2, 0, 2.2)):
        b.append(L(f'{tag}_to{i}', f'{tag}_l_lo', [lx + dx - 0.8, 0, lz - 5.6], [lx + dx + 0.8, 1.6, lz - 4], 'dk'))
        b.append(L(f'{tag}_cl{i}', f'{tag}_l_lo', [lx + dx - 0.5, 0, lz - 7], [lx + dx + 0.5, 1.1, lz - 5.4], 'tw', rot=[-15, 0, 0], pivot=[lx + dx, 0.6, lz - 5.6]))
    if elbow_crystal:
        b += crystal(f'{tag}_ec', f'{tag}_l', (lx, ly + 3, uz), 1.4, 5, (0, -35))
    out = []
    for x in b:
        out.append(x)
        out.append(mirror(x, x.name + '_r', x.bone.replace('_l', '_r', 1)))
    return out


def crystal(name, bone, base, w, h, rot=(0, 0), d=None):
    """段で尖らせた結晶: 柱 → 2/3 の幅の段 → 1/3 の幅の先。どれも根元を支点に同じだけ傾ける"""
    x, y, z = base
    d = d or w
    r = [rot[0], 0, rot[1]]
    piv = [x, y, z]
    h1, h2 = h * 0.7, h * 0.18
    return [
        Box(name, bone, [x - w / 2, y - 1, z - d / 2], [x + w / 2, y + h1, z + d / 2], 'cr', rot=r, pivot=piv),
        Box(name + 't1', bone, [x - w / 3, y + h1, z - d / 3], [x + w / 3, y + h1 + h2, z + d / 3], 'cr', rot=r, pivot=piv),
        Box(name + 't2', bone, [x - w / 6, y + h1 + h2, z - d / 6], [x + w / 6, y + h, z + d / 6], 'cr', rot=r, pivot=piv),
    ]


def cluster(name, base, big, rot_big=(0, 0), side=(), rock=(7, 3, 7)):
    """岩の台座に立つ結晶の束（大 1 + 傾いた小 n）"""
    x, y, z = base
    rw, rh, rd = rock
    top = y + rh - 1.5
    b = [Box(name + '_rk', 'crystals', [x - rw / 2, y - 1.5, z - rd / 2], [x + rw / 2, top, z + rd / 2], 'rk')]
    b += crystal(name + '_c0', 'crystals', (x, top, z), big[0], big[1], rot_big)
    for i, (dx, dz, w, h, rx, rz) in enumerate(side):
        b += crystal(f'{name}_c{i + 1}', 'crystals', (x + dx, top, z + dz), w, h, (rx, rz))
    return b


def head(horn='back', crown=False, slim=0.0):
    s = slim
    nost = [(3, 2, 'dk', 0), (4, 2, 'dk', 0), (10, 2, 'dk', 0), (11, 2, 'dk', 0)]
    b = [
        L('skull', 'head', [-6 + s, 19, -31], [6 - s, 26.5, -22], 'sc'),
        L('brow', 'head', [-6.6 + s, 25, -32], [6.6 - s, 27, -27], 'rk'),
        L('snout', 'head', [-4.8 + s, 19, -37], [4.8 - s, 24.5, -31], 'sc'),
        L('nose', 'head', [-3.8 + s, 19.5, -39], [3.8 - s, 23.6, -37], 'sc', decals={'north': nost}),
        L('socket_l', 'head', [5.6 - s, 22.4, -30], [6.3 - s, 24.8, -27], 'dk'),
        L('eye_l', 'head', [5.9 - s, 23, -29.4], [6.5 - s, 24.2, -27.8], 'ey', rim=False),
        L('fang_l', 'head', [3.2 - s, 17.4, -36.6], [4.4 - s, 19.4, -35.4], 'tw'),
        L('fang2_l', 'head', [3.6 - s, 18, -33.8], [4.4 - s, 19.4, -33], 'tw'),
        L('jaw', 'jaw', [-4.6 + s, 15.5, -37.5], [4.6 - s, 19.2, -25], 'bl'),
        L('chin', 'jaw', [-3.6 + s, 15, -37], [3.6 - s, 15.8, -30], 'bl'),
        L('tooth_l', 'jaw', [2.6 - s, 19.2, -37.2], [3.6 - s, 20.6, -36.2], 'tw'),
        L('tooth2_l', 'jaw', [3 - s, 19.2, -32], [3.8 - s, 20.2, -31.2], 'tw'),
    ]
    if horn == 'back':
        # 角: 後ろへ寝かせ、節ごとに少しずつ起こして細く（3 段）、先に小さな結晶。節は前の節の先から継ぐ
        #（箱の X の回転は + で後ろの端が上がる。Blockbench で確かめた）
        y, z, x = 26.6, -27.5, 4.9 - s
        for i, (ln, ang, w) in enumerate(((6.5, 12, 1.0), (5, 24, 0.75), (4, 36, 0.5))):
            b.append(L(f'horn{i}_l', 'head', [x - w, y - w, z], [x + w, y + w, z + ln + 0.4], 'rk', rot=[ang, 0, 0], pivot=[x, y, z]))
            y += ln * math.sin(math.radians(ang))
            z += ln * math.cos(math.radians(ang))
        b += crystal('horntip_l', 'head', (x, y, z), 0.9, 3, (-42, 0))
    elif horn == 'fore':
        b += crystal('horn_l', 'head', (4.2 - s, 26, -26), 1.6, 12, (55, 0))
    if crown:
        for i, (x, z, h, rx, rz) in enumerate(((0, -28, 6.5, -10, 0), (3.6, -29, 4.5, 0, -22), (3.8, -24.5, 4, 14, -26), (0, -23.5, 3.5, 20, 0))):
            nm = f'crown{i}' if x == 0 else f'crown{i}_l'
            b += crystal(nm, 'head', (x, 26.5, z), 1.8, h, (rx, rz))
    return sym(b)


def neck(slim=0.0):
    s = slim
    return [
        L('neck', 'neck', [-6 + s, 14.5, -25], [6 - s, 24, -14], 'sc'),
        L('throat', 'neck', [-3.5 + s, 13.8, -24], [3.5 - s, 15, -16], 'cr'),
        L('nridge1', 'neck', [-1.2, 24, -23], [1.2, 25.4, -20], 'rk'),
        L('nridge2', 'neck', [-1.2, 24, -18.5], [1.2, 25.2, -15.5], 'rk'),
    ]


def body(wide=1.0, arch=0.0):
    w = wide
    b = [
        L('torso', 'body', [-9.5 * w, 11, -15], [9.5 * w, 22 + arch, 17], 'sc'),
        L('chest', 'body', [-10.5 * w, 12, -15.5], [10.5 * w, 23.5 + arch, -5], 'sc'),
        L('hips', 'body', [-10 * w, 12, 7], [10 * w, 22.8 + arch, 16.5], 'sc'),
        L('belly', 'body', [-7.5 * w, 10, -13], [7.5 * w, 11.3, 15], 'bl'),
        L('bellyside_l', 'body', [9.5 * w, 11, -4.5], [9.9 * w, 14, 6.5], 'bl', rim=False),
    ]
    return sym(b)


def tail(ridge=True, end='club'):
    b = [
        L('tail1', 'tail', [-6.5, 11.5, 16], [6.5, 20.5, 33], 'sc'),
        L('tail2', 'tail2', [-4.5, 9.5, 32], [4.5, 16, 45], 'sc'),
        L('tail3', 'tail3', [-3, 7.5, 44], [3, 12, 53], 'sc'),
        L('tbelly1', 'tail', [-4.5, 11, 17], [4.5, 11.6, 32], 'bl', rim=False),
    ]
    if ridge:
        for i, (bone, z, y) in enumerate((('tail', 19, 20.5), ('tail', 26, 20.5), ('tail2', 34, 16), ('tail2', 40, 16), ('tail3', 46, 12), ('tail3', 50.5, 12))):
            b.append(L(f'tridge{i}', bone, [-1, y, z], [1, y + 1.6 - i * 0.15, z + 2.6], 'rk'))
    if end == 'club':
        b.append(L('club_rk', 'tail3', [-4, 6, 51.5], [4, 13.5, 58], 'rk'))
        b += crystal('club_c0', 'tail3', (0, 13, 54.5), 2.6, 7, (30, 0))
        b += crystal('club_c1', 'tail3', (3.5, 10, 55), 2.2, 6, (20, -60))
        b += crystal('club_c2', 'tail3', (-3.5, 10, 55), 2.2, 6, (20, 60))
        b += crystal('club_c3', 'tail3', (0, 9.5, 57.5), 2.4, 6, (85, 0))
    elif end == 'mace':
        b.append(L('mace', 'tail3', [-5, 5, 50], [5, 15, 59], 'rk'))
        b.append(L('mace_band', 'tail3', [-5.3, 9, 49.8], [5.3, 11, 59.2], 'hn'))
        for i, (x, y, z, rx, rz) in enumerate(((0, 15, 54.5, 0, 0), (5, 10, 54.5, 0, -90), (-5, 10, 54.5, 0, 90), (0, 10, 59, 90, 0), (0, 5, 54.5, 180, 0))):
            b += crystal(f'mace_c{i}', 'tail3', (x, y, z), 2.2, 5, (rx, rz))
    elif end == 'blade':
        b += crystal('blade0', 'tail3', (0, 10, 52.5), 1.6, 11, (78, 0), d=4)
        b += crystal('blade1', 'tail3', (0, 11.5, 50), 1.4, 6, (30, 0), d=3)
    return b


def rough_a():
    """A 背の房: 低く幅広。背に岩の台座の結晶の束 3 つ（大きい順に首寄り → 腰）。尾の先は結晶の槌、角は後ろへ"""
    b = body() + neck() + head('back') + tail(end='club')
    b += [L(f'ridge{i}', 'body', [-1.2, 22, z], [1.2, 23.6, z + 3], 'rk') for i, z in enumerate((-13, 14))]
    b += cluster('k1', (0, 23.5, -7), (4.2, 16), (-6, 6), side=((3.2, 1.5, 2.6, 9, 8, -30), (-3, -1.5, 2.4, 8, -10, 28), (0.5, -3.5, 2, 6, -30, 4)), rock=(8, 3.5, 8))
    b += cluster('k2', (0, 23.5, 3.5), (3.4, 12), (8, -8), side=((-3, 1, 2.2, 8, 6, 32), (3, -1.5, 2, 6, -8, -26)), rock=(7, 3, 7))
    b += cluster('k3', (0, 23, 12), (2.6, 8), (14, 4), side=((2.4, 1, 1.8, 5, 10, -34), (-2.4, 0.5, 1.6, 4.5, 8, 30)), rock=(6, 2.6, 6))
    return b + leg('fore', *FORE) + leg('hind', *HIND)


def rough_b():
    """B 晶の帆: 背を高く甲羅の板で覆い、そこから尖った結晶の板を左右へ扇に開く。頭に結晶の冠、尾は岩の鎚に結晶の棘"""
    b = body(arch=1.5) + neck() + head('none', crown=True) + tail(end='mace')
    for i, (z0, z1, y1) in enumerate(((-14, -5, 27.5), (-6, 4, 28.5), (3, 13, 27))):
        b.append(L(f'shell{i}', 'body', [-8.5, 22, z0], [8.5, y1, z1], 'rk'))
        b.append(L(f'shell{i}_rim', 'body', [-9, 21.5, z0 - 0.4], [9, 23, z1 + 0.4], 'hn'))
    for i, (z, h, ang) in enumerate(((-8, 15, 28), (0.5, 18, 22), (8.5, 12, 34))):
        for sgn, side in ((1, 'a'), (-1, 'b')):
            b += crystal(f'sail{i}{side}', 'crystals', (sgn * 1.4, 27, z), 1.6, h, (0, -sgn * ang), d=6.5)
    b += crystal('sailmid', 'crystals', (0, 28, -3.5), 2, 9, (-8, 0), d=3)
    return b + leg('fore', *FORE, thick=1.1) + leg('hind', *HIND, thick=1.1)


def rough_c():
    """C 雷の背骨: 細身。背骨に沿ってジグザグの稲妻 3 本（先は尖る）と小さな棘、肘にも結晶。角は前へ長い結晶、尾の先は結晶の刃"""
    b = body(wide=0.82) + neck(slim=1) + head('fore', slim=0.8) + tail(end='blade')
    for k, (z, sc) in enumerate(((-9, 1.0), (0.5, 1.25), (9.5, 0.85))):
        x, y = 0.0, 22.0
        b.append(L(f'bolt{k}rk', 'crystals', [-2.2, 21.5, z - 2.2], [2.2, 23.2, z + 2.2], 'rk'))
        for j, (a, ln) in enumerate(((-28, 5.5), (32, 4.5), (-28, 5))):
            ln *= sc
            b.append(Box(f'bolt{k}s{j}', 'crystals', [x - 1.1, y, z - 1.3], [x + 1.1, y + ln + 0.8, z + 1.3], 'cr', rot=[0, 0, a], pivot=[x, y, z]))
            rad = math.radians(a)
            x += math.sin(rad) * ln
            y += math.cos(rad) * ln
        b += crystal(f'bolt{k}tip', 'crystals', (x, y, z), 2.0, 3.4, (0, 30))
    for i, z in enumerate((-14, 5, 14.5)):
        b += crystal(f'spk{i}', 'crystals', (0, 22, z), 1.4, 3.5, (0, 0))
    return b + leg('fore', *FORE, thick=0.85, elbow_crystal=True) + leg('hind', *HIND, thick=0.85, elbow_crystal=True)


ROUGHS = {'A': rough_a, 'B': rough_b, 'C': rough_c}

if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    for k in (sys.argv[2:] or ROUGHS):
        r = build(ROUGHS[k](), MATS, BONES, out / f'crystal_lizard_{k}.geo.json', out / f'crystal_lizard_{k}.png', 2,
                  'geometry.crystal_lizard_lowpoly', glow_png=out / f'crystal_lizard_{k}_glowmask.png')
        print(k, r)
