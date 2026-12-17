import hashlib
import importlib.util
import io
import json
import os
import stat
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock
from zipfile import ZipFile, ZipInfo

import posixbash

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "sync-upstream.py"
SPEC = importlib.util.spec_from_file_location("sync_upstream", SCRIPT)
SYNC = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(SYNC)


def package(*entries):
    buffer = io.BytesIO()
    with ZipFile(buffer, "w") as archive:
        for name, data in entries:
            archive.writestr(name, data)
    body = buffer.getvalue()
    return body, hashlib.sha256(body).hexdigest()


def good_archives():
    return {
        "linux/amd64": ["https://releases.agentkit.best/binaries/3.2.0/ak_3.2.0_linux_amd64.tar.gz", "a" * 64, 1024],
    }


def make_skill(root, name, content="skill body"):
    skill_dir = root / name
    skill_dir.mkdir(parents=True, exist_ok=True)
    (skill_dir / "SKILL.md").write_text(content)
    return skill_dir


@unittest.skipIf(os.name == "nt", "Uses POSIX non-blocking file locks")
class UpstreamLockTests(unittest.TestCase):
    def test_lock_excludes_other_open_handles_and_releases_on_error(self):
        import fcntl

        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            with self.assertRaisesRegex(RuntimeError, "sync failed"):
                with SYNC.upstream_lock(root):
                    with (root / ".upstream" / ".sync.lock").open("rb") as handle:
                        with self.assertRaises(BlockingIOError):
                            fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
                    raise RuntimeError("sync failed")
            with (root / ".upstream" / ".sync.lock").open("rb") as handle:
                fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)


class SkillPackageTests(unittest.TestCase):
    def test_extracts_complete_skill(self):
        body, checksum = package(("SKILL.md", "skill"), ("scripts/tool.py", "script"))
        with tempfile.TemporaryDirectory() as temp:
            destination = Path(temp) / "skill"
            SYNC.extract_skill(body, checksum, destination)
            self.assertEqual((destination / "SKILL.md").read_text(), "skill")
            self.assertEqual((destination / "scripts" / "tool.py").read_text(), "script")

    def test_rejects_changed_package(self):
        body, _ = package(("SKILL.md", "skill"))
        with tempfile.TemporaryDirectory() as temp:
            with self.assertRaisesRegex(ValueError, "SHA-256 mismatch"):
                SYNC.extract_skill(body, "0" * 64, Path(temp) / "skill")

    def test_rejects_paths_outside_skill_and_links(self):
        symlink = ZipInfo("script")
        symlink.create_system = 3
        symlink.external_attr = (stat.S_IFLNK | 0o777) << 16
        for entry in ("../outside", "/outside", "..\\outside", symlink):
            with self.subTest(entry=entry), tempfile.TemporaryDirectory() as temp:
                destination = Path(temp) / "skill"
                body, checksum = package(("SKILL.md", "skill"), (entry, "outside"))
                with self.assertRaisesRegex(ValueError, "unsafe ZIP path"):
                    SYNC.extract_skill(body, checksum, destination)
                self.assertFalse(destination.exists())


