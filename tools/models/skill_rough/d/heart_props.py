# -*- coding: utf-8 -*-
"""心臓 4 体の専用の技の形 (試作 D の作り。2026-12-09 の声「ボス専用の攻撃モデルでオリジナルになっているか」)。
ここは Blockbench で手を入れる前の下地 (.bbmodel) を書くだけ。形は Blockbench (MCP) で見て直し、保存した .bbmodel が正本。
取り込み: BB_LOOK=d python -I tools/gen/pixel/bb_import.py tools/models/skill_rough/d/prop_<種類>.bbmodel

D の決まり (client/look/BurnDraw): 絵 128x64 の左半分 (u < 0.5) は光る 2D の板 (FIRE)、右の列は固いもの
  64-80 OTHER・80-96 EMBER・96-112 STONE・112-128 SPARK。床から出る形は上 = +y、飛ぶ玉は前 = -z。
置き換え (AttackProps.heartKind): 岩鯨 bone_spike → whale_rib・rock/bone_shard → whale_shell、潮殻 shell_spike → tide_coral・pearl → tide_pearl、
  雷翼 crystal_spike → storm_feather・lightning → storm_bolt、余燼 lava_pillar → ember_vent・fireball/ash_ball → ember_shard

    python -I tools/models/skill_rough/d/heart_props.py [<種類> ...]   (下地を上書きするので、手を入れた後は流さない)
"""
import base64
import io
import json
import math
import random
import sys
import uuid
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
W, H = 128, 64


def hx(c, a=255):
    c = c.lstrip('#')
    return (int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16), a)


PAL = {
    'whale': dict(dark='#28324f', mid='#3f4f78', light='#6577a3', seam='#f2c14e', seam2='#fff0b0', bone='#e4dac2', bone2='#b8ab8c'),
    'tide': dict(dark='#8a2f2a', mid='#c4453b', light='#ec7a62', seam='#5fe3d2', seam2='#d4fff8', bone='#efe9e2', bone2='#c7bdb5'),
    'storm': dict(dark='#3d4b66', mid='#61718f', light='#a3b2c9', seam='#8fd0ff', seam2='#f0faff', bone='#dfe6ef', bone2='#8e9cb4'),
    'ember': dict(dark='#1f1a17', mid='#3a312b', light='#5a4b40', seam='#ff8a1e', seam2='#fff1a8', bone='#ffb43a', bone2='#b8370f'),
}
FAMILY = {'whale_rib': 'whale', 'whale_shell': 'whale', 'tide_coral': 'tide', 'tide_pearl': 'tide',
          'storm_feather': 'storm', 'storm_bolt': 'storm', 'ember_vent': 'ember', 'ember_shard': 'ember'}

# 絵の升 (画素)。A = 主の板、B = 輪・尾、C = 床の印、D = 正面の光
CELL = {'A': (0, 0), 'B': (32, 0), 'C': (0, 32), 'D': (32, 32)}
# 固いものの色の升 (画素): 列の上 (1) と下 (2)
MAT = {'other1': (64, 0), 'other2': (64, 32), 'ember1': (80, 0), 'ember2': (80, 32), 'stone1': (96, 0), 'stone2': (96, 32)}


def uv_cell(c):
    x, y = CELL[c]
    return [x / 2, y / 2, (x + 32) / 2, (y + 32) / 2]


def uv_mat(m, w=16, h=32):
    x, y = MAT[m]
    return [x / 2, y / 2, (x + w) / 2, (y + h) / 2]


# ---------------------------------------------------------------- 絵
def swatch(img, m, base, dark, light, kind, rnd):
    # 升 (16x32) を別の絵に描いて貼る (筋が隣の升へはみ出さないように)
    x0, y0 = MAT[m]
    sw = Image.new('RGBA', (16, 32), hx(base))
    d = ImageDraw.Draw(sw)
    if kind == 'tiles':  # 石の板の目地 (16x8 の段)
        for r in range(4):
            y = r * 8
            d.line([0, y + 7, 15, y + 7], fill=hx(dark))
            d.line([0, y, 15, y], fill=hx(light))
            d.line([15, y, 15, y + 7], fill=hx(dark))
    elif kind == 'stripe':  # 光の筋 (斜め)
        for i in range(-32, 32, 4):
            d.line([i, 31, i + 31, 0], fill=hx(light))
    for _ in range(26):  # 粒の斑
        sw.putpixel((rnd.randrange(16), rnd.randrange(32)), hx(rnd.choice([dark, light])))
    img.paste(sw, (x0, y0))


