# -*- coding: utf-8 -*-
"""箱の模型の撮影の台本を書く（12/02）。1 回の起動で何体も撮る。
  python -I tools/models/mob/mob_shots.py <台本.txt> <名前> [<名前> ...]
体ごとに: 昼の前・横・背・頭の寄り → 技の途中（横から）→ 夜の前。絵の名前は <名前>_<向き>。
一覧は python -I tools/models/mob/mob_sheet.py <台本の名前> <出力.png> --prefix <名前>_
寸法（中心の高さ・離れ・頭の位置）と技は下の SPEC に足す。前は世界の +Z（Rotation 0）。
"""
import math
import sys
from pathlib import Path

# 名前: (中心の高さ, 離れ, 頭 (x, y, z), 頭の離れ, [(技, [撮る tick ...])])
SPEC = {
    'grain_rat': (0.32, 2.2, (0, 0.36, 0.5), 2.0, [('bite', [3, 6, 9, 14])]),
    'feral_dog': (0.7, 3.4, (0, 0.85, 0.65), 2.4, [('bite', [5, 10, 16]), ('howl', [12])]),
    'stray_wisp': (1.15, 2.8, (0, 1.15, 0), 2.2, [('pulse', [6, 12, 14])]),
    'bone_footman': (1.0, 4.2, (0, 1.75, 0), 2.4, [('thrust', [6, 12, 18]), ('block', [5])]),
    'bone_bowman': (1.0, 4.2, (0, 1.75, 0), 2.4, [('shoot', [8, 16, 22]), ('bash', [8])]),
    'bone_standard': (1.2, 4.8, (0, 2.0, 0), 2.6, [('sweep', [8, 14, 20]), ('plant', [14, 24])]),
    'rock_shell_beetle': (0.5, 3.6, (0, 0.4, 0.6), 2.4, [('charge', [8, 16, 19, 26])]),
    'moss_crawler': (0.35, 3.6, (0, 0.4, 0.55), 2.2, [('pounce', [4, 6, 11]), ('death', [4, 22, 40]), ('notice', [6, 12]), ('fidget', [14, 32])]),
    'bone_gull': (0.5, 3.6, (0, 0.6, 0.45), 2.4, [('cry', [6, 14]), ('dive', [3, 7])]),
    'rib_archer': (1.0, 4.2, (0, 1.6, 0.2), 2.4, [('shoot', [6, 12, 16])]),
    'bone_hauler': (0.6, 3.6, (0, 0.6, 0.6), 2.4, [('startle', [3, 6])]),
    'moss_dead': (1.1, 4.6, (0, 1.9, 0), 2.6, [('slam', [10, 18, 22, 30]), ('spores', [14, 24, 27])]),
    'spine_hare': (0.5, 3.3, (0, 0.6, 0.45), 2.3, [('shoot', [8, 15, 19, 25])]),
    'sand_burrower': (0.25, 2.6, (0, 0.25, 0.5), 1.6, [('bite', [8, 15, 18, 21]), ('leap', [3, 6])], 'Buried:0b,'),
    'bubble_puffer': (0.5, 3.6, (0, 0.5, 0.4), 2.6, [('attack', [4, 8, 12]), ('inflate', [4, 7])]),
    'cave_jelly': (1.5, 4.4, (0, 2.0, 0), 2.8, [('pulse', [5, 11, 17])]),
    'drowned_sailor': (1.1, 4.0, (0, 1.85, -0.1), 2.0, [('throw', [6, 12, 18])]),
    'jelly_priestess': (3.4, 11.0, (0, 3.0, -0.2), 4.5, [('lash', [8, 14, 20]), ('pulse', [10, 20])]),
    'coral_thrall': (1.1, 4.0, (0, 1.8, 0.3), 2.0, [('attack', [5, 9, 14])]),
    'mist_angler': (1.3, 4.6, (0, 1.9, -0.2), 2.4, [('net', [6, 14, 22]), ('sway', [8, 16])]),
    'mist_bird': (0.7, 3.6, (0, 0.7, -0.4), 1.8, []),
    'bone_flute': (0.2, 3.0, (0, 0.7, 0), 1.8, []),
    'bone_picker': (0.1, 2.4, (0, 0.4, -0.3), 1.4, []),
    'charged_moth': (0.15, 2.8, (0, 0.4, -0.3), 1.4, []),
    'lightning_idol': (1.1, 5.0, (0, 1.9, 0), 2.6, []),
    'rib_guard': (1.0, 4.4, (0, 1.7, 0), 2.4, []),
    'salt_husk': (0.95, 4.4, (0, 1.7, 0), 2.4, []),
    'scorched_bird': (0.5, 4.0, (0, 0.6, -0.3), 1.6, []),
    'tide_hands': (1.2, 6.5, (0, 1.0, 0), 2.0, []),
    'white_shell_keeper': (0.8, 4.6, (0, 0.8, -0.3), 2.0, []),
    'net_caster': (1.1, 4.0, (0, 1.8, -0.2), 2.0, [('cast', [6, 14, 22]), ('strike', [4, 9])]),
    'pearl_otter': (0.35, 2.8, (0, 0.4, -0.5), 1.6, [('run', [5, 10])]),
    'shell_hare': (0.45, 2.8, (0, 0.5, -0.4), 1.6, [('slam', [6, 12, 20])]),
    'shell_octopus': (3.0, 15.0, (0, 2.2, 2.4), 6.0, [('slam', [8, 16, 24]), ('sweep', [8, 16, 24]), ('hurt', [2, 5]), ('fidget', [14, 30])]),
    'shore_warden': (2.2, 8.5, (0, 2.8, 0.3), 3.2, [('thrust', [5, 10, 16]), ('ring', [8, 16])]),
    'tide_crab': (1.0, 6.0, (0, 1.4, 0.9), 2.6, [('slam', [8, 16, 24]), ('spray', [8, 16])]),
    'bone_mortar': (1.0, 6.4, (-0.3, 1.3, 0.8), 3.0, [('aim', [3, 8]), ('fire', [1, 4, 10]), ('hurt', [1, 4]), ('death', [14, 36]), ('notice', [3, 10]), ('fidget', [22, 28])]),
    'bone_roller': (0.4, 3.6, (0, 0.4, 0.6), 2.4, [('roll', [8, 20, 34]), ('hurt', [2, 5]), ('death', [12, 26, 38]), ('notice', [5, 12]), ('fidget', [9, 28])]),
    'bone_sentinel': (1.1, 4.4, (0, 1.65, 0.3), 2.2, [('attack', [4, 8, 11]), ('block', [4, 9])]),
    'pit_digger': (1.1, 5.4, (0, 1.75, 0.4), 2.8, [('swing', [6, 14, 20])]),
    'horn_beetle': (0.6, 5.6, (0, 0.8, 1.2), 3.2, [('bolt', [8, 18, 26])]),
    'drift_hermit': (0.35, 2.6, (0, 0.3, 0.35), 1.5, [('spit', [6, 12]), ('hide', [12])]),
    'crystal_eye': (1.15, 3.8, (0, 1.15, 0.3), 2.0, [('gaze', [8, 20, 28])]),
    'moss_roller': (0.35, 3.0, (0, 0.4, 0.5), 1.8, [('roll', [4, 9])]),
    'cliff_creeper': (0.6, 3.6, (0, 0.5, 0.5), 2.2, [('throw', [5, 10, 14]), ('attack', [4, 8])]),
    'dust_crawler': (0.25, 3.6, (0, 0.25, 0.7), 2.2, [('attack', [3, 6]), ('leap', [4, 9])]),
    'push_stone': (0.9, 4.6, (0, 0.9, 0), 3.0, [('charge', [6, 14]), ('push', [3, 6])]),
    'tide_beckoner': (2.6, 20.0, (0, 3.4, 2.4), 6.0, [('slam_raise', [6, 12, 20]), ('beckon', [8, 16])]),
    'young_ember': (2.0, 26.0, (0, 2.4, 8.0), 8.0, []),
    'young_stone_whale': (2.0, 26.0, (0, 2.4, 8.0), 8.0, []),
    'young_thunder_wing': (2.4, 26.0, (0, 2.8, 8.0), 8.0, []),
    'young_tide_shell': (1.4, 22.0, (0, 1.6, 5.4), 6.0, []),
    'whale_chaser': (1.1, 6.0, (0, 1.75, 0.2), 2.4, []),
    'skiff': (0.4, 3.4, (0, 0.6, -0.8), 1.8, []),
    'tidepool_clam': (0.3, 3.0, (0, 0.35, 0.45), 1.8, [('open', [5, 10, 16]), ('pinch', [2, 4, 10])]),
    'bolt_slinger': (0.9, 4.4, (0, 1.6, 0.35), 2.2, [('throw', [6, 12, 18])]),
    'bolt_weasel': (0.4, 3.8, (0, 0.5, 0.6), 2.2, [('run', [10, 20])]),
    'crag_tortoise': (0.6, 4.6, (0, 0.45, 0.85), 2.4, [('ram', [5, 12]), ('guard', [8])]),
    'static_moth': (0.6, 5.2, (0, 0.55, 0.4), 2.4, [('attack', [4, 8])]),
    'static_puff': (0.55, 3.2, (0, 0.6, 0.35), 1.8, [('charge', [30, 70]), ('discharge', [4])]),
    'storm_jelly': (2.2, 6.2, (0, 2.4, 0), 4.2, [('charge', [8, 18]), ('burst', [5])]),
    'feather_warden': (1.4, 7.6, (0, 2.1, 0.4), 3.0, [('attack', [5, 10]), ('dive', [4])]),
    'thunder_supplicant': (1.4, 7.2, (0, 2.1, 0.3), 3.0, [('cast', [8, 16]), ('attack', [5])]),
    'lightning_gleaner': (0.9, 4.0, (0, 1.45, 0.35), 2.0, [('peck', [8, 14])]),
    'peak_fledgling': (0.4, 3.0, (0, 0.6, 0.3), 1.8, [('stagger', [8])]),
    'circuit_stake': (1.3, 6.0, (0, 2.5, 0.1), 3.0, [('pulse', [6, 12])]),
    'thunder_wolf': (0.9, 4.6, (0, 1.1, 0.8), 2.4, [('bite', [6, 12, 16]), ('howl', [12])]),
    'ash_dragger': (0.3, 2.6, (0, 0.3, 0.55), 1.6, [('curl', [3, 6]), ('rolling', [4])]),
    'cinder_mite': (0.2, 1.8, (0, 0.2, 0.25), 1.2, [('attack', [2, 4, 6])]),
    'cinder_roller': (0.45, 4.2, (0, 0.4, -0.9), 2.4, [('curl', [3, 6]), ('dizzy', [10])]),
    'ember_jackal': (0.8, 4.0, (0, 1.0, 0.6), 2.2, [('bite', [6, 12, 16]), ('howl', [12])]),
    'ember_mole': (0.4, 3.0, (0, 0.4, 0.5), 1.8, [('dig', [6, 12]), ('emerge', [6])]),
    'ember_moth': (0.6, 3.0, (0, 0.6, -0.3), 1.8, [('attack', [3, 6])]),
    'ash_whirl': (1.2, 5.6, (0, 1.5, 0.5), 2.4, [('spin', [8, 16]), ('burst', [6, 12])]),
    'basalt_scorpion': (0.6, 4.2, (0, 0.6, 0.9), 2.4, [('strike', [12, 17, 21]), ('guard', [8]), ('hurt', [2, 5]), ('death', [6, 20, 34]), ('notice', [6, 12]), ('fidget', [9, 29])]),
    'bellows_imp': (0.9, 3.8, (0, 1.3, 0.3), 2.0, [('breath', [10, 24]), ('poke', [6, 12, 18]), ('hurt', [1, 4]), ('death', [10, 22, 38]), ('notice', [3, 8]), ('fidget', [12, 32])]),
    'ember_spitter': (0.45, 3.0, (0, 0.6, 0.6), 1.8, [('spit', [8, 16, 22]), ('puff', [6])]),
    'lava_slug': (0.5, 3.8, (0, 0.6, 1.0), 2.0, [('bite', [6, 12, 18])]),
    'ash_thrall': (1.3, 5.0, (0, 2.1, 0.3), 2.6, [('attack', [6, 12, 18]), ('shell_break', [6, 14])]),
    'ash_husk': (1.1, 4.4, (0, 1.8, 0.3), 2.4, [('attack', [6, 12, 18])]),
    'ash_striker': (1.4, 7.0, (0, 1.8, 0), 3.2, [('slam', [10, 18, 26])]),
    'ash_smith': (2.8, 16.0, (0, 4.0, 0.5), 4.5, [('slam', [14, 24, 34])]),
    'ox_smith': (1.4, 6.0, (0, 2.6, 0.3), 3.0, [('slam', [10, 20]), ('bash', [8, 14])]),
    'bell_hare': (0.4, 3.4, (0, 0.5, 0.4), 2.0, [('run', [6, 12])]),
    'bell_hermit': (0.7, 5.0, (0, 0.9, 0.8), 2.6, [('pinch', [8, 14]), ('spin', [10, 18])]),
    'bell_mourner': (1.0, 4.2, (0, 1.7, 0.2), 2.4, [('ring', [8, 16]), ('strike', [8, 14])]),
    'moon_leaper': (0.7, 4.0, (0, 0.8, 0.5), 2.2, [('leap', [6, 12]), ('attack', [6, 12])]),
    'lamp_moth': (0.5, 3.0, (0, 0.6, 0.3), 1.8, [('flare', [8, 16])]),
    'lamp_eye': (3.5, 9.0, (0, 3.6, 0.5), 4.0, [('stare', [8, 16]), ('rain', [10, 18])]),
    'lamp_eater': (0.6, 3.5, (0, 0.8, 0.5), 2.0, [('snuff', [8, 16])]),
    'light_swarm': (1.4, 4.0, (0, 1.4, 0.2), 2.5, [('dash', [6, 12]), ('scatter', [8, 16])]),
    'ceiling_walker': (1.0, 4.5, (0, 1.4, 0.3), 2.4, [('freeze', [8, 16]), ('drop', [6, 12])]),
    'moon_scale': (2.0, 12.0, (0, 3.0, 0.5), 5.0, [('slam', [10, 18]), ('sweep', [10, 18])]),
    'moon_core': (2.5, 8.0, (0, 3.0, 0.5), 4.0, [('sweep', [8, 16]), ('rewind', [10, 18])]),
    'mirror_bearer': (0.9, 4.5, (0, 0.6, -0.6), 2.4, [('beam', [8, 16]), ('attack', [8, 14])]),
    'storm_ram': (0.9, 6.5, (0, 1.2, 1.0), 3.0, [('charge', [8, 16]), ('butt', [8, 14])]),
    'scorched_warden': (1.0, 5.0, (0, 1.9, 0.3), 2.8, [('attack', [8, 14]), ('leap', [10, 18])]),
    'reef_scuttler': (0.3, 3.4, (0, 0.35, 0.3), 2.0, [('attack', [6, 12])]),
    'forge_giant': (3.0, 16.0, (0, 6.0, 0.6), 7.0, [('hammer', [12, 22]), ('stomp', [12, 22]), ('hurt', [2, 5, 8])]),
    'rift_armor': (1.1, 6.0, (0, 2.05, -0.3), 2.8, [('swing', [8, 14])]),
    'rift_serpent': (1.3, 6.5, (0, 1.85, -0.3), 2.8, [('spit', [8, 14])]),
    'rift_wing': (1.6, 6.0, (0, 1.45, -0.6), 3.0, [('dive', [8, 14])]),
    'shade_strider': (1.7, 9.0, (0, 2.45, -0.45), 3.5, [('stomp', [8, 14]), ('fold', [8])]),
    'elder_sentinel': (1.2, 7.0, (0, 2.2, 0.5), 3.0, [('attack', [8, 14]), ('stomp', [8, 14])]),
    'elder_sentry': (1.2, 7.0, (0, 2.0, 0.4), 3.2, [('attack', [8, 14]), ('charge', [8, 14])]),
    'elder_thrall': (1.4, 7.0, (0, 2.2, 0.6), 3.2, [('attack', [8, 14]), ('shell_break', [8, 14])]),
    'fort_warlord': (1.5, 9.0, (0, 3.0, 0.6), 4.0, [('sweep', [8, 14]), ('leap', [10, 18])]),
    'founder': (1.7, 9.0, (0, 2.3, 0.5), 3.4, [('thrust', [8, 14]), ('sweep', [8, 14])]),
    'full_keeper': (2.3, 12.0, (0, 3.7, 0.6), 4.6, [('charge', [8, 14]), ('sweep', [8, 14])]),
    'heart_warden': (1.5, 9.0, (0, 3.0, 0.6), 4.0, [('claw', [8, 14]), ('lunge', [8, 14])]),
    'last_bellkeeper': (1.5, 9.0, (0, 3.0, 0.6), 4.0, [('slam', [8, 14]), ('wave', [8, 14])]),
    'pilgrim_eye': (3.2, 11.0, (0, 3.2, -0.6), 6.0, [('stare', [8, 14]), ('rain', [8, 14])]),
    'pilgrim_hand': (4.2, 13.0, (0, 5.2, 0.0), 6.0, [('slam', [8, 14]), ('scrape', [8, 14])]),
    'pilgrim_moon': (3.6, 12.0, (0, 3.2, -0.8), 6.0, [('pull', [8, 14]), ('sweep', [8, 14])]),
    'pilgrim_plume': (2.6, 8.5, (-0.8, 3.2, 0.0), 4.5, [('beat', [8, 14]), ('rain', [8, 14])]),
    'raiju': (1.8, 11.5, (0, 2.4, 1.2), 4.6, [('claw', [8, 14]), ('pounce_leap', [8, 14])]),
    'rewinder': (1.7, 9.0, (0, 3.1, 0.5), 4.0, [('slam', [8, 14]), ('sweep', [8, 14])]),
    'rope_hanger': (1.6, 6.0, (0, 1.65, -0.2), 2.8, [('pull', [8, 14])]),
    'shadow_embracer': (2.2, 11.0, (0, 3.3, -0.7), 4.0, [('grab', [8, 14]), ('throw', [8, 14])]),
    'nameless_shape': (0.8, 5.0, (0, 1.5, 0.3), 2.4, [('shoot', [8, 14])]),
    'past_shadow': (1.0, 6.0, (0, 1.8, 0.4), 2.8, [('mirror', [8, 14])]),
    'shadow_stitcher': (1.0, 6.0, (0, 1.8, 0.4), 2.8, [('reach', [8, 14]), ('attack', [8, 14])]),
    'temple_keeper': (1.5, 9.0, (0, 3.0, 0.6), 4.0, [('thrust', [8, 14]), ('whirl', [8, 14])]),
    'thunder_owl': (1.5, 8.0, (0, 2.5, 0.8), 3.5, [('dive', [8, 14]), ('strike', [8, 14])]),
    'tower_eye': (1.0, 8.5, (0, 1.7, 0.5), 3.0, [('stare', [8, 14]), ('rain', [8, 14])]),
    'tower_master': (24.0, 85.0, (0, 40.0, -2.0), 32.0, [('rake', [8, 14]), ('clap', [8, 14])]),
    'tower_moon': (1.5, 9.0, (0, 3.0, 0.6), 4.0, [('pull', [8, 14]), ('sweep', [8, 14])]),
    'waning_blade': (2.1, 9.0, (0, 3.2, 0.5), 3.0, [('slash', [8, 14]), ('thrust', [8, 14])]),
    'whalebone_captain': (1.5, 9.0, (0, 3.0, 0.6), 4.0, [('sweep', [8, 14]), ('slam', [8, 14]), ('hurt', [2, 5, 8])]),
    'lord_rib': (1.5, 9.0, (0, 3.0, 0.3), 4.0, [('attack', [8, 14])]),
    'lord_salt': (1.5, 11.0, (0, 2.5, 0.8), 5.0, [('attack', [8, 14]), ('closed', [6])]),
    'lord_storm': (1.3, 9.0, (0, 1.8, 0.8), 4.0, [('attack', [8, 14]), ('lure', [8])]),
    'ice_lord': (2.2, 16.0, (0, 3.2, 2.0), 6.0, [('swipe', [8, 14]), ('maul', [10, 18])]),
    'lord_ash': (2.0, 14.0, (0, 3.0, 1.0), 6.0, [('attack', [8, 14])]),
    'lava_wyrm': (3.0, 16.0, (0, 6.5, 0.8), 7.0, [('bite', [8, 14]), ('lash', [10, 18]), ('hurt', [2, 5, 8])]),
    'ember_keeper': (0.8, 4.0, (0, 1.5, 0.3), 2.4, [('telegraph', [8, 16]), ('heat', [10, 18])]),
    'rock_boar': (0.8, 6.0, (0, 1.0, 1.2), 3.0, [('charge', [8, 16]), ('gore', [8, 14])]),
    'bone_lancer': (1.3, 7.0, (0, 2.2, 0.8), 3.4, [('charge', [8, 16]), ('sweep', [10, 18])]),
    'crystal_lizard': (1.6, 15.0, (0, 1.6, 1.8), 6.0, [('bite', [6, 12]), ('hurt', [2, 5]), ('fidget', [10, 32])]),
    'bone_centipede': (1.6, 18.0, (0, 2.4, 2.5), 7.0, [('bite', [6, 12]), ('sweep', [10, 18]), ('hurt', [2, 5]), ('fidget', [14, 34])]),
    'geode_golem': (1.6, 8.0, (0, 2.6, 0.4), 3.6, [('punch', [8, 14]), ('pound', [12, 20]), ('hurt', [2, 5]), ('death', [16, 34, 50]), ('fidget', [10, 36])]),
    'pit_foreman': (1.2, 6.5, (0, 2.2, 0.3), 3.2, [('slam', [10, 20]), ('sweep', [8, 16])]),
    'ash_lizard': (0.9, 8.0, (0, 1.0, 2.0), 4.0, [('bite', [6, 12]), ('sweep', [10, 18])]),
    'lava_toad': (0.9, 6.0, (0, 1.2, 0.8), 3.0, [('tongue', [8, 14]), ('erupt', [10, 20])]),
    'ash_trail': (0.35, 3.4, (0, 0.3, 0.4), 1.8, [('attack', [5, 10, 16]), ('reveal', [8])]),
    'backfire': (1.3, 4.6, (0, 1.4, 0), 2.6, [('throw', [6, 12, 18])]),
    'bandit': (1.0, 4.4, (0, 1.6, 0), 2.4, [('swing', [6, 12])]),
    'bandit_archer': (1.0, 4.4, (0, 1.6, 0), 2.4, [('shoot', [6, 12])]),
    'bandit_chief': (1.2, 5.4, (0, 2.0, 0), 2.8, [('sweep', [6, 12]), ('shout', [8])]),
    'soot_child': (0.35, 2.6, (0, 0.45, 0.3), 1.8, [('attack', [3, 6, 9])]),
    'heartbeat_mimic': (0.6, 3.6, (0, 0.8, 0.4), 2.0, [('lure', [6, 12]), ('bite', [6, 12])]),
    'core_shard': (1.6, 7.0, (0, 2.4, 0), 4.0, []),
    'fallen_plume': (1.6, 7.5, (0, 2.6, 0.2), 3.6, [('volley', [8, 16])]),
    'plume_warden': (1.4, 7.5, (0, 2.2, 0.5), 4.0, [('charge', [8, 16])]),
}
# 淵・雲の描き手の敵は y 20 より下で消えるので、y 100 の台で撮る
HIGH = {'circuit_stake', 'net_caster', 'pilgrim_eye', 'pilgrim_hand', 'pilgrim_moon', 'pilgrim_plume', 'mist_bird', 'lamp_eater', 'light_swarm', 'ceiling_walker', 'moon_scale', 'moon_core', 'mirror_bearer', 'bell_mourner', 'lamp_moth', 'lamp_eye', 'ash_striker', 'backfire', 'ash_trail', 'soot_child', 'heartbeat_mimic', 'core_shard', 'fallen_plume', 'plume_warden', 'rift_armor', 'rift_serpent', 'rift_wing', 'shade_strider', 'founder', 'last_bellkeeper', 'heart_warden', 'pilgrim_eye', 'pilgrim_hand', 'pilgrim_moon', 'pilgrim_plume', 'rewinder', 'tower_eye', 'tower_master', 'tower_moon'}

