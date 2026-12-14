"""Exercise the CLI against a disposable 1.21.1 project with synthetic input."""

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
MQDK = HERE.parents[1]
TOOLS = MQDK / ".agents/skills/mc-art-orchestrator/scripts"
LAB = MQDK / "fixtures/visual-lab-1.21.1"
ALLOY = "src/main/resources/assets/mqdkart/textures/item/alloy.png"


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def save(path, obj):
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def run(tool, *args):
    return subprocess.check_output([sys.executable, str(TOOLS / tool), *map(str, args)], text=True,
                                   encoding="utf-8").strip()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work", type=Path)
    work = parser.parse_args().work.resolve()
    work.mkdir(parents=True)
    consumer = work / "consumer"
    shutil.copytree(LAB, consumer, ignore=shutil.ignore_patterns(".gradle", "build", "run", "__pycache__"))
    project = "synthetic-art-check"
    plan = read(HERE / "plan.json")
    plan.update(project=project, relations=[], references=[])
    plan["families"][0]["reference_ids"] = []
    asset = plan["assets"][0]
    plan["assets"] = [asset]
    asset["destination"]["path"] = asset["source"]["path"] = ALLOY
    asset["reference_ids"] = []
    asset["brief"]["reference_use"] = {}
    plan["layouts"] = {"icons": plan["layouts"]["icons"]}
    save(work / "plan.json", plan)
    pack = work / "packs" / project / plan["revision"]
    run("art_pack.py", "build", work / "plan.json", "--root", consumer, "--out", work / "packs")
    session = work / "return"
    tool = "art_return.py"
    run(tool, "start", pack, session)
    batch = read(pack / "manifest.json")["pages"][0]
    source = pack / batch["path"] / "TARGET.png"
    original = work / batch["return"]
    # Send the base back unchanged first. The focal return changes one opaque
    # logical pixel as a sentinel so runtime captures have distinct input.
    shutil.copyfile(source, original)
    print(run(tool, "ingest", session, batch["id"], original, "--source", "synthetic"))
    with Image.open(consumer / ALLOY) as native:
        alpha = native.convert("RGBA").getchannel("A")
        x, y = next((x, y) for y in range(native.height) for x in range(native.width) if alpha.getpixel((x, y)) == 255)
    defects = work / "defects.json"
    save(defects, {"I001": {"native_rect": [x, y, x + 1, y + 1],
                            "defect": "Synthetic sentinel for verifying the client resource import."}})
    correction = Path(run(tool, "correct", session, batch["id"], defects))
    contract = read(correction / "correction.json")
    corrected = work / contract["return"]
    with Image.open(correction / "RETURN-BASE.png") as canvas, Image.open(correction / "REVIEW-MASK.png") as mask:
        canvas.paste((255, 0, 255, 255), mask.getbbox())
        canvas.save(corrected)
    print(run(tool, "ingest", session, batch["id"], corrected, "--source", "synthetic", "--attempt", 1))
    print(run(tool, "verify", session, "--root", consumer, "--out", work / "verification.json"))
    forms = work / "review"
    run(tool, "review", session, batch["id"], forms)
    form = forms / "decisions.json"
    decision = read(form)
    row = decision["assets"]["I001"]
    row.update(decision="approve-for-integration", evidence=["I001-1x.png"])
    for field in ("checks", "flags"):
        row[field] = dict.fromkeys(row[field], "Synthetic sentinel for QA. Artistic approval is pending external art.")
    save(form, decision)
    dry_run = work / "dry-run"
    digest = run(tool, "plan", session, "--root", consumer, "--decisions", form, "--out", dry_run)
    print(f"Import plan SHA-256 {digest}")
    print(run(tool, "apply", session, dry_run, "--root", consumer, "--sha256", digest))
    print(f"Disposable consumer {consumer}")
    game = work / "game"
    game.mkdir()
    (game / "options.txt").write_text(
        'resourcePacks:["mod_resources"]\nincompatibleResourcePacks:[]\nguiScale:2\n'
        'bobView:false\npauseOnLostFocus:false\nrenderDistance:8\nsimulationDistance:5\n'
        'enableVsync:false\nmaxFps:60\nfov:0.0\nlang:en_us\n', encoding="utf-8")
    scenario = read(LAB / "review.json")
    disabled = {"reload-guided", "guided-screen", "guided"}
    steps = [step for step in scenario["steps"] if step["id"] not in disabled]
    scenario["steps"] = steps[:next(i for i, step in enumerate(steps) if step["id"] == "craft-survival")]
    save(work / "scenario.json", scenario)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
