"""Prepare a fresh, disposable VFX client. Never modify the source fixture."""
import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path
from xml.etree import ElementTree as ET

HERE = Path(__file__).resolve().parent
BASE = HERE.parent / "neoforge-1.21.1"
EXPORT = HERE.parents[1] / ".agents/skills/mc-asset-craft/scripts/effekseer.py"


def wave(path, frames, radius):
    if not 24 <= frames <= 120 or not .25 <= radius <= 2:
        raise ValueError("Wave outside scene bounds")
    subprocess.run([sys.executable, str(BASE / "author_effekseer.py"), str(path),
                    "--frames", str(frames), "--radius", str(radius)], check=True)
    tree = ET.parse(path)
    for node, start, end, sides in zip(tree.findall("./Root/Children/Node"),
                                       (.16, .38), (1, 1.18), (6, 12), strict=True):
        node.find("DrawingValues/Ring/VertexCount").text = str(sides)
        fixed = ET.SubElement(ET.SubElement(node, "LocationValues"), "Fixed")
        ET.SubElement(ET.SubElement(fixed, "Location"), "Y").text = "0.65"
        scale = ET.SubElement(node, "ScalingValues")
        ET.SubElement(scale, "Type").text = "3"
        motion = ET.SubElement(scale, "SinglePVA")
        life = int(node.findtext("CommonValues/Life/Center"))
        for key, value in (("Scale", start), ("Velocity", (end-start)/life)):
            prop = ET.SubElement(motion, key)
            for field in ("Center", "Min", "Max"):
                ET.SubElement(prop, field).text = str(value)
        renderer = ET.SubElement(node, "RendererCommonValues")
        ET.SubElement(renderer, "FadeOutType").text = "1"
        ET.SubElement(ET.SubElement(renderer, "FadeOut"), "Frame").text = str(life//3)
    ET.indent(tree)
    tree.write(path, encoding="utf-8", xml_declaration=True)


def scenario():
    plan = json.loads((BASE / "effect-review.json").read_text(encoding="utf8"))
    plan["artifacts"] = [{"directory": "mqdk-external", "suffix": ".csv", "files": ["stage.csv"]},
                         {"directory": "mqdk-external", "suffix": ".playback",
                          "files": ["press_short.playback", "press_long.playback"]}]
    steps = plan["steps"] = plan["steps"][:6]

    def add(name, command=None, delay=0):
        step = dict(id=name, method="screenshot", delayMs=delay)
        if command:
            step.update(method="command", params=dict(command=command))
        steps.append(step)

    def fire(name, block, delay=1400):
        add(name, "setblock 0 80 4 minecraft:" + block, delay)

    add("settled", delay=2500)
    fire("deny", "barrier", 0)
    add("rejected", delay=300)
    for name, block in [("dust", "mud"), ("frost", "blue_ice"), ("arc", "lightning_rod"),
                        ("prism", "amethyst_block"), ("wave", "gold_block"), ("echo", "iron_block")]:
        fire(name, block, 2000)
        add(name+"-rise", delay=80)
        add(name+"-fall", delay=300)
        add(name+"-clear", delay=1600)
    add("near", "tp @s 0.5 80 3.1 0 6")
    fire("repeat", "amethyst_block")
    add("near-prism", delay=260)
    fire("cancel", "stone", 0)
    add("cancelled", delay=400)
    add("back", "tp @s 0.5 80 0.7 0 8")
    add("wall", "fill -2 80 3 2 83 3 stone")
    fire("behind", "amethyst_block")
    add("occluded", delay=300)
    fire("stop", "stone", 0)
    add("open", "fill -2 80 3 2 83 3 air")
    add("side", "tp @s 3.5 80 4.5 90 8")
    fire("profile", "amethyst_block")
    add("profile-shot", delay=180)
    steps.append(dict(id="reload", method="reloadResources"))
    add("clean", delay=2000)
    fire("reset", "stone")
    add("restore", "tp @s 0.5 80 0.7 0 8")
    add("off", "setblock 0 79 4 black_concrete", 2500)
    add("on", "setblock 0 79 4 white_concrete", 5000)
    add("end", "setblock 0 79 4 polished_deepslate", 5000)
    add("recovered", delay=2000)
    return plan


def prepare(out, editor):
    out.mkdir(parents=True, exist_ok=False)
    target = out / "fixture"
    shutil.copytree(BASE, target, ignore=shutil.ignore_patterns("run", "build", ".gradle", "__pycache__"))
    ext = target / "src/externalTools"
    for source in ("Stage.java", "Prism.java"):
        shutil.copy2(HERE / source, ext / "java/dev/mqdk/fixture/external")
    effects = ext / "resources/assets/mqdkexternal/effeks"
    effects.mkdir(exist_ok=True)
    for variant, life, radius in [("short", 48, .55), ("long", 90, .82)]:
        path = out / (variant + ".efkproj")
        wave(path, life, radius)
        subprocess.run([sys.executable, str(EXPORT), str(path), "--editor", str(editor),
                        "--output", str(effects / f"press_{variant}.efkefc"), "--container"], check=True)
    (out / "scenario.json").write_text(json.dumps(scenario(), indent=2), encoding="utf8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    parser.add_argument("editor", type=Path)
    args = parser.parse_args()
    prepare(args.out, args.editor)
