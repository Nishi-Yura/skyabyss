# -*- coding: utf-8 -*-
"""敵・NPC の箱の模型の道具（2026-12-01）。

設計ファイル（tools/models/mob/<名前>_*.py）が箱を 1 つずつ書く → この道具が
  1) 面ごとの UV を詰め、
  2) 素材ごとに下塗りし（面の向きの明暗・上から下への陰・2 画素のまだら・上の縁の明るい線・下の縁の暗い線・素材の模様）、
  3) 設計ファイルが置いた画素（目・縫い目・眼鏡など。decal）を描き、
  4) Blockbench に読ませる geo（骨は今の geo の名前と支点のまま）と絵、光る素材の発光マスクを書く。
形の直し・筆入れは Blockbench（MCP）で行う。座標は geo の座標（Blockbench の画面では X が反転して見える）。

Box(name, bone, frm, to, mat, rot=None, pivot=None, decals=None)
  decals = {'north': [(x, y, 'mat', idx), ...]}  面の左上からの画素。idx は素材の色の段（0 暗い〜）
"""
import json
import math
from pathlib import Path

from PIL import Image

DIRB = {'up': 5.2, 'north': 4.2, 'south': 3.8, 'east': 3.6, 'west': 3.6, 'down': 2.0}


def hexrgb(h):
    h = h.lstrip('#')
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (255,)


def hsh(*a):
    v = 2166136261
    for x in a:
        v = ((v ^ (int(x) & 0xffffffff)) * 16777619) & 0xffffffff
    v ^= v >> 13
    v = (v * 0x5bd1e995) & 0xffffffff
    return (v & 0xffff) / 65535.0


class Box:
    def __init__(self, name, bone, frm, to, mat, rot=None, pivot=None, decals=None, rim=True, inflate=0, art=None):
        self.tiles = []  # [(面の並び, 絵の行, 色, 光る字, 上からの行（負なら下から）)] 手で描いた小さな模様を面の幅いっぱいに繰り返す
        self.art = art or {}  # {'east': (['..ab', ...], {'a': '#hex', ...}, '発光する字')} 面に描く絵（'.' は下地のまま、透ける素材なら透明）
        self.name, self.bone, self.mat = name, bone, mat
        self.frm = [min(frm[i], to[i]) for i in range(3)]
        self.to = [max(frm[i], to[i]) for i in range(3)]
        self.rot, self.pivot = rot, pivot
        self.decals = decals or {}
        self.rim = rim

    def size(self):
        return [self.to[i] - self.frm[i] for i in range(3)]


def mirror(b, name=None, bone=None):
    """X を反転した写し（左右の対）。decal も左右を返す"""
    rot = None if b.rot is None else [b.rot[0], -b.rot[1], -b.rot[2]]
    piv = None if b.pivot is None else [-b.pivot[0], b.pivot[1], b.pivot[2]]
    m = Box(name or b.name + '_m', bone or b.bone, [-b.to[0], b.frm[1], b.frm[2]], [-b.frm[0], b.to[1], b.to[2]],
            b.mat, rot, piv, None, b.rim)
    w = {f: d for f, d in zip(('north', 'south', 'east', 'west', 'up', 'down'), face_wh(b, 1.0))}
    dec = {}
    for f, lst in b.decals.items():
        nf = {'east': 'west', 'west': 'east'}.get(f, f)
        fw = w[f][0]
        dec[nf] = [(fw - 1 - x if f in ('north', 'south', 'up', 'down') else x, y, m_, i) for x, y, m_, i in lst]
    m.decals = dec
    art = {}
    for f, (lines, pal, glow) in b.art.items():
        nf = {'east': 'west', 'west': 'east'}.get(f, f)
        art[nf] = ([ln[::-1] for ln in lines] if f in ('north', 'south', 'up', 'down') else lines, pal, glow)
    m.art = art
    sw = {'east': 'west', 'west': 'east'}
    m.tiles = [(tuple(sw.get(f, f) for f in fs), ln, pal, gl, y0) for fs, ln, pal, gl, y0 in b.tiles]
    return m


def face_wh(b, ppu):
    sx, sy, sz = b.size()
    r = lambda v: max(1, int(round(v * ppu)))
    return [(r(sx), r(sy)), (r(sx), r(sy)), (r(sz), r(sy)), (r(sz), r(sy)), (r(sx), r(sz)), (r(sx), r(sz))]


FACES = ('north', 'south', 'east', 'west', 'up', 'down')


