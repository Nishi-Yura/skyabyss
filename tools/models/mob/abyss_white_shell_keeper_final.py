# -*- coding: utf-8 -*-
"""白い貝の番（abyss_white_shell_keeper）の箱の模型（12/03、abyss_* の 9 体目）。
  python -I tools/models/mob/abyss_white_shell_keeper_final.py <作業フォルダ>
  → <作業フォルダ>/abyss_white_shell_keeper_s{1,2,3}/…_s{n}_F.{geo.json,png}・_glow.png
貝の層の番人。殻にこもって道を塞ぎ、近づくとはさみを出す（ラフ A「巻き貝」）。前は -Z、左は -X、1 単位 = 1 画素。骨は今の geo のまま
（root > shell > body > claw_l / claw_r。殻と身は別の骨。はさみの軸は身の前の左右）。
形 1（s1）: 螺旋の白い巻き貝・殻口から赤みの身と目の柄・左右にはさみ。
形 2（s2・歪み）: 暗く・殻に棘と光る割れ目・目の柄が長くなる・はさみが大きくなる。
形 3（s3・崩れ）: 殻の上の渦が割れて浮き、右のはさみの先が欠けて浮く。割れ目が光る。
色: 殻（温かい真珠白）/ 身（くすんだ珊瑚）/ 殻口の奥は黒 / 光るのは目と割れ目だけ（淡い金）。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror, build, darken  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/abyss_white_shell_keeper_s1_lowpoly.geo.json'

MATS = {
    'sh': {'ramp': ['#9c9488', '#b0a99c', '#c4bdb0', '#d6d0c4', '#e4dfd4', '#efebe2', '#f7f4ed', '#fffdf8'], 'pat': 'plain', 'noise': 0.3},
    'ro': {'ramp': ['#6e4640', '#825650', '#966860', '#aa7a70', '#bd8c80', '#cd9d90', '#dbaea0', '#e8bfb2'], 'pat': 'plain', 'noise': 0.3},
    'hl': {'ramp': ['#07060a', '#0b0a0f', '#100f15', '#16151c', '#1c1b24', '#24232d', '#2d2c38', '#373644'], 'pat': 'plain', 'noise': 0.1},
    'gl': {'ramp': ['#a07418', '#bd8c20', '#d8a62c', '#ecbf3c', '#f8d458', '#ffe47c', '#fff0a4', '#fffacc'], 'pat': 'plain', 'noise': 0.1, 'glow': True},
}
P = {'k': '#0f121a'}


def claw(stage):
    """左のはさみ（右は鏡）。前の腕・手首・動かない指・動く指"""
    g = 1.0 if stage < 1 else 1.4
    return [
        Box('arm_l', 'claw_l', [-4.2, 1.4, -8.0 - g], [-2.4, 3.6, -3.6], 'ro'),
        Box('hand_l', 'claw_l', [-5.6 - g * 0.5, 1.0, -11.6 - g], [-1.6, 4.4, -7.8 - g], 'ro'),
        Box('finger1_l', 'claw_l', [-5.6 - g * 0.5, 1.4, -15.0 - g * 2], [-3.8, 3.2, -11.6 - g], 'sh'),
        Box('finger2_l', 'claw_l', [-3.4, 1.4, -15.0 - g * 2], [-1.6, 3.2, -11.6 - g], 'sh'),
    ]


def keeper(stage=0):
    eyes = [(0, 0, 'gl', 5)]
    sp = stage >= 1
    b = [
        # 殻（下の渦・中の渦・先端）
        Box('whorl1', 'shell', [-7, 2, -3], [7, 11, 9], 'sh'),
        Box('whorl1_rim', 'shell', [-7.6, 6.2, -3.4], [7.6, 7, 9.6], 'sh'),
        Box('whorl2', 'shell', [-5, 11, -1], [4.4, 16, 7], 'sh', rot=[0, 28, 6], pivot=[0, 11, 3]),
        Box('whorl2_rim', 'shell', [-5.5, 13, -1.4], [4.9, 13.8, 7.4], 'sh', rot=[0, 28, 6], pivot=[0, 11, 3]),
        Box('apex', 'shell', [-2.4, 16, 0.4], [2, 20, 4.6], 'sh', rot=[0, 56, 10], pivot=[0, 16, 2.5]),
        # 殻口の奥
        Box('mouth', 'shell', [-4.2, 3, -3.4], [4.2, 9.6, -2.8], 'hl'),
        # 身（殻口からのぞく）と目の柄
        Box('flesh', 'body', [-3.6, 2.6, -7.4], [3.6, 8, -2.6], 'ro'),
        Box('head', 'body', [-2.6, 5, -9.4], [2.6, 8.4, -6.4], 'ro', decals={'north': [(0, 1, 'gl', 5), (4, 1, 'gl', 5)]}),
        Box('stalk_l', 'body', [-2.2, 8.2, -8.4], [-1.2, 10.8 + (2 if sp else 0), -7.4], 'ro'),
        Box('eye_l', 'body', [-2.6, 10.8 + (2 if sp else 0), -8.8], [-0.8, 12.2 + (2 if sp else 0), -7.0], 'gl'),
    ]
    by = {x.name: x for x in b}
    b += claw(stage)
    if sp:
        b += [Box('spike1', 'shell', [-8.6, 4, 2], [-6.6, 5.4, 3.6], 'sh', rot=[0, 0, 30], pivot=[-7, 4.5, 2.8]),
              Box('spike2', 'shell', [6.6, 8, 4], [8.6, 9.4, 5.6], 'sh', rot=[0, 0, -30], pivot=[7, 8.5, 4.8]),
              Box('spike3', 'shell', [-1, 10, 8.4], [1, 11.4, 10.8], 'sh', rot=[30, 0, 0], pivot=[0, 10.5, 8.6]),
              Box('crack1', 'shell', [-0.4, 2.2, -3.2], [0.4, 8, -3.0], 'gl'),
              Box('crack2', 'shell', [-7.1, 7, 0], [-6.9, 10.8, 1], 'gl'),
              Box('crack3', 'shell', [6.9, 4, 3], [7.1, 8.6, 4], 'gl')]
    if stage >= 2:
        # 上の渦が割れて浮く
        b = [x for x in b if x.name not in ('whorl2', 'whorl2_rim', 'apex')]
        b += [Box('whorl2', 'shell', [-5, 11, -1], [4.4, 13.4, 7], 'sh', decals={'up': [(x, 4, 'gl', 4) for x in (2, 3, 4, 5)]}),
              Box('whorl2_top', 'shell', [-5, 17, -3], [3.4, 20.4, 5], 'sh', rot=[10, 0, 24], pivot=[0, 13, 3]),
              Box('apex', 'shell', [-2.4, 23, -1], [2, 27, 3.2], 'sh', rot=[0, 0, 40], pivot=[0, 13, 3])]
    by = {x.name: x for x in b}
    for src, nm, bone in (('arm_l', 'arm_r', 'claw_r'), ('hand_l', 'hand_r', 'claw_r'), ('finger1_l', 'finger1_r', 'claw_r'),
                          ('finger2_l', 'finger2_r', 'claw_r'), ('stalk_l', 'stalk_r', 'body'), ('eye_l', 'eye_r', 'body')):
        b.append(mirror(by[src], nm, bone))
    if stage >= 2:
        r = [x for x in b if x.name == 'finger2_r'][0]
        r.frm[2] = -13.4 - 2.8
        b.append(Box('tip_r', 'claw_r', [1.4, 5.4, -20], [3.2, 7.2, -17], 'sh', rot=[0, 0, -26], pivot=[2, 3, -14]))
    return b


if __name__ == '__main__':
    out = Path(sys.argv[1])
    for st, k in ((0, 1.0), (1, 0.82), (2, 0.66)):
        nm = f'abyss_white_shell_keeper_s{st + 1}'
        d = out / nm
        d.mkdir(parents=True, exist_ok=True)
        mats, pal = darken(MATS, P, k)
        r = build(keeper(st), mats, BONES, d / f'{nm}_F.geo.json', d / f'{nm}_F.png', 1,
                  f'geometry.{nm}_lowpoly', glow_png=d / f'{nm}_glow.png')
        print(nm, r)
