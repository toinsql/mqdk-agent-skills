package dev.mqdk.fixture.external;

import net.minecraft.client.renderer.BlockEntityWithoutLevelRenderer;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResultHolder;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.registries.DeferredRegister;
import software.bernie.geckolib.animatable.GeoItem;
import software.bernie.geckolib.animatable.client.GeoRenderProvider;
import software.bernie.geckolib.animatable.instance.AnimatableInstanceCache;
import software.bernie.geckolib.animation.AnimatableManager;
import software.bernie.geckolib.animation.AnimationController;
import software.bernie.geckolib.animation.PlayState;
import software.bernie.geckolib.animation.RawAnimation;
import software.bernie.geckolib.model.GeoModel;
import software.bernie.geckolib.renderer.GeoItemRenderer;
import software.bernie.geckolib.util.GeckoLibUtil;

import java.util.function.Consumer;

final class OrbitGauge extends Item implements GeoItem {
    private static final String CLIP = "animation.mqdkexternal.orbit";
    private final AnimatableInstanceCache cache = GeckoLibUtil.createInstanceCache(this);

    static void register(IEventBus bus) {
        var items = DeferredRegister.createItems("mqdkexternal");
        items.register("orbit_gauge", () -> new OrbitGauge(new Properties().stacksTo(1)));
        items.register(bus);
    }

    private OrbitGauge(Properties properties) {
        super(properties);
        GeoItem.registerSyncedAnimatable(this);
    }

    @Override public InteractionResultHolder<ItemStack> use(Level level, Player player, InteractionHand hand) {
        ItemStack stack = player.getItemInHand(hand);
        if (level instanceof ServerLevel server) {
            triggerAnim(player, GeoItem.getOrAssignId(stack, server), "gauge", "cycle");
        }
        return InteractionResultHolder.sidedSuccess(stack, level.isClientSide);
    }

    @Override public void registerControllers(AnimatableManager.ControllerRegistrar controllers) {
        controllers.add(new AnimationController<>(this, "gauge", state -> PlayState.STOP)
            .triggerableAnim("cycle", RawAnimation.begin().thenPlay(CLIP)));
    }

    @Override public AnimatableInstanceCache getAnimatableInstanceCache() {
        return cache;
    }

    @Override public void createGeoRenderer(Consumer<GeoRenderProvider> consumer) {
        consumer.accept(new GeoRenderProvider() {
            private BlockEntityWithoutLevelRenderer renderer;

            @Override public BlockEntityWithoutLevelRenderer getGeoItemRenderer() {
                if (renderer == null) {
                    renderer = new GeoItemRenderer<>(new GaugeModel());
                }
                return renderer;
            }
        });
    }

    private static final class GaugeModel extends GeoModel<OrbitGauge> {
        @Override public ResourceLocation getModelResource(OrbitGauge item) {
            return ResourceLocation.fromNamespaceAndPath("mqdkexternal", "geo/orbit.geo.json");
        }

        @Override public ResourceLocation getAnimationResource(OrbitGauge item) {
            return ResourceLocation.fromNamespaceAndPath("mqdkexternal", "animations/orbit.animation.json");
        }

        @Override public ResourceLocation getTextureResource(OrbitGauge item) {
            return ResourceLocation.fromNamespaceAndPath("mqdkexternal", "textures/item/orbit_gauge.png");
        }
    }
}
