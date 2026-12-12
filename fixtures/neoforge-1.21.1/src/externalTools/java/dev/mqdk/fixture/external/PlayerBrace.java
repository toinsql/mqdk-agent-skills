package dev.mqdk.fixture.external;

import com.zigythebird.playeranim.animation.PlayerAnimResources;
import com.zigythebird.playeranim.animation.PlayerAnimationController;
import com.zigythebird.playeranim.api.PlayerAnimationAccess;
import com.zigythebird.playeranim.api.PlayerAnimationFactory;
import com.zigythebird.playeranimcore.api.firstPerson.FirstPersonConfiguration;
import com.zigythebird.playeranimcore.api.firstPerson.FirstPersonMode;
import com.zigythebird.playeranimcore.enums.PlayState;
import net.minecraft.client.Minecraft;
import net.minecraft.client.player.AbstractClientPlayer;
import net.minecraft.resources.ResourceLocation;

final class PlayerBrace {
    private static final ResourceLocation LAYER = ResourceLocation.fromNamespaceAndPath("mqdkexternal", "brace");
    private static final ResourceLocation CLIP = ResourceLocation.fromNamespaceAndPath("mqdkexternal", "brace");

    static void register() {
        PlayerAnimationFactory.ANIMATION_DATA_FACTORY.registerFactory(LAYER, 50, player -> {
            var controller = new PlayerAnimationController(player, (current, data, setter) -> PlayState.STOP);
            controller.setFirstPersonMode(FirstPersonMode.THIRD_PERSON_MODEL);
            controller.setFirstPersonConfiguration(new FirstPersonConfiguration().setShowRightArm(true).setShowRightItem(true));
            return controller;
        });
    }

    static boolean loaded() {
        return PlayerAnimResources.hasAnimation(CLIP);
    }

    static boolean play(Minecraft minecraft) {
        return layer(minecraft.player).triggerAnimation(CLIP);
    }

    static void cancel(AbstractClientPlayer player) {
        layer(player).stopTriggeredAnimation();
    }

    private static PlayerAnimationController layer(AbstractClientPlayer player) {
        if (PlayerAnimationAccess.getPlayerAnimationLayer(player, LAYER) instanceof PlayerAnimationController controller) {
            return controller;
        }
        throw new IllegalStateException("PAL brace layer is missing");
    }
}
