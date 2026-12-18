# -*- coding: utf-8 -*-
"""珊瑚憑き（coral_thrall）の箱の模型（12/02、手順 1 の設計ファイル）。
  python -I tools/models/mob/coral_thrall_final.py <出力フォルダ>
岩鯨の背の神殿の道中の敵。珊瑚に呑まれた溺れ人で、満ち潮のあいだは白い石の像になる。銛の突き（doc 08 §5.1・11.3）。
設計は前 -Z で書き、最後に zflip で前を +Z に返す（この敵は root が 180°。前のメッシュも頭と銛が +Z）。1 単位 = 1 画素。骨は今の geo のまま。
形: 細く前へかがんだ溺れ人・前へ突き出た細い頭骨と細い下あご・頭から左へ大きく枝分かれする鹿角のような珊瑚の冠（右は扇の珊瑚の板）・
左肩に盛り上がる珊瑚の瘤・だらりと長い左腕と鉤の指・右手は銛を握る拳（銛は別の模型 coral_spear / coral_spear_statue が受け口 socket_main に付く）。像のときだけ骨 statue_coral の珊瑚と藤壺。
色: 肌は水死の灰青 / 腰布と脛の巻き布は暗い青緑 / 珊瑚は紅と橙、扇は紫。光る所は眼窩の奥の 1 画素ずつ（doc 08 §11.3、溺れた目に残る海の光）だけ。
像の絵（coral_thrall_statue_F.png）は同じ UV のまま明るさから白い石へ置き換えて書く（光なし）。
"""
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mobkit import Box, mirror, build  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
BONES = ROOT / 'src/main/resources/assets/skyabyss/geo/entity/coral_thrall_lowpoly.geo.json'

MATS = {
    'sk': {'ramp': ['#252c35', '#2f3842', '#3a444f', '#45505c', '#515d69', '#5d6a76', '#6a7883', '#788690'], 'pat': 'plain', 'noise': 0.6},
    'rg': {'ramp': ['#141a19', '#1b2221', '#232b29', '#2b3532', '#343f3b', '#3d4945', '#47544f', '#515f59'], 'pat': 'cloth', 'noise': 0.6},
    'co': {'ramp': ['#4e1628', '#661e33', '#7e283e', '#963448', '#ad4252', '#c2535d', '#d4686a', '#e3807b'], 'pat': 'plain', 'noise': 0.5},
    'cp': {'ramp': ['#251a3c', '#2f214b', '#3a2a5b', '#46346b', '#533f7a', '#614b89', '#705897', '#7f66a4'], 'pat': 'plain', 'noise': 0.4},
    'bk': {'ramp': ['#07090b', '#0b0e11', '#0f1317', '#13181d', '#171d23', '#1b2229', '#1f272f', '#232c35'], 'pat': 'plain', 'noise': 0},
    'cl': {'ramp': ['#000000'] * 8, 'pat': 'clear'},
    # 銛（12/02）: 白く晒けた珊瑚の柄
    'sb': {'ramp': ['#8f8676', '#a09786', '#b0a796', '#bfb7a6', '#cdc6b6', '#d9d3c4', '#e4dfd2', '#eeeae0'], 'pat': 'plain', 'noise': 0.2},
}

P = {
    'k': '#07090b', 'd': '#252c35', 's': '#5d6a76', 'S': '#788690', 'h': '#98a6a8', 'H': '#bcc6c2',
    'r': '#7e283e', 'R': '#ad4252', 'c': '#d4686a', 'C': '#e9988c', 'o': '#c0602e', 'O': '#e08a45',
    'p': '#3a2a5b', 'P': '#614b89', 'q': '#8a74b0',
    't': '#1b2221', 'T': '#3d4945', 'w': '#b9b29a', 'W': '#e6e0c8',
    'e': '#9fe8e0', 'E': '#dcfbf7', 'n': '#534639', 'N': '#8a7866',
    'b': '#9a9682', 'B': '#c8c3ad',
}

