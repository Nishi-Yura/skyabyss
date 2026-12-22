# -*- coding: utf-8 -*-
"""輪の動き (loop: true) が、一周のつなぎ目で跳ばないかを見る・直す (全部で約 10 秒)。

    python -X utf8 tools/audit/check_anim_loops.py          # 見るだけ。跳ぶ所があれば終了コード 1
    python -X utf8 tools/audit/check_anim_loops.py --fix    # 直す (何度流しても同じ)

GeckoLib は輪の終わりで時刻を 0 に戻し、その時刻を query.anim_time に渡す。だから math.sin(50 * query.anim_time) を
長さ 3.6 秒の輪に置くと、180 度の所で切れて跳ぶ。直しは animation_length を、式が全部ちょうど何周かする長さに
伸ばすだけ (動きは変わらない)。鍵で動く骨が混じる輪は、鍵を元の長さごとにくり返して並べる。
敵・心臓・乗り物の動きを書き出す道具を流したあとは --fix を流す。"""
import glob
import json
import math
import re
import sys
from fractions import Fraction as F
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ANIMS = ROOT / 'src/main/resources/assets/skyabyss/animations'
NUM = r'\d+(?:\.\d+)?'
T = r'(?:query|q)\.anim_time'
COEF = re.compile(rf'(?:(?P<a>{NUM})\)?\s*\*\s*{T})|(?:{T}\s*\*\s*\(?-?(?P<b>{NUM}))')
CH = ('rotation', 'position', 'scale')
LIMIT = {'rotation': 0.8, 'position': 0.15, 'scale': 0.012}  # つなぎ目の跳び (度・1/16 ブロック・倍)
KINK = {'rotation': 12, 'position': 2, 'scale': 0.2}  # つなぎ目の前後の速さの差 (毎秒)。式が半端な所で切れている輪だけ数える
MAX_COPIES = 12


class M:
    sin = staticmethod(lambda x: math.sin(math.radians(x)))
    cos = staticmethod(lambda x: math.cos(math.radians(x)))
    abs, max, min, pow, floor, sqrt = map(staticmethod, (abs, max, min, pow, math.floor, math.sqrt))
    mod = staticmethod(lambda a, b: a % b)
    clamp = staticmethod(lambda x, a, b: max(a, min(b, x)))
    pi = math.pi


_code = {}


def ev(s, t):
    if not isinstance(s, str):
        return float(s)
    if s not in _code:
        e = re.sub(T, 'T', s).replace('Math.', 'math.')
        e = re.sub(r'(?:variable|query|v|q)\.\w+', '0.0', e)  # 時刻のほかの変数はつなぎ目に関わらない
        try:
            _code[s] = compile(e.strip(), s, 'eval')
        except SyntaxError:
            _code[s] = None
    c = _code[s]
    return 0.0 if c is None else float(eval(c, {'math': M, 'T': t}))


def vector(v):
    """鍵なしの値 (式か数) なら 3 つ組、鍵の並びなら None"""
    if isinstance(v, dict):
        if 'vector' not in v:
            return None
        v = v['vector']
    return v if isinstance(v, list) else [v] * 3


def channels(a):
    for b, ch in a.get('bones', {}).items():
        for c in CH:
            if c in ch:
                yield b, c, ch[c]


def exprs(a):
    return [s for _, _, v in channels(a) for s in (vector(v) or []) if isinstance(s, str) and re.search(T, s)]


def moving_keys(v):
    if vector(v) is not None:
        return False
    vals = [json.dumps(x, sort_keys=True) for x in v.values()]
    return len(set(vals)) > 1


def jumps(a):
    L = a.get('animation_length')
    out = []
    q = L and float(L) / float(period(a))
    cut = q and abs(q - round(q)) > 1e-3 or q and q < 0.99
    for b, c, v in channels(a):
        e = vector(v)
        if not L or e is None or not any(isinstance(s, str) for s in e):
            continue
        d = 0
        for s in e:
            x = abs(ev(s, L) - ev(s, 0.0))
            d = max(d, min(x % 360, 360 - x % 360) if c == 'rotation' else x)
        h = 0.01
        turn = max(abs((ev(s, h) - ev(s, 0.0)) - (ev(s, L) - ev(s, L - h))) / h for s in e) if cut else 0
        if d > LIMIT[c] or turn > KINK[c]:
            out.append((round(d, 2), b, c))
    return sorted(out, reverse=True)


