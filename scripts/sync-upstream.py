#!/usr/bin/env python3
import argparse
import hashlib
import io
import json
import os
import platform
import re
import shutil
import stat
import subprocess
import sys
import tarfile
import tempfile
import time
from contextlib import contextmanager
from pathlib import Path, PurePosixPath
from urllib.request import Request, urlopen
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
MANAGED = ".generated-by-sync-upstream"
MAX_PACKAGE_SIZE = 16 * 1024 * 1024
MAX_ARCHIVE_SIZE = 32 * 1024 * 1024
MAX_BINARY_SIZE = 128 * 1024 * 1024
SAFE_TOKEN = re.compile(r"^[A-Za-z0-9._-]+$")
SHA256_HEX = re.compile(r"^[0-9a-f]{64}$")


@contextmanager
def upstream_lock(root):
    lock_path = root / ".upstream" / ".sync.lock"
    lock_path.parent.mkdir(exist_ok=True)
    with lock_path.open("a+b") as handle:
        if os.name == "nt":
            import errno
            import msvcrt

            while True:
                try:
                    msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
                    break
                except OSError as error:
                    if error.errno not in (errno.EACCES, errno.EDEADLK):
                        raise
                    time.sleep(0.1)
        else:
            import fcntl

            fcntl.flock(handle, fcntl.LOCK_EX)
        yield


def git(directory, *args):
    return subprocess.run(["git", "-C", str(directory), *args], check=True,
                          text=True, stdout=subprocess.PIPE).stdout.strip()


def validate_token(label, value):
    if not isinstance(value, str) or not SAFE_TOKEN.match(value) or value in {".", ".."}:
        raise ValueError(f"Invalid {label}: {value!r}")
    return value


@contextmanager
def isolated_ak_home():
    if not os.environ.get("AGENTKIT_API_KEY"):
        yield None
        return
    with tempfile.TemporaryDirectory(prefix="agentkit-home-") as temp:
        yield Path(temp)


def ak_env(home):
    env = os.environ.copy()
    env["HOME"] = str(home)
    env["XDG_CONFIG_HOME"] = str(home / ".config")
    env["XDG_CACHE_HOME"] = str(home / ".cache")
    env["XDG_DATA_HOME"] = str(home / ".local" / "share")
    return env


def checkout(name, revision):
    directory = ROOT / ".upstream" / name
    directory.mkdir(parents=True, exist_ok=True)
    if not (directory / ".git").is_dir():
        git(directory, "init", "-q")
    if git(directory, "status", "--porcelain"):
        raise ValueError(f"{directory}: working tree is not clean")
    head = subprocess.run(["git", "-C", str(directory), "rev-parse", "--quiet", "--verify", "HEAD"],
                          capture_output=True, text=True)
    if head.stdout.strip() != revision:
        git(directory, "fetch", "--depth", "1", f"https://github.com/cppai-vn/{name}.git", revision)
        git(directory, "checkout", "--quiet", "--detach", revision)
    print(f"{name}: {revision}")
    return directory


def extract_skill(body, checksum, destination):
    if hashlib.sha256(body).hexdigest() != checksum:
        raise ValueError(f"{destination.name}: SHA-256 mismatch")
    with ZipFile(io.BytesIO(body)) as archive:
        if sum(entry.file_size for entry in archive.infolist()) > MAX_PACKAGE_SIZE:
            raise ValueError(f"{destination.name}: uncompressed package too large")
        for entry in archive.infolist():
            path = PurePosixPath(entry.filename)
            if path.is_absolute() or ".." in path.parts or "\\" in entry.filename or stat.S_ISLNK(entry.external_attr >> 16):
                raise ValueError(f"{destination.name}: unsafe ZIP path {entry.filename!r}")
        archive.extractall(destination)
    if not (destination / "SKILL.md").is_file():
        raise ValueError(f"{destination.name}: missing SKILL.md")


