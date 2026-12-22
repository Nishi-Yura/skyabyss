# -*- coding: utf-8 -*-
# 一〜四章のメインクエスト（土地の中で完結）を書く。設計は docs/design/42 の 2 章。
#   新しい頼み     data/skyabyss/quest/ch<n>/<id>.json
#   足し書きの会話 data/skyabyss/dialogue/ch<n>/land_<人>.json（"extends" と "entries_first"）
#   文             assets/skyabyss_ch<n>/lang/{ja_jp,en_us}.json（メインの頼み main_* は skyabyss_story）
#   既存の頼みの直し（依頼主・始まり・目的・順・種類）は PATCHES。何度流しても同じ結果になる。
# 使い方: python -X utf8 -I tools/gen/story/gen_land_mains.py [--check]
import json
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
RES = os.path.join(ROOT, 'src', 'main', 'resources')
QUEST = os.path.join(RES, 'data', 'skyabyss', 'quest')
DIALOGUE = os.path.join(RES, 'data', 'skyabyss', 'dialogue')
CHECK = '--check' in sys.argv
CHANGED = []


# ---------------------------------------------------------------- 書き出し（元の改行と字下げを保つ）
def load(path):
    with open(path, encoding='utf-8', newline='') as f:
        s = f.read()
    return json.loads(s), ('\r\n' if '\r\n' in s else '\n')


def save(path, data, nl='\n'):
    s = json.dumps(data, ensure_ascii=False, indent=2) + '\n'
    if nl != '\n':
        s = s.replace('\n', nl)
    old = None
    if os.path.exists(path):
        with open(path, encoding='utf-8', newline='') as f:
            old = f.read()
    if old == s:
        return
    CHANGED.append(os.path.relpath(path, ROOT))
    if CHECK:
        return
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8', newline='') as f:
        f.write(s)


# ---------------------------------------------------------------- 部品
def stage_is(quest, stage):
    return {'type': 'quest', 'quest': quest, 'is': 'active', 'stage': stage}


def done(quest):
    return {'type': 'quest', 'quest': quest, 'is': 'done'}


def chapter_stage(n):
    return {'type': 'stage', 'min': n, 'max': n}


def all_of(*c):
    return {'type': 'all', 'of': list(c)}


def any_of(*c):
    return {'type': 'any', 'of': list(c)}


def flag(name, npc):
    return {'type': 'flag', 'flag': name, 'npc': npc}


def town(t):
    return {'id': 'arrive', 'type': 'condition', 'if': {'type': 'in_town', 'town': t}}


def talk(oid, npc, topic):
    return {'id': oid, 'type': 'talk', 'target': 'skyabyss:' + npc, 'topic': topic}


def reach(slug):
    return {'id': 'reach', 'type': 'signal', 'target': 'poi:@' + slug, 'party': False}


def kill(targets, count):
    return {'id': 'kill', 'type': 'kill', 'targets': ['skyabyss:' + t for t in targets], 'count': count}


def deed(slug, count=3):
    """その場所でする事 (quest/PlaceDeeds.java)"""
    return {'id': 'deed', 'type': 'signal', 'target': 'deed:' + slug, 'count': count}


def foes(slug, targets, count):
    """着いたら、する事のじゃまをする敵を足す"""
    return {'type': 'poi_foes', 'poi': slug, 'targets': ['skyabyss:' + t for t in targets], 'count': count}


def with_foes(st, slug, targets, count):
    st['do'] = [foes(slug, targets, count)]
    return st


def lore(oid, entry):
    return {'id': oid, 'type': 'lore', 'targets': [entry]}


def stage(sid, objectives, xp=0, skip=None):
    s = {'id': sid}
    if skip is not None:
        s['skip_if'] = skip
    s['xp'] = xp
    s['objectives'] = objectives
    return s


def coins(n):
    return {'item': 'skyabyss:bell_coin', 'count': n}


BANDITS = ['bandit', 'bandit_archer', 'bandit_chief']
WC = 'skyabyss:whale_chaser'

# ---------------------------------------------------------------- 新しい頼み
# id → (章の名前空間, 頼みの JSON)
NEW = {}


def quest(qid, chapter, order, giver, start, stages, xp, items):
    # 「〜に着く」のすぐあとの「〜を払おう」: 着いた段の終わりに、数える敵が場所のまわりに足りなければ足す (action poi_foes)。
    # 敵の出し直しの間 (8 分) や自然の湧きを待たずに進める (2026-12-18)
    for prev, cur in zip(stages, stages[1:]):
        po, co = prev['objectives'], cur['objectives']
        if len(po) == 1 and len(co) == 1 and po[0]['type'] == 'signal' and po[0]['target'].startswith('poi:@') and co[0]['type'] == 'kill':
            prev['do'] = [{'type': 'poi_foes', 'poi': po[0]['target'][len('poi:@'):], 'targets': co[0]['targets'], 'count': co[0]['count']}]
    NEW[qid] = {
        'category': 'main',
        'chapter': chapter,
        'order': order,
        'giver': 'skyabyss:' + giver,
        'start_when': start,
        'stages': stages,
        'reward': {'xp': xp, 'items': items},
    }


def not_started(qid):
    # 1.1.7 までのセーブで、その先の頼みをもう始めている人には出さない
    return {'type': 'not', 'of': {'type': 'quest', 'quest': qid, 'is': 'started'}}


# 二章 汐守の港（町 → 網干し小屋（跡地への道の途中）→ 跡地のまわり → 港へ報告）
quest('ch2/harbor_light', 'titan_tide', 21, 'guest_town_guide_tide',
      all_of(chapter_stage(1), {'type': 'quest', 'quest': 'main_tide', 'is': 'started'},
             {'type': 'not', 'of': stage_is('main_tide', 'rumor')}, not_started('ch2/salt_road')),
      [stage('arrive', [town('tide')], 20),
       stage('isana', [talk('talk', 'whale_chaser', 'c2_h_first1')], 20, skip=flag('c2_h_first_told', WC)),
       stage('light', [reach('ferry_light')], 30),
       stage('keeper', [talk('talk', 'guest_tide_lightkeeper', 'ch2m_k1')])],
      30, [coins(10)])
quest('ch2/torn_nets', 'titan_tide', 22, 'guest_tide_ferryman',
      all_of(chapter_stage(1), done('ch2/harbor_light'), not_started('ch2/ebb_boat')),
      [stage('ask', [talk('talk', 'guest_tide_ferryman', 'ch2m_f1')], 20),
       with_foes(stage('huts', [reach('net_huts')], 30), 'net_huts', ['reef_scuttler'], 4),
       stage('nets', [deed('net_huts')], 40)],
      20, [coins(15)])
quest('ch2/mio_camp', 'titan_tide', 26, 'guest_tide_ferryman',
      all_of(chapter_stage(1), done('ch2/torn_nets')),
      [stage('camp', [reach('mio_camp')], 30),
       stage('clear', [kill(BANDITS, 3)], 50),
       stage('letter', [lore('read', 'roads/brothers_2')], 20)],
      30, [coins(20)])

# 三章 風待の里（町のまわり → 跡地のまわり → 火のそばのイサナへ報告）
quest('ch3/kite_village', 'titan_storm', 31, 'guest_town_guide_storm',
      all_of(chapter_stage(2), {'type': 'quest', 'quest': 'main_thunder', 'is': 'started'}, not_started('ch3/lightning_pillars')),
      [stage('arrive', [town('storm')], 20),
       stage('elder', [talk('talk', 'guest_storm_elder', 'ch3m_e1')], 20),
       stage('barrow', [reach('windcut_barrow')], 20),
       stage('blades', [deed('windcut_barrow')], 10),
       stage('isana', [talk('talk', 'whale_chaser', 'ch3_wait_offer')], 20,
             skip=any_of(flag('c_ch3_asked', WC), {'type': 'quest', 'quest': 'ch3/sub_isana_wait', 'is': 'started'}))],
      40, [coins(10)])
quest('ch3/ridge_hut', 'titan_storm', 32, 'guest_storm_hutkeeper',
      all_of(chapter_stage(2), done('ch3/kite_village'), not_started('ch3/lightning_pillars')),
      [stage('ask', [talk('talk', 'guest_storm_hutkeeper', 'ch3m_h1')], 10),
       stage('hut', [reach('ridge_hut')], 30),
       stage('clear', [kill(['static_puff', 'storm_jelly'], 6)], 50)],
      50, [coins(15), {'item': 'skyabyss:town_bread', 'count': 3}])
quest('ch3/tsumuji_camp', 'titan_storm', 37, 'guest_storm_elder',
      all_of(chapter_stage(2), done('ch3/kite_village')),
      [stage('camp', [reach('tsumuji_camp')], 30),
       stage('clear', [kill(BANDITS, 3)], 40),
       stage('letter', [lore('read', 'roads/brothers_3')], 20),
       stage('tower', [reach('strike_tower')], 20)],
      40, [coins(20)])

# 四章 灰炉の村（村のまわり → 薬をそろえて東へ（坑道は道の途中）→ 跡地 → 村へ報告。章の枠が狭いので経験値は控えめ。鐘銭で返す）
quest('ch4/ash_village', 'titan_ember', 41, 'guest_town_guide_ember',
      all_of(chapter_stage(3), {'type': 'quest', 'quest': 'main_ember', 'is': 'started'}),
      [stage('arrive', [town('ember')], 10),
       stage('survivor', [talk('talk', 'guest_ember_survivor', 'ch4m_s1')], 10),
       stage('graves', [reach('ash_graves')], 10),
       stage('clear', [kill(['cinder_mite', 'ash_husk'], 5)], 10)],
      20, [coins(20)])
