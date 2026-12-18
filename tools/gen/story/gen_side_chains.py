# -*- coding: utf-8 -*-
# 土地ごとのサイドの連作 (docs/review/side_quests_1217.md で選んだ案。鐘の野 A・岩鯨 A・潮殻 B・雷翼 A・余燼 A)。
# 今いる人 (野営の旅人・町の人・外れの集落の住人) の頼みの続きとして、3〜4 本の頼みを順に出す。
# 元の会話には手を入れず、足し書きの会話 (dialogue/side/guest_<人>.json、"extends": true) で入口と選択肢を足す。
# 行き先は依頼主から 150〜600 の名のある場所 (座標で選んだ)。人のいない場所の「明かし」は書き付けで見せ、選ぶのは人の前だけ。
#
#   python -X utf8 -I tools/gen/story/gen_side_chains.py
#
# 書くもの: data/skyabyss/quest/town/side_<連作>_<番号>.json・data/skyabyss/dialogue/side/guest_<人>.json・
#           assets/skyabyss_town/lang (ja_jp・en_us) の頼み・会話・品の言葉
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
RES = os.path.join(ROOT, 'src', 'main', 'resources')

# 土地ごと: 章・受けられる段・最後の箱・頼み 1 本の経験値
# 経験値は章の表 (自己テスト "xp table": クエストは章に要る経験値の 55% ±5) にほとんど余りがないので、
# 連作の報酬は鐘銭 (各頼みの coins の 2 倍) と品に寄せ、経験値は少しだけにする。
LAND = {
    'meadow': dict(chapter='titan_whale', min=0, box='skyabyss:box_rare_1', xp=2),
    'whale': dict(chapter='titan_whale', min=0, box='skyabyss:box_rare_1', xp=2),
    'tide': dict(chapter='titan_tide', min=1, box='skyabyss:box_rare_2', xp=5),
    'storm': dict(chapter='titan_storm', min=2, box='skyabyss:box_rare_3', xp=15),
    'ember': dict(chapter='titan_ember', min=3, box='skyabyss:box_rare_3', xp=30),
}

# 印の付いた品 (頼みの中で手に入れて渡すものと、名前の付いた小物): 鍵 → (品, (名), (説明))
TOK = {
    'pilgrim_shard': ('minecraft:iron_nugget', ('割れた鐘の欠片', 'Cracked Bell Shard'),
                      ('割れ鐘の畑の土から出た、厚い縁の欠片。', 'A thick-rimmed shard from the soil of the Cracked Bell Field.')),
    'pilgrim_bell': ('minecraft:gold_nugget', ('ヨシロウの鈴', "Yoshiro's Bell"),
                     ('巡礼のヨシロウが四十年腰に下げていた鈴。', 'The bell Yoshiro the pilgrim wore at his hip for forty years.')),
    'pilgrim_tag': ('minecraft:paper', ('鐘衛の札', 'Bellguard Tag'),
                    ('都の門の鐘衛の札。もう誰も名を呼ばない。', "A tag of the capital's gate bellguards. No one calls the name anymore.")),
    'gonji_wedge': ('minecraft:flint', ('ゴンジのくさび', "Gonji's Wedge"),
                    ('骨を割るための古いくさび。刃は欠けていない。', 'An old wedge for splitting bone. The edge is unchipped.')),
    'gonji_rib': ('minecraft:bone', ('一番肋の欠け', 'Chip of the First Rib'),
                  ('鯨骨の樹の根に抱かれていた骨。まだ温かい。', 'Bone held in the roots of the Whalebone Tree. Still warm.')),
    'gonji_tongue': ('minecraft:bone', ('鯨骨の鐘の舌', 'Whalebone Clapper'),
                     ('ゴンジが一番肋の欠けから削った、新しい鐘の舌。', 'A new bell clapper Gonji carved from the chip of the First Rib.')),
    'gonji_old': ('minecraft:bone', ('古い鐘の舌のかけら', 'Piece of the Old Clapper'),
                  ('ゴンジの爺さまが削った、すり減った鐘の舌のかけら。', "A worn piece of the clapper Gonji's grandfather carved.")),
    'fusa_note': ('minecraft:paper', ('生き残りの手記', "Survivor's Notes"),
                  ('塩で固くなった手記。「三日め、あいつは一人で小舟を出した」。', 'Notes stiff with salt. "Day three, he took the skiff out alone."')),
    'fusa_rope': ('minecraft:string', ('結び目の縄', 'Knotted Rope'),
                  ('潮待ちの樹の枝に結んであった縄。網繕いの結び方。', "Rope tied to a branch of the Tidewait Tree. A net mender's knot.")),
    'fusa_sail': ('minecraft:phantom_membrane', ('帆の切れ端', 'Scrap of Sail'),
                  ('沈み塔の上の段に挟まっていた、小舟の帆の切れ端。端は東を指して結んである。',
                   "A scrap of skiff sail caught on the Sunk Tower's top step. Its end is tied to point east.")),
    'fusa_net': ('minecraft:string', ('フサの網の端切れ', "Fusa's Net Scrap"),
                 ('フサが繕った網の端切れ。破れたところのまわりから寄せてある。', 'A scrap of the net Fusa mended, drawn in from around the tear.')),
    'fusa_east': ('minecraft:phantom_membrane', ('東を指す帆の切れ端', 'Sail Scrap Pointing East'),
                  ('フサの亭主が東を選んだしるし。', "The sign that Fusa's husband chose the east.")),
    'shimo_rule': ('minecraft:paper', ('子らの決まり書き', "Children's Rule Slip"),
                   ('子どもの字。「落ちた石は、地面に置くな。置けば、ただの石」。',
                    'A child\'s hand: "Never set a fallen stone on the ground. Set it down and it is just a stone."')),
    'shimo_stone': ('minecraft:flint', ('雷の落ちた石', 'Lightning-Struck Stone'),
                    ('折れ羽の塔の根もとの石。まだ温かい。地面に置けば、ただの石。',
                     'A stone from the foot of the Brokenwing Tower. Still warm. Set it down and it is just a stone.')),
    'shimo_chip': ('minecraft:flint', ('雷石のかけら', 'Thunderstone Chip'),
                   ('九つそろった雷石の環から欠けたかけら。', 'A chip from the Thunderstone Ring, now nine stones whole.')),
    'seki_copy': ('minecraft:paper', ('坑道の写し', 'Copy of the Mine'),
                  ('硫黄の坑道の口から写した道筋。下へ行くほど線が太い。', 'The paths traced at the mouth of the Sulfur Mine. The lines grow thicker going down.')),
    'seki_map': ('minecraft:paper', ('灰の荒野の写し図', 'Copy of the Ash Wastes Map'),
                 ('セキの地図の写し。余白のところだけ、あなたの線がある。', "A copy of Seki's map. Only the blank is in your hand.")),
    'seki_weight': ('minecraft:iron_nugget', ('セキの文鎮', "Seki's Paperweight"),
                    ('地図の余白を押さえていた文鎮。', 'The weight that held down the blank of the map.')),
}


def kill(target, count, text):
    return ('kill', target, count, text)


def go(place, text):
    return ('go', place, text)


def carry(tok, text):
    return ('carry', tok, text)


def hand(pid, text):
    return ('hand', pid, text)


def opt(oid, text, reply, ok=True, take=None, give=None):
    return dict(id=oid, text=text, reply=reply, ok=ok, take=take, give=give)


CHAINS = []


def chain(key, giver, land, base, hooks, order, menu, quests):
    CHAINS.append(dict(key=key, giver=giver, land=land, base=base, hooks=hooks, order=order, menu=menu, quests=quests))


