"""Run bounded Minecraft mod checks using the consumer's Gradle Wrapper."""

import argparse
import io
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import zipfile
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
TASK_NAME = re.compile(r":?(?:[A-Za-z0-9_.-]+:)*[A-Za-z0-9_][A-Za-z0-9_.-]*")
LISTED_TASK = re.compile(r"^(" + TASK_NAME.pattern + r")(?= - |$)", re.MULTILINE)
BUILTIN_DENY = (
    r"(?:^|/)mctest(?:/|[-_.])", r"(?:^|/)mc[-_]?test[-_]bridge(?:/|[-_.])",
    r"(?:^|/)mcdev[-_]?debug[-_]?bridge(?:/|[-_.])", r"(?:^|/)debugbridge(?:/|[-_.])",
    r"^(?:tools|scripts)/", r"(?:^|/)gametests?/", r"\.bbmodel$",
    r"(?:^|/)[^/]*GameTests?\.class$",
)
GAME_TEST_PASS = re.compile(r"All ([1-9][0-9]*) required tests passed")
PACKAGE_CLIENT = re.compile(r"(?m)^\s*import\s+(?:static\s+)?(?:net.minecraft.client|com.mojang.blaze3d|net.neoforged.neoforge.client)\.")
FOREIGN_MARKERS = re.compile(
    r"\b(?:EntityRenderState|LivingEntityRenderState|ItemModelResolver)"
    r"\b|(?:import\s+net\.minecraftforge\.|import\s+net\.fabricmc\.)"
)
SCAN_RULES = {
    "main-mod-client": re.compile(r"(?m)^\s*@Mod(?:\(|\b)"),
    "mod-bus-event": re.compile(r"\b(?:RegisterPayloadHandlersEvent|RegisterKeyMappingsEvent|RegisterCapabilitiesEvent|RegisterClientReloadListenersEvent|GatherDataEvent|FMLClientSetupEvent|FMLCommonSetupEvent|RenderLevelStageEvent)\b"),
    "runtime-bus": re.compile(r"\bNeoForge\.EVENT_BUS\b"),
    "raw-render-state": re.compile(r"\bRenderSystem\.(?:enableBlend|disableBlend|depthMask|disableDepthTest|disableCull|setShaderColor)\s*\("),
    "async-state": re.compile(r"(?:CompletableFuture\.\w+Async\b|new\s+Thread\s*\(|\.parallelStream\s*\()"),
    "early-registry-read": re.compile(r"\bstatic\s+(?:final\s+)?[\w.<>?, ]+\s+\w+\s*=\s*[A-Z][A-Z0-9_]*\.get\(\)"),
}


def timestamp():
    return datetime.now(timezone.utc).isoformat()


def write_json(path, data):
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def read_log(path):
    return path.read_text(encoding="utf-8", errors="replace")


def stop(process):
    if process.poll() is not None:
        return
    try:
        if os.name == "nt":
            process.send_signal(signal.CTRL_BREAK_EVENT)
        else:
            os.killpg(process.pid, signal.SIGINT)
        process.wait(timeout=8)
    except (OSError, subprocess.TimeoutExpired):
        if os.name == "nt":
            subprocess.run(
                ["taskkill.exe", "/PID", str(process.pid), "/T", "/F"],
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False,
            )
        else:
            os.killpg(process.pid, signal.SIGKILL)
        process.wait(timeout=10)


def call(command, cwd, log, timeout, env=None, *, input_allowed=False):
    options = ({"creationflags": subprocess.CREATE_NEW_PROCESS_GROUP} if os.name == "nt"
               else {"start_new_session": True})
    with log.open("wb") as output:
        process = subprocess.Popen(
            command, cwd=cwd, stdout=output, stderr=subprocess.STDOUT,
            stdin=None if input_allowed else subprocess.DEVNULL, env=env, **options,
        )
        try:
            return process.wait(timeout=timeout), False
        except subprocess.TimeoutExpired:
            stop(process)
            return 124, True
        except KeyboardInterrupt:
            stop(process)
            raise


