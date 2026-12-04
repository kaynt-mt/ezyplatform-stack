import base64
import hashlib
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
import tomllib
import unittest
import zipfile
from pathlib import Path

import posixbash

ROOT = Path(__file__).resolve().parents[1]

# A real POSIX bash (Git-Bash on Windows, system bash on macOS/Linux) for the
# bash-only entrypoint tests. None when no usable bash exists on the host.
BASH = posixbash.find_posix_bash()
GOLDEN_DIR = ROOT / "deploy" / "golden"
TEMPLATE_DIR = ROOT / "deploy" / "dokploy-template"
INSTALLER_PATH = GOLDEN_DIR / "install-golden-bundle.py"
ENTRYPOINT_PATH = GOLDEN_DIR / "entrypoint-golden.sh"
MANAGER_PATH = TEMPLATE_DIR / "manage-template.py"


def load_module(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(module)
    return module


def make_module_zip(dest: Path, project: str, lanes=("admin", "web"), version="1.2.3", symlink=False, bad_path=None):
    with zipfile.ZipFile(dest, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for lane in lanes:
            kind = "themes" if lane == "theme" else "plugins"
            actual_lane = "web" if lane == "theme" else lane
            prefix = f"{project}/{actual_lane}/{kind}/{project}"
            zf.writestr(f"{prefix}/module.properties", f"version={version}\n")
            zf.writestr(f"{prefix}/lib/{project}-{version}.jar", b"fake-jar-bytes")
        if symlink:
            info = zipfile.ZipInfo(f"{project}/admin/plugins/{project}/evil-link")
            info.create_system = 3
            info.external_attr = (0o120777 << 16)
            zf.writestr(info, "/etc/passwd")
        if bad_path:
            zf.writestr(bad_path, "escape")
    return hashlib.sha256(dest.read_bytes()).hexdigest()


class DokployTemplateContractTests(unittest.TestCase):
    def test_manage_template_check_passes_for_repo(self):
        result = subprocess.run(
            [sys.executable, str(MANAGER_PATH), "--check"],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("OK:", result.stdout)

    def test_base64_import_matches_dokploy_compose_router_schema(self):
        result = subprocess.run(
            [sys.executable, str(MANAGER_PATH), "--base64", "ezyplatform-base"],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        decoded = json.loads(base64.b64decode(result.stdout.strip()).decode("utf-8"))
        self.assertIn("compose", decoded)
        self.assertIn("config", decoded)

        parsed_toml = tomllib.loads(decoded["config"])
        variables = parsed_toml["variables"]
        self.assertEqual(variables["mysql_root_password"], "${password:32}")
        self.assertEqual(variables["mysql_password"], "${password:32}")
        self.assertEqual(variables["web_domain"], "${domain}")
        self.assertEqual(variables["admin_domain"], "${domain}")

        domains = parsed_toml["config"]["domains"]
        ports = sorted(d["port"] for d in domains)
        self.assertEqual(ports, [8080, 9090])
        self.assertTrue(all(d["serviceName"] == "ezyplatform" for d in domains))

        env_list = parsed_toml["config"]["env"]
        self.assertTrue(any(item.startswith("EZY_GOLDEN_IMAGE=") for item in env_list))
        self.assertTrue(any(item.startswith("MYSQL_PASSWORD=") for item in env_list))

        self.assertNotIn("ports:", decoded["compose"])
        self.assertNotIn("container_name:", decoded["compose"])
        self.assertNotIn("dokploy-network", decoded["compose"])
        self.assertIn("expose:", decoded["compose"])
        self.assertIn("--performance-schema=OFF", decoded["compose"])

    def test_manager_rejects_forbidden_compose_directives(self):
        manager = load_module(MANAGER_PATH, "manage_template")
        bad_compose = (
            "services:\n"
            "  ezyplatform:\n"
            "    container_name: bad\n"
            "    ports:\n"
            "      - '8080:8080'\n"
            "    networks:\n"
            "      - dokploy-network\n"
        )
        errors = manager.check_compose_isolated_invariants(bad_compose, "bad.yml")
        self.assertEqual(len(errors), 3)

    def test_private_modules_gitignore_blocks_zips(self):
        gitignore = (GOLDEN_DIR / ".gitignore").read_text(encoding="utf-8")
        self.assertIn("private-modules/*.zip", gitignore)
        self.assertIn("private-modules/*.jar", gitignore)


class GoldenBundleInstallerTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.base = self.root / "base"
        self.overlay = self.root / "overlay"
        self.private = self.root / "private-modules"
        self.private.mkdir()
        (self.base / "settings").mkdir(parents=True)
        (self.base / "settings" / "platform.properties").write_text(
            "ezyplatform.version=1.6.3\n", encoding="utf-8"
        )
        (self.base / ".runtime" / "admin").mkdir(parents=True)
        (self.base / ".runtime" / "admin" / "plugins.txt").write_text(
            '[{"name": "ezyarticle", "active": true}]\n', encoding="utf-8"
        )

    def tearDown(self):
        self.temp.cleanup()

    def test_installs_local_private_bundle_preserving_existing_runtime(self):
        digest = make_module_zip(
            self.private / "custom-crm-1.0.0.zip",
            project="custom-crm",
            lanes=("admin", "web"),
            version="1.0.0",
        )
        manifest = self.root / "base-modules.tsv"
        manifest.write_text(
            f"# comment\nlocal\tcustom-crm\t1.0.0\tcustom-crm-1.0.0.zip\t{digest}\n",
            encoding="utf-8",
        )
        result = subprocess.run(
            [
                sys.executable,
                str(INSTALLER_PATH),
                str(self.base),
                str(self.overlay),
                str(manifest),
                str(self.private),
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue((self.overlay / "admin/plugins/custom-crm/module.properties").is_file())
        self.assertTrue((self.overlay / "web/plugins/custom-crm/module.properties").is_file())

        admin_runtime = json.loads((self.overlay / ".runtime/admin/plugins.txt").read_text(encoding="utf-8"))
        self.assertEqual(
            admin_runtime,
            [{"name": "ezyarticle", "active": True}, {"name": "custom-crm", "active": True}],
        )
        web_runtime = json.loads((self.overlay / ".runtime/web/plugins.txt").read_text(encoding="utf-8"))
        self.assertEqual(web_runtime, [{"name": "custom-crm", "active": True}])
        # Delta overlay must not duplicate base settings/platform.properties
        self.assertFalse((self.overlay / "settings/platform.properties").exists())

    def test_rejects_sha256_mismatch(self):
        make_module_zip(self.private / "custom-crm-1.0.0.zip", project="custom-crm")
        manifest = self.root / "base-modules.tsv"
        manifest.write_text(
            f"local\tcustom-crm\t1.0.0\tcustom-crm-1.0.0.zip\t{'0' * 64}\n",
            encoding="utf-8",
        )
        result = subprocess.run(
            [
                sys.executable,
                str(INSTALLER_PATH),
                str(self.base),
                str(self.overlay),
                str(manifest),
                str(self.private),
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("SHA-256 mismatch", result.stderr)

    def test_rejects_symlink_and_path_traversal(self):
        digest_sym = make_module_zip(self.private / "evil-sym.zip", project="evil-sym", symlink=True)
        manifest = self.root / "sym.tsv"
        manifest.write_text(f"local\tevil-sym\t1.0.0\tevil-sym.zip\t{digest_sym}\n", encoding="utf-8")
        res_sym = subprocess.run(
            [sys.executable, str(INSTALLER_PATH), str(self.base), str(self.overlay), str(manifest), str(self.private)],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertNotEqual(res_sym.returncode, 0)
        self.assertIn("symlinks are not supported", res_sym.stderr)

        digest_trav = make_module_zip(
            self.private / "evil-trav.zip",
            project="evil-trav",
            bad_path="evil-trav/admin/plugins/evil-trav/../../pwned.txt",
        )
        manifest2 = self.root / "trav.tsv"
        manifest2.write_text(f"local\tevil-trav\t1.0.0\tevil-trav.zip\t{digest_trav}\n", encoding="utf-8")
        res_trav = subprocess.run(
            [sys.executable, str(INSTALLER_PATH), str(self.base), str(self.overlay), str(manifest2), str(self.private)],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertNotEqual(res_trav.returncode, 0)
        self.assertIn("Unexpected archive path", res_trav.stderr)

    def test_empty_manifest_succeeds_cleanly(self):
        empty_manifest = self.root / "empty-base-modules.tsv"
        empty_manifest.write_text("# empty base bundle\n", encoding="utf-8")
        result = subprocess.run(
            [
                sys.executable,
                str(INSTALLER_PATH),
                str(self.base),
                str(self.overlay),
                str(empty_manifest),
                str(self.private),
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("No extra modules declared", result.stdout)


@posixbash.requires_bash
class GoldenEntrypointTests(unittest.TestCase):
    def test_entrypoint_writes_vm_options_and_preserves_custom_flags(self):
        with tempfile.TemporaryDirectory() as temp:
            ezy_root = Path(temp) / "ezy"
            (ezy_root / "admin").mkdir(parents=True)
            (ezy_root / "admin" / "vm-options.txt").write_text(
                "-XX:+UseG1GC\nMAX_HEAP_SIZE=999m\n", encoding="utf-8"
            )
            stub = Path(temp) / "stub.sh"
            stub.write_text("#!/usr/bin/env bash\necho HANDOFF_OK\n", encoding="utf-8")
            stub.chmod(0o755)

            env = {
                **os.environ,
                "EZY_ROOT": str(ezy_root),
                "UPSTREAM_ENTRYPOINT": str(stub),
                "ADMIN_MIN_HEAP_SIZE": "128m",
                "ADMIN_MAX_HEAP_SIZE": "256m",
                "WEB_MIN_HEAP_SIZE": "128m",
                "WEB_MAX_HEAP_SIZE": "384m",
            }
            res = subprocess.run(
                [BASH, posixbash.to_msys_path(ENTRYPOINT_PATH)],
                env=env,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertIn("HANDOFF_OK", res.stdout)

            admin_vm = (ezy_root / "admin" / "vm-options.txt").read_text(encoding="utf-8").splitlines()
            self.assertIn("-XX:+UseG1GC", admin_vm)
            self.assertIn("MIN_HEAP_SIZE=128m", admin_vm)
            self.assertIn("MAX_HEAP_SIZE=256m", admin_vm)
            self.assertNotIn("MAX_HEAP_SIZE=999m", admin_vm)

            web_vm = (ezy_root / "web" / "vm-options.txt").read_text(encoding="utf-8").splitlines()
            self.assertEqual(web_vm, ["MIN_HEAP_SIZE=128m", "MAX_HEAP_SIZE=384m"])

    def test_entrypoint_rejects_invalid_heap_size(self):
        with tempfile.TemporaryDirectory() as temp:
            env = {
                **os.environ,
                "EZY_ROOT": temp,
                "UPSTREAM_ENTRYPOINT": "/bin/true",
                "ADMIN_MAX_HEAP_SIZE": "256m;rm -rf /",
            }
            res = subprocess.run(
                [BASH, posixbash.to_msys_path(ENTRYPOINT_PATH)],
                env=env,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertNotEqual(res.returncode, 0)
            self.assertIn("must be a valid JVM heap size", res.stderr)
