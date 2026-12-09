package dev.mqdk.fixture.gametest;

import dev.mqdk.fixture.MqdkFixture;
import io.netty.buffer.Unpooled;
import net.minecraft.core.HolderLookup;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.network.RegistryFriendlyByteBuf;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.ItemStack;
import net.neoforged.fml.common.Mod;
import net.neoforged.neoforge.gametest.GameTestHolder;
import net.neoforged.neoforge.gametest.PrefixGameTestTemplate;

@Mod(MqdkGameTests.ID)
@GameTestHolder(MqdkGameTests.ID)
@PrefixGameTestTemplate(false)
public final class MqdkGameTests {
    public static final String ID = "mqdkgametests";

    @GameTest(template = "empty")
    public static void persistentComponent(GameTestHelper helper) {
        HolderLookup.Provider registries = helper.getLevel().registryAccess();
        ItemStack item = chargedToken();
        ItemStack decoded = ItemStack.parse(registries, item.save(registries)).orElseThrow();
        helper.assertTrue(decoded.is(MqdkFixture.TOKEN.get()), "item registry entry survived NBT");
        helper.assertTrue(Integer.valueOf(17).equals(decoded.get(MqdkFixture.CHARGE.get())),
            "component round trips through the persistent codec");
        helper.succeed();
    }

    @GameTest(template = "empty")
    public static void networkComponent(GameTestHelper helper) {
        var buffer = new RegistryFriendlyByteBuf(Unpooled.buffer(), helper.getLevel().registryAccess());
        try {
            ItemStack.STREAM_CODEC.encode(buffer, chargedToken());
            ItemStack decoded = ItemStack.STREAM_CODEC.decode(buffer);
            helper.assertTrue(decoded.is(MqdkFixture.TOKEN.get()), "item registry entry survived the wire codec");
            helper.assertTrue(Integer.valueOf(17).equals(decoded.get(MqdkFixture.CHARGE.get())),
                "component round trips through the wire codec");
            helper.assertTrue(!buffer.isReadable(), "decoder consumed the complete payload");
            helper.succeed();
        } finally {
            buffer.release();
        }
    }

    @GameTest(template = "empty")
    public static void loadedRecipeProducesRegisteredItem(GameTestHelper helper) {
        var level = helper.getLevel();
        var id = ResourceLocation.fromNamespaceAndPath(MqdkFixture.ID, "copper_token");
        var recipe = level.getRecipeManager().byKey(id).orElseThrow();
        var result = recipe.value().getResultItem(level.registryAccess());
        helper.assertTrue(result.is(MqdkFixture.TOKEN.get()) && result.getCount() == 1,
            "recipe loaded from data/mqdkfixture/recipe and yields the registered item");
        helper.succeed();
    }

    private static ItemStack chargedToken() {
        ItemStack item = MqdkFixture.TOKEN.toStack();
        item.set(MqdkFixture.CHARGE.get(), 17);
        return item;
    }
}
