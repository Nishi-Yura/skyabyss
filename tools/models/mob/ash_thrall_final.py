# -*- coding: utf-8 -*-
"""灰被り（ash_thrall）の箱の模型のラフ（12/02、手順 1・組 ember02）。
  python -I tools/models/mob/ash_thrall_final.py <出力フォルダ>
余燼の土地の雑兵。灰の殻をまとった火番で、殻が割れると燃え上がる（doc 13 の 6.1）。前は +Z（root の 180° で返る）。骨は今の geo のまま。
形: 細く背の高い人の影に、窯の煙突のような高い円錐の灰の頭巾（crust_head）と、裾の広がる灰の外套（crust_body）。
両肩に灰の塊、前腕と脛に灰の帯。燃え上がると殻の骨が消え、黒い炭の体（割れ目が光る）と背・頭の炎の板（flare_*）が出る。
色: 殻は白っぽい灰（段ごとに明るい上の縁と暗い割れ目）/ 体は黒い炭 / 差し色は錆びた鉄の留め具。
光る所: ふだんは火掻き棒の焼けた先だけ（殻の割れ目は暗い赤）。燃え上がると割れ目・炎・火掻き棒が光る（絵は 2 枚、同じ UV）。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror, build  # noqa: E402
from ash_kit import draw, check, ramp  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/ash_thrall_lowpoly.geo.json'

MATS = {
    'cr': {'ramp': ramp('#4a4541', '#c9c2b6'), 'pat': 'plain', 'noise': 0.3},     # 灰の殻
    'ch': {'ramp': ramp('#0d0b0b', '#3b3431'), 'pat': 'plain', 'noise': 0.3},     # 炭の体
    'ir': {'ramp': ramp('#1d1512', '#7a4a2c'), 'pat': 'plain', 'noise': 0.3},     # 錆びた鉄
    'pk': {'ramp': ramp('#141414', '#5a5d63'), 'pat': 'plain', 'noise': 0.2},     # 火掻き棒の鉄
    'fl': {'ramp': ['#000000'] * 8, 'pat': 'clear'},                               # 炎の板
}

BASE = {
    'k': '#0b0909', 'd': '#26201d', 'g': '#4a4541', 'a': '#7d766d', 'A': '#a8a196', 'S': '#d6d0c4',
    'r': '#5a3426', 'R': '#8a5634', 'i': '#2a2a2e', 'I': '#6a6e76', 'J': '#9aa0aa',
    'h': '#b0281a', 'o': '#f06c1c', 'y': '#ffc24a', 'Y': '#fff2b8',
}
# 割れ目の色（c: 太い所・C: 芯）: ふだんは暗い赤、燃え上がると橙と黄
NORMAL = dict(BASE, c='#3a1410', C='#5a1e14')
FLARED = dict(BASE, c='#e0581a', C='#ffd060')
GLOW_N = 'hoyY'          # ふだんは火掻き棒の先だけ（炎の板は隠れる骨）
GLOW_F = 'hoyYcC'


def shingle(x, y, w, h, band=8, seed=0):
    """灰の殻（12/02 無地に）: 面の上の縁だけ明るい線、下の縁は暗い線。段の繰り返し・垂れの点はやめた"""
    if y == 0:
        return 'S'
    if y == h - 1:
        return 'g'
    return '.'


def crack(x, y, w, h, cx, seed=0):
    """縦に走る割れ目（ジグザグ）。cx = 中心の列"""
    off = ((y // 3 + seed) % 4)
    off = (0, 1, 1, 0)[off] - (1 if (y // 6) % 2 else 0)
    if x == cx + off:
        return 'C'
    if abs(x - cx - off) == 1 and y % 3 != 1:
        return 'c'
    return None


def cloak(seed, cx=None):
    def f(x, y, w, h):
        if cx is not None:
            c = crack(x, y, w, h, cx, seed)
            if c:
                return c
        return shingle(x, y, w, h, 8, seed)
    return f


def hood_front(x, y, w, h):
    """頭巾の前（+Z = south）: 縦長の暗い開き口。中は空で、灰の目の点が 2 つ"""
    mx = w // 2
    top, bot = 3, h - 2
    half = 3 if y < h - 6 else 4
    if top <= y <= bot and abs(x - mx + 0.5) < half:
        if y == top + 4 and abs(x - mx + 0.5) in (1.5,):
            return 'a'
        return 'k' if y > top else 'd'
    if top <= y <= bot and abs(x - mx + 0.5) < half + 1:
        return 'S'
    return shingle(x, y, w, h, 5, 1)


def charcoal(x, y, w, h):
    """炭の体: 黒い地に、縦の割れ目 1〜2 本と、ところどころ横の枝（燃え上がると光る）"""
    cols = (w // 2,) if w < 10 else (w // 3, w * 2 // 3)
    for i, cx in enumerate(cols):
        c = crack(x, y, w, h, cx, i * 2)
        if c:
            return c
        if y % 9 == 4 + i * 2 and 0 < x - cx <= 3:
            return 'c'
    if y == 0:
        return 'g'
    return '.'


def flame(x, y, w, h, period=6, lo=0.45):
    """炎の舌: 列ごとの高さを周期で決める。下から赤 → 橙 → 黄 → 先は白っぽい黄。外は透ける"""
    ph = (x % period) / (period - 1)
    tip = 1.0 - abs(ph - 0.5) * 2              # 舌の真ん中で 1
    k = (x // period) % 3
    ht = h * (lo + (1 - lo) * tip * (0.75, 1.0, 0.85)[k])
    fy = h - 1 - y                               # 下からの高さ
    if fy > ht:
        return '.'
    r = fy / max(1, ht)
    if r > 0.88:
        return 'Y'
    if r > 0.62:
        return 'y'
    if r > 0.3:
        return 'o'
    return 'h'


def thrall():
    b = []
    # ================= 体（炭。燃え上がりで見える。殻の姿では外套の中）
    torso = Box('torso', 'body', [-3.5, 15.0, -1.8], [3.5, 28.0, 3.5], 'ch')
    for f in ('north', 'south', 'east', 'west'):
        draw(torso, f, charcoal)
    b.append(torso)
    ribs = Box('ribcage', 'body', [-3.0, 21.0, 3.0], [3.0, 26.0, 4.2], 'ch')
    draw(ribs, 'south', lambda x, y, w, h: 'C' if (y % 3 == 1 and 1 <= x < w - 1) else ('c' if x == w // 2 else '.'))
    b.append(ribs)
    pelvis = Box('pelvis', 'body', [-3.8, 13.5, -1.6], [3.8, 16.0, 3.4], 'ch')
    b.append(pelvis)
    skull = Box('skull', 'head', [-2.8, 27.5, -1.6], [2.8, 34.5, 4.0], 'ch')
    draw(skull, 'south', lambda x, y, w, h: 'C' if (y == 5 and x in (2, 3, w - 4, w - 3)) else ('c' if y == 9 and 3 <= x < w - 3 else ('k' if y in (4, 6) and x in (2, 3, w - 4, w - 3) else '.')))
    draw(skull, 'up', charcoal)
    b.append(skull)
    jaw = Box('jaw', 'head', [-2.2, 27.0, 1.0], [2.2, 28.5, 4.5], 'ch')
    b.append(jaw)

    # 腕・脚（炭）
    arm = [
        Box('upper_r', 'arm_r', [-7.0, 19.0, -1.0], [-3.4, 26.0, 2.4], 'ch'),
        Box('fore_r', 'forearm_r', [-7.2, 11.5, -0.4], [-4.6, 19.5, 3.0], 'ch'),
        Box('hand_r', 'forearm_r', [-7.6, 10.0, -0.2], [-4.4, 12.5, 3.4], 'ch'),
    ]
    for x in arm:
        draw(x, 'south', charcoal)
        draw(x, 'east', charcoal)
        draw(x, 'west', charcoal)
        b.append(x)
        b.append(mirror(x, x.name[:-2] + '_l', x.bone.replace('_r', '_l')))
    legs = [
        Box('thigh_r', 'leg_r', [-4.1, 7.0, -0.8], [-0.9, 15.5, 3.0], 'ch'),
        Box('shin_r', 'leg_r', [-3.9, 2.0, -0.6], [-1.1, 7.5, 2.6], 'ch'),
        Box('foot_r', 'leg_r', [-4.2, 0.0, -1.0], [-0.8, 2.0, 4.4], 'ch'),
    ]
    for x in legs:
        draw(x, 'south', charcoal)
        b.append(x)
        b.append(mirror(x, x.name[:-2] + '_l', 'leg_l'))

    # ================= 灰の殻（crust_*。燃え上がると消える）
    # 外套: 肩の塊 → 胴 → 裾が広がる（前は割れ目が 1 本、背も 1 本）
    sh = Box('cloak_top', 'crust_body', [-5.6, 21.0, -3.2], [5.6, 28.5, 4.8], 'cr')
    draw(sh, 'south', cloak(0, 9))
    draw(sh, 'north', cloak(3, 13))
    draw(sh, 'east', cloak(1))
    draw(sh, 'west', cloak(2))
    b.append(sh)
    mid = Box('cloak_mid', 'crust_body', [-5.0, 11.0, -3.0], [5.0, 21.5, 4.6], 'cr')
    draw(mid, 'south', cloak(2, 9))
    draw(mid, 'north', cloak(1, 10))
    draw(mid, 'east', cloak(3))
    draw(mid, 'west', cloak(4))
    b.append(mid)
    hem = Box('cloak_hem', 'crust_body', [-6.0, 4.0, -4.0], [6.0, 11.5, 5.4], 'cr')
    draw(hem, 'south', cloak(4, 11))
    draw(hem, 'north', cloak(5, 12))
    draw(hem, 'east', cloak(0))
    draw(hem, 'west', cloak(1))
    b.append(hem)
    # 錆びた鉄の留め具（胸の前と背）
    clasp = Box('clasp', 'crust_body', [-1.5, 24.5, 4.6], [1.5, 26.5, 5.2], 'ir')
    draw(clasp, 'south', lambda x, y, w, h: 'R' if y == 0 else '.')
    b.append(clasp)
    b.append(Box('clasp_b', 'crust_body', [-1.5, 24.5, -3.8], [1.5, 26.5, -3.0], 'ir'))

    # 頭巾: 窯の煙突のような高い円錐（3 段で細り、先は後ろへ少し倒れる）
    h1 = Box('hood_base', 'crust_head', [-4.2, 27.5, -3.0], [4.2, 35.0, 5.6], 'cr')
    draw(h1, 'south', hood_front)
    for f, s in (('east', 1), ('west', 2), ('north', 3)):
        draw(h1, f, cloak(s))
    b.append(h1)
    h2 = Box('hood_mid', 'crust_head', [-3.2, 34.5, -2.2], [3.2, 38.5, 4.2], 'cr', rot=[-6, 0, 0], pivot=[0, 34.5, 1.0])
    for f, s in (('south', 2), ('east', 3), ('west', 4), ('north', 5)):
        draw(h2, f, cloak(s))
    b.append(h2)
    h3 = Box('hood_tip', 'crust_head', [-1.8, 37.5, -1.2], [1.8, 42.0, 2.6], 'cr', rot=[-8, 0, 6], pivot=[0, 37.5, 0.8])
    for f, s in (('south', 4), ('east', 5), ('west', 6), ('north', 7)):
        draw(h3, f, cloak(s))
    b.append(h3)
    brim = Box('hood_brim', 'crust_head', [-4.8, 33.5, 3.6], [4.8, 35.2, 6.4], 'cr')
    draw(brim, 'south', lambda x, y, w, h: 'S' if y == 0 else ('g' if y == h - 1 and x % 3 else '.'))
    b.append(brim)

    # 肩の灰の塊・前腕と脛の帯（左右）
    crust_l = [
        Box('pad_r', 'crust_arm_r', [-8.8, 22.5, -1.8], [-3.6, 27.6, 3.4], 'cr', rot=[0, 0, 10], pivot=[-5.0, 25.5, 0.75]),
        Box('band_r', 'crust_fore_r', [-7.7, 14.8, -0.8], [-4.2, 18.4, 3.4], 'cr'),
        Box('boot_r', 'crust_leg_r', [-4.4, 0.0, -1.2], [-0.6, 5.5, 4.8], 'cr'),
    ]
    for x in crust_l:
        for f, s in (('south', 1), ('north', 2), ('east', 3), ('west', 4), ('up', 5)):
            draw(x, f, cloak(s))
        b.append(x)
        b.append(mirror(x, x.name[:-2] + '_l', x.bone.replace('_r', '_l')))

    # ================= 炎（flare_*。燃え上がりのときだけ。厚さ 0 の透ける板）
    fb = Box('flame_back', 'flare_body', [-8.0, 12.0, -3.6], [8.0, 32.0, -3.6], 'fl', rim=False)
    draw(fb, 'north', lambda x, y, w, h: flame(x, y, w, h, 7, 0.4))
    draw(fb, 'south', lambda x, y, w, h: flame(w - 1 - x, y, w, h, 7, 0.4))
    b.append(fb)
    for sx, nm in ((-6.0, 'flame_side_r'), (6.0, 'flame_side_l')):
        fs = Box(nm, 'flare_body', [sx, 9.0, -4.5], [sx, 28.0, 2.0], 'fl', rim=False)
        draw(fs, 'east', lambda x, y, w, h: flame(x, y, w, h, 5, 0.5))
        draw(fs, 'west', lambda x, y, w, h: flame(w - 1 - x, y, w, h, 5, 0.5))
        b.append(fs)
    fh = Box('flame_crown', 'flare_head', [-5.5, 30.0, 1.0], [5.5, 43.5, 1.0], 'fl', rim=False)
    draw(fh, 'north', lambda x, y, w, h: flame(x, y, w, h, 6, 0.35))
    draw(fh, 'south', lambda x, y, w, h: flame(w - 1 - x, y, w, h, 6, 0.35))
    b.append(fh)
    fh2 = Box('flame_crown_x', 'flare_head', [0, 31.0, -1.0], [0, 42.0, 3.0], 'fl', rim=False)
    draw(fh2, 'east', lambda x, y, w, h: flame(x, y, w, h, 8, 0.5))
    draw(fh2, 'west', lambda x, y, w, h: flame(w - 1 - x, y, w, h, 8, 0.5))
    b.append(fh2)

    # ================= 火掻き棒（socket_main。受け口の休めの回転 Z -8 は骨にある。上へ立てて持ち、焼けた先の鉤は前 +Z へ）
    px, py, pz = -6.0, 12.5, 2.0
    pk = [
        Box('pk_ring', 'socket_main', [px - 0.5, py - 11.5, pz - 1.5], [px + 0.5, py - 8.0, pz + 1.5], 'pk'),
        Box('pk_grip', 'socket_main', [px - 0.8, py - 8.0, pz - 0.8], [px + 0.8, py + 3.0, pz + 0.8], 'ir'),
        Box('pk_shaft', 'socket_main', [px - 0.5, py + 3.0, pz - 0.5], [px + 0.5, py + 22.0, pz + 0.5], 'pk'),
        Box('pk_hot', 'socket_main', [px - 0.6, py + 22.0, pz - 0.6], [px + 0.6, py + 28.5, pz + 0.6], 'pk'),
        Box('pk_hook', 'socket_main', [px - 0.5, py + 25.5, pz + 0.5], [px + 0.5, py + 26.5, pz + 5.0], 'pk'),
        Box('pk_hook_tip', 'socket_main', [px - 0.5, py + 26.5, pz + 4.0], [px + 0.5, py + 29.0, pz + 5.0], 'pk'),
    ]
    ring_art = lambda x, y, w, h: 'k' if (1 <= x < w - 1 and 1 <= y < h - 1) else '.'
    for f in ('east', 'west'):
        draw(pk[0], f, ring_art)
    hot = lambda x, y, w, h: ('Y' if y < 2 else 'y' if y < 5 else 'o' if y < 9 else 'h')
    for f in ('north', 'south', 'east', 'west'):
        draw(pk[3], f, hot)
        draw(pk[1], f, lambda x, y, w, h: 'r' if y in (0, h - 1) else '.')
        draw(pk[5], f, lambda x, y, w, h: 'y' if y < 2 else 'o')
    for f in ('east', 'west'):
        draw(pk[4], f, lambda x, y, w, h: 'h' if x < w // 2 else 'o')
    b += pk
    return b


def art_pal(boxes, pal, glow):
    """絵の色と光る字を姿ごとに差し替える"""
    for x in boxes:
        x.art = {f: (ln, pal, glow) for f, (ln, _, _) in x.art.items()}
    return boxes


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    m = thrall()
    check(m, MATS)
    r = build(art_pal(m, NORMAL, GLOW_N), MATS, BONES, out / 'ash_thrall_F.geo.json', out / 'ash_thrall_F.png', 2,
              'geometry.ash_thrall_lowpoly', glow_png=out / 'ash_thrall_glow.png')
    r2 = build(art_pal(thrall(), FLARED, GLOW_F), MATS, BONES, out / 'ash_thrall_flared_F.geo.json', out / 'ash_thrall_flared_F.png', 2,
               'geometry.ash_thrall_lowpoly', glow_png=out / 'ash_thrall_flared_glow.png')
    assert r == r2
    print(r)