def tree_digest(directory):
    digest = hashlib.sha256()
    for path in sorted(directory.rglob("*")):
        rel = path.relative_to(directory).as_posix()
        if path.is_symlink():
            raise ValueError(f"{directory.name}: unexpected symlink {rel!r}")
        if path.is_file():
            digest.update(f"F:{rel}\0".encode())
            digest.update(path.read_bytes())
        elif path.is_dir():
            digest.update(f"D:{rel}\0".encode())
    return digest.hexdigest()


def ak_version_matches(ak_bin, expected_version):
    # The ak CLI is a POSIX shell script and is never natively executable on
    # Windows, where os.access(X_OK) is True for any existing file. Probing it
    # there would exec the script and raise WinError 193 rather than report a
    # version mismatch, so treat it as absent and let the Windows gate in
    # sync_agentkit handle the platform gracefully.
    if sys.platform == "win32":
        return False
    if not ak_bin.is_file() or not os.access(ak_bin, os.X_OK):
        return False
    try:
        probe = subprocess.run([str(ak_bin), "--version"], capture_output=True, text=True)
    except OSError:
        return False
    return probe.returncode == 0 and probe.stdout.strip() == f"ak {expected_version}"


def ak_platform_key():
    if sys.platform.startswith("linux"):
        os_name = "linux"
    elif sys.platform == "darwin":
        os_name = "darwin"
    elif sys.platform == "win32":
        os_name = "windows"
    else:
        return None
    machine = platform.machine().lower()
    if machine in ("x86_64", "amd64"):
        arch = "amd64"
    elif machine in ("arm64", "aarch64"):
        arch = "arm64"
    else:
        return None
    return f"{os_name}/{arch}"


def validate_agentkit_archives(archives):
    if not isinstance(archives, dict) or not archives:
        raise ValueError("Invalid agentkit.archives: must be a non-empty map")
    validated = {}
    for key, entry in archives.items():
        parts = str(key).split("/")
        if len(parts) != 2 or parts[0] not in {"linux", "darwin", "windows"} or parts[1] not in {"amd64", "arm64"}:
            raise ValueError(f"Invalid agentkit archive platform key: {key!r}")
        if isinstance(entry, dict):
            url, sha256, size = entry.get("url"), entry.get("sha256"), entry.get("size")
        elif isinstance(entry, (list, tuple)) and len(entry) == 3:
            url, sha256, size = entry
        else:
            raise ValueError(f"Invalid agentkit archive entry for {key!r}")
        if not isinstance(url, str) or not url.startswith("https://"):
            raise ValueError(f"Invalid agentkit archive url for {key!r}")
        if not isinstance(sha256, str) or not SHA256_HEX.match(sha256):
            raise ValueError(f"Invalid agentkit archive sha256 for {key!r}")
        if not isinstance(size, int) or isinstance(size, bool) or size <= 0 or size > MAX_ARCHIVE_SIZE:
            raise ValueError(f"Invalid agentkit archive size for {key!r}")
        validated[key] = {"url": url, "sha256": sha256, "size": size}
    return validated


def extract_ak_binary(body, member_name):
    binary = None
    if member_name.endswith(".exe"):
        with ZipFile(io.BytesIO(body)) as archive:
            for entry in archive.infolist():
                if entry.filename == member_name:
                    if entry.file_size > MAX_BINARY_SIZE:
                        raise ValueError("AgentKit binary member too large")
                    binary = archive.read(entry)
                    break
    else:
        with tarfile.open(fileobj=io.BytesIO(body), mode="r:gz") as archive:
            for entry in archive.getmembers():
                if entry.name in (member_name, f"./{member_name}"):
                    if not entry.isfile() or entry.issym() or entry.islnk():
                        raise ValueError(f"AgentKit binary member {entry.name!r} is not a regular file")
                    if entry.size > MAX_BINARY_SIZE:
                        raise ValueError("AgentKit binary member too large")
                    binary = archive.extractfile(entry).read()
                    break
    if binary is None:
        raise ValueError(f"AgentKit archive has no {member_name} binary member")
    return binary


