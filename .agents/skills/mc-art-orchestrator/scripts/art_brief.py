"""Render human briefs and model instructions from reviewed editorial data."""

import html
import json
from collections import defaultdict

from art_manifest import indexed

BRIEF_LABELS = {
    "purpose": ("Game purpose", "Função no jogo"), "form": ("Shape", "Forma"),
    "orientation": ("Orientation", "Orientação"), "detail": ("Material and detail", "Material e detalhe"),
    "originality": ("Original design", "Identidade original"), "defects": ("Defects to fix", "Defeitos a corrigir"),
    "restrictions": ("Do not", "Restrições"), "acceptance": ("Acceptance", "Aceitação")
}
BIBLE_LABELS = {
    "version": "Versão", "fantasy": "Fantasia", "style": "Estilo", "user_requirements": "Requisitos do usuário",
    "director_decisions": "Decisões reversíveis da direção", "official_cues": "Convenções Minecraft",
    "original_cues": "Identidade original", "silhouette": "Silhueta", "proportions": "Proporções",
    "perspective": "Perspectiva", "lighting": "Iluminação", "contrast": "Contraste", "density": "Densidade",
    "geometry": "Geometria", "alpha": "Transparência", "vfx": "Efeitos", "ui": "Interface",
    "family_rules": "Regras de família", "review": "Revisão"
}


def one_line(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True)


def art_bible(plan):
    bible = plan["art_bible"]
    lines = [f"# Direção de arte · {plan['project']} / {plan['revision']}"]
    for key, label in BIBLE_LABELS.items():
        value = bible[key]
        lines.extend(["", f"## {label}", ""])
        lines.extend([f"- {item}" for item in value] if isinstance(value, list) and value
                     else [value or "Sem requisitos registrados."])
    lines.extend(["", "## Rampas por material", ""])
    for key, palette in sorted(bible["palettes"].items()):
        lines.append(f"- {key} · {' → '.join(palette['ramp'])}. {palette.get('exception', '')}".rstrip())
    lines.extend(["", "## Famílias e cenas", ""])
    for family in sorted(plan["families"], key=lambda row: row["id"]):
        lines.append(f"- {family['id']} {family['name']} · {family['brief']} Cena de revisão · {family['scene']}")
    return "\n".join(lines)


def ref_index(refs, provenance, cards):
    lines = ["# Índice de referências", "",
             "Use pixels nativos para comparar a grade. Consulte imagens de aparência para forma e contexto.", ""]
    for ref in sorted(refs, key=lambda row: row["id"]):
        key = ref["id"]
        record = provenance[key]
        publication = {"local-only": "restrita ao ambiente local",
                       "portable": "autorizada para o pacote e o provedor", "link": "consulta por link"}
        lines.extend([f"## {key} · {ref['title']}", "",
                      f"{ref['section']} / {ref['aspect']} · {ref['kind']} · {publication[record['status']]}",
                      f"{ref['author']} · {ref['version']} · {ref['license']}",
                      f"Permissões · {ref['rights']['basis']}",
                      f"Princípio · {ref['principle']}",
                      f"Observação · {ref['observation']}",
                      f"SHA-256 · {record['sha256'] or 'sem arquivo verificado'}",
                      f"Folha · {cards.get(key, 'sem imagem incluída')}",
                      (f"[Fonte]({ref['source']})" if ref["source"].startswith(("https://", "http://"))
                       else f"Fonte · `{ref['source']}`"), ""])
    return "\n".join(lines)


def graph(plan):
    result = defaultdict(list)
    for relation in sorted(plan["relations"], key=lambda row: (row["from"], row["to"], row["role"], row["detail"])):
        source, target, role, detail = (relation[k] for k in ("from", "to", "role", "detail"))
        result[source].append(("→", target, role, detail))
        result[target].append(("←", source, role, detail))
    return result


def correspondence(plan, pages):
    assets = indexed(plan["assets"])
    families = indexed(plan["families"])
    places = {asset_id: (page["id"], cell["production"])
              for page in pages for asset_id, cell in page["slots"].items()}
    rows = ["# Correspondências por ID", ""]
    diagram = ["flowchart LR"]
    for family_id, family in sorted(families.items()):
        rows.extend([f"## {family_id} · {family['name']}", ""])
        diagram.append(f'  subgraph {family_id}["{html.escape(family["name"])}"]')
        for asset_id, asset in sorted(assets.items()):
            if asset["family_id"] != family_id:
                continue
            location = asset["destination"]
            diagram.append(f'    {asset_id}["{asset_id} {html.escape(asset["name"])}"]')
            origin = "proposto" if location["proposed"] else "existente"
            rows.append(f"- **{asset_id} {asset['name']}** · {asset['status']} / {asset['action']} · "
                        f"{origin} · `{location['path']}` · {location['locator']}")
            if asset_id in places:
                page, rect = places[asset_id]
                rows.append(f"  - Produção · {page}, {rect}")
            rows.append(f"  - Evidência · {' / '.join(asset['evidence'])}")
        diagram.append("  end")
        rows.append("")
    rows.extend(["## Relações explícitas", ""])
    for source, related in sorted(graph(plan).items()):
        for arrow, target, role, detail in related:
            if arrow == "→":
                rows.append(f"- {source} → {target} · {role} · {detail}")
                diagram.append(f'  {source} -->|"{role}"| {target}')
    rows.extend(["", "```mermaid", *diagram, "```"])
    return "\n".join(rows)


