package dev.mqdk.benchmark.gates;

import io.netty.buffer.Unpooled;
import net.minecraft.core.component.DataComponentType;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.network.RegistryFriendlyByteBuf;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.crafting.CraftingInput;
import net.minecraft.world.item.crafting.RecipeType;
import net.neoforged.fml.common.Mod;
import net.neoforged.neoforge.gametest.GameTestHolder;
import net.neoforged.neoforge.gametest.PrefixGameTestTemplate;
import java.util.List;

@Mod("mqdkbench_tests")
@GameTestHolder("mqdkbench_tests")
@PrefixGameTestTemplate(false)
public final class WaymarkGate {
    private static ResourceLocation id(String path) {
        return ResourceLocation.fromNamespaceAndPath("mqdkbench", path);
    }

    private static DataComponentType<?> stamps() {
        return BuiltInRegistries.DATA_COMPONENT_TYPE.getOptional(id("stamps")).orElseThrow();
    }

    private static ItemStack stack() {
        return new ItemStack(BuiltInRegistries.ITEM.getOptional(id("waymark")).orElseThrow());
    }

    @GameTest(template = "empty")
    public static void registeredAndRecipe(GameTestHelper helper) {
        ItemStack item = stack();
        helper.assertValueEqual(item.getMaxStackSize(), 1, "Max stack");
        helper.assertValueEqual(item.get(stamps()), 0, "Initial stamps");
        var level = helper.getLevel();
        var valid = CraftingInput.of(2, 1, List.of(new ItemStack(Items.COAL), new ItemStack(Items.COPPER_INGOT)));
        var invalid = CraftingInput.of(2, 1, List.of(new ItemStack(Items.DIAMOND), new ItemStack(Items.COPPER_INGOT)));
        var recipe = level.getRecipeManager().getRecipesFor(RecipeType.CRAFTING, valid, level).stream()
            .map(holder -> holder.value())
            .filter(candidate -> candidate.getResultItem(level.registryAccess()).is(item.getItem()))
            .findFirst().orElseThrow();
        var result = recipe.assemble(valid, level.registryAccess());
        helper.assertTrue(recipe.matches(valid, level) && !recipe.matches(invalid, level), "Exact inputs");
        helper.assertTrue(result.is(item.getItem()) && result.getCount() == 1, "Exact output");
        helper.succeed();
    }

    @GameTest(template = "empty")
    public static void useAndCooldown(GameTestHelper helper) {
        ItemStack item = stack();
        var player = helper.makeMockServerPlayerInLevel();
        player.setItemInHand(InteractionHand.MAIN_HAND, item);
        for (int use = 1; use <= 3; use++) {
            player.gameMode.useItem(player, helper.getLevel(), item, InteractionHand.MAIN_HAND);
            item = player.getMainHandItem();
            helper.assertValueEqual(item.get(stamps()), use, "Successful stamp");
            helper.assertTrue(player.getCooldowns().isOnCooldown(item.getItem()), "Cooldown started");
            for (int tick = 0; tick < 9; tick++) player.getCooldowns().tick();
            helper.assertTrue(player.getCooldowns().isOnCooldown(item.getItem()), "Cooldown still active at tick 9");
            player.getCooldowns().tick();
            helper.assertTrue(!player.getCooldowns().isOnCooldown(item.getItem()), "Cooldown elapsed at tick 10");
        }
        player.gameMode.useItem(player, helper.getLevel(), item, InteractionHand.MAIN_HAND);
        helper.assertValueEqual(player.getMainHandItem().get(stamps()), 3, "Fourth attempt holds the cap");
        helper.succeed();
    }

    @GameTest(template = "empty")
    public static void persistentAndWire(GameTestHelper helper) {
        var provider = helper.getLevel().registryAccess();
        var item = stack();
        var stampCodec = stamps();
        setThree(item, stampCodec);
        var saved = ItemStack.parse(provider, item.save(provider)).orElseThrow();
        helper.assertValueEqual(saved.get(stampCodec), 3, "Persistent stamp");
        var buffer = new RegistryFriendlyByteBuf(Unpooled.buffer(), provider);
        try {
            ItemStack.STREAM_CODEC.encode(buffer, item);
            var decoded = ItemStack.STREAM_CODEC.decode(buffer);
            helper.assertValueEqual(decoded.get(stampCodec), 3, "Network stamp");
        } finally {
            buffer.release();
        }
        helper.succeed();
    }

    @SuppressWarnings("unchecked")
    private static void setThree(ItemStack stack, DataComponentType<?> stamp) {
        stack.set((DataComponentType<Integer>) stamp, 3);
    }
}