# ================================================================ 鐘の野: 巡礼のヨシロウ (野営は都の北西)
chain('pilgrim', 'camp_pilgrim', 'meadow', 'town/camp_pilgrim', ['after'], 410,
      ('ほかに回りたい祠は？', 'Any other shrines you want to visit?'), [
    dict(
        title=('写しの祠', 'The Copied Shrine'),
        summary=('巡礼のヨシロウに頼まれて、南の鈴の祠で手を合わせ、碑の言葉を覚えてくる。',
                 'For Yoshiro the pilgrim, pray at the Bellcharm Shrine to the south and memorize what its stone says.'),
        done=('鈴の祠は、北の苔の祠の写しだった。ヨシロウは、四十年かけていちばん近くへ戻ってきたと笑った。',
              'The Bellcharm Shrine was a copy of the moss shrine to the north. Yoshiro laughed that forty years had brought him back to the nearest one.'),
        xp=30, coins=15,
        ask=('道祖の石、ありがとうよ。……欲を言えば、あと三つ回りたい所がある。\n'
             'まずは南の鈴の祠だ。わしの代わりに手を合わせて、碑に何と書いてあるか、覚えてきてくれんか。',
             'Thank you for the stone at the wayshrine. ...If I may be greedy, there are three more places I want to go.\n'
             'First, the Bellcharm Shrine to the south. Pray there for me, and remember what the stone says.'),
        ask_ok=('覚えてくる', "I'll remember it"),
        wait=('鈴の祠は南だ。碑の言葉を、ひとつも落とさずにな。', 'The Bellcharm Shrine is south. Every word on the stone, mind.'),
        stages=[
            dict(id='go', journal=('ヨシロウの代わりに、南の鈴の祠で手を合わせる。碑の言葉を覚えて帰ろう。',
                                   'Pray at the Bellcharm Shrine to the south for Yoshiro. Remember the words on the stone.'),
                 objs=[go('bellcharm_shrine', ('鈴の祠で手を合わせよう（野営から南）', 'Pray at the Bellcharm Shrine (south of the camp)'))]),
            dict(id='back', journal=('碑の言葉を覚えた。ヨシロウに伝えよう。', 'You remember the words. Tell Yoshiro.'),
                 objs=[hand('camp_pilgrim', ('巡礼のヨシロウに、碑の言葉を伝えよう', 'Tell Yoshiro the pilgrim what the stone said'))]),
        ],
        report={'back': dict(pid='camp_pilgrim', line=('戻ったか。碑には、何と？', "You're back. What did the stone say?"), options=[
            opt('a', ('「北の苔の祠が本当の祠。ここはその写し」と伝える', '"The moss shrine to the north is the true shrine. This is its copy."'),
                ('写し……。そうか、わしは四十年、写しに手を合わせとったのか。\n'
                 'いや、笑うところだな。北の苔の祠……わしが毎朝見とる、あの苔むした道祖のことだろう。\n'
                 '遠回りをして、いちばん近くへ戻ってきたわけだ。',
                 "A copy... So for forty years I've been praying to a copy.\n"
                 "No, that's a thing to laugh at. The moss shrine to the north... that'll be the mossy wayshrine I look at every morning.\n"
                 "All that long way round, and I end up back at the nearest one.")),
            opt('b', ('「旅の無事を、小石一つで願う」と伝える', '"Pray for a safe journey with a single pebble."'),
                ('それは道祖の言葉だろう。わしでも覚えとる。\n……鈴の祠の碑を、もう一度見てきてくれんか。',
                 "That's the wayshrine's words. Even I know those.\n...Would you go and look at the Bellcharm Shrine's stone again?"), ok=False),
        ])},
    ),
    dict(
        title=('黙った者たち', 'Those Who Fell Silent'),
        summary=('巡礼のヨシロウに頼まれて、鐘衛の墓所を荒らす野犬を払い、墓所の碑を読んでくる。',
                 "For Yoshiro the pilgrim, drive the feral dogs from the Bellguard Graves and read the graveyard's stone."),
        done=('鐘衛の墓所の野犬を払った。ヨシロウは、自分の墓もそこに用意してあると言った。',
              'You drove the dogs from the Bellguard Graves. Yoshiro said his own grave waits there too.'),
        xp=30, coins=15,
        ask=('次は、都の南の鐘衛の墓所だ。都の鐘を守った者たちが眠っとる。\n'
             'このごろ野犬が墓を掘り返すと聞いた。追い払って、墓所の碑を読んできてくれ。',
             'Next, the Bellguard Graves south of the capital. Those who guarded its bells sleep there.\n'
             "I hear feral dogs have been digging at the graves. Drive them off, and read the graveyard's stone for me."),
        ask_ok=('行ってくる', "I'll go"),
        wait=('鐘衛の墓所は、都の南だ。野犬は群れる。気をつけてな。', 'The Bellguard Graves are south of the capital. The dogs run in packs. Take care.'),
        stages=[
            dict(id='go', journal=('都の南の鐘衛の墓所で、墓を荒らす野犬を払い、碑を読もう。',
                                   'At the Bellguard Graves south of the capital, drive off the dogs digging at the graves and read the stone.'),
                 objs=[kill('skyabyss:feral_dog', 4, ('野犬を払おう（鐘衛の墓所のあたり）', 'Drive off feral dogs (around the Bellguard Graves)')),
                       go('bellguard_graves', ('鐘衛の墓所の碑を読もう（都の南）', 'Read the stone at the Bellguard Graves (south of the capital)'))]),
            dict(id='back', journal=('碑には「都の鐘を守った者／鐘より先に黙った／一人ずつ」とあった。ヨシロウに伝えよう。',
                                     'The stone read: "Those who guarded the capital\'s bells / fell silent before the bells / one by one." Tell Yoshiro.'),
                 objs=[hand('camp_pilgrim', ('巡礼のヨシロウに伝えよう', 'Tell Yoshiro the pilgrim'))]),
        ],
        report={'back': dict(pid='camp_pilgrim', line=('墓は、荒らされとらんかったか。', 'Were the graves disturbed?'), options=[
            opt('a', ('野犬を払い、碑の言葉「鐘より先に黙った」を伝える', 'Say you drove off the dogs, and tell him "fell silent before the bells"'),
                ('鐘より先に黙った、か。……鐘衛はな、鐘を打つのが役目だ。鐘が鳴りやむ前に黙るのは、恥とされとった。\n'
                 'あそこに眠っとるのは、その恥を背負った者ばかりだ。\n'
                 '……わしの墓も、あそこにある。鐘衛は、墓を先に作るんだ。まだ名前は彫っとらんがな。',
                 'Fell silent before the bells... A bellguard\'s duty is to ring. To fall silent while the bell still sounds was thought a shame.\n'
                 'Those who sleep there all carried that shame.\n'
                 "...My grave is there too. Bellguards dig their graves first. My name isn't carved on it yet.")),
        ])},
    ),
    dict(
        title=('割れた鐘', 'The Cracked Bell'),
        summary=('巡礼のヨシロウに頼まれて、割れ鐘の畑から鐘の欠片を一つ持ってくる。',
                 'For Yoshiro the pilgrim, bring back a bell shard from the Cracked Bell Field.'),
        done=('割れ鐘の畑の欠片は、都の門の鐘のものだった。門を閉じた晩、ヨシロウは門の上で鐘を打ち続けていた。',
              'The shard from the Cracked Bell Field came from the bell over the capital gate. The night the gate was shut, Yoshiro kept ringing it from atop the gate.'),
        xp=30, coins=15,
        ask=('最後の一つの前に、寄り道を頼みたい。都の北東の、割れ鐘の畑だ。\n'
             '畑から鐘の欠片が出たと聞いた。……それが、わしの打った鐘かどうか確かめたい。欠片を一つ、持ってきてくれんか。',
             "Before the last one, I'd ask a detour of you. The Cracked Bell Field, northeast of the capital.\n"
             "I hear shards of a bell turned up in the soil. ...I want to know if it's the bell I rang. Bring me one shard, would you?"),
        ask_ok=('持ってくる', "I'll bring one"),
        wait=('割れ鐘の畑は、都の北東だ。土の色が変わっとる所を探せ。', "The Cracked Bell Field is northeast of the capital. Look where the soil changes colour."),
        stages=[
            dict(id='go', journal=('都の北東の割れ鐘の畑で、鐘の欠片を一つ拾ってこよう。',
                                   'Pick up a bell shard at the Cracked Bell Field, northeast of the capital.'),
                 objs=[go('cracked_bell_field', ('割れ鐘の畑で、鐘の欠片を拾おう（都の北東）', 'Pick up a bell shard at the Cracked Bell Field (northeast of the capital)'))],
                 give='pilgrim_shard'),
            dict(id='back', journal=('畑の土から、鐘の欠片を拾った。碑には「西の土に、もう一つ眠る」とあった。ヨシロウに見せよう。',
                                     'You picked a bell shard from the soil. The stone said: "Another sleeps in the western earth." Show Yoshiro.'),
                 objs=[hand('camp_pilgrim', ('巡礼のヨシロウに、鐘の欠片を見せよう', 'Show Yoshiro the pilgrim the bell shard'))]),
        ],
        report={'back': dict(pid='camp_pilgrim', line=('欠片は、あったか。', 'Did you find a shard?'), options=[
            opt('a', ('鐘の欠片を渡す', 'Hand over the bell shard'),
                ('……ああ、この縁の厚み。都の門の鐘だ。\n'
                 'あの晩、わしは門の上で、この鐘を打っとった。門の外に人が集まっとった。門番が戸を閉めた。\n'
                 'わしは打ち続けた。止めたら、外の声が聞こえてしまうからな。鐘は朝までに割れた。\n'
                 '……黙らなかったのは、わしだけだ。それが誇りか恥か、四十年歩いても分からん。',
                 "...Ah, the thickness of this rim. It's the bell over the capital gate.\n"
                 'That night I was ringing it from atop the gate. People had gathered outside. The gatekeeper shut the doors.\n'
                 "I kept ringing. If I stopped, I'd hear the voices outside. By morning the bell had cracked.\n"
                 "...I was the only one who didn't fall silent. Pride or shame, forty years of walking haven't told me which."),
                take='pilgrim_shard'),
        ])},
    ),
    dict(
        title=('鳴る前に揺れる', 'It Sways Before It Rings'),
        summary=('巡礼のヨシロウに頼まれて、都の北の都見の樹の枝に、ヨシロウの鈴を掛けてくる。',
                 "For Yoshiro the pilgrim, hang his bell on a branch of the Cityview Tree, north of the capital."),
        done=('都見の樹の枝に、ヨシロウの鈴を掛けた。都の鐘が鳴る前に、鈴が少し揺れる。ヨシロウは、鐘衛の札をくれた。',
              "You hung Yoshiro's bell on the Cityview Tree. Before the capital's bells ring, it sways a little. Yoshiro gave you his bellguard tag."),
        xp=50, coins=40, items=['pilgrim_tag'],
        ask=('最後は、祠じゃない。都の北の、都見の樹だ。こずえから都の鐘楼が見える。\n'
             'この鈴を、枝に掛けてきてくれんか。わしの膝じゃ、もうあそこまで行けん。\n鐘の音が届く所で、鈴に代わりに聞いてもらう。',
             "The last isn't a shrine. It's the Cityview Tree, north of the capital. From its crown you can see the bell tower.\n"
             "Would you hang this bell on a branch? My knees won't take me there anymore.\n"
             'Where the bells can be heard, the little bell can listen in my place.'),
        ask_ok=('鈴を預かる', "I'll take the bell"),
        ask_give='pilgrim_bell',
        wait=('都見の樹は、都の北だ。いちばん低い枝でいい。', 'The Cityview Tree is north of the capital. The lowest branch will do.'),
        stages=[
            dict(id='go', journal=('都の北の都見の樹に行き、ヨシロウの鈴を枝に掛けよう。',
                                   "Go to the Cityview Tree north of the capital and hang Yoshiro's bell on a branch."),
                 objs=[carry('pilgrim_bell', ('ヨシロウの鈴を持っていこう', "Carry Yoshiro's bell")),
                       go('cityview_tree', ('都見の樹の枝に、鈴を掛けよう（都の北）', 'Hang the bell on the Cityview Tree (north of the capital)'))],
                 take='pilgrim_bell'),
            dict(id='back', journal=('枝に鈴を掛けた。碑には「鳴る前に少し揺れる」とあった。ヨシロウに伝えよう。',
                                     'You hung the bell. The stone said: "It sways a little before it rings." Tell Yoshiro.'),
                 objs=[hand('camp_pilgrim', ('巡礼のヨシロウに伝えよう', 'Tell Yoshiro the pilgrim'))]),
        ],
        report={'back': dict(pid='camp_pilgrim', line=('掛けてきてくれたか。', 'Did you hang it?'), options=[
            opt('a', ('鈴を枝に掛けてきた、と伝える', 'Tell him you hung the bell on the branch'),
                ('そうか。……鐘はな、鳴る前に少し揺れる。鈴も同じだ。\n'
                 '都の鐘が鳴るたびに、あの鈴が先に揺れる。わしの代わりに、鐘より先に。\n'
                 '……わしは、都の門の鐘衛だった。これは鐘衛の札だ。もう、わしには要らん。',
                 'I see. ...A bell sways a little before it rings. So does a little bell.\n'
                 "Each time the capital's bells ring, that little bell will sway first. In my place, before the bells.\n"
                 "...I was a bellguard at the capital gate. This is my tag. I won't need it anymore.")),
        ])},
    ),
])

