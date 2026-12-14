package dev.mqdk.artlab;

import com.mojang.blaze3d.platform.InputConstants;
import net.minecraft.client.KeyMapping;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.particle.FlameParticle;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.Items;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.fml.common.Mod;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import net.neoforged.neoforge.client.event.RegisterKeyMappingsEvent;
import net.neoforged.neoforge.client.event.RegisterParticleProvidersEvent;
import org.lwjgl.glfw.GLFW;

@Mod(value = VisualLab.ID, dist = Dist.CLIENT)
public final class VisualClient {
    private static final KeyMapping PREVIEW =
        new KeyMapping("key.mqdkart.preview", InputConstants.Type.KEYSYM, GLFW.GLFW_KEY_F6, "key.categories.mqdkart");

    public VisualClient(IEventBus bus) {
        bus.addListener((RegisterKeyMappingsEvent event) -> event.register(PREVIEW));
        bus.addListener((RegisterParticleProvidersEvent event) ->
            event.registerSpriteSet(VisualLab.GLINT.get(), FlameParticle.Provider::new));

    }

    @EventBusSubscriber(modid = VisualLab.ID, value = Dist.CLIENT)
    public static final class GameEvents {
        @SubscribeEvent
        public static void tick(ClientTickEvent.Post event) {
            Minecraft client = Minecraft.getInstance();
            while (PREVIEW.consumeClick()) {
                if (client.player != null && client.screen == null) {
                    client.setScreen(new SampleScreen());
                }
            }
        }
    }

    private static final class SampleScreen extends Screen {
        private SampleScreen() {
            super(Component.translatable("screen.mqdkart.compare"));
        }

        @Override
        public void render(GuiGraphics gui, int mouseX, int mouseY, float partialTick) {
            super.render(gui, mouseX, mouseY, partialTick);
            int left = (width - 176) / 2;
            int top = (height - 90) / 2;
            gui.fill(left, top, left + 176, top + 90, 0xff373737);
            gui.fill(left + 1, top + 1, left + 175, top + 89, 0xffc6c6c6);
            gui.fill(left + 1, top + 1, left + 175, top + 2, 0xffffffff);
            gui.fill(left + 1, top + 2, left + 2, top + 89, 0xffffffff);
            gui.drawString(font, title, left + 8, top + 8, 0xff404040, false);
            int i = 0;
            for (var item : new net.minecraft.world.item.Item[] {Items.IRON_INGOT, VisualLab.ALLOY.get(), Items.COPPER_INGOT}) {
                int x = left + 36 + 44 * i++;
                gui.fill(x - 1, top + 34, x + 17, top + 52, 0xff8b8b8b);
                gui.fill(x - 1, top + 34, x + 17, top + 35, 0xff373737);
                gui.fill(x - 1, top + 34, x, top + 52, 0xff373737);
                gui.fill(x - 1, top + 51, x + 17, top + 52, 0xffffffff);
                gui.fill(x + 16, top + 35, x + 17, top + 52, 0xffffffff);
                gui.renderItem(item.getDefaultInstance(), x, top + 35);
                if (mouseX >= x && mouseX < x + 16 && mouseY >= top + 35 && mouseY < top + 51) {
                    gui.renderTooltip(font, item.getDefaultInstance(), mouseX, mouseY);
                }
            }
            gui.drawString(font, Component.translatable("screen.mqdkart.scale"), left + 8, top + 68, 0xff404040, false);
        }

        @Override
        public boolean keyPressed(int key, int scanCode, int modifiers) {
            if (key == GLFW.GLFW_KEY_1 || key == GLFW.GLFW_KEY_2) {
                minecraft.options.guiScale().set(key == GLFW.GLFW_KEY_1 ? 1 : 2);
                minecraft.resizeDisplay();
                return true;
            }
            return super.keyPressed(key, scanCode, modifiers);
        }

        @Override
        public boolean isPauseScreen() {
            return false;
        }
    }
}
