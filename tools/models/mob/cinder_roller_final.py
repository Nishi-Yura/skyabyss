# -*- coding: utf-8 -*-
"""燠虫（cinder_roller）の箱の模型（12/02、手順 1 のラフ。組 ember04）。
  python -I tools/models/mob/cinder_roller_final.py <出力フォルダ> [--curled]
余燼の土地の大きな団子虫（doc 13 の 6・CinderRoller.java）。ふだんは歩き、人を見ると丸まってまっすぐ転がって来る。
壁にぶつかると目を回して開き、腹が光る。骨は今の geo のまま。root が Y 180° なので頭（seg8・触角）は +Z、尾（seg0・uropods）は -Z。左は +X（leg*_l）。
形: 9 節の低く幅の広い殻。節ごとに 3 段（芯・中・天板）で、天板は前後に長く瓦のように重なる（丸まると球が閉じる）。
殻の脇は脚の上へ反り下がる縁（灰ひきずりの高い弧の甲と違い、低く平たい鎧の帯）。天板の自由な縁に錆の赤の線、背の筋に小さな瘤。
頭は平たい額の板と短い 2 本の触角、尾は 2 本の尾肢。
色: 殻は玄武岩の黒灰 / 縁の線は錆の赤（光らない）/ 節の間の膜は暗い茶 / 光る所は腹の帯（熾の橙）だけ（目を回して開くと見える）。
--curled を付けると、丸まった構え（アニメ curled の回転と移動）を掛けた確かめ用の geo も書く。
"""
import copy
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror, build  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/cinder_roller_lowpoly.geo.json'

MATS = {
    'sh': {'ramp': ['#141110', '#1c1816', '#25201d', '#2e2824', '#38312c', '#433a34', '#4e443d', '#5a4f47'], 'pat': 'plain', 'noise': 0.3},
    'sh2': {'ramp': ['#100d0c', '#171311', '#1e1916', '#26201c', '#2e2722', '#372f29', '#403730', '#4a4038'], 'pat': 'plain', 'noise': 0.3},
    'mb': {'ramp': ['#120a08', '#180d0a', '#1e110c', '#24150f', '#2a1912', '#311d15', '#382118', '#40261b'], 'pat': 'plain', 'noise': 0.2},
    'dk': {'ramp': ['#0e0b0a', '#14100e', '#1a1512', '#211a16', '#28201b', '#302620', '#382c25', '#41332b'], 'pat': 'plain', 'noise': 0.2},
    'rs': {'ramp': ['#3a1409', '#4a1a0c', '#5a200f', '#6a2712', '#7a2e16', '#8a361a', '#9a3e1e', '#aa4723'], 'pat': 'plain', 'noise': 0.3},
    'em': {'ramp': ['#b8401a', '#cc4e1c', '#de5e1e', '#ee7022', '#f8862a', '#ff9e36', '#ffb848', '#ffd060'], 'pat': 'plain', 'noise': 0.3, 'glow': True},
}

P = {'r': '#7a2e16', 'R': '#a8441e', 'k': '#0e0b0a', 'n': '#4e443d', 'N': '#5a4f47', 'o': '#c0561e', 'O': '#e08030'}

# 節の大きさ（0 = 尾 … 8 = 頭）: 幅の倍率と天板の高さ
SCALE = [0.62, 0.8, 0.9, 1.0, 1.0, 1.0, 0.9, 0.8, 0.62]


def zseg(name, bone, a, b, h, w, mat, ext=(0.0, 0.0), **kw):
    """a から b へ伸びる角材。Z に長い箱を X と Y だけで回す（断面が転がらない）"""
    dx, dy, dz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
    ln = math.sqrt(dx * dx + dy * dy + dz * dz)
    rx = math.degrees(math.asin(dy / ln))
    ry = math.degrees(math.atan2(dx, dz))
    return Box(name, bone, [a[0] - w / 2, a[1] - h / 2, a[2] - ext[0]], [a[0] + w / 2, a[1] + h / 2, a[2] + ln + ext[1]], mat,
               rot=[round(rx, 3), round(ry, 3), 0], pivot=list(a), **kw)