# ================================================================ 岩鯨: 骨削りのゴンジ (と鐘打ちのハル)。鯨見の町
chain('gonji', 'whale_bonecarver', 'whale', 'town/whale_bone', ['idle', 'hint', 'after'], 414,
      ('鐘の舌のことは？', 'About the bell clapper?'), [
    dict(
        title=('歌を知る骨', 'The Bone That Knows the Song'),
        summary=('骨削りのゴンジに頼まれて、一番肋と門の肋の碑を見て、どちらの骨が歌を知っているか確かめる。',
                 'For Gonji the bone carver, read the stones at the First Rib and the Gate Ribs, and find which bone knows the song.'),
        done=('一番肋の碑には「骨の歌」とあった。ゴンジは、一番肋の骨で町の鐘の舌を削ると決めた。',
              'The First Rib\'s stone spoke of "the bone\'s song". Gonji decided to carve the town bell\'s clapper from the First Rib.'),
        xp=50, coins=15,
        ask=('鳴る肋の音、低かったと言ったな。……実はな、町の鐘の舌が、もうすり減っとる。わしの爺さまが肋から削ったやつだ。\n'
             '新しい舌を削りたい。骨は、歌を知っとる骨でなきゃならん。\n'
             '町の北西の一番肋と、西の門の肋。両方の碑を見て、どっちの骨が歌を知っとるか教えてくれ。',
             "You said the Singing Ribs rang low. ...Truth is, the town bell's clapper is worn through. My grandfather carved it from a rib.\n"
             "I want to carve a new one. And the bone has to be one that knows the song.\n"
             'The First Rib northwest of town, and the Gate Ribs to the west. Read both stones and tell me which bone knows the song.'),
        ask_ok=('見てくる', "I'll go and look"),
        wait=('一番肋は北西、門の肋は西だ。碑をよく読め。', 'The First Rib is northwest, the Gate Ribs west. Read the stones well.'),
        stages=[
            dict(id='go', journal=('一番肋（町の北西）と門の肋（町の西）の碑を読んで、どちらの骨が歌を知っているか確かめよう。',
                                   'Read the stones at the First Rib (northwest of town) and the Gate Ribs (west of town) to find which bone knows the song.'),
                 objs=[go('first_rib', ('一番肋の碑を読もう（町の北西）', 'Read the stone at the First Rib (northwest of town)')),
                       go('gate_ribs', ('門の肋の碑を読もう（町の西）', 'Read the stone at the Gate Ribs (west of town)'))]),
            dict(id='back', journal=('二つの碑を読んだ。骨削りのゴンジに、どちらの骨か伝えよう。',
                                     'You read both stones. Tell Gonji the bone carver which bone it is.'),
                 objs=[hand('whale_bonecarver', ('骨削りのゴンジに伝えよう', 'Tell Gonji the bone carver'))]),
        ],
        report={'back': dict(pid='whale_bonecarver', line=('どっちだった。', 'Which was it?'), options=[
            opt('a', ('一番肋。碑に「骨の歌を置いていった誰かが」とあった', 'The First Rib. Its stone said "someone left the bone\'s song"'),
                ('骨の歌、か。……一番肋だな。あれは岩鯨から最初に落ちた肋だ。いちばん長く鳴っとる。\nよし、一番肋の骨にする。',
                 "The bone's song... The First Rib, then. That was the first rib to fall from the stone whale. It's rung the longest.\n"
                 "Right. The First Rib it is.")),
            opt('b', ('門の肋。碑に「ここをくぐって背へ」とあった', 'The Gate Ribs. Its stone said "pass through here to the back"'),
                ('くぐる骨は、門だ。門は歌わん。……もう一度、碑を見てこい。',
                 "A bone you pass through is a gate. Gates don't sing. ...Go and read the stones again."), ok=False),
        ])},
    ),
    dict(
        title=('霧見のくさび', "The Mistwatch Wedge"),
        summary=('骨削りのゴンジに頼まれて、霧見の櫓のまわりの苔這いを払い、ゴンジの古いくさびを取ってくる。',
                 "For Gonji the bone carver, clear the moss crawlers around the Mistwatch Post and fetch Gonji's old wedge."),
        done=('霧見の櫓の薪の陰から、ゴンジのくさびを持ち帰った。櫓の碑の字は、若いころのゴンジが彫ったものだった。',
              "You brought Gonji's wedge back from behind the woodpile at the Mistwatch Post. The words on the post's stone were carved by a young Gonji."),
        xp=50, coins=15,
        ask=('骨を割るには、くさびが要る。わしのくさびは、若いころ北の霧見の櫓に置いてきた。霧の朝に割ると、骨がよく鳴るんでな。\n'
             '櫓のまわりに苔這いが巣くっとるそうだ。払って、くさびを取ってきてくれ。薪の陰だ。',
             "To split bone you need a wedge. I left mine at the Mistwatch Post up north when I was young. Bone split on a misty morning rings well.\n"
             "They say moss crawlers have nested around the post. Clear them and fetch the wedge. It's behind the woodpile."),
        ask_ok=('取ってくる', "I'll fetch it"),
        wait=('霧見の櫓は町の北だ。薪の陰を探せ。', 'The Mistwatch Post is north of town. Look behind the woodpile.'),
        stages=[
            dict(id='go', journal=('町の北の霧見の櫓で、苔這いを払い、薪の陰のゴンジのくさびを取ってこよう。',
                                   "At the Mistwatch Post north of town, clear the moss crawlers and take Gonji's wedge from behind the woodpile."),
                 objs=[kill('skyabyss:moss_crawler', 4, ('苔這いを払おう（霧見の櫓のあたり）', 'Clear moss crawlers (around the Mistwatch Post)')),
                       go('mistwatch_post', ('霧見の櫓で、ゴンジのくさびを探そう（町の北）', "Find Gonji's wedge at the Mistwatch Post (north of town)"))],
                 give='gonji_wedge'),
            dict(id='back', journal=('薪の陰に、古いくさびが残っていた。骨削りのゴンジに渡そう。',
                                     'An old wedge lay behind the woodpile. Give it to Gonji the bone carver.'),
                 objs=[hand('whale_bonecarver', ('骨削りのゴンジに、くさびを渡そう', 'Give the wedge to Gonji the bone carver'))]),
        ],
        report={'back': dict(pid='whale_bonecarver', line=('くさびは、あったか。', 'Was the wedge there?'), options=[
            opt('a', ('くさびを渡す', 'Hand over the wedge'),
                ('おう、これだ。刃が欠けとらん。\n……櫓の碑、読んだか。「霧の朝は背が近く見える。近いのは霧のほうだ」。\n'
                 'わしが若いころ彫った字だ。下手だろう。',
                 "Aye, that's it. Not a chip on the edge.\n...Did you read the post's stone? \"On misty mornings the back looks near. It's the mist that's near.\"\n"
                 "I carved that when I was young. Clumsy, isn't it."),
                take='gonji_wedge'),
        ])},
    ),
    dict(
        title=('根の抱いた骨', 'The Bone the Roots Held'),
        summary=('骨削りのゴンジに頼まれて、鯨骨の樹の根から、一番肋の欠けを一かけ分けてもらってくる。',
                 'For Gonji the bone carver, take one chip of the First Rib from the roots of the Whalebone Tree.'),
        done=('鯨骨の樹の根から、一番肋の欠けを分けてもらった。ゴンジは、夜のうちに鐘の舌を削った。',
              'You took a chip of the First Rib from the roots of the Whalebone Tree. Gonji carved the clapper that night.'),
        xp=50, coins=15,
        ask=('一番肋そのものを割るわけにはいかん。あれは生きとる骨だ。\n'
             '昔、一番肋から欠けた骨を、鯨見の者が町の東の樹の根もとに埋めた。根が骨を抱いて、樹を育てた。\n'
             'その鯨骨の樹へ行って、一かけ分けてもらってこい。',
             "I can't split the First Rib itself. That's a living bone.\n"
             'Long ago the people of Whalewatch buried a chip of the First Rib at the foot of a tree east of town. The roots held the bone, and the bone grew the tree.\n'
             'Go to that Whalebone Tree and ask it for a piece.'),
        ask_ok=('分けてもらってくる', "I'll ask it for a piece"),
        wait=('鯨骨の樹は町の東だ。根のあいだを見ろ。', 'The Whalebone Tree is east of town. Look between the roots.'),
        stages=[
            dict(id='go', journal=('町の東の鯨骨の樹で、根に抱かれた一番肋の欠けを一かけもらってこよう。',
                                   'At the Whalebone Tree east of town, take one piece of the First Rib held in its roots.'),
                 objs=[go('whalebone_tree', ('鯨骨の樹の根から、骨を一かけもらおう（町の東）', 'Take a piece of bone from the roots of the Whalebone Tree (east of town)'))],
                 give='gonji_rib'),
            dict(id='back', journal=('根のあいだから、白い骨が一かけ出ていた。骨削りのゴンジに渡そう。',
                                     'A piece of white bone showed between the roots. Give it to Gonji the bone carver.'),
                 objs=[hand('whale_bonecarver', ('骨削りのゴンジに、骨を渡そう', 'Give the bone to Gonji the bone carver'))]),
        ],
        report={'back': dict(pid='whale_bonecarver', line=('分けてもらえたか。', 'Did it give you a piece?'), options=[
            opt('a', ('一番肋の欠けを渡す', 'Hand over the chip of the First Rib'),
                ('……温かいな。百年、根に抱かれとったんだ。\n削るのは今夜やる。明日、もう一度来てくれ。',
                 "...It's warm. A hundred years in the arms of those roots.\nI'll carve it tonight. Come back tomorrow."),
                take='gonji_rib'),
        ])},
    ),
    dict(
        title=('三度の鐘', 'Three Strokes of the Bell'),
        summary=('骨削りのゴンジが削った鐘の舌を、鐘打ちのハルに届ける。',
                 'Take the clapper Gonji the bone carver made to Haru the bell ringer.'),
        done=('新しい鐘の舌で、ハルが鐘を三度打った。音は、岩鯨の歌と同じ高さだった。ハルは古い舌のかけらをくれた。',
              "With the new clapper Haru struck the bell three times. Its note was the same pitch as the stone whale's song. Haru gave you a piece of the old clapper."),
        xp=80, coins=40, items=['gonji_old'],
        ask=('削れたぞ。……持ってみろ。軽いだろう。\nハルに渡して、鐘に付けさせてくれ。わしは、ここで聞いとるだけでいい。',
             "It's done. ...Hold it. Light, isn't it.\nTake it to Haru and have it fitted to the bell. I'll just listen from here."),
        ask_ok=('ハルに届ける', "I'll take it to Haru"),
        ask_give='gonji_tongue',
        wait=('ハルは鐘のそばにおる。……わしは、ここで聞いとる。', "Haru's by the bell. ...I'll be listening from here."),
        stages=[
            dict(id='back', journal=('ゴンジが削った鐘の舌を、鐘打ちのハルに渡そう。', "Give the clapper Gonji carved to Haru the bell ringer."),
                 objs=[hand('whale_lookout', ('鐘打ちのハルに、新しい鐘の舌を渡そう', 'Give the new clapper to Haru the bell ringer'))]),
        ],
        report={'back': dict(pid='whale_lookout', line=('わあ、それ、新しい鐘の舌？　ゴンジじいちゃんが削ったの？', 'Wow, is that a new clapper? Did Grandpa Gonji carve it?'), options=[
            opt('a', ('鐘の舌を渡す', 'Hand over the clapper'),
                ('付けた！　……打つよ。試しだから三度。寝返りの合図と同じだけど、今日だけね。\n'
                 '……聞こえた？　いまの音、岩鯨の歌と同じ高さだった。ゴンジじいちゃん、知ってて削ったのかな。\n'
                 'これ、古い舌のかけら。ぼくが持ってるより、きみが持ってるほうがいい気がする。',
                 "It's on! ...Here goes. Three strokes, since it's a test. Same as the rolling-over signal, but just for today.\n"
                 "...Did you hear? That note was the same pitch as the stone whale's song. Did Grandpa Gonji know when he carved it?\n"
                 "Here, a piece of the old clapper. I think you should have it more than me."),
                take='gonji_tongue'),
        ])},
    ),
])

