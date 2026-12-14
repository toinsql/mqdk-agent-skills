"""Build portable Nano Banana 3 art handoffs, or prepare a localized review."""

import argparse
import io
import os
import re
import shutil
import sys
import tempfile
import time
import zipfile
from contextlib import contextmanager
from decimal import Decimal
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw

from art_brief import art_bible, batch_prompt, correspondence, human_brief, page_references, ref_index, review_prompt
from art_manifest import (SCHEMA, check_schema, contained, digest, indexed, inside, load_png, read_json, relative,
                          require, scan, validate_manifest, write_json)
from art_sheets import contact_sheets, draw_page, plan_pages, plot_rect, png, reference_inputs, scaled

MODEL = "gemini-nano-banana-3"
PACKAGE_SCHEMA = SCHEMA.with_name("package.schema.json")
COORDINATES = "upper-left x,y; half-open [left, top, right, bottom] in physical pixels unless marked native"
REVIEW_GUIDE = """# Direção e revisão em ChatGPT

Use `ENVIO-MANUAL.md` para preparar a geração. Para cada lote, mantenha juntos o brief, `prompt.txt`,
`TARGET.png`, `MASK.png`, `PREVIEW.png` e todas as folhas de referência autorizadas da lista.
O ChatGPT organiza o pacote e faz a direção e a crítica. Você faz os uploads, primeiro dos anexos
ao Nano Banana 3 e depois dos PNGs originais no ChatGPT.

## Mensagem para colar com o upload do retorno

> Anexei os PNGs originais que baixei do Nano Banana 3. Retome a revisão por lote usando o manifesto
> deste pacote. Os PNGs devem ter fundo transparente real. Confira nome, canvas, grade, transparência,
> IDs e regiões protegidas antes de avaliar os sprites. Use as folhas de referência e as vistas técnicas
> do lote para a crítica por ID e devolva as correções necessárias com máscara e prompt.

Mantenha o ZIP ou a pasta original do pacote disponível na conversa. Se precisar retomar em outro chat,
anexe `manifest.json`, `art-bible.md`, `correspondencias.md`, as folhas do lote e os PNGs originais.
Leia inventário, relações, cenas e critérios. Inspecione as imagens disponíveis.
Use links e observações para fontes locais indisponíveis e indique a evidência que falta.
Para cada ID, informe decisão (aprovar, revisar, pendente), defeito observado, área nativa,
efeito no jogo, pixels ou regiões a preservar e qual referência orienta a correção.
Compare forma, luz, material, encaixe e leitura a 1×. Verifique no modelo ou na cena quando houver captura.
Para correção, entregue JSON com IDs e objetos contendo `defect` e, se houver recorte,
`native_rect` [esquerda, topo, direita, fundo], relativo ao asset. Use o idioma dos prompts do lote.
A aprovação no jogo depende do PNG integrado, cenas e hashes conferidos pelo executor local.
"""


def write_text(path, text):
    path.write_text(text.rstrip() + "\n", encoding="utf-8", newline="\n")


@contextmanager
def staged(destination):
    require(not destination.exists(), f"Output already exists: {destination}")
    destination.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".mqdk-art-", dir=destination.parent) as temporary:
        stage = Path(temporary) / "package"
        stage.mkdir()
        yield stage
        for attempt in range(6):
            require(not destination.exists(), f"Output already exists: {destination}")
            try:
                stage.rename(destination)
                break
            except PermissionError:
                if os.name != "nt" or attempt == 5:
                    raise
                # Windows can briefly hold newly written images during scanning.
                time.sleep(0.05 * (attempt + 1))


def file_records(folder):
    records = {}
    for path in sorted(folder.rglob("*")):
        if path.is_file():
            data = path.read_bytes()
            records[path.relative_to(folder).as_posix()] = {"sha256": digest(data), "bytes": len(data)}
    return records


