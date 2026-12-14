#!/usr/bin/env python3
"""Stack integration layer for the pinned upstream ezy CLI.

The upstream checkout under .upstream stays byte-for-byte clean. Runtime-only
compatibility patches are applied to a temporary copy of its small skills tree.
"""
import os
import re
import shutil
import sys
import tempfile
from pathlib import Path

CREATE_SETUP = '''    require_dev
    mkdir -p "$out"
    local cmd=(ezy.sh create "$name" -g "$group" -o "$out")
'''
CREATE_SETUP_PATCHED = '''    require_dev
    mkdir -p "$out"
    mkdir "$out/$name"
    local cmd=(ezy.sh create "$name" -g "$group" -o "$out")
'''
CREATE_RUN = '''    "${cmd[@]}" < /dev/null >&2 || die "ezy.sh create failed"
'''
CREATE_RUN_PATCHED = '''    if ! "${cmd[@]}" <<< "yes" >&2; then
        rmdir "$out/$name" 2>/dev/null || true
        die "ezy.sh create failed"
    fi
'''
CREATE_POM_CHECK = '''    [ -f "$out/$name/pom.xml" ] || die "project was not created"
'''
CREATE_POM_CHECK_PATCHED = '''    if [ ! -f "$out/$name/pom.xml" ]; then
        rmdir "$out/$name" 2>/dev/null || true
        die "project was not created"
    fi
'''

IMAGE_BUILD_FILES = ("Dockerfile", "preinstall-modules.py", "entrypoint.sh")
GENERATED_IMAGE_NEEDLE = "    image: ${EZY_IMAGE}\n    platform:"


def can_implicitly_build_image(image, expected_image):
    """Whether regeneration may attach the current pinned build recipe to this tag."""
    return bool(image) and image == expected_image


def without_yaml_comment(line):
    """Remove a YAML plain-scalar comment, honoring single and double quotes."""
    quote = None
    escaped = False
    index = 0
    while index < len(line):
        char = line[index]
        if quote == '"':
            if escaped:
                escaped = False
            elif char == "\\":
                escaped = True
            elif char == '"':
                quote = None
        elif quote == "'":
            if char == "'":
                if index + 1 < len(line) and line[index + 1] == "'":
                    index += 1
                else:
                    quote = None
        elif char in ("'", '"'):
            quote = char
        elif char == "#" and (index == 0 or line[index - 1].isspace()):
            return line[:index]
        index += 1
    return line


def yaml_scalar(text):
    """Return the scalar forms used for Compose image tags, without quotes/comments."""
    value = without_yaml_comment(text).strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in ("'", '"'):
        quote = value[0]
        value = value[1:-1]
        if quote == "'":
            value = value.replace("''", "'")
    return value


def compose_build_block(root):
    """The ezyplatform service's build block from the stack compose file."""
    in_service = False
    in_build = False
    block = []
    for raw_line in (root / "compose.yaml").read_text(encoding="utf-8").splitlines():
        line = raw_line.rstrip()
        if re.match(r"^  ezyplatform:\s*$", line):
            in_service = True
            continue
        if in_service and re.match(r"^  [A-Za-z0-9_-]+:\s*$", line):
            in_service = False
        if not in_service:
            continue
        if re.match(r"^    build:\s*$", line):
            in_build = True
            block = [line]
            continue
        if in_build:
            if re.match(r"^    \S", line):
                break
            block.append(line)
    if not block:
        raise ValueError("compose.yaml does not define the ezyplatform build block")
    text = "\n".join(block) + "\n"
    if "context: .upstream/ezyplatform-docker" not in text:
        raise ValueError("compose.yaml ezyplatform build context no longer matches the expected upstream path")
    return text.replace("context: .upstream/ezyplatform-docker", "context: ./ezyplatform-image", 1)


def portable_core_image(root):
    """Local-only image tag used for generated projects; it is built, never pulled."""
    image = compose_core_image(root)
    if ":" not in image:
        raise ValueError("compose.yaml ezyplatform image does not include a tag")
    return "ezyplatform-local/core:" + image.rsplit(":", 1)[1]


def validate_portable_inputs(root):
    """Fail early when the pinned upstream Docker build context is incomplete."""
    compose_build_block(root)
    source = root / ".upstream" / "ezyplatform-docker"
    missing = [name for name in IMAGE_BUILD_FILES if not (source / name).is_file()]
    if missing:
        raise ValueError(
            "pinned ezyplatform-docker build context is incomplete; run python3 scripts/sync-upstream.py --runtime-only first"
        )


