package jp.revati.skyabyss.combat;

import jp.revati.skyabyss.SkyAbyss;
import net.minecraft.network.RegistryFriendlyByteBuf;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerPlayer;

// サーバー -> クライアント: 戦いの手ごたえの見せ方 (docs/design/47 の 1.1・2.1)。client/combat/CombatFxClient が画面の閃き・ヒットストップ・揺れを出す
//   kind: DEATHBLOW (致命)・PERFECT_DODGE (見切り)・PARRY (弾き)。mine = 受け取る人が起こした
public final class CombatFx {
    public static final int DEATHBLOW = 0;
    public static final int PERFECT_DODGE = 1;
    public static final int PARRY = 2;

    public record Payload(int kind, int entityId, boolean mine) implements CustomPacketPayload {
        public static final Type<Payload> TYPE = new Type<>(ResourceLocation.fromNamespaceAndPath(SkyAbyss.MODID, "combat_fx"));
        public static final StreamCodec<RegistryFriendlyByteBuf, Payload> STREAM_CODEC = StreamCodec.composite(
                ByteBufCodecs.VAR_INT, Payload::kind, ByteBufCodecs.VAR_INT, Payload::entityId, ByteBufCodecs.BOOL, Payload::mine, Payload::new);

        @Override
        public Type<? extends CustomPacketPayload> type() {
            return TYPE;
        }
    }

    private CombatFx() {
    }

    public static void send(ServerPlayer to, int kind, int entityId, boolean mine) {
        if (to.connection != null && !(to instanceof net.neoforged.neoforge.common.util.FakePlayer)) {
            net.neoforged.neoforge.network.PacketDistributor.sendToPlayer(to, new Payload(kind, entityId, mine));
        }
    }
}
