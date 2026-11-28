# -*- coding: utf-8 -*-
"""wild_ballspark_staff のコイルを、元の輪の中心の並びのまま、つながった四角い管として組み直す (2026-11-29)。
元のコイルは途中の頂点の付け替えで面の並びが崩れ、22 か所で切れていた (mesh_audit の open 88 / wind 44)。
  python -I coil_rebuild.py <work>/wild_ballspark_staff_mesh.json   → coil だけ差し替え (元は _mesh_orig.json)
取り込みは bbpass.py done wild_ballspark_staff <work> --edited --rebuilt coil (コイルの面は元の 1 色の帯の UV を貼る)。
"""
import json
import sys

import numpy as np

path = sys.argv[1]
meshes = json.load(open(path.replace('_mesh.json', '_mesh_orig.json'), encoding='utf-8'))
coil = [m for m in meshes if m['name'] == 'coil'][0]
V = np.array(coil['vertices'], float)
RINGS = 48
HALF = 0.44  # 断面の半分 (元の輪の一辺 0.88)
C = np.array([V[1 + 4 * r:5 + 4 * r].mean(0) for r in range(RINGS)])
axis = np.array([0.0, 0.0, 0.118])  # らせんの軸 (x, -, z)
verts, faces = [], []
for r in range(RINGS):
    t = C[min(r + 1, RINGS - 1)] - C[max(r - 1, 0)]
    t /= np.linalg.norm(t)
    out = np.array([C[r][0] - axis[0], 0.0, C[r][2] - axis[2]])
    out -= t * np.dot(out, t)
    out /= np.linalg.norm(out)
    b = np.cross(t, out)
    for su, sv in ((1, 1), (1, -1), (-1, -1), (-1, 1)):
        verts.append([round(float(x), 4) for x in C[r] + HALF * (su * out + sv * b)])
for r in range(RINGS - 1):
    a, n = 4 * r, 4 * (r + 1)
    for k in range(4):
        k2 = (k + 1) % 4
        faces.append([a + k, a + k2, n + k2, n + k])
faces.append([3, 2, 1, 0])
e = 4 * (RINGS - 1)
faces.append([e, e + 1, e + 2, e + 3])
# 外向きにそろえる (体積が負なら全部裏返す)
P = np.array(verts)
vol = sum(np.dot(P[f[0]], np.cross(P[f[k]], P[f[k + 1]])) for f in faces for k in range(1, len(f) - 1))
if vol < 0:
    faces = [f[::-1] for f in faces]
coil['vertices'], coil['faces'] = verts, faces
json.dump(meshes, open(path, 'w', encoding='utf-8'), separators=(',', ':'))
print('coil', len(verts), 'verts', len(faces), 'faces', 'volume', round(abs(vol) / 6, 2))