def page_references(plan, page):
    assets, families = indexed(plan["assets"]), indexed(plan["families"])
    links = graph(plan)
    direct = set(page["slots"])
    neighbors = {other for asset_id in direct for _, other, _, _ in links[asset_id]}
    ids = set()
    for asset_id in direct | neighbors:
        asset = assets[asset_id]
        ids.update(asset["reference_ids"])
        ids.update(families[asset["family_id"]]["reference_ids"])
        ids.update(asset.get("model", {}).get("views", {}).values())
    return [ref for ref in plan["references"] if ref["id"] in ids]


def brief_cells(plan, page, pt):
    bible, assets = plan["art_bible"], indexed(plan["assets"])
    families = indexed(plan["families"])
    relations = graph(plan)
    lines = []
    for key, slot in sorted(page["slots"].items()):
        asset = assets[key]
        family = families[asset["family_id"]]
        raster = asset["raster"]
        native_w, native_h = slot["native"]
        lines.extend(["", f"## {key} · {asset['name']} · {asset['action']} · {family['id']}",
                      f"{'Família' if pt else 'Family'} · {family['name'] if pt else family['brief']}",
                      f"{'Destino' if pt else 'Destination'} · {asset['destination']['path']} · {asset['destination']['locator']}",
                      f"{'Nativo' if pt else 'Native'} {native_w}×{native_h} · "
                      f"{'produção' if pt else 'production'} {slot['production']} · slot {slot['slot']} · "
                      f"{raster['density']['value']} {raster['density']['unit']} · {raster['projection']} · alpha {raster['alpha']}"])
        if raster["density"].get("exception"):
            lines.append(f"{'Exceção' if pt else 'Density exception'} · {raster['density']['exception']}")
        for material in raster["materials"]:
            palette = bible["palettes"][material]
            lines.append(f"{material} · {' → '.join(palette['ramp'])}. {palette.get('exception', '')}".rstrip())
        if pt and "summary_pt" in asset:
            lines.append(f"- Decisão · {asset['summary_pt']}")
        else:
            for field, labels in BRIEF_LABELS.items():
                lines.append(f"- {labels[int(pt)]} · {asset['brief'][field]}")
        for ref_id, use in sorted(asset["brief"]["reference_use"].items()):
            lines.append(f"- {ref_id} · {use}")
        for arrow, other, role, detail in relations[key]:
            other_asset = assets[other]
            lines.append(f"- {arrow} {other} {other_asset['name']} · {role} · {detail}")
            if other_asset["kind"] == "model":
                lines.append(f"  - {'Modelo, vistas ortográficas' if pt else 'Model and orthographic views'} · "
                             f"{one_line(other_asset['model'])}")
        for spec in ("uv", "ui", "vfx"):
            if spec in asset:
                lines.append(f"- {spec.upper()} · {one_line(asset[spec])}")
        if pt:
            lines.append(f"- Cenas · {family['scene']}")
            lines.append(f"- Evidência · {' / '.join(asset['evidence'])}")
    return lines


def transparent_background(pt):
    if pt:
        return ("O fundo do PNG deve ser transparente de verdade (canal alpha). Use alpha 0 no fundo, "
                "entre os sprites e nas margens vazias. Preserve a transparência gradual prevista por asset. "
                "Não pinte fundo branco, preto, quadriculado ou qualquer cor de preenchimento.")
    return ("The PNG background must be genuinely transparent (alpha channel). Use alpha 0 for the background, "
            "between sprites and in empty margins. Preserve intentional partial alpha where specified per asset. "
            "Do not paint a white, black, checkerboard, or other filled background.")