# ================================================================ 潮殻: 網繕いのフサ (潮垣の砦村)
chain('fusa', 'tidefort_netmender', 'tide', 'town/hamlet_tidefort_netmender', ['idle', 'hint', 'after'], 418,
      ('三日の焚き火のことは？', 'About the three-day fire?'), [
    dict(
        title=('船倉の手記', 'Notes in the Hold'),
        summary=('網繕いのフサに頼まれて、塩漬けの船の磯走りを払い、船倉のたるを開けてくる。',
                 "For Fusa the net mender, clear the reef scuttlers at the Brine Hulk and open the barrel in its hold."),
        done=('塩漬けの船のたるに、生き残りの手記があった。三日め、フサの亭主は一人で小舟を出していた。',
              "In a barrel in the Brine Hulk lay a survivor's notes. On the third day, Fusa's husband had taken out a skiff alone."),
        xp=70, coins=20,
        ask=('網はもう要らないって言ったけどね、繕い終わった網を見てたら、どうしても気になるの。\n'
             '塩漬けの船の生き残りの焚き火、三日で消えたんだろう。その三日、あの人は何をしてたのか。\n'
             '船倉に、たるがまだ残ってるはずなんだ。開けてきておくれ。',
             "I said I didn't need the net anymore, but looking at it all mended, I can't stop wondering.\n"
             "The survivors' fire at the Brine Hulk went out in three days, didn't it. What was he doing those three days?\n"
             'There should still be barrels in the hold. Go and open them for me.'),
        ask_ok=('開けてくる', "I'll open them"),
        wait=('塩漬けの船は砦から北北東。磯走りが船に群れてるから、気をつけるんだよ。',
              'The Brine Hulk is north-northeast of the fort. Reef scuttlers swarm it, so be careful.'),
        stages=[
            dict(id='go', journal=('砦の北北東の塩漬けの船で、磯走りを払い、船倉のたるを開けよう。',
                                   'At the Brine Hulk north-northeast of the fort, clear the reef scuttlers and open the barrel in the hold.'),
                 objs=[kill('skyabyss:reef_scuttler', 4, ('磯走りを払おう（塩漬けの船のあたり）', 'Clear reef scuttlers (around the Brine Hulk)')),
                       go('brine_hulk', ('塩漬けの船の船倉で、たるを開けよう（砦から北北東）', 'Open the barrel in the hold of the Brine Hulk (north-northeast of the fort)'))],
                 give='fusa_note'),
            dict(id='back', journal=('たるの中に、塩で固くなった手記があった。「三日め、あいつは一人で小舟を出した。潮待ちの樹で潮を待つ、と言って」。フサに見せよう。',
                                     'In the barrel were notes stiff with salt. "Day three, he took the skiff out alone. Said he\'d wait for the tide at the Tidewait Tree." Show Fusa.'),
                 objs=[hand('tidefort_netmender', ('網繕いのフサに、手記を見せよう', 'Show the notes to Fusa the net mender'))]),
        ],
        report={'back': dict(pid='tidefort_netmender', line=('たるは、残ってたかい。', 'Were the barrels still there?'), options=[
            opt('a', ('生き残りの手記を渡す', "Hand over the survivor's notes"),
                ('……あの人の字じゃないね。仲間の字だ。\n一人で小舟を……。潮待ちの樹って、砦から北北西のあの樹だよ。あの人、何を待ってたんだろう。',
                 "...That's not his hand. One of his mates'.\nTook the skiff out alone... The Tidewait Tree is that tree north-northwest of the fort. What was he waiting for?"),
                take='fusa_note'),
        ])},
    ),
    dict(
        title=('潮待ちの樹', 'The Tidewait Tree'),
        summary=('網繕いのフサに頼まれて、潮待ちの樹で、フサの亭主の残した跡を探してくる。',
                 "For Fusa the net mender, search the Tidewait Tree for traces her husband left."),
        done=('潮待ちの樹の枝に、亭主の結んだ縄が残っていた。亭主は潮ではなく、北の砂から出た骨を見ていた。',
              "On a branch of the Tidewait Tree was a rope her husband had tied. He had been watching not the tide, but the bones jutting from the northern sand."),
        xp=70, coins=20,
        ask=('潮待ちの樹を見てきておくれ。あの人が潮を待ったなら、何か残ってるはずだよ。\n'
             'あの人はね、待つあいだ、なんにでも結び目を作る癖があったの。',
             "Go and look at the Tidewait Tree. If he waited for the tide there, he'll have left something.\n"
             'While he waited, he had a habit of tying knots in anything.'),
        ask_ok=('探してくる', "I'll search"),
        wait=('潮待ちの樹は砦から北北西。低い枝を見ておくれ。', 'The Tidewait Tree is north-northwest of the fort. Look at the low branches.'),
        stages=[
            dict(id='go', journal=('砦の北北西の潮待ちの樹で、フサの亭主の跡を探そう。',
                                   "Search for traces of Fusa's husband at the Tidewait Tree, north-northwest of the fort."),
                 objs=[go('tidewait_tree', ('潮待ちの樹で、フサの亭主の跡を探そう（砦から北北西）', "Search the Tidewait Tree for her husband's traces (north-northwest of the fort)"))],
                 give='fusa_rope'),
            dict(id='back', journal=('低い枝に、古い縄が結んであった。網繕いの結び方だ。碑には「北の砂から骨の先が出ている／根と同じ向き」とあった。フサに見せよう。',
                                     'An old rope was tied to a low branch, in a net mender\'s knot. The stone read: "A bone tip juts from the northern sand / same way as the roots." Show Fusa.'),
                 objs=[hand('tidefort_netmender', ('網繕いのフサに、縄を見せよう', 'Show the rope to Fusa the net mender'))]),
        ],
        report={'back': dict(pid='tidefort_netmender', line=('何か、残ってたかい。', 'Was anything left?'), options=[
            opt('a', ('結び目の縄を渡し、碑の言葉を伝える', "Hand over the knotted rope and tell her the stone's words"),
                ('……この結び、あの人のだ。間違いない。\n'
                 '骨の先と、根と、同じ向き……北だね。あの人は潮じゃなくて、北の砂から出てる骨を見てたんだ。空の鯨の骨だと思ったんだろうね。\n'
                 'それでも、舵は東を向いてた。……分からないね。沈み塔のいちばん上まで行けば、何か見えるかもしれない。',
                 "...This knot is his. No doubt of it.\n"
                 "The bone tip and the roots, the same way... north. He wasn't watching the tide. He was watching the bones in the northern sand. Thought they were the sky whale's, I expect.\n"
                 "And yet the rudder faced east. ...I don't understand. Maybe from the top of the Sunk Tower you could see something."),
                take='fusa_rope'),
        ])},
    ),
    dict(
        title=('あと四段の上', 'Above the Last Four Steps'),
        summary=('網繕いのフサに頼まれて、沈み塔の磯走りを払い、いちばん上の段に引っかかっているものを探してくる。',
                 "For Fusa the net mender, clear the reef scuttlers at the Sunk Tower and find what is caught on its top step."),
        done=('沈み塔の上の段に、小舟の帆の切れ端が挟まっていた。端は東を指して結んであった。フサは、亭主の網をどうするか決めた。',
              "A scrap of skiff sail was caught on the Sunk Tower's top step, its end tied to point east. Fusa decided what to do with her husband's net."),
        xp=110, coins=50,
        ask=('沈み塔へ行っておくれ。塔はね、年に一段ずつ砂に沈むの。あの人がいなくなった年は、もっと上まで出てた。\n'
             'いちばん上の段に、何か引っかかってないか見てきて。磯走りが塔に群れてるから、気をつけるんだよ。',
             "Go to the Sunk Tower. It sinks into the sand one step a year. The year he went missing, more of it stood above.\n"
             "See if anything's caught on the top step. Reef scuttlers swarm the tower, so be careful."),
        ask_ok=('見てくる', "I'll go and look"),
        wait=('沈み塔は砦から西北西。いちばん上の段だよ。', "The Sunk Tower is west-northwest of the fort. The very top step."),
        stages=[
            dict(id='go', journal=('砦の西北西の沈み塔で、磯走りを払い、いちばん上の段を調べよう。',
                                   'At the Sunk Tower west-northwest of the fort, clear the reef scuttlers and search the top step.'),
                 objs=[kill('skyabyss:reef_scuttler', 5, ('磯走りを払おう（沈み塔のあたり）', 'Clear reef scuttlers (around the Sunk Tower)')),
                       go('sunk_tower', ('沈み塔のいちばん上の段を調べよう（砦から西北西）', "Search the Sunk Tower's top step (west-northwest of the fort)"))],
                 give='fusa_sail'),
            dict(id='back', journal=('いちばん上の段の石に、小舟の帆の切れ端が挟まっていた。端は東を指して結んであった。フサに届けよう。',
                                     'A scrap of skiff sail was caught in the top step, its end tied to point east. Bring it to Fusa.'),
                 objs=[hand('tidefort_netmender', ('網繕いのフサに、帆の切れ端を届けよう', 'Bring the sail scrap to Fusa the net mender'))]),
        ],
        report={'back': dict(pid='tidefort_netmender',
                             line=('……帆の切れ端。あの人、塔の上から、北の骨と東の海を見比べたんだね。それで、東を選んだ。\n'
                                   '鯨は骨じゃなくて、生きてる方にいる。……あの人らしいよ。\nねえ。この網、どうしたらいいと思う？',
                                   "...A scrap of sail. From the top of the tower he compared the bones to the north with the sea to the east. And he chose the east.\n"
                                   "The whale isn't in the bones; it's out where things are alive. ...That's him all over.\nTell me. What should I do with this net?"),
                             options=[
            opt('a', ('網は繕って、砦に残そう、と言う', 'Say she should keep the mended net here at the fort'),
                ('……そうだね。破れたところのまわりから、少しずつ寄せていく。待つのと同じ。\n'
                 '網はここに置いておく。あの人が東から帰ってきたら、すぐ出られるようにね。\nこれ、網の端切れ。持っていっておくれ。',
                 "...You're right. You draw it in from around the tear, bit by bit. Same as waiting.\n"
                 "I'll keep the net here. So he can go straight out if he comes back from the east.\nHere, a scrap of the net. Take it with you."),
                take='fusa_sail', give='fusa_net'),
            opt('b', ('網は、東の海へ流そう、と言う', 'Say she should let the net drift out to the eastern sea'),
                ('……そうだね。あの人のいる方へ、流してやろう。明日の朝、引き潮のときに流すよ。\n'
                 'これ、帆の切れ端。わたしが持ってると、泣いちゃうから。',
                 "...You're right. Let it drift his way. I'll send it out on tomorrow morning's ebb.\n"
                 "Here, the scrap of sail. If I keep it, I'll only cry."),
                take='fusa_sail', give='fusa_east'),
        ])},
    ),
])