class EzySnapshotTests(unittest.TestCase):
    def commit_skill_sources(self, plugins):
        def git(*args):
            subprocess.run(["git", "-C", str(plugins), *args], check=True, capture_output=True)

        git("init", "--quiet")
        git("-c", "core.autocrlf=false", "add", "--", "LICENSE", "core")
        git("-c", "user.name=Test", "-c", "user.email=test@example.invalid",
            "-c", "commit.gpgsign=false", "commit", "--quiet", "-m", "Test skill sources")

    def test_refresh_replaces_only_managed_snapshot_with_complete_sources(self):
        body, checksum = package(("SKILL.md", "library skill"), ("scripts/tool.py", "tool"))
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            plugins = root / "plugins"
            guide = make_skill(plugins / "core" / "skills", "ezy-guide")
            (guide / "SKILL.md").write_bytes(b"cppai skill\n")
            shared = plugins / "core" / "skills" / "ezy-shared"
            shared.mkdir()
            (shared / "helper.py").write_text("helper")
            (plugins / "LICENSE").write_bytes(b"CPPAI license\n")
            self.commit_skill_sources(plugins)
            crlf_checkout = root / "crlf-checkout"
            subprocess.run(["git", "clone", "--quiet", "--no-checkout", str(plugins), str(crlf_checkout)],
                           check=True, capture_output=True)
            crlf_git = ["git", "-C", str(crlf_checkout), "-c", "core.autocrlf=true"]
            subprocess.run([*crlf_git, "checkout", "--quiet", "--detach", "HEAD"], check=True, capture_output=True)
            self.assertEqual((crlf_checkout / "core" / "skills" / "ezy-guide" / "SKILL.md").read_bytes(),
                             b"cppai skill\r\n")
            self.assertEqual(subprocess.check_output([*crlf_git, "status", "--porcelain"]), b"")
            make_skill(root / ".agents" / "skills", "ak-plan")
            snapshot = root / "skills" / "upstream"
            make_skill(snapshot, "stale")
            (snapshot / SYNC.MANAGED).touch()
            make_skill(root / "skills", "stack-guide")

            with mock.patch.object(SYNC, "urlopen", return_value=io.BytesIO(body)) as download:
                SYNC.refresh_ezy_skills(crlf_checkout, {"42": ["ezyplatform-example", checksum]}, root=root)

            download.assert_called_once_with("https://ezyplatform.com/api/v1/skill-library/skills/42/package", timeout=30)
            self.assertEqual({p.parent.name for p in snapshot.glob("*/SKILL.md")}, {"ezy-guide", "ezyplatform-example"})
            self.assertEqual((snapshot / "ezyplatform-example" / "scripts" / "tool.py").read_text(), "tool")
            self.assertEqual((snapshot / "ezy-shared" / "helper.py").read_text(), "helper")
            self.assertEqual((snapshot / "ezy-guide" / "SKILL.md").read_bytes(), b"cppai skill\n")
            self.assertEqual((snapshot / "LICENSE-CPPAI").read_bytes(), b"CPPAI license\n")
            self.assertTrue((snapshot / SYNC.MANAGED).is_file())
            self.assertTrue((root / ".agents" / "skills" / "ak-plan" / "SKILL.md").is_file())
            self.assertTrue((root / "skills" / "stack-guide" / "SKILL.md").is_file())

    def test_refresh_rejects_unmanaged_snapshot_and_preserves_snapshot_on_checksum_failure(self):
        body, _ = package(("SKILL.md", "library skill"))
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            plugins = root / "plugins"
            make_skill(plugins / "core" / "skills", "ezy-guide")
            (plugins / "LICENSE").write_text("CPPAI license")
            self.commit_skill_sources(plugins)
            snapshot = root / "skills" / "upstream"
            original = make_skill(snapshot, "original", "keep")
            packages = {"42": ["ezyplatform-example", "0" * 64]}
            with mock.patch.object(SYNC, "urlopen") as download:
                with self.assertRaisesRegex(ValueError, "not managed"):
                    SYNC.refresh_ezy_skills(plugins, packages, root=root)
                download.assert_not_called()

            (snapshot / SYNC.MANAGED).touch()
            with mock.patch.object(SYNC, "urlopen", return_value=io.BytesIO(body)):
                with self.assertRaisesRegex(ValueError, "SHA-256 mismatch"):
                    SYNC.refresh_ezy_skills(plugins, packages, root=root)
            self.assertEqual((original / "SKILL.md").read_text(), "keep")


