import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

import posixbash

UP = Path(__file__).resolve().parents[1] / "scripts" / "up.sh"

# A real POSIX bash (Git-Bash on Windows, system bash on macOS/Linux). None when
# the host has no usable bash, in which case the whole class skips.
BASH = posixbash.find_posix_bash()


@posixbash.requires_bash
class RuntimeVersionTests(unittest.TestCase):
    def run_up(self, version):
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as temp:
            root = Path(temp)
            scripts = root / "scripts"
            scripts.mkdir()
            shutil.copyfile(UP, scripts / "up.sh")
            (scripts / "up.sh").chmod(0o755)
            for name in ("sync-upstream.py", "docker-image-fallback.py"):
                (scripts / name).touch()
            docker = root / "docker"
            docker.write_text(
                "#!/usr/bin/env bash\n"
                'case "$1 $2" in\n'
                '  "inspect --format") echo 1.6.3 ;;\n'
                '  "compose version"|"compose up") ;;\n'
                '  "compose ps") echo container-id ;;\n'
                '  "compose exec") echo "$TEST_RUNTIME_VERSION" ;;\n'
                '  "compose port") echo "127.0.0.1:$4" ;;\n'
                '  *) exit 2 ;;\n'
                "esac\n"
            )
            curl = root / "curl"
            curl.write_text("#!/usr/bin/env bash\necho 200\n")
            for command in (docker, curl):
                command.chmod(0o755)
            env = {**os.environ, "TEST_RUNTIME_VERSION": version}
            command = posixbash.build_bash_invocation(scripts / "up.sh", prepend_path_dirs=[root])
            # Do not capture shell output through pipes on Windows: Git-Bash grandchildren can
            # inherit those pipes after the direct bash process is killed, making subprocess.run
            # wait forever despite its timeout. Files still capture output without that deadlock.
            stdout_path = root / "stdout.txt"
            stderr_path = root / "stderr.txt"
            with stdout_path.open("w+", encoding="utf-8") as stdout, stderr_path.open("w+", encoding="utf-8") as stderr:
                try:
                    completed = subprocess.run(
                        command, env=env, stdout=stdout, stderr=stderr, text=True, timeout=10
                    )
                    returncode = completed.returncode
                except subprocess.TimeoutExpired:
                    returncode = 124
                stdout.seek(0)
                stderr.seek(0)
                return subprocess.CompletedProcess(
                    command, returncode, stdout.read(), stderr.read()
                )

    def test_existing_volume_on_older_core_requires_explicit_upgrade(self):
        result = self.run_up("1.6.0")
        self.assertEqual(result.returncode, 1)
        self.assertIn("volume is running 1.6.0, but the image pins 1.6.3", result.stderr)
        self.assertIn("README.md", result.stderr)
        self.assertNotIn("Web:", result.stdout)

    def test_matching_runtime_completes_startup(self):
        result = self.run_up("1.6.3")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Web: http://127.0.0.1:8080/", result.stdout)
