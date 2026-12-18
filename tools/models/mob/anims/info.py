# -*- coding: utf-8 -*-
# アニメを書く前の下調べ: 骨（親・支点・メッシュの大きさ）・今のクリップ・Java の動作の並び。
#   python -I tools/models/mob/anims/info.py <名前> [...]
import json, os, re, sys
A = 'src/main/resources/assets/skyabyss/'
java = {}
for root, _, fs in os.walk('src/main/java'):
    for f in fs:
        if f.endswith('.java'):
            java[os.path.join(root, f)] = open(os.path.join(root, f), encoding='utf-8').read()
for n in sys.argv[1:]:
    print('==', n)
    g = None
    for cand in (n + '_lowpoly', n):
        p = A + 'geo/entity/' + cand + '.geo.json'
        if os.path.exists(p):
            g = json.load(open(p, encoding='utf-8'))['minecraft:geometry'][0]
            break
    mesh = {}
    lp = A + 'lowpoly/' + n + '.json'
    if os.path.exists(lp):
        for b, v in json.load(open(lp, encoding='utf-8'))['bones'].items():
            vs = v.get('vertices') or []
            if vs:
                xs = [q[0] for q in vs]; ys = [q[1] for q in vs]; zs = [q[2] for q in vs]
                mesh[b] = '[%.0f..%.0f, %.0f..%.0f, %.0f..%.0f]' % (min(xs), max(xs), min(ys), max(ys), min(zs), max(zs))
    if g:
        print(' bones:', '; '.join('%s<%s %s %s' % (b['name'], b.get('parent', '-'), [round(x, 1) for x in b['pivot']], mesh.get(b['name'], '')) for b in g['bones']))
    ap = A + 'animations/entity/' + n + '.animation.json'
    if os.path.exists(ap):
        d = json.load(open(ap, encoding='utf-8'))
        for an, a in d['animations'].items():
            ks = {}
            for b, v in a.get('bones', {}).items():
                for c, x in v.items():
                    ks[b + '.' + c[0]] = len(x) if isinstance(x, dict) else 'f'
            print(' clip %s len=%s loop=%s %s' % (an.split('.')[-1], a.get('animation_length'), a.get('loop'), ' '.join('%s:%s' % kv for kv in ks.items())[:260]))
    for path, src in java.items():
        m = re.search(r'super\(type, level, "%s"[^;]*;' % n, src) or re.search(r'"%s"\s*,[^;]*"hurt"[^;]*;' % n, src)
        if m:
            print(' java:', path.split('skyabyss')[-1], re.sub(r'\s+', ' ', m.group(0))[-160:])
            ext = re.search(r'class \w+ extends (\w+)', src)
            print(' extends:', ext.group(1) if ext else '?')