def batch_prompt(plan, page, refs, provenance):
    pt = plan.get("prompt_language", "en") == "pt"
    bible = plan["art_bible"]
    w, h = page["canvas"]
    scale = page["scale"]
    if pt:
        lines = ["Nano Banana 3 · pinte o raster original de Minecraft nas regiões editáveis do TARGET.png.",
                 f"Devolva um PNG RGBA de {w}×{h} pixels físicos. S={scale} pixels físicos por texel em ambos os eixos.",
                 f"Origem da grade {page['origin']}; coordenadas x,y com origem no topo esquerdo e limites direitos/inferiores exclusivos.",
                 "Use MASK.png (branco edita, preto preserva). CREATE começa vazio, EDIT parte do base e KEEP fica idêntico.",
                 "Preserve pixels protegidos, origem, tamanho de slots, silhuetas e UV travados e alpha real. Sem pixels fora da "
                 "máscara, texto, linhas, molduras extras, padrões de fundo, antialias, blur, gradientes lisos ou subpixels.",
                 "Use REF e guias técnicos como entradas separadas. Aproveite princípios, sem copiar motivos, contornos ou texturas.",
                 "Render ortográfico guia o volume. Pinte o atlas UV nas ilhas indicadas. Gere peças de UI separadas, com texto pelo jogo. "
                 "Respeite a ordem e a continuidade de frames VFX."]
    else:
        lines = ["Nano Banana 3 · paint original Minecraft raster art in the editable regions of TARGET.png.",
                 f"Return one {w}×{h} physical pixel RGBA PNG. S={scale} physical pixels per logical texel on both axes.",
                 f"Grid origin {page['origin']}; x,y starts at the top left; right and bottom bounds are exclusive.",
                 "Use MASK.png (white is editable, black is protected). CREATE starts blank, EDIT uses the base and KEEP stays identical.",
                 "Keep protected pixels, grid origin, slot size and location, locked silhouettes and UVs, and true alpha. "
                 "Do not add pixels outside the mask, text, gridlines, unrequested frames, background patterns, antialiasing, "
                 "blur, smooth gradients or subpixels.",
                 "Use REF and technical guides as separate inputs. Learn principles without copying motifs, outlines or textures.",
                 "Orthographic renders describe volume. Paint the UV atlas on its specified islands. Produce separate UI parts "
                 "with game-rendered text. Follow VFX frame order and continuity."]
    lines.insert(2, transparent_background(pt))
    attachments = [name for name in page["upload"] if name.startswith("refs/")]
    if attachments:
        label = "Folhas de referência deste lote" if pt else "Reference sheets for this batch"
        lines.append(f"{label} · {', '.join(attachments)}")
    lines.append("")
    lines.append(page["objective"])
    for key in ("fantasy", "style", "silhouette", "proportions", "perspective", "lighting", "contrast", "density", "geometry",
                "alpha", "vfx", "ui", "family_rules", "official_cues", "original_cues"):
        lines.append(f"- {bible[key]}")
    lines.append("")
    for ref in sorted(refs, key=lambda row: row["id"]):
        key = ref["id"]
        link_only = provenance[key]["status"] != "portable"
        status = ("só análise" if pt else "notes only") if link_only else ("imagem" if pt else "image")
        lines.append(f"- {key} {ref['title']} ({status}) · {ref['principle']}")
    lines.extend(brief_cells(plan, page, pt))
    return "\n".join(lines)


def human_brief(plan, page, refs, provenance, cards):
    lines = [f"# Lote {page['id']}", "", f"{plan['project']} / {plan['revision']} · "
             f"{page.get('objective_pt', page['objective'])}", "",
             f"Canvas {page['canvas']} px · S={page['scale']} · origem {page['origin']} · "
             f"célula {page['cell']} · margem mínima {page['padding']} px.",
             *brief_cells(plan, page, True), "", ref_index(refs, provenance, cards)]
    return "\n".join(lines)


def review_prompt(plan, page, edits):
    pt = plan.get("prompt_language", "en") == "pt"
    w, h = page["canvas"]
    scale = page["scale"]
    lines = [f"Nano Banana 3 · {plan['project']} / {plan['revision']} / {page['id']} · {w}×{h} RGBA PNG · S={scale}.",
             transparent_background(pt)]
    if pt:
        lines.append("Use RETURN-BASE.png e faça apenas as correções abaixo nas regiões brancas de REVIEW-MASK.png. "
                     "Preserve todos os pixels aprovados, inclusive o preto dentro dos slots. Mantenha alpha real, "
                     "paleta, origem, escala, UV e silhueta travada. Sem texto, blur ou antialias.")
    else:
        lines.append("Use RETURN-BASE.png and fix only the listed defects in the white regions of REVIEW-MASK.png. "
                     "Preserve every approved pixel, including black-mask regions inside the listed slots. "
                     "Keep true alpha, palette, origin, scale, UVs and locked silhouette. No text, blur or antialiasing.")
    assets = indexed(plan["assets"])
    for asset_id, edit in sorted(edits.items()):
        asset = assets[asset_id]
        lines.append(f"- {asset_id} {asset['name']} · {edit['physical_rect']} · {edit['defect']} · "
                     f"{asset['brief']['restrictions']} · {asset['brief']['acceptance']}")
    return "\n".join(lines)
