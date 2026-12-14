package dev.mqdk.examples;

import net.minecraft.client.KeyMapping;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.RegisterKeyMappingsEvent;
import org.lwjgl.glfw.GLFW;

/** An unbound shortcut registered only on the physical client. */
@EventBusSubscriber(modid = "mqdkfixture", bus = EventBusSubscriber.Bus.MOD, value = Dist.CLIENT)
public final class ClientKeyExample {
    private ClientKeyExample() {}

    @SubscribeEvent
    public static void register(RegisterKeyMappingsEvent event) {
        event.register(new KeyMapping("key.mqdkfixture.example", GLFW.GLFW_KEY_UNKNOWN, "key.categories.misc"));
    }
}