quest('ch4/iron_camp', 'titan_ember', 42, 'guest_ember_watch',
      all_of(chapter_stage(3), {'type': 'quest', 'quest': 'main_ember', 'is': 'started'}, not_started('ch4/fire_draught')),
      [stage('ask', [talk('talk', 'guest_ember_watch', 'ch4m_w1')], 0),
       stage('camp', [reach('kurogane_camp')], 10),
       stage('clear', [kill(BANDITS, 3)], 20),
       stage('letter', [lore('read', 'roads/brothers_4')], 10),
       stage('back', [talk('talk', 'guest_ember_watch', 'ch4m_w3')])],
      20, [coins(25)])
quest('ch4/idol_mine', 'titan_ember', 44, 'guest_ember_survivor',
      all_of(chapter_stage(3), done('ch4/ash_village'), any_of(stage_is('ch4/fire_draught', 'show'), done('ch4/fire_draught'))),
      [with_foes(stage('mine', [reach('idol_mine')], 10), 'idol_mine', ['basalt_scorpion', 'ember_spitter'], 4),
       stage('lights', [deed('idol_mine')], 20)],
      20, [coins(25)])
quest('ch4/ash_return', 'titan_ember', 46, 'guest_ember_survivor',
      all_of({'type': 'stilled', 'titan': 'ember'}, {'type': 'stage', 'min': 4, 'max': 4}, {'type': 'not', 'of': done('main_key')}),
      [stage('tell', [talk('talk', 'guest_ember_survivor', 'ch4m_r1')], 10),
       stage('forge', [reach('soot_forge')], 10)],
      30, [coins(30)])

# 一章 鯨見の町（2026-12-17。二〜四章と同じ型: 町の外れ → 町の南の野営と塚（続けて回る）→ 町の西の塔 → 跡地のそばの洞。どれもその場で済む）
SONG_ON = ['find_chaser', 'prepare', 'see_whale', 'board', 'inscriptions']
SONG_SITE = ['see_whale', 'board', 'inscriptions', 'heart']
# 塚と洞の骨の兵は歩兵 2・弓兵 1 と頭の骨の番人 (bone_standard) の 4 体で、8 分おき (ContinentPois.foes)。頭も数えないと 4 に届かない
BONE_OR_MOSS = ['bone_footman', 'bone_bowman', 'bone_standard', 'moss_crawler', 'moss_dead']
quest('ch1/whale_town', 'titan_whale', 13, 'guest_town_guide_whale',
      all_of(chapter_stage(0), any_of(*[stage_is('main_song', s) for s in SONG_ON])),
      [stage('arrive', [town('whale')], 5),
       stage('hill', [reach('nameless_hill')], 10),
       stage('guide', [talk('talk', 'guest_town_guide_whale', 'ch1m_g1')], 5)],
      5, [coins(15)])
quest('ch1/koishi_camp', 'titan_whale', 14, 'guest_town_guide_whale',
      all_of(chapter_stage(0), done('ch1/whale_town')),
      [stage('camp', [reach('koishi_camp')], 5),
       stage('clear', [kill(BANDITS, 3)], 10),
       stage('letter', [lore('read', 'roads/brothers_1')], 5)],
      5, [coins(20)])
quest('ch1/moss_barrow', 'titan_whale', 15, 'guest_town_guide_whale',
      all_of(chapter_stage(0), done('ch1/koishi_camp')),
      [with_foes(stage('barrow', [reach('moss_barrow')], 10), 'moss_barrow', BONE_OR_MOSS, 4),
       stage('lights', [deed('moss_barrow')], 10)],
      5, [coins(20), {'item': 'skyabyss:town_bread', 'count': 2}])
quest('ch1/northwatch', 'titan_whale', 16, 'whale_chaser',
      all_of(chapter_stage(0), done('ch1/whale_town'), any_of(*[stage_is('main_song', s) for s in SONG_ON[1:]])),
      [stage('ask', [talk('talk', 'whale_chaser', 'ch1m_i1')], 0),
       stage('tower', [reach('northwatch_tower')], 10),
       stage('clear', [kill(['moss_crawler', 'moss_dead', 'rock_shell_beetle'], 4)], 10)],
      5, [coins(20)])
quest('ch1/whale_nostril', 'titan_whale', 17, 'artisan',
      all_of(chapter_stage(0), any_of(*[stage_is('main_song', s) for s in SONG_SITE])),
      [stage('ask', [talk('talk', 'artisan', 'ch1m_a1')], 0),
       with_foes(stage('cave', [reach('whale_nostril')], 10), 'whale_nostril', BONE_OR_MOSS, 4),
       stage('breath', [deed('whale_nostril')], 10)],
      5, [coins(25)])

NS = {'ch1': 'skyabyss_ch1', 'ch2': 'skyabyss_ch2', 'ch3': 'skyabyss_ch3', 'ch4': 'skyabyss_ch4'}


# ---------------------------------------------------------------- 既存の頼みの直し
def patch_salt_road(q):
    q['giver'] = 'skyabyss:guest_tide_lightkeeper'
    q['order'] = 23
    q['start_when'] = all_of(chapter_stage(1), done('ch2/harbor_light'))


def patch_ebb_boat(q):
    q['giver'] = 'skyabyss:guest_tide_ferryman'
    q['order'] = 24
    q['start_when'] = all_of(chapter_stage(1), done('ch2/salt_road'))


def patch_ebb_road(q):
    q['category'] = 'main'
    q['order'] = 25
    q['giver'] = 'skyabyss:guest_tide_lightkeeper'
    sw = q['start_when']
    extra = all_of(chapter_stage(1), done('ch2/ebb_boat'))
    if extra not in sw['of']:
        sw['of'].append(extra)
    q['stages'] = [st for st in q['stages'] if st['id'] != 'plate']
    # 名板は大干潮の道の先で必ず記される (TideEbb.arrive)。三章へ進んだあとは港のイサナの入口が閉じるので飛ばす
    q['stages'].append(stage('plate', [talk('talk', 'whale_chaser', 'c2_h_plate1')], 30,
                             skip=any_of(flag('c2_plate_told', WC), {'type': 'stage', 'min': 3})))


def rumor_or_town(q, t):
    st = next(s for s in q['stages'] if s['id'] == 'rumor')
    st['mode'] = 'any'
    if not any(o['id'] == 'town' for o in st['objectives']):
        st['objectives'].append({'id': 'town', 'type': 'condition', 'if': {'type': 'in_town', 'town': t}})


def patch_main_thunder(q):
    rumor_or_town(q, 'storm')


def patch_main_ember(q):
    rumor_or_town(q, 'ember')


def patch_main_key(q):
    q['stages'][0]['mode'] = 'any'


def patch_pillars(q):
    q['giver'] = 'skyabyss:guest_storm_elder'
    q['order'] = 33
    q['start_when'] = all_of(chapter_stage(2), done('ch3/ridge_hut'))


def patch_scorched(q):
    q['order'] = 34
    q['start_when'] = all_of(chapter_stage(2), done('ch3/lightning_pillars'))


def patch_sky_stone(q):
    q['order'] = 35


def patch_isana_wait(q):
    q['category'] = 'main'
    q['order'] = 36


def patch_fire_draught(q):
    q['order'] = 43
    q['start_when'] = all_of(chapter_stage(3), done('ch4/iron_camp'))
    ash = next(s for s in q['stages'] if s['id'] == 'ash')
    for o in ash['objectives']:
        if o['type'] == 'kill':
            targets = o.pop('targets', None) or [o.pop('target')]
            if 'skyabyss:cinder_mite' not in targets:
                targets.append('skyabyss:cinder_mite')
            o.pop('target', None)
            o['targets'] = targets


def patch_forge_ruins(q):
    q['order'] = 45
    tell = next(s for s in q['stages'] if s['id'] == 'tell')
    for o in tell['objectives']:
        if o['type'] == 'talk':
            o['target'] = 'skyabyss:artisan'
            o['topic'] = 'ch4m_a1'


# 既存の会話の直し: 天の鍵をイサナに先に見せて済ませても、語り部の鍵の話 (数え歌のいつつめ) をあとから聞ける
def patch_storyteller_key(d):
    e = next(x for x in d['entries'] if x['node'] == 'ms_key')
    e['if'] = any_of(stage_is('main_key', 'show'),
                     all_of(done('main_key'), {'type': 'not', 'of': {'type': 'lore', 'entry': 'chapter1/fifth_verse'}}))


# 炉跡の頁は坑の口の職人に見せて済む。語り部の読み (「今度こそ、と書く人は」) は、あとで都に寄ったときに一度聞ける
def patch_storyteller_forge(d):
    e = next(x for x in d['entries'] if x['node'] == 'ch4g_forge_read')
    e['if'] = any_of(stage_is('ch4/forge_ruins', 'tell'),
                     all_of(done('ch4/forge_ruins'), {'type': 'not', 'of': {'type': 'flag', 'flag': 'ch4g_forge_read_told'}}))
    n = d['nodes']['ch4g_forge_read']
    if {'type': 'flag', 'flag': 'ch4g_forge_read_told'} not in n.setdefault('do', []):
        n['do'].append({'type': 'flag', 'flag': 'ch4g_forge_read_told'})


# 港のイサナの心臓のあとの話 (「風待の里の、火のそばで待っている」) は、港にいるあいだだけ。三章の噂を越えたイサナは風待の火のそばにいる (IsanaPost)
def patch_harbor_after(d):
    e = next(x for x in d['entries'] if x['node'] == 'c2_h_after1')
    cond = {'type': 'not', 'of': stage_is('main_thunder', 'prepare')}
    if cond not in e['if']:
        e['if'].append(cond)


DIALOGUE_PATCHES = {'storyteller_story.json': patch_storyteller_key, 'ch4/storyteller_ground.json': patch_storyteller_forge,
                    'ch2/whale_chaser_harbor.json': patch_harbor_after}

