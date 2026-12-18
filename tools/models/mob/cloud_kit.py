# -*- coding: utf-8 -*-
"""終章（雲海）の主（pilgrim_hand・pilgrim_moon・pilgrim_plume・rewinder）の設計ファイルが共に使う小さな道具（12/02、手順 1 の組 moon04）。
色は doc 50 の 4.2「終章の主たちの見せ方」: 灰白の雲の体（暗い所は深い灰青、明るい所は雲の白）、光る所は白い光。
差し色は控えめな淡い金（明るさで読めるように明るめ）と、縫い目・割れ目の暗い紫黒。
mobkit にない分: 円の輪（Z で回る骨の中心に置く）・歯車・鎖の環。"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box  # noqa: E402
from ash_kit import ramp  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]


def bones(name):
    return ROOT / f'src/main/resources/assets/skyabyss/geo/entity/{name}_lowpoly.geo.json'


MATS = {
    # 雲の体（白）: 段の上半分が雲の白
    'cw': {'ramp': ramp('#8a8ea0', '#f6f6fb'), 'pat': 'plain', 'noise': 0.35, 'grad': 0.7},
    # 灰の雲（戻し手の体）
    'cg': {'ramp': ramp('#3c3f50', '#c4c8d4'), 'pat': 'plain', 'noise': 0.4},
    # 深い灰青（革・陰の部品）
    'cd': {'ramp': ramp('#1c1a28', '#6a6e80'), 'pat': 'leather', 'noise': 0.4},
    # 縫い目・割れ目の奥の紫黒
    'sk': {'ramp': ramp('#0c0612', '#3a2c44'), 'pat': 'plain', 'noise': 0.2},
    # 淡い金
    'au': {'ramp': ramp('#6a5228', '#f6e6b0'), 'pat': 'metal', 'noise': 0.3},
    # 白い光
    'gw': {'ramp': ramp('#b8c8ee', '#ffffff'), 'pat': 'plain', 'noise': 0.2, 'glow': True},
    # 鉄（灰青の暗い金属）
    'fe': {'ramp': ramp('#22242e', '#9aa0b2'), 'pat': 'metal', 'noise': 0.3},
    'clear': {'ramp': ['#000000'] * 8, 'pat': 'clear'},
}

# 絵の色（字 -> 色）
P = {
    'k': '#0c0612', 'K': '#2a1f34',            # 縫い目・割れ目
    'd': '#4b4e5e', 'D': '#6a6e80',            # 深い灰青
    'g': '#a2a6b5', 'G': '#c6c9d4',            # 灰の雲
    'w': '#e6e6ee', 'W': '#f6f6fb',            # 雲の白
    'a': '#a08040', 'A': '#e8d090', 'Y': '#fff2c8',  # 金
    'l': '#e8f0ff', 'L': '#ffffff',            # 光
    'f': '#3a3e4c', 'F': '#7a8094',            # 鉄
}


def arc_seg(name, bone, c, r0, r1, ang, width, z0, z1, mat, **kw):
    """中心 c（骨の Z 回りの支点）の円の輪の一片。ang 度の向き（0 = 真上、+ で -X 側へ回る）に、半径 r0〜r1、幅 width"""
    cx, cy = c[0], c[1]
    b = Box(name, bone, [cx - width / 2, cy + r0, z0], [cx + width / 2, cy + r1, z1], mat,
            rot=[0, 0, round(ang, 3)], pivot=[cx, cy, (z0 + z1) / 2], **kw)
    return b


def ring(prefix, bone, c, r0, r1, z0, z1, mat, n=16, skip=(), **kw):
    """n 片の輪。skip の番号は抜く（割れた輪）。片の幅は外周の弦の長さより少し広く（継ぎ目を閉じる）"""
    out = []
    w = 2 * r1 * math.tan(math.pi / n) * 1.04
    for i in range(n):
        if i in skip:
            continue
        out.append(arc_seg(f'{prefix}{i}', bone, c, r0, r1, 360.0 * i / n, w, z0, z1, mat, **kw))
    return out


def gear(prefix, bone, c, r, z0, z1, mat, teeth=8, hub_mat=None):
    """歯車: 八角に近い 2 枚の正方形の重ね（45 度）+ 歯 + 真ん中の軸"""
    cx, cy = c[0], c[1]
    s = r * 0.78
    out = [Box(f'{prefix}_a', bone, [cx - s, cy - s, z0], [cx + s, cy + s, z1], mat),
           Box(f'{prefix}_b', bone, [cx - s, cy - s, z0 + 0.1], [cx + s, cy + s, z1 - 0.1], mat, rot=[0, 0, 45], pivot=[cx, cy, (z0 + z1) / 2])]
    tw = max(1.0, r * 0.42)
    for i in range(teeth):
        a = 360.0 * i / teeth + 22.5
        out.append(arc_seg(f'{prefix}_t{i}', bone, c, r * 0.8, r + 0.9, a, tw, z0 + 0.15, z1 - 0.15, mat))
    hm = hub_mat or mat
    out.append(Box(f'{prefix}_hub', bone, [cx - 0.9, cy - 0.9, z0 - 0.4], [cx + 0.9, cy + 0.9, z1 + 0.4], hm))
    return out


def chain(prefix, bone, a, b, link=2.4, thick=0.7, mat='fe'):
    """a から b へまっすぐ下がる鎖の環（縦の環と、90 度回した環を交互に）。X と Z の角度は rod_x / seg で付けず、短い箱の並びで近づける"""
    out = []
    dx, dy, dz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
    ln = math.sqrt(dx * dx + dy * dy + dz * dz)
    n = max(1, int(ln / (link * 0.8)))
    for i in range(n):
        t = (i + 0.5) / n
        p = [a[0] + dx * t, a[1] + dy * t, a[2] + dz * t]
        h = link
        if i % 2 == 0:
            out.append(Box(f'{prefix}{i}', bone, [p[0] - link * 0.45, p[1] - h / 2, p[2] - thick / 2],
                           [p[0] + link * 0.45, p[1] + h / 2, p[2] + thick / 2], mat))
        else:
            out.append(Box(f'{prefix}{i}', bone, [p[0] - thick / 2, p[1] - h / 2, p[2] - link * 0.45],
                           [p[0] + thick / 2, p[1] + h / 2, p[2] + link * 0.45], mat))
    return out
