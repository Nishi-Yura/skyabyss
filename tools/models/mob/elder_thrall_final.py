# -*- coding: utf-8 -*-
"""古い灰被り（elder_thrall）の箱の模型のラフ（12/02、手順 1・組 other03）。
  python -I tools/models/mob/elder_thrall_final.py <出力フォルダ>
四章 余燼の土地「消えた炉の坑」の名づき（doc 55）。骨は灰被り（ash_thrall_lowpoly）を共に使い、描画は 1.15 倍。前は +Z（root の 180° で返る）。
形: 背を丸めた老いた火番。背に大きな煤の釜（煙突つき、少し右へ寄る）を負い、頭は広く平たい灰の笠と、顎から垂れる灰の髭。
左肩だけ二重の大きな灰の肩当て（左右非対称）。手に火掻き（elder_rake。socket_main の 5 本歯の熊手）。灰被りの高い円錐の頭巾とは影が逆（低く広い）。
色: 殻は煤けた灰 / 体は黒い炭（割れ目は暗い赤）/ 釜は錆びた黒鉄 / 革の負い紐。
光る所: ふだんは釜の焚き口の火（背と両脇）だけ。燃え上がると割れ目・熊手の歯先も光り、笠の代わりに炎の冠、釜の煙突から炎（絵は 2 枚、同じ UV）。
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror, build  # noqa: E402
from ash_kit import draw, check, ramp  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/ash_thrall_lowpoly.geo.json'

MATS = {
    'cr': {'ramp': ramp('#35302d', '#b3ab9f'), 'pat': 'plain', 'noise': 0.5},     # 煤けた灰の殻
    'ch': {'ramp': ramp('#0c0a0a', '#36302d'), 'pat': 'plain', 'noise': 0.4},     # 炭の体
    'ir': {'ramp': ramp('#120e0c', '#5e4636'), 'pat': 'metal', 'noise': 0.3},     # 釜の黒鉄
    'lt': {'ramp': ramp('#1a110c', '#5c3b25'), 'pat': 'leather', 'noise': 0.3},   # 負い紐の革
    'wd': {'ramp': ramp('#140d09', '#4a3222'), 'pat': 'wood', 'noise': 0.3},      # 焦げた柄
    'rk': {'ramp': ramp('#121214', '#55585e'), 'pat': 'metal', 'noise': 0.2},     # 熊手の鉄
    'fl': {'ramp': ['#000000'] * 8, 'pat': 'clear'},                               # 炎の板
}

BASE = {
    'k': '#0a0808', 'd': '#221c19', 'g': '#3e3833', 'a': '#6e675e', 'A': '#9c958a', 'S': '#cfc8ba',
    'i': '#1a1512', 'I': '#7a6250', 'l': '#2a1a10', 'L': '#8a6a3e',
    'e': '#5a1c12', 'h': '#b0281a', 'o': '#f06c1c', 'y': '#ffc24a', 'Y': '#fff2b8',
}
NORMAL = dict(BASE, c='#3a1410', C='#5a1e14', t='#4a2016', T='#6a2a18')
FLARED = dict(BASE, c='#e0581a', C='#ffd060', t='#f06c1c', T='#ffc24a')
GLOW_N = 'oyY'           # 焚き口の火だけ（炎の板は隠れる骨）
GLOW_F = 'hoyYcCtT'


# ---------------------------------------------------------------- 絵
def shingle(x, y, w, h, band=6, seed=0):
    """灰の殻: 段ごとに上の縁が明るく、下に暗い影と不揃いな垂れ"""
    row, yy = y // band, y % band
    if yy == 0:
        return 'S' if (x + row * 3 + seed) % 9 else 'A'
    if yy == band - 1:
        return 'g' if ((x * 5 + row * 3 + seed) % 7) < 3 else 'a'
    return '.'


def crack(x, y, cx, seed=0):
    off = (0, 1, 1, 0)[(y // 3 + seed) % 4] - (1 if (y // 6) % 2 else 0)
    if x == cx + off:
        return 'C'
    if abs(x - cx - off) == 1 and y % 3 != 1:
        return 'c'
    return None


def ash(seed, cx=None):
    def f(x, y, w, h):
        if cx is not None:
            c = crack(x, y, cx if cx >= 0 else w + cx, seed)
            if c:
                return c
        return shingle(x, y, w, h, 6, seed)
    return f


def charcoal(x, y, w, h):
    cols = (w // 2,) if w < 10 else (w // 3, w * 2 // 3)
    for i, cx in enumerate(cols):
        c = crack(x, y, cx, i * 2)
        if c:
            return c
        if y % 9 == 4 + i * 2 and 0 < x - cx <= 3:
            return 'c'
    return 'g' if y == 0 else '.'


def flame(x, y, w, h, period=6, lo=0.4):
    ph = (x % period) / (period - 1)
    tip = 1.0 - abs(ph - 0.5) * 2
    k = (x // period) % 3
    ht = h * (lo + (1 - lo) * tip * (0.75, 1.0, 0.85)[k])
    fy = h - 1 - y
    if fy > ht:
        return '.'
    r = fy / max(1, ht)
    return 'Y' if r > 0.86 else 'y' if r > 0.6 else 'o' if r > 0.3 else 'h'


def kettle_side(door_w):
    """釜の面: 上に鋲の帯、下の真ん中に焚き口（鉄の格子の奥に火）"""
    def f(x, y, w, h):
        if y in (1, 2) and x % 3 == 1:
            return 'I'
        if y == 3:
            return 'i'
        x0, x1 = (w - door_w) // 2, (w + door_w) // 2 - 1
        y0, y1 = h - 11, h - 3
        if x0 <= x <= x1 and y0 <= y <= y1:
            if x in (x0, x1) or y in (y0, y1):
                return 'i'
            if (x - x0) % 3 == 0:
                return 'i'
            return 'Y' if y - y0 >= 5 else 'y' if y - y0 >= 3 else 'o'
        if x0 - 1 <= x <= x1 + 1 and y0 - 1 <= y <= y1 + 1:
            return 'I'
        if y == h - 1:
            return 'k'
        return '.'
    return f


# ---------------------------------------------------------------- 形
def thrall():
    b = []
    # ================= 炭の体（いつも見える）
    hip = Box('hip', 'body', [-4.2, 13.5, -2.6], [4.2, 20.5, 2.6], 'ch')
    chest = Box('chest', 'body', [-4.8, 20.0, -2.4], [4.8, 27.2, 4.2], 'ch', rot=[-16, 0, 0], pivot=[0, 20.0, 0.5])
    for x in (hip, chest):
        for f in ('north', 'south', 'east', 'west'):
            draw(x, f, charcoal)
    b += [hip, chest]
    head = Box('head', 'head', [-2.6, 25.8, 0.6], [2.6, 31.6, 6.2], 'ch')

    def face(x, y, w, h):
        if y < 2:
            return 'k'
        if y == 4 and x in (2, 3, 6, 7):
            return 'e'
        if y == 5 and x in (2, 7):
            return 'e'
        if y == 7 and 4 <= x <= 5:
            return 'a'
        if y == 9 and 3 <= x <= 6:
            return 'k'
        return '.'
    draw(head, 'south', face)
    for f in ('east', 'west', 'north'):
        draw(head, f, charcoal)
    b.append(head)
    # 腕（長く垂れる。手は大きい）
    arm = Box('arm_r_up', 'arm_r', [-7.2, 18.5, -1.3], [-3.6, 26.2, 2.5], 'ch')
    fore = Box('fore_r', 'forearm_r', [-7.6, 11.6, -0.9], [-4.4, 19.6, 3.0], 'ch')
    hand = Box('hand_r', 'forearm_r', [-7.9, 9.6, -0.7], [-4.1, 12.0, 3.4], 'ch')
    for x in (arm, fore):
        for f in ('north', 'south', 'east', 'west'):
            draw(x, f, charcoal)
    b += [arm, fore, hand, mirror(arm, 'arm_l_up', 'arm_l'), mirror(fore, 'fore_l', 'forearm_l'), mirror(hand, 'hand_l', 'forearm_l')]
    leg = Box('leg_r', 'leg_r', [-4.2, 1.5, -1.3], [-0.8, 15.2, 2.5], 'ch')
    foot = Box('foot_r', 'leg_r', [-4.4, 0.0, -1.5], [-0.6, 2.2, 4.4], 'ch')
    for f in ('north', 'south', 'east', 'west'):
        draw(leg, f, charcoal)
    b += [leg, foot, mirror(leg, 'leg_l', 'leg_l'), mirror(foot, 'foot_l', 'leg_l')]

    # ================= 背の煤の釜（body。燃え上がっても残る）。右（+X）へ少し寄せる
    pot = Box('pot', 'body', [-4.6, 14.5, -10.2], [5.6, 26.5, -2.0], 'ir')
    draw(pot, 'north', kettle_side(10))
    for f in ('east', 'west'):
        draw(pot, f, kettle_side(8))
    rim = Box('pot_rim', 'body', [-5.2, 26.0, -10.8], [6.2, 27.6, -1.8], 'ir')
    lid = Box('pot_lid', 'body', [-3.6, 27.4, -9.2], [4.6, 28.6, -3.4], 'ir')
    pipe = Box('chimney', 'body', [1.8, 28.4, -7.8], [3.8, 39.5, -5.8], 'ir')
    cap = Box('chimney_cap', 'body', [1.0, 39.4, -8.6], [4.6, 40.8, -5.0], 'ir')
    draw(pipe, 'north', lambda x, y, w, h: 'i' if y % 6 == 5 else '.')
    draw(pipe, 'south', lambda x, y, w, h: 'i' if y % 6 == 5 else '.')
    feet = [Box('pot_foot_r', 'body', [-4.2, 13.4, -9.8], [-2.6, 14.8, -8.2], 'ir'),
            Box('pot_foot_l', 'body', [3.6, 13.4, -9.8], [5.2, 14.8, -8.2], 'ir')]
    belly = Box('pot_belly', 'body', [-5.2, 20.6, -10.8], [6.2, 24.6, -2.2], 'ir')
    draw(belly, 'north', lambda x, y, w, h: 'I' if y == 1 and x % 3 == 1 else '.')
    b += [pot, belly, rim, lid, pipe, cap] + feet
    # 負い紐（胸の前で交わらず、肩から腰へ 2 本。背は釜へ沈む）
    strap = Box('strap_r', 'body', [-3.4, 15.0, 2.2], [-1.8, 27.0, 3.4], 'lt', rot=[-16, 0, 0], pivot=[0, 20.0, 0.5])
    draw(strap, 'south', lambda x, y, w, h: 'L' if y in (12, 13) else 'l' if y in (11, 14) else '.')
    b += [strap, mirror(strap, 'strap_l')]

    # ================= 灰の殻（crust_*。燃え上がると消える）
    hat = Box('hat_brim', 'crust_head', [-7.2, 31.2, -3.4], [7.2, 32.5, 11.0], 'cr', rot=[-8, 0, 0], pivot=[0, 31.7, 3.4])
    for f in ('north', 'south', 'east', 'west'):
        draw(hat, f, lambda x, y, w, h: 'S' if y == 0 else 'g' if x % 5 == 2 else '.')
    draw(hat, 'up', lambda x, y, w, h: 'a' if (x + y) % 9 == 0 else 'A' if x in (0, w - 1) or y in (0, h - 1) else '.')
    crown = Box('hat_crown', 'crust_head', [-4.0, 32.2, -0.6], [4.0, 35.0, 7.4], 'cr', rot=[-8, 0, 0], pivot=[0, 31.7, 3.4])
    top = Box('hat_top', 'crust_head', [-2.0, 34.8, 1.4], [2.0, 36.2, 5.4], 'cr', rot=[-8, 0, 0], pivot=[0, 31.7, 3.4])
    for x, s in ((crown, 1), (top, 2)):
        for f in ('north', 'south', 'east', 'west'):
            draw(x, f, ash(s))
    beard = Box('beard', 'crust_head', [-2.3, 22.0, 5.6], [2.3, 28.4, 7.0], 'cr')
    draw(beard, 'south', lambda x, y, w, h: 'S' if y == 0 else 'g' if x % 3 == 1 and y > 2 else 'd' if y == h - 1 and x % 2 else '.')
    beard_tip = Box('beard_tip', 'crust_head', [-1.2, 19.4, 5.7], [1.2, 22.2, 6.8], 'cr')
    b += [hat, crown, top, beard, beard_tip]
    # 肩と背の灰の盛り上がり（釜の上の縁にも積もる）
    mantle = Box('mantle', 'crust_body', [-6.0, 23.0, -3.4], [6.0, 28.4, 4.6], 'cr', rot=[-16, 0, 0], pivot=[0, 20.0, 0.5])
    for f in ('north', 'south', 'east', 'west'):
        draw(mantle, f, ash(3, 4))
    drift = Box('pot_ash', 'crust_body', [-4.2, 28.2, -9.6], [1.6, 29.6, -3.8], 'cr')
    apron = Box('apron', 'crust_body', [-4.6, 8.5, 2.2], [4.6, 20.5, 3.8], 'cr')
    draw(apron, 'south', ash(5, -4))
    draw(apron, 'north', ash(5))
    b += [mantle, drift, apron]
    # 左（+X）だけ二重の大きな肩当て、右は小さい
    padl = Box('pad_l', 'crust_arm_l', [3.4, 22.6, -3.6], [10.4, 30.0, 4.6], 'cr', rot=[0, 0, -16], pivot=[5.0, 25.5, 0.75])
    padl2 = Box('pad_l2', 'crust_arm_l', [5.4, 19.6, -3.0], [11.0, 23.6, 4.0], 'cr', rot=[0, 0, -22], pivot=[5.0, 25.5, 0.75])
    padr = Box('pad_r', 'crust_arm_r', [-8.0, 23.4, -2.0], [-3.6, 27.2, 3.6], 'cr', rot=[0, 0, 10], pivot=[-5.0, 25.5, 0.75])
    for x, s in ((padl, 4), (padl2, 6), (padr, 7)):
        for f in ('north', 'south', 'east', 'west', 'up'):
            draw(x, f, ash(s))
    brr = Box('bracer_r', 'crust_fore_r', [-7.9, 13.6, -1.2], [-4.1, 17.6, 3.3], 'cr')
    for f in ('north', 'south', 'east', 'west'):
        draw(brr, f, ash(8))
    boot = Box('boot_r', 'crust_leg_r', [-4.7, 0.0, -1.8], [-0.4, 6.6, 4.8], 'cr')
    for f in ('north', 'south', 'east', 'west'):
        draw(boot, f, ash(9))
    b += [padl, padl2, padr, brr, mirror(brr, 'bracer_l', 'crust_fore_l'), boot, mirror(boot, 'boot_l', 'crust_leg_l')]

    # ================= 炎（flare_*。燃え上がりのときだけ）
    fb = Box('flame_back', 'flare_body', [-4.6, 27.0, -6.3], [5.6, 38.0, -6.3], 'fl', rim=False)
    draw(fb, 'north', lambda x, y, w, h: flame(x, y, w, h, 7, 0.35))
    draw(fb, 'south', lambda x, y, w, h: flame(w - 1 - x, y, w, h, 7, 0.35))
    fc = Box('flame_pipe', 'flare_body', [0.0, 40.0, -6.8], [5.6, 50.0, -6.8], 'fl', rim=False)
    fc2 = Box('flame_pipe_x', 'flare_body', [2.8, 40.0, -9.6], [2.8, 50.0, -4.0], 'fl', rim=False)
    for x in (fc, fc2):
        for f in ('north', 'south', 'east', 'west'):
            draw(x, f, lambda xx, y, w, h: flame(xx, y, w, h, 5, 0.3))
    fh = Box('flame_crown', 'flare_head', [-5.0, 30.0, 3.4], [5.0, 40.5, 3.4], 'fl', rim=False)
    fh2 = Box('flame_crown_x', 'flare_head', [0, 30.0, -0.2], [0, 39.0, 6.8], 'fl', rim=False)
    for x in (fh, fh2):
        for f in ('north', 'south', 'east', 'west'):
            draw(x, f, lambda xx, y, w, h: flame(xx, y, w, h, 6, 0.35))
    b += [fb, fc, fc2, fh, fh2]

    # ================= 火掻き（socket_main。5 本歯の熊手を立てて持ち、歯は前 +Z へ鉤に曲がる）
    px, py, pz = -6.0, 12.5, 2.0
    shaft = Box('rk_shaft', 'socket_main', [px - 0.55, py - 13.0, pz - 0.55], [px + 0.55, py + 28.4, pz + 0.55], 'wd')
    draw(shaft, 'east', lambda x, y, w, h: 'l' if 10 <= y <= 30 and y % 2 else '.')
    draw(shaft, 'west', lambda x, y, w, h: 'l' if 10 <= y <= 30 and y % 2 else '.')
    collar = Box('rk_collar', 'socket_main', [px - 0.9, py + 26.4, pz - 0.9], [px + 0.9, py + 28.6, pz + 0.9], 'rk')
    bar = Box('rk_bar', 'socket_main', [px - 4.4, py + 28.2, pz - 0.8], [px + 4.4, py + 30.0, pz + 1.0], 'rk')
    b += [shaft, collar, bar]
    for i, dx in enumerate((-3.8, -1.9, 0.0, 1.9, 3.8)):
        fwd = Box(f'rk_tine{i}', 'socket_main', [px + dx - 0.5, py + 28.6, pz + 0.8], [px + dx + 0.5, py + 29.8, pz + 4.6], 'rk')
        tip = Box(f'rk_tip{i}', 'socket_main', [px + dx - 0.5, py + 25.0 - (i % 2) * 0.8, pz + 3.6], [px + dx + 0.5, py + 29.8, pz + 4.6], 'rk')
        for f in ('north', 'south', 'east', 'west'):
            draw(tip, f, lambda x, y, w, h: 'T' if y >= h - 2 else 't' if y >= h - 4 else '.')
        b += [fwd, tip]
    return b


def art_pal(boxes, pal, glow):
    for x in boxes:
        x.art = {f: (ln, pal, glow) for f, (ln, _, _) in x.art.items()}
    return boxes


def strip(src, dst, prefix):
    """下見用: prefix で始まる骨の箱を除いた geo（ゲームでは骨ごと隠れる）"""
    d = json.loads(Path(src).read_text(encoding='utf-8'))
    for bn in d['minecraft:geometry'][0]['bones']:
        if bn['name'].startswith(prefix):
            bn.pop('cubes', None)
    Path(dst).write_text(json.dumps(d), encoding='utf-8')


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    m = thrall()
    check(m, MATS)
    r = build(art_pal(m, NORMAL, GLOW_N), MATS, BONES, out / 'elder_thrall_F.geo.json', out / 'elder_thrall_F.png', 2,
              'geometry.ash_thrall_lowpoly', glow_png=out / 'elder_thrall_glow.png')
    r2 = build(art_pal(thrall(), FLARED, GLOW_F), MATS, BONES, out / 'elder_thrall_flared_F.geo.json', out / 'elder_thrall_flared_F.png', 2,
               'geometry.ash_thrall_lowpoly', glow_png=out / 'elder_thrall_flared_glow.png')
    assert r == r2
    strip(out / 'elder_thrall_F.geo.json', out / 'pv_normal.geo.json', 'flare_')
    strip(out / 'elder_thrall_F.geo.json', out / 'pv_flared.geo.json', 'crust_')
    print(r)
