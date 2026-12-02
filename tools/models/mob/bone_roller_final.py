# -*- coding: utf-8 -*-
"""骨甲の団子虫（bone_roller）の箱の模型（12/02、手順 1 のラフ。組 whale02）。
  python -I tools/models/mob/bone_roller_final.py <出力フォルダ>
鯨骨の坑の道中の群れ。少し離れて丸まり、まっすぐ転がって突っ込む。丸まると甲が硬い（doc 55・BoneRoller.java）。前は -Z、左は +X。骨は今の geo のまま。
形: 背は骨の板の帯 7 本の丸い甲（横から見て半円。転がる軸 0, 4, 0 の回りに丸く）。帯ごとに背の左右に椎骨の突起の対（2 列の棘の影）。
頭は暗く平たく、前の帯は額の兜（広い骨の板）。白い大あご・骨の先の触角 2 本。尾の帯は広がり、後ろへ短い尾肢 2 本。脚は左右 5 本ずつ扇に開く。
色: 生成りの骨の甲（縁が明るい・継ぎ目が暗い）/ 腹・脚・頭の焦げた暗い灰 / 光る所は甲の帯の継ぎ目の奥（髄の淡い琥珀。丸まって転がると光の縞が回る）。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror_lr, build, seg, rod_up, rod_fwd  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/bone_roller_lowpoly.geo.json'

MATS = {
    'bn': {'ramp': ['#55514a', '#6c675d', '#847e71', '#9c9585', '#b3ac99', '#c8c1ad', '#dad4c1', '#eae6d6'], 'pat': 'plain', 'noise': 0.3, 'grad': 1.2},
    'bnf': {'ramp': ['#55514a', '#6c675d', '#847e71', '#9c9585', '#b3ac99', '#c8c1ad', '#dad4c1', '#eae6d6'], 'pat': 'plain', 'noise': 0.3,
            'dirb': {f: 4.6 for f in ('up', 'north', 'south', 'east', 'west', 'down')}},
    'dk': {'ramp': ['#141312', '#1b1a18', '#22201e', '#2a2825', '#33302c', '#3c3833', '#45413b', '#4f4a43'], 'pat': 'plain', 'noise': 0.3},
    'gw': {'ramp': ['#7a4a14', '#8f5a1a', '#a66c22', '#bb7f2c', '#cf9338', '#e0a848', '#eebd5c', '#f8d27a'], 'pat': 'plain', 'noise': 0.2, 'glow': True},
    'cl': {'ramp': ['#000000'] * 8, 'pat': 'clear'},
}

P = {
    'k': '#141312', 'K': '#33302c', 'D': '#4f4a43', 'b': '#9c9585', 'B': '#c8c1ad', 'w': '#eae6d6', 'd': '#6c675d',
    'a': '#cf9338', 'A': '#f8d27a',
}
GLOW = 'aA'


def A(lines):
    return (lines, P, GLOW)


# 甲の帯（z の真ん中, 背の高さ）。前から後ろ。軸 (0, 4, 0) の回りに丸く
BANDS = ((-5.6, 7.2), (-3.8, 8.3), (-1.9, 8.9), (0.0, 9.1), (1.9, 8.9), (3.8, 8.3), (5.6, 7.3))
BW = 1.5  # 帯の幅（Z）。隣との間 0.4 が光る継ぎ目


def band_bone(i):
    """甲は 3 つに分かれて丸まる（12/02: roll で前の 2 帯と後ろの 2 帯が下へ巻き込む）"""
    return 'shell_f' if i <= 1 else 'shell_b' if i >= 5 else 'body'


def belly_art(n):
    return {'down': A(['k' * 15 if i % 4 == 0 else 'K' * 15 for i in range(n)])}  # 腹の節の線


def shell():
    b = [
        # 暗い腹（甲と同じ 3 つに分ける）
        Box('belly', 'body', [-3.8, 1.0, -3.0], [3.8, 4.2, 3.0], 'dk', art=belly_art(12)),
        Box('belly_f', 'shell_f', [-3.8, 1.0, -6.0], [3.8, 4.2, -3.0], 'dk', art=belly_art(6)),
        Box('belly_b', 'shell_b', [-3.8, 1.0, 3.0], [3.8, 4.2, 6.0], 'dk', art=belly_art(6)),
    ]
    for i, (z, top) in enumerate(BANDS):
        z0, z1 = z - BW / 2, z + BW / 2
        bb = band_bone(i)
        b.append(Box(f'band{i}', bb, [-3.0, 4.0, z0], [3.0, top, z1], 'bn',
                     art={'up': A(['w' * 12] + ['BbbbbbbbbbbB'] * 2 + ['dddddddddddd'])}))
        # 脇の板（背の端から斜めに外下へ）。左。右は鏡
        e = abs(3 - i)
        b.append(seg(f'flank{i}_l', bb, (2.6, top - 0.8, z), (4.9 - 0.2 * e, 1.2 + 0.45 * e, z), 1.5, BW, 'bnf'))
        # 背の突起の対（椎骨の棘）。真ん中の帯ほど高い
        h = 0.8 + 0.25 * (3 - abs(3 - i))
        b.append(Box(f'knob{i}_l', bb, [1.0, top - 0.2, z - 0.4], [2.0, top + h, z + 0.5], 'bn', rot=[-12, 0, 0], pivot=[1.5, top, z],
                     art={'north': A(['ww', 'BB', 'bb']), 'up': A(['ww', 'ww'])}))
    # 継ぎ目の奥の光る芯（帯の間だけ。甲の弧に沿って低くする）
    for i in range(len(BANDS) - 1):
        (za, ta), (zb, tb) = BANDS[i], BANDS[i + 1]
        b.append(Box(f'seam{i}', band_bone(i) if i != 4 else 'body', [-3.6, 3.6, za + BW / 2 - 0.05], [3.6, min(ta, tb) - 0.3, zb - BW / 2 + 0.05], 'gw'))
    # 帯の縁取り: 前の兜（額の広い板）と尾の広がった板
    b += [
        Box('helm', 'shell_f', [-4.2, 4.4, -7.4], [4.2, 7.0, -5.6], 'bn', rot=[14, 0, 0], pivot=[0, 4.4, -6.0],
            art={'north': A(['wwwwwwwwKwwwwwww', 'BbbbbbbbKbbbbbbB', 'bbbbbkbbbKkbbbbb', 'bbbbkbbbbKbkbbbb', 'dddddddddddddddd'])}),  # 12/02 Blockbench: 額のひび
        Box('tailplate', 'shell_b', [-4.0, 3.2, 5.8], [4.0, 6.0, 7.4], 'bn', rot=[-26, 0, 0], pivot=[0, 3.2, 6.0],  # 12/02 Blockbench: 尾の板をもっと反らす
            art={'south': A(['wwwwwwwwwwwwwwww', 'BbbbbbbbbbbbbbbB', 'bbbbbbbbbbbbbbbb', 'dddddddddddddddd'])}),
        rod_fwd('uropod_l', 'shell_b', (2.4, 2.8, 6.4), (3.6, 2.2, 9.4), 0.9, 0.9, 'bn'),
    ]
    return b


def head():
    return [
        Box('h_main', 'head', [-3.2, 1.4, -9.6], [3.2, 4.6, -5.6], 'dk',
            art={'north': A(['DDDDDDDDDDDD', 'DKKKKKKKKKKD', 'KwkKKKKKKkwK', 'KkkKKKKKKkkK', 'KKKKKKKKKKKK', 'kkkkkkkkkkkk'])}),
        Box('eye_l', 'head', [2.4, 3.0, -8.8], [3.5, 4.0, -7.4], 'dk', art={'north': A(['wk', 'kk']), 'east': A(['kwk', 'kkk'])}),
        # 白い大あご（前へ内向きに）
        rod_fwd('mand_l', 'head', (2.0, 1.8, -9.0), (0.6, 1.6, -11.6), 1.2, 1.0, 'bn'),
        # 触角: 暗い節 + 骨の先
        rod_fwd('ant_a_l', 'head', (1.8, 4.2, -9.0), (3.6, 5.6, -11.4), 0.7, 0.7, 'dk', ext1=0.3),
        rod_fwd('ant_b_l', 'head', (3.5, 5.5, -11.2), (4.8, 5.2, -13.2), 0.8, 0.8, 'bn'),
    ]


def legs():
    """左の脚 5 本（扇に開く。前は前へ、後ろは後ろへ）。右は鏡"""
    b = []
    for i, (z, dz) in enumerate(((-4.6, -1.8), (-2.4, -0.8), (-0.2, 0.0), (2.0, 0.8), (4.2, 1.8))):
        a = (3.4, 2.6, z)
        k = (5.0, 2.2, z + dz * 0.6)
        f = (5.4, 0.2, z + dz)
        b.append(rod_up(f'leg{i}a_l', 'legs_l', a, k, 1.0, 0.9, 'dk', ext0=0.4, ext1=0.4))
        b.append(rod_up(f'leg{i}b_l', 'legs_l', k, f, 0.8, 0.8, 'bn'))
    return b


def model():
    b = shell() + head() + legs()
    out = list(b)
    for x in b:
        if x.name.endswith('_l'):
            bone = 'legs_r' if x.bone == 'legs_l' else x.bone
            out.append(mirror_lr(x, x.name[:-2] + '_r', bone))
    return out


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    r = build(model(), MATS, BONES, out / 'bone_roller_F.geo.json', out / 'bone_roller_F.png', 2,
              'geometry.bone_roller_lowpoly', glow_png=out / 'bone_roller_glow.png')
    print(r)
