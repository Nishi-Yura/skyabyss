# -*- coding: utf-8 -*-
"""野盗（bandit）の清書（12/02、ラフ A 垂れ頭巾を選んでもらった）。
  python -I tools/models/mob/bandit_final.py <出力フォルダ>
ラフからの足し: 頭巾の両脇の継ぎ当てと後ろの縫い目 / 覆面の皺と後ろの結び目 / 左の眉の古傷 /
胴着の縁の縫い目と背の継ぎ当て / 縄の帯のより / 袖口のほつれ / 帯の下の裾の破れ（透ける板）/
左の膝だけの当て布 / 鉈の刃こぼれ・峰・錆・柄の革巻き / 肩掛けの裾のほつれ。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bandit_rough as R  # noqa: E402
from mobkit import Box, build  # noqa: E402

P = {
    'd': '#3a352d',  # 麻の陰
    's': '#a89c7e',  # 縫い糸
    'p': '#77735a',  # 継ぎ当て（少し緑がかった明るい麻）
    'q': '#3e3c2a',  # 継ぎ当ての縫い目
    'k': '#23160e',  # 革の陰
    'r': '#6e2018',  # 覆面の皺
    'n': '#1a1c20',  # 鉄の暗い所・刃こぼれ
    'm': '#3a3e44',  # 峰
    'e': '#c4cacf',  # 刃の縁
    'u': '#6a3a22',  # 錆
    'a': '#615035',  # 縄の暗いより
    'b': '#98865c',  # 縄の明るいより
    'w': '#4a301f',  # 柄の革巻き
    'h': '#5a5345',  # 裾の麻
    'x': '#2c2822',
    't': '#7c7360',  # 胴着の縫い目（控えめ）
}

# 1 行目は頭巾の影、左の眉に古傷
FACE = [(x, 1, 'sk', 0) for x in range(8)] + R.FACE + [(3, 2, 'sk', 7), (3, 3, 'sk', 6)]


def model():
    b = R.rough_a()
    by = {x.name: x for x in b}
    by['head'].decals = {'north': FACE}
    # 頭巾: 両脇に継ぎ当て、後ろに縫い目
    patch = ['......', '......', '.qqqq.', '.qppq.', '.qppq.', '.qqqq.', '......', '......']
    by['hood'].art = {'east': (patch, P, ''), 'west': (patch, P, ''),
                      'south': (['....d....', '....s....', '....d....', '....s....', '....d....', '....s....', '....d....', '....s....'], P, '')}
    by['hood_tail'].art = {'up': (['.....', '..s..', '..d..', '..s..', '.....'], P, '')}
    # 覆面の皺
    by['mask'].tiles = [(('north', 'south', 'east', 'west'), ['..r.....'], P, '', 1)]
    # 胴着の縁の縫い目・背の継ぎ当て
    vs = ['....', 't...', '....'] * 3 + ['t...', 'kkkk']
    by['vest_l'].art = {'north': (vs, P, '')}
    by['vest_r'].art = {'north': ([v[::-1] for v in vs], P, '')}
    by['vest_back'].art = {'south': (['.........', '.........', '.....qqqq', '.....qppq', '.....qqqq', '.........',
                                      '.........', '.........', '.........', '.........', 'kkkkkkkkk'], P, '')}
    # 縄の帯のより
    by['belt'].tiles = [(('north', 'south', 'east', 'west'), ['ab'], P, '', 0)]
    by['knot'].tiles = [(('north', 'south', 'east', 'west'), ['b', 'a'], P, '', 0)]
    # 袖口のほつれ
    for n in ('sleeve_l', 'sleeve_r'):
        by[n].tiles = [(('north', 'south', 'east', 'west'), ['.d.'], P, '', -2),
                       (('north', 'south', 'east', 'west'), ['dxd'], P, '', -1)]
    # 左の膝だけの当て布
    by['leg_l'].art = {'north': (['....', '....', '....', 'qqq.', 'pppq', 'pppq', 'qqq.', '....', '....'], P, '')}
    # 肩掛けの裾のほつれ
    by['cape'].tiles = [(('north', 'south', 'east', 'west'), ['d.dd.d..d.'], P, '', -1)]
    # 鉈: 峰・錆・刃こぼれ
    by['blade'].art = {f: (['mmmmmmmmmm', '......u...', 'eeeeeeneee'], P, '') for f in ('east', 'west')}
    by['blade'].art['up'] = (['m'] * 10, P, '')
    by['blade'].art['down'] = (['e'] * 10, P, '')
    by['blade_belly'].art = {f: (['eeeeee'], P, '') for f in ('east', 'west')}
    by['blade_belly'].art['down'] = (['e'] * 6, P, '')
    by['blade_tip'].art = {f: (['nm', 'ee'], P, '') for f in ('east', 'west')}
    by['grip'].tiles = [(('east', 'west', 'up', 'down'), ['wk'], P, '', 0)]
    # 帯の下の裾の破れ（厚さ 0 の透ける板。'.' は透ける）
    hem = ['hhhhhhhh', 'h.hh.hh.']
    b += [
        Box('hem_f', 'body', [-4, 10.6, -2.25], [4, 12.6, -2.25], 'shc', art={'north': (hem, P, ''), 'south': (hem, P, '')}, rim=False),
        Box('hem_b', 'body', [-4, 10.6, 2.25], [4, 12.6, 2.25], 'shc', art={'north': (hem, P, ''), 'south': (hem, P, '')}, rim=False),
        Box('mask_knot', 'head', [-0.8, 24.8, 4.3], [0.8, 26.4, 4.9], 'mk'),
    ]
    return b


MATS = dict(R.MATS)
MATS['mk'] = dict(R.MATS['mk'], pat='plain', noise=0.3)  # 布の波の模様だと歯に見えた
MATS['shc'] = {'ramp': R.MATS['sh']['ramp'], 'pat': 'clear'}

if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    r = build(model(), MATS, R.BONES, out / 'bandit_F.geo.json', out / 'bandit_F.png', 1, 'geometry.bandit_lowpoly')
    print(r)