def pack(rects, width):
    """棚詰め。rects = [(key, w, h)] -> {key: (x, y)}, 高さ"""
    order = sorted(rects, key=lambda r: (-r[2], -r[1]))
    x = y = rowh = 0
    pos = {}
    for k, w, h in order:
        if x + w > width:
            x, y, rowh = 0, y + rowh, 0
        pos[k] = (x, y)
        x += w
        rowh = max(rowh, h)
    return pos, y + rowh


# ---- 塗り ----

def paint_face(img, glow, x0, y0, w, h, mat, face, seed, rim):
    ramp = mat['ramp']
    n = len(ramp)
    pat = mat.get('pat', 'plain')
    base = mat.get('dirb', DIRB).get(face, DIRB[face]) * (n - 1) / 7.0 + mat.get('bias', 0)
    side = face not in ('up', 'down')
    for y in range(h):
        for x in range(w):
            v = base
            if side and h > 1:
                g = mat.get('grad', 0.9)
                v += g - 2 * g * y / (h - 1)
            # 2 画素のまだら
            v += (hsh(seed, x // 2, y // 2) - 0.5) * mat.get('noise', 1.2)
            if pat == 'scale':
                # 鱗: 4×3 の粒を段ごとに 2 画素ずらす。粒ごとに明るさを変え、上の 2 画素を明るく・下の段を暗く
                row = y // 3
                off = (row % 2) * 2
                sx, cx, cy = (x + off) // 4, (x + off) % 4, y % 3
                v += (hsh(seed + 11, sx, row) - 0.5) * 1.2
                # 粒の下を弧に暗く（横一線の影にしない）: 左下と右の 2 画素だけ暗く、下の真ん中は少し
                k = mat.get('scale_k', 1.0)
                if cy == 0 and cx in (1, 2):
                    v += 0.9 * k
                elif (cx, cy) in ((0, 2), (3, 1), (3, 2)):
                    v -= 1.2 * k
                elif cy == 2:
                    v -= 0.4 * k
            elif pat == 'crystal':
                # 結晶: 縦の三つの面（左が明るく右が暗い）と斜めのきらめき
                third = x * 3 // max(1, w)
                v += (1.1, 0.1, -1.0)[min(2, third)]
                if (x - y // 2 + seed) % 7 == 0:
                    v += 1.4
            elif pat == 'cloth':
                if x % 2 == 1:
                    v -= 0.35
                if y % 5 == 4 and x % 2 == 0:
                    v += 0.5
            elif pat == 'leather':
                v += (hsh(seed + 7, x // 3, y // 3) - 0.5) * 1.2
                if 0 < y < h - 1 and (x == 1 or x == w - 2) and y % 2 == 0 and w > 4:
                    v += 1.6
            elif pat == 'wood':
                if (y + int(hsh(seed, x // 5) * 3)) % 3 == 0:
                    v -= 0.9
            elif pat == 'stone':
                v += (hsh(seed + 3, x // 3, y // 3) - 0.5) * 1.8
                if hsh(seed + 9, x, y) > 0.94:
                    v -= 2.0
            elif pat == 'metal':
                if side and (x + y) == 1:
                    v += 2
            elif pat == 'hair':
                if (x + int(hsh(seed, x) * 2)) % 2 == 0:
                    v -= 0.6
            if rim and w > 2 and h > 2:
                if pat == 'crystal':
                    if y == h - 1 and side:
                        v = 1
                    elif x in (0, w - 1) or y in (0, h - 1):
                        v = n - 1
                else:
                    if y == 0 and side:
                        v += 1.6
                    elif y == h - 1 and side:
                        v -= 1.2
                    elif face == 'up' and (x in (0, w - 1) or y in (0, h - 1)):
                        v += 1.0
            if pat == 'clear':
                continue
            i = max(0, min(n - 1, int(round(v))))
            col = ramp[i]
            # 斑（脇の面だけ、2×2 の粒。蜥蜴の模様など）: 'spot' = 明るい色の段、'spotp' = 出る割合
            if mat.get('spot') and side and 0 < y < h - 1 and hsh(seed + 21, x // 2, y // 2) < mat.get('spotp', 0.04):
                sp = mat['spot']
                col = sp[min(len(sp) - 1, max(0, int(round(v - base + 1))))]
            img.putpixel((x0 + x, y0 + y), hexrgb(col))
            if mat.get('glow'):
                glow.putpixel((x0 + x, y0 + y), (255, 255, 255, 255))


def build(boxes, mats, bones_geo, out_geo, out_png, ppu, ident, glow_png=None, tex_w=None):
    """boxes を今の骨の geo へ入れて書く。bones_geo = 今の *_lowpoly.geo.json（骨の名前・支点・親）"""
    src = json.loads(Path(bones_geo).read_text(encoding='utf-8'))
    bones = src['minecraft:geometry'][0]['bones']
    names = {b['name'] for b in bones}
    seen = set()
    rects = []
    for bi, b in enumerate(boxes):
        assert b.bone in names, f'骨が無い: {b.bone} ({b.name})'
        assert b.name not in seen, f'同じ名前の箱: {b.name}'
        seen.add(b.name)
        for f, (w, h) in zip(FACES, face_wh(b, ppu)):
            rects.append(((bi, f), w, h))
    width = tex_w or 64
    while True:
        pos, hgt = pack(rects, width)
        if hgt <= width:
            break
        width *= 2
    H = 16
    while H < hgt:
        H *= 2
    img = Image.new('RGBA', (width, H), (0, 0, 0, 0))
    glow = Image.new('RGBA', (width, H), (0, 0, 0, 0))
    cubes = {b['name']: [] for b in bones}
    for bi, b in enumerate(boxes):
        mat = mats[b.mat]
        c = {'origin': [round(v, 4) for v in b.frm], 'size': [round(v, 4) for v in b.size()], 'uv': {}}
        if b.rot:
            c['rotation'] = b.rot
            c['pivot'] = b.pivot or [(b.frm[i] + b.to[i]) / 2 for i in range(3)]
        for fi, (f, (w, h)) in enumerate(zip(FACES, face_wh(b, ppu))):
            x0, y0 = pos[(bi, f)]
            paint_face(img, glow, x0, y0, w, h, mat, f, bi * 31 + fi * 7, b.rim)
            if f in b.art:
                lines, pal, gl = b.art[f]
                if mat.get('pat') == 'clear' and (len(lines) != h or len(lines[0]) != w):
                    # 透ける板の絵は面の大きさへ引き伸ばす（近い画素を取る）
                    lines = [''.join(lines[int(yy * len(lines) / h)][int(xx * len(lines[0]) / w)] for xx in range(w)) for yy in range(h)]
                for yy, ln in enumerate(lines[:h]):
                    for xx, ch in enumerate(ln[:w]):
                        if ch == '.':
                            continue
                        img.putpixel((x0 + xx, y0 + yy), (0, 0, 0, 0) if ch == ' ' else hexrgb(pal[ch]))
                        glow.putpixel((x0 + xx, y0 + yy), (255, 255, 255, 255) if ch in gl else (0, 0, 0, 0))
            for faces, lines, pal, gl, ty0 in b.tiles:
                if f not in faces:
                    continue
                top = ty0 if ty0 >= 0 else h + ty0
                for yy, row in enumerate(lines):
                    py = top + yy
                    if not 0 <= py < h:
                        continue
                    for xx in range(w):
                        ch = row[xx % len(row)]
                        if ch == '.':
                            continue
                        img.putpixel((x0 + xx, y0 + py), hexrgb(pal[ch]))
                        if ch in gl:
                            glow.putpixel((x0 + xx, y0 + py), (255, 255, 255, 255))
            for dx, dy, dm, di in b.decals.get(f, []):
                if 0 <= dx < w and 0 <= dy < h:
                    m2 = mats[dm]
                    img.putpixel((x0 + dx, y0 + dy), hexrgb(m2['ramp'][di]))
                    glow.putpixel((x0 + dx, y0 + dy), (255, 255, 255, 255) if m2.get('glow') else (0, 0, 0, 0))
            if f in ('up', 'down'):  # Blockbench の読み込みは上下の面を返すので、遠い角と負の大きさを渡す
                c['uv'][f] = {'uv': [x0 + w, y0 + h], 'uv_size': [-w, -h]}
            else:
                c['uv'][f] = {'uv': [x0, y0], 'uv_size': [w, h]}
        c['name'] = b.name
        cubes[b.bone].append(c)
    outb = []
    for b in bones:
        nb = {k: v for k, v in b.items() if k != 'cubes'}
        if cubes[b['name']]:
            nb['cubes'] = [{k: v for k, v in c.items() if k != 'name'} for c in cubes[b['name']]]
        outb.append(nb)
    geo = {'format_version': '1.12.0', 'minecraft:geometry': [{
        'description': {'identifier': ident, 'texture_width': width, 'texture_height': H,
                        'visible_bounds_width': 8, 'visible_bounds_height': 6, 'visible_bounds_offset': [0, 2, 0]},
        'bones': outb}]}
    Path(out_geo).write_text(json.dumps(geo, indent=1), encoding='utf-8')
    img.save(out_png)
    if glow_png:
        if glow.getbbox():
            glow.save(glow_png)
        elif Path(glow_png).exists():
            Path(glow_png).unlink()
    return width, H, len(boxes)
