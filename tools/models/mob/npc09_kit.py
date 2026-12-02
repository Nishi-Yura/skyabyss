# -*- coding: utf-8 -*-
"""組 npc09（浜拾いのアオ・月の前の自分 1〜3）の設計ファイルが共に使う小さな道具（12/02、手順 1）。
前は -Z（hairB が +Z）。体の比率はプレイヤーと同じ（頭 8・胴 12・腕と脚 12）。ppu 2。
今の geo では左右の前腕が前へ曲がり、手が受け口 prop_l (5.17, 12.19, -4.41)・prop_r (-4.49, 11.15, -2.26) にある。
前腕は ash_kit.rod_x で肘から手へ斜めに置き、手を受け口に合わせる。"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror, build  # noqa: E402
from ash_kit import check, rod_x, ramp  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
PPU = 2
SIDE = {'legL': 'legR', 'armL': 'armR', 'foreL': 'foreR', 'prop_l': 'prop_r'}


def M(c0, c1, pat='plain', noise=0.4, **kw):
    d = {'ramp': ramp(c0, c1), 'pat': pat, 'noise': noise}
    d.update(kw)
    return d


def mir(b, name=None, bone=None):
    """mobkit.mirror に、east/west の絵の前後の反転を足したもの"""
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


def arms(sleeve, cuff, hand, upper_mat=None, fore_mat=None, wide=0.0, r_fore=None, dx=0.0):
    """上腕（箱）・前腕（肘から受け口の手へ斜めの角材）・袖口・手。左を作り右へ写す（右の前腕は手が低く前に少ない）"""
    up = Box('upper_l', 'armL', [4.2 - wide * 0.3, 15.4, -1.6 - wide * 0.3], [7.2 + wide, 21.9, 1.6 + wide * 0.3], upper_mat or sleeve)
    b = [up, mir(up)]
    fm = fore_mat or sleeve
    w = 2.8 + wide * 0.6
    b.append(rod_x('fore_l', 'foreL', (5.7, 16.6, -0.3), (5.7, 12.0, -3.6), w, w, fm))
    b.append(rod_x('cuff_l', 'foreL', (5.7, 12.9, -2.95), (5.7, 11.7, -3.9), w + 0.3, w + 0.3, cuff))
    b.append(rod_x('hand_l', 'foreL', (5.7, 12.0, -3.6), (5.7, 10.4, -4.9), 2.3, 2.3, hand))
    rb = r_fore or (16.6, 12.0, -2.4)
    b.append(rod_x('fore_r', 'foreR', (-5.7, rb[0], -0.3), (-5.7, rb[1], rb[2]), w, w, fm))
    b.append(rod_x('cuff_r', 'foreR', (-5.7, rb[1] + 0.9, rb[2] * 0.85), (-5.7, rb[1] - 0.3, rb[2] * 1.12), w + 0.3, w + 0.3, cuff))
    b.append(rod_x('hand_r', 'foreR', (-5.7, rb[1], rb[2]), (-5.7, rb[1] - 1.6, rb[2] - 0.8), 2.3, 2.3, hand))
    if dx:
        for x in b:
            k = dx if x.frm[0] + x.to[0] > 0 else -dx
            x.frm[0] += k
            x.to[0] += k
            if x.pivot:
                x.pivot[0] += k
    return b


def legs(pants, boot, boot_top=4.0, boot_wide=0.0):
    lg = Box('leg_l', 'legL', [0.1, boot_top - 0.4, -1.9], [3.9, 11.9, 1.9], pants)
    bt = Box('boot_l', 'legL', [-0.1 - boot_wide, 0, -2.4 - boot_wide], [4.1 + boot_wide, boot_top, 2.1 + boot_wide], boot)
    return pair(lg, bt)


def torso(mat, w=4.2, d=2.1, y0=11.6, y1=21.8):
    return Box('torso', 'body', [-w, y0, -d], [w, y1, d], mat)


def head(face, pal, glow=''):
    h = Box('head', 'head', [-4, 21.6, -4], [4, 29.6, 4], 'sk')
    h.art['north'] = (face, pal, glow)
    return h


def run(name, boxes, mats):
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    check(boxes, mats)
    bones = ROOT / f'src/main/resources/assets/skyabyss/geo/entity/{name}_lowpoly.geo.json'
    r = build(boxes, mats, bones, out / f'{name}_F.geo.json', out / f'{name}_F.png', PPU,
              f'geometry.{name}_lowpoly', glow_png=out / f'{name}_glow.png')
    print(r)
