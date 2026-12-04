import io
import unittest
from contextlib import redirect_stdout
from unittest import mock

import importlib.util
from pathlib import Path

spec = importlib.util.spec_from_file_location("vps_sync", Path(__file__).resolve().parents[1] / "scripts/vps-sync.py")
vps_sync = importlib.util.module_from_spec(spec)
spec.loader.exec_module(vps_sync)


class VpsSyncTests(unittest.TestCase):
    def test_remote_quote_home_and_spaces(self):
        self.assertEqual(vps_sync.remote_quote("~/builds/my plugin"), "\"$HOME\"/'builds/my plugin'")
        self.assertEqual(vps_sync.remote_quote("/opt/my plugin"), "'/opt/my plugin'")

    def test_requires_ssh_destination(self):
        err = io.StringIO()
        with mock.patch("sys.stderr", err):
            rc = vps_sync.main(["check"])
        self.assertEqual(rc, 2)
        self.assertIn("--ssh", err.getvalue())

    def test_build_pushes_then_exports_on_vps(self):
        calls = []
        def fake_run(cmd, **kwargs):
            calls.append(cmd)
            return 0
        with mock.patch.object(vps_sync, "push", return_value=0) as push, \
             mock.patch.object(vps_sync, "run", side_effect=fake_run):
            rc = vps_sync.main(["build", "--ssh", "u@vps", "--dest", "~/builds/p", "--install-dir", "~/ezy", "--no-restart"])
        self.assertEqual(rc, 0)
        push.assert_called_once()
        self.assertIn("bash ~/ezydev.sh export --dir", calls[0][-1])
        self.assertIn("--no-restart", calls[0][-1])


if __name__ == "__main__":
    unittest.main()
