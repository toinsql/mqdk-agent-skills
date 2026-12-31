package dev.mqdk.fixture.external;

import com.lowdragmc.photon.client.fx.FXRuntime;
import net.minecraft.client.Minecraft;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.*;
import net.minecraft.world.level.block.*;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.*;
import org.joml.Vector3f;

import java.io.IOException;
import java.nio.file.*;
import java.util.Arrays;

@EventBusSubscriber(modid = "mqdkexternal", value = Dist.CLIENT)
public final class Stage {
    static final BlockPos POS = new BlockPos(0, 80, 4);
    static final DustParticleOptions ICE = new DustParticleOptions(new Vector3f(.41f,.85f,1), .65f);
    static final DustParticleOptions SUN = new DustParticleOptions(new Vector3f(1,.68f,.24f), .55f);
    static ClientLevel world;
    static Block last;
    static FXRuntime prism;
    static int age;
    static final long[] frames = new long[8192];
    static int count;
    static long previous;

    @SubscribeEvent
    public static void frame(RenderFrameEvent.Post event) {
        if (last != Blocks.BLACK_CONCRETE && last != Blocks.WHITE_CONCRETE) return;
        long now = System.nanoTime();
        if (previous != 0 && count < frames.length) frames[count++] = now - previous;
        previous = now;
    }

    static void trace(String text) throws IOException {
        Files.writeString(Minecraft.getInstance().gameDirectory.toPath().resolve("mqdk-external/stage.csv"),
            world.getGameTime() + "," + text + "\n", StandardOpenOption.CREATE, StandardOpenOption.APPEND);
    }

    @SubscribeEvent
    public static void tick(ClientTickEvent.Post event) throws IOException {
        var mc = Minecraft.getInstance();
        if (world != mc.level) {
            if (prism != null) prism.destroy(true);
            prism = null;
            world = mc.level;
            last = null;
            previous = count = 0;
        }
        if (world == null || mc.isPaused()) return;
        Block marker = world.getBlockState(POS).getBlock();
        if (marker == Blocks.STONE) {
            Block control = world.getBlockState(POS.below()).getBlock();
            if (control == Blocks.BLACK_CONCRETE || control == Blocks.WHITE_CONCRETE) marker = control;
        }
        if (last != marker) {
            if (count > 0) {
                Arrays.sort(frames, 0, count);
                trace("frames," + last + "," + count + "," + frames[count/2] + "," + frames[(count*95-1)/100]);
                previous = count = 0;
            }
            if (prism != null) {
                prism.destroy(true);
                trace("destroy," + prism.isDestroyed());
                prism = null;
            }
            last = marker;
            age = 0;
            trace("marker," + marker);
            if (marker == Blocks.BARRIER) {
                trace("rejected,no-emission");
            } else if (marker == Blocks.AMETHYST_BLOCK) {
                prism = Prism.play(world, POS, mc.gameDirectory.toPath().resolve("mqdk-external/prism.fx"));
                trace("prism,emitted");
            }
        }
        if (age >= 120) return;
        int t = age++;
        if (marker == Blocks.MUD && t < 4) {
            if (t == 0) emit(ParticleTypes.POOF, 0, 0, 0, 0, .025, 0);
            for (int i = 0; i < 5; i++) {
                double a = 1.25*i + t*.4;
                emit(new BlockParticleOption(ParticleTypes.BLOCK, Blocks.MUD.defaultBlockState()),
                    .22*Math.cos(a), -.36, .22*Math.sin(a), .18*Math.cos(a), .12, .18*Math.sin(a));
            }
        } else if (marker == Blocks.BLUE_ICE && t < 22) {
            for (int i = 0; i < 2; i++) {
                double a = t*.42 + i*Math.PI, r = .65*(1-t/22.);
                emit(ICE, r*Math.cos(a), t*.052-.4, r*Math.sin(a), 0, 0, 0);
            }
            if (t == 21) emit(ParticleTypes.FIREWORK, 0, .72, 0, 0, .05, 0);
        } else if (marker == Blocks.LIGHTNING_ROD && t < 14) {
            for (int i = 0; i < 4; i++) {
                double u = (4*t+i)/56.;
                emit(SUN, 2.6*u-1.3, .05+.5*Math.sin(Math.PI*u), 0, 0, 0, 0);
            }
            if (t == 13) emit(ParticleTypes.ELECTRIC_SPARK, 1.3, .05, 0, .1, 0, 0);
        } else if (marker == Blocks.WHITE_CONCRETE) {
            for (int i = 0; i < 8; i++) {
                double a = i*Math.PI/4 + t*.12;
                emit(ICE, Math.cos(a), .05, Math.sin(a), 0, 0, 0);
            }
        }
    }

    static void emit(ParticleOptions type, double x, double y, double z, double dx, double dy, double dz) {
        world.addParticle(type, .5+x, 81.5+y, 4.5+z, dx, dy, dz);
    }
}
