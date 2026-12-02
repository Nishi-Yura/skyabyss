# -*- coding: utf-8 -*-
"""骨掘りの大百足（bone_centipede）の箱の模型（12/02、手順 1 のラフ）。
  python -I tools/models/mob/bone_centipede_final.py <出力フォルダ>
鯨骨の坑の主（doc 55 の 1、00 の 364 = 骨殻の大百足）。前は -Z。骨は今の geo のまま（支点は geo から読む）。
形: 前の三分の一を高く持ち上げる長い体。節ごとに白い骨の甲板（前の縁が明るく、後ろの縁に暗い継ぎ目）を瓦のように重ね、
背に骨の稜・脇に鋸の歯の縁板。頭は大きな骨の兜と後ろへ反る冠。口先は四枚の骨の花弁が閉じた円錐（開くと歯の輪と喉の一つ目）。
横に鶴嘴の大顎（左が大きく、右は欠けて短い）。首の三節から肋骨が前へ反って頭を囲む（右の一本は折れている）。尾の先は二股の骨の鋏。
色: 甲板・脚は骨の生成り / 節の間の肉は暗い赤茶 / 甲板の後ろの帯と斑は焦げ茶 / 口の中は暗い赤 / 光る所は喉の奥の一つ目（琥珀）だけ。
"""
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, build, seg, face_wh, FACES  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/bone_centipede_lowpoly.geo.json'
PIV = {b['name']: b['pivot'] for b in json.loads(BONES.read_text(encoding='utf-8'))['minecraft:geometry'][0]['bones']}
PPU = 2

MATS = {
    'bn': {'ramp': ['#5e5340', '#776a52', '#8f8266', '#a69a7c', '#bbb091', '#cdc3a5', '#ddd5b9', '#ebe5cc'], 'pat': 'plain', 'noise': 0.4},
    'bd': {'ramp': ['#3e352a', '#4d4234', '#5c4f3f', '#6c5d4b', '#7c6c58', '#8c7b66', '#9b8a74', '#aa9982'], 'pat': 'plain', 'noise': 0.4},
    'fl': {'ramp': ['#1c0c0c', '#261010', '#311515', '#3c1a19', '#48201e', '#542724', '#602e2a', '#6c3630'], 'pat': 'plain', 'noise': 0.3},
    'mo': {'ramp': ['#120606', '#1a0909', '#220c0c', '#2a1010', '#331414', '#3c1818', '#451c1c', '#4e2020'], 'pat': 'plain', 'noise': 0.2},
    'cl': {'ramp': ['#000000'] * 8, 'pat': 'clear'},
}
P = {
    'W': '#f4efdc', 'w': '#ddd5b9', 'b': '#bbb091', 's': '#8f8266', 'd': '#5e5340',
    'u': '#4a3424', 'U': '#33231a', 'k': '#140808', 'r': '#3c1a19', 'R': '#5a2622',
    'e': '#ffcf6a', 'E': '#fff3c4', 'o': '#c9852c',
}


def V(a, b, t=1.0):
    return [a[i] + (b[i] - a[i]) * t for i in range(3)]


def add(a, d):
    return [a[0] + d[0], a[1] + d[1], a[2] + d[2]]


def zseg(name, bone, a, b, h, w, mat, **kw):
    """a から b へ伸びる角材。長さを Z に置き、X（前後の傾き）と Y（向き）だけで回す（mobkit.seg は Z に沿う向きで横に転がるため）。
    面: up/down = 背と腹（横 x 長さ）、east/west = 脇（長さ x 高さ）、north/south = 両端"""
    dx, dy, dz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
    ln = math.sqrt(dx * dx + dy * dy + dz * dz)
    rx = math.degrees(math.asin(max(-1, min(1, dy / ln))))
    ry = math.degrees(math.atan2(dx, dz))
    return Box(name, bone, [a[0] - w / 2, a[1] - h / 2, a[2]], [a[0] + w / 2, a[1] + h / 2, a[2] + ln], mat,
               rot=[rx, ry, 0], pivot=list(a), **kw)


def T(fn):
    return lambda x, y, w, h: fn(y, x, h, w)


def paint(box, face, fn, glow=''):
    """面の画素の大きさで絵を作る。fn(x, y, w, h) -> 字（'.' は下地のまま）"""
    w, h = dict(zip(FACES, face_wh(box, PPU)))[face]
    box.art[face] = ([''.join(fn(x, y, w, h) for x in range(w)) for y in range(h)], P, glow)
    return box