# ================================================================ 雷翼: 霜垣の狩人シモ (霜垣の砦村)
chain('shimo', 'frostfort_hunter', 'storm', 'town/hamlet_frostfort_hunter', ['idle', 'hint', 'after'], 421,
      ('九つめの座のことは？', 'About the ninth seat?'), [
    dict(
        title=('子らの遊びの決まり', "The Children's Rule"),
        summary=('霜垣の狩人シモに頼まれて、凧揚げの里で、雷の落ちた石の運び方の決まりを探してくる。',
                 'For Shimo the hunter, find out at the Kite Hamlet how a lightning-struck stone is carried.'),
        done=('凧揚げの里に、子らの決まり書きが残っていた。落ちた石は、一度も地面に置かずに運ぶ。',
              'A slip of the children\'s rules was left at the Kite Hamlet: a fallen stone is carried without ever setting it down.'),
        xp=120, coins=25,
        ask=('九つめの座、まだ空いてたな。……雷の落ちた石を見つけたら運んでやろうと思ってたが、運び方を知らねえ。\n'
             '南西の凧揚げの里の子らは、雷の石で遊んでたって話だ。里のどこかに、遊びの決まりが残ってるはずだ。探してきてくれ。',
             "The ninth seat was still empty, eh. ...I meant to carry a lightning stone there if I found one, but I don't know how it's done.\n"
             'They say the children of the Kite Hamlet to the southwest played with lightning stones. The rules of the game should be left somewhere there. Go and find them.'),
        ask_ok=('探してくる', "I'll look"),
        wait=('凧揚げの里は砦から南西だ。子らの遊び場を探してくれ。', 'The Kite Hamlet is southwest of the fort. Look where the children played.'),
        stages=[
            dict(id='go', journal=('砦の南西の凧揚げの里で、雷の石の運び方の決まりを探そう。',
                                   'At the Kite Hamlet southwest of the fort, look for the rule for carrying lightning stones.'),
                 objs=[go('kite_hamlet', ('凧揚げの里で、遊びの決まりを探そう（砦から南西）', "Look for the game's rule at the Kite Hamlet (southwest of the fort)"))],
                 give='shimo_rule'),
            dict(id='back', journal=('碑には「凧を上げて雷を呼ぶ／子らの遊び」とあった。旗の柱の根もとに、子どもの字の書き付けが挟まっていた。シモに決まりを伝えよう。',
                                     'The stone read: "Fly a kite to call the lightning / a children\'s game." A slip in a child\'s hand was tucked at the foot of the banner pole. Tell Shimo the rule.'),
                 objs=[hand('frostfort_hunter', ('霜垣の狩人シモに伝えよう', 'Tell Shimo the hunter'))]),
        ],
        report={'back': dict(pid='frostfort_hunter', line=('で、決まりは。', "So, what's the rule?"), options=[
            opt('a', ('落ちた石は、一度も地面に置かずに運ぶ', 'A fallen stone is carried without ever setting it down'),
                ('地面に置かずに、か。なら、落ちた所から環まで一息だ。\n……まずは、落ちた所を見つけねえとな。',
                 "Without setting it down. Then it's one stretch from where it fell to the ring.\n...First we've got to find where one fell."),
                take='shimo_rule'),
            opt('b', ('凧を上げて、雷を呼ぶ', 'Fly a kite and call the lightning'),
                ('それは遊びだろ。運び方を聞いてるんだ。……書き付けを、ちゃんと読んだか？',
                 "That's the game. I'm asking how to carry it. ...Did you actually read the slip?"), ok=False),
        ])},
    ),
    dict(
        title=('雲見の櫓から', 'From the Cloudwatch Post'),
        summary=('霜垣の狩人シモに頼まれて、雲見の櫓の帯電毛玉を払い、櫓から雷の跡を探す。',
                 'For Shimo the hunter, clear the static puffs at the Cloudwatch Post and look for lightning scars from it.'),
        done=('雲見の櫓から南を見ると、折れ羽の塔のてっぺんが黒く焦げていた。雷は、あそこに落ちた。',
              'Looking south from the Cloudwatch Post, the top of the Brokenwing Tower was scorched black. The lightning struck there.'),
        xp=120, coins=25,
        ask=('落ちた所を見つけるなら、南の雲見の櫓だ。あそこからなら、雷の跡が見える。\n毛玉が櫓に群れてるから、払ってから見てくれ。',
             "To find where one fell, try the Cloudwatch Post to the south. You can see lightning scars from there.\nPuffs swarm the post, so clear them before you look."),
        ask_ok=('見てくる', "I'll go and look"),
        wait=('雲見の櫓は砦から南だ。毛玉に気をつけろ。', 'The Cloudwatch Post is south of the fort. Mind the puffs.'),
        stages=[
            dict(id='go', journal=('砦の南の雲見の櫓で、帯電毛玉を払い、雷の跡を探そう。見つけたら、そのまま向かおう。',
                                   "At the Cloudwatch Post south of the fort, clear the static puffs and look for lightning scars. If you find one, head straight there."),
                 objs=[kill('skyabyss:static_puff', 5, ('帯電毛玉を払おう（雲見の櫓のあたり）', 'Clear static puffs (around the Cloudwatch Post)')),
                       go('cloudwatch_post', ('雲見の櫓から、雷の跡を探そう（砦から南）', 'Look for lightning scars from the Cloudwatch Post (south of the fort)'))]),
        ],
        report={},
    ),
    dict(
        auto=True,
        title=('九つめの座', 'The Ninth Seat'),
        summary=('折れ羽の塔の根もとで雷の落ちた石を拾い、地面に置かずに雷石の環まで運ぶ。',
                 'Pick up the lightning-struck stone at the foot of the Brokenwing Tower and carry it, never setting it down, to the Thunderstone Ring.'),
        done=('九つめの座に石を据えた。八つの石が、一度だけ低く鳴った気がした。シモは、環から欠けた雷石のかけらをくれた。',
              'You set the stone in the ninth seat. The other eight seemed to hum low, just once. Shimo gave you a chip from the ring.'),
        xp=180, coins=60, items=['shimo_chip'],
        wait=('石は、地面に置くなよ。環は砦から南南西だ。', "Don't set the stone down. The ring is south-southwest of the fort."),
        regive=('ring', 'shimo_stone', ('（石を落としてしまった）', '(I dropped the stone)'),
                ('……落としたか。なら、そいつはもうただの石だ。\nこれを持っていけ。俺が前に拾っておいた、雷の落ちた石だ。今度は落とすなよ。',
                 "...Dropped it? Then it's just a stone now.\nTake this. A lightning stone I picked up a while back. Don't drop this one.")),
        stages=[
            dict(id='stone', journal=('雷は折れ羽の塔に落ちた。塔の根もとで、雷の落ちた石を拾おう。',
                                      'The lightning struck the Brokenwing Tower. Pick up the struck stone at its foot.'),
                 objs=[go('brokenwing_tower', ('折れ羽の塔の根もとで、雷の落ちた石を拾おう（雲見の櫓から南）', 'Pick up the struck stone at the foot of the Brokenwing Tower (south of the Cloudwatch Post)'))],
                 give='shimo_stone'),
            dict(id='ring', journal=('石を拾った。まだ温かい。地面に置かずに、雷石の環まで運ぼう。',
                                     'You have the stone. Still warm. Carry it to the Thunderstone Ring without setting it down.'),
                 objs=[carry('shimo_stone', ('雷の落ちた石を持っていよう', 'Keep hold of the lightning-struck stone')),
                       go('thunderstone_ring', ('雷石の環の九つめの座へ、石を運ぼう（塔から北北西）', 'Carry the stone to the ninth seat of the Thunderstone Ring (north-northwest of the tower)'))],
                 take='shimo_stone'),
            dict(id='back', journal=('九つめの座に石を据えた。八つの石が、一度だけ低く鳴った気がした。シモに伝えよう。',
                                     'You set the stone in the ninth seat. The eight others seemed to hum low, just once. Tell Shimo.'),
                 objs=[hand('frostfort_hunter', ('霜垣の狩人シモに伝えよう', 'Tell Shimo the hunter'))]),
        ],
        report={'back': dict(pid='frostfort_hunter', line=('どうだった。', 'Well?'), options=[
            opt('a', ('九つめの座に石を据えた、と伝える', 'Tell him you set the stone in the ninth seat'),
                ('九つ、そろったか。……よかった、と今度は言っていいな。\n'
                 '雷の石は、九つそろうと、次の雷がどこへ落ちるか教えてくれるって話だ。爺さまの作り話だろうがな。\n'
                 'これ、環の石から欠けたかけらだ。拾いに行ったとき、足もとに落ちてた。お前が持ってろ。',
                 "All nine, then. ...This time I can say it's good.\n"
                 "They say once a ring has nine lightning stones, it tells you where the next bolt will fall. One of my grandfather's tales, likely.\n"
                 'This chipped off one of the ring stones. Found it at my feet when I went to look. You keep it.')),
        ])},
    ),
])

