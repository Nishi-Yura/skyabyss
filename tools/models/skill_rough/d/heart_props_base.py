# -*- coding: utf-8 -*-
"""心臓専用の攻撃の形 (prop_whale_rib など 8 種) の下地の資産を、元にした共通の形から写す。

見た目の本体は試作 d の模型 (lowpoly/look/d/prop_<種類>.json、heart_props.py → Blockbench → bb_import.py)。
ここで写すのは、d 以外の見た目や型の登録が要る下地 (GeckoLib の geo・動き・lowpoly の json と絵) と床の絵 (_decal) だけ。
使い方: python -I tools/models/skill_rough/d/heart_props_base.py
"""
import os
import shutil

R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))))
A = os.path.join(R, 'src', 'main', 'resources', 'assets', 'skyabyss')
# 新しい形 → 元にした共通の形 (combat/prop/AttackProps.HEART_KINDS と同じ組)
BASE = {
    'whale_rib': 'bone_spike', 'whale_shell': 'rock',
    'tide_coral': 'shell_spike', 'tide_pearl': 'pearl',
    'storm_feather': 'crystal_spike', 'storm_bolt': 'lightning',
    'ember_vent': 'lava_pillar', 'ember_shard': 'fireball',
    # 終章・月のボス (boss_props.py)
    'founder_spire': 'light_pillar', 'founder_moon': 'pearl',
    'lamp_wick': 'light_pillar', 'lamp_drop': 'pearl',
    'pilgrim_gaze': 'light_pillar', 'pilgrim_tear': 'pearl',
    'moon_sickle': 'wind_blade', 'moon_orb': 'pearl',
    'plume_quill': 'wind_blade', 'bell_toll': 'light_pillar',
    'full_pillar': 'light_pillar', 'mirror_shard': 'pearl', 'core_moon': 'pearl',
    # ダンジョンの主 1 組目 (dungeon_props.py)
    'forge_vent': 'lava_pillar', 'forge_slag': 'fireball', 'ox_horn': 'lava_pillar', 'ox_anvil': 'fireball',
    'pit_pick': 'bone_spike', 'pit_vertebra': 'bone_shard', 'centi_leg': 'bone_spike', 'centi_plate': 'bone_shard',
    'geode_cluster': 'crystal_spike', 'geode_chunk': 'rock',
    # ダンジョンの主 2 組目 (dungeon_props.py)
    'octo_column': 'water_spout', 'octo_ink': 'ink_blob', 'lizard_crystal': 'crystal_spike', 'temple_coral': 'water_spout',
    'ice_lord_spike': 'ice_spike', 'ice_lord_icicle': 'icicle', 'wyrm_pillar': 'lava_pillar', 'wyrm_fire': 'fireball',
    'jelly_orb': 'pearl', 'owl_talon': 'crystal_spike', 'owl_feather': 'wind_blade', 'toad_bubble': 'lava_pillar',
    'hermit_shell': 'shell_spike', 'hermit_orb': 'pearl',
}
# 引数で種類を渡したときは、その種類だけ写す (既に手直しした他の形の下地を上書きしないため)
ONLY = set(__import__('sys').argv[1:])
FILES = [
    ('animations/entity/prop_%s.animation.json', True),
    ('geo/entity/prop_%s_lowpoly.geo.json', True),
    ('lowpoly/prop_%s.json', True),
    ('textures/lowpoly/prop_%s.png', False),
    ('textures/lowpoly/look/d/prop_%s_decal.png', False),
]
n = 0
for new, old in BASE.items():
    if ONLY and new not in ONLY:
        continue
    for pat, text in FILES:
        src = os.path.join(A, *(pat % old).split('/'))
        dst = os.path.join(A, *(pat % new).split('/'))
        if not os.path.exists(src):
            continue
        if text:
            s = open(src, encoding='utf-8', newline='').read().replace('prop_' + old, 'prop_' + new)
            open(dst, 'w', encoding='utf-8', newline='').write(s)
        else:
            shutil.copyfile(src, dst)
        n += 1
print('copied', n)
