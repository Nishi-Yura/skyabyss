# -*- coding: utf-8 -*-
"""model_check の「面の重なり」などを Blockbench (MCP) で直すための下書きと、取り込む前の照らし合わせ。模型の数値はこの道具では書き換えない。

  python -I tools/models/x32/look5/fix_plan.py plan  <id> [--all] [--set 名.to.y=32.3 ...]
  python -I tools/models/x32/look5/fix_plan.py open  <id> <作業フォルダ> [--set ...]   正本の写し in_<id>.bbmodel を Blockbench で開き、直しの一覧を <id>.plan.json に置く
  python -I tools/models/x32/look5/fix_plan.py apply <id> <作業フォルダ>              Blockbench が保存した in_<id>.bbmodel を一覧と照らし、合っていれば install.py で取り込む
  python -I tools/models/x32/look5/fix_plan.py pulls <弓の id>                         基の弓を直したあと、引きの 3 段の弦以外の箱を今の基の弓に合わせる
  python -I tools/models/x32/look5/fix_plan.py tidy  [--write]                         取り込みで増えた、中身の同じ差分を片づける（下）

直しの決め方: 同じ平面に載った 2 つの面は、光る部品 (_glow) → 狭い方 → 後ろの箱 の順で選んだ方を、その向きへ STEP だけ出す
（飾り・鋲・玉が土台の面より手前に出て、ちらつきが止まる）。出した面が別の面と新しく重なるときは、もう 1 段出す。
Blockbench では modify_cube の id に uuid、from / to にここで出した値を打つ。--set は手で決めた直し (突き抜けなど) を同じ一覧に入れる。
apply は、直すと決めた箱の from / to だけが変わり、ほかの箱・回転・UV・メッシュ・絵が元のままであることを確かめてから取り込む。
tidy は git で変わった武器のファイル (look/a と tools/models/x32) を HEAD と比べ、--write で次をする（なしなら数えるだけ）:
  絵 (PNG) は画素が同じなら HEAD へ戻す / look の JSON は UV を 4 桁に丸め (12/01 の軽くした書き方)、HEAD と同じになれば戻す /
  正本の絵の置き場所の覚え書き (textures の path・relative_path・saved。Blockbench が作業フォルダの場所に書き換える) を HEAD の値へ戻す。"""
import base64
import io
import json
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
X32 = ROOT / 'tools/models/x32'
STEP = 0.02
TOL = 0.012


def plan(i, sets):
    d = json.loads((X32 / f'{i}.bbmodel').read_text(encoding='utf-8'))
    cubes = [e for e in d['elements'] if e.get('type') != 'mesh']
    lo = [list(map(float, e['from'])) for e in cubes]
    hi = [list(map(float, e['to'])) for e in cubes]
    plain = [not any(e.get('rotation') or [0, 0, 0]) for e in cubes]
    names = [e['name'] for e in cubes]
    changed, notes = set(), []
    for s in sets:   # 名.from|to.x|y|z=値
        key, val = s.split('=')
        nm, side, ax = key.rsplit('.', 2)
        assert names.count(nm) == 1, nm
        k = names.index(nm)
        (lo if side == 'from' else hi)[k]['xyz'.index(ax)] = float(val)
        changed.add(k); notes.append('手: ' + s)

    def pairs():
        out = []
        for a in range(len(cubes)):
            for b in range(a + 1, len(cubes)):
                if not (plain[a] and plain[b]):
                    continue
                for ax in range(3):
                    o1, o2 = [k for k in range(3) if k != ax]
                    ov = (min(hi[a][o1], hi[b][o1]) - max(lo[a][o1], lo[b][o1]), min(hi[a][o2], hi[b][o2]) - max(lo[a][o2], lo[b][o2]))
                    if ov[0] <= 0.3 or ov[1] <= 0.3:
                        continue
                    for side, arr in (('lo', lo), ('hi', hi)):
                        if abs(arr[a][ax] - arr[b][ax]) < TOL:
                            out.append((a, b, ax, side))
        return out

    def area(k, ax):
        o1, o2 = [j for j in range(3) if j != ax]
        return (hi[k][o1] - lo[k][o1]) * (hi[k][o2] - lo[k][o2])

    for _ in range(300):
        ps = pairs()
        if not ps:
            break
        a, b, ax, side = ps[0]
        ga, gb = names[a].endswith('_glow'), names[b].endswith('_glow')
        if ga != gb:
            k = a if ga else b
        else:
            k = a if area(a, ax) < area(b, ax) - 1e-6 else b
        step = -STEP if side == 'lo' else STEP
        if hi[k][ax] - lo[k][ax] < 1e-6:   # 厚みのない板は、板のまま動かす
            lo[k][ax] = round(lo[k][ax] + step, 4); hi[k][ax] = round(hi[k][ax] + step, 4)
        else:
            arr = lo if side == 'lo' else hi
            arr[k][ax] = round(arr[k][ax] + step, 4)
        changed.add(k)
        notes.append('%s / %s の %s%s → %s' % (names[a], names[b], 'xyz'[ax], '-' if side == 'lo' else '+', names[k]))
    else:
        raise SystemExit('did not converge')
    want = {e['uuid']: {'name': e['name'], 'from': lo[k], 'to': hi[k], 'changed': k in changed} for k, e in enumerate(cubes)}
    return d, cubes, want, notes


