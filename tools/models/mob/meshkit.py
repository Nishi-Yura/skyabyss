# -*- coding: utf-8 -*-
"""敵の低ポリメッシュの道具（12/04〜。docs/STYLE.md 第 3 章）。

形は生成スクリプトで出発点を作り、Blockbench（汎用 free 形式のメッシュ）で直し、Blockbench の書き出しを正本にする。
  - 部品 Part: 骨 1 本に付く閉じた塊 1 つ。材質 1 つ。座標は geo と同じ（1/16 ブロック、y 上、前 = -Z、モデル全体の絶対座標）。
  - to_bb():   部品を .bbmodel（free）に書く。Blockbench の x は geo の -x なので反転し、面の向きも裏返す。骨 = 入れ子のグループ。
  - from_bb(): Blockbench の書き出し（codec project）を部品に戻す。グループの原点が骨の支点と違えば止める。
  - bake():    面ごとの UV の島（面の平面に 2 画素/単位で投影）と、3D の位置から決める絵（塗り関数）。継ぎ目なし。
  - write_mesh(): install_lowpoly.py が読むメッシュ JSON（全部の骨を書く。空の骨も）。
  - render():  確かめの絵（正射影・z バッファ・最近傍）。
Blockbench で開く: open_in_blockbench(path)（起動中の Blockbench.exe にファイルを渡す）。
"""
from __future__ import annotations

import base64
import io
import json
import math
import subprocess
import uuid
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

BB_EXE = r'D:\Blockbench\Blockbench.exe'


# ====================================================================== 部品
class Part:
    def __init__(self, name, bone, mat, V, F):
        self.name, self.bone, self.mat = name, bone, mat
        self.V = np.asarray(V, float).reshape(-1, 3)
        self.F = [list(map(int, f)) for f in F]

    def copy(self, name=None):
        return Part(name or self.name, self.bone, self.mat, self.V.copy(), [f[:] for f in self.F])

    def tris(self):
        out = []
        for f in self.F:
            for i in range(1, len(f) - 1):
                out.append((f[0], f[i], f[i + 1]))
        return out

    def volume(self):
        v = 0.0
        for a, b, c in self.tris():
            v += np.dot(self.V[a], np.cross(self.V[b], self.V[c]))
        return v / 6.0

    def orient(self):
        """閉じた塊の体積が負なら全部の面を裏返す（外向きを反時計回りに）。"""
        if self.volume() < 0:
            self.F = [f[::-1] for f in self.F]
        return self

    def mirror_x(self, name=None, bone=None):
        p = self.copy(name)
        p.V[:, 0] *= -1
        p.F = [f[::-1] for f in p.F]
        if bone:
            p.bone = bone
        return p

    def move(self, fn):
        self.V = np.array([fn(v) for v in self.V])
        return self


def _unit(v):
    v = np.asarray(v, float)
    n = np.linalg.norm(v)
    return v / n if n > 1e-9 else v


def frames(pts, up=(0, 1, 0)):
    """折れ線に沿った枠（接線・法線・従法線）。平行移動の枠で、ねじれない。"""
    pts = np.asarray(pts, float)
    T = []
    for i in range(len(pts)):
        a = pts[max(i - 1, 0)]
        b = pts[min(i + 1, len(pts) - 1)]
        T.append(_unit(b - a))
    up = _unit(up)
    if abs(np.dot(up, T[0])) > 0.95:
        up = np.array([0, 0, 1.0]) if abs(T[0][2]) < 0.9 else np.array([1.0, 0, 0])
    N = [_unit(np.cross(np.cross(T[0], up), T[0]))]
    for i in range(1, len(pts)):
        n = N[-1] - T[i] * np.dot(N[-1], T[i])
        N.append(_unit(n))
    B = [_unit(np.cross(T[i], N[i])) for i in range(len(pts))]
    return T, N, B


