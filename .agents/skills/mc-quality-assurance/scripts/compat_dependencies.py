"""Check the selected artifacts against the Minecraft 1.21.1 / NeoForge / Java 21 profile."""

import io
import json
import os
import re
import subprocess
import tomllib
import zipfile
from pathlib import Path

from local_api import classpath_files

TOML = "META-INF/neoforge.mods.toml"
JARJAR = "META-INF/jarjar/metadata.json"
MR_ENTRY = re.compile(r"META-INF/versions/(\d+)/(.+)")
MAX_CLASS_MAJOR = 65
PROPERTY_PREFIX = "$" "{"


def findings(data, extras, side, java, timeout):
    paths = classpath_files(data, extras)
    if not paths:
        raise ValueError("supply --classpath or at least one --jar")
    problems = profile_findings(data, paths)
    minecraft = {item.rsplit(":", 1)[-1] for item in data.get("components", [])
                 if item.startswith("net.neoforged:minecraft-dependencies:")}
    installed = {"minecraft": minecraft or {"1.21.1"}}
    neo = {item.rsplit(":", 1)[-1] for item in data.get("components", [])
           if item.startswith("net.neoforged:neoforge:")}
    for path in paths:
        result = re.fullmatch(r"neoforge-(21\.1\.\d+)(?:-merged|-universal)?\.jar", path.name)
        if result:
            neo.add(result[1])
    if neo:
        installed["neoforge"] = neo
    checks = []
    for path in paths:
        if not path.exists():
            problems.append(issue("error", "missing-artifact", path, "resolved file is missing; refresh the Gradle manifest"))
        elif path.suffix.lower() == ".jar":
            try:
                with zipfile.ZipFile(path) as archive:
                    inspect(archive, path, installed, checks, problems)
            except (OSError, ValueError, KeyError, TypeError, zipfile.BadZipFile) as error:
                problems.append(issue("error", "artifact-format", path, str(error)))

    comparisons = []
    for path, dependency in checks:
        applicability = dependency.get("side", "BOTH").lower()
        if side != "both" and applicability not in ("both", side):
            continue
        mod_id = dependency["modId"]
        kind = dependency.get("type", "required")
        version_range = dependency.get("versionRange", "")
        versions = installed.get(mod_id)
        if not versions:
            if kind == "required":
                problems.append(issue("warning", "required-mod-unresolved", path,
                                      f"{mod_id} is absent from the provided classpath; inspect the selected run"))
            continue
        if len(versions) > 1:
            problems.append(issue("warning", "mod-version-ambiguous", path,
                                  f"{mod_id} has multiple versions in supplied artifacts"))
            continue
        if kind in {"required", "optional", "incompatible"}:
            if not version_range.strip():
                if kind == "incompatible":
                    problems.append(issue("error", "mod-conflict", path, f"incompatible mod {mod_id} is present"))
                continue
            comparisons.append((path, mod_id, kind, next(iter(versions)), version_range))

    return problems + compare_ranges(paths, comparisons, java, timeout)


def issue(level, code, path, message):
    return {"level": level, "code": code, "file": str(path), "line": 1, "message": message}


def profile_findings(data, paths):
    components = data.get("components", [])
    mismatched = [component for component in components if (
        component.startswith("net.neoforged:neoforge:") and not component.rsplit(":", 1)[-1].startswith("21.1.")
        or component.startswith("net.neoforged:minecraft-dependencies:") and component.rsplit(":", 1)[-1] != "1.21.1"
        or component.startswith(("net.minecraftforge:forge:", "net.fabricmc:fabric-loader:"))
    )]
    mismatched += [path.name for path in paths if re.match(r"neoforge-\d+\.\d+\.", path.name)
                   and not path.name.startswith("neoforge-21.1.")]
    return [issue("error", "resolved-profile", value,
                  "outside the Minecraft 1.21.1 / NeoForge 21.1.x profile")
            for value in dict.fromkeys(mismatched)]


def header(archive):
    try:
        content = archive.read("META-INF/MANIFEST.MF").decode("utf-8", errors="replace")
    except KeyError:
        return {}
    # Read the main manifest attributes, joining continuation lines.
    fields = content.replace("\r\n", "\n").replace("\n ", "").split("\n\n", 1)[0]
    pairs = [line.split(":", 1) for line in fields.splitlines() if ":" in line]
    return {key.lower(): value.strip() for key, value in pairs}


