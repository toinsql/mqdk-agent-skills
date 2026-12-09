"""Regenerate original lab assets or create an editable comparison pack."""

import argparse
import json
import math
import struct
import subprocess
import tempfile
import wave
from pathlib import Path

from PIL import Image

from pixel_art import ITEM_COLORS, alloy_sprite, glint_sprite, lamp_frames, metal_panel

HERE = Path(__file__).resolve().parent
ID = "mqdkart"


def dump(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def png(path, image):
    path.parent.mkdir(parents=True, exist_ok=True)
    image.save(path)


def textures(assets):
    png(assets / "textures/item/alloy.png", alloy_sprite("guided"))
    panel = metal_panel()
    png(assets / "textures/block/alloy_panel.png", panel)
    frames = lamp_frames(panel)
    strip = Image.new("RGBA", (16, 16 * len(frames)))
    for i, frame in enumerate(frames):
        strip.paste(frame, (0, 16 * i))
    png(assets / "textures/block/alloy_lamp.png", strip)
    dump(assets / "textures/block/alloy_lamp.png.mcmeta",
         {"animation": {"frametime": 5, "frames": [0, 1, {"index": 2, "time": 10}, 1]}})
    png(assets / "textures/particle/glint.png", glint_sprite())


def chime(assets, ffmpeg):
    target = assets / "sounds/chime.ogg"
    target.parent.mkdir(parents=True, exist_ok=True)
    rate = 22050
    with tempfile.TemporaryDirectory() as folder:
        wav = Path(folder) / "chime.wav"
        with wave.open(str(wav), "wb") as sound:
            sound.setparams((1, 2, rate, 0, "NONE", "not compressed"))
            samples = []
            for i in range(int(rate * .4)):
                t = i / rate
                envelope = min(t / .01, 1) * math.exp(-12 * t)
                value = (math.sin(2 * math.pi * 587 * t) + .33 * math.sin(2 * math.pi * 880 * t))
                samples.append(int(11000 * envelope * value))
            sound.writeframes(struct.pack(f"<{len(samples)}h", *samples))
        subprocess.run([ffmpeg, "-v", "error", "-y", "-i", str(wav), "-c:a", "libvorbis",
                        "-q:a", "4", str(target)], check=True)


def samples(root, ffmpeg):
    assets = root / "assets" / ID
    data = root / "data" / ID
    textures(assets)
    chime(assets, ffmpeg)
    dump(assets / "models/item/alloy.json",
         {"parent": "minecraft:item/generated", "textures": {"layer0": f"{ID}:item/alloy"}})
    for name in ("alloy_panel", "alloy_lamp"):
        model = f"{ID}:block/{name}"
        dump(assets / f"blockstates/{name}.json", {"variants": {"": {"model": model}}})
        dump(assets / f"models/item/{name}.json", {"parent": model})
        dump(data / f"loot_table/blocks/{name}.json", {"type": "minecraft:block", "pools": [
            {"rolls": 1, "entries": [{"type": "minecraft:item", "name": f"{ID}:{name}"}],
             "conditions": [{"condition": "minecraft:survives_explosion"}]},
        ]})
    dump(assets / "models/block/alloy_panel.json",
         {"parent": "minecraft:block/cube_all", "textures": {"all": f"{ID}:block/alloy_panel"}})
    dump(assets / "models/block/alloy_lamp.json",
         {"parent": "minecraft:block/cube_bottom_top", "textures": {
             "top": f"{ID}:block/alloy_panel", "bottom": f"{ID}:block/alloy_panel", "side": f"{ID}:block/alloy_lamp"}})
    dump(assets / "particles/glint.json", {"textures": [f"{ID}:glint"]})
    dump(assets / "atlases/review.json", {"sources": [{"type": "single", "resource": f"{ID}:block/alloy_panel"}]})
    dump(assets / "sounds.json", {"chime": {"subtitle": "subtitles.mqdkart.chime", "sounds": [f"{ID}:chime"]}})
    lines = {
        "en_us": ["Alloy sample", "Alloy panel", "Alloy lamp", "Compare with vanilla", "Open comparison",
                  "MQDK Visual Lab", "Alloy chimes", "1 / 2  GUI scale"],
        "pt_br": ["Amostra de liga", "Painel de liga", "Lâmpada de liga", "Comparar com vanilla", "Abrir comparação",
                  "Laboratório visual MQDK", "Liga ressoa", "1 / 2  Escala da interface"],
    }
    keys = ["item.mqdkart.alloy", "block.mqdkart.alloy_panel", "block.mqdkart.alloy_lamp",
            "screen.mqdkart.compare", "key.mqdkart.preview", "key.categories.mqdkart", "subtitles.mqdkart.chime",
            "screen.mqdkart.scale"]
    for locale, words in lines.items():
        dump(assets / f"lang/{locale}.json", dict(zip(keys, words)))
    dump(data / "recipe/alloy.json", {"type": "minecraft:crafting_shapeless",
                                     "ingredients": [{"item": "minecraft:copper_ingot"},
                                                     {"item": "minecraft:iron_ingot"}],
                                     "result": {"id": f"{ID}:alloy", "count": 1}})
    dump(data / "recipe/alloy_baseline.json", {"type": "minecraft:crafting_shapeless",
                                              "ingredients": [{"item": "minecraft:iron_ingot"}]
                                              + [{"item": "minecraft:copper_ingot"}] * 3,
                                              "result": {"id": f"{ID}:alloy", "count": 1}})
    dump(data / "tags/item/alloy_samples.json", {"values": [f"{ID}:alloy", "minecraft:copper_ingot"]})


def overlay(path, variant):
    dump(path / "pack.mcmeta", {"pack": {"pack_format": 34, "description": "MQDK comparison overlay"}})
    png(path / f"assets/{ID}/textures/item/alloy.png", alloy_sprite(variant))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="mode", required=True)
    src = sub.add_parser("mod")
    src.add_argument("--ffmpeg", default="ffmpeg")
    sub.add_parser("textures", help="regenerate only the lab's PNGs and their animation metadata")
    pack = sub.add_parser("pack")
    pack.add_argument("path", type=Path)
    pack.add_argument("variant", choices=ITEM_COLORS)
    prepare = sub.add_parser("prepare", help="create a new isolated client directory for the A/B review")
    prepare.add_argument("path", type=Path)
    args = parser.parse_args()
    if args.mode == "mod":
        samples(HERE / "src/main/resources", args.ffmpeg)
    elif args.mode == "textures":
        textures(HERE / f"src/main/resources/assets/{ID}")
    elif args.mode == "prepare":
        args.path.mkdir(parents=True, exist_ok=False)
        overlay(args.path / "resourcepacks/mqdk-review", "baseline")
        (args.path / "options.txt").write_text(
            'resourcePacks:["mod_resources","file/mqdk-review"]\nincompatibleResourcePacks:[]\n'
            'guiScale:0\nbobView:false\npauseOnLostFocus:false\nrenderDistance:8\n'
            'simulationDistance:5\nenableVsync:false\nmaxFps:60\nfov:0.0\nlang:en_us\n',
            encoding="utf-8")
        (args.path / "mqdk-art-review").write_text("mqdkart-review-v1\n", encoding="utf-8")
    else:
        overlay(args.path, args.variant)


if __name__ == "__main__":
    main()