def loft(name, bone, mat, rings, cap0='flat', cap1='flat', tip0=None, tip1=None):
    """同じ点数の輪を順につなぐ閉じた筒。端は flat（中心の点への扇）か tip（尖った点）。"""
    n = len(rings[0])
    V = [p for r in rings for p in r]
    F = []
    for i in range(len(rings) - 1):
        a, b = i * n, (i + 1) * n
        for j in range(n):
            k = (j + 1) % n
            F.append([a + j, a + k, b + k, b + j])
    if cap0:
        c = tip0 if tip0 is not None else np.mean(rings[0], axis=0)
        V.append(c)
        ci = len(V) - 1
        for j in range(n):
            F.append([ci, (j + 1) % n, j])
    if cap1:
        c = tip1 if tip1 is not None else np.mean(rings[-1], axis=0)
        V.append(c)
        ci = len(V) - 1
        b = (len(rings) - 1) * n
        for j in range(n):
            F.append([ci, b + j, b + (j + 1) % n])
    return Part(name, bone, mat, V, F).orient()


def tube(name, bone, mat, pts, radii, n=6, flat=1.0, phase=0.0, up=(0, 1, 0), tip0=False, tip1=False, twist=0.0):
    """折れ線の筒。radii は点ごとの半径（数でも並びでもよい）。flat は従法線向きのつぶし。tip で先を尖らせる。"""
    pts = np.asarray(pts, float)
    if np.isscalar(radii):
        radii = [radii] * len(pts)
    T, N, B = frames(pts, up)
    rings = []
    for i, p in enumerate(pts):
        r = radii[i]
        ring = []
        for j in range(n):
            a = phase + twist * i + 2 * math.pi * j / n
            ring.append(p + N[i] * math.cos(a) * r + B[i] * math.sin(a) * r * flat)
        rings.append(ring)
    t0 = pts[0] - T[0] * radii[0] * 1.2 if tip0 else None
    t1 = pts[-1] + T[-1] * radii[-1] * 1.2 if tip1 else None
    if tip0 and radii[0] < 1e-6:
        rings = rings[1:]
        t0 = pts[0]
    if tip1 and radii[-1] < 1e-6:
        rings = rings[:-1]
        t1 = pts[-1]
    return loft(name, bone, mat, rings, tip0=t0, tip1=t1)


def blob(name, bone, mat, c, r, nu=8, nv=5, fn=None, rot=None):
    """緯度経度の低ポリの球（極は 1 点）。fn(p, d) で頂点を彫る（d は中心からの向き）。"""
    c = np.asarray(c, float)
    r = np.asarray(r, float) if not np.isscalar(r) else np.array([r, r, r], float)
    V = [c + np.array([0, -r[1], 0])]
    for i in range(1, nv):
        th = math.pi * i / nv
        for j in range(nu):
            ph = 2 * math.pi * j / nu
            d = np.array([math.sin(th) * math.cos(ph), -math.cos(th), math.sin(th) * math.sin(ph)])
            V.append(c + d * r)
    V.append(c + np.array([0, r[1], 0]))
    top = len(V) - 1
    F = []
    for j in range(nu):
        F.append([0, 1 + (j + 1) % nu, 1 + j])
    for i in range(nv - 2):
        a, b = 1 + i * nu, 1 + (i + 1) * nu
        for j in range(nu):
            k = (j + 1) % nu
            F.append([a + j, a + k, b + k, b + j])
    last = 1 + (nv - 2) * nu
    for j in range(nu):
        F.append([top, last + j, last + (j + 1) % nu])
    V = np.array(V)
    if rot is not None:
        V = (V - c) @ np.asarray(rot).T + c
    if fn is not None:
        V = np.array([fn(p, _unit(p - c)) for p in V])
    return Part(name, bone, mat, V, F).orient()


def rot_m(rx=0.0, ry=0.0, rz=0.0):
    """度。x→y→z の順に回す行列。"""
    ax, ay, az = (math.radians(v) for v in (rx, ry, rz))
    X = np.array([[1, 0, 0], [0, math.cos(ax), -math.sin(ax)], [0, math.sin(ax), math.cos(ax)]])
    Y = np.array([[math.cos(ay), 0, math.sin(ay)], [0, 1, 0], [-math.sin(ay), 0, math.cos(ay)]])
    Z = np.array([[math.cos(az), -math.sin(az), 0], [math.sin(az), math.cos(az), 0], [0, 0, 1]])
    return Z @ Y @ X


