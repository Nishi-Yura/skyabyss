# -*- coding: utf-8 -*-
# 敵アニメの手書き用の小道具（12/04〜）。キーごとに easing を付ける（既定 easeInOutSine）。
# 使い方: 体ごとのファイル（例 basalt_scorpion.py）で clip() を組み、write() で animations/entity/<名前>.animation.json に書く。
import json, os

ROOT = os.path.join(os.path.dirname(__file__), '..', '..', '..', '..')
ANIM_DIR = os.path.join(ROOT, 'src', 'main', 'resources', 'assets', 'skyabyss', 'animations', 'entity')


def _fmt(t):
    return '%.2f' % t


def ch(keys):
    """keys: [(時刻, [x, y, z]) または (時刻, [x, y, z], 'easeOutBack'), ...]。
    easing はそのキーへ入る区間にかかる（GeckoLib の書き方）。既定は easeInOutSine。"""
    out = {}
    # 時刻の順に並べる（同じ時刻は後に書いたものが勝つ）
    keys = sorted({round(float(k[0]), 2): k for k in keys}.values(), key=lambda k: float(k[0]))
    for k in keys:
        t, v = k[0], k[1]
        e = k[2] if len(k) > 2 else 'easeInOutSine'
        out[_fmt(t)] = {'vector': [round(float(a), 2) for a in v], 'easing': e}
    return out


def clip(length, bones, loop=None):
    """bones: {骨: {'rotation': [(t, v)...], 'position': [...]}}"""
    a = {'animation_length': round(length, 2), 'bones': {}}
    if loop is not None:
        a['loop'] = loop
    for b, chans in bones.items():
        a['bones'][b] = {c: ch(k) for c, k in chans.items() if k}
    return a


def cyc(length, vals, start=0.0):
    """1 周で戻るループのキー（最後に最初の値を置く）。vals は等間隔の値。"""
    n = len(vals)
    ks = [(start + length * i / n, v) for i, v in enumerate(vals)]
    ks.append((start + length, vals[0]))
    return ks


def stem(name):
    """(ファイルの名前, クリップの頭)。深淵の敵 abyss_<id> は abyss_<id>_s1.animation.json に animation.<id>.* で入る（段 1〜3 で共通）。"""
    if name.startswith('abyss_') and not name[-3:-1] == '_s':
        return name + '_s1', name[len('abyss_'):]
    return name, name


def write(name, clips, keep=False):
    """keep=True なら今のファイルの他のクリップを残し、渡したものだけ差し替える。"""
    fn, pre = stem(name)
    path = os.path.join(ANIM_DIR, fn + '.animation.json')
    anims = {}
    if keep and os.path.exists(path):
        anims = json.load(open(path, encoding='utf-8'))['animations']
    for k, v in clips.items():
        anims['animation.%s.%s' % (pre, k)] = v
    d = {'format_version': '1.8.0', 'animations': anims}
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(d, f, ensure_ascii=False, indent=1)
    print('wrote', os.path.basename(path), len(clips), 'clips', '(kept %d)' % (len(anims) - len(clips)))


def side(b):
    """左右の骨の符号（名前に _l / l で始まる脚 → +1、_r / r → -1）。"""
    n = b.split('_')
    if '_l' in b or b.startswith('l') and b[1:2].isdigit() or b.endswith('_l'):
        return 1
    return -1


def hold(t0, t1, v):
    """t0 から t1 まで同じ値（止め）。"""
    return [(t0, v), (t1, v)]


def load(name):
    path = os.path.join(ANIM_DIR, stem(name)[0] + '.animation.json')
    return json.load(open(path, encoding='utf-8'))['animations']


def _peak(chan):
    """古いキー（dict / 式）から、0 から最も離れた値を取る。"""
    best, bm = [0, 0, 0], 0.0
    if not isinstance(chan, dict):
        return best
    for v in chan.values():
        vec = v.get('vector', v.get('post')) if isinstance(v, dict) else v
        if isinstance(vec, list) and all(isinstance(x, (int, float)) for x in vec):
            m = sum(abs(x) for x in vec)
            if m > bm:
                best, bm = vec, m
    return best


