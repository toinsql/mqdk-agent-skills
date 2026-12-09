package dev.mqdk.artlab;

import net.minecraft.core.particles.ParticleType;
import net.minecraft.core.particles.SimpleParticleType;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.world.item.Item;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.common.Mod;
import net.neoforged.neoforge.registries.DeferredItem;
import net.neoforged.neoforge.registries.DeferredRegister;

@Mod(VisualLab.ID)
public final class VisualLab {
    public static final String ID = "mqdkart";
    private static final DeferredRegister.Blocks BLOCKS = DeferredRegister.createBlocks(ID);
    private static final DeferredRegister.Items ITEMS = DeferredRegister.createItems(ID);
    private static final DeferredRegister<ParticleType<?>> PARTICLES =
        DeferredRegister.create(Registries.PARTICLE_TYPE, ID);
    private static final DeferredRegister<SoundEvent> SOUNDS =
        DeferredRegister.create(Registries.SOUND_EVENT, ID);

    public static final DeferredItem<Item> ALLOY = ITEMS.registerSimpleItem("alloy", new Item.Properties());

    static {
        var panel = BLOCKS.registerSimpleBlock("alloy_panel", BlockBehaviour.Properties.ofFullCopy(Blocks.COPPER_BLOCK));
        var lamp = BLOCKS.registerSimpleBlock("alloy_lamp",
            BlockBehaviour.Properties.ofFullCopy(Blocks.COPPER_BLOCK).lightLevel(state -> 10));
        ITEMS.registerSimpleBlockItem(panel);
        ITEMS.registerSimpleBlockItem(lamp);
    }

    public static final java.util.function.Supplier<SimpleParticleType> GLINT =
        PARTICLES.register("glint", () -> new SimpleParticleType(false));
    public static final java.util.function.Supplier<SoundEvent> CHIME =
        SOUNDS.register("chime", () -> SoundEvent.createVariableRangeEvent(ResourceLocation.fromNamespaceAndPath(ID, "chime")));

    public VisualLab(IEventBus bus) {
        BLOCKS.register(bus);
        ITEMS.register(bus);
        PARTICLES.register(bus);
        SOUNDS.register(bus);
    }
}