def poly(img, pts, col, cell):
    ox, oy = CELL[cell]
    ImageDraw.Draw(img).polygon([(ox + x, oy + y) for x, y in pts], fill=hx(col))


def line(img, a, b, col, cell, w=1):
    ox, oy = CELL[cell]
    ImageDraw.Draw(img).line([(ox + a[0], oy + a[1]), (ox + b[0], oy + b[1])], fill=hx(col), width=w)


def dot(img, p, col, cell):
    ox, oy = CELL[cell]
    x, y = int(ox + p[0]), int(oy + p[1])
    if CELL[cell][0] <= x < CELL[cell][0] + 32 and CELL[cell][1] <= y < CELL[cell][1] + 32:
        img.putpixel((x, y), hx(col))


def ring(img, cell, r, col, col2, dashes=12, gap=0.35):
    for i in range(dashes):
        a0 = 2 * math.pi * i / dashes
        a1 = a0 + 2 * math.pi / dashes * (1 - gap)
        pts = []
        for k in range(7):
            a = a0 + (a1 - a0) * k / 6
            pts.append((16 + r * math.cos(a), 16 + r * math.sin(a)))
        for p, q in zip(pts, pts[1:]):
            line(img, p, q, col, cell, 2)
        dot(img, pts[0], col2, cell)


def bolt(img, cell, x0, y0, x1, y1, col, col2, rnd, w=2, jag=4):
    pts = [(x0, y0)]
    n = 6
    for i in range(1, n):
        t = i / n
        pts.append((x0 + (x1 - x0) * t + rnd.uniform(-jag, jag), y0 + (y1 - y0) * t))
    pts.append((x1, y1))
    for p, q in zip(pts, pts[1:]):
        line(img, p, q, col, cell, w + 1)
    for p, q in zip(pts, pts[1:]):
        line(img, p, q, col2, cell, 1)
    return pts


