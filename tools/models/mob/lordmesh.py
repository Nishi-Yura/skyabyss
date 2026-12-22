# -*- coding: utf-8 -*-
"""abyss の主（周なし 1 体）のメッシュ: Blockbench の書き出し → ゲームの素材（12/04、王の kstm.py を 1 体用にしたもの）。

  python -I tools/models/mob/lordmesh.py <名前> make <書き出し.bbmodel>[,<置き換え.bbmodel>...] <作業フォルダ>
  python -I tools/models/mob/lordmesh.py <名前> install <作業フォルダ>
  python -I tools/models/mob/lordmesh.py <名前> open <.bbmodel>
<名前> は lord_rib など。形の出発点は <短い名>_gen.py（skeleton・build）、絵は <短い名>_paint.py（PALETTES・painter_for・PICK = 選んだ配色）。
"""
from __future__ import annotations

import importlib
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import meshkit as K  # noqa: E402

ROOT = HERE.parents[2]
SHORT = {'watcher': 'watcher', 'stone_whale_heart': 'swh', 'tide_heart': 'tide', 'storm_heart': 'sth', 'ember_heart': 'emh', 'mount_horn_beast': 'mhb', 'mount_ash_deer': 'mad', 'mount_great_lizard': 'mgl', 'mount_whale_calf': 'mwc', 'mount_shell_tortoise': 'mst', 'mount_storm_chick': 'msc', 'mount_ember_fox': 'mef', 'mount_abyss_gecko': 'mag', 'mount_star_lynx': 'msl', 'mount_sky_ray': 'msr', 'mount_carriage': 'mca', 'lord_rib': 'lrib', 'lord_salt': 'lsalt', 'lord_storm': 'lstorm', 'lord_ash': 'lash',
         'bone_centipede': 'bcent', 'shell_octopus': 'socto', 'crystal_lizard': 'clizm', 'forge_giant': 'fgiant', 'fort_warlord': 'fwar', 'temple_keeper': 'tkeep', 'ice_lord': 'ilord', 'lava_wyrm': 'lwyrm', 'pit_foreman': 'pfore', 'bell_hermit': 'bherm', 'geode_golem': 'ggol', 'ox_smith': 'oxs', 'bone_lancer': 'blance', 'jelly_priestess': 'jprie', 'thunder_owl': 'towl', 'lava_toad': 'ltoad', 'rock_boar': 'rboar', 'tide_crab': 'tcrab', 'storm_ram': 'sram', 'ash_lizard': 'alizd', 'ash_dragger': 'adrag', 'abyss_bone_flute': 'abfl', 'abyss_bone_picker': 'abpk', 'abyss_charged_moth': 'cmoth', 'abyss_lightning_idol': 'lidol', 'abyss_rib_guard': 'rguard', 'abyss_salt_husk': 'shusk', 'abyss_scorched_bird': 'sbird', 'abyss_tide_hands': 'thand', 'abyss_white_shell_keeper': 'wshell', 'ash_husk': 'ahusk', 'ash_smith': 'asmith', 'ash_striker': 'astrk', 'ash_thrall': 'athr', 'ash_trail': 'atrl', 'ash_whirl': 'awhl', 'backfire': 'bkfr', 'basalt_scorpion': 'bscp', 'bell_hare': 'bhar', 'bell_mourner': 'bmrn', 'bellows_imp': 'bimp', 'bolt_slinger': 'bslg', 'bolt_weasel': 'bwsl', 'bone_bowman': 'bbow', 'bone_footman': 'bfoot', 'bone_gull': 'bgull', 'bone_hauler': 'bhaul', 'bone_mortar': 'bmort', 'bone_roller': 'broll', 'bone_sentinel': 'bsent', 'bone_standard': 'bstd', 'bubble_puffer': 'bpuf', 'cave_jelly': 'cjel', 'ceiling_walker': 'cwalk', 'cinder_mite': 'cmite', 'cinder_roller': 'crol', 'circuit_stake': 'cstk', 'cliff_creeper': 'ccrp', 'coral_thrall': 'cthr', 'core_shard': 'cshd', 'crag_tortoise': 'ctrt', 'crystal_eye': 'ceye', 'drift_hermit': 'dher', 'drowned_sailor': 'dsai', 'dust_crawler': 'dcrl', 'ember_jackal': 'ejak', 'ember_keeper': 'ekep', 'ember_mole': 'emol', 'ember_moth': 'emth', 'ember_spitter': 'espt', 'grain_rat': 'grat', 'heart_warden': 'hwrd', 'heartbeat_mimic': 'hbmm', 'horn_beetle': 'hbtl', 'lamp_eater': 'leat', 'lamp_eye': 'leye', 'lamp_moth': 'lmth', 'last_bellkeeper': 'lbkp', 'lava_slug': 'lslg', 'light_swarm': 'lswm', 'lightning_gleaner': 'lgln', 'mirror_bearer': 'mbrr', 'mist_angler': 'mang', 'mist_bird': 'mbrd', 'moon_core': 'mcor', 'moon_leaper': 'mlep', 'moon_scale': 'msca', 'moss_crawler': 'mcrw', 'moss_dead': 'mded', 'moss_roller': 'mrol', 'nameless_shape': 'nlsh', 'net_caster': 'ncst', 'past_shadow': 'psha', 'peak_fledgling': 'pkfl', 'pearl_otter': 'pott', 'pilgrim_eye': 'peye', 'pilgrim_hand': 'phnd', 'pilgrim_moon': 'pmon', 'pilgrim_plume': 'pplm', 'pit_digger': 'pdig', 'plume_warden': 'pwrd', 'push_stone': 'psto', 'raiju': 'rjmb', 'reef_scuttler': 'rscu', 'rewinder': 'rwnd', 'rib_archer': 'rarc', 'rift_armor': 'rfar', 'rift_serpent': 'rfsp', 'rift_wing': 'rfwg', 'rock_shell_beetle': 'rsbt', 'rope_hanger': 'rphg', 'sand_burrower': 'sbur', 'scorched_warden': 'swrd', 'shade_strider': 'shst', 'shadow_embracer': 'shem', 'shadow_stitcher': 'shsc', 'shell_hare': 'shhr', 'shore_warden': 'shwd', 'soot_child': 'scch', 'spine_hare': 'sphr', 'static_moth': 'stmo', 'static_puff': 'stpf', 'storm_jelly': 'stjl', 'stray_wisp': 'stws', 'thunder_supplicant': 'thsp', 'thunder_wolf': 'thwf', 'tide_beckoner': 'tdbk', 'tidepool_clam': 'tpcl', 'tower_eye': 'twey', 'tower_master': 'twms', 'tower_moon': 'twmn', 'waning_blade': 'wnbl', 'whalebone_captain': 'wbcp', 'elder_sentinel': 'elsn', 'elder_sentry': 'elsy', 'elder_thrall': 'elth', 'fallen_plume': 'fpl', 'feather_warden': 'fwrd', 'feral_dog': 'fdog', 'founder': 'fndr', 'full_keeper': 'fkpr', 'bandit': 'bndt', 'bandit_archer': 'bdar', 'bandit_chief': 'bdch'}


