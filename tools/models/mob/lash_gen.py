# -*- coding: utf-8 -*-
"""灯り喰いの主 lord_ash のメッシュの出発点（12/04、docs/STYLE.md。道具は lordmesh.py）。

  python -I tools/models/mob/lash_gen.py sil [<出力.png>]        # シルエット 3 案（体の作りが違う 3 つ）
  python -I tools/models/mob/lash_gen.py bb <案> <出力.bbmodel>
モチーフ（15_high_poly 9.7「灯の山を吊る黒い口」・36「灯り喰い: 闇の波で灯りを消す」・55「糸で降りる」）:
灯りを喰う黒い口。喰った灯を体の下に房で吊る（lamps）。両脇の鉤（hooks_l/r）で灯を掠め取る。上へ糸が伸びる。
人の顔にしない（目を付けない、歯を並べない）。影の王（蜘蛛）・灰の王（窯）と被らない形にする。
骨の名前と支点は今の geo と同じ（前 = -Z）。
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
SKEL = json.loads((ROOT / 'tools/sources/lord_ash_mesh/skeleton_1204.json').read_text(encoding='utf-8'))
VIEW_C = (0, 26, 0)
PICK_V = 'C'  # 煤の傘（灯の房を吊る輪郭がそのままモチーフ。蜘蛛・窯に読めない）


def skeleton(c=0):
    return SKEL['c0']['bones']


def P(*a):
    return np.array(a, float)


PIV = {b['name']: P(*b['pivot']) for b in SKEL['c0']['bones']}


def ring(c, rx, rz, n=12, wob=0.0, ph=0.0):
    return [c + P(math.sin(2 * math.pi * j / n) * rx * (1 + wob * math.sin(3 * (2 * math.pi * j / n) + ph)), 0,
                  -math.cos(2 * math.pi * j / n) * rz * (1 + wob * math.sin(3 * (2 * math.pi * j / n) + ph))) for j in range(n)]


def lamp(name, bone, c, s=1.0, hang=None):
    """喰われた灯: 鎖・笠・籠・火。"""
    out = []
    if hang is not None:
        out.append(K.tube(name + '_ch', bone, 'ir', [hang, c + P(0, 1.3 * s, 0)], 0.2 * s + 0.08, 4))
    out.append(K.blob(name + '_cap', bone, 'ir', c + P(0, 1.1 * s, 0), [1.1 * s, 0.45 * s, 1.1 * s], 6, 3, rot=K.rot_m(0, 30, 0)))
    out.append(K.blob(name + '_fl', bone, 'gl', c, [0.75 * s, 1.1 * s, 0.75 * s], 6, 3))
    out.append(K.blob(name + '_base', bone, 'ir', c + P(0, -1.1 * s, 0), [0.85 * s, 0.35 * s, 0.85 * s], 6, 3, rot=K.rot_m(0, 30, 0)))
    return out


def body_bell(k):
    """A 吊り鐘の口: 上が細く下が開く煤の鐘。前に横の大きな口（下唇が顎）。下の縁から灯の房。"""
    out = []
    prof = [(46.0, 2.2, 2.2), (42.0, 6.0, 5.6), (36.0, 10.4, 9.6), (29.0, 13.4, 12.4), (21.0, 15.0, 14.0), (13.5, 15.6, 14.6), (9.5, 14.0, 13.2)]
    rings = [ring(P(0, y, 0.8), rx, rz, 14, 0.04 * i, i) for i, (y, rx, rz) in enumerate(prof)]
    out.append(K.loft('bell', 'body', 'sb', rings, tip0=P(0, 48.0, 0.8), tip1=P(0, 12.0, 0.8)))
    # 縁の厚い唇（裾のめくれ）
    rim = ring(P(0, 9.6, 0.8), 14.6, 13.8, 16, 0.05)
    rim.append(rim[0]); rim.append(rim[1])
    out.append(K.tube('hem', 'body', 'sb', rim, 1.5, 5))
    # 頂の結び目と糸
    out.append(K.blob('knot', 'body', 'sk', P(0, 48.6, 0.8), [2.6, 2.0, 2.6], 8, 4))
    out.append(K.tube('thread', 'body', 'th', [P(0, 49.0, 0.8), P(0.4, 56.0, 1.0), P(-0.2, 63.0, 0.6)], [0.45, 0.35, 0.25], 4))
    return out


def body_cocoon(k):
    """B 煤の繭: 紡錘の繭に煤の糸が巻く。前に縦の裂け目の口。"""
    out = []
    prof = [(47.0, 1.6), (42.0, 6.4), (36.0, 10.8), (28.0, 13.2), (20.0, 12.4), (13.0, 9.0), (7.0, 4.0)]
    rings = [ring(P(0, y, 0.8), r, r * 0.92, 12, 0.05, i) for i, (y, r) in enumerate(prof)]
    out.append(K.loft('bell', 'body', 'sb', rings, tip0=P(0, 49.0, 0.8), tip1=P(0, 3.5, 0.8)))
    for j in range(4):  # 巻く糸
        pts = []
        for t in np.linspace(0, 1, 12):
            y = 44 - 36 * t
            r = 13.4 * math.sin(math.pi * (0.1 + 0.85 * t)) + 0.6
            a = 2 * math.pi * (t * 1.3 + j / 4.0)
            pts.append(P(math.sin(a) * r, y, 0.8 - math.cos(a) * r * 0.92))
        out.append(K.tube('wrap%d' % j, 'body', 'th', pts, 0.7, 4))
    out.append(K.tube('thread', 'body', 'th', [P(0, 48.0, 0.8), P(0.4, 56.0, 1.0), P(-0.2, 63.0, 0.6)], [0.45, 0.35, 0.25], 4))
    return out


def body_canopy(k):
    """C 煤の傘: 平たく広い傘、下に口、傘の縁から長さ不揃いの紐で灯を吊る。"""
    out = []
    prof = [(44.0, 3.0), (42.5, 10.0), (39.0, 16.0), (34.5, 20.0), (31.0, 20.6), (29.5, 18.0), (31.0, 12.0)]
    rings = [ring(P(0, y, 0.8), r, r * 0.95, 16, 0.06, i) for i, (y, r) in enumerate(prof)]
    out.append(K.loft('bell', 'body', 'sb', rings, tip0=P(0, 45.5, 0.8), tip1=P(0, 31.5, 0.8)))
    out.append(K.blob('gut', 'body', 'sb', P(0, 24.0, 1.4), [11.0, 9.0, 9.6], 12, 6))  # 傘の下の胴
    for j in range(9):  # 縁から垂れる襞（灯の紐の間）
        a = 2 * math.pi * (j + 0.8) / 9
        c = P(math.sin(a) * 19.4, 28.6 - 0.8 * (j % 2), 0.8 - math.cos(a) * 18.4)
        out.append(K.blob('flap%d' % j, 'body', 'sb', c, [3.4, 2.8 + 0.9 * (j % 3), 1.0], 6, 3, rot=K.rot_m(-12, -math.degrees(a), 0)))
    out.append(K.tube('thread', 'body', 'th', [P(0, 45.5, 0.8), P(0.4, 54.0, 1.0), P(-0.2, 62.0, 0.6)], [0.45, 0.35, 0.25], 4))
    # 傘の骨 9 本（頂から縁へ傘の面に沿い、縁の先で下へ鉤に曲がる。灯の紐はこの鉤から下がる）
    for j in range(9):
        a = 2 * math.pi * (j + 0.3) / 9
        sa, ca = math.sin(a), -math.cos(a)
        pts = [P(sa * r * 0.98, y + 0.55, 0.8 + ca * r * 0.95 * 0.98) for y, r in ((43.2, 6.0), (41.0, 12.0), (37.4, 17.0), (33.6, 20.4))]
        pts += [P(sa * 21.6, 31.6, 0.8 + ca * 20.6), P(sa * 22.0, 30.0, 0.8 + ca * 21.0)]
        out.append(K.tube('rib%d' % j, 'body', 'ir', pts, [0.55, 0.65, 0.7, 0.7, 0.6, 0.0], 4, tip1=True))
    out.append(K.blob('ribhub', 'body', 'ir', P(0, 44.6, 0.8), [3.4, 1.4, 3.4], 8, 3))
    return out


def mouth(k):
    v = k['v']
    jw = PIV['jaw']
    wf = 0.85 if v == 'C' else 1.0  # 口の幅（C は傘の下の胴に合わせて狭い）
    out = []
    X = lambda x, y, z: jw + P(x * wf, y, z)
    # 口の奥（暗い）と、奥に喰われた灯の光
    out.append(K.blob('maw', 'body', 'sk', X(0, 2.4, 3.2), [9.0 * wf, 4.2, 4.0], 10, 4))
    out.append(K.blob('mawlight', 'body', 'gl', X(0, 2.2, 4.4), [5.6 * wf, 2.2, 1.6], 8, 3))  # 喰った灯の火（遠くから口が読める大きさ）
    # 上の唇（厚い煤の庇）
    out.append(K.tube('lipu', 'body', 'sb', [X(-10.5, 5.6, 4.0), X(-5.0, 6.8, 0.6), X(0, 7.2, -0.2), X(5.0, 6.8, 0.6), X(10.5, 5.6, 4.0)],
                      [1.4, 2.2, 2.4, 2.2, 1.4], 6))
    # 顎: 下唇の厚い板（開くと下へ落ちる）
    out.append(K.tube('jawlip', 'jaw', 'sb', [X(-10.0, 0.4, 4.4), X(-5.0, -0.6, 0.8), X(0, -1.0, 0.0), X(5.0, -0.6, 0.8), X(10.0, 0.4, 4.4)],
                      [1.5, 2.4, 2.8, 2.4, 1.5], 6))
    out.append(K.blob('jawb', 'jaw', 'sb', X(0, -2.6, 2.6), [8.4 * wf, 2.4, 3.6], 10, 4))
    return out


def lamps(k):
    """喰った灯の房（lamps の骨）。鐘の内から鎖で吊る。房は大小の階層。"""
    v = k['v']
    lp = PIV['lamps']
    out = []
    if v == 'C':
        # 傘の縁から長さ不揃いの紐
        for i in range(9):
            a = 2 * math.pi * (i + 0.3) / 9
            top = P(math.sin(a) * 22.0, 30.2, 0.8 - math.cos(a) * 21.0)  # 傘の骨の鉤の先
            ln = [11, 17, 13, 21, 10, 15, 19, 12, 23][i]
            s = [2.8, 1.9, 3.4, 2.1, 3.0, 1.8, 3.2, 2.3, 2.0][i]  # 大小の階層（ゲーム内で傘に沈まない大きさ）
            root = P(math.sin(a) * 17.0, 31.8, 0.8 - math.cos(a) * 16.2)  # 紐の根は傘の縁の中（浅く浮かない）
            out += lamp('lp%d' % i, 'lamps', top + P(0, -ln, 0), s, hang=root)
        return out
    hang = P(0, 14.0, 0.8)
    out.append(K.tube('stem', 'lamps', 'ir', [hang + P(0, 2.0, 0), lp + P(0, -0.5, 0)], 0.5, 5))
    spots = [((0, -1.0, 0), 1.6), ((-3.4, -0.5, -1.4), 1.25), ((3.0, 0.2, -1.8), 1.1), ((-2.2, -3.2, 2.0), 1.0), ((2.8, -3.6, 1.4), 1.3),
             ((0.6, -5.8, -0.6), 1.0), ((-4.4, -4.0, -2.4), 0.8), ((4.6, -1.8, 2.6), 0.8), ((-0.8, -8.0, 1.2), 0.75)]
    for i, (o, s) in enumerate(spots):
        c = lp + P(*o)
        out += lamp('lp%d' % i, 'lamps', c, s, hang=lp + P(o[0] * 0.3, 1.0, o[2] * 0.3))
    return out


def hooks(k):
    v = k['v']
    out = []
    for s, bone in ((-1, 'hooks_l'), (1, 'hooks_r')):
        b = PIV[bone]
        if v == 'C':
            pts = [b + P(-s * 3.0, 0, 0), b + P(s * 2.0, -6, -2), b + P(s * 5.0, -14, -3), b + P(s * 3.0, -20, -4)]
            out.append(K.tube(bone + '_arm', bone, 'sb', pts, [2.8, 2.1, 1.6, 1.2], 7))
            tipb = pts[-1]
        else:
            # 細い竿の腕 2 節（灯を掠め取る灯消しの竿）、肩は鐘の中
            sh = b + P(-s * 3.5, 0.5, 0)
            el = b + P(s * 6.5, 4.0, 1.5)
            wr = b + P(s * 9.0, -8.0, -3.0) if s < 0 else b + P(s * 10.5, -5.0, -4.5)
            out.append(K.tube(bone + '_up', bone, 'sb', [sh, el], [2.2, 1.6], 6))
            out.append(K.blob(bone + '_el', bone, 'sb', el, [1.7, 1.7, 1.7], 6, 4))
            out.append(K.tube(bone + '_fo', bone, 'ir', [el, wr], [1.0, 0.8], 5))
            tipb = wr
        # 鉤: 大きく巻く鉄の鉤（左右で大きさが違う）
        R = 3.2 if s < 0 else 4.2
        hk = [tipb]
        for j, a in enumerate(np.linspace(0, 1.4 * math.pi, 7)):
            hk.append(tipb + P(s * (R * math.sin(a)), -R * 1.2 - R * math.cos(a) * 1.0 + R, -0.6 * j))
        out.append(K.tube(bone + '_hook', bone, 'ir', hk, [0.9, 0.85, 0.8, 0.72, 0.62, 0.5, 0.35, 0.0], 5, tip1=True))
        out.append(K.tube(bone + '_barb', bone, 'ir', [hk[3], hk[3] + P(-s * 1.4, 1.6, 0)], [0.5, 0.0], 4, tip1=True))
    return out


def build(v=None):
    v = v or PICK_V
    k = dict(v=v)
    body = {'A': body_bell, 'B': body_cocoon, 'C': body_canopy}[v](k)
    return body + mouth(k) + lamps(k) + hooks(k)


def tri_count(F):
    return sum(len(f) - 2 for p in F for f in p.F)


NAMES = {'A': 'A 吊り鐘の口（上が細く裾が開く煤の鐘、横の大きな口、裾の下に灯の房、灯消しの竿の腕）',
         'B': 'B 煤の繭（紡錘の繭に糸が巻く、前に口）',
         'C': 'C 煤の傘（平たい傘の縁から長さ不揃いの紐で灯を吊る）'}


def sil_sheet(out):
    views = [('前', 0, 0), ('横', 90, 0), ('斜め', -35, 12)]
    W, H = 340, 400
    sheet = Image.new('RGBA', (W * 3, (H + 30) * 3), (20, 22, 30, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 15)
    res = []
    for r, v in enumerate('ABC'):
        F = build(v)
        y = r * (H + 30)
        d.text((8, y + 4), '%s  %d 三角形' % (NAMES[v], tri_count(F)), fill=(230, 230, 230), font=font)
        for i, (_, yaw, pit) in enumerate(views):
            im = K.render(F, yaw, pit, (W, H), 4.4, (0, 30, 0), flat=(214, 206, 190))
            pl = K.render([], yaw, pit, (W, H), 4.4, (0, 30, 0), bg=(0, 0, 0, 0), extra=[(p, (90, 130, 200)) for p in K.player_box(-32, -14)])
            im.alpha_composite(pl)
            sheet.paste(im, (i * W, y + 30))
        res.append((v, tri_count(F)))
    sheet.save(out)
    print(out, res)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sil':
        sil_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/lord_ash_mesh_sil_1204.png'))
    elif cmd == 'bb':
        F = build(sys.argv[2])
        K.to_bb(F, skeleton(), sys.argv[3], name='lord_ash_' + sys.argv[2])
        print('parts', len(F), 'tris', tri_count(F))
