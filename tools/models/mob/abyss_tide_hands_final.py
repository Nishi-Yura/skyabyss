# -*- coding: utf-8 -*-
"""潮の手（abyss_tide_hands）の箱の模型（12/03、abyss_* の 8 体目）。
  python -I tools/models/mob/abyss_tide_hands_final.py <作業フォルダ>
  → <作業フォルダ>/abyss_tide_hands_s{1,2,3}/abyss_tide_hands_s{n}_F.{geo.json,png}・_glow.png
潮の層の罠。足もとの水たまりから四本の手が伸びて足を掴む（ラフ A「五指の手」）。前は -Z、1 単位 = 1 画素。骨は今の geo のまま
（root > pool > a1 / a2 / a3 / a4。a1..a4 の軸は水たまりの上、腕の根もと）。
形 1（s1）: 平たい水たまりに沈んだ四本の腕・手首の先に五本の指（親指は横）・濡れた青緑の肌。
形 2（s2・歪み）: 暗く・腕が長くなり指も長くなる・爪と手首の割れ目が光る・水たまりの縁に泡の粒。
形 3（s3・崩れ）: 腕の一本が途中で切れて手が浮き、別の一本は指が欠ける。割れ目が光る。
色: 濡れた肌（青みの緑灰）/ 水（深い青）/ 光るのは爪と割れ目だけ（冷たい水色）。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror, build, darken  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/abyss_tide_hands_s1_lowpoly.geo.json'

MATS = {
    'sk': {'ramp': ['#3b5a5e', '#476b6f', '#547c80', '#628d90', '#729ea0', '#84afb0', '#98c0bf', '#aed0ce'], 'pat': 'plain', 'noise': 0.3},
    'wt': {'ramp': ['#0e2a45', '#123556', '#174268', '#1d507a', '#255f8c', '#2f6f9c', '#3b80ac', '#4a92bc'], 'pat': 'plain', 'noise': 0.35},
    'dk': {'ramp': ['#07121a', '#0a1822', '#0e202c', '#122836', '#183141', '#1e3b4d', '#264658', '#305264'], 'pat': 'plain', 'noise': 0.1},
    'gl': {'ramp': ['#6fa9c4', '#84bcd4', '#9ccfe3', '#b4e0ee', '#c9eef8', '#dcf7fc', '#eefcff', '#ffffff'], 'pat': 'plain', 'noise': 0.1, 'glow': True},
}
P = {'k': '#0f121a'}

# 腕: 軸の位置（骨 a1..a4 の pivot に合わせる）・高さ・指の長さ・向き（Y 回転）
ARMS = [('a1', -6.0, 1.0, 15, 20), ('a2', 5.5, 3.0, 12, 100), ('a3', -1.5, -6.5, 10, 200), ('a4', 6.0, -5.0, 14, 300)]


def fan_rot(rot, z):
    return [0, rot, z]


def hand(bone, cx, cz, h, rot, stage, broken=False, floating=False, fl=0):
    """一本の腕。(cx, cz) の水たまりから高さ h まで。指は ±X 方向へ開く（rot は軸まわりの向き）"""
    r = [0, rot, 0]
    pv = [cx, 0, cz]
    L = 3.0 if stage < 1 else 4.0
    bx = []

    def B(name, a, b, mat, rr=None, pvv=None, **kw):
        bx.append(Box(f'{bone}_{name}', bone, [cx + a[0], a[1], cz + a[2]], [cx + b[0], b[1], cz + b[2]], mat,
                      rot=rr if rr else r, pivot=pvv if pvv else pv, **kw))

    if not floating:
        B('arm', (-1.2, 0.6, -1.0), (1.2, h, 1.0), 'sk')
        B('wrist', (-1.5, h, -1.3), (1.5, h + 1.2, 1.3), 'sk')
        y0 = h + 1.2
    else:
        y0 = fl
    B('palm', (-2.0, y0, -1.3), (2.0, y0 + 2.6, 1.3), 'sk')
    nf = 4 - (1 if broken else 0)
    for i in range(nf):
        x = -1.9 + i * 1.3
        tr = L - (0.6 if i in (0, 3) else 0)
        fan = [0, 0, (-22 + i * 15 + (7 if broken else 0))]
        ppv = [cx, y0 + 2.6, cz]
        B(f'f{i}', (x, y0 + 2.6, -0.5), (x + 0.8, y0 + 2.6 + tr, 0.5), 'sk', rr=fan_rot(rot, fan[2]), pvv=ppv)
        B(f'n{i}', (x, y0 + 2.6 + tr, -0.5), (x + 0.8, y0 + 3.2 + tr, 0.5), 'gl' if stage >= 1 else 'sk', rr=fan_rot(rot, fan[2]), pvv=ppv)
    B('thumb', (2.0, y0 + 0.6, -0.5), (4.0 + (0.8 if stage >= 1 else 0), y0 + 1.4, 0.5), 'sk')
    if stage >= 1 and not floating:
        B('crack', (-0.4, h - 3, -1.05), (0.4, h + 0.9, -0.95), 'gl')
    return bx


def hands(stage=0):
    b = [Box('pool', 'pool', [-12, 0, -12], [12, 0.8, 12], 'wt'),
         Box('pool_in', 'pool', [-9, 0.8, -9], [9, 1.2, 9], 'dk')]
    if stage >= 1:
        b += [Box('bub1', 'pool', [-10.4, 0.8, 5], [-9, 2.2, 6.4], 'wt'), Box('bub2', 'pool', [8, 0.8, -7], [9.6, 2.6, -5.4], 'wt')]
    for k, (bone, cx, cz, h, rot) in enumerate(ARMS):
        hh = h + (3 if stage >= 1 else 0)
        if stage >= 2 and bone == 'a2':
            # 途中で切れた腕: 低い切り株と浮く手
            b.append(Box('a2_stump', 'a2', [cx - 1.2, 0.6, cz - 1.0], [cx + 1.2, 4, cz + 1.0], 'sk', rot=[0, rot, 0], pivot=[cx, 0, cz]))
            b.append(Box('a2_cut', 'a2', [cx - 0.6, 3.9, cz - 1.05], [cx + 0.6, 4.1, cz - 0.95], 'gl'))
            b += hand(bone, cx, cz, hh, rot, stage, floating=True, fl=hh + 3)
            continue
        b += hand(bone, cx, cz, hh, rot, stage, broken=(stage >= 2 and bone == 'a4'))
    return b


if __name__ == '__main__':
    out = Path(sys.argv[1])
    for st, k in ((0, 1.0), (1, 0.82), (2, 0.66)):
        nm = f'abyss_tide_hands_s{st + 1}'
        d = out / nm
        d.mkdir(parents=True, exist_ok=True)
        mats, pal = darken(MATS, P, k)
        r = build(hands(st), mats, BONES, d / f'{nm}_F.geo.json', d / f'{nm}_F.png', 1,
                  f'geometry.{nm}_lowpoly', glow_png=d / f'{nm}_glow.png')
        print(nm, r)
