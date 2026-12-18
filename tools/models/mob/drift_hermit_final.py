# -*- coding: utf-8 -*-
"""宿借り（drift_hermit）の箱の模型（12/02、手順 1 のラフ）。
  python -I tools/models/mob/drift_hermit_final.py <出力フォルダ>
潮の土地の浜の小さな宿借り（doc 44 の湧きの表「潮」、doc 08）。敵意なし。人が近いと殻に潜り、叩くと拾い物（小真珠）を一度だけ吐く。前は -Z。
形: 殻は白っぽい流木の丸太の切れ端を横倒しに背負う（前に暗い口、後ろに年輪、上に折れた枝の切り株が斜めに突き出る）。
  その前の下から珊瑚色の小さな蟹: 左の鋏だけ大きく（左右非対称）、細い目の柄 2 本、脚は左右 2 本ずつ外へ開いて節で折れる。
色: 流木は銀がかった生成り（木目の線）/ 蟹は珊瑚の橙（脚に生成りの帯）/ 鋏の先と目の柄の先は明るい / 口の中は暗い。
光る所: 流木の節穴の奥の小真珠（左右の両面。吐く拾い物から）。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror, build, seg, face_wh  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/drift_hermit_lowpoly.geo.json'
PPU = 2

MATS = {
    'dw': {'ramp': ['#5e584c', '#6f685b', '#81796a', '#938b7b', '#a59d8c', '#b6af9e', '#c6c0b0', '#d6d1c2'], 'pat': 'plain', 'noise': 0.3},
    'cr': {'ramp': ['#5a1c14', '#6d2418', '#812e1d', '#963a23', '#a9482a', '#bb5832', '#cb6a3e', '#d97e4c'], 'pat': 'plain', 'noise': 0.3},
    'cm': {'ramp': ['#8a7c66', '#9b8d76', '#ac9e87', '#bcaf98', '#cbbfa9', '#d8cdb9', '#e4dac8', '#efe7d7'], 'pat': 'plain', 'noise': 0.2},
    'dk': {'ramp': ['#120d0a', '#18120e', '#1e1712', '#251d17', '#2c231c', '#332921', '#3a2f26', '#41352b'], 'pat': 'plain', 'noise': 0.2},
    'cl': {'ramp': ['#000000'] * 8, 'pat': 'clear'},
}

P = {
    'k': '#120d0a', 'd': '#4a4438', 'D': '#3a352c', 'w': '#ddd8ca', 'W': '#efebe0', 'r': '#8a826f',
    'p': '#f4eef8', 'P': '#c9d8f0', 'o': '#d97e4c', 'O': '#f0a070', 'c': '#efe7d7', 'e': '#0a0808',
}


def paint(b, faces, fn, glow=''):
    dims = dict(zip(('north', 'south', 'east', 'west', 'up', 'down'), face_wh(b, PPU)))
    for f in faces:
        w, h = dims[f]
        b.art[f] = ([''.join(fn(x, y, w, h) for x in range(w)) for y in range(h)], P, glow)
    return b


def grain(x, y, w, h):
    """流木の面: 上の縁だけ明るく、長い割れ目を 2 本だけ（12/02: 毎段の縞は通気口に見えたのでやめた）"""
    if y == 0:
        return 'W'
    if y == h // 3 and 1 <= x < int(w * 0.6):
        return 'd'
    if y == (2 * h) // 3 and int(w * 0.45) <= x < w - 2:
        return 'd'
    return '.'


def grain_knot(x, y, w, h):
    """脇の面: 木目 + 真ん中に節穴と小真珠（光る）"""
    cx, cy = w // 2, h // 2
    dx, dy = x - cx, y - cy
    if dx in (0, -1) and dy in (0, -1):
        return 'p' if (dx, dy) == (-1, -1) else 'P'
    if -2 <= dx <= 1 and -2 <= dy <= 1:
        return 'k'
    if -3 <= dx <= 2 and -3 <= dy <= 2:
        return 'r'
    return grain(x, y, w, h)


def mouth(x, y, w, h):
    """前の口: 暗い穴と明るい木の縁"""
    if x in (0, w - 1) or y in (0, h - 1):
        return 'W'
    if x in (1, w - 2) or y in (1, h - 2):
        return 'r'
    return 'k'


def rings(x, y, w, h):
    """後ろの切り口: 丸い年輪（角は透けない木の縁）"""
    cx, cy = (w - 1) / 2, (h - 1) / 2
    d = ((x - cx) ** 2 + (y - cy) ** 2) ** 0.5
    if d > min(w, h) / 2:
        return 'r'
    return 'd' if int(d * 0.9) % 2 == 0 else 'w'


TILT = dict(rot=[-6, 0, 0], pivot=[0, 4, 2])


def shell():
    return [
        # 丸太: 縦長と横長の 2 つの箱を重ねて八角の切り口にする。前を少し上げる
        paint(Box('log', 'shell', [-2.2, 2.4, -3.8], [2.2, 7.8, 7.6], 'dw', **TILT), ('up', 'east', 'west'), grain),
        paint(Box('log_side', 'shell', [-2.9, 3.1, -3.6], [2.9, 7.1, 7.4], 'dw', **TILT), ('east', 'west'), grain_knot, 'pP'),
        paint(Box('log_mouth', 'shell', [-2.0, 3.0, -4.2], [2.0, 7.2, -3.7], 'dk', **TILT), ('north',), mouth),
        paint(Box('log_end', 'shell', [-2.4, 2.9, 7.5], [2.4, 7.3, 8.0], 'dw', **TILT), ('south',), rings),
        # 折れた枝の切り株（右上へ斜め）と、その先の割れ
        seg('branch', 'shell', (0.8, 7.4, 2.6), (2.4, 10.0, 4.4), 1.6, 1.6, 'dw'),
        seg('branch_tip', 'shell', (2.2, 9.7, 4.2), (2.9, 10.6, 4.5), 1.0, 1.0, 'cm'),
        # 左の小さな折れ枝（左右で形を変える）
        seg('twig', 'shell', (-1.8, 7.4, 5.4), (-3.2, 8.6, 6.8), 0.9, 0.9, 'dw'),
    ]


def crab():
    b = [
        Box('torso', 'body', [-2.0, 1.2, -4.0], [2.0, 3.2, 0.0], 'cr'),
        Box('belly', 'body', [-1.6, 0.8, -3.6], [1.6, 1.3, -0.4], 'cm'),
        # 頭: 小さな額の板と、目の柄 2 本・触角
        paint(Box('face', 'head', [-1.5, 2.4, -5.2], [1.5, 4.0, -3.4], 'cr'), ('north',),
              lambda x, y, w, h: 'O' if y == 0 else ('k' if y == h - 1 and x % 2 == 0 else '.')),
        seg('stalk_l', 'head', (-0.8, 3.6, -4.6), (-1.4, 5.6, -5.4), 0.6, 0.6, 'cr'),
        Box('eye_l', 'head', [-1.9, 5.4, -5.9], [-0.9, 6.4, -4.9], 'dk'),
        seg('ant_l', 'head', (-0.4, 3.4, -5.1), (-1.2, 4.4, -7.4), 0.3, 0.3, 'cm'),
    ]
    by = {x.name: x for x in b}
    for nm in ('stalk_l', 'eye_l', 'ant_l'):
        b.append(mirror(by[nm], nm[:-2] + '_r', 'head'))
    return b


def claws():
    # 左は大きな鋏（宿借りの片方の大きな鋏）、右は小さな鋏
    return [
        seg('arm_l', 'claw_l', (-1.6, 2.8, -2.8), (-2.6, 2.4, -4.4), 1.4, 1.4, 'cr'),
        paint(Box('palm_l', 'claw_l', [-3.6, 1.0, -5.8], [-1.6, 3.6, -3.8], 'cr'), ('east', 'west'),
              lambda x, y, w, h: 'O' if y == 0 else '.'),  # 12/02: 斜めの点の並びはやめた
        Box('finger_l', 'claw_l', [-3.4, 2.2, -7.0], [-2.0, 3.4, -5.6], 'cr', rot=[8, 0, 0], pivot=[-2.7, 2.8, -5.8]),
        Box('thumb_l', 'claw_l', [-3.2, 1.0, -6.8], [-2.2, 2.0, -5.6], 'cr', rot=[-10, 0, 0], pivot=[-2.7, 1.6, -5.8]),
        Box('tip_l', 'claw_l', [-3.3, 2.3, -7.4], [-2.1, 3.1, -6.8], 'cm', rot=[8, 0, 0], pivot=[-2.7, 2.8, -5.8]),
        seg('arm_r', 'claw_r', (1.6, 2.8, -2.8), (2.2, 2.6, -4.0), 1.0, 1.0, 'cr'),
        Box('palm_r', 'claw_r', [1.6, 1.8, -5.2], [2.8, 3.4, -3.8], 'cr'),
        Box('finger_r', 'claw_r', [1.8, 2.4, -6.2], [2.6, 3.2, -5.0], 'cm'),
        Box('thumb_r', 'claw_r', [1.9, 1.8, -5.9], [2.5, 2.4, -5.0], 'cm'),
    ]


def legs():
    b = []
    for tag, z, back in (('1', -1.2, -0.8), ('2', 0.4, 0.8)):
        bone = f'leg_l{tag}'
        knee = (-3.8, 3.6, z + back)
        foot = (-4.6, 0.0, z + back * 2.2)
        b.append(seg(f'thigh_l{tag}', bone, (-1.6, 2.6, z), knee, 1.0, 1.0, 'cr'))
        b.append(seg(f'shin_l{tag}', bone, knee, foot, 0.9, 0.9, 'cr'))
        b.append(seg(f'band_l{tag}', bone, (knee[0] - 0.1, knee[1] - 0.6, knee[2] + back * 0.2),
                     (knee[0] - 0.2, knee[1] - 1.0, knee[2] + back * 0.3), 1.0, 1.0, 'cm'))
    out = []
    for x in b:
        out.append(x)
        out.append(mirror(x, x.name.replace('_l', '_r'), x.bone.replace('_l', '_r')))
    return out


def model():
    return shell() + crab() + claws() + legs()


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    r = build(model(), MATS, BONES, out / 'drift_hermit_F.geo.json', out / 'drift_hermit_F.png', PPU,
              'geometry.drift_hermit_lowpoly', glow_png=out / 'drift_hermit_glow.png')
    print(r)
