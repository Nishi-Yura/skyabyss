# -*- coding: utf-8 -*-
"""骨の王 v2: 箱の初期配置 → Blockbench（free）→ .bbmodel → 絵つきの geo。灰の王の ka_rebuild.py と同じ手順。
  python -I tools/models/mob/kb_rebuild.py dump                     … 初期の箱を place_cube の引数 JSON で出す（stdout）
  python -I tools/models/mob/kb_rebuild.py dump <骨> [<骨>...]       … 指定した骨の箱だけ
  python -I tools/models/mob/kb_rebuild.py build <x.bbmodel>[,<追加.bbmodel>] <作業フォルダ>
        → <作業フォルダ>/king_bone_c{0,1,2}/king_bone_c{n}_F.{geo.json,png}・_glow.png
Blockbench（free）では名前を '<素材2字>_<名>@<骨>' にする。Z の回しは free と geo で逆なので dump が符号を返す（read_bb が戻す）。
sw_rib0〜9 は支点を肋の扇の中心 FAN に移し、親を chest にする（build が geo の骨を直す）。
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import kb_layout as L  # noqa: E402
from mobkit import build  # noqa: E402


def dump(bones=None):
    out = []
    for b in L.layout():
        if bones and b.bone not in bones:
            continue
        e = {'name': f'{b.name}@{b.bone}', 'from': [round(v, 2) for v in b.frm], 'to': [round(v, 2) for v in b.to]}
        if b.rot and any(b.rot) and b.pivot:
            e['rotation'] = [b.rot[0], b.rot[1], -b.rot[2]]
            e['origin'] = [round(v, 2) for v in b.pivot]
        out.append(e)
    print(json.dumps(out, ensure_ascii=False, separators=(',', ':')))


def import_geo(out):
    """Blockbench（bedrock 形式）へ読む geo: 箱 1 つ = 骨 1 つ（骨名 '<素材2字>_<名>@<骨>'）。from_geo_json で入れる"""
    bones = []
    for b in L.layout():
        c = {'origin': [round(v, 3) for v in b.frm], 'size': [round(v, 3) for v in b.size()], 'uv': [0, 0]}
        if b.rot and any(b.rot) and b.pivot:
            c['rotation'] = b.rot
            c['pivot'] = [round(v, 3) for v in b.pivot]
        bones.append({'name': f'{b.name}@{b.bone}', 'pivot': [0, 0, 0], 'cubes': [c]})
    d = {'format_version': '1.12.0', 'minecraft:geometry': [{'description': {'identifier': 'geometry.kb_import', 'texture_width': 256, 'texture_height': 256}, 'bones': bones}]}
    Path(out).write_text(json.dumps(d), encoding='utf-8')
    print(len(bones))


def read_bbm(path):
    """Blockbench（bedrock 形式）の .bbmodel → 箱。骨名の付いた group の中の立方体 1 つ = 1 箱。Bedrock 取り込みの座標（x 反転・回し [-x,-y,z]）を geo に戻す"""
    from mobkit import Box
    d = json.loads(Path(path).read_text(encoding='utf-8'))
    boxes = []
    for e in d['elements']:
        if e.get('type', 'cube') != 'cube' or '@' not in e['name']:
            continue
        nm, bone = e['name'].rsplit('@', 1)
        infl = e.get('inflate', 0)
        fx = [-(e['to'][0] + infl), e['from'][1] - infl, e['from'][2] - infl]
        tx = [-(e['from'][0] - infl), e['to'][1] + infl, e['to'][2] + infl]
        r = e.get('rotation', [0, 0, 0])
        rot = [round(-r[0], 4), round(-r[1], 4), round(r[2], 4)]
        o = e.get('origin', [0, 0, 0])
        piv = [round(-o[0], 4), round(o[1], 4), round(o[2], 4)]
        boxes.append(Box(nm, bone, fx, tx, nm[:2], rot=rot if any(rot) else None, pivot=piv if any(rot) else None))
    return boxes


def install(work, bbmodel):
    """作業の geo・絵・光をゲームと tools/sources/mob_box へ入れる。mob_install.py は骨の支点の違いで止めるので使わない
    （sw_rib の支点を扇の中心へ動かしたため。アニメは anim_idle() で書き直す）"""
    import shutil
    ROOT = L.ROOT
    A = ROOT / 'src/main/resources/assets/skyabyss'
    SRC = ROOT / 'tools/sources/mob_box'
    for c in (0, 1, 2):
        nm = f'king_bone_c{c}'
        d = Path(work) / nm
        g = json.loads((d / f'{nm}_F.geo.json').read_text(encoding='utf-8'))
        g['minecraft:geometry'][0]['description']['identifier'] = f'geometry.{nm}_lowpoly'
        (A / f'geo/entity/{nm}_lowpoly.geo.json').write_text(json.dumps(g, indent=1), encoding='utf-8')
        shutil.copy(d / f'{nm}_F.png', A / f'textures/lowpoly/{nm}.png')
        shutil.copy(d / f'{nm}_glow.png', A / f'textures/lowpoly/{nm}_glowmask.png')
        shutil.copy(d / f'{nm}_F.geo.json', SRC / f'{nm}.geo.json')
        shutil.copy(d / f'{nm}_F.png', SRC / f'{nm}.png')
        shutil.copy(d / f'{nm}_glow.png', SRC / f'{nm}_glow.png')
        shutil.copy(bbmodel, SRC / f'{nm}.bbmodel')
    print('installed')


def patched_geo(c, out):
    p = Path(str(L.GEO).format(c=c))
    d = json.loads(p.read_text(encoding='utf-8'))
    for bn in d['minecraft:geometry'][0]['bones']:
        if bn['name'].startswith('sw_rib'):
            bn['pivot'] = list(L.FAN)
            bn['parent'] = 'chest'
    q = out / f'bones_c{c}.geo.json'
    q.write_text(json.dumps(d), encoding='utf-8')
    return q


def make(boxes, out):
    import kb_decor  # 手描きの画素（縫い目・割れ・擦れ）
    kb_decor.decorate(boxes)
    # 扇の細い骨は節ごとの上下の明暗（grad）で縞に見えるので、同じ色の段で明暗を弱めた素材にする（色は増えない）
    mats = dict(L.MATS)
    for k in ('bn', 'dk'):
        mats[k + 'f'] = dict(L.MATS[k], grad=0.15)
    for bx in boxes:
        if '_fan' in bx.name:
            bx.mat = bx.mat + 'f'
    for c in (0, 1, 2):
        nm = f'king_bone_c{c}'
        d = out / nm
        d.mkdir(parents=True, exist_ok=True)
        r = build(boxes, mats, patched_geo(c, out), d / f'{nm}_F.geo.json', d / f'{nm}_F.png', 1,
                  f'geometry.{nm}_lowpoly', glow_png=d / f'{nm}_glow.png', tex_w=256, tex_h=256)
        print(nm, r)


if __name__ == '__main__':
    if sys.argv[1] == 'install':
        install(sys.argv[2], sys.argv[3])
    elif sys.argv[1] == 'import-geo':
        import_geo(sys.argv[2])
    elif sys.argv[1] == 'dump':
        dump(sys.argv[2:] or None)
    else:
        bs = []
        for f in sys.argv[2].split(','):
            bs += read_bbm(f)
        make(bs, Path(sys.argv[3]))