HEAD = """world shots flat
size 1280 720
timeout 1500
render 8
clouds off
wait 40
cmd skyabyss playtest skip opening
wait 40
cmd skyabyss cinematic stop
close
cmd weather clear
cmd gamemode spectator
cmd fill -30 -61 -30 30 -61 30 minecraft:calcite destroy
fov 50
hud off
chat clear
"""


LIT = {'shadow_stitcher'}  # light blocks so the body shows (hidden in the dark)


def cam(tx, ty, tz, yaw, pitch, d):
    dx, dz = -math.sin(math.radians(yaw)), math.cos(math.radians(yaw))
    cp = math.cos(math.radians(pitch))
    x, z = tx - dx * d * cp, tz - dz * d * cp
    y = ty + d * math.sin(math.radians(pitch)) - 1.62
    return f'camera minecraft:overworld {x:.2f} {y:.2f} {z:.2f} {yaw} {pitch}'


def mob(n):
    hc, d, (hx, hy, hz), hd, anims = SPEC[n][:5]
    nbt = SPEC[n][5] if len(SPEC[n]) > 5 else ''  # 足す NBT（砂潜りは Buried:0b で地上に出す）
    F = 100.0 if n in HIGH else -60.0
    o = ([f'cmd fill -6 {int(F) - 1} -6 6 {int(F) - 1} 6 minecraft:calcite'] if n in HIGH else []) + (
        [f'cmd fill -3 {int(F)} -3 3 {int(F) + 3} 3 minecraft:light[level=15]'] if n in LIT else []) + [
         f'cmd kill @e[type=!minecraft:player,distance=..60]',
         f'cmd summon skyabyss:{n} 0 {F:.0f} 0 {{NoAI:1b,{nbt}Rotation:[0f,0f],PersistenceRequired:1b,Tags:["anim"]}}',
         'cmd time set 6000', cam(0, F + hc, 0, 140, 12, d), 'waitchunks', 'wait 80', 'chat clear', f'shot {n}_day_front',
         cam(0, F + hc, 0, -90, 6, d), 'wait 20', f'shot {n}_day_side',
         cam(0, F + hc, 0, 90, 6, d), 'wait 20', f'shot {n}_day_side2',
         cam(0, F + hc, 0, 40, 12, d), 'wait 20', f'shot {n}_day_back',
         cam(hx, F + hy, hz, 150, 8, hd), 'wait 20', f'shot {n}_day_head',
         cam(0, F + hc, 0, -90, 6, d), 'wait 20']
    for a, ticks in anims:
        o.append(f'cmd skyabyss dev anim @e[tag=anim] {a}')
        t0 = 0
        for t in ticks:
            o += [f'wait {t - t0}', f'shot {n}_{a}_{t:02d}']
            t0 = t
        o.append('wait 30')
    o += ['cmd time set 18000', cam(0, F + hc, 0, 140, 12, d), 'wait 40', f'shot {n}_night_front']
    return o


