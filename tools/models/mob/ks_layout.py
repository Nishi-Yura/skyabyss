# -*- coding: utf-8 -*-
"""塩の王 v2 の初期の箱（STYLE.md 案 A 晶冠の王 + 配色 1 白塩と青緑の晶）。形の本番は Blockbench で直す。
  本体 = 白い法衣の一塊 + 肩に生える晶 + 顔の面 / 浮遊1 = 頭上の晶の冠（crown 骨、中心 + 周り 6 本）/ 浮遊2 = 左右の浮く晶の手（arm・fore）/ 核 = 胸の宝石
前は -Z、1 単位 = 1 画素。箱の名前は '<素材2字>_<名>'（素材: sl 塩 / gy 縁 / cl 晶 / ac 金 / hl 暗 / gl 光）。
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
GEO = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/king_salt_c{c}_lowpoly.geo.json'
CROWN = (0.0, 0.72)  # 冠の回る中心 (x, z)

# 影は青紫へ寄せる。合計 21 色
MATS = {
    'sl': {'ramp': ['#565c80', '#8186aa', '#adb1cc', '#d3d6e6', '#eef0f7'], 'pat': 'plain', 'noise': 0.0},
    'gy': {'ramp': ['#272c4a', '#3a4166', '#4f577f'], 'pat': 'plain', 'noise': 0.0},
    'cl': {'ramp': ['#2c6074', '#3f8590', '#5aa9a6', '#84cabf', '#b0e6d8'], 'pat': 'plain', 'noise': 0.0},
    'ac': {'ramp': ['#6b4f22', '#a07a30', '#d4ac52'], 'pat': 'plain', 'noise': 0.0},
    'hl': {'ramp': ['#080a14', '#141829'], 'pat': 'plain', 'noise': 0.0},
    'gl': {'ramp': ['#6fe0d0', '#b4f8ee', '#ffffff'], 'pat': 'plain', 'noise': 0.0, 'glow': True},
}


def B(name, bone, a, b, rot=None, pivot=None):
    return Box(name, bone, a, b, name[:2], rot=rot, pivot=pivot)


def tbox(name, bone, p, w, d, h, ax=0.0, az=0.0):
    """底の中心 p から上へ伸びる箱。ax = +X 側へ倒す角、az = +Z 側へ倒す角（度）。戻り値 (箱, 先の点)"""
    r = [round(-az, 3), 0, round(ax, 3)] if (abs(ax) > .01 or abs(az) > .01) else None
    bx = B(name, bone, [p[0] - w / 2, p[1], p[2] - d / 2], [p[0] + w / 2, p[1] + h, p[2] + d / 2], rot=r, pivot=list(p) if r else None)
    rx, rz = math.radians(-az), math.radians(ax)
    # 上向き (0,1,0) を rx → rz の順に回した先（geo は +rz で上端が +X）
    vx, vy, vz = math.sin(rz) * math.cos(rx), math.cos(rz) * math.cos(rx), math.sin(rx)
    return bx, (p[0] + vx * h, p[1] + vy * h, p[2] + vz * h)


def crystal(name, bone, p, L, w, ax=0.0, az=0.0, mat='cl', bend=(0, 0), tipmat=None, down=False):
    """3 節の先細りの晶（太い根 → 中 → 細い先）。節ごとに bend の分だけ外へ反る。down = 根が p で先が下（傾きなし）"""
    out = []
    q = p
    if down:
        for j, (f, k) in enumerate(((0.42, 1.0), (0.36, 0.68), (0.22, 0.36))):
            h = L * f
            q = (q[0], q[1] - h, q[2])
            out.append(B(f'{mat if j < 2 else (tipmat or mat)}_{name}{j}', bone, [q[0] - max(w * k, .9) / 2, q[1], q[2] - max(w * k, .9) / 2], [q[0] + max(w * k, .9) / 2, q[1] + h, q[2] + max(w * k, .9) / 2]))
        return out
    for j, (f, k) in enumerate(((0.42, 1.0), (0.36, 0.68), (0.22, 0.36))):
        bx, q = tbox(f'{mat if j < 2 else (tipmat or mat)}_{name}{j}', bone, q, max(w * k, 0.9), max(w * k, 0.9), L * f,
                     ax + bend[0] * j, az + bend[1] * j)
        out.append(bx)
    return out


def layout():
    b = []
    # ===== 法衣（body）: 4 段の塩の裾が上へ細る
    for k, (y0, y1, w, d) in enumerate(((0, 6.4, 16, 11.5), (6, 12.4, 14.4, 10.5), (12, 18.4, 12.8, 9.6), (18, 25.5, 11.2, 8.8))):
        b.append(B(f'sl_robe{k}', 'body', [-w / 2, y0, -d / 2 + 0.4], [w / 2, y1, d / 2 + 0.4]))
        b.append(B(f'gy_hem{k}', 'body', [-w / 2 - 0.5, y0, -d / 2 - 0.1], [w / 2 + 0.5, y0 + 1.4, d / 2 + 0.9]))
    b.append(B('ac_sash', 'body', [-5.8, 23.2, -4.8], [5.8, 24.6, 5.2]))
    # 前の帯（robe_f）・背の板（robe_b）
    b += [B('gy_panelF', 'robe_f', [-2.0, 1.4, -6.0], [2.0, 23.0, -5.2]),
          B('ac_hemF', 'robe_f', [-2.6, 1.0, -6.3], [2.6, 2.4, -5.0]),
          B('gl_panelGem', 'robe_f', [-0.7, 12.0, -6.5], [0.7, 15.0, -6.0]),
          B('gy_plateB', 'robe_b', [-3.0, 2.0, 5.6], [3.0, 22.0, 6.2])]
    for i, (x, y, a) in enumerate(((-5.6, 6.4, 10), (5.4, 8.8, -12))):
        b += crystal(f'hemCry{i}', 'robe_f', (x, y, -5.8), 7.0, 2.6, ax=a, az=-26, bend=(a * .3, -6))
    for i, (x, y, a) in enumerate(((-3.6, 10.0, -8), (0.6, 16.0, 4), (4.0, 8.0, 14))):
        b += crystal(f'backCry{i}', 'robe_b', (x, y, 6.2), 10.0 - i, 3.0, ax=a, az=24 + i * 6, bend=(a * .25, 6))
    # ===== 胸（chest）: 胴 + 肩の板 + 肩の晶 + 宝石の核
    b += [B('sl_torso', 'chest', [-6.0, 25.0, -4.0], [6.0, 37.6, 4.6]),
          B('ac_band', 'chest', [-6.4, 30.2, -4.4], [6.4, 31.6, 5.0]),
          B('gy_breast', 'chest', [-4.4, 32.0, -4.6], [4.4, 37.2, -3.9]),
          B('gl_heart', 'chest', [-1.6, 33.0, -5.4], [1.6, 36.2, -4.5], rot=[0, 0, 45], pivot=[0, 34.6, -5.0]),
          B('gy_slab', 'chest', [-10.0, 36.6, -4.4], [10.0, 39.0, 5.0]),
          B('sl_collar', 'chest', [-4.8, 38.8, -3.8], [4.8, 41.2, 4.2])]
    for s, nm in ((-1, 'L'), (1, 'R')):
        b.append(B(f'sl_pad{nm}', 'chest', [s * 11.0 - 3.6, 36.4, -4.2], [s * 11.0 + 3.6, 39.6, 4.8], rot=[0, 0, -s * 22], pivot=[s * 11.0, 38.0, 0.3]))
        for i, (x, y, z, L, w, ax, az) in enumerate(((10.0, 39.4, 0.0, 14.0, 4.0, 18, 0), (13.4, 38.6, 2.6, 8.0, 3.0, 42, 16))):
            b += crystal(f'shCry{nm}{i}', 'chest', (s * x, y, z), L, w, ax=s * ax, az=az, bend=(s * 6, 0))
    # ===== 頭（head）: 首 + 塩の面（不揃いの目・割れ目・口なし）+ 耳の晶
    b += [B('sl_neck', 'head', [-2.4, 40.4, -1.8], [2.4, 43.0, 2.8]),
          B('sl_face', 'head', [-4.0, 42.0, -4.0], [4.0, 51.0, 4.0]),
          B('gy_brow', 'head', [-4.4, 48.4, -4.4], [4.4, 49.8, -3.2]),
          B('gl_eyeL', 'head', [0.8, 43.2, -4.4], [2.8, 48.4, -4.0], rot=[0, 0, -9], pivot=[1.8, 45.8, -4.2]),
          B('gl_eyeR', 'head', [-3.4, 45.4, -4.4], [-2.0, 46.8, -4.0]),
          B('hl_crack', 'head', [-0.5, 42.2, -4.3], [0.1, 45.4, -4.0], rot=[0, 0, 8], pivot=[-0.2, 43.8, -4.2])]
    b += crystal('earL', 'head', (-4.0, 46.4, 0.6), 5.0, 2.0, ax=-70, az=-12)
    b += crystal('earR', 'head', (4.0, 47.4, 0.6), 8.0, 2.2, ax=64, az=-14, bend=(8, 0))
    # ===== 冠（crown）: 浮く晶。中心の光る大晶 + 周りに 6 本（長短を交互に、外へ開く）
    cx, cz = CROWN
    b += crystal('core', 'crown', (cx, 57.0, cz), 19.0, 3.8, mat='gl')
    for i in range(6):
        a = 2 * math.pi * i / 6 + 0.26
        ca, sa = math.sin(a), -math.cos(a)  # 外向き (x, z)
        L = (14.0, 8.5)[i % 2]
        tilt = 9 + (i % 2) * 5
        b += crystal(f'ring{i}', 'crown', (cx + ca * 8.6, 55.4 + (i % 2) * 1.8, cz + sa * 8.6), L, 3.0, ax=ca * tilt, az=sa * tilt, bend=(ca * 4, sa * 4))
    # ===== 浮く晶の手（arm: 手首の輪と欠片 / fore: 掌と爪）
    for s, nm, arm, fore in ((-1, 'L', 'arm_l', 'fore_l'), (1, 'R', 'arm_r', 'fore_r')):
        x0 = s * 21.0
        b += [B(f'ac_wrist{nm}', arm, [x0 - 3.4, 33.6, -3.4], [x0 + 3.4, 35.2, 3.4])]
        b += crystal(f'wristCry{nm}a', arm, (x0 - 1.6, 35.2, 0.0), 6.0, 2.2, ax=-8)
        b += crystal(f'wristCry{nm}b', arm, (x0 + 1.8, 35.2, 0.4), 4.0, 1.8, ax=10)
        b += [B(f'sl_palm{nm}', fore, [x0 - 3.2, 28.0, -2.8], [x0 + 3.2, 33.6, 2.8]),
              B(f'gy_knuckle{nm}', fore, [x0 - 3.6, 27.2, -3.2], [x0 + 3.6, 28.4, 3.2]),
              B(f'gl_palmGem{nm}', fore, [x0 - 0.9, 29.6, -3.4], [x0 + 0.9, 32.0, -2.7], rot=[0, 0, 45], pivot=[x0, 30.8, -3.0])]
        for i, (dx, L) in enumerate(((-2.2, 8.0), (-0.7, 10.5), (0.8, 9.5), (2.3, 7.0))):
            b += crystal(f'claw{nm}{i}', fore, (x0 + dx, 28.4, -0.8), L, 1.9, down=True)
    return b
