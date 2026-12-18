# -*- coding: utf-8 -*-
"""骨の王 v2 の初期の箱（STYLE.md 案 B 背骨の蛇王 + 配色 1 骨と煤）。出発点: 形の本番は Blockbench で直す。
  本体 = 尾の巻いた台座 + S 字の背骨 + 肋の檻 + 獣の頭蓋 / 浮遊1 = 背の肋の扇（sw_rib0〜9）/ 浮遊2 = 左右の骨の手（arm・fore）/ 核 = 胸の灯
前は -Z、1 単位 = 1 画素。箱の名前は '<素材2字>_<名>'（素材: bn 骨 / dk 古い骨 / rb 黒い布 / cr 暗い紅 / hl 洞 / gl 光）。
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
GEO = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/king_bone_c{c}_lowpoly.geo.json'
FAN = (0.0, 38.0, 8.5)  # 肋の扇の中心（sw_rib の支点）
FAN_ANG = [-77 + 22 * i for i in range(8)]
FAN_SKIP = (0, 2, 5, 7)  # 12/04: 扇が忙しいので長い 4 本だけ  # 扇の 8 本の向き（度、+ が +X 側）。sw_rib0〜7 を使い、8・9 は箱なし

# 影は色相をずらす（骨 = 暗い側は赤褐色 / 布 = 青紫 / 光 = 紅）。合計 22 色
MATS = {
    'bn': {'ramp': ['#4a3f3c', '#6e6256', '#9a8c76', '#c8b99b', '#ece0c4', '#fff6dc'], 'pat': 'plain', 'noise': 0.0},
    'dk': {'ramp': ['#1d1618', '#2e2322', '#463631', '#614b3f'], 'pat': 'plain', 'noise': 0.0},
    'rb': {'ramp': ['#07080f', '#0e1020', '#171b32', '#232a47'], 'pat': 'plain', 'noise': 0.0},
    'cr': {'ramp': ['#2a0a10', '#4a121a', '#721c22'], 'pat': 'plain', 'noise': 0.0},
    'hl': {'ramp': ['#030305', '#08080c'], 'pat': 'plain', 'noise': 0.0},
    'gl': {'ramp': ['#b01c16', '#ee4a28', '#ffc890'], 'pat': 'plain', 'noise': 0.0, 'glow': True},
    'cs': {'ramp': ['#9a8c76', '#ece0c4'], 'pat': 'clear', 'noise': 0.0},  # 透ける殻（面は透明、縁の線は kb_decor が描く）
}


def B(name, bone, a, b, rot=None, pivot=None):
    return Box(name, bone, a, b, name[:2], rot=rot, pivot=pivot)


def vrod(name, bone, p0, p1, t, d):
    """XY 面の棒（p0→p1、幅 t・奥行 d）。z の回しで傾ける"""
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    ln = math.hypot(dx, dy)
    ang = math.degrees(math.atan2(dx, dy))
    z = p0[2]
    return B(name, bone, [p0[0] - t / 2, p0[1], z - d / 2], [p0[0] + t / 2, p0[1] + ln, z + d / 2],
             rot=[0, 0, round(ang, 3)] if abs(ang) > 0.01 else None, pivot=[p0[0], p0[1], z] if abs(ang) > 0.01 else None)


def hrod(name, bone, p0, p1, t, h):
    """XZ 面の棒（p0→p1、奥行 t・高さ h）。y の回しで向ける"""
    dx, dz = p1[0] - p0[0], p1[2] - p0[2]
    ln = math.hypot(dx, dz)
    ang = math.degrees(math.atan2(-dz, dx))
    cx, cz = (p0[0] + p1[0]) / 2, (p0[2] + p1[2]) / 2
    y = p0[1]
    return B(name, bone, [cx - ln / 2, y - h / 2, cz - t / 2], [cx + ln / 2, y + h / 2, cz + t / 2],
             rot=[0, round(ang, 3), 0] if abs(ang) > 0.01 else None, pivot=[cx, y, cz] if abs(ang) > 0.01 else None)


CAGE_R = 13.0


def robe():
    """裂けた黒い衣。腰（y 29、半径 10.5）から裾（y 1、半径 15）へ広がる長い板を楕円に並べる（段にしない）。
    外と内の 2 枚をずらして重ね、裾の長短をばらす。前（-Z）は開けて背骨と尾を見せ、開きの両縁に紅の光る筋"""
    from mobkit import rod_up
    out = []
    n = 18
    for layer, (rt, rb_, off, th) in enumerate(((10.6, 15.0, 0.0, 1.2), (9.8, 13.6, 0.5, 1.0))):
        for k in range(n):
            t = 2 * math.pi * (k + off + 0.5) / n
            dev = abs(((math.degrees(t) - 180 + 180) % 360) - 180)
            if dev < 36:
                continue
            yb = 1.0 + ((k * 7 + layer * 4) % 5) * 1.1  # 裾の長短
            top = (rt * math.sin(t), 29.0, 0.4 + rt * math.cos(t))
            bot = (rb_ * math.sin(t), yb, 0.4 + rb_ * math.cos(t))
            w = 2 * math.pi * rb_ / n * 1.15
            bone = 'robe_b' if math.cos(t) > 0 else 'robe_f'
            m = 'rb' if layer == 0 else 'dk'
            out.append(rod_up(f'{m}_robe{layer}_{k}', bone, bot, top, w, th, m))
            if layer == 0 and k % 3 == 1:  # 裾の縁の暗い紅
                out.append(rod_up(f'cr_hem{k}', bone, bot, (bot[0] + (top[0] - bot[0]) * 0.06, bot[1] + (top[1] - bot[1]) * 0.06, bot[2] + (top[2] - bot[2]) * 0.06), w + 0.1, th + 0.1, 'cr'))
    # 前の開きの両縁を走る光る筋（体の線に沿う光）
    for sgn in (-1, 1):
        t = math.pi + sgn * math.radians(38)
        top = (10.2 * math.sin(t), 29.0, 0.4 + 10.2 * math.cos(t) - 0.4)
        bot = (14.6 * math.sin(t), 2.0, 0.4 + 14.6 * math.cos(t) - 0.4)
        out.append(rod_up(f'gl_seam{"LR"[sgn > 0]}', 'robe_f', bot, top, 0.8, 0.8, 'gl'))
    return out


def rib_cage():
    """肋の檻（12/04 作り直し）: 背骨の左右から出て、体の前へ回り込む横向きの弧 7 対。
    真ん中の段がいちばん長く張り出し、上下ほど短い。前へ行くほど下がる（本物の肋の傾き）。
    下の 2 対は短い浮き肋。前の胸骨の手前で止め、真ん中を開けて核を見せる。1 本 6 節で先を細くする"""
    from mobkit import rod_fwd
    out = []
    cz = 0.6           # 檻の中心の奥行き
    ys = (40.4, 38.0, 35.6, 33.2, 30.8, 28.4, 26.2)
    rr = (7.0, 9.6, 11.6, 12.6, 12.2, 10.6, 8.4)        # 横の張り
    tmax = (158, 162, 160, 156, 148, 118, 96)            # 回り込む角（0 = 背、180 = 前）
    n = 6
    for k, (y, R, tm) in enumerate(zip(ys, rr, tmax)):
        D = R * 0.72   # 奥行きの張り
        drop = 4.2 + k * 0.2
        for sgn, nm in ((-1, 'L'), (1, 'R')):
            pts = []
            for j in range(n + 1):
                t = math.radians(14 + (tm - 14) * j / n)
                pts.append((sgn * R * math.sin(t), y - drop * (j / n) ** 1.4, cz + D * math.cos(t)))
            for j in range(n):
                th = 1.5 - 0.08 * j
                m = 'dk' if j == 0 else 'bn'
                out.append(rod_fwd(f'{m}_rib{k}{nm}{j}', 'chest', pts[j], pts[j + 1], th, th * 1.3, m, ext0=0.25, ext1=0.25))
    return out


def layout():
    b = []
    # ===== 台座（body）: 背骨の尾が暗い芯に 1 周半巻きつき、先を細くして地へ降りる
    b += [B('dk_core', 'body', [-3.2, 0, -3.2], [3.2, 8.4, 3.2], rot=[0, 45, 0], pivot=[0, 4.2, 0]),
          B('dk_coreFoot', 'body', [-4.4, 0, -4.4], [4.4, 1.6, 4.4], rot=[0, 20, 0], pivot=[0, 0.8, 0])]
    th_, k = 0.0, 0
    sz = 4.6
    while sz > 1.4 and k < 24:
        r = 3.6 + k * 0.32
        y = max(sz * 0.4, 7.2 - k * 0.42)
        cx, cz = r * math.sin(th_), -r * math.cos(th_)
        h = sz * 0.75
        m = 'dk' if k % 4 == 3 else 'bn'  # 明暗の交互は細かく散らかったので 4 つおきだけ暗く
        b.append(B(f'{m}_tail{k}', 'body', [cx - sz / 2, y - h / 2, cz - sz / 2], [cx + sz / 2, y + h / 2, cz + sz / 2],
                   rot=[0, round(-math.degrees(th_), 2), 0], pivot=[cx, y, cz]))
        if k % 2 == 0 and sz > 2.4:  # 尾の背の棘
            b.append(B(f'bn_tailSpine{k}', 'body', [cx - 0.5, y + h / 2, cz - 0.5], [cx + 0.5, y + h / 2 + sz * 0.45, cz + 0.5],
                       rot=[0, round(-math.degrees(th_), 2), 0], pivot=[cx, y, cz]))
        th_ += 0.82 * sz / r
        sz -= 0.16
        k += 1
    # ===== 背骨（i=0〜4 は body、5〜8 は chest）: S 字に反らせた椎骨 + 暗い円板 + 背の棘 + 横の突起
    for i in range(9):
        bone = 'body' if i < 5 else 'chest'
        y = 8.2 + i * 2.9
        z = round(math.sin(i * 0.7) * 2.6, 2)
        rx = round(math.sin(i * 0.7 + 1.57) * 9, 2)
        w = 5.8 - i * 0.12
        piv = [0, y + 1.1, z]
        r = [rx, 0, 0] if abs(rx) > 0.01 else None
        p = piv if r else None
        b += [B(f'bn_vert{i}', bone, [-w / 2, y, z - w / 2], [w / 2, y + 2.2, z + w / 2], rot=r, pivot=p),
              B(f'gl_disc{i}', bone, [-w / 2 + 0.2, y + 2.2, z - w / 2 + 0.2], [w / 2 - 0.2, y + 2.9, z + w / 2 - 0.2], rot=r, pivot=p),
              B(f'bn_spin{i}', bone, [-0.7, y + 0.2, z + w / 2], [0.7, y + 2.0, z + w / 2 + 2.2], rot=r, pivot=p),
              B(f'bn_trL{i}', bone, [-w / 2 - 1.6, y + 0.6, z - 0.7], [-w / 2, y + 1.6, z + 0.7], rot=r, pivot=p),
              B(f'bn_trR{i}', bone, [w / 2, y + 0.6, z - 0.7], [w / 2 + 1.6, y + 1.6, z + 0.7], rot=r, pivot=p)]
    # ===== 胸（chest）: 肋の檻 4 対 + 胸骨 + 鎖骨 + 肩甲 + 胸の灯（核）+ 背の台
    # 12/04 新 STYLE: 肋は縦の弧（半だ円の輪郭）で樽型の檻に。前（-Z）は開けて核を見せる。輪（横の帯）で面取りした一塊に見せる
    cage = rib_cage()
    b += cage + robe()
    # 核: 背骨の前、肋の前の開きに、骨の枠だけの透ける殻で包んで浮かべる（上だと下あごに隠れた）
    b += [B('dk_sternumCap', 'chest', [-1.6, 39.4, -6.2], [1.6, 40.6, -4.2]),
          B('gl_heart', 'chest', [-2.5, 30.0, -8.6], [2.5, 35.0, -3.6], rot=[0, 45, 0], pivot=[0, 32.5, -6.1]),
          B('cs_shell', 'chest', [-4.2, 28.2, -10.4], [4.2, 36.8, -1.8])]
    for s, nm in ((-1, 'L'), (1, 'R')):
        b += [vrod(f'bn_clav{nm}', 'chest', (s * 1.0, 39.2, -1.2), (s * 9.0, 40.4, -1.2), 1.5, 2.2),
              B(f'dk_blade{nm}', 'chest', [s * 7.0 - 2.2, 36.8, -2.6], [s * 7.0 + 2.2, 40.8, 1.4], rot=[0, 0, s * -14], pivot=[s * 7.0, 39, 0]),
              B(f'bn_tip{nm}', 'chest', [s * 10.2 - 0.9, 39.2, -1.6], [s * 10.2 + 0.9, 42.8, 0.6], rot=[0, 0, s * 18], pivot=[s * 10.2, 39.2, -0.5])]
    # 背の台（肋の扇の付け根）: 暗い円盤と光る小さな窓
    b += [B('dk_hubA', 'chest', [-4.6, 35.4, 5.8], [4.6, 40.6, 7.6], rot=[0, 0, 45], pivot=[0, 38, 6.7]),
          B('bn_hubB', 'chest', [-3.0, 36.0, 7.6], [3.0, 40.0, 9.0], ),
          B('gl_hubEye', 'chest', [-0.8, 37.2, 9.0], [0.8, 38.8, 9.5])]
    # ===== 頭（head）: 首 + 獣の頭蓋（長い鼻づら・開いた下あご・不揃いの目・片方折れた巻き角）
    b += [B('bn_neck0', 'head', [-2.0, 39.6, -1.4], [2.0, 41.8, 2.4]),
          B('dk_neckDisc', 'head', [-1.4, 41.8, -0.8], [1.4, 42.4, 1.8]),
          B('bn_cranium', 'head', [-5.6, 42.2, -4.2], [5.6, 51.0, 5.4]),
          B('dk_crest', 'head', [-0.8, 50.0, -2.4], [0.8, 51.8, 4.6]),
          B('bn_snout', 'head', [-2.9, 42.8, -11.8], [2.9, 47.0, -3.4], rot=[-6, 0, 0], pivot=[0, 45.5, -3.6]),
          B('dk_snoutRidge', 'head', [-1.4, 47.0, -10.8], [1.4, 47.9, -4.2], rot=[-6, 0, 0], pivot=[0, 45.5, -3.6]),
          # 鼻: 丸い 2 つの穴は漫画の髑髏に見えたので、片寄った細い縦の裂け目 1 本にする
          B('hl_nostrilL', 'head', [-1.0, 43.4, -12.2], [0.0, 46.6, -11.6], rot=[-6, 0, 8], pivot=[-0.5, 45.0, -11.9]),
          B('dk_brow', 'head', [-6.2, 49.6, -5.2], [6.2, 51.0, -3.4], rot=[-8, 0, 4], pivot=[0, 49.5, -3.4]),
          B('hl_socketL', 'head', [1.4, 44.2, -4.5], [4.2, 50.6, -4.0], rot=[0, 0, -14], pivot=[2.8, 47.4, -4.2]),
          B('hl_socketR', 'head', [-4.4, 47.2, -4.5], [-1.6, 50.0, -4.0]),
          B('gl_eyeL', 'head', [1.9, 44.8, -4.8], [3.7, 48.4, -4.4], rot=[0, 0, -14], pivot=[2.8, 47.4, -4.2]),
          B('gl_eyeR', 'head', [-3.9, 47.7, -4.8], [-2.1, 49.5, -4.4]),
          B('bn_cheekL', 'head', [-5.8, 43.6, -2.8], [-4.4, 46.8, 1.8]),
          B('bn_cheekR', 'head', [4.4, 43.6, -2.8], [5.8, 46.8, 1.8]),
          B('dk_temple', 'head', [-4.8, 46.8, 1.8], [4.8, 49.4, 5.0]),
          B('bn_jaw', 'head', [-2.5, 39.4, -10.4], [2.5, 41.4, -3.0], rot=[24, 0, 0], pivot=[0, 42.0, -3.2]),
          B('bn_jawTip', 'head', [-1.9, 38.2, -11.0], [1.9, 40.0, -9.4], rot=[24, 0, 0], pivot=[0, 42.0, -3.2])]
    for i, (x, ln) in enumerate(((-1.3, 2.6), (0.9, 1.4))):
        b.append(B(f'bn_toothU{i}', 'head', [x - 0.5, 43.0 - ln, -11.4], [x + 0.5, 43.0, -10.4], rot=[-6, 0, 0], pivot=[0, 45.5, -3.6]))
    for i, (x, ln) in enumerate(((-1.6, 1.4), (0.2, 2.2), (1.7, 1.0))):
        b.append(B(f'bn_toothL{i}', 'head', [x - 0.5, 40.6, -10.2], [x + 0.5, 40.6 + ln, -9.2], rot=[24, 0, 0], pivot=[0, 42.0, -3.2]))
    for s, nm in ((-1, 'L'), (1, 'R')):
        b.append(vrod(f'bn_fang{nm}', 'head', (s * 2.4, 43.4, -11.0), (s * 2.9, 38.8, -11.4), 1.0, 1.0))
    # 巻き角: 左は長く外へ巻き、右は途中で折れる
    hp = [(-4.2, 49.4, 0.6), (-7.6, 51.0, 0.6), (-10.4, 54.6, 0.6), (-10.4, 59.0, 0.6), (-7.6, 61.4, 0.6)]
    for i in range(len(hp) - 1):
        b.append(vrod(f'bn_hornL{i}', 'head', hp[i], hp[i + 1], 2.4 - i * 0.45, 2.4 - i * 0.45))
    b.append(vrod('dk_hornR0', 'head', (4.2, 49.4, 0.6), (7.0, 51.0, 0.6), 2.4, 2.4))
    b.append(vrod('dk_hornR1', 'head', (7.0, 51.0, 0.6), (8.4, 53.2, 0.6), 1.9, 1.9))
    # 頭頂の骨の棘（crown 骨）
    for i, (x, z, hh) in enumerate(((-2.4, 0.4, 4.2), (0.0, -0.8, 5.6), (2.4, 0.4, 3.6), (-1.2, 3.4, 3.0), (1.4, 3.4, 4.2))):
        b.append(vrod(f'bn_crown{i}', 'crown', (x, 51.4, z), (x * 1.2, 51.4 + hh, z), 1.4, 1.4))
    # ===== 肋の扇（sw_rib0〜9: 背の台から放射状に浮く。根元は頭から離し（半径 10）、長短を交互に、4 節で外へ反り先を細く）
    # 根元の節だけ暗い骨（奥へ沈む）、先は明るい骨。光は扇には置かない（光は顔と核に集める）
    n = len(FAN_ANG)
    for i in range(n):
        if i in FAN_SKIP:
            continue
        a = FAN_ANG[i]
        ln = [11, 25, 13, 29, 27, 12, 23, 10][i]
        sgn = 1 if a > 0 else -1
        ph = math.radians(a)
        pos = [FAN[0] + math.sin(ph) * 10.0, FAN[1] + math.cos(ph) * 10.0]
        segs = (0.36, 0.30, 0.22, 0.12)
        th = (3.4, 2.7, 1.9, 1.1)
        for j in range(4):
            bend = sgn * j * (9 if abs(a) > 20 else 5)
            if i == 1 and j >= 2:  # 1 番: 途中で内へ曲がった骨
                bend -= sgn * 24
            phj = math.radians(a + bend)
            L = ln * segs[j]
            if i == 4 and j == 2:  # 4 番: 3 節目の途中で折れ、先は離れて浮く（ささくれの欠片）
                L *= 0.45
            if i == 4 and j == 3:
                gap = 1.6
                pos = [pos[0] + math.sin(phj) * gap, pos[1] + math.cos(phj) * gap]
                phj = math.radians(a + bend + 28)
                L = ln * 0.22
            end = [pos[0] + math.sin(phj) * L, pos[1] + math.cos(phj) * L]
            m = 'dk' if j == 0 else 'bn'
            b.append(vrod(f'{m}_fan{i}_{j}', f'sw_rib{i}', (pos[0], pos[1], FAN[2]), (end[0], end[1], FAN[2]), th[j] if not (i == 4 and j == 3) else 1.4, 2.0 - j * 0.35))
            pos = end
            if i == 4 and j == 2:  # 折れ口のささくれ（暗い骨の細い棘 2 本）
                for k, dz in enumerate((-0.4, 0.4)):
                    q = math.radians(a + bend + (14 if k else -10))
                    b.append(vrod(f'dk_fan4_splint{k}', 'sw_rib4', (pos[0], pos[1], FAN[2] + dz), (pos[0] + math.sin(q) * 1.6, pos[1] + math.cos(q) * 1.6, FAN[2] + dz), 0.6, 0.6))
    # 扇の根元を背の台へつなぐ見えない力の代わりに、台の縁に短い暗い骨の歯を 10 本（扇の向きに合わせる）
    for i in range(n):
        if i in FAN_SKIP:
            continue
        a = math.radians(FAN_ANG[i])
        p0 = (FAN[0] + math.sin(a) * 4.6, FAN[1] + math.cos(a) * 4.6, 8.0)
        p1 = (FAN[0] + math.sin(a) * 6.6, FAN[1] + math.cos(a) * 6.6, 8.0)
        b.append(vrod(f'dk_hubTooth{i}', 'chest', p0, p1, 1.2, 1.2))
    # ===== 浮く骨の手（arm_l/r に手首の欠片、fore_l/r に手）
    for s, nm, arm, fore in ((-1, 'L', 'arm_l', 'fore_l'), (1, 'R', 'arm_r', 'fore_r')):
        cx = s * 26.0
        # 前腕の 2 本の骨（尺骨・橈骨）が手首から肩へ向かって浮く。手とも肩とも離れている（腕の筋を外した王）
        w0, w1 = (cx - s * 0.6, 33.4), (s * 16.4, 42.0)
        b += [vrod(f'bn_ulna{nm}', arm, (w0[0], w0[1], -1.9), (w1[0], w1[1], -1.9), 1.5, 1.3),
              vrod(f'bn_radius{nm}', arm, (w0[0] - s * 1.4, w0[1] - 0.2, 0.2), (w1[0] - s * 0.6, w1[1] - 1.6, 0.2), 1.2, 1.1),
              B(f'dk_elbow{nm}', arm, [s * 16.4 - 1.3, 41.4, -2.8], [s * 16.4 + 1.3, 43.8, 0.8])]
        b += [B(f'bn_palm{nm}', fore, [cx - 3.2, 25.0, -2.8], [cx + 3.2, 31.0, 0.6]),
              B(f'dk_carpal{nm}', fore, [cx - 2.6, 31.0, -2.4], [cx + 2.6, 32.4, 0.2]),
              B(f'dk_knuckle{nm}', fore, [cx - 3.4, 24.4, -3.4], [cx + 3.4, 25.6, -1.6]),
              B(f'gl_wristgem{nm}', fore, [cx - 0.9, 31.2, -2.7], [cx + 0.9, 32.2, -2.3])]
        for f, dx in enumerate((-2.5, -0.85, 0.85, 2.5)):
            ln1 = (4.4, 5.2, 5.0, 4.2)[f]
            x = cx + dx
            b += [B(f'bn_fing{nm}{f}a', fore, [x - 0.65, 24.8 - ln1, -2.9], [x + 0.65, 24.8, -1.7]),
                  B(f'bn_fing{nm}{f}b', fore, [x - 0.55, 24.8 - ln1 - 3.4, -3.8 - 1.2], [x + 0.55, 24.8 - ln1 + 0.3, -2.6 - 1.2], rot=[-24, 0, 0], pivot=[x, 24.8 - ln1, -2.3]),
                  B(f'dk_claw{nm}{f}', fore, [x - 0.4, 24.8 - ln1 - 5.4, -5.5], [x + 0.4, 24.8 - ln1 - 3.2, -4.5], rot=[-44, 0, 0], pivot=[x, 24.8 - ln1 - 3.0, -4.0])]
        b += [vrod(f'bn_thumb{nm}a', fore, (cx - s * 3.4, 28.4, -0.6), (cx - s * 6.0, 25.0, -0.6), 1.5, 1.7),
              vrod(f'dk_thumb{nm}b', fore, (cx - s * 6.0, 25.0, -0.6), (cx - s * 6.4, 21.6, -0.6), 1.1, 1.3)]
    # ===== 裂けた黒い布（背の robe_b だけ: 肋の檻の後ろから垂れ、前から見て背骨の S 字の暗い背景になる）
    # 前（robe_f）には何も垂らさない（前の帯は脚に見えて背骨の形を隠した）。紅の紐 1 本だけ胸の下に巻く
    # 12/04: 胴が太くなったので頭（head・crown）を首の付け根を中心に 1.35 倍
    hc, k = (0.0, 40.4, -1.0), 1.35
    for x in b:
        if x.bone in ('head', 'crown'):
            x.frm = [hc[i] + (x.frm[i] - hc[i]) * k for i in range(3)]
            x.to = [hc[i] + (x.to[i] - hc[i]) * k for i in range(3)]
            if x.pivot:
                x.pivot = [hc[i] + (x.pivot[i] - hc[i]) * k for i in range(3)]
    # Blockbench（kb8）で足した後頭部: 斜めの板 2 枚と暗い稜
    b += [B('bn_occL', 'head', [-7.0, 44.0, 6.5], [-1.0, 53.0, 9.0], rot=[0, -20, 0], pivot=[-4.0, 48.5, 7.7]),
          B('bn_occR', 'head', [1.0, 44.0, 6.5], [7.0, 53.0, 9.0], rot=[0, 20, 0], pivot=[4.0, 48.5, 7.7]),
          B('dk_occCrest', 'head', [-1.0, 44.5, 8.0], [1.0, 54.0, 10.5])]
    return b
