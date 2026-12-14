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


def split_env_line_ending(line):
    if line.endswith("\r\n"):
        return line[:-2], "\r\n"
    if line.endswith("\n"):
        return line[:-1], "\n"
    return line, ""


def closing_quote_index(text, quote, escaped=False):
    for index, char in enumerate(text):
        if escaped:
            escaped = False
        elif char == "\\":
            escaped = True
        elif char == quote:
            return index, False
    return -1, escaped


def parse_env_entries(path):
    """Parse Compose-style .env records, including multiline quoted values.

    Returns key -> (value, first_line_index, last_line_index); the last duplicate
    assignment wins, matching Compose's effective environment.
    """
    entries = {}
    if not path.is_file():
        return entries
    lines = path.read_text(encoding="utf-8").splitlines(keepends=True)
    assignment = re.compile(r"^\s*(?:export\s+)?([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(.*)$")
    index = 0
    while index < len(lines):
        body, _ = split_env_line_ending(lines[index])
        if not body.strip() or body.lstrip().startswith("#"):
            index += 1
            continue
        match = assignment.match(body)
        if not match:
            index += 1
            continue
        key, raw_value = match.groups()
        value_text = raw_value.lstrip()
        start = index
        end = index
        if value_text.startswith(("'", '"')):
            quote = value_text[0]
            rest = value_text[1:]
            pieces = []
            closed = False
            escaped = False
            while True:
                close, escaped = closing_quote_index(rest, quote, escaped)
                if close != -1:
                    pieces.append(rest[:close])
                    closed = True
                    break
                pieces.append(rest)
                if end + 1 >= len(lines):
                    break
                end += 1
                rest, _ = split_env_line_ending(lines[end])
                pieces.append("\n")
            if not closed:
                raise ValueError(f".env has an unterminated quoted value for {key}")
            value = "".join(pieces)
            if quote == '"':
                value = value.replace('\\"', '"').replace("\\\\", "\\")
            else:
                value = value.replace("\\'", "'").replace("\\\\", "\\")
        else:
            value = re.sub(r"\s+#.*$", "", value_text).strip()
        entries[key] = (value, start, end)
        index = end + 1
    return entries


def parse_env_file(path):
    """Parse Compose-style .env assignments, with the last duplicate winning."""
    return {key: entry[0] for key, entry in parse_env_entries(path).items()}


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
    entry = parse_env_entries(path).get("EZY_IMAGE")
    if entry:
        _, start, end = entry
        ending = "\r\n" if lines[end].endswith("\r\n") else "\n" if lines[end].endswith("\n") else ""
        lines[start : end + 1] = ["EZY_IMAGE=" + image + ending]
    else:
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