class AgentKitSyncTests(unittest.TestCase):
    def test_merges_agentkit_skills_and_deduplicates_identical_overlap(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            plugins = root / "plugins"
            make_skill(plugins / "core" / "skills", "ezy-guide", "ezy")

            eng = root / "ak-eng"
            make_skill(eng, "ak-plan", "shared plan")
            make_skill(eng, "ak-cook", "eng only")

            mkt = root / "ak-mkt"
            make_skill(mkt, "ak-plan", "shared plan")
            make_skill(mkt, "ak-brand", "mkt only")

            SYNC.sync_skills(plugins, {}, agentkit_skill_dirs=[eng, mkt], root=root)
            installed = sorted(p.parent.name for p in (root / ".agents" / "skills").glob("*/SKILL.md"))
            self.assertEqual(installed, ["ak-brand", "ak-cook", "ak-plan", "ezy-guide"])

    def test_rejects_conflicting_agentkit_skill_across_kits(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            plugins = root / "plugins"
            plugins.mkdir()

            eng = root / "ak-eng"
            make_skill(eng, "ak-plan", "version A")
            mkt = root / "ak-mkt"
            make_skill(mkt, "ak-plan", "version B")

            with self.assertRaisesRegex(ValueError, "Conflicting AgentKit skill"):
                SYNC.sync_skills(plugins, {}, agentkit_skill_dirs=[eng, mkt], root=root)

    def test_rejects_agentkit_collision_with_ezyplatform_skill(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            plugins = root / "plugins"
            make_skill(plugins / "core" / "skills", "ezy-guide", "ezy")

            eng = root / "ak-eng"
            make_skill(eng, "ezy-guide", "spoofed")

            with self.assertRaisesRegex(ValueError, "collides with EzyPlatform skill"):
                SYNC.sync_skills(plugins, {}, agentkit_skill_dirs=[eng], root=root)

    def test_rejects_invalid_agentkit_lock_tokens(self):
        with tempfile.TemporaryDirectory() as temp:
            for bad in (
                {"cli_version": "../bad", "archives": good_archives(), "kits": {"engineer": "3.2.0"}},
                {"cli_version": "3.2.0", "archives": None, "kits": {"engineer": "3.2.0"}},
                {"cli_version": "3.2.0", "archives": {"linux/amd64": ["http://insecure/x", "a" * 64, 1024]}, "kits": {"engineer": "3.2.0"}},
                {"cli_version": "3.2.0", "archives": {"linux/amd64": ["https://x/y", "not-a-sha", 1024]}, "kits": {"engineer": "3.2.0"}},
                {"cli_version": "3.2.0", "archives": {"linux/amd64": ["https://x/y", "a" * 64, 0]}, "kits": {"engineer": "3.2.0"}},
                {"cli_version": "3.2.0", "archives": {"freebsd/amd64": ["https://x/y", "a" * 64, 1024]}, "kits": {"engineer": "3.2.0"}},
                {"cli_version": "3.2.0", "archives": good_archives(), "kits": {"../eng": "3.2.0"}},
                {"cli_version": "3.2.0", "archives": good_archives(), "kits": {"engineer": "3.2.0;rm"}},
            ):
                with self.subTest(bad=bad), self.assertRaisesRegex(ValueError, "Invalid"):
                    SYNC.sync_agentkit(bad, root=Path(temp))

    def test_archive_download_verifies_size_and_sha256(self):
        # Build a tiny in-memory tar.gz carrying a fake `ak` shell script that
        # reports the expected version, then exercise the real download path
        # with urlopen mocked out.
        script = b"#!/bin/sh\necho 'ak 3.2.0'\n"
        buffer = io.BytesIO()
        import tarfile as tarfile_module
        with tarfile_module.open(fileobj=buffer, mode="w:gz") as archive:
            info = tarfile_module.TarInfo("ak")
            info.size = len(script)
            info.mode = 0o755
            archive.addfile(info, io.BytesIO(script))
        body = buffer.getvalue()
        good = {
            "linux/amd64": ["https://releases.agentkit.best/binaries/3.2.0/ak.tar.gz",
                            hashlib.sha256(body).hexdigest(), len(body)],
        }

        def fake_response(payload):
            resp = mock.MagicMock()
            resp.__enter__.return_value = io.BytesIO(payload)
            return resp

        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            platform_mock = mock.patch.object(SYNC, "ak_platform_key", return_value="linux/amd64")
            platform_mock.start()
            self.addCleanup(platform_mock.stop)
            with mock.patch.object(SYNC, "urlopen", return_value=fake_response(body)):
                tampered = {"linux/amd64": [good["linux/amd64"][0], "0" * 64, len(body)]}
                with self.assertRaisesRegex(ValueError, "SHA-256 mismatch"):
                    SYNC.ensure_ak_cli("3.2.0", tampered, root=root)

            with mock.patch.object(SYNC, "urlopen", return_value=fake_response(body)):
                wrong_size = {"linux/amd64": [good["linux/amd64"][0], good["linux/amd64"][1], len(body) + 1]}
                with self.assertRaisesRegex(ValueError, "size mismatch"):
                    SYNC.ensure_ak_cli("3.2.0", wrong_size, root=root)

            with mock.patch.object(SYNC, "urlopen", return_value=fake_response(body)), \
                 mock.patch.object(SYNC, "ak_version_matches", side_effect=[False, True]):
                ak_bin = SYNC.ensure_ak_cli("3.2.0", good, root=root)
            self.assertEqual(ak_bin.read_bytes(), script)
            self.assertTrue(os.access(ak_bin, os.X_OK))

    def test_corrupted_existing_ak_is_replaced_not_fatal(self):
        # A truncated binary left by an interrupted upgrade must not crash the
        # version probe with an exec format error; it is treated as absent and
        # ensure_ak_cli reinstalls.
        script = b"#!/bin/sh\necho 'ak 3.2.0'\n"
        buffer = io.BytesIO()
        import tarfile as tarfile_module
        with tarfile_module.open(fileobj=buffer, mode="w:gz") as archive:
            info = tarfile_module.TarInfo("ak")
            info.size = len(script)
            info.mode = 0o755
            archive.addfile(info, io.BytesIO(script))
        body = buffer.getvalue()
        good = {
            "linux/amd64": ["https://releases.agentkit.best/binaries/3.2.0/ak.tar.gz",
                            hashlib.sha256(body).hexdigest(), len(body)],
        }
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            ak_bin = root / ".upstream" / "agentkit" / "bin" / "ak"
            ak_bin.parent.mkdir(parents=True)
            ak_bin.write_bytes(b"\x7fELF truncated")
            ak_bin.chmod(0o755)
            if sys.platform != "win32":
                self.assertFalse(SYNC.ak_version_matches(ak_bin, "3.2.0"))
            resp = mock.MagicMock()
            resp.__enter__.return_value = io.BytesIO(body)
            with mock.patch.object(SYNC, "urlopen", return_value=resp), \
                 mock.patch.object(SYNC, "ak_platform_key", return_value="linux/amd64"):
                if sys.platform == "win32":
                    self.skipTest("ak probe is never executable on Windows")
                installed = SYNC.ensure_ak_cli("3.2.0", good, root=root)
            self.assertEqual(installed.read_bytes(), script)

    def test_archive_unsupported_platform_raises_clear_error(self):
        with tempfile.TemporaryDirectory() as temp:
            with mock.patch.object(SYNC, "ak_platform_key", return_value="freebsd/amd64"):
                with self.assertRaisesRegex(ValueError, "no pinned AgentKit archive"):
                    SYNC.ensure_ak_cli("3.2.0", good_archives(), root=Path(temp))

    def test_keyed_agentkit_auth_uses_temporary_home(self):
        calls = []

        def fake_run(cmd, capture_output=False, text=False, env=None):
            calls.append((cmd, env))
            if cmd[1] == "login":
                return subprocess.CompletedProcess(cmd, 0, stdout="{}", stderr="")
            payload = {"data": {"authenticated": True, "licenses": []}}
            return subprocess.CompletedProcess(cmd, 0, stdout=json.dumps(payload), stderr="")

        with tempfile.TemporaryDirectory() as real_home:
            with mock.patch.dict("os.environ", {"AGENTKIT_API_KEY": "dummy", "HOME": real_home}), \
                 mock.patch.object(SYNC.subprocess, "run", side_effect=fake_run):
                with SYNC.isolated_ak_home() as home:
                    self.assertIsNotNone(home)
                    self.assertNotEqual(str(home), real_home)
                    authenticated, _ = SYNC.ensure_ak_auth(Path("/ak"), home=home)
                    temp_home = home
            self.assertTrue(authenticated)
            self.assertFalse(temp_home.exists())
            self.assertEqual(len(calls), 2)
            for _, env in calls:
                self.assertEqual(env["HOME"], str(temp_home))
                self.assertEqual(env["XDG_CACHE_HOME"], str(temp_home / ".cache"))

    @posixbash.requires_posix_native
    def test_uses_cached_agentkit_kits_without_network(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            config = {
                "cli_version": "3.2.0",
                "archives": good_archives(),
                "channel": "stable",
                "target": "portable",
                "kits": {"engineer": "3.2.0"},
            }
            ak_bin = root / ".upstream" / "agentkit" / "bin" / "ak"
            ak_bin.parent.mkdir(parents=True)
            ak_bin.write_text("#!/bin/sh\necho 'ak 3.2.0'\n")
            ak_bin.chmod(0o755)

            kit_dir = root / ".upstream" / "agentkit" / "kits" / "engineer"
            make_skill(kit_dir / "skills", "ak-plan", "cached")
            (kit_dir / ".pin.json").write_text(json.dumps({
                "cli_version": "3.2.0",
                "channel": "stable",
                "target": "portable",
                "version": "3.2.0",
            }))

            with mock.patch.object(SYNC, "ensure_ak_auth", side_effect=AssertionError("should not auth")):
                dirs = SYNC.sync_agentkit(config, require=True, root=root)
            self.assertEqual(dirs, [kit_dir / "skills"])

    @posixbash.requires_posix_native
    def test_skips_or_fails_when_unauthenticated(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            config = {
                "cli_version": "3.2.0",
                "archives": good_archives(),
                "channel": "stable",
                "target": "portable",
                "kits": {"engineer": "3.2.0"},
            }
            fake_bin = root / ".upstream" / "agentkit" / "bin" / "ak"
            with mock.patch.dict("os.environ", {"AGENTKIT_API_KEY": "dummy"}), \
                 mock.patch.object(SYNC, "ensure_ak_cli", return_value=fake_bin), \
                 mock.patch.object(SYNC, "ensure_ak_auth", return_value=(False, set())):
                self.assertEqual(SYNC.sync_agentkit(config, require=False, root=root), [])
                with self.assertRaisesRegex(ValueError, "AgentKit not authenticated"):
                    SYNC.sync_agentkit(config, require=True, root=root)

    def test_skips_installer_on_windows(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            config = {
                "cli_version": "3.2.0",
                "archives": good_archives(),
                "channel": "stable",
                "target": "portable",
                "kits": {"engineer": "3.2.0"},
            }
            with mock.patch.object(SYNC.sys, "platform", "win32"), \
                 mock.patch.object(SYNC, "ensure_ak_cli", side_effect=AssertionError("should not install on win32")):
                self.assertEqual(SYNC.sync_agentkit(config, require=False, root=root), [])
                with self.assertRaisesRegex(ValueError, "unsupported on Windows"):
                    SYNC.sync_agentkit(config, require=True, root=root)

    def test_ak_version_matches_returns_false_for_shell_script_on_windows(self):
        # The ak CLI is a POSIX shell script; it can never execute natively on
        # Windows. On win32, os.access(X_OK) is True for any file, so without a
        # platform guard the version probe would try to exec the script and
        # raise WinError 193 instead of reporting a clean version mismatch.
        with tempfile.TemporaryDirectory() as temp:
            ak_bin = Path(temp) / "ak"
            ak_bin.write_text("#!/bin/sh\necho 'ak 3.2.0'\n")
            with mock.patch.object(SYNC.sys, "platform", "win32"):
                self.assertFalse(SYNC.ak_version_matches(ak_bin, "3.2.0"))

    def test_cached_agentkit_kits_skip_gracefully_on_windows(self):
        # With a POSIX-authored checkout carried onto Windows, both the kits and
        # the ak shell script exist on disk. sync_agentkit must reach the
        # Windows gate and skip gracefully instead of crashing in the probe.
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            config = {
                "cli_version": "3.2.0",
                "archives": good_archives(),
                "channel": "stable",
                "target": "portable",
                "kits": {"engineer": "3.2.0"},
            }
            ak_bin = root / ".upstream" / "agentkit" / "bin" / "ak"
            ak_bin.parent.mkdir(parents=True)
            ak_bin.write_text("#!/bin/sh\necho 'ak 3.2.0'\n")
            kit_dir = root / ".upstream" / "agentkit" / "kits" / "engineer"
            make_skill(kit_dir / "skills", "ak-plan", "cached")
            (kit_dir / ".pin.json").write_text(json.dumps({
                "cli_version": "3.2.0",
                "channel": "stable",
                "target": "portable",
                "version": "3.2.0",
            }))
            with mock.patch.object(SYNC.sys, "platform", "win32"), \
                 mock.patch.object(SYNC, "ensure_ak_cli", side_effect=AssertionError("should not install on win32")):
                self.assertEqual(SYNC.sync_agentkit(config, require=False, root=root), [])
                with self.assertRaisesRegex(ValueError, "unsupported on Windows"):
                    SYNC.sync_agentkit(config, require=True, root=root)

    @posixbash.requires_posix_native
    def test_archive_network_error_skips_in_default_mode_only(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            config = {
                "cli_version": "3.2.0",
                "archives": good_archives(),
                "channel": "stable",
                "target": "portable",
                "kits": {"engineer": "3.2.0"},
            }
            with mock.patch.object(SYNC, "ensure_ak_cli", side_effect=OSError("unreachable")):
                self.assertEqual(SYNC.sync_agentkit(config, require=False, root=root), [])
                with self.assertRaisesRegex(OSError, "unreachable"):
                    SYNC.sync_agentkit(config, require=True, root=root)

    @posixbash.requires_posix_native
    def test_archive_hash_mismatch_skips_in_default_mode_only(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            config = {
                "cli_version": "3.2.0",
                "archives": good_archives(),
                "channel": "stable",
                "target": "portable",
                "kits": {"engineer": "3.2.0"},
            }
            with mock.patch.object(SYNC, "ensure_ak_cli", side_effect=ValueError("AgentKit archive SHA-256 mismatch")):
                self.assertEqual(SYNC.sync_agentkit(config, require=False, root=root), [])
                with self.assertRaisesRegex(ValueError, "SHA-256 mismatch"):
                    SYNC.sync_agentkit(config, require=True, root=root)

    @posixbash.requires_posix_native
    def test_skips_unlicensed_kit_without_blocking_licensed_kit(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            config = {
                "cli_version": "3.2.0",
                "archives": good_archives(),
                "channel": "stable",
                "target": "portable",
                "kits": {"engineer": "3.2.0", "marketing": "3.2.0"},
            }
            fake_bin = root / ".upstream" / "agentkit" / "bin" / "ak"
            kit_dir = root / ".upstream" / "agentkit" / "kits" / "engineer"
            make_skill(kit_dir / "skills", "ak-plan", "eng")
            (kit_dir / ".pin.json").write_text(json.dumps({
                "cli_version": "3.2.0",
                "channel": "stable",
                "target": "portable",
                "version": "3.2.0",
            }))

            with mock.patch.dict("os.environ", {"AGENTKIT_API_KEY": "dummy"}), \
                 mock.patch.object(SYNC, "ensure_ak_cli", return_value=fake_bin), \
                 mock.patch.object(SYNC, "ensure_ak_auth", return_value=(True, {"engineer"})):
                dirs = SYNC.sync_agentkit(config, require=False, root=root)
            self.assertEqual(dirs, [kit_dir / "skills"])


if __name__ == "__main__":
    unittest.main()
