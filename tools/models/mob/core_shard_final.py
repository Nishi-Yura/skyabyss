# -*- coding: utf-8 -*-
"""月の欠片の盾（core_shard）の箱の模型（12/02、手順 1 のラフ。組 other02）。
  python -I tools/models/mob/core_shard_final.py <出力フォルダ>
六章の主「月の核」のまわりを回る盾（doc 46 の 4.7.1。mob/CoreShard、向きは核を向く）。前（-Z）が核を向く内の面。骨は shard 1 本のまま。
形: 前から見て一目で三日月と分かる、立った「C」の岩（膨らみは -X、角は +X へ反る）。帯は真ん中が太く角へ細る。
外（+Z、人の見る側）は月の砂の岩肌に玄武岩の瘤とクレーターの輪。内（-Z、核の側）は一回り小さな銀の鏡の板。
角の先から欠けた小石が 3 つずつ離れて浮く（欠片らしさ）。
色: 月の砂の灰 / 玄武岩の青黒 / 銀の鏡 / 光る所は鏡に刻んだ星の点と線（淡い金。核の側だけ光る）。
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, build  # noqa: E402
from ash_kit import draw, check, rod_z  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/core_shard_lowpoly.geo.json'

MATS = {
    'rk': {'ramp': ['#3c3b3e', '#4d4c4f', '#605e60', '#747173', '#888587', '#9c999a', '#afacab', '#c1bebb'], 'pat': 'plain', 'noise': 0.6, 'grad': 1.0,
           'dirb': {'north': 4.2, 'south': 4.0, 'east': 3.8, 'west': 3.8, 'up': 4.8, 'down': 3.4}},
    'bs': {'ramp': ['#14161c', '#1b1e26', '#222630', '#2a2f3b', '#333946', '#3d4452', '#48505f', '#545d6c'], 'pat': 'stone', 'noise': 0.6},
    'sv': {'ramp': ['#5d6773', '#717c89', '#86919e', '#9ba6b2', '#b0bac5', '#c4cdd6', '#d7dee5', '#e9eef2'], 'pat': 'metal', 'noise': 0.3,
           'dirb': {'north': 5.2, 'south': 4.0, 'east': 4.4, 'west': 4.4, 'up': 5.4, 'down': 3.0}},
    'gl': {'ramp': ['#f3d98a', '#f7e3a0', '#fbecb8', '#fff4d0'] + ['#fffbe8'] * 4, 'pat': 'plain', 'noise': 0, 'glow': True},
}
P = {'k': '#2a2f3b', 'K': '#1b1e26', 'g': '#f7e3a0', 'G': '#fffbe8', 'd': '#4d4c4f', 'D': '#605e60', 'B': '#c1bebb', 'v': '#717c89'}
GLOW = 'gG'

# 三日月の中心線: 楕円の弧（中心 (10, 24)、横 15・縦 19）。角度 112°〜248°
CX, CY, RX, RY = 10.0, 24.0, 15.0, 19.0
N = 8


def pt(t):
    a = math.radians(112 + t * 136)
    return (CX + RX * math.cos(a), CY + RY * math.sin(a))


def band(t):
    """帯の太さ（真ん中 8、角 2）"""
    return 2.0 + 7.6 * math.sin(math.pi * t)


def stars_fn(i):
    """鏡の板の北の面: 真ん中を通る刻みの線（暗い）と星の点（光る）"""
    def fn(x, y, w, h):
        cy = h // 2
        if h < 5:
            return '.'
        sx = (x + i * 5) % 11
        if sx == 5 and abs(y - cy) <= 2:
            return 'G' if abs(y - cy) <= 1 else 'g'
        if sx in (3, 4, 6, 7) and y == cy:
            return 'G' if sx in (4, 6) else 'g'
        if y == cy and x % 2 == 0:
            return 'v'
        return '.'
    return fn


def crater_fn(i):
    """外の岩肌（南の面）: 暗いクレーターの輪（明るい縁）。帯の真ん中に 1 つずつ"""
    def fn(x, y, w, h):
        if h < 8:
            return '.'
        cx, cy = w // 2 + (i % 3 - 1) * 2, h // 2
        r = 2.6 if i % 2 else 1.8
        d = math.hypot(x - cx + 0.5, y - cy + 0.5)
        if d < r - 0.9:
            return 'd'
        if d < r + 0.3:
            return 'K' if y >= cy else 'B'
        return '.'
    return fn


def model():
    b = []
    for i in range(N):
        t0, t1 = i / N, (i + 1) / N
        p0, p1 = pt(t0), pt(t1)
        # 端を少し伸ばして節の継ぎ目をふさぐ
        dx, dy = p1[0] - p0[0], p1[1] - p0[1]
        ln = math.hypot(dx, dy)
        ex, ey = dx / ln * 0.7, dy / ln * 0.7
        a = (p0[0] - ex, p0[1] - ey)
        c = (p1[0] + ex, p1[1] + ey)
        th = band((t0 + t1) / 2)
        dep = 3.2 + 3.0 * math.sin(math.pi * (t0 + t1) / 2)
        zc = -1.4 + dep / 2
        rk = rod_z(f'rock{i}', 'shard', (a[0], a[1], zc), (c[0], c[1], zc), dep, th, 'rk')
        draw(rk, 'south', crater_fn(i), P)
        b.append(rk)
        mv = rod_z(f'mirror{i}', 'shard', (a[0], a[1], -1.75), (c[0], c[1], -1.75), 1.2, max(0.8, th - 1.8), 'sv')
        draw(mv, 'north', stars_fn(i), P, GLOW)
        b.append(mv)
    # 外の面の玄武岩の板（帯の太い所に 5 枚。平たく、Z だけ少し回す。外の面の高さへ沈める）
    for k, (t, sw, sh, r) in enumerate([(0.28, 3.0, 2.2, 20), (0.42, 4.2, 3.0, -12), (0.55, 3.2, 2.6, 8), (0.66, 2.6, 2.0, -25), (0.76, 2.2, 1.6, 15)]):
        x, y = pt(t)
        x -= 0.8 if k % 2 else -0.6
        zf = -1.4 + 3.2 + 3.0 * math.sin(math.pi * t) - 0.3
        b.append(Box(f'knob{k}', 'shard', [x - sw / 2, y - sh / 2, zf], [x + sw / 2, y + sh / 2, zf + 1.0], 'bs', rot=[0, 0, r], pivot=[x, y, zf]))
    # 角の先から欠けて浮く小石（上下の角に 3 つずつ。だんだん小さく、離れていく）
    for side, (t, sgn) in enumerate([(0.0, 1), (1.0, -1)]):
        x, y = pt(t)
        for k, (ox, oy, s, r) in enumerate([(1.6, 2.4, 2.0, 18), (3.2, 4.8, 1.4, -24), (4.6, 7.0, 0.9, 35)]):
            px, py = x + ox, y + oy * sgn
            b.append(Box(f'chip{side}{k}', 'shard', [px - s / 2, py - s / 2, 0.4 - s / 2], [px + s / 2, py + s / 2, 0.4 + s / 2], 'rk',
                         rot=[r * 0.6, r, r * 0.4], pivot=[px, py, 0.3]))
    return b


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    m = model()
    check(m, MATS)
    r = build(m, MATS, BONES, out / 'core_shard_F.geo.json', out / 'core_shard_F.png', 2,
              'geometry.core_shard_lowpoly', glow_png=out / 'core_shard_glow.png')
    print(r)
