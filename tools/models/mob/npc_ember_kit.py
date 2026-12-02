# -*- coding: utf-8 -*-
"""余燼の地の客 NPC 4 人（npc_guest_ember_survivor・ember_watch・emberfort_smith・emberfort_survivor）の設計ファイルが共に使う道具
（12/02、手順 1 の組 npc06）。プレイヤーの比率の体（脚 0〜11.8・胴 11.8〜21.6・頭 21.6〜29.6）を、各自の geo の
肘・手の支点に合わせて置く。前は -Z（north）。ppu 2。"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror, build  # noqa: E402
from ash_kit import check, rod_x, ramp  # noqa: E402,F401

ROOT = Path(__file__).resolve().parents[3]
PPU = 2


def geo_path(name):
    return ROOT / f'src/main/resources/assets/skyabyss/geo/entity/{name}_lowpoly.geo.json'


def pivots(name):
    g = json.loads(geo_path(name).read_text(encoding='utf-8'))['minecraft:geometry'][0]['bones']
    return {b['name']: b['pivot'] for b in g}


def mir(b, name, bone=None):
    """mobkit.mirror は east/west の絵の前後を返さないので、ここで返す"""
    bone = bone or {'legL': 'legR', 'armL': 'armR', 'foreL': 'foreR', 'prop_l': 'prop_r'}.get(b.bone, b.bone)
    m = mirror(b, name, bone)
    for f in ('east', 'west'):
        if f in m.art:
            lines, pal, gl = m.art[f]
            m.art[f] = ([ln[::-1] for ln in lines], pal, gl)
    return m


def pair(boxes, names):
    """名前が _l で終わる箱に _r の写しを足す"""
    out = []
    for x in boxes:
        out.append(x)
        if x.name in names:
            out.append(mir(x, x.name[:-2] + '_r'))
    return out


def M(c0, c1, pat='cloth', noise=0.4, **kw):
    d = {'ramp': ramp(c0, c1), 'pat': pat, 'noise': noise}
    d.update(kw)
    return d


def arm(pv, side, sleeve, skin, upper_bot=None, w=3.0, fore_mat=None, cuff=None, hand=True):
    """肩から肘まで縦の袖、肘から手の支点まで斜めの前腕（rod_x）、手の箱。side = 'L' or 'R'"""
    s = 1 if side == 'L' else -1
    arm_b, fore_b, prop_b = 'arm' + side, 'fore' + side, 'prop_' + side.lower()
    ex, ey, ez = pv[fore_b]
    hx, hy, hz = pv[prop_b]
    cx = (ex + hx) / 2 + 0.6 * s
    ub = upper_bot if upper_bot is not None else ey - 1.0
    b = [Box(f'upper_{side.lower()}', arm_b, [cx - w / 2, ub, ez - w / 2 + 0.4], [cx + w / 2, 21.8, ez + w / 2 + 0.4], sleeve)]
    fm = fore_mat or sleeve
    b.append(rod_x(f'fore_{side.lower()}', fore_b, (cx, ey + 1.2, ez + 0.3), (cx, hy + 0.6, hz + 0.3), w - 0.3, w - 0.3, fm))
    if cuff:
        b.append(rod_x(f'cuff_{side.lower()}', fore_b, (cx, hy + 0.9, hz + 0.25), (cx, hy + 2.3, hz + 0.25 + (ez - hz) * 0.3), w + 0.1, w + 0.1, cuff))
    if hand:
        b.append(Box(f'hand_{side.lower()}', prop_b, [cx - 1.3, hy - 1.6, hz - 1.2], [cx + 1.3, hy + 1.0, hz + 1.4], skin))
    return b


def legs(pants, boot, boot_top=3.8, pants_bot=None, wide=0.0):
    pb = boot_top - 0.4 if pants_bot is None else pants_bot
    b = [Box('leg_l', 'legL', [-0.05, pb, -2.0], [3.95 + wide, 11.9, 2.0], pants),
         Box('boot_l', 'legL', [-0.2, 0, -2.4], [4.1 + wide, boot_top, 2.3], boot)]
    return pair(b, ('leg_l', 'boot_l'))


def face_box(face_art, pal, glow='', mat='sk', y0=21.6):
    """頭の箱（8×8×8）。face_art は 16×16 の絵（north = 顔）"""
    h = Box('head', 'head', [-4, y0, -4], [4, y0 + 8, 4], mat)
    h.art['north'] = (face_art, pal, glow)
    return h


def run(name, boxes, mats):
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    check(boxes, mats)
    r = build(boxes, mats, geo_path(name), out / f'{name}_F.geo.json', out / f'{name}_F.png', PPU,
              f'geometry.{name}_lowpoly', glow_png=out / f'{name}_glow.png')
    print(r)
