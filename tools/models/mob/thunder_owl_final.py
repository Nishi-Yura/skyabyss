# -*- coding: utf-8 -*-
"""雷の大梟（thunder_owl）の箱の模型（12/02、手順 1 のラフ）。
  python -I tools/models/mob/thunder_owl_final.py <出力フォルダ>
地下の氷穴の中ボス（doc 55。急降下・雷の羽・落雷・天井から舞い降りる登場）。描画は 1.4 倍。前は -Z、左（_l）は +X。骨は今の geo のまま。
形: 大きな四角い頭に白い顔盤（縁の濃い二つの輪）と V の眉・鉤の嘴・頭の上に稲妻の形の耳羽（左は大きく、右は先が折れて短い）・
前へ傾いた洋梨の胴・畳んだ長い翼（風切りの先は尾より後ろへ。右の翼は風切りが 1 枚欠ける）・短い扇の尾・太い羽毛の脚に白く大きな爪。
色: 背と翼は嵐の紺（鱗の羽）/ 胸と脚は白に紺の小さな V の横斑 / 顔盤は白（縁は錆色と黒）/ 目は琥珀 / 嘴は黒 / 爪は象牙。
光る所は耳羽の稲妻の芯だけ（体の青と離した金）。
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror, build, seg, face_wh, FACES  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/thunder_owl_lowpoly.geo.json'
PPU = 2


# ---- この組の道具（storm_ram_final.py と同じ。mobkit を変えずに足す） ----
def segz(name, bone, a, b, h, w, mat, ext=0.0, **kw):
    """a から b へ伸びる角材。Z に沿った箱を X → Y の順で回すだけ（断面が転がらない）。h は Y、w は X の太さ"""
    dx, dy, dz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
    ln = math.sqrt(dx * dx + dy * dy + dz * dz)
    if dz >= 0:
        rx, ry = math.degrees(math.asin(dy / ln)), math.degrees(math.atan2(dx, dz))
        frm, to = [a[0] - w / 2, a[1] - h / 2, a[2] - ext], [a[0] + w / 2, a[1] + h / 2, a[2] + ln + ext]
    else:
        rx, ry = math.degrees(math.asin(-dy / ln)), math.degrees(math.atan2(-dx, -dz))
        frm, to = [a[0] - w / 2, a[1] - h / 2, a[2] - ln - ext], [a[0] + w / 2, a[1] + h / 2, a[2] + ext]
    return Box(name, bone, frm, to, mat, rot=[round(rx, 2), round(ry, 2), 0], pivot=list(a), **kw)


def mir(b, name, bone):
    m = mirror(b, name, bone)
    for f in ('east', 'west'):
        if f in m.art:
            lines, pal, gl = m.art[f]
            m.art[f] = ([ln[::-1] for ln in lines], pal, gl)
    return m


def wh(b, face):
    return dict(zip(FACES, face_wh(b, PPU)))[face]


def paint(b, faces, fn, pal, glow=''):
    for f in faces:
        w, h = wh(b, f)
        b.art[f] = (fn(w, h, f), pal, glow)
    return b


def fixed(lines):
    return lambda w, h, f: lines


def check_art(boxes, mats):
    for b in boxes:
        if mats[b.mat].get('pat') == 'clear':
            continue
        for f, (lines, _, _) in b.art.items():
            w, h = wh(b, f)
            assert len(lines) == h and all(len(ln) == w for ln in lines), f'絵の大きさ違い {b.name}.{f}: 面 {w}x{h} / 絵 {len(lines[0])}x{len(lines)}'


MATS = {
    'bd': {'ramp': ['#262b40', '#2f3550', '#39405e', '#444c6c', '#50597a', '#5d6788', '#6b7596', '#7a84a4'], 'pat': 'plain', 'noise': 0.4},
    'nv': {'ramp': ['#14172a', '#1a1e34', '#20253f', '#272d4a', '#2f3655', '#384061', '#424a6d', '#4c5579'], 'pat': 'scale', 'scale_k': 0.8, 'noise': 0.3},
    'pl': {'ramp': ['#8e97ad', '#a0a9bd', '#b1b9cb', '#c1c8d7', '#cfd5e1', '#dbe1ea', '#e6ebf2', '#f0f4f8'], 'pat': 'plain', 'noise': 0.3},
    'bk': {'ramp': ['#0d0d10', '#141417', '#1b1b1f', '#232328', '#2c2c32', '#36363d', '#414149', '#4d4d56'], 'pat': 'plain', 'noise': 0.2},
    'tl': {'ramp': ['#7a6f5a', '#8f846d', '#a49a82', '#b8ae96', '#cac2aa', '#dad3bd', '#e7e1ce', '#f3eee0'], 'pat': 'plain', 'noise': 0.2},
    'cl': {'ramp': ['#000000'] * 8, 'pat': 'clear'},
}

P = {
    'v': '#2a3150', 'V': '#3d4669', 'w': '#eef2f7', 'k': '#131624', 'o': '#8b5a2b', 'O': '#b07a3e', 'W': '#dfe5ee',
    'a': '#f0921a', 'A': '#ffd06a', 'p': '#07080c', 'n': '#1b2036', 'N': '#323a5c', 'Y': '#fff2a0', 'y': '#f3bf32',
    'b': '#5c6789', 'B': '#8a95b4', 't': '#f3eee0', 'T': '#3a3430',
}


def bars(w, h, f):
    """白地に紺の小さな V の横斑（段ごとに半分ずらす）"""
    tile = ['......', '.v..v.', '..vv..', '......']
    return [''.join(tile[y % 4][(x + ((y // 4) % 2) * 3) % 6] for x in range(w)) for y in range(h)]


def disc(w, h, f):
    """顔盤: 左右二つの輪（縁は錆色と黒）、真ん中の縦の筋"""
    out = []
    r = min(w / 4.0, h / 2.0) + 0.6
    for y in range(h):
        row = []
        for x in range(w):
            d = min(math.hypot(x + 0.5 - w * 0.27, y + 0.5 - h * 0.52), math.hypot(x + 0.5 - w * 0.73, y + 0.5 - h * 0.52))
            if d > r:
                c = 'k'
            elif d > r - 1.3:
                c = 'o'
            elif d < r * 0.45:
                c = 'w'
            else:
                c = 'W' if (int(d * 1.5) % 2) else '.'
            if abs(x + 0.5 - w / 2) < 1 and y > h * 0.25:
                c = 'N'
            row.append(c)
        out.append(''.join(row))
    return out


# 耳羽の稲妻（列 0 が内側の下、右上が外の先）: 紺の縁と金の芯
EAR = [
    "........nn",
    ".......nYn",
    "......nYn.",
    ".....nYYn.",
    "....nnYnn.",
    "...nnYYYn.",
    ".....nYn..",
    "....nYn...",
    "...nYn....",
    "..nYnn....",
    ".nNNNnn...",
    "nNNNNNNn..",
]
EAR_BROKEN = [
    "..........",
    "..........",
    "..........",
    "......n.n.",
    "....nnYnn.",
    "...nnYYYn.",
    ".....nYn..",
    "....nYn...",
    "...nYn....",
    "..nYnn....",
    ".nNNNnn...",
    "nNNNNNNn..",
]
# 風切りの先（YZ の板。列 0 が前、下の縁が指のように分かれる）
TIP = [
    "nnnnnnnnnnnnnn",
    "nNnnNnnNnnNnnn",
    "nNnnNnnNnnNnnN",
    "nNnnNnnNnnNnnN",
    ".nn.nn.nn.nnn.",
    ".nn.nn.nn.nn..",
    "..n..n..n..n..",
]
TIP_TORN = [r[:6] + '...' + r[9:] for r in TIP[:3]] + [r[:6] + '...' + r[9:] for r in TIP[3:]]


def head():
    b = [
        Box('head_box', 'head', [-8.5, 33.5, -10.8], [8.5, 48.5, 4.5], 'nv'),
        paint(Box('crown', 'head', [-7.5, 48.5, -9.0], [7.5, 49.8, 3.5], 'nv'), (), None, P),
        paint(Box('disc', 'head', [-8.0, 34.4, -11.8], [8.0, 47.0, -10.4], 'pl'), ('north',), disc, P),
        paint(Box('eye_l', 'head', [1.4, 40.2, -12.8], [5.8, 44.0, -11.6], 'bk'), ('north',),
              fixed(['kkkkkkkkk', 'kaaaAaaak', 'kaapppaak', 'kaapppaak', 'kAaapaaak', 'kaaaaaaak', 'kkaaaaakk'][:8] + ['kkkkkkkkk']), P),
        Box('beak', 'head', [-1.3, 36.6, -13.8], [1.3, 41.6, -11.2], 'bk'),
        Box('beak_hook', 'head', [-0.9, 35.4, -13.6], [0.9, 36.8, -12.0], 'bk'),
        seg('brow_l', 'head', (0.4, 43.4, -12.3), (8.2, 47.4, -12.3), 1.8, 1.8, 'nv'),
        paint(Box('ear_l', 'head', [3.0, 47.0, -4.0], [14.0, 60.0, -4.0], 'cl', rim=False), ('north', 'south'), fixed(EAR), P, 'Yy'),
    ]
    b[0].art = {}
    by = {x.name: x for x in b}
    by['eye_l'].art['north'] = (['kkkkkkkkk', 'kaaaAaaak', 'kaapppaak', 'kaapppaak', 'kAaapaaak', 'kaaaaaaak', 'kkaaaaakk', 'kkkkkkkkk'][:wh(by['eye_l'], 'north')[1]], P, '')
    b.append(mir(by['eye_l'], 'eye_r', 'head'))
    b.append(mir(by['brow_l'], 'brow_r', 'head'))
    # 右の耳羽は先が折れて短い（左右非対称 1）
    er = mir(by['ear_l'], 'ear_r', 'head')
    er.art = {'north': ([ln[::-1] for ln in EAR_BROKEN], P, 'Yy'), 'south': (EAR_BROKEN, P, 'Yy')}
    b.append(er)
    return b


def body():
    return [
        paint(Box('belly', 'body', [-9.4, 8.6, -9.2], [9.4, 22.5, 8], 'pl'), ('north', 'east', 'west'), bars, P),
        Box('belly_lo', 'body', [-7.5, 7.8, -7.0], [7.5, 9.2, 6.5], 'pl'),
        paint(Box('chest', 'body', [-8.4, 21, -8.4], [8.4, 34.5, 6.0], 'pl', rot=[16, 0, 0], pivot=[0, 22, 0]), ('north',), bars, P),
        Box('mantle', 'body', [-8.9, 25.0, -1.5], [8.9, 35.0, 8.4], 'nv', rot=[16, 0, 0], pivot=[0, 22, 0]),
        Box('back_lo', 'body', [-8.6, 11.0, 3.0], [8.6, 28.5, 9.4], 'nv'),
    ]


def wings():
    b = []
    cov = Box('wing_cov_l', 'wing_l', [8.0, 17.5, -5.5], [11.4, 33.6, 8.6], 'nv')
    paint(cov, ('east',), lambda w, h, f: [ln.replace('.', 'W') for ln in bars(w, h, f)], P)
    prim = Box('wing_prim_l', 'wing_l', [8.4, 8.0, -1.5], [10.8, 22.5, 12.0], 'nv', rot=[22, 0, 0], pivot=[9.6, 22, 3])
    tip = paint(Box('wing_tip_l', 'wing_l', [9.6, 1.5, -1.0], [9.6, 9.0, 13.5], 'cl', rot=[22, 0, 0], pivot=[9.6, 22, 3], rim=False),
                ('east', 'west'), fixed(TIP), P)
    tip.art['east'] = ([ln[::-1] for ln in TIP], P, '')
    b += [cov, prim, tip]
    out = []
    for x in b:
        out.append(x)
        m = mir(x, x.name.replace('_l', '_r'), 'wing_r')
        out.append(m)
    # 右の翼は風切りが 1 枚欠ける（左右非対称 2）
    rt = [x for x in out if x.name == 'wing_tip_r'][0]
    rt.art = {'west': ([ln[::-1] for ln in TIP_TORN], P, ''), 'east': (TIP_TORN, P, '')}
    return out


def tail():
    t = Box('tail_fan', 'tail', [-5.5, 13.6, 6.0], [5.5, 16.2, 17.5], 'nv', rot=[-40, 0, 0], pivot=[0, 15, 7])
    return [t, paint(Box('tail_tips', 'tail', [-6.0, 14.9, 16.5], [6.0, 14.9, 20.5], 'cl', rot=[-40, 0, 0], pivot=[0, 15, 7], rim=False),
                     ('up', 'down'), fixed(['nNnnNnnNnnNn', 'nNnnNnnNnnNn', '.n..n..n..n.']), P)]


def legs():
    b = [
        paint(Box('thigh_l', 'leg_l', [1.0, 6.0, -4.8], [7.8, 13.8, 2.6], 'pl'), ('north', 'east', 'west', 'south'), bars, P),
        paint(Box('tarsus_l', 'leg_l', [2.4, 2.0, -4.2], [6.4, 6.6, 0.6], 'pl'), ('north', 'east', 'west'), bars, P),
        Box('foot_l', 'leg_l', [2.2, 0.4, -5.2], [6.6, 2.4, 0.2], 'tl'),
        Box('toe_back_l', 'leg_l', [3.6, 0.2, 0.0], [5.0, 1.8, 2.6], 'tl'),
        Box('claw_back_l', 'leg_l', [3.7, -0.2, 2.4], [4.9, 1.2, 4.2], 'tl', rot=[-30, 0, 0], pivot=[4.3, 1.0, 2.4]),
    ]
    for i, dx in enumerate((-1.6, 0.0, 1.6)):
        x = 4.4 + dx
        b.append(Box(f'toe{i}_l', 'leg_l', [x - 0.7, 0.2, -8.6], [x + 0.7, 1.9, -4.8], 'tl'))
        b.append(Box(f'claw{i}_l', 'leg_l', [x - 0.6, -0.4, -11.0], [x + 0.6, 1.2, -8.2], 'tl', rot=[-35, 0, 0], pivot=[x, 1.0, -8.4],
                     art={'north': (['TT', 'tt', 'tt'], P, '')}))
    out = []
    for x in b:
        out.append(x)
        out.append(mir(x, x.name.replace('_l', '_r'), 'leg_r'))
    return out


def model():
    return head() + body() + wings() + tail() + legs()


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    boxes = model()
    check_art(boxes, MATS)
    r = build(boxes, MATS, BONES, out / 'thunder_owl_F.geo.json', out / 'thunder_owl_F.png', PPU,
              'geometry.thunder_owl_lowpoly', glow_png=out / 'thunder_owl_glow.png')
    print(r)