# 頭骨の前（7 x 6）: 青白い顔・深い眼窩・鼻の穴・下の段は上の歯
SKULL_N = ['HHHHHHH', 'HkkHkkH', 'hkehekh', 'hhhkhhh', 'shhhhhs', 'kWkWkWk']
# 胸の前（8 x 7）: 浮いた肋と胸骨
CHEST_N = ['SSSSSSSS', 'hhhsshhh', 'dddssddd', 'hhhsshhh', 'dddssddd', 'sshsshss', 'ssssssss']  # 12/02 Blockbench: 下の肋骨の 2 つの塊が目に見えたので線に
# 背（8 x 7）: 背骨の節
CHEST_S = ['SSSSSSSS', 'shhshhhs', 'sdhsdhds', 'ssssdsss', 'sssshsss', 'ssssdsss', 'sssshsss']
# 腰布の垂れ（透ける板 5 x 6）
FLAP = ['TTTTT', 'TtTTt', 'TtTtT', 'tTt.T', '.T..t', '....T']
# 扇の珊瑚（透ける板 7 x 7。右の冠）
FAN = [
    '..P.q..',
    '.qPpPq.',
    'PpqPpPq',
    '.PpPpP.',
    '..pPp..',
    '...p...',
    '...p...',
]
# 珊瑚の枝の横（先に明るいポリプ）
BR = ['C', 'c', 'R', 'R', 'r', 'r', 'r', 'r']


def coral_branch(name, bone, base, h, w, rot, mat='co'):
    x, y, z = base
    return Box(name, bone, [x - w / 2, y, z - w / 2], [x + w / 2, y + h, z + w / 2], mat, rot=rot, pivot=[x, y, z],
               art={f: (['C' * int(round(w))] + ['c' * int(round(w))], P, '') for f in ('north', 'south', 'east', 'west')})


