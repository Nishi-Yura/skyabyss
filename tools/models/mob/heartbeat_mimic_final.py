# -*- coding: utf-8 -*-
"""鼓動もどき（heartbeat_mimic）のラフ（12/02、手順 1 の箱の設計、組 moon01）。
  python -I tools/models/mob/heartbeat_mimic_final.py <出力フォルダ>
深淵だけの敵（doc 36 の 4「膜の袋」）。溜まりの間の鼓動の音をまねる肉の塊で、動かず、近づくと口を開いて噛む。前は -Z、1 単位 = 2 画素。骨は今の geo のまま。
形: 地に根を張った偽の心臓。灰紫の膜の袋（暗い血管の筋）の上の左右に赤黒い心房のこぶ（骨 bulge_a は -X・bulge_b は +X）・上の後ろに太い血管の切り株（bulge_c）・
前に 4 枚の花弁が前へすぼまる弁の口（縁は骨の白の歯。骨 petal_t/b/l/r。petal_l は +X）・4 本の血管の根が節で折れて地へ刺さる。
色: 膜は灰紫 / こぶと口のまわりは赤黒い肉 / 根は暗い紫 / 歯は骨の白 / 光る所は口の奥の偽の心臓（core。淡い薔薇色。閉じた弁の隙から漏れ、まねる鼓動で脈打つ）だけ。
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror, build, seg  # noqa: E402
from ash_kit import draw, check, rod_x  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/heartbeat_mimic_lowpoly.geo.json'

MATS = {
    'mb': {'ramp': ['#2e2232', '#3c2d40', '#4b3950', '#5b465f', '#6c5470', '#7d6380', '#8f7391', '#a285a3'], 'noise': 0.4},
    'fl': {'ramp': ['#22080f', '#320c16', '#43111d', '#561724', '#6a1e2c', '#7e2634', '#922f3d', '#a63a47'], 'noise': 0.4},
    'rt': {'ramp': ['#120a12', '#1a0f1a', '#231523', '#2d1b2c', '#382236', '#432a40', '#4f334b', '#5b3c56'], 'noise': 0.4},
    'bn': {'ramp': ['#6e6458', '#887d6e', '#a19684', '#b8ae9a', '#ccc3ae', '#ddd5c1', '#ebe5d4', '#f6f2e6'], 'noise': 0.2},
    'gl': {'ramp': ['#d8405a', '#e85670', '#f26c84', '#f98498', '#fd9cac', '#ffb6c2', '#ffd0d8', '#ffe8ec'], 'noise': 0.2, 'glow': True},
    'cl': {'ramp': ['#000000'] * 8, 'pat': 'clear'},
}

P = {
    'v': '#231523', 'V': '#3c2d40', 'm': '#7d6380', 'M': '#a285a3',
    'f': '#561724', 'F': '#922f3d', 'k': '#120a12',
    'w': '#f6f2e6', 'W': '#ccc3ae',
}


def veins(seed):
    """膜の血管: 下から上へ枝分かれしながら上る暗い筋（面ごとに少しずらす）"""
    def fn(x, y, w, h):
        for i, x0 in enumerate((0.2, 0.55, 0.85)):
            yy = 1 - y / (h - 1)
            cx = (x0 + 0.08 * math.sin(yy * 5 + seed + i * 2)) * (w - 1)
            if abs(x - cx) < 0.7 and yy < 0.85 - 0.15 * i:
                return 'v'
            # 枝
            if yy > 0.35 and abs((x - cx) - (yy - 0.35) * (w * 0.5) * (1 if (i + seed) % 2 else -1)) < 0.7 and yy < 0.7:
                return 'V'
        return '.'
    return fn


def tip2(x, y, w, h, along):
    """花弁: 両端の 2 画素を骨の白（根の端は肉に沈むので見えない）、中は肉"""
    v = y if along == 'y' else x
    n = h if along == 'y' else w
    if v < 2 or v >= n - 2:
        return 'w' if (x + y) % 3 else 'W'
    return 'F' if (x + y) % 4 == 0 else '.'


def mimic():
    b = []
    B = 'body'
    sac = Box('sac', B, [-3.8, 3.2, -3.8], [3.8, 8.4, 3.8], 'mb')
    for k, f in enumerate(('east', 'west', 'south')):
        draw(sac, f, veins(k), P)
    # 下へ尖る心臓の形: Z で 45 度回した箱（下の角が地に近い）
    dia = Box('sac_point', B, [-3.3, 2.1, -3.4], [3.3, 8.7, 3.4], 'mb', rot=[0, 0, 45], pivot=[0, 5.4, 0])
    for k, f in enumerate(('north', 'south', 'east', 'west')):
        draw(dia, f, veins(k + 3), P)
    b += [
        sac, dia,
        Box('sac_deep', B, [-2.8, 2.6, -3.6], [2.8, 8.0, 4.6], 'mb'),
        # 口のまわりの肉の輪（弁の座）
        Box('mouth_rim', B, [-2.8, 2.6, -4.6], [2.8, 7.8, -3.6], 'fl'),
        Box('rim_x', B, [-3.4, 3.4, -4.3], [3.4, 7.0, -3.6], 'fl'),
    ]
    # 根: 4 本（fl = +X 前・fr = -X 前・bl = +X 後ろ・br = -X 後ろ）、節で折れて地へ
    roots = {'root_fl': (1, -1), 'root_fr': (-1, -1), 'root_bl': (1, 1), 'root_br': (-1, 1)}
    for bone, (sx, sz) in roots.items():
        a = (sx * 2.2, 2.8, sz * 1.9)
        k = (sx * 4.6, 3.6, sz * 3.2)
        e = (sx * 6.0, 0.0, sz * 4.4)
        b.append(seg(bone + '_up', bone, a, k, 1.4, 1.4, 'rt'))
        b.append(seg(bone + '_lo', bone, k, e, 1.0, 1.0, 'rt'))
        b.append(seg(bone + '_tip', bone, e, (sx * 6.3, -0.8, sz * 4.8), 0.6, 0.6, 'bn'))
    # 口の輪の歯（内へ向く白い三角の輪。真ん中は空き）
    def ring(x, y, w, h):
        e = min(x, y, w - 1 - x, h - 1 - y)
        if e >= 3:
            return '.'
        along = x if min(y, h - 1 - y) <= min(x, w - 1 - x) else y
        k = along % 5
        if abs(k - 2) <= (2.6 - e) * 0.75:
            return 'W' if e == 0 else 'w'
        return '.'
    teeth = Box('teeth_ring', B, [-2.8, 2.6, -4.7], [2.8, 7.8, -4.7], 'cl', rim=False)
    draw(teeth, 'north', ring, P)
    draw(teeth, 'south', ring, P)
    b.append(teeth)
    # 心房のこぶ（bulge_a = -X）と、上の後ろの血管の切り株（bulge_c）
    lobe = Box('lobe_a', 'bulge_a', [-5.4, 4.8, -2.6], [-0.6, 9.2, 2.4], 'fl')
    lobe2 = Box('lobe_a2', 'bulge_a', [-5.9, 5.4, -2.0], [-0.4, 8.6, 1.8], 'fl')
    lobe3 = Box('lobe_a3', 'bulge_a', [-4.8, 4.4, -2.0], [-1.2, 9.8, 1.8], 'fl')
    for x in (lobe, lobe2, lobe3):
        draw(x, 'north', lambda xx, yy, w, h: 'F' if (yy == 1 and 1 < xx < w - 2) else '.', P)
    b += [lobe, lobe2, lobe3, mirror(lobe, 'lobe_b', 'bulge_b'), mirror(lobe2, 'lobe_b2', 'bulge_b'), mirror(lobe3, 'lobe_b3', 'bulge_b')]
    C = 'bulge_c'
    hole = lambda x, y, w, h: 'k' if 0 < x < w - 1 and 0 < y < h - 1 else 'F'
    trunk = Box('aorta', C, [-1.6, 8.4, -0.6], [1.6, 12.2, 2.6], 'fl')
    draw(trunk, 'up', hole, P)
    v1 = seg('vessel_l', C, (-0.8, 11.0, 1.4), (-2.8, 13.0, 2.8), 1.2, 1.2, 'fl')
    v2 = seg('vessel_back', C, (0.6, 11.2, 2.2), (1.2, 13.6, 4.2), 1.0, 1.0, 'fl')
    b += [trunk, v1, v2]
    # 偽の心臓（core。支点を真ん中に。1.5 倍まで膨らむ）
    core = Box('core', 'core', [-1.0, 4.2, -5.0], [1.0, 6.2, -4.2], 'gl')
    b.append(core)
    # 弁の花弁: 外の蝶番から前の真ん中へすぼまる。t/b は X だけで回す角材、l/r は Y だけ（seg で Y の差 0）
    pt = rod_x('petal_top', 'petal_t', (0, 7.0, -4.0), (0, 5.6, -8.0), 2.6, 0.7, 'fl')
    pb = rod_x('petal_bot', 'petal_b', (0, 3.4, -4.0), (0, 4.8, -8.0), 2.6, 0.7, 'fl')
    for x in (pt, pb):
        for f in ('north', 'south', 'east', 'west'):
            draw(x, f, lambda xx, yy, w, h: tip2(xx, yy, w, h, 'y'), P)
    pl = seg('petal_left', 'petal_l', (1.8, 5.2, -4.0), (0.4, 5.2, -8.0), 2.6, 0.7, 'fl')
    pr = seg('petal_right', 'petal_r', (-1.8, 5.2, -4.0), (-0.4, 5.2, -8.0), 2.6, 0.7, 'fl')
    for x in (pl, pr):
        for f in ('north', 'south', 'up', 'down'):
            draw(x, f, lambda xx, yy, w, h: tip2(xx, yy, w, h, 'x'), P)
    b += [pt, pb, pl, pr]
    return b


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    bx = mimic()
    check(bx, MATS)
    r = build(bx, MATS, BONES, out / 'heartbeat_mimic_F.geo.json', out / 'heartbeat_mimic_F.png', 2,
              'geometry.heartbeat_mimic_lowpoly', glow_png=out / 'heartbeat_mimic_glow.png')
    print(r)