# ====================================================================== Blockbench との往復
def _guid():
    return str(uuid.uuid4())


def to_bb(parts, skeleton, out, atlas=None, uvs=None, name='model'):
    """部品を Blockbench（free）の .bbmodel に。skeleton = [{name,parent,pivot}]。
    要素の名前は「部品~材質」。グループの原点 = 骨の支点（x 反転）。uvs: 部品名 -> 面ごとの頂点の画素座標（あれば）。"""
    W, H = (atlas.size if atlas is not None else (512, 512))
    tex = []
    tid = None
    if atlas is not None:
        b = io.BytesIO()
        atlas.save(b, 'PNG')
        tid = _guid()
        tex.append({'path': '', 'name': 'atlas.png', 'folder': '', 'namespace': '', 'id': '0', 'width': W, 'height': H,
                    'uv_width': W, 'uv_height': H, 'particle': False, 'render_mode': 'default', 'render_sides': 'auto',
                    'frame_time': 1, 'visible': True, 'internal': True, 'saved': False, 'uuid': tid,
                    'source': 'data:image/png;base64,' + base64.b64encode(b.getvalue()).decode()})
    piv = {b['name']: b['pivot'] for b in skeleton}
    elems = []
    by_bone = {}
    for p in parts:
        o = np.array(piv[p.bone], float) * [-1, 1, 1]
        verts = {}
        for i, v in enumerate(p.V):
            verts['v%d' % i] = [round(float(-v[0] - o[0]), 4), round(float(v[1] - o[1]), 4), round(float(v[2] - o[2]), 4)]
        faces = {}
        puv = uvs.get(p.name) if uvs else None
        for fi, f in enumerate(p.F):
            ks = ['v%d' % i for i in f[::-1]]
            if puv is not None:
                uvf = puv[fi][::-1]
                uvm = {k: [round(float(u[0] * W), 4), round(float(u[1] * H), 4)] for k, u in zip(ks, uvf)}
            else:
                uvm = {k: [0, 0] for k in ks}
            faces['f%d' % fi] = {'uv': uvm, 'vertices': ks, 'texture': tid}
        u = _guid()
        elems.append({'name': '%s~%s' % (p.name, p.mat), 'color': hash(p.mat) % 8, 'origin': [round(float(x), 4) for x in o],
                      'rotation': [0, 0, 0], 'export': True, 'visibility': True, 'locked': False, 'render_order': 'default',
                      'allow_mirror_modeling': True, 'vertices': verts, 'faces': faces, 'type': 'mesh', 'uuid': u})
        by_bone.setdefault(p.bone, []).append(u)

    def group(b):
        kids = [group(c) for c in skeleton if c.get('parent') == b['name']]
        o = [round(-b['pivot'][0], 4), round(b['pivot'][1], 4), round(b['pivot'][2], 4)]
        return {'name': b['name'], 'origin': o, 'color': 0, 'uuid': _guid(), 'export': True, 'isOpen': False,
                'locked': False, 'visibility': True, 'autouv': 0, 'children': by_bone.get(b['name'], []) + kids}
    roots = [group(b) for b in skeleton if not b.get('parent')]
    m = {'meta': {'format_version': '4.10', 'model_format': 'free', 'box_uv': False}, 'name': name,
         'model_identifier': '', 'visible_box': [1, 1, 0], 'variable_placeholders': '', 'variable_placeholder_buttons': [],
         'timeline_setups': [], 'unhandled_root_fields': {}, 'resolution': {'width': W, 'height': H},
         'elements': elems, 'outliner': roots, 'textures': tex}
    Path(out).write_text(json.dumps(m), encoding='utf-8')
    return out


def open_in_blockbench(path):
    subprocess.Popen([BB_EXE, str(Path(path).resolve())])


