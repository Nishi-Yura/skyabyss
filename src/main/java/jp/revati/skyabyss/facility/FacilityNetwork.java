package jp.revati.skyabyss.facility;

import java.util.ArrayList;
import java.util.List;
import java.util.UUID;

import jp.revati.skyabyss.SkyAbyss;
import jp.revati.skyabyss.client.facility.FacilityClient;
import jp.revati.skyabyss.facility.guild.GuildService;
import net.minecraft.core.UUIDUtil;
import net.minecraft.network.RegistryFriendlyByteBuf;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.item.ItemStack;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.network.event.RegisterPayloadHandlersEvent;

// 都の施設のパケット (店・ギルド・地図を開く)。ほかの担当とぶつからないよう、別の版 (facility-1) で登録する
@EventBusSubscriber(modid = SkyAbyss.MODID)
public final class FacilityNetwork {
    private static final String PROTOCOL_VERSION = "facility-1";

    private FacilityNetwork() {
    }

    private static <T extends CustomPacketPayload> CustomPacketPayload.Type<T> typeOf(String name) {
        return new CustomPacketPayload.Type<>(ResourceLocation.fromNamespaceAndPath(SkyAbyss.MODID, name));
    }

    @SubscribeEvent
    static void register(RegisterPayloadHandlersEvent event) {
        // クライアント側の処理はラムダの中だけで呼ぶので、専用サーバーでも安全
        event.registrar(PROTOCOL_VERSION)
                .playToClient(ShopView.TYPE, ShopView.STREAM_CODEC, (p, c) -> FacilityClient.shop(p))
                .playToClient(GuildView.TYPE, GuildView.STREAM_CODEC, (p, c) -> FacilityClient.guild(p))
                .playToClient(CloseScreen.TYPE, CloseScreen.STREAM_CODEC, (p, c) -> FacilityClient.close())
                .playToClient(OpenMap.TYPE, OpenMap.STREAM_CODEC, (p, c) -> FacilityClient.openMap())
                .playToClient(KeepRecords.View.TYPE, KeepRecords.View.STREAM_CODEC, (p, c) -> FacilityClient.records(p))
                .playToServer(ShopBuy.TYPE, ShopBuy.STREAM_CODEC, (p, c) -> {
                    if (c.player() instanceof ServerPlayer player) {
                        ShopService.buy(player, p.shop(), p.good(), p.times());
                    }
                })
                .playToServer(ShopSell.TYPE, ShopSell.STREAM_CODEC, (p, c) -> {
                    if (c.player() instanceof ServerPlayer player) {
                        ShopService.sell(player, p.shop(), p.index(), p.times());
                    }
                })
                .playToServer(ShopBuyBack.TYPE, ShopBuyBack.STREAM_CODEC, (p, c) -> {
                    if (c.player() instanceof ServerPlayer player) {
                        ShopService.buyBack(player, p.shop(), p.index());
                    }
                })
                .playToServer(ShopClosed.TYPE, ShopClosed.STREAM_CODEC, (p, c) -> {
                    if (c.player() instanceof ServerPlayer player) {
                        ShopService.closed(player);
                    }
                })
                .playToServer(GuildAction.TYPE, GuildAction.STREAM_CODEC, (p, c) -> {
                    if (c.player() instanceof ServerPlayer player) {
                        GuildService.act(player, p);
                    }
                });
    }

    // ---------------------------------------------------------------- 店
    // 並ぶ品。materials = 素材の値段 (個数入り)、have = その素材の手持ち、left = 今日あと何個 (-1 = 限りなし)、
    // locked = まだ章が届かない (chapter の章から)、rotating = 日替わりの品
    public record GoodView(String id, ItemStack stack, int coins, List<ItemStack> materials, List<Integer> have, int left, boolean locked,
                           int chapter, boolean rotating) {
    }

    // 買い取り。item の個数 = 一口の数、coins = 一口の値段、have = 売れる手持ち
    public record SellView(int index, ItemStack item, int coins, int have) {
    }

