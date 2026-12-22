# -*- coding: utf-8 -*-
"""Second pass of paint for the foes whose painter gives one flat tone per face (12/04 daytime painters).

`lordmesh.make` wraps such painters with `wrap()`. The colours, marks and glow of the old painter stay; every pixel only
moves up or down its own ramp: smooth light across a face, shade where parts meet, lit / dark edges, and hand-drawn strokes
of the material (bone grain, cloth folds, chipped stone ...). No noise, blur, dither or new colours.
Painters that already use skinkit are left alone. A module can say SKIN = {'mat': 'kind' or None} to choose, SKIN = None to opt out."""
import numpy as np

import skinkit as S

# '-' one step darker, '+' one step lighter. One character = one pixel (0.5 unit). Rows run along the part's length.
ART = {
    'bone': ['..............',
             '..-...........',
             '..-......+....',
             '..-......+....',
             '.........+....',
             '......-.......',
             '......-.......',
             '......-....--.',
             '...+..-....--.',
             '...+..........',
             '...+...-......',
             '..............',
             '.--........+..',
             '...........+..',
             '....-......+..',
             '....-.........'],
    'cloth': ['..-....+.....',
              '..-....+..-..',
              '..-....+..-..',
              '..-+...+..-..',
              '..-+......-..',
              '..-+...-..-..',
              '..-+...-.....',
              '...+...-....+',
              '.......-....+',
              '..-....-....+',
              '..-.........+',
              '..-.......-.+',
              '..-....+..-..',
              '..-....+..-..'],
    'stone': ['................',
              '..++............',
              '.+--......--....',
              '..-........--...',
              '............-...',
              '....--..........',
              '.....---........',
              '.......-....++..',
              '.......--..+--..',
              '................',
              '.--.............',
              '.-....++........',
              '.....+---.......',
              '......-.......--',
              '..............-.',
              '................'],
    'metal': ['................',
              '......+.........',
              '.....+..........',
              '....+.......--..',
              '............--..',
              '................',
              '..-........+....',
              '..........+.....',
              '.........+......',
              '........+...-...',
              '................',
              '...--...........',
              '...-........+...',
              '...........+....'],
    'hide': ['............',
             '..--........',
             '..---....+..',
             '...-....++..',
             '........+...',
             '....+.......',
             '...++....--.',
             '...+....---.',
             '.........-..',
             '.--.........',
             '..-....+....',
             '......++....'],
    'fur': ['.-........',
            '.-....+...',
            '..-...+...',
            '..-....+..',
            '......-...',
            '...+..-...',
            '...+...-..',
            '....+..-..',
            '-.........',
            '-.......+.',
            '.-......+.',
            '.........+'],
    'shell': ['............',
              '----....----',
              '++--------++',
              '....++++....',
              '............',
              '......-.....',
              '..----------',
              '--......++++',
              '++++++++....',
              '............',
              '...-........',
              '............'],
    'glass': ['..........',
              '......+...',
              '.....+....',
              '....+.....',
              '...+......',
              '..+....-..',
              '......-...',
              '.....-....',
              '..........',
              '..........'],
    'wood': ['..-......+..',
             '..-...-..+..',
             '..-...-.....',
             '......-..-..',
             '...+..-..-..',
             '...+.....-..',
             '...+..--.-..',
             '-.....--....',
             '-..-.....+..',
             '-..-.....+..'],
    'feather': ['-......+..',
                '.-....+...',
                '..-..+....',
                '...-+.....',
                '....-.....',
                '-......+..',
                '.-....+...',
                '...-.+....',
                '....-.....',
                '..........'],
    'plain': ['.'],
}
KIND = dict(bn='bone', ca='bone', cw='bone', sp='bone', pr='bone', co='stone', st='stone', rk='stone', bs='stone', bt='stone',
            cl='cloth', rb='cloth', cf='cloth', ms='hide', rg='cloth', rag='cloth', sh='shell', sk='hide', hd='hide', fl='hide', wt='plain',
            ir='metal', cu='metal', bz='metal', br='metal', gd='metal', au='metal', mt='metal', pl='metal', sv='metal', ar='metal', fe='metal',
            le='wood', lt='wood', wd='wood', fr='wood', cr='glass', cy='glass', ic='glass', qz='glass', fu='fur', sa='stone', sc='shell',
            wg='feather', ch='feather', tf='stone', dk='plain', ey='plain', gl='plain', bk='metal', mg='hide', mo='hide', oc='cloth', wh='feather')