# ================================================================ 余燼: 地図描きのセキ (地図描きの野営)
chain('seki', 'camp_mapmaker', 'ember', 'town/camp_mapmaker', ['after'], 424,
      ('その余白のことは？', 'About that blank?'), [
    dict(
        title=('最初の窯', 'The First Kiln'),
        summary=('地図描きのセキに頼まれて、炭焼きの里の碑から、最初の窯の場所を調べてくる。',
                 "For Seki the mapmaker, learn from the stone at the Charcoal Hamlet where the first kiln stood."),
        done=('炭焼きの最初の窯は、セキの野営の焚き火の跡だった。セキは、最初の窯の上で地図を描いていた。',
              "The charcoal burners' first kiln was the fire pit of Seki's own camp. Seki had been drawing the map on top of it."),
        xp=150, coins=25,
        ask=('余白のことを聞くのか。……淵のあたりは、描こうとすると線が消える。手が勝手に止まるんだ。\n'
             '炭焼きの人たちも、灰の降る日は窯を焚かなかったそうだ。何か知っていたのかもしれない。\n'
             '西南西の炭焼きの里の碑に、最初の窯の話が残っている。どこにあったのか、読んできてくれ。',
             "You're asking about the blank. ...Near the Abyss, when I try to draw, the line vanishes. My hand stops by itself.\n"
             "They say the charcoal burners never fired their kilns on days the ash fell. Perhaps they knew something.\n"
             "The stone at the Charcoal Hamlet, west-southwest of here, tells of the first kiln. Read where it stood."),
        ask_ok=('読んでくる', "I'll read it"),
        wait=('炭焼きの里は、ここから西南西だ。', 'The Charcoal Hamlet is west-southwest of here.'),
        stages=[
            dict(id='go', journal=('野営の西南西の炭焼きの里で、最初の窯のことを碑で読もう。',
                                   'At the Charcoal Hamlet west-southwest of the camp, read about the first kiln on the stone.'),
                 objs=[go('charcoal_hamlet', ('炭焼きの里の碑を読もう（野営から西南西）', 'Read the stone at the Charcoal Hamlet (west-southwest of the camp)'))]),
            dict(id='back', journal=('碑を読んだ。最初の窯がどこにあったか、地図描きのセキに伝えよう。',
                                     "You read the stone. Tell Seki the mapmaker where the first kiln was."),
                 objs=[hand('camp_mapmaker', ('地図描きのセキに伝えよう', 'Tell Seki the mapmaker'))]),
        ],
        report={'back': dict(pid='camp_mapmaker', line=('最初の窯は、どこだと。', 'Where was the first kiln?'), options=[
            opt('a', ('「東の焚き火跡は、炭焼きの最初の窯」とあった', 'It said: "The fire pit to the east is the burners\' first kiln"'),
                ('東の焚き火跡……。里から東なら、この野営だ。この焚き火だ。\n'
                 'わたしは、最初の窯の上で地図を描いていたのか。……どうりで、ここだけ灰が積もらない。',
                 "The fire pit to the east... East of the hamlet is this camp. This fire.\n"
                 "I've been drawing my map on top of the first kiln. ...No wonder the ash never settles here.")),
            opt('b', ('里の真ん中の窯だ、と伝える', 'Tell her it was the kiln in the middle of the hamlet'),
                ('真ん中の窯は新しい。最初の窯なら、もっと古いはずだ。……碑を、もう一度読んでくれ。',
                 "The kiln in the middle is new. The first one would be far older. ...Read the stone once more."), ok=False),
        ])},
    ),
    dict(
        title=('下は温かい', 'Warmer Below'),
        summary=('地図描きのセキに頼まれて、硫黄の坑道の黒石の甲殻を払い、坑の口から道筋を写してくる。',
                 "For Seki the mapmaker, clear the basalt scorpions at the Sulfur Mine and copy the paths from its mouth."),
        done=('硫黄の坑道の碑には「掘るほどに下は温かくなった／淵は近い」とあった。坑の口から道筋を写した。',
              'The Sulfur Mine\'s stone read: "The deeper we dug, the warmer it grew / the Abyss is near." You copied the paths from the mouth.'),
        xp=150, coins=25,
        ask=('炭焼きが窯を焚かなかった日のことは、坑道の者が知っているかもしれない。\n'
             '南西の硫黄の坑道の口に、坑の道筋が刻んであるはずだ。写してきてくれ。……中へは入らなくていい。',
             'The miners may know about the days the burners left their kilns cold.\n'
             "The paths of the mine should be cut into the mouth of the Sulfur Mine to the southwest. Copy them for me. ...You needn't go inside."),
        ask_ok=('写してくる', "I'll copy them"),
        wait=('硫黄の坑道は、ここから南西だ。黒石の甲殻が口に群れている。', 'The Sulfur Mine is southwest of here. Basalt scorpions crowd its mouth.'),
        stages=[
            dict(id='go', journal=('野営の南西の硫黄の坑道で、黒石の甲殻を払い、坑の口から道筋を写そう。写したら、坑道の東の炉番の砦へ向かおう。',
                                   "At the Sulfur Mine southwest of the camp, clear the basalt scorpions and copy the paths from the mine's mouth. Then head on to the Furnaceguard Fort, east of the mine."),
                 objs=[kill('skyabyss:basalt_scorpion', 4, ('黒石の甲殻を払おう（硫黄の坑道のあたり）', 'Clear basalt scorpions (around the Sulfur Mine)')),
                       go('sulfur_mine', ('硫黄の坑道の口で、道筋を写そう（野営から南西）', "Copy the paths at the Sulfur Mine's mouth (southwest of the camp)"))],
                 give='seki_copy'),
        ],
        report={},
    ),
    dict(
        auto=True,
        title=('余白', 'The Blank'),
        summary=('炉番の砦から南の荒野を見渡し、坑道の写しを地図描きのセキに届けて、余白をどうするか一緒に決める。',
                 "Look out over the southern wastes from the Furnaceguard Fort, bring the mine copy to Seki the mapmaker, and decide together what to do with the blank."),
        done=('炉番の砦から南を見渡した。坑道の写しを届け、セキと一緒に地図の余白をどうするか決めた。',
              "You looked south from the Furnaceguard Fort, brought the mine copy to Seki, and decided together what to do with the blank on the map."),
        xp=220, coins=70,
        wait=('炉番の砦は坑道の東、ここからなら南南西だ。写しをなくすなよ。', "The Furnaceguard Fort is east of the mine, south-southwest from here. Don't lose the copy."),
        regive=('fort', 'seki_copy', ('（写しをなくしてしまった）', '(I lost the copy)'),
                ('……なくしたか。なら、覚えている形を言ってくれ。わたしが写し直す。\n……これでいい。',
                 "...Lost it? Then tell me the shapes you remember. I'll copy them again.\n...There.")),
        stages=[
            dict(id='fort', journal=('坑道の東の炉番の砦から、南の荒野を見渡そう。',
                                     'Look out over the southern wastes from the Furnaceguard Fort, east of the mine.'),
                 objs=[go('furnaceguard_fort', ('炉番の砦から、南の荒野を見渡そう（坑道から東）', 'Look out over the southern wastes from the Furnaceguard Fort (east of the mine)'))]),
            dict(id='back', journal=('砦の碑には「炉の火を守る砦が／炉の火で焼けた」とあった。南は、灰の降る先まで低くなっていく。坑道の写しを、地図描きのセキに届けよう。',
                                     'The fort\'s stone read: "The fort that guarded the furnace fire / burned in that fire." To the south the land falls away under the ash. Bring the mine copy to Seki the mapmaker.'),
                 objs=[hand('camp_mapmaker', ('地図描きのセキに、坑道の写しを届けよう', 'Bring the mine copy to Seki the mapmaker'))]),
        ],
        report={'back': dict(pid='camp_mapmaker',
                             line=('……下は温かい。淵は近い。炭焼きは、それを知っていて窯を焚かなかったんだ。\n'
                                   '余白を描くか、描かないか。……あなたが決めてくれ。わたしの手は、どちらにも動く気がする。',
                                   "...Warmer below. The Abyss is near. The burners knew it, and kept their kilns cold.\n"
                                   "Do I draw the blank, or leave it? ...You decide. I feel my hand could go either way."),
                             options=[
            opt('a', ('描こう、と言う', 'Say she should draw it'),
                ('分かった。線は消えるかもしれない。消えたら、また引く。……地図は、描いた者が覚えているためのものだ。\n'
                 'これは、この地図の写しだ。余白のところだけ、あなたが描いてくれ。',
                 "All right. The line may vanish. If it does, I'll draw it again. ...A map is how the one who drew it remembers.\n"
                 "This is a copy of the map. The blank part is yours to draw."),
                take='seki_copy', give='seki_map'),
            opt('b', ('白いまま残そう、と言う', 'Say she should leave it blank'),
                ('そうか。……そうだな。白いところは、まだ誰も知らないところだ。知らないままにしておく場所が、一つくらいあっていい。\n'
                 'これを。余白に置いていた文鎮だ。もう押さえておく必要がない。',
                 "I see. ...Yes. The blank is a place no one knows yet. It's all right to leave one place unknown.\n"
                 "Take this. The weight I kept on the blank. It doesn't need holding down anymore."),
                take='seki_copy', give='seki_weight'),
        ])},
    ),
])