def from_bb(path, skeleton=None, tol=0.01):
    """Blockbench の .bbmodel（free、メッシュ）を部品に戻す。頂点は位置で溶接し、四角は四角のまま。"""
    m = json.loads(Path(path).read_text(encoding='utf-8'))
    owner, gorig = {}, {}
    ginfo = {g['uuid']: g for g in m.get('groups', [])}  # Blockbench 5 はグループの名前・原点を groups に置く

    def walk(g, parent):
        g = dict(ginfo.get(g.get('uuid'), {}), **g)
        gorig[g['name']] = g.get('origin', [0, 0, 0])
        for c in g.get('children', []):
            if isinstance(c, dict):
                walk(c, g['name'])
            else:
                owner[c] = g['name']
    for g in m['outliner']:
        if isinstance(g, dict):
            walk(g, None)
    if skeleton:
        for b in skeleton:
            if b['name'] in gorig and b['name'] in owner.values():  # 部品の無い群の位置は結果に響かない
                o = gorig[b['name']]
                if max(abs(-o[0] - b['pivot'][0]), abs(o[1] - b['pivot'][1]), abs(o[2] - b['pivot'][2])) > tol:
                    raise SystemExit('group origin moved: %s %s vs %s' % (b['name'], o, b['pivot']))
    parts = []
    for e in m['elements']:
        if e.get('type') != 'mesh':
            continue
        nm, _, mat = e['name'].partition('~')
        o = np.array(e.get('origin', [0, 0, 0]), float)
        R = _bb_rot(e.get('rotation', [0, 0, 0]))
        keys = list(e['vertices'].keys())
        P = np.array([R @ np.array(e['vertices'][k], float) + o for k in keys])
        P[:, 0] *= -1
        # 位置で溶接
        idx, V = {}, []
        kmap = {}
        for k, p in zip(keys, P):
            q = tuple(np.round(p / tol).astype(int))
            if q not in idx:
                idx[q] = len(V)
                V.append(p)
            kmap[k] = idx[q]
        F = []
        for f in e['faces'].values():
            vs = [kmap[k] for k in f['vertices']]
            if len(vs) < 3:
                continue
            F.append(vs[::-1])
        _fix_bowties(np.asarray(V, float), F)
        parts.append(Part(nm, owner.get(e['uuid'], 'root'), mat or 'x', V, F))
    return parts


def _fix_bowties(V, F):
    """Blockbench は書き出しで、よじれた細い四角の頂点を蝶ネクタイ（対角線が辺）に並べ替えることがある。
    四角ごとに 3 通りの並び × 2 つの向きを試し、隣の面の辺と逆向きにつながる辺がいちばん多いものにする（その場で書き換える）。"""
    from collections import Counter
    for _ in range(2):
        edges = Counter((f[i], f[(i + 1) % len(f)]) for f in F for i in range(len(f)))
        changed = False
        for n, f in enumerate(F):
            if len(f) != 4:
                continue
            own = Counter((f[i], f[(i + 1) % 4]) for i in range(4))

            def score(q):
                return sum(edges[(q[(i + 1) % 4], q[i])] - own[(q[(i + 1) % 4], q[i])] for i in range(4))
            a, b, c, d = f
            cands = [[a, b, c, d], [a, b, d, c], [a, c, b, d]]
            cands += [q[::-1] for q in cands]
            best = max(cands, key=score)
            if score(best) > score(f):
                F[n] = best
                changed = True
        if not changed:
            break


def _bb_rot(r):
    # Blockbench の要素の回転は ZYX の順（three.js の Euler 'ZYX'）
    ax, ay, az = (math.radians(v) for v in r)
    X = np.array([[1, 0, 0], [0, math.cos(ax), -math.sin(ax)], [0, math.sin(ax), math.cos(ax)]])
    Y = np.array([[math.cos(ay), 0, math.sin(ay)], [0, 1, 0], [-math.sin(ay), 0, math.cos(ay)]])
    Z = np.array([[math.cos(az), -math.sin(az), 0], [math.sin(az), math.cos(az), 0], [0, 0, 1]])
    return Z @ Y @ X


