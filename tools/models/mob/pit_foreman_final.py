# -*- coding: utf-8 -*-
"""骨鯨の兜の坑頭（pit_foreman）の箱の模型（12/02、手順 1 のラフ）。
  python -I tools/models/mob/pit_foreman_final.py <出力フォルダ>
鯨骨の坑の中ボス。担いだ骨の槌で地割り・薙ぎ、足踏み、跳び割り、背の骨塊を投げる（doc 55 の 4・5）。前は -Z、左（_l）は +X。骨は今の geo のまま。
形: 背が高く樽のような胴と短い脚の坑夫の頭。頭は鯨の頭骨をかぶった兜（前へ突き出た嘴・横の顎骨の頬当て・後ろへ並ぶ背骨の棘）。
右手で骨の槌（鯨の背骨の塊を肋骨の柄に鉄の輪で締めたもの）を肩に担ぎ、槌の頭は背の後ろ。背に骨塊を積んだ背負い枠（投げる骨）。
左肩だけ大きな肩甲骨の肩当て（左右非対称: 槌・肩当て・背の荷）。
色: 服は焦げ茶の革と錆び色の帯 / 兜・槌の頭・肩当ては骨の生成り / 輪と籠手は暗い鉄 / 枠は木。
光る所は兜の嘴の上の坑夫の灯（鯨の潮吹きの穴にはめた灯）だけ。兜の下の顔は影の中の小さな目（光らない）。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror, build, seg, face_wh  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/pit_foreman_lowpoly.geo.json'
PPU = 2

MATS = {
    'lt': {'ramp': ['#22180f', '#2c2015', '#37281b', '#423021', '#4d3927', '#58422e', '#644b35', '#70553c'], 'pat': 'plain', 'noise': 0.4},
    'rs': {'ramp': ['#3e1a10', '#4c2114', '#5a2918', '#68311c', '#763a21', '#844427', '#914e2d', '#9e5834'], 'pat': 'cloth', 'noise': 0.3},
    'sk': {'ramp': ['#4a3226', '#563b2d', '#624434', '#6e4e3b', '#7a5843', '#86624b', '#916c53', '#9c775c'], 'pat': 'plain', 'noise': 0.3},
    'bn': {'ramp': ['#6e6450', '#837861', '#988d74', '#aca288', '#bfb69c', '#d0c8b0', '#dfd8c3', '#ece7d5'], 'pat': 'plain', 'noise': 0.4},
    'ir': {'ramp': ['#1f2125', '#282b30', '#31353b', '#3b3f46', '#464a52', '#51565e', '#5c616a', '#686d76'], 'pat': 'metal', 'noise': 0.3},
    'wd': {'ramp': ['#2e2012', '#3a2a17', '#46331d', '#523c23', '#5e4629', '#6a5030', '#765a37', '#82643e'], 'pat': 'wood', 'noise': 0.3},
    'gl': {'ramp': ['#c07a20', '#d08b28', '#de9c32', '#e9ae40', '#f2c052', '#f8d26a', '#fce38c', '#fff2b8'], 'pat': 'plain', 'noise': 0.2, 'glow': True},
    'cl': {'ramp': ['#000000'] * 8, 'pat': 'clear'},
}

P = {
    'k': '#0e0a08', 'K': '#1c140f', 'e': '#c9a05a', 'b': '#57483c', 'B': '#3a3029',
    'w': '#ece7d5', 'W': '#bfb69c', 'v': '#988d74', 'V': '#6e6450',
    'i': '#31353b', 'I': '#686d76', 'r': '#844427', 'R': '#5a2918', 'l': '#37281b', 'L': '#70553c',
}


def T(box, faces, rows, y0=0, gl=''):
    box.tiles.append((tuple(faces), rows, P, gl, y0))
    return box


def A(box, face, rows, gl=''):
    if box.mat != 'cl':
        i = ('north', 'south', 'east', 'west', 'up', 'down').index(face)
        w, h = face_wh(box, PPU)[i]
        assert len(rows) == h and all(len(r) == w for r in rows), f'{box.name}.{face}: 面 {w}x{h} / 絵 {len(rows[0])}x{len(rows)}'
    box.art[face] = (rows, P, gl)
    return box


ALL4 = ('north', 'south', 'east', 'west')
SIDES = ('east', 'west')
STITCH = ['LllLllLl']                     # 革の上の縁の縫い目
BELT_T = ['iiiiiiii', 'IiiiIiii', 'iiiiiiii']
BONE_RING = ['VvvVvvVv']                  # 骨の板の下の縁の段
# 兜の下の顔（20 x 16、北）: 影の中の小さな目と、灰茶の髭
FACE = ['kkkkkkkkkkkkkkkkkk'] * 3 + [
    'kkkeKkkkkkkkkkKekk',
    'kkkkKKkkkkkkkKKkkk',
    'kkkkkkkkKKkkkkkkkk',
    'KkkkkkKbbbbKkkkkkK',
    'BbbKkbbbBBbbbkkbbB',
    'BbbbbbbbBBbbbbbbbB',
    'BbbbbbbbbbbbbbbbbB',
    'BBbbbbbbbbbbbbbbBB',
    'BBBbbbbbbbbbbbbBBB',
    'BBBBbbbbbbbbbbBBBB',
    'BBBBBBbbbbbbBBBBBB',
]
# 嘴の前（22 x 9、北）: 骨の縁と、下の歯の列
BEAK_N = ['wwwwwwwwwwwwwwwwwwww'] + ['Wvvvvvvvvvvvvvvvvvvw'] * 3 + [
    'WvvVvvvvvvvvvvvvVvvW',
    'VvVVvvvvvvvvvvvvVVvV',
    'VVVVVVVVVVVVVVVVVVVV',
    'wkwkwkwkwkwkwkwkwkwk',
    'wWkwWkwWkwWkwWkwWkwW',
]


def vert_face(w, h):
    # 背骨の塊の端の面: 中に暗い髄の穴、まわりに段の輪
    rows = []
    for y in range(h):
        r = ''
        for x in range(w):
            d = ((x - (w - 1) / 2) ** 2 + (y - (h - 1) / 2) ** 2) ** 0.5
            r += 'K' if d < 4.5 else ('V' if d < 6.5 else ('v' if d < 9.5 else 'W'))
        rows.append(r)
    return rows


def legs():
    b = [
        T(Box('thigh_l', 'leg_l', [2.6, 9.0, -3.8], [9.8, 19.6, 3.8], 'lt'), ALL4, STITCH),
        Box('shin_l', 'leg_l', [3.0, 4.0, -3.6], [9.4, 10.0, 3.6], 'lt'),
        T(Box('boot_l', 'leg_l', [2.4, 0.0, -6.6], [10.0, 5.2, 4.0], 'ir'), ALL4, ['IiiI'], 0),
        Box('knee_l', 'leg_l', [3.4, 8.0, -4.6], [9.0, 12.0, -3.4], 'ir'),
    ]
    out = []
    for x in b:
        out.append(x)
        out.append(mirror(x, x.name[:-2] + '_r', 'leg_r'))
    return out


def torso():
    b = [
        # 腰と帯（骨 body）
        T(Box('hips', 'body', [-9.6, 16.6, -6.6], [9.6, 23.6, 6.6], 'lt'), ALL4, STITCH),
        T(Box('belt', 'body', [-10.0, 21.0, -7.0], [10.0, 24.0, 7.0], 'ir'), ALL4, BELT_T),
        Box('buckle', 'body', [-2.4, 20.4, -7.6], [2.4, 24.6, -6.8], 'bn'),
        # 樽の胴と厚い胸（骨 torso）
        T(T(Box('belly', 'torso', [-10.4, 23.0, -8.8], [10.4, 33.0, 7.4], 'lt'), ALL4, STITCH), ALL4, ['RrrRrrrR'], -2),
        T(Box('chest', 'torso', [-11.6, 32.0, -7.8], [11.6, 40.6, 7.8], 'lt'), ALL4, STITCH),
        Box('sash', 'torso', [-11.0, 26.0, -9.4], [11.0, 30.0, -8.6], 'rs'),
        Box('sash_b', 'torso', [-11.0, 26.0, 7.4], [11.0, 30.0, 8.2], 'rs'),
        Box('collar', 'torso', [-7.2, 39.6, -5.8], [7.2, 42.0, 5.4], 'rs'),
        # 背負い枠（木）と骨塊（投げる骨）
        Box('frame_l', 'torso', [5.6, 22.0, 7.6], [7.4, 44.0, 9.4], 'wd'),
        Box('frame_r', 'torso', [-7.4, 22.0, 7.6], [-5.6, 44.0, 9.4], 'wd'),
        Box('frame_x', 'torso', [-7.8, 24.0, 7.8], [7.8, 26.0, 13.0], 'wd'),
        T(Box('load_a', 'torso', [-6.8, 26.0, 8.8], [0.6, 32.4, 15.0], 'bn', rot=[0, 10, 8], pivot=[-3, 29, 12]), ALL4, BONE_RING, -1),
        T(Box('load_b', 'torso', [-0.8, 30.6, 9.0], [6.4, 37.0, 14.6], 'bn', rot=[-8, -14, -12], pivot=[3, 34, 12]), ALL4, BONE_RING, -1),
        T(Box('load_c', 'torso', [-5.4, 35.6, 9.4], [0.8, 41.0, 14.2], 'bn', rot=[6, 20, -4], pivot=[-2, 38, 12]), ALL4, BONE_RING, -1),
        seg('rib_a', 'torso', (-3.6, 38.0, 12.0), (-7.4, 48.0, 16.0), 1.6, 1.6, 'bn'),
        seg('rib_b', 'torso', (3.0, 36.0, 12.0), (6.8, 45.0, 17.0), 1.6, 1.6, 'bn'),
        Box('rope', 'torso', [-8.0, 31.0, 7.2], [8.0, 32.4, 16.8], 'wd'),
    ]
    return b


def head():
    pv = [0, 40, -1]
    b = [
        A(Box('face', 'head', [-4.5, 41.4, -6.4], [4.5, 48.4, 2.4], 'sk'), 'north', FACE),
        # 兜: 鯨の頭骨（丸い頭蓋・前へ突き出た嘴・横の顎骨・後ろの背骨の棘）
        T(Box('dome', 'head', [-7.0, 47.4, -8.4], [7.0, 54.0, 5.0], 'bn'), ALL4, BONE_RING, -1),
        Box('dome_top', 'head', [-5.0, 54.0, -6.4], [5.0, 55.4, 3.0], 'bn'),
        A(Box('beak', 'head', [-5.0, 46.2, -17.6], [5.0, 50.6, -7.6], 'bn', rot=[8, 0, 0], pivot=[0, 48.6, -8]), 'north', BEAK_N),
        Box('lamp_cup', 'head', [-2.0, 50.4, -15.6], [2.0, 52.6, -11.6], 'ir', rot=[8, 0, 0], pivot=[0, 48.6, -8]),
        Box('lamp', 'head', [-1.4, 50.8, -16.4], [1.4, 52.4, -15.4], 'gl', rim=False, rot=[8, 0, 0], pivot=[0, 48.6, -8]),
        Box('jawbone_l', 'head', [4.8, 41.0, -15.0], [6.8, 44.0, 1.0], 'bn', rot=[-16, -6, -4], pivot=[5.8, 44, 0]),
        Box('brow_l', 'head', [3.0, 49.0, -9.6], [7.6, 51.0, -6.6], 'bn', rot=[0, -10, -10], pivot=[5, 48.6, -8]),
        Box('crest', 'head', [0, 51.4, -4.0], [0, 59.4, 8.0], 'cl', rim=False,
            art={'east': (['..w...w.....', '.wW..wW..w..', 'wWW.wWW.wW.w', 'WWWWWWWWWWWW'], P, ''),
                 'west': (['.....w...w..', '..w..Ww..Ww.', 'w.Ww.WWw.WWw', 'WWWWWWWWWWWW'], P, '')}),
    ]
    out = []
    for x in b:
        out.append(x)
        if x.name.endswith('_l'):
            out.append(mirror(x, x.name[:-2] + '_r', 'head'))
    return out


def arms():
    b = [
        # 左腕: 下げた腕・前へ出た籠手の拳。肩には大きな肩甲骨の肩当て（左だけ）
        seg('uarm_l', 'arm_l', (12.6, 38.0, 0.0), (14.2, 28.0, -2.0), 5.8, 5.8, 'lt'),
        seg('farm_l', 'arm_l', (14.2, 29.0, -2.0), (13.8, 19.0, -7.6), 5.0, 5.0, 'lt'),
        T(Box('gaunt_l', 'arm_l', [11.0, 13.6, -11.0], [16.6, 20.6, -5.0], 'ir'), ALL4, ['IiiI'], 0),
        Box('cuff_l', 'arm_l', [11.2, 20.0, -9.0], [16.4, 23.0, -3.8], 'ir', rot=[-28, 0, 0], pivot=[13.8, 21, -6]),
        T(Box('pauld_l', 'arm_l', [8.4, 37.4, -6.2], [16.8, 45.0, 6.2], 'bn', rot=[0, 0, -18], pivot=[11, 41, 0]), ALL4, BONE_RING, -1),
        Box('pauld_l2', 'arm_l', [14.0, 33.4, -6.0], [18.2, 39.0, 6.0], 'bn', rot=[0, 0, -30], pivot=[15, 38, 0]),
        Box('scap_spike', 'arm_l', [12.0, 45.0, -2.0], [14.0, 50.0, 4.0], 'bn', rot=[-14, 0, -24], pivot=[13, 45, 1]),
        # 右腕: 上へ曲げて槌の柄を肩で握る
        Box('pauld_r', 'arm_r', [-15.0, 37.4, -5.4], [-8.0, 43.4, 5.4], 'ir', rot=[0, 0, 14], pivot=[-11, 40, 0]),
        seg('uarm_r', 'arm_r', (-13.0, 38.0, 0.0), (-15.0, 45.0, -2.0), 5.6, 5.6, 'lt'),
        seg('farm_r', 'arm_r', (-15.0, 45.0, -2.0), (-12.4, 50.0, 0.6), 4.8, 4.8, 'lt'),
        T(Box('gaunt_r', 'arm_r', [-15.2, 47.6, -2.2], [-9.6, 53.0, 3.2], 'ir'), ALL4, ['IiiI'], 0),
        # 槌: 肋骨の柄（握りの前へ少し出る）と、背の後ろの鯨の背骨の塊
        seg('haft', 'arm_r', (-12.8, 52.6, -5.0), (-6.4, 40.6, 25.0), 2.2, 2.2, 'bn'),
        seg('haft_wrap', 'arm_r', (-12.2, 51.6, -1.4), (-11.4, 50.2, 3.0), 2.8, 2.8, 'wd'),
        T(Box('hhead', 'arm_r', [-12.8, 33.6, 22.0], [0.2, 46.8, 32.4], 'bn'), ALL4, BONE_RING, -1),
        Box('hband_a', 'arm_r', [-13.4, 33.0, 23.6], [0.8, 47.4, 25.6], 'ir'),
        Box('hband_b', 'arm_r', [-13.4, 33.0, 28.8], [0.8, 47.4, 30.8], 'ir'),
        Box('hspine_u', 'arm_r', [-8.2, 46.6, 24.4], [-4.4, 52.0, 30.0], 'bn', rot=[-12, 0, 0], pivot=[-6.3, 46.6, 27]),
        Box('hspine_d', 'arm_r', [-8.2, 28.8, 24.4], [-4.4, 33.8, 30.0], 'bn', rot=[12, 0, 0], pivot=[-6.3, 33.8, 27]),
        Box('hwing_r', 'arm_r', [-17.6, 37.0, 24.4], [-12.6, 43.4, 30.0], 'bn', rot=[0, 0, -10], pivot=[-12.6, 40, 27]),
        Box('hwing_l', 'arm_r', [0.0, 37.0, 24.4], [5.0, 43.4, 30.0], 'bn', rot=[0, 0, 10], pivot=[0, 40, 27]),
    ]
    hh = [x for x in b if x.name == 'hhead'][0]
    A(hh, 'south', vert_face(26, 26))
    A(hh, 'north', vert_face(26, 26))
    return b


def model():
    return legs() + torso() + head() + arms()


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    r = build(model(), MATS, BONES, out / 'pit_foreman_F.geo.json', out / 'pit_foreman_F.png', PPU,
              'geometry.pit_foreman_lowpoly', glow_png=out / 'pit_foreman_glow.png')
    print(r)
