# -*- coding: utf-8 -*-
"""灰の王 v2 の初期の箱（STYLE.md 案 B: 広い肩板 + 背の斜めの煙突の翼 + 浮く拳 + 胸の核）。
  python -I tools/models/mob/king_ash_v2_layout.py <作業フォルダ>
  → <作業フォルダ>/king_ash_c{0,1,2}/king_ash_c{n}_F.{geo.json,png}・_glow.png
ここは出発点。形の本番は Blockbench で動かす・回す・足す・消す。
書き出した geo は ka_rebuild.py が箱へ戻し、UV と下塗りを作り直す（名前の頭 ir_/sk_/rs_/hl_/gl_ が素材）。
前は -Z、1 単位 = 1 画素。
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, build  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
GEO = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/king_ash_c{c}_lowpoly.geo.json'

# 影は色相をずらす（煤=紫寄り / 鉄=青寄り / 錆=赤寄り）。合計 15 色
MATS = {
    'sk': {'ramp': ['#100c14', '#1b1417', '#2a1e1d', '#3d2c27', '#573e33'], 'pat': 'plain', 'noise': 0.0},
    'ir': {'ramp': ['#0a0c16', '#151a2a', '#222a40', '#34415c', '#4f607f'], 'pat': 'plain', 'noise': 0.0},
    'rs': {'ramp': ['#34101a', '#5c2619', '#8d4a26', '#c27a3c'], 'pat': 'plain', 'noise': 0.0},
    'hl': {'ramp': ['#060408', '#0d0a0d'], 'pat': 'plain', 'noise': 0.0},
    'as': {'ramp': ['#2c2a33', '#4d4749', '#7c706d', '#aa9b92'], 'pat': 'plain', 'noise': 0.0},
    'gl': {'ramp': ['#c8501a', '#f2862e', '#ffd48a'], 'pat': 'plain', 'noise': 0.0, 'glow': True},
}


def B(name, bone, a, b, rot=None, pivot=None):
    return Box(name, bone, a, b, name[:2], rot=rot, pivot=pivot)



def seg(name, bone, base, ang, length, thick, depth, z=0.0):
    """XY 平面の板 1 枚。base=(x,y) から ang 度（上 +Y を Z 軸まわりに回す。+ で上端が -X）の向きへ length。
    次の板の base は返す先端。"""
    bx, by = base
    box = B(name, bone, [bx - thick / 2, by, z - depth / 2], [bx + thick / 2, by + length, z + depth / 2],
            rot=[0, 0, round(ang, 3)], pivot=[bx, by, 0.0])
    r = math.radians(ang)
    return box, (bx - length * math.sin(r), by + length * math.cos(r))


def chain(prefix, bone, base, ang0, parts, bend, z=0.0):
    """parts=[(長さ, 厚み, 奥行), ...] を、1 枚ごとに bend 度ずつ曲げてつなぐ。前の板へ 0.3 食い込ませる"""
    out = []
    pt, ang = base, ang0
    for j, (ln, th, dp) in enumerate(parts):
        bx, by = pt
        if j:
            r = math.radians(ang - bend)
            pt = (bx + 0.3 * math.sin(r), by - 0.3 * math.cos(r))
        bx_, pt = seg(f'{prefix}{j}', bone, pt, ang, ln, th, dp, z)
        out.append(bx_)
        ang += bend
    return out


def layout(rag_pts):
    b = []
    # --- 裾（robe）: 前後の垂れ布と、足
    b += [
        B('sk_robeF', 'robe_f', [-7.0, 5.0, -5.4], [7.0, 24.0, -3.0]),
        B('rs_robeF_hem', 'robe_f', [-7.4, 4.6, -5.6], [7.4, 6.4, -2.8]),
        B('sk_robeB', 'robe_b', [-7.0, 5.0, 3.0], [7.0, 24.0, 5.4]),
        B('rs_robeB_hem', 'robe_b', [-7.4, 4.6, 2.8], [7.4, 6.4, 5.6]),
        B('ir_legL', 'leg_l', [-5.2, 0.0, -2.6], [-1.6, 8.0, 2.4]),
        B('ir_legR', 'leg_r', [1.6, 0.0, -2.6], [5.2, 8.0, 2.4]),
        B('rs_footL', 'leg_l', [-5.6, 0.0, -4.4], [-1.2, 1.8, 2.6]),
        B('rs_footR', 'leg_r', [1.2, 0.0, -4.4], [5.6, 1.8, 2.6]),
        B('sk_pelvis', 'body', [-6.0, 18.0, -3.6], [6.0, 28.0, 4.0]),
        B('rs_sash', 'body', [-6.4, 24.2, -4.0], [6.4, 25.8, 4.4]),
    ]
    # --- 裾の広がり: 脇の板を外へ傾けて鐘形に
    for s, nm in ((-1, 'L'), (1, 'R')):
        b += [
            B(f'sk_flare{nm}', 'robe_f', [s * 7.0 - (3.4 if s < 0 else 0), 4.0, -4.6], [s * 7.0 + (0 if s < 0 else 3.4), 23.0, 4.6],
              rot=[0, 0, s * 11], pivot=[s * 7.0, 23.0, 0]),
            B(f'rs_flareHem{nm}', 'robe_f', [s * 7.0 - (3.8 if s < 0 else 0), 3.6, -5.0], [s * 7.0 + (0 if s < 0 else 3.8), 5.4, 5.0],
              rot=[0, 0, s * 11], pivot=[s * 7.0, 23.0, 0]),
        ]
    # --- 胸: 絞った腹と広い胸。角を落とす 45° の板
    b += [
        B('sk_waist', 'chest', [-5.6, 27.0, -3.6], [5.6, 33.6, 3.8]),
        B('ir_chest', 'chest', [-8.0, 33.4, -4.8], [8.0, 41.0, 4.8]),
        B('ir_chestCutL', 'chest', [-6.4, 33.4, -6.0], [-3.4, 41.0, -3.0], rot=[0, 45, 0], pivot=[-6.9, 37, -4.5]),
        B('ir_chestCutR', 'chest', [3.4, 33.4, -6.0], [6.4, 41.0, -3.0], rot=[0, -45, 0], pivot=[6.9, 37, -4.5]),
        B('hl_hearthDoor', 'chest', [-3.4, 29.6, -4.9], [3.4, 38.0, -4.2]),
        B('gl_core', 'chest', [-2.0, 31.2, -5.1], [2.0, 36.4, -4.6]),
        B('rs_hearthRimT', 'chest', [-3.8, 38.0, -5.1], [3.8, 39.0, -4.2]),
        B('rs_hearthRimB', 'chest', [-3.8, 28.8, -5.1], [3.8, 29.8, -4.2]),
        B('rs_collar', 'chest', [-6.6, 40.6, -3.6], [6.6, 42.2, 3.8]),
    ]
    # --- 肩板: 2 枚をつないで外へ垂らす（曲げ）。縁に錆の帯
    for s_, nm in ((-1, 'L'), (1, 'R')):
        b += chain(f'ir_paul{nm}', 'chest', (s_ * 6.0, 42.0), s_ * -100.0, [(8.0, 4.4, 14.0), (6.4, 3.6, 12.0)], s_ * -14.0)
        b += chain(f'rs_pauldRim{nm}', 'chest', (s_ * 6.0, 44.6), s_ * -100.0, [(8.0, 0.9, 14.6), (6.4, 0.9, 12.6)], s_ * -14.0)
    # --- 頭: 炉の釜（八角）を大きく。上は絞って煙突へ、鍔と横の角
    b += [
        B('ir_neck', 'head', [-2.8, 41.0, -2.2], [2.8, 43.0, 2.8]),
        B('ir_potA', 'head', [-6.0, 42.4, -6.0], [6.0, 51.0, 6.0]),
        B('ir_potB', 'head', [-6.0, 42.4, -6.0], [6.0, 51.0, 6.0], rot=[0, 45, 0], pivot=[0, 46.7, 0]),
        B('rs_potBand', 'head', [-6.6, 46.4, -6.6], [6.6, 47.6, 6.6]),
        B('rs_brimA', 'head', [-8.0, 50.6, -8.0], [8.0, 51.8, 8.0]),
        B('rs_brimB', 'head', [-8.0, 50.6, -8.0], [8.0, 51.8, 8.0], rot=[0, 45, 0], pivot=[0, 51.2, 0]),
        B('ir_topA', 'head', [-4.2, 51.8, -4.2], [4.2, 55.6, 4.2]),
        B('ir_topB', 'head', [-4.2, 51.8, -4.2], [4.2, 55.6, 4.2], rot=[0, 45, 0], pivot=[0, 53.7, 0]),
        B('hl_face', 'head', [-4.4, 43.2, -6.3], [4.4, 46.4, -5.6]),
        B('gl_eyeL', 'head', [-3.6, 44.2, -6.5], [-0.8, 45.6, -6.0]),
        B('gl_eyeR', 'head', [0.8, 44.2, -6.5], [3.6, 45.6, -6.0]),
        B('ir_hornL', 'head', [-8.6, 47.0, -1.2], [-6.0, 58.0, 1.2], rot=[0, 0, 24], pivot=[-7.3, 47.0, 0]),
        B('ir_hornR', 'head', [6.0, 47.0, -1.2], [8.6, 58.0, 1.2], rot=[0, 0, -24], pivot=[7.3, 47.0, 0]),
        B('gl_hornTipL', 'head', [-8.4, 58.0, -0.9], [-6.2, 59.0, 0.9], rot=[0, 0, 24], pivot=[-7.3, 47.0, 0]),
        B('gl_hornTipR', 'head', [6.2, 58.0, -0.9], [8.4, 59.0, 0.9], rot=[0, 0, -24], pivot=[7.3, 47.0, 0]),
    ]
    # --- 冠: 頭の上の短い煙突（付いている）
    b += [
        B('ir_stack', 'crown', [-1.8, 55.6, -1.8], [1.8, 60.0, 1.8]),
        B('rs_stackRim', 'crown', [-2.4, 60.0, -2.4], [2.4, 61.0, 2.4]),
        B('gl_stackFire', 'crown', [-1.4, 61.0, -1.4], [1.4, 62.0, 1.4]),
    ]
    # --- 腕: 煤の袖（腕）と、浮く拳（前腕。八角・爪・掌の光）
    for s, nm, arm, fore in ((-1, 'L', 'arm_l', 'fore_l'), (1, 'R', 'arm_r', 'fore_r')):
        x = s * 9.0
        xf = s * 15.0
        b += [
            B(f'sk_sleeve{nm}', arm, [x - 2.4, 30.4, -2.6], [x + 2.4, 40.0, 2.6]),
            B(f'rs_cuff{nm}', arm, [x - 2.8, 29.4, -3.0], [x + 2.8, 31.0, 3.0]),
            B(f'ir_fistA{nm}', fore, [xf - 3.6, 14.0, -4.0], [xf + 3.6, 24.0, 4.0]),
            B(f'ir_fistB{nm}', fore, [xf - 3.6, 14.0, -4.0], [xf + 3.6, 24.0, 4.0], rot=[0, 45, 0], pivot=[xf, 19.0, 0.0]),
            B(f'rs_fistBand{nm}', fore, [xf - 4.4, 21.0, -4.4], [xf + 4.4, 22.4, 4.4]),
            B(f'gl_palm{nm}', fore, [xf - 1.8, 14.4, -4.5], [xf + 1.8, 18.0, -4.1]),
        ]
        for i, dz in enumerate((-2.4, 0.0, 2.4)):
            b.append(B(f'ir_claw{nm}{i}', fore, [xf - 0.7, 9.0, dz - 0.7], [xf + 0.7, 14.4, dz + 0.7]))
            b.append(B(f'ir_clawTip{nm}{i}', fore, [xf - 0.4, 6.4, dz - 0.4], [xf + 0.4, 9.0, dz + 0.4]))
    # --- 光る筋: 裾の前を縦に走る 2 本（体の線に沿う）
    b += [B('gl_streakL', 'robe_f', [-4.6, 7.0, -5.7], [-3.8, 22.0, -5.4]), B('gl_streakR', 'robe_f', [3.8, 7.0, -5.7], [4.6, 22.0, -5.4])]
    # --- 背の煙突の翼（rag 骨。根元は太く先は細く 3 節、外へ反る。外側は長く、錆の帯と橙の先）
    for i, (px, py, pz) in enumerate(rag_pts):
        k = abs(i - 5.5)
        L = 10.0 + k * 2.5 if k > 2.5 else 9.0 + k * 1.2
        ang = -(i - 5.5) * 8.0
        w = 2.4 if k > 2.5 else 1.4
        parts = [(L * 0.42, w, 1.8), (L * 0.34, w * 0.72, 1.4), (L * 0.24, w * 0.46, 1.0)]
        bend = -(i - 5.5) * 1.2
        if k > 2.5:
            parts.append((1.2, 0.9, 0.9))
        bxs = chain(f'ir_flue{i}_', f'sw_rag{i}', (px, py), ang, parts, bend, z=pz)
        if k > 2.5:
            bxs[-1].name, bxs[-1].mat = f'gl_flueTip{i}', 'gl'
        b += bxs
        if k > 2.5:
            b.append(B(f'rs_flueBand{i}', f'sw_rag{i}', [px - w / 2 - 0.4, py + L * 0.38, pz - 1.3], [px + w / 2 + 0.4, py + L * 0.38 + 1.2, pz + 1.3],
                       rot=[0, 0, round(ang, 3)], pivot=[px, py, 0.0]))
    return b


def rag_points():
    import json
    g = json.load(open(str(GEO).format(c=0), encoding='utf-8'))['minecraft:geometry'][0]
    d = {x['name']: x['pivot'] for x in g['bones'] if x['name'].startswith('sw_rag')}
    return [tuple(d[f'sw_rag{i}']) for i in range(12)]


if __name__ == '__main__':
    out = Path(sys.argv[1])
    pts = rag_points()
    for c in (0, 1, 2):
        nm = f'king_ash_c{c}'
        d = out / nm
        d.mkdir(parents=True, exist_ok=True)
        r = build(layout(pts), MATS, Path(str(GEO).format(c=c)), d / f'{nm}_F.geo.json', d / f'{nm}_F.png', 1,
                  f'geometry.{nm}_lowpoly', glow_png=d / f'{nm}_glow.png')
        print(nm, r)