# 章のクエストの経験値の総量 (表 4-2 のクエスト 55% +- 5。自己テスト xp table) を変えないよう、足した頼みの分を同じ章のメインの報酬から引く
REWARD_XP = {'main_song': 115, 'main_tide': 140, 'ch2/ebb_road': 150, 'ch2/salt_road': 60, 'ch2/ebb_boat': 70,
             'main_thunder': 420, 'ch3/sub_isana_wait': 280, 'ch3/lightning_pillars': 140,
             'main_key': 860, 'ch4/fire_draught': 160}

PATCHES = {
    'ch2/salt_road': patch_salt_road, 'ch2/ebb_boat': patch_ebb_boat, 'ch2/ebb_road': patch_ebb_road,
    'main_thunder': patch_main_thunder, 'main_ember': patch_main_ember, 'main_key': patch_main_key,
    'ch3/lightning_pillars': patch_pillars, 'ch3/scorched_watch': patch_scorched, 'ch3/sky_stone': patch_sky_stone,
    'ch3/sub_isana_wait': patch_isana_wait, 'ch4/fire_draught': patch_fire_draught, 'ch4/forge_ruins': patch_forge_ruins,
}

# ---------------------------------------------------------------- 足し書きの会話
# ファイル → (人, [(入口の節, 条件)], [(節, 表情, 次の節 / None なら「ok」の選択肢で閉じる, do)])
DIALOGUES = {
    'ch1/land_town_guide_whale.json': ('guest_town_guide_whale',
        [('ch1m_g1', stage_is('ch1/whale_town', 'guide'))],
        [('ch1m_g1', 'grave', 'ch1m_g2', None), ('ch1m_g2', 'neutral', 'ch1m_g3', None), ('ch1m_g3', 'neutral', None, None)]),
    'ch1/land_whale_chaser.json': ('whale_chaser',
        [('ch1m_i1', stage_is('ch1/northwatch', 'ask'))],
        [('ch1m_i1', 'grave', 'ch1m_i2', None), ('ch1m_i2', 'neutral', None, None)]),
    'ch1/land_artisan.json': ('artisan',
        [('ch1m_a1', stage_is('ch1/whale_nostril', 'ask'))],
        [('ch1m_a1', 'neutral', 'ch1m_a2', None), ('ch1m_a2', 'grave', None, None)]),
    'ch2/land_tide_lightkeeper.json': ('guest_tide_lightkeeper',
        [('ch2m_k1', stage_is('ch2/harbor_light', 'keeper'))],
        [('ch2m_k1', 'grave', 'ch2m_k2', None), ('ch2m_k2', 'neutral', 'ch2m_k3', None), ('ch2m_k3', 'neutral', None, None)]),
    'ch2/land_tide_ferryman.json': ('guest_tide_ferryman',
        [('ch2m_f1', stage_is('ch2/torn_nets', 'ask'))],
        [('ch2m_f1', 'grave', 'ch2m_f1b', [{'type': 'give', 'item': 'skyabyss:skiff', 'count': 1}]),
         ('ch2m_f1b', 'neutral', 'ch2m_f1c', None), ('ch2m_f1c', 'grave', None, None)]),
    'ch3/land_storm_elder.json': ('guest_storm_elder',
        [('ch3m_e1', stage_is('ch3/kite_village', 'elder'))],
        [('ch3m_e1', 'grave', 'ch3m_e2', None), ('ch3m_e2', 'grave', 'ch3m_e3', None), ('ch3m_e3', 'neutral', None, None)]),
    'ch3/land_storm_hutkeeper.json': ('guest_storm_hutkeeper',
        [('ch3m_h1', stage_is('ch3/ridge_hut', 'ask'))],
        [('ch3m_h1', 'grave', 'ch3m_h2', None), ('ch3m_h2', 'neutral', None, None)]),
    'ch4/land_ember_survivor.json': ('guest_ember_survivor',
        [('ch4m_s1', stage_is('ch4/ash_village', 'survivor')), ('ch4m_r1', stage_is('ch4/ash_return', 'tell'))],
        [('ch4m_s1', 'grave', 'ch4m_s2', None), ('ch4m_s2', 'neutral', 'ch4m_s3', None), ('ch4m_s3', 'grave', None, None),
         ('ch4m_r1', 'grave', 'ch4m_r2', None), ('ch4m_r2', 'neutral', 'ch4m_r3', None), ('ch4m_r3', 'smile', None, None)]),
    'ch4/land_ember_watch.json': ('guest_ember_watch',
        [('ch4m_w1', stage_is('ch4/iron_camp', 'ask')), ('ch4m_w3', stage_is('ch4/iron_camp', 'back'))],
        [('ch4m_w1', 'grave', 'ch4m_w2', None), ('ch4m_w2', 'neutral', None, None),
         ('ch4m_w3', 'neutral', 'ch4m_w4', None), ('ch4m_w4', 'grave', None, None)]),
    'ch4/land_artisan.json': ('artisan',
        [('ch4m_a1', stage_is('ch4/forge_ruins', 'tell'))],
        [('ch4m_a1', 'neutral', 'ch4m_a2', None), ('ch4m_a2', 'grave', None, None)]),
}

# ---------------------------------------------------------------- 文（キー → 日本語, 英語）
T = {}


def q_text(qid, title, summary, done_text, stages):
    p = 'quest.skyabyss.' + qid.replace('/', '.') + '.'
    if title:
        T[p + 'title'] = title
    if summary:
        T[p + 'summary'] = summary
    if done_text:
        T[p + 'done'] = done_text
    for key, val in stages.items():
        T[p + key] = val


def d_text(npc, lines):
    for node, val in lines.items():
        T['dialogue.skyabyss.' + npc + '.' + node] = val


# ---- 一章
q_text('ch1/whale_town', ('鯨見の町', 'Kujirami'),
       ('岩鯨の丘陵の鯨見の町に着いた。町の案内人に、町の外れの無名の丘のことを聞く。',
        'You reach Kujirami in the stone whale hills. Ask the town guide about the Nameless Hill at the edge of town.'),
       ('名を刻まない墓。戻ってくるかもしれない人のために、名前を空けておく町。\n案内人は、町の南東の野営に居ついた野盗のことも気にしていた。',
        'Graves with no names, kept blank for people who might yet come back.\nThe guide was also worried about the bandits camped southeast of town.'),
       {'arrive.journal': ('語り部は言っていた。岩鯨を追う人が、北の丘陵の鯨見の町にいる。\n町の広場には、旅の人に道を教える案内人がいるという。',
                           'The storyteller said someone who chases the stone whale lives in Kujirami, in the northern hills.\nThe town square has a guide who shows travelers the way.'),
        'arrive.arrive': ('鯨見の町へ行こう', 'Go to Kujirami'),
        'hill.journal': ('案内人の話では、町のすぐ南に、名を刻まない墓が並ぶ丘がある。\n岩鯨の背から戻らなかった人を、鯨見の人はそこに葬るのだという。',
                         'The guide says a hill just south of town is lined with graves that bear no names.\nThe people of Kujirami bury there those who never came back from the whale\'s back.'),
        'hill.reach': ('町の南の、無名の丘へ行こう', 'Go to the Nameless Hill'),
        'hill.lead': ('案内人「無名の丘は町のすぐ南だよ。墓に名前はないけどね」', 'Guide: "The Nameless Hill is just south of town. The graves have no names."'),
        'guide.journal': ('どの墓にも名がなかった。花だけは新しい。\n案内人に、あの墓のことを聞いてみよう。',
                          'None of the graves had a name, but the flowers were fresh.\nAsk the guide about them.'),
        'guide.talk': ('案内人に、無名の丘のことを聞こう', 'Ask the guide about the Nameless Hill')})
d_text('guest_town_guide_whale', {
    'ch1m_g1': ('見てきたのかい。あの墓には、だれの名も刻まないんだ。\n名を刻んだら、その人はもう戻らないことになる。鯨見じゃ、そう言うのさ。',
                'You went to see them? We carve no names on those graves.\nCarve a name, and that person is never coming back. That\'s what we say in Kujirami.'),
    'ch1m_g2': ('背から戻らなかった人は、みんなあそこにいる。帰ってくるかもしれないから、名前は空けておくんだ。\n……あんた、どこかで見た顔のような気がするね。',
                'Everyone who never came back from the whale\'s back is up there. We leave the names blank in case they return.\n...You know, your face looks familiar somehow.'),
    'ch1m_g3': ('背へ上るなら、イサナに会うといい。岩鯨を一番よく見ている人だ。\nそれと、町の南東の小石の野営には気をつけて。野盗が、都へ行く荷を狙ってるんだ。',
                'If you mean to climb the back, see Isana. Nobody watches the stone whale more closely.\nAnd watch out for Koishi\'s Camp southeast of town. Bandits there go after the loads bound for the capital.'),
    'ch1m_g3.ok': ('野営を見てくる。', 'I\'ll look into the camp.'),
})

q_text('ch1/koishi_camp', ('小石の野営', 'Koishi\'s Camp'),
       ('都へ運ぶ荷を狙う野盗が、町の南東の小石の野営にいる。野営を払い、頭目に宛てた手紙を読む。',
        'Bandits who prey on loads bound for the capital hold Koishi\'s Camp southeast of town. Clear the camp and read the letter left for its leader.'),
       ('手紙は、ミオという兄から末弟のコイシに宛てたものだった。「母の分を返してもらうだけだ」\n兄弟はほかにもいるらしい。別の土地の野営にも、同じような手紙があるかもしれない。',
        'The letter was from a brother named Mio to Koishi, the youngest: "We are only taking back Mother\'s share."\nThere seem to be more brothers. Other camps in other lands may hold letters like this one.'),
       {'camp.journal': ('案内人が言っていた。町の南東の野営に野盗が居ついて、都へ運ぶ荷を狙っている。\n頭目は、コイシという若い男だという。',
                         'The guide said bandits have settled in a camp southeast of town and go after the loads bound for the capital.\nTheir leader is a young man called Koishi.'),
        'camp.reach': ('町の南東の、小石の野営へ行こう', 'Go to Koishi\'s Camp'),
        'camp.lead': ('案内人「小石の野営は町の南東だよ。荷車が二台やられた」', 'Guide: "Koishi\'s Camp is southeast of town. They\'ve already hit two carts."'),
        'clear.journal': ('野営には、コイシの一味がいる。', 'Koishi\'s gang holds the camp.'),
        'clear.kill': ('小石の野営の野盗を退けよう', 'Drive off Koishi\'s gang'),
        'letter.journal': ('焚き火のそばに、板が立ててある。だれかがコイシに宛てた手紙だ。',
                           'A board stands by the campfire. It is a letter someone wrote to Koishi.'),
        'letter.read': ('野営の手紙を読もう', 'Read the letter at the camp')})