def inspect(archive, path, installed, checks, problems, depth=0):
    names = archive.namelist()
    properties = header(archive)
    if TOML in names:
        data = tomllib.loads(archive.read(TOML).decode("utf-8-sig"))
        for mod in data.get("mods", []):
            if not isinstance(mod, dict) or not isinstance(mod.get("modId"), str):
                raise ValueError("invalid mod entry in NeoForge metadata")
            version = mod.get("version", "")
            if not isinstance(version, str):
                raise ValueError("NeoForge mod version must be a string")
            if version == PROPERTY_PREFIX + "file.jarVersion}":
                version = properties.get("implementation-version", "")
            if version and PROPERTY_PREFIX not in version:
                installed.setdefault(mod["modId"], set()).add(version)
        dependencies = data.get("dependencies", {})
        if not isinstance(dependencies, dict):
            raise ValueError("NeoForge dependencies must be a TOML table")
        for group in dependencies.values():
            if not isinstance(group, list):
                raise ValueError("NeoForge dependency groups must be arrays")
            for dependency in group:
                if not isinstance(dependency, dict) or not isinstance(dependency.get("modId"), str):
                    raise ValueError("invalid NeoForge dependency entry")
                if any(not isinstance(dependency.get(key, ""), str) for key in ("side", "type", "versionRange")):
                    raise ValueError("NeoForge dependency fields must be strings")
                checks.append((path, dependency))
    elif any(name in names for name in ("fabric.mod.json", "quilt.mod.json", "META-INF/mods.toml")):
        problems.append(issue("error", "foreign-mod-metadata", path,
                              "mod metadata for another loader and no NeoForge metadata"))

    incompatible = incompatible_class(archive, names, properties.get("multi-release", "").lower() == "true")
    if incompatible:
        name, major = incompatible
        problems.append(issue("error", "java-bytecode", path,
                              f"{name} has class major {major}; Java 21 accepts up to {MAX_CLASS_MAJOR}"))
    if JARJAR not in names:
        return
    for nested in json.loads(archive.read(JARJAR))["jars"]:
        name = nested["path"]
        nested_path = f"{path}!{name}"
        entry = archive.getinfo(name)
        if depth >= 3 or entry.file_size > 64 * 1024 * 1024:
            problems.append(issue("warning", "nested-not-checked", nested_path, "nested JAR exceeds audit bounds"))
            continue
        with zipfile.ZipFile(io.BytesIO(archive.read(entry))) as child:
            inspect(child, nested_path, installed, checks, problems, depth + 1)


def incompatible_class(archive, names, multi_release):
    selected = {}
    for name in names:
        if not name.endswith(".class") or name.endswith("module-info.class"):
            continue
        key, version = name, 0
        if name.startswith("META-INF/"):
            match = MR_ENTRY.fullmatch(name) if multi_release else None
            if not match or not 9 <= int(match[1]) <= 21:
                continue
            key, version = match[2], int(match[1])
        if key not in selected or version >= selected[key][0]:
            selected[key] = (version, name)
    for _, name in selected.values():
        with archive.open(name) as stream:
            data = stream.read(8)
        if len(data) == 8 and data[:4] == b"\xca\xfe\xba\xbe":
            major = int.from_bytes(data[6:8], "big")
            if major > MAX_CLASS_MAJOR:
                return name, major
    return None


def compare_ranges(paths, comparisons, java, timeout):
    if not comparisons:
        return []
    maven = next((path for path in paths if path.is_file() and path.name.startswith("maven-artifact-")), None)
    lang = next((path for path in paths if path.is_file() and path.name.startswith("commons-lang3-")), None)
    if not maven or not lang:
        return [issue("warning", "ranges-not-checked", "classpath",
                      "Maven artifact or Commons Lang is missing; use the actual Gradle classpath to evaluate mod ranges")]
    pairs = []
    for _, _, _, version, constraint in comparisons:
        if any(char in version + constraint for char in "\t\r\n"):
            raise ValueError("invalid whitespace in dependency range")
        pairs.append(f"{version}\t{constraint}")
    bridge = Path(__file__).with_name("MavenRanges.java")
    completed = subprocess.run([java(), "-cp", os.pathsep.join(map(str, (maven, lang))), str(bridge)],
                               capture_output=True, input="\n".join(pairs) + "\n", text=True,
                               encoding="utf-8", timeout=timeout)
    results = completed.stdout.splitlines()
    if completed.returncode or len(results) != len(comparisons):
        raise ValueError(completed.stderr.strip() or "Maven range evaluation produced an incomplete result")
    problems = []
    for (path, mod, kind, version, constraint), result in zip(comparisons, results):
        if result not in ("true", "false"):
            problems.append(issue("error", "invalid-version-range", path, f"{mod}: {constraint}"))
        elif (result == "true") == (kind == "incompatible"):
            problems.append(issue("error", "mod-version-range", path,
                                  f"{mod} {version} conflicts with {kind} range {constraint}"))
    return problems
