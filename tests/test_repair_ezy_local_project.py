import importlib.util
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "repair-ezy-local-project.py"
REPO = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("repair_ezy_local_project", SCRIPT)
REPAIR = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(REPAIR)

GENERATED_COMPOSE = """services:
  ezyplatform:
    image: ${EZY_IMAGE}
    platform: linux/amd64
"""


class RepairEzyLocalProjectTests(unittest.TestCase):
    def make_project(self, root, image="ezyplatform-stack/core:1.6.3-1.5.8-4cd08df"):
        (root / "docker-compose.yml").write_text(GENERATED_COMPOSE, encoding="utf-8")
        (root / ".env").write_text(
            "COMPOSE_PROJECT_NAME=demo\n"
            f"EZY_IMAGE={image}\n"
            "MYSQL_PASSWORD=secret-placeholder\n",
            encoding="utf-8",
        )

    def run_script(self, project, *args):
        return subprocess.run(
            [sys.executable, str(SCRIPT), str(project), *args],
            capture_output=True,
            text=True,
            check=False,
        )

    def test_repairs_generated_project_without_printing_env_secrets(self):
        with tempfile.TemporaryDirectory() as temp:
            project = Path(temp)
            self.make_project(project)

            result = self.run_script(project)

            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertNotIn("secret-placeholder", result.stdout + result.stderr)
            compose = (project / "docker-compose.yml").read_text(encoding="utf-8")
            self.assertIn("context: ./ezyplatform-image", compose)
            self.assertIn('EZ_VERSION: "1.6.3"', compose)
            self.assertIn("EZY_IMAGE=ezyplatform-local/core:1.6.3-1.5.8-4cd08df", (project / ".env").read_text(encoding="utf-8"))
            self.assertIn("MYSQL_PASSWORD=secret-placeholder", (project / ".env").read_text(encoding="utf-8"))
            for name in REPAIR.RUNNER.IMAGE_BUILD_FILES:
                self.assertTrue((project / "ezyplatform-image" / name).is_file())

    def test_check_reports_change_without_writing(self):
        with tempfile.TemporaryDirectory() as temp:
            project = Path(temp)
            self.make_project(project)
            before = (project / "docker-compose.yml").read_text(encoding="utf-8")

            result = self.run_script(project, "--check")

            self.assertEqual(result.returncode, 1)
            self.assertIn("would add the pinned ezyplatform-image build context", result.stdout)
            self.assertEqual((project / "docker-compose.yml").read_text(encoding="utf-8"), before)
            self.assertFalse((project / "ezyplatform-image").exists())

    def test_refuses_custom_image_without_force(self):
        with tempfile.TemporaryDirectory() as temp:
            project = Path(temp)
            self.make_project(project, image="example.com/custom/core:1")

            result = self.run_script(project)

            self.assertEqual(result.returncode, 1)
            self.assertIn("custom value", result.stderr)
            self.assertIn("EZY_IMAGE=example.com/custom/core:1", (project / ".env").read_text(encoding="utf-8"))

    def test_already_portable_project_check_is_clean(self):
        with tempfile.TemporaryDirectory() as temp:
            project = Path(temp)
            self.make_project(project, image="ezyplatform-local/core:1.6.3-1.5.8-4cd08df")
            first = self.run_script(project)
            self.assertEqual(first.returncode, 0, first.stderr)

            second = self.run_script(project, "--check")

            self.assertEqual(second.returncode, 0, second.stderr)
            self.assertIn("project is already portable", second.stdout)

    def test_check_detects_stale_generated_build_recipe(self):
        with tempfile.TemporaryDirectory() as temp:
            project = Path(temp)
            self.make_project(project, image="ezyplatform-local/core:1.6.3-1.5.8-4cd08df")
            first = self.run_script(project)
            self.assertEqual(first.returncode, 0, first.stderr)
            compose_path = project / "docker-compose.yml"
            compose_path.write_text(
                compose_path.read_text(encoding="utf-8").replace('EZ_VERSION: "1.6.3"', 'EZ_VERSION: "1.6.2"'),
                encoding="utf-8",
            )

            result = self.run_script(project, "--check")

            self.assertEqual(result.returncode, 1)
            self.assertIn("would add the pinned ezyplatform-image build context", result.stdout)

    def test_env_parser_honors_spacing_quotes_comments_and_last_duplicate(self):
        with tempfile.TemporaryDirectory() as temp:
            env = Path(temp) / ".env"
            env.write_text(
                " EZY_IMAGE = example/custom:first\n"
                "EZY_IMAGE=ignored\n"
                "export EZY_IMAGE = 'ezyplatform-stack/core:quoted' # trailing comment\n"
                "COMPOSE_PROJECT_NAME = demo\n",
                encoding="utf-8",
            )

            self.assertEqual(REPAIR.read_env_image(env), "ezyplatform-stack/core:quoted")
            self.assertEqual(REPAIR.read_env_value(env, "COMPOSE_PROJECT_NAME"), "demo")

    def test_repair_accepts_spaced_and_quoted_legacy_image(self):
        with tempfile.TemporaryDirectory() as temp:
            project = Path(temp)
            (project / "docker-compose.yml").write_text(GENERATED_COMPOSE, encoding="utf-8")
            (project / ".env").write_text(
                "COMPOSE_PROJECT_NAME=demo\n"
                " EZY_IMAGE = \"ezyplatform-stack/core:1.6.3-1.5.8-4cd08df\"\n",
                encoding="utf-8",
            )

            result = self.run_script(project)

            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("EZY_IMAGE=ezyplatform-local/core:1.6.3-1.5.8-4cd08df", (project / ".env").read_text(encoding="utf-8"))

    def test_repair_replaces_effective_last_duplicate_image(self):
        with tempfile.TemporaryDirectory() as temp:
            project = Path(temp)
            (project / "docker-compose.yml").write_text(GENERATED_COMPOSE, encoding="utf-8")
            (project / ".env").write_text(
                "COMPOSE_PROJECT_NAME=demo\n"
                "EZY_IMAGE=example/custom:first\n"
                "EZY_IMAGE=ezyplatform-stack/core:1.6.3-1.5.8-4cd08df\n",
                encoding="utf-8",
            )

            result = self.run_script(project)

            self.assertEqual(result.returncode, 0, result.stderr)
            lines = (project / ".env").read_text(encoding="utf-8").splitlines()
            self.assertIn("EZY_IMAGE=example/custom:first", lines)
            self.assertEqual(lines[-1], "EZY_IMAGE=ezyplatform-local/core:1.6.3-1.5.8-4cd08df")

    def test_repair_refuses_spaced_custom_image(self):
        with tempfile.TemporaryDirectory() as temp:
            project = Path(temp)
            (project / "docker-compose.yml").write_text(GENERATED_COMPOSE, encoding="utf-8")
            (project / ".env").write_text(
                "COMPOSE_PROJECT_NAME=demo\n EZY_IMAGE = example/custom:spaced\n",
                encoding="utf-8",
            )

            result = self.run_script(project)

            self.assertEqual(result.returncode, 1)
            self.assertIn("custom value", result.stderr)

    def test_multiline_value_does_not_hide_or_corrupt_effective_image(self):
        with tempfile.TemporaryDirectory() as temp:
            project = Path(temp)
            (project / "docker-compose.yml").write_text(GENERATED_COMPOSE, encoding="utf-8")
            (project / ".env").write_text(
                "COMPOSE_PROJECT_NAME=demo\n"
                "MULTI=\"first\n"
                "EZY_IMAGE=example/inside-multiline:1\n"
                "last\"\n"
                "EZY_IMAGE=ezyplatform-stack/core:1.6.3-1.5.8-4cd08df\n",
                encoding="utf-8",
            )

            result = self.run_script(project)

            self.assertEqual(result.returncode, 0, result.stderr)
            text = (project / ".env").read_text(encoding="utf-8")
            self.assertIn("MULTI=\"first\nEZY_IMAGE=example/inside-multiline:1\nlast\"\n", text)
            self.assertTrue(text.endswith("EZY_IMAGE=ezyplatform-local/core:1.6.3-1.5.8-4cd08df\n"))

    def test_escaped_apostrophe_inside_multiline_value_does_not_start_assignment(self):
        with tempfile.TemporaryDirectory() as temp:
            env = Path(temp) / ".env"
            env.write_text(
                "MULTI='first\\'\n"
                "EZY_IMAGE=example/inside-multiline:1\n"
                "last'\n"
                "EZY_IMAGE=real/outside:1\n",
                encoding="utf-8",
            )

            self.assertEqual(REPAIR.read_env_image(env), "real/outside:1")
            self.assertEqual(REPAIR.read_env_value(env, "MULTI"), "first'\nEZY_IMAGE=example/inside-multiline:1\nlast")

    def test_unterminated_image_quote_is_rejected_without_erasing_later_settings(self):
        with tempfile.TemporaryDirectory() as temp:
            project = Path(temp)
            (project / "docker-compose.yml").write_text(GENERATED_COMPOSE, encoding="utf-8")
            env_text = (
                "EZY_IMAGE=\"ezyplatform-stack/core:unterminated\n"
                "COMPOSE_PROJECT_NAME=demo\n"
                "MYSQL_PASSWORD=secret-placeholder\n"
            )
            (project / ".env").write_text(env_text, encoding="utf-8")

            result = self.run_script(project, "--force-image")

            self.assertEqual(result.returncode, 1)
            self.assertIn("unterminated quoted value", result.stderr)
            self.assertEqual((project / ".env").read_text(encoding="utf-8"), env_text)


if __name__ == "__main__":
    unittest.main()
