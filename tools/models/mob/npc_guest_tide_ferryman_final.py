# -*- coding: utf-8 -*-
"""汐守の渡し守（npc_guest_tide_ferryman）の箱の模型（12/02、手順 1 のラフ。組 npc11）。
  python -I tools/models/mob/npc_guest_tide_ferryman_final.py <出力フォルダ>
汐守の港から都の岸へ日に何度も舟を出す年寄りの船頭（台詞 guest_tide_ferryman。「漕いでいるのが誰か、は聞かないでくれ」・難破船の舳先に自分の渡しの印）。前は -Z。
形: 後ろへ長く垂れる油布の雨帽子（前のつばは短く下がる）/ 膝下までの油布の長い外套（前は留め木）、背と左胸に渡しの印（輪に波）/
胸から腰へたすきに掛けた舫い綱と、左の腰に巻いた綱 / 黒いゴムの長靴 / 右手に先が前へ曲がった竿と、そこに吊るした渡しの灯 / 口の端に煙管。
顔は細めた目・白い太い眉・灰色のもみあげ・白い無精ひげ。渡し守 4 人のうち、雨帽子・灯の竿・煙管はこの人だけ。
色: 色あせた黄土の油布 / 紺の首巻きとズボン / 黒い長靴 / 撚った麻の綱。光る所は灯の中の青白い火（誰が漕ぐか分からない謎の色）だけ。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, seg  # noqa: E402
from ash_kit import draw  # noqa: E402
from npc_ember_kit import M, arm, legs, face_box, pair, pivots, run  # noqa: E402

NAME = 'npc_guest_tide_ferryman'
PV = pivots(NAME)

MATS = {
    'oc': M('#3a2a08', '#d8b04a', 'cloth', 0.3),     # 油布の黄土
    'nv': M('#0c1220', '#3e5878', 'cloth', 0.4),     # 紺
    'bt': M('#08080a', '#3a3a40', 'leather', 0.3),   # ゴムの長靴
    'rp': M('#3a2c18', '#c8a870', 'wood', 0.6),      # 麻の綱
    'lt': M('#1a100a', '#6a4a30', 'leather', 0.5),
    'sk': M('#5a3624', '#c8906a', 'plain', 0.2),
    'hr': M('#4a4a4c', '#c8c8c6', 'hair', 0.4),
    'wd': M('#1e140c', '#7a5a38', 'wood', 0.5),
    'ir': M('#101214', '#5a6268', 'metal', 0.4),
    'gl': M('#6ab8c8', '#f0ffff', 'plain', 0.2, glow=True),   # 灯の青白い火
}

P = {'g': '#8a8a88', 's': '#c08a64', 'd': '#8a5a40', 'W': '#e8e6e0', 'k': '#1a1210', 'G': '#6a6a68',
     'w': '#d0ccc4', 'm': '#4a2418', 'r': '#c86a58'}
FACE = [
    'gggggggggggggggg',
    'gGgggGggggGgggGg',
    'gssssssssssssssg',
    'gsWWWWssssWWWWsg',
    'gssdddssssdddssg',
    'gsdkkksssskkkdsg',
    'gsssddssssddsssg',
    'gGssssdssdssssGg',
    'gGGrssddddssrGGg',
    'gGGsdssssssdsGGg',
    'gGGGsmmmmmmsGGGg',
    'gGGGswwsswwsGGGg',
    'gGGwwwwwwwwwwGGg',
    'sGGwwwwwwwwwwGGs',
    'ssGGwwwwwwwwGGss',
    'sssGGGGGGGGGGsss',
]
MARKP = {'n': '#1a2a40', 'c': '#e8e0c8'}


def mark(cx, cy, r):
    """渡しの印: 輪の中に二本の波"""
    def fn(x, y, w, h):
        dx, dy = x - cx(w), y - cy(h)
        d2 = dx * dx + dy * dy
        if r * r - 2 * r <= d2 <= r * r + r:
            return 'n'
        if d2 < r * r - 2 * r and dy == (0 if (dx // 2) % 2 == 0 else 1):
            return 'n'
        return '.'
    return fn


def model():
    b = legs('nv', 'bt', boot_top=6.6)
    b += [Box('boot_cuff_l', 'legL', [-0.4, 6.0, -2.6], [4.3, 7.2, 2.5], 'bt')]
    torso = Box('torso', 'body', [-4.4, 11.4, -2.4], [4.4, 21.8, 2.4], 'oc')
    draw(torso, 'north', lambda x, y, w, h: 'k' if x in (w // 2 - 1, w // 2) else ('t' if x == w // 2 + 1 and y % 5 == 2 else '.'),
         {'k': '#4a3610', 't': '#2a1a0a'})
    skirt = Box('coat_skirt', 'hem', [-4.8, 4.0, -2.8], [4.8, 12.0, 2.8], 'oc')
    draw(skirt, 'north', lambda x, y, w, h: 'k' if x in (w // 2 - 1, w // 2) else ('k' if y >= h - 2 else '.'), {'k': '#4a3610'})
    for f in ('east', 'west'):
        draw(skirt, f, lambda x, y, w, h: 'k' if y >= h - 2 else '.', {'k': '#4a3610'})
    m = mark(lambda w: w // 2, lambda h: h // 2 - 1, 5)
    draw(skirt, 'south', lambda x, y, w, h: 'k' if y >= h - 2 else m(x, y, w, h), dict(MARKP, k='#4a3610'))
    chest = Box('chest_mark', 'body', [1.0, 17.6, -2.6], [3.8, 20.4, -2.4], 'oc', rim=False)
    draw(chest, 'north', mark(lambda w: w // 2, lambda h: h // 2, 2), MARKP)
    b += [torso, skirt, chest,
          Box('neckerchief', 'body', [-3.4, 20.6, -2.8], [3.4, 22.6, 2.8], 'nv'),
          Box('belt', 'body', [-4.7, 11.2, -2.7], [4.7, 12.4, 2.7], 'lt'),
          # 舫い綱: 前と背に、右肩から左腰へのたすき
          seg('rope_front', 'body', [-3.6, 21.2, -2.7], [4.0, 11.8, -2.7], 1.1, 1.0, 'rp'),
          seg('rope_back', 'body', [-3.6, 21.2, 2.7], [4.0, 11.8, 2.7], 1.1, 1.0, 'rp'),
          Box('rope_coil', 'body', [4.2, 8.4, -2.2], [5.6, 12.8, 2.2], 'rp'),
          Box('rope_coil_in', 'body', [5.4, 9.4, -1.2], [5.8, 11.8, 1.2], 'lt')]
    b += arm(PV, 'R', 'oc', 'sk', w=3.2, cuff='nv')
    b += arm(PV, 'L', 'oc', 'sk', w=3.2, cuff='nv')
    # 竿と渡しの灯（右手。先は前へ曲がって灯を吊る）
    hx, hy, hz = PV['prop_r']
    cx = (PV['foreR'][0] + hx) / 2 - 0.6
    b += [Box('pole', 'prop_r', [cx - 0.5, hy - 10.6, hz - 0.5], [cx + 0.5, hy + 16.4, hz + 0.5], 'wd'),
          Box('pole_arm', 'prop_r', [cx - 0.4, hy + 15.4, hz - 5.6], [cx + 0.4, hy + 16.2, hz + 0.2], 'wd'),
          Box('hook', 'prop_r', [cx - 0.2, hy + 13.8, hz - 4.9], [cx + 0.2, hy + 15.6, hz - 4.5], 'ir'),
          Box('lamp_cap', 'prop_r', [cx - 1.5, hy + 12.8, hz - 6.2], [cx + 1.5, hy + 14.0, hz - 3.2], 'ir'),
          Box('lamp_top', 'prop_r', [cx - 0.8, hy + 13.8, hz - 5.5], [cx + 0.8, hy + 14.4, hz - 3.9], 'ir'),
          Box('lamp_base', 'prop_r', [cx - 1.5, hy + 8.6, hz - 6.2], [cx + 1.5, hy + 9.6, hz - 3.2], 'ir')]
    glass = Box('lamp_glass', 'prop_r', [cx - 1.2, hy + 9.4, hz - 5.9], [cx + 1.2, hy + 13.0, hz - 3.5], 'gl')
    for f in ('north', 'south', 'east', 'west'):
        draw(glass, f, lambda x, y, w, h: 'f' if x in (0, w - 1) else '.', {'f': '#101214'})
    b.append(glass)
    # 頭: 顔・もみあげ・雨帽子・煙管
    b.append(face_box(FACE, P))
    b += [Box('hair_back', 'hairB', [-4.2, 22.6, 3.7], [4.2, 28.2, 4.3], 'hr'),
          Box('sideburn_l', 'head', [3.8, 22.8, -2.6], [4.3, 28.2, 3.8], 'hr'),
          Box('hat_crown', 'head', [-4.5, 28.4, -4.5], [4.5, 31.2, 4.5], 'oc'),
          Box('hat_top', 'head', [-3.5, 31.0, -3.5], [3.5, 32.0, 3.5], 'oc'),
          Box('hat_band', 'head', [-4.6, 28.4, -4.6], [4.6, 29.0, 4.6], 'lt'),
          Box('brim_front', 'head', [-5.4, 28.0, -7.0], [5.4, 28.7, -4.2], 'oc', rot=[-14, 0, 0], pivot=[0, 28.4, -4.2]),
          Box('brim_side_l', 'head', [4.2, 28.0, -4.6], [5.8, 28.7, 4.6], 'oc', rot=[0, 0, 14], pivot=[4.2, 28.4, 0]),
          Box('brim_back', 'hairB', [-5.4, 23.6, 4.3], [5.4, 28.9, 5.1], 'oc'),
          Box('brim_back_low', 'hairB', [-5.8, 21.4, 4.9], [5.8, 23.8, 5.7], 'oc'),
          Box('chin_tie_l', 'head', [3.9, 21.4, -1.0], [4.4, 28.2, 0.0], 'lt'),
          Box('pipe_stem', 'head', [-2.4, 23.9, -5.6], [-1.8, 24.4, -3.8], 'wd'),
          Box('pipe_bowl', 'head', [-2.7, 23.4, -6.6], [-1.5, 24.9, -5.4], 'wd')]
    return pair(b, ('boot_cuff_l', 'sideburn_l', 'brim_side_l', 'chin_tie_l'))


if __name__ == '__main__':
    run(NAME, model(), MATS)