    // sold = 売った品の控え (SoldLog。「買い戻す」つまみ。coins = 買い戻す値)
    // place = 場所の皮 (facility/ShopPlace。client/ui/PlaceSkin のキー)、npc = 店主の実体の番号 (-1 = なし。名前と吹き出しの向きに使う)
    public record ShopView(String shop, String title, int coins, List<GoodView> goods, List<SellView> sells, List<SellView> sold, String place, int npc)
            implements CustomPacketPayload {
        public ShopView(String shop, String title, int coins, List<GoodView> goods, List<SellView> sells) {
            this(shop, title, coins, goods, sells, List.of(), "capital", -1);
        }

        public ShopView withSold(List<SellView> sold) {
            return new ShopView(shop, title, coins, goods, sells, sold, place, npc);
        }

        public ShopView withPlace(String place, int npc) {
            return new ShopView(shop, title, coins, goods, sells, sold, place, npc);
        }

        public static final Type<ShopView> TYPE = typeOf("shop_view");
        public static final StreamCodec<RegistryFriendlyByteBuf, ShopView> STREAM_CODEC = StreamCodec.of(
                (buf, p) -> {
                    buf.writeUtf(p.shop);
                    buf.writeUtf(p.title);
                    buf.writeVarInt(p.coins);
                    buf.writeVarInt(p.goods.size());
                    for (GoodView g : p.goods) {
                        buf.writeUtf(g.id());
                        ItemStack.OPTIONAL_STREAM_CODEC.encode(buf, g.stack());
                        buf.writeVarInt(g.coins());
                        buf.writeVarInt(g.materials().size());
                        for (int i = 0; i < g.materials().size(); i++) {
                            ItemStack.OPTIONAL_STREAM_CODEC.encode(buf, g.materials().get(i));
                            buf.writeVarInt(g.have().get(i));
                        }
                        buf.writeVarInt(g.left() + 1);
                        buf.writeBoolean(g.locked());
                        buf.writeVarInt(g.chapter());
                        buf.writeBoolean(g.rotating());
                    }
                    buf.writeVarInt(p.sells.size());
                    for (SellView s : p.sells) {
                        buf.writeVarInt(s.index());
                        ItemStack.OPTIONAL_STREAM_CODEC.encode(buf, s.item());
                        buf.writeVarInt(s.coins());
                        buf.writeVarInt(s.have());
                    }
                    buf.writeVarInt(p.sold.size());
                    for (SellView s : p.sold) {
                        buf.writeVarInt(s.index());
                        ItemStack.OPTIONAL_STREAM_CODEC.encode(buf, s.item());
                        buf.writeVarInt(s.coins());
                        buf.writeVarInt(s.have());
                    }
                    buf.writeUtf(p.place);
                    buf.writeVarInt(p.npc + 1);
                },
                buf -> {
                    String shop = buf.readUtf();
                    String title = buf.readUtf();
                    int coins = buf.readVarInt();
                    int n = buf.readVarInt();
                    List<GoodView> goods = new ArrayList<>(n);
                    for (int i = 0; i < n; i++) {
                        String id = buf.readUtf();
                        ItemStack stack = ItemStack.OPTIONAL_STREAM_CODEC.decode(buf);
                        int price = buf.readVarInt();
                        int m = buf.readVarInt();
                        List<ItemStack> mats = new ArrayList<>(m);
                        List<Integer> have = new ArrayList<>(m);
                        for (int k = 0; k < m; k++) {
                            mats.add(ItemStack.OPTIONAL_STREAM_CODEC.decode(buf));
                            have.add(buf.readVarInt());
                        }
                        goods.add(new GoodView(id, stack, price, mats, have, buf.readVarInt() - 1, buf.readBoolean(), buf.readVarInt(), buf.readBoolean()));
                    }
                    int s = buf.readVarInt();
                    List<SellView> sells = new ArrayList<>(s);
                    for (int i = 0; i < s; i++) {
                        sells.add(new SellView(buf.readVarInt(), ItemStack.OPTIONAL_STREAM_CODEC.decode(buf), buf.readVarInt(), buf.readVarInt()));
                    }
                    int o = buf.readVarInt();
                    List<SellView> sold = new ArrayList<>(o);
                    for (int i = 0; i < o; i++) {
                        sold.add(new SellView(buf.readVarInt(), ItemStack.OPTIONAL_STREAM_CODEC.decode(buf), buf.readVarInt(), buf.readVarInt()));
                    }
                    String place = buf.readUtf();
                    int npc = buf.readVarInt() - 1;
                    return new ShopView(shop, title, coins, goods, sells, sold, place, npc);
                });

        @Override
        public Type<? extends CustomPacketPayload> type() {
            return TYPE;
        }
    }

