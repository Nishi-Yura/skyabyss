package jp.revati.skyabyss.quest;

import jp.revati.skyabyss.notice.Notice;
import java.util.ArrayList;
import java.util.List;
import java.util.Set;

import org.jetbrains.annotations.Nullable;

import com.google.gson.JsonElement;
import com.google.gson.JsonObject;

import jp.revati.skyabyss.ModText;
import jp.revati.skyabyss.lore.Lore;
import jp.revati.skyabyss.npc.Affinity;
import jp.revati.skyabyss.npc.NpcBonds;
import jp.revati.skyabyss.rpg.Growth;
import net.minecraft.util.GsonHelper;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;

// 会話とクエストで共通に使う結果。JSON の {"type": ..., ...} から作る。
//   quest_start {quest}            : クエストを始める (始まっていれば何もしない)
//   signal      {signal}           : クエストの「合図」の目的を進める
//   affinity    {amount, npc}      : 好感度を足す (-100〜100 に収める)
//   flag / unflag {flag, npc}      : このループの会話の印を立てる / 消す
//   lore        {entry}            : 伝承の書に項目を記す
//   give        {item, count}      : 渡す (入りきらなければ足もとに落とす)
//   take        {item, count}      : 受け取る (足りなければ何もしない。条件 item と組で使う)
//   xp          {amount, once}     : 成長の経験値。once の鍵で一人一回だけ (会話をくり返して稼げないように)
//   give は optional を書ける (まだ登録されていない品なら何もしない)
//   give / take は token・name・lore を書ける (印の付いた品。QuestItems)。item はタグ ("#minecraft:logs") でもよい (take だけ)
//   remake_ward {titan}            : その巨神の鼓動守を編み直して渡す (持っていない人だけ、1 日 1 つまで。条件 ward_ok と組。素材は別に take)
//   open_board                     : 言伝ての板の画面を開く (板のない所で、NPC が代わりに頼みごとを見せる)
//   facility    {open, shop}       : 都の施設の働き (店・預かり所・宿・止まり木・地図・ギルド・修理。facility.FacilityActions)
//   town        {act}              : 町のクエストと裏通りの働き (酒場の地下の壁を開ける・地図屋の噂と描き足し。town.TownActions)
//   runs        {titan?}           : 背中の踏破の記録 (巨神ごと・人数の部ごとの最速と、今週のギルドの心臓の数) をチャットに出す (facility.guild.TitanRunData)
//   poi_foes    {poi, targets, count} : 名のある場所 (continent/pois.json の name) のまわりに、targets の敵が count 体いなければ足す (ContinentPois.questFoes)
public final class Action {
    public static final Set<String> TYPES = Set.of("quest_start", "signal", "affinity", "flag", "unflag", "lore", "give", "take", "xp",
            "open_board", "remake_ward", "facility", "town", "lesson", "runs", "poi_foes");

    private final String type;
    private final JsonObject json;

    private Action(String type, JsonObject json) {
        this.type = type;
        this.json = json;
    }

    public String type() {
        return type;
    }

    public String str(String key) {
        return GsonHelper.getAsString(json, key, "");
    }

    public int integer(String key, int fallback) {
        return GsonHelper.getAsInt(json, key, fallback);
    }

    @Nullable
    public String optStr(String key) {
        return json.has(key) ? GsonHelper.getAsString(json, key) : null;
    }

    public static List<Action> parseList(@Nullable JsonElement element, List<String> errors, String where) {
        List<Action> list = new ArrayList<>();
        if (element == null || element.isJsonNull()) {
            return list;
        }
        if (element.isJsonObject()) {
            Action a = parse(element.getAsJsonObject(), errors, where);
            if (a != null) {
                list.add(a);
            }
            return list;
        }
        if (!element.isJsonArray()) {
            errors.add(where + ": actions must be an object or an array");
            return list;
        }
        for (JsonElement e : element.getAsJsonArray()) {
            if (!e.isJsonObject()) {
                errors.add(where + ": action must be an object");
                continue;
            }
            Action a = parse(e.getAsJsonObject(), errors, where);
            if (a != null) {
                list.add(a);
            }
        }
        return list;
    }

    @Nullable
    private static Action parse(JsonObject o, List<String> errors, String where) {
        String type = GsonHelper.getAsString(o, "type", "");
        if (!TYPES.contains(type)) {
            errors.add(where + ": unknown action type '" + type + "'");
            return null;
        }
        String need = switch (type) {
            case "quest_start" -> "quest";
            case "signal" -> "signal";
            case "affinity" -> "amount";
            case "flag", "unflag" -> "flag";
            case "lore" -> "entry";
            case "give", "take" -> "item";
            case "xp" -> "once";
            case "remake_ward" -> "titan";
            case "facility" -> "open";
            case "town", "lesson" -> "act";
            case "poi_foes" -> "poi";
            default -> null;
        };
        if (need != null && !o.has(need)) {
            errors.add(where + ": action '" + type + "' needs '" + need + "'");
            return null;
        }
        if (type.equals("facility") && !jp.revati.skyabyss.facility.FacilityActions.OPENS.contains(GsonHelper.getAsString(o, "open"))) {
            errors.add(where + ": unknown facility " + GsonHelper.getAsString(o, "open"));
            return null;
        }
        if (type.equals("town") && !jp.revati.skyabyss.town.TownActions.ACTS.contains(GsonHelper.getAsString(o, "act"))) {
            errors.add(where + ": unknown town act " + GsonHelper.getAsString(o, "act"));
            return null;
        }
        if (type.equals("lesson") && !jp.revati.skyabyss.tutorial.SkillLesson.ACTS.contains(GsonHelper.getAsString(o, "act"))) {
            errors.add(where + ": unknown lesson act " + GsonHelper.getAsString(o, "act"));
            return null;
        }
        // give の optional: 別の担当がまだ登録していない品。ないうちは何も渡さない (読み込みは止めない)
        if ((type.equals("give") ? Condition.item(GsonHelper.getAsString(o, "item")) == null && !GsonHelper.getAsBoolean(o, "optional", false)
                : type.equals("take") && !QuestItems.known(GsonHelper.getAsString(o, "item")))) {
            errors.add(where + ": unknown item " + GsonHelper.getAsString(o, "item"));
            return null;
        }
        return new Action(type, o);
    }

