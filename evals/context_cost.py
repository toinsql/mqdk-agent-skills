"""Measure retrieval payloads and produce a local screenshot contact sheet."""

import argparse
import json
import subprocess
import sys
import time
from pathlib import Path
from urllib.request import Request, urlopen
from zipfile import ZipFile

from PIL import Image, ImageDraw

from benchmark import ROOT, SKILLS, save

DOC = "https://docs.neoforged.net/docs/1.21.1/resources/"
GATHER = "net/neoforged/neoforge/data/event/GatherDataEvent.java"


def size(path):
    return path.stat().st_size


def pair_local_and_online(sources):
    start = time.perf_counter()
    with ZipFile(sources) as runtime:
        source = runtime.read(GATHER)
    hits = [line.strip() for line in source.splitlines()
            if line.lstrip().startswith(b"public ") and any(method in line for method in (
                b"getGenerator()", b"getLookupProvider()", b"includeServer()"
            ))]
    if len(hits) < 3:
        raise ValueError("Exact local datagen members missing")
    local = {"full_source_bytes": len(source), "signature_bytes": sum(map(len, hits)),
             "ms": round((time.perf_counter() - start) * 1000, 2)}
    start = time.perf_counter()
    try:
        request = Request(DOC, headers={"User-Agent": "MQDK-NeoForge-Benchmark/1.0"})
        with urlopen(request, timeout=12) as page:
            html = page.read(2_000_000)
            online = {"url": page.url, "http_status": page.status, "response_bytes": len(html),
                      "ms": round((time.perf_counter() - start) * 1000, 2),
                      "version_and_event": b"/docs/1.21.1/" in html and b"GatherDataEvent" in html}
    except OSError as error:
        online = {"url": DOC, "error": str(error)}
    return {"local_source": local, "online_page": online}


def contact_sheet(paths, path):
    start = time.perf_counter()
    thumbs = []
    for shot in paths:
        with Image.open(shot) as image:
            sample = image.convert("RGB")
            sample.thumbnail((480, 270), Image.Resampling.NEAREST)
            thumbs.append((shot.stem, sample))
    width, height = 488, 296
    canvas = Image.new("RGB", (width * 3, height * ((len(thumbs) + 2) // 3)), "#262621")
    text = ImageDraw.Draw(canvas)
    for index, (name, thumbnail) in enumerate(thumbs):
        ox, oy = index % 3 * width + 4, index // 3 * height + 4
        canvas.paste(thumbnail, (ox, oy))
        text.text((ox, oy + 274), name, fill="#f1e7cf")
    canvas.save(path)
    return {"individual_files": len(paths), "individual_bytes": sum(map(size, paths)),
            "sheet_files": 1, "sheet_bytes": size(path), "sheet_pixels": canvas.width * canvas.height,
            "build_ms": round((time.perf_counter() - start) * 1000, 2)}


def report(out, experiment, workshop, sources, mcp):
    out.mkdir(parents=True, exist_ok=False)
    all_entrypoints = sorted(SKILLS.glob("*/SKILL.md"))
    all_markdown = list(SKILLS.rglob("*.md"))
    routes = [SKILLS / skill / "SKILL.md" for skill in ("mc-asset-craft", "mc-quality-assurance")]
    routes.append(SKILLS / "mc-quality-assurance/references/neoforge-1.21.1/testing.md")
    references = Path("mc-art-direction/references/biblioteca/catalogo.jsonl")
    result = {
        "units": "bytes and elapsed wall time; API token use measured separately per completed Codex turn",
        "instructions": {"all_entrypoint_bytes": sum(map(size, all_entrypoints)),
                         "all_markdown_bytes": sum(map(size, all_markdown)),
                         "selected_route_bytes": sum(map(size, routes))},
        "catalogue": {"bytes": size(SKILLS / references)},
        "documentation": pair_local_and_online(sources),
    }
    start = time.perf_counter()
    query = subprocess.check_output([sys.executable, str(SKILLS / "mc-art-direction/scripts/references.py"),
                                     "search", "metais", "paleta", "--reviewed"], cwd=ROOT)
    selected = json.loads(query)
    (out / "references.json").write_bytes(query)
    result["catalogue"].update(selected_bytes=len(query), selected_rows=len(selected["referencias"]),
                               retrieval_ms=round((time.perf_counter() - start) * 1000, 2))
    capture = workshop / "captures"
    compact = json.loads((capture / "report.json").read_text(encoding="utf-8"))
    observation = {"status": compact["status"], "error": compact.get("error"),
                   "cleanup_error": compact.get("cleanupError"),
                   "steps": len(compact["steps"]),
                   "observed": {row["id"]: row["observed"] for row in compact["steps"] if row.get("observed")},
                   "artifact_files": [Path(item["path"]).name for item in compact.get("artifacts", [])]}
    save(out / "observables.json", observation)
    result["logs"] = {"loader_bytes": size(workshop / "client.log"),
                      "scenario_report_bytes": size(capture / "report.json"),
                      "observables_bytes": size(out / "observables.json")}
    result["screenshots"] = contact_sheet(sorted(capture.glob("*.png")), out / "contact-sheet.png")
    result["turns"] = [json.loads(path.read_text(encoding="utf-8")) for path in sorted(experiment.glob("*/agent.json"))]
    if mcp:
        result["mctest_direct_and_mcp"] = json.loads(mcp.read_text(encoding="utf-8"))
    save(out / "costs.json", result)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    for argument in ("experiment", "workshop", "sources", "out"):
        cli.add_argument("--" + argument, type=Path, required=True)
    cli.add_argument("--mcp", type=Path)
    args = cli.parse_args()
    report(args.out, args.experiment, args.workshop, args.sources, args.mcp)