def thrall():
    b = [
        # ---- 脚（左。右は鏡）: 細い腿と脛、脛の巻き布、長い足
        Box('thigh_l', 'leg_l', [0.7, 7.0, -1.3], [3.5, 14.0, 1.3], 'sk'),
        Box('shin_l', 'leg_l', [0.9, 1.0, -1.1], [3.3, 7.4, 1.1], 'sk',
            art={'north': (['SSS', 'sss', 'sss', 'sss', 'sds', 'sss'], P, '')}),
        Box('wrap_l', 'leg_l', [0.6, 2.6, -1.4], [3.6, 5.2, 1.4], 'rg',
            art={f: (['TTT', 'ttt', 'TTT'], P, '') for f in ('north', 'south', 'east', 'west')}),
        Box('foot_l', 'leg_l', [0.4, 0.0, -3.4], [3.8, 1.4, 1.3], 'sk',
            art={'north': (['SdSd', 'kskk'], P, ''), 'up': (['sdsd', 'ssss', 'ssss', 'ssss', 'ssss'], P, '')}),
        # ---- 腰と腰布
        Box('pelvis', 'body', [-3.6, 11.4, -1.8], [3.6, 14.6, 2.0], 'rg',
            art={f: (['TTTTTTT', 'ttttttt', 'TtTTtTT'], P, '') for f in ('north', 'south')}),
        Box('flap_f', 'body', [-2.4, 6.4, -1.9], [2.4, 11.6, -1.9], 'cl', rim=False,
            art={'north': (FLAP, P, ''), 'south': ([ln[::-1] for ln in FLAP], P, '')}),
        Box('flap_b', 'body', [-2.8, 7.4, 2.1], [2.0, 11.6, 2.1], 'cl', rim=False,
            art={'north': (FLAP, P, ''), 'south': ([ln[::-1] for ln in FLAP], P, '')}),
        # ---- 胴: 細い腰からかがんだ胸（前へ傾ける）、浮いた肋
        Box('waist', 'body', [-2.8, 14.0, -1.4], [2.8, 18.4, 1.8], 'sk',
            art={'north': (['sssss', 'sssss', 'ssdss', 'sssss'], P, '')}),
        Box('chest', 'body', [-4.0, 17.6, -2.2], [4.0, 24.6, 2.4], 'sk', rot=[12, 0, 0], pivot=[0, 17.6, 0],
            art={'north': (CHEST_N, P, ''), 'south': (CHEST_S, P, '')}),
        Box('hunch', 'body', [-3.2, 22.6, 0.2], [3.2, 25.4, 3.0], 'sk', rot=[12, 0, 0], pivot=[0, 17.6, 0],
            art={'up': (['sssdsss', 'ssshsss', 'sssdsss'], P, '')}),
        Box('neck', 'body', [-1.1, 23.6, -3.6], [1.1, 26.6, -0.6], 'sk', rot=[34, 0, 0], pivot=[0, 24.0, -1.6]),
        # ---- 頭: 前へ突き出た細い頭骨・細い下あご・眉の張り
        Box('skull', 'head', [-3.5, 26.0, -7.2], [3.5, 32.0, -1.4], 'sk',
            art={'north': (SKULL_N, P, 'e'), 'east': (['SSSSSS', 'ssssss', 'dddsss', 'sdssss', 'ssssss', 'kdssss'], P, ''),
                 'west': (['SSSSSS', 'ssssss', 'sssddd', 'ssssds', 'ssssss', 'ssssdk'], P, '')}),
        Box('brow', 'head', [-3.8, 30.8, -7.7], [3.8, 31.8, -6.6], 'sk', art={'north': (['HHHHHHHH'], P, ''), 'up': (['SSSSSSSS'], P, '')}),
        Box('jaw', 'head', [-2.6, 24.2, -6.9], [2.6, 25.8, -3.0], 'sk',
            art={'north': (['WhWhW', 'shhhs'], P, ''), 'up': (['WWWWW', 'kkkkk', 'kkkkk', 'kkkkk'], P, '')}),
        Box('mouth', 'head', [-2.2, 25.6, -6.6], [2.2, 26.2, -3.2], 'bk'),
        # ---- 珊瑚の冠: 頭の上の根、左へ大きく枝分かれ（鹿角）、右は扇の板
        Box('crown_base', 'head', [-2.6, 31.6, -5.4], [2.0, 32.6, -2.2], 'co',
            art={f: (['cRcRc'], P, '') for f in ('north', 'south')}),
        Box('crown_knob', 'head', [0.4, 31.6, -6.6], [2.4, 33.2, -5.0], 'co', art={'up': (['Cc', 'cR'], P, '')}),
        coral_branch('cor_l1', 'head', [-2.0, 32.0, -4.0], 7.0, 1.6, [0, 0, 28]),
        coral_branch('cor_l1a', 'head', [-4.6, 36.4, -4.0], 4.0, 1.2, [0, 0, 62]),
        coral_branch('cor_l1b', 'head', [-4.8, 37.0, -4.0], 4.6, 1.2, [0, 0, 8]),
        coral_branch('cor_l2', 'head', [-1.0, 32.2, -2.4], 5.0, 1.2, [-30, 0, 14]),
        coral_branch('cor_l2a', 'head', [-2.2, 36.2, 0.0], 3.0, 1.0, [-60, 0, 30], 'co'),
        coral_branch('cor_r1', 'head', [1.6, 32.0, -4.6], 3.6, 1.2, [0, 0, -20]),
        Box('fan_r', 'head', [2.0, 33.4, -3.8], [2.0, 40.4, 3.2], 'cl', rim=False, rot=[0, 0, -18], pivot=[2.0, 33.4, -3.6],
            art={'east': (FAN, P, ''), 'west': ([ln[::-1] for ln in FAN], P, '')}),
        # ---- 腕（右）: 上腕・前腕（休みで前へ 70°）・銛を握る手
        Box('uparm_r', 'arm_r', [-6.0, 16.4, -1.2], [-3.4, 24.6, 1.4], 'sk',
            art={'north': (['SSS', 'sss', 'sds', 'sss', 'ssd'], P, '')}),
        Box('band_r', 'arm_r', [-6.3, 19.0, -1.5], [-3.1, 20.6, 1.7], 'rg', art={f: (['TtTt', 'tTtT'], P, '') for f in ('north', 'south', 'east', 'west')}),
        Box('forearm_r_b', 'forearm_r', [-5.0, 11.4, -2.4], [-2.6, 16.6, 0.6], 'sk'),
        Box('barn_r', 'forearm_r', [-5.4, 12.0, -1.2], [-4.6, 14.4, 0.2], 'sk',
            art={'west': (['Bb', 'bk', 'Bb'], P, '')}),
        Box('hand_r', 'forearm_r', [-5.3, 9.8, -4.0], [-2.3, 12.8, -1.0], 'sk',
            art={'north': (['SSS', 'dsd'], P, ''), 'east': (['sss', 'dsd'], P, ''), 'west': (['sss', 'dsd'], P, '')}),
        # ---- 腕（左）: 肩の珊瑚の瘤、だらりと長い前腕、鉤の指
        Box('uparm_l', 'arm_l', [3.4, 16.4, -1.2], [6.0, 24.6, 1.4], 'sk'),
        Box('shoulder_coral', 'arm_l', [3.0, 23.2, -2.2], [7.6, 26.4, 2.4], 'co',
            art={'up': (['cCcRc', 'RcrcR', 'cRCrc', 'rcRcr', 'cRcrc'], P, ''),
                 'north': (['cCRcC', 'RrcRr', 'rrrrr'], P, ''), 'south': (['CcRCc', 'rRcrR', 'rrrrr'], P, ''),
                 'east': (['CcRCc', 'rRcrR', 'rrrrr'], P, '')}),
        Box('sh_cor_1', 'arm_l', [5.6, 25.6, -0.4], [6.8, 29.0, 0.8], 'co', rot=[0, 0, -18], pivot=[6.2, 25.6, 0.2],
            art={f: (['C', 'c', 'R', 'r'], P, '') for f in ('north', 'south', 'east', 'west')}),
        Box('sh_cor_2', 'arm_l', [4.4, 25.4, -1.8], [5.4, 27.6, -0.8], 'co', rot=[-14, 0, 0], pivot=[4.9, 25.4, -1.3],
            art={f: (['C', 'c', 'r'], P, '') for f in ('north', 'south', 'east', 'west')}),
        Box('forearm_l_b', 'forearm_l', [3.8, 4.4, -1.1], [5.8, 16.6, 1.1], 'sk',
            art={'north': (['SS', 'ss', 'ss', 'ss', 'ss', 'ds', 'ss', 'ss', 'ss', 'ss', 'ss', 'ss'], P, '')}),
        Box('hand_l', 'forearm_l', [3.6, 2.6, -1.4], [6.0, 4.8, 1.4], 'sk'),
        Box('claws_l', 'forearm_l', [3.6, 0.6, -1.4], [6.0, 2.8, 1.4], 'cl', rim=False,
            art={f: (['S.S', 'S.S', 'W.W'], P, '') for f in ('north', 'south', 'east', 'west')}),
        # ---- 像のときだけの珊瑚と藤壺（骨 statue_coral）
        Box('st_back', 'statue_coral', [-3.6, 18.0, 2.0], [3.0, 23.6, 4.4], 'co', rot=[12, 0, 0], pivot=[0, 17.6, 0],
            art={'south': (['cRcCcRc', 'rcRrcRr', 'RrcrRcr', 'rbBrrbr', 'rrrbrrr', 'rrrrrrr'], P, '')}),
        Box('st_back_br', 'statue_coral', [-2.4, 23.0, 3.0], [-1.2, 29.0, 4.2], 'co', rot=[-24, 0, 12], pivot=[-1.8, 23.0, 3.6],
            art={f: (BR[:6], P, '') for f in ('north', 'south', 'east', 'west')}),
        Box('st_back_br2', 'statue_coral', [1.0, 22.4, 3.0], [2.0, 26.6, 4.0], 'co', rot=[-30, 0, -20], pivot=[1.5, 22.4, 3.5],
            art={f: (BR[:4], P, '') for f in ('north', 'south', 'east', 'west')}),
        Box('st_chest', 'statue_coral', [0.6, 19.0, -2.9], [3.6, 21.6, -1.6], 'sk', rot=[12, 0, 0], pivot=[0, 17.6, 0],
            art={'north': (['BbBb', 'bkbk', 'BbBb'], P, '')}),
        Box('st_sh_r', 'statue_coral', [-6.6, 24.2, -1.6], [-3.2, 26.4, 1.8], 'co',
            art={'up': (['cRcR', 'RcRc', 'cRcR', 'RcRc'], P, ''), 'north': (['cRcR', 'rrrr'], P, '')}),
        Box('st_hip', 'statue_coral', [-4.0, 12.0, -1.0], [-3.2, 14.6, 2.0], 'co'),
    ]
    by = {x.name: x for x in b}
    for src, (nm, bone) in {'thigh_l': ('thigh_r', 'leg_r'), 'shin_l': ('shin_r', 'leg_r'), 'wrap_l': ('wrap_r', 'leg_r'),
                            'foot_l': ('foot_r', 'leg_r')}.items():
        b.append(mirror(by[src], nm, bone))
    return b


