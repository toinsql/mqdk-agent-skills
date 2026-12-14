package dev.mqdk.benchmark.gates;

import dev.mqdk.benchmark.BenchmarkMod;
import dev.mqdk.benchmark.ReedPress;
import java.util.List;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.crafting.CampfireCookingRecipe;
import net.minecraft.world.item.crafting.SingleRecipeInput;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.CropBlock;
import net.minecraft.world.level.ChunkPos;
import net.neoforged.fml.common.Mod;
import net.neoforged.neoforge.gametest.GameTestHolder;
import net.neoforged.neoforge.gametest.PrefixGameTestTemplate;
import net.neoforged.neoforge.items.ItemStackHandler;

@Mod("mqdkbench_tests")
@GameTestHolder("mqdkbench_tests")
@PrefixGameTestTemplate(false)
public final class PilotGate {
    private static final BlockPos POS = new BlockPos(1, 2, 1);

    @GameTest(template = "empty", timeoutTicks = 120)
    public static void pressReloadResumesAndProducesOnce(GameTestHelper helper) {
        helper.setBlock(POS, BenchmarkMod.PRESS.get());
        var press = (ReedPress.State) helper.getBlockEntity(POS);
        var level = helper.getLevel();
        var registries = level.registryAccess();
        var slots = new ItemStackHandler(2);
        slots.setStackInSlot(0, new ItemStack(BenchmarkMod.REED_HEAD.get(), 2));
        var saved = press.saveWithFullMetadata(registries);
        saved.put("Slots", slots.serializeNBT(registries));
        press.loadWithComponents(saved, registries);
        helper.assertTrue(press.start() && !press.start(), "One cycle may start");
        helper.runAfterDelay(16, () -> {
            var tag = press.saveWithFullMetadata(registries);
            helper.assertTrue(tag.getInt("Remaining") > 0 && tag.getInt("Remaining") < ReedPress.CYCLE, "In-progress ticks saved");
            helper.setBlock(POS, Blocks.AIR);
            helper.setBlock(POS, BenchmarkMod.PRESS.get().defaultBlockState().setValue(ReedPress.ACTIVE, true));
            var restored = (ReedPress.State) helper.getBlockEntity(POS);
            restored.loadWithComponents(tag, registries);
            helper.assertTrue(!restored.start(), "Resumed cycle rejects an extra start");
        });
        helper.runAfterDelay(90, () -> {
            var restored = (ReedPress.State) helper.getBlockEntity(POS);
            var result = restored.saveWithFullMetadata(registries);
            slots.deserializeNBT(registries, result.getCompound("Slots"));
            helper.assertTrue(slots.getStackInSlot(0).is(BenchmarkMod.REED_HEAD.get())
                && slots.getStackInSlot(0).getCount() == 1, "One input used");
            helper.assertTrue(slots.getStackInSlot(1).is(BenchmarkMod.PULP.get())
                && slots.getStackInSlot(1).getCount() == 1, "One output produced");
            helper.assertTrue(!restored.getBlockState().getValue(ReedPress.ACTIVE), "Machine idles after completion");
            helper.succeed();
        });
    }

    @GameTest(template = "empty")
    public static void blockedOutputPreservesInputs(GameTestHelper helper) {
        helper.setBlock(POS, BenchmarkMod.PRESS.get());
        var press = (ReedPress.State) helper.getBlockEntity(POS);
        var registries = helper.getLevel().registryAccess();
        var slots = new ItemStackHandler(2);
        slots.setStackInSlot(0, new ItemStack(BenchmarkMod.REED_HEAD.get(), 2));
        slots.setStackInSlot(1, new ItemStack(BenchmarkMod.PULP.get(), 64));
        var saved = press.saveWithFullMetadata(registries);
        saved.put("Slots", slots.serializeNBT(registries));
        press.loadWithComponents(saved, registries);
        helper.assertTrue(!press.start(), "Full destination rejects start");
        helper.assertValueEqual(press.saveWithFullMetadata(registries).getCompound("Slots"),
            saved.getCompound("Slots"), "No inventory loss");
        helper.succeed();
    }

    @GameTest(template = "empty")
    public static void cropAndCampfire(GameTestHelper helper) {
        helper.setBlock(POS.below(), Blocks.FARMLAND);
        CropBlock crop = BenchmarkMod.REED.get();
        helper.setBlock(POS, crop.defaultBlockState());
        var level = helper.getLevel();
        var position = helper.absolutePos(POS);
        crop.performBonemeal(level, level.random, position, level.getBlockState(position));
        helper.assertTrue(level.getBlockState(position).getValue(CropBlock.AGE) > 0, "Vanilla bonemeal raises age");
        helper.setBlock(POS, crop.getStateForAge(crop.getMaxAge()));
        List<ItemStack> drops = Block.getDrops(level.getBlockState(position), level, position, null);
        helper.assertTrue(drops.stream().anyMatch(s -> s.is(BenchmarkMod.SEEDS.get()))
            && drops.stream().anyMatch(s -> s.is(BenchmarkMod.REED_HEAD.get())), "Mature loot feeds press and replanting");
        var recipe = (CampfireCookingRecipe) level.getRecipeManager().byKey(id("reed_cake")).orElseThrow().value();
        var dough = new SingleRecipeInput(new ItemStack(BenchmarkMod.PULP.get()));
        helper.assertTrue(recipe.matches(dough, level)
            && recipe.assemble(dough, level.registryAccess()).is(BenchmarkMod.CAKE.get()), "Pulp works in vanilla campfire");
        helper.succeed();
    }

    @GameTest(template = "empty")
    public static void structureAndToolFamily(GameTestHelper helper) {
        var level = helper.getLevel();
        var structure = level.registryAccess().registryOrThrow(Registries.STRUCTURE).getOptional(id("reed_ruin")).orElseThrow();
        var generator = level.getChunkSource().getGenerator();
        var placed = structure.generate(level.registryAccess(), generator, generator.getBiomeSource(),
            level.getChunkSource().randomState(), level.getStructureManager(), level.getSeed(),
            new ChunkPos(helper.absolutePos(POS)), 0, level, structure.biomes()::contains);
        helper.assertTrue(placed.isValid(), "Jigsaw generation yields the root piece on the target biome");
        var template = level.getStructureManager().get(id("reed_ruin")).orElseThrow();
        helper.assertValueEqual(template.getSize(), new net.minecraft.core.Vec3i(5, 4, 6), "Original ruin dimensions");
        for (String tool : List.of("axe", "hoe", "pickaxe", "shovel", "sword")) {
            var stack = new ItemStack(BuiltInRegistries.ITEM.getOptional(id("bronze_" + tool)).orElseThrow());
            helper.assertTrue(stack.isDamageableItem() && stack.getItem().isValidRepairItem(stack, BenchmarkMod.METAL.toStack()),
                tool + " has durability and repair with new metal");
        }
        helper.succeed();
    }

    private static ResourceLocation id(String path) { return ResourceLocation.fromNamespaceAndPath("mqdkbench", path); }
}
