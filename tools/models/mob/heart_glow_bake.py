# -*- coding: utf-8 -*-
"""Re-bake the added-light glow textures of the storm and ember hearts after a lordmesh install
(lordmesh writes only _glowmask; the renderers of these two read <name>_glow.png: lit atlas colours x gain on black).

  python -I tools/models/mob/heart_glow_bake.py [storm] [ember]
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

TEX = Path(__file__).resolve().parents[3] / 'src/main/resources/assets/skyabyss/textures/lowpoly'
GAIN = {'storm_heart_p1': 0.8, 'storm_heart_p2': 0.8, 'storm_heart_p3': 0.8,
        'ember_heart_p1': 0.8, 'ember_heart_p2': 0.7, 'ember_heart_p3': 0.8}
for name, g in GAIN.items():
    if len(sys.argv) > 1 and name.split('_')[0] not in sys.argv[1:]:
        continue
    a = np.asarray(Image.open(TEX / (name + '.png')).convert('RGBA')).astype(float)
    m = np.asarray(Image.open(TEX / (name + '_glowmask.png')).convert('RGBA'))[..., 3] > 0
    out = np.zeros(a.shape, np.uint8)
    out[..., 3] = 255
    out[m, :3] = np.minimum(255, a[m, :3] * g).astype(np.uint8)
    Image.fromarray(out, 'RGBA').save(TEX / (name + '_glow.png'))
    print(name, 'glow baked', int(m.sum()), 'px')
