package dev.mqdk.fixture.external;

import com.google.gson.GsonBuilder;
import com.lowdragmc.lowdraglib2.gui.ui.ModularUI;
import com.lowdragmc.lowdraglib2.gui.ui.UI;
import com.lowdragmc.lowdraglib2.gui.ui.UIElement;
import com.lowdragmc.photon.client.fx.FX;
import com.lowdragmc.photon.client.gameobject.emitter.particle.ParticleEmitter;
import com.mojang.logging.LogUtils;
import com.zigythebird.playeranimcore.animation.Animation;
import com.zigythebird.playeranimcore.loading.AnimationLoader;
import mod.azure.azurelib.common.animation.cache.AzBakedAnimationCache;
import mod.chloeprime.aaaparticles.api.client.effekseer.EffekseerEffect;
import net.minecraft.client.Minecraft;
import net.minecraft.core.RegistryAccess;
import net.minecraft.nbt.NbtAccounter;
import net.minecraft.nbt.NbtIo;
import net.minecraft.resources.ResourceLocation;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.fml.ModList;
import net.neoforged.fml.common.Mod;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import net.neoforged.neoforge.common.NeoForge;
import org.slf4j.Logger;
import software.bernie.geckolib.cache.GeckoLibCache;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.LinkedHashMap;
import java.util.Map;
import java.util.function.Supplier;

@Mod(value = "mqdkexternal", dist = Dist.CLIENT)
public final class ExternalToolProbes {
    private static final Logger LOG = LogUtils.getLogger();
    private static final ResourceLocation MODEL = id("geo/orbit.geo.json");
    private static final ResourceLocation ANIMATION = id("animations/orbit.animation.json");
    private boolean ran;

    public ExternalToolProbes() {
        NeoForge.EVENT_BUS.addListener(this::testAfterReload);
    }

    private void testAfterReload(ClientTickEvent.Post event) {
        Minecraft minecraft = Minecraft.getInstance();
        if (ran || !minecraft.isGameLoadFinished() || minecraft.getOverlay() != null) {
            return;
        }
        ran = true;
        Path root = minecraft.gameDirectory.toPath().resolve("mqdk-external");
        Map<String, Observation> evidence = new LinkedHashMap<>();
        run(evidence, "geckolib", () -> {
            require(GeckoLibCache.getBakedModels().containsKey(MODEL), "named geometry missing from cache");
            require(GeckoLibCache.getBakedAnimations().containsKey(ANIMATION), "named animation missing from cache");
            return "Baked model and keyframe clip: " + MODEL;
        });
        run(evidence, "azurelib", () -> {
            require(AzBakedAnimationCache.getInstance().getNullable(ANIMATION) != null,
                "animation missing from AzureLib cache");
            return "Baked animation: " + ANIMATION;
        });
        run(evidence, "player_animation_library", () -> {
            var gson = new GsonBuilder().registerTypeAdapter(Animation.class, new AnimationLoader()).create();
            var animation = gson.fromJson("""
                {"loop": true, "animation_length": 0.5,
                 "bones": {"rightArm": {"rotation": {
                    "0.0": [0, 0, 0], "0.25": [18, 0, 0], "0.5": [0, 0, 0]}}}}
                """, Animation.class);
            require(animation != null, "PAL returned no clip");
            return "Parsed one player clip with three keyframes";
        });
        run(evidence, "ldlib2", () -> {
            var child = new UIElement().setId("charge-marker");
            var ui = ModularUI.of(UI.of(new UIElement().addChild(child)));
            ui.init(320, 240);
            require(ui.getElementById("charge-marker") == child, "modular UI did not bind the named element");
            return "Built a ModularUI tree and resolved its named child";
        });
        run(evidence, "photon", () -> photon(root));
        run(evidence, "aaa_particles", () -> effect(minecraft, null));
        Path externalEffect = root.resolve("effekseer-import.efkefc");
        if (Files.isRegularFile(externalEffect) && ModList.get().isLoaded("aaa_particles")) {
            probe(evidence, "effekseer-import", () -> effect(minecraft, externalEffect));
        }
        if (ModList.get().isLoaded("spark")) {
            evidence.put("spark", new Observation("loaded", "Use a world scenario to sample the integrated server"));
        }
        try {
            Files.createDirectories(root);
            Files.writeString(root.resolve("report.json"),
                new GsonBuilder().setPrettyPrinting().create().toJson(evidence));
        } catch (IOException error) {
            LOG.error("Unable to write MQDK evidence", error);
        }
        if (Boolean.getBoolean("mqdk.external.autoQuit")) {
            minecraft.stop();
        }
    }

    private static String photon(Path root) {
        try {
            Files.createDirectories(root);
            Path path = root.resolve("orbit.fx");
            var source = new FX();
            source.getFxData().objects().add(new ParticleEmitter());
            NbtIo.writeCompressed(source.serializeNBT(RegistryAccess.EMPTY), path);
            var readback = new FX();
            readback.deserializeNBT(RegistryAccess.EMPTY, NbtIo.readCompressed(path, NbtAccounter.unlimitedHeap()));
            require(readback.getFxData().objects().stream().anyMatch(ParticleEmitter.class::isInstance),
                "export lost its particle emitter");
            return "Wrote and reloaded Photon FX with a particle emitter: " + path;
        } catch (IOException error) {
            throw new IllegalStateException(error);
        }
    }

    private static String effect(Minecraft minecraft, Path exported) {
        var effect = new EffekseerEffect();
        try (var data = exported != null ? Files.newInputStream(exported)
            : minecraft.getResourceManager().getResourceOrThrow(
                ResourceLocation.fromNamespaceAndPath("aaa_particles", "effeks/debug.efkefc")).open()) {
            require(effect.load(data, 1) && effect.isLoaded(), "native effect failed to load");
            return "Native Effekseer parser loaded " + (exported != null ? exported : "AAA debug effect")
                + " with " + effect.textureCount() + " texture references";
        } catch (IOException error) {
            throw new IllegalStateException(error);
        } finally {
            effect.close();
        }
    }

    private static ResourceLocation id(String path) {
        return ResourceLocation.fromNamespaceAndPath("mqdkexternal", path);
    }

    private static void require(boolean condition, String problem) {
        if (!condition) {
            throw new IllegalStateException(problem);
        }
    }

    private static void run(Map<String, Observation> output, String mod, Supplier<String> action) {
        if (!ModList.get().isLoaded(mod)) {
            output.put(mod, new Observation("absent", "Mod was not loaded"));
            return;
        }
        probe(output, mod, action);
    }

    private static void probe(Map<String, Observation> output, String mod, Supplier<String> action) {
        try {
            var result = action.get();
            output.put(mod, new Observation("pass", result));
            LOG.info("MQDK external {}: {}", mod, result);
        } catch (RuntimeException | LinkageError error) {
            output.put(mod, new Observation("fail", error.toString()));
            LOG.error("MQDK external probe failed: {}", mod, error);
        }
    }

    private record Observation(String status, String observed) {}
}