def paint(kind):
    fam = PAL[FAMILY[kind]]
    rnd = random.Random(kind)
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    # 固いものの色
    swatch(img, 'stone1', fam['mid'], fam['dark'], fam['light'], 'tiles', rnd)
    swatch(img, 'stone2', fam['bone'], fam['bone2'], '#ffffff' if FAMILY[kind] != 'ember' else fam['seam2'], 'tiles', rnd)
    swatch(img, 'ember1', fam['seam'], fam['bone2'] if FAMILY[kind] == 'ember' else fam['dark'], fam['seam2'], 'stripe', rnd)
    swatch(img, 'ember2', fam['light'], fam['mid'], fam['seam'], 'stripe', rnd)
    swatch(img, 'other1', fam['dark'], fam['dark'], fam['mid'], 'tiles', rnd)
    swatch(img, 'other2', fam['bone2'], fam['dark'], fam['bone'], 'tiles', rnd)
    s, s2 = fam['seam'], fam['seam2']
    if kind == 'whale_rib':
        # A: 床の割れ目から噴く金の塵 (扇の光の筋と粒)
        for i in range(7):
            a = math.radians(-90 + (i - 3) * 16)
            line(img, (16, 31), (16 + 15 * math.cos(a), 31 + 28 * math.sin(a)), s, 'A', 2)
            line(img, (16, 31), (16 + 13 * math.cos(a), 31 + 24 * math.sin(a)), s2, 'A', 1)
        for _ in range(18):
            dot(img, (rnd.uniform(3, 29), rnd.uniform(2, 22)), rnd.choice([s, s2]), 'A')
        # B: 金の継ぎ目の輪 (心臓の殻の継ぎ目)
        ring(img, 'B', 13, s, s2, 10, 0.25)
        # C: 床の割れ目 (真ん中から 7 本、先で枝分かれ)
        for i in range(7):
            a = 2 * math.pi * i / 7 + rnd.uniform(-0.2, 0.2)
            p = (16, 16)
            for k in range(3):
                q = (p[0] + 5 * math.cos(a), p[1] + 5 * math.sin(a))
                line(img, p, q, s, 'C', 1)
                p, a = q, a + rnd.uniform(-0.5, 0.5)
            line(img, p, (p[0] + 3 * math.cos(a + 0.7), p[1] + 3 * math.sin(a + 0.7)), s2, 'C', 1)
        # D: 赤い目の閃き (岩鯨の目)
        poly(img, [(16, 4), (19, 16), (16, 28), (13, 16)], s, 'D')
        poly(img, [(16, 9), (17, 16), (16, 23), (15, 16)], '#e2492f', 'D')
    elif kind == 'whale_shell':
        # B: 後ろへ流れる金の塵の尾 (上 = 前)
        for i in range(5):
            x = 8 + i * 4
            line(img, (x, 2), (x + rnd.uniform(-2, 2), 30), s if i % 2 else s2, 'B', 1 + (i == 2))
        for _ in range(16):
            dot(img, (rnd.uniform(4, 28), rnd.uniform(6, 31)), s2, 'B')
        # D: 殻の縁の閃き
        poly(img, [(16, 2), (20, 12), (30, 16), (20, 20), (16, 30), (12, 20), (2, 16), (12, 12)], s, 'D')
        poly(img, [(16, 9), (18, 14), (23, 16), (18, 18), (16, 23), (14, 18), (9, 16), (14, 14)], s2, 'D')
        # C: 落ちた所の割れ目
        ring(img, 'C', 11, s, s2, 7, 0.45)
    elif kind == 'tide_coral':
        # A: 珊瑚の根から噴く潮の柱 (しずく)
        poly(img, [(10, 31), (12, 10), (16, 2), (20, 10), (22, 31)], s, 'A')
        poly(img, [(13, 31), (14, 12), (16, 6), (18, 12), (19, 31)], s2, 'A')
        for _ in range(14):
            p = (rnd.uniform(2, 30), rnd.uniform(2, 26))
            dot(img, p, s2, 'A')
            dot(img, (p[0], p[1] + 1), s, 'A')
        # B: 泡の輪
        for i in range(10):
            a = 2 * math.pi * i / 10
            c = (16 + 12 * math.cos(a), 16 + 12 * math.sin(a))
            ImageDraw.Draw(img).ellipse([c[0] - 2 + 32, c[1] - 2, c[0] + 2 + 32, c[1] + 2], outline=hx(s), fill=hx(s2, 160))
        # C: 波紋
        ring(img, 'C', 13, s, s2, 16, 0.2)
        ring(img, 'C', 8, s2, s, 10, 0.4)
    elif kind == 'tide_pearl':
        # D: 真珠の光
        ImageDraw.Draw(img).ellipse([32 + 6, 32 + 6, 32 + 26, 32 + 26], fill=hx(s, 200))
        ImageDraw.Draw(img).ellipse([32 + 10, 32 + 10, 32 + 22, 32 + 22], fill=hx('#f6f3ff'))
        ImageDraw.Draw(img).ellipse([32 + 12, 32 + 12, 32 + 16, 32 + 16], fill=hx('#ffffff'))
        # B: 潮の尾 (上 = 前)
        poly(img, [(10, 2), (22, 2), (19, 31), (13, 31)], s, 'B')
        poly(img, [(13, 2), (19, 2), (17, 31), (15, 31)], s2, 'B')
        # C: 落ちた所の波紋
        ring(img, 'C', 12, s, s2, 14, 0.25)
    elif kind == 'storm_feather':
        # A: 羽の根から立つ稲妻 2 本
        bolt(img, 'A', 10, 31, 12, 1, s, s2, rnd, 1, 3)
        bolt(img, 'A', 22, 31, 20, 4, s, s2, rnd, 1, 3)
        # B: 静電気の輪 (ぎざぎざ)
        pts = [(16 + (13 if i % 2 else 10) * math.cos(2 * math.pi * i / 24), 16 + (13 if i % 2 else 10) * math.sin(2 * math.pi * i / 24)) for i in range(25)]
        for p, q in zip(pts, pts[1:]):
            line(img, p, q, s, 'B', 1)
        # C: 羽の形の焼け跡 (放射の 6 枚)
        for i in range(6):
            a = 2 * math.pi * i / 6
            tip = (16 + 14 * math.cos(a), 16 + 14 * math.sin(a))
            l = (16 + 7 * math.cos(a - 0.35), 16 + 7 * math.sin(a - 0.35))
            r = (16 + 7 * math.cos(a + 0.35), 16 + 7 * math.sin(a + 0.35))
            poly(img, [(16, 16), l, tip, r], s, 'C')
            line(img, (16, 16), tip, s2, 'C', 1)
        # D: 閃き
        for i in range(8):
            a = 2 * math.pi * i / 8
            line(img, (16, 16), (16 + (14 if i % 2 == 0 else 8) * math.cos(a), 16 + (14 if i % 2 == 0 else 8) * math.sin(a)), s, 'D', 2)
        ImageDraw.Draw(img).ellipse([32 + 11, 32 + 11, 32 + 21, 32 + 21], fill=hx(s2))
    elif kind == 'storm_bolt':
        # A: 羽の羽枝のついた太い稲妻
        pts = bolt(img, 'A', 16, 0, 15, 31, s, s2, rnd, 3, 5)
        for p in pts[1:-1]:
            for side in (-1, 1):
                line(img, p, (p[0] + 6 * side, p[1] - 4), s, 'A', 1)
                dot(img, (p[0] + 6 * side, p[1] - 4), s2, 'A')
        # B: 横の小さな稲妻
        for i in range(4):
            bolt(img, 'B', 2 + i * 8, 2, 4 + i * 8, 30, s, s2, rnd, 0, 2)
        # C: 焼け跡の星
        for i in range(10):
            a = 2 * math.pi * i / 10
            line(img, (16, 16), (16 + (15 if i % 2 == 0 else 9) * math.cos(a), 16 + (15 if i % 2 == 0 else 9) * math.sin(a)), s, 'C', 2)
        ImageDraw.Draw(img).ellipse([11, 32 + 11, 21, 32 + 21], fill=hx(s2))
    elif kind == 'ember_vent':
        # A: 熔岩の噴き上がり
        poly(img, [(6, 31), (11, 16), (13, 6), (16, 0), (19, 6), (21, 16), (26, 31)], fam['bone2'], 'A')
        poly(img, [(9, 31), (13, 18), (16, 5), (19, 18), (23, 31)], s, 'A')
        poly(img, [(13, 31), (15, 18), (16, 10), (17, 18), (19, 31)], s2, 'A')
        for _ in range(14):
            dot(img, (rnd.uniform(2, 30), rnd.uniform(1, 20)), rnd.choice([s, fam['bone']]), 'A')
        # B: 火の粉の輪
        ring(img, 'B', 12, s, s2, 8, 0.55)
        # C: 熔けた割れ目の輪
        ring(img, 'C', 12, fam['bone2'], s, 6, 0.2)
        for i in range(6):
            a = 2 * math.pi * i / 6 + 0.5
            line(img, (16, 16), (16 + 12 * math.cos(a), 16 + 12 * math.sin(a)), s, 'C', 1)
        ImageDraw.Draw(img).ellipse([10, 32 + 10, 22, 32 + 22], fill=hx(s))
        ImageDraw.Draw(img).ellipse([13, 32 + 13, 19, 32 + 19], fill=hx(s2))
    elif kind == 'ember_shard':
        # D: 熔けた芯の光
        ImageDraw.Draw(img).ellipse([32 + 5, 32 + 5, 32 + 27, 32 + 27], fill=hx(fam['bone2'], 220))
        ImageDraw.Draw(img).ellipse([32 + 9, 32 + 9, 32 + 23, 32 + 23], fill=hx(s))
        ImageDraw.Draw(img).ellipse([32 + 13, 32 + 13, 32 + 19, 32 + 19], fill=hx(s2))
        # B: 炎の尾 (上 = 前)
        poly(img, [(8, 2), (24, 2), (20, 14), (22, 22), (16, 31), (10, 22), (12, 14)], fam['bone2'], 'B')
        poly(img, [(11, 2), (21, 2), (18, 14), (16, 24), (14, 14)], s, 'B')
        poly(img, [(14, 2), (18, 2), (16, 12)], s2, 'B')
        # C: 焦げた所
        ring(img, 'C', 11, fam['bone2'], s, 9, 0.3)
    return img