_ART = {k: np.array([[{'-': -1, '+': 1}.get(c, 0) for c in r] for r in v]) for k, v in ART.items()}


def prepare(parts):
    return S.Skin(parts)


def _axes(p):
    """Length direction of the part, so that grain and folds run along limbs and robes."""
    Q = p.V - p.V.mean(0)
    w, v = np.linalg.eigh(Q.T @ Q)
    a = v[:, 2]
    if w[2] < 1.5 * w[1]:
        a = np.array([0.0, 1.0, 0.0])
    return a / np.linalg.norm(a)


def _strokes(kind, p, X, n):
    A = _ART[kind]
    a = p.__dict__.setdefault('_len_axis', _axes(p))
    v = a - n * (a @ n)
    if np.linalg.norm(v) < .35:
        v = np.array([0.0, 0, 1]) - n * n[2] if abs(n[2]) < .9 else np.array([1.0, 0, 0])
    v = v / np.linalg.norm(v)
    u = np.cross(n, v)
    h = sum(map(ord, p.name)) % 97  # each part starts at another place of the drawing
    i = np.floor((X @ v) * 2).astype(int) + h
    j = np.floor((X @ u) * 2).astype(int) + 5 * h + int(np.argmax(np.abs(n))) * 3
    return A[i % A.shape[0], j % A.shape[1]]


def wrap(paint, pal, sk, skin=None):
    skin = skin or {}
    ramps = {m: np.array(r, int) for m, r in pal.items() if isinstance(r, list) and len(r) >= 2 and np.ndim(r) == 2}
    order = [m for m in ramps if m not in ('gl', 'gl1', 'gl2')]

    def out(p, X, n, d, fi):
        col, glow = paint(p, X, n, d, fi)
        kind = skin.get(p.mat, KIND.get(p.mat, 'hide'))
        if kind is None:
            return col, glow
        col = np.array(col)
        flat = sk.level(p, X, fi, 5, ao_w=0, hgt=0, smooth=False) / 4
        soft = sk.level(p, X, fi, 5, ao_w=0, hgt=.16, smooth=True) / 4
        shift = np.clip(soft - flat, -.4, .4)
        ao = sk.ao(p, X)
        rim = d < .3
        lit = n[1] > .15
        stroke = _strokes(kind, p, X, n)
        if kind not in ('cloth', 'fur', 'feather', 'shell'):  # broad lit faces rest; marks gather in the shade and by the edges
            stroke = np.where((soft < .5) & (stroke < 0) | (d < 1.3), stroke, 0)
        todo = ~np.asarray(glow, bool) & (col[:, 3] > 0)
        for m in [p.mat] * (p.mat in ramps) + [m for m in order if m != p.mat]:
            if not todo.any():
                break
            R = ramps[m]
            hit = (col[:, None, :3].astype(int) == R[None]).all(-1)
            on = hit.any(1) & todo
            if not on.any():
                continue
            i = hit.argmax(1)
            k = len(R)
            v = i + shift * (k - 1) - 1.3 * ao * (k > 2) + stroke * (.9 if k > 2 else 0)
            v = np.where(rim, i + (.8 if lit else -1.0), v)
            col[on, :3] = R[np.clip(np.round(v), 0, k - 1).astype(int)][on]
            todo &= ~on
        return col, glow
    return out