def handoff(page):
    items = page["upload"]
    lines = [f"# Envio manual · {page['id']}", ""]
    if not page["actionable"]:
        return "\n".join([*lines, "Lote para inspeção. Todos os slots desta página estão protegidos."])
    lines.extend(["1. Abra o Nano Banana 3 e confirme as dimensões de exportação. Se a interface oferecer "
                  "uma opção de fundo transparente, ative-a.",
                  "2. Cole `prompt.txt` e anexe todos os arquivos desta lista.", "",
                  *[f"   - `{name}`" for name in items], "",
                  "   TARGET é a base. MASK indica o que pode mudar. REF contém referências. PREVIEW é para inspeção.",
                  "   Se a interface limitar os anexos, prepare lotes menores antes de enviar.",
                  f"3. Baixe o PNG RGBA original com fundo transparente e dê ao arquivo o nome `{page['return']}`.",
                  "4. Faça upload desse PNG no ChatGPT. Use o manifesto desta revisão para verificar tamanho, "
                  "alpha, posições, grade e regiões protegidas."])
    return "\n".join(lines)


def manual_index(plan, pages):
    lines = [f"# Envio manual ao Nano Banana 3 · {plan['project']} / {plan['revision']}", "",
             "O ChatGPT reuniu os briefs, folhas de produção, máscaras e referências por lote.",
             "Você faz os uploads. Abra o prompt de cada lote e anexe os arquivos listados no Nano Banana 3.",
             "Baixe cada PNG original com fundo transparente. Dê ao arquivo o nome de retorno indicado.",
             "Faça upload dos PNGs no ChatGPT para retomar a revisão. [Mensagem para colar com o upload](CHATGPT.md)", "",
             "## Lotes prontos para envio"]
    for page in pages:
        if not page["actionable"]:
            continue
        folder = page["path"]
        w, h = page["canvas"]
        lines.extend(["", f"### {page['id']} · {w}×{h} · S={page['scale']}", "",
                      f"[Prompt]({folder}/prompt.txt) · [Brief]({folder}/brief.md) · "
                      f"[Prévia da grade]({folder}/PREVIEW.png)", "",
                      *[f"- [{name}]({folder}/{name})" for name in page["upload"]], "",
                      f"Retorno esperado · `{page['return']}`"])
    lines.extend(["", "## Referências", "",
                  "As folhas da lista de cada lote contêm os pixels autorizados para envio.",
                  "Fontes restritas aparecem por link e observação no brief.",
                  *(["[Índice de todas as referências do projeto](references/INDEX.md)"] if plan["references"] else [])])
    return "\n".join(lines)


