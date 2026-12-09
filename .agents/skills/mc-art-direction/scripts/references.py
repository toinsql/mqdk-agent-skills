"""Select a small set of primary Minecraft art, gameplay or implementation references."""

import argparse
import json
import sys
import unicodedata
from collections import Counter
from pathlib import Path

LIBRARY = Path(__file__).resolve().parents[1] / "references/biblioteca"
CATALOG = LIBRARY / "catalogo.jsonl"
TOPICS = {
    "materiais.md": "metais pedra madeira cristais paleta variantes materiais construcao moveis modelagem",
    "organicos.md": "vegetacao agricultura alimentos fauna silhueta comportamento biomas",
    "movimento.md": "animacao audio vfx ambiente game-feel movimento combate telegraph",
    "espacos.md": "estruturas exploracao composicao terreno iluminacao biomas",
    "interacao.md": "ux interfaces interacao acessibilidade maquinas redstone armazenamento",
    "sobrevivencia.md": "progressao sobrevivencia economia equipamentos transporte loot alquimia",
}
ALIASES = {
    "cultivo": "agricultura", "cultivos": "agricultura", "plantas": "vegetacao", "planta": "vegetacao",
    "coelho": "fauna", "lebre": "fauna", "animal": "fauna", "interface": "interfaces", "gui": "interfaces",
    "menu": "interfaces", "lingote": "metais", "liga": "metais", "metal": "metais",
    "marcador": "exploracao", "bussola": "exploracao", "relogio": "exploracao",
}


def load_catalog(path=CATALOG):
    with path.open(encoding="utf-8") as stream:
        return [json.loads(line) for line in stream if line.strip()]


def normalize(value):
    return "".join(char for char in unicodedata.normalize("NFKD", value.casefold())
                   if not unicodedata.combining(char))


def projection(row, view):
    result = {key: row[key] for key in ("id", "nome", "escopo", "temas", "transferir")}
    result["pagina"] = row["fontes"]["pagina"]
    if view == "arte":
        result["arte"] = row["arte"]
        if "galeria" in row["fontes"]:
            result["galeria"] = row["fontes"]["galeria"]
    elif view == "gameplay":
        result["gameplay"] = row["gameplay"]
    else:
        result["tecnica"] = row["tecnica"]
        result["alvo"] = row["distribuicao"]["neoforge_1211"]
    return result


def query(rows, terms, args):
    words = set(normalize(" ".join(terms)).split())
    topics = {ALIASES.get(word, word) for word in words}

    def rank(row):
        tags = set(row["temas"])
        names = set(normalize(row["nome"] + " " + row["id"].replace("-", " ")).split())
        hits = 4 * len(topics & tags) + 2 * len(words & names)
        if not hits:
            return 0
        return hits * 10 + row["prioridade"] + (2 if args.view == "arte" and row["arte"] else 0)

    found = [(rank(row), row) for row in rows if
             (args.include_archive or row["status"] == "selecionada")
             and (not args.group or args.group in row["grupos"])
             and (not args.target or row["distribuicao"]["neoforge_1211"]["situacao"] == "publicado")
             and (not args.reviewed or row["arte"])
             and (args.view != "tecnica" or row["tecnica"])]
    hits = sorted(((-score, row["nome"], row) for score, row in found if score),
                  key=lambda hit: hit[:2])
    guides = [str(LIBRARY / name) for name, tags in TOPICS.items() if topics.intersection(tags.split())]
    return {"guias": guides[:2], "total": len(hits),
            "referencias": [projection(row, args.view) for _, __, row in hits[:args.limit]]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    search = sub.add_parser("search")
    search.add_argument("terms", nargs="+", help="specialties listed by topics or terms from a project name")
    search.add_argument("--view", choices=("arte", "gameplay", "tecnica"), default="arte")
    search.add_argument("--limit", type=int, choices=range(1, 7), default=3, metavar="1..6")
    search.add_argument("--group", help="original curation group listed by stats")
    search.add_argument("--target", action="store_true", help="require a published 1.21.1 NeoForge artifact")
    search.add_argument("--reviewed", action="store_true", help="require an actual visual observation")
    search.add_argument("--include-archive", action="store_true")
    get = sub.add_parser("get")
    get.add_argument("id", help="exact id from search")
    sub.add_parser("topics")
    sub.add_parser("stats")
    args = parser.parse_args()

    if args.command == "topics":
        result = {str(LIBRARY / guide): themes.split() for guide, themes in TOPICS.items()}
    else:
        rows = load_catalog()
        if args.command == "search":
            result = query(rows, args.terms, args)
        elif args.command == "get":
            result = next((row for row in rows if row["id"] == args.id), None)
            if not result:
                parser.exit(1, f"Unknown reference ID: {args.id}\n")
        else:
            result = {
                "total": len(rows),
                "grupos": Counter(g for row in rows for g in row["grupos"]),
                "curadoria": Counter(row["status"] for row in rows),
                "neo_1211": Counter(row["distribuicao"]["neoforge_1211"]["situacao"] for row in rows),
                "observacoes_visuais": sum(bool(row["arte"]) for row in rows),
                "tecnicas": Counter(row["tecnica"]["evidencia"] for row in rows if row["tecnica"]),
            }
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="backslashreplace")
    main()

