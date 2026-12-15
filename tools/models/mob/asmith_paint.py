# -*- coding: utf-8 -*-
"""灰の鍛え手のメッシュの絵（12/15 に描き直し）。3D の位置と面の向きから画素の色を決める（ノイズ・ぼかし・ディザなし）。

  python -I tools/models/mob/asmith_paint.py pal [<出力.png>]     # 配色 3 案の一覧（前・後ろ）
  python -I tools/models/mob/asmith_paint.py glow                 # lordmesh install のあとに必ず流す（加算の発光絵の焼き直し）
配色は 12/04 に選んだ 1（玄武の青黒・青銅・焦げ革・煤けた木）のまま。光は橙の 1 系統（覗きの目・炉の焚き口・火箸の焼けた塊）。
この体は前が +Z なので、光は左上・前（L の z は正）。12/04 の絵は前が影の側に落ちていた。
素材ごとの肌:
- 鉄: 面の縁の明るい線、板の継ぎ目（決めた面に 1 本）と継ぎ目の脇の鋲の列、手で置いた打ち傷の線、下向きの面と炉の口のまわりの煤・熱の色。
- 鉄の上を向く面（鉢の頂・背の瘤・靴の先）に積もった灰。
- 革: 巻きの段（暗い線の下に明るい線）、縁の縫い目、前掛けの焦げ跡と皺。
- 木: 木目と下の煤。青銅: 縁の照りと下の影。
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
import meshkit as K  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
PICK = 1
ATLAS = (1024, 1024)  # 体が大きく 512 に収まらない
L = K._unit([0.45, 0.8, 0.55])

PALETTES = {
    1: {'name': '1 玄武の青黒・青銅・焦げ革・煤けた木',
        'ir': [(27, 31, 42), (40, 46, 58), (60, 68, 84), (84, 94, 112), (118, 128, 146)],
        'br': [(110, 70, 34), (150, 100, 50), (190, 138, 72), (224, 178, 104)],
        'le': [(56, 36, 26), (80, 54, 38), (106, 74, 52), (134, 98, 70)],
        'wd': [(58, 44, 34), (82, 64, 48), (108, 86, 64), (136, 110, 82)],
        'dk': [(8, 8, 12), (20, 20, 26)],
        'ash': [(132, 130, 128), (164, 162, 158)],
        'heat': [(78, 44, 40), (120, 60, 36)],
        'gl': [(255, 110, 24), (255, 176, 60), (255, 232, 150)]},
    2: {'name': '2 煤けた黒鉄・銅・黒革・赤い木',
        'ir': [(22, 20, 20), (34, 32, 32), (54, 50, 50), (78, 72, 70), (108, 100, 96)],
        'br': [(120, 56, 34), (164, 84, 52), (204, 118, 76), (232, 156, 108)],
        'le': [(30, 26, 24), (46, 40, 36), (64, 56, 50), (86, 76, 68)],
        'wd': [(80, 36, 28), (108, 52, 38), (136, 70, 50), (164, 92, 66)],
        'dk': [(8, 6, 6), (20, 16, 16)],
        'ash': [(120, 114, 110), (150, 144, 140)],
        'heat': [(70, 36, 30), (110, 50, 30)],
        'gl': [(255, 80, 30), (255, 140, 70), (255, 210, 150)]},
    3: {'name': '3 灰の白鉄・金・茶革・灰の木',
        'ir': [(60, 60, 64), (84, 84, 88), (114, 114, 118), (146, 146, 150), (180, 180, 184)],
        'br': [(140, 104, 30), (186, 146, 50), (222, 186, 80), (246, 220, 130)],
        'le': [(70, 48, 32), (98, 70, 48), (126, 94, 66), (156, 120, 86)],
        'wd': [(70, 66, 60), (96, 90, 82), (124, 118, 108), (152, 146, 134)],
        'dk': [(10, 10, 12), (24, 24, 28)],
        'ash': [(196, 194, 190), (222, 220, 216)],
        'heat': [(110, 70, 60), (150, 86, 56)],
        'gl': [(255, 120, 40), (255, 186, 80), (255, 236, 170)]},
}

# 打ち傷の線（玉の部品。向きは th: 下から 0〜180 度、ph: +x から +z へ回る度。前は ph 90、右腕の外は ph 180）
SCRATCH = {
    'skull': [((118, 128), (104, 150)), ((126, 40), (112, 22)), ((140, 96), (128, 70)), ((106, 172), (96, 196))],
    'lame0': [((112, 92), (118, 124)), ((108, 150), (120, 176)), ((116, 30), (110, 52))],
    'lame1': [((114, 100), (122, 136)), ((112, 160), (120, 186))],
    'lame2': [((118, 80), (124, 116)), ((116, 150), (122, 170))],
    'sh_r': [((70, 120), (56, 142)), ((64, 80), (52, 96))],
    'couter_r': [((100, 150), (86, 176))],
    'fist_r': [((60, 60), (48, 86)), ((70, 130), (58, 150))],
    'hump': [((120, 250), (108, 280)), ((126, 300), (116, 322))],
    'leg_r_toe': [((116, 70), (108, 100))],
    'leg_l_toe': [((116, 80), (108, 112))],
}
ASH_TOP = ('skull', 'hump', 'sh_l_pad', 'leg_r_toe', 'leg_l_toe', 'anvil_foot')
# 継ぎ目（部品 -> [(軸, 値)]）。継ぎ目の脇に鋲の列を打つ
SEAMS = {
    'skull': [(0, 0.0), (2, 34.0)],
    'hump': [(0, 0.0)],
    'nape': [(1, 53.5)],
    'jaw': [(1, 52.4)],
    'chest': [(1, 56.0), (0, 0.0)],
    'gaunt_r': [(1, 36.2)],
    'up_r': [(1, 49.5)],
    'leg_r_thigh': [(1, 19.0)],
    'leg_l_thigh': [(1, 19.0)],
    'leg_r_boot': [(1, 9.0)],
    'leg_l_boot': [(1, 9.0)],
    'furnace': [(1, 27.0)],
    'fire_door': [(1, 27.0)],
}


def _lum(n):
    return 0.38 + 0.52 * max(0.0, float(np.dot(n, L))) + 0.12 * float(n[1])


def _lv(n, steps):
    v = int(round(_lum(n) * (steps - 1)))  # 下向きの面は実機の陰でさらに暗くなるので、ここでは落としすぎない
    return int(np.clip(v, 0, steps - 1))


def _seg_dist(U, a, b):
    """点の並び U から線分 a-b までの距離と、線のどちら側か（+1/-1）。"""
    e = b - a
    t = np.clip(((U - a) @ e) / max(float(e @ e), 1e-9), 0, 1)
    q = a + np.outer(t, e)
    side = np.sign((U - q) @ np.cross(np.cross(a, b), e))
    return np.linalg.norm(U - q, axis=1), side


def _dir(th, ph):
    t, p = np.radians(th), np.radians(ph)
    return np.array([np.sin(t) * np.cos(p), -np.cos(t), np.sin(t) * np.sin(p)])


def painter_for(pal, stage=None):
    import asmith_gen as G
    if not G.BLOBS:
        G.build()
    ir, br, le, wd = (np.array(pal[k]) for k in ('ir', 'br', 'le', 'wd'))
    ash, heat, g, dk = (np.array(pal[k]) for k in ('ash', 'heat', 'gl', 'dk'))

    def rgba(col):
        return np.concatenate([col, np.full((len(col), 1), 255)], 1).astype(np.uint8)

    def paint(p, X, n, d, fi):
        k = len(X)
        nm = p.name
        mat = p.mat if p.mat in ('ir', 'br', 'le', 'wd', 'dk', 'gl') else 'ir'
        glow = np.zeros(k, bool)
        x, y, z = X[:, 0], X[:, 1], X[:, 2]
        if mat == 'gl':
            glow[:] = True
            if nm == 'fire':  # 奥ほど明るい
                r = np.hypot(x, (y - 27.0) * 1.3)
                lv = np.where(r < 1.8, 2, np.where(r < 3.8, 1, 0))
            elif nm.startswith('eye'):  # 目: 芯の線が明るく、外の端は暗い
                lv = np.where(np.abs(x) > 7.6, 0, np.where(d < 0.3, 1, 2))
                lv = np.where(np.abs(x) < 3.0, 2, lv)
            else:  # 焼けた塊: 角は冷えて暗い
                lv = np.where(d < 0.3, 0, np.where(d < 0.8, 1, 2))
            return rgba(g[lv]), glow
        if mat == 'dk':
            return rgba(dk[np.where(d < 0.3, 1, 0)]), glow
        if mat == 'ir':
            base = min(4, _lv(n, 5) + (1 if nm in ('anvil', 'horn', 'anvil_foot') else 0))  # 金床は磨かれた鋼で一段明るい
            lv = np.full(k, base)
            col_over = {}
            edge = d < 0.3
            if n[1] > -0.5:
                lv = np.where(edge, lv + 1, lv)  # 縁が光る
            # 継ぎ目と鋲の列
            rivet = np.zeros(k, bool)
            for ax, val in SEAMS.get(nm, ()):
                c = X[:, ax] - val
                lv = np.where(np.abs(c) < 0.26, lv - 1, lv)
                lv = np.where((c > 0.26) & (c < 0.76) if ax == 1 else (np.abs(c) >= 0.26) & (np.abs(c) < 0.76) & (n[1] > 0.2 or ax == 2), lv + 1, lv)
                o = x if ax == 2 else z
                if ax == 1:  # 横の継ぎ目: 下の脇に鋲（まわりを回る向きに 4 単位ごと）
                    o = np.where(np.abs(n[0]) > np.abs(n[2]), z, x)
                    rivet |= (c < -1.0) & (c > -2.0) & ((o % 4.0) < 1.0)
                else:  # 縦の継ぎ目: 両脇に鋲
                    rivet |= (np.abs(c) > 1.2) & (np.abs(c) < 2.2) & ((o % 4.0) < 1.0)
            # 打ち傷の線
            if nm in SCRATCH and nm in G.BLOBS:
                c0, r0, rot = G.BLOBS[nm]
                U = X - c0
                if rot is not None:
                    U = U @ rot
                U = U / r0
                U = U / np.maximum(np.linalg.norm(U, axis=1, keepdims=True), 1e-9)
                rm = float(np.mean(r0))
                for (a, b) in SCRATCH[nm]:
                    dist, side = _seg_dist(U, _dir(*a), _dir(*b))
                    dist = dist * rm
                    lv = np.where(dist < 0.3, lv + 1, lv)
                    lv = np.where((dist >= 0.3) & (dist < 0.8) & (side < 0), lv - 1, lv)
            # 大鎚の打ち面: 中ほどが擦れて明るく、縁は煤
            if nm == 'hammer' and abs(n[2]) > 0.9:
                lv = np.where(d > 2.2, base + 1, np.where(d > 1.2, base, base - 1))
                lv = np.where((np.abs(x + 27.0 - (y + 3.0) * 0.6) < 0.3) & (d > 1.2), lv - 1, lv)  # 斜めの欠け筋
            if nm in ('horn', 'anvil', 'anvil_foot', 'anvil_base'):  # 頭の上は下から見上げる。実機の陰で沈まないよう明るい段から
                lv = np.maximum(lv, 4 if n[1] < 0.1 else 3)
                lv = np.where(edge, 4, lv)
            if nm == 'anvil' and n[1] > 0.8:  # 金床の面は打たれて照る
                lv = np.where(d > 0.6, 4, 3)
                lv = np.where((np.abs(z - 22.0) < 0.3) | (np.abs(z - 27.5 - x * 0.5) < 0.3), 2, lv)
            if nm == 'tool2_rasp':  # 鑢の目
                lv = np.where(((y + z * 0.5) % 1.5) < 0.5, lv - 1, lv)
            if nm.endswith('_sole') or nm.startswith('grate') or nm.startswith('grill'):
                lv = np.minimum(lv, 2) - (0 if nm.startswith('gr') else 1)
            if nm.startswith('grill') or nm.startswith('grate'):
                lv = np.where(edge, 3, 2)
            col = ir[np.clip(lv, 0, 4)]
            # 炉の口のまわりの熱の色（暗い赤錆の 2 段）
            if nm in ('furnace', 'firebox', 'fire_hood', 'fire_door', 'apron_belt'):
                r = np.hypot(x, y - 27.0)
                hot = (z > 11.0) & (r < 10.6)
                col = np.where((hot & (r >= 8.2))[:, None], heat[0], col)
                col = np.where((hot & (r < 8.2))[:, None], heat[1], col)
                col = np.where((hot & edge)[:, None], ir[3], col)
            if nm == 'jaw' and n[2] > 0.3:  # 顎の格子のまわりの煤
                col = np.where(((np.abs(x) < 7.4) & (np.abs(y - 49.6) < 4.2) & ~edge)[:, None], ir[0], col)
            # 積もった灰（上を向く面だけ。縁は鉄を残す）
            if nm in ASH_TOP and n[1] > 0.8:
                a = (d > 0.55)
                col = np.where(a[:, None], ash[1 if _lum(n) > 0.9 else 0], col)
                col = np.where((a & (d < 1.05))[:, None], ash[0], col)
            col = np.where(rivet[:, None], br[2], col)
            return rgba(col), glow
        if mat == 'le':
            base = _lv(n, 4)
            lv = np.full(k, base)
            if nm.startswith('apron_plate'):
                lv = np.where(d < 0.3, lv + 1, lv)
                st = (d > 0.9) & (d < 1.4) & ((y % 1.5) < 0.75) & (np.abs(n[2]) > 0.5)  # 縁の縫い目
                lv = np.where((np.abs(y - 12.2) < 0.26) | (np.abs(y - 7.4 - x * 0.06) < 0.26), lv - 1, lv)  # 横の皺
                col = le[np.clip(lv, 0, 3)]
                col = np.where(st[:, None], le[3], col)
                r = np.hypot((x - 3.2) * 0.8, y - 5.2)  # 裾の焦げ跡
                if n[2] > 0.5:
                    col = np.where((r < 3.6)[:, None], le[0], col)
                    col = np.where((r < 2.2)[:, None], dk[1], col)
                return rgba(col), glow
            if nm in ('apron_pocket', 'apron_patch'):
                lv = np.where(d < 0.3, lv + 1, lv)
                col = le[np.clip(lv - (1 if nm == 'apron_patch' else 0), 0, 3)]
                if n[2] > 0.5:
                    st = (d > 0.7) & (d < 1.2) & (((x + y) % 1.5) < 0.75)
                    col = np.where(st[:, None], ash[0], col)
                return rgba(col), glow
            if nm.endswith('_bag'):  # 鞴の袋: ひだの谷が暗く、山が明るい
                lv = np.where(d < 0.3, lv + 1, lv)
                lv = np.where((y % 6.0) < 0.5, lv - 1, lv)
                return rgba(le[np.clip(lv, 0, 3)]), glow
            if nm in ('harness', 'apron_belt') or nm.endswith('_strap'):
                lv = np.where(d < 0.3, lv + 1, lv)
                o = np.where(np.abs(n[0]) > np.abs(n[2]), z, x)
                st = (d > 0.6) & (d < 1.1) & ((o % 1.5) < 0.75) & (abs(n[1]) < 0.5)
                col = le[np.clip(lv, 0, 3)]
                col = np.where(st[:, None], le[3] if base < 3 else le[1], col)
                return rgba(col), glow
            w = y % 2.4  # 巻きの段: 暗い線の下に明るい線
            lv = np.where(w < 0.5, lv - 1, np.where(w > 1.9, lv + 1, lv))
            return rgba(le[np.clip(lv, 0, 3)]), glow
        if mat == 'wd':
            lv = np.full(k, _lv(n, 4))
            grain = (np.abs(x * 0.3 + z * 1.0) % 3.0) < 0.45
            if abs(n[2]) > 0.6:  # 板の面: 縦の木目（板の継ぎ目は 1 本だけ太く）
                grain = ((x % 2.5) < 0.5) & (((y + np.floor(x / 2.5) * 5.0) % 17.0) > 3.0)
            lv = np.where(grain, lv - 1, lv)
            lv = np.where(d < 0.25, lv + 1, lv)
            lv = np.where(y < 42, lv - 1, lv)  # 下は煤ける
            return rgba(wd[np.clip(lv, 0, 3)]), glow
        # 青銅
        lv = np.full(k, _lv(n, 4))
        lv = np.where(d < 0.25, lv + 1, lv)
        if nm.startswith('hoop') or nm == 'collar' or nm.startswith('cuff') or nm == 'hammer_band':
            o = np.where(np.abs(n[0]) > np.abs(n[2]), z, x)
            if nm == 'hammer_band':
                o = np.where(np.abs(n[0]) > np.abs(n[1]), y, x)
            lv = np.where(((o % 3.0) < 0.5) & (d > 0.4), lv - 1, lv)  # 刻みの目
        return rgba(br[np.clip(lv, 0, 3)]), glow
    return paint


def pal_sheet(out):
    import asmith_gen as G
    tiles = []
    F = G.build()
    for key, pal in PALETTES.items():
        atlas, glow, uvs = K.bake(F, painter_for(pal), 2.0, ATLAS)
        row = [K.render(F, yaw, 12, (360, 420), 3.2, G.VIEW_C, atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255)) for yaw in (150, -30)]
        tiles.append((pal['name'], row))
    sheet = Image.new('RGBA', (730 * 3, 450), (20, 22, 30, 255))
    dr = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 18)
    for i, (nm, row) in enumerate(tiles):
        dr.text((i * 730 + 6, 4), nm, fill=(230, 230, 230), font=font)
        for j, im in enumerate(row):
            sheet.paste(im, (i * 730 + j * 360, 30))
    sheet.save(out)
    print(out)


def glow_bake():
    """install のあとに流す: 加算の発光絵 ash_smith_glow(_white).png を今の絵と発光マスクから焼く（式は install_lowpoly_ember_npc.py の bake_glow、倍率 0.8）。"""
    tex = ROOT / 'src/main/resources/assets/skyabyss/textures/lowpoly'
    a = np.asarray(Image.open(tex / 'ash_smith.png').convert('RGBA')).astype(float)
    m = np.asarray(Image.open(tex / 'ash_smith_glowmask.png').convert('RGBA'))[..., 3] > 0
    for white in (False, True):
        c = a[..., :3] * 0.8
        if white:
            c = c * 0.25 + np.array([255, 248, 232]) * 0.75 * 0.8
        out = np.zeros(a.shape, np.uint8)
        out[..., 3] = 255
        out[m, :3] = np.clip(c[m], 0, 255).astype(np.uint8)
        Image.fromarray(out, 'RGBA').save(tex / ('ash_smith_glow_white.png' if white else 'ash_smith_glow.png'))
    print('glow baked', int(m.sum()), 'px')


if __name__ == '__main__':
    if sys.argv[1] == 'pal':
        pal_sheet(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / 'docs/review/mob_rebuild/ash_smith_mesh_pal_1215.png'))
    elif sys.argv[1] == 'glow':
        glow_bake()