q_text('ch1/moss_barrow', ('苔塚の火', 'The Fire at the Moss Barrow'),
       ('小石の野営から、東の苔塚のあたりに煙が見えた。墓守のいない塚で、だれが火を焚いているのか見に行く。',
        'From Koishi\'s Camp you saw smoke near the Moss Barrow to the east. Find out who keeps a fire at a barrow with no keeper.'),
       ('三つめの灯のそばに、鯨見の結び方で縛った薪の束があった。町のだれかが、まだ火を絶やさずにいる。\n背から戻る人が、この火を目印に帰ってこられるように。',
        'By the third lamp lay a bundle of firewood tied with a Kujirami knot. Someone from town still keeps it burning,\nso that anyone returning from the whale\'s back can find their way home by it.'),
       {'barrow.journal': ('野営から東を見ると、苔塚のあたりに細い煙が上がっていた。\n塚の墓守は、ずっと前にいなくなったはずだ。',
                           'Looking east from the camp, you saw a thin line of smoke above the Moss Barrow.\nThe barrow\'s keeper is supposed to have left long ago.'),
        'barrow.reach': ('野営の東の、苔塚へ行こう', 'Go to the Moss Barrow'),
        'lights.journal': ('塚を囲む苔の立石に、灯が三つ消えている。だれかがともして回っていたらしい。\n塚のまわりでは、骸の兵が起きだしている。払いながら、灯をともして回ろう。',
                           'Three lamps on the mossy standing stones have gone out. Someone used to light them.\nBone soldiers are stirring around the barrow. Fight them off and light the lamps again.'),
        'lights.deed': ('立石の足もとに立ち、灯をともそう', 'Light the lamps by the stones')})

q_text('ch1/northwatch', ('北見の塔', 'The Northwatch Tower'),
       ('イサナの頼み。町の西の北見の塔に、昔の見張りが岩鯨のことを刻んだ壁がある。読みに行く。',
        'Isana\'s request. The Northwatch Tower west of town has a wall where an old lookout carved notes on the stone whale. Go and read it.'),
       ('「北の丘が一晩で形を変えた。岩鯨が寝返った」\n岩鯨は眠るとき、丘ごと寝返るのかもしれない。昔の見張りは、それを見ていたのだ。',
        '"The northern hill changed shape in one night. The stone whale rolled over."\nPerhaps the whale rolls over, hills and all, when it sleeps. The old lookout saw it happen.'),
       {'ask.journal': ('イサナが何か言いたそうにしている。', 'Isana seems to have something to say.'),
        'ask.talk': ('イサナと話そう', 'Talk to Isana'),
        'tower.journal': ('イサナが言っていた。町の西の北見の塔は、鯨見の見張り台ができる前の見張りの塔だ。\n最後の見張りが、壁に何かを刻んでいったという。',
                          'Isana said the Northwatch Tower west of town was the lookout before Kujirami had its own.\nThe last lookout carved something on its wall before leaving.'),
        'tower.reach': ('町の西の、北見の塔へ行こう', 'Go to the Northwatch Tower'),
        'tower.lead': ('イサナ「北見の塔は町の西だ。壁の字を読んできてくれ」', 'Isana: "The Northwatch Tower is west of town. Read what\'s on the wall."'),
        'clear.journal': ('塔のまわりを、丘の獣や苔の亡者がうろついている。', 'Hill beasts and moss dead prowl around the tower.'),
        'clear.kill': ('北見の塔のまわりの敵を払おう', 'Clear the foes around the tower')})
d_text('whale_chaser', {
    'ch1m_i1': ('北見の塔を知ってるか。町の西の、崩れかけた塔だ。\n鯨見の見張り台ができる前は、あそこから岩鯨を見ていた。',
                'Do you know the Northwatch Tower? The half-fallen tower west of town.\nBefore Kujirami had its own lookout, that is where people watched the whale.'),
    'ch1m_i2': ('最後の見張りが、壁に何か刻んでいったらしい。俺は読みそびれた。\n背へ上る前に、あんたの目で読んできてくれ。岩鯨のくせが、何か分かるかもしれない。',
                'The last lookout carved something on the wall, they say. I never got around to reading it.\nRead it for me before you climb the back. It might tell us something about the whale\'s habits.'),
    'ch1m_i2.ok': ('塔へ行ってみる。', 'I\'ll go to the tower.'),
})

q_text('ch1/whale_nostril', ('鯨の鼻の洞', 'The Whale\'s Nostril'),
       ('旅の職人の頼み。巨神の肋骨の北東にある鯨の鼻の洞で、洞の息を聞いてくる。',
        'The artisan\'s request. Go to the Whale\'s Nostril, a cave northeast of the Titan Ribs, and listen to it breathe.'),
       ('洞の奥で、風が吸って吐いてを繰り返していた。上の空をゆく岩鯨の息と、同じ間で。\n背の上で迷ったら、この間で歩けばいい。職人はそう言っていた。',
        'Deep in the cave, the wind drew in and out, in the same rhythm as the stone whale breathing in the sky above.\nIf you lose your way on the back, walk to that rhythm. So the artisan said.'),
       {'ask.journal': ('旅の職人が、荷車のそばで手招きしている。', 'The artisan is beckoning you over by the cart.'),
        'ask.talk': ('旅の職人と話そう', 'Talk to the artisan'),
        'cave.journal': ('職人の話では、巨神の肋骨の北東に、息をする洞がある。\n土地の人は、鯨の鼻の洞と呼ぶ。',
                         'The artisan says a cave that breathes lies northeast of the Titan Ribs.\nLocals call it the Whale\'s Nostril.'),
        'cave.reach': ('巨神の肋骨の北東の、鯨の鼻の洞へ行こう', 'Go to the Whale\'s Nostril'),
        'cave.lead': ('職人「洞は巨神の肋骨の北東だ。耳をすませて行け」', 'Artisan: "The cave is northeast of the Titan Ribs. Keep your ears open."'),
        'breath.journal': ('洞の岩は、地面から顔を出した鯨の頭の形をしている。左の目、右の目、うしろの背。\n三つの所で耳をすませば、息の間が分かるはずだ。骸の兵には気をつけよう。',
                           'The rock is shaped like a whale\'s head rising from the ground: the left eye, the right eye, the back behind.\nListen at all three to learn the rhythm of its breath. Watch out for bone soldiers.'),
        'breath.deed': ('鯨の岩のそばで、息を聞こう', 'Listen to the whale rock breathe')})
d_text('artisan', {
    'ch1m_a1': ('巨神の肋骨から北東へ行くと、鯨の鼻と呼ばれる洞がある。\n洞が息をする、と土地の者は言う。', 'Northeast of the Titan Ribs there\'s a cave they call the Whale\'s Nostril.\nThe locals say it breathes.'),
    'ch1m_a2': ('洞の息は、上の岩鯨の息と同じ間で揺れるそうだ。俺の耳じゃ、もう聞き分けられん。\n背に上る前に、あんたの耳で聞いておけ。骸が入りこんでいるから、気をつけろ。',
                'They say its breath sways in time with the whale above. My ears can\'t tell anymore.\nListen with your own before you climb the back. Bones have crept inside, so be careful.'),
    'ch1m_a2.ok': ('聞いてくる。', 'I\'ll go listen.'),
})

# ---- 二章
q_text('ch2/harbor_light', ('渡し場の灯', 'The Ferry Light'),
       ('汐守の港に着いた。港で待つイサナと灯台守に会い、島へ渡る手がかりを探す。',
        'You reach Shiomori harbor. Meet Isana, who waits by the water, and the lightkeeper, and look for a way to the island.'),
       ('「塩の道を行け。潮の読み方は、道の先の蔵にある」\n灯台守はそう言って、浜の白い柱を指さした。',
        '"Walk the salt road. How to read the tide is in the store at its end."\nThe keeper pointed at the white posts along the beach.'),
       {'arrive.journal': ('イサナが言っていた。次の欠片は、東の海の島の中にある。まずは汐守の港へ。\n港へは、都の東の船着き場から渡し船が出ている。',
                           'Isana said the next fragment is inside an island in the eastern sea. First, go to Shiomori harbor.\nA ferry runs there from the capital\'s east dock.'),
        'arrive.arrive': ('汐守の港へ行こう', 'Go to Shiomori harbor'),
        'isana.journal': ('イサナは先に港へ来ているはずだ。海は苦手だと言っていたのに。\n水際で、海に背を向けて立っているだろう。',
                          'Isana should already be at the harbor, despite saying the sea is hard to bear.\nLook at the water\'s edge, facing away from the waves.'),
        'isana.talk': ('港のイサナと話そう', 'Talk to Isana at the harbor'),
        'light.journal': ('港の人の話では、町の西の渡し場に古い灯がある。\nその灯は、海でなく空を照らすのだという。',
                          'The harbor folk say there is an old light at the ferry landing west of town.\nIt lights the sky, not the sea.'),
        'light.reach': ('町の西の、渡し場の灯へ行こう', 'Go to the Ferry Light'),
        'light.lead': ('港の人「渡し場の灯を見たかい。あれは空のための灯なんだよ」', 'Harbor folk: "Seen the Ferry Light? It\'s a light for the sky."'),
        'keeper.journal': ('灯の碑には「潮殻が迷わぬように」とあった。\n港で灯を守る灯台守なら、島へ渡る手立てを知っているかもしれない。',
                           'The stone by the light said "so the Tide Shell never strays."\nThe lightkeeper in town may know how to reach the island.'),
        'keeper.talk': ('灯台守に、島へ渡る手立てを聞こう', 'Ask the lightkeeper about the island')})