def q(v):
    """0.25 刻みに丸める（面の画素が割り切れるように）"""
    return round(v * 4) / 4


def plate_up(wpx, dpx, free_first, nub):
    """天板の上（wpx x dpx、1 行目が -Z）: 自由な縁に錆の線 2 行、背の筋に瘤の影"""
    rows = [['.'] * wpx for _ in range(dpx)]
    edge = (0, 1) if free_first else (dpx - 1, dpx - 2)
    for x in range(wpx):
        rows[edge[0]][x] = 'R'
        rows[edge[1]][x] = 'r'
    if nub:
        c = wpx // 2
        for y in range(2, dpx - 2):
            rows[y][c - 1] = 'n'
            rows[y][c] = 'N'
    return [''.join(r) for r in rows]


def segment(i):
    z = -9.75 + 2.5 * i
    s = SCALE[i]
    bone = f'seg{i}'
    top = q(1.5 + 8.2 * (0.55 + 0.45 * s))     # 天板の上の高さ
    tilt = -6 if i < 4 else (6 if i > 4 else 0)  # 尾の側は前の縁、頭の側は後ろの縁が上がり、自由な縁を見せる
    hw_core, hw_mid, hw_top = q(4.5 * s), q(5.5 * s), q(3.75 * s)
    b = [
        Box(f'core{i}', bone, [-hw_core, 2.5, z - 1.5], [hw_core, q(top - 3.5), z + 1.5], 'sh2'),
        Box(f'mid{i}', bone, [-hw_mid, q(top - 5.0), z - 2.25], [hw_mid, q(top - 2.0), z + 2.25], 'sh', rot=[tilt * 0.5, 0, 0] if tilt else None,
            pivot=[0, top - 3, z] if tilt else None, art={'up': (plate_up(int(round(hw_mid * 4)), 9, i <= 4, False), P, '')}),
        Box(f'top{i}', bone, [-hw_top, q(top - 2.25), z - 3.0], [hw_top, top, z + 3.0], 'sh', rot=[tilt, 0, 0] if tilt else None,
            pivot=[0, top - 1, z] if tilt else None,
            art={'up': (plate_up(int(round(hw_top * 4)), 12, i < 4, True), P, '')} if i != 4 else
            {'up': (plate_up(int(round(hw_top * 4)), 12, True, True), P, '')}),
        # 脇の縁: 脚の上へ反り下がる（左。右は鏡）
        Box(f'skirt{i}_l', bone, [q(hw_mid - 1.0), 2.25, z - 2.0], [q(hw_mid + 0.75), q(top - 4.25), z + 2.0], 'sh',
            rot=[0, 0, -14], pivot=[hw_mid - 0.5, top - 4.25, z],
            art={'south': (['rrrr'] + ['....'] * 6, P, ''), 'north': (['rrrr'] + ['....'] * 6, P, '')}),
        # 腹の帯（光る。開くと見える）
        Box(f'belly{i}', bone, [-q(3.25 * s), 2.0, z - 1.25], [q(3.25 * s), 2.5, z + 1.25], 'em'),
    ]
    if i < 8:
        mz = -8.5 + 2.5 * i
        b.append(Box(f'mem{i}', f'mem{i}', [-q(3.75 * s), 2.25, mz - 1.0], [q(3.75 * s), q(top - 2.5), mz + 1.0], 'mb'))
    return b


def legs():
    b = []
    for k in range(1, 8):
        z = -9.75 + 2.5 * k
        spread = (k - 4) * 0.45   # 前の脚は前へ、後ろの脚は後ろへ
        p = (1.5, 2.5, z)
        knee = (3.75, 2.75, z + spread * 0.6)
        foot = (4.75, 0.0, z + spread * 1.4)
        b.append(zseg(f'lega{k}_l', f'leg{k}_l', p, knee, 0.75, 0.75, 'dk', ext=(0.25, 0.25)))
        b.append(zseg(f'legb{k}_l', f'leg{k}_l', knee, foot, 0.5, 0.5, 'dk', ext=(0.15, 0)))
        b.append(Box(f'legt{k}_l', f'leg{k}_l', [foot[0] - 0.3, 0.0, foot[2] - 0.3], [foot[0] + 0.3, 0.5, foot[2] + 0.3], 'rs'))
    return b


