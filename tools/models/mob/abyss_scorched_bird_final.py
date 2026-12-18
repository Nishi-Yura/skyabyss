# -*- coding: utf-8 -*-
"""焦げた鳥の影（abyss_scorched_bird）の箱の模型（12/03、abyss_* の 7 体目）。
  python -I tools/models/mob/abyss_scorched_bird_final.py <作業フォルダ>
  → <作業フォルダ>/abyss_scorched_bird_s{1,2,3}/abyss_scorched_bird_s{n}_F.{geo.json,png}・_glow.png
余燼の層の鳥。上を回り、獲物の足もとへ影を落として急降下する（ラフ A「広げた翼」）。前は -Z、左は -X、1 単位 = 1 画素。骨は今の geo のまま
（root > body > head / wing_l / wing_r / tail / leg_l / leg_r）。
形 1（s1）: 炭のように焦げた黒い鳥・広げた翼（風切り羽を階段のように並べ、羽先が熾）・扇の尾・短い鉤の嘴・眼が熾。
形 2（s2・歪み）: 暗く・翼と胴に光る割れ目・尾の羽が 1 枚欠ける・眼が大きくなる。
形 3（s3・崩れ）: 左翼の外側の羽が千切れて浮き、嘴が欠け、胴が割れて光る。
色: 炭（青みの黒）/ 熾の茶 / 光るのは眼・羽先・割れ目だけ（熾の橙）。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror, build, darken  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/abyss_scorched_bird_s1_lowpoly.geo.json'

MATS = {
    'ch': {'ramp': ['#0c0b10', '#14131a', '#1c1b24', '#25232e', '#2f2d3a', '#3a3746', '#464253', '#534f61'], 'pat': 'plain', 'noise': 0.3},
    'em': {'ramp': ['#3a1d12', '#4b2616', '#5e311b', '#733d22', '#8a4b29', '#a05c30', '#b86f38', '#d0853f'], 'pat': 'plain', 'noise': 0.25},
    'hl': {'ramp': ['#030304', '#050508', '#08080c', '#0b0b11', '#0f0f17', '#14141d', '#1a1a25', '#21212e'], 'pat': 'plain', 'noise': 0.1},
    'gl': {'ramp': ['#96300f', '#b8441a', '#d85a22', '#ee7a2c', '#fb9a3c', '#ffb85a', '#ffd47e', '#ffeaa8'], 'pat': 'plain', 'noise': 0.1, 'glow': True},
}
P = {'k': '#0f121a'}

# 左翼の羽（階段）: (名前, x の外端, z の前, z の後ろ, y)
FEATH = [('f1', -8.4, 1.6, 3.4, 5.40), ('f2', -10.6, 0.4, 2.0, 5.45), ('f3', -12.8, -0.8, 0.8, 5.50), ('f4', -14.8, -1.8, -0.2, 5.55)]


def bird(stage=0):
    eyes = [(0, 1, 'gl', 5), (2, 1, 'gl', 5)] if stage < 1 else [(0, 0, 'hl', 0), (0, 1, 'gl', 5), (2, 0, 'hl', 0), (2, 1, 'gl', 5), (1, 0, 'hl', 0)]
    b = [
        Box('body', 'body', [-2.4, 3.2, -3], [2.4, 7, 3.4], 'ch'),
        Box('chest', 'body', [-1.6, 3.6, -3.6], [1.6, 6, -2.8], 'em'),
        Box('head', 'head', [-1.6, 5.8, -5.6], [1.6, 8.6, -2.6], 'ch', decals={'north': eyes}),
        Box('beak', 'head', [-0.6, 6.4, -7.6 if stage < 2 else -6.6], [0.6, 7.6, -5.6], 'em'),
        Box('leg_l', 'leg_l', [-1.4, 0.6, -0.8], [-0.4, 3.4, 0.2], 'em'),
        Box('foot_l', 'leg_l', [-1.8, 0, -1.8], [-0.2, 0.8, 0.4], 'em'),
        Box('tail_c', 'tail', [-0.8, 3.8, 3], [0.8, 4.4, 9.6], 'ch'),
        Box('tail_l', 'tail', [-2.6, 3.8, 3.2], [-0.9, 4.4, 8.4], 'ch'),
        Box('arm_l', 'wing_l', [-6.4, 5.0, -1.6], [-1.2, 6.2, 1.6], 'ch'),
    ]
    by = {x.name: x for x in b}
    for nm, xo, zf, zb, y in FEATH:
        if stage >= 2 and nm in ('f3', 'f4'):
            continue
        b.append(Box(nm + '_l', 'wing_l', [xo, y, zf], [-6.0, y + 0.5, zb], 'ch'))
        b.append(Box(nm + '_tip_l', 'wing_l', [xo, y, zf], [xo + 1.0, y + 0.5, zb], 'gl' if nm in ('f3', 'f4', 'f2') else 'em'))
    if stage >= 1:
        by['body'].decals = {'up': [(x, y, 'gl', 3) for x, y in ((1, 1), (2, 2), (3, 3), (3, 4), (2, 5))]}
        b = [x for x in b if x.name != 'tail_l']
        b.append(Box('tail_l', 'tail', [-2.0, 3.8, 3.2], [-0.9, 4.4, 6.4], 'ch'))
    if stage >= 2:
        # 千切れた外側の羽が浮く
        b += [Box('shard1_l', 'wing_l', [-16.4, 7.4, -2.0], [-12.0, 7.9, -0.4], 'ch', rot=[0, 18, 22], pivot=[-8, 5.6, 0]),
              Box('shard1_tip_l', 'wing_l', [-17.4, 7.4, -2.0], [-16.4, 7.9, -0.4], 'gl', rot=[0, 18, 22], pivot=[-8, 5.6, 0]),
              Box('shard2_l', 'wing_l', [-12.0, 8.6, 1.2], [-9.4, 9.1, 2.6], 'em', rot=[10, -14, 30], pivot=[-8, 5.6, 0])]
        b.append(Box('crack_body', 'body', [-0.4, 3.2, -3.2], [0.4, 7.2, -3.0], 'gl'))
    by = {x.name: x for x in b}
    for src in list(by):
        if src.endswith('_l') and src not in ('leg_l', 'foot_l'):
            bone = 'wing_r' if by[src].bone == 'wing_l' else by[src].bone
            b.append(mirror(by[src], src[:-2] + '_r', bone))
    b.append(mirror(by['leg_l'], 'leg_r', 'leg_r'))
    b.append(mirror(by['foot_l'], 'foot_r', 'leg_r'))
    return b


if __name__ == '__main__':
    out = Path(sys.argv[1])
    for st, k in ((0, 1.0), (1, 0.82), (2, 0.66)):
        nm = f'abyss_scorched_bird_s{st + 1}'
        d = out / nm
        d.mkdir(parents=True, exist_ok=True)
        mats, pal = darken(MATS, P, k)
        r = build(bird(st), mats, BONES, d / f'{nm}_F.geo.json', d / f'{nm}_F.png', 1,
                  f'geometry.{nm}_lowpoly', glow_png=d / f'{nm}_glow.png')
        print(nm, r)
