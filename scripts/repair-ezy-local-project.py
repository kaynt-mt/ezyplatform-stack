#!/usr/bin/env python3
"""Repair a local EzyPlatform project generated before portable image support.

The script only edits the project's docker-compose.yml build recipe and the
EZY_IMAGE line in .env. It never prints .env values.
"""
import argparse
import importlib.util
import os
import re
import subprocess
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
SPEC = importlib.util.spec_from_file_location("ezy_runner", SCRIPT_DIR / "ezy_runner.py")
RUNNER = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(RUNNER)

GENERATED_PREFIXES = (
    "ezyplatform-stack/core:",
    "ezyplatform-local/core:",
    "cppai/ezyplatform-app:",
)


def parse_env_file(path):
    """Parse Compose-style .env assignments, with the last duplicate winning."""
    values = {}
    if not path.is_file():
        return values
    assignment = re.compile(r"^\s*(?:export\s+)?([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(.*)$")
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        if not raw_line.strip() or raw_line.lstrip().startswith("#"):
            continue
        match = assignment.match(raw_line)
        if not match:
            continue
        key, raw_value = match.groups()
        value_text = raw_value.strip()
        value = value_text
        if value_text.startswith("'"):
            end = value_text.find("'", 1)
            if end != -1:
                value = value_text[1:end]
        elif value_text.startswith('"'):
            end = 1
            escaped = False
            while end < len(value_text):
                char = value_text[end]
                if escaped:
                    escaped = False
                elif char == "\\":
                    escaped = True
                elif char == '"':
                    break
                end += 1
            if end < len(value_text):
                value = value_text[1:end].replace('\\"', '"').replace("\\\\", "\\")
        else:
            value = re.sub(r"\s+#.*$", "", value_text).strip()
        values[key] = value
    return values


def read_env_value(path, key):
    return parse_env_file(path).get(key)


def read_env_image(path):
    return read_env_value(path, "EZY_IMAGE")


def existing_ezyplatform_data_volume(project_name):
    """Existing ezyplatform-data volume name, None when Docker cannot be queried."""
    if not project_name:
        return None
    try:
        result = subprocess.run(
            [
                "docker",
                "volume",
                "ls",
                "-q",
                "--filter",
                f"label=com.docker.compose.project={project_name}",
            ],
            capture_output=True,
            text=True,
            timeout=10,
            check=False,
        )
    except (OSError, subprocess.SubprocessError):
        return None
    if result.returncode != 0:
        return None
    for name in result.stdout.splitlines():
        if name.endswith("_ezyplatform-data"):
            return name
    return ""


def write_env_image(path, image):
    lines = path.read_text(encoding="utf-8").splitlines(keepends=True) if path.is_file() else []
    assignment = re.compile(r"^\s*(?:export\s+)?EZY_IMAGE\s*=")
    replaced = False
    for index in range(len(lines) - 1, -1, -1):
        line = lines[index]
        ending = "\r\n" if line.endswith("\r\n") else "\n" if line.endswith("\n") else ""
        body = line[: -len(ending)] if ending else line
        if assignment.match(body):
            lines[index] = "EZY_IMAGE=" + image + ending
            replaced = True
            break
    if not replaced:
        if lines and not lines[-1].endswith(("\n", "\r\n")):
            lines[-1] += "\n"
        lines.append("EZY_IMAGE=" + image + "\n")
    path.write_text("".join(lines), encoding="utf-8")
    try:
        os.chmod(path, 0o600)
    except OSError:
        pass


def repair(stack_root, project_root, check=False, force_image=False):
    compose_path = project_root / "docker-compose.yml"
    env_path = project_root / ".env"
    if not compose_path.is_file():
        raise ValueError("project does not contain docker-compose.yml")
    if not env_path.is_file():
        raise ValueError("project does not contain .env")

    RUNNER.validate_portable_inputs(stack_root)
    portable_image = RUNNER.portable_core_image(stack_root)
    current_image = read_env_image(env_path)
    compose_text = compose_path.read_text(encoding="utf-8")
    image_needs_repair = current_image != portable_image

    if current_image and not current_image.startswith(GENERATED_PREFIXES) and image_needs_repair and not force_image:
        raise ValueError(
            "EZY_IMAGE is a custom value; rerun with --force-image only if this project should build the pinned stack image"
        )

    build_block = RUNNER.compose_build_block(stack_root)
    _, compose_update_needed = RUNNER.inject_build_block(compose_text, build_block)
    compose_needs_repair = compose_update_needed

    actions = []
    if compose_needs_repair:
        actions.append("add the pinned ezyplatform-image build context and build recipe")
    missing_build_files = [
        name for name in RUNNER.IMAGE_BUILD_FILES if not (project_root / "ezyplatform-image" / name).is_file()
    ]
    if missing_build_files:
        actions.append("copy missing image build files")
    if image_needs_repair:
        actions.append("point EZY_IMAGE at the local-only portable image tag")
    changed = compose_needs_repair or image_needs_repair or bool(missing_build_files)
    if not actions:
        if check:
            return ["project is already portable"], False
        actions.append("refresh the pinned image build files")

    if check:
        return actions, changed

    RUNNER.make_project_portable(stack_root, project_root)
    if image_needs_repair:
        write_env_image(env_path, portable_image)
    return actions, changed


def main(argv):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path, help="generated EzyPlatform project directory")
    parser.add_argument(
        "--stack-root",
        type=Path,
        default=SCRIPT_DIR.parent,
        help="ezyplatform-stack checkout used as the pinned source (default: this checkout)",
    )
    parser.add_argument("--check", action="store_true", help="report needed changes without writing files")
    parser.add_argument(
        "--force-image",
        action="store_true",
        help="replace even a custom EZY_IMAGE value with the portable pinned local tag",
    )
    args = parser.parse_args(argv)

    try:
        actions, changed = repair(args.stack_root.resolve(), args.project.resolve(), args.check, args.force_image)
    except (OSError, ValueError) as error:
        print(f"repair-ezy-local-project: {error}", file=sys.stderr)
        return 1

    prefix = "would " if args.check else ""
    for action in actions:
        print(action if action.startswith("project is") else f"{prefix}{action}")
    if args.check and changed:
        print("run again without --check to apply the repair")
        return 1
    volume = existing_ezyplatform_data_volume(read_env_value(args.project.resolve() / ".env", "COMPOSE_PROJECT_NAME"))
    if volume:
        print(
            "warning: the existing ezyplatform-data volume may still contain older application files; "
            "the image repair does not rewrite volume contents. Follow the volume-upgrade procedure in "
            "docs/backup-restore.md before recreating it.",
            file=sys.stderr,
        )
    if not args.check:
        print("repair complete; run 'docker compose up -d --build' in the project")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
