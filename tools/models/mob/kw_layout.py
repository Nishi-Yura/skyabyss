# -*- coding: utf-8 -*-
"""岩鯨の心臓 p1（docs/STYLE.md）。段階 1 = 八枚の殻（地層の板）。継ぎ目が光る。形の本番は Blockbench で直す。
  本体 = 八枚の地層の殻が球の輪郭に並ぶ一塊（heart 骨に核）/ 浮遊 = 冠の石棘と砕けた台（crown・base）/ 光 = 殻の継ぎ目（seam_k）と核だけ。
  模型は 24 単位の高さ。描画は 7.5 倍（StoneWhaleHeartRenderer.SCALE）。画素は 1 単位 = 4 画素（ppu 4）。箱の寸法は 0.25 の倍数。
  前は -Z。箱の名前は '<素材2字>_<名>'（素材: st 青灰の石 / sa 砂色の地層 / gl 光 / rd 錆赤）。
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
GEO = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/stone_whale_heart_p{p}_lowpoly.geo.json'
PPU = 4
YS = -1.0  # ry の向き（+ で外向きの面が回る向きが逆なら -1）
CY = 12.0  # 球の中心の高さ

MATS = {
    'st': {'ramp': ['#0d1017', '#171b26', '#242a39', '#363e52', '#4e586f'], 'pat': 'plain', 'noise': 0.0},
    'sa': {'ramp': ['#1c1915', '#2e2922', '#463e33', '#655a49'], 'pat': 'plain', 'noise': 0.0},
    'rd': {'ramp': ['#2a0a0c', '#4f1214', '#8a1f1b'], 'pat': 'plain', 'noise': 0.0},
    'gl': {'ramp': ['#c2410c', '#f97316', '#fbbf24', '#fff1c2'], 'pat': 'plain', 'noise': 0.0, 'glow': True},
}


def B(name, bone, a, b, rot=None, pivot=None):
    return Box(name, bone, a, b, name[:2], rot=rot, pivot=pivot)


def radial(name, bone, ang, r, y0, y1, w, t, mat='st'):
    """角度 ang（度）の方向、半径 r の所に立つ板。幅 w（接線）・厚み t（動径）。ry = ang で外向きの面が動径を向く"""
    c = (r * math.sin(math.radians(ang)), r * math.cos(math.radians(ang)))
    a = [c[0] - w / 2, y0, c[1] - t / 2]
    b = [c[0] + w / 2, y1, c[1] + t / 2]
    if ang % 360 == 0:
        return B(f'{mat}_{name}', bone, a, b)
    return B(f'{mat}_{name}', bone, a, b, rot=[0, round(YS * ang, 3), 0], pivot=[round(c[0], 3), round((y0 + y1) / 2, 3), round(c[1], 3)])


def sphere_r(y, R=9.0):
    return math.sqrt(max(R * R - (y - CY) ** 2, 0.0))


# 地層の帯: (下, 上, 張り出し, 素材)。殻ごとに張り出しをずらして縦の線を崩す
BANDS = [(3.5, 5.5, 0.0, 'st'), (5.5, 8.0, 0.5, 'sa'), (8.0, 10.5, 0.0, 'st'), (10.5, 13.5, 0.75, 'sa'), (13.5, 16.0, 0.0, 'st'), (16.0, 18.0, 0.5, 'sa'), (18.0, 20.0, 0.0, 'st')]


def plates():
    out = []
    for k in range(8):
        ang = k * 45.0
        for j, (y0, y1, bulge, m) in enumerate(BANDS):
            ym = (y0 + y1) / 2
            r = sphere_r(ym) - 0.75
            # 殻ごとに 1 つおきの帯をずらす（縦の線を崩す）
            off = 0.5 if (k + j) % 3 == 0 else 0.0
            w = max(2 * r * math.tan(math.radians(22.5)) - 0.5, 1.5)
            t = 1.5 + bulge
            out.append(radial(f'p{k}b{j}', f'plate_{k}', ang, r + off + bulge / 2, y0, y1, round(w * 4) / 4, t, m))
    return out


def seams():
    out = []
    for k in range(8):
        ang = k * 45.0 + 22.5
        out.append(radial(f'g{k}', f'seam_{k}', ang, sphere_r(CY) - 1.0, 4.5, 19.0, 0.75, 1.0, 'gl'))
    return out


def core():
    a = []
    for i, (s, ry) in enumerate(((3.0, 0), (3.0, 45), (2.25, 0))):
        h = s / 2
        rot = [0, ry, 0] if ry else None
        a.append(B(f'gl_core{i}', 'heart', [-h, CY - h, -h], [h, CY + h, h], rot=rot, pivot=[0, CY, 0] if ry else None))
    a.append(B('rd_cage', 'heart', [-2.5, CY - 2.5, -2.5], [2.5, CY + 2.5, 2.5]))
    return a


def crown():
    out = []
    for i, (ang, h, w) in enumerate(((0, 4.0, 1.5), (72, 3.0, 1.25), (144, 3.75, 1.25), (216, 2.5, 1.0), (288, 3.25, 1.25))):
        r = 3.0
        c = (r * math.sin(math.radians(ang)), r * math.cos(math.radians(ang)))
        out.append(B(f'st_spike{i}', 'crown', [c[0] - w / 2, 19.5, c[1] - w / 2], [c[0] + w / 2, 19.5 + h, c[1] + w / 2]))
        out.append(B(f'st_spiketip{i}', 'crown', [c[0] - w / 4, 19.5 + h, c[1] - w / 4], [c[0] + w / 4, 19.5 + h + 1.25, c[1] + w / 4]))
    out.append(B('sa_cap', 'crown', [-3.0, 19.0, -3.0], [3.0, 20.0, 3.0]))
    return out


def base():
    out = []
    for i, (ang, r, w, d, h) in enumerate(((10, 6.5, 4.0, 2.5, 2.0), (65, 7.0, 3.0, 2.0, 1.5), (120, 6.0, 3.5, 2.5, 2.25), (185, 6.75, 4.0, 2.25, 1.75), (240, 6.25, 3.0, 2.0, 2.0), (300, 7.0, 3.5, 2.5, 1.5))):
        c = (r * math.sin(math.radians(ang)), r * math.cos(math.radians(ang)))
        out.append(B(f'st_rock{i}', 'base', [c[0] - w / 2, 0.0, c[1] - d / 2], [c[0] + w / 2, h, c[1] + d / 2], rot=[0, round(YS * ang, 3), 0], pivot=[round(c[0], 3), h / 2, round(c[1], 3)]))
    out.append(B('sa_floor', 'base', [-5.0, 0.0, -5.0], [5.0, 1.0, 5.0]))
    return out


def tendrils():
    out = []
    for i in range(6):
        ang = 20 + i * 60
        for j in range(3):
            r = 4.5 + j * 1.75
            c = (r * math.sin(math.radians(ang + j * 8)), r * math.cos(math.radians(ang + j * 8)))
            w = 1.0 - 0.25 * j
            out.append(B(f'rd_t{i}_{j}', 'tendrils', [c[0] - w / 2, 0.25, c[1] - w / 2], [c[0] + w / 2, 0.25 + w, c[1] + w / 2]))
    return out


def layout():
    return plates() + seams() + core() + crown() + base() + tendrils()


if __name__ == '__main__':
    L = layout()
    print(len(L), 'boxes')