def build(plan_path, root, out, jar=None):
    plan = validate_manifest(read_json(plan_path))
    assets = indexed(plan["assets"])
    pages = plan_pages(plan)
    images, provenance = reference_inputs(plan, root, jar)
    portable = {key: image for key, image in images.items() if provenance[key]["status"] == "portable"}
    destination = out / plan["project"] / plan["revision"]
    with staged(destination) as stage:
        names, cards = contact_sheets(plan["references"], portable, stage / "references")
        if plan["references"]:
            write_text(stage / "references/INDEX.md", ref_index(plan["references"], provenance, cards))
        if portable:
            (stage / "references/originals").mkdir()
            for key, (_, raw) in sorted(portable.items()):
                name = f"references/originals/{key}.{provenance[key]['file_extension']}"
                (stage / name).write_bytes(raw)
                provenance[key]["original"] = name
        for page in pages:
            base = f"batches/{page['id']}"
            folder = stage / base
            folder.mkdir(parents=True)
            draw_page(page, assets, root, folder)
            refs = page_references(plan, page)
            ref_files, ref_cards = contact_sheets(refs, portable, folder / "refs")
            with_pixels = {ref_cards[key] for key in ref_cards if key in portable}
            page["reference_ids"] = sorted(ref_cards)
            page["reference_cards"] = {key: f"refs/{name}" for key, name in ref_cards.items()}
            page["reference_sheets"] = [f"refs/{name}" for name in ref_files]
            page["upload"] = (
                ["TARGET.png", "MASK.png", *(f"refs/{name}" for name in ref_files if name in with_pixels)]
                if page["actionable"] else []
            )
            page["path"] = base
            page["return"] = f"{plan['project']}-{plan['revision']}-{page['id']}-RETURN.png"
            write_text(folder / "brief.md", human_brief(plan, page, refs, provenance,
                                                        {key: "refs/" + name for key, name in ref_cards.items()}))
            write_text(folder / "prompt.txt", batch_prompt(plan, page, refs, provenance))
            write_text(folder / "HANDOFF.md", handoff(page))
        write_text(stage / "art-bible.md", art_bible(plan))
        write_text(stage / "correspondencias.md", correspondence(plan, pages))
        write_text(stage / "CHATGPT.md", REVIEW_GUIDE)
        write_text(stage / "ENVIO-MANUAL.md", manual_index(plan, pages))
        write_text(stage / "INDEX.md", "\n".join([
            f"# {plan['project']} / {plan['revision']}", "",
            "[Envio manual ao Nano Banana 3](ENVIO-MANUAL.md) · [Direção de arte](art-bible.md) · "
            "[Mapa](correspondencias.md) · [Revisão com ChatGPT](CHATGPT.md)",
            "", plan["diagnosis"]["gameplay"], "", plan["diagnosis"]["scope"], "", "## Diagnóstico", "",
            *(f"- {item}" for item in plan["diagnosis"]["inspected"]), "", "## Lotes", "",
            *(f"- [{page['id']}]({page['path']}/HANDOFF.md) · {', '.join(sorted(page['slots']))}" for page in pages),
            "", "## Referências", "",
            *(f"- [Master {index}](references/{name})" for index, name in enumerate(names, 1)),
            *(["- [Índice e fontes](references/INDEX.md)"] if plan["references"] else []),
        ]))
        shutil.copyfile(SCHEMA, stage / "manifest.schema.json")
        shutil.copyfile(PACKAGE_SCHEMA, stage / "package.schema.json")
        result = {"schema_version": 1, "coordinate_convention": COORDINATES, "plan": plan,
                  "reference_evidence": provenance, "reference_master": [f"references/{name}" for name in names],
                  "pages": pages, "files": file_records(stage)}
        check_schema(result, PACKAGE_SCHEMA)
        write_json(stage / "manifest.json", result)
    return destination


def inspect_references(plan_path, root, output, jar):
    plan = validate_manifest(read_json(plan_path))
    images, provenance = reference_inputs(plan, root, jar)
    with staged(output) as stage:
        _, cards = contact_sheets(plan["references"], images, stage)
        write_text(stage / "INDEX.md", "# Uso local · preserve as restrições de cada fonte\n\n"
                   + ref_index(plan["references"], provenance, cards))
        write_json(stage / "references.json", {"evidence": provenance, "cards": cards})


def package_file(package, record, name):
    path = inside(package, name)
    data = path.read_bytes()
    require(record["files"].get(name) == {"sha256": digest(data), "bytes": len(data)},
            f"Missing or modified package file: {name}")
    return data


def load_package(package):
    record = read_json(package / "manifest.json")
    check_schema(record, PACKAGE_SCHEMA)
    require(record["schema_version"] == 1 and record["coordinate_convention"] == COORDINATES,
            "Unsupported package manifest")
    validate_manifest(record["plan"])
    expected = {page["id"]: page for page in plan_pages(record["plan"])}
    pages = indexed(record["pages"])
    require(expected.keys() == pages.keys(), "Package pages do not match plan")
    for page_id, page in pages.items():
        plan_page = expected[page_id]
        require(page["path"] == f"batches/{page_id}" and all(
            page[key] == value for key, value in plan_page.items() if key != "slots"
        ), f"{page_id}: inconsistent page geometry")
        require(page["slots"].keys() == plan_page["slots"].keys() and all(
            all(page["slots"][key][field] == value for field, value in slot.items())
            for key, slot in plan_page["slots"].items()), f"{page_id}: inconsistent production rectangles")
    return record, pages