def mods(nm):
    """<名前>_s1〜_s3（段の形）は元の名前の道具を使い、G.STAGE に段を入れる（build が読む）。"""
    st = 0
    if nm not in SHORT and nm[-3:-1] in ('_s', '_p') and nm[-1] in '123':  # _p1〜_p3 は心臓の段（12/06）
        nm, st = nm[:-3], int(nm[-1])
    s = SHORT[nm]
    G = importlib.import_module(s + '_gen')
    G.STAGE = st
    KP = importlib.import_module(s + '_paint')
    if hasattr(KP, 'STAGE'):
        KP.STAGE = st
    return G, KP


def make(nm, bbs, work):
    G, KP = mods(nm)
    work = Path(work)
    work.mkdir(parents=True, exist_ok=True)
    byname = {}
    for f in bbs.split(','):
        for p in K.from_bb(f, G.skeleton()):
            byname[p.name] = p  # 後の書き出しが同じ名前の部品を置き換える
    for n in [n for n in byname if n.startswith('DEL_')]:  # DEL_<名前> の部品はその名前の部品を消す
        byname.pop(n)
        byname.pop(n[4:], None)
    P = list(byname.values())
    sk = [dict(b) for b in G.skeleton()]
    PM, skm = P, sk  # メッシュ JSON に書く部品と骨組み
    if hasattr(G, 'to_rest'):  # 骨に休めの回しがある体（心臓の板）: Blockbench と絵は世界の座標、メッシュは回しの前の座標
        PM = G.to_rest(P)
        skm = [dict(b) for b in G.rest_skeleton()]
    if hasattr(KP, 'prepare'):  # skinkit の肌（滑らかな陰・付け根の陰）は部品の全部を先に見る
        KP.prepare(P)
    painter_for = KP.painter_for
    if 'skinkit' not in Path(KP.__file__).read_text(encoding='utf-8') and getattr(KP, 'SKIN', {}) is not None:  # 面ごとに 1 色の古い塗りに、陰・縁・素材の筆の目を足す
        import foe_skin
        sk2 = foe_skin.prepare(P)
        def painter_for(pal, *a, **k):
            return foe_skin.wrap(KP.painter_for(pal, *a, **k), pal, sk2, getattr(KP, 'SKIN', {}))
    size = getattr(KP, 'ATLAS', (512, 512))  # 大きい体は絵のモジュールで ATLAS = (1024, 1024)（画素の細かさは同じ）
    atlas, glow, uvs = K.bake(P, painter_for(KP.PALETTES[KP.PICK]), 2.0, size)
    a = np.asarray(atlas).copy()
    a[~glow] = 0
    atlas.save(work / (nm + '_atlas.png'))
    Image.fromarray(a, 'RGBA').save(work / (nm + '_glowmask.png'))
    if getattr(KP, 'FLARE', False):  # 燃え上がった姿の絵（同じ部品なので同じ UV。<名前>_flared.png として入れる）
        at2, gl2, uvs2 = K.bake(P, painter_for(KP.PALETTES[KP.PICK], flared=True), 2.0, size)
        a2 = np.asarray(at2).copy()
        a2[~gl2] = 0
        at2.save(work / (nm + '_flared_atlas.png'))
        Image.fromarray(a2, 'RGBA').save(work / (nm + '_flared_glowmask.png'))
    if getattr(KP, 'CHARGE', False):  # 帯電で足す光の絵（同じ UV。光らない所は黒。RenderType.eyes で重ねる）
        at4, gl4, _ = K.bake(P, painter_for(KP.PALETTES[KP.PICK], 'charge'), 2.0, size)
        a4 = np.asarray(at4).copy()
        a4[~gl4] = (0, 0, 0, 255)
        Image.fromarray(a4, 'RGBA').save(ROOT / 'src/main/resources/assets/skyabyss/textures/lowpoly' / (nm + '_charge.png'))
        print('charge atlas ->', nm + '_charge.png')
    for i, suf in enumerate(getattr(KP, 'TEX_STAGES', ()), 1):  # 姿の段の絵（形は同じ・同じ UV。<名前><suf>.png として入れる）
        if isinstance(suf, tuple):  # ('_statue', 'statue') のように、絵の名前と painter_for に渡す段の値
            suf, i = suf
        at3, gl3, _ = K.bake(P, painter_for(KP.PALETTES[KP.PICK], i), 2.0, size)
        a3 = np.asarray(at3).copy()
        a3[~gl3] = 0
        at3.save(work / (nm + suf + '_atlas.png'))
        Image.fromarray(a3, 'RGBA').save(work / (nm + suf + '_glowmask.png'))
    tri = K.write_mesh(work / (nm + '_mesh.json'), nm, PM, uvs, skm, atlas.size, 2.0)
    flat = np.asarray(atlas).reshape(-1, 4)
    cols = len(set(map(tuple, flat[flat[:, 3] > 0].tolist())))
    views = [K.render(P, yaw, 8, (300, 380), 5.0, G.VIEW_C, atlas=atlas, uvs=uvs, bg=(120, 150, 200, 255)) for yaw in (0, -35, 90, 180)]
    sheet = Image.new('RGBA', (1200, 380))
    for i, im in enumerate(views):
        sheet.paste(im, (i * 300, 0))
    sheet.save(work / (nm + '_views.png'))
    K.to_bb(P, sk, work / (nm + '_painted.bbmodel'), atlas=atlas, uvs=uvs, name=nm)
    print(nm, 'tris', tri, 'colours', cols, 'glow px', int(glow.sum()))