    public record ShopBuy(String shop, String good, int times) implements CustomPacketPayload {
        public static final Type<ShopBuy> TYPE = typeOf("shop_buy");
        public static final StreamCodec<RegistryFriendlyByteBuf, ShopBuy> STREAM_CODEC = StreamCodec.of(
                (buf, p) -> {
                    buf.writeUtf(p.shop);
                    buf.writeUtf(p.good);
                    buf.writeVarInt(p.times);
                },
                buf -> new ShopBuy(buf.readUtf(), buf.readUtf(), buf.readVarInt()));

        @Override
        public Type<? extends CustomPacketPayload> type() {
            return TYPE;
        }
    }

    public record ShopSell(String shop, int index, int times) implements CustomPacketPayload {
        public static final Type<ShopSell> TYPE = typeOf("shop_sell");
        public static final StreamCodec<RegistryFriendlyByteBuf, ShopSell> STREAM_CODEC = StreamCodec.of(
                (buf, p) -> {
                    buf.writeUtf(p.shop);
                    buf.writeVarInt(p.index);
                    buf.writeVarInt(p.times);
                },
                buf -> new ShopSell(buf.readUtf(), buf.readVarInt(), buf.readVarInt()));

        @Override
        public Type<? extends CustomPacketPayload> type() {
            return TYPE;
        }
    }

    // 売った品の控えの index 番目を買い戻す (SoldLog)
    public record ShopBuyBack(String shop, int index) implements CustomPacketPayload {
        public static final Type<ShopBuyBack> TYPE = typeOf("shop_buy_back");
        public static final StreamCodec<RegistryFriendlyByteBuf, ShopBuyBack> STREAM_CODEC = StreamCodec.of(
                (buf, p) -> {
                    buf.writeUtf(p.shop);
                    buf.writeVarInt(p.index);
                },
                buf -> new ShopBuyBack(buf.readUtf(), buf.readVarInt()));

        @Override
        public Type<? extends CustomPacketPayload> type() {
            return TYPE;
        }
    }

    public record ShopClosed() implements CustomPacketPayload {
        public static final Type<ShopClosed> TYPE = typeOf("shop_closed");
        public static final StreamCodec<RegistryFriendlyByteBuf, ShopClosed> STREAM_CODEC = StreamCodec.unit(new ShopClosed());

        @Override
        public Type<? extends CustomPacketPayload> type() {
            return TYPE;
        }
    }

    // サーバー → 参加者: 施設の画面を閉じる (店の人から離れた)
    public record CloseScreen() implements CustomPacketPayload {
        public static final Type<CloseScreen> TYPE = typeOf("facility_close");
        public static final StreamCodec<RegistryFriendlyByteBuf, CloseScreen> STREAM_CODEC = StreamCodec.unit(new CloseScreen());

        @Override
        public Type<? extends CustomPacketPayload> type() {
            return TYPE;
        }
    }

    // サーバー → 参加者: 旅の地図 (M) を開く (止まり木の番)
    public record OpenMap() implements CustomPacketPayload {
        public static final Type<OpenMap> TYPE = typeOf("facility_open_map");
        public static final StreamCodec<RegistryFriendlyByteBuf, OpenMap> STREAM_CODEC = StreamCodec.unit(new OpenMap());

        @Override
        public Type<? extends CustomPacketPayload> type() {
            return TYPE;
        }
    }

    // ---------------------------------------------------------------- ギルド
    // plate = 名札の特別な色 ("" = 旗の地の色)
    public record GuildRow(String id, String name, String tag, int color, int accent, int members, boolean open, boolean applied, String leader,
                           String plate) {
    }

    // rank = 位 (2 長・1 副長・0 人)
    public record MemberRow(UUID id, String name, boolean leader, boolean online, int rank) {
    }

