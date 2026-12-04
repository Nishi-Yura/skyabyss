# -*- coding: utf-8 -*-
"""岩鯨の心臓の箱化。雷の王の kt_rebuild.py と同じ手順（段階 p ごと）。
  python -I tools/models/mob/kw_rebuild.py quick <p> <作業フォルダ>        … layout をそのまま geo+絵にして下見
  python -I tools/models/mob/kw_rebuild.py import-geo <p> <出力.geo.json>  … Blockbench（bedrock）へ読む geo（箱 1 つ = 骨 '<名>@<骨>'）
  python -I tools/models/mob/kw_rebuild.py build <p> <x.bbmodel>[,<追加>] <作業フォルダ>
  python -I tools/models/mob/kw_rebuild.py install <p> <作業フォルダ> <x.bbmodel>
"""
import json
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import kw_layout as L  # noqa: E402
import kb_rebuild as KB  # noqa: E402
from mobkit import build  # noqa: E402

A = L.ROOT / 'src/main/resources/assets/skyabyss'
SRC = L.ROOT / 'tools/sources/mob_box'
# 元の骨（名前・支点・親）。取り込み済みなら退避した原本から読む（箱の geo を読むと骨が二重になる）
BASE = L.ROOT / 'tools/sources/mob_box/kw_base/stone_whale_heart_p{p}_lowpoly.geo.json'


def base_geo(p):
    b = Path(str(BASE).format(p=p))
    if b.exists():
        return b
    b.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy(str(L.GEO).format(p=p), b)
    return b


def import_geo(p, out):
    bones = []
    for b in L.layout():
        c = {'origin': [round(v, 3) for v in b.frm], 'size': [round(v, 3) for v in b.size()], 'uv': [0, 0]}
        if b.rot and any(b.rot) and b.pivot:
            c['rotation'] = b.rot
            c['pivot'] = [round(v, 3) for v in b.pivot]
        bones.append({'name': f'{b.name}@{b.bone}', 'pivot': [0, 0, 0], 'cubes': [c]})
    d = {'format_version': '1.12.0', 'minecraft:geometry': [{'description': {'identifier': 'geometry.kw_import', 'texture_width': 512, 'texture_height': 512}, 'bones': bones}]}
    Path(out).write_text(json.dumps(d), encoding='utf-8')
    print(len(bones))


def make(p, boxes, out):
    try:
        import kw_decor
        kw_decor.decorate(boxes)
    except ImportError:
        pass
    nm = f'stone_whale_heart_p{p}'
    d = out / nm
    d.mkdir(parents=True, exist_ok=True)
    r = build(boxes, L.MATS, base_geo(p), d / f'{nm}_F.geo.json', d / f'{nm}_F.png', L.PPU,
              f'geometry.{nm}_lowpoly', glow_png=d / f'{nm}_glow.png', tex_w=512, tex_h=512)
    print(nm, r)


def install(p, work, bbmodel):
    nm = f'stone_whale_heart_p{p}'
    d = Path(work) / nm
    g = json.loads((d / f'{nm}_F.geo.json').read_text(encoding='utf-8'))
    g['minecraft:geometry'][0]['description']['identifier'] = f'geometry.{nm}_lowpoly'
    (A / f'geo/entity/{nm}_lowpoly.geo.json').write_text(json.dumps(g, indent=1), encoding='utf-8')
    shutil.copy(d / f'{nm}_F.png', A / f'textures/lowpoly/{nm}.png')
    shutil.copy(d / f'{nm}_glow.png', A / f'textures/lowpoly/{nm}_glowmask.png')
    for suf, src in (('.geo.json', f'{nm}_F.geo.json'), ('.png', f'{nm}_F.png'), ('_glow.png', f'{nm}_glow.png')):
        shutil.copy(d / src, SRC / f'{nm}{suf}')
    shutil.copy(bbmodel, SRC / f'{nm}.bbmodel')
    print('installed（メッシュの退避と box_models.txt は mob_install.py の手順に合わせて別に行う）')


if __name__ == '__main__':
    a = sys.argv
    if a[1] == 'install':
        install(a[2], a[3], a[4])
    elif a[1] == 'import-geo':
        import_geo(a[2], a[3])
    elif a[1] == 'quick':
        make(a[2], L.layout(), Path(a[3]))
    else:
        bs = []
        for f in a[3].split(','):
            bs += KB.read_bbm(f)
        make(a[2], bs, Path(a[4]))
