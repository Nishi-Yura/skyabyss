# -*- coding: utf-8 -*-
"""塩の王 シルエット 3 案（STYLE.md 手順 2）。kb_sil の描画を借りる。
  python -I tools/models/mob/ks_sil.py <出力.png>
箱は中心 (x,y,z)・大きさ (w,h,d)・回し (rx,ry,rz)。前は -Z。
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import kb_sil as K  # noqa: E402
from PIL import Image, ImageDraw, ImageFont  # noqa: E402


def cryst(x, y, z, h, w, rz=0, rx=0):
    """立つ晶 1 本（細長い箱、底が (x,y,z)）"""
    return (x, y + h / 2, z, w, h, w, rx, 0, rz)


def robe(y0, y1, w0, w1, d0, d1, n=5):
    return K.robe(y0, y1, w0, w1, d0, d1, n)


# ---- 案 A 晶冠の王: 白い法衣の一塊 + 頭上に回る六本の晶の冠（浮遊 1）+ 浮く晶の手 2 つ（浮遊 2）
A_body = (robe(0, 24, 15, 10, 10, 7) + [(0, 30, 0, 13, 14, 8), (0, 37.5, 0, 22, 3, 9), (0, 41, -1, 8, 8, 8)]
          + [(-12, 36, 0, 5, 6, 8, 0, 0, 14), (12, 36, 0, 5, 6, 8, 0, 0, -14)])
A_f1 = []
for i in range(6):
    a = 2 * math.pi * i / 6
    A_f1.append(cryst(math.sin(a) * 7, 51 + (i % 2) * 2, -math.cos(a) * 7, 14 - (i % 2) * 3, 3.2, -math.degrees(math.sin(a)) * 0.35, 0))
A_f1.append(cryst(0, 48, 0, 20, 4.2))
A_f2 = []
for s in (-1, 1):
    A_f2 += [(s * 22, 28, -3, 6, 7, 5), cryst(s * 20, 17, -3, 11, 2, s * 12), cryst(s * 22.5, 16, -3, 12, 2), cryst(s * 25, 17, -3, 11, 2, -s * 12)]
A_core = [(0, 33, -4.2, 3, 5, 1)]

# ---- 案 B 塩柱の王: 割れた巨大な塩の柱の本体（顔が柱の裂け目）+ 背後に晶塊の扇（浮遊 1）+ 浮く晶の鎖（浮遊 2）
B_body = [(0, 14, 0, 16, 28, 10), (0, 34, 0, 20, 14, 11, 0, 0, 0), (0, 44, -1, 9, 9, 8),
          (-9, 38, 0, 8, 7, 9, 0, 0, 20), (9, 38, 0, 8, 7, 9, 0, 0, -20)]
B_f1 = []
for i in range(7):
    a = -66 + i * 22
    B_f1.append(cryst(math.sin(math.radians(a)) * 9, 36 + math.cos(math.radians(a)) * 8, 8, 20 - abs(i - 3) * 2.5, 3.0, -a))
B_f2 = []
for s in (-1, 1):
    for i in range(4):
        B_f2.append((s * (17 + i * 1.5), 36 - i * 6.5, -2 - i * 0.8, 3.2, 3.2, 3.2, 20 * i, 30 * i, 0))
B_core = [(0, 36, -5.6, 3.4, 6, 1)]

# ---- 案 C 晶洞の王: 低く座した広い晶洞（geode）の本体 + 上に浮く六角の晶の環（浮遊 1）+ 周りを回る欠片（浮遊 2）
C_body = (robe(0, 18, 24, 18, 16, 12) + [(0, 24, 0, 22, 10, 12), (0, 31, 0, 28, 6, 12), (0, 37, -1, 9, 9, 8)]
          + [(-15, 33, 0, 7, 8, 10, 0, 0, 24), (15, 33, 0, 7, 8, 10, 0, 0, -24)]
          + [cryst(-17, 36, 0, 12, 4, 20), cryst(17, 36, 0, 12, 4, -20), cryst(-12, 38, 2, 10, 3.4, 12), cryst(12, 38, 2, 10, 3.4, -12)])
C_f1 = []
for i in range(6):
    a = 2 * math.pi * i / 6
    C_f1.append((math.sin(a) * 11, 56, -math.cos(a) * 11, 3.4, 3.4, 8, 0, -math.degrees(a) + 90, 0))
C_f2 = []
for i in range(5):
    a = 2 * math.pi * i / 5 + 0.4
    C_f2.append(cryst(math.sin(a) * 20, 18 + i * 6, -math.cos(a) * 20, 6, 2.6, 0, 0))
C_core = [(0, 34, -6.6, 3.4, 4, 1)]

OPTS = [('A 晶冠の王', A_body, A_f1, A_f2, A_core), ('B 塩柱の王', B_body, B_f1, B_f2, B_core), ('C 晶洞の王', C_body, C_f1, C_f2, C_core)]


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
