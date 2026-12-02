# -*- coding: utf-8 -*-
"""影の竹馬（shade_strider）の箱の模型のラフ（12/02、手順 1 の組 other04）。
  python -I tools/models/mob/shade_strider_final.py <出力フォルダ>
六章 月の面の敵（doc 46 の 4.5）。引きでは高い所から踏みつけ、満ちでは脚を畳んで影の石の像になる。前は -Z。骨は今の geo のまま。
形: 小さな影の胴を、膝が胴より高く跳ね上がる四本のとても長い黒硝子の脚が持ち上げる（蜘蛛の竹馬）。胴の前に下を向く大きな三日月の銀の仮面、
胴の下から裂けた影の布が垂れる。脛は膝から外へ開いて細る針の脚、膝に銀の輪。
色: 胴と布は紫がかった影の黒 / 脚は青い艶の黒硝子（縁が明るい）/ 仮面と膝の輪は月の銀（差し色）/
光る所は仮面の真ん中の星の一筋（淡い金）だけ。背の真ん中にも小さな銀の三日月を描く（表裏）。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror, build, seg, dbl  # noqa: E402
from ash_kit import check, ramp  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/shade_strider_lowpoly.geo.json'

MATS = {
    'sh': {'ramp': ramp('#0d0a14', '#4a3d63'), 'pat': 'plain', 'noise': 0.4},
    'sh2': {'ramp': ramp('#08060d', '#2e2540'), 'pat': 'plain', 'noise': 0.3},
    'gl': {'ramp': ramp('#04050a', '#36406a'), 'pat': 'crystal', 'noise': 0.2},
    'sv': {'ramp': ramp('#4a4e5e', '#eef1f8'), 'pat': 'metal', 'noise': 0.3},
    'st': {'ramp': ramp('#b8902c', '#fff6c8'), 'pat': 'plain', 'noise': 0.1, 'glow': True},
    'cl': {'ramp': ['#000000'] * 8, 'pat': 'clear'},
}

P = {
    'k': '#06050a', 'd': '#191426', 'm': '#2b2340', 'v': '#3d3158', 'V': '#5a4a80',
    's': '#c9cedb', 'S': '#f2f4fa', 'g': '#8a8fa0',
    'y': '#ffe9a0', 'Y': '#fffbe6',
}

# 布の裂けた帯（透ける板、1 字 = 1 単位を倍にする）: 上は続き、下ほど裂けて細る
CLOTH = [
    'mmmmmmmmmmmm',
    'mvmmmvmmmvmm',
    'mmdmmmmdmmmm',
    'mmmmvmmmmmvm',
    'mdmmmmdmmmmm',
    'mmm.mmmm.mmm',
    'mvm.mmvm.mmv',
    'mm..dmm..dmm',
    'mm..mm...mm.',
    '.m..mm...m..',
    '.d...m...d..',
    '.....d......',
]
CLOTH_S = [
    'mmmmmmmmmmmm',
    'mmvmmmmvmmmm',
    'mdmmmmdmmmmm',
    'mmmm.mmmmvmm',
    'mvmm.mmdmmmm',
    'mm...mmmm.mm',
    'dm...vmm..mm',
    '.m...mm...md',
    '.d...md....m',
    '.....m.....d',
    '.....d......',
    '............',
]

# 背の銀の三日月（下を向く）
BACK_MOON = [
    '..........',
    '...SSSS...',
    '..Ss..sS..',
    '.Ss....sS.',
    '.s......s.',
    '..........',
]


def body():
    b = [
        # 胴: 少し横長の影の塊（上が広く下がすぼむ）
        Box('torso', 'body', [-5.6, 37.0, -5.4], [5.6, 45.0, 5.6], 'sh'),
        Box('torso_top', 'body', [-4.4, 45.0, -4.2], [4.4, 46.6, 4.4], 'sh'),
        Box('torso_low', 'body', [-4.0, 34.8, -3.8], [4.0, 37.2, 4.0], 'sh2'),
        # 脚の付け根の盛り上がり（四隅）
    ]
    for nm, (x, z) in (('hip_fl', (-4.6, -4.4)), ('hip_fr', (4.6, -4.4)), ('hip_bl', (-4.6, 4.4)), ('hip_br', (4.6, 4.4))):
        b.append(Box(nm, 'body', [x - 2.0, 39.0, z - 2.0], [x + 2.0, 43.0, z + 2.0], 'sh2'))
    # 背の銀の三日月（南の面に描く）
    b[0].art['south'] = (dbl([
        '...........',
        '...........',
        '...SSSSS...',
        '..Ss...sS..',
        '.Ss.....sS.',
        '.s.......s.',
        '...........',
        '...........',
    ]), P, '')
    return b


def mask():
    """下を向く大きな三日月の仮面（∩ の形）。真ん中に星の一筋"""
    import math
    from ash_kit import rod_z
    z0, z1 = -11.6, -9.6
    cx, cy, r = 0.0, 33.6, 7.4
    b = [
        # 仮面の裏の影の顔（弧の内側を埋め、胴へ沈める）
        Box('face', 'head', [-5.4, 29.0, -10.0], [5.4, 40.6, -4.6], 'sh2'),
    ]
    # 弧: 左下の先 → 頂 → 右下の先。頂ほど厚く、先ほど細い（三日月）
    angs = [210 - i * 30 for i in range(9)]  # 210 .. -30
    for i in range(8):
        a0, a1 = math.radians(angs[i]), math.radians(angs[i + 1])
        am = (a0 + a1) / 2
        t = 1.0 + 2.6 * max(0.0, math.sin(am)) ** 1.5
        rr = r + t / 2 - 0.6
        p0 = [cx + rr * math.cos(a0), cy + rr * math.sin(a0), 0]
        p1 = [cx + rr * math.cos(a1), cy + rr * math.sin(a1), 0]
        # 端を少し伸ばして継ぎ目を重ねる
        dx, dy = p1[0] - p0[0], p1[1] - p0[1]
        ln = math.hypot(dx, dy)
        e = 0.45 / ln
        p0 = [p0[0] - dx * e, p0[1] - dy * e, z0 + 1.0]
        p1 = [p1[0] + dx * e, p1[1] + dy * e, z0 + 1.0]
        b.append(rod_z(f'arc{i}', 'head', p0, p1, z1 - z0, t, 'sv'))
    b += [
        # 星の一筋: 頂から下へ（光る）と、頂の星
        Box('star_v', 'head', [-0.5, 30.0, z0 - 0.2], [0.5, 41.0, z0 + 0.4], 'st', rim=False),
        Box('star_h', 'head', [-1.8, 37.6, z0 - 0.4], [1.8, 38.6, z0 + 0.2], 'st', rim=False),
        Box('star_c', 'head', [-1.0, 37.0, z0 - 0.6], [1.0, 39.2, z0], 'st', rim=False),
    ]
    return b


def cloth():
    """胴の下から垂れる裂けた影の布（四方。厚さ 0 の透ける板）と、付け根の帯"""
    y0, y1 = 19.0, 36.0
    b = [Box('skirt', 'cloth', [-4.6, 33.6, -4.4], [4.6, 36.0, 4.6], 'sh2')]
    for nm, frm, to, faces, art in (
            ('cl_f', [-4.6, y0, -4.6], [4.6, y1, -4.6], ('north', 'south'), CLOTH),
            ('cl_b', [-4.6, y0 + 2, 4.8], [4.6, y1, 4.8], ('north', 'south'), CLOTH_S),
            ('cl_l', [-4.8, y0 + 1, -4.4], [-4.8, y1, 4.6], ('east', 'west'), CLOTH_S),
            ('cl_r', [4.8, y0 + 1, -4.4], [4.8, y1, 4.6], ('east', 'west'), CLOTH)):
        b.append(Box(nm, 'cloth', frm, to, 'cl', rim=False, art={f: (art, P, '') for f in faces}))
    return b


def leg(tag, sx, sz):
    """sx, sz: 左右・前後の符号（-1 / +1）。腿は付け根から膝（脛の支点）へ跳ね上がり、脛は膝から外へ開いて地面の針へ"""
    hip = [sx * 4.6, 40.5, sz * 4.4]
    knee = [sx * 11.5, 49.5, sz * 9.5]
    mid = [sx * 13.6, 24.0, sz * 11.4]
    foot = [sx * 15.2, 2.2, sz * 12.8]
    lb, sb = f'leg_{tag}', f'shin_{tag}'
    b = [
        seg(f'{tag}_thigh', lb, hip, [knee[0] - sx * 0.6, knee[1] - 0.4, knee[2] - sz * 0.5], 3.0, 3.0, 'gl'),
        # 膝: 銀の輪と黒硝子の節
        Box(f'{tag}_knee', sb, [knee[0] - 1.9, knee[1] - 1.9, knee[2] - 1.9], [knee[0] + 1.9, knee[1] + 1.9, knee[2] + 1.9], 'gl'),
        Box(f'{tag}_ring', sb, [knee[0] - 2.2, knee[1] - 3.4, knee[2] - 2.2], [knee[0] + 2.2, knee[1] - 2.0, knee[2] + 2.2], 'sv'),
        seg(f'{tag}_shin_a', sb, [knee[0], knee[1] - 2.0, knee[2]], mid, 2.4, 2.4, 'gl'),
        seg(f'{tag}_shin_b', sb, [mid[0] - sx * 0.1, mid[1] + 0.8, mid[2] - sz * 0.1], foot, 1.6, 1.6, 'gl'),
        # 脛の途中の銀の細い輪（遠目で長さを刻む）
        Box(f'{tag}_ring2', sb, [mid[0] - 1.6, mid[1] - 0.2, mid[2] - 1.6], [mid[0] + 1.6, mid[1] + 1.0, mid[2] + 1.6], 'sv'),
        # 足先の針
        Box(f'{tag}_tip', sb, [foot[0] - 0.6, 0.0, foot[2] - 0.6], [foot[0] + 0.6, 3.0, foot[2] + 0.6], 'sv'),
    ]
    return b


def model():
    b = body() + mask() + cloth()
    for tag, sx, sz in (('fl', -1, -1), ('fr', 1, -1), ('bl', -1, 1), ('br', 1, 1)):
        b += leg(tag, sx, sz)
    return b


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    m = model()
    check(m, MATS)
    r = build(m, MATS, BONES, out / 'shade_strider_F.geo.json', out / 'shade_strider_F.png', 2,
              'geometry.shade_strider_lowpoly', glow_png=out / 'shade_strider_glow.png')
    print(r)
