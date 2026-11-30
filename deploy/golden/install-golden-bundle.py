#!/usr/bin/env python3
"""Install and activate Golden Image modules into a delta overlay directory.

Reads an existing EzyPlatform root's platform.properties and .runtime/ state
(read-only), installs all modules declared in a TSV manifest (from Marketplace,
direct HTTPS URL, or local private-modules/ ZIPs), and writes ONLY the newly
extracted module files plus updated .runtime/<lane>/<kind>.txt files into the
output overlay directory so Docker COPY adds zero duplicate core bytes.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import stat
import sys
import tempfile
import urllib.parse
import urllib.request
import zipfile
from dataclasses import dataclass
from pathlib import Path, PurePosixPath

CONTAINERS = {
    ("admin", "plugins"),
    ("web", "plugins"),
    ("web", "themes"),
    ("socket", "plugins"),
    ("socket", "apps"),
}
ALLOWED_SOURCES = {"marketplace", "local", "url"}
MARKETPLACE_URL = (
    "https://ezyplatform.com/api/v1/released-projects/{name}/{version}/download"
    "?platformVersion={platform_version}"
)


@dataclass(frozen=True)
class BundleEntry:
    source: str
    name: str
    version: str
    location: str
    sha256: str


def read_properties(path: Path) -> dict[str, str]:
    props: dict[str, str] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        stripped = line.lstrip()
        if not stripped or stripped.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        props[key.strip()] = value.strip()
    return props


def parse_manifest(path: Path) -> list[BundleEntry]:
    entries: list[BundleEntry] = []
    seen_names: set[str] = set()
    for lineno, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        parts = raw.rstrip("\r\n").split("\t")
        if len(parts) != 5:
            raise ValueError(
                f"{path}:{lineno}: expected 5 tab-separated columns "
                f"(source, name, version, url_or_path, sha256), got {len(parts)}"
            )
        source, name, version, location, sha256 = (p.strip() for p in parts)
        if source not in ALLOWED_SOURCES:
            raise ValueError(
                f"{path}:{lineno}: unsupported source {source!r}; expected one of {sorted(ALLOWED_SOURCES)}"
            )
        if not name or not name.replace("-", "").replace("_", "").isalnum():
            raise ValueError(f"{path}:{lineno}: invalid module name {name!r}")
        if not version:
            raise ValueError(f"{path}:{lineno}: missing version for {name!r}")
        if name in seen_names:
            raise ValueError(f"{path}:{lineno}: duplicate module entry {name!r}")
        if sha256 != "-":
            normalized = sha256.lower()
            if len(normalized) != 64 or any(c not in "0123456789abcdef" for c in normalized):
                raise ValueError(f"{path}:{lineno}: invalid sha256 {sha256!r} for {name!r}")
            sha256 = normalized
        seen_names.add(name)
        entries.append(BundleEntry(source, name, version, location, sha256))
    return entries


def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def verify_sha256(path: Path, expected: str, label: str) -> None:
    if expected == "-":
        return
    actual = file_sha256(path)
    if actual != expected:
        raise ValueError(
            f"SHA-256 mismatch for {label}: expected {expected}, got {actual}"
        )


def download_file(url: str, dest: Path) -> None:
    parsed = urllib.parse.urlparse(url)
    if parsed.scheme != "https":
        raise ValueError(f"Refusing non-HTTPS download URL: {url}")
    req = urllib.request.Request(
        url, headers={"User-Agent": "ezyplatform-golden-builder/1.0"}
    )
    with urllib.request.urlopen(req, timeout=120) as resp, dest.open("wb") as out:
        while True:
            chunk = resp.read(65536)
            if not chunk:
                break
            out.write(chunk)


def resolve_archive(
    entry: BundleEntry,
    private_dir: Path,
    platform_version: str,
    workdir: Path,
) -> Path:
    if entry.source == "local":
        if not entry.location or entry.location == "-":
            raise ValueError(f"Local entry {entry.name!r} requires a filename in url_or_path")
        candidate = (private_dir / entry.location).resolve()
        private_root = private_dir.resolve()
        try:
            candidate.relative_to(private_root)
        except ValueError as exc:
            raise ValueError(
                f"Local entry {entry.name!r} escapes private-modules directory: {entry.location}"
            ) from exc
        if not candidate.is_file():
            raise FileNotFoundError(
                f"Private module archive not found for {entry.name!r}: {candidate}"
            )
        verify_sha256(candidate, entry.sha256, entry.name)
        return candidate

    if entry.source == "marketplace":
        if entry.location == "-":
            url = MARKETPLACE_URL.format(
                name=urllib.parse.quote(entry.name, safe=""),
                version=urllib.parse.quote(entry.version, safe=""),
                platform_version=urllib.parse.quote(platform_version, safe=""),
            )
        else:
            url = entry.location
    else:
        if not entry.location or entry.location == "-":
            raise ValueError(f"URL entry {entry.name!r} requires an HTTPS URL")
        url = entry.location

    dest = workdir / f"{entry.name}-{entry.version}.zip"
    print(f"Downloading {entry.name} {entry.version} from {url}...", flush=True)
    download_file(url, dest)
    verify_sha256(dest, entry.sha256, entry.name)
    return dest


def project_name(archive: zipfile.ZipFile) -> str:
    names = {
        PurePosixPath(entry.lstrip("/")).parts[0]
        for entry in archive.namelist()
        if entry.strip("/")
    }
    if len(names) != 1:
        raise ValueError(f"Expected one project folder, found: {sorted(names)}")
    name = names.pop()
    if not name.replace("-", "").replace("_", "").isalnum():
        raise ValueError(f"Invalid project name: {name}")
    return name


def module_entry(name: str, project: str) -> Path | None:
    parts = PurePosixPath(name.lstrip("/")).parts
    if not parts or parts[0] != project or ".." in parts:
        raise ValueError(f"Unexpected archive path: {name}")
    relative = parts[1:]
    if len(relative) < 3:
        return None
    lane, kind, module = relative[:3]
    if (lane, kind) not in CONTAINERS or module != project:
        raise ValueError(f"Archive writes outside its module: {name}")
    return Path(*relative)


def activate(base_root: Path, overlay_root: Path, lane: str, kind: str, module: str) -> None:
    rel = Path(".runtime") / lane / f"{kind}.txt"
    overlay_file = overlay_root / rel
    base_file = base_root / rel
    source_file = overlay_file if overlay_file.exists() else base_file
    entries = json.loads(source_file.read_text(encoding="utf-8")) if source_file.exists() else []
    if not isinstance(entries, list) or any(
        not isinstance(item, dict) or "name" not in item for item in entries
    ):
        raise ValueError(f"Invalid runtime module cache: {source_file}")
    entries = [item for item in entries if item["name"] != module]
    entries.append({"name": module, "active": True})
    overlay_file.parent.mkdir(parents=True, exist_ok=True)
    overlay_file.write_text(json.dumps(entries) + "\n", encoding="utf-8")


def install_archive(
    base_root: Path,
    overlay_root: Path,
    archive_path: Path,
    expected_project: str | None = None,
) -> list[tuple[str, str, str]]:
    with zipfile.ZipFile(archive_path) as archive:
        project = project_name(archive)
        if expected_project and project != expected_project:
            raise ValueError(
                f"Archive {archive_path.name} contains project {project!r}, expected {expected_project!r}"
            )
        files: list[tuple[zipfile.ZipInfo, Path]] = []
        for entry in archive.infolist():
            if stat.S_ISLNK(entry.external_attr >> 16):
                raise ValueError(f"ZIP symlinks are not supported: {entry.filename}")
            relative = module_entry(entry.filename, project)
            if relative is None or entry.is_dir():
                continue
            files.append((entry, relative))
        modules = sorted({relative.parts[:3] for _, relative in files})
        if not modules:
            raise ValueError(f"No module found in {archive_path}")
        for entry, relative in files:
            destination = overlay_root / relative
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_bytes(archive.read(entry))

    installed: list[tuple[str, str, str]] = []
    for lane, kind, module in modules:
        props_path = overlay_root / lane / kind / module / "module.properties"
        if not props_path.is_file():
            raise ValueError(f"Missing module.properties for {lane}/{kind}/{module}")
        metadata = read_properties(props_path)
        activate(base_root, overlay_root, lane, kind, module)
        installed.append((lane, kind, module))
        print(
            f"Installed {module} {metadata.get('version', '?')} ({lane}/{kind})",
            flush=True,
        )
    return installed


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Install Golden Image base modules into a delta overlay directory."
    )
    parser.add_argument("base_root", type=Path, help="Read-only base EzyPlatform folder")
    parser.add_argument("overlay_root", type=Path, help="Output delta overlay folder")
    parser.add_argument("manifest", type=Path, help="Path to base-modules.tsv")
    parser.add_argument("private_dir", type=Path, help="Directory holding local/private ZIPs")
    args = parser.parse_args(argv)

    base_root = args.base_root.resolve()
    overlay_root = args.overlay_root.resolve()
    overlay_root.mkdir(parents=True, exist_ok=True)

    platform_props = base_root / "settings" / "platform.properties"
    if not platform_props.is_file():
        parser.error(f"{base_root} is not an EzyPlatform folder (missing settings/platform.properties)")

    platform_version = read_properties(platform_props).get("ezyplatform.version", "")
    if not platform_version:
        raise ValueError(f"Missing ezyplatform.version in {platform_props}")
    print(f"Base EzyPlatform version: {platform_version}", flush=True)

    entries = parse_manifest(args.manifest)
    if not entries:
        print("No extra modules declared in base-modules.tsv; keeping core + EzyArticle only.", flush=True)
        return 0

    with tempfile.TemporaryDirectory(prefix="golden-bundle-") as temp:
        workdir = Path(temp)
        for entry in entries:
            archive_path = resolve_archive(entry, args.private_dir, platform_version, workdir)
            install_archive(base_root, overlay_root, archive_path, expected_project=entry.name)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        sys.exit(1)
