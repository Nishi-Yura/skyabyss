# -*- coding: utf-8 -*-
"""師範（npc_training_master）の箱の模型（12/02、手順 1 のラフ。組 npc18）。
  python -I tools/models/mob/npc_training_master_final.py <出力フォルダ>
都と土地の町の訓練場の東屋に立つ老いた師範（doc 35・48。技の木の振り直し・職の間・木偶の打ち方を教える）。厳しいが面倒見のよい武人。
形: 肩の張った体 / 禿げ頭に白い髷と紅の鉢巻（結び目と短い端は後ろ）/ 横へはみ出す太い白眉と、顎の下へ少しだけ出る顎髭（頭が回っても胸に入らない長さ） / 生成りの稽古着を紅の襷で絞り、腕は肘から下が素肌と手首の晒 /
足首までの紺の袴（裾が広がる。脚の箱は消して足袋の先だけ。背に腰板）/ 右手に木刀を斜め前へ下げ、切っ先は床の近く（受け口 prop_r）。
色: 稽古着は生成り、袴は紺、差し色は襷と鉢巻の紅、木刀は明るい樫。光る所はない。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box  # noqa: E402
from ash_kit import draw, rod_x, rod_z  # noqa: E402
from npc_ember_kit import pivots, mir, pair, M, arm, face_box, run  # noqa: E402

NAME = 'npc_training_master'
PV = pivots(NAME)
MATS = {
    'sk': M('#7a4a2c', '#f2bc90', 'plain', 0.2),
    'gi': M('#7a7466', '#fffcf0', 'cloth', 0.25),
    'hk': M('#10162a', '#5868a0', 'cloth', 0.3),
    'ob': M('#0c0c10', '#3e3e4a', 'cloth', 0.3),
    'rd': M('#4a1210', '#e05a40', 'cloth', 0.3),
    'gr': M('#4a4844', '#f0ece4', 'hair', 0.4),
    'wd': M('#4a301a', '#e0b880', 'wood', 0.4),
    'gp': M('#140e0c', '#4a3a30', 'leather', 0.4),
    'tb': M('#8a8478', '#fffaf0', 'cloth', 0.2),
    'so': M('#2a1c10', '#8a6a44', 'wood', 0.4),
    'wr': M('#9a907c', '#fff8e8', 'cloth', 0.2),
}
P = {'s': '#e8b088', 'S': '#bc8460', 'W': '#f4f0e8', 'w': '#c8c2b8', 'e': '#1a1210', 'n': '#a8704c', 'l': '#6a3a2c',
     'g': '#a8a49c', 'G': '#7a766e', 'N': '#3a4670', 'R': '#b8402c', 'K': '#1a2038', 'k': '#2c365c'}

FACE = [
    'ssssssssssssssss',
    'ssssssssssssssss',
    'sssSSSSSSSSSSsss',
    'ssssssssssssssss',
    'ssssssssssssssss',
    'ssssssssssssssss',
    'ssssssssssssssss',
    'ssssssssssssssss',
    'gWWWWWssssWWWWWg',
    'gwSeeSssssSeeSwg',
    'gssssSsnnsSssssg',
    'gSsssssnnsssssSg',
    'gsWWWWWWWWWWWWsg',
    'gWWWWWlllllWWWWg',
    'gWWWWWWWWWWWWWWg',
    'GWWWWWWWWWWWWWWG',
]


def gray_from(top):
    return lambda x, y, w, h: ('G' if y == h - 1 or (x % 3 == 1 and y > top) else 'g') if y >= top else '.'


def head_parts():
    hd = face_box(FACE, P)
    draw(hd, 'south', gray_from(5), P)

    def side(x, y, w, h):
        # x = 0 が後ろ（east は後で返す）
        if 9 <= y <= 11 and 7 <= x <= 9:
            return 'S'
        if y >= 12 and x >= 11:
            return 'W'
        return gray_from(7)(x, y, w, h)
    draw(hd, 'west', lambda x, y, w, h: side(w - 1 - x, y, w, h), P)
    draw(hd, 'east', side, P)
    b = [hd]
    # 紅の鉢巻と後ろの結び目・短い端（肩に届かない）
    band = Box('band', 'head', [-4.15, 26.4, -4.15], [4.15, 27.6, 4.15], 'rd')
    b += [band,
          Box('band_knot', 'hairB', [-1.0, 26.2, 4.0], [1.0, 27.8, 4.9], 'rd'),
          rod_x('band_tail_a', 'hairB', (-0.6, 26.6, 4.5), (-1.0, 23.4, 5.6), 0.9, 0.5, 'rd'),
          rod_x('band_tail_b', 'hairB', (0.6, 26.6, 4.5), (1.1, 24.2, 5.8), 0.9, 0.5, 'rd')]
    # 白い髷（頭の上に前へ倒した小さな束）と元結
    b += [Box('knot_base', 'head', [-1.5, 29.4, -0.2], [1.5, 31.0, 3.4], 'gr'),
          Box('knot_tail', 'head', [-1.0, 30.6, -3.4], [1.0, 32.2, 0.8], 'gr'),
          Box('knot_end', 'head', [-1.3, 31.4, -3.9], [1.3, 32.6, -2.6], 'gr'),
          Box('knot_tie', 'head', [-1.6, 29.8, -0.5], [1.6, 31.4, 0.3], 'rd')]
    # 太い白眉（顔の横へはみ出す）
    b += pair([Box('brow_l', 'head', [0.6, 24.8, -4.6], [4.5, 26.0, -3.6], 'gr')], ('brow_l',))
    # 短い顎髭
    b += [Box('beard', 'head', [-2.4, 21.0, -4.6], [2.4, 23.0, -3.6], 'gr')]
    return b


def torso_parts():
    tw = 4.75
    t = Box('torso', 'body', [-tw, 11.6, -2.35], [tw, 21.8, 2.35], 'gi')

    def front(x, y, w, h):
        cx = w / 2 - 0.5
        # 左前の合わせ: 襟（紺の縁）が肩から帯の上へ V に下りる。内は素肌の胸
        k = (h - 3 - y) * (w / 2 - 2) / (h - 3)
        d = abs(x - cx) - k
        if y < h - 3:
            if -2 < d <= 0:
                return 'N'
            if d <= -2:
                return 's' if y < h * 0.45 else '.'
        return '.'
    draw(t, 'north', front, P)
    draw(t, 'south', lambda x, y, w, h: 'N' if y < 2 and 3 < x < w - 4 else '.', P)
    b = [t,
         Box('obi', 'body', [-4.95, 10.8, -2.55], [4.95, 12.8, 2.55], 'ob')]
    # 襷: 背は X、前は肩を越える帯
    b += [rod_z('tasuki_a', 'body', (-4.3, 21.2, 2.55), (4.3, 13.2, 2.55), 0.5, 1.0, 'rd'),
          rod_z('tasuki_b', 'body', (4.3, 21.2, 2.75), (-4.3, 13.2, 2.75), 0.5, 1.0, 'rd')]
    b += pair([Box('tas_sh_l', 'body', [2.6, 21.7, -2.6], [3.8, 22.1, 2.9], 'rd'),
               Box('tas_fr_l', 'body', [2.6, 18.6, -2.6], [3.8, 21.9, -2.3], 'rd')], ('tas_sh_l', 'tas_fr_l'))
    return b


def hakama():
    """足首までの紺の袴（裾の骨）。上は腰に沿い、下は広がる。脚の箱は無く、足袋の先だけ"""
    up = Box('hakama_up', 'hem', [-5.0, 6.0, -2.95], [5.0, 11.4, 2.95], 'hk')
    lo = Box('hakama_lo', 'hem', [-5.7, 0.7, -3.5], [5.7, 6.2, 3.5], 'hk')
    pleat = lambda x, y, w, h: 'K' if x % 4 == 1 else ('k' if x % 4 == 2 else '.')
    for bx in (up, lo):
        for f in ('north', 'south'):
            draw(bx, f, pleat, P)
    # 前の裂け目（左右の脚を分ける暗い筋）と裾の縁
    draw(lo, 'east', lambda x, y, w, h: 'K' if x == w // 2 else '.', P)
    draw(lo, 'west', lambda x, y, w, h: 'K' if x == w // 2 else '.', P)
    b = [up, lo,
         Box('himo', 'hem', [-5.1, 10.9, -3.05], [5.1, 11.5, 3.05], 'wr'),
         Box('himo_knot', 'hem', [-1.0, 9.6, -3.35], [1.0, 11.2, -2.95], 'wr'),
         # 背の腰板（生成りの縁）
         Box('koshiita', 'hem', [-3.0, 9.4, 2.9], [3.0, 12.8, 3.5], 'hk'),
         Box('koshiita_rim', 'hem', [-3.1, 9.2, 2.85], [3.1, 9.7, 3.55], 'wr')]
    ft = Box('foot_l', 'legL', [0.3, 0.3, -4.3], [3.6, 1.5, 0.8], 'tb')
    so = Box('sole_l', 'legL', [0.2, 0.0, -4.4], [3.7, 0.4, 0.9], 'so')
    b += pair([ft, so], ('foot_l', 'sole_l'))
    return b


def arms():
    b = []
    for s in ('L', 'R'):
        b += arm(PV, s, 'gi', 'sk', w=3.4, fore_mat='sk', cuff='wr')
    # 袖は襷で絞って肘の上で止める: 上腕の下に袖の折り返し
    for s, sg in (('L', 1), ('R', -1)):
        ex, ey, ez = PV['fore' + s]
        hx, hy, hz = PV['prop_' + s.lower()]
        cx = (ex + hx) / 2 + 0.6 * sg
        b.append(Box('roll_' + s.lower(), 'arm' + s, [cx - 1.9, ey - 1.2, ez - 1.5], [cx + 1.9, ey + 0.4, ez + 2.3], 'gi'))
    return b


def bokken():
    """右手に下げた木刀（受け口 prop_r）。柄は手の後ろ上、切っ先は前の床の近く"""
    ex, ey, ez = PV['foreR']
    hx, hy, hz = PV['prop_r']
    cx = (ex + hx) / 2 - 0.6
    c = (hy - 0.3, hz + 0.1)
    dy, dz = -0.898, -0.44

    def p(t):
        return (cx, c[0] + dy * t, c[1] + dz * t)
    return [rod_x('bk_grip', 'prop_r', p(-3.4), p(1.6), 1.0, 1.3, 'gp'),
            rod_x('bk_guard', 'prop_r', p(1.4), p(2.2), 2.4, 3.0, 'ob'),
            rod_x('bk_blade', 'prop_r', p(2.0), p(10.0), 1.0, 1.9, 'wd'),
            rod_x('bk_tip', 'prop_r', p(9.9), p(10.6), 0.7, 0.9, 'wd'),
            rod_x('bk_pommel', 'prop_r', p(-3.8), p(-3.3), 1.2, 1.5, 'wd')]


def model():
    return head_parts() + torso_parts() + hakama() + arms() + bokken()


if __name__ == '__main__':
    run(NAME, model(), MATS)
