# -*- coding: utf-8 -*-
"""熾り蟲（cinder_mite）の箱の模型（12/02、手順 1 のラフ。組 ember04）。
  python -I tools/models/mob/cinder_mite_final.py <出力フォルダ>
四章の灰の土地の小さな群れの虫。いちばん熱いもの（温石・人）へ寄り、触れて焼く（CinderMite.java・doc 44）。前は -Z、左は -X。骨は今の geo のまま。
形: 小さな胸と頭・白い大あご 2 本の上に、後ろへ持ち上げた大きな丸い炭の腹（骨 tail。胴より大きい）。6 本の細い脚は膝を高く上げて外へ開く
（前は前へ・後ろは後ろへ）。燠虫（cinder_roller）の長い団子虫とは、小さな胸 + 大きな丸い腹の「壺」の影で見分ける。
色: 体と脚は煤の黒 / 節と縁は錆の赤茶 / 大あごは骨の白 / 光る所は腹の炭の割れ目（熾の橙と芯の黄）だけ。
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror, build, dbl  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/cinder_mite_lowpoly.geo.json'

MATS = {
    'cb': {'ramp': ['#0f0c0e', '#171215', '#1f191c', '#282024', '#31282c', '#3b3035', '#463a3f', '#524449'], 'pat': 'plain', 'noise': 0.3},
    'co': {'ramp': ['#0c0a0a', '#131010', '#1a1615', '#221c1a', '#2a2220', '#332926', '#3c302c', '#463733'], 'pat': 'plain', 'noise': 0.3},
    'dk': {'ramp': ['#0a0809', '#110e0f', '#181415', '#1f1a1b', '#272022', '#302729', '#392e30', '#433538'], 'pat': 'plain', 'noise': 0.2},
    'rs': {'ramp': ['#2a120c', '#381810', '#461e14', '#552518', '#642c1c', '#733420', '#823c25', '#91452a'], 'pat': 'plain', 'noise': 0.3},
    'bn': {'ramp': ['#6e6450', '#837861', '#988d74', '#aca288', '#bfb69c', '#d0c8b0', '#dfd8c3', '#ece7d5'], 'pat': 'plain', 'noise': 0.2},
}

P = {
    'k': '#060405', 'r': '#6a2a18', 'R': '#9a4a24',
    'g': '#f07a20', 'G': '#ffb43a', 'Y': '#ffe88a',
    'w': '#ece7d5', 'e': '#8a1a10',
}


def zseg(name, bone, a, b, h, w, mat, ext=(0.0, 0.0), **kw):
    """a から b へ伸びる角材。Z に長い箱を X と Y だけで回す（断面が転がらない）。ext = 両端の伸ばし（親へ沈める分）"""
    dx, dy, dz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
    ln = math.sqrt(dx * dx + dy * dy + dz * dz)
    rx = math.degrees(math.asin(dy / ln))
    ry = math.degrees(math.atan2(dx, dz))
    return Box(name, bone, [a[0] - w / 2, a[1] - h / 2, a[2] - ext[0]], [a[0] + w / 2, a[1] + h / 2, a[2] + ln + ext[1]], mat,
               rot=[round(rx, 3), round(ry, 3), 0], pivot=list(a), **kw)


# 腹の上（10 x 10 画素）: 炭の割れ目。光る橙と芯の黄、縁の黒
ABD_UP = [
    '....g.....',
    '....Gg....',
    '.....G....',
    '....kGk...',
    '...gGYGg..',
    '..gG...Gg.',
    '.gG.....Gg',
    'gG.......g',
    'k.........',
    '..........',
]
# 腹の脇（z 10 x y 8 画素、前が左）: 炭の板の継ぎ目が光る
ABD_SIDE = [
    '..........',
    '.....g....',
    '....gG....',
    'ggGGGYGGgg',
    '..........',
    '..........',
    '..........',
    '..........',
]
# 腹の後ろ（10 x 8）
ABD_S = [
    '....g.....',
    '....G.....',
    '....Gg....',
    'ggGGYGGGgg',
    '..........',
    '..........',
    '..........',
    '..........',
]

# 腹の脇の膨らみ（z 7 x y 6）・腹の尻（7 x 6）
BULGE = ['.......', '.......', 'gGGGGGg', '.......', '.......', '.......']
END = ['...g...', '...G...', 'gGGYGGg', '.......', '.......', '.......']


def model():
    b = [
        # 胸（骨 body）: 小さく低い。上に錆の縁の甲
        Box('thorax', 'body', [-1.5, 0.5, -2.5], [1.5, 3.0, 1.5], 'cb'),
        Box('thorax_plate', 'body', [-1.0, 3.0, -2.0], [1.0, 3.5, 1.0], 'rs'),
        # 頭: 胸より低く前へ。大あご 2 本（白）
        Box('head', 'head', [-1.25, 0.75, -4.0], [1.25, 2.75, -2.0], 'cb',
            art={'north': (['kkkkk', 'keRek', 'rkkkr', 'kkkkk'], P, '')}),
        zseg('mand_l', 'head', (-0.9, 1.5, -3.6), (-0.9, 1.3, -5.2), 0.5, 0.5, 'bn', ext=(0.2, 0)),
        zseg('mandt_l', 'head', (-0.9, 1.3, -5.2), (-0.15, 1.3, -5.7), 0.5, 0.5, 'bn', ext=(0.2, 0)),
        # 腹（骨 tail）: 胴より大きな丸い炭。後ろを少し持ち上げる
        Box('abd', 'tail', [-2.5, 0.5, 1.0], [2.5, 4.5, 6.0], 'co', rot=[16, 0, 0], pivot=[0, 1.8, 2.2],
            art={'up': (ABD_UP, P, 'gGY'), 'east': (ABD_SIDE, P, 'gGY'), 'west': ([ln[::-1] for ln in ABD_SIDE], P, 'gGY'),
                 'south': (ABD_S, P, 'gGY')}),
        Box('abd_top', 'tail', [-1.75, 4.5, 1.75], [1.75, 5.0, 5.25], 'co', rot=[16, 0, 0], pivot=[0, 1.8, 2.2],
            art={'up': (['...g...', '...G...', '...Gg..', '....G..', '....g..', '.......', '.......'], P, 'gGY')}),
        Box('abd_l', 'tail', [-3.0, 1.0, 1.75], [-2.5, 4.0, 5.25], 'co', rot=[16, 0, 0], pivot=[0, 1.8, 2.2],
            art={f: (BULGE, P, 'gGY') for f in ('east', 'west')}),
        Box('abd_end', 'tail', [-1.75, 1.0, 6.0], [1.75, 4.0, 6.5], 'co', rot=[16, 0, 0], pivot=[0, 1.8, 2.2],
            art={'south': (END, P, 'gGY')}),
        Box('abd_neck', 'tail', [-1.5, 0.75, 0.5], [1.5, 3.25, 1.5], 'rs', rot=[16, 0, 0], pivot=[0, 1.8, 2.2]),
    ]
    # 脚（左 = -X。右は鏡）: 膝を高く上げ、前は前へ・後ろは後ろへ開く。腿は太く、脛は細く、先は錆の爪
    legs = {
        'leg_l1': ((-1.6, 1.4, -1.6), (-3.3, 3.1, -3.0), (-4.3, 0.0, -4.4)),
        'leg_l2': ((-1.6, 1.4, 0.0), (-3.7, 3.3, -0.2), (-5.1, 0.0, 0.3)),
        'leg_l3': ((-1.6, 1.4, 1.6), (-3.3, 3.1, 3.0), (-4.4, 0.0, 4.6)),
    }
    for bn, (p, k, f) in legs.items():
        i = bn[-1]
        b.append(zseg(f'th{i}_l', bn, p, k, 0.75, 0.75, 'dk', ext=(0.3, 0.3)))
        b.append(zseg(f'sh{i}_l', bn, k, f, 0.5, 0.5, 'dk', ext=(0.2, 0)))
        b.append(zseg(f'tip{i}_l', bn, (f[0] + (k[0] - f[0]) * 0.25, f[1] + (k[1] - f[1]) * 0.25, f[2] + (k[2] - f[2]) * 0.25), f, 0.6, 0.6, 'rs'))
    out = []
    for x in b:
        out.append(x)
        if x.name.endswith('_l'):
            out.append(mirror(x, x.name[:-2] + '_r', x.bone.replace('_l', '_r')))
    return out


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    r = build(model(), MATS, BONES, out / 'cinder_mite_F.geo.json', out / 'cinder_mite_F.png', 2,
              'geometry.cinder_mite_lowpoly', glow_png=out / 'cinder_mite_glow.png')
    print(r)
