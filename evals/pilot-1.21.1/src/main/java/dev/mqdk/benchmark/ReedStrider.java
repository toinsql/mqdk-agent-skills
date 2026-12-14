package dev.mqdk.benchmark;

import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResultHolder;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;

final class ReedStrider extends Item {
    ReedStrider(Properties properties) { super(properties); }

    @Override public InteractionResultHolder<ItemStack> use(Level level, Player player, InteractionHand hand) {
        var held = player.getItemInHand(hand);
        if (!StrideRules.canStride(hand == InteractionHand.MAIN_HAND, player.onGround(), player.isInWater(),
            player.getCooldowns().isOnCooldown(this))) {
            return InteractionResultHolder.fail(held);
        }
        if (level instanceof ServerLevel server) {
            var forward = Vec3.directionFromRotation(0, player.getYRot());
            player.push(forward.x * 0.36, 0.21, forward.z * 0.36);
            player.hurtMarked = true;
            player.getCooldowns().addCooldown(this, 32);
            int uses = held.getOrDefault(BenchmarkMod.STRIDES.get(), 0);
            held.set(BenchmarkMod.STRIDES.get(), StrideRules.recordStride(uses));
            held.hurtAndBreak(1, player, EquipmentSlot.MAINHAND);
            server.playSound(null, player.blockPosition(), SoundEvents.GRASS_STEP, SoundSource.PLAYERS, 0.9F, 0.8F);
            server.sendParticles(BenchmarkMod.CHAFF.get(), player.getX(), player.getY() + 0.08, player.getZ(),
                7, 0.2, 0.02, 0.2, 0.02);
        }
        return InteractionResultHolder.sidedSuccess(held, level.isClientSide);
    }
}