    public void run(StoryContext ctx) {
        var player = ctx.player();
        switch (type) {
            case "quest_start" -> Quests.start(player, str("quest"));
            case "signal" -> Quests.signal(player, str("signal"));
            case "affinity" -> {
                String role = ctx.role(optStr("npc"));
                if (role != null) {
                    Affinity.add(player, role, integer("amount", 0));
                }
            }
            case "flag", "unflag" -> {
                String role = ctx.role(optStr("npc"));
                if (role != null) {
                    NpcBonds bonds = NpcBonds.of(player);
                    if (type.equals("flag")) {
                        bonds.bond(role).flags().add(str("flag"));
                    } else {
                        bonds.bond(role).flags().remove(str("flag"));
                    }
                    NpcBonds.sync(player);
                }
            }
            case "lore" -> Lore.unlock(player, str("entry"), true);
            // 名のある場所に着いた段の終わりに、次の「払おう」の段で数える敵が足りなければ出す (world/continent/ContinentPois.questFoes)
            case "poi_foes" -> {
                java.util.List<String> targets = new java.util.ArrayList<>();
                if (json.has("targets") && json.get("targets").isJsonArray()) {
                    json.getAsJsonArray("targets").forEach(el -> targets.add(el.getAsString()));
                }
                jp.revati.skyabyss.world.continent.ContinentPois.questFoes(player, str("poi"), targets, integer("count", 1));
            }
            case "give" -> {
                Item item = Condition.item(str("item"));
                if (item != null && optStr("page") != null) {
                    // 破れた頁 (lore_page) は出どころ (page) を付けて渡す。読むとその出どころの伝承が書に移る (LorePageItem)
                    ItemStack page = jp.revati.skyabyss.lore.LorePageItem.of(optStr("page"));
                    page.setCount(Math.max(1, integer("count", 1)));
                    Quests.give(player, page);
                } else if (item != null) {
                    Quests.give(player, QuestItems.make(item, Math.max(1, integer("count", 1)), optStr("token"), optStr("name"), loreKeys()));
                }
            }
            case "take" -> {
                int count = Math.max(1, integer("count", 1));
                ItemStack shown = sample(player, str("item"), optStr("token"));
                if (QuestItems.take(player, str("item"), optStr("token"), count)) {
                    Notice.hint(player, "message.skyabyss.npc.handed", shown.getHoverName(), count);
                }
            }
            case "remake_ward" -> {
                if (jp.revati.skyabyss.guide.HeartbeatWard.remake(player, str("titan"))) {
                    Notice.hint(player, "message.skyabyss.heartbeat_ward.remade");
                }
            }
            case "open_board" -> jp.revati.skyabyss.quest.free.Board.open(player, ctx.npc() != null ? ctx.npc().blockPosition() : player.blockPosition(), true);
            case "facility" -> jp.revati.skyabyss.facility.FacilityActions.run(player, ctx.npc(), str("open"), optStr("shop"));
            case "town" -> jp.revati.skyabyss.town.TownActions.run(player, ctx.npc(), str("act"));
            case "lesson" -> jp.revati.skyabyss.tutorial.SkillLesson.act(player, str("act"), optStr("line"));
            case "runs" -> jp.revati.skyabyss.facility.guild.TitanRunData.show(player, optStr("titan"));
            case "xp" -> {
                if (Growth.discover(player, "npc:" + str("once"))) {
                    Growth.addXp(player, integer("amount", 0), GsonHelper.getAsString(json, "reason", "growth.skyabyss.reason.npc"));
                }
            }
            default -> {
            }
        }
    }

    private List<String> loreKeys() {
        List<String> keys = new ArrayList<>();
        if (json.has("lore") && json.get("lore").isJsonArray()) {
            json.getAsJsonArray("lore").forEach(e -> keys.add(e.getAsString()));
        }
        return keys;
    }

    // 渡した品の名前を知らせに出すための見本 (名前の付いた品はその名前)
    private static ItemStack sample(net.minecraft.server.level.ServerPlayer player, String target, @Nullable String token) {
        var inv = player.getInventory();
        for (int i = 0; i < inv.getContainerSize(); i++) {
            if (QuestItems.matches(inv.getItem(i), target, token)) {
                return inv.getItem(i).copy();
            }
        }
        // 留め袋の中の品 (印のない目的)
        if (token == null) {
            for (jp.revati.skyabyss.pouch.PouchEntries.Entry e : jp.revati.skyabyss.pouch.PouchEntries.all()) {
                ItemStack proto = new ItemStack(e.item());
                if (QuestItems.matches(proto, target, null) && jp.revati.skyabyss.pouch.Pouch.count(player, e.item()) > 0) {
                    return proto;
                }
            }
        }
        return ItemStack.EMPTY;
    }

    @Override
    public String toString() {
        return type + json;
    }
}
