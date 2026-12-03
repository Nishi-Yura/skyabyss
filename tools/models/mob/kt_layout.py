# -*- coding: utf-8 -*-
"""雷の王 v3 の初期の箱（STYLE.md。避雷針の林の王 + 青黒の鉄と赤銅・光は青白）。形の本番は Blockbench で直す。
  Wynncraft（Canyon Colossus / The Colossus）の見直し後: 太い丸い塊（八角の重ね）・肩の大きな板・巨大な拳・体の線に沿う光る筋。
  本体 = 細る鉄の外套の一塊（脚なし）+ 開いた胸の枠に核 + 閉じた兜 / 浮遊1 = 頭上の避雷針と破片の冠（crown 骨）/ 浮遊2 = 左右の浮く銅の巨大な拳（arm・fore）
  光る所 = 兜の覗き窓（左右不揃い）・胸の核と体の線に沿う筋・冠の玉・外套の裾から落ちる雷（sw_tail0〜4）だけ。
前は -Z、1 単位 = 1 画素。箱の名前は '<素材2字>_<名>'（素材: ir 鉄 / cu 赤銅 / vd 緑青 / hl 暗 / gl 光）。合計 18 色。
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, seg  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
GEO = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/king_storm_c{c}_lowpoly.geo.json'
CROWN = (0.0, 0.72)
TORSO = ((25.0, 28.4, 8.0, 5.4), (28.4, 32.2, 9.2, 6.0), (32.2, 35.8, 9.8, 6.2), (35.8, 38.8, 8.6, 5.6))
FSIGN = 1.0  # 指の曲がる向き（+ rx で先が -Z へ行くなら -1）

MATS = {
    'ir': {'ramp': ['#0f1220', '#1b2034', '#2b3350', '#434f74', '#62739c'], 'pat': 'plain', 'noise': 0.0},
    'cu': {'ramp': ['#4a2418', '#7a3f26', '#b0693c', '#e0a06a'], 'pat': 'plain', 'noise': 0.0},
    'vd': {'ramp': ['#1f4a46', '#34766b', '#5fa898'], 'pat': 'plain', 'noise': 0.0},
    'hl': {'ramp': ['#05060b', '#0e1018'], 'pat': 'plain', 'noise': 0.0},
    'gl': {'ramp': ['#4f90dc', '#9bd0ff', '#dff2ff', '#ffffff'], 'pat': 'plain', 'noise': 0.0, 'glow': True},
}


def B(name, bone, a, b, rot=None, pivot=None):
    return Box(name, bone, a, b, name[:2], rot=rot, pivot=pivot)


def tbox(name, bone, p, w, d, h, ax=0.0, az=0.0):
    """底の中心 p から上へ伸びる箱。ax = +X 側へ倒す角、az = +Z 側へ倒す角（度）。戻り値 (箱, 先の点)"""
    r = [round(-az, 3), 0, round(ax, 3)] if (abs(ax) > .01 or abs(az) > .01) else None
    bx = B(name, bone, [p[0] - w / 2, p[1], p[2] - d / 2], [p[0] + w / 2, p[1] + h, p[2] + d / 2], rot=r, pivot=list(p) if r else None)
    rx, rz = math.radians(-az), math.radians(ax)
    vx, vy, vz = math.sin(rz) * math.cos(rx), math.cos(rz) * math.cos(rx), math.sin(rx)
    return bx, (p[0] + vx * h, p[1] + vy * h, p[2] + vz * h)


def rod(name, bone, p, L, w, ax=0.0, az=0.0, mat='cu', bend=(0, 0), n=4, tipmat=None):
    """n 節の先細りの棒（根が太く先が細い）。節ごとに bend の分だけ曲がる"""
    out, q = [], p
    fr = [0.34, 0.28, 0.22, 0.16][:n]
    s = sum(fr)
    for j, f in enumerate(fr):
        k = 1.0 - 0.22 * j
        m = tipmat if (tipmat and j == n - 1) else mat
        bx, q = tbox(f'{m}_{name}{j}', bone, q, max(w * k, 0.9), max(w * k, 0.9), L * f / s, ax + bend[0] * j, az + bend[1] * j)
        out.append(bx)
    return out


def octa(name, bone, a, b, rot_y=45, inset=0.2):
    """八角の塊: 箱 + 45° 回した小さめの同じ箱。角が落ちて丸く見える"""
    cx, cz = (a[0] + b[0]) / 2, (a[2] + b[2]) / 2
    d = min(b[0] - a[0], b[2] - a[2]) * 0.14
    o = [B(name, bone, a, b)]
    o.append(B(name[:3] + 'Oc' + name[3:], bone, [a[0] + d, a[1] + inset, a[2] + d], [b[0] - d, b[1] - inset, b[2] - d], rot=[0, rot_y, 0], pivot=[cx, (a[1] + b[1]) / 2, cz]))
    return o


def surf_z(x, front=True):
    """胴の円筒の前（後ろ）の面の z。肩当ての上は肩当ての前面"""
    if abs(x) >= 9.0:
        return -6.7 if front else 7.5
    r = math.sqrt(max(0.06, 1 - (x / 9.8) ** 2))
    return (0.4 - 6.2 * r - 0.3) if front else (0.4 + 6.2 * r + 0.3)


def cyl(name, bone, cx, cz, y0, y1, rx, rz, n=12, th=2.0, rsign=-1.0):
    """縦の板 n 本で作る丸い筒（楕円）。各板は接線の向きに rot_y で回す。外側の面が外へ向く"""
    out = []
    for k in range(n):
        t = 2 * math.pi * (k + 0.5) / n
        x = cx + (rx - th / 2) * math.cos(t)
        z = cz + (rz - th / 2) * math.sin(t)
        tx, tz = -rx * math.sin(t), rz * math.cos(t)
        al = math.degrees(math.atan2(-tz, tx))
        ch = 2 * math.pi * ((rx + rz) / 2) / n * 1.12
        out.append(B(f'ir_{name[3:]}S{k}', bone, [x - ch / 2, y0, z - th / 2], [x + ch / 2, y1, z + th / 2], rot=[0, round(rsign * al, 2), 0], pivot=[x, (y0 + y1) / 2, z]))
    return out


def layout():
    b = []
    # ===== 外套（body）: 肩から下へ細る太い鉄の塊。各段は八角、縁に赤銅の線
    for k, (y0, y1, w, d) in enumerate(((22.0, 27.0, 16.4, 12.0), (18.0, 23.0, 15.6, 11.4), (14.0, 19.0, 14.2, 10.6), (10.6, 15.0, 12.2, 9.2), (7.4, 11.6, 10.0, 7.8), (4.6, 8.4, 7.6, 6.4))):
        b += octa(f'ir_robe{k}', 'body', [-w / 2, y0, -d / 2 + 0.4], [w / 2, y1, d / 2 + 0.4], inset=0.0)
        if k % 2 == 0:
            b.append(B(f'cu_hem{k}', 'body', [-w / 2 - 0.5, y0, -d / 2 - 0.2], [w / 2 + 0.5, y0 + 1.0, d / 2 + 1.0]))
    b.append(B('cu_sash', 'body', [-8.4, 24.6, -5.6], [8.4, 26.2, 6.4]))
    b += [B('ir_panelF', 'robe_f', [-3.0, 8.0, -6.9], [3.0, 24.0, -5.9]),
          B('cu_hemF', 'robe_f', [-3.6, 7.4, -7.1], [3.6, 8.8, -5.7]),
          B('gl_panelLine', 'robe_f', [-0.5, 9.0, -7.4], [0.5, 24.0, -6.9]),
          B('ir_plateB', 'robe_b', [-4.0, 7.0, 6.2], [4.0, 25.0, 7.2]),
          B('gl_plateBc', 'robe_b', [-0.5, 9.0, 7.2], [0.5, 25.0, 7.7])]
    # ===== 胸（chest）: 太い胴。開いた枠に核。核から肩・裾へ光る筋
    # 胴は樽のように中ほどが膨らむ 5 枚の八角の輪切り（段差を小さくして丸みを出す）
    # 胴は 12 本の縦の板を円（楕円）に並べた丸い筒。中ほどが膨らむ 4 段 + 中の芯の箱
    b.append(B('ir_torsoCore', 'chest', [-7.0, 25.0, -3.8], [7.0, 38.8, 4.6]))
    for k, (y0, y1, rx, rz) in enumerate(TORSO):
        b += cyl(f'ir_torso{k}', 'chest', 0.0, 0.4, y0, y1, rx, rz, n=12, th=2.0)
    # 体の線に沿う光る稲妻の筋（核 → 両肩・両脇へ。折れ線、先へ細る）
    veins = {
        'A': [(-5.8, 33.0), (-8.4, 34.8), (-7.8, 37.2), (-10.8, 38.2), (-13.2, 40.4)],
        'B': [(5.8, 32.0), (8.2, 33.4), (8.8, 36.0), (11.4, 37.6), (13.6, 40.2)],
        'C': [(-5.8, 29.4), (-8.6, 28.0), (-8.2, 26.2)],
        'D': [(5.8, 30.0), (8.8, 28.4), (8.4, 26.0)],
    }
    # 外套の前の脇を落ちる筋と、背の筋（chest/body 骨）
    for s_, nm_ in ((-1, 'E'), (1, 'F')):
        pts_ = [(s_ * 7.6, 25.6, -5.4), (s_ * 6.4, 22.0, -5.2), (s_ * 7.2, 18.4, -4.6), (s_ * 5.8, 14.8, -4.0), (s_ * 5.8, 11.2, -3.4), (s_ * 3.8, 8.0, -2.6)]
        if s_ > 0:
            pts_ = [(x_ - 0.6, y_ - 0.8, z_) for (x_, y_, z_) in pts_]
        for k_ in range(len(pts_) - 1):
            w_ = 1.8 - 0.2 * k_
            b.append(seg(f'gl_side{nm_}{k_}', 'body', pts_[k_], pts_[k_ + 1], w_, w_, 'gl'))
    back = {'G': [(0.0, 40.0), (-3.0, 37.0), (-2.0, 33.6), (-5.4, 30.4), (-4.4, 27.0)], 'H': [(0.0, 36.0), (3.4, 33.0), (2.4, 29.6), (5.6, 26.6)], 'I': [(-1.0, 38.4), (-6.0, 39.2), (-9.4, 37.6), (-12.6, 40.0)], 'J': [(1.0, 37.6), (6.4, 38.6), (9.6, 37.0), (12.8, 39.6)]}
    for nm_, pl_ in back.items():
        for k_ in range(len(pl_) - 1):
            w_ = 2.0 - 0.28 * k_
            b.append(seg(f'gl_back{nm_}{k_}', 'chest', (pl_[k_][0], pl_[k_][1], surf_z(pl_[k_][0], False)), (pl_[k_ + 1][0], pl_[k_ + 1][1], surf_z(pl_[k_ + 1][0], False)), w_, w_, 'gl'))
    for nm, pl in veins.items():
        for k in range(len(pl) - 1):
            w = 2.1 - 0.3 * k
            b.append(seg(f'gl_vein{nm}{k}', 'chest', (pl[k][0], pl[k][1], surf_z(pl[k][0])), (pl[k + 1][0], pl[k + 1][1], surf_z(pl[k + 1][0])), w, w, 'gl'))
    b += [B('hl_hollow', 'chest', [-4.4, 29.0, -6.0], [4.4, 36.8, -5.4]),
          B('cu_frameT', 'chest', [-5.6, 36.2, -6.6], [5.6, 37.8, -5.4]),
          B('cu_frameB', 'chest', [-5.6, 28.0, -6.6], [5.6, 29.6, -5.4]),
          B('cu_frameL', 'chest', [-5.6, 28.0, -6.6], [-4.2, 37.8, -5.4]),
          B('cu_frameR', 'chest', [4.2, 28.0, -6.6], [5.6, 37.8, -5.4]),
          B('gl_core', 'chest', [-2.2, 30.6, -6.2], [2.2, 35.2, -5.5], rot=[0, 0, 45], pivot=[0, 32.9, -5.8]),
          B('cu_band', 'chest', [-9.4, 26.0, -6.0], [9.4, 27.6, 6.8]),
          B('ir_spine', 'chest', [-1.2, 27.0, 6.4], [1.2, 41.0, 7.8]),
          B('ir_collar', 'chest', [-6.0, 38.4, -4.4], [6.0, 41.2, 5.2])]
    # 肩: 二段の大きな板（上は外へ傾く）+ 避雷の塔
    for s, nm in ((-1, 'L'), (1, 'R')):
        # 肩は円弧に沿って重ねた 7 枚の薄い板（頂点から外下へ 13° ずつ回す。丸い肩当て）
        cxs, cys, R = s * 10.0, 33.0, 6.8
        for i in range(7):
            phi = 100.0 - i * 15.0 + (4.0 if nm == 'R' else 0.0)
            px = cxs + s * R * math.cos(math.radians(phi))
            py = cys + R * math.sin(math.radians(phi))
            rz = 90.0 - phi if s > 0 else phi - 90.0
            dz = 13.0 - i * 0.7
            mat = 'cu' if i == 6 else 'ir'
            b.append(B(f'{mat}_pauld{nm}{i}', 'chest', [px - 3.0, py - 1.8, 0.4 - dz / 2], [px + 3.0, py + 1.8, 0.4 + dz / 2], rot=[0, 0, round(rz, 2)], pivot=[px, py, 0.4]))
        b += rod(f'tower{nm}', 'chest', (s * 11.6, 41.0, 0.4), 15.0, 3.2, ax=s * 12, bend=(s * 3, 0), n=3)
        b.append(B(f'vd_towerC{nm}', 'chest', [s * 11.6 - 2.2, 44.0, -1.6], [s * 11.6 + 2.2, 45.6, 2.4]))
    # ===== 頭（head）: 閉じた鉄の兜（太く）。稜・不揃いの覗き窓・片側に通気孔
    b += [B('cu_neck', 'head', [-3.2, 40.0, -2.6], [3.2, 43.0, 3.6])]
    # 兜は丸い天井になるよう 4 枚の輪切りを細く積む
    for k, (y0, y1, hw) in enumerate(((41.8, 44.6, 6.0), (44.6, 47.8, 6.4), (47.8, 50.4, 5.8), (50.4, 52.4, 4.4))):
        b += octa(f'ir_helm{k}', 'head', [-hw, y0, -hw + 0.3], [hw, y1, hw + 0.3], inset=0.0)
    b += [B('ir_ridge', 'head', [-0.9, 42.2, -7.0], [0.9, 52.4, -5.4]),
          B('cu_helmBand', 'head', [-6.0, 43.4, -5.4], [6.0, 44.6, 6.0]),
          B('hl_visorFrame', 'head', [-4.8, 45.8, -6.9], [4.8, 48.8, -6.3]),
          B('gl_visorL', 'head', [0.8, 46.6, -7.2], [4.2, 48.0, -6.7], rot=[0, 0, -9], pivot=[2.5, 47.3, -6.9]),
          B('gl_visorR', 'head', [-3.6, 46.9, -7.2], [-1.6, 48.0, -6.7]),
          B('hl_ventL', 'head', [-4.0, 43.8, -6.6], [-2.0, 45.0, -6.2]),
          B('hl_ventR', 'head', [1.6, 43.8, -6.6], [2.6, 45.0, -6.2]),
          B('cu_pipeL', 'head', [-7.2, 43.0, -1.4], [-5.6, 50.8, 1.6])]
    # ===== 冠（crown）: 浮く避雷針 + 破片の輪。中心の長い針と玉、周りに大きな先細りの針 5 本、離れて浮く鉄の破片 3 枚
    cx, cz = CROWN
    b += [B('vd_ins0', 'crown', [cx - 2.4, 53.4, cz - 2.4], [cx + 2.4, 55.6, cz + 2.4]),
          B('vd_ins1', 'crown', [cx - 1.8, 55.6, cz - 1.8], [cx + 1.8, 57.6, cz + 1.8]),
          B('cu_coil', 'crown', [cx - 3.0, 57.6, cz - 2.4], [cx + 3.0, 60.2, cz + 2.4])]
    b += rod('mast', 'crown', (cx, 60.2, cz), 15.0, 2.0, mat='cu', n=4)
    b.append(B('gl_orb', 'crown', [cx - 2.0, 75.2, cz - 2.0], [cx + 2.0, 79.2, cz + 2.0], rot=[0, 0, 45], pivot=[cx, 77.2, cz]))
    for i in range(5):
        a = 2 * math.pi * i / 5 + 0.5
        ca, sa = math.sin(a), -math.cos(a)
        Ln = (19.0, 11.0, 15.0, 7.0, 13.0)[i]
        tilt = 16 + (i % 3) * 6
        b += rod(f'needle{i}', 'crown', (cx + ca * 9.0, 53.4 + (i % 2) * 2.0, cz + sa * 9.0), Ln, 3.2, ax=ca * tilt, az=sa * tilt, bend=(ca * 5, sa * 5), n=3)
    for k, (rad, yy, hh, ww, rx_, rz_) in enumerate(((21.0, 50.0, 18.0, 6.0, 14, 18), (25.0, 60.0, 20.0, 7.0, 22, -16), (20.0, 56.0, 14.0, 5.0, -14, 24), (23.0, 68.0, 16.0, 6.0, -18, -14))):
        a = 2 * math.pi * k / 4 + 0.8
        ca, sa = math.sin(a), -math.cos(a)
        px, pz = cx + ca * rad, cz + sa * rad
        b.append(B(f'ir_shard{k}', 'crown', [px - ww / 2, yy, pz - 1.8], [px + ww / 2, yy + hh, pz + 1.8], rot=[rx_, 0, rz_], pivot=[px, yy + hh / 2, pz]))
        b.append(B(f'gl_shardLine{k}', 'crown', [px - 0.5, yy + 1.5, pz - 2.3], [px + 0.5, yy + hh - 1.5, pz - 1.7], rot=[rx_, 0, rz_], pivot=[px, yy + hh / 2, pz]))
    # ===== 浮く銅の巨大な拳（arm: 太い手首の輪と針 / fore: 大きな掌と 4 本の太い指・光る筋）
    for s, nm, arm, fore in ((-1, 'L', 'arm_l', 'fore_l'), (1, 'R', 'arm_r', 'fore_r')):
        x0 = s * 25.0
        b += octa(f'ir_cuff{nm}', arm, [x0 - 4.6, 34.6, -4.6], [x0 + 4.6, 39.6, 4.6])
        b += [B(f'cu_wrist{nm}', arm, [x0 - 5.2, 33.4, -5.2], [x0 + 5.2, 35.0, 5.2])]
        b += rod(f'wristRod{nm}', arm, (x0 + s * 1.6, 39.6, 0.0), 11.0, 2.6, ax=s * 14, n=3)
        b += octa(f'ir_palm{nm}', fore, [x0 - 6.0, 26.0, -4.8], [x0 + 6.0, 33.4, 4.8])
        b += [B(f'cu_knuckle{nm}', fore, [x0 - 6.6, 24.8, -5.4], [x0 + 6.6, 26.4, 5.4]),
              B(f'gl_palmLine{nm}', fore, [x0 - 4.8, 29.2, -5.4], [x0 + 4.8, 30.0, -4.9]),
              B(f'vd_palmGem{nm}', fore, [x0 - 1.2, 30.6, -5.2], [x0 + 1.2, 32.6, -4.6], rot=[0, 0, 45], pivot=[x0, 31.6, -4.9])]
        for i, (dx, L) in enumerate(((-4.2, 11.0), (-1.4, 14.0), (1.4, 13.0), (4.2, 10.0))):
            top = (x0 + dx, 25.2, 0.0)
            ang = 0.0
            for j, (f, k, st) in enumerate(((0.42, 1.0, 12.0), (0.36, 0.72, 20.0), (0.22, 0.44, 24.0))):
                h = L * f
                ang += st + 2.0 * i
                w = max(2.8 * k, 1.2)
                a = math.radians(ang)
                b.append(B(f'cu_finger{nm}{i}{j}', fore, [top[0] - w / 2, top[1] - h, top[2] - w / 2], [top[0] + w / 2, top[1], top[2] + w / 2], rot=[round(ang, 2), 0, 0], pivot=list(top)))
                top = (top[0], top[1] - h * math.cos(a), top[2] + FSIGN * h * math.sin(a))
    # ===== 雷の筋（sw_tail0〜4）: 外套の裾から折れて落ちる光る稲妻
    pts = tail_points()
    off = [(-3.0, 1.0), (2.8, 1.4), (-1.6, -2.4), (3.4, -1.6), (0.2, 3.4)]
    for i, (px, py, pz) in enumerate(pts):
        ox, oz = off[i]
        p0 = (px + ox * 1.2, 5.0, pz + oz * 1.2)
        pl = [p0] + [(p0[0] + ox * (1.6 + 1.2 * k) * (1 if k % 2 == 0 else 0.5), 5.0 - 4.2 * (k + 1), p0[2] + oz * (1.6 + 1.2 * k) * (1 if k % 2 == 0 else 0.5)) for k in range(4)]
        for k in range(4):
            b.append(seg(f'gl_tail{i}_{k}', f'sw_tail{i}', pl[k], pl[k + 1], 2.0 - k * 0.35, 2.0 - k * 0.35, 'gl'))
    return b


def tail_points():
    import json
    g = json.load(open(str(GEO).format(c=0), encoding='utf-8'))['minecraft:geometry'][0]
    d = {x['name']: x['pivot'] for x in g['bones'] if x['name'].startswith('sw_tail')}
    return [tuple(d[f'sw_tail{i}']) for i in range(5)]