def archive(package, destination):
    record, _ = load_package(package)
    destination.parent.mkdir(parents=True, exist_ok=True)
    entries = {name: package_file(package, record, name) for name in sorted(record["files"])}
    entries["manifest.json"] = (package / "manifest.json").read_bytes()
    with zipfile.ZipFile(destination, "x", compression=zipfile.ZIP_DEFLATED) as zipped:
        for name, data in sorted(entries.items()):
            info = zipfile.ZipInfo(relative(name), date_time=(1980, 1, 1, 0, 0, 0))
            info.external_attr = 0o100644 << 16
            zipped.writestr(info, data, compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)


def revision(package, batch, returned, defects_path, out):
    record, pages = load_package(package)
    require(batch in pages and pages[batch]["actionable"], f"Unknown or protected batch: {batch}")
    page, plan = pages[batch], record["plan"]
    raw = returned.read_bytes()
    image = load_png(raw, "return base", page["canvas"])
    defects = read_json(defects_path)
    require(isinstance(defects, dict) and defects, "Supply observed defects keyed by ID")
    base = page["path"]
    original_mask = load_png(package_file(package, record, f"{base}/MASK.png"), "page mask", page["canvas"]).getchannel("R")
    selected = Image.new("L", tuple(page["canvas"]))
    edits = {}
    with staged(out) as stage:
        (stage / "crops").mkdir()
        for asset_id, edit in sorted(defects.items()):
            require(asset_id in page["slots"] and isinstance(edit, dict)
                    and edit.keys() <= {"defect", "native_rect"}
                    and isinstance(edit.get("defect"), str) and edit["defect"].strip(),
                    f"{asset_id}: expected a slot ID and observed defect")
            slot = page["slots"][asset_id]
            width, height = slot["native"]
            rect = edit.get("native_rect", [0, 0, width, height])
            require(isinstance(rect, list) and len(rect) == 4 and all(type(v) is int for v in rect)
                    and contained(rect, (0, 0, width, height)), f"{asset_id}: invalid native defect rectangle")
            x, y = slot["production"][:2]
            rect_px = [offset + value * page["scale"] for offset, value in zip((x, y, x, y), rect)]
            require(original_mask.crop(rect_px).getbbox(), f"{asset_id}: requested region is protected")
            plot_rect(ImageDraw.Draw(selected), rect_px, fill=255)
            png(image.crop(rect_px), stage / "crops" / f"{asset_id}.png")
            edits[asset_id] = {**edit, "native_rect": rect, "physical_rect": rect_px}
        png(ImageChops.multiply(original_mask, selected), stage / "REVIEW-MASK.png")
        (stage / "RETURN-BASE.png").write_bytes(raw)
        write_text(stage / "prompt.txt", review_prompt(plan, page, edits))
        write_text(stage / "HANDOFF.md", f"# Correção localizada · {batch}\n\n"
                   "Cole `prompt.txt` e envie `RETURN-BASE.png` e `REVIEW-MASK.png` separadamente. "
                   "Consulte os crops para conferir cada defeito.\n\n"
                   f"Devolva `{page['return'].removesuffix('-RETURN.png')}-REVIEW-RETURN.png` como PNG original.")
        write_json(stage / "review.json", {
            "schema_version": 1, "project": plan["project"], "revision": plan["revision"], "batch": batch,
            "parent_manifest_sha256": digest((package / "manifest.json").read_bytes()),
            "return_base_sha256": digest(raw), "edits": edits, "files": file_records(stage),
        })


