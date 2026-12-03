# -*- coding: utf-8 -*-
"""影の王の配色 3 案（STYLE.md 手順 3）。3 つの形 × 昼、案ごとに夜（本体を暗く）。python -I ds_pal.py <出力.png>"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import kb_sil as K
import ds_sil as S
from PIL import Image, ImageDraw, ImageFont

# (名前, 本体, 本体の影, 差し(縁・裏地), 銀(浮遊1), 浮遊2(手・刃片), 面, 光)
PAL = [
    ('1 紫がかった黒と銀（今の系統。面は白）', '#1c1a28', '#0b0a12', '#4c2f7c', '#b9c0cf', '#c9d2e6', '#eef0f6', '#e8f0ff'),
    ('2 墨と血赤の裏地（銀は鈍く、面は骨色）', '#16161b', '#08080b', '#8a2232', '#7d828e', '#a9a393', '#ddd5c4', '#ff6a4c'),
    ('3 藍黒と氷の青（冷たい光、面は青白）', '#101a2c', '#060b16', '#215b7a', '#9ebdd2', '#bfd8e8', '#e4f1f8', '#70e8ff'),
]


def night(c, k=0.4):
    c = c.lstrip('#'); r, g, b = (int(c[i:i + 2], 16) for i in (0, 2, 4))
    return '#%02x%02x%02x' % (int(r * k * .9), int(g * k * .95), min(255, int(b * k * 1.2)))


def draw(d, px, py, shape, p, nt):
    f = night if nt else (lambda c: c)
    _, bo, f1, f2, core = shape
    body, shd, acc, silver, hand, mask, glow = p[1:]
    def poly(b, fill, ol):
        pts = [(px + x * K.S, py - y * K.S) for (x, y, z) in K.corners(b)]
        d.polygon(K.hull(pts), fill=fill, outline=ol)
    for b in f2: poly(b, f(hand), f(shd))
    for b in f1: poly(b, f(silver), f(shd))
    for b in bo: poly(b, f(body), f(shd))
    for b in bo[-6:-3] if False else []: pass
    # 差し色: 肩の板と裾の縁（高さ 36〜39 の薄い箱）
    for b in bo:
        if b[4] <= 4.5 and b[3] >= 18: poly(b, f(acc), f(shd))
    # 面（頭の前の白い面）と光る割れ目
    for b in core:
        x, y, z, w, h, dd = b[:6]
        d.rectangle([px + (x - 3.4) * K.S, py - (y + 5) * K.S, px + (x + 3.4) * K.S, py - (y - 4) * K.S], fill=f(mask))
        d.rectangle([px + (x - w) * K.S, py - (y + h / 2 + 2) * K.S, px + (x + w) * K.S, py - (y - h / 2 + 1) * K.S], fill=glow)


def main(out):
    K.S = 2.6
    shapes = (S.OPTS[0], S.OPTS[1], S.OPTS[2])
    cw, ch = 230, 290
    im = Image.new('RGB', (cw * 4, ch * 3 + 20), '#888')
    d = ImageDraw.Draw(im)
    fo = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 15)
    for r, p in enumerate(PAL):
        y0 = 20 + r * ch
        for c in range(4):
            d.rectangle([c * cw, y0, (c + 1) * cw, y0 + ch - 4], fill='#0b0e18' if c == 3 else '#9fc3e8')
            nt = c == 3
            sh = shapes[0] if nt else shapes[c]
            draw(d, c * cw + cw // 2, y0 + ch - 14, sh, p, nt)
            K.view([(K.PLAYER, '#1c2c44' if nt else '#3c6fa8')], 'front', c * cw + 14, y0 + ch - 14, im)
        d.text((6, y0 + 2), p[0] + '　左から 形 A / B / C（昼）・A（夜）', font=fo, fill='#fff' if False else '#111')
    im.save(out)


if __name__ == '__main__':
    main(sys.argv[1])