def show(i, cubes, want, notes, everything=False):
    n = sum(1 for w in want.values() if w['changed'])
    print('%s: cubes %d, fixes %d, cubes to change %d' % (i, len(cubes), len(notes), n))
    for t in notes if everything else [x for x in notes if x.startswith('手')]:
        print('   ', t)
    for e in cubes:
        w = want[e['uuid']]
        if w['changed'] or everything:
            r = e.get('rotation') or [0, 0, 0]
            f = '' if not everything and list(map(float, e['from'])) == w['from'] else ' from ' + json.dumps(w['from'])
            t = '' if not everything and list(map(float, e['to'])) == w['to'] else ' to ' + json.dumps(w['to'])
            print('  %s %s%s%s%s%s' % (e['uuid'], e['name'], ' *' if w['changed'] else '', f, t, ' rot %s' % r if any(r) else ''))


def pixels(tex):
    from PIL import Image
    return Image.open(io.BytesIO(base64.b64decode(tex['source'].split(',', 1)[1]))).convert('RGBA').tobytes()


def apply(i, work):
    d = json.loads((X32 / f'{i}.bbmodel').read_text(encoding='utf-8'))
    want = json.loads((work / f'{i}.plan.json').read_text(encoding='utf-8'))
    n = json.loads((work / f'in_{i}.bbmodel').read_text(encoding='utf-8'))
    old = {e['uuid']: e for e in d['elements']}
    new = {e['uuid']: e for e in n['elements']}
    assert set(old) == set(new) and len(n['elements']) == len(d['elements']), 'elements differ (wrong project?)'
    moved = 0
    for u, o in old.items():
        e = new[u]
        assert e['name'] == o['name'] and e.get('type') == o.get('type'), o['name']
        if o.get('type') == 'mesh':
            assert e['vertices'] == o['vertices'] and e['faces'] == o['faces'] and e['origin'] == o['origin'] and e.get('rotation') == o.get('rotation'), o['name']
            continue
        w = want[u]
        for side in ('from', 'to'):
            assert max(abs(a - b) for a, b in zip(e[side], w[side])) < 1e-3, '%s %s is %s, plan %s' % (o['name'], side, e[side], w[side])
        moved += w['changed']
        assert (e.get('rotation') or [0, 0, 0]) == (o.get('rotation') or [0, 0, 0]) and e['origin'] == o['origin'], o['name'] + ' rotation/origin'
        for fn, fc in o['faces'].items():
            assert e['faces'][fn]['uv'] == fc['uv'] and e['faces'][fn].get('texture') == fc.get('texture'), '%s %s uv' % (o['name'], fn)
        assert int(e.get('autouv', 0)) == 0, o['name'] + ' autouv'
    assert len(n['textures']) == len(d['textures']) == 1 and pixels(n['textures'][0]) == pixels(d['textures'][0]), 'texture'
    assert n['resolution'] == d['resolution'], 'resolution'
    # 並びと持ち物は正本のまま、Blockbench が保存した箱を入れる
    order = {e['uuid']: k for k, e in enumerate(d['elements'])}
    n['elements'].sort(key=lambda e: order[e['uuid']])
    n['groups'] = []; n['outliner'] = [e['uuid'] for e in n['elements']]
    for k in ('uv_width', 'uv_height'):
        n['textures'][0][k] = d['textures'][0].get(k, n['textures'][0].get(k))
    out = work / f'out_{i}.bbmodel'
    out.write_text(json.dumps(n, ensure_ascii=False), encoding='utf-8')
    look = ROOT / 'src/main/resources/assets/skyabyss/lowpoly/look/a' / f'{i}.json'
    before = json.loads(look.read_text(encoding='utf-8'))
    subprocess.run([sys.executable, '-I', str(ROOT / 'tools/models/x32/look5/install.py'), str(out), i], check=True, cwd=ROOT, capture_output=True)
    after = json.loads(look.read_text(encoding='utf-8'))

    def flat(m, key, w):
        import numpy as np
        return sorted(tuple(round(float(x), 3) for x in row) for bn in m['bones'] for row in np.array(m['bones'][bn][key], float).reshape(-1, w))
    bv, av, bu, au = flat(before, 'vertices', 3), flat(after, 'vertices', 3), flat(before, 'uvs', 2), flat(after, 'uvs', 2)
    import numpy as np   # 丸めの境目で 0.001 ずれる値があるので、並べた上で 0.002 までを同じとみなす
    ok = len(bv) == len(av) and len(bu) == len(au) and float(np.abs(np.array(bu) - np.array(au)).max()) < 0.002 and before.get('texture_size') == after.get('texture_size')
    r = subprocess.run([sys.executable, '-I', str(ROOT / 'tools/models/x32/look5/model_check.py'), i], cwd=ROOT, capture_output=True, text=True, encoding='utf-8', errors='replace')
    tail = [t for t in r.stdout.strip().splitlines() if t.strip()]
    print('%s: applied, cubes moved %d, look verts %d -> %d, uvs %s | %s' % (i, moved, len(bv), len(av), 'same' if ok else 'DIFFER', ' / '.join(t.strip() for t in tail[-3:])))
    if not ok:
        sys.exit(1)