def dry_run(package, batch, cloud_project, opaque_matte=None, usd_per_call="0", max_calls=1, budget_usd="0"):
    require(re.fullmatch(r"[a-z][a-z0-9-]{4,28}[a-z0-9]", cloud_project), "Invalid Google Cloud project ID")
    price, budget = Decimal(usd_per_call), Decimal(budget_usd)
    require(price.is_finite() and budget.is_finite() and price >= 0 and budget >= 0 and 1 <= max_calls <= 3,
            "Use nonnegative finite cost estimates and 1–3 planned calls")
    record, pages = load_package(package)
    require(batch in pages and pages[batch]["actionable"], f"Unknown or protected batch: {batch}")
    page = pages[batch]
    w, h = page["canvas"]
    require(max(w, h) <= 8 * min(w, h) and w * h <= 2048**2, "Canvas outside dry-run sizing profile (up to 2K area, 1:8–8:1)")
    require(opaque_matte or w * h >= 512**2, "Cloud custom output needs approximately 0.26 MP or more")
    require(not opaque_matte or max(w, h) <= 2048, "This mask profile supports sides up to 2048 px")
    require(not opaque_matte or re.fullmatch(r"#[0-9a-fA-F]{6}", opaque_matte), "Opaque matte must be #RRGGBB")
    refs = indexed(record["plan"]["references"])
    authorized = {"TARGET.png", "MASK.png"}
    for key, name in page["reference_cards"].items():
        if refs[key]["kind"] != "link" and refs[key]["rights"]["redistribute"] and refs[key]["rights"]["upload"]:
            authorized.add(name)
    upload = page["upload"]
    require(len(upload) <= 14, "Too many images for the selected Cloud handoff profile")
    prefix = page["path"]
    require(len(upload) == len(authorized) and set(upload) == authorized and upload[:2] == ["TARGET.png", "MASK.png"],
            "Unexpected upload attachments")
    parts = []
    attachments = []
    for name in upload:
        require(name in ("TARGET.png", "MASK.png") or re.fullmatch(r"refs/REF-[0-9]{3,}\.png", name),
                f"Unexpected upload path: {name}")
        path = f"{prefix}/{name}"
        raw = package_file(package, record, path)
        image = load_png(raw, name)
        attachment = {"path": path, "sha256": digest(raw), "bytes": len(raw), "image_pixels": list(image.size)}
        part = {"inlineData": {"mimeType": "image/png", "data": f"<base64 {name}>"}}
        if opaque_matte and name == "TARGET.png":
            require(image.size == (w, h), "Mask base dimensions differ from canvas")
            flattened = Image.alpha_composite(Image.new("RGBA", image.size, opaque_matte), image).convert("RGB")
            buffer = io.BytesIO()
            png(flattened, buffer)
            prepared = buffer.getvalue()
            attachment.update(transform=f"opaque matte {opaque_matte}", prepared_sha256=digest(prepared), prepared_bytes=len(prepared))
            part["imageMetadata"] = {"referenceType": "BASE_IMAGE"}
        if opaque_matte and name == "MASK.png":
            require(image.size == (w, h) and image.getchannel("R").getbbox(), "Invalid Cloud mask size or empty mask")
            part["imageMetadata"] = {"referenceType": "MASK"}
        attachments.append(attachment)
        parts.append(part)
    require(sum(item.get("prepared_bytes", item["bytes"]) for item in attachments) <= 7_000_000,
            "Dry-run inline attachments exceed this profile's 7 MB raw limit")
    prompt = package_file(package, record, f"{prefix}/prompt.txt").decode("utf-8")
    if opaque_matte:
        instruction = ("A cor de fundo da base enviada é técnica. Preserve a grade e os pixels fora da máscara. "
                       if record["plan"].get("prompt_language") == "pt" else
                       "The input matte is transport-only. Preserve the grid and pixels outside the mask. ")
        prompt = instruction + prompt
    else:
        instruction = ("A segunda imagem é uma máscara visual de orientação. "
                       if record["plan"].get("prompt_language") == "pt" else
                       "The second image is a visual mask guide. ")
        prompt = instruction + prompt
    parts.append({"text": prompt})
    image_config = {"imageOutputOptions": {"mimeType": "image/png"}}
    if not opaque_matte:
        image_config["imageSize"] = f"{w}x{h}"
    return {
        "dry_run": True, "transport_enabled": False, "model": MODEL, "authentication": "ADC/OAuth outside this tool",
        "endpoint": f"https://aiplatform.googleapis.com/v1/projects/{cloud_project}/locations/global/publishers/google/models/{MODEL}:generateContent",
        "batch": batch, "attachments": attachments,
        "cost": {"currency": "USD", "operator_estimate_per_call": str(price), "planned_calls": max_calls,
                 "operator_budget": str(budget), "estimated_max": str(price * max_calls),
                 "within_budget": 0 < price * max_calls <= budget, "authorized_calls": 0, "charged": "0"},
        "expected_return": {"format": "PNG", "dimensions": [w, h], "filename": page["return"],
                            "alpha_requires_verification": True},
        "request_template": {"contents": [{"role": "user", "parts": parts}], "generationConfig": {
            "responseModalities": ["TEXT", "IMAGE"], "imageConfig": image_config,
        }},
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    inventory = commands.add_parser("inventory")
    inventory.add_argument("root", type=Path)
    inventory.add_argument("--include", action="append", required=True)
    inventory.add_argument("--out", type=Path, required=True)
    validate = commands.add_parser("validate")
    validate.add_argument("plan", type=Path)
    for command in ("build", "inspect-refs"):
        sub = commands.add_parser(command)
        sub.add_argument("plan", type=Path)
        sub.add_argument("--root", type=Path, required=True)
        sub.add_argument("--out", type=Path, required=True)
        sub.add_argument("--vanilla-jar", type=Path)
    zip_cmd = commands.add_parser("archive")
    zip_cmd.add_argument("package", type=Path)
    zip_cmd.add_argument("out", type=Path)
    review = commands.add_parser("revision")
    review.add_argument("package", type=Path)
    review.add_argument("batch")
    review.add_argument("returned", type=Path)
    review.add_argument("defects", type=Path)
    review.add_argument("--out", type=Path, required=True)
    preview = commands.add_parser("dry-run")
    preview.add_argument("package", type=Path)
    preview.add_argument("batch")
    preview.add_argument("--cloud-project", required=True)
    preview.add_argument("--opaque-matte")
    preview.add_argument("--usd-per-call", default="0")
    preview.add_argument("--max-calls", default=1, type=int)
    preview.add_argument("--budget-usd", default="0")
    preview.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    try:
        if args.command == "inventory":
            args.out.parent.mkdir(parents=True, exist_ok=True)
            write_json(args.out, scan(args.root.resolve(), args.include))
        elif args.command == "validate":
            plan = validate_manifest(read_json(args.plan))
            pages = plan_pages(plan)
            print(f"{len(plan['assets'])} IDs · {len(pages)} páginas")
        elif args.command == "build":
            print(build(args.plan, args.root, args.out, args.vanilla_jar))
        elif args.command == "inspect-refs":
            inspect_references(args.plan, args.root, args.out, args.vanilla_jar)
        elif args.command == "archive":
            archive(args.package, args.out)
        elif args.command == "revision":
            revision(args.package, args.batch, args.returned, args.defects, args.out)
        else:
            args.out.parent.mkdir(parents=True, exist_ok=True)
            write_json(args.out, dry_run(args.package, args.batch, args.cloud_project,
                                         args.opaque_matte, args.usd_per_call, args.max_calls, args.budget_usd))
    except (ValueError, KeyError, TypeError, ArithmeticError, OSError, zipfile.BadZipFile) as error:
        parser.exit(1, f"Art pack: {error}\n")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="backslashreplace")
    main()
