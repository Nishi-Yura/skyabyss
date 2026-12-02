# -*- coding: utf-8 -*-
"""組 npc13（機織り・骨削りのゴンジ・鐘打ちのハル・風車番のカザミ）の設計ファイルが共に使う小さな道具（12/02、手順 1）。
前は -Z（hairB が +Z）。体の比率はプレイヤーと同じ（脚 0〜11.8・胴 11.8〜21.6・頭 21.6〜29.6）。ppu 2。
腕は各自の geo の肘・手の支点から作る（左手が胸の前へ上がる人がいる）。前腕は rod3 で肘から手へ斜めに置く。
rod3 は npc10_kit と同じ式（他の組の道具を書き換えないよう、ここへ写した）。"""
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror, build, seg  # noqa: E402,F401
from ash_kit import check, ramp, draw, rod_x  # noqa: E402,F401

ROOT = Path(__file__).resolve().parents[3]
PPU = 2
SIDE = {'legL': 'legR', 'armL': 'armR', 'foreL': 'foreR', 'prop_l': 'prop_r'}


def M(c0, c1, pat='plain', noise=0.4, **kw):
    d = {'ramp': ramp(c0, c1), 'pat': pat, 'noise': noise}
    d.update(kw)
    return d


def geo_path(name):
    return ROOT / f'src/main/resources/assets/skyabyss/geo/entity/{name}_lowpoly.geo.json'


def pivots(name):
    g = json.loads(geo_path(name).read_text(encoding='utf-8'))['minecraft:geometry'][0]['bones']
    return {b['name']: b['pivot'] for b in g}


def mir(b, name=None, bone=None):
    """mobkit.mirror に east/west の絵の前後の反転を足したもの"""
    m = mirror(b, name or (b.name[:-2] + '_r' if b.name.endswith('_l') else b.name + '_m'),
               bone or SIDE.get(b.bone, b.bone))
    for f in ('east', 'west'):
        if f in m.art:
            lines, pal, gl = m.art[f]
            m.art[f] = ([ln[::-1] for ln in lines], pal, gl)
    return m


def pair(*boxes):
    out = []
    for b in boxes:
        out += [b, mir(b)]
    return out


def rod3(name, bone, a, b, w, d, mat, **kw):
    """a から b へ伸びる角材。断面は幅 w（X）・奥行き d。X と Y だけで回す（転がらない）"""
    dx, dy, dz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
    ln = math.sqrt(dx * dx + dy * dy + dz * dz)
    ux, uy, uz = dx / ln, dy / ln, dz / ln
    s = math.sqrt(max(0.0, 1 - uy * uy))
    if uz < 0:
        s = -s
    th = math.atan2(s, uy)
    ph = math.atan2(-ux / s, uz / s) if abs(s) > 1e-6 else 0.0
    rx, ry = -math.degrees(th), -math.degrees(ph)
    return Box(name, bone, [a[0] - w / 2, a[1], a[2] - d / 2], [a[0] + w / 2, a[1] + ln, a[2] + d / 2], mat,
               rot=[round(rx, 2), round(ry, 2), 0], pivot=list(a), **kw)


def arm(pv, side, sleeve, cuff, hand, w=3.0, ux=None, top=21.9, upper_mat=None, cuff_len=1.4, fore_mat=None):
    """肩から肘まで縦の袖（arm 骨）、肘から手の受け口へ斜めの前腕（fore 骨）、袖口、手（fore 骨）"""
    arm_b, fore_b, prop_b = 'arm' + side, 'fore' + side, 'prop_' + side.lower()
    ex, ey, ez = pv[fore_b]
    hx, hy, hz = pv[prop_b]
    cx = ex if ux is None else ux
    t = side.lower()
    out = [Box(f'upper_{t}', arm_b, [cx - w / 2, ey - 0.9, ez / 2 - w / 2 - 0.1], [cx + w / 2, top, ez / 2 + w / 2 + 0.1], upper_mat or sleeve)]
    a = (cx, ey + 0.4, ez / 2)
    hp = (hx, hy + 0.6, hz)
    L = math.dist(a, hp)
    u = [(hp[i] - a[i]) / L for i in range(3)]
    out.append(rod3(f'fore_{t}', fore_b, a, hp, w - 0.3, w - 0.3, fore_mat or sleeve))
    if cuff:
        c0 = [hp[i] - u[i] * cuff_len for i in range(3)]
        out.append(rod3(f'cuff_{t}', fore_b, c0, [hp[i] + u[i] * 0.2 for i in range(3)], w + 0.1, w + 0.1, cuff))
    if hand:
        h0 = [hp[i] - u[i] * 0.3 for i in range(3)]
        out.append(rod3(f'hand_{t}', fore_b, h0, [hp[i] + u[i] * 1.9 for i in range(3)], 2.3, 2.3, hand))
    return out


def legs(pants, boot, boot_top=4.0, boot_wide=0.0, pants_wide=0.0):
    lg = Box('leg_l', 'legL', [0.1 - pants_wide * 0.3, boot_top - 0.4, -1.9 - pants_wide * 0.5], [3.9 + pants_wide, 11.9, 1.9 + pants_wide * 0.5], pants)
    bt = Box('boot_l', 'legL', [-0.1 - boot_wide, 0, -2.4 - boot_wide], [4.1 + boot_wide, boot_top, 2.1 + boot_wide], boot)
    return pair(lg, bt)


def sym(rows):
    """左半分（8 字）の行を左右に写して 16 字の顔の絵にする。16 字の行はそのまま"""
    return [r if len(r) == 16 else r + r[::-1] for r in rows]


def head(face, pal, glow='', mat='sk'):
    """頭の箱（8×8×8）。face は 16×16 の絵（north = 顔）"""
    h = Box('head', 'head', [-4, 21.6, -4], [4, 29.6, 4], mat)
    h.art['north'] = (face, pal, glow)
    return h


def run(name, boxes, mats):
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    check(boxes, mats)
    r = build(boxes, mats, geo_path(name), out / f'{name}_F.geo.json', out / f'{name}_F.png', PPU,
              f'geometry.{name}_lowpoly', glow_png=out / f'{name}_glow.png')
    print(r)