def gradle_launch(root, tokens, extra_env=None):
    windows = os.name == "nt"
    wrapper = root / ("gradlew.bat" if windows else "gradlew")
    if not wrapper.is_file():
        raise ValueError(f"Gradle Wrapper not found: {wrapper}")
    args = ["--no-daemon", "--console=plain", *tokens]
    env = {**os.environ, **(extra_env or {})}
    metacharacters = re.compile(r"[&!%^()|<>]")
    resolved_args = [env["MQDK_INIT_SCRIPT"] if token == "@INIT@" else token for token in args]
    if windows and metacharacters.search(str(root)):
        # Stock gradlew.bat expands APP_HOME unquoted. Run the bundled Wrapper
        # directly for these paths while retaining the project's pinned distribution.
        jar = root / "gradle" / "wrapper" / "gradle-wrapper.jar"
        if not jar.is_file():
            raise ValueError(f"Gradle Wrapper JAR not found: {jar}")
        opts = windows_jvm_options(env.get("JAVA_OPTS", "") + " " + env.get("GRADLE_OPTS", ""))
        binary = [jdk_tool("java"), "-Xmx64m", "-Xms64m", *opts,
                  "-Dorg.gradle.appname=gradlew", "-classpath", str(jar),
                  "org.gradle.wrapper.GradleWrapperMain", *resolved_args]
    elif windows:
        # Only fixed switches and validated task names enter the command string.
        # The init-script path is expanded once, inside quotes with delayed expansion off.
        parts = ['"%MQDK_INIT_SCRIPT%"' if token == "@INIT@" else token for token in args]
        command = [os.environ.get("ComSpec", "cmd.exe"), "/d", "/v:off", "/c"]
        binary = subprocess.list2cmdline(command) + " gradlew.bat " + " ".join(parts)
    else:
        binary = [str(wrapper), *resolved_args]
    return binary, env


def gradle(root, tokens, log, timeout, *, extra_env=None, interactive=False):
    command, environment = gradle_launch(root, tokens, extra_env)
    return call(command, root, log, timeout, environment, input_allowed=interactive)


def windows_jvm_options(options):
    if not options.strip():
        return []
    import ctypes
    from ctypes import wintypes
    split = ctypes.windll.shell32.CommandLineToArgvW
    split.argtypes = [wintypes.LPCWSTR, ctypes.POINTER(ctypes.c_int)]
    split.restype = ctypes.POINTER(wintypes.LPWSTR)
    count = ctypes.c_int()
    argv = split("java.exe " + options, ctypes.byref(count))
    if not argv:
        raise OSError("Cannot parse JVM options")
    try:
        return [argv[index] for index in range(1, count.value)]
    finally:
        free = ctypes.windll.kernel32.LocalFree
        free.argtypes = [wintypes.HLOCAL]
        free(argv)


def discover(root, artifacts, timeout):
    path = artifacts / "tasks.log"
    code, _ = gradle(root, ["tasks", "--all"], path, timeout)
    if code:
        raise ValueError(f"Gradle task discovery failed ({code}); see {path}")
    return set(LISTED_TASK.findall(read_log(path)))


def available(task, tasks):
    return task.removeprefix(":") in tasks


def gradle_command(args, root, artifacts):
    installed = discover(root, artifacts, args.timeout)
    if args.command == "tasks":
        tasks = sorted(t for t in installed if t.rsplit(":", 1)[-1].startswith(("run", "build", "test", "compileJava", "check")))
        print("\n".join(tasks))
        return 0
    missing = [task for task in args.tasks if not available(task, installed)]
    if missing:
        raise ValueError(f"tasks unavailable: {', '.join(missing)}")
    tasks = [f":{task.removeprefix(':')}" for task in args.tasks]
    started = timestamp()
    log = artifacts / "gradle.log"
    code, expired = gradle(root, tasks, log, args.timeout, interactive=args.interactive)
    observed = f"Gradle exit {code}" + (" after timeout" if expired else "")
    if code == 0 and any(task.rsplit(":", 1)[-1] == "runGameTestServer" for task in tasks):
        passes = GAME_TEST_PASS.findall(read_log(log))
        if passes:
            observed += ". Required GameTests passed: " + ", ".join(passes)
        else:
            code = 1
            observed += ". Required GameTest success marker absent"
    item = {"id": "gradle-run", "status": "pass" if code == 0 else "fail",
            "evidence": [str(log)], "startedAt": started,
            "observed": observed,
            "command": ["gradlew", "--no-daemon", "--console=plain", *tasks]}
    write_json(artifacts / "report.json", {"schemaVersion": 1, "results": [item]})
    print(f"{item['status']}: {item['observed']}. Log: {log}")
    if code:
        print("\n".join(read_log(log).splitlines()[-16:]))
    return code


