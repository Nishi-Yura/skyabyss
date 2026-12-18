# -*- coding: utf-8 -*-
"""野盗の弓手（bandit_archer）の清書（12/02）。野盗（bandit_final.py）と同じ体の比率と色の仲間で、狩人の装い。
  python -I tools/models/mob/bandit_archer_final.py <出力フォルダ>
描く倍率 1.0（1 単位 = 1 画素）。前は -Z、左は +X。光る所はない。
形: 広い二段の編み笠（顔に影）/ 口は出し、首に野盗の赤の首巻き / 左肩だけを覆う草色の外套と背の短い外套 /
背に斜めの矢筒と羽根の矢 3 本（羽根は透ける板）/ 左手（offhand）に D 字の反り弓（回した箱の 4 節と張った弦）/
右手は空（矢を番える手）/ 左の前腕に革の弓懸け / 脛に巻いた脚絆。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bandit_rough as R  # noqa: E402
from mobkit import Box, mirror, build  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/bandit_archer_lowpoly.geo.json'

MATS = dict(R.MATS)
MATS['gr'] = {'ramp': ['#1e2414', '#29311b', '#343e22', '#404b29', '#4c5831', '#59663a', '#677444', '#76834f'], 'pat': 'cloth'}
MATS['fc'] = {'ramp': ['#d8d0bc'] * 8, 'pat': 'clear'}
MATS['sg'] = {'ramp': ['#bdb59f', '#c8c0aa', '#d2cab4', '#dcd4be', '#e2dac6', '#e8e0cc', '#ece6d2', '#f0ead8'], 'pat': 'plain', 'noise': 0}
MATS['mk'] = dict(R.MATS['mk'], pat='plain', noise=0.3)

P = {
    'd': '#3a352d', 'q': '#3e3c2a', 'a': '#615035', 'b': '#98865c', 'k': '#23160e',
    'y': '#6e6128',  # 笠の編み目の陰
    'g': '#2b331c',  # 外套の縫い目
    'w': '#e6dfcc',  # 羽根の白
    'v': '#8a2a1c',  # 羽根の赤い帯
    'n': '#1a1c20',  # 鏃
    'm': '#7c4a33', 'o': '#5a3424',  # 口と鼻の陰
}

# 顔: 0〜1 行目は笠の影、眉は片方だけ上がる、左目を細めて狙う、鼻の影、への字の口、無精髭
FACE = ([(x, 0, 'sk', 0) for x in range(8)] + [(x, 1, 'sk', 1) for x in range(8)] +
        [(1, 2, 'hr', 3), (2, 2, 'hr', 3), (5, 2, 'hr', 3), (6, 2, 'hr', 3)] +
        [(1, 4, 'ey', 2), (2, 4, 'ey', 0), (5, 4, 'sk', 0), (6, 4, 'sk', 0)] +
        [(3, 5, 'sk', 1), (4, 5, 'sk', 2), (2, 6, 'hr', 4), (3, 6, 'sk', 0), (4, 6, 'sk', 0), (5, 6, 'hr', 4),
         (1, 7, 'hr', 5), (3, 7, 'hr', 5), (5, 7, 'hr', 5), (6, 7, 'hr', 5)])

LR = {'leg_l': 'leg_r', 'left_arm': 'right_arm', 'left_forearm': 'right_forearm', 'offhand': 'weapon'}


def _turn(frm, to, c=(11.0, -3.0), c2=(10.0, -0.4)):
    ys = [c2[0] + (v - c[1]) for v in (frm[2], to[2])]
    zs = [c2[1] - (v - c[0]) for v in (frm[1], to[1])]
    return [frm[0], min(ys), min(zs)], [to[0], max(ys), max(zs)]


def model():
    b = [
        Box('leg_l', 'leg_l', [0.1, 3.4, -2], [4, 12, 2], 'pn'),
        Box('boot_l', 'leg_l', [-0.1, 0, -2.4], [4.2, 3.8, 2.3], 'bt'),
        Box('wrap_leg_l', 'leg_l', [-0.15, 3.6, -2.25], [4.15, 8.4, 2.25], 'sh'),
        Box('torso', 'body', [-4, 12, -2], [4, 24, 2], 'sh'),
        Box('jerkin', 'body', [-4.25, 12.6, -2.3], [4.25, 20.6, 2.3], 'lt'),
        Box('belt', 'body', [-4.4, 12.2, -2.6], [4.4, 13.6, 2.6], 'rp'),
        Box('pouch', 'body', [2.4, 10.6, -2.9], [4.4, 13.2, -0.9], 'lt'),
        Box('scarf', 'body', [-4.4, 22.4, -2.7], [4.4, 24.6, 2.7], 'mk'),
        Box('scarf_end', 'body', [-3.2, 18.6, -3.0], [-1.6, 22.6, -2.6], 'mk', rot=[0, 0, 10], pivot=[-2.4, 22.4, -2.8]),
        # 背の短い外套と左肩だけの肩掛け
        Box('cloak', 'body', [-4.8, 15.6, 2.0], [4.8, 24.5, 2.9], 'gr'),
        Box('cloak_sh_l', 'left_arm', [3.7, 19.8, -2.2], [7.5, 24.7, 2.2], 'gr'),
        Box('sleeve_l', 'left_arm', [4, 16.6, -1.5], [7, 24, 1.5], 'sh'),
        Box('fore_l', 'left_forearm', [4.3, 10.2, -1.4], [7.3, 16.8, 1.4], 'sk'),
        Box('bracer_l', 'left_forearm', [4.15, 11.6, -1.55], [7.45, 15.6, 1.55], 'lt'),
        Box('wrap_r', 'right_forearm', [-7.4, 12.4, -1.5], [-4.2, 15.2, 1.5], 'rp'),
        Box('head', 'head', [-4, 24, -4], [4, 32, 4], 'sk', decals={'north': FACE}),
        Box('hair', 'head', [-4.2, 29.6, -1.2], [4.2, 31.6, 4.2], 'hr'),
        Box('hair_back', 'head', [-4.2, 25.4, 3.9], [4.2, 29.6, 4.3], 'hr'),
        Box('hair_side_l', 'head', [3.9, 27.4, -0.6], [4.3, 29.6, 3.9], 'hr'),
        # 編み笠（広く浅い二段）と顎の紐
        Box('kasa0', 'head', [-7.4, 31.0, -7.4], [7.4, 31.8, 7.4], 'st'),
        Box('kasa1', 'head', [-4.8, 31.8, -4.8], [4.8, 33.6, 4.8], 'st'),
        Box('kasa2', 'head', [-2.2, 33.6, -2.2], [2.2, 34.4, 2.2], 'st'),
        Box('cord_l', 'head', [4.0, 24.4, -1.4], [4.3, 31.0, -0.8], 'rp'),
        # 背の矢筒（斜め）と矢 3 本
        Box('quiver', 'body', [-1.3, 13.6, 2.9], [1.7, 24.2, 5.3], 'lt', rot=[0, 0, -22], pivot=[0.2, 18.5, 4.1]),
        Box('quiver_rim', 'body', [-1.5, 23.4, 2.7], [1.9, 24.6, 5.5], 'rp', rot=[0, 0, -22], pivot=[0.2, 18.5, 4.1]),
    ]
    for i, (dx, dz, h) in enumerate(((-0.6, 3.6, 4.2), (0.4, 4.3, 3.4), (1.1, 3.7, 3.8))):
        rot = dict(rot=[0, 0, -22], pivot=[0.2, 18.5, 4.1])
        b.append(Box(f'shaft{i}', 'body', [dx - 0.25, 24.2, dz - 0.25], [dx + 0.25, 24.2 + h, dz + 0.25], 'wd', **rot))
        fl = (['ww', 'ww', 'vv', 'ww'], P, '')
        b.append(Box(f'fletch{i}', 'body', [dx - 1.0, 24.2 + h - 3.2, dz], [dx + 1.0, 24.2 + h - 0.1, dz], 'fc',
                     art={'north': fl, 'south': fl}, rim=False, **rot))
    # 左手の反り弓（yz の面に D 字。握り → 2 節ずつ上下へ、先は弦の側へ戻る）
    b += [
        Box('bow_grip', 'offhand', [5.4, 9.3, -3.5], [6.6, 12.7, -2.5], 'lt'),
        Box('bow_u1', 'offhand', [5.55, 12.3, -3.4], [6.45, 16.2, -2.6], 'wd', rot=[-9.7, 0, 0], pivot=[6, 12.5, -3]),
        Box('bow_u2', 'offhand', [5.6, 15.8, -2.8], [6.4, 19.3, -2], 'wd', rot=[-18.4, 0, 0], pivot=[6, 16, -2.4]),
        Box('bow_d1', 'offhand', [5.55, 5.8, -3.4], [6.45, 9.7, -2.6], 'wd', rot=[9.7, 0, 0], pivot=[6, 9.5, -3]),
        Box('bow_d2', 'offhand', [5.6, 2.7, -2.8], [6.4, 6.2, -2], 'wd', rot=[18.4, 0, 0], pivot=[6, 6, -2.4]),
        Box('bow_tip_u', 'offhand', [5.65, 18.6, -1.8], [6.35, 19.6, -1.1], 'bt'),
        Box('bow_tip_d', 'offhand', [5.65, 2.4, -1.8], [6.35, 3.4, -1.1], 'bt'),
        Box('string', 'offhand', [5.9, 3, -1.5], [6.1, 19, -1.3], 'sg', rim=False),
    ]
    # 今の「射る」は左腕を前へ 90° 上げるので、弓は手の中で寝かせておく（腕を上げると縦に立ち、弦が体の側に来る）。
    # 上の弓を握りの真ん中 (y 11, z -3) で X に回す: 上 (+Y) → 前 (-Z)、弦の側 (+Z) → 上 (+Y)。握りの真ん中は (y 10, z -0.4) へ
    for x in b:
        if x.bone == 'offhand':
            x.frm, x.to = _turn(x.frm, x.to)
            if x.pivot:
                x.pivot = _turn(x.pivot, x.pivot)[0]
    by = {x.name: x for x in b}
    by['kasa0'].tiles = [(('north', 'south', 'east', 'west'), ['by'], P, '', 0)]
    by['kasa1'].tiles = [(('north', 'south', 'east', 'west'), ['.y', 'y.'], P, '', 0)]
    by['kasa0'].art = {'up': ([''.join('y' if (x + y) % 3 == 0 else '.' for x in range(15)) for y in range(15)], P, '')}
    by['cloak'].tiles = [(('south',), ['g.g..g.gg.'], P, '', -1)]
    by['cloak_sh_l'].tiles = [(('north', 'south', 'east', 'west'), ['g.g.'], P, '', -1)]
    by['wrap_leg_l'].tiles = [(('north', 'south', 'east', 'west'), ['d...', '.d..', '..d.', '...d'], P, '', 0)]
    by['belt'].tiles = [(('north', 'south', 'east', 'west'), ['ab'], P, '', 0)]
    by['bracer_l'].tiles = [(('north', 'south', 'east', 'west'), ['k.'], P, '', 1)]
    by['quiver'].tiles = [(('north', 'south', 'east', 'west'), ['k'], P, '', 2)]
    by['jerkin'].art = {'north': (['........', '........', '...kk...', '...k....', '...kk...', '...k....', '...kk...', '........'], P, '')}
    pairs = ('leg_l', 'boot_l', 'wrap_leg_l', 'sleeve_l', 'fore_l')
    b += [mirror(x, x.name[:-2] + '_r', LR.get(x.bone, x.bone)) for x in b if x.name in pairs]
    b += [mirror(by[n], n[:-2] + '_r') for n in ('cord_l', 'hair_side_l')]
    return b


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    r = build(model(), MATS, BONES, out / 'bandit_archer_F.geo.json', out / 'bandit_archer_F.png', 1,
              'geometry.bandit_archer_lowpoly')
    print(r)
