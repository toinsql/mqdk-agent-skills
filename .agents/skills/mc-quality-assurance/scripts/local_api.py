"""Lookup symbols and resources in the ordered, local Gradle classpath."""

import json
import re
import sqlite3
import subprocess
import zipfile
import zlib
from contextlib import contextmanager
from pathlib import Path

CLASS = re.compile(r"(?:[A-Za-z_$][\w$]*\.)*[A-Za-z_$][\w$]*")
MOD_BUS = "net.neoforged.fml.event.IModBusEvent"
GAME_EVENT = "net.neoforged.bus.api.Event"


def manifest(path):
    return json.loads(path.read_text(encoding="utf-8-sig")) if path else {}


def classpath_files(data, extra=()):
    return list(dict.fromkeys(Path(path).resolve() for path in [*data.get("files", ()), *extra]))


def stamp(path):
    stat = path.stat()
    return f"{stat.st_size}:{stat.st_mtime_ns}:{stat.st_ctime_ns}:{stat.st_ino}"


@contextmanager
def catalog(paths, cache=None):
    if cache is None:
        yield Catalog(paths)
        return
    cache.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(cache)
    try:
        db.execute("""CREATE TABLE IF NOT EXISTS entries (
            source TEXT, kind TEXT, version TEXT, content BLOB,
            PRIMARY KEY (source, kind))""")
        yield Catalog(paths, db)
    finally:
        db.close()


class Catalog:
    def __init__(self, paths, db=None):
        self.paths = paths
        self.db = db
        self._sets = {}
        self._api = {}

    def cached(self, path, kind, producer, extra=""):
        if self.db is None or not path.is_file():
            return producer()
        before = stamp(path)
        version = before + extra
        row = self.db.execute(
            "SELECT content FROM entries WHERE source=? AND kind=? AND version=?",
            (str(path), kind, version),
        ).fetchone()
        if row:
            return json.loads(zlib.decompress(row[0]))
        data = producer()
        if stamp(path) == before:
            # Commit each completed entry so readers never depend on pending writes.
            with self.db:
                self.db.execute("INSERT OR REPLACE INTO entries VALUES (?, ?, ?, ?)",
                                (str(path), kind, version, zlib.compress(json.dumps(data).encode("utf-8"))))
        return data

    def entries(self, path, kind):
        key = path, kind
        if key in self._sets:
            return self._sets[key]

        def collect():
            if path.is_dir():
                if kind == "classes":
                    files = path.rglob("*.class")
                else:
                    files = (file for area in ("assets", "data") for file in (path / area).rglob("*") if file.is_file())
                names = (file.relative_to(path).as_posix() for file in files)
                return select(names, kind)
            if path.suffix.lower() in (".jar", ".zip") and path.is_file():
                with zipfile.ZipFile(path) as jar:
                    return select(jar.namelist(), kind)
            return []

        entries = dict.fromkeys(self.cached(path, kind, collect))
        self._sets[key] = entries
        return entries

    def find(self, query, kind, limit):
        matches = {}
        for path in self.paths:
            for name in self.entries(path, kind):
                if query.casefold() in name.casefold():
                    matches.setdefault(name, path)
        return sorted(matches.items(), key=lambda match: (
            match[0].casefold() != query.casefold(),
            kind == "classes" and match[0].rsplit(".", 1)[-1].casefold() != query.casefold(),
            len(match[0]), match[0]))[:limit]

    def class_exact(self, binary_name):
        if not CLASS.fullmatch(binary_name):
            return None
        # Java imports spell nested types with dots; classfiles use dollar signs.
        parts = binary_name.split(".")
        for i in range(len(parts) - 1, -1, -1):
            name = ".".join(parts[:i] + ["$".join(parts[i:])])
            path = next((path for path in self.paths if name in self.entries(path, "classes")), None)
            if path is not None:
                return name, path
        return None

    def named_classes(self, simple_name):
        matches = {}
        for path in self.paths:
            for name in self.entries(path, "classes"):
                if name.rsplit(".", 1)[-1] == simple_name:
                    matches.setdefault(name, path)
                if len(matches) == 2:
                    return list(matches.items())
        return list(matches.items())

    def declarations(self, name, path, javap, timeout):
        if not CLASS.fullmatch(name):
            raise ValueError(f"invalid JVM binary name: {name}")
        key = name, path
        if key in self._api:
            return self._api[key]

        def inspect():
            process = subprocess.run(
                [javap, "--multi-release", "21", "-classpath", str(path), "-protected", "-s", name],
                capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout,
            )
            if process.returncode:
                raise ValueError(process.stderr.strip() or f"javap could not inspect {name}")
            return process.stdout.splitlines()

        binary = Path(javap).resolve()
        rows = self.cached(path, f"javap:{name}", inspect, f":{binary}:{stamp(binary)}")
        self._api[key] = rows
        return rows

    def event_bus(self, root, javap, timeout):
        parents = [root]
        visited = set()
        saw_event = False
        unresolved = False
        while parents:
            name, path = parents.pop()
            if name in visited:
                continue
            if name == MOD_BUS:
                return "mod"
            if name == GAME_EVENT:
                saw_event = True
                continue
            visited.add(name)
            lines = self.declarations(name, path, javap, timeout)
            for parent in super_types(lines):
                if parent == MOD_BUS:
                    return "mod"
                if parent == GAME_EVENT:
                    saw_event = True
                elif not parent.startswith("java."):
                    defined = self.class_exact(parent)
                    if defined:
                        parents.append(defined)
                    else:
                        unresolved = True
        if unresolved:
            return "unknown (missing supertype)"
        return "game (no IModBusEvent marker)" if saw_event else "not a NeoForge Event"