# ====================================================================== UV と絵
def _poly_basis(P):
    n = np.zeros(3)
    for i in range(1, len(P) - 1):
        n += np.cross(P[i] - P[0], P[i + 1] - P[0])
    n = _unit(n)
    best, u = -1, None
    for i in range(len(P)):
        e = P[(i + 1) % len(P)] - P[i]
        if np.linalg.norm(e) > best:
            best, u = np.linalg.norm(e), _unit(e)
    v = _unit(np.cross(n, u))
    return n, u, v


def sharp_edges(p, deg):
    """面ごとに、各辺が鋭い（隣の面と deg 度以上折れる・隣がない）かの並び。"""
    nrm = []
    for f in p.F:
        n = np.zeros(3)
        for i in range(1, len(f) - 1):
            n += np.cross(p.V[f[i]] - p.V[f[0]], p.V[f[i + 1]] - p.V[f[0]])
        nrm.append(_unit(n))
    emap = {}
    for fi, f in enumerate(p.F):
        for k in range(len(f)):
            emap.setdefault(frozenset((f[k], f[(k + 1) % len(f)])), []).append(fi)
    c = math.cos(math.radians(deg))
    out = []
    for fi, f in enumerate(p.F):
        row = []
        for k in range(len(f)):
            fs = [g for g in emap[frozenset((f[k], f[(k + 1) % len(f)]))] if g != fi]
            row.append(not fs or float(np.dot(nrm[fi], nrm[fs[0]])) < c)
        out.append(row)
    return out


def bake(parts, painter, tpu=2.0, size=(512, 512), margin=1, sharp_deg=50.0):
    """面ごとの島に 3D の位置から色を塗る。painter(part, P[k,3], n, d_sharp[k], face) -> (rgba[k,4] uint8, glow[k] bool)。
    d_sharp は鋭い辺までの距離（単位。鋭い辺がなければ大きい数）。
    戻り値: atlas, glowmask, uvs（部品名 -> 面ごとの頂点の 0..1 の uv）。"""
    W, H = size
    isl = []
    for p in parts:
        sharp = sharp_edges(p, sharp_deg)
        for fi, f in enumerate(p.F):
            P = p.V[f]
            n, u, v = _poly_basis(P)
            q = np.stack([(P - P[0]) @ u, (P - P[0]) @ v], 1) * tpu
            lo = np.floor(q.min(0)) - margin
            hi = np.ceil(q.max(0)) + margin
            isl.append((p, fi, P, n, u, v, q - lo, (int(hi[0] - lo[0]), int(hi[1] - lo[1])), sharp[fi]))
    order = sorted(range(len(isl)), key=lambda i: -isl[i][7][1])
    x = y = rowh = 0
    pos = {}
    for i in order:
        w, h = isl[i][7]
        if x + w > W:
            x, y, rowh = 0, y + rowh, 0
        pos[i] = (x, y)
        x += w
        rowh = max(rowh, h)
    if y + rowh > H:
        raise SystemExit('atlas too small: need %d rows of %d' % (y + rowh, H))
    atlas = np.zeros((H, W, 4), np.uint8)
    glow = np.zeros((H, W), bool)
    uvs = {p.name: [None] * len(p.F) for p in parts}
    for i, (p, fi, P, n, u, v, q, (w, h), sh) in enumerate(isl):
        ox, oy = pos[i]
        uvs[p.name][fi] = [((ox + a) / W, (oy + b) / H) for a, b in q]
        jj, ii = np.meshgrid(np.arange(w) + 0.5, np.arange(h) + 0.5)
        tx, ty = jj.ravel(), ii.ravel()
        # 島の 2D -> 3D（面の平面）
        base = P[0] - (u * (q[0][0]) + v * (q[0][1])) / tpu
        X = base + np.outer(tx / tpu, u) + np.outer(ty / tpu, v)
        # 鋭い辺（隣の面と sharp_deg 度以上折れる辺）までの距離（2D）
        d = np.full(len(tx), 1e9)
        for k in range(len(q)):
            if not sh[k]:
                continue
            a, b = q[k], q[(k + 1) % len(q)]
            e = b - a
            t = np.clip(((tx - a[0]) * e[0] + (ty - a[1]) * e[1]) / max(e @ e, 1e-9), 0, 1)
            dd = np.hypot(tx - a[0] - t * e[0], ty - a[1] - t * e[1])
            d = np.minimum(d, dd)
        col, gl = painter(p, X, n, d / tpu, fi)
        atlas[oy:oy + h, ox:ox + w] = col.reshape(h, w, 4)
        glow[oy:oy + h, ox:ox + w] = gl.reshape(h, w)
    return Image.fromarray(atlas, 'RGBA'), glow, uvs


