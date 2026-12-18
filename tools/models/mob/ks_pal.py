# -*- coding: utf-8 -*-
"""塩の王 案 A の配色 3 案（STYLE.md 手順 3）。昼と夜（発光以外を暗く）で並べる。python -I ks_pal.py <出力.png>"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import kb_sil as K
import ks_sil as S
from PIL import Image, ImageDraw, ImageFont

# (名前, 法衣, 法衣の影, 縁(灰), 晶, 晶の影, 差し色, 光)
PAL = [
 ('1 白塩と青緑の晶（今の系統。影は青紫へ）', '#dfe3ee', '#8f93b5', '#4a5270', '#8fd4c6', '#3f7f93', '#c9a24a', '#c8fff4'),
 ('2 岩塩の灰紫と琥珀（暗い本体＋熱い橙）', '#8d8aa3', '#4c4668', '#2a2740', '#d9a35a', '#8a4a3a', '#e8742c', '#ffe9b0'),
 ('3 薔薇塩の桃と藍（暖かい白＋冷たい晶）', '#f0dcd8', '#a98aa0', '#5a4a6a', '#7f9be0', '#3c4a9a', '#d8607a', '#d8f0ff'),
]

def night(c, k=0.38):
    c = c.lstrip('#'); r, g, b = (int(c[i:i+2], 16) for i in (0, 2, 4))
    return '#%02x%02x%02x' % (int(r*k*.9), int(g*k*.95), int(b*k*1.2 if b*k*1.2 < 255 else 255))

def draw(d, px, py, p, nt):
    f = (lambda c: night(c)) if nt else (lambda c: c)
    robe, rsh, rim, cry, csh, acc, glow = p[1:]
    def poly(b, fill, ol):
        pts = [(px + x * K.S, py - y * K.S) for (x, y, z) in K.corners(b)]
        h = K.hull(pts)
        d.polygon(h, fill=fill, outline=ol)
    for b in S.A_f2: poly(b, f(cry), f(csh))
    for b in S.A_f1: poly(b, f(cry), f(csh))
    for i, b in enumerate(S.A_body):
        poly(b, f(rim) if b[3] >= 20 and b[4] <= 4 else f(robe), f(rsh))
    # 影: 右下に細い影の帯
    for b in S.A_body[:5]:
        x, y, z, w, h = b[:5]
        d.rectangle([px + (x + w / 2 - 2) * K.S, py - (y + h / 2) * K.S, px + (x + w / 2) * K.S, py - (y - h / 2) * K.S], fill=f(rsh))
    # 頭の目と核（光る）、袖の縁に差し色
    d.rectangle([px - 4 * K.S, py - 41.5 * K.S, px - 1.2 * K.S, py - 40.3 * K.S], fill=glow)
    d.rectangle([px + 1.2 * K.S, py - 41.5 * K.S, px + 4 * K.S, py - 40.3 * K.S], fill=glow)
    d.rectangle([px - 1.5 * K.S, py - 35.5 * K.S, px + 1.5 * K.S, py - 30.5 * K.S], fill=glow)
    d.rectangle([px - 11 * K.S, py - 37 * K.S, px + 11 * K.S, py - 36 * K.S], fill=f(acc))
    for b in S.A_f1[-1:]: poly(b, glow, f(csh))

def main(out):
    W = 660
    im = Image.new('RGB', (W, 3 * 340 + 20), '#888')
    d = ImageDraw.Draw(im)
    fo = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 16)
    for r, p in enumerate(PAL):
        y0 = 20 + r * 340
        d.rectangle([0, y0, 330, y0 + 335], fill='#9fc3e8'); d.rectangle([330, y0, 660, y0 + 335], fill='#0b0e18')
        d.text((6, y0 + 2), p[0], font=fo, fill='#111' if False else '#fff')
        for nt in (0, 1):
            draw(d, 165 + nt * 330, y0 + 330, p, nt)
            K.view([(K.PLAYER, '#3c6fa8' if not nt else '#1c2c44')], 'front', nt * 330 + 30, y0 + 330, im)
    im.save(out)
K.S = 4.4
main(sys.argv[1])