d_text('guest_tide_lightkeeper', {
    'ch2m_k1': ('渡し場の灯を見てきたか。あれは、わしの師の師が灯した火だ。\n海の者のためじゃない。空の島が、帰り道を迷わんようにな。',
                'You saw the Ferry Light? My teacher\'s teacher lit that fire.\nNot for sailors. So the island in the sky never loses its way home.'),
    'ch2m_k2': ('島へ渡りたい、か。……島は、潮の引く日に岸へ寄る。\nその日を読めねば、渡れん。',
                'You want to cross to the island... It comes close to shore on the day the tide pulls back.\nIf you can\'t read that day, you can\'t cross.'),
    'ch2m_k3': ('浜に白い柱が並んでおるだろう。塩の道だ。昔の潮の民が、塩を運んだ道でな。\n柱の刻みを五つたどれ。道の先の沈んだ蔵に、潮の読み方が残っとるはずだ。',
                'See the white posts on the beach? That\'s the salt road. The old tide folk carried salt along it.\nFollow five of the carved posts. The sunken store at the end should still hold how to read the tide.'),
    'ch2m_k3.ok': ('塩の道をたどってみる。', 'I\'ll follow the salt road.'),
})

q_text('ch2/salt_road', None, None,
       ('「潮は読める。待て」——蔵の奥の刻みは、自分の字に似ていた。\nあとは、沖へ渡る足だ。渡し守に借りた舟で、沖の難破船へ。',
        '"The tide can be read. Wait." The carving deep in the store looked like your own hand.\nNow to cross the water: take the ferryman\'s skiff out to the wreck.'),
       {'road.lead': ('灯台守「柱の刻みを五つたどれ。道の先に、沈んだ蔵がある」', 'Lightkeeper: "Follow five carved posts. The sunken store is at the end."'),
        'road.journal': ('灯台守が言っていた。潮を読めねば、島へは渡れん、と。\n浜には白い柱が並んでいて、塩の道と呼ばれている。柱には潮の刻みがある。五つたどれば、沈んだ塩の蔵に着く。',
                         'The lightkeeper said you can\'t cross to the island unless you can read the tide.\nWhite posts line the beach. They are called the salt road, and each is carved with tide marks. Follow five and you reach the sunken salt store.')})

q_text('ch2/torn_nets', ('網干し小屋', 'The Net-Dryer Huts'),
       ('渡し守は小舟を貸してくれた。その代わりに、跡地へ向かう道の途中の網干し小屋で、散らばった網を集める。',
        'The ferryman lends you a skiff. In return, gather his scattered nets at the huts on the way to the ruins.'),
       ('網は小屋の柱に掛けておいた。これで渡し守が取りに来られる。\n小屋の碑には「網に首がかかった。西の砂に返した」とあった。',
        'You hung the nets on the hut posts, ready for the ferryman to fetch.\nThe stone by the huts read: "A head came up in the net. We gave it back to the western sand."'),
       {'ask.journal': ('島へ渡るには、沖へ出る舟もいる。\n港の渡し守に頼んでみよう。',
                        'To reach the island you will also need a boat to go out to sea.\nAsk the ferryman at the harbor.'),
        'ask.talk': ('渡し守に、舟を借りられないか頼もう', 'Ask the ferryman to lend you a boat'),
        'huts.journal': ('渡し守の網と櫂は、港の北東の網干し小屋に置いたままだという。浜の白い柱へ向かう道の途中だ。\n小屋に磯走りが群れていて、渡し守は近づけないらしい。',
                         'The ferryman left his nets and oars at the net huts northeast of the harbor, on the way to the white posts.\nReef scuttlers have swarmed the huts, and the old man can\'t get near.'),
        'huts.reach': ('港の北東の、網干し小屋へ行こう', 'Go to the Net-Dryer Huts'),
        'nets.journal': ('渡し守の網が、小屋のまわりに三つ散らばっている。磯走りが引きずっていったらしい。\n磯走りを追い払いながら、網を集めよう。',
                         'Three of the ferryman\'s nets lie scattered around the huts. The reef scuttlers must have dragged them off.\nDrive the scuttlers away and gather the nets.'),
        'nets.deed': ('散らばった網を集めよう', 'Gather the scattered nets')})
d_text('guest_tide_ferryman', {
    'ch2m_f1': ('舟を貸せ、だと？　……持っていけ。島へ渡ろうって顔だ。\n沈めるなよ。返さなくていい、とは言っとらんぞ。',
                'Lend you a boat? ...Take it. You have the look of someone crossing to the island.\nDon\'t sink it. I never said you could keep it.'),
    'ch2m_f1b': ('代わりに頼みがある。網と櫂を、北東の網干し小屋に置いたままでな。\n磯走りが群れて、わしの足じゃ近づけん。浜の柱へ行く道の途中だ、払ってきてくれ。',
                 'In return, a favor. My nets and oars are still at the net huts to the northeast.\nReef scuttlers swarm the place and my legs won\'t get me past them. It\'s on the way to the posts on the beach. Clear them for me.'),
    'ch2m_f1c': ('それと、もう一つ。跡地の西の浜の澪の野営の連中が、渡しの荷を奪っていく。\n沖へ出るなら、あいつらに気をつけろ。',
                 'One more thing. The gang at Mio\'s Camp, on the beach west of the ruins, keeps taking the ferry\'s cargo.\nIf you\'re going out to sea, watch out for them.'),
    'ch2m_f1c.ok': ('小屋を空けてくる。', 'I\'ll clear the huts.'),
})

q_text('ch2/ebb_boat', None,
       ('渡し守に借りた舟で沖の難破船へ渡り、潮の民のページを探す。', 'Take the ferryman\'s skiff out to the wreck offshore and look for the tide folk\'s page.'),
       ('貝を耳に当てると、潮の数え方が分かった。……島は、待つ者のところへ寄るのだという。\nこれで、島へ渡る支度がそろった。',
        'Holding the shell to your ear, you learn how to count the tide. ...The island comes to those who wait.\nYou are ready to cross to the island.'),
       {'boat.lead': ('渡し守「沈めるなよ」', 'Ferryman: "Don\'t sink it."'),
        'boat.journal': ('舟は渡し守に借りられる。なくしたら、港の道具屋でも買える。\n沖には古い船が傾いている。イサナは、潮の数え方を教える貝があそこにある、と言っていた。',
                         'The ferryman lends skiffs. If you lose yours, the harbor\'s tool shop sells them.\nAn old ship lists offshore. Isana said the shell that teaches you to count the tide is there.'),
        'boat.boat': ('小舟を持とう（渡し守か港の道具屋）', 'Get a skiff (ferryman or tool shop)')})

q_text('ch2/ebb_road', None, None,
       ('「持っていてくれ。俺が持つと、海へ返したくなる」\nイサナは名板をこちらへ押し返し、それきり海を見なかった。',
        '"Keep it. If I hold it, I\'ll want to give it back to the sea."\nIsana pushed the nameplate back to you and did not look at the sea again.'),
       {'plate.journal': ('海の底の道の先で、割れた船の名板を拾った。読めるのは一文字だけ。「勇」。\n港のイサナに見せよう。',
                          'At the end of the seabed road you picked up a broken ship\'s nameplate. Only the first letters can be read: “ISA”.\nShow it to Isana at the harbor.'),
        'plate.talk': ('港のイサナに、船の名板を見せよう', 'Show the nameplate to Isana at the harbor'),
        'plate.lead': ('名板の字は、波に削られて一文字だけ残っていた。', 'The waves had worn the plate down to a single character.')})

q_text('ch2/mio_camp', ('澪の野営', 'Mio\'s Camp'),
       ('渡しの荷を奪う野盗は、跡地の西の浜の澪の野営にいる。野営を払い、頭目に宛てた手紙を読む。',
        'The bandits who rob the ferry are at Mio\'s Camp on the beach west of the ruins. Clear the camp and read the letter left for its leader.'),
       ('手紙は、ツムジという兄からだった。「沢渡が埋まった夜、都は門を閉じた。忘れるな」\nミオたちは、都を恨んで港の荷を奪っていたのかもしれない。',
        'The letter was from a brother named Tsumuji: "The night Sawatari was buried, the capital shut its gate. Never forget."\nPerhaps Mio\'s gang robbed the harbor out of hatred for the capital.'),
       {'camp.journal': ('渡し守が言っていた。跡地の西の浜に野盗の野営があり、渡しの荷を奪っていく。\n頭目は、ミオという若い男だという。',
                         'The ferryman said a bandit camp on the beach west of the ruins keeps robbing the ferry.\nIts leader is a young man called Mio.'),
        'camp.reach': ('跡地の西の、澪の野営へ行こう', 'Go to Mio\'s Camp'),
        'clear.journal': ('野営には、ミオの一味がいる。', 'Mio\'s gang holds the camp.'),
        'clear.kill': ('澪の野営の野盗を退けよう', 'Drive off Mio\'s gang'),
        'letter.journal': ('武器の棚のそばに、板が立ててある。誰かがミオに宛てた手紙だ。',
                           'A board stands by the weapon rack. It is a letter someone wrote to Mio.'),
        'letter.read': ('野営の手紙を読もう', 'Read the letter at the camp')})

