# -*- coding: utf-8 -*-
"""深淵の敵の「形 2 歪み・形 3 崩れ」の絵（doc 36 の 4.2: 模様は暗く、割れ目と発光が増える）。

絵のモジュールで:
    import meshstage
    TEX_STAGES = ('_s1', '_s2')
    painter_for = meshstage.staged(_painter_for, 'gl')   # 'gl' = 光る色の材質（その [0] を割れ目の色に使う）
lordmesh が painter_for(pal, 1)・painter_for(pal, 2) で _s1・_s2 の絵を同じ UV で焼く。段 0（None）は元の絵のまま。
"""
from __future__ import annotations

import numpy as np

DARK = (1.0, 0.86, 0.72)        # 段ごとの暗さ
PER = (None, 3.6, 2.3)          # 割れ目の間隔（小さいほど多い）


def staged(base, glow_key='gl', skip=('dk', 'wt', 'cw')):
    def painter_for(pal, stage=None):
        inner = base(pal)
        st = 0 if stage is None else int(stage)
        if st == 0:
            return inner
        g = pal[glow_key]
        gcol = np.array(g[0] if isinstance(g, (list, tuple)) and not np.isscalar(g[0]) else g)

        def paint(p, X, n, d, fi):
            rgba, glow = inner(p, X, n, d, fi)
            rgba = rgba.copy()
            keep = glow.copy()
            dark = np.clip(rgba[:, :3].astype(float) * DARK[st], 0, 255).astype(np.uint8)
            rgba[~keep, :3] = dark[~keep]
            if p.mat not in skip and p.mat != glow_key:
                u = X[:, 1] * 0.8 + X[:, 0] * 0.6 - X[:, 2] * 0.35
                v = X[:, 1] * 0.5 - X[:, 0] * 0.3 + X[:, 2] * 0.7
                per = PER[st]
                cr = (np.abs((u % per) - per / 2) < 0.16) & (np.abs((v % (per * 1.7)) - per * 0.85) < per * 0.45) & (d > 0.25)
                rgba[cr, :3] = gcol
                glow = glow | cr
            return rgba, glow
        return paint
    return painter_for