def copy_image_build_context(stack_root, project_root):
    """Copy the small pinned image build context into a generated site project.

    The copied files are text build inputs. Normalize them to LF so a Windows
    checkout with core.autocrlf=true cannot put a CR byte in entrypoint.sh's
    Linux shebang; copymode also preserves entrypoint.sh's executable bit on POSIX.
    """
    source = stack_root / ".upstream" / "ezyplatform-docker"
    target = project_root / "ezyplatform-image"
    target.mkdir(parents=True, exist_ok=True)
    for name in IMAGE_BUILD_FILES:
        source_file = source / name
        target_file = target / name
        data = source_file.read_bytes().replace(b"\r\n", b"\n").replace(b"\r", b"\n")
        target_file.write_bytes(data)
        shutil.copymode(source_file, target_file)


def replace_generated_build_block(compose_text, build_block):
    """Replace the build recipe previously generated by this stack, preserving the rest."""
    image_prefix = "    image: ${EZY_IMAGE}\n"
    start_needle = image_prefix + "    build:\n"
    start = compose_text.find(start_needle)
    if start == -1:
        raise ValueError("generated docker-compose.yml has an ezyplatform-image context but no generated build block")
    build_start = start + len(image_prefix)
    end = compose_text.find("    platform:", build_start)
    if end == -1:
        raise ValueError("generated docker-compose.yml build block does not end before the platform line")
    existing = compose_text[build_start:end]
    required = ("context: ./ezyplatform-image", "EZ_VERSION", "EZYARTICLE_VERSION")
    if any(marker not in existing for marker in required):
        raise ValueError("generated docker-compose.yml already has a custom build section")
    existing_lines = existing.splitlines()
    expected_lines = build_block.splitlines()
    if len(existing_lines) != len(expected_lines):
        raise ValueError("generated docker-compose.yml already has a custom build section")
    for existing_line, expected_line in zip(existing_lines, expected_lines):
        if existing_line.strip() and not existing_line.startswith("      ") and existing_line != "    build:":
            raise ValueError("generated docker-compose.yml already has a custom build section")
        if existing_line.lstrip().startswith("context:"):
            if existing_line != expected_line:
                raise ValueError("generated docker-compose.yml already has a custom build section")
        elif existing_line.split(":", 1)[0] != expected_line.split(":", 1)[0]:
            raise ValueError("generated docker-compose.yml already has a custom build section")
    if existing == build_block:
        return compose_text, False
    return compose_text[:build_start] + build_block + compose_text[end:], True


def inject_build_block(compose_text, build_block):
    """Add or refresh the local image build recipe in the generated compose text."""
    if "context: ./ezyplatform-image" in compose_text:
        return replace_generated_build_block(compose_text, build_block)
    if "    build:" in compose_text:
        raise ValueError("generated docker-compose.yml already has a custom build section")
    if GENERATED_IMAGE_NEEDLE not in compose_text:
        raise ValueError("generated docker-compose.yml no longer matches the upstream local image shape")
    replacement = "    image: ${EZY_IMAGE}\n" + build_block + "    platform:"
    return compose_text.replace(GENERATED_IMAGE_NEEDLE, replacement, 1), True


def make_project_portable(stack_root, project_root):
    """Make a generated local project build its core image instead of pulling it."""
    validate_portable_inputs(stack_root)
    copy_image_build_context(stack_root, project_root)
    compose_path = project_root / "docker-compose.yml"
    if not compose_path.is_file():
        raise ValueError("generated project does not contain docker-compose.yml")
    compose_text = compose_path.read_text(encoding="utf-8")
    updated, changed = inject_build_block(compose_text, compose_build_block(stack_root))
    if changed:
        compose_path.write_text(updated, encoding="utf-8")
    return changed


def compose_core_image(root):
    """Image tag built by this stack's compose.yaml for the pinned core."""
    in_service = False
    for raw_line in (root / "compose.yaml").read_text(encoding="utf-8").splitlines():
        line = without_yaml_comment(raw_line).rstrip()
        if re.match(r"^  ezyplatform:\s*$", line):
            in_service = True
            continue
        if in_service and re.match(r"^  [A-Za-z0-9_-]+:\s*$", line):
            in_service = False
        if in_service:
            match = re.match(r"^    image:\s*(.*?)\s*$", line)
            if match:
                image = yaml_scalar(match.group(1))
                if image:
                    return image
    raise ValueError("compose.yaml does not define the ezyplatform image")