# ---- 三章
q_text('ch3/kite_village', ('風待の里', 'Kazamachi'),
       ('風に逆らう嵐を追って、風待の里へ。里の長に風の民の話を聞き、火のそばで待つイサナに会う。',
        'Follow the storm that flies against the wind to Kazamachi. Hear the elder\'s tale of the wind folk and meet Isana by the fire.'),
       ('「昇るのは、お前だけでいい」\nイサナは火のそばに座ったまま、峰のほうを見ていた。',
        '"Only you need to climb."\nIsana stayed seated by the fire, looking toward the peaks.'),
       {'arrive.journal': ('次の巨神は、嵐を着て飛ぶという。嵐の高地の風待の里へ向かおう。\n里は都の西、街道の先にある。',
                           'The next titan is said to fly wearing a storm. Head for Kazamachi in the storm highlands.\nThe village lies west of the capital, at the end of the highway.'),
        'arrive.arrive': ('風待の里へ行こう', 'Go to Kazamachi'),
        'elder.journal': ('里の長は、風の民の末だという。嵐の鳥のことを、誰より知っているはずだ。',
                          'The village elder descends from the wind folk. No one knows more about the storm bird.'),
        'elder.talk': ('里の長に、嵐の話を聞こう', 'Ask the elder about the storm'),
        'barrow.journal': ('里の長が言っていた。里の西の風切り塚に立てば、風がどこを指すか分かる、と。',
                           'The elder said that standing on the Windcut Barrow west of the village shows you where the wind points.'),
        'barrow.reach': ('里の西の、風切り塚へ行こう', 'Go to the Windcut Barrow'),
        'blades.journal': ('塚を囲む岩の刃は、みな同じほうへなびいている。根もとに立てば、風の通り道が分かりそうだ。',
                           'The blades of rock around the barrow all lean the same way. Stand at their roots and you may feel where the wind runs.'),
        'blades.deed': ('岩の刃の根もとで、風の向きを確かめよう', 'Feel the wind under the blades'),
        'isana.journal': ('塚の碑には「風が指している」とあった。風は、峰のほうへ流れていた。\nイサナは里の焚き火のそばにいる。見たことを話そう。',
                          'The barrow stone said "the wind points." It was flowing toward the peaks.\nIsana is by the village campfire. Tell Isana what you saw.'),
        'isana.talk': ('火のそばのイサナと話そう', 'Talk to Isana by the fire')})
d_text('guest_storm_elder', {
    'ch3m_e1': ('嵐を追ってきたか。……風の民の末としては、止めねばならんのだろうな。', 'You followed the storm here... As one of the wind folk\'s line, I suppose I ought to stop you.'),
    'ch3m_e2': ('わしらの祖先は、雲の上の影を神と呼んだ。雷を連れてくる鳥は、影の使いだと思っておった。\n……見誤っておったのは、どちらだったのか。',
                'Our ancestors called the shadow above the clouds a god. They thought the bird that brings the thunder was its messenger.\n...I wonder which of them they had wrong.'),
    'ch3m_e3': ('西の風切り塚へ行ってみるといい。あそこに立つと、風がどちらを指すか分かる。\nそれと、北東の旋風の野営の連中が、避雷の塔の銅を剥いでいく。雷が迷えば、里に落ちる。',
                'Go to the Windcut Barrow in the west. Stand there and you\'ll see which way the wind points.\nAlso, the gang at Tsumuji\'s Camp to the northeast keeps stripping copper from the lightning towers. If the lightning strays, it falls on the village.'),
    'ch3m_e3.ok': ('塚へ行ってみる。', 'I\'ll go to the barrow.'),
})

q_text('ch3/lightning_pillars', None, None,
       ('「塔の下に、まだ番がおったか。……祖先は、雷を地の下へ逃がしておったのだな」\n次は、雷の中を抜ける身のこなしだ。旅の職人が、焼けた塔の話をしていた。',
        '"So there was still a guardian under the tower... Our ancestors really did send the lightning into the ground."\nNext, moving through lightning. The travelling artisan spoke of a burnt tower.'),
       {'raise.journal': ('里の長が言っていた。「祖先は、銅の柱で雷を地へ逃がした。峰の塔の跡の下に、その間が残っておるはずだ」\n塔の跡の門の石に触れれば、パーティーの皆で下へ降りられる。',
                          'The elder said: "Our ancestors sent lightning into the earth through copper pillars. The chamber should still lie under the ruined tower on the peak."\nTouch the gate stone at the ruin and your whole party descends.'),
        'raise.lead': ('里の長「嵐へ行くなら、雷を知っておけ。祖先は、銅の柱で雷を逃がした」', 'Elder: "If you\'re going into the storm, learn the lightning. Our ancestors let it go through copper pillars."')})

q_text('ch3/ridge_hut', ('峰の番小屋', 'The Ridge Hut'),
       ('嵐の夜に旅の者が逃げ込む峰の番小屋に、帯電毛玉が巣くった。峰へ上る前に、山小屋の番に頼まれて小屋を空ける。',
        'Static puffs have nested in the ridge hut where travellers flee on stormy nights. Before you climb, the hut keeper asks you to clear it.'),
       ('小屋は静かになった。碑には「小屋より、南の苔の祠のほうが固い」とある。\n……番は、それを知っていて小屋を守っているのだろう。',
        'The hut is quiet. Its stone says the mossy shrine to the south is sturdier than the hut.\n...The keeper must know that, and keep the hut anyway.'),
       {'ask.journal': ('峰へ上る前に、里の山小屋の番が困っているらしい。峰の番小屋のことだという。',
                        'Before you climb, the village hut keeper seems to need help with the ridge hut.'),
        'ask.talk': ('山小屋の番に話を聞こう', 'Talk to the hut keeper'),
        'hut.journal': ('峰の番小屋は、里の南西の斜面にある。嵐の夜に、旅の者が逃げ込む小屋だという。',
                        'The ridge hut stands on the slope southwest of the village. Travellers flee there on stormy nights.'),
        'hut.reach': ('里の南西の、峰の番小屋へ行こう', 'Go to the Ridge Hut'),
        'clear.journal': ('小屋のまわりに、帯電毛玉と雷雲くらげが集まっている。毛が逆立つほどの雷気だ。',
                          'Static puffs and storm jellies crowd around the hut. The air crackles enough to raise your hair.'),
        'clear.kill': ('番小屋の帯電毛玉と雷雲くらげを払おう', 'Clear the puffs and jellies')})
d_text('guest_storm_hutkeeper', {
    'ch3m_h1': ('峰へ上るのか。……なら、その前に峰の番小屋を空けてきてくれんか。\n嵐の夜に旅の者が逃げ込む小屋なんだが、帯電毛玉が棲みついて、戸も開けられん。',
                'Climbing the peak? ...Then first, would you clear the ridge hut for me?\nTravellers flee there on stormy nights, but static puffs have moved in and you can\'t even open the door.'),
    'ch3m_h2': ('わしはもう、あそこまで上れん。\n……ゆうべ上った旅の人も、あの小屋では休めんかったはずだ。',
                'I can\'t climb that far anymore.\n...The traveller who went up last night couldn\'t have rested in that hut either.'),
    'ch3m_h2.ok': ('小屋を空けてくる。', 'I\'ll clear the hut.'),
})

q_text('ch3/tsumuji_camp', ('旋風の野営', 'Tsumuji\'s Camp'),
       ('避雷の塔の銅を剥いでいく野盗が、里の北東の旋風の野営にいる。野営を払い、頭目に宛てた手紙を読む。',
        'The bandits stripping copper from the lightning towers are at Tsumuji\'s Camp northeast of the village. Clear the camp and read the letter left for its leader.'),
       ('塔の銅は剥がされていたが、針の一本だけは残してあった。\n野営の手紙は、クロガネという兄からだった。「母は門の外で冷えた。鐘は鳴り止まなかった」',
        'The letter was from a brother named Kurogane: "Mother froze outside the gate. The bell rang on."\nThe copper had been stripped from the tower, but one needle was left in place.'),
       {'camp.journal': ('里の長が言っていた。旋風の野営の連中が、避雷の塔の銅を剥いでいく。雷が迷えば、里に落ちる。\n野営は里の北東にある。',
                         'The elder said the gang at Tsumuji\'s Camp keeps stripping copper from the towers. If the lightning strays, it hits the village.\nThe camp is northeast of the village.'),
        'camp.reach': ('里の北東の、旋風の野営へ行こう', 'Go to Tsumuji\'s Camp'),
        'clear.journal': ('頭目は、ツムジという男らしい。', 'Its leader seems to be a man called Tsumuji.'),
        'clear.kill': ('旋風の野営の野盗を退けよう', 'Drive off Tsumuji\'s gang'),
        'letter.journal': ('武器の棚のそばに、板が立ててある。誰かがツムジに宛てた手紙だ。',
                           'A board stands by the weapon rack. It is a letter someone wrote to Tsumuji.'),
        'letter.read': ('野営の手紙を読もう', 'Read the letter at the camp'),
        'tower.journal': ('野営のそばの雷受けの塔から、銅が剥がされているという。\n塔がどうなっているか、見てこよう。',
                          'Copper has been stripped from the Strike Tower near the camp.\nGo and see what state it is in.'),
        'tower.reach': ('野営のそばの、雷受けの塔へ行こう', 'Go to the Strike Tower')})

