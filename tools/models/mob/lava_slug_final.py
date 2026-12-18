# -*- coding: utf-8 -*-
"""熔岩の蛞蝓（lava_slug）の箱の模型のラフ（12/02、手順 1）。
  python -I tools/models/mob/lava_slug_final.py <出力フォルダ>
灰の荒野の地下「熔けた坑道」の道中の敵（doc 55）。噛みつき・這った跡に火の輪。前は -Z、1 単位 = 2 画素。骨（body・head・tail）は今の geo のまま。
形: 前が高く盛り上がった外套（鞍）と、低く長い胴・地面へ垂れて細る尾。体より広い足の縁が地面に貼り付く。
  背は焦げた玄武岩の殻の板 6 枚を少しずつ回して重ね、板の継ぎ目から熔けた火がのぞく。頭は持ち上げ、長い目の柄 2 本と短い触角 2 本。
色: 皮は焦げ茶がかった炭色（脇に明るい筋の縞）/ 殻の板は青みの玄武岩の灰 / 足の縁は灰の黄土 / 目と唇は骨の生成り。
光る所: 背の殻の板の継ぎ目（熔けた火）だけ。
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box as L, mirror, build, dbl  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/lava_slug_lowpoly.geo.json'

MATS = {
    'sk': {'ramp': ['#120e10', '#191314', '#211919', '#2a201f', '#342826', '#3f312d', '#4b3b35', '#58463e'], 'noise': 0.3},
    'cr': {'ramp': ['#16171b', '#1e1f24', '#27282e', '#313239', '#3c3d45', '#494a53', '#585a63', '#6a6c75'], 'noise': 0.3},
    'ft': {'ramp': ['#3a2a1e', '#4a3624', '#5b432c', '#6d5134', '#7f603d', '#917046', '#a38150', '#b4925c'], 'noise': 0.3},
    'mg': {'ramp': ['#a0320f', '#c2440f', '#dc5a14', '#ee7420', '#f8902e', '#ffad45', '#ffc866', '#ffe09a'], 'noise': 0.2, 'glow': True},
    'bn': {'ramp': ['#6e6450', '#837861', '#988d74', '#aca288', '#bfb69c', '#d0c8b0', '#dfd8c3', '#ece7d5'], 'noise': 0.2},
    'cl': {'ramp': ['#000000'] * 8, 'pat': 'clear'},
}

P = {
    'k': '#0a0708', 'd': '#211919', 's': '#3f312d', 'S': '#5e4a40', 'y': '#7f603d', 'Y': '#a38150',
    'c': '#27282e', 'C': '#6a6c75', 'x': '#121317',
    'w': '#ece7d5', 'W': '#bfb69c', 'r': '#5a1a12',
    'o': '#f8902e', 'O': '#ffe09a',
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


# 脇の縞（1 字 = 1 単位を dbl で 2 倍）: 足に近い明るい筋と、背から下りる暗い溝
SIDE_BAND = dbl(['.............', '...........', 'yyyyyyyyyyyyy'])
# 殻の板の上: 縁の明るい線と真ん中の割れ（暗い）
def plate_up(w, d):
    """前の縁だけ明るく、割れ目を 2 本（暗い）"""
    rows = ['C' * w]
    for j in range(1, d):
        rows.append(''.join('x' if i in (w // 3 + j % 2, 2 * w // 3 - j % 2) else 'c' for i in range(w)))
    return dbl(rows)


# 頭の前（8 x 6 単位）: 下に骨の生成りの唇の輪と暗い口
HEAD_N = dbl([
    'SsssssssS'[:8],
    'ssdssdss',
    'ssssssss',
    'sWwwwwWs',
    'swkrrkws',
    'sWwwwwWs',
])


def body():
    b = [
        # 足の縁: 体より広く、地面に貼り付く
        tl(L('foot', 'body', [-6, 0, -10], [6, 1.5, 5], 'ft'), (('east', 'west', 'north'), ['YYYY', 'yyyy', 'yyyy'], P, '', 0)),
        # 胴: 低く長い
        tl(L('trunk', 'body', [-5, 1.5, -9.5], [5, 6.5, 5], 'sk'), (('east', 'west'), SIDE_BAND, P, '', -6)),
        # 外套（鞍）: 前が高く盛り上がる（段で丸める）
        tl(L('mantle', 'body', [-5.5, 5, -9], [5.5, 10.5, -2], 'sk'), (('east', 'west', 'north'), dbl(['dddddddddddd', '............']), P, '', 0)),
        L('mantle_top', 'body', [-4.5, 10.5, -8.5], [4.5, 11.5, -2.5], 'sk'),
        L('nape', 'body', [-4.5, 5.5, -10.5], [4.5, 9.5, -8.5], 'sk'),
        # 背: 外套のうしろで一段低く、尾へ下る
        L('back', 'body', [-4.5, 6, -2.5], [4.5, 8.5, 5], 'sk', rot=[-6, 0, 0], pivot=[0, 6, -2.5]),
        # 継ぎ目の火（板の下からのぞき、脇へ流れ下りる）
        L('seam_a', 'body', [-5.7, 7.0, -6.1], [5.7, 11.7, -5.1], 'mg'),
        L('seam_b', 'body', [-4.7, 6.4, -2.6], [4.7, 11.0, -1.6], 'mg'),
        L('seam_c', 'body', [-3.0, 7.6, 1.2], [3.0, 9.0, 2.2], 'mg', rot=[-6, 0, 0], pivot=[0, 6, -2.5]),
        # 殻の板（少しずつ回して重ねる。前の縁が明るい）
        L('plate_a', 'body', [-5, 11.2, -9.5], [5, 12.7, -5.5], 'cr', rot=[-6, 5, -8], pivot=[0, 11.5, -7.5],
          art={'up': (plate_up(10, 4), P, '')}),
        L('plate_b', 'body', [-4.5, 11.0, -5.5], [5, 12.3, -2.2], 'cr', rot=[4, -5, 4], pivot=[0, 11.5, -4],
          art={'up': (plate_up(9, 3), P, '')}),
        L('plate_c', 'body', [-4, 8.2, -2.0], [4, 9.6, 1.6], 'cr', rot=[-8, 4, -3], pivot=[0, 8, 0],
          art={'up': (plate_up(8, 4), P, '')}),
        L('plate_c2', 'body', [-3.4, 7.6, 2.0], [3.4, 8.8, 5.0], 'cr', rot=[-12, -4, 3], pivot=[0, 7.6, 3],
          art={'up': (plate_up(7, 3), P, '')}),
    ]
    return b


def head():
    up = dict(rot=[-14, 0, 0], pivot=[0, 4, -9])
    b = [
        # 頭: 持ち上げた丸い鼻先
        L('skull', 'head', [-4, 1, -14], [4, 7, -8.5], 'sk', art={'north': (HEAD_N, P, '')}, **up),
        L('brow', 'head', [-3.5, 7, -13], [3.5, 8, -8.5], 'sk', **up),
        L('chin', 'head', [-3.5, 0, -14.5], [3.5, 1.5, -9], 'ft', **up),
    ]
    stalk = post('stalk_l', 'head', (-2, 7.4, -11.5), (-5, 16.5, -16), 1.2, 1.2, 'sk')
    bulb = L('eye_l', 'head', [-6, 16, -17], [-4, 18, -15], 'bn',
             art={f: (dbl(['ww', 'kW']), P, '') for f in ('north', 'west', 'east')})
    feeler = post('feeler_l', 'head', (-2.6, 2.6, -13.2), (-4.2, 1.2, -16.4), 1, 1, 'sk')
    for x in (stalk, bulb, feeler):
        b.append(x)
        b.append(mirror(x, x.name.replace('_l', '_r')))
    return b


def tail():
    return [
        L('tfoot', 'tail', [-5.5, 0, 4.5], [5.5, 1.2, 11], 'ft'),
        tl(L('tail_a', 'tail', [-4.2, 1, 4], [4.2, 6, 8.5], 'sk'), (('east', 'west'), dbl(['.........', '.........', 'yyyyyyyyy']), P, '', -6)),
        L('tail_b', 'tail', [-3, 0.6, 8], [3, 4.2, 11.5], 'sk'),
        L('tail_c', 'tail', [-1.8, 0.2, 11], [1.8, 2.4, 14.5], 'sk'),
        L('tail_tip', 'tail', [-1, 0, 14], [1, 1.2, 16], 'sk'),
        L('seam_d', 'tail', [-2.6, 5.6, 6.0], [2.6, 6.6, 6.8], 'mg'),
        L('plate_d', 'tail', [-3.4, 5.8, 3.8], [3.0, 7.0, 6.2], 'cr', rot=[-4, -6, 4], pivot=[0, 6, 5],
          art={'up': (plate_up(6, 2), P, '')}),
        L('plate_e', 'tail', [-2.6, 5.2, 6.6], [2.8, 6.4, 8.8], 'cr', rot=[-10, 5, -3], pivot=[0, 5.4, 7.6],
          art={'up': (plate_up(5, 2), P, '')}),
    ]


def model():
    return body() + head() + tail()


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    r = build(model(), MATS, BONES, out / 'lava_slug_F.geo.json', out / 'lava_slug_F.png', 2,
              'geometry.lava_slug_lowpoly', glow_png=out / 'lava_slug_glow.png')
    print(r)