def zflip(boxes):
    """前後を返す（z を反転）。北と南の面を入れ替え、東西の面の絵は左右、上下の面の絵は行の順を返す（rib_archer_final と同じ）"""
    sw = {'north': 'south', 'south': 'north'}
    for x in boxes:
        x.frm, x.to = [x.frm[0], x.frm[1], -x.to[2]], [x.to[0], x.to[1], -x.frm[2]]
        if x.pivot is not None:
            x.pivot = [x.pivot[0], x.pivot[1], -x.pivot[2]]
        if x.rot is not None:
            x.rot = [-x.rot[0], -x.rot[1], x.rot[2]]
        art = {}
        for f, (lines, pal, gl) in x.art.items():
            if f in ('east', 'west'):
                lines = [ln[::-1] for ln in lines]
            elif f in ('up', 'down'):
                lines = lines[::-1]
            else:
                lines = [ln[::-1] for ln in lines]
            art[sw.get(f, f)] = (lines, pal, gl)
        x.art = art
        x.tiles = [(tuple(sw.get(f, f) for f in fs), ln, pal, g, y0) for fs, ln, pal, g, y0 in x.tiles]
    return boxes


# 銛 coral_spear（12/02 清書で箱にして socket_main へ組み込む。前の別メッシュ lowpoly/coral_spear.json は技の小道具 AttackProps が使うので残す）。
# 座標は受け口の支点からで、長い軸は +Y（前のメッシュと同じ: -12 が石突き、+26 が穂先）。握りの中心は支点 = 右の拳の中心。
# 形: 白く晒けた珊瑚の枝の柄（節ごとに赤い珊瑚の輪と、左右へ交互に出る小枝の芽）・穂は赤い珊瑚の三叉（真ん中が長く、先は白い）。
# 潮の番人の銛（流木の柄・鉄の口金・骨の返しの穂）と形を分ける。
SPEAR_PIV = (-3.75, 11.5, 2.5)


