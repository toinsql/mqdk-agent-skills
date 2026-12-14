package dev.mqdk.benchmark;

import com.mojang.serialization.Codec;
import net.minecraft.core.component.DataComponentType;
import net.minecraft.core.particles.ParticleType;
import net.minecraft.core.particles.SimpleParticleType;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.world.entity.*;
import net.minecraft.world.entity.ai.goal.TemptGoal;
import net.minecraft.world.entity.animal.Rabbit;
import net.minecraft.world.flag.FeatureFlags;
import net.minecraft.world.food.FoodProperties;
import net.minecraft.world.inventory.MenuType;
import net.minecraft.world.item.*;
import net.minecraft.world.item.crafting.Ingredient;
import net.minecraft.world.level.ItemLike;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.*;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.server.level.ServerLevel;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.common.Mod;
import net.neoforged.neoforge.common.DeferredSpawnEggItem;
import net.neoforged.neoforge.event.entity.EntityAttributeCreationEvent;
import net.neoforged.neoforge.registries.DeferredBlock;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredItem;
import net.neoforged.neoforge.registries.DeferredRegister;

@Mod(BenchmarkMod.ID)
public final class BenchmarkMod {
    public static final String ID = "mqdkbench";
    private static final DeferredRegister.Blocks BLOCKS = DeferredRegister.createBlocks(ID);
    private static final DeferredRegister.Items ITEMS = DeferredRegister.createItems(ID);
    private static final DeferredRegister.DataComponents COMPONENTS =
        DeferredRegister.createDataComponents(Registries.DATA_COMPONENT_TYPE, ID);
    private static final DeferredRegister<BlockEntityType<?>> BLOCK_ENTITIES =
        DeferredRegister.create(Registries.BLOCK_ENTITY_TYPE, ID);
    private static final DeferredRegister<MenuType<?>> MENUS = DeferredRegister.create(Registries.MENU, ID);
    private static final DeferredRegister<EntityType<?>> ENTITIES = DeferredRegister.create(Registries.ENTITY_TYPE, ID);
    private static final DeferredRegister<ParticleType<?>> PARTICLES = DeferredRegister.create(Registries.PARTICLE_TYPE, ID);
    private static final DeferredRegister<SoundEvent> SOUNDS = DeferredRegister.create(Registries.SOUND_EVENT, ID);

    public static final DeferredHolder<DataComponentType<?>, DataComponentType<Integer>> STRIDES =
        COMPONENTS.registerComponentType("strides",
            b -> b.persistent(Codec.intRange(0, StrideRules.MAX_RECORDED)).networkSynchronized(ByteBufCodecs.VAR_INT));
    static final DeferredBlock<Block> TILE = BLOCKS.registerSimpleBlock("silt_bricks", copy(Blocks.MUD_BRICKS));
    static final DeferredBlock<SlabBlock> SLAB = BLOCKS.register("silt_slab", () -> new SlabBlock(copy(Blocks.MUD_BRICKS)));
    static final DeferredBlock<StairBlock> STAIRS = BLOCKS.register("silt_stairs",
        () -> new StairBlock(TILE.get().defaultBlockState(), copy(Blocks.MUD_BRICKS)));
    public static final DeferredBlock<ReedPress> PRESS = BLOCKS.register("reed_press",
        () -> new ReedPress(copy(Blocks.BARREL).lightLevel(s -> s.getValue(ReedPress.ACTIVE) ? 5 : 0)));
    public static final DeferredBlock<CropBlock> REED = BLOCKS.register("marsh_reed", () ->
        new CropBlock(copy(Blocks.WHEAT)) {
            @Override protected ItemLike getBaseSeedId() { return SEEDS.get(); }
        });
    public static final DeferredItem<Item> SEEDS = ITEMS.registerItem("reed_seeds",
        p -> new ItemNameBlockItem(REED.get(), p));
    public static final DeferredItem<Item> REED_HEAD = ITEMS.registerSimpleItem("reed_head");
    public static final DeferredItem<Item> PULP = ITEMS.registerSimpleItem("pressed_pulp");
    public static final DeferredItem<Item> CAKE = ITEMS.registerSimpleItem("reed_cake",
        new Item.Properties().food(new FoodProperties.Builder().nutrition(5).saturationModifier(0.5F).build()));
    public static final DeferredItem<Item> METAL = ITEMS.registerSimpleItem("silt_bronze");
    static final DeferredItem<Item> STRIDER = ITEMS.register("reed_strider",
        () -> new ReedStrider(new Item.Properties().durability(64).component(STRIDES.get(), 0)));
    static final Tier BRONZE = new Tier() {
        public int getUses() { return 184; }
        public float getSpeed() { return 5.5F; }
        public float getAttackDamageBonus() { return 1.75F; }
        public net.minecraft.tags.TagKey<Block> getIncorrectBlocksForDrops() {
            return net.minecraft.tags.BlockTags.INCORRECT_FOR_IRON_TOOL;
        }
        public int getEnchantmentValue() { return 12; }
        public Ingredient getRepairIngredient() { return Ingredient.of(METAL.get()); }
    };