def plate_up(x, y, w, h):
    # 甲板の背: 左右の縁は明るい線、両端の 2 画素は明るい縁と暗い継ぎ目、真ん中の三分の一に焦げ茶の斑の帯
    if y in (0, h - 1):
        return 'W'
    if y in (1, h - 2):
        return 'w'
    if x < 2:
        return 'W'
    if x >= w - 2:
        return 'U'
    if w - 6 <= x < w - 4:
        return 'u'  # 後ろの縁の焦げ茶の帯
    if w // 2 - 2 <= x < w // 2 + 1 and (h // 4 - 1 <= y < h // 4 + 2 or h - h // 4 - 2 <= y < h - h // 4 + 1):
        return 'u'  # 左右の小さな斑
    return '.'


def plate_side(x, y, w, h):
    if y == 0:
        return 'W'
    if y == h - 1:
        return 'd'
    if x < 2:
        return 'W'
    if x >= w - 2:
        return 'U'
    return '.'


def saw(x, y, w, h):
    # 脇の鋸の縁板（厚さ 0、上下の面）: 横の端だけに 6 画素ごとの三角の歯
    d = min(y, h - 1 - y)
    t = x % 6
    tooth = 3 - abs(t - 3)  # 0..3
    if d < 4 and d >= 4 - tooth:
        return 'w' if d > 1 else 'W'
    if 4 <= d < 6:
        return 'b'
    return '.'


def flesh_side(x, y, w, h):
    if x % 6 in (0, 1):
        return 'k'
    return 'R' if y < 2 else '.'


def segment(i, bone, a, b, wide, high, back=1.6, keel=True):
    """1 節: 暗い肉の芯・骨の甲板（後ろへ重ねる）・背の稜・脇の鋸の縁板"""
    lift = [0, 2.2, 0]
    a2, b2 = add(a, lift), add(b, lift)
    d = [b2[k] - a2[k] for k in range(3)]
    ln = math.sqrt(sum(v * v for v in d))
    u = [v / ln for v in d]
    a_back = [a2[k] - u[k] * back for k in range(3)]
    b_over = [b2[k] + u[k] * 0.6 for k in range(3)]
    out = []
    core = zseg(f'core{i}', bone, a_back, b_over, high, wide - 3, 'fl')
    paint(core, 'east', flesh_side)
    paint(core, 'west', flesh_side)
    paint(core, 'north', lambda x, y, w, h: 'k')
    paint(core, 'south', lambda x, y, w, h: 'k')
    out.append(core)
    up = [0, high / 2 + 0.6, 0]
    plate = zseg(f'plate{i}', bone, add([a_back[k] - u[k] * 2.4 for k in range(3)], [0, high / 2 - 1.0, 0]), add(b2, [0, high / 2 - 0.6, 0]), 4.2, wide + 1.2, 'bn')
    paint(plate, 'up', T(plate_up))
    paint(plate, 'east', plate_side)
    paint(plate, 'west', plate_side)
    out.append(plate)
    if keel:
        kl = zseg(f'keel{i}', bone, add(V(a_back, b2, 0.15), [0, high / 2 + 2.4, 0]), add(V(a_back, b2, 0.8), [0, high / 2 + 2.4, 0]), 1.6, 2.4, 'bn')
        paint(kl, 'up', lambda x, y, w, h: 'W' if x in (0, w - 1) else '.')
        out.append(kl)
    sw = zseg(f'saw{i}', bone, add(V(a_back, b2, 0.1), [0, high / 2 - 1.4, 0]), add(V(a_back, b2, 0.9), [0, high / 2 - 1.4, 0]), 0, wide + 5.0, 'cl', rim=False)
    paint(sw, 'up', T(saw))
    paint(sw, 'down', T(saw))
    out.append(sw)
    return out


def leg(name, bone, side, knee, tip, thick=2.6, hook=None):
    """脚 1 本: 付け根を胴に沈め、腿（暗い骨）→ 脛（骨）→ 明るい爪。knee/tip は支点からのずれ（x は外向き）"""
    p = PIV[bone]
    s = side
    root = [p[0] - s * 2.0, p[1] + 0.8, p[2]]
    k = [p[0] + s * knee[0], p[1] + knee[1], p[2] + knee[2]]
    t = [p[0] + s * tip[0], tip[1], p[2] + tip[2]]
    out = [seg(f'{name}_a', bone, root, V(root, k, 1.08), thick, thick * 0.9, 'bd'),
           seg(f'{name}_b', bone, k, V(k, t, 0.72), thick * 0.75, thick * 0.7, 'bn')]
    c0 = V(k, t, 0.68)
    tail = hook or t
    claw = seg(f'{name}_c', bone, c0, tail, thick * 0.5, thick * 0.5, 'bn')
    paint(claw, 'north', lambda x, y, w, h: 'W')
    paint(claw, 'south', lambda x, y, w, h: 'W')
    paint(claw, 'up', lambda x, y, w, h: 'W')
    out.append(claw)
    # 膝の暗い節（腿の先を少し覆う。玉ではなく短い帯）
    out.append(seg(f'{name}_k', bone, V(root, k, 0.86), V(root, k, 1.0), thick + 0.5, thick * 0.9 + 0.5, 'fl'))
    return out