def select(names, kind):
    if kind == "classes":
        return sorted({name[:-6].replace("/", ".") for name in names
                       if name.endswith(".class") and not name.startswith("META-INF/")
                       and name != "module-info.class"})
    return sorted({name for name in names if name.startswith(("assets/", "data/"))
                   and not name.endswith("/")})


def super_types(lines):
    header = next((line for line in lines if re.search(r"\b(?:class|interface|enum)\s", line)
                   and line.endswith("{")), "")
    depth = 0
    raw = []
    for char in header:
        if char == "<":
            depth += 1
        elif char == ">":
            depth -= 1
        elif not depth:
            raw.append(char)
    tokens = re.split(r"\b(?:extends|implements)\b", "".join(raw))[1:]
    return [word for token in tokens for word in re.split(r"[,\s{]+", token) if CLASS.fullmatch(word)]


def methods(lines, owner, member, descriptor):
    for line, following in zip(lines, lines[1:]):
        if not following.strip().startswith("descriptor: ("):
            continue
        head = line.partition("(")[0].split()
        if not head:
            continue
        spelling = "<init>" if head[-1] == owner else head[-1].rsplit(".", 1)[-1]
        if spelling != member:
            continue
        actual = following.split(":", 1)[1].strip()
        if descriptor is None or actual == descriptor:
            yield line, following


def lookup_context(args):
    data = manifest(args.classpath)
    paths = classpath_files(data, args.jars)
    if not paths:
        raise ValueError("supply --classpath or at least one --jar")
    missing = [path for path in paths if not path.exists()]
    if missing:
        raise ValueError(f"stale classpath; missing {missing[0]}. Re-run classpath or remove the explicit missing path")
    cache = None if args.no_cache or not args.classpath else args.classpath.resolve().parent / ".mqdk-api.sqlite3"
    return paths, cache


def query_api(args, javap):
    if args.descriptor and not args.method:
        raise ValueError("--descriptor requires --method")
    paths, cache = lookup_context(args)
    with catalog(paths, cache) as index:
        query = args.symbol.replace("/", ".")
        exact = index.class_exact(query) if "." in query else None
        strict = args.exact or args.method or args.event
        if exact:
            results = [exact]
        elif strict:
            results = index.named_classes(query) if "." not in query else []
        else:
            results = index.find(query, "classes", max(args.limit, 2))
        if not results:
            raise ValueError(f"no matching class for {args.symbol!r}")
        if strict and len(results) != 1:
            raise ValueError("ambiguous class; use its fully qualified name")
        if args.members is None and not args.method and not args.event:
            for name, origin in results[:args.limit]:
                print(f"{name}  [{origin.name}]")
            return 0
        named = [entry for entry in results if entry[0].rsplit(".", 1)[-1] == query]
        if len(named) > 1 or (not named and len(results) != 1):
            raise ValueError("ambiguous class; use its fully qualified name")
        name, origin = named[0] if named else results[0]
        if args.event:
            bus = index.event_bus((name, origin), javap, args.timeout)
            print(f"{name} [{origin.name}] {bus}")
            if bus.startswith(("unknown", "not a")):
                return 1
        if args.method:
            rows = index.declarations(name, origin, javap, args.timeout)
            found = [row for pair in methods(rows, name, args.method, args.descriptor) for row in pair]
            if not found:
                raise ValueError(f"{name} has no matching declared method {args.method}{args.descriptor or ''}")
            print(f"{name} [{origin.name}]")
            for row in found[:2 * args.limit]:
                print(row)
        elif args.members is not None:
            rows = index.declarations(name, origin, javap, args.timeout)
            selected = [row for row in rows if not row.startswith("    descriptor:")]
            if args.members:
                selected = [row for row in selected if args.members.casefold() in row.casefold()]
            if not selected:
                raise ValueError(f"{name} has no matching members {args.members!r}")
            print("\n".join(selected[:args.limit]))
            if len(selected) > args.limit:
                print(f"... {len(selected) - args.limit} line(s) omitted; raise --limit")
    return 0


def query_resource(args):
    paths, cache = lookup_context(args)
    with catalog(paths, cache) as index:
        results = index.find(args.resource.replace(":", "/"), "resources", args.limit)
        if not results:
            raise ValueError(f"no matching installed resource for {args.resource!r}")
        if args.show and not any(key == args.resource for key, _ in results):
            raise ValueError("--show requires the complete assets/... or data/... path")
        for key, path in results:
            print(f"{key}  [{path.name}]")
            if args.show and key == args.resource:
                if not key.endswith((".json", ".mcmeta")):
                    raise ValueError("--show supports JSON and MCMETA")
                if path.is_dir():
                    with (path / key).open("rb") as handle:
                        data = handle.read(128 * 1024 + 1)
                else:
                    with zipfile.ZipFile(path) as jar, jar.open(key) as handle:
                        data = handle.read(128 * 1024 + 1)
                if len(data) > 128 * 1024:
                    raise ValueError("resource exceeds the preview size limit")
                formatted = json.dumps(json.loads(data), indent=2, ensure_ascii=False)
                print(formatted[:2400] + ("\n... preview truncated" if len(formatted) > 2400 else ""))
                break
    return 0
