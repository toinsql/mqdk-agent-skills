package dev.mqdk.artlab;

import com.mojang.math.Axis;
import net.minecraft.client.Minecraft;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.model.geom.PartPose;
import net.minecraft.client.model.geom.builders.*;
import net.minecraft.client.renderer.*;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.core.BlockPos;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.level.block.Blocks;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.RenderGuiEvent;

@EventBusSubscriber(modid = "mqdkart", value = Dist.CLIENT)
public final class RigBench {
    record Track(ModelPart part, char axis, float[] keys) {
        void sample(float tick, float weight) {
            int i = 2;
            while (tick > keys[i] && i < keys.length - 2) i += 2;
            float t = (tick - keys[i-2]) / (keys[i] - keys[i-2]);
            float r = (float)Math.toRadians(keys[i-1] + t * (keys[i+1] - keys[i-1])) * weight;
            if (axis == 'x') part.xRot = r;
            else part.zRot = r;
        }
    }

    record Rig(ModelPart root, String id, Track... tracks) {}
    // GENERATED
    private static final Rig[] rigs = {reedling(), semaphore()};
    private static final BlockPos control = new BlockPos(0,79,0);
    private static long nanos;
    private static int frames;
    private static boolean fading;
    private static float start, frozen;
    private static Object previous;

    @SubscribeEvent
    public static void render(RenderGuiEvent.Post event) {
        var mc = Minecraft.getInstance();
        if (mc.level == null || mc.player == null) { previous = null; return; }
        var block = mc.level.getBlockState(control).getBlock();
        if (block != Blocks.GOLD_BLOCK && block != Blocks.COAL_BLOCK && block != Blocks.IRON_BLOCK
            && block != Blocks.COPPER_BLOCK && block != Blocks.LAPIS_BLOCK && block != Blocks.EMERALD_BLOCK) {
            previous = null;
            return;
        }
        float now = mc.player.tickCount + event.getPartialTick().getGameTimeDeltaPartialTick(false);
        if (previous != block) {
            start = now;
            previous = block;
            fading = block == Blocks.COAL_BLOCK;
        }
        float elapsed = now - start;
        if (!fading) frozen = block == Blocks.GOLD_BLOCK ? elapsed % 40 :
            block == Blocks.COPPER_BLOCK ? 12 : block == Blocks.LAPIS_BLOCK ? 4 :
            block == Blocks.EMERALD_BLOCK ? 24 : 0;
        float t = fading ? Math.min(1, elapsed / 8) : 0;
        float weight = 1 - t*t*(3-2*t);
        var gui = event.getGuiGraphics();
        int w = gui.guiWidth(), h = gui.guiHeight();
        float unit = Math.min(w/54f, h/35f);
        gui.pose().pushPose();
        gui.pose().translate(0,0,300);
        gui.fill(0,0,w,h,0xff263440);
        gui.drawString(mc.font,"MQDK   /   UV TEST    t=" + (int)frozen + "   blend=" + Math.round(100*weight) + "%",8,7,0xfff3d49e);
        gui.flush();
        long before = System.nanoTime();
        for (int i=0;i<2;i++) {
            var rig = rigs[i];
            for (var track : rig.tracks) track.sample(frozen,weight);
            var pose = gui.pose();
            pose.pushPose();
            pose.translate(w*(i==0 ? .24f : .70f), h*.76f, 150);
            pose.scale(unit*16,unit*16,unit*16);
            pose.mulPose(Axis.XP.rotationDegrees(12));
            pose.mulPose(Axis.YP.rotationDegrees(i==0 ? 122 : 160));
            var texture = ResourceLocation.fromNamespaceAndPath("mqdkart","textures/rig/"+rig.id+".png");
            rig.root.render(pose, gui.bufferSource().getBuffer(RenderType.entityCutout(texture)),
                LightTexture.FULL_BRIGHT, OverlayTexture.NO_OVERLAY);
            pose.popPose();
        }
        gui.flush();
        gui.pose().popPose();
        nanos += System.nanoTime() - before;
        if (++frames == 120) {
            System.out.println("MQDK rig pair ns/frame " + nanos / frames + " fps " + mc.getFps());
            frames = 0;
            nanos = 0;
        }
    }
}