# ---- 四章
q_text('ch4/ash_village', ('灰炉の村', 'Hairo'),
       ('最後の欠片は、灰の下にある。灰炉の村で灰の民の生き残りに会い、荒らされた灰の墓所を鎮める。',
        'The last fragment lies under the ash. Meet the last of the ash folk in Hairo and quiet the ravaged Ash Graves.'),
       ('墓所の灰が静かになった。\n……足の下の、ずっと深いところで、何かが低く鳴った気がした。',
        'The ash in the graves lies still.\n...Far beneath your feet, something seemed to hum, low.'),
       {'arrive.journal': ('語り部が言っていた。最後の一つは灰の下。灰炉の村には、火を守る人たちがまだ残っているはずだ、と。\n村へは、都の南の船着き場から渡し船が出ている。',
                           'The storyteller said the last one lies under the ash, and that people who guard the fire still live in Hairo.\nA ferry runs there from the capital\'s south dock.'),
        'arrive.arrive': ('灰炉の村へ行こう', 'Go to Hairo'),
        'survivor.journal': ('村には、灰の民の生き残りがいるという。', 'They say one of the last ash folk lives in the village.'),
        'survivor.talk': ('灰の民の生き残りと話そう', 'Talk to the ash folk survivor'),
        'graves.journal': ('灰の民は、墓を掘らない。死んだ者を灰に混ぜる。\n村の東の灰の墓所を、熾り蟲が荒らしているという。',
                           'The ash folk dig no graves. They mix the dead into the ash.\nCinder mites are tearing up the Ash Graves east of the village.'),
        'graves.reach': ('村の東の、灰の墓所へ行こう', 'Go to the Ash Graves'),
        'clear.journal': ('墓所の灰を、熾り蟲がかき回している。夜には灰の屑も這い出す。',
                          'Cinder mites are churning the ash of the graves. At night, ash husks crawl out too.'),
        'clear.kill': ('墓所の熾り蟲と灰の屑を払おう', 'Clear the mites and husks')})
d_text('guest_ember_survivor', {
    'ch4m_s1': ('外の人か。……山を見に来たのなら、やめておいたほうがいい。\nあれは、山じゃない。', 'An outsider... If you came to see the mountain, you\'d better not.\nThat is no mountain.'),
    'ch4m_s2': ('灰の民は、墓を掘らない。死んだ者は、灰に混ぜる。\n火に預けたものは、灰になって戻ってくるから。', 'The ash folk dig no graves. We mix the dead into the ash.\nWhat you give to the fire comes back as ash.'),
    'ch4m_s3': ('東の灰の墓所を、熾り蟲が荒らしている。わたしの足じゃ、もう払えない。\n……その先の灰像の坑道にも、灰の民の像が埋まったままだ。',
                'Cinder mites are tearing up the Ash Graves to the east. My legs can\'t chase them off anymore.\n...And beyond them, in the Idol Mine, the ash folk\'s idols still lie buried.'),
    'ch4m_s3.ok': ('墓所へ行ってくる。', 'I\'ll go to the graves.'),
    'ch4m_r1': ('……灰が止んだ。山が、息をやめた。\nあなたが止めたんだね。', '...The ash has stopped. The mountain stopped breathing.\nYou stopped it, didn\'t you.'),
    'ch4m_r2': ('灰の民は、火を預かって、返す民だった。\n返し方を忘れて、ずっと灰の下で待っていた。', 'The ash folk kept the fire, and gave it back.\nWe forgot how, and waited under the ash for a long time.'),
    'ch4m_r3': ('その身に付いた背の灰を、ひとつまみ、村の南の煤の炉に返してやってくれないか。\n灰の民の、最後の炉だ。',
                'Would you take a pinch of the ash on you from its back, and return it to the Soot Forge south of the village?\nIt is the ash folk\'s last forge.'),
    'ch4m_r3.ok': ('返してくる。', 'I\'ll return it.'),
})

q_text('ch4/iron_camp', ('鉄の野営', 'Kurogane\'s Camp'),
       ('跡地への道の脇に、野盗の頭目クロガネが野営を張った。焼けた砦の見張りに頼まれ、野営を払う。',
        'The bandit chief Kurogane has camped beside the road to the ruins. The fort watchman asks you to clear the camp.'),
       ('「恨む相手が、いなくなった」……か。\n見張りは長いこと黙ってから、道の先の東の空を見た。',
        '"None left to hate"... huh.\nThe watchman stayed silent a long while, then looked at the eastern sky down the road.'),
       {'ask.journal': ('跡地へは、村から東へ道が続いている。\n焼けた砦の見張りが、その道のことで話があるらしい。',
                        'A road runs east from the village toward the ruins.\nThe fort watchman wants a word about that road.'),
        'ask.talk': ('焼けた砦の見張りに話を聞こう', 'Talk to the fort watchman'),
        'camp.journal': ('村のすぐ北東、道の脇に鉄の野営がある。頭目はクロガネという大男だという。',
                         'Kurogane\'s Camp sits beside the road just northeast of the village. Its leader is a big man called Kurogane.'),
        'camp.reach': ('村の北東の、鉄の野営へ行こう', 'Go to Kurogane\'s Camp'),
        'clear.journal': ('野営の野盗が、道を行く者を見張っている。', 'The bandits at the camp watch everyone on the road.'),
        'clear.kill': ('鉄の野営の野盗を退けよう', 'Drive off Kurogane\'s gang'),
        'letter.journal': ('武器の棚のそばに、書付が立ててある。頭目の字だ。', 'A note stands by the weapon rack, in the chief\'s hand.'),
        'letter.read': ('頭目の書付を読もう', 'Read the chief\'s note'),
        'back.journal': ('野営は静かになった。見張りに知らせよう。', 'The camp is quiet. Tell the watchman.'),
        'back.talk': ('見張りに、野営を払ったと知らせよう', 'Tell the watchman the camp is cleared')})
d_text('guest_ember_watch', {
    'ch4m_w1': ('跡地へ行くのか。……なら、先に頼みがある。\n村の北東の鉄の野営に、クロガネという頭目が居座った。道を行く者の荷を、片っぱしから取り上げている。',
                'Heading for the ruins? ...Then I have a favor first.\nA chief named Kurogane has settled in the camp northeast of the village. He takes the cargo of everyone on the road.'),
    'ch4m_w2': ('野盗はこれまでもいたが、あいつは違う。奪った荷に手をつけず、ただ積んでいるんだ。\n……何を待っているのか、分からん。',
                'We\'ve had bandits before, but he\'s different. He never touches what he takes. He just piles it up.\n...I can\'t tell what he\'s waiting for.'),
    'ch4m_w2.ok': ('野営を見てくる。', 'I\'ll look at the camp.'),
    'ch4m_w3': ('払ってきたか。……書付？　見せてくれ。', 'You cleared it? ...A note? Let me see.'),
    'ch4m_w4': ('「門番の墓を見つけた。母の隣だった。恨む相手が、いなくなった」\n……あいつは、荷を返す相手を待っていたのかもしれんな。',
                '"I found the gatekeeper\'s grave, beside Mother\'s. None left to hate."\n...Maybe he was waiting for someone to give the cargo back to.'),
    'ch4m_w4.ok': ('……そうかもしれない。', '...Maybe.'),
})

q_text('ch4/idol_mine', ('灰像の坑道', 'The Idol Mine'),
       ('灰の民が拝んだ像が、東の坑道に埋まっている。生き残りの話を確かめに、坑道へ入る。',
        'The idols the ash folk prayed to lie buried in a mine to the east. Go in and see what the survivor meant.'),
       ('坑道の奥の小さな像も、どれも下を向いていた。\n拝む者の顔ではなく、足もとの、ずっと下を。',
        'The small idols deep in the mine all faced downward too.\nNot toward those who prayed to them, but toward the ground, far below.'),
       {'mine.journal': ('灰の民の生き残りが言っていた。東の灰像の坑道に、灰の民の像が埋まったままだ、と。\n跡地へ向かう道の途中にある。',
                         'The ash folk survivor said their idols still lie buried in the Idol Mine to the east.\nIt is on the way to the ruins.'),
        'mine.reach': ('村の東の、灰像の坑道へ行こう', 'Go to the Idol Mine'),
        'lights.journal': ('坑道の上に、灰に胸まで埋まった大きな像があった。手の前に、消えた灯が三つ残っている。\n灰の民がしていたように、灯をともそう。黒石の甲殻と熾吐きが寄ってくる。',
                           'Above the mine sits a great idol, buried to its chest in ash. Three dead lamps lie before its hands.\nLight them as the ash folk did. Basalt scorpions and ember spitters are closing in.'),
        'lights.deed': ('像の手の前に、灯をともそう', 'Light the lamps before the idol')})

q_text('ch4/fire_draught', None, None, None,
       {'town.lead': ('焼けた砦の見張り「炉の山へ行くなら、火除けの薬を持っていけ。灰の民のやり方は、村の薬師が知っとる」',
                      'Fort watchman: "If you\'re going to the forge mountain, take fire-ward draughts. The village apothecary knows the ash folk\'s way."'),
        'town.journal': ('焼けた砦の見張りが言っていた。灰の民は、火除けの薬を飲んでから炉に入った、と。\n作り方は灰炉の村の薬師が知っている。できたら、跡地の手前の消えた炉の坑にいる旅の職人に見せよう。',
                         'The fort watchman said the ash folk drank fire-ward draughts before entering the forge.\nThe Hairo apothecary knows how they are made. When you have them, show the travelling artisan at the dead forge pit before the ruins.'),
        'ash.kill': ('灰ひきずりか熾り蟲を三体倒そう', 'Defeat three ash draggers or cinder mites')})

q_text('ch4/forge_ruins', None,
       ('灰の民の炉跡を、消えた炉の坑の奥に探す。', 'Search the dead forge pit for the ash folk\'s forge.'),
       ('「四つ返したら、下へ」。……職人は、字ではなく、ページを書いた手を見ていた。',
        '"After four are returned, go down." ...The artisan looked not at the words, but at the hand that wrote them.'),
       {'pit.journal': ('旅の職人が言っていた。「この坑の奥に、灰の民の炉がある。古い灰の番人が、まだ火の番をしている」\n灰の殻は熱で割れやすい。床の亀裂が赤く脈を打ったら、そこを離れること。',
                        'The artisan said: "The ash folk\'s forge is deep in this pit. An old ash warden still tends its fire."\nAsh shells crack under heat. When cracks in the floor pulse red, move away.'),
        'tell.journal': ('冷えた金床の上に、破れたページがあった。坑の口にいる旅の職人に見せよう。',
                         'A torn page lay on the cold anvil. Show it to the artisan at the pit\'s mouth.'),
        'tell.talk': ('炉跡のページを、坑の口の旅の職人に見せよう', 'Show the page to the artisan')})
