"""Export the pilot's original texels, models, loot, exploration site and press sound."""

import argparse
import json
import math
import subprocess
import sys
import tempfile
import wave
from pathlib import Path
from struct import pack

import nbtlib
from pixel_art import OBJECTS, TOOLS, brick, chaff, hare, item as item_sprite, press_face, press_gui, sprout


ID = "mqdkbench"
MEDIA = Path(__file__).resolve().parents[2] / ".agents/skills/mc-asset-craft/scripts/media.py"
def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def place_ruin(data):
    palette = [
        ("minecraft:air", {}),
        (f"{ID}:silt_bricks", {}),
        ("minecraft:mud_bricks", {}),
        ("minecraft:barrel", {"facing": "up", "open": "false"}),
        ("minecraft:weathered_cut_copper", {}),
    ]
    blocks = []
    for y in range(4):
        for z in range(6):
            for x in range(5):
                outer = x in (0, 4) or z == 5
                state = 0
                if y == 0:
                    state = 1 if outer or (x + z) % 4 == 0 else 2
                elif outer and y < 2 + (x + 2*z) % 3 and (z != 0 or y == 1):
                    state = 1 if (x + z + y) % 3 else 2
                if (x, y, z) == (2, 1, 4):
                    state = 3
                if (x, y, z) in {(0, 2, 3), (4, 2, 2), (2, 2, 5)}:
                    state = 4
                entry = nbtlib.Compound({"pos": nbtlib.List[nbtlib.Int]([x, y, z]), "state": nbtlib.Int(state)})
                if state == 3:
                    entry["nbt"] = nbtlib.Compound({"id": nbtlib.String("minecraft:barrel"),
                        "LootTable": nbtlib.String(f"{ID}:chests/reed_ruin")})
                blocks.append(entry)
    structure = nbtlib.File({
        "DataVersion": nbtlib.Int(3955), "size": nbtlib.List[nbtlib.Int]([5, 4, 6]),
        "palette": nbtlib.List[nbtlib.Compound]([
            nbtlib.Compound({"Name": nbtlib.String(name), **(
                {"Properties": nbtlib.Compound({k: nbtlib.String(v) for k, v in props.items()})} if props else {})})
            for name, props in palette
        ]),
        "blocks": nbtlib.List[nbtlib.Compound](blocks), "entities": nbtlib.List[nbtlib.Compound](),
    }, gzipped=True)
    (data / "structure").mkdir(parents=True, exist_ok=True)
    structure.save(data / "structure/reed_ruin.nbt")
    write_json(data / "worldgen/template_pool/reed_ruin.json", {
        "fallback": "minecraft:empty", "elements": [{"weight": 1, "element": {
            "element_type": "minecraft:single_pool_element", "location": f"{ID}:reed_ruin",
            "processors": "minecraft:empty", "projection": "rigid"
        }}]})
    write_json(data / "worldgen/structure/reed_ruin.json", {
        "type": "minecraft:jigsaw", "biomes": f"#{ID}:has_reed_ruin", "step": "surface_structures",
        "spawn_overrides": {}, "terrain_adaptation": "beard_thin", "start_pool": f"{ID}:reed_ruin",
        "size": 1, "start_height": {"absolute": -1}, "project_start_to_heightmap": "WORLD_SURFACE_WG",
        "max_distance_from_center": 32, "use_expansion_hack": False})
    write_json(data / "worldgen/structure_set/reed_ruin.json", {
        "structures": [{"structure": f"{ID}:reed_ruin", "weight": 1}], "placement": {
            "type": "minecraft:random_spread", "spacing": 14, "separation": 5, "salt": 243617}})
    write_json(data / "tags/worldgen/biome/has_reed_ruin.json",
               {"values": ["minecraft:plains", "minecraft:sunflower_plains", "minecraft:meadow", "minecraft:swamp"]})
    write_json(data / "loot_table/chests/reed_ruin.json", {"type": "minecraft:chest", "pools": [
        {"rolls": 1, "entries": [{"type": "minecraft:item", "name": f"{ID}:reed_seeds",
          "functions": [{"function": "minecraft:set_count", "count": 3}]}]},
        {"rolls": 1, "entries": [{"type": "minecraft:item", "name": "minecraft:copper_ingot",
          "functions": [{"function": "minecraft:set_count", "count": {"min": 1, "max": 3}}]}]},
    ]})