def flared(n, F=-60.0):
    """燃え上がった姿（灰被りの仲間。NBT Flared:1b と BurnLeft — 無いと 1 tick で燃え尽きる）。絵は <名前>_flared_<向き>"""
    hc, d = SPEC[n][0], SPEC[n][1]
    return ['cmd kill @e[type=!minecraft:player,distance=..60]', 'cmd time set 6000',
            f'cmd summon skyabyss:{n} 0 {F:.0f} 0 {{NoAI:1b,Flared:1b,BurnLeft:1200,Rotation:[0f,0f],PersistenceRequired:1b,Tags:["anim"]}}',
            cam(0, F + hc, 0, 140, 12, d), 'wait 20', f'shot {n}_flared_front',
            cam(0, F + hc, 0, 40, 12, d), 'wait 10', f'shot {n}_flared_back',
            'cmd time set 18000', cam(0, F + hc, 0, 140, 12, d), 'wait 20', f'shot {n}_flared_night']


def forms(n, F=100.0):
    """段の形 1・2・3 を並べて撮る（雲・月・深淵 B の敵。summon の NBT abyss_stage で形を決める。雲の敵は y 20 より下で消えるので y 100 の台で）。
    絵の名前は <名前>_form<k>_front / _side"""
    hc, d = SPEC[n][0], SPEC[n][1]
    o = [f'cmd fill -6 {int(F) - 1} -6 6 {int(F) - 1} 6 minecraft:calcite', 'cmd time set 6000']
    for k in (1, 2, 3):
        o += ['cmd tp @e[type=!minecraft:player,distance=..40] 0 -300 0', 'wait 10',  # kill だと砕ける欠片が次の絵に写るので遠くへ飛ばす
              f'cmd summon skyabyss:{n} 0 {F:.0f} 0 {{NoAI:1b,abyss_stage:{k},abyss_y:{F:.0f}d,Rotation:[0f,0f],PersistenceRequired:1b}}',
              cam(0, F + hc, 0, 140, 12, d), 'waitchunks', 'wait 40', f'shot {n}_form{k}_front',
              cam(0, F + hc, 0, -90, 6, d), 'wait 20', f'shot {n}_form{k}_side']
    return o


if __name__ == '__main__':
    # 名前の頭に forms: を付けると段の形 1〜3 を撮る（例: forms:mist_bird）。flare: は燃え上がった姿（灰被りの仲間）
    out, names = sys.argv[1], sys.argv[2:]
    body = [f'# 箱の模型を撮る（tools/models/mob/mob_shots.py が書いた）: {" ".join(names)}', HEAD.rstrip()]
    for n in names:
        body += forms(n[6:]) if n.startswith('forms:') else (flared(n[6:]) if n.startswith('flare:') else mob(n))
    body.append('quit')
    Path(out).write_text('\n'.join(body) + '\n', encoding='utf-8')
    print(out, len(body))