def body():
    b = []
    front = ['body', 'f5', 'f4', 'f3', 'f2', 'f1', 'f0']
    # 胴の幅と高さ: 頭の後ろの首の節は少し細く、真ん中が一番太い
    dims = {'body': (19, 10.5), 'f5': (19.5, 10.5), 'f4': (19, 10.2), 'f3': (18.5, 10), 'f2': (17.5, 9.6), 'f1': (16.5, 9.2)}
    b_start = PIV['r7']
    chain = [b_start] + [PIV[n] for n in front[1:]]
    for i, n in enumerate(front[:-1]):
        a = chain[i] if n != 'body' else PIV['r7']
        nxt = PIV[front[i + 1]]
        w, h = dims[n]
        b += segment(n, n, a if n == 'body' else PIV[n], nxt, w, h)
    rear = ['r7', 'r8', 'r9', 'r10', 'r11', 'r12', 'r13']
    for i, n in enumerate(rear):
        a = PIV[n]
        if i + 1 < len(rear):
            nx = PIV[rear[i + 1]]
        else:
            pr = PIV[rear[i - 1]]
            nx = [a[k] + (a[k] - pr[k]) * 0.95 for k in range(3)]
        w = 18.5 - i * 1.2
        h = 10.2 - i * 0.6
        # 後ろの鎖は支点から後ろへ（甲板の重なりは前の節の下へ潜る向き）
        b += segment(n, n, a, nx, w, h, back=1.2)
    return b


def tail_end():
    a, pr = PIV['r13'], PIV['r12']
    d = [a[k] - pr[k] for k in range(3)]
    ln = math.sqrt(sum(v * v for v in d))
    u = [v / ln for v in d]
    end = [a[k] + u[k] * 8.6 for k in range(3)]
    side = [u[2], 0, -u[0]]  # 横（右手側）
    out = []
    for nm, s in (('prong_l', 1), ('prong_r', -1)):
        base = [end[0] - side[0] * s * 3.0, end[1] + 3.0, end[2] - side[2] * s * 3.0]
        mid = [base[0] + u[0] * 6 - side[0] * s * 3.5, base[1] + 1.5, base[2] + u[2] * 6 - side[2] * s * 3.5]
        tip = [mid[0] + u[0] * 6 + side[0] * s * 2.5, mid[1] + 0.5, mid[2] + u[2] * 6 + side[2] * s * 2.5]
        out.append(zseg(f'{nm}_a', 'r13', [base[0] - u[0] * 2, base[1], base[2] - u[2] * 2], mid, 3.0, 2.8, 'bn'))
        c = zseg(f'{nm}_b', 'r13', V(base, mid, 0.9), tip, 2.0, 1.8, 'bn')
        paint(c, 'east', lambda x, y, w, h: 'W' if y == 0 or x < 3 or x >= w - 3 else '.')
        paint(c, 'west', lambda x, y, w, h: 'W' if y == 0 or x < 3 or x >= w - 3 else '.')
        out.append(c)
    return out