def gradle_classpath(args, root, artifacts):
    gradle_project = args.subproject.strip(":")
    subproject = ":" + gradle_project if gradle_project else ""
    if gradle_project and not TASK_NAME.fullmatch(gradle_project):
        raise ValueError("invalid Gradle subproject")
    output = artifacts / "classpath.json"
    env = {"MQDK_INIT_SCRIPT": str(HERE / "classpath.init.gradle"),
           "MQDK_CLASSPATH_OUTPUT": str(output),
           "MQDK_CLASSPATH_SCOPE": args.configuration}
    log = artifacts / "classpath.log"
    code, _ = gradle(root, ["--no-configuration-cache", "-I", "@INIT@", subproject + ":mqdkClasspath"],
                     log, args.timeout, extra_env=env)
    if code or not output.is_file():
        print("\n".join(read_log(log).splitlines()[-16:]))
        raise ValueError(f"classpath probe failed ({code}); see {log}")
    # Keep explicit warnings separate from actual Gradle resolution failures.
    data = json.loads(output.read_text(encoding="utf-8"))
    wrong = [component for component in data["components"]
             if component.startswith("net.neoforged:neoforge:") and not component.split(":")[-1].startswith("21.1.")]
    wrong += [component for component in data["components"]
              if component.startswith("net.neoforged:minecraft-dependencies:") and component.split(":")[-1] != "1.21.1"]
    wrong += [Path(file).name for file in data["files"]
              if re.match(r"neoforge-\d+\.\d+\.", Path(file).name)
              and not Path(file).name.startswith("neoforge-21.1.")]
    print(f"{data['project']} {data['configuration']}: {len(data['files'])} paths, {len(data['components'])} components")
    print(f"Manifest: {output}")
    if wrong:
        print("Unexpected NeoForge version: " + ", ".join(sorted(set(wrong))))
    return int(bool(wrong))


def matching_classes(paths, search, limit):
    query = search.replace(".", "/") if search.count(".") and "/" not in search else search
    query = query.casefold()
    matches = {}
    for path in paths:
        if path.is_file() and zipfile.is_zipfile(path):
            with zipfile.ZipFile(path) as jar:
                for entry in jar.namelist():
                    if not entry.endswith(".class") or entry.startswith("META-INF/"):
                        continue
                    if query in entry[:-6].casefold():
                        matches.setdefault(entry[:-6].replace("/", "."), path)
        elif path.is_dir():
            for file in path.rglob("*.class"):
                entry = file.relative_to(path).with_suffix("").as_posix()
                if query in entry.casefold():
                    matches.setdefault(entry.replace("/", "."), path)
    return sorted(matches.items(), key=lambda item: (item[0].casefold() != search.casefold(), len(item[0]), item[0]))[:limit]


def jdk_tool(name):
    java_home = os.environ.get("JAVA_HOME")
    on_path = shutil.which(name)
    binary = name + ".exe" if os.name == "nt" else name
    from_home = Path(java_home.strip('"')) / "bin" / binary if java_home else None
    executable = str(from_home) if from_home and from_home.is_file() else on_path
    if not executable:
        raise ValueError(f"{name} not found. Use a JDK on PATH or JAVA_HOME")
    return executable