d_text('artisan', {
    'ch4m_a1': ('ページか。……字は読まん。俺が見るのは、手の跡だ。', 'A page... I don\'t read words. I read the marks of hands.'),
    'ch4m_a2': ('これを書いた手は、炉を閉じる手だった。火を消す手じゃない。返す手だ。\n……返したあとで、どこかへ降りるつもりだったんだろう。',
                'The hand that wrote this was closing a forge. Not putting out a fire. Giving it back.\n...And after that, it meant to go down somewhere.'),
    'ch4m_a2.ok': ('……下へ。', '...Down.'),
})

q_text('ch4/ash_return', ('灰を返す', 'Returning the Ash'),
       ('余燼の心臓は止まった。灰炉の村の生き残りに知らせ、灰の民の最後の炉へ灰を返す。',
        'The Ember\'s heart has stopped. Tell the survivor in Hairo, and return the ash to the ash folk\'s last forge.'),
       ('灰を炉に落とすと、冷えた炉の底で、拍が一つだけ鳴った。\n……それきり、炉は静かになった。',
        'When you drop the ash into the forge, a single beat sounds at the bottom of the cold hearth.\n...Then the forge falls silent.'),
       {'tell.journal': ('余燼の心臓が止まった。灰は止み、山は眠った。\n灰炉の村の生き残りに知らせよう。',
                         'The Ember\'s heart has stopped. The ash has ceased and the mountain sleeps.\nTell the survivor in Hairo.'),
        'tell.talk': ('灰の民の生き残りに、山が眠ったと知らせよう', 'Tell the survivor it sleeps'),
        'forge.journal': ('生き残りは、背の灰をひとつまみ、灰の民の最後の炉に返してほしいと言った。\n煤の炉は、村の南にある。',
                          'The survivor asked you to return a pinch of ash from its back to the ash folk\'s last forge.\nThe Soot Forge is south of the village.'),
        'forge.reach': ('村の南の、煤の炉へ行こう', 'Go to the Soot Forge')})

# ---- 目的の帯 (230 px) に収まらなかった元からの英語
T['quest.skyabyss.ch2.ebb_road.call.call'] = (None, 'Call the great ebb at the stakes')
T['quest.skyabyss.ch3.sub_isana_wait.climb.foot'] = (None, 'Reach the perched bird\'s feet')

# ---- 章の入口と出口（メインの頼みの文は skyabyss_story）
q_text('main_thunder', None, None, None,
       {'rumor.journal': ('欠片が二つになった。並べると、少し引き合っている。\n三つ目の心当たりは、都の語り部か、嵐の高地の風待の里で聞けるだろう。',
                          'You have two fragments now. Side by side, they pull at each other a little.\nThe storyteller in the capital, or the people of Kazamachi in the storm highlands, may know where the third is.'),
        'rumor.talk': ('語り部に、三つ目のことを尋ねよう', 'Ask the storyteller about the third'),
        'rumor.town': ('または、風待の里へ行こう', 'Or go to Kazamachi')})
q_text('main_ember', None, None, None,
       {'rumor.journal': ('残りは一つ。語り部は「最後の一つは、灰の下」と言っていた。\n灰の荒野の灰炉の村へ行けば、手がかりがあるだろう。鯨見のイサナも、何か見ているかもしれない。',
                          'One left. The storyteller said, "The last one is under the ash."\nHairo in the ash wastes should hold a clue. Isana in Kujirami may have seen something too.'),
        'rumor.talk': ('鯨見のイサナに、四つ目のことを尋ねよう', 'Ask Isana in Kujirami about the fourth'),
        'rumor.town': ('または、灰炉の村へ行こう', 'Or go to Hairo')})
q_text('main_key', None,
       ('一つになった鍵を、語り部かイサナに見せる。', 'Show the whole key to the storyteller or to Isana.'), None,
       {'show.journal': ('鍵は、雲の上を指さなかった。足もとのずっと下へ向かって、かすかに脈を打っている。\n都の語り部か、鯨見のイサナに見せに行こう。',
                         'The key did not point above the clouds. It beats faintly toward somewhere far beneath your feet.\nShow it to the storyteller in the capital or to Isana in Kujirami.'),
        'show.talk': ('都の語り部に、鍵を見せに行こう', 'Show the key to the storyteller'),
        'show.isana': ('または、鯨見のイサナに見せよう', 'Or show it to Isana in Kujirami')})


# 前の版で書いて、今は使わない文 (網干し小屋で渡し守へ戻る段をやめた)
HINTS = {
    'moss_barrow': [('一つめの灯がついた。', 'The first lamp is lit.'), ('二つめの灯がついた。塚の影が濃くなる。', 'The second lamp is lit. The barrow\'s shadow deepens.'), ('三つめの灯がついた。', 'The third lamp is lit.')],
    'whale_nostril': [('吸う音がする。長い。', 'It draws in a breath. A long one.'), ('間があく。吐く音はまだ来ない。', 'A pause. It has not breathed out yet.'), ('吐いた。空の鯨と、同じ間だ。', 'It breathes out, in time with the whale in the sky.')],
    'net_huts': [('一つめの網を拾った。貝がからんでいる。', 'You picked up the first net. It is tangled with shells.'), ('二つめの網を拾った。', 'You picked up the second net.'), ('三つめの網を拾った。これで全部だ。', 'You picked up the third net. That is all of them.')],
    'windcut_barrow': [('風は東から来ている。', 'The wind comes from the east.'), ('ここでも同じ向きだ。', 'It blows the same way here.'), ('どの刃も、峰のほうを指している。', 'Every blade points toward the peaks.')],
    'idol_mine': [('一つめの灯がついた。', 'The first lamp is lit.'), ('二つめの灯がついた。像の顔が見える。', 'The second lamp is lit. You can see the idol\'s face.'), ('三つめの灯がついた。像は、足もとを見ていた。', 'The third lamp is lit. The idol was looking at the ground.')],
}
for _place, _lines in HINTS.items():
    for _k, _v in enumerate(_lines):
        T[f'message.skyabyss.deed.{_place}.{_k + 1}'] = _v

REMOVED = [f'quest.skyabyss.{q}.{k}' for q in ('ch1.moss_barrow', 'ch1.whale_nostril', 'ch2.torn_nets', 'ch4.idol_mine') for k in ('clear.journal', 'clear.kill')] + ['quest.skyabyss.ch2.torn_nets.back.journal', 'quest.skyabyss.ch2.torn_nets.back.talk',
           'dialogue.skyabyss.guest_tide_ferryman.ch2m_f2', 'dialogue.skyabyss.guest_tide_ferryman.ch2m_f2b',
           'dialogue.skyabyss.guest_tide_ferryman.ch2m_f2b.ok', 'dialogue.skyabyss.guest_tide_ferryman.ch2m_f1b.ok']

# ---------------------------------------------------------------- 書く
def ns_of(key):
    rest = key.split('.', 2)[2]
    if key.startswith('message.'):
        return 'skyabyss_story'
    if key.startswith('quest.skyabyss.main_'):
        return 'skyabyss_story'
    if key.startswith('dialogue.skyabyss.'):
        for qid, (npc, _, nodes) in DIALOGUES.items():
            if rest.startswith(npc + '.'):
                return NS[qid.split('/')[0]]
    return NS[rest.split('.')[0]]


def main():
    for qid, data in NEW.items():
        save(os.path.join(QUEST, qid + '.json'), data)
    for qid in sorted(set(PATCHES) | set(REWARD_XP)):
        path = os.path.join(QUEST, qid + '.json')
        data, nl = load(path)
        if qid in PATCHES:
            PATCHES[qid](data)
        if qid in REWARD_XP:
            data.setdefault('reward', {})['xp'] = REWARD_XP[qid]
        save(path, data, nl)
    for rel, fn in DIALOGUE_PATCHES.items():
        path = os.path.join(DIALOGUE, rel)
        data, nl = load(path)
        fn(data)
        save(path, data, nl)
    for rel, (npc, entries, nodes) in DIALOGUES.items():
        out = {'npc': 'skyabyss:' + npc, 'extends': True, 'entries_first': True,
               'entries': [{'node': n, 'if': c} for n, c in entries], 'nodes': {}}
        for node, face, nxt, do in nodes:
            body = {'face': face}
            if do:
                body['do'] = do
            if nxt:
                body['next'] = nxt
            else:
                body['options'] = [{'id': 'ok', 'goto': 'end'}]
                if node + '.ok' not in [k.split('.', 3)[3] for k in T if k.startswith('dialogue.skyabyss.' + npc + '.')]:
                    T['dialogue.skyabyss.' + npc + '.' + node + '.ok'] = ('……', '...')
            out['nodes'][node] = body
        save(os.path.join(DIALOGUE, rel), out)
    # 文は、そのキーをもう持っている名前空間すべてに書く (無ければ章の名前空間)。日本語が None なら英語だけ直す
    langs = {}
    for ns in sorted(set(NS.values()) | {'skyabyss_story'}):
        for code in ('ja_jp', 'en_us'):
            path = os.path.join(RES, 'assets', ns, 'lang', code + '.json')
            data, nl = load(path)
            langs[(ns, code)] = (path, data, nl)
    for key in REMOVED:
        for (ns, code), (_, data, _) in langs.items():
            data.pop(key, None)
    for key, (ja, en) in T.items():
        homes = {ns for (ns, code), (_, data, _) in langs.items() if key in data} or {ns_of(key)}
        for ns in homes:
            for code, val in (('ja_jp', ja), ('en_us', en)):
                if val is not None:
                    langs[(ns, code)][1][key] = val
    for (ns, code), (path, data, nl) in langs.items():
        save(path, data, nl)
    print(('would change' if CHECK else 'wrote'), len(CHANGED), 'files')
    for c in CHANGED:
        print('  ', c)


if __name__ == '__main__':
    main()
