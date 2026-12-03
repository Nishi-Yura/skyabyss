# -*- coding: utf-8 -*-
"""避雷の像（abyss_lightning_idol）の箱の模型（12/03、abyss_* の 4 体目）。
  python -I tools/models/mob/abyss_lightning_idol_final.py <作業フォルダ>
  → <作業フォルダ>/abyss_lightning_idol_s{1,2,3}/abyss_lightning_idol_s{n}_F.{geo.json,png}・_glow.png
雷の層の像。両腕を上げて雷を集め、予告の光の後に落とす（ラフ A「角柱の像」）。前は -Z、1 単位 = 1 画素。骨は今の geo のまま
（root > body > head / arm_l / arm_r / leg_l / leg_r。台は root）。
形 1（s1）: 凝灰を角に切った人型の像・台・胸に雷の筋（光る）・頭上に避雷の棒（先が光る）・銅の肩当てと帯。
形 2（s2・歪み）: 暗く・胸の筋が割れ目になって増える・棒が三つ叉に増える・眼が大きな穴。
形 3（s3・崩れ）: 頭の上半分が割れて浮き、棒の先が離れて浮き、右の前腕が欠けて浮く。胸が裂けて光る。
色: 凝灰（青みのくすんだ灰）/ 銅（錆びた緑青）/ 光るのは胸の筋・眼・棒の先だけ。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror, build, darken  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/abyss_lightning_idol_s1_lowpoly.geo.json'

MATS = {
    'tf': {'ramp': ['#3f4247', '#4c5056', '#5a5e65', '#696d75', '#797d86', '#898d97', '#999da7', '#a9adb7'], 'pat': 'plain', 'noise': 0.3},
    'cu': {'ramp': ['#2f4a3d', '#3b5c4b', '#48705b', '#58846c', '#6a987d', '#7dac90', '#92c0a4', '#a8d4b8'], 'pat': 'plain', 'noise': 0.25},
    'hl': {'ramp': ['#05060a', '#080a10', '#0b0e15', '#0f121a', '#141822', '#1a1f2b', '#222836', '#2b3242'], 'pat': 'plain', 'noise': 0.1},
    'gl': {'ramp': ['#7aa0c8', '#92b8dc', '#aacce8', '#bedcf2', '#d0e8fa', '#e2f2fe', '#f0f9ff', '#ffffff'], 'pat': 'plain', 'noise': 0.1, 'glow': True},
}
P = {'k': '#0f121a'}

# 胸板の北の面（6 x 7）の雷の筋。段が進むと割れ目が増える
BOLT = [(3, 0), (2, 1), (3, 2), (2, 3), (3, 4), (2, 5), (3, 6)]
BOLT2 = BOLT + [(4, 2), (1, 3), (4, 5)]
BOLT3 = BOLT2 + [(1, 5), (5, 3)]


def idol(stage=0):
    bolt = (BOLT, BOLT2, BOLT3)[stage]
    eyes = [(1, 2, 'gl', 6), (4, 2, 'gl', 6)] if stage < 1 else [(0, 1, 'hl', 0), (1, 1, 'hl', 0), (0, 2, 'hl', 0), (1, 2, 'gl', 6), (4, 1, 'hl', 0), (5, 1, 'hl', 0), (5, 2, 'hl', 0), (4, 2, 'gl', 6)]
    b = [
        Box('pedestal', 'root', [-6, 0, -5], [6, 2, 5], 'tf'),
        Box('leg_l', 'leg_l', [-4, 2, -2], [-0.2, 12, 2], 'tf'),
        Box('knee_l', 'leg_l', [-4.3, 6, -2.3], [-0.2, 7.2, 2.3], 'cu'),
        Box('torso', 'body', [-4.2, 12, -2.4], [4.2, 23, 2.4], 'tf'),
        Box('belt', 'body', [-4.4, 12, -2.6], [4.4, 13.4, 2.6], 'cu'),
        Box('chest', 'body', [-3, 15, -3.2], [3, 22, -2.4], 'tf', decals={'north': [(x, y, 'gl', 5) for x, y in bolt]}),
        Box('arm_l', 'arm_l', [-7.8, 13, -1.8], [-4.4, 22, 1.8], 'tf'),
        Box('pauldron_l', 'arm_l', [-8.6, 21, -2.6], [-4, 23.6, 2.6], 'cu'),
        Box('head', 'head', [-3, 23.6, -3], [3, 29.6, 3], 'tf', decals={'north': eyes}),
        Box('helm_band', 'head', [-3.3, 27.6, -3.3], [3.3, 28.8, 3.3], 'cu'),
        Box('rod', 'head', [-0.5, 29.6, -0.5], [0.5, 35, 0.5], 'cu'),
        Box('rod_tip', 'head', [-1, 35, -1], [1, 37, 1], 'gl'),
    ]
    by = {x.name: x for x in b}
    if stage >= 1:
        b += [Box('prong_l', 'head', [-3.2, 31.6, -0.4], [-2.2, 35.6, 0.4], 'cu', rot=[0, 0, 22], pivot=[-1.4, 31, 0]),
              Box('prong_tip_l', 'head', [-4.6, 35.4, -0.7], [-3.4, 37, 0.7], 'gl', rot=[0, 0, 22], pivot=[-1.4, 31, 0])]
    if stage >= 2:
        b = [x for x in b if x.name not in ('head', 'helm_band', 'rod', 'rod_tip', 'prong_l', 'prong_tip_l')]
        b += [Box('head', 'head', [-3, 23.6, -3], [3, 26.6, 3], 'tf', decals={'north': [(0, 0, 'hl', 0), (0, 1, 'gl', 6), (1, 0, 'hl', 0), (4, 0, 'hl', 0), (5, 0, 'hl', 0), (5, 1, 'gl', 6)]}),
              Box('head_top', 'head', [-3, 29.4, -3], [2.4, 32.4, 3], 'tf', rot=[8, 0, 14], pivot=[0, 27, 0], decals={'down': [(x, 2, 'gl', 4) for x in (1, 2, 3)]}),
              Box('helm_band', 'head', [-3.3, 27, -3.3], [-0.5, 28.2, 3.3], 'cu', rot=[0, 0, 12], pivot=[-1.5, 27, 0]),
              Box('rod', 'head', [-0.5, 32.6, -0.5], [0.5, 36, 0.5], 'cu', rot=[10, 0, 18], pivot=[0, 29, 0]),
              Box('rod_tip', 'head', [-1.4, 39, -1], [0.6, 41, 1], 'gl', rot=[0, 0, 6], pivot=[0, 29, 0])]
    by = {x.name: x for x in b}
    for src, nm, bone in (('leg_l', 'leg_r', 'leg_r'), ('knee_l', 'knee_r', 'leg_r'), ('arm_l', 'arm_r', 'arm_r'), ('pauldron_l', 'pauldron_r', 'arm_r')):
        if src in by:
            m = mirror(by[src], nm, bone)
            b.append(m)
    if stage >= 2:
        # 右の前腕が欠けて浮く（腕の下半分）
        r = [x for x in b if x.name == 'arm_r'][0]
        r.frm[1] = 17.4
        b.append(Box('hand_r', 'arm_r', [4.4, 11.6, -2.2], [8, 15.2, 1.6], 'tf', rot=[0, 0, 16], pivot=[6, 17, 0]))
    return b


if __name__ == '__main__':
    out = Path(sys.argv[1])
    for st, k in ((0, 1.0), (1, 0.82), (2, 0.66)):
        nm = f'abyss_lightning_idol_s{st + 1}'
        d = out / nm
        d.mkdir(parents=True, exist_ok=True)
        mats, pal = darken(MATS, P, k)
        r = build(idol(st), mats, BONES, d / f'{nm}_F.geo.json', d / f'{nm}_F.png', 1,
                  f'geometry.{nm}_lowpoly', glow_png=d / f'{nm}_glow.png')
        print(nm, r)
