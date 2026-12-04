# -*- coding: utf-8 -*-
"""真珠背の海獺 pearl_otter のメッシュの出発点（12/04。道具は lordmesh.py）。

  python -I tools/models/mob/pott_gen.py sil [<出力.png>]          # シルエット 3 案
  python -I tools/models/mob/pott_gen.py bb <案> <出力.bbmodel>
モチーフ（pearl_otter_final.py）: 汐守の土地の逃げる獣。人を見ると近くの水へ走り、水の中は速く泳ぐ。前は -Z、左の足（_fl・_bl）は +X。
寝そべった長い胴（胸が少し高い）・丸く平たい頭と白い口もと・小さな耳・短い前足と大きな水かきの後ろ足・太い根もとから平たく広がる舵の尾。
背に開いた二枚貝の鞍があり、その中に大きな真珠が一つ（前後に小さな真珠の列）。遠目の影 = 背の丸い瘤と平たい尾。
関節: 脚・頭・尾の根は支点を中心にした塊。
材質: fu 焦げ茶の毛 / cr 生成りの顔と胸 / sh 貝の鞍（真珠層）/ pr 小さな真珠 / gl 光る大きな真珠 / dk 鼻・目・爪 / wb 水かき。
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
import meshkit as K  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
SKEL = json.loads((ROOT / 'tools/sources/pearl_otter_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 5, 0)
PICK_V = 'D'
STAGE = 0
UX = (1, 0, 0)
UY = (0, 1, 0)


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


PIV = {b['name']: P(*b['pivot']) for b in SKEL['c0']['bones']}


def ell(z, rx, ry, cy, n=12):
    """z の位置の、x・y の楕円の輪（胴を前後に通す）"""
    return [P(rx * math.sin(2 * math.pi * i / n), cy + ry * math.cos(2 * math.pi * i / n), z) for i in range(n)]


def body(k):
    out = []
    # 長い胴: 胸（前）が少し高く、腰へ細る
    rings = [ell(-6.0, 1.9, 1.9, 5.9), ell(-4.4, 2.6, 2.4, 5.6), ell(-1.6, 2.9, 2.5, 5.2), ell(1.4, 2.9, 2.4, 4.9), ell(4.2, 2.5, 2.1, 4.6), ell(6.2, 1.7, 1.5, 4.4)]
    out.append(K.loft('torso', 'body', 'fu', rings, cap0='tip', tip0=P(0, 5.9, -6.5), cap1='tip', tip1=P(0, 4.4, 6.6)))
    # 生成りの胸と腹
    if k['v'] not in ('D', 'F'):  # D・F の胸は絵で生成りにする
        out.append(K.blob('belly', 'body', 'cr', P(0, 4.3, -2.8), [2.2, 1.6, 3.0], 8, 4))
    return out


def saddle(k):
    v = k['v']
    out = []
    big = 1.0 if v == 'A' else 1.75 if v in ('D', 'F') else 1.2
    c = P(0, 8.4, -0.4) if v not in ('D', 'F') else P(0, 8.2, 0.4)  # D: 背を覆う大きな二枚貝（獺は貝の下から顔と脚を出す）
    rx, ry, rz = 3.0 * big, 1.1 * big, 2.6 * big
    # 下の殻: 楕円体の下半分（上が開いた椀）を背に据える
    out.append(K.blob('shell_lo', 'body', 'sh', c, [rx, ry, rz], 10, 5, fn=lambda p, d: P(p[0], min(p[1], c[1]), p[2])))
    # 上の殻: 楕円体の上半分を、後ろの蝶番を軸に前を持ち上げて開く
    hinge = c + P(0, 0, rz * 0.95)
    a = math.radians(58 if v not in ('D', 'F') else 34)

    def lid(p, d):
        q = P(p[0], max(p[1], c[1]), p[2]) - hinge
        return hinge + P(q[0], q[1] * math.cos(a) - q[2] * math.sin(a), q[1] * math.sin(a) + q[2] * math.cos(a))
    out.append(K.blob('shell_up', 'body', 'sh', c, [rx * 0.97, ry * 0.9, rz * 0.97], 10, 5, fn=lid))
    # 殻の放射の畝（下の殻の外側と、上の殻の外側）
    if v not in ('A', 'D', 'F'):  # D・F の畝は絵で描く（面を増やさない）
        for i in (-2, -1, 0, 1, 2):
            t = math.radians(i * 32)
            lo = [c + P(math.sin(t) * rx * f, -ry * math.sqrt(max(0.0, 1 - f * f)) * 0.98, -math.cos(t) * rz * f) for f in (0.3, 0.7, 0.98)]
            out.append(K.tube('rib0_%d' % (i + 2), 'body', 'sh', lo, [0.16, 0.2, 0.18], 4))
            up = [lid(c + P(math.sin(t) * rx * 0.97 * f, ry * 0.9 * math.sqrt(max(0.0, 1 - f * f)) * 0.98, -math.cos(t) * rz * 0.97 * f), None) for f in (0.98, 0.7, 0.3)]
            out.append(K.tube('rib1_%d' % (i + 2), 'body', 'sh', up, [0.18, 0.2, 0.16], 4))
    out.append(K.blob('pearl', 'body', 'gl', c + P(0, 0.5, -0.2), [1.35 * min(big, 1.3), 1.35 * min(big, 1.3), 1.35 * min(big, 1.3)], 8, 5))
    # 前後の小さな真珠の列（背骨の上）
    zs = (-4.6, -3.6, 3.4, 4.4) if v != 'C' else (-5.0, -4.0, -3.0, 3.0, 4.0, 5.0)
    for i, z in enumerate(zs):
        y = float(np.interp(z, [-6.0, -4.4, -1.6, 1.4, 4.2, 6.2], [7.8, 8.0, 7.7, 7.3, 6.7, 5.9])) + 0.1
        out.append(K.blob('bead%d' % i, 'body', 'pr', P(0, y, z), [0.45, 0.45, 0.45], 5, 3))
    return out


def head(k):
    v = k['v']
    pv = PIV['head']
    out = []
    out.append(K.blob('neck', 'head', 'fu', pv + P(0, -0.2, 0.4), [2.0, 1.9, 1.8], 8, 4))
    hc = pv + P(0, 0.4, -2.2)
    out.append(K.blob('skull', 'head', 'fu', hc, [2.2, 1.6, 2.1], 9, 5))
    out.append(K.blob('muzzle', 'head', 'cr', hc + P(0, -0.5, -1.7), [1.5, 1.0, 1.0], 8, 4))
    out.append(K.blob('nose', 'head', 'dk', hc + P(0, -0.1, -2.6), [0.5, 0.35, 0.3], 6, 3))
    for s in (-1, 1):
        out.append(K.blob('ear%d' % (s > 0), 'head', 'fu', hc + P(s * 1.7, 0.9, 0.6), [0.5, 0.45, 0.35], 6, 3))
        # ひげ
        if v != 'A':
            for j, dy in enumerate((-0.2, 0.15)):
                b = hc + P(s * 1.0, -0.5 + dy, -2.2)
                out.append(K.tube('whisker%d%d' % (s > 0, j), 'head', 'cr', [b, b + P(s * 1.8, dy * 1.5, 0.4)], [0.1, 0.0], 3, tip1=True))
    return out


def tail(k):
    v = k['v']
    p1, p2 = PIV['tail'], PIV['tail2']
    out = [K.blob('tail_root', 'tail', 'fu', p1 + P(0, 0.1, 0.2), [1.6, 1.4, 1.5], 8, 4)]
    out.append(K.tube('tail_base', 'tail', 'fu', [p1 + P(0, 0.1, 0.4), p2 + P(0, 0, 0.2)], [1.45, 1.0], 8))
    # 平たく広がる舵の尾（tail2）
    w = 1.0 if v == 'A' else 1.35
    if v in ('E', 'F'):  # 尾は帆立の扇（放射の畝の殻）
        out.append(K.blob('tail2_root', 'tail2', 'fu', p2 + P(0, 0, 0.1), [1.05, 0.9, 1.0], 7, 3))
        fan = [p2 + P(math.sin(math.radians(t)) * 3.6, -0.3, math.cos(math.radians(t)) * 3.6 + 0.4) for t in (-60, -30, 0, 30, 60)]
        for i, f in enumerate(fan):
            out.append(K.tube('fan%d' % i, 'tail2', 'sh', [p2 + P(0, 0, 0.3), f], [0.5, 1.15], 4, flat=0.35, up=UY))
        return out
    out.append(K.blob('tail2_root', 'tail2', 'fu', p2 + P(0, 0, 0.1), [1.05, 0.9, 1.0], 7, 3))
    out.append(K.tube('rudder', 'tail2', 'fu', [p2 + P(0, 0, 0.2), p2 + P(0, -0.2, 2.6), p2 + P(0, -0.4, 4.6), p2 + P(0, -0.5, 5.6)], [1.0, 1.6 * w, 1.4 * w, 0.0], 8, flat=0.3, up=UX, tip1=True))
    return out


def legs(k):
    v = k['v']
    out = []
    for bone in ('leg_fl', 'leg_fr', 'leg_bl', 'leg_br'):
        pv = PIV[bone]
        s = 1 if pv[0] > 0 else -1
        back = 'b' in bone[-2:]
        kn = PIV[bone + '_lo']
        out.append(K.blob(bone + '_hip', bone, 'fu', pv + P(-s * 0.2, 0.3, 0), [1.4, 1.4, 1.4], 7, 4))
        out.append(K.tube(bone + '_up', bone, 'fu', [pv + P(0, 0.2, 0), kn], [1.1, 0.85], 6))
        out.append(K.blob(bone + '_knee', bone + '_lo', 'fu', kn, [0.8, 0.8, 0.8], 6, 3))
        ft = P(kn[0] + s * 0.1, 0.5, kn[2] + (0.3 if back else -0.3))
        out.append(K.tube(bone + '_lo', bone + '_lo', 'fu', [kn, ft], [0.75, 0.65], 6))
        # 足: 後ろは大きな水かき、前は小さな手
        fw = (1.6 if v != 'A' else 1.3) if back else 0.9
        fl = (2.0 if v != 'A' else 1.6) if back else 1.1
        out.append(K.blob(bone + '_foot', bone + '_lo', 'wb' if back else 'fu', ft + P(0, -0.1, -fl * 0.5), [fw * 0.7, 0.4, fl * 0.8], 7, 3, fn=lambda p, d: P(p[0], max(p[1], 0.0), p[2])))
        for j, dx in enumerate((-0.5, 0.0, 0.5) if back else (-0.35, 0.35)):
            tip = ft + P(dx * fw, -0.2, -fl * 1.25)
            out.append(K.tube(bone + '_claw%d' % j, bone + '_lo', 'dk', [tip + P(0, 0.05, 0.4), tip], [0.16, 0.0], 3, tip1=True))
    return out


def build(v=None, st=None):
    v = v or PICK_V
    k = dict(v=v, st=0)
    return body(k) + saddle(k) + head(k) + tail(k) + legs(k)


def tri_count(F):
    return sum(sum(len(f) - 2 for f in p.F) for p in F)


NAMES = {'D': 'D 背を覆う大きな二枚貝', 'E': 'E 帆立の扇の尾', 'F': 'F D + E'}


def sil_sheet(out):
    views = [('前', 0, 5), ('横', 90, 5), ('斜め', -35, 20)]
    W, H = 300, 220
    sheet = Image.new('RGBA', (W * 3, (H + 30) * 3), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    for r, v in enumerate('DEF'):
        F = build(v)
        y = r * (H + 30)
        d.text((8, y + 4), '%s  %d 三角形' % (NAMES[v], tri_count(F)), fill=(230, 230, 230), font=font)
        for i, (_, yaw, pit) in enumerate(views):
            sheet.paste(K.render(F, yaw, pit, (W, H), 11.0, VIEW_C, flat=(200, 190, 180)), (i * W, y + 30))
    sheet.save(out)
    print(out)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/pearl_otter_mesh_sil_1204.png'))
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(), sys.argv[3], name='pearl_otter')
        print('parts', len(F), 'tris', tri_count(F))