def head_tail():
    return [
        # 頭（seg8 の前）: 平たい額の板と顔
        Box('face', 'seg8', [-2.75, 2.25, 11.0], [2.75, 5.75, 12.5], 'dk',
            art={'south': (['kkkkkkkkkkk', 'kkkkkkkkkkk', 'kOoKkkkKoOk'.replace('K', 'k'), 'kookkkkkook', 'kkkkkkkkkkk',
                            'kkkrkkkrkkk', 'kkkrRkRrkkk'], P, '')}),
        Box('brow', 'seg8', [-3.5, 5.0, 10.5], [3.5, 6.75, 13.25], 'sh', rot=[16, 0, 0], pivot=[0, 6, 10.5],
            art={'up': (['..............'] * 4 + ['rrrrrrrrrrrrrr', 'RRRRRRRRRRRRRR'], P, '')}),
        # 触角（左 +X）: 前へ、外へ、先は少し下がる
        zseg('anta_l', 'antenna_l', (1.25, 2.75, 11.25), (2.75, 3.75, 14.25), 0.5, 0.5, 'dk', ext=(0.25, 0)),
        zseg('antb_l', 'antenna_l', (2.75, 3.75, 14.25), (4.25, 3.0, 16.0), 0.5, 0.5, 'rs', ext=(0.1, 0)),
        # 尾肢（左 +X）
        zseg('uro_l', 'uropods', (1.5, 2.5, -10.25), (2.25, 2.0, -13.5), 0.75, 0.75, 'sh', ext=(0.5, 0)),
        zseg('urot_l', 'uropods', (2.25, 2.0, -13.5), (2.5, 1.75, -14.75), 0.5, 0.5, 'rs', ext=(0.1, 0)),
    ]


def model():
    b = []
    for i in range(9):
        b += segment(i)
    b += legs() + head_tail()
    out = []
    for x in b:
        out.append(x)
        if x.name.endswith('_l'):
            nb = x.bone
            if nb.startswith('leg') or nb.startswith('antenna'):
                nb = nb[:-2] + '_r'
            out.append(mirror(x, x.name[:-2] + '_r', nb))
    return out


def curled(geo_path, out_path):
    """確かめ用: アニメ curled の構え（節 i を X に 160 - 40 i 度回し、(0, 4.5, -z) 動かす）を geo に焼く"""
    g = json.loads(Path(geo_path).read_text(encoding='utf-8'))
    bones = g['minecraft:geometry'][0]['bones']
    by = {b['name']: b for b in bones}
    kids = {}
    for b in bones:
        kids.setdefault(b.get('parent'), []).append(b['name'])

    def sub(n):
        r = [n]
        for c in kids.get(n, []):
            r += sub(c)
        return r
    for i in range(9):
        z = by[f'seg{i}']['pivot'][2]
        off = [0, 4.5, -z]
        for n in sub(f'seg{i}'):
            bb = by[n]
            bb['pivot'] = [bb['pivot'][k] + off[k] for k in range(3)]
            for c in bb.get('cubes', []):
                c['origin'] = [c['origin'][k] + off[k] for k in range(3)]
                if 'pivot' in c:
                    c['pivot'] = [c['pivot'][k] + off[k] for k in range(3)]
        by[f'seg{i}']['rotation'] = [160 - 40 * i, 0, 0]
    Path(out_path).write_text(json.dumps(g), encoding='utf-8')


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    geo = out / 'cinder_roller_F.geo.json'
    r = build(model(), MATS, BONES, geo, out / 'cinder_roller_F.png', 2,
              'geometry.cinder_roller_lowpoly', glow_png=out / 'cinder_roller_glow.png')
    print(r)
    if '--curled' in sys.argv:
        curled(geo, out / 'cinder_roller_curled.geo.json')