# ---------------------------------------------------------------- 形
def rot_to(d):
    """+y を向きに合わせる回し (x → y の順。Blockbench の x・y・z の順の回しの x と y)"""
    n = math.sqrt(sum(c * c for c in d)) or 1
    dx, dy, dz = (c / n for c in d)
    a = math.degrees(math.acos(max(-1, min(1, dy))))
    b = math.degrees(math.atan2(dx, dz))
    return [round(a, 2), round(b, 2), 0]


class Model:
    def __init__(self, name):
        self.name = name
        self.elements = []
        self.groups = {}

    def cube(self, group, frm, to, faces, rot=(0, 0, 0), origin=None):
        if origin is None:
            origin = [(a + b) / 2 for a, b in zip(frm, to)]
        e = {"name": group, "box_uv": False, "render_order": "default", "locked": False, "export": True, "scope": 0,
             "allow_mirror_modeling": True, "from": [round(v, 3) for v in frm], "to": [round(v, 3) for v in to], "autouv": 0,
             "color": len(self.groups) % 8, "origin": [round(v, 3) for v in origin], "rotation": [round(v, 2) for v in rot],
             "faces": faces, "type": "cube", "uuid": str(uuid.uuid4())}
        self.elements.append(e)
        self.groups.setdefault(group, []).append(e["uuid"])
        return e

    def solid(self, group, center, size, rot, mat):
        uv = uv_mat(mat, min(16, max(2, int(size[0] * 2))), min(32, max(2, int(size[1] * 2))))
        f = {k: {"uv": uv, "texture": 0} for k in ("north", "east", "south", "west", "up", "down")}
        frm = [c - s / 2 for c, s in zip(center, size)]
        to = [c + s / 2 for c, s in zip(center, size)]
        return self.cube(group, frm, to, f, rot, center)

    def seg(self, group, a, b, w, mat):
        """a から b へ渡す角の棒 (太さ w)"""
        c = [(x + y) / 2 for x, y in zip(a, b)]
        L = math.dist(a, b)
        return self.solid(group, c, [w, L, w], rot_to([y - x for x, y in zip(a, b)]), mat)

    def board(self, group, frm, to, cell, rot=(0, 0, 0), origin=(0, 0, 0)):
        """厚み 0 の絵の板。立つ板は z が同じ (north・south に絵)、寝た板は y が同じ (up・down に絵)"""
        uv = uv_cell(cell)
        none = {"uv": [0, 0, 0, 0], "texture": 0}
        if abs(frm[1] - to[1]) < 1e-6:
            f = {k: dict(none) for k in ("north", "east", "south", "west")}
            f["up"] = {"uv": [uv[2], uv[3], uv[0], uv[1]], "texture": 0}
            f["down"] = {"uv": [uv[2], uv[3], uv[0], uv[1]], "texture": 0}
        elif abs(frm[0] - to[0]) < 1e-6:
            f = {k: dict(none) for k in ("north", "south", "up", "down")}
            f["east"] = {"uv": uv, "texture": 0}
            f["west"] = {"uv": uv, "texture": 0}
        else:
            f = {k: dict(none) for k in ("east", "west", "up", "down")}
            f["north"] = {"uv": uv, "texture": 0}
            f["south"] = {"uv": uv, "texture": 0}
        return self.cube(group, frm, to, f, rot, list(origin))

    def save(self, img):
        buf = io.BytesIO()
        img.save(buf, 'PNG')
        src = 'data:image/png;base64,' + base64.b64encode(buf.getvalue()).decode()
        gl = []
        outl = []
        for i, (g, kids) in enumerate(self.groups.items()):
            gu = str(uuid.uuid4())
            gl.append({"name": g, "uuid": gu, "export": True, "locked": False, "scope": 0, "selected": False, "visibility": True,
                       "origin": [0, 0, 0], "rotation": [0, 0, 0], "color": i % 8, "children": [], "reset": False, "shade": True,
                       "mirror_uv": False, "autouv": 0, "isOpen": False, "primary_selected": False})
            outl.append({"uuid": gu, "isOpen": False, "children": kids})
        root = str(uuid.uuid4())
        gl.insert(0, {"name": "r_" + self.name[5:], "uuid": root, "export": True, "locked": False, "scope": 0, "selected": False,
                      "visibility": True, "origin": [0, 0, 0], "rotation": [0, 0, 0], "color": 0, "children": [], "reset": False,
                      "shade": True, "mirror_uv": False, "autouv": 0, "isOpen": True, "primary_selected": False})
        doc = {"meta": {"format_version": "5.0", "model_format": "free", "box_uv": False}, "name": self.name, "model_identifier": "",
               "visible_box": [1, 1, 0], "variable_placeholders": "", "variable_placeholder_buttons": [], "timeline_setups": [],
               "unhandled_root_fields": {}, "resolution": {"width": 64, "height": 32}, "groups": gl, "elements": self.elements,
               "outliner": [{"uuid": root, "isOpen": True, "children": outl}],
               "textures": [{"name": self.name, "folder": "", "namespace": "", "id": "0", "width": W, "height": H, "uv_width": 64,
                             "uv_height": 32, "particle": False, "render_mode": "default", "render_sides": "auto", "wrap_mode": "limited",
                             "pbr_channel": "color", "visible": True, "internal": True, "saved": True, "uuid": str(uuid.uuid4()), "source": src}]}
        out = HERE / (self.name + '.bbmodel')
        out.write_text(json.dumps(doc, ensure_ascii=False), encoding='utf-8')
        return out