def api(args):
    paths = [path.resolve() for path in args.jars]
    if args.classpath:
        data = json.loads(args.classpath.read_text(encoding="utf-8"))
        paths.extend(Path(path) for path in data["files"])
    paths = list(dict.fromkeys(paths))
    if not paths:
        raise ValueError("supply --classpath or at least one --jar")
    results = matching_classes(paths, args.symbol, args.limit)
    if not results:
        print(f"No matching class for {args.symbol!r}")
        return 1
    if args.members is None:
        for name, path in results:
            print(f"{name}  [{path.name}]")
        return 0
    exact = [name for name, _ in results if args.symbol in (name, name.rsplit(".", 1)[-1])]
    if len(exact) == 1:
        selected = exact[0]
    elif len(results) == 1:
        selected = results[0][0]
    else:
        raise ValueError("ambiguous class; provide the fully qualified name")
    origin = dict(results)[selected]
    result = subprocess.run([jdk_tool("javap"), "-classpath", str(origin), "-public", selected],
                            text=True, encoding="utf-8", errors="replace",
                            capture_output=True, timeout=args.timeout)
    if result.returncode:
        print(result.stderr.strip())
        return result.returncode
    lines = result.stdout.splitlines()
    if args.members:
        lines = [line for line in lines if args.members.casefold() in line.casefold()]
    print("\n".join(lines[:args.limit]))
    if len(lines) > args.limit:
        print(f"... {len(lines) - args.limit} line(s) omitted; raise --limit")
    return int(not lines)


def source_risks(root):
    risks = []
    config = root / "gradle.properties"
    if config.is_file():
        for key, expected in (("minecraft_version", r"1\.21\.1"), ("neo_version", r"21\.1\.\d+")):
            match = re.search(r"(?m)^\s*" + key + r"\s*=\s*(\S+)", config.read_text(encoding="utf-8-sig"))
            if match and not re.fullmatch(expected, match[1]):
                risks.append({"code": "profile-version", "file": "gradle.properties", "line": 1,
                              "message": f"{key}={match[1]} outside the profile", "level": "error"})
    for path in sorted((root / "src/main/java").rglob("*.java")):
        contents = path.read_text(encoding="utf-8-sig")
        # Remove comments and literals while preserving line breaks and positions.
        code = re.sub(r'"""[\s\S]*?"""|"(?:[^"\\]|\\.)*"|\'(?:[^\'\\]|\\.)*\'|/\*[\s\S]*?\*/|//[^\r\n]*',
                      lambda match: re.sub(r"[^\r\n]", " ", match[0]), contents)
        def add(kind, match, message):
            if match:
                risks.append({"code": kind, "file": path.relative_to(root).as_posix(),
                              "line": code.count("\n", 0, match.start()) + 1,
                              "message": message, "level": "warning"})
        client = PACKAGE_CLIENT.search(code)
        entry = SCAN_RULES["main-mod-client"].search(code)
        mod_annotation = re.search(r"@Mod\([^)]*\)", code)
        if client and entry and not (mod_annotation and "Dist.CLIENT" in mod_annotation[0]):
            add("client-entrypoint", client, "inspect physical side and boot a dedicated server")
        foreign = FOREIGN_MARKERS.search(code)
        if foreign:
            add("version-api", foreign, "verify source dependency and actual symbol for 1.21.1")
        if SCAN_RULES["runtime-bus"].search(code):
            for match in SCAN_RULES["mod-bus-event"].finditer(code):
                runtime_event = match[0] == "RenderLevelStageEvent"
                if not runtime_event:
                    add("event-bus", match, f"inspect registration of {match[0]} against the mod event bus")
                    break
        for kind, message in (
            ("early-registry-read", "check lifecycle before accessing a registered holder"),
            ("async-state", "confirm executor and thread ownership before accessing level state"),
            ("raw-render-state", "confirm state restoration on all paths or use RenderType"),
        ):
            add(kind, SCAN_RULES[kind].search(code), message)
    return risks


