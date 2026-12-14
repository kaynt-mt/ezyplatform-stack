import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
SCRIPT = REPO / "deploy" / "golden" / "resolve-golden-tag.py"
WORKFLOW = (REPO / ".github" / "workflows" / "build-golden-image.yml").read_text(encoding="utf-8")
TEMPLATE = (REPO / "deploy" / "dokploy-template" / "blueprints" / "ezyplatform-base" / "template.toml").read_text(encoding="utf-8")

IMAGE_BASE = "ghcr.io/example/ezyplatform-golden"


def resolve_text(text, ez_version="1.6.3", expected_image=IMAGE_BASE):
    with tempfile.TemporaryDirectory() as temp:
        template = Path(temp) / "template.toml"
        template.write_text(text, encoding="utf-8")
        return subprocess.run(
            [sys.executable, str(SCRIPT), "--template", str(template), "--ez-version", ez_version, "--expected-image", expected_image],
            capture_output=True,
            text=True,
            check=False,
        )


class ResolveGoldenTagTests(unittest.TestCase):
    def test_real_template_resolves_current_pin(self):
        result = resolve_text(TEMPLATE, expected_image="ghcr.io/kaynt-mt/ezyplatform-golden")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("tag=1.6.3-base.1\n", result.stdout)
        self.assertIn("image=ghcr.io/kaynt-mt/ezyplatform-golden:1.6.3-base.1\n", result.stdout)

    def test_rejects_template_pinning_other_owner(self):
        result = resolve_text(TEMPLATE, expected_image="ghcr.io/someone-else/ezyplatform-golden")
        self.assertEqual(result.returncode, 1)
        self.assertIn("update the template for this fork/owner", result.stderr)

    def test_rejects_tag_mismatching_pinned_core(self):
        result = resolve_text(TEMPLATE, ez_version="1.6.4", expected_image="ghcr.io/kaynt-mt/ezyplatform-golden")
        self.assertEqual(result.returncode, 1)
        self.assertIn("update the template pin when upgrading the core", result.stderr)

    def test_rejects_template_without_golden_pin(self):
        result = resolve_text('env = [\n  "MYSQL_PASSWORD=x",\n]\n')
        self.assertEqual(result.returncode, 1)
        self.assertIn("does not define EZY_GOLDEN_IMAGE", result.stderr)


class GoldenWorkflowContractTests(unittest.TestCase):
    def test_main_pushes_trigger_the_release_check(self):
        self.assertIn("branches:", WORKFLOW)
        self.assertIn("- main", WORKFLOW)
        self.assertIn("- \"golden-*\"", WORKFLOW)

    def test_immutable_tags_are_never_rebuilt_or_overwritten(self):
        self.assertIn("docker manifest inspect", WORKFLOW)
        self.assertGreaterEqual(WORKFLOW.count("steps.exists.outputs.exists != 'true'"), 5)

    def test_main_releases_derive_tag_from_template(self):
        self.assertIn("deploy/golden/resolve-golden-tag.py", WORKFLOW)

    def test_workflow_core_pin_matches_template_pin_prefix(self):
        self.assertIn('EZ_VERSION: "1.6.3"', WORKFLOW)
        self.assertIn("ezyplatform-golden:1.6.3-base.1", TEMPLATE)


if __name__ == "__main__":
    unittest.main()