# ---------------------------------------------------------------- 書き出し
def qid(c, n):
    return 'town/side_%s_%d' % (c['key'], n + 1)


def node(c, n, s):
    return '%s%d_%s' % (c['key'], n + 1, s)


def tok_give(t):
    item, _, _ = TOK[t]
    return {'type': 'give', 'item': item, 'count': 1, 'token': 'side_' + t,
            'name': 'item.skyabyss.side.' + t, 'lore': ['item.skyabyss.side.' + t + '.lore']}


def tok_take(t):
    return {'type': 'take', 'item': TOK[t][0], 'count': 1, 'token': 'side_' + t}


def tok_has(t):
    return {'type': 'item', 'item': TOK[t][0], 'count': 1, 'token': 'side_' + t}


def tok_item(t):
    item, _, _ = TOK[t]
    return {'item': item, 'count': 1, 'token': 'side_' + t, 'name': 'item.skyabyss.side.' + t,
            'lore': ['item.skyabyss.side.' + t + '.lore']}


def quest_json(c, n, q):
    land = LAND[c['land']]
    stages = []
    for st in q['stages']:
        objs = []
        for o in st['objs']:
            if o[0] == 'kill':
                objs.append({'id': 'kill', 'type': 'kill', 'count': o[2], 'targets': [o[1]]})
            elif o[0] == 'go':
                objs.append({'id': o[1], 'type': 'signal', 'target': 'poi:@' + o[1], 'party': False})
            elif o[0] == 'carry':
                objs.append({'id': 'carry', 'type': 'condition', 'if': tok_has(o[1])})
            else:
                objs.append({'id': 'hand', 'type': 'signal', 'target': 'town_hand:guest_' + o[1], 'party': False})
        s = {'id': st['id'], 'objectives': objs}
        do = ([tok_give(st['give'])] if st.get('give') else []) + ([tok_take(st['take'])] if st.get('take') else [])
        if do:
            s['do'] = do
        stages.append(s)
    items = [{'item': 'skyabyss:bell_coin', 'count': q['coins'] * 2}] + [tok_item(t) for t in q.get('items', [])]
    if n == len(c['quests']) - 1:
        items.append({'item': land['box'], 'count': 1})
    out = {
        'category': 'sub',
        'order': c['order'] + n,
        'giver': 'skyabyss:guest_' + c['giver'],
        'chapter': land['chapter'],
        'min_stage': land['min'],
    }
    if q.get('auto'):
        out['start_when'] = {'type': 'quest', 'quest': qid(c, n - 1), 'is': 'done'}
    out['stages'] = stages
    out['reward'] = {'xp': land['xp'], 'items': items}
    return out