def ensure_ak_cli(cli_version, archives, root=ROOT):
    validate_token("agentkit.cli_version", cli_version)
    archives = validate_agentkit_archives(archives)
    bin_dir = root / ".upstream" / "agentkit" / "bin"
    ak_bin = bin_dir / "ak"
    if ak_version_matches(ak_bin, cli_version):
        return ak_bin
    key = ak_platform_key()
    if key is None or key not in archives:
        raise ValueError(f"no pinned AgentKit archive for platform {key or 'unknown'}")
    entry = archives[key]
    request = Request(entry["url"], headers={"User-Agent": "curl/8.0"})
    with urlopen(request, timeout=60) as response:
        body = response.read(MAX_ARCHIVE_SIZE + 1)
    if len(body) != entry["size"]:
        raise ValueError("AgentKit archive size mismatch")
    if hashlib.sha256(body).hexdigest() != entry["sha256"]:
        raise ValueError("AgentKit archive SHA-256 mismatch")
    member_name = "ak.exe" if key.startswith("windows/") else "ak"
    binary = extract_ak_binary(body, member_name)
    bin_dir.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=bin_dir, delete=False) as staged:
        staged.write(binary)
        staged_path = Path(staged.name)
    staged_path.chmod(0o755)
    os.replace(staged_path, ak_bin)
    if not ak_version_matches(ak_bin, cli_version):
        raise ValueError(f"Installed ak binary does not match pinned version {cli_version}")
    return ak_bin


def ensure_ak_auth(ak_bin, home=None):
    env = ak_env(home) if home is not None else None
    if os.environ.get("AGENTKIT_API_KEY"):
        login = subprocess.run(
            [str(ak_bin), "login", "--no-interactive", "--json"],
            capture_output=True, text=True, env=env,
        )
        if login.returncode != 0:
            raise ValueError("AgentKit login failed (check AGENTKIT_API_KEY)")
    whoami = subprocess.run(
        [str(ak_bin), "whoami", "--json"],
        capture_output=True, text=True, env=env,
    )
    if whoami.returncode != 0:
        return False, set()
    try:
        payload = json.loads(whoami.stdout)
    except json.JSONDecodeError:
        return False, set()
    data = payload.get("data", {})
    if not data.get("authenticated"):
        return False, set()
    active_kits = {
        entry["kitId"]
        for entry in data.get("licenses") or []
        if isinstance(entry, dict) and entry.get("status") == "active" and entry.get("kitId")
    }
    return True, active_kits


def kit_pin_matches(kit_dir, expected_pin):
    pin_file = kit_dir / ".pin.json"
    skills_dir = kit_dir / "skills"
    if not pin_file.is_file() or not skills_dir.is_dir():
        return False
    try:
        return json.loads(pin_file.read_text()) == expected_pin
    except (OSError, json.JSONDecodeError):
        return False


