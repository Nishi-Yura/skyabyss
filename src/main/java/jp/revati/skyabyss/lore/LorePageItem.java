package jp.revati.skyabyss.lore;

import jp.revati.skyabyss.notice.Notice;
import java.util.ArrayList;
import java.util.List;

import jp.revati.skyabyss.ModText;
import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResultHolder;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.level.Level;

// 破れた頁。右クリックで読むと、出どころ (村 / 岩鯨の背) の伝承のうち、まだ記されていないものが一つ書に移る。
// どの項目になるかは読んだ人ごとに選ぶので、同じ宝箱の頁でも、読む人が違えば違う話になる。
// もう知っていることしか書かれていなければ、頁は手元に残る
public class LorePageItem extends Item implements jp.revati.skyabyss.pouch.PouchUsable {
    public LorePageItem(Properties properties) {
        super(properties);
    }

    public static ItemStack of(String source) {
        ItemStack stack = new ItemStack(LoreSetup.LORE_PAGE.get());
        stack.set(LoreSetup.PAGE_SOURCE.get(), source);
        return stack;
    }

    public static String source(ItemStack stack) {
        String source = stack.get(LoreSetup.PAGE_SOURCE.get());
        return source == null ? "" : source;
    }

    // この人がまだ記していない、その出どころの頁の項目 (出どころが空の頁は、どこの頁でもよい)
    public static List<LoreEntry> candidates(ServerPlayer player, String source) {
        LoreState state = Lore.state(player);
        List<LoreEntry> list = new ArrayList<>();
        for (LoreEntry entry : LoreManager.catalog().entries()) {
            if (!entry.unlockable() || state.has(entry.id())) {
                continue;
            }
            for (LoreTrigger t : entry.unlock()) {
                if (t.type().equals("page") && (source.isEmpty() || t.target().equals(source))) {
                    list.add(entry);
                    break;
                }
            }
        }
        return list;
    }

    @Override
    public InteractionResultHolder<ItemStack> use(Level level, Player player, InteractionHand hand) {
        ItemStack stack = player.getItemInHand(hand);
        if (!(player instanceof ServerPlayer server)) {
            return InteractionResultHolder.success(stack);
        }
        return read(server, source(stack), () -> stack.consume(1, player)) ? InteractionResultHolder.consume(stack) : InteractionResultHolder.fail(stack);
    }

    // 読む (右クリックと、旅袋の輪・短押しの共通の中身)。この出どころで新しく記せる項目がなければ false (頁は残る)
    @Override
    public boolean usePouch(ServerPlayer player, Runnable consumeOne) {
        return read(player, "", consumeOne);
    }

    private static boolean read(ServerPlayer server, String source, Runnable consumeOne) {
        List<LoreEntry> choices = candidates(server, source);
        if (choices.isEmpty()) {
            Notice.hint(server, "message.skyabyss.lore.page_known");
            return false;
        }
        LoreEntry picked = choices.get(server.getRandom().nextInt(choices.size()));
        Lore.unlock(server, picked.id(), true);
        Notice.narrate(server, "message.skyabyss.lore.page_read");
        server.level().playSound(null, server.getX(), server.getY(), server.getZ(), jp.revati.skyabyss.registry.SeSounds.BOOK_PAGE_TURN.get(), SoundSource.PLAYERS, 0.8f, 0.9f);
        consumeOne.run();
        jp.revati.skyabyss.tutorial.TutorialHints.done(server, jp.revati.skyabyss.tutorial.TutorialHints.LORE_PAGE);
        return true;
    }

    @Override
    public void appendHoverText(ItemStack stack, TooltipContext context, List<Component> tooltip, TooltipFlag flag) {
        String source = source(stack);
        String key = source.isEmpty() ? "item.skyabyss.lore_page.desc" : "item.skyabyss.lore_page.desc." + source;
        tooltip.add(Component.translatable(key).withStyle(ChatFormatting.GRAY, ChatFormatting.ITALIC));
    }
}