def _cp(a, b):  # 作業フォルダが tools/sources/<名前>_mesh そのもの（入れ直し）のときは写さない
    if Path(a).resolve() != Path(b).resolve():
        shutil.copy(a, b)


def install(nm, work):
    work = Path(work)
    box = ROOT / 'tools/models/mob/box_models.txt'
    lines = box.read_text(encoding='utf-8').splitlines()
    keep = [l for l in lines if l.strip() != nm]
    if len(keep) != len(lines):
        box.write_text('\n'.join(keep) + '\n', encoding='utf-8')
        print('box_models.txt: %s removed' % nm)
    src = ROOT / 'tools/sources' / (nm + '_mesh')
    src.mkdir(parents=True, exist_ok=True)
    m, a, g = (work / (nm + s) for s in ('_mesh.json', '_atlas.png', '_glowmask.png'))
    r = subprocess.run([sys.executable, '-I', str(ROOT / 'tools/install/install_lowpoly.py'), nm,
                        '--mesh', str(m), '--atlas', str(a), '--glow', str(g)]
                       + [x for b in getattr(mods(nm)[0], 'SPLIT', ()) for x in ('--split', '%s:%s:%s__%s' % (b, b, nm, b))], capture_output=True, text=True)
    out = (r.stdout + r.stderr).strip().splitlines()
    for l in out:  # 敵の武器を体から分けた行（gen の SPLIT = (武器の骨, ...)。lowpoly/<名前>__<骨>.json になり、LowPolyGeoRenderer の OwnWeaponLayer が描く）
        if l.startswith('split '):
            print(l)
    print(out[-1] if out else r.returncode)
    for f in (m, a, g):
        _cp(f, src / f.name)
    for suf in ('_s1', '_s2', '_s3', '_statue'):  # 姿の段の絵（光る所のない絵は glowmask を入れない）
        sa, sg = work / (nm + suf + '_atlas.png'), work / (nm + suf + '_glowmask.png')
        if sa.exists():
            tex = ROOT / 'src/main/resources/assets/skyabyss/textures/lowpoly'
            shutil.copy(sa, tex / (nm + suf + '.png'))
            if np.asarray(Image.open(sg))[..., 3].any():
                shutil.copy(sg, tex / (nm + suf + '_glowmask.png'))
            for f in (sa, sg):
                _cp(f, src / f.name)
            print('stage atlas ->', nm + suf + '.png')
    fa, fg = work / (nm + '_flared_atlas.png'), work / (nm + '_flared_glowmask.png')
    if fa.exists():  # 燃え上がった姿の絵
        tex = ROOT / 'src/main/resources/assets/skyabyss/textures/lowpoly'
        shutil.copy(fa, tex / (nm + '_flared.png'))
        shutil.copy(fg, tex / (nm + '_flared_glowmask.png'))
        for f in (fa, fg):
            _cp(f, src / f.name)
        print('flared atlas ->', tex / (nm + '_flared.png'))


if __name__ == '__main__':
    nm, cmd = sys.argv[1], sys.argv[2]
    if cmd == 'make':
        make(nm, sys.argv[3], sys.argv[4])
    elif cmd == 'install':
        install(nm, sys.argv[3])
    elif cmd == 'open':
        K.open_in_blockbench(sys.argv[3])
