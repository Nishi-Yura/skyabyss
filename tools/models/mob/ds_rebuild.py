# -*- coding: utf-8 -*-
"""影の王 v2: 箱の初期配置 → Blockbench（bedrock）→ .bbmodel → 絵つきの geo。骨の王の kb_rebuild.py と同じ手順。
  python -I tools/models/mob/ds_rebuild.py quick <作業フォルダ>             … layout をそのまま geo+絵にして下見（Blockbench を通さない下見用）
  python -I tools/models/mob/ds_rebuild.py import-geo <出力.geo.json>       … layout を Blockbench（bedrock）へ読む geo に（箱 1 つ = 骨 1 つ '<名>@<骨>'）
  python -I tools/models/mob/ds_rebuild.py build <x.bbmodel>[,<追加>] <作業フォルダ>
  python -I tools/models/mob/ds_rebuild.py install <作業フォルダ> <x.bbmodel>
"""
import json
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ds_layout as L  # noqa: E402
import kb_rebuild as KB  # noqa: E402
from mobkit import build  # noqa: E402


def import_geo(out):
    bones = []
    for b in L.layout():
        c = {'origin': [round(v, 3) for v in b.frm], 'size': [round(v, 3) for v in b.size()], 'uv': [0, 0]}
        if b.rot and any(b.rot) and b.pivot:
            c['rotation'] = b.rot
            c['pivot'] = [round(v, 3) for v in b.pivot]
        bones.append({'name': f'{b.name}@{b.bone}', 'pivot': [0, 0, 0], 'cubes': [c]})
    d = {'format_version': '1.12.0', 'minecraft:geometry': [{'description': {'identifier': 'geometry.ds_import', 'texture_width': 256, 'texture_height': 256}, 'bones': bones}]}
    Path(out).write_text(json.dumps(d), encoding='utf-8')
    print(len(bones))


def make(boxes, out):
    try:
        import ds_decor
        ds_decor.decorate(boxes)
    except ImportError:
        pass
    for c in (0, 1, 2):
        nm = f'king_shadow_c{c}'
        d = out / nm
        d.mkdir(parents=True, exist_ok=True)
        r = build(boxes, L.MATS, (L.ROOT / 'tools/sources/mob_box/ds_base' / f'king_shadow_c{c}_lowpoly.geo.json'), d / f'{nm}_F.geo.json', d / f'{nm}_F.png', 1,
                  f'geometry.{nm}_lowpoly', glow_png=d / f'{nm}_glow.png', tex_w=256, tex_h=256)
        g = json.loads((d / f'{nm}_F.geo.json').read_text(encoding='utf-8'))
        for bo in g['minecraft:geometry'][0]['bones']:
            if bo['name'] != 'root' and 'pivot' in bo:
                bo['pivot'] = [round(v * L.SCALE, 4) for v in bo['pivot']]
            if bo['name'] in L.PIVOTS:  # 頭・胴・刃の支点は箱の位置に合わせる（首・腰・刃の根元）
                bo['pivot'] = [round(v, 4) for v in L.PIVOTS[bo['name']]]
        (d / f'{nm}_F.geo.json').write_text(json.dumps(g), encoding='utf-8')
        print(nm, r)


def install(work, bbmodel):
    A = L.ROOT / 'src/main/resources/assets/skyabyss'
    SRC = L.ROOT / 'tools/sources/mob_box'
    for c in (0, 1, 2):
        nm = f'king_shadow_c{c}'
        d = Path(work) / nm
        g = json.loads((d / f'{nm}_F.geo.json').read_text(encoding='utf-8'))
        g['minecraft:geometry'][0]['description']['identifier'] = f'geometry.{nm}_lowpoly'
        (A / f'geo/entity/{nm}_lowpoly.geo.json').write_text(json.dumps(g, indent=1), encoding='utf-8')
        shutil.copy(d / f'{nm}_F.png', A / f'textures/lowpoly/{nm}.png')
        shutil.copy(d / f'{nm}_glow.png', A / f'textures/lowpoly/{nm}_glowmask.png')
        for suf, src in (('.geo.json', f'{nm}_F.geo.json'), ('.png', f'{nm}_F.png'), ('_glow.png', f'{nm}_glow.png')):
            shutil.copy(d / src, SRC / f'{nm}{suf}')
        shutil.copy(bbmodel, SRC / f'{nm}.bbmodel')
    print('installed')


if __name__ == '__main__':
    a = sys.argv
    if a[1] == 'install':
        install(a[2], a[3])
    elif a[1] == 'import-geo':
        import_geo(a[2])
    elif a[1] == 'quick':
        make(L.layout(), Path(a[2]))
    else:
        bs = []
        for f in a[2].split(','):
            bs += KB.read_bbm(f)
        make(bs, Path(a[3]))
