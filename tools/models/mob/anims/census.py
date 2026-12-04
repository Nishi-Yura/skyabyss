# -*- coding: utf-8 -*-
# 敵のアニメの集計（12/05）: 被弾・倒れのキー数、動かない骨、気づき・仕草の有無。python -I tools/models/mob/anims/census.py（リポジトリ直下で）
import json, os, sys, re
sys.path.insert(0, 'tools/models/mob'); sys.path.insert(0, '.')
A = 'src/main/resources/assets/skyabyss'
import lordmesh
names = sorted(lordmesh.SHORT)

def keys(ch):
    n = 0
    for bone in ch.get('bones', {}).values():
        for k in ('rotation', 'position', 'scale'):
            v = bone.get(k)
            if isinstance(v, dict):
                n = max(n, len(v))
            elif v is not None:
                n = max(n, 1 if not isinstance(v, str) and not any(isinstance(x, str) for x in (v if isinstance(v, list) else [])) else 9)
    return n, len(ch.get('bones', {}))

def bones_of(n):
    p = f'{A}/lowpoly/{n}.json'
    if not os.path.exists(p):
        return None
    m = json.load(open(p, encoding='utf-8'))
    return {k for k, b in m['bones'].items() if b.get('triangles')}

thin_h, thin_d, no_h, no_d, nf, static = [], [], [], [], [], []
for n in names:
    p = f'{A}/animations/entity/{n}.animation.json'
    if not os.path.exists(p):
        continue
    an = json.load(open(p, encoding='utf-8'))['animations']
    get = lambda s: an.get(f'animation.{n}.{s}')
    h, d = get('hurt'), get('death')
    if h is None: no_h.append(n)
    elif keys(h)[0] <= 3 or keys(h)[1] <= 2: thin_h.append(n)
    if d is None: no_d.append(n)
    elif keys(d)[0] <= 3: thin_d.append(n)
    if get('notice') is None or get('fidget') is None: nf.append(n)
    bs = bones_of(n)
    if bs:
        moved = set()
        for a in an.values():
            moved |= set(a.get('bones', {}))
        st = [b for b in bs if b not in moved and not b.startswith(('socket', 'root'))]
        if st: static.append((n, len(st)))
print('enemies', len(names))
print('thin hurt', len(thin_h), thin_h)
print('no hurt', len(no_h), no_h)
print('thin death', len(thin_d), thin_d)
print('no death', len(no_d), no_d)
print('no notice/fidget', len(nf))
print('static', len(static), sum(c for _, c in static), static)