def sound(destination, partials, duration):
    destination.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=destination.parent) as tmp:
        source = Path(tmp) / f"{destination.stem}.wav"
        encoded = Path(tmp) / destination.name
        rate = 48000
        with wave.open(str(source), "wb") as out:
            out.setparams((1, 2, rate, 0, "NONE", "not compressed"))
            for i in range(round(duration * rate)):
                t = i / rate
                value = 0.0
                for onset, frequency, gain, decay in partials:
                    age = t - onset
                    if age >= 0:
                        envelope = min(age / 0.003, 1, (duration - t) / 0.015) * math.exp(-decay * age)
                        value += gain * envelope * math.sin(math.tau * frequency * age)
                if abs(value) > 0.8:
                    raise ValueError(f"{destination.name}: insufficient headroom at sample {i}")
                out.writeframesraw(pack("<h", round(32767 * value)))
        subprocess.run([sys.executable, str(MEDIA), "sound", str(source), str(encoded)], check=True)
        encoded.replace(destination)


def export(resources):
    assets = resources / "assets" / ID
    data = resources / "data" / ID

    def png(name, canvas):
        path = assets / "textures" / f"{name}.png"
        path.parent.mkdir(parents=True, exist_ok=True)
        canvas.save(path)

    for name in (*OBJECTS, *TOOLS):
        if name in {"waymark", "trail_dough", "camp_ration"}:
            continue  # Separate held-out mods use these masters.
        png(f"item/{name}", item_sprite(name))
        write_json(assets / f"models/item/{name}.json",
                   {"parent": "minecraft:item/handheld" if name in TOOLS else "minecraft:item/generated",
                    "textures": {"layer0": f"{ID}:item/{name}"}})
    png("block/silt_bricks", brick())
    for side in ("side", "front", "top"):
        png("block/press_" + side, press_face(side))
    png("entity/marsh_hare", hare())
    png("gui/reed_press", press_gui())
    png("particle/chaff", chaff())
    write_json(assets / "particles/chaff.json", {"textures": [f"{ID}:chaff"]})
    write_json(assets / "sounds.json", {
        name: {"subtitle": f"subtitles.{ID}.{name}", "sounds": [f"{ID}:{name}"]}
        for name in ("press_clack", "press_settle")
    })
    sound(assets / "sounds/press_clack.ogg",
          [(0, 136, 0.40, 30), (0, 372, 0.16, 44), (0.042, 248, 0.19, 78)], 0.18)
    sound(assets / "sounds/press_settle.ogg",
          [(0, 110, 0.38, 45), (0, 283, 0.18, 53), (0.052, 620, 0.14, 22),
           (0.052, 810, 0.06, 26)], 0.25)
    texture = f"{ID}:block/silt_bricks"
    cubes = {"silt_bricks": {"parent": "minecraft:block/cube_all", "textures": {"all": texture}},
             "reed_press": {"parent":"minecraft:block/cube",
                 "textures":{"up":f"{ID}:block/press_top", "down":f"{ID}:block/press_side",
                             "north":f"{ID}:block/press_front", "south":f"{ID}:block/press_front",
                             "east":f"{ID}:block/press_side", "west":f"{ID}:block/press_side",
                             "particle":f"{ID}:block/press_side"}}}
    for suffix, parent in {"silt_slab":"slab", "silt_slab_top":"slab_top", "silt_stairs":"stairs",
                           "silt_inner_stairs":"inner_stairs", "silt_outer_stairs":"outer_stairs"}.items():
        cubes[suffix] = {"parent": f"minecraft:block/{parent}",
                         "textures":dict.fromkeys(("bottom","top","side"), texture)}
    for block, model in cubes.items():
        write_json(assets / f"models/block/{block}.json", model)
    for block in ("silt_bricks", "reed_press"):
        write_json(assets / f"blockstates/{block}.json", {"variants":{"":{"model":f"{ID}:block/{block}"}}})
    write_json(assets / "blockstates/silt_slab.json", {"variants":{
        "type=bottom":{"model":f"{ID}:block/silt_slab"}, "type=top":{"model":f"{ID}:block/silt_slab_top"},
        "type=double":{"model":f"{ID}:block/silt_bricks"}}})
    stairs = {}
    for facing, standard in [("east", 0), ("south", 90), ("west", 180), ("north", 270)]:
        for half in ("top", "bottom"):
            for shape in ("straight", "inner_left", "inner_right", "outer_left", "outer_right"):
                model = "silt_stairs" if shape == "straight" else "silt_" + shape.split("_")[0] + "_stairs"
                y = standard + (270 if shape.endswith("_left") else 0) + (90 if half == "top" and shape != "straight" else 0)
                stairs[f"facing={facing},half={half},shape={shape}"] = {
                    "model": f"{ID}:block/{model}", **({"x":180} if half == "top" else {}),
                    **({"y":y % 360} if y % 360 else {}), "uvlock": True}
    write_json(assets / "blockstates/silt_stairs.json", {"variants": stairs})
    blocks = ("silt_bricks", "silt_slab", "silt_stairs", "reed_press")
    for block in blocks:
        write_json(assets / f"models/item/{block}.json", {"parent":f"{ID}:block/{block}"})
        item = {"type": "minecraft:item", "name": f"{ID}:{block}"}
        if block == "silt_slab":
            item["functions"] = [{"function":"minecraft:set_count","count":2,"conditions":[
                {"condition":"minecraft:block_state_property","block":f"{ID}:{block}","properties":{"type":"double"}}]}]
        write_json(data / f"loot_table/blocks/{block}.json", {"type":"minecraft:block",
            "pools":[{"rolls":1,"entries":[item],"conditions":[{"condition":"minecraft:survives_explosion"}]}]})
    write_json(assets / "models/item/marsh_hare_spawn_egg.json", {"parent": "minecraft:item/template_spawn_egg"})
    write_json(resources / "data/minecraft/tags/block/mineable/pickaxe.json",
               {"replace":False,"values":[f"{ID}:{b}" for b in blocks[:3]]})
    write_json(resources / "data/minecraft/tags/block/mineable/axe.json",
               {"replace":False,"values":[f"{ID}:reed_press"]})
    crop = {}
    for age in range(8):
        name = f"reed_{age}"
        png(f"block/{name}", sprout(age))
        crop[f"age={age}"] = {"model": f"{ID}:block/{name}"}
        write_json(assets / f"models/block/{name}.json", {"parent":"minecraft:block/crop", "render_type":"minecraft:cutout",
            "textures":{"crop":f"{ID}:block/{name}"}})
    write_json(assets / "blockstates/marsh_reed.json", {"variants":crop})
    write_json(data / "loot_table/blocks/marsh_reed.json", {"type":"minecraft:block", "pools":[
        {"rolls":1,"entries":[{"type":"minecraft:item","name":f"{ID}:reed_seeds"}]},
        {"rolls":1,"entries":[{"type":"minecraft:item","name":f"{ID}:reed_head"}],
         "conditions":[{"condition":"minecraft:block_state_property","block":f"{ID}:marsh_reed","properties":{"age":"7"}}]},
    ]})
    labels = {
        "block.silt_bricks": ("Silt Bricks", "Tijolos de silte"), "block.silt_slab": ("Silt Slab", "Laje de silte"),
        "block.silt_stairs": ("Silt Stairs", "Escadas de silte"), "block.reed_press": ("Reed Press", "Prensa de junco"),
        "block.marsh_reed": ("Marsh Reed", "Junco do brejo"), "item.reed_seeds": ("Reed Seeds", "Sementes de junco"),
        "item.reed_head": ("Reed Head", "Espiga de junco"), "item.pressed_pulp": ("Pressed Pulp", "Polpa prensada"),
        "item.reed_cake": ("Toasted Reed Cake", "Bolinho de junco tostado"),
        "item.silt_bronze": ("Silt Bronze", "Bronze de silte"), "item.reed_strider": ("Reed Strider", "Passolargo de junco"),
        "entity.marsh_hare": ("Marsh Hare", "Lebre do brejo"),
        "item.marsh_hare_spawn_egg": ("Marsh Hare Spawn Egg", "Ovo gerador de lebre do brejo"),
        "screen.press": ("Press", "Prensar"), "subtitles.press_clack": ("Press clacks", "Prensa estala"),
        "screen.press.input": ("Insert a reed head", "Insira uma espiga"),
        "screen.press.ready": ("Ready to press", "Pronta para prensar"),
        "screen.press.preview": ("1 reed head → 1 pulp", "1 espiga → 1 polpa"),
        "screen.press.pending": ("Request sent", "Pedido enviado"),
        "screen.press.working": ("Pressing reed", "Prensando junco"),
        "screen.press.blocked": ("Clear the output", "Esvazie a saída"),
        "screen.press.collect": ("Pulp ready to collect", "Polpa pronta para retirar"),
        "subtitles.press_settle": ("Press releases", "Prensa libera a polpa"),
    }
    for name, pt in [("axe","Machado"),("hoe","Enxada"),("pickaxe","Picareta"),("shovel","Pá"),("sword","Espada")]:
        labels["item.bronze_" + name] = ("Bronze " + name.title(), pt + " de bronze")
    for i, locale in enumerate(("en_us","pt_br")):
        write_json(assets / f"lang/{locale}.json",
                   {key.replace(".", f".{ID}.", 1): words[i] for key, words in labels.items()})
    place_ruin(data)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("resources", type=Path)
    export(parser.parse_args().resources)
