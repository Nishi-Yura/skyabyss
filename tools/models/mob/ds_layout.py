# -*- coding: utf-8 -*-
"""影の王 v2 の初期の箱（STYLE.md 案 B 這う影の王 + 配色 2 墨と血赤）。形の本番は Blockbench で直す。
  本体 = 前屈みの黒い体 + 頭巾と骨色の面（目なし・光る割れ目 = 核）+ 床へ這う影の触手の裾（sw_train0〜13）
  浮遊1 = 背から反る刃（crown 骨、鈍い銀）/ 浮遊2 = 床を掴む浮く手（arm・fore）
前は -Z、1 単位 = 1 画素。箱の名前は '<素材2字>_<名>'（素材: bk 墨 / cr 血赤 / pw 銀 / bn 骨 / hl 暗 / gl 光）。
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ks_layout as SL  # noqa: E402
from mobkit import Box  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
GEO = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/king_shadow_c{c}_lowpoly.geo.json'

# 合計 21 色
MATS = {
    'bk': {'ramp': ['#08080b', '#101015', '#1a1a22', '#26262f', '#3a3a48'], 'pat': 'plain', 'noise': 0.0},
    'gi': {'ramp': ['#1c1c26', '#2a2a37', '#3a3a4b', '#4e4e63'], 'pat': 'plain', 'noise': 0.0},
    'cr': {'ramp': ['#3a0e16', '#5e1622', '#8a2232', '#b53246'], 'pat': 'plain', 'noise': 0.0},
    'pw': {'ramp': ['#4a4e58', '#6a6f7b', '#8a8f9b', '#aeb2bb'], 'pat': 'plain', 'noise': 0.0},
    'bn': {'ramp': ['#6e6656', '#a39b86', '#cfc7b2', '#ebe4d2'], 'pat': 'plain', 'noise': 0.0},
    'hl': {'ramp': ['#050507', '#0c0c10'], 'pat': 'plain', 'noise': 0.0},
    'gl': {'ramp': ['#ff6a4c', '#ffb48a', '#fff0dc'], 'pat': 'plain', 'noise': 0.0, 'glow': True},
}

B = SL.B


def tbox(name, bone, p, w, d, h, ax=0.0, az=0.0):
    """底の中心 p から上へ伸びる箱。ax = +X 側へ倒す角、az = 前（-Z）へ倒す角（度）。geo の rx + = 前へ倒れる（実測）。戻り値 (箱, 先の点)"""
    r = [round(az, 3), 0, round(ax, 3)] if (abs(ax) > .01 or abs(az) > .01) else None
    bx = B(name, bone, [p[0] - w / 2, p[1], p[2] - d / 2], [p[0] + w / 2, p[1] + h, p[2] + d / 2], rot=r, pivot=list(p) if r else None)
    rx, rz = math.radians(az), math.radians(ax)
    return bx, (p[0] + math.sin(rz) * math.cos(rx) * h, p[1] + math.cos(rz) * math.cos(rx) * h, p[2] - math.sin(rx) * h)
PHI = 24.0  # 胴の前屈み（度）


def chain(prefix, bone, p, dirs, lens, ws, ds=None, mat=None):
    """先細りの節の連なり。dirs = 各節の向き（単位でなくてよい）、lens/ws = 長さと太さ。節の底は前の節の先"""
    out = []
    q = p
    for j, (dv, L, w) in enumerate(zip(dirs, lens, ws)):
        n = math.sqrt(sum(v * v for v in dv))
        vx, vy, vz = (v / n for v in dv)
        ax = math.degrees(math.atan2(vx, vy))
        az = -math.degrees(math.asin(max(-1, min(1, vz))))
        d = (ds[j] if ds else w)
        bx, q = tbox(f'{mat or prefix[:2]}{prefix[2:]}{j}', bone, q, w, d, L, ax, az)
        out.append(bx)
    return out, q


def lp(base, local, phi=PHI):
    """前屈み phi の箱の枠の中の点 → 世界。上が -Z へ倒れる"""
    c, s = math.cos(math.radians(phi)), math.sin(math.radians(phi))
    x, y, z = local
    return (base[0] + x, base[1] + y * c + z * s, base[2] - y * s + z * c)


SCALE = 1.3  # 全体の拡大（骨の支点も ds_rebuild が同じ倍率で動かす）


PIVOTS = {'head': (0.0, 43.3, -7.0), 'chest': (0.0, 24.7, 2.0), 'crown': (0.0, 50.0, 13.0)}  # 拡大後の支点


def _scale_about(boxes, pt, k):
    for x in boxes:
        x.frm = [pt[i] + (x.frm[i] - pt[i]) * k for i in range(3)]
        x.to = [pt[i] + (x.to[i] - pt[i]) * k for i in range(3)]
        if x.pivot:
            x.pivot = [pt[i] + (x.pivot[i] - pt[i]) * k for i in range(3)]


def layout():
    b = _layout()
    # 頭を 1.2 倍（付け根を中心に）、手を 0.75 倍（床の上の中心を中心に）
    hb0 = [x for x in b if x.name == 'bk_hood'][0]
    _scale_about([x for x in b if x.bone == 'head'], (0.0, hb0.frm[1], (hb0.frm[2] + hb0.to[2]) / 2), 1.2)
    for s_ in (-1, 1):
        _scale_about([x for x in b if x.bone == ('fore_l' if s_ < 0 else 'fore_r')], (s_ * 17.0, 5.0, -19.4), 0.75)
    for x in b:
        x.frm = [v * SCALE for v in x.frm]
        x.to = [v * SCALE for v in x.to]
        if x.pivot:
            x.pivot = [v * SCALE for v in x.pivot]
    return b


def _layout():
    b = []
    # ===== 本体の裾（body）: 腰の芯 + 二重に重なる布の帯（裾が広がり、長短・色違い）
    b.append(B('bk_core', 'body', [-7.5, 4.0, -5.0], [7.5, 22.0, 7.0]))
    for ring, (rad, y0, n, mt) in enumerate(((6.8, 21.5, 12, 'bk'), (8.6, 19.0, 15, 'gi'))):
        for i in range(n):
            a = 2 * math.pi * (i + 0.5 * ring) / n
            ux, uz = math.sin(a), -math.cos(a)
            f = (0.78, 1.0, 0.88, 0.95, 0.7, 1.0, 0.84)[(i * 3 + ring * 2) % 7]
            h = y0 * f
            side = abs(ux) > abs(uz)
            tw, th = (5.6, 2.2) if not side else (2.2, 5.6)
            ws = [tw, tw * 0.92, tw * 0.8] if not side else [th * 0.0 + 2.2, 2.0, 1.7]
            ds = [th, th * 0.92, th * 0.8] if not side else [5.6, 5.1, 4.4]
            if not side:
                ws, ds = [5.6, 5.1, 4.4], [2.2, 2.0, 1.7]
            ks = (0.16, 0.30, 0.46)
            dirs = [(ux * k, -1.0, uz * k) for k in ks]
            ch, e = chain(f'{mt}_skirt{ring}{i:02d}_', 'body', (ux * rad, y0, uz * rad + 1.0), dirs, [h * 0.4, h * 0.35, h * 0.25], ws, ds=ds, mat=mt)
            b += ch
            if (i + ring) % 3 == 0:
                b.append(B(f'cr_skirtTip{ring}{i:02d}', 'body', [e[0] - 1.2, e[1] - 0.2, e[2] - 1.2], [e[0] + 1.2, e[1] + 1.0, e[2] + 1.2]))
    # 斜めに掛かる布の帯（段の水平線を崩す）+ 銀の縁取り
    sa, se = chain('bk_sash', 'robe_f', (-9.0, 21.0, -7.6), [(0.55, -0.85, -0.12), (0.5, -0.85, -0.1), (0.45, -0.9, -0.05)], [6.6, 6.6, 6.0], [4.6, 4.2, 3.6], ds=[1.0, 1.0, 1.0], mat='bk')
    b += sa
    b.append(B('pw_sashPin', 'robe_f', [-9.6, 20.2, -8.4], [-7.6, 22.0, -7.4]))
    b.append(B('cr_sashEnd', 'robe_f', [se[0] - 1.6, se[1] - 0.4, se[2] - 0.6], [se[0] + 1.6, se[1] + 1.2, se[2] + 0.6]))
    # 前の左に裂けて垂れる布の帯（段の線を崩す）
    for q_, (x_, L_) in enumerate(((-9.0, 10.0), (-6.4, 14.0), (-3.6, 8.0), (7.0, 9.0))):
        ts_, te_ = chain(f'bk_torn{q_}', 'robe_f', (x_, 13.0, -9.2 - q_ * 0.1), [(0.05, -1.0, -0.1), (-0.1, -1.0, -0.3), (-0.2, -1.0, -0.15)], [L_ * 0.42, L_ * 0.34, L_ * 0.24], [3.0, 2.4, 1.6], ds=[0.9, 0.9, 0.8], mat='bk')
        b += ts_
        b.append(B(f'cr_tornTip{q_}', 'robe_f', [te_[0] - 0.8, te_[1] - 0.2, te_[2] - 0.5], [te_[0] + 0.8, te_[1] + 1.0, te_[2] + 0.5]))
    # 背の板と前の垂れ
    b += [B('bk_plateB', 'robe_b', [-4.0, 2.0, 11.4], [4.0, 17.0, 12.2]),
          B('cr_plateBr', 'robe_b', [-1.2, 3.0, 12.2], [1.2, 15.0, 12.6]),
          B('cr_flapF', 'robe_f', [-3.0, 2.0, -10.6], [3.0, 14.0, -9.8]),
          B('gl_flapStreak', 'robe_f', [-0.45, 3.2, -11.2], [0.45, 13.4, -10.6]),
          B('pw_flapClasp', 'robe_f', [-1.0, 11.6, -11.0], [1.0, 13.0, -10.5])]
    # ===== 胸（chest）: 前屈みの胴 + 肩の板 + 背骨の瘤 + 銀の鎖
    base = (0.0, 19.0, 1.5)
    tb, tip = tbox('bk_torso', 'chest', base, 14, 11, 15, 0, PHI)
    b.append(tb)
    b.append(B('bk_slab', 'chest', [-9.6, tip[1] - 1.4, tip[2] - 5.0], [9.6, tip[1] + 1.8, tip[2] + 5.0], rot=[PHI + 4, 0, 0], pivot=[0, tip[1], tip[2]]))
    for s_, nm_ in ((-1, 'L'), (1, 'R')):
        sp, _t = chain(f'bk_pauld{nm_}', 'chest', (s_ * 8.6, tip[1] + 1.2, tip[2] + 0.4), [(s_ * 0.8, 1.0, -0.15), (s_ * 0.45, 1.0, -0.4)], [6.5, 6.0], [3.6, 1.8], mat='bk')
        b += sp
        b.append(B(f'cr_paulEdge{nm_}', 'chest', [s_ * 8.6 - 1.9, tip[1] + 0.2, tip[2] - 5.2], [s_ * 8.6 + 1.9, tip[1] + 1.3, tip[2] + 4.6], rot=[PHI + 4, 0, 0], pivot=[s_ * 8.6, tip[1], tip[2]]))
    for i, (y, w) in enumerate(((22.0, 3.4), (26.0, 3.0), (30.0, 2.6))):
        p = lp(base, (0, y - 19.0, 5.8))
        b.append(B(f'bk_spine{i}', 'chest', [p[0] - w / 2, p[1] - 1.6, p[2] - 1.2], [p[0] + w / 2, p[1] + 1.6, p[2] + 1.8], rot=[PHI, 0, 0], pivot=list(p)))
    for s, nm in ((-1, 'L'), (1, 'R')):
        pa, pb = lp(base, (s * 4.6, 13.2, -5.8)), lp(base, (s * 0.8, 5.0, -6.4))
        ch, _ = chain(f'pw_chain{nm}', 'chest', pa, [(pb[0] - pa[0], pb[1] - pa[1], pb[2] - pa[2])], [math.dist(pa, pb)], [0.9], mat='pw')
        b += ch
    for s_, nm_ in ((-1, 'L'), (1, 'R')):
        for q_ in range(3):
            o = (s_ * (3.5 + q_ * 3.6), tip[1] - 0.6, tip[2] + 5.4 + q_ * 0.3)
            L_ = (15.0, 19.0, 13.0)[q_]
            m_, e_ = chain(f'bk_mantle{nm_}{q_}', 'chest', o, [(s_ * 0.05 * (q_ + 1), -1.0, 0.32), (s_ * 0.12, -1.0, 0.12), (s_ * 0.16, -1.0, -0.05)], [L_ * 0.4, L_ * 0.34, L_ * 0.26], [4.0, 3.0, 2.0], ds=[1.3, 1.2, 1.0], mat='gi')
            b += m_
            b.append(B(f'cr_mantleTip{nm_}{q_}', 'chest', [e_[0] - 0.9, e_[1] - 0.2, e_[2] - 0.6], [e_[0] + 0.9, e_[1] + 1.2, e_[2] + 0.6]))
    pt_ = lp(base, (0, 9.5, -5.9))
    b.append(B('gi_tabard', 'chest', [pt_[0] - 5.2, pt_[1] - 5.6, pt_[2] - 0.5], [pt_[0] + 5.2, pt_[1] + 5.6, pt_[2] + 0.5], rot=[PHI, 0, 0], pivot=list(pt_)))
    for s_, nm_ in ((-1, 'L'), (1, 'R')):
        b.append(B(f'gi_bladeRoot{nm_}', 'crown', [s_ * 5.0 - 3.0, 33.0, 8.0], [s_ * 5.0 + 3.0, 39.5, 13.0]))
    pc = lp(base, (0, 4.6, -6.6))
    b.append(B('pw_clasp', 'chest', [pc[0] - 1.0, pc[1] - 1.2, pc[2] - 0.5], [pc[0] + 1.0, pc[1] + 1.2, pc[2] + 0.5], rot=[PHI, 0, 0], pivot=list(pc)))
    # ===== 頭（head）: 前へ垂れる頭巾 + 骨色の面（目なし・光る割れ目）+ 後ろへ垂れる尖り
    hb = (0.0, tip[1] + 0.6, tip[2] - 0.8)
    HP = 14.0
    hb_, htip = tbox('bk_hood', 'head', hb, 11, 11, 11.5, 0, HP)
    b.append(hb_)
    pk, _pt = chain('bk_peak', 'head', (0.0, htip[1] - 0.4, htip[2] + 0.2), [(0, 1.0, -0.25), (0, 1.0, -0.5), (0, 0.8, -1.0)], [3.0, 3.0, 3.2], [8.6, 5.4, 2.6], mat='bk')
    b += pk
    b.append(B('bk_hoodBrow', 'head', [-5.9, hb[1] + 8.6, hb[2] - 7.4], [5.9, hb[1] + 11.8, hb[2] - 3.4], rot=[HP + 6, 0, 0], pivot=[0, hb[1] + 10.2, hb[2] - 5.4]))
    for s_, nm_ in ((-1, 'L'), (1, 'R')):
        lp_ = lp(hb, (s_ * 4.3, 5.8, -5.6), HP)
        b.append(B(f'cr_lining{nm_}', 'head', [lp_[0] - 0.9, lp_[1] - 4.6, lp_[2] - 0.6], [lp_[0] + 0.9, lp_[1] + 4.6, lp_[2] + 0.6], rot=[HP, 0, 0], pivot=list(lp_)))
    for s, nm in ((-1, 'L'), (1, 'R')):
        pp = lp(hb, (s * 5.9, 5.8, -0.5), HP)
        b.append(B(f'bk_hoodSide{nm}', 'head', [pp[0] - 0.7, pp[1] - 5.2, pp[2] - 6.2], [pp[0] + 0.7, pp[1] + 5.2, pp[2] + 6.2], rot=[HP, 0, 0], pivot=list(pp)))
    # 面: 上が広く下へ細る 3 段（顔の骨）。割れ目は片寄った細い縦の光 1 本 + 枝
    for k, (yy, hw, hh, dz) in enumerate(((7.0, 3.2, 6.6, 0.0), (2.6, 2.2, 2.6, 0.3))):
        mc = lp(hb, (0.4, yy, -6.5 - dz), HP)
        b.append(B(f'bn_mask{k}', 'head', [mc[0] - hw, mc[1] - hh / 2, mc[2] - 0.8], [mc[0] + hw, mc[1] + hh / 2, mc[2] + 0.8], rot=[HP + 2, 0, 0], pivot=list(mc)))
    mc = lp(hb, (0.5, 6.4, -6.3), HP)
    b.append(B('bn_maskChip', 'head', [mc[0] - 3.6, mc[1] + 1.6, mc[2] - 0.5], [mc[0] - 2.6, mc[1] + 4.4, mc[2] + 0.5], rot=[HP + 2, 0, 0], pivot=list(mc)))
    cm = lp(hb, (0.9, 6.2, -7.5), HP)
    b.append(B('gl_crack', 'head', [cm[0] - 0.8, cm[1] - 5.6, cm[2] - 0.3], [cm[0] + 0.9, cm[1] + 5.6, cm[2] + 0.5], rot=[HP + 2, 0, 7], pivot=list(cm)))
    b.append(B('gl_crackB', 'head', [cm[0] + 0.6, cm[1] + 1.4, cm[2] - 0.25], [cm[0] + 1.4, cm[1] + 3.4, cm[2] + 0.45], rot=[HP + 2, 0, -32], pivot=[cm[0] + 0.9, cm[1] + 2.0, cm[2]]))
    hc = lp(hb, (-1.4, 4.4, -7.0), HP)
    b.append(B('hl_hollow', 'head', [hc[0] - 0.8, hc[1] - 1.6, hc[2] - 0.3], [hc[0] + 0.8, hc[1] + 1.6, hc[2] + 0.4], rot=[HP + 2, 0, 0], pivot=list(hc)))
    bp = lp(hb, (0, 10.4, -5.6), HP)
    b.append(B('pw_browBand', 'head', [bp[0] - 5.2, bp[1] - 0.7, bp[2] - 0.6], [bp[0] + 5.2, bp[1] + 0.7, bp[2] + 0.6], rot=[HP + 6, 0, 0], pivot=list(bp)))
    tc, _ = chain('bk_tail', 'head', (0.0, hb[1] + 9.4, hb[2] + 3.4),
                  [(0, 0.35, 1), (0, -0.1, 1), (0, -0.7, 1)], [8.0, 6.6, 5.4], [5.0, 3.4, 2.0], mat='bk')
    b += tc
    b.append(B('cr_tailEdge', 'head', [-0.4, hb[1] + 8.8, hb[2] + 4.0], [0.4, hb[1] + 10.4, hb[2] + 10.0]))
    # ===== 裾の影の触手（sw_train0〜13）: 輪の外へ這い、先がもたげる
    piv = {0: (6.1129, 1.0262), 1: (5.65, 2.5908), 2: (3.4163, 4.7156), 3: (1.4226, 5.446), 4: (-0.8026, 5.4796), 5: (-3.9547, 4.4025), 6: (-5.2973, 3.104),
           7: (-6.2352, 0.4188), 8: (-5.2973, -2.2665), 9: (-3.9547, -3.565), 10: (-0.8026, -4.6421), 11: (1.4226, -4.6085), 12: (3.4163, -3.8781), 13: (5.65, -1.7533)}
    for i in range(14):
        px, pz = piv[i]
        ang = math.atan2(px, pz)
        ux, uz = math.sin(ang), math.cos(ang)
        zf = 1.0 + (0.18 if uz < 0 else 0.0)  # 前（-Z）は長く
        long_ = (1.5, 0.7, 1.1, 0.55, 1.3, 0.8, 1.6, 0.6, 1.0, 0.75, 1.4, 0.5, 1.2, 0.9)[i]
        th = 1.45 if i in (0, 6, 10) else 1.0
        sway = math.radians(18 if i % 3 else -18)
        vx, vz = ux * math.cos(sway) - uz * math.sin(sway), ux * math.sin(sway) + uz * math.cos(sway)
        sx, sz = ux * 12.0, uz * 9.6 + 1.0
        dirs = [(vx, -0.18, vz), (vx * math.cos(-sway) - vz * math.sin(-sway), 0.05, vx * math.sin(-sway) + vz * math.cos(-sway)), (ux, 0.62 + 0.3 * (i % 2), uz)]
        L = [9.0 * long_ * zf, 8.0 * long_ * zf, 6.0 * long_ * zf]
        ch, _ = chain(f'bk_tent{i}', f'sw_train{i}', (sx, 3.4, sz), dirs, L, [3.6 * th, 2.6 * th, 1.6 * th], mat='bk')
        b += ch
        # 先の血赤の筋（もたげた先端）
        cx2, cy2, cz2 = _[0], _[1], _[2]
        b.append(B(f'gl_tentTip{i}', f'sw_train{i}', [cx2 - 0.6, cy2 - 0.6, cz2 - 0.6], [cx2 + 0.6, cy2 + 0.6, cz2 + 0.6]))
    # ===== 浮遊 1: 背から反る刃（crown 骨）。右の 1 枚は折れて欠片が浮く
    for s, nm in ((-1, 'L'), (1, 'R')):
        for k in range(2):
            o = (s * (5.0 + k * 3.5), 36.5 + k * 4.0, 10.0 + k * 1.5)
            dirs = [(s * (0.55 + 0.1 * k), 0.85, 0.1), (s * (0.85 + 0.05 * k), 0.5, 0.12), (s * 0.9, -0.28 - 0.1 * k, 0.1)]
            lens = [(19.0, 17.0, 13.0), (14.0, 12.0, 9.0)][k]
            if s == 1 and k == 0:
                lens = (19.0, 10.0, 0.0)
            segs = [(d, L, w) for d, L, w in zip(dirs, lens, (5.6, 4.0, 2.4)) if L > 0]
            ch, q = chain(f'pw_blade{nm}{k}', 'crown', o, [x[0] for x in segs], [x[1] for x in segs], [x[2] for x in segs], ds=[3.2, 2.6, 1.9][:len(segs)], mat='pw')
            b += ch
            if s == 1 and k == 0:  # 折れた先は離れて浮く
                for j, (dx, dy, L) in enumerate(((5.0, 4.0, 6.0), (9.5, 1.5, 4.0))):
                    t, _ = tbox(f'pw_shard{j}', 'crown', (q[0] + dx, q[1] + dy, q[2] + 0.4), 1.6 - j * 0.3, 1.2, L, 62 + j * 20, 0)
                    b.append(t)
    # ===== 浮遊 2: 床を掴む浮く手（arm: 浮く袖口 / fore: 骨色の掌と爪）
    for s, nm, arm, fore in ((-1, 'L', 'arm_l', 'fore_l'), (1, 'R', 'arm_r', 'fore_r')):
        x0 = s * 17.0
        cf, ce = chain(f'bk_sleeve{nm}', fore, (s * 13.5, 30.0, -9.0), [(s * 0.3, -0.6, -0.5), (s * 0.15, -0.8, -0.5), (s * 0.1, -0.9, -0.4), (0, -1.0, -0.1)], [7.0, 6.0, 5.0, 4.6], [6.4, 5.6, 4.6, 3.8], ds=[5.4, 4.8, 4.0, 3.5], mat='bk')
        b += cf
        for j_ in (1, 3):
            cf[j_].name = cf[j_].name.replace('bk_', 'gi_', 1)
        b.append(B(f'gi_elbow{nm}', fore, [s * 16.0 - 3.4, 23.4, -15.0], [s * 16.0 + 3.4, 26.4, -10.4]))
        b.append(B(f'cr_cuffEdge{nm}', fore, [ce[0] - 2.3, ce[1] - 0.2, ce[2] - 2.1], [ce[0] + 2.3, ce[1] + 1.3, ce[2] + 2.1]))
        b.append(B(f'pw_bracer{nm}', fore, [ce[0] - 2.5, ce[1] + 2.0, ce[2] - 2.3], [ce[0] + 2.5, ce[1] + 3.0, ce[2] + 2.3]))
        for q_, (dx_, L_) in enumerate(((-1.8, 6.0), (1.8, 8.0))):
            rg, re_ = chain(f'bk_rag{nm}{q_}', fore, (x0 + dx_, 19.0, -16.0 + (q_ - 0.5)), [(0.0, -1.0, -0.1), (0.05 * s, -1.0, -0.2)], [L_ * 0.55, L_ * 0.45], [1.6, 1.1], ds=[1.0, 0.8], mat='bk')
            b += rg
        b += [B(f'bn_palm{nm}', fore, [x0 - 2.4, 5.8, -21.4], [x0 + 2.4, 9.2, -17.4]),
              B(f'bn_knuckle{nm}', fore, [x0 - 2.8, 8.4, -21.8], [x0 + 2.8, 9.8, -20.4])]
        for i, (dx, L) in enumerate(((-1.8, 9.0), (-0.6, 11.5), (0.6, 10.0), (1.8, 8.0))):
            ch, _q = chain(f'bn_claw{nm}{i}', fore, (x0 + dx, 8.6, -21.6), [(0, -0.05, -1), (0, -0.7, -1)], [L * 0.6, L * 0.5], [1.3, 0.9], mat='bn')
            b += ch
    return b
