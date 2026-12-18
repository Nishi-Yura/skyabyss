# -*- coding: utf-8 -*-
"""町の限定の人 4 人（組 npc03: 灰を運ぶ弟子・パン焼き・旅の吟遊詩人・鐘守）の設計ファイルが共に使う小さな道具（12/02、手順 1）。
mobkit・ash_kit にない分だけ: 左右の対（脇の絵の前後も返す）・頭の 6 面の絵・書き出しの手順。前は -Z（町の客の geo）。"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror, build  # noqa: E402
from ash_kit import check  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
PPU = 2
LR = {'legL': 'legR', 'armL': 'armR', 'foreL': 'foreR', 'prop_l': 'prop_r',
      'legR': 'legL', 'armR': 'armL', 'foreR': 'foreL', 'prop_r': 'prop_l'}


def mir(b, name=None, bone=None):
    """X を返した写し。mobkit.mirror は east/west の絵の前後を返さないので、ここで返す。骨は左右を入れ替える"""
    m = mirror(b, name or (b.name[:-2] + ('_r' if b.name.endswith('_l') else '_l')), bone or LR.get(b.bone, b.bone))
    for f in ('east', 'west'):
        if f in m.art:
            lines, pal, gl = m.art[f]
            m.art[f] = ([ln[::-1] for ln in lines], pal, gl)
    return m


def pair(boxes, names):
    """names の箱の左右の写しを足して返す"""
    out = []
    for x in boxes:
        out.append(x)
        if x.name in names:
            out.append(mir(x))
    return out


def side_lines(fn, w, h, face):
    """fn(zf, y) -> 1 字。zf は前（-Z）からの列、y は上からの行。east は列 0 が後ろ、west は列 0 が前"""
    return [''.join(fn((w - 1 - c) if face == 'east' else c, y) for c in range(w)) for y in range(h)]


def head_art(b, pal, face, side_fn, back, top, glow=''):
    """頭の箱へ 6 面の絵: 前 = face の行、脇 = side_fn(zf, y)、後ろ = back の行、上 = top の 1 字で塗る"""
    w = len(face[0])
    h = len(face)
    b.art['north'] = (face, pal, glow)
    b.art['east'] = (side_lines(side_fn, w, h, 'east'), pal, glow)
    b.art['west'] = (side_lines(side_fn, w, h, 'west'), pal, glow)
    b.art['south'] = (back, pal, glow)
    b.art['up'] = ([top * w] * w, pal, glow)
    return b


def fill(b, face, ch, pal):
    """面を 1 字で塗る（縁の線は残らないので、塗り色の板にしたい所だけ）"""
    from ash_kit import wh
    w, h = wh(b, face)
    b.art[face] = ([ch * w] * h, pal, '')
    return b


def unplane(boxes, eps=0.05):
    """回していない箱どうしで同じ向きの面が同じ平面に重なると、ゲームでちらつく。小さい方の箱のその面を eps だけ外へ出す"""
    for _ in range(4):
        if not _unplane1(boxes, eps):
            break
    return boxes


def _unplane1(boxes, eps):
    flat = [b for b in boxes if not b.rot]
    vol = lambda b: b.size()[0] * b.size()[1] * b.size()[2]
    moved = False
    for i, a in enumerate(flat):
        for c in flat[i + 1:]:
            for ax in range(3):
                o = [k for k in range(3) if k != ax]
                if not all(min(a.to[k], c.to[k]) - max(a.frm[k], c.frm[k]) > 1e-6 for k in o):
                    continue
                s = c if vol(c) <= vol(a) else a
                if abs(a.frm[ax] - c.frm[ax]) < 1e-6:
                    s.frm[ax] -= eps
                    moved = True
                if abs(a.to[ax] - c.to[ax]) < 1e-6:
                    s.to[ax] += eps
                    moved = True
    return moved


def run(name, boxes, mats):
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    unplane(boxes)
    check(boxes, mats)
    bones = ROOT / f'src/main/resources/assets/skyabyss/geo/entity/npc_{name}_lowpoly.geo.json'
    r = build(boxes, mats, bones, out / f'npc_{name}_F.geo.json', out / f'npc_{name}_F.png', PPU,
              f'geometry.npc_{name}_lowpoly', glow_png=out / f'npc_{name}_glow.png')
    print(r)
