# -*- coding: utf-8 -*-
"""熔岩の大蛙（lava_toad）の箱の模型のラフ（12/02、手順 1）。
  python -I tools/models/mob/lava_toad_final.py <出力フォルダ>
灰の荒野の深い坑「熔岩の管の坑」の中ボス（doc 55）。跳びかかり・噴き口・引き寄せる熱い舌。前は -Z、1 単位 = 2 画素。骨は今の geo のまま。
形: 体の幅いっぱいの平たい大頭と、端から端まで裂けた口（明るい唇の線）・頭の上に突き出た大きな目・目の後ろの耳腺のこぶ。
  前脚で胸を高く支え、腰は低く横へ張った畳んだ後ろ脚（水かき）。背に大小ばらばらの玄武岩の噴き口の円錐 5 つ（左前が一番大きい）と、
  左の肩だけに割れた玄武岩の殻（左右非対称 2 つ）。
色: 皮は焦げた赤茶にいぼの明るい粒 / 腹と喉袋は灰の生成り / 噴き口と殻は玄武岩の灰 / 唇・指先は骨の生成り / 目は黄色。
光る所: 噴き口の中（熔けた火）だけ。
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box as L, mirror, build, dbl  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/lava_toad_lowpoly.geo.json'

MATS = {
    'sk': {'ramp': ['#150d0a', '#1d120d', '#261811', '#301e15', '#3b251a', '#472d1f', '#543625', '#62402c'], 'noise': 0.25},
    'bl': {'ramp': ['#5e4f3c', '#716049', '#857257', '#988465', '#ab9775', '#bea986', '#cfbb98', '#dfcdab'], 'noise': 0.25},
    'ba': {'ramp': ['#16171b', '#1e1f24', '#27282e', '#313239', '#3c3d45', '#494a53', '#585a63', '#6a6c75'], 'noise': 0.3},
    'lp': {'ramp': ['#7a6a4e', '#8e7c5d', '#a28f6d', '#b5a27e', '#c7b590', '#d7c7a3', '#e5d7b5', '#f0e4c4'], 'noise': 0.2},
    'mo': {'ramp': ['#2a0a0a', '#360d0d', '#431111', '#501515', '#5e1a19', '#6c201e', '#7a2723', '#882e28'], 'noise': 0.2},
    'tg': {'ramp': ['#6a1c22', '#7d2329', '#902b30', '#a33438', '#b53f41', '#c54c4b', '#d35b56', '#de6c62'], 'noise': 0.2},
    'ey': {'ramp': ['#8a6a10', '#a07c14', '#b58e1a', '#c8a022', '#d8b22e', '#e5c23e', '#efd055', '#f7de70'], 'noise': 0.1},
    'mg': {'ramp': ['#a0320f', '#c2440f', '#dc5a14', '#ee7420', '#f8902e', '#ffad45', '#ffc866', '#ffe09a'], 'noise': 0.2, 'glow': True},
    'cl': {'ramp': ['#000000'] * 8, 'pat': 'clear'},
}

P = {
    'k': '#0a0707', 'd': '#311e13', 's': '#583823', 'S': '#7d5a36',
    'c': '#27282e', 'C': '#6a6c75', 'x': '#101114',
    'w': '#f0e4c4', 'W': '#b5a27e', 'r': '#501515', 'R': '#882e28',
    'y': '#f7de70', 'Y': '#c8a022', 'p': '#120a06',
    'o': '#f8902e', 'O': '#ffe09a', 'q': '#dc5a14',
    't': '#2e1a10', 'T': '#5a3a22',
}


def tl(box, *tiles):
    box.tiles = list(tiles)
    return box


def post(name, bone, a, b, w, d, mat, **kw):
    """a から b へ伸びる角材。箱は Y に沿って立て、X と Y だけで回す（断面が転がらない）。断面は幅 w（X）・奥行き d（Z）"""
    dx, dy, dz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
    ln = math.sqrt(dx * dx + dy * dy + dz * dz)
    bx, by, bz = -dx / ln, dy / ln, dz / ln
    s = math.sqrt(bx * bx + bz * bz)
    rx = math.degrees(math.atan2(s, by))
    ry = math.degrees(math.atan2(bx, bz)) if s > 1e-9 else 0.0
    frm = [a[0] - w / 2, a[1], a[2] - d / 2]
    to = [a[0] + w / 2, a[1] + ln, a[2] + d / 2]
    return L(name, bone, frm, to, mat, rot=[-rx, -ry, 0], pivot=list(a), **kw)


def crater(n):
    """噴き口の上の面（n x n 画素）: 外の縁は玄武岩の明るい線、内に暗い輪、真ん中が熔けた火（光る）"""
    rows = []
    c = (n - 1) / 2
    for j in range(n):
        ln = ''
        for i in range(n):
            r = max(abs(i - c), abs(j - c)) / max(1, c)
            ln += 'C' if r > 0.85 else ('x' if r > 0.6 else ('q' if r > 0.3 else 'O'))
        rows.append(ln)
    return rows


# 脇の帯（1 字 = 1 単位）: 背から下りる暗い縞と、腹の上の明るい筋
SIDE = dbl(['.d...d...d..', 'dd..dd..dd..', '............', '............', 'SSSSSSSSSSSS'])
# いぼ（画素で描いた粒の列を面の高さまで繰り返す。乱数で散らさない）
WART = ['....................', '....S...............', '...sS.........S.....', '..............sS....',
        '....................', '..........S.........', '.........sS.........', '....................',
        '.S..................', 'sS.............S....', '..............sS....', '....................'] * 4


def body():
    lift = dict(rot=[-9, 0, 0], pivot=[0, 12, 10])
    b = [
        # 胸: 前脚で高く支える（前が上がる）
        tl(L('torso', 'body', [-11, 7, -10], [11, 20, 10], 'sk', **lift), (('east', 'west', 'up'), WART, P, '', 0),
           (('east', 'west'), SIDE, P, '', 2)),
        tl(L('hump', 'body', [-9, 20, -7], [9, 22.5, 8], 'sk', **lift), (('up', 'east', 'west'), WART, P, '', 0)),
        # 腰: 低く広い
        tl(L('haunch', 'body', [-12, 5, 6], [12, 15.5, 17], 'sk'), (('east', 'west', 'south', 'up'), WART, P, '', 0),
           (('east', 'west', 'south'), SIDE, P, '', 1)),
        L('rump', 'body', [-9, 15.5, 7], [9, 17.5, 15], 'sk'),
        L('belly', 'body', [-9, 5, -9], [9, 7.5, 13], 'bl'),
        # 耳腺のこぶ（目の後ろ）
        L('gland_l', 'body', [-11.5, 18, -11], [-5, 22.5, -4], 'sk', rot=[-9, 0, 6], pivot=[-8, 18, -8],
          art={'up': (dbl(['SsS.sS', 's.sSs.', 'SsS.sS', '.sSs.s', 'sS.sSs', 'SsS.sS', 's.sSs.']), P, '')}),
        # 左の肩だけの割れた玄武岩の殻
        # 左の肩から脇腹へ 3 枚、少しずつ回して重ねる（前の縁が明るい）
        L('crust_a', 'body', [4, 19.5, -9], [12.5, 22.5, -2], 'ba', rot=[-12, 8, -22], pivot=[8, 19.5, -5.5],
          art={'up': (dbl(['CCCCCCCCC', 'cccxcccxc', 'ccxccccxc', 'cxcccccxc', 'cccccxccc', 'cccccxccc', 'ccccxcccc']), P, '')}),
        L('crust_b', 'body', [8, 14, -4], [13, 20.5, 3.5], 'ba', rot=[6, -6, -10], pivot=[11, 14, 0],
          art={'east': (dbl(['CCCCCCCC', 'cxcccxcc', 'ccxcccxc', 'cccccccc', 'ccxccccc', 'cccxcccc', 'cccccccc']), P, '')}),
        L('crust_c', 'body', [7, 13, 5], [12.8, 17.5, 11], 'ba', rot=[-8, 10, -6], pivot=[10, 13, 8]),
    ]
    by = {x.name: x for x in b}
    b.append(mirror(by['gland_l'], 'gland_r'))
    return b


def vents():
    """噴き口の円錐: 根・胴・口の 3 段。口の上の面に火。大きさも傾きも不揃い"""
    b = []
    for i, (x, y0, z, r, h, tx, tz) in enumerate((
            (-5.0, 17.5, -2.5, 6.0, 15.0, -6, 8),    # 左前: いちばん大きい
            (6.0, 17.0, 2.0, 4.4, 10.5, 4, -12),       # 右
            (0.0, 16.5, 8.0, 3.6, 9.0, 12, 0),        # 真ん中の後ろ
            (-8.0, 12.5, 12.5, 3.0, 7.5, 8, 14),      # 左の後ろ
            (8.5, 12.5, 12.0, 2.4, 6.0, 8, -16))):    # 右の後ろ: 小さい
        tilt = dict(rot=[tx, 0, tz], pivot=[x, y0, z])
        r1, r2 = r * 0.72, r * 0.5
        n = int(round(r2 * 2 * 2))
        b += [
            L(f'v{i}a', 'vents', [x - r, y0, z - r], [x + r, y0 + h * 0.45, z + r], 'ba', **tilt),
            L(f'v{i}b', 'vents', [x - r1, y0 + h * 0.45, z - r1], [x + r1, y0 + h * 0.8, z + r1], 'ba', **tilt),
            L(f'v{i}c', 'vents', [x - r2, y0 + h * 0.8, z - r2], [x + r2, y0 + h, z + r2], 'ba', **tilt,
              art={'up': (crater(n), P, 'oOq')}),
        ]
    return b


def head():
    b = [
        # 平たい大頭（上の唇の線が明るい）
        tl(L('cranium', 'head', [-11, 14.5, -22], [11, 21, -8], 'sk'), (('up', 'east', 'west'), WART, P, '', 0),
           (('north',), ['wwww', 'WWWW'], P, '', -2),
           (('east', 'west'), ['WWWW'], P, '', -1)),
        L('crown', 'head', [-7, 21, -20], [7, 22.5, -9], 'sk'),
        L('nose', 'head', [-6, 19.5, -23], [6, 21, -21.5], 'sk', art={'north': (dbl(['ss.ss.ss.ss.'[:12], 'skssssssksss'[:12], 'ssssssssssss'][:3]), P, '')}),
        L('roof', 'head', [-10, 14.2, -21.5], [10, 14.8, -9], 'mo'),
    ]
    # 目: 頭の上に突き出た大きな目と、上のまぶた
    eye = L('eye_l', 'head', [-10.5, 20, -18], [-5, 25, -12.5], 'ey',
            art={'north': (dbl(['Yyyyy', 'yyyyy', 'pppp.', 'yyyyy', 'Yyyy.'][::1]), P, ''),
                 'west': (dbl(['Yyyyy', 'yyyyy', 'ppppp', 'yyyyy', 'Yyyyy']), P, ''),
                 'up': (dbl(['sssss', 'sssss', 'yyyyy', 'yyyyy', 'yyyyy']), P, '')})
    lid = L('lid_l', 'head', [-11, 24.5, -18.5], [-4.5, 26, -12], 'sk', rot=[6, 0, 8], pivot=[-8, 24.5, -15])
    for x in (eye, lid):
        b.append(x)
        b.append(mirror(x, x.name.replace('_l', '_r')))
    return b


def jaw():
    return [
        # 下あご: 頭と同じ幅。上の縁の明るい唇、口の中は暗い赤
        tl(L('jaw_main', 'jaw', [-10.5, 9.5, -22.5], [10.5, 14.6, -8], 'sk',
             art={'up': (dbl(['w' * 21] + ['W' + 'r' * 19 + 'W'] * 13 + ['r' * 21]), P, '')}),
           (('north',), ['wwww', 'WWWW'], P, '', 0), (('east', 'west'), ['WWWW'], P, '', 0)),
        # 喉袋: 灰の生成り
        tl(L('throat', 'jaw', [-8, 7, -19], [8, 9.6, -9], 'bl'), (('north', 'east', 'west'), ['.W..W..W.', '.........'], P, '', 0)),
    ]


def tongue():
    return [
        L('tongue', 'tongue', [-2, 13.8, -20.5], [2, 14.8, -11], 'tg'),
        L('tongue_tip', 'tongue', [-2.8, 13.6, -21.5], [2.8, 15.2, -19.5], 'tg'),
    ]


def arm():
    b = [
        post('upper_l', 'arm_l', (9.5, 12.5, -8), (14, 6, -10.5), 4.5, 4.5, 'sk'),
        post('fore_l', 'arm_l', (14, 6.5, -10.5), (14.5, 1, -13.5), 3.6, 3.6, 'sk'),
        L('hand_l', 'arm_l', [11, 0, -17], [18, 1.6, -11], 'sk', rot=[0, 18, 0], pivot=[14.5, 0, -13.5]),
    ]
    for i, (dx, dz) in enumerate(((-3.2, -3.2), (-0.8, -4.6), (1.8, -4.4), (3.6, -2.6))):
        b.append(L(f'finger{i}_l', 'arm_l', [14.5 + dx - 0.7, 0, -13.5 + dz - 1.6], [14.5 + dx + 0.7, 1.4, -13.5 + dz + 1.2], 'lp',
                   rot=[0, 18, 0], pivot=[14.5, 0, -13.5]))
    return b


def leg():
    b = [
        # 腿: 腰の脇に畳んで張り出す
        L('thigh_l', 'leg_l', [10, 5, 3], [17, 14, 15], 'sk', rot=[0, -10, -8], pivot=[11, 10, 8],
          art={'east': (dbl(['...d...d...d...', '..dd..dd..dd...']), P, '')}),
        # 脛: 腿の下で前へ折り返す
        L('shin_l', 'leg_l', [12, 1.5, 2], [20, 6.5, 15], 'sk', rot=[0, -10, 0], pivot=[16, 3, 8]),
        # 足: 長く前へ
        L('foot_l', 'leg_l', [12.5, 0, -2], [19.5, 1.6, 6], 'sk', rot=[0, 14, 0], pivot=[16, 0, 4]),
        L('web_l', 'leg_l', [11.5, 0.3, -6], [20.5, 0.3, -1.5], 'cl', rim=False, rot=[0, 14, 0], pivot=[16, 0, 4],
          art={'up': (dbl(['w...w...w', 'Tt.TtT.tT', 'TTtTTTtTT']), P, ''), 'down': (dbl(['w...w...w', 'Tt.TtT.tT', 'TTtTTTtTT']), P, '')}),
    ]
    for i, dx in enumerate((-3.6, 0, 3.6)):
        b.append(L(f'toe{i}_l', 'leg_l', [16 + dx - 0.7, 0, -6.5], [16 + dx + 0.7, 1.4, -2], 'lp', rot=[0, 14, 0], pivot=[16, 0, 4]))
    return b


def model():
    b = body() + vents() + head() + jaw() + tongue()
    for x in arm() + leg():
        b.append(x)
        b.append(mirror(x, x.name.replace('_l', '_r'), x.bone.replace('_l', '_r')))
    return b


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    r = build(model(), MATS, BONES, out / 'lava_toad_F.geo.json', out / 'lava_toad_F.png', 2,
              'geometry.lava_toad_lowpoly', glow_png=out / 'lava_toad_glow.png')
    print(r)
