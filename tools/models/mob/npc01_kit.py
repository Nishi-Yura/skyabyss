# -*- coding: utf-8 -*-
"""組 npc01（荷運びロク・薬師・顔を隠した商人・封切り師）の設計ファイルが共に使う小さな道具（12/02、手順 1）。
プレイヤーと同じ比率の人の体（脚 12・胴 10・頭 8）を骨 legL/legR/body/armL/armR/foreL/foreR/head に置く。前は -Z、左は +X。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror  # noqa: E402
from ash_kit import rod_x  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
PPU = 2
SIDE = {'legL': 'legR', 'armL': 'armR', 'foreL': 'foreR', 'prop_l': 'prop_r'}


def bones(name):
    return ROOT / f'src/main/resources/assets/skyabyss/geo/entity/{name}_lowpoly.geo.json'


def ramp_of(rgb, lo=0.42, hi=1.32, n=8):
    """基の色から暗い〜明るい 8 段"""
    out = []
    for i in range(n):
        k = lo + (hi - lo) * i / (n - 1)
        out.append('#%02x%02x%02x' % tuple(max(0, min(255, int(c * k))) for c in rgb))
    return out


def mat(rgb, pat='plain', noise=0.4, lo=0.42, hi=1.32, **kw):
    d = {'ramp': ramp_of(rgb, lo, hi), 'pat': pat, 'noise': noise}
    d.update(kw)
    return d


def mir(b, name=None, bone=None):
    """左右の写し。mobkit.mirror は east/west の絵の前後を返さないので、ここで返す"""
    m = mirror(b, name or (b.name[:-2] + '_r' if b.name.endswith('_l') else b.name + '_m'), bone or SIDE.get(b.bone, b.bone))
    for f in ('east', 'west'):
        if f in m.art:
            lines, pal, gl = m.art[f]
            m.art[f] = ([ln[::-1] for ln in lines], pal, gl)
    return m


def pair(*boxes):
    """左（+X）の箱と、その右の写し"""
    out = []
    for b in boxes:
        out += [b, mir(b)]
    return out


def legs(pn, bt, boot_top=4.2, cuff=None):
    """脚とブーツ（左右）。cuff = ブーツの口の折り返しの素材"""
    b = [Box('leg_l', 'legL', [0, 3.6, -2.0], [3.9, 11.9, 2.0], pn),
         Box('boot_l', 'legL', [-0.2, 0, -2.5], [4.1, boot_top, 2.3], bt)]
    if cuff:
        b.append(Box('bcuff_l', 'legL', [-0.3, boot_top - 1.0, -2.6], [4.2, boot_top + 0.2, 2.4], cuff))
    out = []
    for x in b:
        out += [x, mir(x)]
    return out


def arm_up(tw, sleeve, w=3.2, top=21.7, bot=15.4, name='sleeve_l'):
    """上腕（左）。tw = 胴の半幅"""
    return Box(name, 'armL', [tw, bot, -w / 2], [tw + w, top, w / 2], sleeve)


def arm_down(tw, fore, w=3.0, hand='sk', cuff=None):
    """まっすぐ下ろした前腕と手（左）"""
    b = [Box('fore_l', 'foreL', [tw + 0.1, 12.0, -w / 2], [tw + 0.1 + w, 15.9, w / 2], fore),
         Box('hand_l', 'foreL', [tw + 0.2, 9.8, -w / 2 + 0.1], [tw + w, 12.1, w / 2 - 0.1], hand)]
    if cuff:
        b.append(Box('cuff_l', 'foreL', [tw - 0.05, 14.6, -w / 2 - 0.15], [tw + 0.25 + w, 16.2, w / 2 + 0.15], cuff))
    return b


def arm_hold_low(cx, fore, hand='sk', cuff=None, w=2.8):
    """左の前腕を前へ下ろして提げる構え（肘 (cx,16,-0.6) → 手首 (cx,13,-3.6)。受け口 prop_l は手の中）"""
    b = [rod_x('fore_l', 'foreL', (cx, 16.9, 0.3), (cx, 13.0, -3.6), w, w, fore),
         rod_x('hand_l', 'foreL', (cx, 13.4, -3.2), (cx, 11.4, -5.2), w - 0.4, w - 0.6, hand)]
    if cuff:
        b.append(rod_x('cuff_l', 'foreL', (cx, 14.6, -1.7), (cx, 13.2, -3.1), w + 0.4, w + 0.4, cuff))
    return b


def head(skin, face_art, pal, glow=''):
    h = Box('head', 'head', [-4, 21.6, -4], [4, 29.6, 4], skin)
    h.art['north'] = (face_art, pal, glow)
    return h