def write_mesh(path, name, parts, uvs, skeleton, size, tpu=2.0, extra=None):
    """install_lowpoly.py が読むメッシュ JSON。頂点は (位置, uv) ごとに分ける。骨は骨組みの全部（空の骨も）。"""
    W, H = size
    bones = {b['name']: {'parent': b.get('parent'), 'pivot': [round(float(x), 4) for x in b['pivot']],
                         'vertices': [], 'uvs': [], 'triangles': []} for b in skeleton}
    for b in skeleton:
        if b.get('rotation'):
            bones[b['name']]['rotation'] = b['rotation']
    tri = 0
    for p in parts:
        B = bones[p.bone]
        idx = {}
        for fi, f in enumerate(p.F):
            ids = []
            for vi, uv in zip(f, uvs[p.name][fi]):
                key = (vi, round(uv[0] * W * 4), round(uv[1] * H * 4))
                if key not in idx:
                    idx[key] = len(B['vertices'])
                    B['vertices'].append([round(float(c), 4) for c in p.V[vi]])
                    B['uvs'].append([round(uv[0], 6), round(uv[1], 6)])
                ids.append(idx[key])
            for i in range(1, len(ids) - 1):
                B['triangles'].append([ids[0], ids[i], ids[i + 1]])
                tri += 1
    m = {'format_version': 1, 'name': name, 'units': '1/16 block, y up, front = -Z', 'uv': 'normalized, v down',
         'texture': name, 'texture_size': [W, H], 'texels_per_unit': tpu, 'triangle_count': tri, 'bones': bones}
    if extra:
        m.update(extra)
    Path(path).write_text(json.dumps(m), encoding='utf-8')
    return tri


