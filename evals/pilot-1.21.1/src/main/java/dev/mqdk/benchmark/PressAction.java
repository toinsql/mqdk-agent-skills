package dev.mqdk.benchmark;

import net.minecraft.network.FriendlyByteBuf;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;
import net.neoforged.neoforge.network.event.RegisterPayloadHandlersEvent;

record PressAction(int menuId) implements CustomPacketPayload {
    private static final Type<PressAction> TYPE = new Type<>(BenchmarkMod.id("press_start"));
    private static final StreamCodec<FriendlyByteBuf, PressAction> CODEC =
        StreamCodec.composite(ByteBufCodecs.VAR_INT, PressAction::menuId, PressAction::new);

    @Override public Type<PressAction> type() { return TYPE; }

    static void register(RegisterPayloadHandlersEvent event) {
        event.registrar("1").playToServer(TYPE, CODEC, (action, context) -> context.enqueueWork(() -> {
            var player = context.player();
            if (player.containerMenu instanceof ReedMenu menu && menu.containerId == action.menuId()) {
                menu.start(player);
            }
        }));
    }
}
