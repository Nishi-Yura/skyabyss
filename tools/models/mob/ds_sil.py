# -*- coding: utf-8 -*-
"""影の王 シルエット 3 案（STYLE.md 手順 2）。kb_sil の描画を借りる。
  python -I tools/models/mob/ds_sil.py <出力.png>
箱は中心 (x,y,z)・大きさ (w,h,d)・回し (rx,ry,rz)。前は -Z。
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import kb_sil as K  # noqa: E402
from PIL import Image, ImageDraw, ImageFont  # noqa: E402


def blade(cx, cy, cz, ang, r0, r1, w0, w1=None, n=3, flip=0):
    """中心から ang（度、上が 0、右が +）へ伸びる先細りの刃（n 節）。z 固定の平面"""
    out = []
    a = math.radians(ang)
    dx, dy = math.sin(a), math.cos(a)
    for j in range(n):
        t0, t1 = j / n, (j + 1) / n
        L = (r1 - r0) / n
        m = r0 + (r1 - r0) * (t0 + t1) / 2
        w = w0 * (1 - 0.7 * (t0 + t1) / 2)
        out.append((cx + dx * m, cy + dy * m, cz, w, L + .4, 1.4, 0, 0, -ang))
    return out


# ---- 案 A 刃光の王: 背の高い黒い法衣 + 深い頭巾と後ろへ垂れる尖り / 浮遊 1 = 頭の後ろの黒い刃の後光 / 浮遊 2 = 浮く青白い手 2 つ
A_body = (K.robe(0, 26, 18, 10, 13, 8, 6) + [(0, 31, 0, 13, 12, 8), (0, 37.5, 0, 22, 3, 9), (0, 43, -1, 11, 11, 11)]
          + [(0, 49, 4, 4, 5, 9, -25, 0, 0), (0, 46, 11, 3, 4, 8, -45, 0, 0), (0, 40, 15, 2, 4, 5, -70, 0, 0)])
A_f1 = []
for i in range(10):
    ang = i * 36 + 18
    A_f1 += blade(0, 46, 9, ang, 9, 17 + (i % 2) * 6, 2.4)
A_f2 = []
for s in (-1, 1):
    A_f2 += [(s * 20, 26, -6, 5, 7, 4), (s * 20, 21, -6, 1.4, 7, 1.4, 0, 0, s * 6), (s * 21.6, 21, -6, 1.4, 8, 1.4), (s * 23.2, 21, -6, 1.4, 7, 1.4, 0, 0, -s * 6),
             (s * 17, 33, -3, 4, 10, 4, 0, 0, s * 20)]
A_core = [(0, 41, -6.2, 1.2, 6, 1)]

# ---- 案 B 這う影の王: 前へ屈んだ低い体 + 床へ広がる影の触手の裾（本体）/ 浮遊 1 = 背から反る大きな黒い刃 4 枚（蜘蛛の脚）/ 浮遊 2 = 床を掴む手
B_body = (K.robe(0, 14, 26, 18, 20, 14, 4) + [(0, 21, -2, 16, 12, 12, -18, 0, 0), (0, 29, -6, 20, 4, 10, -28, 0, 0), (0, 33, -10, 10, 10, 10, -10, 0, 0)]
          + [(0, 34, -14, 5, 5, 8, -20, 0, 0), (0, 36, -1, 3, 4, 14, -35, 0, 0)])
for i in range(7):
    ang = -75 + i * 25
    B_body.append((math.sin(math.radians(ang)) * 26, 1.5, -math.cos(math.radians(ang)) * 24 + 2, 3.4, 2.6, 12, 0, ang, 0))
B_f1 = []
for i, s in enumerate((-1, -1, 1, 1)):
    k = i % 2
    B_f1 += [(s * (8 + k * 5), 40 + k * 4, 8, 3, 14, 2, 0, 0, s * (-38 - k * 12)),
             (s * (18 + k * 9), 49 + k * 6, 8, 2.2, 12, 1.6, 0, 0, s * (-75 - k * 8)),
             (s * (27 + k * 11), 52 + k * 5, 8, 1.4, 10, 1.4, 0, 0, s * (-115 - k * 5))]
B_f2 = []
for s in (-1, 1):
    B_f2 += [(s * 17, 6, -20, 6, 4, 6)] + [(s * (17 + (j - 1.5) * 2.2), 5, -24, 1.4, 3, 6, 0, 0, 0) for j in range(4)]
B_core = [(0, 28, -12.4, 1.2, 6, 1)]

# ---- 案 C 裂け外套の王: 細く高い一枚の黒い外套（裾が長短の帯に裂ける）+ 頭巾 / 浮遊 1 = 背に立つ大きな銀の輪 + 内向きの刃 / 浮遊 2 = 外套の脇を回る刃片 5 つ
C_body = [(0, 22, 0, 13, 44, 8), (0, 8, -1, 18, 16, 9)]
for i, (x, L) in enumerate(((-8, 12), (-4, 5), (0, 9), (4, 3), (8, 11))):
    C_body.append((x, 3 - L / 2 + 5, 0.5, 4.2, L, 7))
C_body += [(0, 37, 0, 22, 4, 9), (0, 44, -1, 11, 11, 11), (0, 51, 3, 5, 6, 8, -20, 0, 0), (0, 51, 9, 3, 8, 3, -60, 0, 0)]
C_f1 = []
for i in range(14):
    a = math.radians(i * 360 / 14)
    C_f1.append((math.sin(a) * 15, 47 + math.cos(a) * 15, 8, 3.6, 2.6, 1.4, 0, 0, -math.degrees(a) + 90))
for i in range(6):
    C_f1 += blade(0, 47, 8, 30 + i * 60, 1.5, 10, 2.0, n=2)
C_f2 = []
for i in range(5):
    a = 2 * math.pi * i / 5
    C_f2.append((math.sin(a) * 18, 14 + i * 7, -math.cos(a) * 12, 2.2, 10, 1.4, 0, -math.degrees(a), 8 * (i % 2 * 2 - 1)))
C_core = [(0, 44, -6.4, 1.2, 6, 1)]

OPTS = [('A 刃光の王', A_body, A_f1, A_f2, A_core), ('B 這う影の王', B_body, B_f1, B_f2, B_core), ('C 裂け外套の王', C_body, C_f1, C_f2, C_core)]


def main(out):
    W, H = 3 * 330, 3 * 440 + 40
    im = Image.new('RGB', (W, H), '#e9e6df')
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 18)
    for r, (name, bo, f1, f2, core) in enumerate(OPTS):
        y0 = 40 + r * 440
        d.text((8, y0 - 34), name + '（黒＝本体 / 灰＝浮遊1 / 薄灰＝浮遊2 / 赤＝核。プレイヤー＝左下）', font=f, fill='#222')
        for c, v in enumerate(('front', 'side', 'back')):
            px, py = c * 330 + 175, y0 + 410
            K.view([(f2, '#9a9a9a'), (f1, '#5c5c5c'), (bo, '#111'), (core, '#d02a1c')], v, px, py, im)
            K.view([(K.PLAYER, '#3c6fa8')], v, c * 330 + 30, py, im)
    im.save(out)


if __name__ == '__main__':
    main(sys.argv[1])
