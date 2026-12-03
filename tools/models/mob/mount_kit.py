# -*- coding: utf-8 -*-
"""乗り物（mount_*）の箱の模型を作る共通の道具（12/03）。骨の位置は今の geo から読む（前は -Z、_fl は前の +X 側＝獣の左）。
  pv(path)                 : 骨の名前 → pivot
  legs(P, ...)             : 四本の脚（上の節 hip→knee、下の節 knee→地面、足）を geo の pivot から置く
  chain(P, names, ...)     : 尾などの節を pivot から pivot へつなぐ（最後に tip へ伸ばす）
  saddle(...)              : 背の鞍（座る所に合わせる）
使い方は各 mount_<id>_final.py を見る。1 単位 = 1 画素（骨の高さは今の geo のまま。座る高さ = MountLook の seat × 16）。
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror, build, seg  # noqa: E402,F401

ROOT = Path(__file__).resolve().parents[3]
GEO = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/mount_{id}_lowpoly.geo.json'


def pv(path):
    g = json.load(open(str(path), encoding='utf-8'))['minecraft:geometry'][0]
    return {b['name']: tuple(b['pivot']) for b in g['bones']}


def legs(P, t_up, t_lo, m_up, m_lo, m_foot, pre='', foot=(3.2, 1.6), toes=0, fz=0.0, which=('fl', 'fr', 'bl', 'br'), up_h=None):
    """四本の脚。foot=(足の幅と長さ, 足の高さ)。toes>0 なら前へ爪の指を出す。fz = 下の節の足先の前後ずれ"""
    out = []
    for s in which:
        hip, knee = P[f'{pre}leg_{s}'], P[f'{pre}leg_{s}_lo']
        out.append(seg(f'{pre}up_{s}', f'{pre}leg_{s}', hip, knee, t_up, t_up, m_up))
        out.append(Box(f'{pre}knee_{s}', f'{pre}leg_{s}_lo', [knee[0] - t_up * 0.55, knee[1] - t_up * 0.5, knee[2] - t_up * 0.55],
                       [knee[0] + t_up * 0.55, knee[1] + t_up * 0.5, knee[2] + t_up * 0.55], m_up))
        out.append(seg(f'{pre}lo_{s}', f'{pre}leg_{s}_lo', knee, (knee[0], foot[1] + 0.2, knee[2] + fz), t_lo, t_lo, m_lo))
        w = foot[0]
        out.append(Box(f'{pre}foot_{s}', f'{pre}leg_{s}_lo', [knee[0] - w / 2, 0.0, knee[2] + fz - w * 0.6], [knee[0] + w / 2, foot[1], knee[2] + fz + w * 0.5], m_foot))
        for i in range(toes):
            dx = (i - (toes - 1) / 2) * (w / max(toes, 1)) * 0.9
            out.append(seg(f'{pre}toe_{s}{i}', f'{pre}leg_{s}_lo', (knee[0] + dx, foot[1] * 0.6, knee[2] + fz - w * 0.4),
                           (knee[0] + dx * 1.3, foot[1] * 0.3, knee[2] + fz - w * 0.4 - 2.4), 0.9, 0.9, m_foot))
    return out


def chain(P, names, widths, mats, tip=None, pre=''):
    """尾などの節。names の pivot を順につなぎ、最後は tip（なければ最後の節と同じ向きに 6 伸ばす）"""
    pts = [P[n] for n in names]
    if tip is None:
        a, b = pts[-2], pts[-1]
        tip = (b[0] + (b[0] - a[0]) * 0.6, b[1] + (b[1] - a[1]) * 0.6, b[2] + (b[2] - a[2]) * 0.6)
    pts.append(tip)
    out = []
    for i in range(len(names)):
        w = widths[min(i, len(widths) - 1)]
        out.append(seg(f'{pre}{names[i]}_s', names[i], pts[i], pts[i + 1], w, w, mats[min(i, len(mats) - 1)]))
    return out


def saddle(bone, x, ytop, z0, z1, m_pad, m_trim, name='saddle'):
    return [Box(f'{name}_pad', bone, [-x, ytop - 1.4, z0], [x, ytop + 0.2, z1], m_pad),
            Box(f'{name}_trim', bone, [-x - 0.3, ytop - 0.2, z0 - 0.4], [x + 0.3, ytop + 0.6, z0 + 0.8], m_trim),
            Box(f'{name}_back', bone, [-x - 0.3, ytop - 0.2, z1 - 0.8], [x + 0.3, ytop + 1.6, z1 + 0.4], m_trim)]


def run(boxes_fn, mats, mid, out_dir):
    """<out_dir>/mount_<id>/mount_<id>_F.{geo.json,png}・_glow.png"""
    out = Path(out_dir)
    nm = f'mount_{mid}'
    d = out / nm
    d.mkdir(parents=True, exist_ok=True)
    geo = Path(str(GEO).format(id=mid))
    P = pv(geo)
    r = build(boxes_fn(P), mats, geo, d / f'{nm}_F.geo.json', d / f'{nm}_F.png', 1, f'geometry.{nm}_lowpoly', glow_png=d / f'{nm}_glow.png')
    print(nm, r)
