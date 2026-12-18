# -*- coding: utf-8 -*-
"""Blockbench の .bbmodel（export_model codec project）に埋め込まれた絵を PNG に書き出す（読むだけ。12/02）。
  python -I tools/models/mob/bb_texture.py <書き出し.bbmodel> <出力.png> [絵の名前]
Blockbench で筆を入れた絵を、mob_install.py へ渡すために取り出す。
"""
import base64
import json
import sys

m = json.load(open(sys.argv[1], encoding='utf-8'))
want = sys.argv[3] if len(sys.argv) > 3 else None
tex = [t for t in m['textures'] if not want or t['name'].startswith(want)]
src = tex[-1]['source']
open(sys.argv[2], 'wb').write(base64.b64decode(src.split(',', 1)[1]))
print(sys.argv[2], tex[-1]['name'])
