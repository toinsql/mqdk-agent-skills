package dev.mqdk.benchmark;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.screens.inventory.AbstractContainerScreen;
import net.minecraft.client.gui.components.Tooltip;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.client.particle.Particle;
import net.minecraft.client.particle.ParticleProvider;
import net.minecraft.client.particle.ParticleRenderType;
import net.minecraft.client.particle.SpriteSet;
import net.minecraft.client.particle.TextureSheetParticle;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.blockentity.BlockEntityRenderer;
import net.minecraft.client.renderer.entity.RabbitRenderer;
import net.minecraft.core.particles.SimpleParticleType;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.animal.Rabbit;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.item.ItemDisplayContext;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.EntityRenderersEvent;
import net.neoforged.neoforge.client.event.RegisterMenuScreensEvent;
import net.neoforged.neoforge.client.event.RegisterParticleProvidersEvent;
import net.neoforged.neoforge.network.PacketDistributor;

@EventBusSubscriber(modid = BenchmarkMod.ID, value = Dist.CLIENT)
public final class PilotClient {
    private static final ResourceLocation PANEL = BenchmarkMod.id("textures/gui/reed_press.png");

    @SubscribeEvent public static void screens(RegisterMenuScreensEvent event) {
        event.register(BenchmarkMod.PRESS_MENU.get(), PressScreen::new);
    }

    @SubscribeEvent public static void renderers(EntityRenderersEvent.RegisterRenderers event) {
        event.registerEntityRenderer(BenchmarkMod.HARE.get(), context -> new RabbitRenderer(context) {
            @Override public ResourceLocation getTextureLocation(Rabbit rabbit) {
                return BenchmarkMod.id("textures/entity/marsh_hare.png");
            }
        });
        event.registerBlockEntityRenderer(BenchmarkMod.PRESS_STATE.get(), context -> new Rotor());
    }

    @SubscribeEvent public static void particles(RegisterParticleProvidersEvent event) {
        event.registerSpriteSet(BenchmarkMod.CHAFF.get(), ChaffProvider::new);
    }

    static final class PressScreen extends AbstractContainerScreen<ReedMenu> {
        private Button start;
        private final Tooltip preview = Tooltip.create(Component.translatable("screen.mqdkbench.press.preview"));
        private int pendingTicks;

        PressScreen(ReedMenu menu, Inventory inventory, Component title) { super(menu, inventory, title); }

        @Override protected void init() {
            super.init();
            start = addRenderableWidget(Button.builder(Component.translatable("screen.mqdkbench.press"),
                button -> {
                    button.active = false;
                    button.setTooltip(null);
                    pendingTicks = 20;
                    PacketDistributor.sendToServer(new PressAction(menu.containerId));
                })
                .bounds(leftPos + 61, topPos + 58, 54, 18).build());
            start.setTooltipDelay(java.time.Duration.ofMillis(400));
            updateButton();
        }

        @Override protected void containerTick() {
            super.containerTick();
            if (menu.remaining() > 0) pendingTicks = 0;
            else if (pendingTicks > 0) pendingTicks--;
            updateButton();
        }

        private void updateButton() {
            start.active = pendingTicks == 0 && menu.remaining() == 0 && menu.getSlot(0).getItem().is(BenchmarkMod.REED_HEAD.get())
                && ReedPress.hasOutputRoom(menu.getSlot(1).getItem());
            if (start.active != (start.getTooltip() != null)) {
                start.setTooltip(start.active ? preview : null);
            }
        }

        @Override protected void renderLabels(GuiGraphics graphics, int x, int y) {
            super.renderLabels(graphics, x, y);
            var output = menu.getSlot(1).getItem();
            String state;
            if (menu.remaining() > 0) {
                state = "working";
            } else if (pendingTicks > 0) {
                state = "pending";
            } else if (!ReedPress.hasOutputRoom(output)) {
                state = "blocked";
            } else if (!output.isEmpty()) {
                state = "collect";
            } else {
                state = start.active ? "ready" : "input";
            }
            graphics.drawString(font, Component.translatable("screen.mqdkbench.press." + state), 8, 18, 0x404040, false);
        }

        @Override public void render(GuiGraphics graphics, int x, int y, float partial) {
            super.render(graphics, x, y, partial);
            renderTooltip(graphics, x, y);
        }

        @Override protected void renderBg(GuiGraphics graphics, float partial, int x, int y) {
            graphics.blit(PANEL, leftPos, topPos, 0, 0, imageWidth, imageHeight, 176, 181);
            int remaining = menu.remaining();
            int filled = remaining > 0 ? (ReedPress.CYCLE - remaining) * 27 / ReedPress.CYCLE : 0;
            if (filled > 0) {
                graphics.blit(PANEL, leftPos + 74, topPos + 36, 0, 166, filled, 15, 176, 181);
            }
        }
    }

    private static final class Rotor implements BlockEntityRenderer<ReedPress.State> {
        private net.minecraft.world.item.ItemStack display;

        @Override public void render(ReedPress.State press, float partial, PoseStack pose,
                                     MultiBufferSource buffers, int light, int overlay) {
            if (!press.getBlockState().getValue(ReedPress.ACTIVE) || press.getLevel() == null) return;
            if (display == null) display = BenchmarkMod.METAL.toStack();
            pose.pushPose();
            pose.translate(0.5, 1.09, 0.5);
            pose.mulPose(Axis.YP.rotationDegrees((press.getLevel().getGameTime() % 80 + partial) * 9));
            pose.scale(0.65F, 0.65F, 0.65F);
            Minecraft.getInstance().getItemRenderer().renderStatic(display,
                ItemDisplayContext.FIXED, light, overlay, pose, buffers, press.getLevel(), 0);
            pose.popPose();
        }
    }

    private record ChaffProvider(SpriteSet sprites) implements ParticleProvider<SimpleParticleType> {
        @Override public Particle createParticle(SimpleParticleType type, ClientLevel level,
                                                 double x, double y, double z, double xd, double yd, double zd) {
            return new Chaff(level, x, y, z, xd, yd, zd, sprites);
        }
    }

    private static final class Chaff extends TextureSheetParticle {
        Chaff(ClientLevel level, double x, double y, double z, double xd, double yd, double zd, SpriteSet sprites) {
            super(level, x, y, z);
            setParticleSpeed(xd, yd + 0.04, zd);
            this.gravity = 0.16F;
            this.quadSize = 0.10F;
            this.lifetime = 14;
            pickSprite(sprites);
        }

        @Override public ParticleRenderType getRenderType() { return ParticleRenderType.PARTICLE_SHEET_OPAQUE; }
    }
}