def pulls(i):
    """弓の引きの段 (<id>_pull0..2) へ、基の弓の直しを写す: 段の弦 (string_ で始まる箱) はそのまま、ほかの箱を今の基の弓のものに替える (install_bow.py と同じ作り)"""
    base = json.loads((X32 / f'{i}.bbmodel').read_text(encoding='utf-8'))
    keep = [e for e in base['elements'] if not e['name'].startswith('string_')]
    for k in '012':
        dst = X32 / f'{i}_pull{k}.bbmodel'
        old = json.loads(dst.read_text(encoding='utf-8'))
        rest = [e for e in old['elements'] if not e['name'].startswith('string_')]
        strings = [e for e in old['elements'] if e['name'].startswith('string_')]
        assert [e['name'] for e in rest] == [e['name'] for e in keep], 'parts differ'
        worst = 0.0
        for a, b in zip(rest, keep):
            assert a.get('type') == b.get('type') and a.get('faces') == b.get('faces') and a.get('rotation') == b.get('rotation'), a['name']
            if a.get('type') != 'mesh':
                worst = max(worst, max(abs(x - y) for sd in ('from', 'to') for x, y in zip(a[sd], b[sd])))
        assert worst < 1.0, worst
        old['elements'] = keep + strings
        old['outliner'] = [e['uuid'] for e in old['elements']]
        dst.write_text(json.dumps(old, ensure_ascii=False), encoding='utf-8')
        subprocess.run([sys.executable, '-I', str(ROOT / 'tools/gen/pixel/bb_import.py'), str(dst)], check=True, cwd=ROOT, capture_output=True)
    print('%s: pulls updated (largest move %.3f)' % (i, worst))