def legs():
    out = []
    # 前の高い節ほど長く。leg3 は宙で前へ鉤を向ける（掴む脚）、leg4 から地面へ。後ろほど足先を後ろへ流す。
    spec = {
        3: ((7.5, 3.5, -2.5), (12.5, 9.0, -9.0), 3.0),
        4: ((8.0, 3.0, -2.0), (14.0, 0.3, -6.5), 3.0),
        5: ((8.5, 4.0, -1.0), (14.5, 0.3, -3.5), 2.9),
        6: ((8.5, 4.5, 0.0), (14.5, 0.3, -1.5), 2.8),
        7: ((8.5, 4.8, 0.5), (14.0, 0.3, 0.5), 2.8),
        8: ((8.5, 4.4, 1.0), (14.5, 0.3, 2.0), 2.7),
        9: ((8.0, 4.8, 1.0), (13.5, 0.3, 3.0), 2.6),
        10: ((8.0, 4.2, 1.5), (13.0, 0.3, 4.5), 2.5),
        11: ((7.5, 4.6, 1.5), (12.0, 0.3, 5.5), 2.4),
        12: ((7.0, 4.0, 2.0), (11.0, 0.3, 6.0), 2.3),
        13: ((6.5, 4.2, 2.0), (10.0, 0.3, 7.0), 2.2),
    }
    for i, (knee, tip, th) in spec.items():
        for sfx, s in (('l', 1), ('r', -1)):
            # 左右で膝の高さを少しずらす（櫛にしない）
            j = (i + (s > 0)) % 3
            kk = (knee[0] + (0.8, -0.6, 0.0)[j], knee[1] + (1.4, -0.8, 0.3)[j], knee[2] + (0.0, 1.0, -0.8)[j])
            tp = (tip[0] + (0.0, 1.2, -0.8)[j], tip[1], tip[2] + (-1.6, 1.4, 0.0)[j]) if i != 3 else tip
            hook = None
            if i == 3:
                p = PIV[f'leg3{sfx}']
                hook = [p[0] + s * 9.0, 12.0, p[2] - 13.0]
            out += leg(f'leg{i}{sfx}', f'leg{i}{sfx}', s, kk, tp, th, hook)
    return out


