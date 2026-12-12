package dev.mqdk.benchmark;

import net.minecraft.data.recipes.RecipeCategory;
import net.minecraft.data.recipes.RecipeOutput;
import net.minecraft.data.recipes.RecipeProvider;
import net.minecraft.data.recipes.ShapedRecipeBuilder;
import net.minecraft.data.recipes.ShapelessRecipeBuilder;
import net.minecraft.data.recipes.SimpleCookingRecipeBuilder;
import net.minecraft.data.recipes.SingleItemRecipeBuilder;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.crafting.Ingredient;
import net.minecraft.world.level.ItemLike;
import net.neoforged.neoforge.data.event.GatherDataEvent;
import net.minecraft.core.registries.BuiltInRegistries;

final class PilotData extends RecipeProvider {
    private PilotData(GatherDataEvent event) {
        super(event.getGenerator().getPackOutput(), event.getLookupProvider());
    }

    static void register(GatherDataEvent event) {
        event.getGenerator().addProvider(event.includeServer(), new PilotData(event));
    }

    @Override protected void buildRecipes(RecipeOutput output) {
        ShapedRecipeBuilder.shaped(RecipeCategory.MISC, BenchmarkMod.PRESS)
            .pattern("C C").pattern("CCC").pattern("SSS")
            .define('C', Items.COPPER_INGOT).define('S', Items.OAK_SLAB)
            .unlockedBy("has_copper", has(Items.COPPER_INGOT)).save(output);
        ShapelessRecipeBuilder.shapeless(RecipeCategory.MISC, BenchmarkMod.METAL, 2)
            .requires(Items.COPPER_INGOT, 2).requires(Items.IRON_INGOT).requires(BenchmarkMod.PULP)
            .unlockedBy("has_pulp", has(BenchmarkMod.PULP)).save(output);
        ShapelessRecipeBuilder.shapeless(RecipeCategory.MISC, BenchmarkMod.SEEDS)
            .requires(BenchmarkMod.REED_HEAD).unlockedBy("has_head", has(BenchmarkMod.REED_HEAD)).save(output);
        SimpleCookingRecipeBuilder.campfireCooking(Ingredient.of(BenchmarkMod.PULP), RecipeCategory.FOOD,
            BenchmarkMod.CAKE, 0.2F, 300).unlockedBy("has_pulp", has(BenchmarkMod.PULP)).save(output);
        ShapelessRecipeBuilder.shapeless(RecipeCategory.BUILDING_BLOCKS, BenchmarkMod.TILE, 4)
            .requires(Items.MUD_BRICKS, 4).requires(BenchmarkMod.PULP)
            .unlockedBy("has_pulp", has(BenchmarkMod.PULP)).save(output);
        masonry(output, BenchmarkMod.SLAB, 2, "silt_slab");
        masonry(output, BenchmarkMod.STAIRS, 1, "silt_stairs");
        ShapelessRecipeBuilder.shapeless(RecipeCategory.TOOLS, BenchmarkMod.STRIDER)
            .requires(BenchmarkMod.METAL, 2).requires(Items.LEATHER_BOOTS)
            .unlockedBy("has_metal", has(BenchmarkMod.METAL)).save(output);
        tool(output, "bronze_axe", "MM", "MS", " S");
        tool(output, "bronze_pickaxe", "MMM", " S ", " S ");
        tool(output, "bronze_shovel", "M", "S", "S");
        tool(output, "bronze_hoe", "MM", " S", " S");
        tool(output, "bronze_sword", "M", "M", "S");
    }

    private static void tool(RecipeOutput output, String name, String... rows) {
        var builder = ShapedRecipeBuilder.shaped(RecipeCategory.TOOLS, BuiltInRegistries.ITEM.get(BenchmarkMod.id(name)));
        for (String row : rows) builder.pattern(row);
        builder.define('M', BenchmarkMod.METAL).define('S', Items.STICK)
            .unlockedBy("has_metal", has(BenchmarkMod.METAL)).save(output);
    }

    private static void masonry(RecipeOutput output, ItemLike result, int count, String name) {
        SingleItemRecipeBuilder.stonecutting(Ingredient.of(BenchmarkMod.TILE), RecipeCategory.BUILDING_BLOCKS, result, count)
            .unlockedBy("has_bricks", has(BenchmarkMod.TILE)).save(output, BenchmarkMod.id(name));
    }
}
