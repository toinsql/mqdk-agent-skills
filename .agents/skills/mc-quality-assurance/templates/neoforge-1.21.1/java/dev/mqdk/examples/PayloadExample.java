package dev.mqdk.examples;

import io.netty.buffer.ByteBuf;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerPlayer;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.network.event.RegisterPayloadHandlersEvent;
import java.util.function.ObjIntConsumer;

/** A play-stage client request with a bounded integer input. */
public record PayloadExample(int value) implements CustomPacketPayload {
    public static final Type<PayloadExample> TYPE =
        new Type<>(ResourceLocation.fromNamespaceAndPath("mqdkfixture", "example"));
    public static final StreamCodec<ByteBuf, PayloadExample> CODEC =
        ByteBufCodecs.VAR_INT.map(PayloadExample::new, PayloadExample::value);

    public static void attach(IEventBus modBus, ObjIntConsumer<ServerPlayer> apply) {
        modBus.addListener((RegisterPayloadHandlersEvent event) ->
            event.registrar("1").playToServer(TYPE, CODEC, (payload, context) -> {
                int value = payload.value();
                if (context.player() instanceof ServerPlayer player && value >= 0 && value <= 64) {
                    apply.accept(player, value);
                }
            }));
    }

    @Override
    public Type<PayloadExample> type() {
        return TYPE;
    }
}
