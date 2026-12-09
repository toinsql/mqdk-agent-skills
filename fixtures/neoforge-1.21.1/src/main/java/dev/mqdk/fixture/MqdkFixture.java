package dev.mqdk.fixture;

import com.mojang.serialization.Codec;
import net.minecraft.core.component.DataComponentType;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.world.item.Item;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.common.Mod;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredItem;
import net.neoforged.neoforge.registries.DeferredRegister;

@Mod(MqdkFixture.ID)
public final class MqdkFixture {
    public static final String ID = "mqdkfixture";
    private static final DeferredRegister.Items ITEMS = DeferredRegister.createItems(ID);
    private static final DeferredRegister<DataComponentType<?>> COMPONENTS =
        DeferredRegister.create(Registries.DATA_COMPONENT_TYPE, ID);
    public static final DeferredHolder<DataComponentType<?>, DataComponentType<Integer>> CHARGE =
        COMPONENTS.register("charge", () -> DataComponentType.<Integer>builder()
            .persistent(Codec.intRange(0, ChargeRules.MAX))
            .networkSynchronized(ByteBufCodecs.VAR_INT.map(ChargeRules::validate, ChargeRules::validate))
            .build());
    public static final DeferredItem<Item> TOKEN = ITEMS.registerSimpleItem("copper_token", new Item.Properties());

    public MqdkFixture(IEventBus modBus) {
        COMPONENTS.register(modBus);
        ITEMS.register(modBus);
    }
}
