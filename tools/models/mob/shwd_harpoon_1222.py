# -*- coding: utf-8 -*-
"""潮の番人の銛（12/22）。12/04 にメッシュへ作り直したときに抜けていた右手の武器を、受け口 socket_main の部品として作る。

  python -I tools/models/mob/shwd_harpoon_1222.py <出力.bbmodel>
出力は Blockbench で開いて手で直し、`lordmesh.py shore_warden make <体の正本>,<書き出し> <作業>` に渡す（取り込みで体と別のメッシュに分かれる）。
長い軸は受け口の +Y（穂先）。拳（前腕の骨）の中心を通り、休みで斜め前へ立つように 35° 起こし、石突きは脚に当たらないよう外へ開く。
形: 曲がった流木の柄・縄の握り・石突きの巻貝・口金から芽吹く珊瑚・骨の大きな穂と左右二段の返し・柄の藤壺・縄の端の真珠。
"""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'audit'))
import meshkit as K  # noqa: E402
import shwd_gen as G  # noqa: E402

B = 'socket_main'


def P(*a):
    return np.array(a, float)


def rx(a):
    """geo の X 回転（+ で垂れた腕が +Z へ）"""
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    return np.array([[1, 0, 0], [0, c, s], [0, -s, c]])


PIV = G.PIV[B]
FIST = PIV
O = FIST      # 受け口の支点は拳の中心（12/22 に前腕の内側から移した。手首を回しても銛が手から離れない）


TILT, YAW = 35.0, 9.0


def local(X):
    """受け口の座標 → 銛の局所（横 u, 長さ v, 厚み w）。塗りが使う"""
    c, s = math.cos(math.radians(YAW)), math.sin(math.radians(YAW))
    return (np.asarray(X, float) - O) @ (rx(TILT) @ np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]]))


def parts(tilt=TILT, yaw=YAW):
    """局所の (横 u, 長さ v, 厚み w) → 受け口の座標"""
    T = rx(tilt)
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    Y = np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]])

    def q(u, v, w=0.0):
        return O + T @ (Y @ P(u, v, w))
    up = T @ (Y @ P(0, 0, 1))
    side = T @ (Y @ P(1, 0, 0))
    out = []

    def tube(nm, mat, pts, rad, n=6, **kw):
        out.append(K.tube(nm, B, mat, [q(*p) for p in pts], rad, n, **{**dict(up=up), **kw}))
    # 柄: 少し曲がった流木。節の所で太る
    tube('hp_shaft', 'wd', [(0.3, -13.5, 0.2), (0.0, -7, 0), (0, 0, 0), (-0.35, 7, 0.15), (-0.1, 14, 0), (0, 19.5, 0)], [0.85, 0.95, 0.9, 1.15, 0.9, 1.05], 6)
    tube('hp_knot', 'wd', [(-0.9, 6.6, 0.3), (-2.3, 8.2, 0.8)], [0.65, 0.4], 5)
    # 縄の握り（拳の上下に見える）と、巻き終わりの垂れた端・真珠
    for j, (a, b) in enumerate(((-4.6, -2.0), (2.0, 5.0))):
        tube('hp_rope%d' % j, 'rp', [(0, a, 0), (0, (a + b) / 2, 0), (0, b, 0)], [1.35, 1.6, 1.35], 7)
    tube('hp_cord', 'rp', [(0.6, 4.4, 0.8), (1.9, 3.2, 1.7), (2.2, 0.8, 2.3)], [0.42, 0.4, 0.34], 5)
    out.append(K.blob('hp_pearl', B, 'gl', q(2.25, -0.1, 2.4), [0.85, 0.85, 0.85], 6, 4))
    # 石突き: 巻貝
    tube('hp_butt', 'cn', [(0.3, -12.4, 0.2), (0.35, -14.2, 0.25), (0.45, -16.4, 0.3), (0.5, -18.6, 0.35)], [1.2, 1.75, 1.1, 0.0], 7, tip1=True)
    # 口金: 錆びた鉄の輪 2 つ
    tube('hp_iron', 'fe', [(0, 17.0, 0), (0, 18.2, 0), (0, 20.2, 0), (0, 21.6, 0)], [1.5, 1.8, 1.55, 1.9], 6)
    # 珊瑚: 口金の下から左右へ芽吹く（左右で長さを変える）
    for sg, ln in ((1, 1.0), (-1, 0.78)):
        s_ = 'l' if sg > 0 else 'r'
        tube('hp_coral_' + s_, 'co', [(sg * 0.6, 15.4, 0), (sg * 2.6 * ln, 17.2, 0.2), (sg * 3.6 * ln, 20.4 * (0.5 + 0.5 * ln) + 0.4, 0.4)], [0.8, 0.65, 0.0], 5, tip1=True)
        tube('hp_twig_' + s_, 'co', [(sg * 2.2 * ln, 16.8, 0.2), (sg * 4.4 * ln, 17.4, -0.5)], [0.55, 0.0], 5, tip1=True)
    # 藤壺
    for j, (u, v, w) in enumerate(((0.8, 11.0, 0.5), (-0.7, 12.6, -0.6), (0.6, -8.6, -0.7))):
        d = P(u, 0, w) / math.hypot(u, w)
        a = (u, v, w)
        b = (u + d[0] * 1.0, v + 0.2, w + d[2] * 1.0)
        tube('hp_barn%d' % j, 'bc', [a, b], [0.95, 0.6], 6, up=T @ (Y @ P(0, 1, 0)))
    # 穂: 厚みのある菱形の骨の刃
    def sec(v, hw, ht):
        return [q(hw, v, 0), q(0, v, ht), q(-hw, v, 0), q(0, v, -ht)]
    out.append(K.loft('hp_blade', B, 'cn', [sec(20.6, 1.3, 1.1), sec(23.6, 2.5, 1.25), sec(27.6, 2.0, 1.05), sec(32.0, 1.15, 0.7)], tip1=q(0, 36.4, 0)))
    # 返し: 左右二段。下が大きく、先は後ろ外へ反る
    for sg in (1, -1):
        s_ = 'l' if sg > 0 else 'r'
        for j, (v, w_, ln) in enumerate(((24.6, 5.0, 4.8), (29.0, 3.5, 3.6))):
            tube('hp_barb%d_%s' % (j, s_), 'cn', [(sg * 0.6, v, 0), (sg * w_ * 0.72, v - ln * 0.32, 0), (sg * w_, v - ln, 0)], [1.15 - 0.2 * j, 0.8 - 0.12 * j, 0.0], 4, tip1=True, flat=0.62, up=up)
    return out


if __name__ == '__main__':
    p = parts()
    K.to_bb(p, G.skeleton(), Path(sys.argv[1]), name='shore_warden_harpoon')
    print(len(p), 'parts', sum(len(x.F) for x in p), 'faces')
