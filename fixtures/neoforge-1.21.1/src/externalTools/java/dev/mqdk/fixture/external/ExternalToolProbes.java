package dev.mqdk.fixture.external;

import com.google.gson.GsonBuilder;
import com.lowdragmc.lowdraglib2.gui.ui.ModularUI;
import com.lowdragmc.lowdraglib2.gui.ui.UI;
import com.lowdragmc.lowdraglib2.gui.ui.UIElement;
import com.lowdragmc.photon.client.fx.FX;
import com.lowdragmc.photon.client.fx.BlockEffectExecutor;
import com.lowdragmc.photon.client.gameobject.emitter.particle.ParticleEmitter;
import com.lowdragmc.photon.client.gameobject.emitter.data.number.Constant;
import com.lowdragmc.photon.client.gameobject.emitter.data.number.NumberFunction3;
import com.mojang.logging.LogUtils;
import mod.azure.azurelib.common.animation.cache.AzBakedAnimationCache;
import mod.chloeprime.aaaparticles.api.client.EffectRegistry;
import mod.chloeprime.aaaparticles.api.client.effekseer.EffekseerEffect;
import net.minecraft.client.Minecraft;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.core.BlockPos;
import net.minecraft.core.RegistryAccess;
import net.minecraft.nbt.NbtAccounter;
import net.minecraft.nbt.NbtIo;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.ModList;
import net.neoforged.fml.common.Mod;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import net.neoforged.neoforge.common.NeoForge;
import org.slf4j.Logger;
import org.joml.Vector3f;
import software.bernie.geckolib.cache.GeckoLibCache;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.StandardOpenOption;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.function.Supplier;

@Mod(value = "mqdkexternal", dist = Dist.CLIENT)
public final class ExternalToolProbes {
    private static final Logger LOG = LogUtils.getLogger();
    private static final ResourceLocation MODEL = id("geo/orbit.geo.json");
    private static final ResourceLocation ANIMATION = id("animations/orbit.animation.json");
    private static final BlockPos EFFECT_MARKER = new BlockPos(0, 80, 4);
    private ClientLevel currentLevel;
    private Block lastMarker;
    private boolean ran;

    public ExternalToolProbes(IEventBus bus) {
        if (ModList.get().isLoaded("geckolib")) {
            OrbitGauge.register(bus);
        }
        if (ModList.get().isLoaded("player_animation_library")) {
            PlayerBrace.register();
        }
        NeoForge.EVENT_BUS.addListener(this::testAfterReload);
    }

