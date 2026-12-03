# -*- coding: utf-8 -*-
"""灰の王 v2: Blockbench の .bbmodel（箱の名前は '<素材2字>_<名>@<骨>'）→ 箱 → 絵つきの geo。
  python -I tools/models/mob/ka_rebuild.py dump            … 出発点の箱を place_cube の引数 JSON で出す（stdout）
  python -I tools/models/mob/ka_rebuild.py build <x.bbmodel>[,<追加.bbmodel>] <作業フォルダ>
        → <作業フォルダ>/king_ash_c{0,1,2}/king_ash_c{n}_F.{geo.json,png}・_glow.png
Blockbench へ geo を読むと箱の名前が骨名になるので、名前を残す free プロジェクトに place_cube で置く。
名前の頭 ir_/sk_/rs_/hl_/gl_ が素材。回した箱は rotation/origin を支点にする。
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import king_ash_v2_layout as L  # noqa: E402
from mobkit import Box, build  # noqa: E402


def dump():
    out = []
    for b in L.layout(L.rag_points()):
        e = {'name': f'{b.name}@{b.bone}', 'from': b.frm, 'to': b.to}
        if b.rot:
            e['rotation'] = b.rot
            e['origin'] = b.pivot
        out.append(e)
    print(json.dumps(out, ensure_ascii=False, separators=(',', ':')))


def read_bb(path):
    d = json.loads(Path(path).read_text(encoding='utf-8'))
    boxes = []
    for e in d['elements']:
        if e.get('type', 'cube') != 'cube' or '@' not in e['name']:
            continue
        nm, bone = e['name'].rsplit('@', 1)
        rr = e.get('rotation', [0, 0, 0])
        rot = [round(rr[0], 4), round(rr[1], 4), round(-rr[2], 4)]  # free の Z 回しは geo と逆向き（実測）
        piv = [round(v, 4) for v in e.get('origin', [0, 0, 0])]
        infl = e.get('inflate', 0)
        fr = [e['from'][i] - infl for i in range(3)]
        to = [e['to'][i] + infl for i in range(3)]
        boxes.append(Box(nm, bone, fr, to, nm[:2], rot=rot if any(rot) else None, pivot=piv if any(rot) else None))
    return boxes


def make(boxes, out):
    import ka_decor  # 手描きの画素（胴の模様・擦れ）
    ka_decor.decorate(boxes)
    for c in (0, 1, 2):
        nm = f'king_ash_c{c}'
        d = out / nm
        d.mkdir(parents=True, exist_ok=True)
        r = build(boxes, L.MATS, Path(str(L.GEO).format(c=c)), d / f'{nm}_F.geo.json', d / f'{nm}_F.png', 1,
                  f'geometry.{nm}_lowpoly', glow_png=d / f'{nm}_glow.png', tex_w=256, tex_h=256)
        print(nm, r)


if __name__ == '__main__':
    if sys.argv[1] == 'dump':
        dump()
    else:
        # build <x.bbmodel>[,<追加.bbmodel>...] <作業>  … 追加の .bbmodel（背など）の箱は後ろへ足す
        fs = sys.argv[2].split(',')
        bs = []
        for f in fs:  # ka8_head の箱があるとき、それより前のファイルの head 骨の箱は首だけ残す
            swap = any('ka8_head' in g for g in fs) and 'ka8_head' not in f
            bs += [b for b in read_bb(f) if not (swap and b.bone == 'head' and b.name != 'ir_neck')]
        make(bs, Path(sys.argv[3]))