def sync_agentkit(config, require=False, root=ROOT):
    if not config:
        return []
    cli_version = validate_token("agentkit.cli_version", config.get("cli_version"))
    archives = validate_agentkit_archives(config.get("archives"))
    channel = validate_token("agentkit.channel", config.get("channel", "stable"))
    target = validate_token("agentkit.target", config.get("target", "portable"))
    kits = config.get("kits") or {}
    validated_kits = [
        (validate_token("agentkit kit name", name), validate_token(f"agentkit kit version for {name}", version))
        for name, version in kits.items()
    ]
    if not validated_kits:
        return []

    kits_root = root / ".upstream" / "agentkit" / "kits"
    kits_root.mkdir(parents=True, exist_ok=True)
    ak_bin = root / ".upstream" / "agentkit" / "bin" / "ak"

    pins = {
        name: {"cli_version": cli_version, "channel": channel, "target": target, "version": version}
        for name, version in validated_kits
    }
    all_cached = all(kit_pin_matches(kits_root / name, pins[name]) for name, _ in validated_kits)
    has_ak = ak_version_matches(ak_bin, cli_version)
    if all_cached and has_ak:
        for name, version in validated_kits:
            print(f"agentkit/{name}: {version} (cached)")
        return [kits_root / name / "skills" for name, _ in validated_kits]

    if not has_ak and sys.platform == "win32":
        message = "AgentKit CLI sync is unsupported on Windows"
        if require:
            raise ValueError(message)
        print(f"Notice: {message}; skipping AgentKit skills.", file=sys.stderr)
        return []

    try:
        ak_bin = ensure_ak_cli(cli_version, archives, root=root)
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        if require:
            raise
        print(f"Notice: AgentKit CLI install failed ({error}); skipping AgentKit skills.", file=sys.stderr)
        return []
    if all_cached:
        for name, version in validated_kits:
            print(f"agentkit/{name}: {version} (cached)")
        return [kits_root / name / "skills" for name, _ in validated_kits]

    skill_dirs = []
    with isolated_ak_home() as ak_home:
        run_env = ak_env(ak_home) if ak_home is not None else None
        authenticated, active_kits = ensure_ak_auth(ak_bin, home=ak_home)
        if not authenticated:
            message = "AgentKit not authenticated: set AGENTKIT_API_KEY or run './scripts/ak login'"
            if require:
                raise ValueError(message)
            print(f"Notice: {message}; skipping AgentKit skills.", file=sys.stderr)
            return []

        for name, version in validated_kits:
            kit_dir = kits_root / name
            if kit_pin_matches(kit_dir, pins[name]):
                print(f"agentkit/{name}: {version} (cached)")
                skill_dirs.append(kit_dir / "skills")
                continue
            if name not in active_kits:
                print(f"Notice: agentkit/{name} is not licensed for this account; skipping.", file=sys.stderr)
                continue
            with tempfile.TemporaryDirectory(dir=kits_root) as temp:
                temp_path = Path(temp)
                export_root = temp_path / "export"
                export_root.mkdir()
                subprocess.run(
                    [
                        str(ak_bin), "kit", "init", name,
                        "--target", target,
                        "--channel", channel,
                        "--version", version,
                        "--out", str(export_root),
                        "--yes", "--no-interactive",
                    ],
                    check=True,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    text=True,
                    env=run_env,
                )
                skills_src = export_root / f"agentkit-{target}" / "skills"
                if not skills_src.is_dir() or not list(skills_src.glob("*/SKILL.md")):
                    raise ValueError(f"agentkit/{name}: exported kit has no skills under {skills_src.relative_to(export_root)}")
                staged = temp_path / "staged"
                staged.mkdir()
                shutil.copytree(skills_src, staged / "skills")
                (staged / ".pin.json").write_text(json.dumps(pins[name], indent=2) + "\n")
                if kit_dir.exists():
                    kit_dir.rename(temp_path / "previous")
                staged.rename(kit_dir)
            print(f"agentkit/{name}: {version}")
            skill_dirs.append(kit_dir / "skills")
    if require and not skill_dirs:
        raise ValueError("No licensed AgentKit kits available to sync")
    return skill_dirs


@contextmanager
def stage_skill_tree(target):
    target.parent.mkdir(parents=True, exist_ok=True)
    if target.is_symlink() or (target.exists() and not (target / MANAGED).is_file()):
        raise ValueError(f"{target} exists and is not managed by this stack")
    with tempfile.TemporaryDirectory(dir=target.parent) as temp:
        staged = Path(temp) / "skills"
        staged.mkdir()
        yield staged
        (staged / MANAGED).touch()
        if target.exists():
            target.rename(Path(temp) / "previous")
        staged.rename(target)


def stage_library_skills(packages, staged):
    for skill_id, (name, checksum) in packages.items():
        if not skill_id.isdecimal() or name != Path(name).name or name in {"", ".", ".."}:
            raise ValueError(f"Invalid skill lock entry: {skill_id!r}, {name!r}")
        with urlopen(f"https://ezyplatform.com/api/v1/skill-library/skills/{skill_id}/package", timeout=30) as response:
            body = response.read(MAX_PACKAGE_SIZE + 1)
        if len(body) > MAX_PACKAGE_SIZE:
            raise ValueError(f"{name}: downloaded package too large")
        extract_skill(body, checksum, staged / name)