def seal(m, r=16):
    m.board('sealB', [-r, 0.1, -r], [r, 0.1, r], 'C')


def cross_figs(m, w, h, cell='A', n=3, y0=0):
    for i in range(n):
        m.board('fig', [-w / 2, y0, 0], [w / 2, y0 + h, 0], cell, (0, 180 / n * i, 0), (0, 0, 0))


def ring_boards(m, r, y0, h, cell='B', n=6):
    side = 2 * r * math.tan(math.pi / n)
    for i in range(n):
        a = 360 / n * i
        m.board('ringC', [-side / 2, y0, r], [side / 2, y0 + h, r], cell, (0, a, 0), (0, 0, 0))


def build(kind):
    m = Model('prop_' + kind)
    rnd = random.Random(kind + 'shape')
    if kind == 'whale_rib':
        # 床から突き上がり、内へ曲がって真ん中の上で向き合う鯨の肋骨 3 本。根に殻の板 4 枚
        for i in range(3):
            a = math.radians(120 * i + 15)
            # 四分の円の弧: 根は半径 11 で真上へ、先は半径 3・高さ 30 で内へ向く (先どうしは触れない)
            pts = []
            for k in range(6):
                t = k / 5 * math.pi / 2 * 0.92
                r = 3 + 8 * math.cos(t)
                pts.append([r * math.cos(a), 30 * math.sin(t), r * math.sin(a)])
            for k, (p, q) in enumerate(zip(pts, pts[1:])):
                m.seg('rib', p, q, 3.4 - 0.45 * k, 'stone2')
            m.solid("rib", [11 * math.cos(a), 1.2, 11 * math.sin(a)], [5, 2.4, 5], [0, -math.degrees(a), 0], 'stone2')
        for i in range(4):
            a = math.radians(90 * i + 45)
            m.solid('plate', [13 * math.cos(a), 1.2, 13 * math.sin(a)], [7, 2.4, 5], [0, -math.degrees(a), 18 if i % 2 else -14], 'stone1')
            m.solid('seam', [13 * math.cos(a), 2.6, 13 * math.sin(a)], [7.4, 0.5, 0.8], [0, -math.degrees(a), 18 if i % 2 else -14], 'ember1')
        cross_figs(m, 26, 34)
        ring_boards(m, 12, 1, 7)
        seal(m, 18)
    elif kind == 'whale_shell':
        # 飛ぶ殻の板 (前 = -z): 反った 3 枚の板と金の継ぎ目、裏に骨の突起。後ろへ金の塵の尾
        m.solid('plate', [0, 0, 0], [8, 2.4, 9], [0, 0, 0], 'stone1')
        m.solid('plate', [-6.2, -1.2, 0], [5, 2.2, 8], [0, 0, 24], 'stone1')
        m.solid('plate', [6.2, -1.2, 0], [5, 2.2, 8], [0, 0, -24], 'stone1')
        m.solid('seam', [-3.9, 0.6, 0], [0.8, 0.6, 9.2], [0, 0, 12], 'ember1')
        m.solid('seam', [3.9, 0.6, 0], [0.8, 0.6, 9.2], [0, 0, -12], 'ember1')
        m.solid('seam', [0, 0.6, -4.6], [8.4, 0.6, 0.8], [0, 0, 0], 'ember1')
        m.solid('knob', [0, -2.4, 1], [3, 2.6, 3], [0, 45, 0], 'stone2')
        m.board('trail', [-8, 0, 4], [8, 0, 26], 'B')
        m.board('trail2', [0, -6, 4], [0, 6, 26], 'B')
        m.board('face', [-9, -9, -6], [9, 9, -6], 'D')
    elif kind == 'tide_coral':
        # 白い貝の輪から突き上がる赤い珊瑚の枝。根から潮が噴く
        def branch(p, d, L, w, depth):
            q = [p[0] + d[0] * L, p[1] + d[1] * L, p[2] + d[2] * L]
            m.seg('coral', p, q, w, 'other1' if depth == 0 else 'ember2')
            if depth < 2:
                for s in (-1, 1):
                    a = rnd.uniform(0.5, 0.9) * s
                    nd = [d[0] + math.cos(a + depth) * 0.6 * s, d[1], d[2] + math.sin(a + depth) * 0.6]
                    branch([p[0] + d[0] * L * 0.7, p[1] + d[1] * L * 0.7, p[2] + d[2] * L * 0.7], nd, L * 0.6, w * 0.7, depth + 1)
        branch([0, 0, 0], [0, 1, 0], 16, 3.2, 0)
        for i in range(6):
            a = math.radians(60 * i)
            m.solid('shell', [8 * math.cos(a), 1.2, 8 * math.sin(a)], [4.5, 2.4, 3.5], [30, -math.degrees(a) + 90, 0], 'stone2')
        cross_figs(m, 22, 30)
        ring_boards(m, 11, 0.5, 6)
        seal(m, 17)
    elif kind == 'tide_pearl':
        # 半ば開いた二枚貝と真ん中の真珠 (前 = -z)、後ろへ潮の尾
        m.solid('pearl', [0, 0, 0], [5, 5, 5], [0, 45, 0], 'stone2')
        m.solid('pearl', [0, 0, 0], [5, 5, 5], [45, 0, 0], 'stone2')
        m.solid('shell', [0, 3.6, 1.5], [9, 1.4, 8], [-24, 0, 0], 'other2')
        m.solid('shell', [0, -3.6, 1.5], [9, 1.4, 8], [24, 0, 0], 'other2')
        m.solid('rim', [0, 4.6, -2.2], [9.4, 0.6, 0.8], [-24, 0, 0], 'ember2')
        m.solid('rim', [0, -4.6, -2.2], [9.4, 0.6, 0.8], [24, 0, 0], 'ember2')
        m.solid('hinge', [0, 0, 5.8], [4, 6, 2], [0, 0, 0], 'other1')
        m.board('trail', [-6, 0, 4], [6, 0, 24], 'B')
        m.board('trail2', [0, -6, 4], [0, 6, 24], 'B')
        m.board('face', [-8, -8, -5], [8, 8, -5], 'D')
    elif kind == 'storm_feather':
        # 床に突き立つ大きな雷翼の羽 3 枚 (扇)。羽の根から稲妻
        for i in range(3):
            yaw = -40 + 40 * i
            tilt = 14 if i != 1 else 4
            r = math.radians(yaw)
            base = [3 * math.sin(r), 0, 3 * math.cos(r) * 0.3]
            m.solid('shaft', [base[0], 13, base[2]], [1.2, 26, 1.2], [tilt * (1 if i == 0 else -1 if i == 2 else 0), yaw, 0], 'stone2')
            m.solid('vane', [base[0], 15, base[2]], [6.5, 20, 0.6], [tilt * (1 if i == 0 else -1 if i == 2 else 0), yaw, 0], 'stone1')
            m.solid('tip', [base[0], 26, base[2]], [3.4, 4, 0.7], [tilt * (1 if i == 0 else -1 if i == 2 else 0), yaw, 45], 'stone1')
        for i in range(5):
            a = math.radians(72 * i + 10)
            m.solid('rock', [7 * math.cos(a), 0.8, 7 * math.sin(a)], [3, 1.8, 3], [20, -math.degrees(a), 15], 'other1')
        cross_figs(m, 22, 32, 'A', 2)
        ring_boards(m, 10, 0.5, 8)
        seal(m, 16)
    elif kind == 'storm_bolt':
        # 空から落ちる羽枝の稲妻 (光は板)、根に焼けた羽のかけら
        cross_figs(m, 26, 52, 'A', 2)
        ring_boards(m, 9, 0.5, 10)
        for i in range(4):
            a = math.radians(90 * i + 30)
            m.solid('feather', [6 * math.cos(a), 1, 6 * math.sin(a)], [2.2, 0.6, 7], [10, -math.degrees(a), 20], 'stone1')
        seal(m, 16)
    elif kind == 'ember_vent':
        # 熔岩の噴き上がりを囲む六角の玄武岩の柱 6 本 (外へ傾く)。頭は熔けて光る
        for i in range(6):
            a = math.radians(60 * i + 10)
            h = 6 + (i * 37 % 5) * 1.6
            c = [8 * math.cos(a), h / 2, 8 * math.sin(a)]
            tilt = [math.sin(a) * -12, 0, math.cos(a) * 12]
            m.solid('column', c, [4.2, h, 4.2], [tilt[0], 30, tilt[2]], 'stone1')
            m.solid('cap', [c[0], h + 0.3, c[2]], [3.6, 0.8, 3.6], [tilt[0], 30, tilt[2]], 'ember1')
        cross_figs(m, 22, 40)
        ring_boards(m, 12, 1, 8)
        seal(m, 18)
    elif kind == 'ember_shard':
        # 飛ぶ玄武岩の板の塊 (前 = -z)、割れ目の奥が熔けて光る。後ろへ炎の尾
        m.solid('core', [0, 0, 0], [5.4, 5.4, 5.4], [20, 30, 10], 'ember1')
        m.solid('plate', [0, 2.6, 0], [7, 2, 7], [12, 20, -10], 'stone1')
        m.solid('plate', [0, -2.6, 0.5], [6.6, 2, 6.4], [-14, -25, 8], 'stone1')
        m.solid('plate', [-2.8, 0, 0], [2, 6, 6], [5, 10, 18], 'stone1')
        m.solid('plate', [2.8, 0.3, -0.5], [2, 5.6, 6.2], [-8, -15, -20], 'stone1')
        m.board('trail', [-8, 0, 3], [8, 0, 26], 'B')
        m.board('trail2', [0, -7, 3], [0, 7, 26], 'B')
        m.board('face', [-8, -8, -5], [8, 8, -5], 'D')
    return m


KINDS = list(FAMILY)

if __name__ == '__main__':
    # 書き出した .bbmodel は Blockbench で手直し済み。既にあるものは --force のときだけ書き直す
    force = '--force' in sys.argv
    for k in [a for a in sys.argv[1:] if a != '--force'] or KINDS:
        if (HERE / ('prop_' + k + '.bbmodel')).exists() and not force:
            print(k, 'exists (Blockbench edits kept; --force to overwrite)')
            continue
        m = build(k)
        p = m.save(paint(k))
        print(k, len(m.elements), 'elements ->', p.name)
