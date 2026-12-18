# -*- coding: utf-8 -*-
"""光の群れ（light_swarm）の箱の模型（12/02、手順 1 のラフ。組 moon02）。
  python -I tools/models/mob/light_swarm_final.py <出力フォルダ>
満月の野の敵。欠けた光の結晶が群れて一つの体になったもの。宙に浮き、満ちでは線の予告のあと突っ込み、引きでは散って漂う（doc 46 の 4.5）。
形: 前を向く銀の欠けた輪（三日月。右上が欠ける）の中に浮く星の目・まわりを 3 重の石英の結晶が囲む彗星の形
（前の輪は短く外へ、中の輪は後ろへ流れ、尾の輪は長い結晶の束。尾ほど長い）。輪の骨は Z の軸で回るので、結晶は軸のまわりに置く。
色: 結晶は白い石英（影は淡い藤色、明るい縁）/ 輪は銀 / 星の目は淡い金。
光る所: 輪の中の星の目だけ。
前は -Z、左は -X、1 単位 = 2 画素。骨は今の geo のまま。
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box as L, build, seg  # noqa: E402
from ash_kit import draw, check, rod_z, ramp  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/light_swarm_lowpoly.geo.json'

MATS = {
    'qz': {'ramp': ['#4a3e66', '#6a5c8a', '#8c80aa', '#ada4c6', '#c8c2dc', '#dcd8ec', '#ecebf6', '#fbfbff'], 'pat': 'crystal', 'noise': 0.2},
    'sv': {'ramp': ramp('#4a5066', '#eef1f8'), 'pat': 'metal', 'noise': 0.15},
    'st': {'ramp': ramp('#c89a38', '#fff8d0'), 'noise': 0.1, 'glow': True},
}
P = {'v': '#aab2c8', 'V': '#eef1f8', 'd': '#2c3044', 'y': '#e0b84a', 'Y': '#fffbe6'}
CY = 21.0


def pt(r, deg, z):
    a = math.radians(deg)
    return [r * math.cos(a), CY + r * math.sin(a), z]


def crystal(name, bone, a, b, s, frac=0.68):
    """a から b へ伸びる結晶: 太い胴と細い先の 2 段（断面は正方形なので斜めでも転がらない）"""
    m = [a[i] + (b[i] - a[i]) * frac for i in range(3)]
    return [seg(name, bone, a, m, s, s, 'qz'), seg(name + 't', bone, [a[i] + (b[i] - a[i]) * (frac - 0.06) for i in range(3)], b, s * 0.55, s * 0.55, 'qz')]


def core():
    b = []
    # 三日月: 12 の弦のうち右上の 3 つを抜き、左下ほど太く
    n, r = 12, 5.2
    for i in range(n):
        if i in (0, 1, 2):
            continue
        mid = 360 * (i + 0.5) / n
        t = 1.0 + 1.8 * (1 + math.cos(math.radians(mid - 225))) / 2
        a0, a1 = 360 * i / n - 5, 360 * (i + 1) / n + 5
        rr = r - t / 2 + 0.6
        p0, p1 = pt(rr, a0, -1.0), pt(rr, a1, -1.0)
        sgm = rod_z(f'ring{i}', 'core', p0, p1, 2.2, t, 'sv')
        for f in ('north', 'south'):
            draw(sgm, f, lambda x, y, w, h: 'V' if y == 0 else '.', P)
        b.append(sgm)
    # 星の目（三日月の内に浮く十字）
    b.append(L('star_v', 'core', [-0.7, CY - 2.2, -1.6], [0.7, CY + 2.2, -0.4], 'st'))
    b.append(L('star_h', 'core', [-2.2, CY - 0.7, -1.6], [2.2, CY + 0.7, -0.4], 'st'))
    b.append(L('star_z', 'core', [-0.7, CY - 0.7, -2.6], [0.7, CY + 0.7, 0.6], 'st'))
    return b


def rings():
    b = []
    # 前の輪: 短い結晶 5 本が一周に均等に、三日月の外の縁から外へ、少し後ろへ
    for i in range(5):
        ang = 72 * i + 18
        b += crystal(f'f{i}', 'ring_f', pt(5.9, ang, -1.0), pt(8.0 + (i % 2), ang + 6, 1.4), 1.5)
    # 中の輪: 5 本が後ろへ流れる
    for i in range(5):
        ang = 72 * i + 30
        b += crystal(f'm{i}', 'ring_m', pt(3.2, ang, 1.0), pt(6.2 + (i % 2) * 0.8, ang - 12, 8.0 + (i % 3)), 1.8)
    # 尾の輪: 長い結晶の束（尾ほど長い）。真ん中の芯と、まわりの 5 本
    b += crystal('t_core', 'ring_t', [0, CY, 1.0], [0, CY, 17.0], 2.4, 0.75)
    for i in range(5):
        ang = 72 * i + 66
        ln = (14.0, 10.5, 12.5, 9.5, 11.5)[i]
        b += crystal(f't{i}', 'ring_t', pt(1.4, ang, 3.0), pt(3.6, ang + 14, 3.0 + ln), 1.6)
    return b


def model():
    return core() + rings()


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    bx = model()
    check(bx, MATS)
    r = build(bx, MATS, BONES, out / 'light_swarm_F.geo.json', out / 'light_swarm_F.png', 2,
              'geometry.light_swarm_lowpoly', glow_png=out / 'light_swarm_glow.png')
    print(r)