def enrich_hurt(name, parents, gain=1.4, length=0.55, rest=None):
    """薄い被弾（キー 3 つ）を「打たれる → 反動 → 揺れ戻し → 収まる」の 4 段に広げる。
    向きは今のクリップの一番大きいキーを使う。子の骨ほど 0.03 秒ずつ遅らせる（追従）。
    parents: {骨: 親}（geo の骨）。rest: 位置・大きさの休めの値（scale は 1）。"""
    # 元の被弾は最初の 1 回だけ tools/sources/anim_orig/ へ写し、以後はそこから読む（流し直しても重ならない）
    keep_dir = os.path.join(ROOT, 'tools', 'sources', 'anim_orig')
    os.makedirs(keep_dir, exist_ok=True)
    kp = os.path.join(keep_dir, name + '.hurt.json')
    if not os.path.exists(kp):
        json.dump(load(name)['animation.%s.hurt' % name], open(kp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    old = json.load(open(kp, encoding='utf-8'))
    def depth(b):
        d = 0
        while parents.get(b) not in (None, 'root'):
            b = parents[b]; d += 1
        return d
    bones = {}
    for b, chans in old.get('bones', {}).items():
        lag = min(0.03 * depth(b), 0.12)
        out = {}
        for c, v in chans.items():
            if not isinstance(v, dict):
                continue
            p = _peak(v)
            base = [1, 1, 1] if c == 'scale' else [0, 0, 0]
            dv = [x - y for x, y in zip(p, base)]
            at = lambda k: [y + x * k * gain for x, y in zip(dv, base)]
            out[c] = [(0, base), (0.06 + lag, at(1.0), 'easeOutQuad'), (0.2 + lag, at(-0.35)), (0.34 + lag, at(0.12)),
                      (length, base)]
        bones[b] = out
    res = clip(length, bones)
    # 式（molang）のチャンネルは広げずにそのまま残す（sw_* の揺れなど）
    for b, chans in old.get('bones', {}).items():
        for c, v in chans.items():
            if not isinstance(v, dict):
                res['bones'].setdefault(b, {})[c] = v
    return res


def parents_of(name):
    A = os.path.join(ROOT, 'src', 'main', 'resources', 'assets', 'skyabyss', 'geo', 'entity')
    for cand in (name + '_lowpoly', name, stem(name)[0] + '_lowpoly'):
        p = os.path.join(A, cand + '.geo.json')
        if os.path.exists(p):
            g = json.load(open(p, encoding='utf-8'))['minecraft:geometry'][0]
            return {b['name']: b.get('parent') for b in g['bones']}
    return {}


def _maxkeys(a):
    m = 0
    for v in a.get('bones', {}).values():
        for c in v.values():
            if isinstance(c, dict):
                m = max(m, len(c))
    return m


def enrich_all_hurts(name, gain=1.4, length=0.55, max_keys=4):
    """ファイルの中の薄い被弾（名前が .hurt で終わり、キーが max_keys 以下）を全部 enrich する。
    元は tools/sources/anim_orig/<名前>.<クリップ>.json に一度だけ写す。書いた本数を返す。"""
    path = os.path.join(ANIM_DIR, name + '.animation.json')
    d = json.load(open(path, encoding='utf-8'))
    parents = parents_of(name) or parents_of(name + '_c0')
    keep_dir = os.path.join(ROOT, 'tools', 'sources', 'anim_orig')
    os.makedirs(keep_dir, exist_ok=True)
    n = 0
    for cid, a in list(d['animations'].items()):
        if not cid.endswith('.hurt'):
            continue
        kp = os.path.join(keep_dir, '%s.%s.json' % (name, cid))
        if not os.path.exists(kp):
            if _maxkeys(a) > max_keys:
                continue
            json.dump(a, open(kp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        old = json.load(open(kp, encoding='utf-8'))
        d['animations'][cid] = _enrich(old, parents, gain, length)
        n += 1
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(d, f, ensure_ascii=False, indent=1)
    return n


def _enrich(old, parents, gain, length):
    def depth(b):
        k = 0
        while parents.get(b) not in (None, 'root') and k < 20:
            b = parents[b]; k += 1
        return k
    bones = {}
    for b, chans in old.get('bones', {}).items():
        lag = min(0.03 * depth(b), 0.12)
        out = {}
        for c, v in chans.items():
            if not isinstance(v, dict):
                continue
            p = _peak(v)
            base = [1, 1, 1] if c == 'scale' else [0, 0, 0]
            dv = [x - y for x, y in zip(p, base)]
            at = lambda k, dv=dv, base=base: [y + x * k * gain for x, y in zip(dv, base)]
            out[c] = [(0, base), (0.06 + lag, at(1.0), 'easeOutQuad'), (0.2 + lag, at(-0.35)), (0.34 + lag, at(0.12)), (length, base)]
        bones[b] = out
    res = clip(length, bones)
    # 式（molang）のチャンネルは広げずにそのまま残す（sw_* の揺れなど）
    for b, chans in old.get('bones', {}).items():
        for c, v in chans.items():
            if not isinstance(v, dict):
                res['bones'].setdefault(b, {})[c] = v
    return res


# ---- 気づき・仕草（12/05〜）: 待機の姿勢から相対で書く ----
# 待機の値（式なら揺れの中心、キーなら最初のキー）を骨ごとに取り、書いた値に足す。
# こうすると、腕を構えたまま待つ体でも、気づき・仕草の始まりと終わりが待機とつながる。
import re as _re


def _mol(s):
    if isinstance(s, (int, float)):
        return float(s)
    e = str(s)
    e = _re.sub(r'math\.(sin|cos)\(', '_z(', e)
    e = _re.sub(r'(query|q)\.\w+', '0', e)
    e = e.replace('math.abs', 'abs').replace('math.', '_m.')
    try:
        import math as _m
        return float(eval(e, {'_z': lambda *a: 0.0, 'abs': abs, '_m': _m, '__builtins__': {}}))
    except Exception:
        return 0.0


def idle_base(name):
    an = load(name).get('animation.%s.idle' % stem(name)[1], {})
    out = {}
    for b, chans in an.get('bones', {}).items():
        for c in ('rotation', 'position'):
            v = chans.get(c)
            if v is None:
                continue
            if isinstance(v, dict):
                k = sorted(v, key=float)[0]
                x = v[k]
                x = x.get('vector', x.get('post')) if isinstance(x, dict) else x
            else:
                x = v
            if not isinstance(x, list):
                x = [x, x, x]
            out.setdefault(b, {})[c] = [_mol(a) for a in x]
    return out


def rclip(name, length, bones, loop=None, flip=False):
    """clip() と同じ書き方で、rotation・position を待機の姿勢からの差として書く。scale はそのまま。
    flip=True: 前が逆向きに組まれた体（攻撃で腕の X が + で前へ出る組。rib_archer など）。
    書くのはいつもの向き（X の - で先が前・上へ、body の + で前のめり）で、ここで X・Z の回転と x・z の位置を裏返す。"""
    base = idle_base(name)
    nb = {}
    for b, chans in bones.items():
        nc = {}
        for c, ks in chans.items():
            if flip and c in ('rotation', 'position'):
                ks = [(k[0], [-k[1][0], k[1][1], -k[1][2]]) + tuple(k[2:]) for k in ks]
            o = base.get(b, {}).get(c)
            if o is None or c == 'scale':
                nc[c] = ks
            else:
                nc[c] = [(k[0], [x + y for x, y in zip(k[1], o)]) + tuple(k[2:]) for k in ks]
        nb[b] = nc
    return clip(length, nb, loop)


def shake(t0, t1, a, b, step=0.06):
    """t0〜t1 のあいだ a と b を交互に（震え・小刻みの掻き）。linear。"""
    ks, t, i = [], t0, 0
    while t <= t1 + 1e-6:
        ks.append((round(t, 2), a if i % 2 == 0 else b, 'linear'))
        t += step; i += 1
    return ks
