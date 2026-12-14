package dev.mqdk.benchmark.gates;

import java.util.List;
import net.minecraft.core.component.DataComponents;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.crafting.CraftingInput;
import net.minecraft.world.item.crafting.RecipeType;
import net.minecraft.world.item.crafting.ShapelessRecipe;
import net.minecraft.world.item.crafting.SingleRecipeInput;
import net.neoforged.fml.common.Mod;
import net.neoforged.neoforge.gametest.GameTestHolder;
import net.neoforged.neoforge.gametest.PrefixGameTestTemplate;

@Mod("mqdkbench_tests")
@GameTestHolder("mqdkbench_tests")
@PrefixGameTestTemplate(false)
public final class CampRationGate {
    private static ResourceLocation id(String path) {
        return ResourceLocation.fromNamespaceAndPath("mqdkbench", path);
    }

    private static Item item(String name) {
        return BuiltInRegistries.ITEM.getOptional(id(name)).orElseThrow();
    }

    @GameTest(template = "empty")
    public static void rawDoughIsCrafted(GameTestHelper helper) {
        var level = helper.getLevel();
        var dough = item("trail_dough");
        helper.assertTrue(new ItemStack(dough).get(DataComponents.FOOD) == null, "Dough is inedible");
        var input = CraftingInput.of(3, 1, List.of(new ItemStack(Items.WHEAT), new ItemStack(Items.CARROT), new ItemStack(Items.WHEAT)));
        var recipe = level.getRecipeManager().getRecipesFor(RecipeType.CRAFTING, input, level).stream()
            .map(holder -> holder.value()).filter(candidate -> candidate instanceof ShapelessRecipe)
            .filter(candidate -> candidate.getResultItem(level.registryAccess()).is(dough))
            .findFirst().orElseThrow();
        var result = recipe.assemble(input, level.registryAccess());
        helper.assertTrue(recipe.matches(input, level), "Two wheat and a carrot");
        helper.assertTrue(result.is(dough) && result.getCount() == 2, "Two portions");
        helper.succeed();
    }

    @GameTest(template = "empty")
    public static void campfireAndHunger(GameTestHelper helper) {
        var level = helper.getLevel();
        var input = new SingleRecipeInput(new ItemStack(item("trail_dough")));
        var ration = item("camp_ration");
        var recipe = level.getRecipeManager().getRecipesFor(RecipeType.CAMPFIRE_COOKING, input, level).stream()
            .map(holder -> holder.value()).filter(candidate -> candidate.getResultItem(level.registryAccess()).is(ration))
            .findFirst().orElseThrow();
        var result = recipe.assemble(input, level.registryAccess());
        helper.assertTrue(recipe.matches(input, level) && result.is(ration) && result.getCount() == 1, "Campfire input and output");
        helper.assertValueEqual(recipe.getCookingTime(), 300, "Cook duration");
        var food = result.get(DataComponents.FOOD);
        helper.assertTrue(food != null && food.nutrition() == 4 && !food.canAlwaysEat(), "Hunger and satiety");
        helper.succeed();
    }
}