    // 週替わりの頼み。icon = 絵の品、kill = 狩る頼み、mine = 自分の納めた量、top = 多く納めた人 (名前と量。多い順に 5 人まで)
    public record ReqView(String id, ItemStack icon, int target, int progress, boolean done, boolean kill, int mine, List<String> topNames,
                          List<Integer> topCounts) {
        public static final ReqView NONE = new ReqView("", ItemStack.EMPTY, 0, 0, false, false, 0, List.of(), List.of());
    }

    // mine = 入っているギルドの ID (空 = 入っていない)、leader = 自分が長か、open = 自分のギルドが誰でも入れるか
    // rank = 自分の位、takeRank = 倉庫から取り出せる位、req = 今週の頼み、pattern / plate = 旗の模様と名札の色、
    // unlocked = 開いた功績の ID、stats = 功績の数 (済ませた頼み・納めた量の合計・そろった人の数)、banner = 旗の値段、
    // tab = 開くつまみ (-1 = 今のまま。/guild menu <つまみ>)
    public record GuildView(String mine, boolean leader, boolean open, List<GuildRow> guilds, List<MemberRow> members, List<MemberRow> applicants,
                            int max, int rank, int takeRank, ReqView req, String pattern, String plate, List<String> unlocked, List<Integer> stats,
                            int banner, int tab) implements CustomPacketPayload {
        public static final Type<GuildView> TYPE = typeOf("guild_view");
        public static final StreamCodec<RegistryFriendlyByteBuf, GuildView> STREAM_CODEC = StreamCodec.of(
                (buf, p) -> {
                    buf.writeUtf(p.mine);
                    buf.writeBoolean(p.leader);
                    buf.writeBoolean(p.open);
                    buf.writeVarInt(p.guilds.size());
                    for (GuildRow g : p.guilds) {
                        buf.writeUtf(g.id());
                        buf.writeUtf(g.name());
                        buf.writeUtf(g.tag());
                        buf.writeVarInt(g.color());
                        buf.writeVarInt(g.accent());
                        buf.writeVarInt(g.members());
                        buf.writeBoolean(g.open());
                        buf.writeBoolean(g.applied());
                        buf.writeUtf(g.leader());
                        buf.writeUtf(g.plate());
                    }
                    writeMembers(buf, p.members);
                    writeMembers(buf, p.applicants);
                    buf.writeVarInt(p.max);
                    buf.writeVarInt(p.rank);
                    buf.writeVarInt(p.takeRank);
                    buf.writeUtf(p.req.id());
                    ItemStack.OPTIONAL_STREAM_CODEC.encode(buf, p.req.icon());
                    buf.writeVarInt(p.req.target());
                    buf.writeVarInt(p.req.progress());
                    buf.writeBoolean(p.req.done());
                    buf.writeBoolean(p.req.kill());
                    buf.writeVarInt(p.req.mine());
                    buf.writeVarInt(p.req.topNames().size());
                    for (int i = 0; i < p.req.topNames().size(); i++) {
                        buf.writeUtf(p.req.topNames().get(i));
                        buf.writeVarInt(p.req.topCounts().get(i));
                    }
                    buf.writeUtf(p.pattern);
                    buf.writeUtf(p.plate);
                    buf.writeVarInt(p.unlocked.size());
                    for (String u : p.unlocked) {
                        buf.writeUtf(u);
                    }
                    buf.writeVarInt(p.stats.size());
                    for (int v : p.stats) {
                        buf.writeVarInt(v);
                    }
                    buf.writeVarInt(p.banner);
                    buf.writeVarInt(p.tab + 1);
                },
                buf -> {
                    String mine = buf.readUtf();
                    boolean leader = buf.readBoolean();
                    boolean open = buf.readBoolean();
                    int n = buf.readVarInt();
                    List<GuildRow> rows = new ArrayList<>(n);
                    for (int i = 0; i < n; i++) {
                        rows.add(new GuildRow(buf.readUtf(), buf.readUtf(), buf.readUtf(), buf.readVarInt(), buf.readVarInt(), buf.readVarInt(),
                                buf.readBoolean(), buf.readBoolean(), buf.readUtf(), buf.readUtf()));
                    }
                    List<MemberRow> members = readMembers(buf);
                    List<MemberRow> applicants = readMembers(buf);
                    int max = buf.readVarInt();
                    int rank = buf.readVarInt();
                    int take = buf.readVarInt();
                    String rid = buf.readUtf();
                    ItemStack icon = ItemStack.OPTIONAL_STREAM_CODEC.decode(buf);
                    int target = buf.readVarInt();
                    int progress = buf.readVarInt();
                    boolean done = buf.readBoolean();
                    boolean kill = buf.readBoolean();
                    int myN = buf.readVarInt();
                    int tn = buf.readVarInt();
                    List<String> names = new ArrayList<>(tn);
                    List<Integer> counts = new ArrayList<>(tn);
                    for (int i = 0; i < tn; i++) {
                        names.add(buf.readUtf());
                        counts.add(buf.readVarInt());
                    }
                    ReqView req = new ReqView(rid, icon, target, progress, done, kill, myN, names, counts);
                    String pattern = buf.readUtf();
                    String plate = buf.readUtf();
                    int un = buf.readVarInt();
                    List<String> unlocked = new ArrayList<>(un);
                    for (int i = 0; i < un; i++) {
                        unlocked.add(buf.readUtf());
                    }
                    int sn = buf.readVarInt();
                    List<Integer> stats = new ArrayList<>(sn);
                    for (int i = 0; i < sn; i++) {
                        stats.add(buf.readVarInt());
                    }
                    return new GuildView(mine, leader, open, rows, members, applicants, max, rank, take, req, pattern, plate, unlocked, stats,
                            buf.readVarInt(), buf.readVarInt() - 1);
                });

        @Override
        public Type<? extends CustomPacketPayload> type() {
            return TYPE;
        }
    }