def dialogues():
    # 人 → 足し書き {entries, nodes, add_options}
    ext = {}

    def of(pid):
        return ext.setdefault(pid, {'npc': 'skyabyss:guest_' + pid, 'extends': True, 'entries_first': True,
                                    'entries': [], 'nodes': {}, 'add_options': {}})

    for c in CHAINS:
        land = LAND[c['land']]
        g = of(c['giver'])
        asks = []
        for n, q in enumerate(c['quests']):
            q_id = qid(c, n)
            prev = c['base'] if n == 0 else qid(c, n - 1)
            # 報告 (人ごと。段ごと)
            for sid, rep in q['report'].items():
                e = of(rep['pid'])
                nb = node(c, n, sid)
                opts = []
                for o in rep['options']:
                    reply = nb + '_' + o['id']
                    op = {'id': o['id'], 'goto': reply, 'kind': 'give' if o['take'] else ('quest' if o['ok'] else 'talk')}
                    if o['ok']:
                        do = ([tok_take(o['take'])] if o['take'] else []) + [{'type': 'signal', 'signal': 'town_hand:guest_' + rep['pid']}]
                        if o['give']:
                            do.append(tok_give(o['give']))
                        op['do'] = do
                        if o['take']:
                            op['if'] = tok_has(o['take'])
                    opts.append(op)
                    e['nodes'][reply] = {'face': 'smile' if o['ok'] else 'neutral', 'options': [{'id': 'ok', 'goto': 'end', 'kind': 'talk'}]}
                takes = sorted({o['take'] for o in rep['options'] if o['take']})
                for t in takes:
                    # 印の品をなくしたときは、もう一度もらえる (報告で止まらないように)
                    opts.append({'id': 'lost', 'goto': '@entry', 'kind': 'talk',
                                 'if': {'type': 'not', 'of': [tok_has(t)]}, 'do': [tok_give(t)]})
                opts.append({'id': 'later', 'goto': 'end', 'kind': 'leave'})
                e['nodes'][nb] = {'face': 'neutral', 'options': opts}
                e['entries'].append({'node': nb, 'if': {'type': 'quest', 'quest': q_id, 'is': 'active', 'stage': sid}})
            # 待つあいだ (依頼主)
            w = {'face': 'neutral'}
            rg = q.get('regive') or (('*', q['ask_give'], None, None) if q.get('ask_give') else None)
            if rg:
                sid, t = rg[0], rg[1]
                cond = [{'type': 'not', 'of': [tok_has(t)]}]
                if sid != '*':
                    cond.insert(0, {'type': 'quest', 'quest': q_id, 'is': 'active', 'stage': sid})
                w['options'] = [{'id': 'lost', 'goto': node(c, n, 'lost'), 'kind': 'talk',
                                 'if': cond[0] if len(cond) == 1 else {'type': 'all', 'of': cond}, 'do': [tok_give(t)]},
                                {'id': 'bye', 'goto': 'end', 'kind': 'leave'}]
                g['nodes'][node(c, n, 'lost')] = {'face': 'neutral', 'options': [{'id': 'ok', 'goto': 'end', 'kind': 'talk'}]}
            g['nodes'][node(c, n, 'wait')] = w
            g['entries'].append({'node': node(c, n, 'wait'), 'if': {'type': 'quest', 'quest': q_id, 'is': 'active'}})
            # 頼む (自動で始まるものは除く)
            if not q.get('auto'):
                do = [{'type': 'quest_start', 'quest': q_id}]
                if q.get('ask_give'):
                    do.append(tok_give(q['ask_give']))
                asks.append({'id': node(c, n, 'ask'), 'goto': node(c, n, 'ask'), 'kind': 'quest',
                             'if': {'type': 'all', 'of': [{'type': 'stage', 'min': land['min']},
                                                          {'type': 'quest', 'quest': prev, 'is': 'done'},
                                                          {'type': 'quest', 'quest': q_id, 'is': 'none'}]},
                             'do': do})
                g['nodes'][node(c, n, 'ask')] = {'face': 'grave', 'options': [{'id': 'ok', 'goto': 'end', 'kind': 'talk'}]}
        for h in c['hooks']:
            g['add_options'][h] = {'before': 'bye', 'options': asks}
    # 入口は、後の頼みほど先に見る (報告 → 待つ の順は頼みごとに保つ)
    for e in ext.values():
        e['entries'].sort(key=lambda en: (-int(en['if']['quest'].rsplit('_', 1)[1]), 0 if 'stage' in en['if'] else 1))
        if not e['add_options']:
            del e['add_options']
    return ext


def lang(i):
    kv = {}
    for t, (_, name, lore) in TOK.items():
        kv['item.skyabyss.side.' + t] = name[i]
        kv['item.skyabyss.side.' + t + '.lore'] = lore[i]
    for c in CHAINS:
        gb = 'dialogue.skyabyss.guest_' + c['giver']
        for n, q in enumerate(c['quests']):
            qb = 'quest.skyabyss.' + qid(c, n).replace('/', '.')
            kv[qb + '.title'] = q['title'][i]
            kv[qb + '.summary'] = q['summary'][i]
            kv[qb + '.done'] = q['done'][i]
            for st in q['stages']:
                kv[f"{qb}.{st['id']}.journal"] = st['journal'][i]
                for o in st['objs']:
                    oid = {'kill': 'kill', 'carry': 'carry', 'hand': 'hand'}.get(o[0], o[1])
                    kv[f"{qb}.{st['id']}.{oid}"] = o[-1][i]
            if not q.get('auto'):
                for h in c['hooks']:
                    kv[f'{gb}.{h}.{node(c, n, "ask")}'] = c['menu'][i]
                kv[f'{gb}.{node(c, n, "ask")}'] = q['ask'][i]
                kv[f'{gb}.{node(c, n, "ask")}.ok'] = q['ask_ok'][i]
            kv[f'{gb}.{node(c, n, "wait")}'] = q['wait'][i]
            rg = q.get('regive') or (('*', q['ask_give'], ('（なくしてしまった）', '(I lost it)'),
                                      ('なくしたか。……ほら、もう一つある。今度は気をつけてな。', "Lost it? ...Here, there's another. Take care this time.")) if q.get('ask_give') else None)
            if rg:
                kv[f'{gb}.{node(c, n, "wait")}.lost'] = rg[2][i]
                kv[f'{gb}.{node(c, n, "wait")}.bye'] = ('じゃあ、また', 'See you')[i]
                kv[f'{gb}.{node(c, n, "lost")}'] = rg[3][i]
                kv[f'{gb}.{node(c, n, "lost")}.ok'] = ('ありがとう', 'Thank you')[i]
            for sid, rep in q['report'].items():
                db = 'dialogue.skyabyss.guest_' + rep['pid']
                nb = node(c, n, sid)
                kv[f'{db}.{nb}'] = rep['line'][i]
                for o in rep['options']:
                    kv[f"{db}.{nb}.{o['id']}"] = o['text'][i]
                    kv[f"{db}.{nb}_{o['id']}"] = o['reply'][i]
                    kv[f"{db}.{nb}_{o['id']}.ok"] = (('ありがとう', 'Thank you') if o['ok'] else ('もう一度見てくる', "I'll look again"))[i]
                if any(o['take'] for o in rep['options']):
                    kv[f'{db}.{nb}.lost'] = ('（なくしてしまった）', '(I lost it)')[i]
                kv[f'{db}.{nb}.later'] = ('また来る', "I'll come back")[i]
    return kv


def dump(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf8', newline='\n') as fh:
        json.dump(data, fh, ensure_ascii=False, indent=2)
        fh.write('\n')


def main():
    for c in CHAINS:
        for n, q in enumerate(c['quests']):
            dump(os.path.join(RES, 'data', 'skyabyss', 'quest', qid(c, n) + '.json'), quest_json(c, n, q))
    for pid, e in dialogues().items():
        dump(os.path.join(RES, 'data', 'skyabyss', 'dialogue', 'side', 'guest_' + pid + '.json'), e)
    for lg, i in (('ja_jp', 0), ('en_us', 1)):
        p = os.path.join(RES, 'assets', 'skyabyss_town', 'lang', lg + '.json')
        s = open(p, encoding='utf8').read()
        d = json.loads(s)
        kv = lang(i)
        for k, v in kv.items():
            if k in d:
                old = f'  "{k}": {json.dumps(d[k], ensure_ascii=False)}'
                assert old in s, k
                s = s.replace(old, f'  "{k}": {json.dumps(v, ensure_ascii=False)}', 1)
        ins = ''.join(f'  "{k}": {json.dumps(v, ensure_ascii=False)},\n' for k, v in kv.items() if k not in d)
        s = s.replace('{\n', '{\n' + ins, 1)
        json.loads(s)
        open(p, 'w', encoding='utf8', newline='\n').write(s)
    print('ok', sum(len(c['quests']) for c in CHAINS), 'quests,', len(dialogues()), 'dialogue files')


if __name__ == '__main__':
    main()
