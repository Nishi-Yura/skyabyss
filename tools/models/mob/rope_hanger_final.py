# -*- coding: utf-8 -*-
"""縄の人（rope_hanger）のラフ（12/02、手順 1 の箱の設計）。
  python -I tools/models/mob/rope_hanger_final.py <出力フォルダ>
深淵だけの者（doc 36 の 4.1「縄の束の人」）。吹き抜けの闇から縄で垂れ下がり、人を真ん中の吹き抜けへ引く。前は -Z、1 単位 = 2 画素。骨は今の geo のまま。
形: 上から垂れる 1 本の太い縄（骨 rope）が頭の後ろの大きな結び目に入る・頭は縄を巻いた俵で顔のない暗い裂け目・前へうなだれて肩がいかる・
胴は縄を幾重にも巻いた束・腰から下へ縄のほつれの房（脚の付け根を隠す）・腕は膝まで届く長い縄の束で、手首から輪（投げ縄）が下がる・脚は垂れて先がほつれる。
色: 地は黒いタール / 巻いた縄は麻の黄土（より目の明るい線と暗い溝）/ 結び目は濃い麻。
光る所: 両手首の結び目だけ（引く手。淡い黄の灯り。左右とも）。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror, build, seg  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/rope_hanger_lowpoly.geo.json'

MATS = {
    'rp': {'ramp': ['#2e2418', '#3f3220', '#55432a', '#6b5535', '#816741', '#97794c', '#ab8b59', '#bf9e68'], 'noise': 0.3},
    'kn': {'ramp': ['#1e170f', '#2a2015', '#382b1c', '#463623', '#54412a', '#624d32', '#70593a', '#7e6543'], 'noise': 0.3},
    'tr': {'ramp': ['#060505', '#0b0908', '#110e0c', '#171310', '#1e1915', '#251f1a', '#2c251f', '#342b24'], 'noise': 0.2},
    'gl': {'ramp': ['#c9b46a', '#d8c47a', '#e5d28c', '#efdd9c', '#f6e7ad', '#fbf0c0', '#fff7d4', '#fffce8'], 'noise': 0.1, 'glow': True},
    'cl': {'ramp': ['#000000'] * 8, 'pat': 'clear'},
}

P = {
    'k': '#060505', 'd': '#2a2015', 'm': '#6b5535', 'r': '#97794c', 'R': '#c8a870', 'W': '#e0c890',
    't': '#171310', 'g': '#fff4c8', 'G': '#e5d28c',
}

ALL4 = ('north', 'south', 'east', 'west')


def coil(rows, period=3, ph=0):
    """縄の束: 縦の縄（3 画素ごとに暗い溝。より目の明るい点が 2 画素ごとに斜めにずれる）を、period 画素ごとの横の巻き（3 画素）で縛る"""
    out = []
    for y in range(rows):
        k = (y + ph) % period
        if k == 0:
            out.append('mRmmrm')
        elif k == 1:
            out.append('rrmrrm')
        elif k == 2:
            out.append('k')
        else:
            out.append(['Rmd', 'mrd', 'mRd', 'rmd'][(y // 2) % 4])
    return out


def wrap(box, period=12, ph=0, faces=ALL4):
    box.tiles.append((faces, coil(80, period, ph), P, '', 0))
    return box


def strands(h, w, seed=0):
    """ほつれの房（透ける板）: 縦の縄が長さ不揃いに垂れる"""
    rows = []
    lens = [h - (hash((seed, i)) % max(1, h // 2)) for i in range(w)]
    for y in range(h):
        row = ''
        for x in range(w):
            if y >= lens[x] or x % 3 == 2:
                row += '.'
            elif y == lens[x] - 1:
                row += 'R'
            else:
                row += 'rm'[(x + y // 2) % 2]
        rows.append(row)
    return rows


def model():
    b = []
    # 縄: 上から結び目へ深く沈める
    b.append(wrap(Box('rope_main', 'rope', [-0.8, 26.0, -0.4], [0.8, 46.0, 1.2], 'rp'), 99))
    b.append(Box('rope_knot', 'rope', [-2.0, 27.0, 0.0], [2.0, 30.6, 3.4], 'kn', rot=[-14, 0, 0], pivot=[0, 28, 1.6],
                 art={'north': (['dmRmmRmd'] * 2 + ['ddkddkdd'] + ['mRmmRmmm'] * 2 + ['dkdddkdd'] + ['RmmRmmRm'], P, '')}))
    # 頭: 縄を巻いた俵。前へうなだれる。顔は横の暗い裂け目だけ
    head = wrap(Box('head_bale', 'head', [-2.7, 22.0, -2.8], [2.7, 28.0, 2.4], 'rp', rot=[22, 0, 0], pivot=[0, 23.5, 0]), 6, 1)
    head.art = {'north': (['RRmRmmmRmRR', 'mrrRrrrrRrm', 'mrkkkkkkkrm', 'rkkttttttkr', 'mkttttttkkm', 'rkkttttkkkr', 'mrkkkkkkkrm', 'rrmkkkkmrrr'] + coil(4, 6, 1), P, '')}
    b.append(head)
    b.append(wrap(Box('head_cap', 'head', [-2.2, 27.4, -2.2], [2.2, 28.8, 1.8], 'kn', rot=[22, 0, 0], pivot=[0, 23.5, 0]), 99))
    # 胴: 縄の束。肩がいかり、腹へ細る
    b.append(wrap(Box('shoulders', 'figure', [-4.0, 19.0, -2.2], [4.0, 23.6, 2.4], 'rp', rot=[8, 0, 0], pivot=[0, 21, 0]), 8, 2))
    b.append(wrap(Box('chest', 'figure', [-3.2, 15.0, -1.9], [3.2, 19.6, 2.1], 'rp'), 10, 4))
    b.append(wrap(Box('waist', 'figure', [-2.7, 12.0, -1.7], [2.7, 15.4, 1.9], 'kn'), 5))
    b.append(Box('back_knot', 'figure', [-1.4, 16.0, 1.8], [1.4, 19.0, 3.0], 'kn',
                 art={'south': (['dRRd', 'mkkm', 'RmmR', 'dkkd', 'mRRm', 'dddd'], P, '')}))
    # 腰のほつれの房（前・後ろ・左右）: 脚の付け根を隠す
    sf = strands(16, 12, 1)
    ss = strands(14, 8, 2)
    b += [
        Box('skirt_f', 'figure', [-3.0, 5.0, -2.0], [3.0, 13.0, -2.0], 'cl', rim=False, art={'north': (sf, P, ''), 'south': (sf, P, '')}),
        Box('skirt_b', 'figure', [-3.0, 4.0, 2.2], [3.0, 13.0, 2.2], 'cl', rim=False, art={'north': (sf[::-1][::-1], P, ''), 'south': (sf, P, '')}),
        Box('skirt_l', 'figure', [2.8, 6.0, -1.6], [2.8, 13.0, 2.0], 'cl', rim=False, art={'east': (ss, P, ''), 'west': (ss, P, '')}),
    ]
    b.append(mirror(b[-1], 'skirt_r'))
    # 腕（arm_l は +X）: 肩から膝まで長い縄の束、手首の光る結び目と投げ縄の輪
    arm = [
        wrap(seg('arm_up_l', 'arm_l', (3.6, 21.6, 0.2), (4.6, 14.0, -0.4), 2.6, 2.6, 'rp'), 9),
        wrap(seg('arm_lo_l', 'arm_l', (4.6, 14.6, -0.4), (4.2, 7.4, -1.4), 2.2, 2.2, 'rp'), 8, 3),
        Box('wrist_l', 'arm_l', [3.0, 6.6, -2.4], [5.4, 8.4, -0.2], 'gl'),
        Box('fing_a_l', 'arm_l', [3.0, -2.0, -1.3], [5.4, 6.8, -1.3], 'cl', rim=False, art={'north': (strands(16, 5, 7), P, ''), 'south': (strands(16, 5, 7), P, '')}),
        Box('fing_b_l', 'arm_l', [4.2, -1.0, -2.4], [4.2, 6.8, -0.2], 'cl', rim=False, art={'east': (strands(14, 5, 8), P, ''), 'west': (strands(14, 5, 8), P, '')}),
    ]
    for x in arm:
        b.append(x)
        b.append(mirror(x, x.name[:-2] + '_r', 'arm_r'))
    # 脚（leg_l は +X）: 垂れた縄の束、先はほつれる
    fr = strands(8, 6, 3)
    leg = [
        wrap(Box('thigh_l', 'leg_l', [0.4, 7.0, -1.3], [2.8, 14.6, 1.3], 'rp'), 9, 2),
        wrap(Box('shin_l', 'leg_l', [0.6, 2.0, -1.1], [2.6, 7.4, 1.1], 'kn', rot=[10, 0, 0], pivot=[1.6, 7.2, 0]), 7),
        Box('fray_l', 'leg_l', [1.6, -2.0, -1.6], [1.6, 2.4, 1.0], 'cl', rim=False, rot=[10, 0, 0], pivot=[1.6, 7.2, 0],
            art={'east': (fr, P, ''), 'west': (fr, P, '')}),
    ]
    for x in leg:
        b.append(x)
        b.append(mirror(x, x.name[:-2] + '_r', 'leg_r'))
    return b


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    r = build(model(), MATS, BONES, out / 'rope_hanger_F.geo.json', out / 'rope_hanger_F.png', 2,
              'geometry.rope_hanger_lowpoly', glow_png=out / 'rope_hanger_glow.png')
    print(r)
