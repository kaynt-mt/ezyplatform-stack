import importlib.util
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import posixbash

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "ezy_runner.py"
SPEC = importlib.util.spec_from_file_location("ezy_runner", SCRIPT)
RUNNER = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(RUNNER)

REPO = Path(__file__).resolve().parents[1]

# A real POSIX bash (Git-Bash on Windows, system bash on macOS/Linux). The ezy
# launcher is a bash script; on Windows it must be invoked through bash rather than
# exec'd directly (which raises WinError 193, "not a valid Win32 application").
BASH = posixbash.find_posix_bash()


def ezy_argv(ezy, *args):
    """Argv that runs the bash ``ezy`` launcher through a POSIX bash.

    On macOS/Linux ``BASH`` is the system bash and this is equivalent to invoking the
    script with bash explicitly; on Windows it routes through Git-Bash so the shebang
    script actually executes instead of raising WinError 193.
    """
    return [BASH, posixbash.to_msys_path(ezy), *args]

SCAFFOLD_SNIPPET = '''create_command() {
    require_dev
    mkdir -p "$out"
    local cmd=(ezy.sh create "$name" -g "$group" -o "$out")
    [ -n "$OPT_PACKAGE" ] && cmd+=(-p "$OPT_PACKAGE")
    log "${cmd[*]}"
    "${cmd[@]}" < /dev/null >&2 || die "ezy.sh create failed"
    [ -f "$out/$name/pom.xml" ] || die "project was not created"
}
'''


