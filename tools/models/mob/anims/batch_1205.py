# -*- coding: utf-8 -*-
# 12/05 手書きの台本がない敵のアニメをまとめて厚くする。python -I tools/models/mob/anims/batch_1205.py [名前 ...]
#  1. 倒れ: キー 3 つ以下の直線の倒れを「よろめく → 崩れる → 地に当たって弾む → 止まる」の 5 段に（子の骨ほど遅れる）。
#  2. 被弾: 2 骨以下しか動かない被弾に、子の骨（腕・尾・武器など。脚は足が滑るので除く）の遅れた揺れを足す。
#  3. 動かない骨: 意味のある骨（左の前腕・たてがみ・袋・膜・芯など）に待機・歩きの揺れを足す（継ぎ目なしの周期）。
# 元のクリップは tools/sources/anim_orig/<名前>.<クリップ>.json に一度だけ写し、以後はそこから作る（流し直しても重ならない）。
import json, math, os, re, sys
sys.path.insert(0, os.path.dirname(__file__))
from animkit import ANIM_DIR, ROOT, clip, parents_of, _peak

KEEP = os.path.join(ROOT, 'tools', 'sources', 'anim_orig')
MESH = os.path.join(ROOT, 'src', 'main', 'resources', 'assets', 'skyabyss', 'lowpoly')
NOT_FOLLOW = re.compile(r'(leg|hind|foot|paw|toe|^fore_[lr]\d*$|crust|flare|statue|prints|base$)')

# 3. 動かない骨の揺れ: 骨 → (チャンネル, 種類, 振れ幅)。種類 sway = 左右前後の揺れ, spin = 回る, pulse = 大きさ, bob = 上下
STATIC = {
    'ash_smith': {'belly': ('scale', 'pulse', 0.03), 'apron': ('rotation', 'sway', 4)},
    'ash_whirl': {'core': ('rotation', 'spin', 1)},
    'bone_lancer': {'arm_l': ('rotation', 'sway', 4)},
    'bone_standard': {'left_forearm': ('rotation', 'elbow', 4)},
    'cinder_roller': {'mem%d' % i: ('rotation', 'wave%d' % i, 6) for i in range(8)},
    'coral_thrall': {'forearm_l': ('rotation', 'elbow', 4)},
    'ember_moth': {'head': ('rotation', 'sway', 5)},
    'ember_spitter': {'sac': ('scale', 'pulse', 0.06)},
    'feather_warden': {'forearm_l': ('rotation', 'elbow', 4)},
    'moon_core': {'spire_t': ('rotation', 'spin', 1)},
    'nameless_shape': {'shard': ('position', 'bob', 0.6)},
    'raiju': {'mane': ('rotation', 'sway', 5)},
    'rift_armor': {'fore_l': ('rotation', 'elbow', 4)},
    'scorched_warden': {'forearm_l': ('rotation', 'elbow', 4)},
    'shore_warden': {'forearm_l': ('rotation', 'elbow', 4)},
    'temple_keeper': {'fore_l': ('rotation', 'sway', 6)},
    'thunder_supplicant': {'forearm_r': ('rotation', 'elbow', 4), 'forearm_l': ('rotation', 'elbow', 4)},
    'tower_master': {'index_r': ('rotation', 'sway', 5)},
    'waning_blade': {'fore_l': ('rotation', 'elbow', 4)},
}


def path(n):
    return os.path.join(ANIM_DIR, n + '.animation.json')