    private static void writeMembers(RegistryFriendlyByteBuf buf, List<MemberRow> list) {
        buf.writeVarInt(list.size());
        for (MemberRow m : list) {
            UUIDUtil.STREAM_CODEC.encode(buf, m.id());
            buf.writeUtf(m.name());
            buf.writeBoolean(m.leader());
            buf.writeBoolean(m.online());
            buf.writeVarInt(m.rank());
        }
    }

    private static List<MemberRow> readMembers(RegistryFriendlyByteBuf buf) {
        int n = buf.readVarInt();
        List<MemberRow> out = new ArrayList<>(n);
        for (int i = 0; i < n; i++) {
            out.add(new MemberRow(UUIDUtil.STREAM_CODEC.decode(buf), buf.readUtf(), buf.readBoolean(), buf.readBoolean(), buf.readVarInt()));
        }
        return out;
    }

    // 参加者 → サーバー: ギルドの画面で押した (op = create / apply / leave / accept / deny / kick / open / officer / take / emblem /
    // banner / storage / deliver / transfer / disband)。
    // target = ギルドの ID か人の UUID (emblem は模様の ID)、text = 新しいギルドの名前 (emblem は名札の色)、tag = 印、
    // color / accent = 旗の色 (take は color が位)、
    // flag = 誰でも入れる・副長にする
    public record GuildAction(String op, String target, String text, String tag, int color, int accent, boolean flag) implements CustomPacketPayload {
        public static final Type<GuildAction> TYPE = typeOf("guild_action");
        public static final StreamCodec<RegistryFriendlyByteBuf, GuildAction> STREAM_CODEC = StreamCodec.of(
                (buf, p) -> {
                    buf.writeUtf(p.op, 16);
                    buf.writeUtf(p.target, 64);
                    buf.writeUtf(p.text, 64);
                    buf.writeUtf(p.tag, 16);
                    buf.writeVarInt(p.color);
                    buf.writeVarInt(p.accent);
                    buf.writeBoolean(p.flag);
                },
                buf -> new GuildAction(buf.readUtf(16), buf.readUtf(64), buf.readUtf(64), buf.readUtf(16), buf.readVarInt(), buf.readVarInt(),
                        buf.readBoolean()));

        @Override
        public Type<? extends CustomPacketPayload> type() {
            return TYPE;
        }
    }
}
