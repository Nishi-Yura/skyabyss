# -*- coding: utf-8 -*-
"""潮招きの大蟹（tide_crab）手本（12/02、参照の水準に合わせて作り直す 1 体目）。
  python -I tools/models/mob/tide_crab_v2.py <出力フォルダ>
名のある強敵（潮）。大ばさみの叩きつけと泡。前は -Z、1 単位 = 2 画素（蜥蜴 v5 と同じ細かさ）。骨は今の geo のまま。
形: 前が上がった平たい甲（前の縁に鋸の棘、背に珊瑚と藤壺）・体より高い片方だけの大ばさみ（招き蟹）・畳んだ小ばさみ・
扇に開いた 4 対の脚（上の節は外へ上がり、膝から地面へ突き刺す）・高い柄の目。
色: 甲は深い潮の青緑（波の模様・明るい縁）/ はさみは珊瑚の朱（先は骨の白、白い歯）/ 腹は生成り。
光る所: 大ばさみの指の内側だけ（招く手の合わせ目が潮の青に光る）。
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box as L, mirror, build  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/tide_crab_lowpoly.geo.json'

MATS = {
    'sh': {'ramp': ['#0c2328', '#12323a', '#18424b', '#1f525b', '#28636b', '#33767c', '#438a8d', '#5aa1a0'], 'noise': 0.25},
    'sd': {'ramp': ['#081a1e', '#0d252b', '#123038', '#183c44', '#1f4851', '#27565e', '#31646b', '#3c7378'], 'noise': 0.25},
    'co': {'ramp': ['#4a160d', '#6a2212', '#8a3018', '#a8401f', '#c05028', '#d26535', '#e07e48', '#eb9a62'], 'noise': 0.25},
    'cr': {'ramp': ['#7a6a52', '#958467', '#ae9d7e', '#c4b493', '#d6c8a8', '#e4d8bb', '#efe6cd', '#f8f2e0'], 'noise': 0.2},
    'dk': {'ramp': ['#05090b', '#0a1013', '#10181c', '#162126', '#1d2a30', '#24343a', '#2c3e45', '#354950'], 'noise': 0.2},
    'cl': {'ramp': ['#000000'] * 8, 'pat': 'clear'},
}

P = {
    'k': '#060b0d', 'd': '#12323a', 'D': '#0c2328', 's': '#33767c', 'S': '#5aa1a0', 'w': '#8fcfc4', 'W': '#cdeee6',
    'c': '#c05028', 'C': '#eb9a62', 'o': '#8a3018', 'b': '#e4d8bb', 'B': '#f8f2e0', 'n': '#958467',
    'g': '#3fe0d0', 'G': '#c8fff6', 'r': '#a8401f',
}

# 甲の脇と前の帯: 潮の波（明るい弧が右へ流れる）
WAVE = ['....WW..', '..WW..w.', '.w.....w', 'w.......']
# 甲の上: 真ん中の H の溝と、左右へ流れる波の列（幅 40 = 20 単位 x 2 画素）
TOP_WAVE = ['..ww......ww......ww....', '.w..w....w..w....w..w...', 'w....w..w....w..w....w..']
# はさみの脇: 生成りの粒の列（瘤）
KNOBS = ['..b...b...', '.bBb.bBb..', '..n...n...', '..........']
# 脚の節: 暗い横縞（先へ向かう帯）
LEG_BAND = ['k', 'd', '.', '.', '.', '.', 'd']


def seg(name, bone, a, b, h, w, mat, **kw):
    """a から b へ伸びる角材（geo の座標）。断面は高さ h・幅 w。Blockbench と同じ回し方（x 反転・ZYX）で向きを合わせる。"""
    dx, dy, dz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
    ln = math.sqrt(dx * dx + dy * dy + dz * dz)
    ux, uy, uz = -dx / ln, dy / ln, dz / ln          # Blockbench の座標での向き
    rb = math.degrees(math.asin(max(-1, min(1, -uz))))
    rc = math.degrees(math.atan2(uy, ux))
    ax = -a[0]                                         # Blockbench の x
    frm = [-(ax + ln), a[1] - h / 2, a[2] - w / 2]
    to = [-ax, a[1] + h / 2, a[2] + w / 2]
    return L(name, bone, frm, to, mat, rot=[0, -rb, rc], pivot=list(a), **kw)


def tl(box, *tiles):
    box.tiles = list(tiles)
    return box


def carapace():
    tilt = dict(rot=[-7, 0, 0], pivot=[0, 14, 0])
    b = [
        # 甲: 前が広く後ろが細い台形。前の半分と後ろの半分、脇は外へ寝かせた板で角を落とす
        tl(L('shell', 'body', [-13.5, 12, -10.5], [13.5, 19.5, 0.5], 'sh', **tilt),
           (('north',), WAVE, P, '', 2)),
        L('shell_back', 'body', [-11, 12, 0], [11, 19, 9.5], 'sh', **tilt),
        tl(L('shell_top', 'body', [-10.5, 19.5, -9.5], [10.5, 22.5, 6.5], 'sh', **tilt), (('up',), TOP_WAVE, P, '', 4)),
        L('crown', 'body', [-6, 22.5, -8], [6, 24.2, 2.5], 'sh', **tilt),
        L('crown2', 'body', [-3, 24.2, -6.5], [3, 25.2, -0.5], 'sh', **tilt),
        # 前の眉: 甲の前の縁がひさしのように張り出す（下に影）
        L('brow', 'body', [-11.5, 17.5, -13], [11.5, 20.5, -10], 'sh', **tilt),
        L('skirt', 'body', [-11.5, 12, 9], [11.5, 17.5, 11.5], 'sd', **tilt),
        L('belly', 'body', [-10, 9.6, -9], [10, 11.6, 8], 'cr', **tilt),
        # 口: 眉の下の暗い穴に、生成りの口の板と泡の粒
        L('mouth', 'body', [-4.5, 11.5, -11.2], [4.5, 17.5, -10.2], 'dk', **tilt,
          art={'north': (['..........', '.bb....bb.', '.bnb..bnb.', '..bb..bb..', '...bnnb...', '....bb....',
                          '..........', '.B......B.', 'BWB....BWB', '.B......B.', '..........', '..........'], P, '')}),
    ]
    # 脇の斜めの板（上の縁を内へ寝かせ、前から見て六角の甲にする）。波の帯を描く
    for nm, x0, z0, z1, ln in (('bev_f', 13.5, -10.5, 0.5, 9.0), ('bev_b', 11.0, 0, 9.5, 7.5)):
        pl = tl(seg(nm + '_l', 'body', (x0 - 0.6, 18.8, (z0 + z1) / 2), (x0 - 0.6 - ln * 0.55, 18.8 + ln * 0.83, (z0 + z1) / 2),
                    2.2, z1 - z0, 'sh'), (('up', 'down'), WAVE, P, '', 1))
        b.append(pl)
        b.append(mirror(pl, nm + '_r'))
    # 前の角の鋸の棘（厚さ 0 の横の板。上と下に絵）
    SAW = ['.s.s.s.s', 'ssssssss', 'SSSSSSSS']
    for nm, x0 in (('saw_l', 12.5), ):
        pl = L(nm, 'body', [x0 - 1, 16.5, -11], [x0 + 3, 16.5, -3], 'cl', rim=False, rot=[-7, 0, -10], pivot=[x0, 16.5, -7],
               art={'up': ([ln for ln in ['S' * 8, 'Ss' * 4, 's.' * 4, '.' * 8]], P, ''),
                    'down': ([ln for ln in ['d' * 8, 'dD' * 4, 'D.' * 4, '.' * 8]], P, '')})
        b.append(pl)
        b.append(mirror(pl, nm.replace('_l', '_r')))
    _ = SAW
    # 背の珊瑚（右の後ろ寄り、大きく）と藤壺（左右）
    b += [
        L('coral_a', 'body', [-8.5, 22, 1], [-6.5, 30, 3], 'co', rot=[-7, 0, 14], pivot=[-7.5, 22, 2]),
        L('coral_b', 'body', [-10.5, 26, 1.2], [-6.5, 27.6, 2.8], 'co', rot=[-7, 0, 30], pivot=[-7.5, 26, 2]),
        L('coral_c', 'body', [-6.8, 24.5, 1.3], [-3.5, 26, 2.7], 'co', rot=[-7, 0, -25], pivot=[-6.5, 24.5, 2]),
        L('coral_fan', 'body', [-5, 21.5, 4.5], [-5, 29, 10.5], 'cl', rim=False, rot=[-14, -20, 0], pivot=[-5, 21.5, 6],
          art={'east': (FAN, P, ''), 'west': (FAN, P, '')}),
    ]
    for i, (x, z, s) in enumerate(((5.5, 2.5, 2.4), (7.8, -1.5, 1.8), (3.4, 5.4, 1.6))):
        # 藤壺: 広い根と細い口の 2 段（円錐に見せる）。口は暗い穴
        bar = L(f'barn{i}', 'body', [x - s, 21.8, z - s], [x + s, 21.8 + s * 0.6, z + s], 'cr', rot=[-7, 0, 0], pivot=[0, 14, 0])
        top = L(f'barn{i}t', 'body', [x - s * 0.6, 21.8 + s * 0.6, z - s * 0.6], [x + s * 0.6, 21.8 + s * 1.1, z + s * 0.6], 'cr',
                rot=[-7, 0, 0], pivot=[0, 14, 0], art={'up': (barn_top(int(round(s * 2.4))), P, '')})
        for x_ in (bar, top):
            b.append(x_)
            b.append(mirror(x_, x_.name + '_m'))
    return b


FAN = ['......c...c.', '..c...c..c..', '...c..c.c...', '.c..c.cc..c.', '..c.ccc..c..', '...cc.c.cc..',
       'c...ccccc...', '.cc..ccc..c.', '...c.cc.cc..', '....cccc....', '.....cc.....', '.....oo.....',
       '.....oo.....', '.....oo.....']


def barn_top(n):
    rows = []
    for y in range(n):
        r = ''
        for x in range(n):
            e = min(x, y, n - 1 - x, n - 1 - y)
            r += 'B' if e == 0 else ('k' if e >= n // 2 - 1 else 'n')
        rows.append(r)
    return rows


def big_claw():
    bone = 'claw_big'
    b = [
        # 腕: 体の脇から前へ上がる 2 節
        seg('merus', bone, (-10, 13.5, -6), (-17, 17, -14), 6.0, 6.0, 'co'),
        seg('carpus', bone, (-16.5, 16.5, -13), (-20, 19.5, -18.5), 6.4, 6.4, 'co'),
        # 掌: 体より高い大きな塊。脇に瘤の列、上の縁に明るい線
        # 掌は後ろ（手首）が高く前（指の根）へ向けて低くなる楔。外側へ少し寝かせる
        tl(L('palm', bone, [-27.5, 11.5, -28.5], [-14.5, 25.5, -17], 'co', rot=[0, 0, 6], pivot=[-21, 11.5, -22]),
           (('east', 'west'), KNOBS, P, '', 2)),
        L('palm_heel', bone, [-26.5, 14, -19], [-15.5, 29.5, -14], 'co', rot=[10, 0, 6], pivot=[-21, 14, -17]),
        # 上の縁の鋸の背（生成りの瘤の列）
        L('palm_ridge', bone, [-22.8, 25.2, -28], [-19.2, 27.2, -18], 'cr', rot=[0, 0, 6], pivot=[-21, 11.5, -22]),
        # 外側の暗い帯（掌の模様: 潮の線）
        L('palm_band', bone, [-28.2, 15.5, -27.5], [-27.4, 18.5, -18], 'sd', rot=[0, 0, 6], pivot=[-21, 11.5, -22]),
        # 下の動かない指: 前へ伸びて先が上へ反る。内側（上の面）が光る
        L('fix', bone, [-26, 11.8, -40], [-16, 17.6, -28.5], 'co',
          art={'up': (glow_strip(20, 23), P, 'gG')}),
        L('fix_tip', bone, [-25, 12.4, -47], [-17, 16.4, -39.5], 'cr', rot=[-16, 0, 0], pivot=[-21, 14, -40]),
    ]
    for i, z in enumerate((-38.5, -35, -31.5)):
        b.append(L(f'ftooth{i}', bone, [-23, 17.4, z - 1], [-19, 19.4, z + 1], 'cr'))
    return b


def pincer():
    bone = 'pincer'
    b = [
        # 上の動く指: 支点（-21, 20, -27）から前へ。先が下へ曲がる。内側（下の面）が光る
        L('dact', bone, [-26, 21, -42], [-16, 27, -27], 'co', art={'down': (glow_strip(20, 30), P, 'gG')}),
        L('dact_tip', bone, [-25, 19.5, -48], [-17, 24.5, -41.5], 'cr', rot=[18, 0, 0], pivot=[-21, 22, -42]),
    ]
    for i, z in enumerate((-40, -36.5, -33)):
        b.append(L(f'dtooth{i}', bone, [-23, 19.2, z - 1], [-19, 21.2, z + 1], 'cr'))
    return b


def glow_strip(w, h):
    """指の内側の面: 縁は珊瑚のまま、真ん中の溝が潮の青に光る（面の大きさ w x h 画素）"""
    rows = []
    for y in range(h):
        r = ''
        for x in range(w):
            if x in (0, 1, w - 2, w - 1) or y in (0, h - 1):
                r += '.'
            elif x in (2, w - 3):
                r += 'g'
            else:
                r += 'G' if (y + x) % 5 == 0 else 'g'
        rows.append(r)
    return rows


def small_claw():
    bone = 'claw_small'
    return [
        seg('s_merus', bone, (10, 12.5, -7), (14.5, 12, -13), 3.6, 3.6, 'co'),
        L('s_palm', bone, [7.5, 9.5, -18.5], [13.5, 14.5, -12.5], 'co'),
        L('s_fix', bone, [8, 9.6, -23], [12.5, 11.6, -18.5], 'cr'),
        L('s_dact', bone, [8, 12.2, -22.5], [12.5, 14.0, -18.5], 'cr', rot=[10, 0, 0], pivot=[10, 13, -18.5]),
    ]


def eyes():
    out = []
    for side, x in (('eye_l', 4.0), ('eye_r', -4.0)):
        out += [
            L(f'{side}_stalk', side, [x - 0.9, 17.5, -10.0], [x + 0.9, 26, -8.2], 'sh'),
            L(f'{side}_ball', side, [x - 1.6, 26, -10.8], [x + 1.6, 29.2, -7.6], 'dk',
              art={'north': (['......', '.WW...', '.WS...', '......', '......', '......'], P, ''),
                   'south': (['......', '...WW.', '...SW.', '......', '......', '......'], P, '')}),
            L(f'{side}_brow', side, [x - 1.8, 28.6, -9.6], [x + 1.8, 29.8, -7.4], 'sh'),
        ]
    return out


def legs():
    out = []
    # 左（+X）の 4 本: 骨 leg_la が前の 2 本、leg_lb が後ろの 2 本。扇に開く
    spec = (('leg_la', 'a', -6.5, -17.0, 24.0), ('leg_la', 'b', -2.5, -7.0, 27.0),
            ('leg_lb', 'c', 1.5, 5.0, 27.0), ('leg_lb', 'd', 5.5, 15.0, 24.0))
    for bone, tag, z0, fz, reach in spec:
        root = (11.0, 14.0, z0)
        knee = (reach - 5.0, 21.5, z0 + (fz - z0) * 0.5)
        shin = (reach + 0.5, 7.0, z0 + (fz - z0) * 0.88)
        foot = (reach + 1.5, 0.0, fz)
        up = seg(f'leg{tag}_u', bone, root, knee, 4.2, 2.6, 'sh')
        up.tiles = [(('north', 'south', 'up', 'down'), ['SS' + '.' * 22 + 'kd'] * 9, P, '', 0)]
        lo = seg(f'leg{tag}_l', bone, (knee[0] - 0.4, knee[1] + 0.6, knee[2]), shin, 3.4, 2.2, 'sh')
        lo.tiles = [(('north', 'south', 'up', 'down'), ['kd' + '.' * 16 + 'SS'] * 7, P, '', 0)]
        tip = seg(f'leg{tag}_t', bone, (shin[0] - 0.3, shin[1] + 0.8, shin[2]), foot, 1.6, 1.6, 'cr')
        for x in (up, lo, tip):
            out.append(x)
            out.append(mirror(x, x.name + '_r', bone.replace('_l', '_r', 1)))
    return out


def model():
    return carapace() + big_claw() + pincer() + small_claw() + eyes() + legs()


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    r = build(model(), MATS, BONES, out / 'tide_crab_V2.geo.json', out / 'tide_crab_V2.png', 2,
              'geometry.tide_crab_lowpoly', glow_png=out / 'tide_crab_V2_glow.png')
    print(r)