def orig(n, cid, a):
    os.makedirs(KEEP, exist_ok=True)
    kp = os.path.join(KEEP, '%s.%s.json' % (n, cid))
    if not os.path.exists(kp):
        json.dump(a, open(kp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    return json.load(open(kp, encoding='utf-8'))


def nkeys(a):
    m = 0
    for v in a.get('bones', {}).values():
        for c in v.values():
            if isinstance(c, dict):
                m = max(m, len(c))
    return m


def depth(parents, b):
    k = 0
    while parents.get(b) not in (None, 'root') and k < 20:
        b = parents[b]; k += 1
    return k


def last(chan):
    ks = sorted(((float(t), v) for t, v in chan.items()), key=lambda x: x[0])
    v = ks[-1][1]
    v = v.get('vector', v.get('post')) if isinstance(v, dict) else v
    return v if isinstance(v, list) and all(isinstance(x, (int, float)) for x in v) else None


def death(old, parents):
    L = max(float(old.get('animation_length', 0.8)), 0.9)
    bones = {}
    for b, chans in old.get('bones', {}).items():
        lag = min(0.04 * depth(parents, b), 0.12)
        out = {}
        for c, v in chans.items():
            if not isinstance(v, dict):
                continue
            end = last(v)
            if end is None:
                continue
            base = [1, 1, 1] if c == 'scale' else [0, 0, 0]
            at = lambda k, end=end, base=base: [round(y + (x - y) * k, 3) for x, y in zip(end, base)]
            t = lambda f, lag=lag: min(f * L + lag, L - 0.02)
            out[c] = [(0, base), (t(0.12), at(-0.1), 'easeOutQuad'), (t(0.42), at(0.38)),
                      (t(0.72), at(1.06), 'easeInQuad'), (t(0.84), at(0.96), 'easeOutQuad'), (L, end)]
        bones[b] = out
    res = clip(L, bones, loop=old.get('loop', 'hold_on_last_frame'))
    for b, chans in old.get('bones', {}).items():  # 式のチャンネルはそのまま
        for c, v in chans.items():
            if not isinstance(v, dict):
                res['bones'].setdefault(b, {})[c] = v
    return res


def follow(a, parents, tri):
    L = float(a.get('animation_length', 0.55))
    have = a.get('bones', {})
    add = 0
    for b in tri:
        p = parents.get(b)
        if b in have or p not in have or NOT_FOLLOW.search(b) or 'rotation' not in have[p]:
            continue
        P = _peak(have[p]['rotation'])
        if sum(abs(x) for x in P) < 2:
            continue
        lag = 0.05
        at = lambda k, P=P: [round(x * k, 2) for x in P]
        have[b] = clip(L, {b: {'rotation': [(0, [0, 0, 0]), (0.08 + lag, at(-0.45), 'easeOutQuad'), (0.22 + lag, at(0.35)),
                                            (0.36 + lag, at(-0.1)), (L, [0, 0, 0])]}})['bones'][b]
        add += 1
    return add


def wave(kind, amp, L, chan):
    w = 360.0 * max(1, round(L / 2.0)) / L  # 2 秒前後で 1 周、クリップの長さで割り切れる周期
    if kind == 'spin':
        return ['0', 'query.anim_time * %.3f' % (360.0 / L), '0']
    if kind == 'pulse':
        s = '1 + math.sin(query.anim_time * %.3f) * %.3f' % (w, amp)
        return [s, s, s]
    if kind == 'bob':
        return ['0', 'math.sin(query.anim_time * %.3f) * %.2f' % (w, amp), '0']
    ph = int(kind[4:]) * 40 if kind.startswith('wave') else 0
    if kind == 'elbow':  # 前へ少し曲げたまま、ゆっくり揺れる
        return ['-6 + math.sin(query.anim_time * %.3f) * %.1f' % (w, amp), '0', '0']
    return ['math.sin(query.anim_time * %.3f + %d) * %.1f' % (w, ph, amp), '0',
            'math.cos(query.anim_time * %.3f + %d) * %.1f' % (w, ph, amp * 0.6)]


def run(n):
    d = json.load(open(path(n), encoding='utf-8'))
    an = d['animations']
    parents = parents_of(n) or parents_of(n + '_c0')
    mp = os.path.join(MESH, n + '.json')
    tri = [k for k, b in json.load(open(mp, encoding='utf-8'))['bones'].items() if b.get('triangles')] if os.path.exists(mp) else []
    done = []
    for cid, a in list(an.items()):
        if cid.endswith('.death') and (nkeys(a) <= 3 or os.path.exists(os.path.join(KEEP, '%s.%s.json' % (n, cid)))):
            o = orig(n, cid, a)
            if nkeys(o) <= 3:
                an[cid] = death(o, parents); done.append('death')
        if cid.endswith('.hurt') and len(a.get('bones', {})) <= 2:
            k = follow(a, parents, tri)
            if k:
                done.append('hurt+%d' % k)
    for b, (c, kind, amp) in STATIC.get(n, {}).items():
        for s in ('idle', 'walk'):
            a = an.get('animation.%s.%s' % (n, s))
            if a is None or b in a.get('bones', {}):
                continue
            a.setdefault('bones', {})[b] = {c: wave(kind, amp, float(a.get('animation_length', 2.0)), c)}
            done.append('%s:%s' % (s, b))
    with open(path(n), 'w', encoding='utf-8', newline='\n') as f:
        json.dump(d, f, ensure_ascii=False, indent=1)
    return done


if __name__ == '__main__':
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
    import lordmesh
    names = sys.argv[1:] or sorted(n for n in lordmesh.SHORT if os.path.exists(path(n)))
    changed = 0
    for n in names:
        r = run(n)
        if r:
            changed += 1
            print(n, ' '.join(sorted(set(r)))[:140])
    print('changed', changed)
