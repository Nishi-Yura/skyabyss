# -*- coding: utf-8 -*-
"""箱に作り直していない敵・NPC を土地ごとに 4 体ずつの組に分ける（12/02 の並列の手直し用）。
  python -I tools/models/mob/phase1_groups.py > docs/review/mob_rebuild/phase1_groups.txt
対象: lowpoly/<名前>.json が残っていて box_models.txt に無いもの（段違い・持ち物・乗り物を除く）。名前の語で土地を決める。
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
done = set((ROOT / 'tools/models/mob/box_models.txt').read_text(encoding='utf-8').split())
skip_re = re.compile(r'_(s\d|c\d|p\d|far|mid)$|_prop_|^(prop|mount|look)_')
names = sorted(p.stem for p in (ROOT / 'src/main/resources/assets/skyabyss/lowpoly').glob('*.json')
               if not skip_re.search(p.stem) and p.stem not in done)
# 作業中で手直し済みのもの（主セッションが持つ）
names = [n for n in names if not (ROOT / f'tools/models/mob/{n}_final.py').exists()]

LANDS = [
    ('moon', r'moon|pilgrim|lamp|mirror|rewinder|past_shadow|shadow|waning|nameless|watcher|light_swarm|heartbeat'),
    ('tower', r'tower|rope_hanger|ceiling_walker|hooked_glaive'),
    ('ember', r'ash|ember|cinder|lava|basalt|bellows|forge|smith|scorched|backfire|soot'),
    ('storm', r'storm|thunder|bolt|static|raiju|lightning|peak|crag|circuit|plume|feather|rift'),
    ('tide', r'tide|coral|shell|reef|mist|shore|pearl|drift|bubble|drowned|net_caster|pike|skiff|jelly|salt|harpoon|whale_chaser|beckoner'),
    ('whale', r'bone|rib|moss|stone|spine|whale|boar|geode|crystal|cliff|pit_|dust|horn_beetle|centipede'),
]
groups = {}
for n in names:
    if n.startswith('npc_'):
        land = 'npc'
    else:
        land = next((l for l, r in LANDS if re.search(r, n)), 'other')
    groups.setdefault(land, []).append(n)
for land in ['tide', 'whale', 'storm', 'ember', 'moon', 'tower', 'other', 'npc']:
    ns = groups.get(land, [])
    for i in range(0, len(ns), 4):
        print(f'{land}{i // 4 + 1:02d}', ' '.join(ns[i:i + 4]))
