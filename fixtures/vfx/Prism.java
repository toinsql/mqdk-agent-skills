package dev.mqdk.fixture.external;

import com.lowdragmc.photon.client.fx.*;
import com.lowdragmc.photon.client.gameobject.emitter.data.MaterialSetting;
import com.lowdragmc.photon.client.gameobject.emitter.data.material.TextureMaterial;
import com.lowdragmc.photon.client.gameobject.emitter.data.number.*;
import com.lowdragmc.photon.client.gameobject.emitter.data.number.curve.*;
import com.lowdragmc.photon.client.gameobject.emitter.particle.ParticleEmitter;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.core.*;
import net.minecraft.nbt.*;
import net.minecraft.resources.ResourceLocation;
import org.joml.Vector3f;

import java.io.IOException;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;

final class Prism {
    // One cubic per axis in normalized age. The tail narrows before expiration.
    record Layer(String name, String sprite, int tint, int delay, int life, int rate,
                 float height, float size, float shoulder) {
        ResourceLocation texture() {
            return ResourceLocation.withDefaultNamespace("textures/particle/" + sprite + ".png");
        }

        Curve envelope() {
            return new Curve(0, 1, 0, 1, "age", "scale",
                new ECBCurves(0, 1, .25f, 1, .6f, shoulder, 1, 0));
        }

        ParticleEmitter build() {
            var p = new ParticleEmitter();
            p.setName(name);
            p.transform().localPosition(new Vector3f(0, height, 0));
            var c = p.config;
            c.setLooping(false);
            c.setDuration(life);
            c.setStartDelay(new Constant(delay));
            c.setStartLifetime(new Constant(life));
            c.setStartColor(new Constant(tint));
            c.setStartSize(new NumberFunction3(size, size, size));
            c.setStartSpeed(new Constant(.07f));
            c.emission.setEmissionRate(new Constant(rate));
            c.sizeOverLifetime.setEnable(true);
            c.sizeOverLifetime.setSize(new NumberFunction3(envelope(), envelope(), envelope()));
            c.renderer.setMaterials(new ArrayList<>(List.of(new MaterialSetting(new TextureMaterial(texture())))));
            return p;
        }

        void check(ParticleEmitter p) {
            var c = p.config;
            if (c.isLooping() || c.getDuration() != life || !c.sizeOverLifetime.isEnable()
                || !c.sizeOverLifetime.getSize().equals(new NumberFunction3(envelope(), envelope(), envelope()))
                || !(c.renderer.getMaterials().getFirst().getMaterial() instanceof TextureMaterial mat)
                || !mat.getTexture().equals(texture())
                || ((Constant)c.getStartColor()).getNumber().intValue() != tint
                || ((Constant)c.emission.getEmissionRate()).getNumber().intValue() != rate
                || ((Constant)c.getStartDelay()).getNumber().intValue() != delay)
                throw new IllegalStateException("Photon round-trip: " + name);
        }
    }

    static FXRuntime play(ClientLevel level, BlockPos pos, Path file) throws IOException {
        var layers = List.of(
            new Layer("seed", "generic_3", 0x887747B2, 0, 6, 2, -.18f, .18f, .8f),
            new Layer("facet", "spark_2", 0xFFE1FFF7, 4, 8, 1, 0, .16f, .35f),
            new Layer("motes", "generic_3", 0x9952CABD, 7, 13, 1, .24f, .14f, .1f));
        var source = new FX();
        layers.forEach(layer -> source.getFxData().objects().add(layer.build()));
        NbtIo.writeCompressed(source.serializeNBT(RegistryAccess.EMPTY), file);
        var fx = new FX();
        fx.deserializeNBT(RegistryAccess.EMPTY, NbtIo.readCompressed(file, NbtAccounter.unlimitedHeap()));
        var objects = fx.getFxData().objects();
        if (objects.size() != layers.size()) throw new IllegalStateException("Photon layer count");
        for (int i = 0; i < layers.size(); i++) layers.get(i).check((ParticleEmitter)objects.get(i));
        var executor = new BlockEffectExecutor(fx, level, pos);
        executor.setOffset(new Vector3f(0, 1, 0));
        executor.start();
        if (!executor.getRuntime().isEmitted()) throw new IllegalStateException("Prism not emitted");
        return executor.getRuntime();
    }
}
