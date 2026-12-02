# -*- coding: utf-8 -*-
"""帯電毛玉（static_puff）の箱の模型（12/02、手順 1 の設計ファイル）。
  python -I tools/models/mob/static_puff_final.py <出力フォルダ>
三章（雷の土地）の峰・高台を漂う綿毛の塊。人が寄ると 4 秒かけて毛を逆立てて帯電し、人から人へ跳ぶ放電を撃つ（Ch3Mobs・StaticPuff）。
骨は今の geo のまま（body の下に四方の房 tuft_n/s/e/w と頂の房 tuft_t）。前は -Z、1 単位 = 2 画素。
形: 角を落とした丸い綿の玉（十字に重ねた箱）・前髪の房（tuft_n。目に掛かるぎざぎざ）・左右へ張り出す頬の房（tuft_e/w）・
後ろへ流れて上へ跳ねる尾の房（tuft_s）・頂の稲妻の形に縮れた一房（tuft_t。帯電で伸びる）・斜めと下の短い毛。
色: 綿は白から淡い藤色の陰 / 房の奥は藤色 / 目は黒に白い光 / 頬に淡い桃。光る所は頂の稲妻の房の火花（淡い黄）だけ。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, build, face_wh, FACES  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/static_puff_lowpoly.geo.json'
PPU = 2

MATS = {
    'fu': {'ramp': ['#8f88a8', '#a39dba', '#b5b1c9', '#c4c3d6', '#d2d4e3', '#dfe2ee', '#ebeef7', '#f6f8fd'], 'pat': 'plain', 'noise': 0.3},
    'lv': {'ramp': ['#6f6290', '#7f729f', '#9083ae', '#a294bc', '#b3a6c9', '#c3b8d5', '#d2c9e0', '#e1daeb'], 'pat': 'plain', 'noise': 0.3},
    'cl': {'ramp': ['#000000'] * 8, 'pat': 'clear'},
}

P = {
    'k': '#1a1216', 'K': '#3a2c30', 'h': '#f4f0ff', 'l': '#8476a6', 'L': '#a294bc', 'm': '#c4c3d6',
    'f': '#dfe2ee', 'F': '#f6f8fd', 'p': '#ebbfd8', 'z': '#ffe46a', 'Z': '#fffbe0',
}


def fit(lines, w, h):
    H0, W0 = len(lines), max(len(ln) for ln in lines)
    lines = [ln.ljust(W0, '.') for ln in lines]
    return [''.join(lines[int(y * H0 / h)][int(x * W0 / w)] for x in range(w)) for y in range(h)]


def A(b, f, lines, glow='', pal=P):
    w, h = dict(zip(FACES, face_wh(b, PPU)))[f]
    if len(lines) != h or len(lines[0]) != w:
        lines = fit(lines, w, h)
    b.art[f] = (lines, pal, glow)
    return b


def both(b, lines, faces=('east', 'west'), glow=''):
    A(b, faces[0], lines, glow)
    A(b, faces[1], [ln[::-1] for ln in lines], glow)
    return b


# 毛の房の板（左が付け根、右へ尖る。14 x 10）: 尖りを 3 本に分け、間を抜く
SPIKE = [
    '.........F....',
    'lLmf....fF....',
    'lLmmfffFF.....',
    'lLLmmffffFFF..',
    'llLmmfffffffFF',
    'lLLmmffffFF...',
    'lLmmffffF.....',
    'lLmff..fFFF...',
    'lLm.......FF..',
    '.l............',
]
# 前髪（20 x 10、上が付け根。下へぎざぎざに垂れる）
BANGS = [
    'mmmffffffffffffffmmm',
    'LmfffFfffFfffFfffmL.',
    'lmfFfFffFfFffFfFffml',
    '.mfFfFfFfFfFfFfFfm..',
    '.LfF.FfF.fFf.FfF.fL.',
    '..F..fF..fF...Ff.F..',
    '..F...F...F...F..F..',
    '......F...F...F.....',
    '..........F.........',
    '....................',
]
# 頂の稲妻の房（10 x 16、下が付け根）。火花の縁だけ光る
BOLT = [
    '.....Z....',
    '....zZz...',
    '...zFF....',
    '..zFFf....',
    '..FFf.....',
    '...fFF....',
    '....fFFz..',
    '.....fFFz.',
    '....fFF...',
    '...fFf....',
    '..fFf.....',
    '..mfFF....',
    '...mfFF...',
    '...LmfF...',
    '..lLmmf...',
    '.llLLmm...',
]
# 立つ房（10 x 14、上が先）: 三つに分かれた炎形の綿
LOCK = [
    '..F....F..',
    '..fF..Ff..',
    '.Ff..fF.F.',
    '.fF.fFf.f.',
    '.ffFffFff.',
    'FfffFfffF.',
    'fffmffmff.',
    '.fmffmfmf.',
    '.mffmffmm.',
    '.mmfmmfmm.',
    '.LmmLmmmL.',
    '.lLmLLmLl.',
    '..lLLlLL..',
    '...llll...',
]
FRINGE = ['.F..F..F..F.', 'fFffFfFffFfF', 'mmfmmfmmfmmf', 'lLLlLLlLLlLL']


def face_art(w, h):
    """前の面（芯の北）: 黒い目 2 つ（白い光）・頬の淡い桃・小さな口"""
    rows = []
    cx = (w - 1) / 2
    for y in range(h):
        r = ''
        for x in range(w):
            dx = abs(x - cx)
            if 9 <= y <= 13 and 3.5 <= dx <= 6.5:
                r += 'h' if (y == 9 and 4 <= dx <= 5) else 'k'
            elif y == 14 and 6.5 <= dx <= 8.5:
                r += 'p'
            elif y == 15 and dx < 1:
                r += 'K'
            else:
                r += '.'
        rows.append(r)
    return rows


def puff():
    b = []
    # 芯の玉: 十字に重ねた 2 箱と縦長の箱で角を落とす
    b.append(Box('core_a', 'body', [-5.6, 3.0, -4.4], [5.6, 13.4, 4.4], 'fu', rim=False))
    cb = Box('core_b', 'body', [-4.4, 3.0, -5.6], [4.4, 13.4, 5.6], 'fu', rim=False)
    A(cb, 'north', face_art(18, 21))
    b.append(cb)
    b.append(Box('core_c', 'body', [-4.4, 1.8, -4.4], [4.4, 14.6, 4.4], 'fu', rim=False))
    b.append(Box('core_bot', 'body', [-3.0, 1.0, -3.0], [3.0, 2.0, 3.0], 'lv'))
    # 斜め四方の短い房と下の房（体の骨）
    for i, ry in enumerate((45, 135, 225, 315)):
        p = Box(f'diag{i}', 'body', [0, 3.4, -12.4], [0, 11.4, -4.6], 'cl', rim=False, rot=[0, ry, 0], pivot=[0, 7.4, 0])
        b.append(both(p, [ln[::-1] for ln in SPIKE]))   # 北へ尖る板を回す（east 面は左が +Z）
        p = Box(f'crown{i}', 'body', [0, 12.4, -8.6], [0, 16.4, -2.6], 'cl', rim=False, rot=[-24, ry, 0], pivot=[0, 13.0, 0])
        b.append(both(p, [ln[::-1].replace('l', 'm').replace('L', 'f') for ln in SPIKE]))
    for i, ry in enumerate((0, 90)):
        p = Box(f'under{i}', 'body', [0, -0.6, -3.4], [0, 2.4, 3.4], 'cl', rim=False, rot=[0, ry, 0], pivot=[0, 2.4, 0])
        b.append(both(p, FRINGE[::-1]))
    # 前髪・頬・尾の房は体の骨（動かない）。帯電で開くのは頂のまわりの 4 つの房（下）
    b.append(Box('brow', 'body', [-4.2, 11.2, -6.4], [4.2, 14.2, -3.0], 'fu'))
    b.append(A(Box('bangs', 'body', [-5.0, 8.6, -6.6], [5.0, 13.6, -6.6], 'cl', rim=False), 'north', BANGS))
    b.append(A(Box('bangs_b', 'body', [-5.0, 8.6, -6.5], [5.0, 13.6, -6.5], 'cl', rim=False), 'south', [ln[::-1] for ln in BANGS]))
    for d, s in (('e', 1), ('w', -1)):
        b.append(Box('cheek_' + d, 'body', sorted((s * 3.6, s * 7.4))[:1] + [4.4] + [-3.0],
                     sorted((s * 3.6, s * 7.4))[1:] + [10.6] + [3.0], 'fu'))
        for i, (ry, rz) in enumerate(((28, 8), (0, -14), (-28, 4))):
            x0, x1 = sorted((s * 6.0, s * 13.0))
            p = Box(f'spk_{d}{i}', 'body', [x0, 4.0, 0], [x1, 11.0, 0], 'cl', rim=False,
                    rot=[0, ry, s * rz], pivot=[s * 6.4, 7.5, 0])
            b.append(both(p, SPIKE if d == 'e' else [ln[::-1] for ln in SPIKE], ('north', 'south')))
    b.append(Box('tail_lump', 'body', [-3.0, 6.0, 3.6], [3.0, 12.0, 7.6], 'fu'))
    for i, (ry, rx) in enumerate(((22, -24), (-22, -24), (0, -44))):
        p = Box(f'spk_s{i}', 'body', [0, 5.0, 6.0], [0, 12.0, 14.0], 'cl', rim=False, rot=[rx, ry, 0], pivot=[0, 9.0, 6.6])
        b.append(both(p, [ln[::-1] for ln in SPIKE]))
    # 頂のまわりの 4 つの房（tuft_n/s/e/w）: ふだんは上へ立って少し外へ傾く。帯電の回し（±42〜52°）で外へ開いて逆立つ。
    # 塊は芯へ深く沈め、開いても根が芯から離れない
    for d, (cx, cz, rot) in {'n': (0, -3.4, [14, 0, 0]), 's': (0, 3.4, [-14, 0, 0]),
                             'e': (3.4, 0, [0, 0, -14]), 'w': (-3.4, 0, [0, 0, 14])}.items():
        bone = 'tuft_' + d
        b.append(Box('lock_' + d, bone, [cx - 2.4, 9.6, cz - 2.4], [cx + 2.4, 15.4, cz + 2.4], 'fu', rot=rot, pivot=[cx, 13.0, cz]))
        for k, ry in enumerate((0, 90)):
            p = Box(f'lockp_{d}{k}', bone, [cx - 2.8, 13.6, cz], [cx + 2.8, 21.0, cz], 'cl', rim=False,
                    rot=[rot[0], ry, rot[2]] if ry == 0 else [rot[0], ry, rot[2]], pivot=[cx, 14.0, cz])
            b.append(both(p, LOCK, ('north', 'south')))
    # 頂の稲妻の房（tuft_t。帯電で縦に伸びる）
    b.append(Box('lump_t', 'tuft_t', [-2.0, 11.6, -2.0], [2.0, 15.8, 2.0], 'fu'))  # 縦 1.6 倍（支点 y10）でも芯から離れない
    for i, ry in enumerate((30, -60)):
        p = Box(f'bolt{i}', 'tuft_t', [0, 14.6, -2.6], [0, 25.0, 2.6], 'cl', rim=False, rot=[0, ry, 0], pivot=[0, 14.6, 0])
        b.append(both(p, BOLT, glow='zZ'))
    return b


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    r = build(puff(), MATS, BONES, out / 'static_puff_F.geo.json', out / 'static_puff_F.png', PPU,
              'geometry.static_puff_lowpoly', glow_png=out / 'static_puff_glow.png')
    print(r)