def _dump_like(head_raw, head_obj, obj):
    """HEAD と同じ書き方 (区切り・改行) で書いた文字列。書き方が分からなければ None。"""
    for sep in ((',', ':'), (', ', ': ')):
        for ea in (False, True):
            t = json.dumps(head_obj, ensure_ascii=ea, separators=sep)
            if t == head_raw or t + '\n' == head_raw:
                return json.dumps(obj, ensure_ascii=ea, separators=sep) + ('\n' if head_raw.endswith('\n') else '')
    return None


def tidy(write):
    from PIL import Image
    st = subprocess.run(['git', 'status', '--short'], capture_output=True, text=True, cwd=ROOT).stdout.splitlines()
    restore, n = [], {'png same': 0, 'look same': 0, 'look rounded': 0, 'bbmodel meta': 0, 'left': 0}
    for l in st:
        rel = l[3:].strip()
        if not l.startswith(' M ') or not ('lowpoly/look/a/' in rel or rel.startswith('tools/models/x32/')):
            continue
        f = ROOT / rel
        head = subprocess.run(['git', 'show', 'HEAD:' + rel], capture_output=True, cwd=ROOT).stdout
        if rel.endswith('.png'):
            a, b = Image.open(io.BytesIO(head)).convert('RGBA'), Image.open(f).convert('RGBA')
            if a.size == b.size and a.tobytes() == b.tobytes():
                restore.append(rel); n['png same'] += 1
            else:
                n['left'] += 1
        elif rel.endswith('.json') and 'lowpoly/look/a/' in rel:
            hr = head.decode('utf-8'); ho = json.loads(hr); o = json.loads(f.read_text(encoding='utf-8'))
            for b in o['bones'].values():
                b['uvs'] = [[round(float(u), 4), round(float(v), 4)] for u, v in b['uvs']]
            if o == ho:
                restore.append(rel); n['look same'] += 1
                continue
            t = _dump_like(hr, ho, o)
            if t is not None and t != f.read_text(encoding='utf-8'):
                n['look rounded'] += 1
                if write:
                    io.open(f, 'w', encoding='utf-8', newline='').write(t)
            else:
                n['left'] += 1
        elif rel.endswith('.bbmodel'):
            hr = head.decode('utf-8'); ho = json.loads(hr); o = json.loads(f.read_text(encoding='utf-8'))
            hit = False
            for t0, t1 in zip(ho.get('textures', []), o.get('textures', [])):
                for k in ('path', 'relative_path', 'saved'):
                    if t0.get(k) != t1.get(k):
                        hit = True
                        if k in t0:
                            t1[k] = t0[k]
                        else:
                            t1.pop(k, None)
            if o == ho:
                restore.append(rel); n['look same'] += 0
            elif hit:
                t = _dump_like(hr, ho, o)
                n['bbmodel meta'] += 1
                if write and t is not None:
                    io.open(f, 'w', encoding='utf-8', newline='').write(t)
            else:
                n['left'] += 1
    if write:
        for k in range(0, len(restore), 50):
            subprocess.run(['git', 'checkout', '--'] + restore[k:k + 50], check=True, cwd=ROOT)
    print('tidy' + ('' if write else ' (数えただけ)'), 'HEAD へ戻す', len(restore), n)


def main():
    if sys.argv[1] == 'tidy':
        return tidy('--write' in sys.argv)
    cmd, i = sys.argv[1], sys.argv[2]
    if cmd == 'pulls':
        return pulls(i)
    sets = [sys.argv[k + 1] for k, a in enumerate(sys.argv) if a == '--set']
    if cmd == 'apply':
        return apply(i, Path(sys.argv[3]))
    d, cubes, want, notes = plan(i, sets)
    show(i, cubes, want, notes, '--all' in sys.argv)
    if cmd == 'open':
        work = Path(sys.argv[3]); work.mkdir(parents=True, exist_ok=True)
        dst = work / f'in_{i}.bbmodel'
        shutil.copyfile(X32 / f'{i}.bbmodel', dst)
        (work / f'{i}.plan.json').write_text(json.dumps(want, ensure_ascii=False), encoding='utf-8')
        sys.path.insert(0, str(ROOT / 'tools/models/mob'))
        import meshkit
        meshkit.open_in_blockbench(dst)
        time.sleep(3)
        print('opened', dst.name)


if __name__ == '__main__':
    main()
