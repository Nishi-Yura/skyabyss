# -*- coding: utf-8 -*-
"""肋の主（lord_rib）の箱の模型（12/02、手順 1 のラフ）。
  python -I tools/models/mob/lord_rib_final.py <出力フォルダ>
深淵の骨の層の主（doc 15 の 9.7「肋の檻の灯守」・doc 36。灯台を吹き消しに来る。描き方は BossRender が textures/lowpoly/lord_rib.png、
PaperCutLayer が主の輪を重ねる）。前は -Z、_l は -X（腕・脚とも）、1 単位 = 2 画素。骨は今の geo のまま。
形: 胸に大きな肋の檻（暗い肉の芯の前に窪みを作り、その中に大きな灯の籠 lamps を吊る。肋は芯の外を回る角材で、前の真ん中は開く）・
檻の肋から吊った小さな灯の籠 8 つ（sw_lamp4・7 は 2・5 と支点が同じなので空）・大きな頭骨（長い鼻づら・開く下あご・頭に肋の冠、左は高く右は折れる）・
左肩だけの肋を扇に重ねた大きな肩当て・左の長く垂れた腕に骨の大きな爪・右手に灯消しの鉤の杖（頭の上まで届き、先の鉤から鐘形の火消しを吊る）・
腰の血の色の裂けた布・細く長い骨の脚と爪の足。大胆な所: 大きな頭と冠・左右で違う肩と腕・吊った灯の群れ。
色: 肉は赤黒 / 肋と骨は生成り（根元は血の赤茶）/ 鉄は黒 / 布は暗い紅。光る所は灯の籠の火だけ（金白。体の赤と離す）。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror, build, seg  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/lord_rib_lowpoly.geo.json'

MATS = {
    'fl': {'ramp': ['#160203', '#220405', '#2e0708', '#3a0b0c', '#471011', '#541616', '#621d1c', '#702522'], 'pat': 'plain', 'noise': 0.5},
    'bn': {'ramp': ['#5e3a32', '#76503f', '#8e664f', '#a67d62', '#bc9576', '#cfac8d', '#dfc3a6', '#ecd8be'], 'pat': 'plain', 'noise': 0.35},
    'ir': {'ramp': ['#0c0a0a', '#141111', '#1c1818', '#252020', '#2f2928', '#3a3231', '#463d3b', '#534846'], 'pat': 'plain', 'noise': 0.25},
    'cr': {'ramp': ['#2a0608', '#360a0c', '#430e10', '#511315', '#5f181a', '#6e1e1f', '#7d2525', '#8c2d2b'], 'pat': 'cloth', 'noise': 0.3},
    'wd': {'ramp': ['#1e1410', '#281b15', '#32231a', '#3d2b20', '#483326', '#543c2c', '#604532', '#6c4e38'], 'pat': 'wood', 'noise': 0.3},
    'gl': {'ramp': ['#e8b850', '#eec462', '#f3cf74', '#f7da88', '#fae39c', '#fcebb2', '#fef2c8', '#fff8e0'], 'pat': 'plain', 'noise': 0.5, 'glow': True},
    'cl': {'ramp': ['#000000'] * 8, 'pat': 'clear'},
}

P = {
    'k': '#0a0303', 'K': '#1c0606', 'r': '#5f181a', 'R': '#8c2d2b', 'x': '#3a0b0c',
    'b': '#c6b493', 'B': '#f1e9d3', 'm': '#857058', 'M': '#9c8769', 'h': '#6a2a20',
    'w': '#f6efdc', 'W': '#cfc4a8', 'i': '#2f2928', 'I': '#5a4e4b', 'g': '#fae39c', 'G': '#fff8e0',
}


def x2(lines):
    out = []
    for ln in lines:
        w = ''.join(c * 2 for c in ln)
        out += [w, w]
    return out


def chain(name, bone, pts, h, w, mat):
    """点の列を角材でつなぐ（肋・冠・鉤など）"""
    return [seg(f'{name}{i}', bone, pts[i], pts[i + 1], h, w, mat) for i in range(len(pts) - 1)]


def rib_ring(lv, y, reach, front):
    """左（-X）の肋 1 本: 背骨から脇を回って前へ。front = 前の端の x（真ん中は開ける）"""
    pts = [(-1.2, y + 1.2, 4.4), (-reach + 0.8, y + 0.6, 3.0), (-reach, y - 0.6, -1.6),
           (-reach + 2.6, y - 1.8, -5.4), (-front, y - 2.6, -5.8)]
    rs = chain(f'rib{lv}_', 'chest', pts, 1.5, 1.3, 'bn')
    for r in rs[:1]:
        r.tiles = [(('north', 'south', 'up', 'down'), ['h'], P, '', 0)]
    return rs


def lamp(name, bone, piv, drop, big=False):
    """吊った灯の籠: 鎖・上の蓋・火・下の蓋・角の枠"""
    x, y, z = piv
    s = 1.2 if not big else 2.2
    top = y - drop
    out = [
        Box(f'{name}_chain', bone, [x - 0.2, top, z - 0.2], [x + 0.2, y + 0.4, z + 0.2], 'ir'),
        Box(f'{name}_cap', bone, [x - 1.0 * s, top - 0.5 * s, z - 1.0 * s], [x + 1.0 * s, top, z + 1.0 * s], 'ir'),
        Box(f'{name}_fire', bone, [x - 0.85 * s, top - 2.8 * s, z - 0.85 * s], [x + 0.85 * s, top - 0.4 * s, z + 0.85 * s], 'gl'),
        Box(f'{name}_base', bone, [x - 1.0 * s, top - 3.2 * s, z - 1.0 * s], [x + 1.0 * s, top - 2.7 * s, z + 1.0 * s], 'ir'),
    ]
    for dx in (-1, 1):
        for dz in (-1, 1):
            out.append(Box(f'{name}_bar{dx}{dz}'.replace('-', 'm'), bone,
                           [x + dx * 0.88 * s - 0.1 * s, top - 2.8 * s, z + dz * 0.88 * s - 0.1 * s],
                           [x + dx * 0.88 * s + 0.1 * s, top - 0.4 * s, z + dz * 0.88 * s + 0.1 * s], 'ir'))
    return out


def lord():
    b = []
    # ================= 胸（chest）: 肉の芯・灯の窪み・肋の檻・背骨・肩の軛
    b += [
        Box('core', 'chest', [-6.2, 29.6, -1.0], [6.2, 46.0, 4.6], 'fl'),
        Box('alcove_wall_l', 'chest', [-6.4, 29.6, -4.6], [-5.6, 46.0, -0.8], 'fl'),
        Box('alcove_wall_r', 'chest', [5.6, 29.6, -4.6], [6.4, 46.0, -0.8], 'fl'),
        Box('alcove_floor', 'chest', [-6.2, 29.2, -5.0], [6.2, 31.0, -0.8], 'fl'),
        Box('belly', 'chest', [-4.6, 26.0, -3.2], [4.6, 30.0, 3.6], 'fl'),
        Box('spine', 'chest', [-1.2, 26.0, 4.2], [1.2, 48.0, 6.2], 'bn'),
    ]
    by = {x.name: x for x in b}
    by['core'].art = {'north': (x2(['xrxxxrxxxrxx', 'xxrxxxxrxxxr'] * 8)[:32], P, '')}
    by['spine'].tiles = [(('south', 'east', 'west'), ['B', 'b', 'm'], P, '', 0)] + \
                        [(('south', 'east', 'west'), ['B', 'b', 'm'], P, '', 4 * i) for i in range(1, 11)]
    # 背の棘（背骨から後ろ上へ 3 本）
    for i, yy in enumerate((44.0, 39.0, 34.0)):
        b.append(seg(f'back_spike{i}', 'chest', (0, yy, 5.6), (0, yy + 3.0, 9.6 - i * 0.8), 1.4, 1.0, 'bn'))
    # 肋の檻: 5 段。下ほど短い
    for lv, (y, reach, front) in enumerate(((44.0, 9.4, 2.2), (40.6, 9.8, 2.0), (37.2, 9.6, 2.2), (33.8, 9.0, 2.6), (30.6, 8.0, 3.2))):
        rs = rib_ring(lv, y, reach, front)
        b += rs
        for r in rs:
            b.append(mirror(r, r.name.replace('rib', 'ribR'), 'chest'))
    # 肩の軛（鎖骨）
    b.append(Box('yoke', 'chest', [-10.4, 45.6, -3.6], [10.4, 48.4, 4.4], 'bn'))
    b.append(Box('yoke_flesh', 'chest', [-7.0, 47.6, -2.6], [7.0, 50.0, 3.6], 'fl'))
    # 左肩（-X）だけの大きな肩当て: 肋を扇に 3 枚重ねる（大胆な非対称 1）
    for i, (dz, up, out) in enumerate(((-3.6, 6.0, 15.0), (0.4, 9.0, 17.0), (4.2, 5.0, 15.6))):
        pts = [(-8.4, 48.6, dz), (-12.0, 50.4 + up * 0.5, dz), (-15.6, 50.0 + up * 0.7, dz * 1.1),
               (-out - 1.0, 46.0 + up * 0.4, dz * 1.15), (-out - 0.4, 41.0, dz * 1.15)]
        for s_ in chain(f'pauldron{i}_', 'chest', pts, 2.4, 3.8 - i * 0.3, 'bn'):
            s_.tiles = [(('north', 'south', 'up', 'down'), ['B'], P, '', 0), (('north', 'south', 'up', 'down'), ['h'], P, '', -1)]
            b.append(s_)
    b.append(Box('pauldron_root', 'chest', [-11.6, 45.4, -4.2], [-7.6, 50.6, 5.4], 'fl'))
    # 右肩（+X）は小さな骨の笠と灯の鉤
    b.append(Box('cap_r', 'chest', [7.8, 46.0, -2.4], [12.0, 49.0, 3.6], 'bn', rot=[0, 0, -14], pivot=[9.0, 47.0, 0.6]))
    # ================= 灯の籠（大）: 檻の窪みの中に吊る
    b += lamp('heart_lamp', 'lamps', (0, 46.0, -2.6), 2.4, big=True)
    # 小さな灯の籠（肋から吊る）。4・7 は 2・5 と同じ支点なので置かない
    piv = {0: (-7.8587, 42.7418, -2.0654), 1: (7.9982, 42.6023, -2.1025), 2: (-8.8455, 39.3468, -2.1585),
           3: (8.5704, 40.004, -2.2185), 5: (8.7657, 39.1203, -2.0855), 6: (-8.655, 36.7469, -2.0987),
           8: (-6.6225, 36.0591, -4.7839), 9: (6.5814, 35.8417, -4.6996)}
    out_z = {0: -6.6, 1: -6.6, 2: -7.0, 3: -7.0, 5: -7.2, 6: -7.0, 8: -7.4, 9: -7.4}
    for i, (x, y, z) in piv.items():
        # 支点（肋の上）から前へ小さな鉤を出し、その先に吊る
        zz = out_z[i]
        b.append(Box(f'lamp{i}_hook', f'sw_lamp{i}', [x - 0.25, y - 0.3, zz], [x + 0.25, y + 0.3, z + 0.4], 'ir'))
        b += lamp(f'lamp{i}', f'sw_lamp{i}', (x, y, zz + 0.3), 1.2 + (i % 3) * 0.7)
    # ================= 頭（head）: 大きな頭骨・長い鼻づら・肋の冠
    b += [
        Box('neck', 'head', [-2.0, 47.6, -1.2], [2.0, 51.6, 3.0], 'bn'),
        Box('cranium', 'head', [-5.8, 51.4, -5.6], [5.8, 61.4, 4.8], 'bn'),
        Box('snout', 'head', [-4.0, 50.4, -11.6], [4.0, 55.0, -5.2], 'bn', rot=[-6, 0, 0], pivot=[0, 53.0, -5.4]),
        Box('brow', 'head', [-6.2, 59.0, -6.6], [6.2, 60.6, -4.8], 'bn', rot=[-10, 0, 0], pivot=[0, 59.8, -5.6]),
        Box('cheek_l', 'head', [-6.6, 53.0, -5.0], [-5.4, 56.4, 0.4], 'bn'),
        Box('cheek_r', 'head', [5.4, 53.0, -5.0], [6.6, 56.4, 0.4], 'bn'),
        Box('teeth_up', 'head', [-3.6, 49.0, -11.2], [3.6, 50.6, -11.2], 'cl', rim=False),
    ]
    by = {x.name: x for x in b}
    sock = ['bbbbbbbbbbbbbbbbbbbbbbb', 'bbkkkkkkbbbbbbbkkkkkkbb', 'bkkkkkkkkbbbbbkkkkkkkkb', 'bkkKRKkkkbbbbbkkkKRKkkb',
            'bkkkRkkkkbbbbbkkkkRkkkb', 'bbkkkkkkbbbbbbbkkkkkkbb', 'bbbkkkkbbbbbbbbbkkkkbbb']
    by['cranium'].art = {'north': (['b' * 23] * 3 + sock + ['b' * 23] * 10, P, ''),
                         'east': (['B' * 21] + ['b' * 21] * 6 + ['bbbbbbbbbbbbbbmmbbbbb', 'bbbbbbbbbbbbbmmmmbbbb'] + ['b' * 21] * 11, P, ''),
                         'west': (['B' * 21] + ['b' * 21] * 6 + ['bbbbbmmbbbbbbbbbbbbbb', 'bbbbmmmmbbbbbbbbbbbbb'] + ['b' * 21] * 11, P, '')}
    by['snout'].art = {'north': (['B' * 16] + ['b' * 16] * 2 + ['bbbbbkkkkkkbbbbb', 'bbbbbbkkkkbbbbbb', 'bbbbbbbkkbbbbbbb'] + ['b' * 16] * 4, P, '')}
    by['teeth_up'].art = {'north': (['wWwWwWwWwWwWwW', 'w.w.w.w.w.w.w.', 'w...w...w...w.'], P, ''),
                          'south': (['wWwWwWwWwWwWwW', 'w.w.w.w.w.w.w.', 'w...w...w...w.'], P, '')}
    # 下あご（jaw）
    b += [
        Box('mandible', 'jaw', [-3.8, 47.6, -11.4], [3.8, 50.4, -3.0], 'bn'),
        Box('teeth_lo', 'jaw', [-3.4, 50.4, -11.0], [3.4, 51.8, -11.0], 'cl', rim=False,
            art={'north': (['.w...w...w...', '.w.w.w.w.w.w.', 'WwWwWwWwWwWwW'], P, ''),
                 'south': (['.w...w...w...', '.w.w.w.w.w.w.', 'WwWwWwWwWwWwW'], P, '')}),
    ]
    # 肋の冠: 左（-X）は高く 3 本、右は 2 本で 1 本は折れる（大胆な非対称 2）
    crowns = [
        ('crown_l0', [(-3.8, 61.0, -2.0), (-6.4, 64.6, -2.6), (-7.2, 69.0, -1.6), (-6.0, 72.4, 0.0)], 1.6),
        ('crown_l1', [(-4.8, 60.6, 1.6), (-8.2, 63.4, 2.0), (-10.0, 67.0, 2.6), (-9.6, 69.8, 3.8)], 1.4),
        ('crown_l2', [(-1.4, 61.2, 0.2), (-2.2, 65.4, 0.4), (-1.8, 68.6, 1.6)], 1.2),
        ('crown_r0', [(3.8, 61.0, -2.0), (6.2, 64.4, -2.6), (6.8, 67.6, -1.6)], 1.6),
        ('crown_r1', [(4.8, 60.6, 1.6), (7.6, 63.0, 2.0), (8.2, 64.6, 2.4)], 1.4),
    ]
    for nm, pts, th in crowns:
        for s_ in chain(nm + '_', 'head', pts, th, th, 'bn'):
            s_.tiles = [(('north', 'south', 'up', 'down'), ['B'], P, '', 0)]
            b.append(s_)
    b.append(Box('crown_break', 'head', [7.4, 67.0, -2.8], [8.6, 67.6, -1.4], 'bn', rot=[0, 0, -20], pivot=[6.0, 66.4, -2.0]))
    # ================= 左腕（-X）: 長く垂れる。骨の大きな爪
    b += [
        seg('upper_l', 'arm_l', (-10.6, 47.0, 0.8), (-11.8, 36.0, -0.2), 2.6, 2.6, 'bn'),
        seg('meat_l', 'arm_l', (-10.8, 45.0, 0.8), (-11.5, 39.0, 0.2), 3.6, 3.6, 'fl'),
        Box('elbow_l', 'fore_l', [-13.2, 34.0, -1.8], [-10.2, 37.4, 1.2], 'fl'),
        seg('fore_l', 'fore_l', (-11.6, 35.6, -0.4), (-12.4, 20.0, -4.6), 2.2, 2.4, 'bn'),
        seg('wrap_l', 'fore_l', (-11.8, 31.0, -1.6), (-12.1, 25.0, -3.2), 3.0, 3.2, 'fl'),
        Box('palm_l', 'fore_l', [-14.2, 16.6, -7.4], [-10.6, 20.6, -3.4], 'bn'),
    ]
    for i, (dx, dz) in enumerate(((-1.4, -1.2), (0.0, -1.8), (1.4, -1.2), (-1.8, 1.4))):
        f = seg(f'claw_l{i}', 'fore_l', (-12.4 + dx, 17.4, -5.4 + dz * 0.6), (-12.6 + dx * 1.3, 12.4, -7.6 + dz * 2.2), 1.0, 1.0, 'bn')
        f.tiles = [(('north', 'south', 'up', 'down'), ['wwwB'], P, '', 0)]
        b.append(f)
    # ================= 右腕（+X）: 灯消しの鉤の杖を持つ
    b += [
        seg('upper_r', 'arm_r', (10.6, 47.0, 0.8), (11.6, 36.0, -0.2), 2.6, 2.6, 'bn'),
        seg('meat_r', 'arm_r', (10.8, 45.0, 0.8), (11.5, 39.0, 0.2), 3.6, 3.6, 'fl'),
        Box('elbow_r', 'fore_r', [10.2, 34.0, -1.8], [13.2, 37.4, 1.2], 'fl'),
        seg('fore_r', 'fore_r', (11.6, 35.6, -0.4), (12.0, 27.6, -3.4), 2.2, 2.4, 'bn'),
        Box('hand_r', 'fore_r', [10.4, 24.4, -5.4], [13.6, 28.4, -1.8], 'bn'),
        Box('staff', 'fore_r', [11.4, 4.0, -4.2], [12.6, 61.0, -3.0], 'wd'),
        Box('staff_foot', 'fore_r', [11.2, 3.2, -4.4], [12.8, 6.0, -2.8], 'ir'),
        Box('staff_ring', 'fore_r', [11.1, 58.6, -4.5], [12.9, 60.2, -2.7], 'ir'),
    ]
    for s_ in chain('crook', 'fore_r', [(12.0, 60.6, -3.6), (12.0, 64.0, -5.2), (12.0, 65.0, -8.8), (12.0, 62.8, -11.4)], 1.3, 1.3, 'ir'):
        b.append(s_)
    # 鉤の先の鐘形の火消し（鉄の円錐を 3 段）
    b += [
        Box('snuffer_link', 'fore_r', [11.8, 60.4, -11.6], [12.2, 62.8, -11.2], 'ir'),
        Box('snuffer_a', 'fore_r', [11.4, 59.2, -12.0], [12.6, 60.6, -10.8], 'ir'),
        Box('snuffer_b', 'fore_r', [10.9, 57.4, -12.5], [13.1, 59.4, -10.3], 'ir'),
        Box('snuffer_c', 'fore_r', [10.4, 56.2, -13.0], [13.6, 57.6, -9.8], 'ir'),
    ]
    # ================= 腰（body）: 骨盤・血の色の裂けた布
    tat = ['RRRRRRRRRRRR', 'rrrrrrrrrrrr', 'rrrrrrrrrrrr', 'rrxrrrrrxrrr', 'rrrrrxrrrrrr', 'rr.rrrr.rrr.', 'r..rr.r..rr.', '...r.....r..']
    b += [
        Box('pelvis', 'body', [-5.6, 25.4, -3.0], [5.6, 30.6, 3.4], 'bn'),
        Box('sash', 'body', [-6.0, 27.8, -3.4], [6.0, 29.6, 3.8], 'cr'),
        Box('tatter_f', 'body', [-5.6, 15.0, -3.5], [5.6, 28.0, -3.5], 'cl', rim=False,
            art={'north': (tat, P, ''), 'south': (tat, P, '')}),
        Box('tatter_b', 'body', [-5.6, 13.0, 3.9], [5.6, 28.0, 3.9], 'cl', rim=False,
            art={'north': ([t[::-1] for t in tat], P, ''), 'south': ([t[::-1] for t in tat], P, '')}),
    ]
    # ================= 脚（左 = -X）: 細く長い骨・腱の肉・爪の足
    legs = [
        seg('thigh_l', 'leg_l', (-5.0, 27.0, 0.0), (-5.3, 15.4, -1.6), 2.6, 2.6, 'bn'),
        seg('thigh_meat_l', 'leg_l', (-5.0, 25.0, 0.4), (-5.2, 19.0, -0.6), 3.6, 3.4, 'fl'),
        Box('knee_l', 'shin_l', [-6.8, 13.8, -3.0], [-3.8, 16.8, 0.0], 'bn'),
        seg('shin_l', 'shin_l', (-5.3, 15.0, -1.4), (-5.3, 2.4, 1.6), 2.2, 2.2, 'bn'),
        Box('heel_l', 'shin_l', [-6.6, 0.0, -1.0], [-4.0, 2.8, 2.6], 'bn'),
    ]
    for i, dx in enumerate((-1.2, 0.0, 1.2)):
        t = seg(f'toe_l{i}', 'shin_l', (-5.3 + dx * 0.6, 1.2, 0.0), (-5.3 + dx * 1.4, 0.4, -5.4), 1.2, 1.0, 'bn')
        t.tiles = [(('north', 'south', 'up', 'down'), ['wwB'], P, '', 0)]
        legs.append(t)
    b += legs
    for l_ in legs:
        bone = {'leg_l': 'leg_r', 'shin_l': 'shin_r'}[l_.bone]
        b.append(mirror(l_, l_.name[:-2] + '_r' if l_.name.endswith('_l') else l_.name.replace('_l', '_r'), bone))
    return b


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    r = build(lord(), MATS, BONES, out / 'lord_rib_F.geo.json', out / 'lord_rib_F.png', 2,
              'geometry.lord_rib_lowpoly', glow_png=out / 'lord_rib_glow.png')
    print(r)
