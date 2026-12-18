# -*- coding: utf-8 -*-
"""骨馬の槍騎兵（bone_lancer）の箱の模型（12/02、手順 1 のラフ）。
  python -I tools/models/mob/bone_lancer_final.py <出力フォルダ>
崩れた見張りの砦の中ボス（doc 55）。岩鯨の骨でできた馬に、骨の兜と革の鎧の野盗の騎兵が乗る。前は -Z。骨は今の geo のまま。
形: 馬は肋の透けた胴（太い背骨・胸の骨板・腰の骨）、長い頭骨に後ろへ反る二本の角、首の背に骨の鬣の板、曲げた骨の脚に鉄の蹄、
後ろ半分に裾の破れた赤い馬衣。騎手は骨の面頬の兜（赤い房）・革の胴・左だけ大きな鉄の肩当て・背に破れた赤い短い外套。
右腕に長い槍（鉄の鍔・木の柄・骨の穂先・赤い小旗）を脇に抱えて前へ。
色: 骨の生成り / 革の焦げ茶 / 差し色は赤い布 / 鉄の暗い灰 / 光る所は馬の肋の籠の奥で燃える熾火の心臓（橙）だけ。
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror, build, seg, face_wh, FACES  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/bone_lancer_lowpoly.geo.json'
PPU = 2

MATS = {
    'bn': {'ramp': ['#5a5446', '#726b5a', '#8a8270', '#a29a86', '#b8b09c', '#ccc5b1', '#ddd7c5', '#ece8da'], 'pat': 'plain', 'noise': 0.4},
    'lt': {'ramp': ['#180f0a', '#23160e', '#2f1e13', '#3c2719', '#4a301f', '#593a26', '#69452d', '#7a5136'], 'pat': 'leather'},
    'rd': {'ramp': ['#2a0b0a', '#3a100e', '#4c1612', '#5e1d17', '#72251c', '#852e22', '#983828', '#aa432f'], 'pat': 'cloth'},
    'ir': {'ramp': ['#1d1e22', '#26282d', '#303339', '#3b3f46', '#474c54', '#545a63', '#636a73', '#737a84'], 'pat': 'metal', 'noise': 0.5},
    'wd': {'ramp': ['#22160c', '#301f11', '#3f2917', '#4e341e', '#5e4026', '#6f4d2f', '#815b38', '#936a43'], 'pat': 'wood'},
    'dk': {'ramp': ['#0e0a0a', '#140e0e', '#1a1212', '#201616', '#261a1a', '#2c1e1e', '#322222', '#382626'], 'pat': 'plain', 'noise': 0.2},
    'cl': {'ramp': ['#000000'] * 8, 'pat': 'clear'},
}
P = {
    'W': '#f2eee2', 'w': '#ddd7c5', 'b': '#b8b09c', 's': '#8a8270', 'd': '#5a5446',
    'k': '#0c0808', 'K': '#2a2020',
    'r': '#5e1d17', 'R': '#852e22', 'q': '#aa432f', 'y': '#c9a24a', 'Y': '#e8c96a',
    'i': '#303339', 'I': '#737a84', 'l': '#3c2719', 'L': '#69452d',
    'e': '#ff8a2a', 'E': '#ffd27a', 'f': '#c4421a',
}


def V(a, b, t=1.0):
    return [a[i] + (b[i] - a[i]) * t for i in range(3)]


def zseg(name, bone, a, b, h, w, mat, **kw):
    """a から b へ伸びる角材。長さを Z に置き X と Y だけで回す。面: up/down = 背と腹、east/west = 脇、north/south = 両端"""
    dx, dy, dz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
    ln = math.sqrt(dx * dx + dy * dy + dz * dz)
    rx = math.degrees(math.asin(max(-1, min(1, dy / ln))))
    ry = math.degrees(math.atan2(dx, dz))
    return Box(name, bone, [a[0] - w / 2, a[1] - h / 2, a[2]], [a[0] + w / 2, a[1] + h / 2, a[2] + ln], mat,
               rot=[rx, ry, 0], pivot=list(a), **kw)


def paint(box, face, fn, glow=''):
    w, h = dict(zip(FACES, face_wh(box, PPU)))[face]
    box.art[face] = ([''.join(fn(x, y, w, h) for x in range(w)) for y in range(h)], P, glow)
    return box


def rimtop(x, y, w, h):
    return 'W' if y == 0 else ('d' if y == h - 1 else '.')


def horse():
    b = []
    # 熾火の心臓の入った暗い籠（肋の奥）
    cav = Box('cavity', 'body', [-4.6, 18.6, -10.0], [4.6, 27.6, 7.0], 'dk')

    def heart(x, y, w, h):
        cx, cy = x - w * 0.2, y - h * 0.5
        r = (cx / 6.0) ** 2 + (cy / 5.5) ** 2
        if r < 0.35:
            return 'E'
        if r < 1.0:
            return 'e'
        if r < 1.6 and (x + y) % 3 == 0:
            return 'f'
        return '.'
    for f in ('east', 'west', 'down'):
        paint(cav, f, heart if f != 'down' else (lambda x, y, w, h: heart(y, x, h, w)), glow='eE')
    b.append(cav)
    # 背骨（太い）と背の突起
    sp = Box('spine', 'body', [-1.6, 27.4, -13.0], [1.6, 30.0, 13.0], 'bn')
    paint(sp, 'up', lambda x, y, w, h: 'W' if x in (0, w - 1) else ('d' if y % 6 == 5 else '.'))
    b.append(sp)
    b.append(Box('spine_fin', 'body', [0, 30.0, -12.0], [0, 32.6, 10.0], 'cl', rim=False,
                 art={f: (['.w...w...w...w...w...w', 'wWw.wWw.wWw.wWw.wWw.wW', 'bbbbbbbbbbbbbbbbbbbbbb'], P, '') for f in ('east', 'west')}))
    # 肋（左右 6 本ずつ、前ほど長い）
    for k in range(6):
        z = -8.6 + k * 2.6
        drop = 18.6 + k * 0.7
        for sfx, s in (('l', 1), ('r', -1)):
            top = [s * 1.2, 28.4, z]
            mid = [s * 5.9, 25.0, z + 0.4]
            bot = [s * 4.2, drop, z + 1.0]
            r1 = seg(f'rib{k}{sfx}_a', 'body', top, V(top, mid, 1.12), 1.4, 1.4, 'bn')
            r2 = seg(f'rib{k}{sfx}_b', 'body', mid, bot, 1.3, 1.3, 'bn')
            for r in (r1, r2):
                paint(r, 'up', lambda x, y, w, h: 'W')
            b += [r1, r2]
    # 胸の骨板（前）と腹の骨（胸骨）
    ch = Box('chest', 'body', [-5.4, 17.4, -13.8], [5.4, 28.0, -9.4], 'bn', rot=[8, 0, 0], pivot=[0, 22, -11])
    paint(ch, 'north', lambda x, y, w, h: 'W' if y < 2 or x in (0, w - 1) else ('d' if x == w // 2 and 4 < y < h - 3 else ('s' if y % 5 == 4 else '.')))
    b.append(ch)
    b.append(Box('sternum', 'body', [-1.4, 17.2, -10.0], [1.4, 18.8, 6.0], 'bn'))
    # 腰の骨（後ろ）
    hp = Box('hip', 'body', [-6.0, 20.4, 7.0], [6.0, 29.6, 14.2], 'bn')
    paint(hp, 'south', lambda x, y, w, h: 'W' if y < 2 else ('d' if (x - w // 2) ** 2 + (y - h // 2) ** 2 < 10 else '.'))
    b.append(hp)
    # 赤い馬衣（後ろ半分を覆い、裾が破れる）と鞍
    def drape(x, y, w, h):
        if y >= h - 3 and (x * 7 + 3) % 9 < 3:
            return ' '
        if y < 2:
            return 'y'
        if y == 2:
            return 'Y'
        if h - 7 <= y < h - 5:
            return 'y'
        return '.'
    for sfx, s in (('l', 1), ('r', -1)):
        cl = Box(f'caparison_{sfx}', 'body', [s * 6.2, 16.0, 0.6], [s * 6.8, 29.4, 14.6], 'rd')
        paint(cl, 'east' if s > 0 else 'west', drape)
        paint(cl, 'west' if s > 0 else 'east', drape)
        b.append(cl)
    cb = Box('caparison_top', 'body', [-6.8, 29.4, 0.6], [6.8, 30.2, 14.6], 'rd')
    paint(cb, 'up', lambda x, y, w, h: 'y' if x < 2 or x >= w - 2 else '.')
    b.append(cb)
    b.append(Box('saddle', 'body', [-4.4, 30.2, -3.2], [4.4, 31.6, 5.0], 'lt'))
    b.append(Box('saddle_back', 'body', [-4.0, 31.6, 3.6], [4.0, 33.6, 5.2], 'lt'))
    # 首（太い頸椎）と骨の鬣
    nk = zseg('neck_bone', 'neck', [0, 26.0, -10.0], [0, 37.0, -19.5], 4.6, 4.2, 'bn')
    paint(nk, 'east', lambda x, y, w, h: 'W' if y == 0 else ('d' if x % 5 == 4 else '.'))
    paint(nk, 'west', lambda x, y, w, h: 'W' if y == 0 else ('d' if x % 5 == 4 else '.'))
    b.append(nk)
    # 鬣: 首の背に沿う骨の棘の板（縦の板。x の厚さ 0）
    b.append(Box('mane', 'neck', [0, 29.0, -17.0], [0, 37.0, -8.6], 'cl', rim=False, rot=[-42, 0, 0], pivot=[0, 29.0, -12.8],
                 art={f: (['.w..w..w..w.', 'wWwwWwwWwwWw', 'WbbWbbWbbWbb', 'bbbbbbbbbbbb'], P, '') for f in ('east', 'west')}))
    # 頭骨: 長い鼻面・眼窩・歯・後ろへ反る二本の角
    sk = Box('skull', 'head', [-3.0, 34.4, -24.0], [3.0, 41.0, -16.6], 'bn')
    eye = lambda x, y, w, h: 'k' if (w // 2 - 2 <= x < w // 2 + 2 and 3 <= y < 7) else ('W' if y == 0 else '.')
    paint(sk, 'east', eye)
    paint(sk, 'west', eye)
    paint(sk, 'up', lambda x, y, w, h: 'W' if x in (0, w - 1) else ('d' if x == w // 2 and y > 3 else '.'))
    b.append(sk)
    sn = Box('snout', 'head', [-2.2, 33.6, -29.4], [2.2, 39.0, -23.6], 'bn', rot=[6, 0, 0], pivot=[0, 37, -24])
    paint(sn, 'north', lambda x, y, w, h: 'k' if (y in (2, 3) and x in (1, 2, w - 2, w - 3)) else ('W' if y == 0 else ('w' if y >= h - 3 and x % 2 == 0 else ('k' if y >= h - 3 else '.'))))
    teeth = lambda x, y, w, h: ('w' if x % 2 == 0 else 'k') if y >= h - 3 else '.'
    paint(sn, 'east', teeth)
    paint(sn, 'west', teeth)
    b.append(sn)
    b.append(Box('jaw', 'head', [-2.0, 32.2, -28.4], [2.0, 33.8, -18.0], 'bn'))
    for sfx, s in (('l', 1), ('r', -1)):
        b.append(zseg(f'horn{sfx}_a', 'head', [s * 2.6, 39.0, -18.6], [s * 6.4, 39.6, -13.6], 2.0, 2.0, 'bn'))
        h2 = zseg(f'horn{sfx}_b', 'head', [s * 6.2, 39.6, -14.2], [s * 5.0, 41.8, -10.0], 1.4, 1.4, 'bn')
        paint(h2, 'up', lambda x, y, w, h: 'W')
        b.append(h2)
    # 頭を少しうつむかせる（鼻先を下げる）
    for x in b:
        if x.bone == 'head' and x.name in ('skull', 'snout', 'jaw'):
            x.rot, x.pivot = [16, 0, 0], [0, 36.0, -18.0]
    # 脚（骨 1 本に曲げた形を固定）。前は膝が前・蹄は少し後ろ、後ろは飛節が後ろ
    for nm, front in (('leg_fl', 1), ('leg_fr', 1), ('leg_bl', 0), ('leg_br', 0)):
        sfx = nm[-1]
        s = 1 if sfx == 'l' else -1
        p = [4.2 * s, 20.0, -9.0 if front else 9.5]
        x = p[0] + s * 0.4
        if front:
            top, knee, ank = [x, 23.0, p[2] + 0.4], [x, 12.0, p[2] - 1.6], [x, 3.2, p[2] + 0.6]
            th = 3.6
        else:
            top, knee, ank = [x, 23.5, p[2] - 0.6], [x, 10.8, p[2] + 3.0], [x, 3.2, p[2] + 0.4]
            th = 4.2
        up = seg(f'{nm}_up', nm, top, V(top, knee, 1.1), th, th * 0.85, 'bn')
        lo = seg(f'{nm}_lo', nm, knee, ank, 2.4, 2.2, 'bn')
        paint(lo, 'north', lambda x_, y, w, h: 'W' if y == 0 else '.')
        hoof = Box(f'{nm}_hoof', nm, [x - 1.6, 0.0, ank[2] - 1.9], [x + 1.6, 3.6, ank[2] + 1.5], 'ir')
        paint(hoof, 'north', lambda x_, y, w, h: 'I' if y < 2 else ('k' if y == h - 1 else '.'))
        b += [up, lo, hoof, Box(f'{nm}_knee', nm, [x - 1.6, knee[1] - 1.4, knee[2] - 1.6], [x + 1.6, knee[1] + 1.4, knee[2] + 1.6], 'bn')]
    # 尾: 骨の節と赤い布の切れ端
    b.append(zseg('tail_bone', 'tail', [0, 26.6, 12.0], [0, 20.0, 19.0], 2.0, 2.0, 'bn'))
    b.append(Box('tail_rag', 'tail', [0, 15.0, 15.4], [0, 22.0, 19.6], 'cl', rim=False, rot=[-20, 0, 0], pivot=[0, 21.0, 17.0],
                 art={f: (['rRRr', 'rRRr', 'rRrr', 'rRr.', '.Rr.', '.r..'], P, '') for f in ('east', 'west')}))
    return b


def rider():
    b = []
    # 胴: 革の胴鎧（胸に赤い帯と金具）
    t = Box('torso', 'rider', [-4.0, 31.4, -2.2], [4.0, 43.6, 2.8], 'lt')
    vest = lambda x, y, w, h: 'y' if (y in (6, 7) and x in (w // 2 - 1, w // 2)) else ('R' if 4 <= y < 10 and (x - y) % 7 in (0, 1) else ('l' if y >= h - 3 else '.'))
    paint(t, 'north', vest)
    paint(t, 'south', lambda x, y, w, h: 'l' if y >= h - 3 else '.')
    b.append(t)
    b.append(Box('belt', 'rider', [-4.3, 32.4, -2.5], [4.3, 34.0, 3.1], 'lt', art={'north': (['........yy......', '........yy......'], P, '')}))
    # 脚（馬の脇を挟む）: 腿は前へ、脛は下へ、長靴
    for sfx, s in (('l', 1), ('r', -1)):
        hipp = [s * 2.4, 32.6, 0.4]
        kn = [s * 7.6, 30.2, -1.0]
        ft = [s * 7.8, 22.4, 2.6]
        b.append(zseg(f'thigh_{sfx}', 'rider', hipp, V(hipp, kn, 1.12), 3.6, 3.6, 'lt'))
        sh = zseg(f'shin_{sfx}', 'rider', kn, ft, 3.2, 3.2, 'lt')
        b.append(sh)
        b.append(Box(f'boot_{sfx}', 'rider', [ft[0] - 1.8, 20.6, ft[2] - 3.4], [ft[0] + 1.8, 23.8, ft[2] + 1.6], 'ir'))
    # 背の破れた赤い短い外套
    cape = lambda x, y, w, h: ' ' if (y >= h - 4 and (x * 5 + 1) % 7 < 3) else ('y' if y < 2 else '.')
    b.append(paint(Box('cape', 'rider', [-4.2, 30.6, 3.0], [4.2, 43.4, 3.6], 'rd', rot=[-12, 0, 0], pivot=[0, 43.4, 3.2]), 'south', cape))
    # 肩当て: 左だけ大きな鉄（二枚重ね）、右は革の小さなもの
    pl = Box('pauldron_l', 'arm_l', [3.4, 40.6, -3.2], [9.2, 45.2, 3.8], 'ir', rot=[0, 0, -14], pivot=[5.4, 43, 0.6])
    paint(pl, 'up', lambda x, y, w, h: 'I' if x in (0, w - 1) or y in (0, h - 1) else ('y' if (x == w // 2 and y == h // 2) else '.'))
    paint(pl, 'east', lambda x, y, w, h: 'I' if y == 0 else ('k' if y == h - 1 else '.'))
    b.append(pl)
    b.append(Box('pauldron_l2', 'arm_l', [6.0, 39.0, -2.6], [9.8, 41.2, 3.2], 'ir', rot=[0, 0, -20], pivot=[7, 41, 0.6]))
    b.append(Box('pauldron_r', 'arm_r', [-8.0, 41.0, -2.4], [-3.8, 43.6, 3.2], 'lt'))
    # 左腕: 手綱を持って前へ
    b.append(zseg('arm_l_up', 'arm_l', [6.0, 41.4, 0.8], [6.6, 35.6, -2.2], 3.4, 3.4, 'lt'))
    b.append(zseg('arm_l_lo', 'arm_l', [6.6, 36.0, -1.6], [5.0, 35.2, -8.0], 3.0, 3.0, 'lt'))
    b.append(Box('hand_l', 'arm_l', [3.8, 34.0, -9.6], [6.4, 36.4, -7.0], 'ir'))
    # 右腕: 槍を脇に抱える
    b.append(zseg('arm_r_up', 'arm_r', [-6.0, 41.4, 0.8], [-7.0, 35.8, 1.6], 3.4, 3.4, 'lt'))
    b.append(zseg('arm_r_lo', 'arm_r', [-7.0, 36.2, 1.8], [-7.2, 36.6, -4.4], 3.0, 3.0, 'lt'))
    b.append(Box('hand_r', 'arm_r', [-8.6, 35.2, -6.4], [-5.8, 38.2, -3.6], 'ir'))
    # 槍: 柄（木）・鉄の鍔（円錐の代わりに段の箱）・骨の穂先・赤い小旗
    shaft = Box('lance_shaft', 'arm_r', [-7.9, 36.0, -30.0], [-6.5, 37.4, 9.0], 'wd')
    b.append(shaft)
    b.append(Box('vamplate', 'arm_r', [-9.8, 34.0, -9.2], [-4.6, 39.4, -7.6], 'ir',
                 art={'north': (['.IIIIIIIII.', 'IiiiiiiiiiI'] + ['IiiiyyiiiiI'] * 2 + ['IiiiiiiiiiI'] * 6 + ['.IIIIIIIII.'], P, '')}))
    b.append(Box('vamplate2', 'arm_r', [-9.0, 34.8, -11.0], [-5.4, 38.6, -9.2], 'ir'))
    head = Box('lance_head', 'arm_r', [-7.9, 35.2, -37.6], [-6.5, 38.2, -29.6], 'bn')
    paint(head, 'east', lambda x, y, w, h: 'W' if y == 0 or x < 3 else ('d' if y == h - 1 else '.'))
    paint(head, 'west', lambda x, y, w, h: 'W' if y == 0 or x < 3 else ('d' if y == h - 1 else '.'))
    b.append(head)
    b.append(Box('lance_tip', 'arm_r', [-7.6, 36.0, -40.6], [-6.8, 37.4, -37.4], 'bn'))
    flag = ['RRRRRRRRRRRR', 'RqqRRRRyyRRR', 'RRRRRRRyyRRr', 'rRRRRRRRRRr.', 'rRRRr.rRRr..', '.rRr...rr...']
    b.append(Box('pennant', 'arm_r', [-7.2, 30.2, -28.0], [-7.2, 36.0, -17.0], 'cl', rim=False,
                 art={'east': (flag, P, ''), 'west': ([ln[::-1] for ln in flag], P, '')}))
    return b


def rhead():
    b = []
    # 骨の面頬の兜: 鯨の骨を削った丸い鉢・前へ突き出た面頬・横の細い目の隙間・頂から後ろへ赤い房
    hm = Box('helm', 'rhead', [-3.8, 43.8, -3.6], [3.8, 51.4, 4.2], 'bn')
    face = lambda x, y, w, h: 'k' if (6 <= y < 8 and 2 <= x < w - 2 and x not in (w // 2 - 1, w // 2)) else ('W' if y == 0 else ('d' if x in (w // 2 - 1, w // 2) and y > 8 else '.'))
    paint(hm, 'north', face)
    side = lambda x, y, w, h: 'd' if (x - w // 2) ** 2 + (y - h // 2) ** 2 in (8, 9, 10) else ('W' if y == 0 else '.')
    paint(hm, 'east', side)
    paint(hm, 'west', side)
    b.append(hm)
    b.append(Box('visor', 'rhead', [-2.6, 43.2, -5.2], [2.6, 47.6, -3.4], 'bn', rot=[-10, 0, 0], pivot=[0, 47.6, -3.6],
                 art={'north': (['WWWWWWWWWW', '.d..d.d..d', '.d..d.d..d', '..........'], P, '')}))
    b.append(Box('crest', 'rhead', [-0.8, 51.4, -3.0], [0.8, 53.6, 3.6], 'bn'))
    plume = ['..RRRRR', '.RqqRRr', 'RRRRRr.', 'RRRrr..', 'Rr.....']
    b.append(Box('plume', 'rhead', [0, 48.6, 2.0], [0, 54.6, 10.0], 'cl', rim=False, rot=[-18, 0, 0], pivot=[0, 52.6, 3.0],
                 art={'east': ([ln[::-1] for ln in plume], P, ''), 'west': (plume, P, '')}))
    return b


def model():
    return horse() + rider() + rhead()


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    boxes = model()
    import json
    names = [b['name'] for b in json.loads(BONES.read_text(encoding='utf-8'))['minecraft:geometry'][0]['bones']]
    print('空の骨:', [n for n in names if n not in {x.bone for x in boxes} and n != 'root'])
    r = build(boxes, MATS, BONES, out / 'bone_lancer_F.geo.json', out / 'bone_lancer_F.png', PPU,
              'geometry.bone_lancer_lowpoly', glow_png=out / 'bone_lancer_glow.png')
    print(r)