def stage_pinned_cppai_skills(plugins, staged):
    tree = subprocess.check_output(["git", "-C", str(plugins), "ls-tree", "-rz", "HEAD"])
    for entry in tree.split(b"\0"):
        if not entry:
            continue
        metadata, raw_path = entry.split(b"\t", 1)
        mode, kind, oid = metadata.split()
        path = PurePosixPath(os.fsdecode(raw_path))
        if path == PurePosixPath("LICENSE"):
            destination = staged / "LICENSE-CPPAI"
        elif len(path.parts) >= 4 and path.parts[1] == "skills":
            destination = staged.joinpath(*path.parts[2:])
        else:
            continue
        if kind != b"blob" or mode not in {b"100644", b"100755"}:
            raise ValueError(f"Unsupported CPPAI skill source: {path}")
        contents = subprocess.check_output(["git", "-C", str(plugins), "cat-file", "blob", oid.decode("ascii")])
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(contents)
        if mode == b"100755":
            destination.chmod(0o755)
    if not (staged / "LICENSE-CPPAI").is_file():
        raise ValueError("Pinned CPPAI skills are missing LICENSE")


def refresh_ezy_skills(plugins, packages, root=ROOT):
    target = root / "skills" / "upstream"
    with stage_skill_tree(target) as staged:
        stage_pinned_cppai_skills(plugins, staged)
        stage_library_skills(packages, staged)
    print(f"{len(list(target.glob('*/SKILL.md')))} Ezy skills in {target.relative_to(root)}")


def sync_skills(plugins, packages, agentkit_skill_dirs=(), root=ROOT):
    target = root / ".agents" / "skills"
    with stage_skill_tree(target) as staged:
        for source in sorted(plugins.glob("*/skills/*")):
            if source.is_dir():
                shutil.copytree(source, staged / source.name)
        stage_library_skills(packages, staged)
        ezy_skills = {entry.name for entry in staged.iterdir() if entry.is_dir()}
        for skills_dir in agentkit_skill_dirs:
            for source in sorted(skills_dir.iterdir()):
                if source.is_symlink():
                    raise ValueError(f"AgentKit skill {source.name!r} is a symlink")
                if not source.is_dir() or not (source / "SKILL.md").is_file():
                    continue
                if source.name in ezy_skills:
                    raise ValueError(f"AgentKit skill {source.name!r} collides with EzyPlatform skill")
                destination = staged / source.name
                if destination.exists():
                    if tree_digest(destination) != tree_digest(source):
                        raise ValueError(f"Conflicting AgentKit skill {source.name!r} across kits")
                    continue
                shutil.copytree(source, destination)

    print(f"{len(list(target.glob('*/SKILL.md')))} skills in {target.relative_to(root)}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--runtime-only", action="store_true", help="Sync Docker and CLI only")
    parser.add_argument("--refresh-ezy-skills", action="store_true", help="Refresh only the tracked Ezy skills snapshot")
    parser.add_argument("--skip-agentkit", action="store_true", help="Skip syncing AgentKit CLI and kits")
    parser.add_argument("--require-agentkit", action="store_true", help="Fail if AgentKit cannot be synced")
    args = parser.parse_args()
    if args.skip_agentkit and args.require_agentkit:
        raise ValueError("--skip-agentkit and --require-agentkit cannot be combined")
    if args.refresh_ezy_skills and (args.runtime_only or args.skip_agentkit or args.require_agentkit):
        parser.error("--refresh-ezy-skills cannot be combined with other sync modes")
    with upstream_lock(ROOT):
        sync_upstream(args)


def sync_upstream(args):
    lock = json.loads((ROOT / "upstream.lock.json").read_text())
    if args.refresh_ezy_skills:
        plugins = checkout("agents-plugins", lock["git"]["agents-plugins"])
        refresh_ezy_skills(plugins, lock["skill_library"], root=ROOT)
        return
    sources = {name: checkout(name, revision) for name, revision in lock["git"].items()
               if not args.runtime_only or name != "agents-plugins"}
    if not args.runtime_only:
        agentkit_dirs = []
        if not args.skip_agentkit:
            agentkit_dirs = sync_agentkit(lock.get("agentkit"), require=args.require_agentkit)
        sync_skills(sources["agents-plugins"], lock["skill_library"], agentkit_skill_dirs=agentkit_dirs)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        raise SystemExit(f"Sync failed: {error}") from error
