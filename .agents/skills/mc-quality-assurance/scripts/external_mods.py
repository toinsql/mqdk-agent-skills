"""Inspect and stage optional pinned NeoForge 1.21.1 development artifacts."""

import argparse
import hashlib
import json
import shutil
import sys
import tempfile
import tomllib
from pathlib import Path
from urllib.parse import unquote, urlparse
from urllib.request import Request, urlopen
from zipfile import BadZipFile, ZipFile

LOCK = Path(__file__).resolve().parent.parent / "references/neoforge-1.21.1/external-mods.lock.json"
PROFILE = json.loads(LOCK.read_text(encoding="utf-8"))
TOML = "META-INF/neoforge.mods.toml"
USER_AGENT = "MQDK local toolchain pin verifier"


def sha256(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def metadata(path):
    with ZipFile(path) as jar:
        text = jar.read(TOML).decode("utf-8")
        data = tomllib.loads(text)
        mods = [{"id": mod["modId"], "version": mod.get("version")} for mod in data["mods"]]
        nested = []
        if "META-INF/jarjar/metadata.json" in jar.namelist():
            nested = [
                {"path": item["path"], "id": item["identifier"],
                 "version": item["version"]["artifactVersion"]}
                for item in json.loads(jar.read("META-INF/jarjar/metadata.json"))["jars"]
            ]
            for entry in nested:
                jar.getinfo(entry["path"])
        major = 0
        for name in jar.namelist():
            if name.endswith(".class") and not name.startswith("META-INF/"):
                with jar.open(name) as stream:
                    header = stream.read(8)
                if header[:4] != b"\xca\xfe\xba\xbe" or len(header) != 8:
                    raise ValueError(f"invalid class file: {name}")
                major = max(major, int.from_bytes(header[6:8], "big"))
    return {"file": path.name, "sha256": sha256(path), "modLoader": data["modLoader"],
            "mods": mods, "requires": data.get("dependencies", {}),
            "nested": nested, "maxClassMajor": major}


def candidate(path, artifact):
    summary = metadata(path)
    if summary["sha256"] != artifact["sha256"]:
        raise ValueError(f"SHA-256 mismatch for {path.name}")
    if artifact["modId"] not in {mod["id"] for mod in summary["mods"]}:
        raise ValueError(f"expected mod id {artifact['modId']} in {path.name}")
    if summary["maxClassMajor"] > 65 or not summary["maxClassMajor"]:
        raise ValueError(f"{path.name} has unsupported Java bytecode for this profile")
    return summary


def obtain(cache, artifact):
    url = urlparse(artifact["url"])
    filename = unquote(url.path.split("/")[-1])
    if url.scheme != "https" or url.hostname != "cdn.modrinth.com" or Path(filename).name != filename:
        raise ValueError("unrecognized artifact URL")
    path = cache / filename
    if path.is_file():
        return path, candidate(path, artifact)
    cache.mkdir(parents=True, exist_ok=True)
    fd = tempfile.NamedTemporaryFile(dir=cache, prefix="download-", suffix=".tmp", delete=False)
    temp = Path(fd.name)
    try:
        request = Request(artifact["url"], headers={"User-Agent": USER_AGENT})
        with fd, urlopen(request, timeout=40) as source:
            if urlparse(source.url).hostname != url.hostname:
                raise ValueError("unexpected artifact redirect")
            shutil.copyfileobj(source, fd)
        summary = candidate(temp, artifact)
        temp.replace(path)
        summary["file"] = filename
        return path, summary
    finally:
        temp.unlink(missing_ok=True)


def stage(output, cache, profiles, mctest):
    if output.exists():
        raise ValueError("stage into a new directory")
    keys = list(dict.fromkeys(key for profile in profiles for key in PROFILE["profiles"][profile]))
    collected = {}
    for key in keys:
        artifact = PROFILE["artifacts"][key]
        path, summary = obtain(cache, artifact)
        collected[key] = (path, summary | {"pin": artifact["version"], "role": artifact["role"]})
    if mctest:
        summary = metadata(mctest)
        if {entry["id"] for entry in summary["mods"]} != {"mctest"} or not 0 < summary["maxClassMajor"] <= 65:
            raise ValueError("expected the dev-only MCTest 1.21.1 build for Java 21")
        collected["mctest"] = (mctest, summary | {"role": "test", "local": True})
    report = {"scope": "dev-runtime", "profiles": profiles,
              "artifacts": {key: row for key, (_, row) in collected.items()}}
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="mqdk-stage-", dir=output.parent) as temporary:
        staging = Path(temporary)
        for path, _ in collected.values():
            shutil.copy2(path, staging)
        (staging / "mqdk-artifacts.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
        staging.rename(output)
    return {"directory": str(output), "checked": list(collected)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    subs = parser.add_subparsers(dest="command", required=True)
    inspector = subs.add_parser("inspect", help="read actual NeoForge metadata and bytecode level")
    inspector.add_argument("jar", type=Path)
    staging = subs.add_parser("stage", help="stage verified optional JARs for a fresh dev fixture")
    staging.add_argument("--profile", action="append", choices=PROFILE["profiles"], default=[])
    staging.add_argument("--mctest-jar", type=Path)
    staging.add_argument("--out", required=True, type=Path)
    staging.add_argument("--cache", required=True, type=Path)
    arguments = parser.parse_args()
    try:
        if arguments.command == "inspect":
            result = metadata(arguments.jar)
        else:
            if not arguments.profile and arguments.mctest_jar is None:
                raise ValueError("select one or more profiles or supply a dev MCTest JAR")
            result = stage(arguments.out.resolve(), arguments.cache.resolve(),
                           arguments.profile, arguments.mctest_jar)
        print(json.dumps(result, indent=2))
        return 0
    except (OSError, BadZipFile, ValueError, KeyError) as error:
        print(error, file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