    private void testAfterReload(ClientTickEvent.Post event) {
        Minecraft minecraft = Minecraft.getInstance();
        if (!minecraft.isGameLoadFinished() || minecraft.getOverlay() != null) {
            return;
        }
        if (ran) {
            replayEffects(minecraft);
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
            require(PlayerBrace.loaded(), "PAL resource loader did not register the brace clip");
            return "Loaded the original five-keyframe brace clip from player_animations";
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

    private void replayEffects(Minecraft minecraft) {
        if (currentLevel != minecraft.level) {
            currentLevel = minecraft.level;
            lastMarker = null;
        }
        if (currentLevel == null) return;
        Block marker = currentLevel.getBlockState(EFFECT_MARKER).getBlock();
        if (marker == lastMarker) return;
        var directory = minecraft.gameDirectory.toPath().resolve("mqdk-external");
        try {
            if (ModList.get().isLoaded("photon") && (marker == Blocks.REDSTONE_BLOCK || marker == Blocks.LAPIS_BLOCK)) {
                String variant = marker == Blocks.REDSTONE_BLOCK ? "orbit" : "orbit-long";
                var effect = new FX();
                effect.deserializeNBT(RegistryAccess.EMPTY, NbtIo.readCompressed(
                    directory.resolve(variant + ".fx"), NbtAccounter.unlimitedHeap()));
                var executor = new BlockEffectExecutor(effect, currentLevel, EFFECT_MARKER);
                executor.setOffset(new Vector3f(0, 0.85F, 0));
                executor.start();
                require(executor.getRuntime() != null && executor.getRuntime().isEmitted(), "Photon did not start");
                appendPlayback(directory, variant);
            } else if (ModList.get().isLoaded("aaa_particles") && (marker == Blocks.GOLD_BLOCK || marker == Blocks.IRON_BLOCK)) {
                String variant = marker == Blocks.GOLD_BLOCK ? "press_short" : "press_long";
                var holder = EffectRegistry.get(id(variant));
                require(holder != null, "AAA effect absent from resource registry: " + variant);
                var definition = holder.load().getNow(Optional.empty());
                require(definition.isPresent(), "AAA effect failed to load: " + variant);
                var emitter = definition.get().play();
                emitter.setPosition(0.5F, 81.15F, 4.5F);
                require(emitter.exists(), "AAA did not start");
                appendPlayback(directory, variant);
            } else if (minecraft.player != null && ModList.get().isLoaded("player_animation_library")) {
                if (marker == Blocks.EMERALD_BLOCK) {
                    require(PlayerBrace.play(minecraft), "PAL did not start the brace clip");
                    appendPlayback(directory, "brace");
                } else if (marker == Blocks.COAL_BLOCK) {
                    PlayerBrace.cancel(minecraft.player);
                }
            }
        } catch (IOException | RuntimeException error) {
            LOG.error("MQDK effect preview failed", error);
        }
        lastMarker = marker;
    }

    private void appendPlayback(Path directory, String variant) throws IOException {
        Files.writeString(directory.resolve(variant + ".playback"), variant + " started at client tick "
            + currentLevel.getGameTime() + "\n", StandardOpenOption.CREATE, StandardOpenOption.APPEND);
    }

    private static String photon(Path root) {
        try {
            Files.createDirectories(root);
            verifyPhoton(root.resolve("orbit.fx"), 6, 8);
            verifyPhoton(root.resolve("orbit-long.fx"), 12, 14);
            return "Wrote and reloaded two non-looping layered FX. Duration 6/12 ticks and emission 8/14.";
        } catch (IOException error) {
            throw new IllegalStateException(error);
        }
    }

    private static void verifyPhoton(Path path, int duration, int rate) throws IOException {
        var source = new FX();
        source.getFxData().objects().add(emitter("contact", duration, rate, 0xFFF9C17A, 0.12, 0, 0));
        source.getFxData().objects().add(emitter("residue", duration * 2, rate / 2, 0xFFAD7141, 0.05, 3, 0.13F));
        NbtIo.writeCompressed(source.serializeNBT(RegistryAccess.EMPTY), path);
        var readback = new FX();
        readback.deserializeNBT(RegistryAccess.EMPTY, NbtIo.readCompressed(path, NbtAccounter.unlimitedHeap()));
        List<ParticleEmitter> layers = readback.getFxData().objects().stream()
            .filter(ParticleEmitter.class::isInstance).map(ParticleEmitter.class::cast).toList();
        require(layers.size() == 2, "export lost a particle layer");
        verifyLayer(layers.get(0), duration, rate, 0);
        verifyLayer(layers.get(1), duration * 2, rate / 2, 0.13F);
    }

    private static ParticleEmitter emitter(String name, int duration, int rate, int color,
                                           double size, int delay, float height) {
        var layer = new ParticleEmitter();
        layer.setName(name);
        layer.transform().localPosition(new Vector3f(0, height, 0));
        layer.config.setDuration(duration);
        layer.config.setLooping(false);
        layer.config.setStartDelay(new Constant(delay));
        layer.config.setStartLifetime(new Constant(duration));
        layer.config.setStartColor(new Constant(color));
        layer.config.setStartSize(new NumberFunction3(size, size, size));
        layer.config.emission.setEmissionRate(new Constant(rate));
        return layer;
    }

    private static void verifyLayer(ParticleEmitter layer, int duration, int rate, float height) {
        require(!layer.config.isLooping() && layer.config.getDuration() == duration
            && layer.config.emission.getEmissionRate() instanceof Constant value && value.getNumber().intValue() == rate
            && Math.abs(layer.transform().localPosition().y - height) < 0.0001F,
            "round-trip changed the duration, rate or transform of a particle layer");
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