def snap(a, L):
    """輪の長さにほぼ合っている速さ (327 と 327.2727 など。0.3% 以内) は、ぴったりの値に書き直す"""
    def one(m):
        k = float(m.group('a') or m.group('b'))
        n = round(k * L / 360)
        if n and k * L / 360 != n and abs(k * L / 360 / n - 1) < 0.003:
            return m.group(0).replace(m.group('a') or m.group('b'), f'{360 * n / L:.6f}'.rstrip('0').rstrip('.'))
        return m.group(0)

    def walk(o):
        if isinstance(o, str):
            return COEF.sub(one, o)
        if isinstance(o, list):
            return [walk(x) for x in o]
        if isinstance(o, dict):
            return {k: walk(x) for k, x in o.items()}
        return o
    a['bones'] = walk(a['bones'])


def period(a):
    num, den = 1, 0
    for s in exprs(a):
        for m in COEF.finditer(s):
            k = float(m.group('a') or m.group('b'))
            if k:
                p = F(360 / k).limit_denominator(4000)
                num, den = math.lcm(num, p.numerator), math.gcd(den, p.denominator)
    return F(num, den or 1)


def copies(v, L, n):
    """鍵の並びを L ごとに n 回くり返す"""
    ks = sorted(v, key=float)
    out = {}
    for i in range(n):
        for k in ks:
            if i and float(k) == 0.0 and abs(float(ks[-1]) - L) < 1e-3:
                continue  # 前の回の終わりの鍵と同じ時刻
            out[f'{round(float(k) + i * L, 4):.4f}'.rstrip('0').rstrip('.') if i else k] = v[k]
    return {k if '.' in k else k + '.0': x for k, x in out.items()}


def shifted(a):
    """しっぽなどを遅らせるために鍵を丸ごと後ろ (前) へずらした骨。長さで切れて、一周ごとに姿が途切れる"""
    L = float(a.get('animation_length') or 0)
    out = []
    for b, c, v in channels(a):
        if vector(v) is not None or not isinstance(v, dict):
            continue
        ks = sorted(float(k) for k in v)
        if len(ks) < 3 or abs(ks[-1] - ks[0] - L) > 0.021 or -0.001 <= ks[0] and ks[-1] <= L + 0.001:
            continue
        if all(vector(x) is not None and not any(isinstance(s, str) for s in vector(x)) for x in v.values()):
            out.append((b, c))
    return out


def fold(a):
    """ずらした鍵を輪の中へ折り返す (遅れはそのまま)。輪の切れ目をまたぐ所は細かく取り直す"""
    sys.path.insert(0, str(ANIMS.parents[5] / 'tools/sheets'))
    from anim_preview import sample
    L = float(a['animation_length'])
    todo = shifted(a)
    for b, c in todo:
        v = a['bones'][b][c]
        rest = [1, 1, 1] if c == 'scale' else [0, 0, 0]
        ks = sorted(v, key=float)
        t0 = float(ks[0])
        new = {}

        def put(x, val, ease=None):
            new[round(x, 4)] = {'vector': [round(q, 3) for q in val], 'easing': ease or 'linear'}
        cut = L if t0 >= 0 else 0.0
        for i, k in enumerate(ks[1:], 1):
            p, q = float(ks[i - 1]), float(k)
            if p < cut - 1e-6 and q > cut + 1e-6:  # 切れ目をまたぐ
                n = 6
                xs = sorted({p + (q - p) * j / n for j in range(1, n + 1)} | {cut})
                for x in xs:
                    put(x % L if abs(x - cut) > 1e-6 else 0.0, sample(v, x, rest))
                put(L, sample(v, cut, rest))
            else:
                x = q % L if abs(q - L) > 1e-6 else L
                new[round(x, 4)] = v[k] if isinstance(v[k], dict) else {'vector': v[k], 'easing': 'linear'}
                if abs(q - L) < 1e-6 or abs(q) < 1e-6:
                    put(0.0, vector(v[k]))
                    if L not in new:
                        put(L, vector(v[k]), v[k].get('easing') if isinstance(v[k], dict) else None)
        a['bones'][b][c] = {f'{x:.4f}': new[x] for x in sorted(new)}
    return todo