# ====================================================================== 確かめの絵
def render(parts, yaw=0.0, pitch=0.0, size=(400, 480), scale=5.0, center=(0, 30, 0), atlas=None, uvs=None,
           flat=None, bg=(32, 34, 44, 255), light=True, extra=None):
    """正射影。yaw=0 は前（-Z の側から見る）。画面の左右はゲームと同じ（geo の x を反転）。
    flat=(r,g,b) なら単色のシルエット。extra = [(Part, rgb)] は単色で足す（プレイヤーの箱など）。"""
    W, Hh = size
    img = np.zeros((Hh, W, 4), np.uint8)
    img[:] = bg
    zb = np.full((Hh, W), 1e9)
    R = rot_m(pitch, yaw, 0)
    tex = np.asarray(atlas.convert('RGBA')) if atlas is not None else None
    L = _unit([0.4, 0.8, -0.5])
    items = [(p, None) for p in parts] + list(extra or [])
    for p, rgb in items:
        V = (p.V - np.asarray(center)) * [1, 1, 1]
        V = V @ R.T
        sx = W / 2 + V[:, 0] * scale
        sy = Hh / 2 - V[:, 1] * scale
        sz = V[:, 2]
        for fi, f in enumerate(p.F):
            for k in range(1, len(f) - 1):
                ids = [f[0], f[k], f[k + 1]]
                xs, ys, zs = sx[ids], sy[ids], sz[ids]
                area = (xs[1] - xs[0]) * (ys[2] - ys[0]) - (xs[2] - xs[0]) * (ys[1] - ys[0])
                if abs(area) < 1e-9:
                    continue
                x0, x1 = int(max(0, math.floor(xs.min()))), int(min(W - 1, math.ceil(xs.max())))
                y0, y1 = int(max(0, math.floor(ys.min()))), int(min(Hh - 1, math.ceil(ys.max())))
                if x0 > x1 or y0 > y1:
                    continue
                gx, gy = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
                w0 = ((xs[1] - gx) * (ys[2] - gy) - (xs[2] - gx) * (ys[1] - gy)) / area
                w1 = ((xs[2] - gx) * (ys[0] - gy) - (xs[0] - gx) * (ys[2] - gy)) / area
                w2 = 1 - w0 - w1
                ins = (w0 >= -1e-6) & (w1 >= -1e-6) & (w2 >= -1e-6)
                if not ins.any():
                    continue
                z = w0 * zs[0] + w1 * zs[1] + w2 * zs[2]
                sub = zb[y0:y1 + 1, x0:x1 + 1]
                m = ins & (z < sub)
                if not m.any():
                    continue
                sub[m] = z[m]
                if rgb is not None or flat is not None:
                    c = np.array(rgb if rgb is not None else flat, float)
                    if light:
                        P3 = p.V[ids]
                        nn = _unit(np.cross(P3[1] - P3[0], P3[2] - P3[0]))
                        c = c * (0.62 + 0.38 * max(0, float(np.dot(nn, L))))
                    img[y0:y1 + 1, x0:x1 + 1][m] = list(np.clip(c, 0, 255).astype(np.uint8)) + [255]
                elif tex is not None:
                    uv = np.array(uvs[p.name][fi])[[0, k, k + 1]]
                    u = w0 * uv[0, 0] + w1 * uv[1, 0] + w2 * uv[2, 0]
                    v = w0 * uv[0, 1] + w1 * uv[1, 1] + w2 * uv[2, 1]
                    tu = np.clip((u * tex.shape[1]).astype(int), 0, tex.shape[1] - 1)
                    tv = np.clip((v * tex.shape[0]).astype(int), 0, tex.shape[0] - 1)
                    img[y0:y1 + 1, x0:x1 + 1][m] = tex[tv[m], tu[m]]
    return Image.fromarray(img, 'RGBA')


def player_box(x=-22.0, z=0.0):
    """プレイヤーの大きさの箱（28.8 単位）。確かめの絵で並べる。"""
    def bx(lo, hi):
        lo, hi = np.array(lo, float), np.array(hi, float)
        V = [[lo[0], lo[1], lo[2]], [hi[0], lo[1], lo[2]], [hi[0], hi[1], lo[2]], [lo[0], hi[1], lo[2]],
             [lo[0], lo[1], hi[2]], [hi[0], lo[1], hi[2]], [hi[0], hi[1], hi[2]], [lo[0], hi[1], hi[2]]]
        F = [[0, 3, 2, 1], [4, 5, 6, 7], [0, 1, 5, 4], [3, 7, 6, 2], [0, 4, 7, 3], [1, 2, 6, 5]]
        return Part('player', 'root', 'x', V, F).orient()
    k = 28.8 / 32
    out = []
    out.append(bx([x - 2 * k * 2, 0, z - 2 * k], [x, 12 * k, z + 2 * k]))
    out.append(bx([x, 0, z - 2 * k], [x + 4 * k, 12 * k, z + 2 * k]))
    out.append(bx([x - 4 * k, 12 * k, z - 2 * k], [x + 4 * k, 24 * k, z + 2 * k]))
    out.append(bx([x - 8 * k, 12 * k, z - 2 * k], [x - 4 * k, 24 * k, z + 2 * k]))
    out.append(bx([x + 4 * k, 12 * k, z - 2 * k], [x + 8 * k, 24 * k, z + 2 * k]))
    out.append(bx([x - 4 * k, 24 * k, z - 4 * k], [x + 4 * k, 32 * k, z + 4 * k]))
    return out