class ComposeCoreImageTests(unittest.TestCase):
    def write_compose(self, root, image_line):
        (root / "compose.yaml").write_text(
            "services:\n"
            "  mysql:\n"
            "    image: mysql:8.0\n"
            "  ezyplatform:\n"
            f"    image: {image_line}\n"
            "    build:\n"
            "      context: .upstream/ezyplatform-docker\n",
            encoding="utf-8",
        )

    def test_reads_only_ezyplatform_service_image(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            self.write_compose(root, "ezyplatform-stack/core:1.5.9-1.5.6-84a5a5d")
            self.assertEqual(
                RUNNER.compose_core_image(root),
                "ezyplatform-stack/core:1.5.9-1.5.6-84a5a5d",
            )

    def test_accepts_inline_comments_and_quotes(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            self.write_compose(root, '"ezyplatform-stack/core:1.5.9"  # pinned core')
            self.assertEqual(RUNNER.compose_core_image(root), "ezyplatform-stack/core:1.5.9")

    def test_hash_inside_unquoted_scalar_is_not_a_comment(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            self.write_compose(root, "example/core:tag#suffix")
            self.assertEqual(RUNNER.compose_core_image(root), "example/core:tag#suffix")

    def test_rejects_compose_without_core_image(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "compose.yaml").write_text("services: {}\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "ezyplatform image"):
                RUNNER.compose_core_image(root)


class PortableImageTests(unittest.TestCase):
    def test_compose_build_block_uses_project_local_context(self):
        block = RUNNER.compose_build_block(REPO)

        self.assertIn("context: ./ezyplatform-image", block)
        self.assertIn('EZ_VERSION: "1.6.3"', block)
        self.assertIn('EZYARTICLE_VERSION: "1.5.8"', block)
        self.assertIn("python:3.14-alpine@sha256:", block)
        self.assertIn("eclipse-temurin:11-jre@sha256:", block)

    def test_portable_image_keeps_pinned_tag_but_uses_local_namespace(self):
        self.assertEqual(
            RUNNER.portable_core_image(REPO),
            "ezyplatform-local/core:1.6.3-1.5.8-4cd08df",
        )

    def test_inject_build_block_is_exact_and_idempotent(self):
        compose = "services:\n  ezyplatform:\n    image: ${EZY_IMAGE}\n    platform: linux/amd64\n"
        block = RUNNER.compose_build_block(REPO)

        first, changed = RUNNER.inject_build_block(compose, block)
        second, changed_again = RUNNER.inject_build_block(first, block)

        self.assertTrue(changed)
        self.assertFalse(changed_again)
        self.assertEqual(first, second)
        self.assertIn("context: ./ezyplatform-image", first)
        self.assertIn("    platform: linux/amd64", first)

    def test_make_project_portable_copies_build_context(self):
        with tempfile.TemporaryDirectory() as temp:
            project = Path(temp)
            (project / "docker-compose.yml").write_text(
                "services:\n  ezyplatform:\n    image: ${EZY_IMAGE}\n    platform: linux/amd64\n",
                encoding="utf-8",
            )

            changed = RUNNER.make_project_portable(REPO, project)

            self.assertTrue(changed)
            for name in RUNNER.IMAGE_BUILD_FILES:
                self.assertTrue((project / "ezyplatform-image" / name).is_file())
            self.assertIn("context: ./ezyplatform-image", (project / "docker-compose.yml").read_text(encoding="utf-8"))

    def test_inject_rejects_changed_upstream_compose_shape(self):
        with self.assertRaisesRegex(ValueError, "upstream local image shape"):
            RUNNER.inject_build_block("services: {}\n", RUNNER.compose_build_block(REPO))

    def test_inject_rejects_custom_existing_build_section(self):
        compose = (
            "services:\n  ezyplatform:\n    image: ${EZY_IMAGE}\n"
            "    build:\n      context: custom\n    platform: linux/amd64\n"
        )
        with self.assertRaisesRegex(ValueError, "custom build section"):
            RUNNER.inject_build_block(compose, RUNNER.compose_build_block(REPO))

    def test_inject_refreshes_stale_generated_build_args(self):
        block = RUNNER.compose_build_block(REPO)
        compose = "services:\n  ezyplatform:\n    image: ${EZY_IMAGE}\n    platform: linux/amd64\n"
        generated, _ = RUNNER.inject_build_block(compose, block)
        stale = generated.replace('EZ_VERSION: "1.6.3"', 'EZ_VERSION: "1.6.2"')

        refreshed, changed = RUNNER.inject_build_block(stale, block)

        self.assertTrue(changed)
        self.assertEqual(refreshed, generated)

    def test_replace_rejects_malformed_ezyplatform_image_build_block(self):
        compose = (
            "services:\n  ezyplatform:\n    image: ${EZY_IMAGE}\n"
            "    build:\n      context: ./ezyplatform-image\n    platform: linux/amd64\n"
        )
        with self.assertRaisesRegex(ValueError, "custom build section"):
            RUNNER.inject_build_block(compose, RUNNER.compose_build_block(REPO))

    def test_implicit_build_image_must_equal_current_portable_tag(self):
        expected = "ezyplatform-local/core:1.6.3-1.5.8-4cd08df"
        self.assertTrue(RUNNER.can_implicitly_build_image(expected, expected))
        self.assertFalse(RUNNER.can_implicitly_build_image("ezyplatform-local/core:old", expected))
        self.assertFalse(RUNNER.can_implicitly_build_image("ezyplatform-stack/core:1.6.3-1.5.8-4cd08df", expected))
        self.assertFalse(RUNNER.can_implicitly_build_image("cppai/ezyplatform-app:1.6.1", expected))
        self.assertFalse(RUNNER.can_implicitly_build_image("example.com/custom/core:1", expected))
        self.assertFalse(RUNNER.can_implicitly_build_image("", expected))

    def test_replace_rejects_extra_service_keys_inside_build_span(self):
        block = RUNNER.compose_build_block(REPO)
        compose = "services:\n  ezyplatform:\n    image: ${EZY_IMAGE}\n    platform: linux/amd64\n"
        generated, _ = RUNNER.inject_build_block(compose, block)
        customized = generated.replace("    platform: linux/amd64", "    labels:\n      custom: value\n    platform: linux/amd64")

        with self.assertRaisesRegex(ValueError, "custom build section"):
            RUNNER.inject_build_block(customized, block)

    def test_replace_rejects_custom_dockerfile_inside_generated_recipe(self):
        block = RUNNER.compose_build_block(REPO)
        compose = "services:\n  ezyplatform:\n    image: ${EZY_IMAGE}\n    platform: linux/amd64\n"
        generated, _ = RUNNER.inject_build_block(compose, block)
        customized = generated.replace("      context: ./ezyplatform-image\n", "      context: ./ezyplatform-image\n      dockerfile: CustomDockerfile\n")

        with self.assertRaisesRegex(ValueError, "custom build section"):
            RUNNER.inject_build_block(customized, block)

    def test_replace_rejects_changed_build_context(self):
        block = RUNNER.compose_build_block(REPO)
        compose = "services:\n  ezyplatform:\n    image: ${EZY_IMAGE}\n    platform: linux/amd64\n"
        generated, _ = RUNNER.inject_build_block(compose, block)
        customized = generated.replace("context: ./ezyplatform-image", "context: ./custom-image")

        with self.assertRaisesRegex(ValueError, "custom build section"):
            RUNNER.inject_build_block(customized, block)

    def test_copy_image_build_context_normalizes_crlf_and_preserves_mode(self):
        with tempfile.TemporaryDirectory() as temp:
            workspace = Path(temp)
            source = workspace / "stack" / ".upstream" / "ezyplatform-docker"
            source.mkdir(parents=True)
            for name in RUNNER.IMAGE_BUILD_FILES:
                (source / name).write_bytes(name.encode() + b"\r\nline\r\n")
            entrypoint = source / "entrypoint.sh"
            entrypoint.chmod(0o755)
            project = workspace / "project"

            RUNNER.copy_image_build_context(workspace / "stack", project)

            copied = (project / "ezyplatform-image" / "entrypoint.sh").read_bytes()
            self.assertNotIn(b"\r", copied)
            self.assertIn(b"\nline\n", copied)
            if os.name == "posix":
                self.assertTrue((project / "ezyplatform-image" / "entrypoint.sh").stat().st_mode & 0o100)


class LocalImageNeedTests(unittest.TestCase):
    def test_only_new_local_or_both_need_the_image_before_prompting(self):
        self.assertFalse(RUNNER.needs_local_image(["root", "--version"]))
        self.assertFalse(RUNNER.needs_local_image(["root", "new", "app", "--mode", "live"]))
        self.assertTrue(RUNNER.needs_local_image(["root", "new", "app", "--mode", "local"]))
        self.assertTrue(RUNNER.needs_local_image(["root", "new", "app", "--mode=both"]))

    def test_matches_argparse_abbreviations_and_end_of_options(self):
        self.assertEqual(RUNNER.requested_new_mode(["app", "--mo", "local"]), "local")
        self.assertEqual(RUNNER.requested_new_mode(["app", "--mod=both"]), "both")
        self.assertEqual(RUNNER.requested_new_mode(["app", "--m", "local"]), "local")
        self.assertIsNone(RUNNER.requested_new_mode(["app", "--", "--mode", "local"]))
        self.assertIsNone(RUNNER.requested_new_mode(["app", "--modefoo", "local"]))

    def test_new_local_invocation_patches_generated_compose(self):
        with tempfile.TemporaryDirectory() as temp:
            workspace = Path(temp)
            root = workspace / "checkout"
            package = root / ".upstream" / "ezyplatform-cli" / "src" / "ezyplatform_cli"
            package.mkdir(parents=True)
            (package / "__init__.py").write_text("", encoding="utf-8")
            (package / "cli.py").write_text(
                "def main():\n"
                "    from . import project_new\n"
                "    return project_new.run()\n",
                encoding="utf-8",
            )
            (package / "project_new.py").write_text(
                "from pathlib import Path\n"
                "import sys\n"
                "from . import local_stack\n"
                "def run():\n"
                "    root = Path(sys.argv[2])\n"
                "    root.mkdir(exist_ok=True)\n"
                "    local_stack.write_files(root, print)\n"
                "    return 0\n",
                encoding="utf-8",
            )
            (package / "local_stack.py").write_text(
                "import os\n"
                "from pathlib import Path\n"
                "def write_files(root, report):\n"
                "    root = Path(root)\n"
                "    (root / 'docker-compose.yml').write_text(\n"
                "        'services:\\n  ezyplatform:\\n    image: ${EZY_IMAGE}\\n    platform: linux/amd64\\n'\n"
                "    )\n"
                "    (root / '.env').write_text('EZY_IMAGE=' + os.environ.get('EZY_LOCAL_IMAGE', '') + '\\n')\n"
                "    return {'EZY_IMAGE': os.environ.get('EZY_LOCAL_IMAGE', '')}\n",
                encoding="utf-8",
            )
            docker_source = root / ".upstream" / "ezyplatform-docker"
            docker_source.mkdir(parents=True)
            for name in RUNNER.IMAGE_BUILD_FILES:
                (docker_source / name).write_text("# test fixture\n", encoding="utf-8")
            (root / "compose.yaml").write_text((REPO / "compose.yaml").read_text(encoding="utf-8"), encoding="utf-8")

            old_argv = sys.argv[:]
            old_cwd = Path.cwd()
            old_image = os.environ.pop("EZY_LOCAL_IMAGE", None)
            fake_source = str(root / ".upstream" / "ezyplatform-cli" / "src")
            try:
                os.chdir(workspace)
                result = RUNNER.main([str(root), "new", "app", "--mode", "local"])
            finally:
                os.chdir(old_cwd)
                sys.argv[:] = old_argv
                if fake_source in sys.path:
                    sys.path.remove(fake_source)
                for module_name in list(sys.modules):
                    if module_name == "ezyplatform_cli" or module_name.startswith("ezyplatform_cli."):
                        sys.modules.pop(module_name)
                if old_image is not None:
                    os.environ["EZY_LOCAL_IMAGE"] = old_image
                else:
                    os.environ.pop("EZY_LOCAL_IMAGE", None)

            self.assertEqual(result, 0)
            generated = workspace / "app"
            compose = (generated / "docker-compose.yml").read_text(encoding="utf-8")
            self.assertIn("context: ./ezyplatform-image", compose)
            self.assertIn('EZ_VERSION: "1.6.3"', compose)
            self.assertEqual(
                (generated / ".env").read_text(encoding="utf-8"),
                "EZY_IMAGE=ezyplatform-local/core:1.6.3-1.5.8-4cd08df\n",
            )
            self.assertTrue((generated / "ezyplatform-image" / "Dockerfile").is_file())


class EzydevPatchTests(unittest.TestCase):
    def test_precreates_project_directory_and_answers_empty_dir_prompt(self):
        patched = RUNNER.patch_ezydev_script(SCAFFOLD_SNIPPET)
        self.assertIn('mkdir "$out/$name"', patched)
        self.assertIn('if ! "${cmd[@]}" <<< "yes" >&2; then', patched)
        self.assertNotIn('"${cmd[@]}" < /dev/null', patched)

    def test_removes_only_empty_project_directory_after_scaffold_failure(self):
        patched = RUNNER.patch_ezydev_script(SCAFFOLD_SNIPPET)
        self.assertEqual(patched.count('rmdir "$out/$name" 2>/dev/null || true'), 2)
        self.assertIn('if [ ! -f "$out/$name/pom.xml" ]; then', patched)
        self.assertNotIn('[ -f "$out/$name/pom.xml" ] || die', patched)

    def test_rejects_changed_upstream_script_instead_of_silently_skipping(self):
        with self.assertRaisesRegex(ValueError, "scaffold patch"):
            RUNNER.patch_ezydev_script("create_command() {\n}\n")

    def test_copies_skills_tree_and_patches_only_copy(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source = root / "source"
            script = source / "ezy-develop" / "scripts"
            script.mkdir(parents=True)
            (script / "ezydev.sh").write_text(SCAFFOLD_SNIPPET, encoding="utf-8")
            (source / "VENDORED.json").write_text("{}", encoding="utf-8")

            copied = RUNNER.patched_skills_tree(source, root / "temporary")

            self.assertEqual((source / "ezy-develop" / "scripts" / "ezydev.sh").read_text(encoding="utf-8"), SCAFFOLD_SNIPPET)
            copied_script = (copied / "ezy-develop" / "scripts" / "ezydev.sh").read_text(encoding="utf-8")
            self.assertIn('mkdir "$out/$name"', copied_script)
            self.assertTrue((copied / "VENDORED.json").is_file())


@posixbash.requires_bash
class LauncherIntegrationTests(unittest.TestCase):
    def make_checkout(self, root):
        scripts = root / "scripts"
        scripts.mkdir()
        for name in ("ezy", "ezy_runner.py"):
            shutil.copy2(REPO / "scripts" / name, scripts / name)
        (root / "compose.yaml").write_text((REPO / "compose.yaml").read_text(encoding="utf-8"), encoding="utf-8")
        package = root / ".upstream" / "ezyplatform-cli" / "src" / "ezyplatform_cli"
        package.mkdir(parents=True)
        (package / "__init__.py").write_text("", encoding="utf-8")
        skills = package / "skills" / "ezy-develop" / "scripts"
        skills.mkdir(parents=True)
        (skills / "ezydev.sh").write_text(SCAFFOLD_SNIPPET, encoding="utf-8")
        docker_source = root / ".upstream" / "ezyplatform-docker"
        docker_source.mkdir(parents=True)
        for name in RUNNER.IMAGE_BUILD_FILES:
            (docker_source / name).write_text("# test fixture\n", encoding="utf-8")
        (package / "cli.py").write_text(
            "import os\n"
            f"SKILLS = {str(package / 'skills')!r}\n"
            "def main():\n"
            "    print('image=' + os.environ.get('EZY_LOCAL_IMAGE', ''))\n"
            "    print('skills=' + SKILLS)\n"
            "    if os.environ.get('PRINT_EZYDEV'):\n"
            "        print(open(os.path.join(SKILLS, 'ezy-develop/scripts/ezydev.sh')).read())\n"
            "    return 0\n",
            encoding="utf-8",
        )
        return scripts / "ezy"

    def run_ezy(self, ezy, *args, env=None, check=True):
        env = os.environ.copy() if env is None else env
        env.pop("EZY_LOCAL_IMAGE", None)
        return subprocess.run(ezy_argv(ezy, *args), capture_output=True, text=True, env=env, check=check)

    def test_local_new_pins_local_image_and_keeps_user_override(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "checkout"
            root.mkdir()
            ezy = self.make_checkout(root)

            for mode_args in (("--mode", "local"), ("--mo", "local"), ("--mod=both",)):
                first = self.run_ezy(ezy, "new", "app", *mode_args)
                self.assertIn("image=ezyplatform-local/core:1.6.3-1.5.8-4cd08df", first.stdout)

            env = os.environ.copy()
            env["EZY_LOCAL_IMAGE"] = "example/custom:1"
            second = subprocess.run(
                ezy_argv(ezy, "new", "app", "--mode", "local"),
                capture_output=True,
                text=True,
                env=env,
                check=True,
            )
            self.assertIn("image=example/custom:1", second.stdout)

    def test_unrelated_live_and_override_commands_do_not_read_compose_image(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "checkout"
            root.mkdir()
            ezy = self.make_checkout(root)
            (root / "compose.yaml").write_text("services: {}\n", encoding="utf-8")

            version = self.run_ezy(ezy, "--version")
            self.assertIn("image=\n", version.stdout)
            live = self.run_ezy(ezy, "new", "app", "--mode", "live")
            self.assertIn("image=\n", live.stdout)

            env = os.environ.copy()
            env["EZY_LOCAL_IMAGE"] = "example/custom:1"
            override = subprocess.run(
                ezy_argv(ezy, "new", "app", "--mode", "local"),
                capture_output=True,
                text=True,
                env=env,
                check=True,
            )
            self.assertIn("image=example/custom:1", override.stdout)

    def test_local_new_reports_missing_compose_image_without_traceback(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "checkout"
            root.mkdir()
            ezy = self.make_checkout(root)
            (root / "compose.yaml").write_text("services: {}\n", encoding="utf-8")

            result = self.run_ezy(ezy, "new", "app", "--mode", "local", check=False)

            self.assertEqual(result.returncode, 1)
            self.assertIn("cannot prepare the portable local core image", result.stderr)
            self.assertNotIn("Traceback", result.stderr)

    def test_only_dev_create_uses_patched_copy(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "checkout"
            root.mkdir()
            ezy = self.make_checkout(root)
            original_skills = root / ".upstream" / "ezyplatform-cli" / "src" / "ezyplatform_cli" / "skills"
            env = os.environ.copy()
            env["PRINT_EZYDEV"] = "1"

            create = subprocess.run(
                ezy_argv(ezy, "dev", "create"), capture_output=True, text=True, env=env, check=True,
            )
            self.assertIn('mkdir "$out/$name"', create.stdout)
            patched_path = next(
                line.removeprefix("skills=") for line in create.stdout.splitlines() if line.startswith("skills=")
            )
            self.assertNotEqual(patched_path, str(original_skills))

            status = subprocess.run(
                ezy_argv(ezy, "dev", "status"), capture_output=True, text=True, env=env, check=True,
            )
            self.assertIn(f"skills={original_skills}", status.stdout)
            self.assertNotIn('mkdir "$out/$name"', status.stdout)

            plain = subprocess.run(
                ezy_argv(ezy, "skills-path"), capture_output=True, text=True, env=env, check=True,
            )
            self.assertIn(f"skills={original_skills}", plain.stdout)
            self.assertNotIn('mkdir "$out/$name"', plain.stdout)


if __name__ == "__main__":
    unittest.main()
