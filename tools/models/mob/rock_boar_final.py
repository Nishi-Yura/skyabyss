# -*- coding: utf-8 -*-
"""岩背の大猪（rock_boar）の箱の模型（12/02、手順 1 のラフ）。
  python -I tools/models/mob/rock_boar_final.py <出力フォルダ>
岩鯨の丘陵の名のある強敵。地を掻いて突進・前を持ち上げて岩の背を揺すり破片を降らせる・牙で薙ぐ（doc 44 の 5）。前は -Z、左（_l）は +X。骨は今の geo のまま。
形: 肩が高く頭が低い前のめりの猪。背に大小の岩の塊が重なって山になる（肩の上が一番高く、左肩にだけ大きな割れ岩が突き出る非対称）・
下へ向いた楔の頭に岩の額当て・上へ反る大きな白い牙 2 対・太い上腕/太腿と細い脛・黒い蹄。首の上から背の岩の前まで焦げ茶の剛毛の板。
色: 体は焦げ茶の毛（背の剛毛の縞・腹の明るい帯）/ 背の岩は青みの灰（暗い割れ目の線）と上に苔 / 牙は骨の白 / 鼻は赤茶 / 蹄は黒。
光る所は背の岩の継ぎ目だけ（岩の下から琥珀の光が漏れる。「背を震わせる」で破片が飛ぶ所）。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror, build, seg, face_wh  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/rock_boar_lowpoly.geo.json'
PPU = 2

MATS = {
    'fu': {'ramp': ['#1d140e', '#271b13', '#322318', '#3d2b1e', '#483424', '#543d2a', '#604731', '#6c5139'], 'pat': 'plain', 'noise': 0.4},
    'rk': {'ramp': ['#34373c', '#3f4248', '#4b4e54', '#575a60', '#64676c', '#717479', '#7f8286', '#8d9093'], 'pat': 'plain', 'noise': 0.5},
    'gl': {'ramp': ['#9c5a14', '#ae6a1a', '#c07a20', '#d08b28', '#de9c32', '#e9ae40', '#f2c052', '#f8d26a'], 'pat': 'plain', 'noise': 0.2, 'glow': True},
    'sn': {'ramp': ['#3a2420', '#472c27', '#55352e', '#633f36', '#71493e', '#7f5447', '#8c5f50', '#996a59'], 'pat': 'plain', 'noise': 0.3},
    'bn': {'ramp': ['#6e6450', '#837861', '#988d74', '#aca288', '#bfb69c', '#d0c8b0', '#dfd8c3', '#ece7d5'], 'pat': 'plain', 'noise': 0.2},
    'hf': {'ramp': ['#0f0d0c', '#161311', '#1d1916', '#241f1b', '#2b2520', '#322b25', '#39312a', '#403730'], 'pat': 'plain', 'noise': 0.2},
    'ms': {'ramp': ['#22301a', '#2a3b1f', '#334624', '#3c5229', '#465e2e', '#506a33', '#5b7739', '#67843f'], 'pat': 'plain', 'noise': 0.6},
    'cl': {'ramp': ['#000000'] * 8, 'pat': 'clear'},
}

P = {
    'k': '#16120f', 'd': '#2a1d14', 'D': '#1f160f', 'f': '#4c3626', 'F': '#6c5139', 'y': '#8a6c50', 'b': '#a48565',
    'r': '#2b2e33', 'R': '#9a9da0', 'g': '#f2c052', 'G': '#fbe08a',
    'w': '#ece7d5', 'W': '#bfb69c', 'n': '#1a0e0c', 's': '#633f36', 'N': '#7f5447', 'e': '#e0b040', 'm': '#5b7739',
}


def T(box, faces, rows, y0=0, gl=''):
    box.tiles.append((tuple(faces), rows, P, gl, y0))
    return box


def A(box, face, rows, gl=''):
    """面の画素の大きさと絵の大きさを確かめてから置く（透ける素材は引き伸ばすので見ない）"""
    if box.mat != 'cl':
        i = ('north', 'south', 'east', 'west', 'up', 'down').index(face)
        w, h = face_wh(box, PPU)[i]
        assert len(rows) == h and all(len(r) == w for r in rows), f'{box.name}.{face}: 面 {w}x{h} / 絵 {len(rows[0])}x{len(rows)}'
    box.art[face] = (rows, P, gl)
    return box


SIDES = ('east', 'west')
ALL4 = ('north', 'south', 'east', 'west')
BRISTLE = ['dFdfDfdF', 'fdffdfFd', 'ffffffff']          # 毛の箱の上の剛毛
BELLY = ['ffyfffyf', 'yyyyyyyy', 'bbbbbbbb']             # 腹の明るい帯（下から）
CRACK = ['....r.........r.....', '.....r.......r......', '.....rr.....r.......', '......r.....r.......']   # 岩の割れ目
CRACK2 = ['..r...........r.....', '...r.........rr.....', '...rr..........r....', '....r..........r....']
SEAM = ['gGgggGgg']                                       # 岩の下の縁から漏れる光


def body():
    b = [
        T(T(Box('chest', 'body', [-8.8, 10.4, -15.5], [8.8, 25.6, -3.0], 'fu'), ALL4, BRISTLE), SIDES + ('north',), BELLY, -3),
        T(T(Box('waist', 'body', [-8.0, 11.2, -4.0], [8.0, 23.4, 9.0], 'fu', rot=[-6, 0, 0], pivot=[0, 17, 9]), ALL4, BRISTLE), SIDES, BELLY, -3),
        T(T(Box('hips', 'body', [-7.4, 12.0, 8.0], [7.4, 21.6, 16.0], 'fu', rot=[-3, 0, 0], pivot=[0, 17, 16]), ALL4, BRISTLE), SIDES + ('south',), BELLY, -3),
        T(Box('neck', 'body', [-6.6, 13.0, -19.5], [6.6, 23.4, -14.0], 'fu'), ALL4, BRISTLE),
        Box('belly', 'body', [-6.6, 9.8, -13.0], [6.6, 10.8, 12.0], 'fu'),
        # 背の岩の下の光る芯（岩どうしの継ぎ目から覗く）
        Box('core', 'body', [-4.4, 23.0, -14.0], [4.4, 25.8, 6.0], 'gl', rim=False),
        # 剛毛の板（首の上から肩の岩の前まで）
        Box('mane', 'body', [0, 22.0, -20.5], [0, 28.0, -12.0], 'cl', rim=False,
            art={'east': (['..F...F..', '.FdF.FdF.', 'FdddFdddF', 'dddddddd.', 'Dddddddd.'], P, ''),
                 'west': (['..F...F..', '.FdF.FdF.', 'FdddFdddF', '.dddddddd', '.dddddddD'], P, '')}),
    ]
    # 背の岩: 大小の塊を少しずつ回して重ねる（肩の上が高い）
    rocks = [
        # 尾根: 中央の高い塊（肩の上が一番高い）と尖った頂
        ('ridge_a', [-4.4, 25.0, -15.6], [4.2, 34.0, -6.0], [-8, 12, 3], CRACK),
        ('ridge_b', [-3.8, 24.6, -7.6], [4.0, 31.0, 1.6], [5, -10, -4], CRACK2),
        ('ridge_c', [-3.2, 23.4, 0.4], [3.4, 28.2, 9.4], [10, 14, 2], CRACK),
        ('peak', [-2.2, 32.6, -13.4], [2.4, 38.4, -8.8], [-6, 30, 8], CRACK2),
        # 脇の板: 外へ傾いて体の上の縁を覆う（左。右は鏡）
        ('plate_sh_l', [2.6, 22.0, -15.8], [9.8, 27.2, -4.6], [0, -6, -24], CRACK2),
        ('plate_fl_l', [2.2, 21.2, -5.4], [9.2, 25.8, 5.0], [4, 5, -18], CRACK),
        ('plate_hp_l', [2.0, 20.2, 4.2], [7.6, 23.8, 11.6], [8, -4, -14], CRACK2),
    ]
    for nm, f, t, r, ck in rocks:
        x = Box(nm, 'body', f, t, 'rk', rot=r, pivot=[(f[i] + t[i]) / 2 for i in range(3)])
        T(x, ALL4, ck, 2)
        T(x, ALL4, SEAM, -1, gl='gG')
        b.append(x)
        if nm.endswith('_l'):
            m = mirror(x, nm[:-2] + '_r')
            m.rot = [r[0] + 3, -r[1] + 4, -r[2] - 4]   # 右は少しだけ角度を変える（鏡写しに見せない）
            b.append(m)
    # 左肩にだけ突き出る大きな割れ岩（非対称）と、右の腰の小さな岩
    b.append(T(Box('rock_spur', 'body', [5.0, 24.0, -13.4], [9.0, 37.0, -7.0], 'rk', rot=[-12, 10, -28], pivot=[7.0, 25, -10.2]),
               ALL4, SEAM, -1, gl='gG'))
    b.append(T(Box('rock_hip', 'body', [-9.0, 20.4, 1.0], [-5.0, 25.4, 6.4], 'rk', rot=[6, 0, 22], pivot=[-7, 22, 3.6]),
               ALL4, SEAM, -1, gl='gG'))
    # 苔の房（岩の上）
    b.append(Box('moss_a', 'body', [-3.8, 33.6, -14.6], [3.6, 34.6, -7.0], 'ms', rot=[-8, 12, 3], pivot=[-0.1, 29.5, -10.8]))
    b.append(Box('moss_b', 'body', [-3.0, 30.6, -6.6], [3.4, 31.6, 0.6], 'ms', rot=[5, -10, -4], pivot=[0.1, 27.8, -3.0]))
    return b


NOSE = [
    'NNNNNNNNNNNN',
    'NssssssssssN',
    'ssnnssssnnss',
    'snnnssssnnns',
    'ssnnssssnnss',
    'ssssssssssss',
    'ssssssssssss',
    'NssssssssssN',
    'NNNNNNNNNNNN',
]


def head():
    pv = [0, 20, -13]
    sp = [0, 14.5, -21]
    b = [
        T(Box('skull', 'head', [-5.2, 12.6, -22.4], [5.2, 22.2, -12.0], 'fu', rot=[14, 0, 0], pivot=pv), ALL4, BRISTLE),
        Box('brow', 'head', [-4.6, 21.6, -21.4], [4.6, 23.6, -14.0], 'rk', rot=[14, 0, 0], pivot=pv),
        Box('cheek_l', 'head', [4.2, 12.4, -20.6], [6.2, 18.0, -14.6], 'fu', rot=[14, 0, 0], pivot=pv),
        Box('eye_l', 'head', [5.0, 18.0, -20.2], [5.6, 19.6, -18.2], 'hf', rot=[14, 0, 0], pivot=pv,
            art={'east': (['kkkk', 'keek', 'kkkk'], P, '')}),
        Box('ear_l', 'head', [3.0, 21.4, -15.6], [5.6, 25.6, -13.8], 'fu', rot=[-18, 0, -28], pivot=[4, 21.6, -14.6]),
        T(Box('snout', 'head', [-3.4, 11.4, -28.0], [3.4, 17.0, -21.0], 'fu', rot=[8, 0, 0], pivot=sp), SIDES, BRISTLE),
        Box('nose', 'head', [-3.0, 11.8, -28.8], [3.0, 16.4, -27.8], 'sn', rot=[8, 0, 0], pivot=sp),
        Box('jaw_lo', 'head', [-3.0, 9.8, -26.4], [3.0, 11.8, -19.0], 'fu', rot=[4, 0, 0], pivot=sp),
        Box('lip_l', 'head', [3.2, 11.2, -27.0], [3.6, 12.2, -20.0], 'bn', rot=[8, 0, 0], pivot=sp),
    ]
    nose = b[6]
    A(nose, 'north', NOSE)
    # 牙: 口の角から外上へ反り、先が後ろへ曲がる（大きな白）
    b += [
        seg('tusk_a_l', 'head', (3.0, 12.6, -25.2), (6.0, 17.6, -28.4), 1.8, 1.8, 'bn'),
        seg('tusk_b_l', 'head', (5.8, 17.2, -28.2), (6.2, 21.4, -25.6), 1.4, 1.4, 'bn'),
        seg('tusk_c_l', 'head', (2.4, 11.6, -23.0), (3.8, 15.0, -24.6), 1.0, 1.0, 'bn'),
    ]
    out = []
    for x in b:
        out.append(x)
        if x.name.endswith('_l'):
            out.append(mirror(x, x.name[:-2] + '_r', 'head'))
    return out


def legs():
    b = [
        # 前脚（左）: 肩の毛の塊・太い上腕・細い前腕・黒い蹄
        Box('fsh_l', 'fore_l', [3.6, 13.0, -13.0], [9.2, 22.4, -5.4], 'fu'),
        seg('fua_l', 'fore_l', (6.6, 15.0, -9.4), (6.8, 6.6, -11.6), 5.2, 5.2, 'fu'),
        seg('ffa_l', 'fore_l', (6.8, 7.6, -11.6), (6.4, 1.8, -10.4), 3.6, 3.6, 'fu'),
        Box('fhf_l', 'fore_l', [4.4, 0.0, -12.8], [8.4, 2.6, -8.6], 'hf', art={'north': (['kkkkkkkk', 'kkkDDkkk', 'kkkDDkkk', 'kkkDDkkk', 'kkkDDkkk'], P, '')}),
        # 後ろ脚（左）: 太い太腿・後ろへ傾く脛・蹄
        Box('hth_l', 'hind_l', [3.0, 12.0, 6.0], [8.8, 21.4, 15.0], 'fu', rot=[-12, 0, 0], pivot=[5.9, 17, 10.5]),
        seg('hsk_l', 'hind_l', (5.8, 12.6, 13.0), (5.6, 6.0, 14.2), 4.2, 4.2, 'fu'),
        seg('hmt_l', 'hind_l', (5.6, 7.0, 14.2), (5.6, 1.8, 11.6), 3.4, 3.4, 'fu'),
        Box('hhf_l', 'hind_l', [3.7, 0.0, 9.6], [7.5, 2.6, 13.6], 'hf'),
    ]
    out = []
    for x in b:
        out.append(x)
        out.append(mirror(x, x.name[:-2] + '_r', x.bone.replace('_l', '_r')))
    return out


def tail():
    return [
        seg('tail_a', 'tail', (0, 21.0, 15.2), (0, 15.6, 18.6), 1.4, 1.4, 'fu'),
        Box('tuft', 'tail', [0, 12.6, 17.2], [0, 16.6, 20.2], 'cl', rim=False,
            art={'east': (['.dd.', 'dDDd', 'dDd.', '.d..'], P, ''), 'west': (['.dd.', 'dDDd', '.dDd', '..d.'], P, '')}),
    ]


def model():
    return body() + head() + legs() + tail()


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    r = build(model(), MATS, BONES, out / 'rock_boar_F.geo.json', out / 'rock_boar_F.png', PPU,
              'geometry.rock_boar_lowpoly', glow_png=out / 'rock_boar_glow.png')
    print(r)
