# -*- coding: utf-8 -*-
"""武器・防具の持ち物の見た目を 3D の模型にし、持ち物の枠だけで使っていた平らな品の絵を消す (2026-12-06)。

  python -I tools/dev/gear_3d_icons.py          # 何を変えて何を消すかを数えるだけ
  python -I tools/dev/gear_3d_icons.py --apply  # 書き換えて消す

- 武器 (models/item で separate_transforms を使い、lowpoly/items か tools/models/x32 に模型があるもの):
  gui の差し替え (平らな絵) を外し、どの視点も builtin/entity (WeaponItemRenderer) で描く。
- 防具 (<組>_helmet / _chestplate / _leggings / _boots で、lowpoly/armor か geo/armor に組があるもの):
  builtin/entity にして、ArmorItemRenderer (各防具の GeoRenderProvider#getGeoItemRenderer) で描く。
- 品の絵 (textures/item/<名>.png) は、ほかのどのファイルからも名前で引かれていなければ消す。
何度流しても同じ結果になる (すでに直したものは数えない)。
"""
import glob
import json
import os
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
A = os.path.join(ROOT, 'src/main/resources/assets/skyabyss')
MODELS = os.path.join(A, 'models/item')
PARTICLE = 'minecraft:item/iron_ingot'
ARMOR_DISPLAY = {
    'thirdperson_righthand': {'rotation': [75, 45, 0], 'translation': [0, 2.5, 0], 'scale': [0.375, 0.375, 0.375]},
    'thirdperson_lefthand': {'rotation': [75, 45, 0], 'translation': [0, 2.5, 0], 'scale': [0.375, 0.375, 0.375]},
    'firstperson_righthand': {'rotation': [0, 45, 0], 'translation': [0, 0, 0], 'scale': [0.4, 0.4, 0.4]},
    'firstperson_lefthand': {'rotation': [0, 225, 0], 'translation': [0, 0, 0], 'scale': [0.4, 0.4, 0.4]},
    'ground': {'rotation': [0, 0, 0], 'translation': [0, 3, 0], 'scale': [0.25, 0.25, 0.25]},
    'fixed': {'rotation': [0, 0, 0], 'translation': [0, 0, 0], 'scale': [0.5, 0.5, 0.5]},
    'head': {'rotation': [0, 180, 0], 'translation': [0, 13, 7], 'scale': [1, 1, 1]},
}


def load(p):
    with open(p, encoding='utf-8') as f:
        return json.load(f)


def save(p, j):
    with open(p, 'w', encoding='utf-8', newline='\n') as f:
        f.write(json.dumps(j, ensure_ascii=False))


def tex_name(ref):
    # "skyabyss:item/x" -> "x" (この mod の品の絵だけ)
    if isinstance(ref, str) and ref.startswith('skyabyss:item/'):
        return ref[len('skyabyss:item/'):]
    return None


def main():
    apply = '--apply' in sys.argv
    lp = set(os.listdir(os.path.join(A, 'lowpoly/items')))
    x32 = set(os.path.splitext(os.path.basename(p))[0] for p in glob.glob(os.path.join(ROOT, 'tools/models/x32/*.bbmodel')))
    armor_sets = set(os.listdir(os.path.join(A, 'lowpoly/armor')))
    armor_sets |= set(os.path.basename(p)[:-len('_armor.geo.json')] for p in glob.glob(os.path.join(A, 'geo/armor/*_armor.geo.json')))

    changed = {}   # path -> new json
    dropped = set()  # 品の絵の名前
    weapons = armors = 0
    for p in sorted(os.path.normpath(q) for q in glob.glob(os.path.join(MODELS, '*.json'))):
        i = os.path.basename(p)[:-5]
        j = load(p)
        if j.get('loader') == 'neoforge:separate_transforms':
            gid = re.sub(r'_pulling_\d+$', '', i)
            gui = j.get('perspectives', {}).get('gui')
            # 装身具・箱 (models/item_flat に平絵のモデルがあるもの。client/accessory) は武器ではないので触らない
            if gui is None or (gid not in lp and gid not in x32) or os.path.exists(os.path.join(A, 'models/item_flat', gid + '.json')):
                continue
            for v in gui.get('textures', {}).values():
                if tex_name(v):
                    dropped.add(tex_name(v))
            n = dict(j['base'])
            if tex_name(n.get('textures', {}).get('particle')):
                dropped.add(tex_name(n['textures']['particle']))
                n['textures'] = dict(n['textures'], particle=PARTICLE)
            for k, v in j.items():
                if k not in ('loader', 'base', 'perspectives'):
                    n[k] = v
            changed[p] = n
            weapons += 1
            continue
        m = re.match(r'(.+)_(helmet|chestplate|leggings|boots)$', i)
        if m and m.group(1) in armor_sets and j.get('parent') != 'builtin/entity':
            for v in j.get('textures', {}).values():
                if tex_name(v):
                    dropped.add(tex_name(v))
            n = {'parent': 'builtin/entity', 'gui_light': 'front', 'textures': {'particle': PARTICLE}, 'display': ARMOR_DISPLAY}
            for k, v in j.items():
                if k not in ('parent', 'textures', 'display', 'gui_light'):
                    n[k] = v
            changed[p] = n
            armors += 1

    # 消す絵が、書き換えた後のどこかでまだ引かれていないか (模型・Java・道具の中の名前)
    # 模型の JSON は "textures" の値だけを見る (弓の overrides の "model": "skyabyss:item/x_pulling_0" は模型の名前で、絵ではない)
    texts = []

    def walk(o):
        if isinstance(o, dict):
            for k, v in o.items():
                if k == 'textures' and isinstance(v, dict):
                    texts.extend(str(x) for x in v.values())
                else:
                    walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)
    for p in glob.glob(os.path.join(A, '**/*.json'), recursive=True):
        p = os.path.normpath(p)
        if p in changed:
            walk(changed[p])
        elif '/models/' in p.replace(os.sep, '/'):
            try:
                walk(load(p))
            except ValueError:
                pass
        else:
            with open(p, encoding='utf-8', errors='ignore') as f:
                texts.append(f.read())
    for p in glob.glob(os.path.join(ROOT, 'src/main/java/**/*.java'), recursive=True):
        with open(p, encoding='utf-8', errors='ignore') as f:
            texts.append(f.read())
    blob = '\n'.join(texts)
    kept = sorted(n for n in dropped if re.search(r'item/' + re.escape(n) + r'(?![a-z0-9_])', blob))
    gone = sorted(n for n in dropped if n not in kept and os.path.exists(os.path.join(A, 'textures/item', n + '.png')))
    print(f'weapons {weapons} models, armor {armors} models, textures to delete {len(gone)}, still referenced (kept) {len(kept)}')
    if kept:
        print('kept:', ' '.join(kept[:20]))
    if not apply:
        return
    for p, n in changed.items():
        save(p, n)
    for n in gone:
        for ext in ('.png', '.png.mcmeta'):
            f = os.path.join(A, 'textures/item', n + ext)
            if os.path.exists(f):
                os.remove(f)
    print('applied')


if __name__ == '__main__':
    main()
