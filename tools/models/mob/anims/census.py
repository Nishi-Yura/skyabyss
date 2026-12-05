# -*- coding: utf-8 -*-
# 敵のアニメの集計（12/05）: 被弾・倒れのキー数、動かない骨、気づき・仕草の有無。python -I tools/models/mob/anims/census.py（リポジトリ直下で）
import json, os, sys, re
sys.path.insert(0, 'tools/models/mob'); sys.path.insert(0, '.')
A = 'src/main/resources/assets/skyabyss'
sys.path.insert(0, 'tools/models/mob/anims')
import lordmesh
from animkit import stem
names = sorted(lordmesh.SHORT)
# 別の体のアニメを借りる体（描画が別のファイルを読む）: ash_husk は ThrallVariant で ash_thrall のアニメ
ALIAS = {'ash_husk': 'ash_thrall'}
# 被弾・倒れが要らない体と理由（12/05 確認）。ここに書いた体は「なし」に数えない
EXEMPT = {
    'core_shard': ('hurt', 'death', '月の核のまわりを回る盾の欠片。生き物でなく傷を受けず倒れない（CoreShard extends Entity、核が位置を決める）'),
    'lord_rib': ('hurt', '深淵の主の見た目（BossLook）。ボスの制御（GuardMob.bossState）は予告・打ち・段の変わり目・倒れだけで、怯みは流さない作り'),
    'lord_salt': ('hurt', '同上（深淵の主の見た目）。lord_ash・lord_storm の hurt は、その見た目を借りる lamp_eater・heartbeat_mimic の別名のクリップ'),
}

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
    p = f'{A}/lowpoly/{stem(n)[0]}.json'
    if not os.path.exists(p):
        return None
    m = json.load(open(p, encoding='utf-8'))
    return {k for k, b in m['bones'].items() if b.get('triangles')}

thin_h, thin_d, no_h, no_d, nf, static, skipped = [], [], [], [], [], [], []
for n in names:
    fn, pre = stem(ALIAS.get(n, n))
    p = f'{A}/animations/entity/{fn}.animation.json'
    if not os.path.exists(p):
        skipped.append(n)
        continue
    an = json.load(open(p, encoding='utf-8'))['animations']
    get = lambda s: an.get(f'animation.{pre}.{s}')
    h, d = get('hurt'), get('death')
    ex = EXEMPT.get(n, ())
    if h is None:
        if 'hurt' not in ex: no_h.append(n)
    elif keys(h)[0] <= 3 or keys(h)[1] <= 2: thin_h.append(n)
    if d is None:
        if 'death' not in ex: no_d.append(n)
    elif keys(d)[0] <= 3: thin_d.append(n)
    if get('notice') is None or get('fidget') is None: nf.append(n)
    bs = bones_of(n)
    if bs:
        moved = set()
        for a in an.values():
            moved |= set(a.get('bones', {}))
        st = [b for b in bs if b not in moved and not b.startswith(('socket', 'root'))]
        if st: static.append((n, len(st)))
print('enemies', len(names), 'skipped (no animation file)', len(skipped), skipped, 'exempt', sorted(EXEMPT))
print('thin hurt', len(thin_h), thin_h)
print('no hurt', len(no_h), no_h)
print('thin death', len(thin_d), thin_d)
print('no death', len(no_d), no_d)
print('no notice/fidget', len(nf))
print('static', len(static), sum(c for _, c in static), static)