def fix(a):
    L0 = a['animation_length']
    snap(a, L0)
    if not jumps(a):
        return True
    P, L = period(a), F(L0).limit_denominator(4000)
    keyed = [(b, c) for b, c, v in channels(a) if moving_keys(v)]
    if keyed or a.get('sound_effects') or a.get('particle_effects') or a.get('timeline'):
        P = F(math.lcm(P.numerator, L.numerator), math.gcd(P.denominator, L.denominator))
        n = P / L
        if n > MAX_COPIES:
            # 速さがばらばらで長くなりすぎる: 12 回分の中で、いちばん近い「ちょうど何周か」の速さへ寄せる
            n, P = 12, L * 12

            def near(m):
                k = float(m.group('a') or m.group('b'))
                w = max(1, round(k * float(P) / 360)) * 360 / float(P)
                return m.group(0).replace(m.group('a') or m.group('b'), f'{w:.6f}'.rstrip('0').rstrip('.'))
            for b, ch in a['bones'].items():
                for c in CH:
                    if c in ch and vector(ch[c]) is not None:
                        s = json.dumps(ch[c])
                        ch[c] = json.loads(COEF.sub(near, s))
        n = int(n)
        for b, c in keyed:
            a['bones'][b][c] = copies(a['bones'][b][c], L0, n)
        for k in ('sound_effects', 'particle_effects', 'timeline'):
            if a.get(k):
                a[k] = copies(a[k], L0, n)
    a['animation_length'] = round(float(P), 4)
    return not jumps(a)


def style(text, d):
    """元のファイルと同じ書き方 (字下げ・改行) を探す"""
    for kw in ({'indent': 2}, {'indent': 1}, {'indent': 4}, {'indent': '\t'}, {}, {'separators': (',', ':')}):
        for asc in (False, True):
            for end in ('\n', ''):
                if json.dumps(d, ensure_ascii=asc, **kw) + end == text:
                    return kw, asc, end
    return {'indent': 2}, False, '\n'


def main():
    do = '--fix' in sys.argv
    bad, done, stuck, odd = 0, 0, [], 0
    for f in sorted(glob.glob(str(ANIMS / '**/*.json'), recursive=True)):
        raw = Path(f).read_bytes().decode('utf-8')
        nl = '\r\n' if '\r\n' in raw else '\n'
        d = json.loads(raw)
        st = style(raw.replace('\r\n', '\n'), d)
        hit = False
        for an, a in d.get('animations', {}).items():
            if a.get('loop') is not True or not a.get('animation_length'):
                continue
            sh = shifted(a)
            if sh:
                bad += 1
                if do:
                    fold(a)
                    done += 1
                    hit = True
                else:
                    print(f'{Path(f).name}: {an} ずらした鍵が長さ {a["animation_length"]} で切れる骨 {len(sh)} 本')
            j = jumps(a)
            if not j:
                continue
            bad += 1
            if not do:
                print(f'{Path(f).name}: {an} 長さ {a["animation_length"]} の終わりで {len(j)} か所が跳ぶ (最大 {j[0]})')
                continue
            if fix(a):
                done += 1
            else:
                stuck.append((an, a['animation_length'], jumps(a)[:2]))
            hit = True
        if hit:
            kw, asc, end = st
            Path(f).write_bytes((json.dumps(d, ensure_ascii=asc, **kw) + end).replace('\n', nl).encode('utf-8'))
    print(f'輪のつなぎ目: 跳ぶ動き {bad} 本' + (f' → 直した {done} 本、残り {len(stuck)} 本' if do else ''))
    for s in stuck:
        print('  残り', s)
    sys.exit(1 if (stuck if do else bad) else 0)


if __name__ == '__main__':
    main()
