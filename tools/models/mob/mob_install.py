# -*- coding: utf-8 -*-
"""Blockbench で書き出した箱の模型（Bedrock の geo）と絵を、敵・NPC としてゲームへ入れる（2026-12-01）。

  python -I tools/models/mob/mob_install.py <書き出し.geo.json> <絵.png> <名前> [--textures a,b] [--glow <マスク.png>]

  - geo/entity/<名前>_lowpoly.geo.json に箱入りの geo を書く（identifier は geometry.<名前>_lowpoly）。
    骨の名前・親・支点が今の geo と同じかを確かめる（違えば止める。今のアニメが骨の名前で動くため）。
  - textures/lowpoly/<名前>.png（--textures で別の名前を並べられる。名前:絵 なら別の絵。旅の職人は npc_artisan_ch1:<絵>,…ch4:<絵>）。
  - --glow のマスク（白 = 光る）を <絵の名前>_glowmask.png に。無ければ古いマスクを消す（古い UV のまま光ると変になる）。
  - lowpoly/<名前>.json と持ち物のメッシュ lowpoly/<名前>_prop_*.json（とその絵）を tools/sources/lowpoly_retired/ へ移す。
    メッシュが無いと LowPolyGeoRenderer は GeckoLib の箱の描画に戻る。
  - <名前> を tools/models/mob/box_models.txt に足す（古いメッシュの取り込み道具がメッシュを入れ直さないように）。
"""
import argparse
import json
import shutil
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
A = ROOT / 'src/main/resources/assets/skyabyss'
RETIRED = ROOT / 'tools/sources/lowpoly_retired'
BOXLIST = Path(__file__).resolve().parent / 'box_models.txt'


def bones_of(geo):
    return {b['name']: (b.get('parent'), [round(v, 3) for v in b.get('pivot', [0, 0, 0])])
            for b in geo['minecraft:geometry'][0]['bones']}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('geo')
    ap.add_argument('png')
    ap.add_argument('name')
    ap.add_argument('--textures', default=None)
    ap.add_argument('--glow', default=None)
    a = ap.parse_args()
    name = a.name
    geo = json.loads(Path(a.geo).read_text(encoding='utf-8'))
    g0 = geo['minecraft:geometry'][0]
    g0['description']['identifier'] = f'geometry.{name}_lowpoly'
    dst_geo = A / f'geo/entity/{name}_lowpoly.geo.json'
    if dst_geo.exists():
        old = bones_of(json.loads(dst_geo.read_text(encoding='utf-8')))
        new = bones_of(geo)
        bad = [n for n in old if n not in new or new[n] != old[n]]
        if bad:
            sys.exit(f'骨が今の geo と違う（アニメが動かなくなる）: ' + ', '.join(f'{n} {old[n]} -> {new.get(n)}' for n in bad[:6]))
    cubes = sum(len(b.get('cubes', [])) for b in g0['bones'])
    assert cubes > 0, '箱が無い'
    tw, th = g0['description']['texture_width'], g0['description']['texture_height']
    im = Image.open(a.png).convert('RGBA')
    assert im.size[0] * th == im.size[1] * tw, f'絵の縦横比が geo の uv の大きさ {tw}x{th} と違う: {im.size}'
    dst_geo.write_text(json.dumps(geo, indent=1), encoding='utf-8')
    texnames = a.textures.split(',') if a.textures else [name]
    mask = Image.open(a.glow).convert('RGBA') if a.glow else None
    if mask is not None:
        assert mask.size == im.size, f'マスクの大きさ {mask.size} != 絵 {im.size}'
    for t in texnames:
        if ':' in t:  # 名前:絵 で別の絵（旅の職人の章ごとの装いなど。UV は同じ）
            t, other = t.split(':', 1)
            o = Image.open(other).convert('RGBA')
            assert o.size == im.size, f'{other} の大きさ {o.size} != {im.size}'
            o.save(A / f'textures/lowpoly/{t}.png')
        else:
            im.save(A / f'textures/lowpoly/{t}.png')
        mp = A / f'textures/lowpoly/{t}_glowmask.png'
        if mask is not None and mask.getbbox():
            mask.save(mp)
        elif mp.exists():
            mp.unlink()
    RETIRED.mkdir(parents=True, exist_ok=True)
    moved = []
    for p in [A / f'lowpoly/{name}.json'] + sorted((A / 'lowpoly').glob(f'{name}_prop_*.json')):
        if p.exists():
            shutil.move(str(p), RETIRED / p.name)
            moved.append(p.name)
            tp = A / f'textures/lowpoly/{p.stem}.png'
            if p.stem != name and tp.exists():
                shutil.move(str(tp), RETIRED / tp.name)
                moved.append(tp.name)
    names = set(BOXLIST.read_text(encoding='utf-8').split()) if BOXLIST.exists() else set()
    names.add(name)
    BOXLIST.write_text('\n'.join(sorted(names)) + '\n', encoding='utf-8')
    print(f'{name}: {cubes} 箱, 絵 {im.size[0]}x{im.size[1]} -> {",".join(t.split(":")[0] for t in texnames)}, 光 {"あり" if mask is not None and mask.getbbox() else "なし"}, 外したメッシュ {moved or "なし"}')


if __name__ == '__main__':
    main()