def jar_issues(jar, required, deny):
    issues = []
    patterns = [re.compile(pattern, re.I) for pattern in (*BUILTIN_DENY, *deny)]

    def inspect(archive, prefix="", depth=0):
        names = archive.namelist()
        if len(names) != len(set(names)):
            issues.append(f"{prefix}duplicate JAR entries")
        else:
            invalid = archive.testzip()
            if invalid:
                issues.append(f"{prefix}invalid CRC: {invalid}")
        if not depth:
            issues.extend(f"missing entry: {name}" for name in required if name not in names)
        for entry in archive.infolist():
            name = entry.filename
            if any(pattern.search(name) for pattern in patterns):
                issues.append(f"development entry: {prefix}{name}")
            if name.startswith("META-INF/jarjar/") and name.endswith(".jar"):
                if depth >= 3 or entry.file_size > 64 * 1024 * 1024:
                    issues.append(f"nested JAR exceeds inspection bounds: {prefix}{name}")
                    continue
                try:
                    with zipfile.ZipFile(io.BytesIO(archive.read(entry))) as nested:
                        inspect(nested, prefix + name + "!", depth + 1)
                except zipfile.BadZipFile:
                    issues.append(f"invalid nested JAR: {prefix}{name}")

    with zipfile.ZipFile(jar) as outer:
        inspect(outer)
    return issues


def known_task(value):
    if not TASK_NAME.fullmatch(value):
        raise argparse.ArgumentTypeError("use an exact Gradle task name")
    return value


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="backslashreplace")
    sys.stderr.reconfigure(encoding="utf-8", errors="backslashreplace")
    parser = argparse.ArgumentParser(description=__doc__)
    tools = parser.add_subparsers(dest="command", required=True)
    for name in ("tasks", "run", "classpath", "scan", "api", "jar"):
        tool = tools.add_parser(name)
        if name in ("tasks", "run", "classpath", "scan"):
            tool.add_argument("project", type=Path)
        if name in ("tasks", "run", "classpath"):
            tool.add_argument("--out", type=Path, help="new evidence directory")
        if name in ("tasks", "run", "classpath", "api"):
            tool.add_argument("--timeout", type=int, default=600)
        if name == "run":
            tool.add_argument("tasks", nargs="+", type=known_task)
            tool.add_argument("--interactive", action="store_true", help="forward stdin to Gradle")
        if name == "classpath":
            tool.add_argument("--subproject", default="")
            tool.add_argument("--configuration", default="compileClasspath",
                              choices=("compileClasspath", "runtimeClasspath"))
        if name == "scan":
            tool.add_argument("--json", action="store_true")
        if name == "api":
            tool.add_argument("symbol")
            tool.add_argument("--classpath", type=Path)
            tool.add_argument("--jar", action="append", type=Path, default=[], dest="jars")
            tool.add_argument("--members", nargs="?", const="")
            tool.add_argument("--limit", type=int, default=20, choices=range(1, 201), metavar="1..200")
        if name == "jar":
            tool.add_argument("file", type=Path)
            tool.add_argument("--require", action="append", default=[])
            tool.add_argument("--deny", action="append", default=[], help="additional denied entry regex")
    args = parser.parse_args()
    try:
        if getattr(args, "timeout", 1) <= 0:
            raise ValueError("timeout must be positive")
        if args.command == "api":
            return api(args)
        if args.command == "jar":
            issues = jar_issues(args.file, ["META-INF/neoforge.mods.toml", *args.require], args.deny)
            print("\n".join(issues[:25]) if issues else f"JAR layout clean: {args.file.name}")
            return int(bool(issues))
        project = args.project.resolve(strict=True)
        if not project.is_dir():
            raise ValueError("project must be a directory")
        if args.command == "scan":
            issues = source_risks(project)
            if args.json:
                print(json.dumps(issues, ensure_ascii=False))
            else:
                for issue in issues[:30]:
                    print("{level} [{code}] {file}:{line} {message}".format(**issue))
                print(f"{len(issues)} finding(s)")
            return int(any(issue["level"] == "error" for issue in issues))
        if args.out:
            artifacts = args.out.resolve()
            artifacts.mkdir(parents=True, exist_ok=False)
        else:
            parent = project / ".mqdk"
            parent.mkdir(exist_ok=True)
            artifacts = Path(tempfile.mkdtemp(prefix=f"{args.command}-", dir=parent))
        if args.command == "classpath":
            return gradle_classpath(args, project, artifacts)
        return gradle_command(args, project, artifacts)
    except (OSError, ValueError, zipfile.BadZipFile, subprocess.TimeoutExpired, re.error) as exc:
        print(str(exc), file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
