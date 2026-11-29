# -*- coding: utf-8 -*-
"""防具の兜を首の軸 (0,48,0) のまわりに左右へ回したとき、胴・腕の箱へ入る兜の箱を出す。
止まった姿 (0 度) ではぶつからないのに、回すとぶつかる箱だけを挙げる (0 度で重なる箱は隠れているので外す)。
  python -X utf8 -I tools/gen/pixel/armor_turn_check.py <正本または塗った.bbmodel> [最大の角度=50]
"""
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'models/x32/look5'))
from armor_pass import top_groups  # noqa: E402


def rot(p, r, o):
    x, y, z = (p[i] - o[i] for i in range(3))
    ax, ay, az = (math.radians(a) for a in r)
    y, z = y * math.cos(ax) - z * math.sin(ax), y * math.sin(ax) + z * math.cos(ax)
    x, z = x * math.cos(ay) + z * math.sin(ay), -x * math.sin(ay) + z * math.cos(ay)
    x, y = x * math.cos(az) - y * math.sin(az), x * math.sin(az) + y * math.cos(az)
    return (x + o[0], y + o[1], z + o[2])


def unrot(p, r, o):
    x, y, z = (p[i] - o[i] for i in range(3))
    ax, ay, az = (math.radians(-a) for a in r)
    x, y = x * math.cos(az) - y * math.sin(az), x * math.sin(az) + y * math.cos(az)
    x, z = x * math.cos(ay) + z * math.sin(ay), -x * math.sin(ay) + z * math.cos(ay)
    y, z = y * math.cos(ax) - z * math.sin(ax), y * math.sin(ax) + z * math.cos(ax)
    return (x + o[0], y + o[1], z + o[2])


def inside(p, e, pad=0.15):
    q = unrot(p, e.get('rotation') or [0, 0, 0], e.get('origin') or [0, 0, 0])
    return all(e['from'][i] + pad < q[i] < e['to'][i] - pad for i in range(3))


def surface_points(e, step=1.0):
    f, t = e['from'], e['to']
    pts = []
    n = [max(1, int((t[i] - f[i]) / step)) for i in range(3)]
    for i in range(n[0] + 1):
        for j in range(n[1] + 1):
            for k in range(n[2] + 1):
                if i in (0, n[0]) or j in (0, n[1]) or k in (0, n[2]):
                    p = [f[0] + (t[0] - f[0]) * i / n[0], f[1] + (t[1] - f[1]) * j / n[1], f[2] + (t[2] - f[2]) * k / n[2]]
                    pts.append(rot(p, e.get('rotation') or [0, 0, 0], e.get('origin') or [0, 0, 0]))
    return pts


d = json.loads(Path(sys.argv[1]).read_text(encoding='utf-8'))
maxa = float(sys.argv[2]) if len(sys.argv) > 2 else 50
tg = top_groups(d)
head = [e for e in d['elements'] if tg.get(e['uuid']) == 'armorHead']
other = [e for e in d['elements'] if tg.get(e['uuid']) in ('armorBody', 'armorRightArm', 'armorLeftArm')]
bad = []
for h in head:
    pts = surface_points(h)
    hit0 = {o['name'] for o in other if any(inside(p, o) for p in pts)}
    first = {}
    for a in [s * k for k in range(10, int(maxa) + 1, 10) for s in (1, -1)]:
        rp = [rot(p, [0, a, 0], [0, 48, 0]) for p in pts]
        for o in other:
            if o['name'] in hit0 or o['name'] in first:
                continue
            if any(inside(p, o) for p in rp):
                first[o['name']] = a
    if first:
        bad.append((h['name'], first))
for n, f in bad:
    print(n, '->', ', '.join(f'{k}@{v}' for k, v in sorted(f.items(), key=lambda kv: abs(kv[1]))))
print(f'{len(bad)} 箱が回すとぶつかる (兜 {len(head)} 箱、±{maxa:.0f} 度)')
