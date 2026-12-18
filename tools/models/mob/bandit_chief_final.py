# -*- coding: utf-8 -*-
"""野盗の頭目（bandit_chief）の清書（12/02）。野盗・弓手の仲間で、骨は 1.2 倍（体の高さ 38 単位）。
  python -I tools/models/mob/bandit_chief_final.py <出力フォルダ>
描く倍率 1.0（1 単位 = 1 画素）。前は -Z、左は +X。光る所はない。
形: 一回り大きく肩幅が広い / 角の片方が折れた古い鉄の兜 / 右目の眼帯と顎ひげ（覆面の子分と顔で分ける）/
右肩だけ大きな岩殻の板（2 枚重ね）/ 胸に斜めに打ち付けた鉄板（鋲）/ 狼の毛皮の肩掛け / 赤い腰帯と垂れ（頭目の印）/
右手に両手持ちの大きな手斧（三日月の刃）。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bandit_rough as R  # noqa: E402
from mobkit import Box, mirror, build  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/bandit_chief_lowpoly.geo.json'

MATS = dict(R.MATS)
MATS['mk'] = dict(R.MATS['mk'], pat='plain', noise=0.3)
MATS['rk'] = {'ramp': ['#2a2620', '#38332a', '#474035', '#574e41', '#685d4d', '#7a6d5a', '#8c7e68', '#9e9077'], 'pat': 'stone'}
MATS['bn'] = {'ramp': ['#6e6450', '#837860', '#988c72', '#aca084', '#beb396', '#cec4a8', '#dcd3b9', '#e8e0c8'], 'pat': 'plain', 'noise': 0.5}
MATS['wf'] = {'ramp': ['#232220', '#2f2d2a', '#3c3a36', '#4a4743', '#585550', '#67635e', '#77736d', '#88837d'], 'pat': 'hair'}

P = {
    'e': '#c4cacf', 'n': '#1a1c20', 'm': '#3a3e44', 'u': '#6a3a22', 'w': '#4a301f', 'k': '#23160e',
    'o': '#8c9298',  # 鋲
    'c': '#1c1a16',  # 岩殻の割れ目
    'r': '#6e2018', 'a': '#615035', 'b': '#98865c',
}

# 顔（10×10）: 0 行目は兜の影。左目は睨み、右目は眼帯（革の帯が斜めに渡る）。口は顎ひげの箱が隠す
FACE = ([(x, 0, 'sk', 0) for x in range(10)] +
        [(1, 2, 'hr', 3), (2, 2, 'hr', 3), (3, 3, 'hr', 3),
         (1, 4, 'ey', 2), (2, 4, 'ey', 0), (3, 4, 'ey', 2),
         (4, 5, 'sk', 1), (5, 5, 'sk', 2), (4, 6, 'sk', 1), (5, 6, 'sk', 1)] +
        [(6, 3, 'bt', 2), (7, 3, 'bt', 1), (8, 3, 'bt', 2), (6, 4, 'bt', 1), (7, 4, 'bt', 0), (8, 4, 'bt', 1),
         (6, 5, 'bt', 2), (7, 5, 'bt', 2), (8, 5, 'bt', 1),
         (9, 2, 'bt', 3), (5, 2, 'bt', 3), (4, 1, 'bt', 3), (3, 1, 'bt', 3), (2, 1, 'bt', 3), (1, 1, 'bt', 3), (0, 1, 'bt', 3)])

LR = {'leg_l': 'leg_r', 'left_arm': 'right_arm', 'left_forearm': 'right_forearm', 'offhand': 'weapon'}


def model():
    b = [
        Box('leg_l', 'leg_l', [0.1, 4.2, -2.4], [4.7, 14.4, 2.4], 'pn'),
        Box('boot_l', 'leg_l', [-0.1, 0, -2.8], [4.9, 4.6, 2.7], 'bt'),
        Box('cuff_l', 'leg_l', [-0.3, 3.8, -3.0], [5.1, 5.6, 2.9], 'wf'),
        Box('torso', 'body', [-4.8, 14.4, -2.4], [4.8, 28.8, 2.4], 'lt'),
        Box('sash', 'body', [-5.1, 14.2, -2.8], [5.1, 16.6, 2.8], 'mk'),
        Box('sash_tail', 'body', [2.4, 9.6, -3.2], [4.4, 14.6, -2.8], 'mk', rot=[0, 0, -8], pivot=[3.4, 14.4, -3.0]),
        Box('chest_plate', 'body', [-3.4, 19.4, -3.0], [2.8, 25.4, -2.4], 'ir', rot=[0, 0, 7], pivot=[-0.3, 22.4, -2.7]),
        Box('mantle', 'body', [-5.6, 25.4, -3.0], [5.6, 29.6, 3.4], 'wf'),
        Box('mantle_back', 'body', [-5.2, 18.0, 2.4], [5.2, 25.4, 3.4], 'wf'),
        Box('sleeve_l', 'left_arm', [4.8, 19.6, -1.8], [8.2, 28.8, 1.8], 'sh'),
        Box('fur_l', 'left_arm', [4.4, 25.2, -2.6], [8.8, 29.8, 2.6], 'wf'),
        Box('fore_l', 'left_forearm', [4.9, 12.0, -1.7], [8.1, 20.2, 1.7], 'sk'),
        Box('bracer_l', 'left_forearm', [4.75, 13.4, -1.85], [8.25, 18.2, 1.85], 'lt'),
        # 右肩の岩殻の板（大小 2 枚）
        Box('rock_big', 'right_arm', [-10.0, 25.0, -3.6], [-4.4, 31.0, 3.6], 'rk', rot=[0, 0, 16], pivot=[-6.0, 28.0, 0]),
        Box('rock_small', 'right_arm', [-9.6, 22.0, -3.0], [-5.6, 25.6, 3.0], 'rk', rot=[0, 0, 26], pivot=[-6.0, 25.0, 0]),
        Box('head', 'head', [-4.8, 28.8, -4.8], [4.8, 38.4, 4.8], 'sk', decals={'north': FACE}),
        Box('beard', 'head', [-3.8, 27.0, -5.4], [3.8, 32.0, -4.6], 'fr'),
        Box('beard_tip', 'head', [-2.2, 25.4, -5.3], [2.2, 27.2, -4.7], 'fr'),
        Box('hair_back', 'head', [-4.9, 31.6, 4.5], [4.9, 36.0, 4.95], 'fr'),
        # 古い鉄の兜と角（左は曲がった 2 節、右は折れた根元）
        Box('helm', 'head', [-5.2, 36.0, -5.2], [5.2, 40.2, 5.2], 'ir'),
        Box('helm_band', 'head', [-5.4, 35.6, -5.4], [5.4, 36.8, 5.4], 'lt'),
        Box('helm_ridge', 'head', [-0.7, 40.0, -5.4], [0.7, 41.2, 5.4], 'ir'),
        Box('horn_l1', 'head', [5.0, 37.0, -1.1], [8.6, 39.2, 1.1], 'bn', rot=[0, 0, 22], pivot=[5.0, 38.0, 0]),
        Box('horn_l2', 'head', [7.4, 38.4, -0.85], [9.4, 41.4, 0.85], 'bn', rot=[0, 0, 4], pivot=[8.0, 39.0, 0]),
        Box('horn_l3', 'head', [8.4, 40.6, -0.55], [9.8, 43.2, 0.55], 'bn', rot=[0, 0, -16], pivot=[8.8, 41.0, 0]),
        Box('horn_r', 'head', [-7.4, 37.2, -1.1], [-5.0, 39.4, 1.1], 'bn', rot=[0, 0, -18], pivot=[-5.0, 38.2, 0]),
        # 右手の大きな手斧（柄は前へ、三日月の刃は先で上下へ張る）
        Box('haft', 'weapon', [-7.2, 12, -12], [-6, 13.2, 3.6], 'wd'),
        Box('haft_wrap', 'weapon', [-7.35, 11.85, -2.6], [-5.85, 13.35, 2], 'lt'),
        Box('axe_cheek', 'weapon', [-7.4, 10.6, -12.4], [-5.8, 14.6, -8.8], 'ir'),
        Box('axe_blade', 'weapon', [-7, 6, -15.6], [-6.2, 19.2, -12.4], 'ir'),
        Box('axe_horn_u', 'weapon', [-7, 17.6, -17], [-6.2, 20.4, -14.6], 'ir', rot=[-24, 0, 0], pivot=[-6.6, 18.6, -14.6]),
        Box('axe_horn_d', 'weapon', [-7, 4.8, -17], [-6.2, 7.6, -14.6], 'ir', rot=[24, 0, 0], pivot=[-6.6, 6.6, -14.6]),
        Box('axe_back', 'weapon', [-7.1, 11.2, -8.8], [-6.1, 14, -7.4], 'ir'),
    ]
    by = {x.name: x for x in b}
    by['chest_plate'].art = {'north': (['o....o', '......', '..u...', '......', '...u..', 'o....o'], P, '')}
    by['sash'].tiles = [(('north', 'south', 'east', 'west'), ['.r..'], P, '', 1)]
    by['rock_big'].art = {f: (['......', '..c...', '...c..', '...cc.', '....c.', '......'], P, '') for f in ('east', 'west', 'north', 'south')}
    by['rock_small'].art = {f: (['....', '.c..', '..c.', '....'], P, '') for f in ('east', 'west')}
    by['horn_l3'].tiles = [(('north', 'south', 'east', 'west'), ['a'], P, '', 0)]
    by['helm'].tiles = [(('north', 'south', 'east', 'west'), ['..o...'], P, '', 1)]
    by['helm'].art = {'north': (['..........', '....u.....', '..........', '..........'], P, '')}
    blade = ['eee'] + ['eem'] * 3 + ['emm'] * 2 + ['nmm'] + ['emm'] * 2 + ['eem'] * 3 + ['eee']
    by['axe_blade'].art = {f: (blade if f == 'east' else [x[::-1] for x in blade], P, '') for f in ('east', 'west')}
    by['axe_blade'].art['north'] = (['e'] * 13, P, '')
    by['haft'].tiles = [(('east', 'west', 'up', 'down'), ['......wk'], P, '', 0)]
    by['bracer_l'].tiles = [(('north', 'south', 'east', 'west'), ['k.'], P, '', 1)]
    pairs = ('leg_l', 'boot_l', 'cuff_l', 'sleeve_l', 'fore_l', 'bracer_l')
    b += [mirror(x, x.name[:-2] + '_r', LR.get(x.bone, x.bone)) for x in b if x.name in pairs]
    return b


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    r = build(model(), MATS, BONES, out / 'bandit_chief_F.geo.json', out / 'bandit_chief_F.png', 1,
              'geometry.bandit_chief_lowpoly')
    print(r)