def coral_spear():
    px, py, pz = SPEAR_PIV

    def bx(name, mat, a, b, **kw):
        if kw.get('pivot') is not None:
            q = kw['pivot']
            kw['pivot'] = [px + q[0], py + q[1], pz + q[2]]
        return Box(name, 'socket_main', [px + a[0], py + a[1], pz + a[2]], [px + b[0], py + b[1], pz + b[2]], mat, **kw)
    out = [
        bx('sp_shaft', 'sb', (-0.7, -11.0, -0.7), (0.7, 18.0, 0.7)),
        bx('sp_butt', 'co', (-1.0, -12.0, -1.0), (1.0, -10.0, 1.0)),
    ]
    # 節の赤い輪（握りの上下と穂の下）
    for i, y in enumerate((-6.0, 4.0, 11.0)):
        out.append(bx(f'sp_node{i}', 'co', (-1.0, y, -1.0), (1.0, y + 1.0, 1.0)))
    # 小枝の芽（左右へ交互。根は柄に沈める）
    for i, (y, sd) in enumerate(((-3.0, 1), (7.0, -1), (13.0, 1))):
        ang = -50 if i == 1 else sd * 35   # 12/02 Blockbench: 真ん中の芽だけ上へ立てる
        out.append(bx(f'sp_bud{i}', 'sb', (0.0, y, -0.4), (sd * 2.6, y + 0.8, 0.4), rot=[0, 0, ang], pivot=(0.0, y + 0.4, 0.0)))
    # 穂: 根の珊瑚の塊・真ん中の長い叉・左右へ開く短い叉（先は白）
    out += [
        bx('sp_crown', 'co', (-1.4, 16.5, -1.2), (1.4, 19.0, 1.2)),
        bx('sp_prong', 'co', (-0.6, 18.5, -0.6), (0.6, 24.0, 0.6)),
        bx('sp_tip', 'sb', (-0.5, 23.6, -0.5), (0.5, 26.0, 0.5)),
    ]
    for sd in (1, -1):
        nm = 'l' if sd > 0 else 'r'
        out += [
            bx(f'sp_side_{nm}', 'co', (-0.5, 18.0, -0.5), (0.5, 23.0, 0.5), rot=[0, 0, -sd * 24], pivot=(0.0, 18.0, 0.0)),
            bx(f'sp_side_tip_{nm}', 'sb', (-0.4, 22.6, -0.4), (0.4, 24.4, 0.4), rot=[0, 0, -sd * 24], pivot=(0.0, 18.0, 0.0)),
        ]
    return out


STONE = ['#55524c', '#6a665e', '#7f7a71', '#948f85', '#a9a499', '#bcb7ac', '#cdc9bf', '#dcd9d0', '#e8e6df']


def statue_png(src, dst):
    """同じ UV のまま、明るさで白い石の段へ置き換える（像のときの絵）"""
    im = Image.open(src).convert('RGBA')
    px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, bl, a = px[x, y]
            if a == 0:
                continue
            lum = (0.3 * r + 0.55 * g + 0.15 * bl) / 255.0
            i = max(0, min(len(STONE) - 1, int(lum * 1.15 * len(STONE)) + 1))
            c = STONE[i].lstrip('#')
            px[x, y] = (int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16), a)
    im.save(dst)


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    r = build(zflip(thrall()) + coral_spear(), MATS, BONES, out / 'coral_thrall_F.geo.json', out / 'coral_thrall_F.png', 1,
              'geometry.coral_thrall_lowpoly', glow_png=out / 'coral_thrall_glow.png')
    statue_png(out / 'coral_thrall_F.png', out / 'coral_thrall_statue_F.png')
    print(r)