    static {
        ITEMS.registerSimpleBlockItem(TILE);
        ITEMS.registerSimpleBlockItem(SLAB);
        ITEMS.registerSimpleBlockItem(STAIRS);
        ITEMS.registerSimpleBlockItem(PRESS);
        ITEMS.registerItem("bronze_axe", p -> new AxeItem(BRONZE, p.attributes(DiggerItem.createAttributes(BRONZE, 6, -3.2F))));
        ITEMS.registerItem("bronze_pickaxe", p -> new PickaxeItem(BRONZE, p.attributes(DiggerItem.createAttributes(BRONZE, 1, -2.8F))));
        ITEMS.registerItem("bronze_shovel", p -> new ShovelItem(BRONZE, p.attributes(DiggerItem.createAttributes(BRONZE, 1.5F, -3F))));
        ITEMS.registerItem("bronze_hoe", p -> new HoeItem(BRONZE, p.attributes(DiggerItem.createAttributes(BRONZE, -1, -1F))));
        ITEMS.registerItem("bronze_sword", p -> new SwordItem(BRONZE, p.attributes(SwordItem.createAttributes(BRONZE, 3, -2.4F))));
    }

    public static final DeferredHolder<BlockEntityType<?>, BlockEntityType<ReedPress.State>> PRESS_STATE =
        BLOCK_ENTITIES.register("reed_press", () -> BlockEntityType.Builder.of(ReedPress.State::new, PRESS.get()).build(null));
    public static final DeferredHolder<MenuType<?>, MenuType<ReedMenu>> PRESS_MENU =
        MENUS.register("reed_press", () -> new MenuType<>(ReedMenu::new, FeatureFlags.DEFAULT_FLAGS));
    static final DeferredHolder<EntityType<?>, EntityType<MarshHare>> HARE = ENTITIES.register("marsh_hare",
        () -> EntityType.Builder.of(MarshHare::new, MobCategory.CREATURE).sized(0.4F, 0.5F).build(ID + ":marsh_hare"));
    static final DeferredItem<DeferredSpawnEggItem> HARE_EGG = ITEMS.register("marsh_hare_spawn_egg",
        () -> new DeferredSpawnEggItem(HARE, 0x7a573a, 0xcfad82, new Item.Properties()));
    static final DeferredHolder<ParticleType<?>, SimpleParticleType> CHAFF =
        PARTICLES.register("chaff", () -> new SimpleParticleType(false));
    static final DeferredHolder<SoundEvent, SoundEvent> PRESS_CLACK =
        SOUNDS.register("press_clack", () -> SoundEvent.createVariableRangeEvent(id("press_clack")));
    static final DeferredHolder<SoundEvent, SoundEvent> PRESS_SETTLE =
        SOUNDS.register("press_settle", () -> SoundEvent.createVariableRangeEvent(id("press_settle")));

    public BenchmarkMod(IEventBus bus) {
        BLOCKS.register(bus);
        ITEMS.register(bus);
        COMPONENTS.register(bus);
        BLOCK_ENTITIES.register(bus);
        MENUS.register(bus);
        ENTITIES.register(bus);
        PARTICLES.register(bus);
        SOUNDS.register(bus);
        bus.addListener((EntityAttributeCreationEvent event) -> event.put(HARE.get(), Rabbit.createAttributes().build()));
        bus.addListener(PressAction::register);
        bus.addListener(PilotData::register);
    }

    static ResourceLocation id(String path) { return ResourceLocation.fromNamespaceAndPath(ID, path); }
    private static BlockBehaviour.Properties copy(Block block) { return BlockBehaviour.Properties.ofFullCopy(block); }

    static final class MarshHare extends Rabbit {
        MarshHare(EntityType<? extends Rabbit> type, Level level) { super(type, level); }

        @Override protected void registerGoals() {
            super.registerGoals();
            goalSelector.addGoal(3, new TemptGoal(this, 0.9, stack -> stack.is(REED_HEAD.get()), false));
        }

        @Override public boolean isFood(ItemStack stack) { return stack.is(REED_HEAD.get()); }

        @Override public Rabbit getBreedOffspring(ServerLevel level, AgeableMob other) {
            return HARE.get().create(level);
        }
    }
}