def requested_new_mode(args):
    """The --mode value as argparse reads it, including unambiguous abbreviations."""
    mode = None
    index = 0
    while index < len(args):
        arg = args[index]
        if arg == "--":
            break
        option, separator, inline_value = arg.partition("=")
        name = option[2:] if option.startswith("--") else ""
        if name and "mode".startswith(name):
            if separator:
                mode = inline_value
            elif index + 1 < len(args):
                mode = args[index + 1]
                index += 1
        index += 1
    return mode


def needs_local_image(argv):
    """Whether this invocation can create a local Compose project."""
    if len(argv) < 2 or argv[1] != "new":
        return False
    mode = requested_new_mode(argv[2:])
    if mode is not None:
        return mode in {"local", "both"}
    return sys.stdin.isatty()


def patch_ezydev_script(text):
    """Make SDK 0.2.8 project creation write into the directory it expects.

    The SDK writes <out>/<name>/pom.xml without first creating <out>/<name>.
    Creating the empty directory here is safe because the CLI has already
    rejected an existing target; the SDK's overwrite confirmation receives
    "yes" for that empty directory. If creation fails before writing anything,
    rmdir removes only that empty directory so a corrected retry can run.
    """
    originals = (CREATE_SETUP, CREATE_RUN, CREATE_POM_CHECK)
    if any(original not in text for original in originals):
        raise ValueError("pinned ezydev.sh no longer matches the SDK scaffold patch")
    return (
        text.replace(CREATE_SETUP, CREATE_SETUP_PATCHED, 1)
        .replace(CREATE_RUN, CREATE_RUN_PATCHED, 1)
        .replace(CREATE_POM_CHECK, CREATE_POM_CHECK_PATCHED, 1)
    )


def patched_skills_tree(source, temporary_root):
    """Copy the CLI's skills tree and apply stack compatibility patches."""
    copied = Path(temporary_root) / "skills"
    shutil.copytree(source, copied)
    ezydev = copied / "ezy-develop" / "scripts" / "ezydev.sh"
    ezydev.write_text(patch_ezydev_script(ezydev.read_text(encoding="utf-8")), encoding="utf-8")
    return copied


def main(argv):
    root = Path(argv[0]).resolve()
    source = root / ".upstream" / "ezyplatform-cli" / "src"
    package = source / "ezyplatform_cli"
    if not package.is_dir():
        print("Run python3 scripts/sync-upstream.py first.", file=sys.stderr)
        return 1
    sys.path.insert(0, str(source))

    portable_local_project = needs_local_image(argv) and "EZY_LOCAL_IMAGE" not in os.environ
    if portable_local_project:
        try:
            validate_portable_inputs(root)
            os.environ["EZY_LOCAL_IMAGE"] = portable_core_image(root)
        except (OSError, ValueError) as error:
            print(f"ezy: cannot prepare the portable local core image: {error}", file=sys.stderr)
            return 1

    from ezyplatform_cli import cli

    if portable_local_project:
        try:
            from ezyplatform_cli import local_stack
        except ImportError:
            local_stack = None
        if local_stack is not None:
            upstream_write_files = local_stack.write_files

            def write_files_with_build_context(project_root, report):
                env = upstream_write_files(project_root, report)
                existing_image = env.get("EZY_IMAGE", "") if isinstance(env, dict) else ""
                expected_image = os.environ.get("EZY_LOCAL_IMAGE", "")
                if not can_implicitly_build_image(existing_image, expected_image):
                    if hasattr(report, "append"):
                        report.append(
                            "  = docker-compose.yml (custom or outdated EZY_IMAGE kept; run repair-ezy-local-project.py to opt into the pinned build)"
                        )
                    return env
                try:
                    changed = make_project_portable(root, Path(project_root))
                except (OSError, ValueError) as error:
                    print(f"ezy: project files were written but portable image setup failed: {error}", file=sys.stderr)
                    raise SystemExit(1) from error
                if hasattr(report, "append"):
                    report.append("  ~ ezyplatform-image/ (pinned local image build inputs)")
                    if changed:
                        report.append("  ~ docker-compose.yml (+ pinned local image build)")
                return env

            local_stack.write_files = write_files_with_build_context

    sys.argv = [str(root / "scripts" / "ezy"), *argv[1:]]
    if len(argv) > 2 and argv[1] == "dev" and argv[2] == "create":
        with tempfile.TemporaryDirectory(prefix="ezy-cli-skills-") as temporary:
            cli.SKILLS = str(patched_skills_tree(cli.SKILLS, temporary))
            return cli.main()
    return cli.main()


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