def head():
    p0 = PIV['f0']
    out = []
    # 兜: 大きな骨の頭（前の縁は明るく、上に焦げ茶の斑）
    helm = Box('helm', 'f0', [-10.2, 28.4, -44.6], [10.2, 44.6, -31.0], 'bn', rot=[-6, 0, 0], pivot=p0)
    paint(helm, 'up', lambda x, y, w, h: 'W' if x in (0, w - 1) or y < 2 else ('u' if (w // 2 - 6 <= x < w // 2 - 3 or w // 2 + 3 <= x < w // 2 + 6) and h // 3 <= y < 2 * h // 3 else '.'))
    paint(helm, 'east', lambda x, y, w, h: 'W' if y == 0 else ('u' if 8 <= y < 11 and 6 <= x < w - 6 else '.'))
    paint(helm, 'west', lambda x, y, w, h: 'W' if y == 0 else ('u' if 8 <= y < 11 and 6 <= x < w - 6 else '.'))
    out.append(helm)
    # 冠: 後ろへ反る厚い骨の板 2 枚（大きく大胆に）
    out.append(zseg('crown_a', 'f0', [0, 41.5, -40.0], [0, 50.0, -29.0], 2.4, 13.0, 'bn'))
    cr = zseg('crown_b', 'f0', [0, 49.0, -30.5], [0, 52.0, -22.0], 2.0, 9.0, 'bn')
    paint(cr, 'up', lambda x, y, w, h: 'W' if x in (0, w - 1) else '.')
    out.append(cr)
    # 頬当て（左右）
    for nm, s in (('cheek_l', 1), ('cheek_r', -1)):
        out.append(zseg(nm, 'f0', [s * 9.8, 33.0, -42.5], [s * 12.0, 30.0, -33.0], 7.0, 2.6, 'bn'))
    # 口の中（前の面）: 暗い赤の筒・歯の輪・喉の奥の一つ目（光る）
    mouth = Box('mouth', 'f0', [-5.0, 31.0, -45.2], [5.0, 41.0, -44.0], 'mo')
    EYE = ['..eEe..', '.eEEEe.', 'eEEkEEe', '.eEEEe.', '..eEe..']

    def mouth_n(x, y, w, h):
        if x < 2 or x >= w - 2 or y < 2 or y >= h - 2:
            return 'W' if (x + y) % 3 else 'w'
        cx, cy = x - (w // 2 - 3), y - (h // 2 - 2)
        if 0 <= cx < 7 and 0 <= cy < 5 and EYE[cy][cx] != '.':
            return EYE[cy][cx]
        return '.'
    paint(mouth, 'north', mouth_n, glow='eE')
    out.append(mouth)
    # 四枚の花弁（閉じると前へ尖る円錐）。内側の面に歯
    teeth = lambda x, y, w, h: ('W' if x % 3 != 2 else 'k') if y < 3 else ('r' if y < h - 1 else 'k')
    pet = [
        ('lip_u', [-3.4, 36.0, -50.6], [3.4, 41.6, -44.0], [-2.0, 36.0, -55.0], [2.0, 39.0, -50.4], 'down'),
        ('lip_d', [-3.4, 30.4, -50.6], [3.4, 36.0, -44.0], [-2.0, 33.0, -55.0], [2.0, 36.0, -50.4], 'up'),
        ('lip_l', [3.0, 32.2, -50.0], [7.8, 39.8, -44.0], [1.8, 34.0, -54.0], [4.8, 38.0, -49.8], 'west'),
        ('lip_r', [-7.8, 32.2, -50.0], [-3.0, 39.8, -44.0], [-4.8, 34.0, -54.0], [-1.8, 38.0, -49.8], 'east'),
    ]
    for nm, f, t, f2, t2, inner in pet:
        a = Box(nm + '_base', nm, f, t, 'bn')
        paint(a, inner, teeth)
        paint(a, 'north', lambda x, y, w, h: 'W' if x in (0, w - 1) or y in (0, h - 1) else '.')
        out.append(a)
        tp = Box(nm + '_tip', nm, f2, t2, 'bn')
        paint(tp, 'north', lambda x, y, w, h: 'W')
        out.append(tp)
    # 鶴嘴の大顎: 左は大きく、右は欠けて短い（左右非対称）
    jl, jr = PIV['jaw_l'], PIV['jaw_r']
    out.append(zseg('jawl_a', 'jaw_l', [jl[0] - 1.5, jl[1], jl[2] + 1.5], [12.5, 30.0, -47.5], 3.6, 3.0, 'bd'))
    c = zseg('jawl_b', 'jaw_l', [12.0, 30.2, -46.5], [5.0, 26.5, -56.0], 2.8, 2.4, 'bn')
    paint(c, 'east', lambda x, y, w, h: 'W' if y < 2 or x < 4 or x >= w - 4 else '.')
    paint(c, 'west', lambda x, y, w, h: 'W' if y < 2 or x < 4 or x >= w - 4 else '.')
    out.append(c)
    out.append(zseg('jawr_a', 'jaw_r', [jr[0] + 1.5, jr[1], jr[2] + 1.5], [-11.0, 30.5, -46.0], 3.0, 2.6, 'bd'))
    c = zseg('jawr_b', 'jaw_r', [-10.6, 30.6, -45.2], [-7.2, 28.6, -50.2], 2.4, 2.2, 'bn')
    paint(c, 'east', lambda x, y, w, h: 'W' if y < 2 else ('U' if x < 2 else '.'))
    paint(c, 'west', lambda x, y, w, h: 'W' if y < 2 else ('U' if x < 2 else '.'))
    out.append(c)
    return out


def ribs():
    """首の三節から前へ反る肋骨（頭を囲む）。右の f1 の一本は折れている"""
    out = []
    spec = [
        ('f3', [10.0, 22.5, -19.0], [16.0, 26.0, -26.0], [14.0, 31.0, -37.0], 2.4),
        ('f2', [9.5, 28.5, -24.5], [15.5, 33.5, -31.0], [12.5, 40.0, -41.0], 2.6),
        ('f1', [8.5, 34.5, -29.5], [13.5, 41.0, -34.0], [9.0, 47.5, -41.0], 2.8),
    ]
    for bone, a, m, t, th in spec:
        for sfx, s in (('l', 1), ('r', -1)):
            A = [s * a[0], a[1], a[2]]
            M = [s * m[0], m[1], m[2]]
            T = [s * t[0], t[1], t[2]]
            out.append(zseg(f'rib_{bone}{sfx}_a', bone, A, V(A, M, 1.1), th, th, 'bn'))
            if bone == 'f1' and s < 0:
                T = V(M, T, 0.35)  # 折れた肋骨
                tipm = 'bd'
            else:
                tipm = 'bn'
            r = zseg(f'rib_{bone}{sfx}_b', bone, M, T, th * 0.8, th * 0.8, tipm)
            paint(r, 'up', lambda x, y, w, h: 'W' if x == 0 or x == w - 1 else '.')
            out.append(r)
    return out


def model():
    b = body() + tail_end() + legs() + head() + ribs()
    for x in b:
        if x.name == 'corer13':  # 尾の端の面は骨の色でふさぐ
            paint(x, 'south', lambda x_, y, w, h: 'b' if 0 < x_ < w - 1 and 0 < y < h - 1 else 'W')
    return b


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    boxes = model()
    used = {x.bone for x in boxes}
    empty = [n for n in PIV if n not in used and n != 'root']
    print('空の骨:', empty)
    r = build(boxes, MATS, BONES, out / 'bone_centipede_F.geo.json', out / 'bone_centipede_F.png', PPU,
              'geometry.bone_centipede_lowpoly', glow_png=out / 'bone_centipede_glow.png')
    print(r)
